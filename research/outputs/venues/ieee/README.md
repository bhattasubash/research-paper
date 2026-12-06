# IEEE Transactions / Journal Submission Bundle

- `main_ieee.tex`: Two-column `IEEEtran` manuscript (`[letterpaper,journal]` mode, `\markboth` running headers, `stfloats` floats, numbered `IEEEtran` citations via `\cite{}`, `table*`/`figure*` spans, AI disclosure in `Acknowledgments`, `Conflicts of Interest` before `References`, appendices separated).
- `references.bib`: Complete 14-entry BibTeX bibliography.
- `figures/`: High-resolution figures (`fig1_qualitative_grid.png`–`fig4_craft_and_functional.png`).
- `supplementary.tex` & `supplementary_material.pdf`: Standalone Supplementary Material containing Sections S1–S3 (all 6 frozen `SKILL.md` texts, 19,825-state taxonomy Table S1, VLM rubric Table S2).
- Compile locally or on Overleaf: `pdflatex main_ieee && bibtex main_ieee && pdflatex main_ieee && pdflatex main_ieee`.
