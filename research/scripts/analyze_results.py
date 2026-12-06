#!/usr/bin/env python3
"""Track B statistical analysis: model-specific & pooled tests with Holm correction,
rank-biserial effect sizes, mixed-effects / GEE models, and metric validation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact, spearmanr, t as student_t, wilcoxon
import statsmodels.formula.api as smf
from statsmodels.genmod.cov_struct import Exchangeable
from statsmodels.genmod.families import Gaussian


def bootstrap_ci(values: np.ndarray, n_boot: int = 2000, seed: int = 42) -> tuple[float, float, float]:
    """Return (mean, ci_low, ci_high) using deterministic percentile bootstrap."""
    arr = np.asarray(values, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
    if len(arr) == 0:
        return 0.0, 0.0, 0.0
    if len(arr) == 1:
        v = float(arr[0])
        return v, v, v
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    return float(arr.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def holm_adjust(p_values: list[float]) -> list[float]:
    """Exact Holm-Bonferroni step-down adjusted p-values preserving original order."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        val = min(1.0, float(p) * (m - rank))
        running_max = max(running_max, val)
        adjusted[orig_idx] = running_max
    return adjusted


def paired_wilcoxon(a: np.ndarray, b: np.ndarray) -> dict[str, float | int]:
    """Return paired Wilcoxon signed-rank test with matched-pairs rank-biserial correlation."""
    arr_a = np.asarray(a, dtype=np.float64)
    arr_b = np.asarray(b, dtype=np.float64)
    valid = (~np.isnan(arr_a)) & (~np.isnan(arr_b))
    diff = arr_b[valid] - arr_a[valid]
    n_valid = int(len(diff))
    nonzero = diff[np.abs(diff) > 1e-12]
    if len(nonzero) < 3:
        return {
            "diff_b_minus_a": float(np.mean(diff)) if n_valid else 0.0,
            "p_value": 1.0,
            "rank_biserial": 0.0,
            "n_valid": n_valid,
        }
    stat = wilcoxon(nonzero, alternative="two-sided", method="exact" if len(nonzero) <= 25 else "auto")
    ranks = pd.Series(np.abs(nonzero)).rank(method="average").to_numpy()
    w_pos = float(np.sum(ranks[nonzero > 0]))
    w_neg = float(np.sum(ranks[nonzero < 0]))
    total_w = w_pos + w_neg
    r_rb = float((w_pos - w_neg) / total_w) if total_w > 0 else 0.0
    return {
        "diff_b_minus_a": float(np.mean(diff)),
        "p_value": float(stat.pvalue),
        "rank_biserial": r_rb,
        "n_valid": n_valid,
    }


EQUIV_MARGINS = {
    "hygiene": 0.05,
    "functional": 0.05,
    "blind_quality": 0.5,
    "human_visual": 0.5,
    "human_task": 0.5,
}


def tost_paired(a: np.ndarray, b: np.ndarray, delta: float, alpha: float = 0.05) -> dict:
    """Two One-Sided Tests (TOST) paired equivalence check for pre-specified bounds [-delta, +delta]."""
    diff = np.asarray(b, dtype=float) - np.asarray(a, dtype=float)
    diff = diff[np.isfinite(diff)]
    n_valid = int(len(diff))
    if n_valid < 2:
        return {
            "delta": float(delta),
            "diff_b_minus_a": np.nan,
            "p_lower": 1.0,
            "p_upper": 1.0,
            "p_tost": 1.0,
            "ci90_low": np.nan,
            "ci90_high": np.nan,
            "equivalent": False,
            "n_valid": n_valid,
        }
    mean_diff = float(np.mean(diff))
    sd = float(np.std(diff, ddof=1))
    se = sd / np.sqrt(n_valid)
    df = n_valid - 1
    if se == 0.0:
        p_lower = 0.0 if mean_diff > -delta else 1.0
        p_upper = 0.0 if mean_diff < delta else 1.0
        ci90_low, ci90_high = mean_diff, mean_diff
    else:
        t_lower = (mean_diff + delta) / se
        t_upper = (mean_diff - delta) / se
        p_lower = float(student_t.sf(t_lower, df))
        p_upper = float(student_t.cdf(t_upper, df))
        t_crit = float(student_t.ppf(1.0 - alpha, df))
        ci90_low = float(mean_diff - t_crit * se)
        ci90_high = float(mean_diff + t_crit * se)
    p_tost = float(max(p_lower, p_upper))
    return {
        "delta": float(delta),
        "diff_b_minus_a": mean_diff,
        "p_lower": p_lower,
        "p_upper": p_upper,
        "p_tost": p_tost,
        "ci90_low": ci90_low,
        "ci90_high": ci90_high,
        "equivalent": bool(p_tost < alpha),
        "n_valid": n_valid,
    }


def _apply_holm_to_contrast_dict(tests_dict: dict[str, dict], metric_cols: list[str]) -> None:
    """Apply Holm-Bonferroni per metric across all contrasts in a confirmatory family."""
    labels = list(tests_dict.keys())
    if not labels:
        return
    for col in metric_cols:
        raw_ps = [tests_dict[lbl][col]["p_value"] for lbl in labels if col in tests_dict[lbl]]
        valid_lbls = [lbl for lbl in labels if col in tests_dict[lbl]]
        adj_ps = holm_adjust(raw_ps)
        for lbl, padj in zip(valid_lbls, adj_ps):
            tests_dict[lbl][col]["p_holm"] = padj


def fit_clustered_models(df_task: pd.DataFrame, outcome_cols: list[str]) -> dict:
    """Fit task-clustered GEE / MixedLM interaction models (model x condition, plus delivery if >1)."""
    out: dict = {}
    has_delivery = "delivery" in df_task.columns and df_task["delivery"].nunique() > 1
    for col in outcome_cols:
        sub = df_task.dropna(subset=[col]).copy()
        if len(sub) < 12 or sub["condition"].nunique() < 2 or sub["task_id"].nunique() < 3:
            continue
        rhs = "C(model) * C(condition)" if sub["model"].nunique() > 1 else "C(condition)"
        if has_delivery:
            rhs += " + C(delivery)"
        formula = f"{col} ~ {rhs}"
        try:
            gee = smf.gee(formula, groups="task_id", data=sub, family=Gaussian(), cov_struct=Exchangeable()).fit()
            entry: dict = {
                "formula": formula,
                "n_obs": int(len(sub)),
                "n_clusters": int(sub["task_id"].nunique()),
                "params": {k: float(v) for k, v in gee.params.items()},
                "pvalues": {k: float(v) for k, v in gee.pvalues.items()},
                "bse": {k: float(v) for k, v in gee.bse.items()},
            }
            try:
                if sub["model"].nunique() > 1:
                    sub_mx = sub.copy()
                    sub_mx["_all_grp"] = "all"
                    sub_mx["_mt"] = sub_mx["model"].astype(str) + "::" + sub_mx["task_id"].astype(str)
                    mxlm = smf.mixedlm(
                        formula,
                        data=sub_mx,
                        groups=sub_mx["_all_grp"],
                        vc_formula={"task": "0 + C(task_id)", "model_task": "0 + C(_mt)"},
                    ).fit(reml=False, method="lbfgs")
                    mx_type = "cross_classified"
                else:
                    mxlm = smf.mixedlm(formula, data=sub, groups=sub["task_id"]).fit(reml=False)
                    mx_type = "random_task_intercept"
                entry["mixedlm"] = {
                    "type": mx_type,
                    "converged": bool(getattr(mxlm, "converged", True)),
                    "params": {k: float(v) for k, v in mxlm.fe_params.items()},
                    "pvalues": {k: float(v) for k, v in mxlm.pvalues.items() if k in mxlm.fe_params},
                    "bse": {k: float(v) for k, v in mxlm.bse_fe.items()},
                    "aic": float(mxlm.aic) if np.isfinite(mxlm.aic) else None,
                }
            except Exception as mx_exc:
                try:
                    mxlm = smf.mixedlm(formula, data=sub, groups=sub["task_id"]).fit(reml=False)
                    entry["mixedlm"] = {
                        "type": "random_task_intercept_fallback",
                        "converged": bool(getattr(mxlm, "converged", True)),
                        "params": {k: float(v) for k, v in mxlm.fe_params.items()},
                        "pvalues": {k: float(v) for k, v in mxlm.pvalues.items() if k in mxlm.fe_params},
                        "bse": {k: float(v) for k, v in mxlm.bse_fe.items()},
                        "aic": float(mxlm.aic) if np.isfinite(mxlm.aic) else None,
                    }
                except Exception:
                    entry["mixedlm_error"] = str(mx_exc)
            out[col] = entry
        except Exception as exc:
            out[col] = {"error": str(exc)}
    return out


def summarize_failures_and_itt(manifest_items: list[dict], df_pages: pd.DataFrame) -> dict:
    """Summarize generation completion rates, Fisher exact tests vs C0, and zero-imputed ITT outcomes."""
    pages_by_id: dict[str, dict] = {}
    if len(df_pages) > 0 and "id" in df_pages.columns:
        df_tmp = df_pages.copy()
        df_tmp["id"] = df_tmp["id"].astype(str)
        pages_by_id = df_tmp.set_index("id").to_dict("index")

    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for item in manifest_items:
        key = (str(item.get("model", "")), str(item.get("delivery", "default")), str(item.get("condition", "")))
        grouped.setdefault(key, []).append(item)

    raw_cells: list[dict] = []
    c0_counts: dict[tuple[str, str], tuple[int, int]] = {}
    for (model, delivery, cond), grp in sorted(grouped.items()):
        n_total = len(grp)
        status_counts: dict[str, int] = {}
        ok_flags: list[bool] = []
        hyg_vals: list[float] = []
        func_vals: list[float] = []
        for item in grp:
            st = str(item.get("status", "unknown"))
            status_counts[st] = status_counts.get(st, 0) + 1
            pid = str(item.get("id", ""))
            is_ok = (st == "ok") and (pid in pages_by_id)
            ok_flags.append(is_ok)
            if is_ok:
                rec = pages_by_id[pid]
                h_raw = rec.get("hygiene_score", 0.0)
                f_raw = rec.get("functional_score", 0.0)
                hyg_vals.append(0.0 if pd.isna(h_raw) else float(h_raw))
                func_vals.append(0.0 if pd.isna(f_raw) else float(f_raw))
            else:
                hyg_vals.append(0.0)
                func_vals.append(0.0)

        n_ok = int(sum(ok_flags))
        n_fail = n_total - n_ok
        if cond == "C0_no_skill" or cond == "C0":
            c0_counts[(model, delivery)] = (n_ok, n_fail)
        raw_cells.append({
            "model": model,
            "delivery": delivery,
            "condition": cond,
            "n_total": n_total,
            "n_ok": n_ok,
            "n_failed": n_fail,
            "completion_rate": float(n_ok / n_total) if n_total > 0 else 0.0,
            "hygiene_itt_mean": float(np.mean(hyg_vals)) if hyg_vals else 0.0,
            "functional_itt_mean": float(np.mean(func_vals)) if func_vals else 0.0,
            "status_counts": status_counts,
        })

    for cell in raw_cells:
        base = c0_counts.get((cell["model"], cell["delivery"]))
        if base is None or cell["condition"] in ("C0_no_skill", "C0"):
            cell["fisher_p_vs_c0"] = 1.0 if base is not None else None
        else:
            _, p_f = fisher_exact([[cell["n_ok"], cell["n_failed"]], [base[0], base[1]]])
            cell["fisher_p_vs_c0"] = float(p_f)

    return {"cells": raw_cells}


DEFAULT_COMPARISONS = [
    ("H1a_C3a_vs_C0", "C0_no_skill", "C3a_narrow_cream_ban"),
    ("H1b_C3b_vs_C0", "C0_no_skill", "C3b_broad_neutral_ban"),
    ("H1c_C3b_vs_C3a", "C3a_narrow_cream_ban", "C3b_broad_neutral_ban"),
    ("H1d_C1_vs_C0", "C0_no_skill", "C1_devkit"),
    ("H2a_C4a_vs_C1", "C1_devkit", "C4a_self_sampled"),
    ("H2b_C4b_vs_C1", "C1_devkit", "C4b_external_sampled"),
    ("H2c_C4b_vs_C4a", "C4a_self_sampled", "C4b_external_sampled"),
    ("H2d_C4b_vs_C0", "C0_no_skill", "C4b_external_sampled"),
    ("H3a_C1_vs_C2", "C2_length_control", "C1_devkit"),
    ("H3b_C2_vs_C0", "C0_no_skill", "C2_length_control"),
    # Pilot aliases for backward compatibility
    ("H1_C3_vs_C0", "C0_no_skill", "C3_one_line_ban"),
    ("H2_C4_vs_C1", "C1_devkit", "C4_sampled_config"),
    ("H2_C4_vs_C0", "C0_no_skill", "C4_sampled_config"),
]


def analyze(scored_dir: Path, blinded_csv: Path | None = None, human_csv: Path | None = None, manifest_path: Path | None = None) -> dict:
    df_pages = pd.read_csv(scored_dir / "page_metrics.csv")
    df_pairs = pd.read_csv(scored_dir / "pairwise_diversity.csv")
    summary = json.loads((scored_dir / "summary_metrics.json").read_text(encoding="utf-8"))

    if manifest_path is None:
        for cand in [
            scored_dir / "manifest_all.json",
            scored_dir.parent / "manifest_all.json",
            scored_dir / "manifest.json",
            scored_dir.parent / "manifest.json",
        ]:
            if cand.exists():
                manifest_path = cand
                break
    manifest_items = json.loads(manifest_path.read_text(encoding="utf-8-sig")) if manifest_path and manifest_path.exists() else []

    if blinded_csv and blinded_csv.exists():
        df_pages = df_pages.merge(pd.read_csv(blinded_csv), on="id", how="left")
    if human_csv and human_csv.exists():
        h_df = pd.read_csv(human_csv)
        keep_cols = [c for c in ["id", "human_visual_quality", "human_task_fulfillment", "human_creativity"] if c in h_df.columns]
        df_pages = df_pages.merge(h_df[keep_cols], on="id", how="left")

    plt.rcParams["font.family"] = "Arial"
    plt.rcParams["font.size"] = 10

    preferred = [
        "C0_no_skill", "C2_length_control", "C3a_narrow_cream_ban", "C3b_broad_neutral_ban",
        "C3_one_line_ban", "C1_devkit", "C4a_self_sampled", "C4_sampled_config", "C4b_external_sampled",
    ]
    present = set(df_pages["condition"])
    cond_order = [c for c in preferred if c in present] + sorted(present - set(preferred))
    if "delivery" not in df_pages.columns:
        df_pages["delivery"] = "default"
    if "delivery" not in df_pairs.columns:
        df_pairs["delivery"] = "default"

    pair_metric_cols = [c for c in ["dhi_visual", "dhi_clip", "dhi_color", "dhi_layout"] if c in df_pairs.columns]
    wp = df_pairs[df_pairs["scope"] == "within_prompt"].groupby(["model", "delivery", "condition", "task_id"], as_index=False)[pair_metric_cols].mean()

    agg_spec: dict[str, tuple[str, str]] = {
        "hygiene": ("hygiene_score", "mean"),
        "functional": ("functional_score", "mean") if "functional_score" in df_pages.columns else ("hygiene_score", "mean"),
        "interactive": ("interactive_count", "mean"),
        "word_count": ("word_count", "mean"),
    }
    if "blind_quality_score" in df_pages.columns:
        agg_spec["blind_quality"] = ("blind_quality_score", "mean")
    if "human_visual_quality" in df_pages.columns:
        agg_spec["human_visual"] = ("human_visual_quality", "mean")
    if "human_task_fulfillment" in df_pages.columns:
        agg_spec["human_task"] = ("human_task_fulfillment", "mean")

    pg_task = df_pages.groupby(["model", "delivery", "condition", "task_id"], as_index=False).agg(**agg_spec)
    merged_task = pg_task.merge(wp, on=["model", "delivery", "condition", "task_id"], how="left")

    wp_vendi_cols: list[str] = []
    wp_vendi_path = scored_dir / "within_prompt_vendi.csv"
    if wp_vendi_path.exists() and wp_vendi_path.stat().st_size > 10:
        try:
            df_wpv = pd.read_csv(wp_vendi_path)
            if len(df_wpv) > 0:
                if "delivery" not in df_wpv.columns:
                    df_wpv["delivery"] = "default"
                wp_vendi_cols = [c for c in ["wp_vendi_clip", "wp_vendi_visual"] if c in df_wpv.columns]
                if wp_vendi_cols:
                    merged_task = merged_task.merge(
                        df_wpv[["model", "delivery", "condition", "task_id"] + wp_vendi_cols],
                        on=["model", "delivery", "condition", "task_id"],
                        how="left",
                    )
        except Exception:
            pass

    outcome_cols = pair_metric_cols + wp_vendi_cols + [c for c in ["hygiene", "functional", "blind_quality", "human_visual", "human_task"] if c in merged_task.columns]
    models = sorted(df_pages["model"].unique())
    stats_out: dict = {
        "conditions": cond_order,
        "models": models,
        "condition_cis": {},
        "paired_tests": {},
        "pooled_paired_tests": {},
        "clustered_models": {},
        "metric_concordance": {},
    }

    # Metric validation concordance: custom 432-D vs CLIP distance
    if "dhi_clip" in df_pairs.columns and "dhi_visual" in df_pairs.columns:
        valid_p = df_pairs.dropna(subset=["dhi_clip", "dhi_visual"])
        if len(valid_p) >= 5:
            rho, pval = spearmanr(valid_p["dhi_visual"], valid_p["dhi_clip"])
            stats_out["metric_concordance"]["dhi_visual_vs_dhi_clip"] = {"n": int(len(valid_p)), "spearman_rho": float(rho), "p_value": float(pval)}

    # 1) Model-specific CIs and confirmatory tests FIRST (Holm-corrected within model)
    primary_task_df = merged_task.copy()
    if primary_task_df["delivery"].nunique() > 1 and "inline" in set(primary_task_df["delivery"]):
        primary_task_df = primary_task_df[primary_task_df["delivery"] == "inline"]

    for model in models:
        m_sub = primary_task_df[primary_task_df["model"] == model]
        stats_out["condition_cis"][model] = {}
        for cond in cond_order:
            c_sub = m_sub[m_sub["condition"] == cond]
            stats_out["condition_cis"][model][cond] = {}
            for col in outcome_cols:
                mean, lo, hi = bootstrap_ci(c_sub[col].to_numpy())
                stats_out["condition_cis"][model][cond][col] = {"mean": mean, "ci_low": lo, "ci_high": hi}

        stats_out["paired_tests"][model] = {}
        for label, ca, cb in DEFAULT_COMPARISONS:
            if ca not in cond_order or cb not in cond_order:
                continue
            da = m_sub[m_sub["condition"] == ca].sort_values("task_id")
            db = m_sub[m_sub["condition"] == cb].sort_values("task_id")
            common = sorted(set(da["task_id"]) & set(db["task_id"]))
            if not common:
                continue
            da = da[da["task_id"].isin(common)].sort_values("task_id")
            db = db[db["task_id"].isin(common)].sort_values("task_id")
            contrast_res = {}
            for col in outcome_cols:
                r = paired_wilcoxon(da[col].to_numpy(), db[col].to_numpy())
                if col in EQUIV_MARGINS:
                    r["tost"] = tost_paired(da[col].to_numpy(), db[col].to_numpy(), delta=EQUIV_MARGINS[col])
                contrast_res[col] = r
            stats_out["paired_tests"][model][label] = contrast_res
        _apply_holm_to_contrast_dict(stats_out["paired_tests"][model], outcome_cols)

    # 2) Pooled paired contrasts with Holm correction
    for label, ca, cb in DEFAULT_COMPARISONS:
        if ca not in cond_order or cb not in cond_order:
            continue
        da = primary_task_df[primary_task_df["condition"] == ca].sort_values(["model", "task_id"])
        db = primary_task_df[primary_task_df["condition"] == cb].sort_values(["model", "task_id"])
        m_pairs = da.merge(db, on=["model", "task_id"], suffixes=("_a", "_b"))
        if len(m_pairs) == 0:
            continue
        contrast_res = {}
        for col in outcome_cols:
            r = paired_wilcoxon(m_pairs[f"{col}_a"].to_numpy(), m_pairs[f"{col}_b"].to_numpy())
            if col in EQUIV_MARGINS:
                r["tost"] = tost_paired(m_pairs[f"{col}_a"].to_numpy(), m_pairs[f"{col}_b"].to_numpy(), delta=EQUIV_MARGINS[col])
            contrast_res[col] = r
        stats_out["pooled_paired_tests"][label] = contrast_res
    _apply_holm_to_contrast_dict(stats_out["pooled_paired_tests"], outcome_cols)

    if manifest_items:
        stats_out["failures_and_itt"] = summarize_failures_and_itt(manifest_items, df_pages)

    # 3) Hierarchical / GEE task-clustered interaction models
    stats_out["clustered_models"] = fit_clustered_models(merged_task, outcome_cols)

    # 4) Displacement transitions
    transitions = {}
    for target_cond in [c for c in ["C3a_narrow_cream_ban", "C3b_broad_neutral_ban", "C3_one_line_ban", "C1_devkit", "C4a_self_sampled", "C4_sampled_config", "C4b_external_sampled"] if c in cond_order]:
        if "C0_no_skill" in cond_order:
            c0 = df_pages[df_pages["condition"] == "C0_no_skill"][["model", "task_id", "replicate", "palette_family", "layout_motif"]]
            ct = df_pages[df_pages["condition"] == target_cond][["model", "task_id", "replicate", "palette_family", "layout_motif"]]
            mrg = c0.merge(ct, on=["model", "task_id", "replicate"], suffixes=("_c0", "_ct"))
            transitions[f"C0_to_{target_cond}"] = {
                "palette": pd.crosstab(mrg["palette_family_c0"], mrg["palette_family_ct"]).to_dict(),
                "layout": pd.crosstab(mrg["layout_motif_c0"], mrg["layout_motif_ct"]).to_dict(),
                "n_pairs": int(len(mrg)),
            }
    stats_out["transitions"] = transitions

    # Generate figures
    if len(cond_order) >= 1 and len(models) >= 1 and len(pair_metric_cols) >= 1:
        fig, axes = plt.subplots(min(3, len(pair_metric_cols)), 1, figsize=(7.8, 7.8), dpi=300, sharex=True)
        if not isinstance(axes, (list, np.ndarray)):
            axes = [axes]
        plot_cols = [c for c in ["dhi_clip", "dhi_visual", "dhi_color", "dhi_layout"] if c in pair_metric_cols][:3]
        x = np.arange(len(cond_order))
        width = 0.78 / max(len(models), 1)
        mcols = ["#1f4e79", "#c55a11", "#2e75b6", "#548235"]
        for ax, col in zip(axes, plot_cols):
            for mi, m in enumerate(models):
                means = [stats_out["condition_cis"][m].get(c, {}).get(col, {}).get("mean", np.nan) for c in cond_order]
                lo = [max(0.0, stats_out["condition_cis"][m].get(c, {}).get(col, {}).get("mean", 0.0) - stats_out["condition_cis"][m].get(c, {}).get(col, {}).get("ci_low", 0.0)) for c in cond_order]
                hi = [max(0.0, stats_out["condition_cis"][m].get(c, {}).get(col, {}).get("ci_high", 0.0) - stats_out["condition_cis"][m].get(c, {}).get(col, {}).get("mean", 0.0)) for c in cond_order]
                ax.bar(x + (mi - (len(models) - 1) / 2.0) * width, means, width=width * 0.9, label=m, color=mcols[mi % len(mcols)], yerr=[lo, hi], capsize=2.5)
            ax.set_title(f"Within-Prompt {col}", fontsize=10, fontweight="bold")
            ax.grid(axis="y", linestyle=":", alpha=0.5)
        axes[-1].set_xticks(x)
        axes[-1].set_xticklabels(cond_order, rotation=20, ha="right", fontsize=8.5)
        axes[0].legend(frameon=False, fontsize=8.5, ncol=3)
        fig.tight_layout()
        fig.savefig(scored_dir / "fig1_diversity_by_condition.png", dpi=300, bbox_inches="tight")
        plt.close(fig)

        # Figure 2: Default displacement across palette families (primary inline delivery)
        prim_pages = df_pages.copy()
        if prim_pages["delivery"].nunique() > 1 and "inline" in set(prim_pages["delivery"]):
            prim_pages = prim_pages[prim_pages["delivery"] == "inline"]
        pal_order = [
            "warm_cream_beige",
            "pale_gray_offwhite",
            "pure_white_tokenized",
            "pure_white_plain",
            "dark_slate_or_obsidian",
            "indigo_purple_gradient",
            "tinted_blue_canvas",
            "tinted_green_canvas",
            "tinted_other_canvas",
        ]
        pal_colors = {
            "warm_cream_beige": "#e6d8b5",
            "pale_gray_offwhite": "#d9dce1",
            "pure_white_tokenized": "#f8fafc",
            "pure_white_plain": "#cbd5e1",
            "dark_slate_or_obsidian": "#1e293b",
            "indigo_purple_gradient": "#6366f1",
            "tinted_blue_canvas": "#3b82f6",
            "tinted_green_canvas": "#10b981",
            "tinted_other_canvas": "#f59e0b",
        }
        present_pals = [p for p in pal_order if p in set(prim_pages.get("palette_family", []))]
        if present_pals:
            fig2, axes2 = plt.subplots(len(models), 1, figsize=(8.2, 2.4 * max(len(models), 1) + 0.8), dpi=300, sharex=True)
            if not isinstance(axes2, (list, np.ndarray)):
                axes2 = [axes2]
            for ax2, m in zip(axes2, models):
                bottom = np.zeros(len(cond_order))
                sub_m = prim_pages[prim_pages["model"] == m]
                for pal in present_pals:
                    props = []
                    for c in cond_order:
                        sc = sub_m[sub_m["condition"] == c]
                        props.append(float((sc["palette_family"] == pal).mean()) if len(sc) else 0.0)
                    ax2.bar(x, props, bottom=bottom, width=0.68, label=pal, color=pal_colors.get(pal, "#94a3b8"), edgecolor="#334155", linewidth=0.35)
                    bottom += np.array(props)
                ax2.set_title(f"{m} — Palette Family Share", fontsize=9.5, fontweight="bold")
                ax2.set_ylim(0, 1.02)
                ax2.set_ylabel("Share", fontsize=8.5)
                ax2.grid(axis="y", linestyle=":", alpha=0.4)
            axes2[-1].set_xticks(x)
            axes2[-1].set_xticklabels(cond_order, rotation=20, ha="right", fontsize=8.5)
            handles, labels = axes2[0].get_legend_handles_labels()
            fig2.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.03), ncol=3, frameon=False, fontsize=7.8)
            fig2.tight_layout(rect=[0, 0, 1, 0.93])
            fig2.savefig(scored_dir / "fig2_default_displacement.png", dpi=300, bbox_inches="tight")
            plt.close(fig2)

        # Figure 3: Diversity vs Hygiene & Functional Craft Tradeoff
        div_col = "dhi_clip" if "dhi_clip" in outcome_cols else pair_metric_cols[0]
        if "hygiene" in outcome_cols and "functional" in outcome_cols:
            fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(8.8, 4.0), dpi=300)
            markers = ["o", "s", "^", "D"]
            ccols = plt.cm.tab10(np.linspace(0, 0.85, max(len(cond_order), 1)))
            for mi, m in enumerate(models):
                for ci_idx, c in enumerate(cond_order):
                    d_val = stats_out["condition_cis"][m].get(c, {}).get(div_col, {}).get("mean", np.nan)
                    h_val = stats_out["condition_cis"][m].get(c, {}).get("hygiene", {}).get("mean", np.nan)
                    f_val = stats_out["condition_cis"][m].get(c, {}).get("functional", {}).get("mean", np.nan)
                    if np.isfinite(d_val) and np.isfinite(h_val):
                        ax3a.scatter(d_val, h_val, marker=markers[mi % len(markers)], color=ccols[ci_idx], s=65, edgecolors="#0f172a", linewidths=0.5)
                    if np.isfinite(d_val) and np.isfinite(f_val):
                        ax3b.scatter(d_val, f_val, marker=markers[mi % len(markers)], color=ccols[ci_idx], s=65, edgecolors="#0f172a", linewidths=0.5)
            ax3a.set_xlabel(f"Within-Prompt {div_col}", fontsize=9)
            ax3a.set_ylabel("Mean Accessibility Hygiene", fontsize=9)
            ax3a.set_title("Diversity vs. Accessibility Hygiene", fontsize=9.5, fontweight="bold")
            ax3a.grid(True, linestyle=":", alpha=0.4)
            ax3b.set_xlabel(f"Within-Prompt {div_col}", fontsize=9)
            ax3b.set_ylabel("Mean Functional Interaction", fontsize=9)
            ax3b.set_title("Diversity vs. Functional Rate", fontsize=9.5, fontweight="bold")
            ax3b.grid(True, linestyle=":", alpha=0.4)
            leg_handles = [plt.Line2D([0], [0], marker=markers[mi % len(markers)], color="w", markerfacecolor="#475569", markersize=7, label=m) for mi, m in enumerate(models)]
            leg_handles += [plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=ccols[ci_idx], markersize=7, label=c) for ci_idx, c in enumerate(cond_order)]
            fig3.legend(handles=leg_handles, loc="upper center", bbox_to_anchor=(0.5, 1.06), ncol=4, frameon=False, fontsize=7.5)
            fig3.tight_layout(rect=[0, 0, 1, 0.88])
            fig3.savefig(scored_dir / "fig3_craft_and_functional.png", dpi=300, bbox_inches="tight")
            plt.close(fig3)

    def _clean_json(obj):
        if isinstance(obj, dict):
            return {k: _clean_json(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_clean_json(v) for v in obj]
        if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
            return None
        return obj

    (scored_dir / "analysis_stats.json").write_text(json.dumps(_clean_json(stats_out), indent=2), encoding="utf-8")
    print(f"Track B statistical analysis saved -> {scored_dir / 'analysis_stats.json'}")
    return stats_out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scored-dir", required=True)
    parser.add_argument("--blinded-csv", default=None)
    parser.add_argument("--human-csv", default=None)
    parser.add_argument("--manifest", default=None)
    args = parser.parse_args()
    analyze(
        Path(args.scored_dir),
        Path(args.blinded_csv) if args.blinded_csv else None,
        Path(args.human_csv) if args.human_csv else None,
        Path(args.manifest) if args.manifest else None,
    )


if __name__ == "__main__":
    main()
