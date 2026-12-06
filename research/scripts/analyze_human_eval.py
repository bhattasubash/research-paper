#!/usr/bin/env python3
"""Inter-rater reliability (ICC(2,1) & ICC(2,k)) and diversity metric validation from human evaluator JSONs."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score


def compute_icc(ratings: np.ndarray) -> tuple[float, float]:
    """Compute Shrout & Fleiss (1979) two-way random absolute-agreement ICC(2,1) and ICC(2,k).

    ratings: shape (n_targets, k_raters), no NaNs.
    """
    X = np.asarray(ratings, dtype=np.float64)
    n, k = X.shape
    if n < 2 or k < 2:
        return 0.0, 0.0

    grand_mean = X.mean()
    row_means = X.mean(axis=1, keepdims=True)
    col_means = X.mean(axis=0, keepdims=True)

    ss_total = np.sum((X - grand_mean) ** 2)
    ss_rows = k * np.sum((row_means - grand_mean) ** 2)
    ss_cols = n * np.sum((col_means - grand_mean) ** 2)
    ss_err = ss_total - ss_rows - ss_cols

    msr = ss_rows / (n - 1)
    msc = ss_cols / (k - 1)
    mse = ss_err / ((n - 1) * (k - 1))

    if msr == 0 and mse == 0 and msc == 0:
        return 1.0, 1.0

    denom_1 = msr + (k - 1) * mse + (k / n) * (msc - mse)
    denom_k = msr + (msc - mse) / n
    icc_1 = float((msr - mse) / denom_1) if denom_1 > 0 else 1.0
    icc_k = float((msr - mse) / denom_k) if denom_k > 0 else 1.0
    return icc_1, icc_k


def analyze_human_ratings(eval_dir: Path, rating_files: list[Path], out_dir: Path) -> dict:
    """Aggregate 3+ rater exports, compute ICCs, per-page means, and metric validation correlations."""
    key_df = pd.read_csv(eval_dir / "human_eval_key_PRIVATE.csv")
    pair_key_path = eval_dir / "pair_eval_key_PRIVATE.csv"
    pair_key = pd.read_csv(pair_key_path) if pair_key_path.exists() else pd.DataFrame()

    rater_payloads = [json.loads(p.read_text(encoding="utf-8")) for p in rating_files]
    dims = ["visual_hierarchy", "typography_contrast", "domain_fit", "task_fulfillment", "perceived_creativity"]

    summary: dict = {"num_raters": len(rater_payloads), "icc": {}, "pairwise_validation": {}, "classifier_validation": {}}
    all_bids = sorted(set.intersection(*(set(p.get("single_ratings", {}).keys()) for p in rater_payloads))) if rater_payloads else []

    for dim in dims:
        rows = []
        for bid in all_bids:
            vals = [p["single_ratings"][bid].get(dim) for p in rater_payloads]
            if all(v is not None for v in vals):
                rows.append(vals)
        if len(rows) >= 2:
            icc_1, icc_k = compute_icc(np.array(rows, dtype=float))
            summary["icc"][dim] = {"n_items": len(rows), "icc_2_1": icc_1, "icc_2_k": icc_k}

    # Aggregate mean visual craft (first 3 dims) vs task fulfillment (dim 4) separately
    page_records = []
    for bid in key_df["blind_id"]:
        rec: dict = {"blind_id": bid}
        dim_means = {}
        for dim in dims:
            vals = [p.get("single_ratings", {}).get(bid, {}).get(dim) for p in rater_payloads]
            vals = [float(v) for v in vals if v is not None]
            dim_means[dim] = float(np.mean(vals)) if vals else np.nan
            rec[f"human_{dim}"] = dim_means[dim]
        visual_vals = [dim_means[d] for d in ("visual_hierarchy", "typography_contrast", "domain_fit") if not np.isnan(dim_means[d])]
        rec["human_visual_quality"] = float(np.mean(visual_vals)) if visual_vals else np.nan
        rec["human_task_fulfillment"] = dim_means["task_fulfillment"]
        rec["human_creativity"] = dim_means["perceived_creativity"]
        page_records.append(rec)

    df_human = key_df.merge(pd.DataFrame(page_records), on="blind_id", how="left")
    out_dir.mkdir(parents=True, exist_ok=True)
    df_human.to_csv(out_dir / "human_scores.csv", index=False)

    # Pairwise similarity validation against computational diversity metrics
    if len(pair_key) > 0:
        sim_means = []
        for pid in pair_key["pair_id"]:
            svals = [p.get("pair_ratings", {}).get(pid, {}).get("similarity") for p in rater_payloads]
            svals = [float(v) for v in svals if v is not None]
            sim_means.append(float(np.mean(svals)) if svals else np.nan)
        pair_key["human_similarity"] = sim_means
        pair_key["human_dissimilarity"] = 6.0 - pair_key["human_similarity"]
        pair_key.to_csv(out_dir / "human_pair_validation.csv", index=False)

        valid_p = pair_key.dropna(subset=["human_dissimilarity"])
        for col in ["dhi_visual", "dhi_clip", "dhi_color", "dhi_layout"]:
            if col in valid_p.columns and valid_p[col].notna().sum() >= 5:
                sub = valid_p.dropna(subset=[col])
                rho, pval = spearmanr(sub["human_dissimilarity"], sub[col])
                summary["pairwise_validation"][col] = {"n": int(len(sub)), "spearman_rho": float(rho), "p_value": float(pval)}

    # Classifier audit validation (human majority label vs automated palette_family / layout_motif)
    def _norm_clf_label(dim_name: str, lbl: str) -> str:
        s = str(lbl).strip()
        if dim_name == "palette_family" and s in ("pure_white_plain", "pure_white_tokenized"):
            return "pure_white"
        return s

    for dim_name in ("palette_family", "layout_motif"):
        if dim_name not in key_df.columns:
            continue
        y_human, y_auto = [], []
        for _, row in key_df.iterrows():
            bid = str(row["blind_id"])
            auto_val = row.get(dim_name)
            if pd.isna(auto_val) or str(auto_val).strip() == "":
                continue
            votes = [
                _norm_clf_label(dim_name, p.get("classifier_ratings", {}).get(bid, {}).get(dim_name))
                for p in rater_payloads
                if p.get("classifier_ratings", {}).get(bid, {}).get(dim_name)
            ]
            if not votes:
                continue
            maj_vote = Counter(votes).most_common(1)[0][0]
            y_human.append(maj_vote)
            y_auto.append(_norm_clf_label(dim_name, str(auto_val)))
        if y_human:
            acc = float(np.mean([h == a for h, a in zip(y_human, y_auto)]))
            if len(set(y_human) | set(y_auto)) <= 1:
                kappa = 1.0 if acc == 1.0 else 0.0
            else:
                kappa_raw = float(cohen_kappa_score(y_human, y_auto))
                kappa = 0.0 if np.isnan(kappa_raw) else kappa_raw
            summary["classifier_validation"][dim_name] = {
                "n": int(len(y_human)),
                "accuracy": acc,
                "cohen_kappa": kappa,
            }

    (out_dir / "human_eval_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Human evaluation summary saved -> {out_dir / 'human_eval_summary.json'}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--eval-dir", required=True)
    parser.add_argument("--ratings", nargs="+", required=True, help="Paths to rater_1_ratings.json ...")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    analyze_human_ratings(Path(args.eval_dir), [Path(p) for p in args.ratings], Path(args.out_dir))


if __name__ == "__main__":
    main()
