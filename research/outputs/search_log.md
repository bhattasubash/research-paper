# Systematic Literature Search & Screening Log

All structured queries, date windows, screening counts, and full-text verification provenance supporting [comparison.csv](file:///c:/Users/SUBASH/Desktop/research%20paper/research/outputs/comparison.csv) and [verdict.md](file:///c:/Users/SUBASH/Desktop/research%20paper/research/outputs/verdict.md).

## 1. Search Strategy & Databases
- **Search dates:** December 3–5, 2026.
- **Databases & sources queried:** arXiv (`cs.HC`, `cs.CL`, `cs.SE`, `cs.AI`), ACM Digital Library (CHI proceedings), SIAM Journal on Computing / DOI resolver, Semantic Scholar web index, OpenAlex metadata, and GitHub (`design-theater.io` public prompt repository).
- **Eligibility criteria:** Peer-reviewed papers or 2024–2026 preprints addressing (a) generative UI / LLM web design homogenization, (b) coding-agent `SKILL.md` / `AGENTS.md` / `DESIGN.md` instruction efficacy, (c) inference-time negative constraints or Verbalized/attribute sampling for output diversity, or (d) formal visual/structural diversity metrics (Vendi Score, CIELCh Earth Mover's Distance, ordered tree edit distance).
- **Acquisition note:** Automated API endpoints (`export.arxiv.org`, Semantic Scholar REST API, OpenAlex) experienced strict unauthenticated rate limits and local TLS certificate constraints; therefore, all candidate metadata was verified via curated web-index queries and direct full-text PDF retrieval for primary cited papers.

## 2. Screening Funnel Summary

| Stage | Count | Outcome / Exclusion Criterion | Output Artifact |
| --- | ---: | --- | --- |
| Pre-loaded workspace seed corpus | 6 | Full text extracted and read in workspace (`2602.12670`, `2603.13036`, `2605.23657`, `2607.22928`, `2608.23067`, `2610.21185`) | Workspace root `*.txt` |
| Structured web-search discovery (32 query batches) | 78 candidate records | Deduplicated across overlapping arXiv/ACM/conference queries | `research/raw/search_web_results*.md` |
| Title & abstract screening | 35 retained | Excluded practitioner blog posts without evaluation and non-generation benchmarks; added Zhang & Shasha (1989) algorithmic baseline | [comparison.csv](file:///c:/Users/SUBASH/Desktop/research%20paper/research/outputs/comparison.csv) |
| Full-text PDF extraction & verification | 14 verified full text; 21 abstract only | Full PDFs verified for all 14 works directly cited in manuscript hypotheses, baselines, metrics, and related work | `research/papers/*.pdf` & `research/notes/*.md` |

## 3. Structured Query Log

| Batch | Date | Source | Query Scope / Theme | Retained / Key Verified Papers |
| --- | --- | --- | --- | --- |
| Q01 | 2026-12-03 | Workspace seed corpus | Pre-existing full-text `.txt` papers | 6 (`2602.12670`, `2603.13036`, `2605.23657`, `2607.22928`, `2608.23067`, `2610.21185`) |
| Q02 | 2026-12-03 | Web / arXiv | Generative UI homogenization & vibe coding design quality | 6 (`2610.11539`, `2603.04601`, `2608.16302`, `2509.16779`, `2411.03477`, Goree et al. 2021) |
| Q03 | 2026-12-03 | Web / arXiv | LLM mode collapse, Verbalized Sampling & attribute-space sampling | 8 (`2609.15078`, `2510.01171`, `2510.22954`, `2509.21267`, `2604.01504`, `2504.12522`, `2511.20251`, `2504.14367`) |
| Q04 | 2026-12-03 | Web / arXiv | Agent `SKILL.md` benchmarks, smells, `DESIGN.md` & length controls | 9 (`2603.15401`, `2611.17713`, `2608.20614`, `2607.01456`, `2608.06891`, `2604.24026`, `2606.15828`, `2605.24117`, `2606.11435`) |
| Q05 | 2026-12-03 | Web / arXiv | Negative constraints, reasoning obedience & cognitive fixation | 4 (`2603.16417`, `2505.14810`, `2505.11423`, `2602.20408`) |
| Q06 | 2026-12-03 | Web / ACM / SIAM | Visual & structural diversity metrics (Vendi Score, tree edit distance) | 2 (`2210.02410`, Zhang & Shasha 1989) |
| Q07 | 2026-12-04 | Direct PDF retrieval | Priority-1 & metric foundational full-text PDF extraction | 8 PDFs (`2510.01171`, `2603.15401`, `2609.15078`, `2610.11539`, `2611.17713`, `2210.02410`, Goree et al. 2021, Zhang & Shasha 1989) |
| Q08 | 2026-12-04 | GitHub | Public prompt benchmark repository (`design-theater.io`) | 24 stratified prompts (`design_theater_24_prompts.json`) |
