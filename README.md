# Default Displacement & Sampling Control in LLM Webpage Generation

Reproducible research codebase, experimental prompts, skill interventions, instrumentation, and manuscript build pipeline for studying how design `SKILL.md` rules, aesthetic bans, length-matched controls, and external configuration sampling affect rendered UI diversity and functional craft.

## Repository Structure

- [`research/conditions/`](research/conditions/) — Frozen instruction text and skill bundles for all experimental arms (`C1_devkit`, `C2_length_control`, `C3a_narrow_cream_ban`, `C3b_broad_neutral_ban`, `C4a_self_sampled`, `C4b_external_sampled`, plus pilot `C3_one_line_ban` and `C4_sampled_config`).
- [`research/raw/design_theater_24_prompts.json`](research/raw/design_theater_24_prompts.json) — 24 stratified prompts across 3 tiers (Track B evaluates 12 stratified tasks × 3 replicates).
- `research/scripts/` — Core execution, browser probing, scoring, statistics, human-eval, and manuscript pipeline:
  - [`run_experiment.py`](research/scripts/run_experiment.py) — Deterministic experiment runner across local (`ollama:`), agent CLI (`agy:`), and bare OpenAI-compatible APIs (`groq:` reads `GROQ_API_KEY` from env; never stored on disk).
  - [`sampler.py`](research/scripts/sampler.py) — Deterministic uniform configuration sampler over 19,825 WCAG >= 4.5:1 combinations for `C4b_external_sampled` plus automated CSS adherence checks.
  - [`dom_probe.mjs`](research/scripts/dom_probe.mjs) — Isolated headless Chromium/CDP probe at `1440x900`, `1200x1200`, and `390x844` plus automated interactive DOM verification (`functionalScore`).
  - [`score_pages.py`](research/scripts/score_pages.py) — Computes OpenCLIP `ViT-B-32` (`laion2b_s34b_b79k`) visual embeddings, 432-D LAB/edge embeddings, circular CIELCh EMD, exact Zhang–Shasha DOM tree edit distance, within-prompt Vendi scores, and aesthetic default classifications.
  - [`analyze_results.py`](research/scripts/analyze_results.py) — Runs task-clustered paired Wilcoxon tests with Holm–Bonferroni correction, TOST equivalence (`Delta = +/-0.05` normalized craft, `+/-0.5` human 1–5), GEE & cross-classified `MixedLM` interaction models, and failure/ITT summaries.
  - [`human_eval_ui.py`](research/scripts/human_eval_ui.py) & [`analyze_human_eval.py`](research/scripts/analyze_human_eval.py) — Builds blinded offline rater HTML UIs (Part A quality, Part B pairwise visual similarity, Part C classifier audit) and computes `ICC(2,1)`, `ICC(2,k)`, Spearman metric validation, and classifier `kappa`.
  - [`merge_and_score_track_b.py`](research/scripts/merge_and_score_track_b.py) — End-to-end merge, probe, score, stats, and human-eval UI builder.
  - [`build_paper_figures.py`](research/scripts/build_paper_figures.py), [`generate_latex_paper.py`](research/scripts/generate_latex_paper.py), [`generate_manuscript_spec.py`](research/scripts/generate_manuscript_spec.py), & [`build_manuscript_docx.py`](research/scripts/build_manuscript_docx.py) — Builds arXiv/workshop LaTeX (`research/outputs/latex/main.tex`, `references.bib`, `figures/`, `anc/`) and single-spaced 11 pt `manuscript.docx` / `manuscript.pdf`.
- `research/outputs/` — Verified statistical summaries, literature audit (`comparison.csv`, `verdict.md`, `search_log.md`), LaTeX submission bundle (`latex/`), publication figures (`figures/`), and manuscript artifacts (`manuscript.docx`, `manuscript.pdf`).
- `research/runs/` — Raw generated HTML, probes, screenshots, and scored tables (private blind-key linkage CSVs and `.env` are excluded via `.gitignore`).

## Setup & Verification

1. **Python & Node dependencies:** Python 3.13 (`torch`, `open_clip_torch`, `statsmodels`, `scipy`, `pandas`, `scikit-learn`, `pillow`, `python-docx`, `pymupdf`) and Node.js (`puppeteer-core` / Edge/Chrome CDP).
2. **Run unit tests:**
   ```powershell
   python -m unittest discover -s research/scripts -p "test_*.py" -v
   ```
3. **Re-score & analyze merged Track B dataset:**
   ```powershell
   python research/scripts/merge_and_score_track_b.py --exp-dirs research/runs/track_b_agy research/runs/track_b_agy_ablation research/runs/track_b_ollama research/runs/track_b_groq --out-dir research/runs/track_b_combined --per-cell-human 6 --num-pairs 60
   ```
4. **Compute human-rater statistics once JSON exports arrive:**
   ```powershell
   python research/scripts/analyze_human_eval.py --eval-dir research/runs/track_b_combined/human_eval --ratings rater_1_ratings.json rater_2_ratings.json rater_3_ratings.json --out-dir research/runs/track_b_combined/human_eval
   ```

## Data Hygiene & Secrets

- Never commit API keys or `.env` files (`GROQ_API_KEY` is supplied purely via environment variable).
- Keep `human_eval_key_PRIVATE.csv` and `pair_eval_key_PRIVATE.csv` offline until all blinded human raters export their JSONs.
