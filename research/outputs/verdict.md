# Literature Review Verdict & Go/No-Go Recommendation

## 1. Go / No-Go Recommendation: **GO (With Sharp Framing)**

**Decision: GO.** Across 34 reviewed papers (6 `full text` verified from workspace files; 28 `abstract only` verified via `search_web` summaries/abstracts because direct external HTTPS downloads and Semantic Scholar scraping hit an environment TLS certificate authority error; unverified full-text fields marked `UNVERIFIED`), **no existing study tests H1–H3 together or tests default displacement in LLM web design**. All three hypotheses remain genuinely open as empirical questions in IDE coding agents.

However, two recent 2026 preprints—**`2609.15078` [UNVERIFIED]** (*Enabling Creative Exploration for Vibe Design Agents*, abstract-only) and **`2610.21185`** (*Mine, Sample, Render*, full text verified incl. Appendix A)—already indicate or demonstrate that decoupling design-configuration sampling from code generation substantially increases visual UI/webpage diversity. Our paper must **not** claim novelty for "sampling design attributes increases webpage diversity" in isolation. Instead, novelty rests on three unaddressed contributions:
1. **Measuring default displacement (H1)** when banning a recurring design default via a negative-constraint skill (`one-line ban`) versus a general skill (`devkit`), distinguishing genuine spreading from secondary-mode collapse.
2. **Comparing a sampled-configuration `SKILL.md` rule head-to-head against a general skill, a one-line ban rule, and a length control inside coding agents while jointly scoring visual diversity and design quality (H2)** (missing from `2610.21185`, `2609.15078`, and `2605.23657`).
3. **Transferring `2608.23067`'s length-matched irrelevant control to visual web design (H3)** across at least two models including Gemini (absent from `2608.23067` and `2610.21185`).

*(Note on `2605.23657`: OpenSkillEval includes a report-generation skill named `devkit` in Fig. 2b/Fig. 5, not in its Web Design skill set; whether it shares an author/source with your web `devkit` skill is `UNVERIFIED` and should be checked/disclosed.)*

---

## 2. Hypothesis Verdict Table

| Hypothesis | Verdict | Evidence Classification & Paper IDs | Remaining Gap |
| --- | --- | --- | --- |
| **H1**: Banning one design default shifts outputs to another default without raising overall diversity. | **OPEN** | **direct evidence**: `2605.23657` (`full text` — web skills carrying `MUST`/`NEVER` rules such as `ui-ux-pro-max` with `44 MUST + 10 NEVER` shift Vendi diversity `<0.02` (`-0.01`), while PPT/Poster constraint strength lowers diversity `-0.46` to `-3.07`). **motivates**: `2603.13036`, `2607.22928`, `2610.21185` (`full text` — default homogenization + Kimi ignoring no-JS rules); `2610.11539` [UNVERIFIED] (`abstract only`). **context**: `goree2021`, `2510.22954`, `2602.20408`, `2603.15401`, `2511.20251`, `2505.14810`, `2505.11423` [all UNVERIFIED]. **CONTRADICTS**: `2603.16417` [UNVERIFIED] (argues negative boundaries excel in RLHF *training*, opposite intuition for inference-time bans). | No study isolates a single default ban in LLM web UI generation or tracks which fallback visual defaults absorb displaced probability mass. |
| **H2**: A rule that samples a design configuration raises diversity more than a ban rule or a general skill file, at similar quality. | **PARTLY ANSWERED** *(mechanism verified; `SKILL.md` comparison & web quality OPEN)* | **direct evidence**: `2610.21185` (`full text` — corpus-mined attribute sampling boosts webpage text/image Vendi scores `2.158/2.446 -> 3.956/4.116` on `GPT-5.5`, `95.075%` odd-one-out removal; Appendix A contrasts against `AttrPrompt`, `Persona Hub`, `QDAIF`, `fLSA`, `LayoutDM`/`LayoutGPT`); `2609.15078` [UNVERIFIED] (`abstract only` — Verbalized Sampling pre-pass + selector expands UI theme coverage `1.00 -> ~2.87`, `1.32` judge win/loss). **motivates**: `2603.13036` (`full text`, style subfloors), `2504.12522` [UNVERIFIED] (quality-filtered diversity). **context**: `2510.01171`, `2509.21267`, `2511.20251`, `2611.17713`, `2504.14367` [all UNVERIFIED]. | Neither `2610.21185` nor `2609.15078` tests a portable `SKILL.md` rule in IDE coding agents, compares against a ban rule or general skill (`devkit`), or measures webpage design quality (`2610.21185` Appendix B.4.5–B.4.6 checks renderability/diversity only). |
| **H3**: A skill's gain over an equal-length irrelevant text is smaller than its gain over no skill. | **PARTLY ANSWERED** *(functional WebDev tested; visual design OPEN)* | **direct evidence**: `2608.23067` (`full text` — `C2` `±5%` byte irrelevant `SKILL.md` control across 1,000 Web-Bench tasks splits `C1-C0` into length distraction `Sonnet 4: ΔTotal=-4.2, ΔLength=-3.3`; `Qwen: -2.3, -3.5` vs content misalignment `GPT-5.1: -1.3, -0.2`; `DeepSeek: -2.0, -0.6`, with `60–95%` win survival). **motivates**: `2602.12670` (`full text`, §5.1 p. 7 explicitly calls for length-matched controls). **context**: `2511.20251`, `2606.15828`, `2505.14810`, `2505.11423` [all UNVERIFIED]. | No study applies a length-matched irrelevant skill control to visual UI design quality or screenshot diversity; direction (`C2` helping vs hurting visual diversity/quality) is untested. |

---

## 3. Five Strongest Threats to Novelty

1. **`2609.15078` — *Enabling Creative Exploration for Vibe Design Agents* (Zhang et al., Sep 2026)** *(abstract only; UNVERIFIED full text)*
   - **Overlap**: Decouples UI design exploration from code generation via a Verbalized Sampling pre-pass + external selector before fixed-temperature code generation; raises theme coverage (`1.00 -> ~2.87`) across 168 prompts and >3M online tasks (`UNVERIFIED` pending full text).
   - **Distinction**: Uses a multi-call product architecture rather than a `SKILL.md` agent rule; never tests ban rules, general design skills (`devkit`), length-matched controls, or default displacement (`UNVERIFIED` pending full text).
2. **`2610.21185` — *Mine, Sample, Render* (Triaridis et al., Oct 2026)** *(local full text)*
   - **Overlap**: Directly demonstrates on 100 webpage prompts (`GPT-5.5`, `Kimi K2.6`) that sampling mined design attributes increases DOM/screenshot Vendi diversity (`2.158/2.446 -> 3.956/4.116`) and VLM odd-one-out distinctiveness (`95.1–97.7%`).
   - **Distinction**: Explicitly omits webpage quality, usability, and content fidelity (`Appendix B.4.5–B.4.6`); uses an offline mining pipeline rather than an IDE `SKILL.md` skill; makes no comparison against ban rules, general skills, or length controls.
3. **`2605.23657` — *OpenSkillEval* (Ying et al., May 2026)** *(local full text)*
   - **Overlap**: Evaluates 8 public front-end web design `SKILL.md` skills (logging `MUST`/`NEVER` counts, visual quality, and `CSD-ViT-L` Vendi diversity) across 10 models/harnesses including `Gemini 3.1 Pro`, finding `<0.02` web-design diversity lift and negative constraint-diversity correlation in PPT/Poster.
   - **Distinction**: Compares heterogeneous community skills observationally rather than isolating a single-default ban, measuring default displacement, testing configuration sampling, or including a length-matched control.
4. **`2608.23067` — *Signal or Noise? / WebDev-Skills-Bench* (Yang & Fan, Aug 2026)** *(local full text)*
   - **Overlap**: Establishes the exact equal-length irrelevant `SKILL.md` (`C2`) control and `Rn` anti-pattern slice ablation across 4 models on 1,000 WebDev tasks, showing prompt-length artifacts drive large shares of skill effects.
   - **Distinction**: Evaluates functional Playwright correctness only (`§Limitations`); does not measure visual appearance, color/layout diversity, design quality, default displacement, or Gemini models.
5. **`2610.11539` (*Design Creativity Bench*, Oct 2026, *(abstract only; UNVERIFIED full text)*) & `2607.22928` (*Design Theater*, Jul 2026, *(local full text)*)**
   - **Overlap**: Formalize multi-dimensional UI homogenization/diversity benchmarks (`Originality`, `Creative Range`, `Appropriateness`, `DHI-Visual/Color/Layout`) across frontier models/tools and show low baseline originality (`0.592` vs `0.764`, `2610.11539` [UNVERIFIED]) and layout/visual convergence (`2607.22928`).
   - **Distinction**: Measure unmodified baseline tools/models only, with zero skill, ban-rule, sampling, or length-control interventions.

---

## 4. Unfetched PDFs for Manual Retrieval (TLS Certificate Block)

Direct HTTPS downloads in this environment fail TLS validation (`CERTIFICATE_VERIFY_FAILED` / `SEC_E_UNTRUSTED_ROOT` / `net::ERR_CERT_AUTHORITY_INVALID`). Six core papers were already present locally as `.txt` files (`2602.12670`, `2603.13036`, `2605.23657`, `2607.22928`, `2608.23067`, `2610.21185`). Below are the **28 remaining papers** (ordered by priority) for manual download into `research/papers/` if full-text verification is desired (plus Semantic Scholar forward-citation exports if needed):

### Priority 1 (Missing Core + Direct Novelty Threats)
- `2610.11539` (*Design Creativity Bench*): https://arxiv.org/pdf/2610.11539
- `2609.15078` (*Enabling Creative Exploration for Vibe Design Agents*): https://arxiv.org/pdf/2609.15078
- `2611.17713` (*DesignSpecs*): https://arxiv.org/pdf/2611.17713
- `2603.15401` (*SWE-Skills-Bench*): https://arxiv.org/pdf/2603.15401
- `2510.01171` (*Verbalized Sampling*): https://arxiv.org/pdf/2510.01171

### Priority 2 (UI Diversity, Vibe Coding, Mode Collapse & Constraints)
- `2510.22954` (*Artificial Hivemind*): https://arxiv.org/pdf/2510.22954
- `2604.01504` (*Magic, Madness, Heaven, Sin*): https://arxiv.org/pdf/2604.01504
- `2509.21267` (*LLM Output Homogenization is Task Dependent*): https://arxiv.org/pdf/2509.21267
- `2504.12522` (*Evaluating the Diversity and Quality of LLM Generated Content*): https://arxiv.org/pdf/2504.12522
- `2210.02410` (*The Vendi Score*): https://arxiv.org/pdf/2210.02410
- `2511.20251` (*PromptMoG*): https://arxiv.org/pdf/2511.20251
- `2602.20408` (*A Cognitive Framework for Idea Diversity in LLMs*): https://arxiv.org/pdf/2602.20408
- `2603.04601` (*Vibe Code Bench*): https://arxiv.org/pdf/2603.04601
- `2608.16302` (*Comparing the Quality of Code Generated by Vibe Coding Tools*): https://arxiv.org/pdf/2608.16302
- `2509.16779` (*Improving UI Generation Models from Designer Feedback*): https://arxiv.org/pdf/2509.16779
- `2411.03477` (*CrowdGenUI*): https://arxiv.org/pdf/2411.03477
- `2504.14367` (*Diverse Prompts with MAP-Elites*): https://arxiv.org/pdf/2504.14367
- `2603.16417` (*Via Negativa for AI Alignment*): https://arxiv.org/pdf/2603.16417
- `2505.14810` (*Scaling Reasoning, Losing Control*): https://arxiv.org/pdf/2505.14810
- `2505.11423` (*When Thinking Fails*): https://arxiv.org/pdf/2505.11423
- `goree2021` (*Investigating the Homogenization of Web Design*, ACM CHI 2021): `UNVERIFIED` direct open-access PDF URL (check ACM DL / author page)

### Priority 3 (Agent Skills & `SKILL.md` Ecosystem)
- `2608.20614` (*ACES*): https://arxiv.org/pdf/2608.20614
- `2607.01456` (*From Anatomy to Smells*): https://arxiv.org/pdf/2607.01456
- `2608.06891` (*SkillEval*): https://arxiv.org/pdf/2608.06891
- `2604.24026` (*From Skill Text to Skill Structure*): https://arxiv.org/pdf/2604.24026
- `2606.15828` (*Configuration Smells in AGENTS.md Files*): https://arxiv.org/pdf/2606.15828
- `2605.24117` (*SkillEvolBench*): https://arxiv.org/pdf/2605.24117
- `2606.11435` (*Agent Skill Evaluation and Evolution*): https://arxiv.org/pdf/2606.11435
