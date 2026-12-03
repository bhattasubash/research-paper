# Search Log

All search queries, API calls, dates, filters, raw result counts, and raw export paths for the systematic literature review.

| # | Date | Source / Database | Query / Endpoint | Filters / Scope | Raw Hits / Status | Kept / Notes | Raw Export |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| 0 | 2026-12-03 | Local Workspace | Existing `.txt` files in project root | 6 pre-loaded papers | 6 | Full text verified for 6 of 7 core papers | Project root `*.txt` |
| 1 | 2026-12-03 | arXiv API (`export.arxiv.org`) | `id_list=2603.13036,2605.23657,2610.21185,2608.23067,2602.12670,2607.22928,2610.11539` | Direct HTTPS | FAIL (TLS) | `CERTIFICATE_VERIFY_FAILED` (self-signed chain) | `research/raw/search_web_results.md` |
| 2 | 2026-12-03 | `arxiv.org` (`curl.exe` / `IWR`) | `HEAD https://arxiv.org/abs/2610.11539` | Direct HTTPS | FAIL (TLS) | `SEC_E_UNTRUSTED_ROOT` (cannot download PDFs) | `research/raw/search_web_results.md` |
| 3 | 2026-12-03 | Semantic Scholar (`browser`) | `semanticscholar.org` & `api.semanticscholar.org` for 7 core IDs | Browser webview | FAIL (TLS) | `net::ERR_CERT_AUTHORITY_INVALID` (blank pages) | `research/raw/search_web_results.md` |
| 4 | 2026-12-03 | `search_web` | Core 7 arXiv IDs verification batch (`2603.13036` ... `2610.11539`) | Web / arXiv | 7 | All 7 core IDs verified against exact titles | `research/raw/search_web_results.md` |
| 5 | 2026-12-03 | `search_web` | `"Design Creativity Bench" 2610.11539 arxiv` | Web / arXiv | 1 | Verified authors, metrics, HF dataset | `research/raw/search_web_results.md` |
| 6 | 2026-12-03 | `search_web` | `"Interrogating Design Homogenization in Web Vibe Coding" 2603.13036` | Web / arXiv | 1 | Verified authors & framing | `research/raw/search_web_results.md` |
| 7 | 2026-12-03 | `search_web` | `"LLM-generated UI diversity" OR "LLM UI diversity" arxiv OR "Semantic Scholar"` | Web / arXiv / S2 | 3 | Surfaced `2610.11539`, `2504.12522`, idea diversity | `research/raw/search_web_results.md` |
| 8 | 2026-12-03 | `search_web` | `"design homogenization" "generative AI" OR "vibe coding" paper arxiv` | Web / arXiv | 1 | Matched `2603.13036` | `research/raw/search_web_results.md` |
| 9 | 2026-12-03 | `search_web` | `"output homogeneity" "language models" OR "mode collapse" LLM diversity benchmark arxiv` | Web / arXiv | 5 | `2510.22954`, `2509.21267`, `2604.01504`, `2510.01171`, knowledge collapse | `research/raw/search_web_results.md` |
| 10 | 2026-12-03 | `search_web` | `"agent skills benchmark" OR "SKILL.md" evaluation arxiv 2025 2026` | Web / arXiv | 9 | `2602.12670`, `2608.20614`, `2608.06891`, `2607.01456`, `2606.11435`, etc. | `research/raw/search_web_results.md` |
| 11 | 2026-12-03 | `search_web` | `"negative constraints" LLM compliance OR "negative instruction" following arxiv` | Web / arXiv | 6 | `2603.16417`, `2505.11423`, `2505.14810`, RAIF, `2410.12194`, `2405.02814` | `research/raw/search_web_results.md` |
| 12 | 2026-12-03 | `search_web` | `"constraint strength" "output diversity" OR "constraints" diversity LLM arxiv` | Web / arXiv | 5 | `2605.23657`, `2511.20251`, format collapse, G2, QEMPO | `research/raw/search_web_results.md` |
| 13 | 2026-12-03 | `search_web` | `"default substitution" OR "default displacement" language models OR LLM arxiv` | Web / arXiv | 4 | Cultural defaults, likelihood displacement, RLM, latent steering | `research/raw/search_web_results.md` |
| 14 | 2026-12-03 | `search_web` | `"vibe coding" "design quality" OR "web design" evaluation benchmark arxiv` | Web / arXiv | 3 | `2603.04601`, ViBench, `2608.16302` | `research/raw/search_web_results.md` |
| 15 | 2026-12-03 | `search_web` | `"Vendi score" "web page" OR "UI" OR "HTML" generation diversity arxiv` | Web / arXiv | 2 | `2610.21185`, `2210.02410` | `research/raw/search_web_results.md` |
| 16-22 | 2026-12-03 | `search_web` | Forward citation queries for the 7 core papers (incl. `domain:semanticscholar.org`, `domain:arxiv.org`) | Web / S2 / arXiv | 0 citing lists | `search_web` cannot retrieve live S2 "Cited by" lists | `research/raw/search_web_results.md` |
| 23 | 2026-12-03 | `search_web` | `banning OR "ban" OR "avoid" "design default" OR "Tailwind" OR "Inter" LLM UI web generation diversity arxiv` | Web / arXiv | 5 | `2411.03477`, `2509.16779`, `2504.12522`, AlignUI, A11yn; no ban-displacement UI paper | `research/raw/search_web_results.md` |
| 24 | 2026-12-03 | `search_web` | `"length-matched" OR "equal-length" "irrelevant" skill control visual design UI generation arxiv` | Web / arXiv | 1 | Only `2608.23067` (functional correctness); none on visual design | `research/raw/search_web_results.md` |
| 25 | 2026-12-03 | `search_web` | `"sampled" OR "sampling" attribute configuration "SKILL.md" OR "agent skill" web UI design arxiv` | Web / arXiv | 3 | `2610.21185`, `2609.15078`, `2608.23067` | `research/raw/search_web_results.md` |
| 26 | 2026-12-03 | `search_web` | `"vibe design" OR "vibe agents" "verbalized sampling" "attribute" OR "design exploration" arxiv 2026` | Web / arXiv | 2 | Verified `2609.15078` & `2510.01171` | `research/raw/search_web_results.md` |
| 27-30 | 2026-12-03 | `search_web` | ArXiv ID / author resolution batches (4 parallel queries) | Web / arXiv | 19 | Verified 19 exact arXiv IDs & authors | `research/raw/search_web_results.md` |
