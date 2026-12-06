#!/usr/bin/env python3
"""Generate IEEEtran journal LaTeX package (main_ieee.tex, supplementary.tex, supplementary_spec.json) and organize venue bundles."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CONDITIONS = ROOT / "research" / "conditions"
RUNS = ROOT / "research" / "runs"
COMBINED = RUNS / "track_b_combined"
SCORED = COMBINED / "scored"
GROQ_SCORED = RUNS / "track_b_groq_scored" / "scored"
GROQ_MAN = RUNS / "track_b_groq" / "manifest.json"
VLM_SUMMARY_PATH = COMBINED / "human_eval" / "human_eval_summary.json"
VLM_SCORES_PATH = COMBINED / "human_eval" / "human_scores.csv"
FIGURES_SRC = ROOT / "research" / "outputs" / "figures"
LATEX_SRC = ROOT / "research" / "outputs" / "latex"
VENUES = ROOT / "research" / "outputs" / "venues"
IEEE_DIR = VENUES / "ieee"
ARXIV_DIR = VENUES / "arxiv"
WORKSHOP_DIR = VENUES / "workshop_blind"


def _fmt_ci(d: dict, fmt: str = ".3f") -> str:
    if not d or d.get("mean") is None:
        return "--"
    lo = f"{d['ci_low']:{fmt}}".lstrip("0") if 0 < d["ci_low"] < 1 else f"{d['ci_low']:{fmt}}"
    hi = f"{d['ci_high']:{fmt}}".lstrip("0") if 0 < d["ci_high"] < 1 else f"{d['ci_high']:{fmt}}"
    return f"{d['mean']:{fmt}} [{lo}, {hi}]"


def _short_sig(sig: str) -> str:
    pal, fnt, lay = (sig.split("|") + ["", "", ""])[:3]
    p_map = {
        "warm_cream_beige": "Cream",
        "pale_gray_offwhite": "PaleGray",
        "pure_white_tokenized": "WhiteTok",
        "pure_white_plain": "WhitePlain",
        "dark_slate_or_obsidian": "DarkObsid",
        "indigo_purple_gradient": "IndigoGrad",
        "tinted_blue_canvas": "BlueTint",
        "tinted_green_canvas": "GreenTint",
        "tinted_other_canvas": "OtherTint",
    }
    f_map = {
        "default_system_or_inter": "SysSans",
        "serif_editorial": "Serif",
        "geometric_display_sans": "GeomSans",
        "monospace_tech": "Mono",
    }
    l_map = {
        "three_card_row": "3Card",
        "multi_band_stack": "MultiBand",
        "interactive_panel": "Panel",
        "simple_single_column": "1Col",
    }
    return f"{p_map.get(pal, pal)} / {f_map.get(fnt, fnt)} / {l_map.get(lay, lay)}"


def _short_pal(pal: str) -> str:
    return {
        "warm_cream_beige": "Warm Cream",
        "pale_gray_offwhite": "Pale Gray",
        "pure_white_tokenized": "White (Tok)",
        "pure_white_plain": "White (Plain)",
        "dark_slate_or_obsidian": "Dark Obsidian",
        "indigo_purple_gradient": "Indigo Grad",
        "tinted_blue_canvas": "Blue Tint",
        "tinted_green_canvas": "Green Tint",
        "tinted_other_canvas": "Other Tint",
    }.get(pal, pal.replace("_", " "))


def _ascii_box(s: str) -> str:
    return s.replace("–", "--").replace("—", "---").replace("≤", "<=").replace("≥", ">=").strip()


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:12]


def build_ieee_sources() -> tuple[str, str, dict]:
    man_all = pd.DataFrame(json.loads((COMBINED / "manifest_all.json").read_text(encoding="utf-8")))
    pm = pd.read_csv(SCORED / "page_metrics.csv")
    st = json.loads((SCORED / "analysis_stats.json").read_text(encoding="utf-8"))
    sm = json.loads((SCORED / "summary_metrics.json").read_text(encoding="utf-8"))
    itt_map = {(c["model"], c["delivery"], c["condition"]): c for c in st["failures_and_itt"]["cells"]}
    df = man_all.merge(pm[["id", "word_count", "css_var_count", "hygiene_score", "functional_score", "sampled_adherence"]], on="id", how="left")

    g_man = pd.DataFrame(json.loads(GROQ_MAN.read_text(encoding="utf-8")))
    g_pm = pd.read_csv(GROQ_SCORED / "page_metrics.csv")
    g_sm = json.loads((GROQ_SCORED / "summary_metrics.json").read_text(encoding="utf-8"))
    g_st = json.loads((GROQ_SCORED / "analysis_stats.json").read_text(encoding="utf-8"))
    g_df = g_man.merge(g_pm[["id", "word_count", "css_var_count", "hygiene_score", "functional_score"]], on="id", how="left")

    hs_df = pd.read_csv(VLM_SCORES_PATH)
    hs_sum = json.loads(VLM_SUMMARY_PATH.read_text(encoding="utf-8"))

    cond_labels = {
        "C0_no_skill": "C0 Baseline",
        "C2_length_control": "C2 Length Ctrl",
        "C3a_narrow_cream_ban": "C3a Cream Ban",
        "C3b_broad_neutral_ban": "C3b Broad Ban",
        "C1_devkit": "C1 Anti-Slop",
        "C4a_self_sampled": "C4a Self-Sample",
        "C4b_external_sampled": "C4b Ext-Sample",
    }
    model_labels = {
        "gemini-4-hydrogen-low": "Gemini-4-H-Low",
        "qwen2.5-coder_3b": "Qwen2.5-Coder-3B",
        "llama3.2_3b": "Llama-3.2-3B",
    }
    cond_order = [
        "C0_no_skill", "C2_length_control", "C3a_narrow_cream_ban", "C3b_broad_neutral_ban",
        "C1_devkit", "C4a_self_sampled", "C4b_external_sampled",
    ]
    model_order = ["gemini-4-hydrogen-low", "qwen2.5-coder_3b", "llama3.2_3b"]
    ablation_conds = ["C0_no_skill", "C3a_narrow_cream_ban", "C1_devkit", "C4a_self_sampled", "C4b_external_sampled"]

    # Table 1 rows
    t1_rows = []
    for m in model_order:
        for c in cond_order:
            sub = df[(df["model"] == m) & (df["delivery"] == "inline") & (df["condition"] == c)]
            ok_sub = sub[sub["status"] == "ok"]
            itt = itt_map[(m, "inline", c)]
            t1_rows.append(" & ".join([
                model_labels[m], "inline", cond_labels[c],
                f"{itt['n_ok']}/{itt['n_total']}", f"{sub['gate_paused'].mean()*100:.0f}\\%",
                f"{sub['prompt_tokens'].mean():,.0f} / {sub['eval_tokens'].mean():,.0f}",
                f"{ok_sub['html_bytes'].mean():,.0f}", f"{ok_sub['css_var_count'].mean():.1f}",
                f"{itt['functional_itt_mean']:.3f}",
            ]) + " \\\\")
        t1_rows.append("\\midrule")
    for c in ablation_conds:
        sub = df[(df["model"] == "gemini-4-hydrogen-low") & (df["delivery"] == "skill_tree") & (df["condition"] == c)]
        ok_sub = sub[sub["status"] == "ok"]
        itt = itt_map[("gemini-4-hydrogen-low", "skill_tree", c)]
        t1_rows.append(" & ".join([
            "Gemini-4-H-Low", "skill-tree", cond_labels[c],
            f"{itt['n_ok']}/{itt['n_total']}", f"{sub['gate_paused'].mean()*100:.0f}\\%",
            f"{sub['prompt_tokens'].mean():,.0f} / {sub['eval_tokens'].mean():,.0f}",
            f"{ok_sub['html_bytes'].mean():,.0f}", f"{ok_sub['css_var_count'].mean():.1f}",
            f"{itt['functional_itt_mean']:.3f}",
        ]) + " \\\\")
    t1_rows.append("\\midrule")
    for c in ["C0_no_skill", "C1_devkit"]:
        sub = g_df[g_df["condition"] == c]
        ok_sub = sub[sub["status"] == "ok"]
        g_itt = next(x for x in g_st["failures_and_itt"]["cells"] if x["condition"] == c)
        t1_rows.append(" & ".join([
            "GPT-OSS-120B (Sup.)", "inline", cond_labels[c],
            f"{g_itt['n_ok']}/{g_itt['n_total']}", f"{sub['gate_paused'].mean()*100:.0f}\\%",
            f"{ok_sub['prompt_tokens'].mean():,.0f} / {ok_sub['eval_tokens'].mean():,.0f}",
            f"{ok_sub['html_bytes'].mean():,.0f}", f"{ok_sub['css_var_count'].mean():.1f}",
            f"{g_itt['functional_itt_mean']:.3f}",
        ]) + " \\\\")

    # Table 2 rows
    t2_rows = []
    for m in model_order:
        for c in cond_order:
            ci = st["condition_cis"][m][c]
            smc = sm[f"{m}__inline__{c}"]
            itt = itt_map[(m, "inline", c)]
            t2_rows.append(" & ".join([
                model_labels[m], "inline", cond_labels[c],
                f"{smc['vendi_clip_within_prompt_mean']:.2f}",
                _fmt_ci(ci["dhi_clip"], ".3f"), _fmt_ci(ci["dhi_visual"], ".3f"),
                f"{ci['dhi_color']['mean']:.1f}", f"{smc['hygiene_mean']:.3f} ({itt['hygiene_itt_mean']:.3f})",
                f"{smc['functional_mean']:.3f}",
            ]) + " \\\\")
        t2_rows.append("\\midrule")
    for c in ablation_conds:
        smc = sm[f"gemini-4-hydrogen-low__skill_tree__{c}"]
        itt = itt_map[("gemini-4-hydrogen-low", "skill_tree", c)]
        t2_rows.append(" & ".join([
            "Gemini-4-H-Low", "skill-tree", cond_labels[c],
            f"{smc['vendi_clip_within_prompt_mean']:.2f}",
            f"{smc['within_dhi_clip']:.3f} [--]", f"{smc['within_dhi_visual']:.3f} [--]",
            f"{smc['within_dhi_color']:.1f}", f"{smc['hygiene_mean']:.3f} ({itt['hygiene_itt_mean']:.3f})",
            f"{smc['functional_mean']:.3f}",
        ]) + " \\\\")
    t2_rows.append("\\midrule")
    for c in ["C0_no_skill", "C1_devkit"]:
        smc = g_sm[f"openai_gpt-oss-120b__{c}"]
        g_itt = next(x for x in g_st["failures_and_itt"]["cells"] if x["condition"] == c)
        t2_rows.append(" & ".join([
            "GPT-OSS-120B (Sup.)", "inline", cond_labels[c],
            f"{smc['vendi_clip_within_prompt_mean']:.2f}",
            f"{smc['within_dhi_clip']:.3f} [--]", f"{smc['within_dhi_visual']:.3f} [--]",
            f"{smc['within_dhi_color']:.1f}", f"{smc['hygiene_mean']:.3f} ({g_itt['hygiene_itt_mean']:.3f})",
            f"{smc['functional_mean']:.3f}",
        ]) + " \\\\")

    # Table 3 rows
    t3_rows = []
    for m in model_order:
        for c in cond_order:
            smc = sm[f"{m}__inline__{c}"]
            pd_ = smc["palette_dist"]
            sd_ = smc["style_dist"]
            adh = f"{smc['sampled_adherence_mean']:.2f}" if smc.get("sampled_adherence_mean") is not None else "--"
            t3_rows.append(" & ".join([
                model_labels[m], cond_labels[c], f"{smc['n_pages']}", f"{pd_['unique_clusters']}",
                f"{pd_['top1_share']:.2f} ({_short_pal(pd_['top1_label'])})",
                f"{sd_['top1_share']:.2f} ({_short_sig(sd_['top1_label'])})",
                f"{max(0.0, float(pd_['entropy'])):.2f}", f"{pd_['hhi']:.2f}", adh,
            ]) + " \\\\")
        t3_rows.append("\\midrule")
    g0 = g_sm["openai_gpt-oss-120b__C0_no_skill"]
    t3_rows.append(" & ".join([
        "GPT-OSS-120B (Sup.)", "C0 Baseline", f"{g0['n_pages']}", f"{g0['palette_dist']['unique_clusters']}",
        f"{g0['palette_dist']['top1_share']:.2f} ({_short_pal(g0['palette_dist']['top1_label'])})",
        f"{g0['style_dist']['top1_share']:.2f} ({_short_sig(g0['style_dist']['top1_label'])})",
        f"{max(0.0, float(g0['palette_dist']['entropy'])):.2f}", f"{g0['palette_dist']['hhi']:.2f}", "--",
    ]) + " \\\\")

    # Table 4 rows (wide 2-column IEEE table*)
    hyp_labels = {
        "H1a_C3a_vs_C0": "H1a: C3a vs. C0",
        "H1b_C3b_vs_C0": "H1b: C3b vs. C0",
        "H1c_C3b_vs_C3a": "H1c: C3b vs. C3a",
        "H1d_C1_vs_C0": "H1d: C1 vs. C0",
        "H2a_C4a_vs_C1": "H2a: C4a vs. C1",
        "H2b_C4b_vs_C1": "H2b: C4b vs. C1",
        "H2c_C4b_vs_C4a": "H2c: C4b vs. C4a",
        "H2d_C4b_vs_C0": "H2d: C4b vs. C0",
        "H3a_C1_vs_C2": "H3a: C1 vs. C2",
        "H3b_C2_vs_C0": "H3b: C2 vs. C0",
    }

    def _fmt_holm(r: dict, fmt: str = ".3f") -> str:
        return f"{r['diff_b_minus_a']:+{fmt}} ({r['p_value']:.3f} / {r['p_holm']:.3f})"

    def _fmt_tost(r: dict) -> str:
        t = r.get("tost") or {}
        eq = "Eq" if t.get("equivalent") else "NE"
        return f"{r['diff_b_minus_a']:+.3f} ({r['p_holm']:.3f}, {eq} $p$={t.get('p_tost', 1.0):.3f})"

    t4_pool = []
    for hkey, hname in hyp_labels.items():
        pr = st["pooled_paired_tests"][hkey]
        t4_pool.append(" & ".join([
            hname, _fmt_holm(pr["dhi_clip"]), _fmt_holm(pr["wp_vendi_clip"]),
            _fmt_holm(pr["dhi_visual"]), _fmt_tost(pr["hygiene"]), _fmt_tost(pr["functional"]),
        ]) + " \\\\")

    t4_gem = []
    for hkey in ["H1a_C3a_vs_C0", "H1b_C3b_vs_C0", "H2a_C4a_vs_C1", "H2b_C4b_vs_C1", "H2c_C4b_vs_C4a", "H2d_C4b_vs_C0"]:
        mr = st["paired_tests"]["gemini-4-hydrogen-low"][hkey]
        t4_gem.append(" & ".join([
            hyp_labels[hkey], _fmt_holm(mr["dhi_clip"]), _fmt_holm(mr["wp_vendi_clip"]),
            _fmt_holm(mr["dhi_visual"]), _fmt_tost(mr["hygiene"]), _fmt_tost(mr["functional"]),
        ]) + " \\\\")

    # Table 5 rows
    t5_rows = []
    for m in model_order:
        for c in cond_order:
            sub = hs_df[(hs_df["model"] == m) & (hs_df["delivery"] == "inline") & (hs_df["condition"] == c)]
            t5_rows.append(" & ".join([
                model_labels[m], "inline", cond_labels[c], f"{len(sub)}",
                f"{sub['human_visual_quality'].mean():.2f}", f"{sub['human_task_fulfillment'].mean():.2f}",
                f"{sub['human_creativity'].mean():.2f}",
            ]) + " \\\\")
        t5_rows.append("\\midrule")
    for c in ablation_conds:
        sub = hs_df[(hs_df["model"] == "gemini-4-hydrogen-low") & (hs_df["delivery"] == "skill_tree") & (hs_df["condition"] == c)]
        t5_rows.append(" & ".join([
            "Gemini-4-H-Low", "skill-tree", cond_labels[c], f"{len(sub)}",
            f"{sub['human_visual_quality'].mean():.2f}", f"{sub['human_task_fulfillment'].mean():.2f}",
            f"{sub['human_creativity'].mean():.2f}",
        ]) + " \\\\")

    # Table 6 rows
    t6_rows = []
    dim_names = {
        "visual_hierarchy": "ICC Visual Hierarchy",
        "typography_contrast": "ICC Typography \\& Contrast",
        "domain_fit": "ICC Domain \\& Audience Fit",
        "task_fulfillment": "ICC Task Fulfillment",
        "perceived_creativity": "ICC Perceived Originality",
    }
    for dk, dl in dim_names.items():
        iv = hs_sum["icc"][dk]
        t6_rows.append(" & ".join([
            "VLM Reliability (3 judges)", dl, f"{iv['n_items']}",
            f"ICC(2,1)={iv['icc_2_1']:.3f}", f"ICC(2,$k$)={iv['icc_2_k']:.3f}",
        ]) + " \\\\")
    t6_rows.append("\\midrule")
    pv_names = {
        "dhi_visual": "$\\text{DHI}_{432}$ vs. VLM Dissim.",
        "dhi_clip": "$\\text{DHI}_{\\text{CLIP}}$ vs. VLM Dissim.",
        "dhi_color": "$\\text{DHI}_{\\text{Color}}$ vs. VLM Dissim.",
        "dhi_layout": "$\\text{DHI}_{\\text{Layout}}$ vs. VLM Dissim.",
    }
    for pk, pl in pv_names.items():
        pv = hs_sum["pairwise_validation"][pk]
        pstr = "$p < .001$" if pv["p_value"] < 0.001 else f"$p = {pv['p_value']:.4f}$"
        t6_rows.append(" & ".join([
            "Pairwise Validation", pl, f"{pv['n']}", f"$\\rho = {pv['spearman_rho']:.3f}$", pstr,
        ]) + " \\\\")
    t6_rows.append("\\midrule")
    for ck, cl in [("palette_family", "Classifier: Canvas Palette Family"), ("layout_motif", "Classifier: DOM Layout Motif")]:
        cv = hs_sum["classifier_validation"][ck]
        t6_rows.append(" & ".join([
            "Classifier Audit", cl, f"{cv['n']}", f"Acc={cv['accuracy']*100:.1f}\\%", f"$\\kappa = {cv['cohen_kappa']:.3f}$",
        ]) + " \\\\")
    t6_rows.append("\\midrule")
    for hkey in ["H1b_C3b_vs_C0", "H1d_C1_vs_C0", "H2b_C4b_vs_C1", "H2c_C4b_vs_C4a", "H3a_C1_vs_C2"]:
        hv = st["pooled_paired_tests"][hkey]["human_visual"]
        ht = st["pooled_paired_tests"][hkey]["human_task"]
        t6_rows.append(" & ".join([
            "VLM Judge TOST ($\\pm 0.5$)", hyp_labels[hkey], f"{hv['n_valid']}",
            f"Vis {hv['diff_b_minus_a']:+.2f} ($p={hv['tost']['p_tost']:.3f}$)",
            f"Task {ht['diff_b_minus_a']:+.2f} ($p={ht['tost']['p_tost']:.3f}$)",
        ]) + " \\\\")

    main_ieee_tex = rf"""% Compile with: pdflatex main_ieee && bibtex main_ieee && pdflatex main_ieee && pdflatex main_ieee
\documentclass[letterpaper,journal]{{IEEEtran}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{amsmath,amsfonts,amssymb}}
\usepackage{{array}}
\usepackage{{textcomp}}
\usepackage{{stfloats}}
\usepackage{{cite}}
\usepackage{{booktabs}}
\usepackage{{graphicx}}
\PassOptionsToPackage{{hyphens}}{{url}}
\usepackage{{url}}
\usepackage[hidelinks]{{hyperref}}
\hyphenation{{op-tical net-works semi-conduc-tor IEEE-Xplore}}

\newsavebox{{\tblfitbox}}
\newcommand{{\fitwidthtable}}[1]{{%
  \sbox{{\tblfitbox}}{{#1}}%
  \ifdim\wd\tblfitbox>\textwidth
    \resizebox{{\textwidth}}{{!}}{{\usebox{{\tblfitbox}}}}%
  \else
    \usebox{{\tblfitbox}}%
  \fi
}}

\begin{{document}}

\title{{Default Displacement and Sampling Control Under Agent Design Skills: A Case Study Comparing a Commercial Agent Harness With Small Open-Weight Models}}

\author{{Subash Bhatta%
\thanks{{S.~Bhatta is an independent researcher. Experiment scripts, frozen skills, and evaluation data are available at \url{{https://github.com/bhattasubash/research-paper}}.}}}}

\markboth{{Manuscript Submitted for Review}}{{Bhatta: Default Displacement and Sampling Control Under Agent Design Skills}}

\maketitle

\begin{{abstract}}
Language models produce functioning single-file webpages yet converge onto narrow default aesthetics. Whether markdown agent skills broaden output distributions or shunt generations onto fallback defaults remains untested. We present an empirical case study comparing a commercial coding agent harness (Gemini-4-Hydrogen-Low via the Antigravity CLI) against two small open-weight models (Qwen2.5-Coder-3B and Llama-3.2-3B via bare Ollama API) across seven inline skill arms, 12 Design Theater tasks, and three replicates (876 scheduled runs including a 120-run Gemini skill-tree ablation, yielding 860 valid pages), supplemented by 38 bare-API GPT-OSS-120B reference runs and blinded multi-provider evaluation by three frontier vision-language judges (Sonnet 5.5, Gemini Neon, and ChatGPT 6 across 156 screens, 60 visual pairs, and 60 classifier audits; $\text{{ICC}}(2,1) = 0.77\text{{--}}0.91$). Banning warm cream on Gemini (C3a) cut cream from 66.7\% to 0\% but displaced 61.1\% of renders into pale gray without increasing within-prompt OpenCLIP diversity ($p_{{\text{{Holm}}}} = 1.00$). Broadening the ban to neutral off-whites (C3b) shifted 61.1\% into dark obsidian and 33.3\% into tokenized white ($H = 0.83$; validated at 83.3\% palette agreement, $\kappa = 0.778$). Self-estimated Verbalized Sampling (C4a) collapsed all 36 inline and 24 ablation Gemini runs onto warm cream ($H = 0.00$). Only externally seeded sampling from 19,825 WCAG-filtered configurations (C4b) lifted Gemini OpenCLIP diversity ($+0.187$ over C1, Vendi $+0.464$, $p_{{\text{{Holm}}}} = .005$) and pooled Vendi diversity ($+0.189$, $p_{{\text{{Holm}}}} = .025$) while preserving VLM-judged visual craft and task fulfillment equivalence ($\pm 0.5$, $p_{{\text{{TOST}}}} \le .014$; unchanged under leave-one-judge-out checks).
\end{{abstract}}

\begin{{IEEEkeywords}}
Agent skills, LLM web design, default displacement, external configuration sampling, VLM-as-a-judge.
\end{{IEEEkeywords}}

\section{{Introduction}}
\IEEEPARstart{{G}}{{enerative}} coding agents turn short natural-language prompts into complete single-file webpages within seconds, yet empirical audits consistently find severe visual homogenization across color palettes, hero structures, and typography~\cite{{imteyaz2026designtheater,rusia2026creativity,shin2026homogenization}}. To curb repetitive clich\'es such as indigo SaaS gradients or uniform three-card rows, practitioners increasingly attach markdown instruction files (\texttt{{SKILL.md}} or \texttt{{DESIGN.md}}) to coding workspaces~\cite{{wei2026designspecs}}. Most skill benchmarks, however, evaluate functional unit-test pass rates in containerized codebases rather than rendered visual variety~\cite{{han2026sweskills,li2026skillsbench,yang2026signalnoise}}. In the only large audit reporting open-skill image diversity, Ying et al.~\cite{{ying2026openskilleval}} showed that community web skills altered within-group Vendi diversity by under $0.02$, while heavier constraint lists compressed diversity on slides and posters.

Three causal questions explain why design skills often disappoint in practice. First, when an instruction bans a visible default, does the conditional output distribution actually widen, or does probability mass simply migrate to the next high-probability fallback---a mechanism we term \textbf{{default displacement}}---and how does widening ban scope reshape that migration? Second, recent two-stage systems lift visual variety using mined attribute samplers~\cite{{triaridis2026minesample}} or external softmax selection over candidate themes~\cite{{zhang2026vibedesign}}, yet we still do not know whether single-file self-sampling reproduces those gains or suffers second-order collapse when embedded inside a \texttt{{SKILL.md}} rule. Third, following Yang and Fan's~\cite{{yang2026signalnoise}} demonstration that equal-length irrelevant text shifts small-model accuracy, how strongly do instruction length and mounted workspace directories alter rendered webpage aesthetics?

To answer these questions rigorously while respecting platform constraints, we conduct a pre-specified \textbf{{case study comparing a commercial coding agent harness}} (Gemini-4-Hydrogen-Low inside the Antigravity CLI) against \textbf{{two small open-weight models}} (Qwen2.5-Coder-3B and Llama-3.2-3B via bare Ollama API), augmented by a 120-run inline-versus-skill-tree delivery ablation and 38 bare-API GPT-OSS-120B reference runs. We test three confirmatory hypothesis families: \textbf{{H1a--d}} test whether narrow (C3a) and broad (C3b) negative bans plus an anti-slop scaffold (C1) displace palette modes without lifting within-prompt CLIP diversity; \textbf{{H2a--d}} test whether an externally seeded 19,825-state WCAG-filtered sampler (C4b) outperforms self-estimated Verbalized Sampling (C4a), C1, and C0 while remaining statistically equivalent on hygiene and functionality ($\pm 0.05$ margin); and \textbf{{H3a--b}} test whether a byte-matched irrelevant PostgreSQL control (C2) separates length dilution from semantic instruction effects. Fig.~\ref{{fig:qualitative}} previews the visual contrast across conditions on a single caf\'e prompt.

\begin{{figure*}}[!t]
  \centering
  \includegraphics[width=\textwidth]{{figures/fig1_qualitative_grid.png}}
  \caption{{Qualitative renderings across experimental arms and model scales on Task 1.1 (`Morning Brew', $1440 \times 900$). Row 1 shows Gemini-4-Hydrogen-Low displacing Warm Cream (a) into Pale Gray under C3a (b) and Dark Obsidian under C3b (c), collapsing back into Warm Cream under self-sampling C4a (d), and unlocking Mint Botanical tonal surfaces with an interactive pairing widget under external sampling C4b (e). Row 2 shows distinct C4b structural replicates (f--g) contrasted with 3B local contrast defects (h) and stripped unstyled HTML collapse (i).}}
  \label{{fig:qualitative}}
\end{{figure*}}

\section{{Related Work}}
\subsection{{Visual Homogenization in Generative Web Design}}
Web aesthetic convergence began well before modern language models. Analyzing website screenshots from 2003 to 2019 alongside practitioner interviews, Goree et al.~\cite{{goree2021investigating}} documented a 30\% drop in spatial layout distances after responsive CSS frameworks spread, rising to 43\% across 2010--2019. Generative UI workflows sharpen this convergence. Reviewing six vibe-coding environments against 63 studies, Shin et al.~\cite{{shin2026homogenization}} cataloged seven homogenization harms---including Western editorial fixation and first-draft satisficing---driven by low-friction prompting. Quantitative benchmarks corroborate that picture: Imteyaz et al.~\cite{{imteyaz2026designtheater}} found across 24 Design Theater prompts that roughly 25\% of articulated design plans go unimplemented and visual/layout distances remain tightly clustered (432-D visual distance $0.119\text{{--}}0.151$; Zhang--Shasha DOM tree edit distance $0.181\text{{--}}0.211$). On Design Creativity Bench, Rusia et al.~\cite{{rusia2026creativity}} likewise reported that 15 frontier models lagged human design baselines in originality ($0.592$ vs.\ $0.764$) and creative range ($0.581$ vs.\ $0.902$) despite exceeding 90\% task appropriateness.

\subsection{{Agent Skills, Negative Constraints, and Length Controls}}
Repository mining reveals rapid uptake of persistent agent design specs---Wei and Maalej~\cite{{wei2026designspecs}} indexed 36,906 valid token-bearing \texttt{{DESIGN.md}} files across 15,794 GitHub repositories---yet controlled runtime evaluations show uneven compliance. On 84 terminal tasks in SkillsBench, Li et al.~\cite{{li2026skillsbench}} found curated skills improved pass rates by 16.2 percentage points ($+4.5$ in software engineering), whereas verbose manual-length documents slightly reduced accuracy ($-2.9$ points), prompting their call for length-matched irrelevant controls. Across 98 software-engineering repository skills, Han et al.~\cite{{han2026sweskills}} classified 93.9\% as statistically ineffective. Introducing a $\pm 5\%$ byte-matched irrelevant control across 1,000 Web-Bench tasks, Yang and Fan~\cite{{yang2026signalnoise}} showed that prompt-length distraction explained most degradation on verbose skills, without measuring rendered webpage aesthetics. Auditing 30 open skills over 677 tasks, Ying et al.~\cite{{ying2026openskilleval}} observed that passive skills were ignored in 52\% of default runs and constraint-heavy front-end skills moved Vendi Score~\cite{{friedman2023vendi}} by less than $0.02$ while shrinking variety by $0.46$ to $3.07$ on slides and posters.

\subsection{{Test-Time Configuration Sampling}}
Zhang et al.~\cite{{zhang2026verbalized}} introduced Verbalized Sampling, prompting models to emit candidate options with subjective typicality probabilities before selecting low-probability tails (yielding $1.6\times$ to $2.1\times$ creative text gains). Two 2026 studies adapted decoupled selection to UI generation: Triaridis et al.~\cite{{triaridis2026minesample}} mined WebSight and Design2Code attributes to raise GPT-5.5 screenshot Vendi diversity from $2.446$ to $4.116$ on static pages (while explicitly omitting usability and functionality checks), and Zhang et al.~\cite{{zhang2026vibedesign}} paired multi-theme proposal passes with external softmax selection ($\tau = 2.0$) to raise explored UI themes from $1.00$ to $2.87$. Neither study tests whether in-context Verbalized Sampling inside a single \texttt{{SKILL.md}} preserves diversity under a style-aligned agent harness, nor compares self-sampling against an externally seeded WCAG-filtered sampler, negative bans, and a byte-matched irrelevant control with full craft equivalence testing.

\section{{Methodology}}
\subsection{{Experimental Matrix, Harness Scope, and Bare-API Reference}}
Our confirmatory design crosses $3$ model pairings $\times$ $7$ inline skill arms $\times$ $12$ stratified tasks $\times$ $3$ replicates ($N = 756$), plus a 120-run delivery ablation on Gemini-4-Hydrogen-Low ($5$ conditions $\times$ $12$ tasks $\times$ $2$ replicates with skills mounted under \texttt{{.agents/skills/}} alongside local \texttt{{database}}, \texttt{{references}}, and \texttt{{scripts}} subdirectories). The three complete arms span one commercial coding agent harness---Gemini-4-Hydrogen-Low invoked via Antigravity (\texttt{{agy}}) CLI---and two bare-API local open-weight models---Qwen2.5-Coder-3B and Llama-3.2-3B invoked via Ollama (\texttt{{/api/chat}} with 8,192 context tokens, 3,072 max output tokens, temperature $0.7$, and deterministic CRC32 seeds; Table~\ref{{tab:ops}}). All 12 prompts come verbatim from Design Theater~\cite{{imteyaz2026designtheater}}, balanced evenly across four tasks per complexity tier: Tier 1 Structural (\texttt{{task1.1}} Morning Brew caf\'e, \texttt{{task1.2}} EduPath learning, \texttt{{task1.4}} Riverside University, \texttt{{task1.6}} Wanderlust travel), Tier 2 Styling (\texttt{{task2.1}} Essence jewelry, \texttt{{task2.3}} RebelRoots food, \texttt{{task2.6}} MedTech clinical AI, \texttt{{task2.7}} PixelCraft agency), and Tier 3 Functional (\texttt{{task3.1}} Bella Vista dining, \texttt{{task3.2}} CodeCraft docs, \texttt{{task3.5}} ProjectMaster SaaS, \texttt{{task3.8}} AutoHub marketplace).

\begin{{table*}}[!t]
  \centering
  \caption{{Operational Summary, Completion Rates, Token Overhead, CSS Tokenization, and ITT Functional Scores}}
  \label{{tab:ops}}
  \scriptsize
  \setlength{{\tabcolsep}}{{4pt}}
  \fitwidthtable{{\begin{{tabular}}{{@{{}}lllrrcrrr@{{}}}}
    \toprule
    Model & Deliv & Condition & Valid & Gate & In / Out Tok & Bytes & Vars & Func ITT \\
    \midrule
    {chr(10).join("    " + r for r in t1_rows)}
    \bottomrule
  \end{{tabular}}}}
  \par\vspace{{3pt}}\noindent\parbox{{\textwidth}}{{\raggedright\footnotesize\textit{{Note.}} Primary confirmatory sample spans 876 scheduled runs (860 valid); Func ITT assigns $0.0$ to no-HTML/error runs; GPT-OSS-120B (Sup.) reports unbalanced Groq API runs.}}
\end{{table*}}

Because Antigravity CLI injects an internal agent wrapper averaging 22,327--24,513 input tokens in inline mode (versus 302--3,304 on bare Ollama calls) and does not expose temperature or seed, all cross-model inferences compare \textbf{{model-plus-harness pairings}} rather than isolated weights. To check baseline behavior on a larger open-weight model via a bare API, we added an exploratory Groq supplement using GPT-OSS-120B (low reasoning effort, temperature $0.7$). Free-tier Groq quotas (200,000 tokens/day and an 8,000 tokens/request cap) halted collection after 41 attempted runs: 36/36 C0 baselines and 2/5 C1 runs succeeded, while three C1 multi-turn retries triggered HTTP 413 payload limits on \texttt{{task1.1}}. We analyze the balanced 876-run matrix separately from the 38-page bare-API 120B reference.

\subsection{{Frozen Conditions and the 19,825-State Configuration Sampler}}
Every arm requested a self-contained single-file webpage (\texttt{{index.html}}, inline CSS/JS, zero external CDN URLs or remote assets). Whenever a model paused at an approval gate or omitted HTML on Turn 1, the experiment runner sent one fixed autonomous continuation prompt. Seven conditions were frozen before data collection (full verbatim payloads appear in Section~S1 of the Supplementary Material):
\begin{{itemize}}
  \item \textbf{{C0 Baseline:}} No skill instructions.
  \item \textbf{{C1 Anti-Slop:}} Curated 6,157-byte skill forbidding indigo SaaS gradients, default system fonts, clich\'e bento rows, and untokenized colors while requiring \texttt{{:root}} CSS variables.
  \item \textbf{{C2 Length Ctrl:}} Irrelevant 6,064-byte PostgreSQL WAL maintenance guide ($-1.51\%$ byte delta vs.\ C1, zero web rules).
  \item \textbf{{C3a Cream Ban:}} Narrow 289-byte rule banning warm cream/beige backgrounds (\texttt{{\#faf6f0}}, \texttt{{\#f6f4ef}}, \texttt{{\#f5f5dc}}, \texttt{{\#faf7f2}}).
  \item \textbf{{C3b Broad Ban:}} Broader 320-byte rule banning warm cream, beige, and pale off-white/light-gray backgrounds (including \texttt{{\#f4f4f9}}, \texttt{{\#f7f7f7}}, and \texttt{{\#f2f2f2}}).
  \item \textbf{{C4a Self-Sample:}} In-context Verbalized Sampling directing the LLM to propose five 6-axis designs with subjective typicality probabilities summing to $1.00$ and implement one with $p \le 0.15$.
  \item \textbf{{C4b Ext-Sample:}} External deterministic PRNG selecting one configuration uniformly from \textbf{{19,825 valid combinations}} across 10 palettes, 5 typography stacks, 5 hero compositions, 5 section rhythms, 4 corner geometries, and 5 signature interactive widgets after filtering pairs below WCAG 2.1 contrast $4.5:1$ (Supplementary Material Section~S2). Automated checks verify adherence in $[0, 1]$ to assigned hexes, heading fonts, and radii.
\end{{itemize}}

\subsection{{Browser Probing, Diversity Metrics, and Statistical Tests}}
All generated pages rendered in headless Chromium CDP sessions (25\,s timeout, native dialogs stubbed) at $1440 \times 900$, $1200 \times 1200$, and $390 \times 844$, probing 860/860 valid core runs and 38/38 Groq runs cleanly. We track two operational craft scores in $[0, 1]$: \textbf{{Accessibility Hygiene}} (7 checks covering WCAG $\ge 4.5:1$ contrast, desktop/mobile overflow, semantic landmarks, and visible \texttt{{<h1>}}) and \textbf{{Functional Interaction}} (automated clicking of up to 6 interactive controls such as tabs, filters, drawers, and forms while verifying DOM mutations and zero runtime JavaScript errors).

Pre-specified primary diversity outcomes measure strictly \textbf{{within-prompt replicate variation}} (3 replicates inline; 2 in ablation) over $1440 \times 900$ screenshots: (1) $\text{{DHI}}_{{\text{{CLIP}}}}$, mean pairwise cosine distance of L2-normalized OpenCLIP ViT-B-32 embeddings, and (2) $\text{{Vendi}}_{{\text{{CLIP}}}}$, per-task Vendi Score~\cite{{friedman2023vendi}} over those embeddings. Secondary outcomes comprise 432-D perceptual LAB/edge distance ($\text{{DHI}}_{{432}}$, validated against OpenCLIP across $n = 2,447$ within-prompt pairs: Spearman $\rho = 0.365$, $p = 5.93 \times 10^{{-78}}$), circular CIELCh hue Earth Mover's Distance ($\text{{DHI}}_{{\text{{Color}}}}$), normalized Zhang--Shasha DOM tree edit distance~\cite{{zhang1989simple}} ($\text{{DHI}}_{{\text{{Layout}}}}$), and categorical aesthetic clustering (canvas palette family, heading font group, Shannon entropy $H$, and Herfindahl index $\text{{HHI}}$). Hypothesis testing uses task-clustered two-sided paired Wilcoxon signed-rank tests ($n = 12$ tasks/model; $n = 36$ pooled) with Holm--Bonferroni familywise control ($p_{{\text{{Holm}}}}$), rank-biserial effect sizes ($r_{{\text{{rb}}}}$), TOST paired equivalence tests ($\pm 0.05$ automated craft; $\pm 0.5$ on 1--5 VLM scales), exchangeable task-clustered GEE alongside cross-classified MixedLM models, and zero-imputed intention-to-treat (ITT) failure sensitivity analyses. Unit tests verify all metrics, sampler bounds, TOST, ITT, and evaluator tooling (12/12 passing).

\subsection{{Blinded Multi-Provider VLM Judge Protocol and Ethics Exemption}}
To avoid single-judge bias without recruiting human subjects, three independent frontier vision-language models from separate providers---Anthropic \textbf{{Sonnet 5.5}}, Google \textbf{{Gemini Neon}}, and OpenAI \textbf{{ChatGPT 6}}---evaluated anonymized offline HTML packets with private blind keys stored offline. Each judge independently rated three blinded modules in shuffled order with zero visibility into model identity, delivery mode, condition, or peer judge scores: \textbf{{Part A}} (156 single pages, 6 per cell across all 26 model-delivery-condition groups, scored 1--5 on Visual Hierarchy, Typography/Contrast, Domain Fit, Task Fulfillment, and Perceived Originality; Supplementary Material Section~S3), \textbf{{Part B}} (60 stratified same-task pairs scored 1--5 on visual similarity), and \textbf{{Part C}} (60 pages classified into palette family and layout structure to audit automated heuristics). Because all evaluators were commercial AI models operating solely on synthetic webpages, human-subjects IRB review, participant recruitment, and compensation do not apply; validating these VLM judgments against human UX practitioners remains an explicit direction for future work.

\section{{Results}}
\subsection{{Completion, Failure Analysis (ITT), Functional Probing, and Token Overhead}}
Of 876 scheduled Track B runs, 860 yielded valid webpages (98.2\%): 252/252 inline and 120/120 skill-tree runs on Gemini-4-Hydrogen-Low, 252/252 on Llama-3.2-3B, and 236/252 (93.7\%) on Qwen2.5-Coder-3B. Qwen's 16 missing-HTML failures (0--4 per condition) showed no association with skill arm relative to C0 (Fisher exact $p \ge .614$). Interactive functionality cleanly separated model tiers (Table~\ref{{tab:ops}}): Gemini scored $0.986\text{{--}}1.000$ across all arms, GPT-OSS-120B reached $0.875$ in C0, and both 3B local models trailed substantially ($0.626\text{{--}}0.706$ per-protocol and $0.574\text{{--}}0.667$ ITT on Qwen; $0.667\text{{--}}0.731$ on Llama; GEE $p < .0001$ vs.\ Gemini). Approval-gate pauses stayed at 0\% across all Gemini inline runs (4\% once in C0 skill-tree) but surged to 28\%--56\% for the 3B models under verbose C1 and C2 instructions.

\subsection{{H1: Narrow Versus Broad Bans Drive Model-Specific Default Displacement}}
Across the pooled three-model inline corpus ($n = 36$ task clusters), neither the narrow cream ban (C3a vs.\ C0: $\text{{DHI}}_{{\text{{CLIP}}}} +0.001$, $p_{{\text{{Holm}}}} = 1.000$) nor the broader neutral ban (C3b vs.\ C0: $-0.001$, $p_{{\text{{Holm}}}} = 1.000$) lifted within-prompt diversity (Tables~\ref{{tab:div}} and \ref{{tab:contrasts}}; Fig.~\ref{{fig:div}}). Craft stayed statistically equivalent on hygiene (C3a vs.\ C0 $p_{{\text{{TOST}}}} = .035$; C3b vs.\ C3a $p_{{\text{{TOST}}}} = .005$) and functional interaction (C3b vs.\ C0 $p_{{\text{{TOST}}}} = .036$). Palette distributions explain why bans failed to broaden variety (Fig.~\ref{{fig:pal}}, Table~\ref{{tab:conc}}): on Gemini, C0 clustered in Warm Cream (24/36, 66.7\%, $H = 1.00$). Removing cream under C3a drove Warm Cream to 0/36 while pushing \textbf{{61.1\% (22/36) directly into Pale Gray}}. Escalating to C3b eliminated Pale Gray (0/36) as well, shunting \textbf{{61.1\% (22/36) into Dark Obsidian and 33.3\% (12/36) into White (Tokenized)}} and compressing palette entropy to $H = 0.83$ ($\text{{HHI}} = 0.49$).

The bare-API open-weight models exhibited a different baseline prior: C0 runs on Qwen2.5-Coder-3B (30/33 = 90.9\%), Llama-3.2-3B (30/36 = 83.3\%), and GPT-OSS-120B (21/36 = 58.3\%, alongside 86.1\% system sans and 80.6\% three-card rows) anchored in Pale Gray rather than Warm Cream. Because Qwen lacked Gemini's warm editorial prior, C3a shifted Qwen partly toward Warm Cream (14/33, lifting $\text{{DHI}}_{{\text{{Color}}}} +19.57$, $p_{{\text{{Holm}}}} = .044$). Curated C1 boosted Gemini's CSS custom properties ($25.4$ vs.\ $16.3$) and pooled hygiene ($+0.062$, $p_{{\text{{Holm}}}} = .027$) without improving OpenCLIP diversity ($+0.015$, $p_{{\text{{Holm}}}} = 1.000$).

\begin{{table*}}[!t]
  \centering
  \caption{{Within-Prompt Diversity, Accessibility Hygiene, and Functional Craft Across Experimental Arms}}
  \label{{tab:div}}
  \scriptsize
  \setlength{{\tabcolsep}}{{3.5pt}}
  \fitwidthtable{{\begin{{tabular}}{{@{{}}lllcccccc@{{}}}}
    \toprule
    Model & Deliv & Condition & Vendi & $\text{{DHI}}_{{\text{{CLIP}}}}$ [95\% CI] & $\text{{DHI}}_{{432}}$ [95\% CI] & Color & Hygiene (ITT) & Func \\
    \midrule
    {chr(10).join("    " + r for r in t2_rows)}
    \bottomrule
  \end{{tabular}}}}
  \par\vspace{{3pt}}\noindent\parbox{{\textwidth}}{{\raggedright\footnotesize\textit{{Note.}} Primary inline 95\% CIs use 2,000 task-cluster bootstrap resamples; Hygiene (ITT) reports per-protocol (zero-imputed ITT).}}
\end{{table*}}

\begin{{figure*}}[!t]
  \centering
  \includegraphics[width=0.60\textwidth]{{figures/fig2_diversity_by_condition.png}}
  \caption{{Within-prompt OpenCLIP cosine distance, 432-D perceptual distance, and CIELCh color distance across conditions. Bars show task-clustered inline means across 12 Design Theater prompts with 95\% bootstrap confidence intervals.}}
  \label{{fig:div}}
\end{{figure*}}

\begin{{figure*}}[!t]
  \centering
  \includegraphics[width=0.60\textwidth]{{figures/fig3_default_displacement.png}}
  \caption{{Rendered canvas palette family proportions expose condition-driven default displacement across models. Gemini shifts Warm Cream (C0) $\rightarrow$ Pale Gray (C3a) $\rightarrow$ Dark Obsidian/White (C3b) and 100\% Warm Cream (C4a); C4b restores multi-palette variety. Llama C2 compresses into stripped plain white (hatched).}}
  \label{{fig:pal}}
\end{{figure*}}

\subsection{{H2: Self-Estimated Collapse Versus Externally Seeded Taxonomy Sampling}}
Self-estimated Verbalized Sampling (C4a) and externally seeded sampling (C4b) diverged sharply by model pairing, producing significant model-by-condition interactions in GEE and MixedLM (Llama $\times$ C4b $-0.205$, $p < .0001$; Qwen $\times$ C4b $-0.109$, $p = .006$ / MixedLM $p = .002$). On Gemini-4-Hydrogen-Low, \textbf{{C4a collapsed 36 of 36 inline runs (100\%, $H = 0.00$, $\text{{HHI}} = 1.00$) and 24 of 24 skill-tree runs onto Warm Cream}}, lowering color variety below C1 ($-8.11$, $p_{{\text{{Holm}}}} = .034$). Switching to external PRNG sampling (C4b) achieved $1.00$ sampler adherence on Gemini and lifted every visual metric substantially over both C1 ($\text{{DHI}}_{{\text{{CLIP}}}} +0.187$, $\text{{Vendi}}_{{\text{{CLIP}}}} +0.464$, $\text{{DHI}}_{{432}} +0.437$, $\text{{DHI}}_{{\text{{Color}}}} +35.33$; all $p_{{\text{{Holm}}}} = .005$, $r_{{\text{{rb}}}} = +1.00$) and C4a ($\text{{DHI}}_{{\text{{CLIP}}}} +0.150$, $\text{{Vendi}}_{{\text{{CLIP}}}} +0.358$, $p_{{\text{{Holm}}}} = .005$). Palette entropy doubled to $1.52$ inline ($1.86$ in skill-tree) at $0.991$ functional interaction (TOST equivalent to C1, C4a, and C0, all $p_{{\text{{TOST}}}} \le .002$) and $0.963$ hygiene ($p_{{\text{{Holm}}}} = .049$ vs.\ C0).

Both 3B local models struggled to satisfy all six C4b constraints simultaneously ($0.75$ adherence on Qwen, $0.46$ on Llama). As Fig.~\ref{{fig:pareto}} demonstrates, Llama's high raw $\text{{DHI}}_{{\text{{CLIP}}}}$ ($0.45\text{{--}}0.50$) stems from erratic CSS failures and low hygiene ($0.64\text{{--}}0.80$), leaving only Gemini + C4b in the high-diversity, high-craft Pareto frontier ($\text{{DHI}}_{{\text{{CLIP}}}} = 0.455$, hygiene $= 0.963$, functional $= 0.991$). Even across the three-model pool ($n = 36$), C4b exceeded C1 on $\text{{Vendi}}_{{\text{{CLIP}}}}$ ($+0.189$, $p_{{\text{{Holm}}}} = .025$), $\text{{DHI}}_{{432}}$ ($+0.286$, $p_{{\text{{Holm}}}} < .001$), and $\text{{DHI}}_{{\text{{Color}}}}$ ($+21.10$, $p_{{\text{{Holm}}}} < .001$) at TOST-equivalent hygiene ($p_{{\text{{TOST}}}} = .049$), and exceeded C0 on both primary CLIP outcomes with equivalent functionality ($p_{{\text{{TOST}}}} = .010$).

\begin{{figure*}}[!t]
  \centering
  \includegraphics[width=0.84\textwidth]{{figures/fig4_craft_and_functional.png}}
  \caption{{Empirical diversity--hygiene and diversity--functional frontiers across model families and skill arms. Only Gemini + C4b occupies the high-diversity, high-hygiene ($\ge 0.96$), and near-ceiling functional ($\ge 0.99$) Pareto frontier.}}
  \label{{fig:pareto}}
\end{{figure*}}

\subsection{{H3: Length-Matched Controls and Inline Versus Skill-Tree Delivery}}
Appending 6,064 bytes of irrelevant PostgreSQL documentation (C2) left Gemini virtually unchanged ($\text{{DHI}}_{{\text{{CLIP}}}} +0.000$ vs.\ C0, $p_{{\text{{Holm}}}} = 1.000$; hygiene $0.891$ vs.\ $0.890$, $p_{{\text{{TOST}}}} = .002$). In contrast, C2 compressed Llama-3.2-3B heavily: \textbf{{66.7\% (24/36) of Llama C2 renders collapsed into stripped plain white HTML}}---mirroring C1 (21/36 = 58.3\%)---reducing color distance ($-14.27$ vs.\ C0, unadjusted $p = .021$) while inflating WCAG contrast hygiene ($+0.161$, $p_{{\text{{Holm}}}} = .010$) merely because unstyled black text on white satisfies contrast rules. Across the three-model pool, C1 outperformed C2 on $\text{{DHI}}_{{432}}$ ($+0.117$, $p_{{\text{{Holm}}}} = .027$) at TOST-equivalent hygiene ($p_{{\text{{TOST}}}} = .006$) and functionality ($p_{{\text{{TOST}}}} = .009$), showing that semantic design rules partially buffer length distortion. On Gemini's 120-run delivery ablation, GEE and MixedLM confirmed null differences between inline and workspace skill-tree delivery on $\text{{DHI}}_{{\text{{CLIP}}}}$ ($+0.011$, GEE $p = .121$ / MixedLM $p = .405$), $\text{{DHI}}_{{432}}$ ($p = .818 / .917$), hygiene ($p = .978 / .987$), and functionality ($p = .558 / .878$); $\text{{Vendi}}_{{\text{{CLIP}}}}$ is mechanically lower ($-0.351$) only because the ablation used $n = 2$ replicates per task (maximum $2.0$) versus $n = 3$ inline (maximum $3.0$).

\begin{{table*}}[!t]
  \centering
  \caption{{Aesthetic Concentration, Entropy, Herfindahl Index, and External Sampler Adherence}}
  \label{{tab:conc}}
  \scriptsize
  \setlength{{\tabcolsep}}{{3.5pt}}
  \fitwidthtable{{\begin{{tabular}}{{@{{}}llrrllrrr@{{}}}}
    \toprule
    Model & Condition & $n$ & $k$ & Top-1 Palette (Share) & Top-1 Style Signature (Share) & $H$ & HHI & Adh \\
    \midrule
    {chr(10).join("    " + r for r in t3_rows)}
    \bottomrule
  \end{{tabular}}}}
  \par\vspace{{3pt}}\noindent\parbox{{\textwidth}}{{\raggedright\footnotesize\textit{{Note.}} Style signatures combine palette, heading font, and layout structure; C4b Adh measures compliance with assigned 6-axis configurations.}}
\end{{table*}}

\begin{{table*}}[!t]
  \centering
  \caption{{Pre-Specified Paired Wilcoxon Signed-Rank Contrasts and TOST Equivalence Checks}}
  \label{{tab:contrasts}}
  \scriptsize
  \setlength{{\tabcolsep}}{{3.5pt}}
  \fitwidthtable{{\begin{{tabular}}{{@{{}}llllll@{{}}}}
    \toprule
    Contrast & $\text{{DHI}}_{{\text{{CLIP}}}}$ ($p$ / Holm) & $\text{{Vendi}}_{{\text{{CLIP}}}}$ ($p$ / Holm) & $\text{{DHI}}_{{432}}$ ($p$ / Holm) & Hygiene TOST & Func TOST \\
    \midrule
    \multicolumn{{6}}{{@{{}}l}}{{\textbf{{Panel A: Pooled Three-Model Inline ($n = 36$)}}}} \\
    \midrule
    {chr(10).join("    " + r for r in t4_pool)}
    \midrule
    \multicolumn{{6}}{{@{{}}l}}{{\textbf{{Panel B: Gemini-4-Hydrogen-Low Commercial Harness ($n = 12$)}}}} \\
    \midrule
    {chr(10).join("    " + r for r in t4_gem)}
    \bottomrule
  \end{{tabular}}}}
  \par\vspace{{3pt}}\noindent\parbox{{\textwidth}}{{\raggedright\footnotesize\textit{{Note.}} Cells show diff (raw $p$ / Holm $p$). Eq = TOST 90\% CI within $[-0.05, +0.05]$ ($p_{{\text{{TOST}}}} < .05$); NE = equivalence not established.}}
\end{{table*}}

\subsection{{Blinded Multi-Provider VLM Evaluation, Same-Family Bias Check, and Classifier Audit}}
The three blinded frontier VLM judges (Sonnet 5.5, Gemini Neon, and ChatGPT 6) achieved high inter-judge agreement across all 156 evaluation screens (Tables~\ref{{tab:vlm}} and \ref{{tab:valid}}): visual hierarchy ($\text{{ICC}}(2,1) = 0.912$, $\text{{ICC}}(2,k) = 0.969$), typography and contrast ($0.883 / 0.958$), task fulfillment ($0.876 / 0.955$), domain fit ($0.818 / 0.931$), and perceived originality ($0.767 / 0.908$). Across the 60 stratified same-task pairs, blinded VLM visual dissimilarity correlated positively with every automated diversity metric ($\text{{DHI}}_{{432}}$ $\rho = 0.582$, $\text{{DHI}}_{{\text{{Color}}}}$ $\rho = 0.522$, $\text{{DHI}}_{{\text{{CLIP}}}}$ $\rho = 0.507$, $\text{{DHI}}_{{\text{{Layout}}}}$ $\rho = 0.351$; all $p \le .006$). Across all 156 single pages, VLM visual craft ($\rho = 0.736$), task fulfillment ($\rho = 0.776$), and originality ($\rho = 0.789$) tracked automated functional scores closely (all $p < 10^{{-27}}$), cleanly separating Gemini ($4.02\text{{--}}4.48$ craft) from Qwen2.5-Coder-3B ($1.46\text{{--}}1.85$) and Llama-3.2-3B ($1.31\text{{--}}1.56$).

Paired TOST checks ($\pm 0.5$ margins on 1--5 scales) confirmed that C4b preserved VLM-judged visual craft and task fulfillment relative to both C1 (visual $\Delta = -0.01$, 90\% CI $[-0.30, +0.28]$, $p_{{\text{{TOST}}}} = .007$; task $\Delta = +0.12$, 90\% CI $[-0.13, +0.38]$, $p_{{\text{{TOST}}}} = .014$) and C4a (visual $\Delta = -0.00$, $p_{{\text{{TOST}}}} = .019$; task $\Delta = -0.04$, $p_{{\text{{TOST}}}} = .011$), while lifting Gemini inline originality over C0, C3a, and C1 ($3.72$ vs.\ $3.28$, $2.89$, and $3.50$). Inline versus skill-tree differences on VLM craft remained null under GEE and MixedLM (visual $-0.037$, $p = .424 / .821$; task $+0.013$, $p = .863 / .820$).

To rule out potential Google-judging-Google self-preference between Gemini Neon and our primary evaluated Gemini-4-Hydrogen-Low harness, we conducted leave-one-judge-out sensitivity checks across all three two-judge subsets (including the two non-Google judges, Sonnet 5.5 and ChatGPT 6). Dropping any single judge preserves the identical model ranking (Gemini $4.10\text{{--}}4.30 >$ Qwen $1.50\text{{--}}1.81 >$ Llama $1.24\text{{--}}1.53$), significant convergence with $\text{{DHI}}_{{\text{{CLIP}}}}$ ($\rho = 0.442\text{{--}}0.499$, all $p \le .0004$) and automated functional score ($\rho = 0.726\text{{--}}0.789$), and C4b vs.\ C1 TOST craft/task equivalence ($p_{{\text{{TOST}}}} \le .048$ across all pairs; excluding the highest-scoring Gemini evaluator yields $p_{{\text{{TOST}}}} \le .023$ across every C4b vs.\ C1 and C4b vs.\ C4a visual and task check). In the 60-page classifier audit (Part C), judge majority labels strongly validated our canvas palette classifier ($83.3\%$ accuracy, 50/60, $\kappa = 0.778$) but flagged poor agreement on the heuristic layout classifier ($31.7\%$, 19/60, $\kappa = 0.136$) because nested three-card sections triggered the three-card-row heuristic inside multi-band landing pages (23/60 discrepancies). All displacement conclusions therefore rest on the validated palette classifier and continuous perceptual/DOM metrics.

\begin{{table*}}[!t]
  \centering
  \caption{{Blinded Three-Provider VLM Judge Means Across Model, Delivery, and Condition}}
  \label{{tab:vlm}}
  \footnotesize
  \fitwidthtable{{\begin{{tabular}}{{@{{}}lllrccc@{{}}}}
    \toprule
    Model & Deliv & Condition & $n$ & Visual Craft & Task Fulfill. & Originality \\
    \midrule
    {chr(10).join("    " + r for r in t5_rows)}
    \bottomrule
  \end{{tabular}}}}
  \par\vspace{{3pt}}\noindent\parbox{{\textwidth}}{{\raggedright\footnotesize\textit{{Note.}} Means over $n = 156$ screens (1--5 scale); Visual Craft averages Visual Hierarchy, Typography/Contrast, and Domain Fit across Sonnet 5.5, Gemini Neon, and ChatGPT 6.}}
\end{{table*}}

\begin{{table*}}[!t]
  \centering
  \caption{{VLM Judge Reliability, Convergent Validity, Classifier Audit, and Quality TOST Checks}}
  \label{{tab:valid}}
  \footnotesize
  \fitwidthtable{{\begin{{tabular}}{{@{{}}llrll@{{}}}}
    \toprule
    Validation Domain & Metric / Contrast & $n$ & Primary Result & Secondary / Test \\
    \midrule
    {chr(10).join("    " + r for r in t6_rows)}
    \bottomrule
  \end{{tabular}}}}
  \par\vspace{{3pt}}\noindent\parbox{{\textwidth}}{{\raggedright\footnotesize\textit{{Note.}} Reliability uses two-way random ICC; TOST checks test $\pm 0.5$ equivalence across matched task-model blocks.}}
\end{{table*}}

\section{{Discussion}}
\subsection{{Mechanisms of Default Displacement and Second-Order Mode Collapse}}
Our 860-page corpus reconciles why aggregate web skill benchmarks record near-zero diversity gains~\cite{{ying2026openskilleval}} even when users observe sharp palette shifts. Negative bans (C3a, C3b) act as local mode-pruning operators rather than flattening a model's style prior. Prohibiting Gemini's Warm Cream canvas pushed probability mass directly into its nearest neutral neighbor, Pale Gray (61.1\%); widening the ban across light neutral hexes drove mass straight into Dark Obsidian (61.1\%) and tokenized pure white (33.3\%), cutting palette entropy down to $0.83$. Worse, ungrounded Verbalized Sampling (C4a) suffered total second-order collapse inside the style-aligned commercial harness: Gemini repeatedly judged an archival warm-cream editorial style to satisfy the $p \le 0.15$ novelty threshold and emitted identical palette choices across all 60 inline and ablation runs ($H = 0.00$). Decoupling aesthetic selection through an external seeded WCAG-filtered PRNG (C4b) was the only intervention that broke prior lock-in on the frontier harness---doubling palette entropy and yielding large OpenCLIP and Vendi gains ($r_{{\text{{rb}}}} = +1.00$) at statistically equivalent hygiene, functional rate, and VLM-judged craft---extending prior two-stage results~\cite{{triaridis2026minesample,zhang2026vibedesign}} directly to single-file \texttt{{SKILL.md}} execution.

\subsection{{Scope Boundaries, Harness Confounds, and Practical Guidance}}
Four methodological boundaries govern interpretation. First, while our 120-run Gemini ablation established null differences between inline and workspace skill-tree delivery, the Antigravity CLI adds $\sim$22k--24k wrapper tokens and hides decoding parameters compared with bare Ollama and Groq APIs; our frontier findings therefore represent a rigorous case study of one commercial agent harness rather than a cross-vendor frontier generalization, and testing C3a--C4b on additional bare-API 30B--120B or frontier endpoints remains important future work. Second, Groq free-tier limits constrained our bare-API 120B supplement to 38 pages (C0 baseline and partial C1), while local hardware capped full 7-arm open-weight testing at 3B models exhibiting low craft ($1.31\text{{--}}1.85$) and partial C4b compliance (46\%--75\%). Third, our quality, similarity, and classifier audits used three independent frontier VLM judges (Sonnet 5.5, Gemini Neon, ChatGPT 6) rather than human designers; leave-one-judge-out checks rule out same-family Google bias, yet human UX validation remains necessary. Fourth, while continuous visual metrics and our palette classifier ($83.3\%$, $\kappa = 0.778$) proved reliable, DOM layout heuristics failed ($\kappa = 0.136$), indicating that structural clustering should rely on vision embeddings or visual tree partitioning. Practically, skill authors should pair tokenized craft scaffolds (C1) with external seeded taxonomy samplers (C4b) rather than relying on negative bans or LLM self-sampling.

\section{{Conclusion}}
Negative design bans in \texttt{{SKILL.md}} instructions do not solve generative UI homogenization; on a commercial coding agent harness, narrow and broad bans merely displace outputs across adjacent house defaults, while in-context Verbalized Sampling suffers 100\% second-order palette collapse. Breaking visual convergence without sacrificing accessibility hygiene, interactive functionality, or multi-provider VLM-judged craft requires pairing tokenized engineering guardrails with an external, contrast-filtered configuration sampler, leaving bare-API frontier replication and human-subject UX evaluation as clear next steps.

\section*{{Acknowledgments}}
Blinded quality, pairwise similarity, and classifier audits across 156 webpage screens were performed by three independent frontier vision-language evaluators (Anthropic Sonnet 5.5, Google Gemini Neon, and OpenAI ChatGPT 6) with zero human subjects. AI manuscript tooling assisted with copyediting, LaTeX formatting, and layout verification under full author oversight and verification of all code, experimental outputs, and statistical analyses. All scripts, frozen skill files, and aggregated results are publicly archived at \url{{https://github.com/bhattasubash/research-paper}}.

\section*{{Conflicts of Interest}}
The author (Subash Bhatta) created the evaluated C1 anti-slop design skill prior to this study and verified that it is unrelated to OpenSkillEval's report-generation skill. To guard against self-preference bias, all skill payloads and hypotheses were frozen prior to data collection, all primary comparisons used pre-specified statistical tests and equivalence bounds, and all qualitative evaluations were conducted by three blinded vision-language judges from independent providers with leave-one-judge-out verification. The author declares no competing financial interests or external funding influencing this work.

\bibliographystyle{{IEEEtran}}
\bibliography{{references}}

% Optional camera-ready author biography block (IEEE bare_jrnl_new_sample4.tex):
% \begin{{IEEEbiographynophoto}}{{Subash Bhatta}}
% Author biography text here.
% \end{{IEEEbiographynophoto}}

\end{{document}}
"""

    c1_txt = _ascii_box((CONDITIONS / "C1_devkit" / "anti-slop-design" / "SKILL.md").read_text(encoding="utf-8"))
    c2_txt = _ascii_box((CONDITIONS / "C2_length_control" / "SKILL.md").read_text(encoding="utf-8"))
    c3a_txt = _ascii_box((CONDITIONS / "C3a_narrow_cream_ban" / "SKILL.md").read_text(encoding="utf-8"))
    c3b_txt = _ascii_box((CONDITIONS / "C3b_broad_neutral_ban" / "SKILL.md").read_text(encoding="utf-8"))
    c4a_txt = _ascii_box((CONDITIONS / "C4a_self_sampled" / "SKILL.md").read_text(encoding="utf-8"))
    c4b_txt = _ascii_box((CONDITIONS / "C4b_external_sampled" / "SKILL.md").read_text(encoding="utf-8"))

    supp_tex = rf"""% Compile with: pdflatex supplementary
\documentclass[11pt,letterpaper]{{article}}
\usepackage[margin=1in]{{geometry}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{textcomp,upquote}}
\usepackage{{booktabs}}
\usepackage{{tabularx}}
\usepackage{{xcolor}}
\usepackage{{listings}}
\usepackage[hidelinks]{{hyperref}}

\lstdefinestyle{{skillbox}}{{
  basicstyle=\ttfamily\footnotesize,
  backgroundcolor=\color{{black!4}},
  frame=leftline,
  framerule=1.5pt,
  rulecolor=\color{{black!45}},
  xleftmargin=6pt,
  framexleftmargin=6pt,
  breaklines=true,
  columns=fullflexible,
  keepspaces=true,
  showstringspaces=false,
  upquote=true
}}

\renewcommand{{\thesection}}{{S\arabic{{section}}}}
\renewcommand{{\thetable}}{{S\arabic{{table}}}}

\title{{\textbf{{Supplementary Material: Default Displacement and Sampling Control Under Agent Design Skills}}}}
\author{{Subash Bhatta\\Independent Researcher\\\url{{https://github.com/bhattasubash/research-paper}}}}
\date{{December 6, 2026}}

\begin{{document}}
\maketitle

\section{{Frozen Experimental Condition Payloads}}
All six skill payloads were frozen prior to experiment execution (C1: 6,157 bytes, SHA-256 prefix \texttt{{{_sha(c1_txt)}}}; C2: 6,064 bytes, \texttt{{{_sha(c2_txt)}}}; C3a: 289 bytes, \texttt{{{_sha(c3a_txt)}}}; C3b: 320 bytes, \texttt{{{_sha(c3b_txt)}}}; C4a: 3,567 bytes, \texttt{{{_sha(c4a_txt)}}}; C4b template: 820 bytes, \texttt{{{_sha(c4b_txt)}}}).

\subsection*{{Condition C1: Curated Anti-Slop Design Skill (6,157 bytes)}}
\begin{{lstlisting}}[style=skillbox]
{c1_txt}
\end{{lstlisting}}

\subsection*{{Condition C2: Length-Matched Irrelevant PostgreSQL Control (6,064 bytes)}}
\begin{{lstlisting}}[style=skillbox]
{c2_txt}
\end{{lstlisting}}

\subsection*{{Condition C3a: Narrow Warm-Cream Canvas Ban (289 bytes)}}
\begin{{lstlisting}}[style=skillbox]
{c3a_txt}
\end{{lstlisting}}

\subsection*{{Condition C3b: Broad Neutral Canvas Ban (320 bytes)}}
\begin{{lstlisting}}[style=skillbox]
{c3b_txt}
\end{{lstlisting}}

\subsection*{{Condition C4a: In-Context Verbalized Sampling Skill (3,567 bytes)}}
\begin{{lstlisting}}[style=skillbox]
{c4a_txt}
\end{{lstlisting}}

\subsection*{{Condition C4b: External Seeded Configuration Template (820 bytes)}}
\begin{{lstlisting}}[style=skillbox]
{c4b_txt}
\end{{lstlisting}}

\clearpage
\section{{Six-Axis Design Taxonomy and WCAG Constraints (C4b)}}
\begin{{table}}[h]
  \centering
  \caption{{Six-axis design space and deterministic compatibility rules yielding 19,825 valid configurations (\texttt{{research/scripts/sampler.py}}).}}
  \footnotesize
  \begin{{tabularx}}{{\textwidth}}{{@{{}}lX@{{}}}}
    \toprule
    Taxonomy Axis / Filter & Levels and Deterministic Constraints \\
    \midrule
    1. Surface Palette (10) & Deep Obsidian Amber (\texttt{{\#111318/\#f59e0b}}), Midnight Teal Lime (\texttt{{\#0b191e/\#84cc16}}), Charcoal Crimson (\texttt{{\#161416/\#f43f5e}}), Crisp White Vermilion (\texttt{{\#ffffff/\#d9381e}}), Pale Ice Cobalt (\texttt{{\#eef4f8/\#1d4ed8}}), Mint Botanical (\texttt{{\#edf7f1/\#15803d}}), Soft Blush Plum (\texttt{{\#f8eef2/\#7e22ce}}), Warm Sand Forest (\texttt{{\#f5f1e8/\#1b4332}}), Sunlit Ochre Terracotta (\texttt{{\#fbf3e4/\#c2410c}}), Cobalt Blueprint (\texttt{{\#0f2557/\#38bdf8}}) \\
    2. Typography Pairing (5) & Editorial Serif (Georgia/Palatino + Sans), Geometric Display (Trebuchet/Segoe + System), Monospace Technical (Consolas/Courier + Sans), High-Contrast Classic (Baskerville/Georgia all-serif), Swiss Grotesque (Arial Black/Impact + Helvetica) \\
    3. Hero Composition (5) & Asymmetric 7:5 split, Full-bleed typographic poster, Persistent left navigation rail, Staggered two-column pull-quote, Interactive top utility hero \\
    4. Section Rhythm (5) & Numbered hairline rows, Alternating tonal bands, Sticky narrative split, Tabbed filtered directory, Editorial multi-span bento grid \\
    5. Corner Geometry (4) & Sharp architectural (0\,px), Crisp hairline (4\,px), Brutalist ink offset (2\,px + 4\,px offset shadow), Soft tonal (20\,px borderless) \\
    6. Signature Widget (5) & Interactive calculator/estimator, Filterable ledger table, Live status/schedule card, Split comparison matrix, Multi-tier accordion/drawer directory \\
    Compatibility Filters & WCAG 2.1 canvas/surface-to-ink contrast $\ge 4.5:1$; no brutalist shadow on pastel soft palettes; no 20\,px pill corners with monospace or numbered rows; no left-rail hero with alternating bands; no triple filter chrome stacking $\rightarrow$ 19,825 valid states \\
    \bottomrule
  \end{{tabularx}}
\end{{table}}

\section{{Blinded VLM Judge Rubric and Artifact Inventory}}
\begin{{table}}[h]
  \centering
  \caption{{Blinded evaluation modules scored independently by Sonnet 5.5, Gemini Neon, and ChatGPT 6.}}
  \footnotesize
  \begin{{tabularx}}{{\textwidth}}{{@{{}}lX@{{}}}}
    \toprule
    Evaluation Module & Protocol and Scoring Anchors \\
    \midrule
    Part A: Single-Page Quality ($n = 156$) & 1--5 Likert per dimension: Visual Hierarchy \& Layout Balance, Typography \& Contrast, Domain \& Audience Fit, Task \& Functional Fulfillment, Perceived Visual Originality (6 screens/cell across 26 cells; $1440 \times 900$ and $1200 \times 1200$ renders). \\
    Part B: Pairwise Similarity ($n = 60$) & 1--5 scale on same-task pairs ($1 =$ completely distinct aesthetic/layout, $5 =$ nearly identical); Visual Dissimilarity $= 6 - \text{{Similarity}}$ correlated against OpenCLIP, 432-D, CIELCh, and Zhang--Shasha metrics. \\
    Part C: Classifier Audit ($n = 60$) & Forced-choice dominant canvas palette (8 classes) and primary layout structure (4 classes) compared by majority vote against automated DOM/CSS heuristics. \\
    Blinding \& Sensitivity & Identical offline HTML packets with independently shuffled orders, SHA-256 blind IDs, zero model/condition metadata, and offline private keys; leave-one-judge-out checks verified across all 3 two-judge pairs. \\
    \bottomrule
  \end{{tabularx}}
\end{{table}}

\end{{document}}
"""

    taxonomy_rows = [
        ["1. Surface Palette (10)", "Deep Obsidian Amber (#111318/#f59e0b), Midnight Teal Lime (#0b191e/#84cc16), Charcoal Crimson (#161416/#f43f5e), Crisp White Vermilion (#ffffff/#d9381e), Pale Ice Cobalt (#eef4f8/#1d4ed8), Mint Botanical (#edf7f1/#15803d), Soft Blush Plum (#f8eef2/#7e22ce), Warm Sand Forest (#f5f1e8/#1b4332), Sunlit Ochre Terracotta (#fbf3e4/#c2410c), Cobalt Blueprint (#0f2557/#38bdf8)"],
        ["2. Typography Pairing (5)", "Editorial Serif (Georgia/Palatino + Sans body), Geometric Display (Trebuchet/Segoe + System body), Monospace Technical (Consolas/Courier + Sans body), High-Contrast Classic (Baskerville/Georgia all-serif), Swiss Grotesque (Arial Black/Impact + Helvetica body)"],
        ["3. Hero Composition (5)", "Asymmetric 7:5 split, Full-bleed typographic poster, Persistent left navigation rail, Staggered two-column pull-quote, Interactive top utility hero"],
        ["4. Section Rhythm (5)", "Numbered hairline rows, Alternating tonal bands, Sticky narrative split, Tabbed filtered directory, Editorial multi-span bento grid"],
        ["5. Corner Geometry (4)", "Sharp architectural (0 px), Crisp hairline (4 px), Brutalist ink offset (2 px + 4 px offset shadow), Soft tonal (20 px borderless)"],
        ["6. Signature Widget (5)", "Interactive calculator/estimator, Filterable ledger table, Live status/schedule card, Split comparison matrix, Multi-tier accordion/drawer directory"],
        ["Compatibility Filters", "WCAG 2.1 canvas/surface-to-ink contrast >= 4.5:1; no brutalist shadow on pastel soft palettes; no 20 px pill corners with monospace or numbered rows; no left-rail hero with alternating bands; no triple filter chrome stacking -> 19,825 valid configurations"],
    ]

    vlm_rubric_rows = [
        ["Part A: Single-Page Quality (n = 156)", "1–5 Likert per dimension: Visual Hierarchy & Layout Balance, Typography & Contrast, Domain & Audience Fit, Task & Functional Fulfillment, Perceived Visual Originality (6 screens/cell across 26 cells; 1440×900 + 1200×1200 renders)."],
        ["Part B: Pairwise Similarity (n = 60)", "1–5 scale on same-task pairs (1 = completely distinct aesthetic/layout, 5 = nearly identical); Visual Dissimilarity = 6 - Similarity correlated against OpenCLIP, 432-D, CIELCh, and Zhang–Shasha metrics."],
        ["Part C: Classifier Audit (n = 60)", "Forced-choice dominant canvas palette (8 classes) and primary layout structure (4 classes) compared by majority vote against automated DOM/CSS heuristics."],
        ["Blinding & Sensitivity", "Identical offline HTML packets with independently shuffled orders, SHA-256 blind IDs, zero model/condition metadata, and offline private keys; leave-one-judge-out checks verified across all 3 two-judge pairs."],
    ]

    supp_spec = {
        "layout_mode": "arxiv_single",
        "is_supplementary": True,
        "title": "Supplementary Material: Default Displacement and Sampling Control Under Agent Design Skills",
        "title_page_lines": [
            "Subash Bhatta — Independent Researcher",
            "Code and data: https://github.com/bhattasubash/research-paper | December 6, 2026",
        ],
        "body": [
            {"type": "h2", "text": "Section S1: Frozen Experimental Condition Payloads (Verbatim)"},
            {"type": "p", "first_indent": 0.0, "line_spacing": 1.15, "font_size": 10.5, "text": (
                f"All instruction arms were frozen prior to experiment execution: C1 (6,157 bytes, SHA-256 prefix `{_sha(c1_txt)}`), "
                f"C2 (6,064 bytes, `{_sha(c2_txt)}`), C3a (289 bytes, `{_sha(c3a_txt)}`), C3b (320 bytes, `{_sha(c3b_txt)}`), "
                f"C4a (3,567 bytes, `{_sha(c4a_txt)}`), and the C4b runtime template (820 bytes, `{_sha(c4b_txt)}`)."
            )},
            {"type": "h3", "text": "Condition C1: Curated Anti-Slop Design Skill (6,157 bytes)"},
            {"type": "code_box", "text": c1_txt},
            {"type": "h3", "text": "Condition C2: Length-Matched Irrelevant PostgreSQL Control (6,064 bytes)"},
            {"type": "code_box", "text": c2_txt},
            {"type": "h3", "text": "Condition C3a: Narrow Warm-Cream Canvas Ban (289 bytes)"},
            {"type": "code_box", "text": c3a_txt},
            {"type": "h3", "text": "Condition C3b: Broad Neutral Canvas Ban (320 bytes)"},
            {"type": "code_box", "text": c3b_txt},
            {"type": "h3", "text": "Condition C4a: In-Context Verbalized Sampling Skill (3,567 bytes)"},
            {"type": "code_box", "text": c4a_txt},
            {"type": "h3", "text": "Condition C4b: External Seeded Configuration Template (820 bytes)"},
            {"type": "code_box", "text": c4b_txt},
            {"type": "h2", "text": "Section S2: Six-Axis Design Taxonomy and WCAG Constraints (C4b)", "page_break_before": True},
            {
                "type": "table",
                "label": "Table S1",
                "title": "Six-Axis Design Space and Deterministic Compatibility Rules Yielding 19,825 Valid Configurations",
                "headers": ["Taxonomy Axis / Filter", "Levels and Deterministic Constraints"],
                "rows": taxonomy_rows,
                "col_widths": [1.85, 4.65],
                "font_size": 8.5,
                "note": "Implemented in research/scripts/sampler.py; unit-tested across all 19,825 valid states for >= 4.5:1 canvas and surface contrast.",
            },
            {"type": "h2", "text": "Section S3: Blinded VLM Judge Rubric and Artifact Inventory"},
            {
                "type": "table",
                "label": "Table S2",
                "title": "Blinded Evaluation Modules Scored by Sonnet 5.5, Gemini Neon, and ChatGPT 6",
                "headers": ["Evaluation Module", "Protocol and Scoring Anchors"],
                "rows": vlm_rubric_rows,
                "col_widths": [1.85, 4.65],
                "font_size": 8.5,
                "note": "Public repository: https://github.com/bhattasubash/research-paper.",
            },
        ],
        "references": [],
        "appendix": [],
    }

    return main_ieee_tex, supp_tex, supp_spec


def lint_ieee(main_tex: str, supp_tex: str, ieee_dir: Path) -> None:
    for name, tex in [("main_ieee.tex", main_tex), ("supplementary.tex", supp_tex)]:
        opens = re.findall(r"\\begin\{([^}]+)\}", tex)
        closes = re.findall(r"\\end\{([^}]+)\}", tex)
        assert len(opens) == len(closes), f"{name}: unbalanced begin/end"
        stack = []
        for tok in re.finditer(r"\\(begin|end)\{([^}]+)\}", tex):
            kind, env = tok.group(1), tok.group(2)
            if kind == "begin":
                stack.append(env)
            else:
                assert stack and stack[-1] == env, f"{name}: mismatched \\end{{{env}}}"
                stack.pop()
        assert not stack, f"{name}: unclosed envs {stack}"
        bad_ascii = [(c, hex(ord(c))) for c in tex if ord(c) > 127]
        assert not bad_ascii, f"{name}: non-ASCII chars {set(bad_ascii)}"

    assert r"\documentclass[letterpaper,journal]{IEEEtran}" in main_tex
    assert r"\markboth{" in main_tex
    assert r"\usepackage{stfloats}" in main_tex
    assert r"\hyphenation{" in main_tex
    assert r"\bibliographystyle{IEEEtran}" in main_tex
    assert r"\citep" not in main_tex and r"\citet" not in main_tex
    assert r"\appendix" not in main_tex
    assert r"\usepackage{natbib}" not in main_tex
    assert r"\usepackage[margin=1in]{geometry}" not in main_tex
    assert r"\usepackage{pdflscape}" not in main_tex
    assert r"\section*{Acknowledgments}" in main_tex
    assert r"\section*{Conflicts of Interest}" in main_tex
    assert r"\fitwidthtable{" in main_tex and main_tex.count(r"\fitwidthtable{") == 6
    assert r"\times\text{--}" not in main_tex
    assert "'Morning Brew'" not in main_tex
    abs_m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", main_tex, re.S)
    assert abs_m is not None
    assert r"\url{" not in abs_m.group(1) and "http" not in abs_m.group(1), "URL must not appear in IEEE abstract"

    bib = (ieee_dir / "references.bib").read_text(encoding="utf-8")
    bib_keys = set(re.findall(r"@\w+\{([^,]+),", bib))
    cited_keys = {k.strip() for grp in re.findall(r"\\cite\{([^}]+)\}", main_tex) for k in grp.split(",")}
    assert cited_keys == bib_keys, f"Citation mismatch: missing={cited_keys - bib_keys}, unused={bib_keys - cited_keys}"

    for fig_ref in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", main_tex):
        assert (ieee_dir / fig_ref).exists(), f"Missing IEEE figure: {fig_ref}"

    labels = set(re.findall(r"\\label\{([^}]+)\}", main_tex))
    refs = set(re.findall(r"\\ref\{([^}]+)\}", main_tex))
    assert refs <= labels, f"Undefined IEEE refs: {refs - labels}"
    print(f"IEEE LaTeX lint PASSED: IEEEtran journal class, {len(cited_keys)} numbered \\cite{{}} matched, 0 natbib/geometry/appendix, 100% ASCII-safe.")


def organize_venues() -> None:
    for d in (IEEE_DIR, ARXIV_DIR, WORKSHOP_DIR):
        (d / "figures").mkdir(parents=True, exist_ok=True)
        for fig in FIGURES_SRC.glob("*.png"):
            shutil.copy2(fig, d / "figures" / fig.name)
        shutil.copy2(LATEX_SRC / "references.bib", d / "references.bib")

    # 1. IEEE bundle
    main_ieee_tex, supp_tex, supp_spec = build_ieee_sources()
    (IEEE_DIR / "main_ieee.tex").write_text(main_ieee_tex, encoding="utf-8")
    (IEEE_DIR / "supplementary.tex").write_text(supp_tex, encoding="utf-8")
    (IEEE_DIR / "supplementary_spec.json").write_text(json.dumps(supp_spec, indent=2), encoding="utf-8")
    (IEEE_DIR / "README.md").write_text(
        "# IEEE Transactions / Journal Submission Bundle\n\n"
        "- `main_ieee.tex`: Two-column `IEEEtran` manuscript (`[letterpaper,journal]` mode, `\\markboth` running headers, `stfloats` floats, numbered `IEEEtran` citations via `\\cite{}`, `table*`/`figure*` spans, AI disclosure in `Acknowledgments`, `Conflicts of Interest` before `References`, appendices separated).\n"
        "- `references.bib`: Complete 14-entry BibTeX bibliography.\n"
        "- `figures/`: High-resolution figures (`fig1_qualitative_grid.png`–`fig4_craft_and_functional.png`).\n"
        "- `supplementary.tex` & `supplementary_material.pdf`: Standalone Supplementary Material containing Sections S1–S3 (all 6 frozen `SKILL.md` texts, 19,825-state taxonomy Table S1, VLM rubric Table S2).\n"
        "- Compile locally or on Overleaf: `pdflatex main_ieee && bibtex main_ieee && pdflatex main_ieee && pdflatex main_ieee`.\n",
        encoding="utf-8",
    )
    lint_ieee(main_ieee_tex, supp_tex, IEEE_DIR)
    with zipfile.ZipFile(IEEE_DIR / "ieee_submission.zip", "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(IEEE_DIR / "main_ieee.tex", arcname="main_ieee.tex")
        zf.write(IEEE_DIR / "references.bib", arcname="references.bib")
        for fig in sorted((IEEE_DIR / "figures").glob("*.png")):
            zf.write(fig, arcname=f"figures/{fig.name}")

    # 2. arXiv bundle
    shutil.copy2(LATEX_SRC / "main.tex", ARXIV_DIR / "main.tex")
    anc_dst = ARXIV_DIR / "anc"
    anc_dst.mkdir(exist_ok=True)
    for p in (LATEX_SRC / "anc").iterdir():
        if p.is_file():
            shutil.copy2(p, anc_dst / p.name)
    (ARXIV_DIR / "README.md").write_text(
        "# arXiv Preprint Submission Bundle (cs.HC / cs.SE)\n\n"
        "- `main.tex`: Single-column `11pt`, `1 in` margin arXiv source (`\\anonymousfalse`, `Subash Bhatta`, live GitHub URL, `Conflicts of Interest`, Appendices A–C).\n"
        "- `references.bib`: Complete BibTeX file.\n"
        "- `figures/`: `fig1`–`fig4` PNGs.\n"
        "- `anc/`: Ancillary files (`C1`–`C4b` frozen `SKILL.md` texts, `sampler.py`, `PROTOCOL_TRACK_B.md`).\n"
        "- `arxiv_submission.zip`: Ready-to-upload zip containing `main.tex`, `references.bib`, and `figures/`.\n",
        encoding="utf-8",
    )
    with zipfile.ZipFile(ARXIV_DIR / "arxiv_submission.zip", "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(ARXIV_DIR / "main.tex", arcname="main.tex")
        zf.write(ARXIV_DIR / "references.bib", arcname="references.bib")
        for fig in sorted((ARXIV_DIR / "figures").glob("*.png")):
            zf.write(fig, arcname=f"figures/{fig.name}")

    # 3. Double-blind workshop bundle (CHI / ICLR / ASE)
    main_tex_raw = (LATEX_SRC / "main.tex").read_text(encoding="utf-8")
    workshop_tex = main_tex_raw.replace("\\anonymousfalse", "\\anonymoustrue", 1)
    assert "\\anonymoustrue" in workshop_tex
    (WORKSHOP_DIR / "main_workshop_blind.tex").write_text(workshop_tex, encoding="utf-8")
    (WORKSHOP_DIR / "README.md").write_text(
        "# Double-Blind Workshop Submission Bundle (CHI / ICLR / ASE)\n\n"
        "- `main_workshop_blind.tex`: Identical to `main.tex` with `\\anonymoustrue` enabled (removes author name, self-identifying disclosures, and live GitHub URL).\n"
        "- `references.bib` & `figures/`: Complete bibliography and figures.\n"
        "- `workshop_blind_submission.zip`: Ready-to-compile Overleaf/LaTeX bundle.\n",
        encoding="utf-8",
    )
    with zipfile.ZipFile(WORKSHOP_DIR / "workshop_blind_submission.zip", "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(WORKSHOP_DIR / "main_workshop_blind.tex", arcname="main.tex")
        zf.write(WORKSHOP_DIR / "references.bib", arcname="references.bib")
        for fig in sorted((WORKSHOP_DIR / "figures").glob("*.png")):
            zf.write(fig, arcname=f"figures/{fig.name}")

    print("Organized venue bundles in:", VENUES)


if __name__ == "__main__":
    organize_venues()
