#!/usr/bin/env python3
"""Statistical analysis (prompt-clustered bootstrap CIs, Wilcoxon paired tests, displacement transitions) & figures."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from score_pages import vendi_score_from_embeddings, compute_visual_embedding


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


def paired_wilcoxon(a: np.ndarray, b: np.ndarray) -> tuple[float, float, int]:
    """Return (mean_diff_b_minus_a, p_value, n_valid) for finite paired observations."""
    arr_a = np.asarray(a, dtype=np.float64)
    arr_b = np.asarray(b, dtype=np.float64)
    valid = (~np.isnan(arr_a)) & (~np.isnan(arr_b))
    diff = arr_b[valid] - arr_a[valid]
    n_valid = int(len(diff))
    nonzero = diff[np.abs(diff) > 1e-12]
    if len(nonzero) < 3:
        return (float(np.mean(diff)) if n_valid else 0.0), 1.0, n_valid
    stat = wilcoxon(nonzero, alternative="two-sided")
    return float(np.mean(diff)), float(stat.pvalue), n_valid


def analyze(scored_dir: Path, blinded_csv: Path | None = None) -> dict:
    df_pages = pd.read_csv(scored_dir / "page_metrics.csv")
    df_pairs = pd.read_csv(scored_dir / "pairwise_diversity.csv")
    summary = json.loads((scored_dir / "summary_metrics.json").read_text(encoding="utf-8"))

    if blinded_csv and blinded_csv.exists():
        df_blind = pd.read_csv(blinded_csv)
        df_pages = df_pages.merge(df_blind, on="id", how="left")

    plt.rcParams["font.family"] = "Arial"
    plt.rcParams["font.size"] = 10

    cond_order = [c for c in ["C0_no_skill", "C2_length_control", "C3_one_line_ban", "C1_devkit", "C4_sampled_config"] if c in set(df_pages["condition"])]
    cond_labels = {
        "C0_no_skill": "C0 No Skill",
        "C2_length_control": "C2 Length Ctrl",
        "C3_one_line_ban": "C3 One-Line Ban",
        "C1_devkit": "C1 Devkit",
        "C4_sampled_config": "C4 Sampled Cfg",
    }

    models = sorted(df_pages["model"].unique())
    stats_out: dict = {"conditions": cond_order, "models": models, "paired_tests": {}, "condition_cis": {}}

    # Compute prompt-level paired metrics per (model, condition, task_id)
    wp = df_pairs[df_pairs["scope"] == "within_prompt"].groupby(["model", "condition", "task_id"], as_index=False)[["dhi_visual", "dhi_color", "dhi_layout"]].mean()
    pg_task = df_pages.groupby(["model", "condition", "task_id"], as_index=False).agg(
        hygiene=("hygiene_score", "mean"),
        interactive=("interactive_count", "mean"),
        word_count=("word_count", "mean"),
        blind_quality=("blind_quality_score", "mean") if "blind_quality_score" in df_pages.columns else ("hygiene_score", "mean"),
        blind_pas=("blind_pas_score", "mean") if "blind_pas_score" in df_pages.columns else ("landmark_cov", "mean"),
    )
    merged_task = pg_task.merge(wp, on=["model", "condition", "task_id"], how="left")

    for model in models:
        m_sub = merged_task[merged_task["model"] == model]
        stats_out["condition_cis"][model] = {}
        for cond in cond_order:
            c_sub = m_sub[m_sub["condition"] == cond]
            rec = {}
            for col in ["dhi_visual", "dhi_color", "dhi_layout", "hygiene", "blind_quality", "blind_pas"]:
                mean, lo, hi = bootstrap_ci(c_sub[col].to_numpy())
                rec[col] = {"mean": mean, "ci_low": lo, "ci_high": hi}
            stats_out["condition_cis"][model][cond] = rec

        # Paired tests for H1, H2, H3
        comparisons = [
            ("H1_C3_vs_C0", "C0_no_skill", "C3_one_line_ban"),
            ("H1_C1_vs_C0", "C0_no_skill", "C1_devkit"),
            ("H2_C4_vs_C1", "C1_devkit", "C4_sampled_config"),
            ("H2_C4_vs_C3", "C3_one_line_ban", "C4_sampled_config"),
            ("H2_C4_vs_C0", "C0_no_skill", "C4_sampled_config"),
            ("H3_C1_vs_C2", "C2_length_control", "C1_devkit"),
            ("H3_C2_vs_C0", "C0_no_skill", "C2_length_control"),
        ]
        stats_out["paired_tests"][model] = {}
        for label, ca, cb in comparisons:
            if ca not in cond_order or cb not in cond_order:
                continue
            da = m_sub[m_sub["condition"] == ca].sort_values("task_id")
            db = m_sub[m_sub["condition"] == cb].sort_values("task_id")
            common = sorted(set(da["task_id"]) & set(db["task_id"]))
            da = da[da["task_id"].isin(common)].sort_values("task_id")
            db = db[db["task_id"].isin(common)].sort_values("task_id")
            if len(common) == 0:
                continue
            res = {}
            for col in ["dhi_visual", "dhi_color", "dhi_layout", "hygiene", "blind_quality"]:
                diff, pval, n_valid = paired_wilcoxon(da[col].to_numpy(), db[col].to_numpy())
                res[col] = {"diff_b_minus_a": diff, "p_value": pval, "n_tasks": n_valid}
            stats_out["paired_tests"][model][label] = res

    # Pooled across models (task x model paired blocks)
    stats_out["pooled_paired_tests"] = {}
    for label, ca, cb in [
        ("H1_C3_vs_C0", "C0_no_skill", "C3_one_line_ban"),
        ("H1_C1_vs_C0", "C0_no_skill", "C1_devkit"),
        ("H2_C4_vs_C1", "C1_devkit", "C4_sampled_config"),
        ("H2_C4_vs_C3", "C3_one_line_ban", "C4_sampled_config"),
        ("H2_C4_vs_C0", "C0_no_skill", "C4_sampled_config"),
        ("H3_C1_vs_C2", "C2_length_control", "C1_devkit"),
        ("H3_C2_vs_C0", "C0_no_skill", "C2_length_control"),
    ]:
        if ca not in cond_order or cb not in cond_order:
            continue
        da = merged_task[merged_task["condition"] == ca].sort_values(["model", "task_id"])
        db = merged_task[merged_task["condition"] == cb].sort_values(["model", "task_id"])
        m_pairs = da.merge(db, on=["model", "task_id"], suffixes=("_a", "_b"))
        if len(m_pairs) == 0:
            continue
        res = {}
        for col in ["dhi_visual", "dhi_color", "dhi_layout", "hygiene", "blind_quality"]:
            diff, pval, n_valid = paired_wilcoxon(m_pairs[f"{col}_a"].to_numpy(), m_pairs[f"{col}_b"].to_numpy())
            res[col] = {"diff_b_minus_a": diff, "p_value": pval, "n_pairs": n_valid}
        stats_out["pooled_paired_tests"][label] = res

    # Displacement transition table: C0 -> C3 and C0 -> C1 matched by (model, task_id, replicate)
    transitions = {}
    for target_cond in ["C3_one_line_ban", "C1_devkit", "C4_sampled_config"]:
        if "C0_no_skill" in cond_order and target_cond in cond_order:
            c0 = df_pages[df_pages["condition"] == "C0_no_skill"][["model", "task_id", "replicate", "palette_family", "font_group", "layout_motif"]]
            ct = df_pages[df_pages["condition"] == target_cond][["model", "task_id", "replicate", "palette_family", "font_group", "layout_motif"]]
            mrg = c0.merge(ct, on=["model", "task_id", "replicate"], suffixes=("_c0", "_ct"))
            pal_ct = pd.crosstab(mrg["palette_family_c0"], mrg["palette_family_ct"]).to_dict()
            lay_ct = pd.crosstab(mrg["layout_motif_c0"], mrg["layout_motif_ct"]).to_dict()
            transitions[f"C0_to_{target_cond}"] = {"palette": pal_ct, "layout": lay_ct, "n_pairs": len(mrg)}
    stats_out["transitions"] = transitions

    # Figure 1: Within-prompt Diversity across Conditions and Models (3 stacked rows for native 10pt legibility)
    fig, axes = plt.subplots(3, 1, figsize=(6.8, 7.2), dpi=300, sharex=True)
    metrics = [("dhi_visual", "Within-Prompt DHI-Visual (Cosine Dist.)"),
               ("dhi_color", "Within-Prompt DHI-Color (CIELCh EMD)"),
               ("dhi_layout", "Within-Prompt DHI-Layout (Tree Edit Dist.)")]
    x = np.arange(len(cond_order))
    width = 0.78 / max(len(models), 1)
    model_colors = ["#1f4e79", "#c55a11", "#2e75b6", "#548235"]
    cond_colors = ["#6c757d", "#8c6d1f", "#d55e00", "#0072b2", "#009e73"]

    for ax, (col, title) in zip(axes, metrics):
        for mi, model in enumerate(models):
            means, yerr_lo, yerr_hi = [], [], []
            for cond in cond_order:
                c = stats_out["condition_cis"][model][cond][col]
                means.append(c["mean"])
                yerr_lo.append(max(0.0, c["mean"] - c["ci_low"]))
                yerr_hi.append(max(0.0, c["ci_high"] - c["mean"]))
            offset = (mi - (len(models) - 1) / 2.0) * width
            ax.bar(x + offset, means, width=width * 0.9, label=model, color=model_colors[mi % len(model_colors)], yerr=[yerr_lo, yerr_hi], capsize=3)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.tick_params(axis="y", labelsize=9.5)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
    axes[-1].set_xticks(x)
    axes[-1].set_xticklabels([cond_labels.get(c, c) for c in cond_order], rotation=12, ha="right", fontsize=9.5)
    axes[0].legend(frameon=False, fontsize=9, ncol=3, loc="upper left")
    fig.tight_layout()
    fig.savefig(scored_dir / "fig1_diversity_by_condition.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 2: Palette Family Shares by Condition (1x3 compact with bottom shared legend)
    fig2, axes2 = plt.subplots(1, len(models), figsize=(7.6, 3.8), dpi=300, sharey=True)
    if len(models) == 1:
        axes2 = [axes2]
    all_palettes = sorted(df_pages["palette_family"].unique())
    pal_cmap = plt.get_cmap("tab10")
    for ax, model in zip(axes2, models):
        sub = df_pages[df_pages["model"] == model]
        ct = pd.crosstab(sub["condition"], sub["palette_family"], normalize="index").reindex(index=cond_order, columns=all_palettes, fill_value=0.0)
        bottom = np.zeros(len(cond_order))
        for pi, pal in enumerate(all_palettes):
            vals = ct[pal].to_numpy()
            ax.bar(np.arange(len(cond_order)), vals, bottom=bottom, label=pal.replace("_", " "), color=pal_cmap(pi % 10))
            bottom += vals
        ax.set_xticks(np.arange(len(cond_order)))
        ax.set_xticklabels([cond_labels.get(c, c) for c in cond_order], rotation=28, ha="right", fontsize=8.5)
        ax.set_title(model, fontsize=9.5, fontweight="bold")
        ax.set_ylim(0, 1.02)
        ax.tick_params(axis="y", labelsize=9)
    axes2[0].set_ylabel("Share of Generated Pages", fontsize=9.5)
    handles, labels = axes2[-1].get_legend_handles_labels()
    fig2.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, frameon=False, fontsize=8.5)
    fig2.tight_layout()
    fig2.savefig(scored_dir / "fig2_default_displacement.png", dpi=300, bbox_inches="tight")
    plt.close(fig2)

    # Figure 3: Vendi Visual Diversity vs Quality (Hygiene / Blinded Quality)
    fig3, ax3 = plt.subplots(figsize=(6.4, 4.3), dpi=300)
    markers = ["o", "s", "^", "D"]
    has_blind = "blind_quality_score" in df_pages.columns
    for mi, model in enumerate(models):
        for ci, cond in enumerate(cond_order):
            key = f"{model}__{cond}"
            if key not in summary:
                continue
            vendi = summary[key]["vendi_visual_all"]
            qual = stats_out["condition_cis"][model][cond]["blind_quality"]["mean"]
            ax3.scatter(vendi, qual, s=75, marker=markers[mi % len(markers)], color=cond_colors[ci % len(cond_colors)],
                        label=f"{model} | {cond_labels.get(cond, cond)}")
    ax3.set_xlabel("Overall Visual Vendi Score (Effective Distinct Designs)")
    ax3.set_ylabel("Mean Blinded Quality (1–5)" if has_blind else "Mean Automated Hygiene (0–1)")
    ax3.set_title("Diversity vs. Quality Tradeoff by Model and Condition", fontsize=10, fontweight="bold")
    ax3.grid(linestyle=":", alpha=0.5)
    ax3.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False, fontsize=7.5)
    fig3.tight_layout()
    fig3.savefig(scored_dir / "fig3_diversity_vs_quality.png", dpi=300, bbox_inches="tight")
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
    print(f"Analysis & 3 figures saved in {scored_dir}")
    return stats_out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scored-dir", required=True)
    parser.add_argument("--blinded-csv", default=None)
    args = parser.parse_args()
    analyze(Path(args.scored_dir), Path(args.blinded_csv) if args.blinded_csv else None)


if __name__ == "__main__":
    main()
