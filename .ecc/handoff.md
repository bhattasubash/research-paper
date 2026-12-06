# Session Handoff (Per-Venue Submission Bundles: arXiv, IEEE, Workshop)

## Final Completed State
- **Venue Bundles Organized (`research/outputs/venues/`):**
  - `arxiv/`: `main.tex`, `references.bib`, `figures/` (4 PNGs), `anc/` (8 ancillary files), `arxiv_submission.zip`, `README.md`.
  - `ieee/`: Two-column `main_ieee.tex` (`\documentclass[journal]{IEEEtran}`, numbered `\cite{}`, `\table*`/`\figure*`, AI disclosure in `Acknowledgments`, `Conflicts of Interest`), separated `supplementary.tex` + `supplementary_material.docx` + 7-page `supplementary_material.pdf` (Appendices A-C moved out), `references.bib`, `figures/`, `ieee_submission.zip`, `README.md`.
  - `workshop_blind/`: `main_workshop_blind.tex` (`\anonymoustrue`), `references.bib`, `figures/`, `workshop_blind_submission.zip`, `README.md`.
- **Verification:**
  - `generate_ieee_paper.py` IEEE lint passed (`IEEEtran`, 14 `\cite{}`, 0 `natbib`/`geometry`/appendix, 100% ASCII).
  - Unit test suite and `venues/` privacy scan executed prior to push.

## Remaining User Actions
- Compile `main_ieee.tex` + `supplementary.tex` via Overleaf or local MiKTeX (`pdflatex -> bibtex -> pdflatex x2`) for final IEEE submission PDF (using `supplementary_material.pdf` already exported or TeX-compiled).
- Keep `human_eval_key_PRIVATE.csv` / `pair_eval_key_PRIVATE.csv` offline.
