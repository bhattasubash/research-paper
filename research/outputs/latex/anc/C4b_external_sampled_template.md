---
name: external-sampled-design-config
description: >
  Template for C4b_external_sampled. At runtime, sampler.py selects one valid 6-axis configuration via seeded PRNG independently of LLM typicality estimates and injects the concrete specification.
---

# External Sampled Design Configuration (Template)

This condition uses an external seeded PRNG (`research/scripts/sampler.py`) over a fixed 6-axis taxonomy (10 palettes x 5 typography pairings x 5 hero compositions x 5 section rhythms x 4 corner geometries x 5 domain signature widgets, filtered by WCAG >= 4.5:1 contrast and aesthetic compatibility rules).

At execution time, `run_experiment.py` deterministically samples one configuration from the valid pool using the cell's CRC32 seed and injects the frozen specification via `render_c4b_skill_text(cfg)`.
