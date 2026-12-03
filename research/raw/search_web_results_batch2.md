# Raw Search Results (Batch 4–5: Prioritized Corpus Verification & Novelty Check)

Saved: 2026-12-03

## Query 31: `"2609.15078" "Enabling Creative Exploration for Vibe Design Agents" models metrics results limitations`
- **Title / ID**: *Enabling Creative Exploration for Vibe Design Agents* (`arXiv:2609.15078`)
- **Authors**: Yifan Zhang, Nghi D. Q. Bui, Georgios Evangelopoulos, Arnaud Benard (Google Labs)
- **Method**: Separates design exploration from code implementation via (1) a Verbalized Sampling pre-pass proposing structured design specs (UI themes, color palettes, typography, visual-asset prompts) with typicality scores/weights, (2) an external temperature-scaled selector policy choosing one direction, and (3) downstream code realization under fixed decoding settings.
- **Metrics / Scale**: Selection coverage & screenshot variation across 168 benchmark prompts; LLM-judge win/loss ratios; online deployment over >3 million tasks tracking code exports, negative feedback events, prompt correction interactions, and operational latency.
- **Key Numbers**: Selection coverage expanded from baseline collapse of `1.00` theme option up to `~2.87` distinct options; LLM-judge win/loss ratio peaked around `1.32` on visual-asset prompts while preserving structural similarity; >3M online tasks showed fewer negative feedback events, modest latency impact, and increased prompt/correction interactions.
- **Limitations**: Exploration-steering dilemma (broader initial options increase back-and-forth user corrections); statistical uncertainty on hard code-export conversion rates.

## Query 32: `"2610.11539" "Design Creativity Bench" models tasks metrics results limitations`
- **Title / ID**: *Design Creativity Bench: Measuring creativity in LLM-Generated UI* (`arXiv:2610.11539`)
- **Authors**: Aman Russia, Abhijit Bhole, Prashank Gupta, Dipanjan Dey (Kombai, Oct 2026)
- **Setup**: 15 frontier LLMs + human designer baselines across 80 open-ended UI tasks × 2 product domains = 160 briefs (2,400 HTML/frontend interfaces). Briefs specify acceptance criteria while leaving layout, information architecture, hierarchy, and visual style open.
- **Metrics & Numbers**:
  - Originality (same-prompt distinctiveness): `0.592` (model–model) vs `0.764` (human–model).
  - Creative Range (cross-domain shift): `0.581` (models) vs `0.902` (human designers).
  - Appropriateness (% acceptance criteria met): all models `>90%`, top models `99.2%` vs human `98.0%`.
- **Limitations**: Algorithmic difficulty of measuring subjective UI creativity; reliance on structural/visual distance metrics across HTML outputs.

## Query 33: `"2602.12670" OR "2603.13036" OR "2605.23657" OR "2607.22928" OR "2608.23067" site:arxiv.org/html`
- Confirmed HTML canonical records for those 5 core arXiv papers; no citing papers surfaced on `arxiv.org/html`.

## Query 34: `"SWE-Skills-Bench" OR ... OR "A Cognitive Framework for Idea Diversity" arxiv id authors year`
- Confirmed `arXiv:2602.20408`: *A Cognitive Framework for Idea Diversity in Large Language Models*, Yuting Deng, Melanie Brucks, Olivier Toubia (Columbia Business School, Feb 2026, rev. Nov 2026).

## Query 35: `"SKILL.md" "anti-pattern" OR "negative" OR "diversity" OR "default" "web" OR "UI" arxiv 2026`
- Confirmed `2607.01456` (*From Anatomy to Smells*), `2604.24026` (*From Skill Text to Skill Structure: The Scheduling-Structural-Logical Representation for Agent Skills*), and web-agent dark-pattern studies (`DECEPTICON`).

## Query 36: `"SWE-Skills-Bench" "Han" 2026 arxiv OR "SkillGuardBench" arxiv id OR "2604.24026"`
- Confirmed `arXiv:2603.15401`: *SWE-Skills-Bench: Do Agent Skills Actually Help in Real-World Software Engineering?* — Tingxu Han, Yi Zhang, Wei Song, Ye Shang, Chunrong Fang, Zhenyu Chen, Youcheng Sun, Lijie Hu.
  - Agents/Models: Claude Code (Haiku 4.5, Kimi-K2.6), Codex CLI (GPT-5.4-mini, Kimi-K2.6).
  - Scale: 98 public SE `SKILL.md` skills (early version 49 skills / ~565 tasks; expanded to 98 skills / 3,920–7,840 evaluation cells).
  - Key Numbers: Overall test pass ratio `76.6%` -> `76.9%`; `92 / 98` skills had no statistically significant effect; top golden skill gain `+17.7 pp`, worst harmful loss `-17.0 pp`.
- Confirmed `arXiv:2604.24026` (*From Skill Text to Skill Structure*), `arXiv:2606.03024` (*SkillGuard*).

## Query 37: `"2608.20614" OR "2607.01456" OR "2608.06891" OR "2606.11435" authors models tasks metrics numbers`
- `2608.20614`: *Evaluating Skills, Not Just Agents: Agentic Continuous Evaluation of Skills (ACES)* — Christopher Kevin et al. (NVIDIA); 145 real skills; Skill Lift, Accuracy, Goal Accuracy, `behavior_check`; static scan Spearman `rho ≈ 0.14` vs live judge; `~27%` of production paired skill runs show zero or negative lift.
- `2607.01456`: *From Anatomy to Smells: An Empirical Study of SKILL.md in Agent Skills* — David Boram Hong, Aaron Imani, Iftekhar Ahmed (UC Irvine); 13 high-level / 44 low-level semantic components, 26 best practices; `>99%` of real-world `SKILL.md` files contain at least one skill smell.
- `2608.06891`: *SkillEval: Decomposing Agent Skill Quality into Interpretable Signals* — Jiahui Han, Qinuo Li, Ziheng Peng, Haotian Wu, Haoze Liu, Danfeng Shan, Guanchu Wang, Huiqi Deng, Ninghao Liu; 6 dimensions (`A1` Trigger Clarity, `B1` Content Consistency, `B2` Technical Specificity, `C1` Workflow Integrity, `C2` I/O Explicitness, `D1` Failure Awareness), AUROC / Mean Paired Margin.
- `2606.11435`: *Agent Skill Evaluation and Evolution: Frameworks and Benchmarks* — Kexin Ding, Yang Zhou, Can Jin, Feng Tong, Mu Zhou, Dimitris N. Metaxas (survey).

## Query 38: `"2510.01171" OR "2510.22954" OR "2509.21267" OR "2604.01504" OR "2504.12522" models tasks metrics numbers`
- `2510.01171` (*Verbalized Sampling*): 1.6x–2.1x creative writing diversity increase over direct prompting without harming safety/accuracy; probability threshold examples `p < 0.10`.
- `2510.22954` (*Artificial Hivemind*): INFINITY-CHAT (26K queries, 6 top-level / 17 subcategories, 31,250 human annotations, ~25 per example); inter-model and intra-model homogeneity.
- `2504.12522` (*Evaluating the Diversity and Quality of LLM Generated Content*, COLM): Effective Semantic Diversity (`Div_fixed`, `Div_pair`) over sample budget `K`, test-case validity `V=1`, comparing DPO/PPO/GRPO.

## Query 39: `"2602.20408" OR "2511.20251" OR "2603.16417" OR "2505.14810" OR "2505.11423" models tasks metrics numbers`
- `2602.20408`: *A Cognitive Framework for Idea Diversity in Large Language Models* (Deng, Brucks, Toubia, 2026).
- `2511.20251`: *PromptMoG* (Ruan et al., 2025), LPD-Bench (Generative Diversity, Semantic Fidelity, Aesthetic Score).
- `2603.16417`: *Via Negativa for AI Alignment* (Quan Cheng, 2026).
- `2505.14810`: *Scaling Reasoning, Losing Control* (Fu et al., 2025), MathIF benchmark.
- `2505.11423`: *When Thinking Fails* (Li et al., 2025, NeurIPS Spotlight), IFEval & ComplexBench.

## Query 40: `"Enabling Creative Exploration for Vibe Design Agents" ("ban" OR "negative" OR "SKILL.md" OR "IDE" OR "length" OR "Vendi") -site:github.com`
- Confirmed `2609.15078` does NOT evaluate `SKILL.md` files, IDE agents, a ban rule, default displacement, or a length-matched control; it implements a pre-pass Verbalized Sampling + external selector architecture in vibe design agents.

## Query 41: `"Comparing the Quality of Code Generated by Vibe Coding Tools" "2608.16302" authors models metrics numbers limitations`
- Authors: Gustavo da Mota, Kiev Gama (2026). Tools: Lovable, Vercel v0, Replit (3 projects each = 9 web apps). SonarQube metrics (total issues, severity, remediation effort, cyclomatic/cognitive complexity, duplication, smells/KLOC).

## Query 42: `"2606.15828" ... AND "2604.24026" ...`
- `2606.15828`: *Configuration Smells in AGENTS.md Files: Common Mistakes in Configuring Coding Agents* — Hélio Victor F. dos Santos, Vitor Costa, João Eduardo Montandon, Luciana Lourdes Silva, Marco Túlio Valente; 100 OSS repos (`AGENTS.md`/`CLAUDE.md`), 207 smell instances across 6 types (Lint Leakage 62%, Context Bloat 42%, Skill Leakage 35%, Conflicting Instructions 28%, Init Fossilization 24%, Blind References 16%); Skill Leakage + Conflicting Instructions co-occur with +83% Context Bloat likelihood.
- `2604.24026`: *From Skill Text to Skill Structure* — Qiliang Liang, Hansi Wang, Zhong Liang, Yang Liu; SSL representation; Skill Discovery MRR@50 `0.649 -> 0.729` (or `0.573 -> 0.707`), Risk Assessment macro-F1 `0.409 -> 0.509` (or `0.744 -> 0.787`).

## Query 43: `"2509.21267" ... AND "2604.01504" ...`
- `2509.21267`: *Task-Dependent Evaluation of LLM Output Homogenization* / *LLM Output Homogenization is Task Dependent* — Shomik Jain, Jack Lanchantin, Maximilian Nickel, Candace Ross, Karen Ullrich, Ashia Wilson, Jamelle Watson-Daniels (Meta FAIR / MIT); 8-category taxonomy + task-anchored functional diversity + task-anchored sampling.
- `2604.01504`: *Magic, Madness, Heaven, Sin: LLM Output Diversity is Everything, Everywhere, All at Once* — Harnoor Dhingra (Microsoft); 4 normative axes (epistemic/madness, interactional/magic, societal/sin, safety/heaven).

## Query 44: `"2509.16779" ... AND "2411.03477" ...`
- `2509.16779`: *Improving User Interface Generation Models from Designer Feedback* — Jason Wu et al. (Apple / CHI 2026); 21 designers, ~1,500 annotations; Elo: Sketch-trained 1054 (0.59 win), Revision-trained 1026 (0.54), UIClip 1009 (0.52), Qwen2.5-Coder 977 (0.46), Comment-trained 970 (0.45), Ranking-trained 962 (0.44).
- `2411.03477`: *CrowdGenUI* — Yimeng Liu, Mohan Sra, Chao Xiao (2024); 50 participants, 720 user preferences (30 responses × 3 aspects × 8 tasks).

## Query 45: `"2603.04601" ... AND "2605.24117" ...`
- `2603.04601` (*Vibe Code Bench*): 16 frontier models on held-out test split, best model pass rate `61.8%`.
- `2605.24117` (*SkillEvolBench*): OSU / UChicago / UCL / UMich / Amazon; 10 model configurations across Claude Code (Opus 4.6/4.5, Sonnet 4.6/4.5), Codex CLI (GPT-5.4, GPT-5.3-Codex, GPT-5.2-Codex), Gemini CLI (Gemini 3.1 Pro, 3 Flash, 2.5 Pro); raw-trajectory reuse often beats distilled skills under frozen ESR.

## Query 46: `"The Vendi Score" TMLR 2023 "2210.02410" AND "Goree" "Bootstrap" 2021`
- `2210.02410`: *The Vendi Score: A Diversity Evaluation Metric for Machine Learning* — Dan Friedman, Adji Bousso Dieng (arXiv 2022 / TMLR 2023).
- `goree2021`: *Investigating the Homogenization of Web Design: A Mixed-Methods Approach* — Sam Goree, Bardia Doosti, David J. Crandall, Norman Makoto Su (CHI 2021); screenshots 2003–2019 showing layout convergence after 2007 driven by mobile shift & Bootstrap.
