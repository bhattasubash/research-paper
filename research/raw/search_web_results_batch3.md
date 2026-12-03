# Raw Search Results (Batch 6: Final Novelty Checks)

Saved: 2026-12-03

## Query 47: `"default displacement" OR "ban" "design default" OR "negative constraint" "Tailwind" OR "Inter" OR "shadcn" "web design" LLM arxiv 2025 2026`
- Surfaced practitioner tooling (`@shadcn/lint` enforcing negative design-system constraints) and design-system docs (`shadcn/ui` / Tailwind v4 tokens), with **zero** academic papers studying default displacement when banning a visual default in LLM web generation.

## Query 48: `("SKILL.md" OR "agent skill") ("visual design" OR "web design" OR "UI") ("length-matched" OR "sampled configuration" OR "attribute sampling") arxiv 2026`
- Surfaced `DesignSpecs` (`arXiv:2611.17713`), `VisualSkill` (`arXiv:2606.18448`), `OpenSkillEval` (`arXiv:2605.23657`), and `Mine, Sample, Render` (`arXiv:2610.21185`). No paper combines sampled attribute configuration inside a `SKILL.md` agent skill or runs a length-matched irrelevant control on visual design.

## Query 49: `"DesignSpecs" "DESIGN.md" OR "VisualSkill" OR "AutoVisualSkill" arxiv id authors metrics numbers`
- Confirmed `arXiv:2611.17713`: *DesignSpecs: A DESIGN.md Dataset of Visual Design Specifications for AI Agents* — Jialiang Wei, Walid Maalej (Hasso Plattner Institute, University of Potsdam). Scanned `613,207` `DESIGN.md` files (Oct 2026) across GitHub; filtered to `36,906` valid files across `15,794` repos (`17,240` unique entries) using `@google/design.md` linter.
- Confirmed `arXiv:2606.18448`: *VisualSkill: Multimodal Skills for Computer-Use Agents* (GUI interaction skills, not visual web-page generation diversity).

## Query 50: `"DesignSpecs" "2611.17713" experiments evaluation diversity OR "DESIGN.md" generation`
- Confirmed `2611.17713` is a dataset & benchmark roadmap paper (Hugging Face `Jl-wei/DesignSpecs`) without generation/diversity intervention experiments yet.

## Query 51: `"MAP-Elites" OR "quality-diversity" ("UI" OR "web" OR "HTML" OR "frontend") LLM generation diversity arxiv 2025 2026`
- Surfaced `arXiv:2504.14367` (*Diverse Prompts: Illuminating the Prompt Space of Large Language Models with MAP-Elites*, IEEE CEC / Apr 2025), `arXiv:2606.00801` (QD safety attacks), `arXiv:2504.12522`, `arXiv:2609.02000` (declarative UI small models), and `arXiv:2510.03456` (*WebRenderBench*, layout-style consistency). No paper tests MAP-Elites / QD inside agent skills or tests default displacement.
