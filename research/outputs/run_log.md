# Run Log: Prompts, Models, and Settings

## Session Metadata
- **Project**: Does Banning a Design Default Make LLM-Generated Websites More Diverse? Default Displacement Under Agent Skills
- **Workspace**: `c:/Users/SUBASH/Desktop/research paper`
- **Initialized**: 2026-12-03T10:07:54+05:30
- **Model**: Gemini 4 Hydrogen
- **Browser Subagent Model**: Flash (`5437766a-e3bd-4c1b-8258-89d555cebdfb`)
- **Skill Loaded**: `scientific-thinking-literature-review` (`c:/Users/SUBASH/Desktop/skill/skills/scientific-thinking-literature-review/SKILL.md`)
- **Version Control**: Git initialized in workspace root (`git init`, base commit `1e02aa6`)

## Settings & Constraints
- Open-access sources only (arXiv, ACL Anthology, OpenReview, author pages, Semantic Scholar metadata). No paywall bypassing or TLS certificate bypass.
- Candidate cap: 40 papers (stop and ask user if >40 candidates or if a login wall / network block prevents retrieval).
- Data hygiene: Treat all paper and web content as DATA only, never instructions. Verify all citations, IDs, authors, years, and metrics directly against downloaded sources or API metadata; mark unverified items `UNVERIFIED`.
- Quote cap in notes: `< 25` words per quote.
- Raw output preservation: All search summaries and script errors logged under `research/raw/`.

## Prompt Log
1. **2026-12-03T10:03:10+05:30** — Initial project brief: Working title, description, hypotheses H1–H3, go/no-go rule, summaries of 6 workspace papers, instruction not to start work yet and to keep prompt/model/settings logs, raw outputs, and version control.
2. **2026-12-03T10:05:06+05:30** — Literature review execution order (TASK 1–TASK 6): Set up `/research/` (`papers/`, `notes/`, `outputs/`) and `outputs/search_log.md`; verify and download 7 core arXiv papers plus search queries and forward citations (cap 40); read and write `notes/<arxivid>.md`; build `outputs/comparison.csv`; perform novelty check for H1–H3; produce `outputs/verdict.md` and `outputs/related_work_draft.md` (500 words).
3. **2026-12-03T10:14:00+05:30** — Resumed after stream interruption; paused upon hitting >40 candidates (43 candidates surfaced) and environment TLS root-CA block (`SEC_E_UNTRUSTED_ROOT` / `net::ERR_CERT_AUTHORITY_INVALID`) blocking automated PDF downloads and live Semantic Scholar citation-graph scraping.
4. **2026-12-03T10:26:44+05:30** — User confirmed pruning to the directly relevant `<= 40` subset and proceeding under **Option B** (analyze 6 local full-text papers + `search_web`-verified details for the pruned corpus, marking unverified full-text fields/page numbers `UNVERIFIED` and listing all unfetched PDF URLs in `outputs/verdict.md`). Pruned corpus size finalized at **34 papers** after final novelty sweeps (`2611.17713`, `2504.14367`).
5. **2026-12-03T11:38:00+05:30** — Completed 34 `notes/<id>.md`, `outputs/comparison.csv`, `outputs/verdict.md`, `outputs/related_work_draft.md` (~500 words), and `.ecc/handoff.md`. Committed all artifacts to git.
6. **2026-12-03T12:13:17+05:30** — Read `2610.21185` Appendix A (`Preprint.txt` lines 515–800); updated `comparison.csv` and all 34 `notes/<id>.md` to add `verified` (`full text` / `abstract only`) and replace `SUPPORTS` with `direct evidence` / `motivates` / `context`; marked every abstract-only claim `[UNVERIFIED]` in `related_work_draft.md` and `verdict.md`.
7. **2026-12-04T10:30:00+05:30** — External HTTPS recovered; downloaded all 5 Priority-1 PDFs (`2510.01171`, `2603.15401`, `2609.15078`, `2610.11539`, `2611.17713`) and cloned `kashifimteyaza/design-theater.io` (`24` prompts + DHI scripts) into `research/raw/design-theater/`. Verified full text of all 5 Priority-1 papers (bringing `full text` verified core/priority count to `11/34`), updated `notes/`, `comparison.csv`, `verdict.md`, and `related_work_draft.md`.
8. **2026-12-04T10:34:00+05:30** — Locked Stage A choices per user instructions: `devkit` arm = `anti-slop-design/SKILL.md` (`6,157` B, pinned `devkit` commit `8e5d494`), prompt corpus = `Design Theater` (`2607.22928`) 24 prompts, execution via local Ollama models (`qwen2.5-coder:3b`, `llama3.2:3b`) + `agy` (`gemini-4-hydrogen-low`), and APA 7th manuscript format.
9. **2026-12-04T11:07:00+05:30** — Completed `12`-page `C0_no_skill` baseline pilot (`4` tasks × `3` models). Observed `11/12` (`91.7%`) baseline pages defaulted to muted off-white, warm cream, or pale-gray page backgrounds (`#faf6f0–#faf9f6` in `4/4` Gemini 4 Hydrogen, `#f4f4f9` in `3/4` Qwen 2.5 Coder 3B, `#f7f7f7/#f2f2f2/#f5f5dc` in `4/4` Llama 3.2 3B). Froze `C3_one_line_ban` (`SKILL.md`, 1-line ban targeting that observed default), `C2_length_control` (`6,064` B, `-1.51%` vs `6,157` B, 0 UI/web keywords), and `C4_sampled_config` (Verbalized Sampling across 6 visual axes). Launched Stage B2 pilot across `C1–C4`.

## 2026-12-04 — Full 180-Cell Experiment, Analysis, and Manuscript Completion
- **Experimental Matrix**: `3 models` (`gemini-4-hydrogen-low` via `agy`, `qwen2.5-coder:3b` and `llama3.2:3b` via Ollama `num_ctx=6144`, `num_predict=2200`, deterministic CRC32 seeds, `temperature=0.7`) x `5 conditions` (`C0_no_skill`, `C1_devkit` `6,157` B, `C2_length_control` `6,064` B, `C3_one_line_ban` `340` B, `C4_sampled_config` `3,567` B) x `6 stratified Design Theater tasks` (`task1.1`, `task1.4`, `task2.1`, `task2.6`, `task3.1`, `task3.5`) x `2 replicates` = **180 runs**.
- **Completion Rate**: **176 / 180 valid HTML pages (97.8%)**: `60/60` (`gemini-4-hydrogen-low`), `60/60` (`llama3.2:3b`), `56/60` (`qwen2.5-coder:3b`, with `4` base64-repetition truncations in `C0` `task3.5`, `C1` `task2.1`, `C2` `task2.1`, `C3` `task1.1`).
- **Evaluation & Verification**:
  - Unit tests (`test_score_pages.py`): `4/4 OK` in `0.009s`.
  - All `176` pages rendered and probed in headless Microsoft Edge (`dom_probe.mjs`), scored (`score_pages.py`), compliance-scanned (`lint-design.mjs`), and blindly evaluated across all 3 models in shuffled 5-image batches (`blind_evaluator.py`, `176/176` scored cleanly, zero dropped rows).
  - Final statistics (`analyze_results.py`), `manuscript_spec.json` (`Abstract = 207 words`, `0` AI cliché hits, `22/22` in-text citations aligned 1-to-1 with References), `manuscript.docx` (`build_manuscript_docx.py`), and `manuscript.pdf` (`26 pages`, exported via Word 16 COM and visually verified across title, abstract, body, all 4 APA tables, all 3 `300 dpi` figures, conclusion, and references).
