#!/usr/bin/env python3
"""Generate publication-quality Figures 1-4 (including qualitative webpage screenshot grid) in research/outputs/figures/."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "research" / "runs"
COMBINED = RUNS / "track_b_combined"
SCORED = COMBINED / "scored"
OUT_FIGS = ROOT / "research" / "outputs" / "figures"
OUT_FIGS.mkdir(parents=True, exist_ok=True)


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
        "C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def build_qualitative_figure1() -> Path:
    """Create Figure 1: High-res qualitative webpage grid for Morning Brew (Task 1.1)."""
    top_specs = [
        (
            "(a) Gemini C0 Baseline",
            "Warm Cream / Editorial Serif",
            RUNS / "track_b_agy" / "gemini-4-hydrogen-low__inline__C0_no_skill__task1.1__r1" / "shot_1440.png",
            "#78350f",
        ),
        (
            "(b) Gemini C3a Cream Ban",
            "Displaced to Pale Gray",
            RUNS / "track_b_agy" / "gemini-4-hydrogen-low__inline__C3a_narrow_cream_ban__task1.1__r1" / "shot_1440.png",
            "#334155",
        ),
        (
            "(c) Gemini C3b Broad Ban",
            "Displaced to Dark Obsidian",
            RUNS / "track_b_agy" / "gemini-4-hydrogen-low__inline__C3b_broad_neutral_ban__task1.1__r1" / "shot_1440.png",
            "#111827",
        ),
        (
            "(d) Gemini C4a Self-Sample",
            "36/36 Warm Cream Collapse",
            RUNS / "track_b_agy" / "gemini-4-hydrogen-low__inline__C4a_self_sampled__task1.1__r1" / "shot_1440.png",
            "#991b1b",
        ),
        (
            "(e) Gemini C4b Ext-Sample (r1)",
            "Mint Botanical + Interactive Tabs",
            RUNS / "track_b_agy" / "gemini-4-hydrogen-low__inline__C4b_external_sampled__task1.1__r1" / "shot_1440.png",
            "#166534",
        ),
    ]

    bot_specs = [
        (
            "(f) Gemini C4b Ext-Sample (r2)",
            "Obsidian/Amber + Ledger",
            RUNS / "track_b_agy" / "gemini-4-hydrogen-low__inline__C4b_external_sampled__task1.1__r2" / "shot_1440.png",
            "#166534",
        ),
        (
            "(g) Gemini C4b Ext-Sample (r3)",
            "Crimson Swiss 0px + Finder",
            RUNS / "track_b_agy" / "gemini-4-hydrogen-low__inline__C4b_external_sampled__task1.1__r3" / "shot_1440.png",
            "#166534",
        ),
        (
            "(h) Qwen2.5-Coder-3B (C0)",
            "White-on-Gray Contrast Defect",
            RUNS / "track_b_ollama" / "qwen2.5-coder_3b__inline__C0_no_skill__task1.1__r1" / "shot_1440.png",
            "#9a3412",
        ),
        (
            "(i) Llama-3.2-3B (C2 Ctrl)",
            "Stripped Plain HTML Collapse",
            RUNS / "track_b_ollama_llama" / "llama3.2_3b__inline__C2_length_control__task1.1__r1" / "shot_1440.png",
            "#9a3412",
        ),
    ]

    W = 2400
    pad_x = 36
    pad_y = 28
    gap_x = 20
    gap_y = 32
    label_h = 68

    # Row 1: 5 equal thumbnails (1440x900 = 1.6 aspect)
    w1 = (W - 2 * pad_x - 4 * gap_x) // 5
    h1 = int(round(w1 * 900 / 1440))

    # Row 2: 4 equal thumbnails (1440x900 = 1.6 aspect)
    w2 = (W - 2 * pad_x - 3 * gap_x) // 4
    h2 = int(round(w2 * 900 / 1440))

    hdr_h = 44
    row_hdr_h = 34
    H = pad_y + hdr_h + row_hdr_h + (label_h + h1) + gap_y + row_hdr_h + (label_h + h2) + pad_y

    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    f_super = _load_font(26, bold=True)
    f_row = _load_font(22, bold=True)
    f_title_1 = _load_font(20, bold=True)
    f_sub_1 = _load_font(17, bold=False)
    f_title_2 = _load_font(22, bold=True)
    f_sub_2 = _load_font(18, bold=False)

    draw.text(
        (pad_x, pad_y),
        "Qualitative Renderings for Identical Prompt (Task 1.1: 'Morning Brew' Neighborhood Cafe, 1440 x 900)",
        fill=(15, 23, 42),
        font=f_super,
    )

    y_cursor = pad_y + hdr_h
    draw.text(
        (pad_x, y_cursor),
        "Row 1 — Gemini-4-Hydrogen-Low (agy CLI): Negative-Ban Displacement (b–c), Self-Sampling Collapse (d), and External Recovery (e)",
        fill=(30, 41, 59),
        font=f_row,
    )
    y_cursor += row_hdr_h

    def _draw_row(specs, cell_w, cell_h, y_top, f_t, f_s):
        for idx, (title, sub, img_path, accent_hex) in enumerate(specs):
            assert img_path.exists(), f"Missing screenshot: {img_path}"
            x0 = pad_x + idx * (cell_w + gap_x)
            # Header bar strip
            draw.rectangle([x0, y_top, x0 + cell_w, y_top + 4], fill=accent_hex)
            draw.text((x0 + 2, y_top + 10), title, fill=(15, 23, 42), font=f_t)
            draw.text((x0 + 2, y_top + 36), sub, fill=(71, 85, 105), font=f_s)

            im = Image.open(img_path).convert("RGB")
            im_resized = im.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            im_bordered = ImageOps.expand(im_resized, border=2, fill=(148, 163, 184))
            canvas.paste(im_bordered, (x0, y_top + label_h - 2))

    _draw_row(top_specs, w1, h1, y_cursor, f_title_1, f_sub_1)
    y_cursor += label_h + h1 + gap_y

    draw.text(
        (pad_x, y_cursor),
        "Row 2 — Within-Prompt C4b Diversity Across Replicates (f–g) vs. 3B Local Craft Failures Driving Spurious CLIP Distance (h–i)",
        fill=(30, 41, 59),
        font=f_row,
    )
    y_cursor += row_hdr_h
    _draw_row(bot_specs, w2, h2, y_cursor, f_title_2, f_sub_2)

    out_path = OUT_FIGS / "fig1_qualitative_grid.png"
    canvas.save(out_path, dpi=(300, 300))
    print(f"Saved {out_path} ({W}x{H})")
    return out_path


def build_quantitative_figures() -> None:
    """Regenerate Figures 2-4 with clean publication labels (no raw snake_case)."""
    st = json.loads((SCORED / "analysis_stats.json").read_text(encoding="utf-8"))
    df_pages = pd.read_csv(SCORED / "page_metrics.csv")

    cond_order = [
        "C0_no_skill",
        "C2_length_control",
        "C3a_narrow_cream_ban",
        "C3b_broad_neutral_ban",
        "C1_devkit",
        "C4a_self_sampled",
        "C4b_external_sampled",
    ]
    cond_names = {
        "C0_no_skill": "C0 Baseline",
        "C2_length_control": "C2 Length Ctrl",
        "C3a_narrow_cream_ban": "C3a Cream Ban",
        "C3b_broad_neutral_ban": "C3b Broad Ban",
        "C1_devkit": "C1 Anti-Slop",
        "C4a_self_sampled": "C4a Self-Sample",
        "C4b_external_sampled": "C4b Ext-Sample",
    }
    models = ["gemini-4-hydrogen-low", "llama3.2_3b", "qwen2.5-coder_3b"]
    model_names = {
        "gemini-4-hydrogen-low": "Gemini-4-H-Low (agy CLI)",
        "llama3.2_3b": "Llama-3.2-3B (Ollama)",
        "qwen2.5-coder_3b": "Qwen2.5-Coder-3B (Ollama)",
    }

    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"]})

    # Figure 2: Diversity by Condition
    fig, axes = plt.subplots(3, 1, figsize=(8.0, 7.6), dpi=300, sharex=True)
    plot_cols = [
        ("dhi_clip", "Within-Prompt OpenCLIP Cosine Distance (DHI-CLIP)"),
        ("dhi_visual", "Within-Prompt 432-D Perceptual Distance (DHI-432)"),
        ("dhi_color", "Within-Prompt CIELCh Hue EMD (DHI-Color)"),
    ]
    x = np.arange(len(cond_order))
    width = 0.78 / len(models)
    mcols = ["#1f4e79", "#c55a11", "#2e75b6"]
    for ax, (col, title) in zip(axes, plot_cols):
        for mi, m in enumerate(models):
            means = [st["condition_cis"][m][c][col]["mean"] for c in cond_order]
            lo = [max(0.0, st["condition_cis"][m][c][col]["mean"] - st["condition_cis"][m][c][col]["ci_low"]) for c in cond_order]
            hi = [max(0.0, st["condition_cis"][m][c][col]["ci_high"] - st["condition_cis"][m][c][col]["mean"]) for c in cond_order]
            ax.bar(
                x + (mi - (len(models) - 1) / 2.0) * width,
                means,
                width=width * 0.9,
                label=model_names[m],
                color=mcols[mi],
                yerr=[lo, hi],
                capsize=2.5,
                edgecolor="#1e293b",
                linewidth=0.4,
            )
        ax.set_title(title, fontsize=10, fontweight="bold", pad=6)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    axes[-1].set_xticks(x)
    axes[-1].set_xticklabels([cond_names[c] for c in cond_order], rotation=18, ha="right", fontsize=8.8)
    axes[0].set_ylim(0, 0.62)
    h0, l0 = axes[0].get_legend_handles_labels()
    fig.legend(h0, l0, loc="upper center", bbox_to_anchor=(0.5, 1.025), frameon=False, fontsize=8.8, ncol=3)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(OUT_FIGS / "fig2_diversity_by_condition.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 3: Default Displacement Stacked Bars
    prim_pages = df_pages[df_pages["delivery"] == "inline"].copy()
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
    pal_labels = {
        "warm_cream_beige": "Warm Cream",
        "pale_gray_offwhite": "Pale Gray",
        "pure_white_tokenized": "White (Tokenized)",
        "pure_white_plain": "White (Plain Unstyled)",
        "dark_slate_or_obsidian": "Dark Obsidian",
        "indigo_purple_gradient": "Indigo Gradient",
        "tinted_blue_canvas": "Blue Tint",
        "tinted_green_canvas": "Green Tint",
        "tinted_other_canvas": "Other Tint",
    }
    pal_colors = {
        "warm_cream_beige": "#e6d8b5",
        "pale_gray_offwhite": "#d1d5db",
        "pure_white_tokenized": "#ffffff",
        "pure_white_plain": "#cbd5e1",
        "dark_slate_or_obsidian": "#1e293b",
        "indigo_purple_gradient": "#6366f1",
        "tinted_blue_canvas": "#3b82f6",
        "tinted_green_canvas": "#10b981",
        "tinted_other_canvas": "#f59e0b",
    }
    pal_hatches = {"pure_white_plain": "///"}

    fig2, axes2 = plt.subplots(len(models), 1, figsize=(8.2, 7.6), dpi=300, sharex=True)
    for ax2, m in zip(axes2, models):
        bottom = np.zeros(len(cond_order))
        sub_m = prim_pages[prim_pages["model"] == m]
        for pal in pal_order:
            props = [float((sub_m[sub_m["condition"] == c]["palette_family"] == pal).mean()) for c in cond_order]
            ax2.bar(
                x,
                props,
                bottom=bottom,
                width=0.66,
                label=pal_labels[pal],
                color=pal_colors[pal],
                hatch=pal_hatches.get(pal, ""),
                edgecolor="#334155",
                linewidth=0.4,
            )
            bottom += np.array(props)
        ax2.set_title(f"{model_names[m]} — Canvas Palette Share", fontsize=9.8, fontweight="bold")
        ax2.set_ylim(0, 1.02)
        ax2.set_ylabel("Share", fontsize=8.8)
        ax2.grid(axis="y", linestyle=":", alpha=0.4)
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
    axes2[-1].set_xticks(x)
    axes2[-1].set_xticklabels([cond_names[c] for c in cond_order], rotation=18, ha="right", fontsize=8.8)
    handles, labels = axes2[0].get_legend_handles_labels()
    fig2.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.03), ncol=3, frameon=False, fontsize=8.2)
    fig2.tight_layout(rect=[0, 0, 1, 0.93])
    fig2.savefig(OUT_FIGS / "fig3_default_displacement.png", dpi=300, bbox_inches="tight")
    plt.close(fig2)

    # Figure 4: Pareto Frontier Scatter
    fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(8.8, 4.1), dpi=300)
    markers = ["o", "s", "^"]
    ccols = ["#1f77b4", "#ff7f0e", "#2ca02c", "#9467bd", "#8c564b", "#7f7f7f", "#bcbd22"]
    for mi, m in enumerate(models):
        for ci_idx, c in enumerate(cond_order):
            d_val = st["condition_cis"][m][c]["dhi_clip"]["mean"]
            h_val = st["condition_cis"][m][c]["hygiene"]["mean"]
            f_val = st["condition_cis"][m][c]["functional"]["mean"]
            ax3a.scatter(d_val, h_val, marker=markers[mi], color=ccols[ci_idx], s=70, edgecolors="#0f172a", linewidths=0.6)
            ax3b.scatter(d_val, f_val, marker=markers[mi], color=ccols[ci_idx], s=70, edgecolors="#0f172a", linewidths=0.6)

    # Clean callout annotations for key Pareto points
    g_c4b_d = st["condition_cis"]["gemini-4-hydrogen-low"]["C4b_external_sampled"]["dhi_clip"]["mean"]
    g_c4b_h = st["condition_cis"]["gemini-4-hydrogen-low"]["C4b_external_sampled"]["hygiene"]["mean"]
    g_c4b_f = st["condition_cis"]["gemini-4-hydrogen-low"]["C4b_external_sampled"]["functional"]["mean"]
    ax3a.annotate("Gemini + C4b\n(Pareto Frontier)", xy=(g_c4b_d, g_c4b_h), xytext=(g_c4b_d - 0.10, g_c4b_h - 0.065),
                  arrowprops=dict(arrowstyle="->", color="#0f172a", lw=0.8), fontsize=7.8, fontweight="bold")
    ax3b.annotate("Gemini + C4b\n(Func = 0.991)", xy=(g_c4b_d, g_c4b_f), xytext=(g_c4b_d - 0.11, g_c4b_f - 0.095),
                  arrowprops=dict(arrowstyle="->", color="#0f172a", lw=0.8), fontsize=7.8, fontweight="bold")

    for ax, ylab, ttl in [
        (ax3a, "Mean Accessibility Hygiene", "Diversity vs. Accessibility Hygiene"),
        (ax3b, "Mean Functional Interaction Rate", "Diversity vs. Functional Rate"),
    ]:
        ax.set_xlabel("Within-Prompt OpenCLIP Distance (DHI-CLIP)", fontsize=9)
        ax.set_ylabel(ylab, fontsize=9)
        ax.set_title(ttl, fontsize=9.8, fontweight="bold")
        ax.grid(True, linestyle=":", alpha=0.45)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    leg_handles = [
        plt.Line2D([0], [0], marker=markers[mi], color="w", markerfacecolor="#475569", markersize=7, label=model_names[m])
        for mi, m in enumerate(models)
    ] + [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=ccols[ci_idx], markersize=7, label=cond_names[c])
        for ci_idx, c in enumerate(cond_order)
    ]
    fig3.legend(handles=leg_handles, loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=4, frameon=False, fontsize=7.6)
    fig3.tight_layout(rect=[0, 0, 1, 0.87])
    fig3.savefig(OUT_FIGS / "fig4_craft_and_functional.png", dpi=300, bbox_inches="tight")
    plt.close(fig3)
    print(f"Saved quantitative figures to {OUT_FIGS}")


if __name__ == "__main__":
    build_qualitative_figure1()
    build_quantitative_figures()
