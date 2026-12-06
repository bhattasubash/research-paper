# Paper Skeleton v2 (Track B Confirmatory Design)

**Working Title:** *Default Displacement and Sampling Control Under Design Skills in LLM Webpage Generation: Evidence Across Frontier Agent CLI and Bare-API Models*

## 1. Research Question & Pre-Specified Hypotheses
**Central Question:** Do `SKILL.md`-style aesthetic interventions genuinely diversify rendered LLM webpages within the same prompt, or do negative bans and structured skills merely displace probability mass from one aesthetic default onto another—and does external configuration sampling outperform self-estimated sampling at equivalent craft and functional quality?

- **Confirmatory Family H1 (Ban Scope & Default Displacement):**
  - `H1a` (`C3a_narrow_cream_ban` vs. `C0_no_skill`): Banning warm cream/beige canvas alone reduces warm-cream usage and shifts probability mass onto a secondary default palette (e.g., dark obsidian or cool/white canvas) rather than raising within-prompt Vendi/CLIP diversity across models.
  - `H1b` (`C3b_broad_neutral_ban` vs. `C0_no_skill`) & `H1c` (`C3b` vs. `C3a`): Escalating from a one-color ban to a 4-category broad neutral ban alters fallback mode concentration (`palette_family`, `style_signature`) without guaranteeing uniform diversity gains.
  - `H1d` (`C1_devkit` vs. `C0_no_skill`): A full multi-reference design skill (`anti-slop-design`) shifts style signatures substantially differently across model tiers and harnesses.
- **Confirmatory Family H2 (Self-Estimated vs. External Sampling):**
  - `H2a` (`C4a_self_sampled` vs. `C1`), `H2b` (`C4b_external_sampled` vs. `C1`), `H2c` (`C4b` vs. `C4a`): Externally seeded uniform attribute sampling over a 19,825-state WCAG contrast-valid taxonomy (`C4b`) produces higher within-prompt CLIP/432-D visual diversity (`within_dhi_clip`, `wp_vendi_clip`) than in-context self-estimated Verbalized Sampling (`C4a`) and static skills (`C1`), with comparable functional/hygiene quality (TOST equivalence bounds: `+/-0.05` normalized hygiene/functional, `+/-0.5` on 1–5 human craft scales).
- **Confirmatory Family H3 (Length-Matched Irrelevant Control & Delivery Ablation):**
  - `H3a` (`C1` vs. `C2_length_control`) & `H3b` (`C2` vs. `C0`): Byte-length-matched (`~6.0 KB`) PostgreSQL guidance separates sheer prompt-length distraction from design-content effects across model scales.
  - `Ablation` (`inline` vs. `skill_tree` on `gemini-4-hydrogen-low`): Quantifies whether mounting `anti-slop-design` references/scripts in `.agents/skills/` changes outcomes vs. inline prompt text.
- **Exploratory Analyses (Explicitly Separated):** Cross-model differences (`gemini-4-hydrogen-low` CLI agent vs. `qwen2.5-coder:3b` local 3B API vs. `openai/gpt-oss-120b` cloud open-weight API), transition confusion matrices (`C0 -> C3a/C3b/C1/C4a/C4b`), `sampled_adherence` compliance rates, and Intention-to-Treat failure imputation.

## 2. Experimental Matrix & Architecture
- **Models (`N = 3` distinct families):** `gemini-4-hydrogen-low` (`agy` CLI wrapper, inline primary + 120-run `skill_tree` ablation), `qwen2.5-coder:3b` (Ollama local bare API, `temperature=0.7`), `openai/gpt-oss-120b` (Groq bare API, `temperature=0.7`, `reasoning_effort="low"`). *Boundary disclosed cleanly:* `agy` CLI (~22.8k harness tokens) vs. bare API (`~1.2k` system tokens) is treated explicitly as a harness contrast.
- **Tasks (`12` stratified prompts from *Design Theater*):** 4 Tier-1 Structural (`task1.1, 1.2, 1.4, 1.6`), 4 Tier-2 Styling (`task2.1, 2.3, 2.6, 2.7`), 4 Tier-3 Functional (`task3.1, 3.2, 3.5, 3.8`).
- **Design:** `7` conditions × `12` tasks × `3` replicates = `252` primary runs per model (`756` inline) + `120` Gemini `skill_tree` ablation runs = `876` scheduled runs.
- **Automated Evaluation:** Isolated headless Chromium CDP multi-viewport probing (`1440x900`, `1200x1200`, `390x844`), 6-control interactive functional testing (`functional_score`), accessibility hygiene, OpenCLIP `ViT-B-32` (`laion2b_s34b_b79k`) cosine distance & Vendi Score, 432-D LAB/edge visual distance, circular CIELCh EMD, exact Zhang–Shasha DOM tree edit distance, and default palette/font/layout classification.
- **Human Validation Protocol (Pending External 3-Rater Completion):** Blinded HTML packet (`rater_1..3.html`, shots/only, condition-blinded) collecting 3-rater visual craft & task fulfillment (`ICC(2,1)`, `ICC(2,k)`), 60-pair visual dissimilarity validation (Spearman `rho` vs. CLIP/432-D), and 60-page visual default-classifier audit (`accuracy`, Cohen's `kappa`).
- **Statistics:** Task-clustered paired Wilcoxon signed-rank tests (`N = 12` tasks/model) with Holm–Bonferroni familywise adjustment, TOST equivalence tests (`Delta = +/-0.05` hygiene/functional, `+/-0.5` human 1–5), GEE (`Exchangeable`) & cross-classified `MixedLM` interaction models (`model * condition`), and Fisher's exact + zero-imputed ITT reporting for failed (`no_html`/`error`) runs.

## 3. Planned Sections, Tables, and Figures
1. **Introduction:** Convergence in generative UI -> why prompt-level bans may shift rather than break defaults -> 3 research questions (`H1–H3`) & summary of Track B multi-model findings.
2. **Related Work:** UI homogenization, Coding-Agent Skill Benchmarks (`WebDev-Skills-Bench`, `OpenSkillEval`, `SkillsBench`, `SWE-Skills-Bench`), and Decoupled Exploration/Sampling (`Mine, Sample, Render`, `Vibe Design Agents`, `Verbalized Sampling`).
3. **Method:** Stratified task suite, 7 skill conditions (`C0`, `C2`, `C3a`, `C3b`, `C1`, `C4a`, `C4b`), deterministic 19,825-state WCAG sampler (`sampler.py`), harness parity & Gemini ablation, rendering/functional instrumentation, statistical & blinded human protocols.
4. **Results:**
   - **Table 1:** Model × Condition completion rates, ITT outcomes, within-prompt CLIP/432-D diversity, within-prompt Vendi scores, functional & hygiene craft.
   - **Table 2:** Confirmatory paired hypothesis contrasts (`H1a–d`, `H2a–c`, `H3a–b`) with Holm-adjusted `p`-values, rank-biserial effect sizes, and TOST 90% CIs.
   - **Table 3:** Default displacement & aesthetic concentration (`C0 -> C3a/C3b/C1/C4a/C4b` palette shares, effective styles, `C4b` sampler adherence).
   - **Table 4:** Harness delivery ablation (`inline` vs. `skill_tree` on Gemini) & cross-classified GEE / MixedLM interaction estimates.
   - **Figure 1:** Within-prompt visual diversity (`dhi_clip`, `dhi_visual`, `wp_vendi_clip`) with 95% task bootstrap CIs across all 3 models and 7 conditions.
   - **Figure 2:** Default aesthetic displacement transitions (`C0 -> C3a`, `C3b`, `C1`, `C4a`, `C4b`) by model.
   - **Figure 3:** Multi-metric craft, functional interaction, and completion tradeoffs (`hygiene`, `functional_score`, ITT completion) + pending human/CLIP concordance slot.
5. **Discussion & Limitations:** Negative ban displacement (`C3a` vs. `C3b`), why unseeded self-sampling (`C4a`) underperforms seeded taxonomy sampling (`C4b`), model capability floor (`Qwen 3B` length distraction & failures), `agy` CLI vs. bare API wrapper asymmetry, heuristic vs. human-audited validation boundaries.

## 4. Verified Core Reference List (14 Full-Text Verified Works)
1. Cheng, Q. (2026) excluded from confirmatory claims; cited in Discussion framing only if abstract-only disclosure included.
2. Friedman, D., & Dieng, A. B. (2023). *The Vendi Score: A Diversity Evaluation Metric for Machine Learning.* TMLR (`arXiv:2210.02410`).
3. Goree, S., Doosti, B., Crandall, D. J., & Su, N. M. (2021). *Investigating the Homogenization of Web Design.* ACM CHI 2021.
4. Han, T., et al. (2026). *SWE-Skills-Bench.* `arXiv:2603.15401`.
5. Imteyaz, K., Rajpal, N., Shaikh, K., Muller, M., & Savage, S. (2026). *Design Theater.* `arXiv:2607.22928`.
6. Li, X., et al. (2026). *SkillsBench.* `arXiv:2602.12670`.
7. Rusia, A., Bhole, A., Gupta, P., & Dey, D. (2026). *Design Creativity Bench.* `arXiv:2610.11539`.
8. Shin, D., Gao, A., Pang, R. Y., Lee, J., Reinecke, K., & Tseng, E. (2026). *Interrogating Design Homogenization in Web Vibe Coding.* `arXiv:2603.13036`.
9. Triaridis, K., Sharp, M. E., & Jojic, N. (2026). *Mine, Sample, Render.* `arXiv:2610.21185`.
10. Wei, J., & Maalej, W. (2026). *DesignSpecs.* `arXiv:2611.17713`.
11. Yang, Z., & Fan, D. (2026). *Signal or Noise? WebDev-Skills-Bench.* `arXiv:2608.23067`.
12. Ying, J., Ai, B., Tang, W., Liu, S., & Cao, Y. (2026). *OpenSkillEval.* `arXiv:2605.23657`.
13. Zhang, J., et al. (2026). *Verbalized Sampling.* ICML 2026 (`arXiv:2510.01171`).
14. Zhang, K., & Shasha, D. (1989). *Simple Fast Algorithms for the Editing Distance Between Trees and Related Problems.* SIAM J. Comput., 18(6), 1245–1262.
15. Zhang, Y., Bui, N. D. Q., Evangelopoulos, G., & Benard, A. (2026). *Enabling Creative Exploration for Vibe Design Agents.* `arXiv:2609.15078`.
