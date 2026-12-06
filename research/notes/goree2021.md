# goree2021 — Investigating the Homogenization of Web Design: A Mixed-Methods Approach

- **Verified**: full text
- **Source Status**: LOCAL PDF EXTRACTED (research/papers/3411764.3445156.pdf, 14 pp.)
- **PDF / Reference URL**: https://doi.org/10.1145/3411764.3445156
- **Title**: Investigating the Homogenization of Web Design: A Mixed-Methods Approach
- **Authors**: Sam Goree, Bardia Doosti, David J. Crandall, Norman Makoto Su
- **Year**: 2021
- **Venue / arXiv ID**: Proceedings of the 2021 CHI Conference on Human Factors in Computing Systems (CHI '21), Article 536, ACM

## Study Summary
- **Task**: Mixed-methods longitudinal CV analysis of representative website screenshots (2003–2019) from Internet Archive/Alexa plus semi-structured interviews with 11 web design professionals.
- **Models Tested**: N/A (historical web corpus; CNN/ResNet visual features and hand-engineered color/layout representations).
- **Conditions**: Longitudinal comparison across 2003–2019 (pre- vs. post-2007 mobile & Bootstrap shift).
- **Metrics**: Earth Mover's Distance (EMD) on color histograms and spatial layout block maps; Euclidean embedding distance.
- **Key Results (with numbers)**: Websites diverged prior to 2007 but became significantly more similar after 2007, with average layout distance dropping over 30% overall since 2007 (Abstract, p. 1) and declining 43% between 2010 and 2019 (Introduction, p. 2); interviews link convergence to CSS frameworks (e.g., Bootstrap), templates, and mobile-first standardization.
- **Stated Limitations**: Relies on sampled Internet Archive/Alexa homepages and 11 interviewed practitioners; computer-vision color/layout abstractions cannot capture every semantic nuance (§5–6).

## Relevance to Hypotheses
- **H1 (ban shifts to another default without raising diversity)**: **context** — Abstract, §1, §3 (establishes historical pre-LLM web design convergence and EMD-based color/layout measurement).
- **H2 (sampled configuration beats ban/general skill at similar quality)**: **NEUTRAL** — N/A
- **H3 (skill gain vs equal-length irrelevant control < gain vs no skill)**: **NEUTRAL** — N/A

## Short Quote (< 25 words)
- "designs have become significantly more similar since 2007, especially for page layouts where the average distance between sites decreased by over 30%." (Abstract, p. 1)
