# Track B Confirmatory Protocol & Reproducibility Guide

## 1. Purpose & Design Corrections Over Pilot
This confirmatory experiment resolves the five methodological issues identified in the pilot study (`research/runs/full_combined`):
1. **Standardized Skill Delivery (`--delivery inline` + Gemini Harness Ablation)**:
   - Primary cross-model comparisons (`gemini-4-hydrogen-low` via `agy`, `qwen2.5-coder:3b` via Ollama) run with `--delivery inline`, injecting identical `BASE_SYSTEM_PROMPT` + `SKILL.md` text with zero `.agents/skills/` folders or local `C1_devkit` `database/`/`references/`/`scripts/` trees on disk.
   - Residual harness differences (`agy` CLI base wrapper vs. local Ollama `/api/chat` with `temperature=0.7`, `num_ctx=8192`, `num_predict=4096`) are logged per run (`system_prompt_sha256`, `skill_sha256`, `model_version`, `cli_flags`) and explicitly tested in a **Gemini-only harness ablation** (`--delivery inline` vs. `--delivery skill_tree`).
2. **External Seeded Configuration Sampling (`C4b_external_sampled`) vs. Self-Sampling (`C4a_self_sampled`)**:
   - `C4a_self_sampled` retains LLM self-enumeration and self-estimated typicality (`p <= 0.15`) to replicate second-order style collapse.
   - `C4b_external_sampled` (`research/scripts/sampler.py`) samples one configuration uniformly via seeded `random.Random(seed)` from a fixed 6-axis taxonomy filtered by WCAG >= 4.5:1 contrast and aesthetic compatibility rules, independently of LLM typicality judgments.
3. **Narrow vs. Broad Negative Ban (`C3a` vs. `C3b`)**:
   - `C3a_narrow_cream_ban` bans only warm cream/beige (`#faf6f0`, `#f6f4ef`, `#f5f5dc`, `#faf7f2`).
   - `C3b_broad_neutral_ban` bans warm cream, beige, pale off-white, and light gray (`#faf6f0`–`#f2f2f2`).
4. **Independent Quality, Task Fulfillment, & Functional Testing**:
   - `research/scripts/dom_probe.mjs` tests up to 6 live interactive DOM controls per page, recording `functionalInteractionRate`, `jsErrorsAfterClick`, `brokenLinksCount`, and `functionalScore` separately from aesthetics.
   - `research/scripts/human_eval_ui.py` generates anonymized offline evaluation UIs (`rater_1.html`–`rater_3.html`) separating Visual Craft, Typography/Contrast, Domain Fit, Task Fulfillment, and Perceived Originality (`1–5`).
   - `research/scripts/analyze_human_eval.py` computes `ICC(2,1)` and `ICC(2,k)` across 3 independent human raters.
5. **Expanded Power, Validated CLIP Embeddings, & Holm-Adjusted Inference**:
   - **12 stratified Design Theater tasks** (4 per tier: `task1.1, task1.2, task1.4, task1.6, task2.1, task2.3, task2.6, task2.7, task3.1, task3.2, task3.5, task3.8`) x **3 replicates** (`n = 12` paired task clusters/model; minimum exact two-sided Wilcoxon `p = 2/2^12 = .00049`).
   - `research/scripts/score_pages.py` computes OpenCLIP `ViT-B-32` (`laion2b_s34b_b79k`) Vendi & cosine distances (`vendi_clip`, `dhi_clip`) alongside the 432-D perceptual vector, CIELCh circular EMD, and Zhang–Shasha TED, validated against human pairwise similarity ratings (`human_pair_validation.csv`).
   - `research/scripts/analyze_results.py` reports model-specific tests first with Holm–Bonferroni correction, rank-biserial effect sizes (`r_rb`), and task-clustered GEE interaction models (`model * condition` and `delivery`).

## 2. Reproducing the Pipeline
```bash
# 1. Unit tests (no network/LLM calls)
python research/scripts/test_score_pages.py
python research/scripts/test_track_b.py

# 2. Smoke test (1 task x selected models/conditions)
python research/scripts/run_experiment.py --exp-name track_b_smoke --delivery inline \
  --models agy:gemini-4-hydrogen-low ollama:qwen2.5-coder:3b \
  --conditions C0_no_skill C3a_narrow_cream_ban C4b_external_sampled \
  --tasks task1.1 --replicates 1

# 3. Confirmatory primary matrix (504 runs) + Gemini skill_tree ablation
python research/scripts/run_experiment.py --exp-name track_b_confirmatory --delivery inline \
  --models agy:gemini-4-hydrogen-low ollama:qwen2.5-coder:3b \
  --conditions C0_no_skill C1_devkit C2_length_control C3a_narrow_cream_ban C3b_broad_neutral_ban C4a_self_sampled C4b_external_sampled \
  --tasks task1.1 task1.2 task1.4 task1.6 task2.1 task2.3 task2.6 task2.7 task3.1 task3.2 task3.5 task3.8 \
  --replicates 3

# 4. Headless Edge DOM + functional interaction probe & multi-metric scoring (incl. CLIP Vendi)
node research/scripts/dom_probe.mjs research/runs/track_b_confirmatory/manifest.json
python research/scripts/score_pages.py --manifest research/runs/track_b_confirmatory/manifest.json --out-dir research/runs/track_b_confirmatory/scored

# 5. Human evaluation UI packet & ICC / similarity validation
python research/scripts/human_eval_ui.py --manifest research/runs/track_b_confirmatory/manifest.json \
  --scored-dir research/runs/track_b_confirmatory/scored --out-dir research/runs/track_b_confirmatory/human_eval --raters 3
# (After raters export rater_*_ratings.json:)
python research/scripts/analyze_human_eval.py --eval-dir research/runs/track_b_confirmatory/human_eval \
  --ratings rater_1_ratings.json rater_2_ratings.json rater_3_ratings.json \
  --out-dir research/runs/track_b_confirmatory/human_eval/analyzed

# 6. Statistical analysis (Holm-adjusted Wilcoxon + GEE)
python research/scripts/analyze_results.py --scored-dir research/runs/track_b_confirmatory/scored \
  --human-csv research/runs/track_b_confirmatory/human_eval/analyzed/human_scores.csv
```
