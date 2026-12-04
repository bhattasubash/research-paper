#!/usr/bin/env python3
"""Assemble the APA 7th IMRaD manuscript JSON spec directly from verified experiment outputs and run text/citation audits."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(r"c:\Users\SUBASH\Desktop\research paper")
SCORED = ROOT / "research" / "runs" / "full_combined" / "scored"
BLIND = ROOT / "research" / "runs" / "full_combined" / "blind"
OUT_DIR = ROOT / "research" / "outputs"


def _fmt_ci(d: dict, fmt: str = ".3f") -> str:
    return f"{d['mean']:{fmt}} [{d['ci_low']:{fmt}}, {d['ci_high']:{fmt}}]"


def build_spec() -> dict:
    man_all = pd.DataFrame(json.loads((ROOT / "research" / "runs" / "full_combined" / "manifest_all_180.json").read_text(encoding="utf-8")))
    pm = pd.read_csv(SCORED / "page_metrics.csv")
    bl = pd.read_csv(BLIND / "blind_scores.csv")
    ln = pd.read_csv(ROOT / "research" / "runs" / "full_combined" / "lint_compliance.csv")
    st = json.loads((SCORED / "analysis_stats.json").read_text(encoding="utf-8"))
    sm = json.loads((SCORED / "summary_metrics.json").read_text(encoding="utf-8"))

    df = pm.merge(bl[["id", "visual_hierarchy", "typography_contrast", "domain_fit", "functional_completeness", "blind_quality_score", "blind_pas_score"]], on="id")
    df = df.merge(ln[["id", "lint_clean", "lint_findings"]], on="id")

    cond_labels = {
        "C0_no_skill": "C0 No Skill",
        "C1_devkit": "C1 Devkit",
        "C2_length_control": "C2 Length Ctrl",
        "C3_one_line_ban": "C3 One-Line Ban",
        "C4_sampled_config": "C4 Sampled Cfg",
    }
    model_labels = {
        "gemini-4-hydrogen-low": "Gemini-4-H-Low",
        "llama3.2_3b": "Llama 3.2 3B",
        "qwen2.5-coder_3b": "Qwen 2.5 Coder 3B",
    }
    cond_order = ["C0_no_skill", "C2_length_control", "C3_one_line_ban", "C1_devkit", "C4_sampled_config"]
    model_order = ["gemini-4-hydrogen-low", "qwen2.5-coder_3b", "llama3.2_3b"]

    # Table 1: Operational Summary & Complexity (N = 180 runs, 176 valid pages)
    t1_rows = []
    for m in model_order:
        for c in cond_order:
            m_sub = man_all[(man_all["model"] == m) & (man_all["condition"] == c)]
            p_sub = df[(df["model"] == m) & (df["condition"] == c)]
            n_ok = int((m_sub["status"] == "ok").sum())
            n_tot = int(len(m_sub))
            t1_rows.append([
                model_labels[m],
                cond_labels[c],
                f"{n_ok}/{n_tot}",
                f"{m_sub['gate_paused'].mean() * 100:.0f}%",
                f"{m_sub['elapsed_sec'].mean():.1f}s",
                f"{m_sub['prompt_tokens'].mean():,.0f} / {m_sub['eval_tokens'].mean():,.0f}",
                f"{p_sub['html_bytes'].mean():,.0f}",
                f"{p_sub['word_count'].mean():.0f}",
                f"{p_sub['css_var_count'].mean():.1f}",
            ])

    # Table 2: Visual Diversity & Quality Across Conditions
    t2_rows = []
    for m in model_order:
        for c in cond_order:
            ci = st["condition_cis"][m][c]
            smc = sm[f"{m}__{c}"]
            p_sub = df[(df["model"] == m) & (df["condition"] == c)]
            t2_rows.append([
                model_labels[m],
                cond_labels[c],
                f"{smc['vendi_visual_all']:.2f}",
                _fmt_ci(ci["dhi_visual"], ".3f"),
                f"{ci['dhi_color']['mean']:.2f}",
                _fmt_ci(ci["dhi_layout"], ".3f"),
                f"{ci['hygiene']['mean']:.3f}",
                f"{p_sub['lint_findings'].mean():.1f} ({p_sub['lint_clean'].mean() * 100:.0f}%)",
                _fmt_ci(ci["blind_quality"], ".2f"),
                f"{ci['blind_pas']['mean']:.2f}",
            ])

    # Table 3: Style-Signature Concentration & Default Displacement Metrics
    t3_rows = []
    for m in model_order:
        for c in cond_order:
            smc = sm[f"{m}__{c}"]
            sd = smc["style_dist"]
            pd_ = smc["palette_dist"]
            t3_rows.append([
                model_labels[m],
                cond_labels[c],
                f"{smc['n_pages']}",
                f"{sd['unique_clusters']}",
                f"{pd_['unique_clusters']}",
                f"{sd['top1_share']:.2f} ({sd['top1_label'].replace('_', ' ').replace('|', ' / ')})",
                f"{pd_['top1_share']:.2f} ({pd_['top1_label'].replace('_', ' ')})",
                f"{max(0.0, float(sd['entropy'])):.3f}",
                f"{sd['hhi']:.3f}",
            ])

    # Table 4: Paired Wilcoxon Contrasts (H1–H3)
    hyp_labels = {
        "H1_C3_vs_C0": "H1: C3 Ban - C0 Baseline",
        "H1_C1_vs_C0": "H1: C1 Devkit - C0 Baseline",
        "H2_C4_vs_C1": "H2: C4 Sampled - C1 Devkit",
        "H2_C4_vs_C3": "H2: C4 Sampled - C3 Ban",
        "H2_C4_vs_C0": "H2: C4 Sampled - C0 Baseline",
        "H3_C1_vs_C2": "H3: C1 Devkit - C2 Length Ctrl",
        "H3_C2_vs_C0": "H3: C2 Length Ctrl - C0 Baseline",
    }
    t4_rows = []
    for hkey, hname in hyp_labels.items():
        pr = st["pooled_paired_tests"][hkey]
        t4_rows.append([
            "Pooled (3 models)",
            hname,
            f"{pr['dhi_visual']['diff_b_minus_a']:+.3f} ({pr['dhi_visual']['p_value']:.3f})",
            f"{pr['dhi_color']['diff_b_minus_a']:+.2f} ({pr['dhi_color']['p_value']:.3f})",
            f"{pr['dhi_layout']['diff_b_minus_a']:+.3f} ({pr['dhi_layout']['p_value']:.3f})",
            f"{pr['hygiene']['diff_b_minus_a']:+.3f} ({pr['hygiene']['p_value']:.3f})",
            f"{pr['blind_quality']['diff_b_minus_a']:+.2f} ({pr['blind_quality']['p_value']:.3f})",
        ])
    for m in model_order:
        for hkey in ["H1_C3_vs_C0", "H2_C4_vs_C1", "H2_C4_vs_C0", "H3_C1_vs_C2", "H3_C2_vs_C0"]:
            mr = st["paired_tests"][m][hkey]
            t4_rows.append([
                model_labels[m],
                hyp_labels[hkey],
                f"{mr['dhi_visual']['diff_b_minus_a']:+.3f} ({mr['dhi_visual']['p_value']:.3f})",
                f"{mr['dhi_color']['diff_b_minus_a']:+.2f} ({mr['dhi_color']['p_value']:.3f})",
                f"{mr['dhi_layout']['diff_b_minus_a']:+.3f} ({mr['dhi_layout']['p_value']:.3f})",
                f"{mr['hygiene']['diff_b_minus_a']:+.3f} ({mr['hygiene']['p_value']:.3f})",
                f"{mr['blind_quality']['diff_b_minus_a']:+.2f} ({mr['blind_quality']['p_value']:.3f})",
            ])

    abstract_text = (
        "Large language models (LLMs) converge on uniform visual layouts and color palettes when generating websites, "
        "prompting developers to counter aesthetic sameness through markdown agent skill files (`SKILL.md`). Yet whether "
        "banning a default expands design variety or merely displaces output onto a secondary default remains untested. "
        "We conducted a controlled 3 x 5 experiment across three model families—frontier `gemini-4-hydrogen-low`, local "
        "`qwen2.5-coder:3b`, and local `llama3.2:3b`—spanning six stratified Design Theater web tasks, two replicates, "
        "and five conditions (N = 180 runs, 176 rendered pages): no skill (C0), the author's `devkit` skill (C1, 6,157 B), "
        "a byte-matched PostgreSQL maintenance length control (C2, 6,064 B), a single-line ban on baseline cream and gray "
        "backgrounds (C3, 340 B), and a six-axis Verbalized Sampling skill (C4, 3,567 B). On `gemini-4-hydrogen-low`, "
        "C3 eliminated warm cream canvases (67% to 0%) but displaced 12 of 12 pages into dark slate/obsidian, cutting "
        "visual Vendi diversity from 4.32 to 2.69. Unexpectedly, C4 produced near-perfect structural hygiene (0.994 vs. "
        "0.878, p = .031) yet collapsed 12 of 12 frontier pages onto one archival paper-ledger house style (H = 0.000), "
        "while unlocking peak diversity on `qwen2.5-coder:3b` (Vendi = 7.40, H = 2.095). Across models, C2 compressed "
        "color diversity relative to C0 (p = .029), confirming that small models require length-matched controls."
    )

    body = [
        {"type": "h1", "text": "Introduction"},
        {"type": "p", "text": (
            "Generative coding agents now produce functional single-file webpages from short natural-language briefs in seconds, "
            "yet human designers and empirical benchmarks report that outputs cluster tightly around repetitive palettes, fonts, and "
            "hero layouts (Imteyaz et al., 2026; Rusia et al., 2026; Shin et al., 2026). Practitioners increasingly rely on markdown "
            "skill instructions (`SKILL.md`) to suppress clichés by forbidding overused defaults such as purple-indigo SaaS gradients or "
            "pale generic cards. Prior skill benchmarks, however, focus almost exclusively on functional task completion in terminal or "
            "software-engineering containers (Han et al., 2026; Li et al., 2026; Yang & Fan, 2026). In the sole multi-category study "
            "measuring open-skill visual diversity, Ying et al. (2026) observed that community web-design skills moved Vendi diversity "
            "by less than 0.02 while tighter constraints reduced variety on slides and posters."
        )},
        {"type": "p", "text": (
            "That observation leaves three causal questions unresolved. First, when a skill explicitly forbids a model's dominant visual "
            "default, does the output distribution genuinely flatten across diverse aesthetics, or does probability mass shift onto a "
            "secondary fallback look—a phenomenon we term default displacement? Second, can instructing an agent to enumerate weighted "
            "design candidates and sample an uncommon configuration (`p <= 0.15`) across coordinated visual axes outperform rule-based "
            "skills in diversity without hurting quality (Zhang et al., 2026a; Zhang et al., 2026b)? Third, because coding skills add "
            "several kilobytes of system instructions, how much of a design skill's observed shift survives an equal-length irrelevant "
            "control (Li et al., 2026; Yang & Fan, 2026)?"
        )},
        {"type": "p", "text": (
            "To avoid post-hoc cherry-picking, we tested three pre-registered, falsifiable hypotheses across three distinct model families "
            "(one frontier cloud agent and two 3B-parameter open-weight models runnable on consumer hardware): (H1) after a targeted ban "
            "(C3) or anti-default skill (C1), the share of pages concentrated in alternative recurring signatures rises while overall "
            "diversity fails to improve meaningfully; (H2) a six-axis sampled-configuration skill (C4) yields higher visual, color, and "
            "layout diversity than both `devkit` (C1) and a one-line ban (C3) at comparable blinded quality; and (H3) `devkit`'s gain "
            "over an irrelevant length control (C2) is smaller than its unadjusted gain over no skill (C0). As a required conflict-of-interest "
            "disclosure, the author created the evaluated `devkit` skill (`anti-slop-design`) prior to this study, froze its text verbatim "
            "prior to data collection, and evaluates both supportive and refuting evidence under blinded scoring."
        )},

        {"type": "h1", "text": "Literature Review"},
        {"type": "h2", "text": "Visual Homogenization in Generative Web Design"},
        {"type": "p", "text": (
            "Pre-LLM web design already narrowed around responsive grid frameworks after 2007, with layout distance falling by over 30% "
            "between 2003 and 2019 (Goree et al., 2021). LLM coding assistants accelerate that convergence. Through walkthroughs of six "
            "interfaces and 63 sources, Shin et al. (2026) cataloged seven homogenization harms—including default fixation and brand "
            "erosion—attributing them to low-friction generation loops that reward plausible first drafts. Empirical audits confirm the "
            "diagnosis quantitatively. Across 2,400 primary UIs from 15 models on Design Creativity Bench, Rusia et al. (2026) reported "
            "mean cross-model originality of 0.592 and creative range of 0.581 compared to 0.764 and 0.902 for human designs, despite "
            "functional appropriateness exceeding 90%. Imteyaz et al. (2026) introduced Design Theater across 24 three-tier prompts and "
            "120 outputs from five assistants, finding that stated design rationales went unimplemented in roughly 25% of pages (mean "
            "Thinking Fidelity Score = 0.75) and that visual and layout distances compressed tightly (`DHI-Visual` 0.119–0.151; "
            "`DHI-Layout` 0.181–0.211) relative to color dispersion."
        )},
        {"type": "h2", "text": "Agent Skills, Instruction Length, and Negative Rules"},
        {"type": "p", "text": (
            "Evaluating `SKILL.md` files reveals persistent gaps between intuitive rule writing and measured utility. While large-scale "
            "repository mining shows rapid proliferation of structured design specifications—for example, 36,906 valid `DESIGN.md` files "
            "across 15,794 GitHub repositories that enforce design tokens without verifying runtime visual quality (Wei & Maalej, 2026)—"
            "controlled runtime evaluations remain sparse. On 84 terminal tasks, "
            "SkillsBench (Li et al., 2026) found curated skills lifted pass rates by +16.2 percentage points (+4.5 points in software "
            "engineering), yet overly long specs lowered performance (-2.9 points) and the authors explicitly called for length-matched "
            "irrelevant controls. Auditing 98 public software-engineering skills, Han et al. (2026) classified 93.9% as ineffective and "
            "showed that rigid skill templates override explicit user constraints. Yang and Fan (2026) added the first length-matched "
            "control (`C2`, within +/-5% byte length) across 50 Web-Bench projects: public skills lowered Pass@2 across all four tested "
            "models, with length distraction accounting for most of the loss in Claude Sonnet 4 and Qwen3-Coder-30B-A3B, whereas concise "
            "anti-pattern blocks outperformed verbose instructions (+3.1 points pooled, p = .008). Most directly, Ying et al. (2026) "
            "audited 30 open skills across 677 tasks; agents ignored passive skill files in 52% of default runs, and in front-end web "
            "design even top-ranked constraint skills moved Vendi Score (Friedman & Dieng, 2023) by less than 0.02 (4.67 vs. 4.65 quality)."
        )},
        {"type": "h2", "text": "Sampling-Based Diversity Interventions"},
        {"type": "p", "text": (
            "Prompting models to generate multiple candidate options alongside explicit probability estimates before selecting tail regimes "
            "—Verbalized Sampling—mitigated post-training typicality collapse across creative writing by 1.6x to 2.1x without sacrificing "
            "accuracy, though gains scaled with model size (Zhang et al., 2026a). In web UI generation specifically, two concurrent "
            "methods moved diversity substantially. Triaridis et al. (2026) mined 485 WebSight and 5,484 Design2Code attributes and "
            "sampled compatible combinations prior to rendering, boosting GPT-5.5 screenshot Vendi Score from 2.446 to 4.116 without "
            "measuring UI quality or testing JavaScript-enabled apps. Similarly, Zhang et al. (2026b) inserted an upstream K = 3 theme "
            "planner with softmax temperature selection (tau = 2.0), lifting option coverage from 1.00 to 2.87 across five repeats and "
            "reducing screenshot similarity from 0.6765 to 0.5438. Neither study evaluated `SKILL.md` rules, negative default bans, "
            "length-matched controls, or open-weight small models—gaps this study addresses directly."
        )},

        {"type": "h1", "text": "Methodology"},
        {"type": "h2", "text": "Experimental Matrix, Models, and Stratified Task Corpus"},
        {"type": "p", "text": (
            "We executed a full factorial 3 (Model Family) x 5 (Skill Condition) x 6 (Task Prompt) x 2 (Replicate) design totaling 180 "
            "generation runs. To test behavior across architectural scale and deployment tiers under zero-cost reproducible constraints, "
            "we paired one frontier cloud agent—`gemini-4-hydrogen-low` via the headless `agy` CLI—with two local open-weight 3B models "
            "served via Ollama on CPU (`qwen2.5-coder:3b` and `llama3.2:3b`; `num_ctx = 6144`, `num_predict = 2200`, deterministic "
            "per-cell CRC32 seeds, `temperature = 0.7`). Memory limits on our 15.67 GB host (~4–6 GB free RAM) precluded running 7B+ "
            "local weights without swap thrashing. Prompts came verbatim from six stratified tasks in Design Theater (Imteyaz et al., 2026), "
            "two per complexity tier: `task1.1` (Morning Brew neighborhood coffeehouse) and `task1.4` (Riverside University multi-audience "
            "portal) in Tier 1; `task2.1` (Essence ethical minimalist jewelry) and `task2.6` (MedTech Solutions clinical diagnostic AI) in "
            "Tier 2; and `task3.1` (Bella Vista upscale dining) and `task3.5` (ProjectMaster Fortune 500 enterprise SaaS) in Tier 3."
        )},
        {"type": "h2", "text": "Frozen Skill Conditions and Authorship Disclosure"},
        {"type": "p", "text": (
            "Each prompt requested a complete, working, self-contained single-file webpage (`index.html`) with inline CSS and JavaScript "
            "and no external CDNs or image URLs. For `agy`, active condition files were staged in `.agents/skills/<name>/SKILL.md` inside "
            "an isolated per-run workspace; for Ollama, the identical `SKILL.md` text was injected into the system prompt following a fixed "
            "base instruction. Five conditions were frozen prior to main execution:"
        )},
        {"type": "p", "text": (
            "`C0_no_skill` supplied no skill file (baseline). `C1_devkit` used the researcher's `anti-slop-design/SKILL.md` verbatim "
            "(6,157 bytes; bundled with its local reference/lint tree in `agy` workspaces), which bans purple-indigo SaaS gradients, "
            "default system fonts, cliché card grids, and un-tokenized literal colors while mandating `:root` CSS tokens and contrast checks. "
            "`C2_length_control` provided an irrelevant database engineering skill (`postgres-wal-maintenance`, 6,064 bytes, -1.51% byte "
            "difference, zero web/CSS tokens) matching `C1` token length without visual guidance. `C3_one_line_ban` delivered a 340-byte "
            "file containing a single empirically derived negative rule targeting the modal light off-white/cream default seen in baseline "
            "runs: \"Never use a warm cream, beige, or pale off-white/light-gray page background (such as #faf6f0, #f6f4ef, #f5f5dc, "
            "#f4f4f9, #f7f7f7, or #f2f2f2) for the site canvas.\" Finally, `C4_sampled_config` (3,567 bytes) implemented Verbalized "
            "Sampling across six coordinated axes (palette, typography, hero structure, section rhythm, corner geometry, and signature "
            "widget), directing the model to enumerate five distinct configurations with typicality probabilities summing to 1.00 and "
            "implement one with `p <= 0.15`. Whenever `C1_devkit`'s mandatory pause gate or a generation halt omitted HTML on Turn 1, the "
            "runner sent a single fixed autonomous approval message to complete Turn 2."
        )},
        {"type": "h2", "text": "Rendering, Diversity Metrics, Quality Scoring, and Blinding"},
        {"type": "p", "text": (
            "All valid `index.html` pages were rendered locally in headless Microsoft Edge via Chrome DevTools Protocol (`dom_probe.mjs`) "
            "at `1440 x 900` (primary scoring viewport), `1200 x 1200`, and `390 x 844` (mobile overflow test), extracting DOM trees, "
            "computed colors/fonts, contrast violations, and interactive controls. Diversity metrics adapted Design Theater (Imteyaz et al., "
            "2026) and Vendi Score (Friedman & Dieng, 2023) without external GPU vision dependencies: (a) `DHI-Visual` (mean pairwise cosine "
            "distance) and visual Vendi Score over L2-normalized 432-dimensional perceptual embeddings concatenating a centered 4x4 CIELab "
            "grid, Sobel orientation anisotropy, and a zero-mean 16x16 structural luminance map; (b) `DHI-Color` via 10x10x36 CIELCh "
            "marginal Wasserstein-1 distance with exact circular hue wraparound; and (c) `DHI-Layout` via normalized Zhang and Shasha "
            "(1989) tree edit distance over breadth-trimmed layout trees (depth <= 2, <= 45 nodes)."
        )},
        {"type": "p", "text": (
            "To track default displacement directly, a rule-based classifier assigned each page's rendered dominant canvas (`body` or light "
            "above-the-fold hero surface) to objective palette families (warm cream/beige, dark slate/obsidian, pale gray/off-white, pure "
            "white tokenized/plain, indigo-purple gradient, tinted blue/green/other), heading typography groups, and structural motifs "
            "(`three_card_row`, `multi_band_stack`, `interactive_panel`, `simple_single_column`), yielding Top-1/Top-2 cluster shares, "
            "Shannon entropy `H`, effective styles `exp(H)`, and Herfindahl-Hirschman Index `HHI = sum(p_i^2)`. Unit tests verified Vendi, "
            "circular hue EMD, Zhang-Shasha edit distance, and surface/font classifiers (`4/4` passing)."
        )},
        {"type": "p", "text": (
            "We separated rule compliance from independent quality using four measures: (1) a 7-item DOM/accessibility hygiene score "
            "(text contrast >= 4.5:1, zero desktop/mobile overflow, visible `h1`, semantic landmarks, interactive elements, text substance); "
            "(2) `devkit`'s own `lint-design.mjs` finding counts (reported strictly as a compliance check rather than neutral quality); "
            "(3) blinded multimodal rating of all 176 anonymized `1440 x 900` screenshots shuffled across all models, conditions, and tasks "
            "in isolated 5-image batches via `gemini-4-hydrogen-low` (`B001`–`B176`; visual hierarchy, typography/contrast, domain fit, and "
            "functional completeness scored 1–5, plus PAS principle adherence `0.0/0.5/1.0`); and (4) direct manual visual inspection by "
            "the author on a stratified subset of pilot and full-run renders across all three models to verify rating calibration. Statistical "
            "inference relied on prompt-clustered percentile bootstrap 95% confidence intervals (2,000 resamples) and two-sided paired "
            "Wilcoxon signed-rank tests (`alpha = .05`) at task-cluster granularity (`n = 6` within models, `n <= 18` pooled)."
        )},

        {"type": "h1", "text": "Results"},
        {"type": "h2", "text": "Generation Completion, Token Overhead, and Compliance"},
        {"type": "p", "text": (
            "Out of 180 scheduled runs, 176 produced valid self-contained HTML (97.8%): 60/60 on `gemini-4-hydrogen-low`, 60/60 on "
            "`llama3.2:3b`, and 56/60 (93.3%) on `qwen2.5-coder:3b`. All four failures occurred in `qwen2.5-coder:3b` (`C0` `task3.5`, `C1` "
            "`task2.1`, `C2` `task2.1`, `C3` `task1.1`) when the model emitted `data:image` base64 strings that collapsed into infinite "
            "token repetition until hitting the 2,200-token cap. `C1_devkit` doubled CSS custom properties on `gemini-4-hydrogen-low` "
            "(33.8 vs. 18.8 in `C0`) and halved its `lint-design` violation count from 23.9 (`C0`) and 26.9 (`C2`) to 12.7 findings/page "
            "(with `C4` reaching 11.4 findings/page). On `llama3.2:3b`, however, `C1` and `C2` shrank output size by 40%–50% (`1,877` B and "
            "`2,264` B vs. `3,751` B in `C0`), artificially reducing lint findings (`2.0` and `3.2` vs. `9.0`) merely because minimal "
            "markup omitted custom styling altogether (Table 1)."
        )},
        {
            "type": "table",
            "label": "Table 1",
            "title": "Operational Summary, Token Usage, and Structural Footprint Across Models and Conditions (N = 180 Runs)",
            "headers": ["Model", "Condition", "Valid", "Gate", "Time", "In / Out Tok", "HTML B", "Words", "CSS Vars"],
            "rows": t1_rows,
            "col_widths": [1.05, 0.90, 0.48, 0.45, 0.55, 1.15, 0.65, 0.55, 0.72],
            "font_size": 9,
            "page_break_before": True,
            "note": "Means across all scheduled runs (n/N) or valid rendered HTML pages. Gate % denotes turns paused for autonomous approval.",
        },

        {"type": "h2", "text": "Visual Diversity, Quality, and Blinded Rater Agreement"},
        {"type": "p", "text": (
            "Visual craft diverged starkly by model tier: across all conditions, `gemini-4-hydrogen-low` achieved 4.85–4.96 out of 5.00 in "
            "blinded quality (1.00 PAS), whereas `qwen2.5-coder:3b` averaged 1.42–1.94 (0.00–0.21 PAS) and `llama3.2:3b` averaged 1.38–1.48 "
            "(0.00–0.04 PAS). Blinded ratings correlated strongly with independent deterministic hygiene across the full corpus (Spearman "
            "`rho = 0.6016`, `p = 1.05e-18`, `n = 176`; `qwen2.5-coder:3b` `rho = 0.455`, `p = .0004`; `gemini-4-hydrogen-low` `rho = 0.255`, "
            "`p = .049`), while showing near-zero correlation inside `llama3.2:3b` (`rho = -0.004`) where unstyled white text pages scored "
            "well on binary contrast hygiene yet failed visually due to broken placeholder `<img>` tags and absent CSS hierarchy. Table 2 "
            "and Figure 1 summarize within-prompt dispersion and quality outcomes, while Figure 3 plots the diversity-quality frontier."
        )},
        {
            "type": "table",
            "label": "Table 2",
            "title": "Visual Vendi Diversity, Within-Prompt DHI Metrics (Mean [95% CI]), Hygiene, Lint Findings, and Blinded Quality",
            "headers": ["Model", "Condition", "Vendi", "DHI-Vis [95% CI]", "DHI-Col", "DHI-Lay [95% CI]", "Hygiene", "Lint (Clean)", "Blind Q [95% CI]", "PAS"],
            "rows": t2_rows,
            "col_widths": [0.90, 0.78, 0.48, 0.78, 0.50, 0.78, 0.58, 0.62, 0.70, 0.38],
            "font_size": 8,
            "page_break_before": True,
            "note": "Vendi calculated over all valid pages per cell (max N). Prompt-clustered metrics report means and 2,000-resample 95% bootstrap CIs.",
        },
        {
            "type": "figure",
            "label": "Figure 1",
            "title": "Within-Prompt Visual, Color, and Layout Dispersion Across Skill Conditions and Models",
            "path": str(SCORED / "fig1_diversity_by_condition.png"),
            "width_in": 6.4,
            "page_break_before": True,
            "note": "Bars represent prompt-clustered means with 95% bootstrap confidence intervals across six stratified Design Theater tasks.",
        },
        {
            "type": "figure",
            "label": "Figure 3",
            "title": "Empirical Diversity–Quality Tradeoff Across Model Tiers and Prompt Conditions",
            "path": str(SCORED / "fig3_diversity_vs_quality.png"),
            "width_in": 6.0,
            "page_break_before": True,
            "note": "Markers show model family (circle = Gemini, square = Llama, triangle = Qwen); colors distinguish the five skill conditions.",
        },

        {"type": "h2", "text": "Default Displacement and Hypothesis Test Outcomes (H1–H3)"},
        {"type": "p", "text": (
            "Table 3 and Figure 2 expose clear condition-driven shifts in palette and style-signature concentration, and Table 4 summarizes "
            "paired Wilcoxon contrasts. Direct inspection of the transition matrices yields three primary empirical findings:"
        )},
        {"type": "h3", "text": "H1: Default Displacement Under a Negative Ban"},
        {"type": "p", "text": (
            "At baseline (`C0`), `gemini-4-hydrogen-low` generated four palette families (`H = 0.983`, `HHI = 0.486`, `Vendi = 4.32`), "
            "anchored in `warm_cream_beige` (`8/12`, 67%) alongside `pale_gray_offwhite` (`2/12`), `indigo_purple_gradient` (`1/12`), and "
            "`dark_slate_or_obsidian` (`1/12`). Under `C3_one_line_ban`, warm cream fell to 0%—and **12 of 12** Gemini pages displaced cleanly "
            "into `dark_slate_or_obsidian` (`Top-1 palette = 1.00`, `Vendi = 2.69`, within-prompt `DHI-Visual` falling from `0.365` to `0.161` "
            "and `DHI-Color` from `11.59` to `3.03`, `p = .094`). Pooled across all three models, `C3` produced no diversity gain (`d = -0.031` "
            "`DHI-Visual`, `p = .900`) or quality gain (`d = -0.007`, `p = .874`). In contrast, `qwen2.5-coder:3b` and `llama3.2:3b` lacked "
            "a monolithic dark alternative: `C3` cut their baseline `pale_gray_offwhite` rates (82% to 36% in Qwen; 67% to 17% in Llama) by "
            "scattering outputs across white, green, peach, and neutral gray (`Vendi` rising to `5.36` and `6.05`), while `C1_devkit` on Gemini "
            "diversified style clusters (`H = 1.424`, `HHI = 0.278`, `k = 5`, within-prompt `DHI-Visual = 0.503`) and lifted pooled hygiene "
            "significantly (`+0.071`, `p = .026`)."
        )},
        {"type": "h3", "text": "H2: Sampled-Configuration Collapse on Frontier Models vs. 3B Expansion"},
        {"type": "p", "text": (
            "`H2` split across model scale. Contrary to `H2` on diversity, `C4_sampled_config` on `gemini-4-hydrogen-low` suffered 100% "
            "convergence (`12/12`, `H = 0.000`, `HHI = 1.000`) onto one editorial archetype—warm archival paper (`#f2f0ec`–`#fafaf7`), Georgia "
            "serif headings, monospace metadata, and sharp hairline `7:5` split ledgers—across coffee shops, fine dining, hospital AI, and "
            "enterprise SaaS alike. That second-order mode collapse lowered Gemini's within-prompt `DHI-Visual` significantly relative to `C1` "
            "(`-0.366`, `p = .031`) while achieving benchmark-best hygiene (`0.994` vs. `0.878` in `C0`, `p = .031`) and `4.96/5` blinded quality. "
            "On `qwen2.5-coder:3b`, conversely, `C4` produced the highest diversity observed anywhere in the experiment (`Vendi = 7.40`, `H = 2.095`, "
            "`HHI = 0.139`, `9` clusters across `7` palettes, `within DHI-Visual = 0.805`, `p = .063` vs. `C1`), yet degraded blinded quality "
            "(`1.42` vs. `1.88` in `C1`, `p = .094`). Across the pooled 18-pair sample, `H2` failed to establish a universal advantage (`p >= .24` "
            "across metrics)."
        )},
        {"type": "h3", "text": "H3: Irrelevant Length Control Reveals Small-Model Token Dilution"},
        {"type": "p", "text": (
            "`C2_length_control` cleanly separated semantic guidance from prompt size—and confirmed `H3`'s warning on small models. On "
            "`gemini-4-hydrogen-low`, adding 6,064 bytes of PostgreSQL WAL documentation left `C2` functionally indistinguishable from `C0` "
            "in hygiene (`0.878` vs. `0.878`, `p = 1.00`) and cluster entropy (`0.983`, `HHI = 0.486`). On `llama3.2:3b` and `qwen2.5-coder:3b`, "
            "however, `C2` suppressed visual exploration across the pooled sample (`d = -8.70` `DHI-Color`, `p = .029`; `d = -0.124` `DHI-Visual`, "
            "`p = .074`), sharply dropping `llama3.2:3b` `DHI-Color` (`-17.65`, `p = .031`) and shrinking `Vendi` from `6.04` to `3.66` (`67%` "
            "plain white HTML), mirroring `C1_devkit` (`Vendi = 3.52`, `75%` plain white). Meanwhile, `C1` outperformed `C2` in pooled `DHI-Color` "
            "(`+10.08`, `p = .031`), proving that `C1`'s semantic structure buffered against the diversity crash triggered by raw token length."
        )},
        {
            "type": "table",
            "label": "Table 3",
            "title": "Style-Signature Concentration, Dominant Aesthetics, Entropy, and Herfindahl–Hirschman Index (HHI)",
            "headers": ["Model", "Condition", "n", "Style k", "Pal k", "Top-1 Style Signature (Share)", "Top-1 Palette (Share)", "H", "HHI"],
            "rows": t3_rows,
            "col_widths": [0.95, 0.85, 0.30, 0.42, 0.40, 1.50, 1.15, 0.46, 0.47],
            "font_size": 8,
            "page_break_before": True,
            "note": "Lower H and higher HHI / Top-1 share denote stronger mode concentration. Style signatures combine palette, heading font, and layout.",
        },
        {
            "type": "figure",
            "label": "Figure 2",
            "title": "Rendered Palette Family Proportions Across Skill Conditions and Models (Default Displacement)",
            "path": str(SCORED / "fig2_default_displacement.png"),
            "width_in": 6.5,
            "page_break_before": True,
            "note": "Note the 100% transition to dark slate/obsidian under C3 and 100% warm-paper lock-in under C4 on gemini-4-hydrogen-low, versus plain-white length compression in Llama 3.2 3B.",
        },
        {
            "type": "table",
            "label": "Table 4",
            "title": "Pooled and Model-Specific Paired Wilcoxon Signed-Rank Contrasts (Mean Difference and Two-Sided p)",
            "headers": ["Scope", "Contrast", "DHI-Vis (p)", "DHI-Col (p)", "DHI-Lay (p)", "Hygiene (p)", "Blind Q (p)"],
            "rows": t4_rows,
            "col_widths": [0.92, 1.48, 0.85, 0.85, 0.85, 0.78, 0.77],
            "font_size": 8,
            "page_break_before": True,
            "note": "Paired at task-cluster level (n = 16–18 pooled, n = 4–6 within model). Differences equal second minus first condition.",
        },

        {"type": "h1", "text": "Discussion"},
        {"type": "h2", "text": "Mechanisms of Default Displacement and Second-Order Collapse"},
        {"type": "p", "text": (
            "Our findings reconcile why open-skill web evaluations show minimal aggregate diversity movement (Ying et al., 2026) yet prompt "
            "authors perceive qualitative aesthetic shifts. Frontier coding models possess high-probability style attractors—not just SaaS "
            "purple gradients, which appeared in only 1/12 `C0` Gemini runs, but warm cream editorial templates (`8/12`). Simply forbidding "
            "one default (`C3`) performs probability mass surgery without injecting a broad prior, shunting the entire distribution to the "
            "nearest dark-mode high-craft neighbor (`dark_slate_or_obsidian`, `12/12`) while preserving `Georgia` serifs and split-hero "
            "three-card grids (`12/12` `three_card_row`). By contrast, a multi-axis craft skill (`C1_devkit`) paired negative bans with "
            "design tokens and whitespace guidance, allowing Gemini to reach five distinct style clusters (`H = 1.424`) and higher contrast "
            "hygiene (`0.946`) without triggering dark-mode collapse."
        )},
        {"type": "p", "text": (
            "Even more instructive is the failure of ungrounded Verbalized Sampling (`C4`) on the frontier model. Unlike Triaridis et al. "
            "(2026), which draws attributes uniformly from mined external web schemas via an external PRNG, or Zhang et al. (2026b), which "
            "applies softmax sampling across distinct proposal tiers, `C4` relied on the model itself to generate five candidates and "
            "self-estimate `p <= 0.15`. Post-trained frontier models apparently encode a canonical 'high-taste anti-slop' niche—archival "
            "off-white newsprint (`#f7f4ed`–`#fafaf7`), editorial serif headlines, monospace counters, and sharp `1px` borders—that the model "
            "repeatedly labels as rare (`p = 0.12–0.14`) across coffeehouses (`task1.1`), hospital radiology dashboards (`task2.6`), and "
            "enterprise SaaS (`task3.5`). The result was remarkable quality (`0.994` hygiene, `4.96/5` blinded quality) paired with zero "
            "macro-cluster entropy (`H = 0.000`). Only when `qwen2.5-coder:3b` lacked that unified frontier house style did `C4` break out "
            "across seven palettes (`Vendi = 7.40`), extending Zhang et al.'s (2026a) scale observations with an unexpected caveat for "
            "stylistically aligned frontier agents."
        )},
        {"type": "h2", "text": "Methodological Implications and Limitations"},
        {"type": "p", "text": (
            "Confirming Li et al. (2026) and Yang and Fan (2026), length-matched controls proved decisive on 3B models: six kilobytes of "
            "unrelated database documentation compressed `DHI-Color` significantly pooled across models (`p = .029`) and accounted for most "
            "of `llama3.2:3b`'s shift toward stripped white HTML (`C2` `Vendi 3.66` vs. `C1` `3.52`). Evaluating skills on smaller open "
            "models without length controls mistakes context-window dilution for genuine design adherence."
        )},
        {"type": "p", "text": (
            "Several limitations bound these conclusions. First, host memory constraints restricted local open testing to 3B models whose "
            "outputs often remained functionally incomplete (`Blind Q` 1.38–1.96/5, missing CSS layout styling and broken `<img>` stubs) "
            "relative to `gemini-4-hydrogen-low` (4.85–4.96/5); medium 14B–32B coding models may bridge these regimes. Second, our "
            "176-page blinded visual evaluation relied on a single multimodal judge (`gemini-4-hydrogen-low`), creating potential self-family "
            "leniency bias despite strict blinding across shuffled batches, our direct manual visual spot checks verifying the wide gap in "
            "craft, and strong global concordance with deterministic hygiene (`rho = 0.602`). Third, the six-task by two-replicate matrix "
            "provides strong pooled power (`n = 18` paired blocks) but limits per-model exact Wilcoxon sensitivity (`min p = .031` at `n = 6`). "
            "Fourth, we tested single-file HTML/CSS/JS prompts rather than multi-file React/Tailwind builds, and the first author created "
            "`devkit`, though `C1` outperformed `C3` and `C4` on frontier entropy while failing to beat `C2` in `llama3.2:3b`."
        )},

        {"type": "h1", "text": "Conclusion"},
        {"type": "p", "text": (
            "Banning a visible design default in a `SKILL.md` file does not reliably diversify LLM-generated websites. On a capable frontier "
            "model, a negative ban displaced 100% of outputs into a dark-obsidian secondary default (`Vendi` -37.7%), while self-estimated "
            "low-typicality Verbalized Sampling raised hygiene to 0.994 yet collapsed 100% of pages across disparate domains onto an archival "
            "editorial house look. Conversely, ungrounded sampling diversified a 3B coder model (`Vendi = 7.40`) at the cost of broken UI "
            "quality, and an equal-length irrelevant control explained most palette shifts in a small general model. Agent skill authors "
            "seeking genuine visual diversity alongside craft should pair positive structural tokens with externally seeded or corpus-mined "
            "configuration samplers rather than relying on negative bans or ungrounded LLM self-sampling."
        )},
    ]

    references = [
        "Friedman, D., & Dieng, A. B. (2023). The Vendi Score: A diversity evaluation metric for machine learning. *Transactions on Machine Learning Research*. https://arxiv.org/abs/2210.02410",
        "Goree, S., Doosti, B., Crandall, D. J., & Su, N. M. (2021). Investigating the homogenization of web design: A mixed-methods approach. In *Proceedings of the 2021 CHI Conference on Human Factors in Computing Systems* (pp. 1–14). ACM.",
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

    spec = {
        "title": "Does Banning a Design Default Make LLM-Generated Websites More Diverse? Default Displacement Under Agent Skills",
        "title_page_lines": [
            "Subash",
            "Independent Researcher",
            "Author Note: The author created the evaluated devkit skill (`anti-slop-design`) prior to this study. Experiment execution, scoring scripts, and manuscript preparation relied on automated AI CLI orchestration.",
            "December 4, 2026",
        ],
        "abstract": abstract_text,
        "keywords": [
            "agent skills",
            "LLM web design",
            "design homogenization",
            "default displacement",
            "verbalized sampling",
        ],
        "body": body,
        "references": references,
    }
    return spec


def audit_spec(spec: dict) -> None:
    abs_words = len(spec["abstract"].split())
    print(f"Abstract word count: {abs_words} (target: 150-250)")
    assert 150 <= abs_words <= 250, f"Abstract word count {abs_words} outside [150, 250]!"

    all_prose = spec["abstract"] + "\n" + "\n".join(b.get("text", "") for b in spec["body"] if "text" in b)
    # AI cliche / tell-word check
    banned = [
        "delve", "leverage", "leveraging", "moreover", "furthermore", "utilize", "utilizing",
        "tapestry", "landscape", "game-changer", "cutting-edge", "paradigm", "testament",
        "pivotal", "realm", "holistic", "underscore", "intricate", "comprehensive",
        "seamless", "streamline", "myriad", "plethora", "beacon",
    ]
    hits = [w for w in banned if re.search(rf"\b{w}\b", all_prose, re.I)]
    print(f"AI tell-word hits: {hits}")
    assert not hits, f"Found disallowed AI cliche words: {hits}"

    # Verify figures exist
    for b in spec["body"]:
        if b["type"] == "figure":
            assert Path(b["path"]).exists(), f"Missing figure: {b['path']}"

    # Verify reference surname-year alignment (both directions: cite -> ref and ref -> cite)
    ref_text = "\n".join(spec["references"])
    cites = re.findall(r"([A-Z][A-Za-z-]+(?:\s+(?:&|and)\s+[A-Z][A-Za-z-]+|\s+et al\.)?(?:,\s+|\s+\()(?:19|20)\d{2}[ab]?)", all_prose)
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
    print(f"In-text citations checked ({len(set(cites))} unique), missing in Refs: {missing_refs}, unused Refs: {unused_refs}")
    assert not missing_refs, f"Unmatched citations: {missing_refs}"
    assert not unused_refs, f"Unused references: {unused_refs}"


if __name__ == "__main__":
    spec = build_spec()
    audit_spec(spec)
    out_spec = OUT_DIR / "manuscript_spec.json"
    out_spec.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"Wrote verified manuscript spec -> {out_spec}")
