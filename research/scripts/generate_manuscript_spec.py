#!/usr/bin/env python3
"""Generate APA 7th manuscript_spec.json from verified Track B experimental and VLM-judge outputs."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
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
FIGURES_DIR = ROOT / "research" / "outputs" / "figures"
OUT_DIR = ROOT / "research" / "outputs"


def _fmt_ci(d: dict, fmt: str = ".3f") -> str:
    if not d or d.get("mean") is None:
        return "--"
    lo = f"{d['ci_low']:{fmt}}".lstrip("0") if 0 < d["ci_low"] < 1 else f"{d['ci_low']:{fmt}}"
    hi = f"{d['ci_high']:{fmt}}".lstrip("0") if 0 < d["ci_high"] < 1 else f"{d['ci_high']:{fmt}}"
    return f"{d['mean']:{fmt}} [{lo},{hi}]"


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


def _read_skill_file(rel: str) -> str:
    return (CONDITIONS / rel).read_text(encoding="utf-8").strip()


def build_spec() -> dict:
    man_all = pd.DataFrame(json.loads((COMBINED / "manifest_all.json").read_text(encoding="utf-8")))
    pm = pd.read_csv(SCORED / "page_metrics.csv")
    st = json.loads((SCORED / "analysis_stats.json").read_text(encoding="utf-8"))
    sm = json.loads((SCORED / "summary_metrics.json").read_text(encoding="utf-8"))
    itt_map = {(c["model"], c["delivery"], c["condition"]): c for c in st["failures_and_itt"]["cells"]}

    df = man_all.merge(
        pm[["id", "word_count", "css_var_count", "hygiene_score", "functional_score", "sampled_adherence"]],
        on="id",
        how="left",
    )

    g_man = pd.DataFrame(json.loads(GROQ_MAN.read_text(encoding="utf-8")))
    g_pm = pd.read_csv(GROQ_SCORED / "page_metrics.csv")
    g_sm = json.loads((GROQ_SCORED / "summary_metrics.json").read_text(encoding="utf-8"))
    g_st = json.loads((GROQ_SCORED / "analysis_stats.json").read_text(encoding="utf-8"))
    g_df = g_man.merge(g_pm[["id", "word_count", "css_var_count", "hygiene_score", "functional_score"]], on="id", how="left")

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
        "C0_no_skill",
        "C2_length_control",
        "C3a_narrow_cream_ban",
        "C3b_broad_neutral_ban",
        "C1_devkit",
        "C4a_self_sampled",
        "C4b_external_sampled",
    ]
    model_order = ["gemini-4-hydrogen-low", "qwen2.5-coder_3b", "llama3.2_3b"]
    ablation_conds = ["C0_no_skill", "C3a_narrow_cream_ban", "C1_devkit", "C4a_self_sampled", "C4b_external_sampled"]

    # Table 1: Operational Summary, Completion & Structural Complexity
    t1_rows = []
    for m in model_order:
        for c in cond_order:
            sub = df[(df["model"] == m) & (df["delivery"] == "inline") & (df["condition"] == c)]
            ok_sub = sub[sub["status"] == "ok"]
            itt = itt_map[(m, "inline", c)]
            t1_rows.append([
                model_labels[m],
                "inline",
                cond_labels[c],
                f"{itt['n_ok']}/{itt['n_total']}",
                f"{sub['gate_paused'].mean() * 100:.0f}%",
                f"{sub['prompt_tokens'].mean():,.0f} / {sub['eval_tokens'].mean():,.0f}",
                f"{ok_sub['html_bytes'].mean():,.0f}",
                f"{ok_sub['css_var_count'].mean():.1f}",
                f"{itt['functional_itt_mean']:.3f}",
            ])
    for c in ablation_conds:
        sub = df[(df["model"] == "gemini-4-hydrogen-low") & (df["delivery"] == "skill_tree") & (df["condition"] == c)]
        ok_sub = sub[sub["status"] == "ok"]
        itt = itt_map[("gemini-4-hydrogen-low", "skill_tree", c)]
        t1_rows.append([
            "Gemini-4-H-Low",
            "skill-tree",
            cond_labels[c],
            f"{itt['n_ok']}/{itt['n_total']}",
            f"{sub['gate_paused'].mean() * 100:.0f}%",
            f"{sub['prompt_tokens'].mean():,.0f} / {sub['eval_tokens'].mean():,.0f}",
            f"{ok_sub['html_bytes'].mean():,.0f}",
            f"{ok_sub['css_var_count'].mean():.1f}",
            f"{itt['functional_itt_mean']:.3f}",
        ])
    for c in ["C0_no_skill", "C1_devkit"]:
        sub = g_df[g_df["condition"] == c]
        ok_sub = sub[sub["status"] == "ok"]
        g_itt = next(x for x in g_st["failures_and_itt"]["cells"] if x["condition"] == c)
        t1_rows.append([
            "GPT-OSS-120B (Sup.)",
            "inline",
            cond_labels[c],
            f"{g_itt['n_ok']}/{g_itt['n_total']}",
            f"{sub['gate_paused'].mean() * 100:.0f}%",
            f"{ok_sub['prompt_tokens'].mean():,.0f} / {ok_sub['eval_tokens'].mean():,.0f}",
            f"{ok_sub['html_bytes'].mean():,.0f}",
            f"{ok_sub['css_var_count'].mean():.1f}",
            f"{g_itt['functional_itt_mean']:.3f}",
        ])

    # Table 2: Visual Diversity (CLIP + 432-D + CIELCh), Hygiene & Functional Outcomes
    t2_rows = []
    for m in model_order:
        for c in cond_order:
            ci = st["condition_cis"][m][c]
            smc = sm[f"{m}__inline__{c}"]
            itt = itt_map[(m, "inline", c)]
            t2_rows.append([
                model_labels[m],
                "inline",
                cond_labels[c],
                f"{smc['vendi_clip_within_prompt_mean']:.2f}",
                _fmt_ci(ci["dhi_clip"], ".3f"),
                _fmt_ci(ci["dhi_visual"], ".3f"),
                f"{ci['dhi_color']['mean']:.1f}",
                f"{smc['hygiene_mean']:.3f} ({itt['hygiene_itt_mean']:.3f})",
                f"{smc['functional_mean']:.3f}",
            ])
    for c in ablation_conds:
        smc = sm[f"gemini-4-hydrogen-low__skill_tree__{c}"]
        itt = itt_map[("gemini-4-hydrogen-low", "skill_tree", c)]
        t2_rows.append([
            "Gemini-4-H-Low",
            "skill-tree",
            cond_labels[c],
            f"{smc['vendi_clip_within_prompt_mean']:.2f}",
            f"{smc['within_dhi_clip']:.3f} [--]",
            f"{smc['within_dhi_visual']:.3f} [--]",
            f"{smc['within_dhi_color']:.1f}",
            f"{smc['hygiene_mean']:.3f} ({itt['hygiene_itt_mean']:.3f})",
            f"{smc['functional_mean']:.3f}",
        ])
    for c in ["C0_no_skill", "C1_devkit"]:
        smc = g_sm[f"openai_gpt-oss-120b__{c}"]
        g_itt = next(x for x in g_st["failures_and_itt"]["cells"] if x["condition"] == c)
        t2_rows.append([
            "GPT-OSS-120B (Sup.)",
            "inline",
            cond_labels[c],
            f"{smc['vendi_clip_within_prompt_mean']:.2f}",
            f"{smc['within_dhi_clip']:.3f} [--]",
            f"{smc['within_dhi_visual']:.3f} [--]",
            f"{smc['within_dhi_color']:.1f}",
            f"{smc['hygiene_mean']:.3f} ({g_itt['hygiene_itt_mean']:.3f})",
            f"{smc['functional_mean']:.3f}",
        ])

    # Table 3: Aesthetic Mode Concentration, Default Displacement & C4b Adherence
    t3_rows = []
    for m in model_order:
        for c in cond_order:
            smc = sm[f"{m}__inline__{c}"]
            pd_ = smc["palette_dist"]
            sd_ = smc["style_dist"]
            adh = f"{smc['sampled_adherence_mean']:.2f}" if smc.get("sampled_adherence_mean") is not None else "--"
            t3_rows.append([
                model_labels[m],
                cond_labels[c],
                f"{smc['n_pages']}",
                f"{pd_['unique_clusters']}",
                f"{pd_['top1_share']:.2f} ({_short_pal(pd_['top1_label'])})",
                f"{sd_['top1_share']:.2f} ({_short_sig(sd_['top1_label'])})",
                f"{max(0.0, float(pd_['entropy'])):.2f}",
                f"{pd_['hhi']:.2f}",
                adh,
            ])
    g0 = g_sm["openai_gpt-oss-120b__C0_no_skill"]
    t3_rows.append([
        "GPT-OSS-120B (Sup.)",
        "C0 Baseline",
        f"{g0['n_pages']}",
        f"{g0['palette_dist']['unique_clusters']}",
        f"{g0['palette_dist']['top1_share']:.2f} ({_short_pal(g0['palette_dist']['top1_label'])})",
        f"{g0['style_dist']['top1_share']:.2f} ({_short_sig(g0['style_dist']['top1_label'])})",
        f"{max(0.0, float(g0['palette_dist']['entropy'])):.2f}",
        f"{g0['palette_dist']['hhi']:.2f}",
        "--",
    ])

    # Table 4: Pre-Specified Confirmatory Contrasts (Holm-Bonferroni & TOST Equivalence)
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
        return f"{r['diff_b_minus_a']:+.3f} ({r['p_holm']:.3f}, {eq} p={t.get('p_tost', 1.0):.3f})"

    t4_rows = []
    for hkey, hname in hyp_labels.items():
        pr = st["pooled_paired_tests"][hkey]
        t4_rows.append([
            "Pooled (3 Models)",
            hname,
            _fmt_holm(pr["dhi_clip"], ".3f"),
            _fmt_holm(pr["wp_vendi_clip"], ".3f"),
            _fmt_holm(pr["dhi_visual"], ".3f"),
            _fmt_tost(pr["hygiene"]),
            _fmt_tost(pr["functional"]),
        ])
    for hkey in ["H1a_C3a_vs_C0", "H1b_C3b_vs_C0", "H2a_C4a_vs_C1", "H2b_C4b_vs_C1", "H2c_C4b_vs_C4a", "H2d_C4b_vs_C0"]:
        mr = st["paired_tests"]["gemini-4-hydrogen-low"][hkey]
        t4_rows.append([
            "Gemini-4-H-Low",
            hyp_labels[hkey],
            _fmt_holm(mr["dhi_clip"], ".3f"),
            _fmt_holm(mr["wp_vendi_clip"], ".3f"),
            _fmt_holm(mr["dhi_visual"], ".3f"),
            _fmt_tost(mr["hygiene"]),
            _fmt_tost(mr["functional"]),
        ])

    # Tables 5 & 6: Blinded Multi-Provider VLM Judge Panel (Sonnet 5.5, Gemini Neon, ChatGPT 6)
    hs_df = pd.read_csv(VLM_SCORES_PATH)
    hs_sum = json.loads(VLM_SUMMARY_PATH.read_text(encoding="utf-8"))

    t5_rows = []
    for m in model_order:
        for c in cond_order:
            sub = hs_df[(hs_df["model"] == m) & (hs_df["delivery"] == "inline") & (hs_df["condition"] == c)]
            if len(sub):
                t5_rows.append([
                    model_labels[m],
                    "inline",
                    cond_labels[c],
                    f"{len(sub)}",
                    f"{sub['human_visual_quality'].mean():.2f}",
                    f"{sub['human_task_fulfillment'].mean():.2f}",
                    f"{sub['human_creativity'].mean():.2f}",
                ])
    for c in ablation_conds:
        sub = hs_df[(hs_df["model"] == "gemini-4-hydrogen-low") & (hs_df["delivery"] == "skill_tree") & (hs_df["condition"] == c)]
        if len(sub):
            t5_rows.append([
                "Gemini-4-H-Low",
                "skill-tree",
                cond_labels[c],
                f"{len(sub)}",
                f"{sub['human_visual_quality'].mean():.2f}",
                f"{sub['human_task_fulfillment'].mean():.2f}",
                f"{sub['human_creativity'].mean():.2f}",
            ])

    t6_rows = []
    dim_names = {
        "visual_hierarchy": "ICC Visual Hierarchy",
        "typography_contrast": "ICC Typography & Contrast",
        "domain_fit": "ICC Domain & Audience Fit",
        "task_fulfillment": "ICC Task Fulfillment",
        "perceived_creativity": "ICC Perceived Originality",
    }
    for dk, dl in dim_names.items():
        iv = hs_sum["icc"][dk]
        t6_rows.append([
            "VLM Reliability (3 judges)",
            dl,
            f"{iv['n_items']}",
            f"ICC(2,1)={iv['icc_2_1']:.3f}",
            f"ICC(2,k)={iv['icc_2_k']:.3f}",
        ])
    pv_names = {
        "dhi_visual": "DHI<sub>432</sub> vs. VLM Dissim.",
        "dhi_clip": "DHI<sub>CLIP</sub> vs. VLM Dissim.",
        "dhi_color": "DHI<sub>Color</sub> vs. VLM Dissim.",
        "dhi_layout": "DHI<sub>Layout</sub> vs. VLM Dissim.",
    }
    for pk, pl in pv_names.items():
        pv = hs_sum["pairwise_validation"][pk]
        pval_str = "*p* < .001" if pv["p_value"] < 0.001 else f"*p*={pv['p_value']:.4f}"
        t6_rows.append([
            "Pairwise Validation",
            pl,
            f"{pv['n']}",
            f"ρ={pv['spearman_rho']:.3f}",
            pval_str,
        ])
    cv_names = {
        "palette_family": "Classifier: Canvas Palette Family",
        "layout_motif": "Classifier: DOM Layout Motif",
    }
    for ck, cl in cv_names.items():
        cv = hs_sum["classifier_validation"][ck]
        t6_rows.append([
            "Classifier Audit",
            cl,
            f"{cv['n']}",
            f"Acc={cv['accuracy']*100:.1f}%",
            f"κ={cv['cohen_kappa']:.3f}",
        ])
    for hkey in ["H1b_C3b_vs_C0", "H1d_C1_vs_C0", "H2b_C4b_vs_C1", "H2c_C4b_vs_C4a", "H3a_C1_vs_C2"]:
        hv = st["pooled_paired_tests"][hkey]["human_visual"]
        ht = st["pooled_paired_tests"][hkey]["human_task"]
        hv_t = hv["tost"]
        ht_t = ht["tost"]
        t6_rows.append([
            "VLM Judge TOST (±0.5)",
            hyp_labels[hkey],
            f"{hv['n_valid']}",
            f"Vis {hv['diff_b_minus_a']:+.2f} (*p*={hv_t['p_tost']:.3f})",
            f"Task {ht['diff_b_minus_a']:+.2f} (*p*={ht_t['p_tost']:.3f})",
        ])

    # Read frozen skill texts verbatim for Appendix A
    c1_txt = _read_skill_file("C1_devkit/anti-slop-design/SKILL.md")
    c2_txt = _read_skill_file("C2_length_control/SKILL.md")
    c3a_txt = _read_skill_file("C3a_narrow_cream_ban/SKILL.md")
    c3b_txt = _read_skill_file("C3b_broad_neutral_ban/SKILL.md")
    c4a_txt = _read_skill_file("C4a_self_sampled/SKILL.md")
    c4b_txt = _read_skill_file("C4b_external_sampled/SKILL.md")

    def _sha(s: str) -> str:
        return hashlib.sha256(s.encode("utf-8")).hexdigest()[:12]

    title_text = (
        "Default Displacement and Sampling Control Under Agent Design Skills: "
        "A Case Study Comparing a Commercial Agent Harness With Small Open-Weight Models"
    )

    abstract_text = (
        "Language models produce functioning single-file webpages yet converge onto narrow default aesthetics. "
        "Whether markdown agent skills broaden output distributions or shunt generations onto fallback defaults remains untested. "
        "We present an empirical case study comparing a commercial coding agent harness (Gemini-4-Hydrogen-Low via the Antigravity CLI) "
        "against two small open-weight models (Qwen2.5-Coder-3B and Llama-3.2-3B via bare Ollama API) across seven inline skill arms, "
        "12 Design Theater tasks, and three replicates (876 scheduled runs including a 120-run Gemini skill-tree ablation, yielding 860 valid pages), "
        "supplemented by 38 bare-API GPT-OSS-120B reference runs and blinded multi-provider evaluation by three frontier vision-language judges "
        "(Sonnet 5.5, Gemini Neon, and ChatGPT 6 across 156 screens, 60 visual pairs, and 60 classifier audits; ICC(2,1) = 0.77–0.91). "
        "Banning warm cream on Gemini (C3a) cut cream from 66.7% to 0% but displaced 61.1% of renders into pale gray without increasing "
        "within-prompt OpenCLIP diversity (*p*<sub>Holm</sub> = 1.00). Broadening the ban to neutral off-whites (C3b) shifted 61.1% into dark obsidian "
        "and 33.3% into tokenized white (*H* = 0.83; validated at 83.3% palette agreement, κ = 0.778). "
        "Self-estimated Verbalized Sampling (C4a) collapsed all 36 inline and 24 ablation Gemini runs onto warm cream (*H* = 0.00). "
        "Only externally seeded sampling from 19,825 WCAG-filtered configurations (C4b) lifted Gemini OpenCLIP diversity "
        "(+0.187 over C1, Vendi +0.464, *p*<sub>Holm</sub> = .005) and pooled Vendi diversity (+0.189, *p*<sub>Holm</sub> = .025) "
        "while preserving VLM-judged visual craft and task fulfillment equivalence (±0.5, *p*<sub>TOST</sub> ≤ .014; unchanged under leave-one-judge-out checks). "
        "Code and artifacts: https://github.com/bhattasubash/research-paper."
    )

    body = [
        {"type": "h1", "text": "Introduction"},
        {"type": "p", "text": (
            "Generative coding agents turn short natural-language prompts into complete single-file webpages within seconds, "
            "yet empirical audits consistently find severe visual homogenization across color palettes, hero structures, and typography "
            "(Imteyaz et al., 2026; Rusia et al., 2026; Shin et al., 2026). "
            "To curb repetitive clichés such as indigo SaaS gradients or uniform three-card rows, practitioners increasingly attach markdown "
            "instruction files (`SKILL.md` or `DESIGN.md`) to coding workspaces (Wei & Maalej, 2026). "
            "Most skill benchmarks, however, evaluate functional unit-test pass rates in containerized codebases rather than rendered visual variety "
            "(Han et al., 2026; Li et al., 2026; Yang & Fan, 2026). "
            "In the only large audit reporting open-skill image diversity, Ying et al. (2026) showed that community web skills altered "
            "within-group Vendi diversity by under 0.02, while heavier constraint lists compressed diversity on slides and posters."
        )},
        {"type": "p", "text": (
            "Three causal questions explain why design skills often disappoint in practice. "
            "First, when an instruction bans a visible default, does the conditional output distribution actually widen, "
            "or does probability mass simply migrate to the next high-probability fallback—a mechanism we term **default displacement**—and "
            "how does widening ban scope reshape that migration? "
            "Second, recent two-stage systems lift visual variety using mined attribute samplers (Triaridis et al., 2026) or external softmax "
            "selection over candidate themes (Zhang et al., 2026b), yet we still do not know whether single-file self-sampling reproduces those "
            "gains or suffers second-order collapse when embedded inside a `SKILL.md` rule. "
            "Third, following Yang and Fan's (2026) demonstration that equal-length irrelevant text shifts small-model accuracy, "
            "how strongly do instruction length and mounted workspace directories alter rendered webpage aesthetics?"
        )},
        {"type": "p", "text": (
            "To answer these questions rigorously while respecting platform constraints, we conduct a pre-specified **case study comparing a commercial "
            "coding agent harness** (Gemini-4-Hydrogen-Low inside the Antigravity CLI) against **two small open-weight models** (Qwen2.5-Coder-3B and "
            "Llama-3.2-3B via bare Ollama API), augmented by a 120-run inline-versus-skill-tree delivery ablation and 38 bare-API GPT-OSS-120B reference runs. "
            "We test three confirmatory hypothesis families: **H1a–d** test whether narrow (`C3a`) and broad (`C3b`) negative bans plus an anti-slop "
            "scaffold (`C1`) displace palette modes without lifting within-prompt CLIP diversity; **H2a–d** test whether an externally seeded "
            "19,825-state WCAG-filtered sampler (`C4b`) outperforms self-estimated Verbalized Sampling (`C4a`), `C1`, and `C0` while remaining statistically "
            "equivalent on hygiene and functionality (±0.05 margin); and **H3a–b** test whether a byte-matched irrelevant PostgreSQL control (`C2`) "
            "separates length dilution from semantic instruction effects. Figure 1 previews the visual contrast across conditions on a single café prompt."
        )},
        {
            "type": "figure",
            "label": "Figure 1",
            "title": "Qualitative Renderings Across Experimental Arms and Model Scales on Task 1.1 ('Morning Brew', 1440 × 900)",
            "path": str(FIGURES_DIR / "fig1_qualitative_grid.png"),
            "width_in": 6.45,
            "note": (
                "Row 1 shows Gemini-4-Hydrogen-Low displacing Warm Cream (a) into Pale Gray under C3a (b) and Dark Obsidian under C3b (c), "
                "collapsing back into Warm Cream under self-sampling C4a (d), and unlocking Mint Botanical tonal surfaces with an interactive "
                "pairing widget under external sampling C4b (e). Row 2 shows distinct C4b structural replicates (f–g) contrasted with 3B local "
                "contrast defects (h) and stripped unstyled HTML collapse (i)."
            ),
        },

        {"type": "h1", "text": "Related Work"},
        {"type": "h2", "text": "Visual Homogenization in Generative Web Design"},
        {"type": "p", "text": (
            "Web aesthetic convergence began well before modern language models. Analyzing website screenshots from 2003 to 2019 alongside practitioner "
            "interviews, Goree et al. (2021) documented a 30% drop in spatial layout distances after responsive CSS frameworks spread, rising to 43% "
            "across 2010–2019. Generative UI workflows sharpen this convergence. Reviewing six vibe-coding environments against 63 studies, "
            "Shin et al. (2026) cataloged seven homogenization harms—including Western editorial fixation and first-draft satisficing—driven by "
            "low-friction prompting. Quantitative benchmarks corroborate that picture: Imteyaz et al. (2026) found across 24 Design Theater prompts "
            "that roughly 25% of articulated design plans go unimplemented and visual/layout distances remain tightly clustered (432-D visual distance "
            "0.119–0.151; Zhang–Shasha DOM tree edit distance 0.181–0.211). On Design Creativity Bench, Rusia et al. (2026) likewise reported that "
            "15 frontier models lagged human design baselines in originality (0.592 vs. 0.764) and creative range (0.581 vs. 0.902) despite exceeding "
            "90% task appropriateness."
        )},
        {"type": "h2", "text": "Agent Skills, Negative Constraints, and Length Controls"},
        {"type": "p", "text": (
            "Repository mining reveals rapid uptake of persistent agent design specs—Wei and Maalej (2026) indexed 36,906 valid token-bearing "
            "`DESIGN.md` files across 15,794 GitHub repositories—yet controlled runtime evaluations show uneven compliance. On 84 terminal tasks in "
            "SkillsBench, Li et al. (2026) found curated skills improved pass rates by 16.2 percentage points (+4.5 in software engineering), whereas "
            "verbose manual-length documents slightly reduced accuracy (-2.9 points), prompting their call for length-matched irrelevant controls. "
            "Across 98 software-engineering repository skills, Han et al. (2026) classified 93.9% as statistically ineffective. Introducing a ±5% "
            "byte-matched irrelevant control across 1,000 Web-Bench tasks, Yang and Fan (2026) showed that prompt-length distraction explained most "
            "degradation on verbose skills, without measuring rendered webpage aesthetics. Auditing 30 open skills over 677 tasks, Ying et al. (2026) "
            "observed that passive skills were ignored in 52% of default runs and constraint-heavy front-end skills moved Vendi Score (Friedman & "
            "Dieng, 2023) by less than 0.02 while shrinking variety by 0.46 to 3.07 on slides and posters."
        )},
        {"type": "h2", "text": "Test-Time Configuration Sampling"},
        {"type": "p", "text": (
            "Zhang et al. (2026a) introduced Verbalized Sampling, prompting models to emit candidate options with subjective typicality probabilities "
            "before selecting low-probability tails (yielding 1.6×–2.1× creative text gains). Two 2026 studies adapted decoupled selection to UI "
            "generation: Triaridis et al. (2026) mined WebSight and Design2Code attributes to raise GPT-5.5 screenshot Vendi diversity from 2.446 to "
            "4.116 on static pages (while explicitly omitting usability and functionality checks), and Zhang et al. (2026b) paired multi-theme proposal "
            "passes with external softmax selection (τ = 2.0) to raise explored UI themes from 1.00 to 2.87. Neither study tests whether in-context "
            "Verbalized Sampling inside a single `SKILL.md` preserves diversity under a style-aligned agent harness, nor compares self-sampling against "
            "an externally seeded WCAG-filtered sampler, negative bans, and a byte-matched irrelevant control with full craft equivalence testing."
        )},

        {"type": "h1", "text": "Methodology"},
        {"type": "h2", "text": "Experimental Matrix, Harness Scope, and Bare-API Reference"},
        {"type": "p", "text": (
            "Our confirmatory design crosses 3 model pairings × 7 inline skill arms × 12 stratified tasks × 3 replicates (*N* = 756), plus a "
            "120-run delivery ablation on Gemini-4-Hydrogen-Low (5 conditions × 12 tasks × 2 replicates with skills mounted under `.agents/skills/` "
            "alongside local `database`, `references`, and `scripts` subdirectories). The three complete arms span one commercial coding agent harness—"
            "Gemini-4-Hydrogen-Low invoked via Antigravity (`agy`) CLI—and two bare-API local open-weight models—Qwen2.5-Coder-3B and Llama-3.2-3B "
            "invoked via Ollama (`/api/chat` with 8,192 context tokens, 3,072 max output tokens, temperature 0.7, and deterministic CRC32 seeds). "
            "All 12 prompts come verbatim from Design Theater (Imteyaz et al., 2026), balanced evenly across four tasks per complexity tier: Tier 1 "
            "Structural (`task1.1` Morning Brew café, `task1.2` EduPath learning, `task1.4` Riverside University, `task1.6` Wanderlust travel), Tier 2 "
            "Styling (`task2.1` Essence jewelry, `task2.3` RebelRoots food, `task2.6` MedTech clinical AI, `task2.7` PixelCraft agency), and Tier 3 "
            "Functional (`task3.1` Bella Vista dining, `task3.2` CodeCraft docs, `task3.5` ProjectMaster SaaS, `task3.8` AutoHub marketplace)."
        )},
        {"type": "p", "text": (
            "Because Antigravity CLI injects an internal agent wrapper averaging 22,327–24,513 input tokens in inline mode (versus 302–3,304 on bare "
            "Ollama calls) and does not expose `temperature` or `seed`, all cross-model inferences compare **model-plus-harness pairings** rather than "
            "isolated weights. To check baseline behavior on a larger open-weight model via a bare API, we added an exploratory Groq supplement using "
            "GPT-OSS-120B (low reasoning effort, temperature 0.7). Free-tier Groq quotas (200,000 tokens/day and an 8,000 tokens/request cap) halted "
            "collection after 41 attempted runs: 36/36 `C0` baselines and 2/5 `C1` runs succeeded, while three `C1` multi-turn retries triggered HTTP 413 "
            "payload limits on `task1.1`. We analyze the balanced 876-run matrix separately from the 38-page bare-API 120B reference."
        )},
        {"type": "h2", "text": "Frozen Conditions and the 19,825-State Configuration Sampler"},
        {"type": "p", "text": (
            "Every arm requested a self-contained single-file webpage (`index.html`, inline CSS/JS, zero external CDN URLs or remote assets). Whenever a "
            "model paused at an approval gate or omitted HTML on Turn 1, the experiment runner (Appendix C) sent one fixed autonomous continuation prompt. Seven "
            "conditions were frozen before data collection (full texts appear in Appendix A): `C0` (no skill); `C1` (a curated 6,157-byte anti-slop "
            "skill created by the author prior to this study—verified distinct from OpenSkillEval's report skill—forbidding indigo SaaS gradients, "
            "default system fonts, cliché bento rows, and untokenized colors while requiring `:root` CSS variables); `C2` (a 6,064-byte irrelevant "
            "PostgreSQL WAL maintenance guide, -1.51% byte delta, zero web rules); `C3a` (a 289-byte narrow rule banning warm cream/beige backgrounds "
            "such as `#faf6f0`, `#f6f4ef`, `#f5f5dc`, `#faf7f2`); `C3b` (a 320-byte broader rule banning warm cream, beige, and pale off-white/light-gray "
            "backgrounds including `#f4f4f9`, `#f7f7f7`, and `#f2f2f2`); `C4a` (in-context Verbalized Sampling directing the LLM to list five 6-axis "
            "designs with typicality weights summing to 1.00 and implement an option with *p* ≤ 0.15); and `C4b` (an external deterministic PRNG "
            "selecting one configuration uniformly from **19,825 valid combinations** across 10 palettes, 5 typography stacks, 5 hero "
            "compositions, 5 section rhythms, 4 corner geometries, and 5 interactive signature widgets after filtering pairs below WCAG 2.1 contrast "
            "4.5:1; full taxonomy in Appendix B). Automated checks verify rendered adherence in `[0, 1]` to assigned hexes, heading fonts, and radii."
        )},
        {"type": "h2", "text": "Browser Probing, Diversity Metrics, and Statistical Tests"},
        {"type": "p", "text": (
            "All generated pages rendered in headless Chromium CDP sessions (25 s timeout, native dialogs stubbed; Appendix C) at `1440 × 900`, "
            "`1200 × 1200`, and `390 × 844`, probing 860/860 valid core runs and 38/38 Groq runs cleanly. We track two operational craft scores in "
            "`[0, 1]`: **Accessibility Hygiene** (7 checks covering WCAG ≥ 4.5:1 contrast, desktop/mobile overflow, semantic landmarks, and visible "
            "`<h1>`) and **Functional Interaction** (automated clicking of up to 6 interactive controls such as tabs, filters, drawers, and forms while "
            "verifying DOM mutations and zero runtime JavaScript errors)."
        )},
        {"type": "p", "text": (
            "Pre-specified primary diversity outcomes measure strictly **within-prompt replicate variation** (3 replicates inline; 2 in ablation) "
            "over `1440 × 900` screenshots: (1) **DHI<sub>CLIP</sub>**, mean pairwise cosine distance of L2-normalized OpenCLIP ViT-B-32 embeddings, "
            "and (2) **Vendi<sub>CLIP</sub>**, per-task Vendi Score (Friedman & Dieng, 2023) over those embeddings. Secondary outcomes comprise 432-D "
            "perceptual LAB/edge distance (**DHI<sub>432</sub>**, validated against OpenCLIP across *n* = 2,447 within-prompt pairs: Spearman ρ = 0.365, "
            "*p* = 5.93 × 10<sup>-78</sup>), circular CIELCh hue Earth Mover's Distance (**DHI<sub>Color</sub>**), normalized Zhang and Shasha (1989) "
            "DOM tree edit distance (**DHI<sub>Layout</sub>**), and categorical aesthetic clustering (canvas palette family, heading font group, Shannon "
            "entropy *H*, and Herfindahl index *HHI*). Hypothesis testing uses task-clustered two-sided paired Wilcoxon signed-rank tests (*n* = 12 "
            "tasks/model; *n* = 36 pooled) with Holm–Bonferroni familywise control (*p*<sub>Holm</sub>), rank-biserial effect sizes (*r*<sub>rb</sub>), "
            "TOST paired equivalence tests (±0.05 automated craft; ±0.5 on 1–5 VLM scales), exchangeable task-clustered GEE alongside cross-classified "
            "MixedLM models, and zero-imputed intention-to-treat (ITT) failure sensitivity analyses. Unit tests verify all metrics, sampler bounds, "
            "TOST, ITT, and rater tooling (12/12 passing)."
        )},
        {"type": "h2", "text": "Blinded Multi-Provider VLM Judge Protocol and Ethics Exemption"},
        {"type": "p", "text": (
            "To avoid single-judge bias without recruiting human subjects, three independent frontier vision-language models from separate providers—"
            "Anthropic **Sonnet 5.5**, Google **Gemini Neon**, and OpenAI **ChatGPT 6**—evaluated anonymized offline HTML packets (Appendix C "
            "with private blind-key tables stored offline). Each judge independently rated three blinded modules in shuffled order with zero visibility into "
            "model identity, delivery mode, condition, or peer judge scores: **Part A** (156 single pages, 6 per cell across all 26 model-delivery-"
            "condition groups, scored 1–5 on Visual Hierarchy, Typography/Contrast, Domain Fit, Task Fulfillment, and Perceived Originality; Appendix C), "
            "**Part B** (60 stratified same-task pairs scored 1–5 on visual similarity), and **Part C** (60 pages classified into palette family and "
            "layout structure to audit automated heuristics). Because all evaluators were commercial AI models operating solely on synthetic webpages, "
            "human-subjects IRB review, participant recruitment, and compensation do not apply; validating these VLM judgments against human UX "
            "practitioners remains an explicit direction for future work."
        )},

        {"type": "h1", "text": "Results"},
        {"type": "h2", "text": "Completion, Failure Analysis (ITT), Functional Probing, and Token Overhead"},
        {"type": "p", "text": (
            "Of 876 scheduled Track B runs, 860 yielded valid webpages (98.2%): 252/252 inline and 120/120 skill-tree runs on Gemini-4-Hydrogen-Low, "
            "252/252 on Llama-3.2-3B, and 236/252 (93.7%) on Qwen2.5-Coder-3B. Qwen's 16 missing-HTML failures (0–4 per condition) showed no association "
            "with skill arm relative to `C0` (Fisher exact *p* ≥ .614). Interactive functionality cleanly separated model tiers (Table 1): Gemini scored "
            "0.986–1.000 across all arms, GPT-OSS-120B reached 0.875 in `C0`, and both 3B local models trailed substantially (0.626–0.706 per-protocol "
            "and 0.574–0.667 ITT on Qwen; 0.667–0.731 on Llama; GEE *p* < .0001 vs. Gemini). Approval-gate pauses stayed at 0% across all Gemini inline "
            "runs (4% once in `C0` skill-tree) but surged to 28%–56% for the 3B models under verbose `C1` and `C2` instructions."
        )},
        {
            "type": "table",
            "label": "Table 1",
            "title": "Operational Summary, Completion Rates, Token Overhead, CSS Tokenization, and ITT Functional Scores",
            "headers": ["Model", "Deliv", "Condition", "Valid", "Gate", "In / Out Tok", "Bytes", "Vars", "Func ITT"],
            "rows": t1_rows,
            "col_widths": [1.22, 0.58, 0.95, 0.44, 0.42, 1.27, 0.54, 0.42, 0.66],
            "font_size": 7.5,
            "note": "Primary confirmatory sample spans 876 scheduled runs (860 valid). Func ITT assigns 0.0 to no-HTML/error runs. GPT-OSS-120B (Sup.) reports unbalanced C0/C1 Groq API runs.",
        },
        {"type": "h2", "text": "H1: Narrow Versus Broad Bans Drive Model-Specific Default Displacement"},
        {"type": "p", "text": (
            "Across the pooled three-model inline corpus (*n* = 36 task clusters), neither the narrow cream ban (`C3a` vs. `C0`: DHI<sub>CLIP</sub> "
            "+0.001, *p*<sub>Holm</sub> = 1.000) nor the broader neutral ban (`C3b` vs. `C0`: -0.001, *p*<sub>Holm</sub> = 1.000) lifted within-prompt "
            "diversity (Tables 2 and 4; Figure 2). Craft stayed statistically equivalent on hygiene (`C3a` vs. `C0` *p*<sub>TOST</sub> = .035; `C3b` vs. "
            "`C3a` *p*<sub>TOST</sub> = .005) and functional interaction (`C3b` vs. `C0` *p*<sub>TOST</sub> = .036). "
            "Palette distributions explain why bans failed to broaden variety (Figure 3, Table 3): on Gemini, `C0` clustered in Warm Cream (24/36, 66.7%, "
            "*H* = 1.00). Removing cream under `C3a` drove Warm Cream to 0/36 while pushing **61.1% (22/36) directly into Pale Gray**. Escalating to "
            "`C3b` eliminated Pale Gray (0/36) as well, shunting **61.1% (22/36) into Dark Obsidian and 33.3% (12/36) into White (Tokenized)** and "
            "compressing palette entropy to *H* = 0.83 (*HHI* = 0.49)."
        )},
        {"type": "p", "text": (
            "The bare-API open-weight models exhibited a different baseline prior: `C0` runs on Qwen2.5-Coder-3B (30/33 = 90.9%), Llama-3.2-3B "
            "(30/36 = 83.3%), and GPT-OSS-120B (21/36 = 58.3%, alongside 86.1% system sans and 80.6% three-card rows) anchored in Pale Gray rather "
            "than Warm Cream. Because Qwen lacked Gemini's warm editorial prior, `C3a` shifted Qwen partly toward Warm Cream (14/33, lifting "
            "DHI<sub>Color</sub> +19.57, *p*<sub>Holm</sub> = .044). Curated `C1` boosted Gemini's CSS custom properties (25.4 vs. 16.3) and pooled "
            "hygiene (+0.062, *p*<sub>Holm</sub> = .027) without improving OpenCLIP diversity (+0.015, *p*<sub>Holm</sub> = 1.000)."
        )},
        {
            "type": "table",
            "label": "Table 2",
            "title": "Within-Prompt Diversity (Vendi<sub>CLIP</sub>, DHI<sub>CLIP</sub>, DHI<sub>432</sub>, Color EMD), Hygiene (Per-Protocol / ITT), and Functional Craft",
            "headers": ["Model", "Deliv", "Condition", "Vendi", "DHI<sub>CLIP</sub> [95% CI]", "DHI<sub>432</sub> [95% CI]", "Color", "Hygiene (ITT)", "Func"],
            "rows": t2_rows,
            "col_widths": [1.04, 0.54, 0.81, 0.42, 1.02, 1.02, 0.41, 0.78, 0.46],
            "font_size": 7.5,
            "note": "Primary inline CIs use 2,000 task-cluster bootstrap resamples. Hygiene (ITT) reports per-protocol valid mean (and zero-imputed ITT mean).",
        },
        {
            "type": "figure",
            "label": "Figure 2",
            "title": "Within-Prompt OpenCLIP Cosine Distance, 432-D Perceptual Distance, and CIELCh Color Distance Across Conditions",
            "path": str(FIGURES_DIR / "fig2_diversity_by_condition.png"),
            "width_in": 6.15,
            "note": "Bars show task-clustered inline means across 12 Design Theater prompts with 95% bootstrap confidence intervals.",
        },
        {
            "type": "figure",
            "label": "Figure 3",
            "title": "Rendered Canvas Palette Family Proportions Expose Condition-Driven Default Displacement Across Models",
            "path": str(FIGURES_DIR / "fig3_default_displacement.png"),
            "width_in": 6.15,
            "note": "Gemini shifts Warm Cream (C0) -> Pale Gray (C3a) -> Dark Obsidian/White (C3b) and 100% Warm Cream (C4a); C4b restores multi-palette variety. Llama C2 compresses into stripped plain white (hatched).",
        },

        {"type": "h2", "text": "H2: Self-Estimated Collapse Versus Externally Seeded Taxonomy Sampling"},
        {"type": "p", "text": (
            "Self-estimated Verbalized Sampling (`C4a`) and externally seeded sampling (`C4b`) diverged sharply by model pairing, producing significant "
            "model-by-condition interactions in GEE and MixedLM (Llama × `C4b` -0.205, *p* < .0001; Qwen × `C4b` -0.109, *p* = .006 / MixedLM *p* = .002). "
            "On Gemini-4-Hydrogen-Low, **`C4a` collapsed 36 of 36 inline runs (100%, *H* = 0.00, *HHI* = 1.00) and 24 of 24 skill-tree runs onto Warm "
            "Cream**, lowering color variety below `C1` (-8.11, *p*<sub>Holm</sub> = .034). Switching to external PRNG sampling (`C4b`) achieved 1.00 "
            "sampler adherence on Gemini and lifted every visual metric substantially over both `C1` (DHI<sub>CLIP</sub> +0.187, Vendi<sub>CLIP</sub> "
            "+0.464, DHI<sub>432</sub> +0.437, DHI<sub>Color</sub> +35.33; all *p*<sub>Holm</sub> = .005, *r*<sub>rb</sub> = +1.00) and `C4a` "
            "(DHI<sub>CLIP</sub> +0.150, Vendi<sub>CLIP</sub> +0.358, *p*<sub>Holm</sub> = .005). Palette entropy doubled to 1.52 inline (1.86 in "
            "skill-tree) at 0.991 functional interaction (TOST equivalent to `C1`, `C4a`, and `C0`, all *p*<sub>TOST</sub> ≤ .002) and 0.963 hygiene "
            "(*p*<sub>Holm</sub> = .049 vs. `C0`)."
        )},
        {"type": "p", "text": (
            "Both 3B local models struggled to satisfy all six `C4b` constraints simultaneously (0.75 adherence on Qwen, 0.46 on Llama). As Figure 4 "
            "demonstrates, Llama's high raw DHI<sub>CLIP</sub> (0.45–0.50) stems from erratic CSS failures and low hygiene (0.64–0.80), leaving only "
            "Gemini + `C4b` in the high-diversity, high-craft Pareto frontier (DHI<sub>CLIP</sub> = 0.455, hygiene = 0.963, functional = 0.991). "
            "Even across the three-model pool (*n* = 36), `C4b` exceeded `C1` on Vendi<sub>CLIP</sub> (+0.189, *p*<sub>Holm</sub> = .025), "
            "DHI<sub>432</sub> (+0.286, *p*<sub>Holm</sub> < .001), and DHI<sub>Color</sub> (+21.10, *p*<sub>Holm</sub> < .001) at TOST-equivalent "
            "hygiene (*p*<sub>TOST</sub> = .049), and exceeded `C0` on both primary CLIP outcomes with equivalent functionality (*p*<sub>TOST</sub> = .010)."
        )},
        {
            "type": "figure",
            "label": "Figure 4",
            "title": "Empirical Diversity–Hygiene and Diversity–Functional Frontiers Across Model Families and Skill Arms",
            "path": str(FIGURES_DIR / "fig4_craft_and_functional.png"),
            "width_in": 6.25,
            "note": "Only Gemini + C4b occupies the high-diversity, high-hygiene (>=0.96), and near-ceiling functional (>=0.99) Pareto frontier.",
        },

        {"type": "h2", "text": "H3: Length-Matched Controls and Inline Versus Skill-Tree Delivery"},
        {"type": "p", "text": (
            "Appending 6,064 bytes of irrelevant PostgreSQL documentation (`C2`) left Gemini virtually unchanged (DHI<sub>CLIP</sub> +0.000 vs. `C0`, "
            "*p*<sub>Holm</sub> = 1.000; hygiene 0.891 vs. 0.890, *p*<sub>TOST</sub> = .002). In contrast, `C2` compressed Llama-3.2-3B heavily: "
            "**66.7% (24/36) of Llama `C2` renders collapsed into stripped plain white HTML**—mirroring `C1` (21/36 = 58.3%)—reducing color distance "
            "(-14.27 vs. `C0`, unadjusted *p* = .021) while inflating WCAG contrast hygiene (+0.161, *p*<sub>Holm</sub> = .010) merely because unstyled "
            "black text on white satisfies contrast rules. Across the three-model pool, `C1` outperformed `C2` on DHI<sub>432</sub> (+0.117, "
            "*p*<sub>Holm</sub> = .027) at TOST-equivalent hygiene (*p*<sub>TOST</sub> = .006) and functionality (*p*<sub>TOST</sub> = .009), showing "
            "that semantic design rules partially buffer length distortion. On Gemini's 120-run delivery ablation, GEE and MixedLM confirmed null "
            "differences between inline and workspace skill-tree delivery on DHI<sub>CLIP</sub> (+0.011, GEE *p* = .121 / MixedLM *p* = .405), "
            "DHI<sub>432</sub> (*p* = .818 / .917), hygiene (*p* = .978 / .987), and functionality (*p* = .558 / .878); Vendi<sub>CLIP</sub> is "
            "mechanically lower (-0.351) only because the ablation used *n* = 2 replicates per task (maximum 2.0) versus *n* = 3 inline (maximum 3.0)."
        )},
        {
            "type": "table",
            "label": "Table 3",
            "title": "Aesthetic Concentration, Default Mode Shifts, Entropy (H), HHI, and External Sampler Adherence",
            "headers": ["Model", "Condition", "n", "k", "Top-1 Palette (Share)", "Top-1 Style Signature (Share)", "H", "HHI", "Adh"],
            "rows": t3_rows,
            "col_widths": [1.05, 0.85, 0.30, 0.30, 1.15, 1.49, 0.42, 0.44, 0.50],
            "font_size": 7.5,
            "note": "H and HHI reflect palette family concentration across k observed clusters. Style signatures combine palette, heading font, and layout structure. C4b Adh measures compliance with assigned 6-axis configurations.",
        },
        {
            "type": "table",
            "label": "Table 4",
            "title": "Pre-Specified Paired Wilcoxon Signed-Rank Contrasts (Raw p / Holm p) and TOST Equivalence Checks (±0.05)",
            "headers": ["Scope", "Contrast", "DHI<sub>CLIP</sub> (p/Holm)", "Vendi<sub>CLIP</sub> (p/Holm)", "DHI<sub>432</sub> (p/Holm)", "Hygiene TOST", "Func TOST"],
            "rows": t4_rows,
            "col_widths": [1.05, 1.30, 1.25, 1.25, 1.25, 1.45, 1.45],
            "font_size": 8.0,
            "landscape": True,
            "note": "Pooled pairs n = 36 (12 tasks x 3 inline models); Gemini n = 12 tasks. Eq = TOST 90% CI inside [-0.05, +0.05] (*p*<sub>TOST</sub> < .05); NE = equivalence not established.",
        },

        {"type": "h2", "text": "Blinded Multi-Provider VLM Evaluation, Same-Family Bias Check, and Classifier Audit"},
        {"type": "p", "text": (
            "The three blinded frontier VLM judges (Sonnet 5.5, Gemini Neon, and ChatGPT 6) achieved high inter-judge agreement across all 156 "
            "evaluation screens (Tables 5 and 6): visual hierarchy (ICC(2,1) = 0.912, ICC(2,*k*) = 0.969), typography and contrast (0.883 / 0.958), "
            "task fulfillment (0.876 / 0.955), domain fit (0.818 / 0.931), and perceived originality (0.767 / 0.908). Across the 60 stratified same-task "
            "pairs, blinded VLM visual dissimilarity correlated positively with every automated diversity metric (DHI<sub>432</sub> ρ = 0.582, "
            "DHI<sub>Color</sub> ρ = 0.522, DHI<sub>CLIP</sub> ρ = 0.507, DHI<sub>Layout</sub> ρ = 0.351; all *p* ≤ .006). Across all 156 single pages, "
            "VLM visual craft (ρ = 0.736), task fulfillment (ρ = 0.776), and originality (ρ = 0.789) tracked automated functional scores closely "
            "(all *p* < 10<sup>-27</sup>), cleanly separating Gemini (4.02–4.48 craft) from Qwen2.5-Coder-3B (1.46–1.85) and Llama-3.2-3B (1.31–1.56)."
        )},
        {"type": "p", "text": (
            "Paired TOST checks (±0.5 margins on 1–5 scales) confirmed that `C4b` preserved VLM-judged visual craft and task fulfillment relative to "
            "both `C1` (visual Δ = -0.01, 90% CI [-0.30, +0.28], *p*<sub>TOST</sub> = .007; task Δ = +0.12, 90% CI [-0.13, +0.38], *p*<sub>TOST</sub> = .014) "
            "and `C4a` (visual Δ = -0.00, *p*<sub>TOST</sub> = .019; task Δ = -0.04, *p*<sub>TOST</sub> = .011), while lifting Gemini inline originality "
            "over `C0`, `C3a`, and `C1` (3.72 vs. 3.28, 2.89, and 3.50). Inline versus skill-tree differences on VLM craft remained null under GEE and "
            "MixedLM (visual -0.037, *p* = .424 / .821; task +0.013, *p* = .863 / .820). To rule out potential Google-judging-Google self-preference "
            "between Gemini Neon and Gemini-4-Hydrogen-Low, leave-one-judge-out sensitivity checks across all three two-judge subsets (including the "
            "non-Google pair Sonnet 5.5 and ChatGPT 6) confirmed the identical model ranking (Gemini 4.10–4.30 > Qwen 1.50–1.81 > Llama 1.24–1.53), "
            "significant convergence with DHI<sub>CLIP</sub> (ρ = 0.442–0.499, all *p* ≤ .0004) and automated functional score (ρ = 0.726–0.789), and "
            "C4b vs. C1 TOST equivalence (*p*<sub>TOST</sub> ≤ .048 across all pairs; excluding the highest-scoring Gemini evaluator yields "
            "*p*<sub>TOST</sub> ≤ .023 across every C4b vs. C1 and C4b vs. C4a visual and task check). In the 60-page classifier audit (Part C), judge majority labels "
            "strongly validated our canvas palette classifier (83.3% accuracy, 50/60, κ = 0.778) but flagged poor agreement on the heuristic layout "
            "classifier (31.7%, 19/60, κ = 0.136) because nested three-card sections triggered the three-card-row heuristic inside multi-band landing pages (23/60 "
            "discrepancies). All displacement conclusions therefore rest on the validated palette classifier and continuous perceptual/DOM metrics."
        )},
        {
            "type": "table",
            "label": "Table 5",
            "title": "Blinded Three-Provider VLM Judge Means Across Model, Delivery, and Condition (n = 156 Screens, 1–5 Scale)",
            "headers": ["Model", "Deliv", "Condition", "n", "Visual Craft", "Task Fulfill.", "Originality"],
            "rows": t5_rows,
            "col_widths": [1.30, 0.78, 1.32, 0.45, 0.90, 0.90, 0.85],
            "font_size": 8.0,
            "page_break_before": True,
            "note": "Means across three independent VLM judges (Sonnet 5.5, Gemini Neon, ChatGPT 6). Visual Craft averages Visual Hierarchy, Typography/Contrast, and Domain Fit.",
        },
        {
            "type": "table",
            "label": "Table 6",
            "title": "VLM Judge Reliability (ICC), Automated Metric Convergent Validity, Classifier Audit, and Quality TOST (±0.5)",
            "headers": ["Validation Domain", "Metric / Contrast", "n", "Primary Result", "Secondary / Test"],
            "rows": t6_rows,
            "col_widths": [1.25, 2.05, 0.45, 1.35, 1.40],
            "font_size": 8.0,
            "page_break_before": True,
            "note": "TOST evaluates quality equivalence within ±0.5 margins across matched task-model blocks evaluated by the blinded VLM judge panel.",
        },

        {"type": "h1", "text": "Discussion"},
        {"type": "h2", "text": "Mechanisms of Default Displacement and Second-Order Mode Collapse"},
        {"type": "p", "text": (
            "Our 860-page corpus reconciles why aggregate web skill benchmarks record near-zero diversity gains (Ying et al., 2026) even when users "
            "observe sharp palette shifts. Negative bans (`C3a`, `C3b`) act as local mode-pruning operators rather than flattening a model's "
            "style prior. Prohibiting Gemini's Warm Cream canvas pushed probability mass directly into its nearest neutral neighbor, Pale Gray (61.1%); "
            "widening the ban across light neutral hexes drove mass straight into Dark Obsidian (61.1%) and tokenized pure white (33.3%), cutting "
            "palette entropy down to 0.83. Worse, ungrounded Verbalized Sampling (`C4a`) suffered total second-order collapse inside the style-aligned "
            "commercial harness: Gemini repeatedly judged an archival warm-cream editorial style to satisfy the *p* ≤ 0.15 novelty threshold and emitted "
            "identical palette choices across all 60 inline and ablation runs (*H* = 0.00). Decoupling aesthetic selection through an external seeded "
            "WCAG-filtered PRNG (`C4b`) was the only intervention that broke prior lock-in on the frontier harness—doubling palette entropy and yielding "
            "large OpenCLIP and Vendi gains (*r*<sub>rb</sub> = +1.00) at statistically equivalent hygiene, functional rate, and VLM-judged craft—extending "
            "prior two-stage results (Triaridis et al., 2026; Zhang et al., 2026b) directly to single-file `SKILL.md` execution."
        )},
        {"type": "h2", "text": "Scope Boundaries, Harness Confounds, and Practical Guidance"},
        {"type": "p", "text": (
            "Four methodological boundaries govern interpretation. First, while our 120-run Gemini ablation established null differences between inline "
            "and workspace skill-tree delivery, the Antigravity CLI adds ~22k–24k wrapper tokens and hides decoding parameters compared with bare Ollama "
            "and Groq APIs; our frontier findings therefore represent a rigorous case study of one commercial agent harness rather than a cross-vendor "
            "frontier generalization, and testing `C3a`–`C4b` on additional bare-API 30B–120B or frontier endpoints remains important future work. "
            "Second, Groq free-tier limits constrained our bare-API 120B supplement to 38 pages (`C0` baseline and partial `C1`), while local hardware "
            "capped full 7-arm open-weight testing at 3B models exhibiting low craft (1.31–1.85) and partial `C4b` compliance (46%–75%). Third, our "
            "quality, similarity, and classifier audits used three independent frontier VLM judges (Sonnet 5.5, Gemini Neon, ChatGPT 6) rather than "
            "human designers; leave-one-judge-out checks rule out same-family Google bias, yet human UX validation remains necessary. Fourth, while "
            "continuous visual metrics and our palette classifier (83.3%, κ = 0.778) proved reliable, DOM layout heuristics failed (κ = 0.136), "
            "indicating that structural clustering should rely on vision embeddings or visual tree partitioning. Practically, skill authors should pair "
            "tokenized craft scaffolds (`C1`) with external seeded taxonomy samplers (`C4b`) rather than relying on negative bans or LLM self-sampling."
        )},

        {"type": "h1", "text": "Conclusion"},
        {"type": "p", "keep_together": True, "text": (
            "Negative design bans in `SKILL.md` instructions do not solve generative UI homogenization; on a commercial coding agent harness, narrow and "
            "broad bans merely displace outputs across adjacent house defaults, while in-context Verbalized Sampling suffers 100% second-order palette "
            "collapse. Breaking visual convergence without sacrificing accessibility hygiene, interactive functionality, or multi-provider VLM-judged "
            "craft requires pairing tokenized engineering guardrails with an external, contrast-filtered configuration sampler, leaving bare-API frontier "
            "replication and human-subject UX evaluation as clear next steps."
        )},
        {"type": "h1", "text": "Conflicts of Interest"},
        {"type": "p", "keep_together": True, "text": (
            "The author (Subash Bhatta) created the evaluated `C1` anti-slop design skill prior to this study and verified that it is unrelated to "
            "OpenSkillEval's report-generation skill. To guard against self-preference bias, all skill payloads and hypotheses were frozen prior to "
            "data collection, all primary comparisons used pre-specified statistical tests and equivalence margins, and all qualitative evaluations were "
            "conducted by three blinded frontier vision-language judges from independent providers (Sonnet 5.5, Gemini Neon, and ChatGPT 6) with "
            "leave-one-judge-out verification. The author declares no competing financial interests or external funding influencing this work."
        )},
    ]

    references = [
        "Friedman, D., & Dieng, A. B. (2023). The Vendi Score: A diversity evaluation metric for machine learning. *Transactions on Machine Learning Research*. https://arxiv.org/abs/2210.02410",
        "Goree, S., Doosti, B., Crandall, D. J., & Su, N. M. (2021). Investigating the homogenization of web design: A mixed-methods approach. In *Proceedings of the 2021 CHI Conference on Human Factors in Computing Systems* (Article 536, pp. 1–14). ACM. https://doi.org/10.1145/3411764.3445156",
        "Han, T., Zhang, Y., Song, W., Shang, Y., Fang, C., Chen, Z., Sun, Y., & Hu, L. (2026). SWE-Skills-Bench: Do agent skills actually help in real-world software engineering? *arXiv Preprint arXiv:2603.15401*. https://arxiv.org/abs/2603.15401",
        "Imteyaz, K., Rajpal, N., Shaikh, K., Muller, M., & Savage, S. (2026). Design Theater: Evaluating the gap between user-facing design reasoning and implementation in generative UI tools. *arXiv Preprint arXiv:2607.22928*. https://arxiv.org/abs/2607.22928",
        "Li, X., Chen, W., Liu, Y., Zheng, S., Chen, X., He, Y., Li, Y., You, B., Shen, H., Sun, J., Wang, S., Zeng, Q., Wang, D., Zhao, X., Wang, Y., Ben Chaim, R., Di, Z., Gao, Y., He, J., ... Lee, H.-c. (2026). SkillsBench: Benchmarking how well agent skills work across diverse tasks. *arXiv Preprint arXiv:2602.12670*. https://arxiv.org/abs/2602.12670",
        "Rusia, A., Bhole, A., Gupta, P., & Dey, D. (2026). Design Creativity Bench: Measuring creativity in LLM-generated UI. *arXiv Preprint arXiv:2610.11539*. https://arxiv.org/abs/2610.11539",
        "Shin, D., Gao, A., Pang, R. Y., Lee, J., Reinecke, K., & Tseng, E. (2026). Interrogating design homogenization in web vibe coding. *arXiv Preprint arXiv:2603.13036*. https://arxiv.org/abs/2603.13036",
        "Triaridis, K., Sharp, M. E., & Jojic, N. (2026). Mine, sample, render: Test-time diversity alignment of generative models. *arXiv Preprint arXiv:2610.21185*. https://arxiv.org/abs/2610.21185",
        "Wei, J., & Maalej, W. (2026). DesignSpecs: A DESIGN.md dataset of visual design specifications for AI agents. *arXiv Preprint arXiv:2611.17713*. https://arxiv.org/abs/2611.17713",
        "Yang, Z., & Fan, D. (2026). Signal or noise? A benchmark study of agent skills in web development. *arXiv Preprint arXiv:2608.23067*. https://arxiv.org/abs/2608.23067",
        "Ying, J., Ai, B., Tang, W., Liu, S., & Cao, Y. (2026). OpenSkillEval: Automatically auditing the open skill ecosystem for LLM agents. *arXiv Preprint arXiv:2605.23657*. https://arxiv.org/abs/2605.23657",
        "Zhang, J., Yu, S., Chong, D., Sicilia, A., Tomz, M. R., Manning, C. D., & Shi, W. (2026a). Verbalized Sampling: How to mitigate mode collapse and unlock LLM diversity. *Proceedings of the International Conference on Machine Learning (ICML)*. https://arxiv.org/abs/2510.01171",
        "Zhang, K., & Shasha, D. (1989). Simple fast algorithms for the editing distance between trees and related problems. *SIAM Journal on Computing*, 18(6), 1245–1262. https://doi.org/10.1137/0218082",
        "Zhang, Y., Bui, N. D. Q., Evangelopoulos, G., & Benard, A. (2026b). Enabling creative exploration for vibe design agents. *arXiv Preprint arXiv:2609.15078*. https://arxiv.org/abs/2609.15078",
    ]

    # Appendix A-C on fresh page after References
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
        ["Blinding & Independence", "Identical offline HTML packets (`rater_1.html`–`rater_3.html`) with independently shuffled item orders, SHA-256 blind IDs, zero model/condition metadata, and offline private keys (`human_eval_key_PRIVATE.csv`, `pair_eval_key_PRIVATE.csv`) scored independently by Sonnet 5.5, Gemini Neon, and ChatGPT 6."],
    ]

    def _ascii_box(s: str) -> str:
        return s.replace("–", "--").replace("—", "---").replace("≤", "<=").replace("≥", ">=")

    appendix = [
        {"type": "h1", "text": "Appendix", "page_break_before": True},
        {"type": "h2", "text": "Appendix A: Frozen Experimental Condition Texts (Verbatim)"},
        {"type": "p", "first_indent": 0.0, "line_spacing": 1.15, "font_size": 10.5, "text": (
            f"All instruction arms were frozen prior to experiment execution and archived verbatim in the arXiv ancillary bundle (`anc/`) and public repository "
            f"(https://github.com/bhattasubash/research-paper), including C1 (6,157 bytes, SHA-256 prefix `{_sha(c1_txt)}`) and the C2 PostgreSQL WAL control "
            f"(6,064 bytes, `{_sha(c2_txt)}`). Below are the complete intervention texts for C3a, C3b, C4a, and the C4b runtime template rendered in shaded monospace boxes."
        )},
        {"type": "h3", "text": "Condition C3a: Narrow Warm-Cream Canvas Ban (289 bytes)"},
        {"type": "code_box", "text": _ascii_box(c3a_txt)},
        {"type": "h3", "text": "Condition C3b: Broad Neutral Canvas Ban (320 bytes)"},
        {"type": "code_box", "text": _ascii_box(c3b_txt)},
        {"type": "h3", "text": "Condition C4a: In-Context Verbalized Sampling Skill (3,567 bytes)"},
        {"type": "code_box", "text": _ascii_box(c4a_txt)},
        {"type": "h3", "text": "Condition C4b: External Seeded Configuration Template (820 bytes)"},
        {"type": "code_box", "text": _ascii_box(c4b_txt)},

        {"type": "h2", "text": "Appendix B: Six-Axis Design Taxonomy and WCAG Constraints (C4b)", "page_break_before": True},
        {
            "type": "table",
            "label": "Table A1",
            "title": "Six-Axis Design Space and Deterministic Compatibility Rules Yielding 19,825 Valid Configurations",
            "headers": ["Taxonomy Axis / Filter", "Levels and Deterministic Constraints"],
            "rows": taxonomy_rows,
            "col_widths": [1.85, 4.65],
            "font_size": 8.5,
            "note": "Implemented in `research/scripts/sampler.py`; unit-tested across all 19,825 valid states for >= 4.5:1 canvas and surface contrast.",
        },

        {"type": "h2", "text": "Appendix C: Blinded VLM Judge Rubric and Artifact Inventory", "page_break_before": True},
        {
            "type": "table",
            "label": "Table A2",
            "title": "Blinded Evaluation Modules Scored by Sonnet 5.5, Gemini Neon, and ChatGPT 6",
            "headers": ["Evaluation Module", "Protocol and Scoring Anchors"],
            "rows": vlm_rubric_rows,
            "col_widths": [1.85, 4.65],
            "font_size": 8.5,
            "note": "Public repository: https://github.com/bhattasubash/research-paper. Scripts: `run_experiment.py`, `sampler.py`, `dom_probe.mjs`, `score_pages.py`, `analyze_results.py`, `human_eval_ui.py`, `analyze_human_eval.py`, `build_paper_figures.py`, `generate_latex_paper.py`, `generate_manuscript_spec.py`, `build_manuscript_docx.py`, and unit tests (`test_score_pages.py`, `test_track_b.py`).",
        },
    ]

    return {
        "layout_mode": "arxiv_single",
        "title": title_text,
        "title_page_lines": [
            "Subash Bhatta — Independent Researcher",
            "December 6, 2026",
            (
                "Disclosures & Artifacts: The author created the evaluated C1 anti-slop skill prior to this study (unrelated to OpenSkillEval's report skill). "
                "Blinded evaluations were performed by three independent frontier VLM judges (Sonnet 5.5, Gemini Neon, ChatGPT 6) with zero human subjects. "
                "Code and data: https://github.com/bhattasubash/research-paper."
            ),
        ],
        "abstract": abstract_text,
        "keywords": [
            "agent skills",
            "LLM web design",
            "default displacement",
            "external configuration sampling",
            "VLM-as-a-judge",
        ],
        "body": body,
        "references": references,
        "appendix": appendix,
    }


def _strip_tags(s: str) -> str:
    return re.sub(r"</?(?:sub|sup)>", "", s)


def audit_spec(spec: dict) -> None:
    abs_plain = _strip_tags(spec["abstract"])
    abs_words = len(abs_plain.split())
    print(f"Abstract word count: {abs_words} (target: 150-250)")
    assert 150 <= abs_words <= 250, f"Abstract word count {abs_words} outside [150, 250]!"

    prose_blocks = [spec["abstract"]] + [b.get("text", "") for b in spec["body"] if "text" in b]
    all_prose = _strip_tags("\n".join(prose_blocks))

    banned = [
        "delve", "leverage", "leveraging", "moreover", "furthermore", "utilize", "utilizing",
        "tapestry", "landscape", "game-changer", "cutting-edge", "paradigm", "testament",
        "pivotal", "realm", "holistic", "underscore", "intricate", "comprehensive",
        "seamless", "streamline", "myriad", "plethora", "beacon",
    ]
    hits = [w for w in banned if re.search(rf"\b{w}\b", all_prose, re.I)]
    assert not hits, f"Found disallowed AI cliche words: {hits}"

    # Ensure zero false human-rater claims
    false_human = re.findall(r"\bhuman\s+(?:rater|raters|evaluator|evaluators|evaluation|judge|judges)\b", all_prose, re.I)
    assert not false_human, f"Found inaccurate human-rater claim: {false_human}"

    # Ensure zero raw snake_case variable names anywhere in Abstract or Body prose
    snake_pat = re.compile(r"\b[a-zA-Z0-9]+_[a-zA-Z0-9_]+\b")
    snake_hits = snake_pat.findall(all_prose)
    assert not snake_hits, f"Raw snake_case leaked into prose: {Counter(snake_hits)}"

    # Ensure zero verbatim duplicated sentences (>= 12 words)
    sents = [re.sub(r"\s+", " ", s.strip()) for s in re.split(r"(?<=[.!?])\s+", all_prose) if len(s.split()) >= 12]
    dups = [s for s, c in Counter(sents).items() if c > 1]
    assert not dups, f"Duplicated sentences detected: {dups}"

    # Ensure figures exist
    for b in spec["body"]:
        if b["type"] == "figure":
            assert Path(b["path"]).exists(), f"Missing figure: {b['path']}"

    # Citation <-> Reference bijective check
    ref_text = "\n".join(spec["references"])
    cites = re.findall(
        r"([A-Z][A-Za-z-]+(?:\s+(?:&|and)\s+[A-Z][A-Za-z-]+|\s+et al\.)?(?:,\s+|\s+\()(?:19|20)\d{2}[ab]?)",
        all_prose,
    )
    missing_refs = []
    for c in set(cites):
        first_author = re.split(r"[,(\s]", c)[0]
        year = re.search(r"(?:19|20)\d{2}[ab]?", c).group(0)
        if first_author not in ref_text or year not in ref_text:
            missing_refs.append(c)
    unused_refs = []
    for ref in spec["references"]:
        surname = ref.split(",")[0].strip()
        year = re.search(r"\((?:19|20)\d{2}[ab]?\)", ref).group(0).strip("()")
        if surname not in all_prose or year not in all_prose:
            unused_refs.append(f"{surname} ({year})")
    print(f"Citations checked ({len(set(cites))} unique), missing: {missing_refs}, unused: {unused_refs}")
    assert not missing_refs, f"Unmatched citations: {missing_refs}"
    assert not unused_refs, f"Unused references: {unused_refs}"
    print("All manuscript audits PASSED (0 AI tells, 0 raw snake_case leaks, 0 duplicates, 0 false human claims).")


if __name__ == "__main__":
    spec = build_spec()
    audit_spec(spec)
    out_spec = OUT_DIR / "manuscript_spec.json"
    out_spec.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"Wrote verified manuscript spec -> {out_spec}")
