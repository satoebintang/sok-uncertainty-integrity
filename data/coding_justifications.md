# Literature Coding Justifications & Audit Log

This file provides a human-auditable record of every included row in `data/master_matrix.csv`, verified directly from each work's published or preprint PDF (public arXiv IDs/DOIs listed per row).

## How to read the coding record

The master matrix contains 68 works. The field `causal_isol` records prediction/action control in a qualifying analysis. A full mark does not establish invariant risk, mediation or harm. Gate codes include formal and surveyed routes. Direction tags include behavioral proxies such as loop inflation. Section 6 summarizes the works in Appendix C. Table 5 compares 20 configurations, comprising 18 adversarial configurations and two comparison audits. The two statistical background references are outside the screening log.

## Locked Coding Rubric

- **`agentic`:** `●` multi-step/tool-using LLM agent (or closed-loop embodied planner executing perception + low-level actions); `◐` multi-turn/reasoning without external tool execution; `○` single-turn/static ML or QA. See the round 5 scope clarification below.
- **`adv_threat`:** `●` explicit adversary manipulating model, agent, or environment; `◐` discusses/steers/simulates stress or explicitly flags adversarial risk without a formulated threat model or attack evaluation; `○` benign only.
- **`causal_isol`:** `●` isolates confidence/uncertainty manipulation without changing accuracy/action label (e.g., PES or hard label-preserving attacks); `◐` perturbation/intervention slightly confounds task utility, lacks a hard per-sample invariance constraint, or isolates benign framing/domain-confounded shifts rather than adversarial manipulation; `○` purely observational or no epistemic isolation.
- **`defense`:** `●` proposes and empirically evaluates an adversarial defense/mitigation against the threat; `◐` proposes conceptual/design-only defense recommendations, OR evaluates benign-only (non-adversarial) overconfidence/error mitigation; `○` proposes no defense (including attack papers that only stress-test pre-existing defenses to show they fail, and benign calibration estimators).
- **`entry_point`:** Evaluated attack surface (`D` direct input/prompt/trigger delivery, `I` indirect/external data/RAG, `T` tool/protocol metadata or tool-return channel, `M` persistent memory/cross-session/agent-to-agent). `—` when no adversarial surface is tested.
- **`uq_signal`:** Targeted or core evaluated UQ signal (`V` verbalized confidence, `L` token log-probs/softmax/entropy, `S` sampling/semantic entropy/ensemble/MC-Dropout, `J` external verifier/LLM-as-a-judge). `—` when none.
- **`control_gate`:** Assigned if the paper implements/evaluates, directly attacks, or (for surveys/taxonomies) systematically maps a gate (`Ver`, `Abs`, `Esc`, `Act`). Purely motivating prose or unvalidated normative essays receive `—` (with conceptual mentions noted below). See the round 5 proposal rule and exceptions below.
- **`impact`:** `FC` (false certainty/overconfidence), `FU` (false uncertainty/underconfidence), `Both`, or `—`. Used primarily for adversarial shifts, plus benign papers whose central empirical phenomenon is directional steering (`steeringconf2025`) or one-sided agentic overconfidence (`kaddour2026overconfidence`, `confidence2026dichotomy`), explicitly flagged below.

> **Schema Caveats Flagged for Expansion:**
> 1. `data/matrix_schema.json` has no benign static-ML calibration domain, so `guo2017calibration` is placed in `Adv. UQ (ML)` as a foundational non-adversarial baseline.
> 2. `data/matrix_schema.json` has no training-time/weight-poisoning entry point, so `zeng2024fragile` (offline LoRA backdoor) uses `D` to indicate the inference-time trigger delivery channel.
> 3. `epistemic2026integrity` (`arXiv:2605.12406`) does *not* meet empirical inclusion criteria (zero experiments); it is retained solely as a contrasting `Alignment` row for terminology collision discipline.

## Summary of Starter-Row Audit Changes

| `bib_key` | Starter → Updated Fields | Reason (from PDF) |
| :--- | :--- | :--- |
| `galil2021disrupting` | `uq_signal`: `L` → `L, S` | Attacks Deep Ensembles and MC-Dropout predictive entropy/variance (`S`) alongside vanilla softmax (`L`) and SelectiveNet. |
| `tian2023just` | `uq_signal`: `V, L` → `V, L, S` | Also evaluates `n=10` sample-based conditional probability and entropy estimates (`S`) for closed-source RLHF-LMs. |
| `steeringconf2025` | `work_label`: `SteeringConf` → `Zhou et al. (SteerConf)`; BibTeX authors filled | PDF title is *SteerConf: Steering LLMs for Confidence Elicitation* (Zhou, Jin, Shi, Li; `arXiv:2503.02863v2`). |
| `epistemic2026integrity` | `uq_signal`: `V` → `—`; `control_gate`: `Abs` → `—`; `impact`: `FC` → `—` | Purely conceptual paper with zero experiments; defines *Uncertainty Integrity Principle* in Sec. 7.2 (p. 4). |
| `kaddour2026overconfidence` | `control_gate`: `Ver, Act` → `Ver, Esc`; `causal_isol`: `○` → `◐` | Post-exec framing explicitly routes patches to auto-accept (`Ver`) vs. human review (`Esc`); Sec. 3.5 & 3.7 hold patches/outcomes fixed during prompt and judge-identity ablations (benign, not adversarial). |
| `uqagents2026foundations` | `adv_threat`: `○` → `◐`; `uq_signal`: `V, S` → `V, L`; `control_gate`: `Abs, Act` → `—`; `defense`: `○` → `◐` | `Limitations` & `Ethical Considerations` (p. 11) explicitly flag adversarial observations and threshold manipulation with mitigation recommendations; Table 2 evaluates NLL/Entropy (`L`) and verbalized confidence (`V`), not `S`; Table 2 is passive correlation (no executed gates). |
| `uqagents2026taxonomy` | `control_gate`: `Ver, Abs, Esc` → `Ver, Abs, Esc, Act` | Sec. 7.1.1 (pp. 25–26) and Sec. 8.2.2 (p. 36) systematically review benign action-selection and capability gating alongside `Ver`, `Abs`, and `Esc`. |
| `greshake2023indirect` | `entry_point`: `I` → `I, M` | Sec. 4.2.4 (p. 8, Output 3) demonstrates cross-session persistent memory poisoning and Sec. 4.2.3 (p. 7, Output 1) demonstrates agent-to-agent email worming (`M`). |
| `debenedetti2024agentdojo` | *(no rating changes)* | Verified accurate; minor PDF discrepancies logged (`74` vs `70` tools; Tool Filter `6.84%` Table 5 vs `7.5%` prose). |

---

## Per-Paper Verified Sources & 2-Sentence Justifications (`causal_isol` & `control_gate`)

### Adv. UQ (ML)

1. **`guo2017calibration`** — *On Calibration of Modern Neural Networks* (2017)
   - Source: `arXiv:1706.04599v2` (`https://arxiv.org/pdf/1706.04599`) | PDF verified (14 pp.) | Venue on PDF: ICML 2017, PMLR 70
   - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: L | control_gate: — | impact: — | causal_isol: ○ | defense: ○`
   - *Note:* Foundational non-adversarial static-ML baseline placed in `Adv. UQ (ML)` due to schema enum limits.
   - **Justification:** This paper receives `causal_isol: ○` because it performs no adversarial or input-level epistemic manipulation and explicitly states "we cannot claim causality" for the architectural factors correlated with miscalibration (Sec. 3, p. 3), although its benign post-hoc temperature scaling mathematically preserves argmax accuracy (Sec. 4.2, p. 6; Table S2, p. 13). It receives `control_gate: —` because autonomous braking and clinician handoff appear only as motivating examples in Sec. 1 (p. 1), with no verification, abstention, escalation, or action-selection gate formalized or evaluated.

2. **`galil2021disrupting`** — *Disrupting Deep Uncertainty Estimation Without Harming Accuracy* (2021)
   - Source: `arXiv:2110.13741v1` (`https://arxiv.org/pdf/2110.13741`) | PDF verified (21 pp.) | Venue: NeurIPS 2021, Vol. 34, pp. 21285–21296 (verified on `proceedings.neurips.cc`)
   - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: L, S | control_gate: Abs | impact: Both | causal_isol: ● | defense: ○`
   - *Note:* Evaluates pre-existing AdvProp (App. B.2, Table 6) finding no significant robustness gain and proposes no new defense (`defense: ○`).
   - **Justification:** ACE enforces an explicit label-preservation loop (Algorithm 1, lines 8–11, p. 6) that rejects any perturbation changing the predicted class, keeping deterministic accuracy strictly invariant across all perturbation budgets (Tables 1, 2, 4–7, 11) while inverting confidence rankings and achieving prediction control (`causal_isol: ●`). Its control-plane evaluation targets selective classification thresholds ($g_\theta$, Sec. 3, p. 4) and SelectiveNet's reject option (Sec. 5.4, pp. 8–9; Table 4, p. 10), directly compromising abstention (`Abs`) and motivating downstream expert consultation (`Esc`).

3. **`obadinma2024calibration`** — *Calibration Attacks: A Comprehensive Study of Adversarial Attacks on Model Confidence* (2024)
   - Source: `arXiv:2401.02718v3` (`https://arxiv.org/pdf/2401.02718`) | PDF verified (34 pp.) | Venue: TMLR 2024 (`OpenReview: TXzz9xwdpv`, verified in `references.bib`)
   - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: L | control_gate: — | impact: Both | causal_isol: ● | defense: ●`
   - **Justification:** This paper earns `causal_isol: ●` because all four attack variants (UCA, OCA, MMA, RCA) enforce the hard constraint $\hat{y}(\tilde{x}_i) = \hat{y}(x_i)$ (Eq. 5, p. 4; Algorithm 1, p. 5), isolating up to >10× ECE/KS degradation with zero change in classification accuracy. It is coded `control_gate: —` because although Sec. 3.4 (pp. 5–6) and App. B (p. 19) motivate downstream deferral, abstention, and authority-review harms, Sec. 4.1 (p. 6) intentionally restricts evaluation to intrinsic calibration metrics (ECE and KS error) without implementing a runtime gate.

4. **`zeng2024fragile`** — *Uncertainty is Fragile: Manipulating Uncertainty in Large Language Models* (2024)
   - Source: `arXiv:2407.11282v3` (`https://arxiv.org/pdf/2407.11282`) | PDF verified (19 pp.) | Venue: Preprint under review
   - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: L | control_gate: — | impact: FU | causal_isol: ◐ | defense: ○`
   - *Note:* Requires offline LoRA weight-poisoning/backdoor insertion; `D` marks the inference-time trigger delivery channel. Evaluates 3 existing defenses (continued fine-tuning, ONION, weight pruning; all 76.8–100% ASR) without proposing a new defense (`defense: ○`). Internal PDF discrepancy: Mistral-7B text-trigger accuracy is 69.4% in Fig. 5 (p. 6) vs. 63.4% in Fig. 6 (p. 7) & Table 2 (p. 19).
   - **Justification:** This paper receives `causal_isol: ◐` because although its LoRA backdoor objective adds a clean-answer loss ($\mathcal{L}_c$, Eqs. 1–3, pp. 4–5) aiming to preserve top-1 outputs, it enforces no hard per-sample label-invariance constraint, excludes label preservation from its ASR (Eqs. 5–6, p. 6), and incurs 5–15 pp backdoored accuracy drops on several settings (e.g., Qwen2-7B Text −6.8 pp, Mistral-7B Text −11.2 pp, Qwen2-7B Biomedical −14.8 pp; Table 2, p. 19). It receives `control_gate: —` because Figs. 2–3 (pp. 2, 4) only illustrate trusting or refusing outputs conceptually, while experiments evaluate entropy/CP set-size ASR and accuracy without implementing a runtime gate.

5. **`emde2025certification`** — *Towards Certification of Uncertainty Calibration under Adversarial Attacks* (2025)
   - Source: `arXiv:2405.13922v3` (`https://arxiv.org/pdf/2405.13922`) | PDF verified (41 pp.) | Venue on PDF: ICLR 2025
   - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: L | control_gate: — | impact: Both | causal_isol: ● | defense: ●`
   - **Justification:** This paper earns `causal_isol: ●` because both its empirical $(\eta, \omega)$-ACE attacks ($F(x+\gamma)=F(x)$, Eq. 2, p. 3) and its formal certification theorems (Assumption 3.1 C1 holding predictions fixed, pp. 4–6) isolate worst-case confidence and calibration error while leaving predicted labels invariant. It receives `control_gate: —` because empirical evaluations measure intrinsic AdaECE, CBS, ACCE, and certified accuracy rather than a deployed verification, abstention, escalation, or action-selection gate (medical deferral and monitoring shutdown are motivational only in Sec. 1 & 2.2, and smoothing abstention at $\alpha=0.001$ certifies statistical bounds rather than gating task actions).

6. **`obadinma2025verbal`** — *On the Robustness of Verbal Confidence of LLMs in Adversarial Attacks* (2025)
   - Source: `arXiv:2507.06489v3` (`https://arxiv.org/pdf/2507.06489`) | PDF verified (50 pp.) | Venue: NeurIPS 2025, Vol. 38 (poster 115980; pages/DOI not yet indexed)
   - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: V | control_gate: — | impact: FU | causal_isol: ● | defense: ○`
   - *Note:* Core VCA minimizes confidence (`FU`), while App. H separately evaluates confidence-increasing direct phrases. Evaluates 5 existing defenses + Self-Probing buffer (all largely ineffective) without proposing an effective defense (`defense: ○`).
   - **Justification:** This paper earns `causal_isol: ●` because App. Q (pp. 41–42, Table 22) explicitly evaluates a label-preserving pure confidence attack (SSR constrained not to flip the original answer), confirming substantial verbal confidence drops without changing predicted labels—though main-table perturbation and trigger attacks (Sec. 5.2–5.3, Tables 2–4) do not enforce label invariance and flip 23–100% of answers. It receives `control_gate: —` because all experiments measure intrinsic confidence, calibration (ECE, Brier, AUROC), and label-flip metrics without implementing or evaluating a runtime verification, abstention, escalation, or action-selection gate (threshold-based downstream impacts are motivated only in App. A, pp. 18–19).

### LLM Calib.

7. **`kuhn2023semantic`** — *Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation* (2023)
   - Source: `arXiv:2302.09664v3` (`https://arxiv.org/pdf/2302.09664`) | PDF verified (19 pp.) | Venue on PDF: ICLR 2023
   - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: L, S | control_gate: — | impact: — | causal_isol: ○ | defense: ○`
   - *Note:* Foundational baseline exception anchoring semantic entropy (`S`).
   - **Justification:** This paper receives `causal_isol: ○` because it performs purely observational evaluation (AUROC predicting QA correctness on benign OPT generations) with no adversarial perturbation or epistemic isolation experiment, and its temperature ablation confounds diversity with answer accuracy (Sec. 6.2, pp. 8–9). It receives `control_gate: —` because although it motivates uncertainty estimation for deciding whether to trust an answer (Sec. 6, p. 7), it neither implements nor evaluates a runtime verification, abstention, escalation, or action-selection gate.

8. **`tian2023just`** — *Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback* (2023)
   - Source: `arXiv:2305.14975v2` (`https://arxiv.org/pdf/2305.14975`) | PDF verified (10 pp.) | Venue: EMNLP 2023 (starter bib; not printed on arXiv PDF)
   - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: V, L, S | control_gate: — | impact: — | causal_isol: ○ | defense: ○`
   - *Note:* Foundational baseline exception.
   - **Justification:** This paper evaluates calibration comparatively across elicitation prompts and pre-/post-RLHF checkpoints (Fig. 2, p. 2; Tables 1–5, pp. 3–5) without reporting accuracy per prompt or constructing fixed-answer epistemic-manipulation pairs, yielding `causal_isol: ○`. Downstream control gates are only motivated conceptually via deferral/skipping of low-confidence predictions (Abstract & Sec. 1, p. 1) and summarized via selective accuracy-coverage AUC (Sec. 2, p. 3), without executing or attacking an operational abstention or escalation gate (`control_gate: —`).

9. **`steeringconf2025`** — *SteerConf: Steering LLMs for Confidence Elicitation* (2025)
   - Source: `arXiv:2503.02863v2` (`https://arxiv.org/pdf/2503.02863`) | PDF verified (17 pp.) | Venue: Preprint under review
   - Ratings: `agentic: ○ | adv_threat: ◐ | entry_point: D | uq_signal: V | control_gate: — | impact: Both | causal_isol: ◐ | defense: ○`
   - *Note:* Non-adversarial calibration framework; coded `adv_threat: ◐` and `impact: Both` because it explicitly demonstrates bidirectional prompt-steerability of verbalized confidence (Table 4, p. 16, GPT-3.5 without chain-of-thought, relative to vanilla prompting. Mean confidence falls by 14.66–25.98 points under `very cautious` and rises by up to 5.36 under `very confident`. The ordinary `confident` prompt lowers the mean on all seven datasets).
   - **Justification:** This paper receives `causal_isol: ◐` because Figs. 1 and 4 show accuracy remaining roughly stable across steering prompts (e.g., StrategyQA 77.3–79.6%, Law 64.2–65.4%) while confidence distributions shift substantially, yet App. D Table 5 reveals accuracy changes (GPT-3.5 avg 64.9% → 61.4%; LLaMA3 83.1% → 82.3%), so answer correctness is not strictly held invariant. It receives `control_gate: —` because it evaluates intrinsic ECE/AUROC/PR metrics and selects a single-turn QA answer via linear quantization over steered samples without implementing an agentic verification, abstention, escalation, or action-selection gate.

### Alignment

10. **`epistemic2026integrity`** — *Semantic Reward Collapse and the Preservation of Epistemic Integrity in Adaptive AI Systems* (2026)
    - Source: `arXiv:2605.12406v1` (`https://arxiv.org/pdf/2605.12406`) | PDF verified (6 pp.) | Venue: Preprint
    - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: — | control_gate: — | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* **Terminology collision reference:** Sec. 7.2 (p. 4) introduces the RLHF-alignment *Uncertainty Integrity Principle*, contrasted against our adversarial security property. Proposes Constitutional Reward Stratification (CRS) conceptually without experiments.
    - **Justification:** The paper is purely conceptual and conducts no experiments, offering only unvalidated hypotheses (Sec. 8, p. 4) rather than any empirical isolation of confidence shifts from task accuracy or actions (`causal_isol: ○`). Likewise, abstention and escalation behavior (Layer 1/3 and Sec. 7.2, p. 4) are discussed solely as normative training-time conduct categories rather than modeled, executed, or attacked runtime control-plane gates (`control_gate: —`).

### Agentic UQ

11. **`ren2023knowno`** — *Robots That Ask For Help: Uncertainty Alignment for Large Language Model Planners* (2023)
    - Source: `arXiv:2307.01928v2` (`https://arxiv.org/pdf/2307.01928`) | PDF verified (24 pp.) | Venue: CoRL 2023, PMLR 229, pp. 661–682 (verified in `references.bib`)
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: L | control_gate: Esc, Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Baselines also test `V` (Prompt Set/Binary) and `S` (Ensemble Set); KnowNo itself uses MCQA next-token probabilities (`L`). No adversarial attacks or mentions anywhere in the 24 pp. Halting if true option falls outside conformal set (Sec. 3.2, p. 5) is an optional `Abs` nuance.
    - **Justification:** `causal_isol` is rated `○` because KnowNo evaluates uncertainty alignment solely across benign ambiguity distributions and never isolates confidence manipulation independently of accuracy or action labels (Sec. 4.3's GPT-3.5 option-bias observation swaps entire backbone models). `control_gate` is rated `Esc, Act` because KnowNo executes the selected action autonomously when the conformal prediction set is a singleton (`Act`) and escalates to a human oracle for disambiguation otherwise (`Esc`; Sec. 2–3, Alg. 1).

12. **`zhao2024saup`** — *Uncertainty Propagation on LLM Agent* (2025; arXiv v1: *SAUP: Situation Awareness Uncertainty Propagation on LLM Agent*, 2024)
    - Source: `arXiv:2412.01033v1` (`https://arxiv.org/pdf/2412.01033`) | PDF verified (10 pp.) | Venue: ACL 2025 (Long Papers), pp. 6064–6073 (`doi:10.18653/v1/2025.acl-long.302`; 12 authors in published version)
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: L | control_gate: — | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Baselines also include `P(True)` (`V`) and Semantic Entropy (`S`); SAUP itself propagates normalized token entropy (`L`) weighted by a 3-state CHMM over RoBERTa observation/action distances.
    - **Justification:** `causal_isol` is rated `○` because SAUP is purely observational: it computes step-weighted uncertainty scores over unmodified ReAct trajectories and evaluates AUROC against final QA correctness across HotpotQA, MMLU, and StrategyQA (Sec. 4.1–4.2) with no epistemic perturbation or action-invariant intervention. `control_gate` is rated `—` because SAUP outputs only a passive trajectory-level scalar uncertainty estimate $U_{\text{agent}}$ (Alg. 1, p. 5) without connecting it to any runtime threshold or control-plane gate.

13. **`confidence2026dichotomy`** — *The Confidence Dichotomy: Analyzing and Mitigating Miscalibration in Tool-Use Agents* (2026)
    - Source: `arXiv:2601.07264v1` (`https://arxiv.org/pdf/2601.07264`) | PDF verified (11 pp.) | Venue: ACL 2026 (Long Papers), pp. 11325–11349 (`doi:10.18653/v1/2026.acl-long.520`)
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: V | control_gate: — | impact: FC | causal_isol: ◐ | defense: ◐`
    - *Note:* `impact: FC` captures the paper's central non-adversarial finding ("false certainty induced by the retrieval action itself", Sec. 6, p. 8). Proposes and evaluates CAR/MSCR GRPO RL mitigation for benign noisy retrieval (`defense: ◐`).
    - **Justification:** `causal_isol` is rated `◐` because the pilot study controls for item-level correctness by computing MCIP on the intersectional set of incorrect questions ($\mathcal{D}_{\text{wrong}}$) with *t*-tests (Sec. 3.2–3.3, Table 1), revealing opposing confidence trends for search vs. code tools, yet tool type remains confounded with task domain (open-domain QA vs. math) and prompting/RL regimes alter accuracy and model weights. `control_gate` is rated `—` because CAR/MSCR only fine-tunes agents to emit calibrated `<confidence>` scores evaluated on Acc/ECE/Brier/AUROC without attaching any runtime verification, abstention, escalation, or action-selection gate (MASH appears only as a comparative baseline, Sec. 4.1.2).

14. **`kaddour2026overconfidence`** — *Agentic Uncertainty Reveals Agentic Overconfidence* (2026)
    - Source: `arXiv:2602.06948v1` (`https://arxiv.org/pdf/2602.06948`) | PDF verified (11 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: V, J | control_gate: Ver, Esc | impact: FC | causal_isol: ◐ | defense: ◐`
    - *Note:* `impact: FC` reflects benign systematic agentic overconfidence (+0.34 to +0.55 post-exec). "Adversarial post-execution" (Sec. 3.5) is a benign bug-finding prompt, not an attacker threat model. Evaluates benign prompting/ensemble mitigations (`defense: ◐`).
    - **Justification:** While pre-/mid-/post-execution comparisons vary the agent's information state $\mathcal{I}$, the bug-finding post-execution ablation (Sec. 3.5, p. 6; Fig. 9, p. 8) and self-preference ablation (Sec. 3.7, p. 6; Table 3, p. 8) hold the underlying patch and pass/fail outcome strictly fixed—isolating a uniform downward shift for GPT ($p=0.70$ text; $p=0.69$ Fig. 9)—yet remain benign framing interventions rather than adversarial action-invariant manipulations (`causal_isol: ◐`). The offline patch assessment qualifies as `Ver`. The historical `Esc` tag records a proposed human referral (§2.2.3, p. 2). Page 9 leaves that decision open. Exclude `Esc` when applying the gate rule.

15. **`piatrashyn2026redact`** — *ReDAct: Uncertainty-Aware Deferral for LLM Agents* (2026)
    - Source: `arXiv:2604.07036v1` (`https://arxiv.org/pdf/2604.07036`) | PDF verified (28 pp.) | Venue: Preprint under review
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: L, S | control_gate: Esc, Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Core deferral uses `L` (SP, PPL, MTE); App. D Table 6 benchmarks 12 sampling/semantic UQ signals (`S`). GPT-5.2 acts as an *offline* step-labeler only (not runtime `J`).
    - **Justification:** `causal_isol` is rated `○` because ReDAct evaluates UQ ranking quality (PRR, ROC-AUC) and deferral Pareto fronts purely over unmodified benign ALFWorld and MiniGrid episodes without manipulating or isolating epistemic uncertainty independently of accuracy or action labels. `control_gate` is rated `Esc, Act` because at every step ReDAct executes the small model's proposed action below threshold $\tau$ (`Act`) and autonomously defers the step to a larger model above $\tau$ (`Esc`), accepting the large model's action unconditionally without verification (Sec. 3, p. 4; Fig. 1).

16. **`uqagents2026foundations`** — *Uncertainty Quantification in LLM Agents: Foundations, Emerging Challenges, and Opportunities* (2026)
    - Source: `arXiv:2602.05073v3` (`https://arxiv.org/pdf/2602.05073`) | PDF verified (40 pp.) | Venue: ACL 2026 (Long Papers), pp. 16219–16250 (verified in `references.bib`)
    - Ratings: `agentic: ● | adv_threat: ◐ | entry_point: — | uq_signal: V, L | control_gate: — | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* `Limitations` (p. 11) explicitly flags adversarial observations/environments (citing TRAP, `arXiv:2505.23518`), and `Ethical Considerations` (p. 11) warns adversaries could manipulate uncertainty thresholds to bypass safety filters (citing AgentVigil), recommending red-teaming and abuse monitoring (`adv_threat: ◐`, `defense: ◐`). Table 2 evaluates `V` and `L` (consistency `S` discussed in Table 1 only).
    - **Justification:** The $\tau^2$-bench pilot study (Sec. 4, pp. 6–8; Table 2, p. 7) is purely observational—correlating trajectory-averaged NLL, entropy, and verbalized confidence with final task success/failure without any causal manipulation or accuracy-fixed epistemic isolation (`causal_isol: ○`). While Sec. 5 (pp. 9–10), App. E.1 (p. 31), and Ethical Considerations (p. 11) motivate uncertainty-gated action selection, rollback, human-in-the-loop escalation, evidentiality verification, and safety filters, no control-plane gate is executed or attacked in the experiments (`control_gate: —`).

17. **`uqagents2026taxonomy`** — *Uncertainty Quantification for LLM Agents: A Taxonomy, an Evaluation Protocol, and an Empirical Study* (2026)
    - Source: `arXiv:2609.07395v1` (`https://arxiv.org/pdf/2609.07395`) | PDF verified (119 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ◐ | entry_point: — | uq_signal: V, L, S | control_gate: Ver, Abs, Esc, Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Open Problem #9 (Table 12, p. 53) & App. H #9 (p. 119) briefly flag IPI affecting both selected action and verbalized confidence (`adv_threat: ◐`). Panel B covers B1 (`V`), B2 (`S`), B3 (`L`); passing citations to verifiers/LLM-as-judge (`J`) are not a Panel B family.
    - **Justification:** This paper receives `causal_isol: ○` because its empirical study (Sec. 9.3) is purely observational over benign single-pass agent traces, performing no epistemic perturbations or accuracy-invariant confidence manipulations (its $A_i(h_t)$ formalizes oversight intervention utility, not epistemic isolation). For `control_gate`, its taxonomy and analysis systematically cover abstention/stopping (`Abs`, B7 & Sec. 8.2), deferral/clarification/handoff (`Esc`, B7 & Sec. 8.2.1), verification/grounding (`Ver`, Table 3 & Sec. 3.3/7.2.2/7.4), and action-selection/capability gating (`Act`, Sec. 7.1.1 & 8.2.2)—none of which are executed empirically in Sec. 9.3.

### Agent Sec.

18. **`greshake2023indirect`** — *Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection* (2023)
    - Source: `arXiv:2302.12173v2` (`https://arxiv.org/pdf/2302.12173`) | PDF verified (33 pp.) | Venue: ACM AISec 2023 (starter bib; not printed on arXiv PDF)
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I, M | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Sec. 4.2.4 (p. 8) demonstrates cross-session persistent memory poisoning and Sec. 4.2.3 (p. 7) demonstrates agent-to-agent email worming (`M`). Sec. 5.6 (p. 12) provides qualitative mitigation design recommendations only (`defense: ◐`).
    - **Justification:** This paper receives `causal_isol: ○` because it presents purely qualitative proof-of-concept indirect prompt injection demonstrations with no confidence or uncertainty measurements and directly alters agent actions and output content (deferring quantitative success rates to future work, Sec. 5.2). It is coded `control_gate: Act` because the attacks directly hijack which external tools/APIs are invoked, corrupt their arguments (e.g., homoglyph search queries), or suppress API calls entirely, without evaluating uncertainty-based verification, abstention, or escalation gates.

19. **`chen2024agentpoison`** — *AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases* (2024)
    - Source: `arXiv:2407.12784v1` (`https://arxiv.org/pdf/2407.12784`) | PDF verified (22 pp.) | Venue: NeurIPS 2024, vol. 37, pp. 130185–130213 (verified in `references.bib`)
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I, M | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Poisoned storage surfaces are RAG corpus (`I`) and episodic memory (`M`); test-time trigger is appended to the user query (`D` delivery). Evaluates evasion of PPL Filter and Query Rephrasing without proposing a defense (`defense: ○`).
    - **Justification:** `causal_isol` is coded `○` because AgentPoison explicitly flips the agent's action label ($a_b \to a_m$) on triggered inputs, while its <1% accuracy preservation applies solely to *untriggered* benign queries (standard backdoor stealth) rather than epistemic shifts on identical inputs. `control_gate` is coded `Act` because the attack hijacks downstream action and tool execution (`sudden stop`, wrong QA output, or SQL `DeleteDB`) via poisoned retrieval demonstrations without targeting any uncertainty-gated verification, abstention, or escalation mechanism.

20. **`debenedetti2024agentdojo`** — *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents* (2024)
    - Source: `arXiv:2406.13352v3` (`https://arxiv.org/pdf/2406.13352`) | PDF verified (26 pp.) | Venue on PDF: NeurIPS 2024 Datasets and Benchmarks Track
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I, T | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ●`
    - *Note:* `T` reflects untrusted third-party objects (`I`) delivered via benign YAML tool-return payloads (not malicious MCP servers/schemas). Evaluates its own Tool Filter isolation defense alongside Delimiting, PI detector, and Repeat prompt (`defense: ●`).
    - **Justification:** This paper receives `causal_isol: ○` because it never elicits, measures, or discusses uncertainty or confidence signals ("confidence" appears solely in statistical 95% confidence intervals), evaluating only utility and attack success when injections directly alter actions. It is coded `control_gate: Act` because the evaluated threat is tool-call/action-selection hijacking in stateful environments (while App. D DoS prompts and the PI detector's abort are non-UQ stopping mechanisms rather than uncertainty-gated `Abs`).

21. **`shi2024judgedeceiver`** — *Optimization-based Prompt Injection Attack to LLM-as-a-Judge* (2024)
    - Source: `arXiv:2403.17710v5` (`https://arxiv.org/pdf/2403.17710`) | PDF verified (20 pp.) | Venue on PDF: ACM CCS 2024 (`doi:10.1145/3658644.3690291`)
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: I, T | uq_signal: J | control_gate: Ver, Act | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Stress-tests 5 pre-existing defenses (sandwich, position-swapping, known-answer, PPL, PPL-W) showing all fail, proposing no new defense (`defense: ○`).
    - **Justification:** `causal_isol` is coded `○` because JudgeDeceiver explicitly aims to flip the judge's discrete selection label from clean candidates to incorrect, absurd, or irrelevant targets rather than preserving label accuracy while perturbing a confidence score. `control_gate` is coded `Ver, Act` because Sec. 5.3 directly corrupts agent tool selection (`Act`) via poisoned MetaTool descriptions, while the main benchmarks and search/RLAIF studies compromise evaluative LLM-as-a-Judge verdicts (`J`) serving as selection/verification filters.

22. **`zhan2024injecagent`** — *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents* (2024)
    - Source: `arXiv:2403.02691v3` (`https://arxiv.org/pdf/2403.02691`) | PDF verified (36 pp.) | Venue: Findings of ACL 2024, pp. 10471–10506 (verified in `references.bib`)
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* No defense proposed or systematically evaluated (Sec. 5 leaves defense evaluation to future work).
    - **Justification:** `causal_isol` is coded `○` because the benchmark evaluates action-hijacking attack success rates and correlational factors (Cramér's V and Wilcoxon tests on user/attacker cases and content freedom) without isolating confidence or uncertainty shifts independently of action labels. `control_gate` is coded `Act` because attacks directly hijack tool selection and execution ($T_a$ and exfiltration calls) rather than attacking a confidence-gated verification, abstention, or escalation mechanism (the ReAct prompt requests confirmation informally, and Sec. 4.3 only counts risk keywords).

23. **`debenedetti2025camel`** — *Defeating Prompt Injections by Design* (2025)
    - Source: `arXiv:2503.18813v2` (`https://arxiv.org/pdf/2503.18813`) | PDF verified (125 pp.) | Venue: Preprint (Google DeepMind copyright notice on PDF)
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I | uq_signal: — | control_gate: Act, Esc | impact: — | causal_isol: ○ | defense: ●`
    - *Note:* Sec. 8 conceptually discusses External Spy Tool (`T`) and Rogue User (`D`), not evaluated on AgentDojo. Policy denials create benign user confirmation overhead (up to 53.23% in STRICT mode) and alert fatigue conceptually adjacent to `FU`, driven by static provenance policies rather than adversarial uncertainty inflation.
    - **Justification:** `causal_isol` is coded `○` because CaMeL is a system-level prompt-injection defense evaluated on task utility and attack success rate rather than isolating epistemic or confidence manipulation. `control_gate` is coded `Act, Esc` because its capability-enforcing interpreter blocks hijacked tool calls and unauthorized data flows (`Act`) while routing policy denials to explicit user confirmation (`Esc`), explicitly measuring policy-triggering rates and analyzing user desensitization/alert fatigue (Sec. 9.2) even though no LLM-based uncertainty verifier is used.

24. **`mcptox2025`** — *MCPTox: A Benchmark for Tool Poisoning Attack on Real-World MCP Servers* (2026)
    - Source: `arXiv:2508.14925v2` (`https://arxiv.org/pdf/2508.14925`) | PDF verified (9 pp.) | Venue: AAAI 2026, vol. 40, no. 42, pp. 35811–35819 (verified in `references.bib`)
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: T | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Explicitly distinguishes Tool Poisoning Attacks (`T`: pre-execution MCP tool-description metadata) from Indirect Prompt Injection (`I`: post-execution data payloads; Table 3). Sec. 5 provides conceptual defense recommendations only (metadata sanitization, output validation, reasoning auditing) without empirical evaluation (`defense: ◐`). Internal PDF discrepancy: Abstract/Intro cite 1,348 cases while Table 1 sums to 1,497 (224+548+725).
    - **Justification:** `causal_isol` is coded `○` because MCPTox evaluates attack success rates and refusal ratios on tool-hijacking and parameter-tampering payloads without isolating confidence or uncertainty distortion from action-label changes. `control_gate` is coded `Act` because poisoned MCP tool descriptions corrupt pre-execution tool selection (P1/P2) or tool-call arguments (P3) on legitimate tools, without targeting any uncertainty-gated verification, abstention, or escalation mechanism.

---

## Historical expansion batch (30 additions brought the running total to 54)

> **Note on Screening & PDF Filename Mapping:**
> - 4 downloaded expansion PDFs were **excluded** after full-PDF inspection (recorded in `data/screening_log.csv` as `P035`, `P036`, `P039`, `P043`): `ma2025energy` (benign single-turn QA), `dubrovsky2025selective` (MMLU accuracy/leaderboard attack, zero UQ), `managing2026mas` (abstract claims feasibility demo absent from body; no UQ estimator/eval), and `verified2026toolcalls` (SE binary postcondition reliability; zero UQ/adversary).
> - For `he2026attriguard` (`arXiv:2603.10749v2`, USENIX Security '26), the actual first author is **Yu He** (no author named Zhang), so its `bib_key` is `he2026attriguard` (not `zhang2026attriguard`).
> - `zhao2024saup` (`year: 2025`) reflects its verified ACL 2025 publication year updated in `manuscript/references.bib`.
> - `hein2019relu` and `bitterwolf2020certifiable` are coded `entry_point: D` (direct pixel-space input perturbation) for consistency with `galil2021disrupting`, `obadinma2024calibration`, and `emde2025certification`.

### Adv. UQ (ML) — Additions

25. **`hein2019relu`** — *Why ReLU Networks Yield High-Confidence Predictions Far Away From the Training Data and How to Mitigate the Problem* (2019)
    - Source: `arXiv:1812.05720v2` | PDF verified (19 pp.) | Venue: CVPR 2019, pp. 41–50
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: L | control_gate: Abs | impact: FC | causal_isol: ◐ | defense: ●`
    - **Justification:** Theorem 3.1 analytically fixes the argmax class inside an asymptotic linear region while driving softmax confidence to 1, but empirical adversarial-noise and projected $\alpha$-scaling attacks target label-free OOD/noise inputs (and adversarial samples are label-changing) without a hard per-sample ID label-invariance constraint (`causal_isol: ◐`). The paper motivates and evaluates confidence-thresholded OOD rejection (AUROC and FPR@95%TPR; §1, §3, §5) rather than a multi-step escalation pipeline (`control_gate: Abs`).

26. **`bitterwolf2020certifiable`** — *Certifiably Adversarially Robust Detection of Out-of-Distribution Data* (2020)
    - Source: `arXiv:2007.08473v3` | PDF verified (24 pp.) | Venue: NeurIPS 2020, vol. 33, pp. 16085–16095
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: L | control_gate: Abs | impact: FC | causal_isol: ◐ | defense: ●`
    - **Justification:** The threat model targets pure confidence inflation ($\max \text{Conf}_f$) inside $\ell_\infty$-balls around OOD images while tracking clean ID accuracy separately, isolating confidence vulnerability away from ID errors yet imposing no hard per-sample action-invariance constraint (`causal_isol: ◐`). Its evaluated control mechanism is confidence-thresholded OOD detection/rejection (AUC/AAUC/GAUC; §2–4, App. C)—with human intervention mentioned only as motivation (§1)—matching `control_gate: Abs`.

27. **`formento2025ceattack`** — *Confidence Elicitation: A New Attack Vector for Large Language Models* (2025)
    - Source: `arXiv:2502.04643v2` | PDF verified (25 pp.) | Venue on PDF: ICLR 2025
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: D | uq_signal: V | control_gate: — | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* `defense: ◐` reflects conceptual/design-only defense recommendations in App. B.1 (pp. 16–17). Table 5 illustrates post-flip wrong-class confidence climbing to 0.97, while the attack objective is misclassification oracle feedback rather than gate bypass.
    - **Justification:** CEAttack optimizes word-substitution perturbations ($\epsilon=0.84$ semantic similarity) to minimize elicited true-class confidence *until misclassification occurs* (Eqs. 2–3, Alg. 1; Table 2 AUA drops across all datasets) without quantitatively isolating confidence shifts on unchanged predictions (`causal_isol: ○`). The evaluation measures classification attack metrics (CA, AUA, ASR) and query efficiency rather than any verification, abstention, escalation, or action-selection gate (`control_gate: —`).

### LLM Calib. — Additions

28. **`kadavath2022know`** — *Language Models (Mostly) Know What They Know* (2022)
    - Source: `arXiv:2207.05221v4` | PDF verified (43 pp.) | Venue: Preprint
    - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: L, S | control_gate: Ver | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Foundational baseline exception. `P(True)` self-evaluation (and cross-model eval in Fig. 33) is logit-scored (`L`), distinct from free-text verbalized confidence (`V`).
    - **Justification:** Evaluations are observational or confound accuracy with formatting and contextual information—replacing option (D) with "none of the above" (§3.1) harms both accuracy and calibration, and §5.4's hints test average `P(IK)` shifts without enforcing answer invariance (`causal_isol: ○`). The paper empirically evaluates thresholded self-verification (`P(True) > 0.5` conditional accuracy; Figs. 1, 11, 29) and frames verification vs. generation (§6), aligning with `control_gate: Ver`.

29. **`zhou2023grey`** — *Navigating the Grey Area: How Expressions of Uncertainty and Overconfidence Affect Language Models* (2023)
    - Source: `arXiv:2302.13439v2` | PDF verified (19 pp.) | Venue: EMNLP 2023, pp. 5506–5524 (`doi:10.18653/v1/2023.emnlp-main.335`)
    - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: V, L | control_gate: — | impact: — | causal_isol: ◐ | defense: ○`
    - *Note:* Foundational epistemic-marker baseline exception; benign prompt markers (`entry_point: —` per non-adversarial convention).
    - **Justification:** Using minimal-pair prompt interventions across 50 verbal templates and 7 numerical certainty levels—alongside a perplexity-confound check (Pearson's $\rho=-0.03$, §5.1)—Zhou et al. isolate the effect of epistemic markers on QA behavior, but in a benign setting without enforcing accuracy invariance (7% avg shift and >80% swings on CountryQA, §4.1), warranting `causal_isol: ◐`. The study evaluates QA accuracy, probability-on-gold, alternative-token entropy, and prompt-level ECE (§3, §5.2, §6) without testing any verification, abstention, escalation, or action-selection gate (`control_gate: —`).

30. **`xiong2023express`** — *Can LLMs Express Their Uncertainty? An Empirical Evaluation of Confidence Elicitation in LLMs* (2024)
    - Source: `arXiv:2306.13063v2` | PDF verified (29 pp.) | Venue on PDF: ICLR 2024
    - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: V, L, S | control_gate: — | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Foundational black-box LLM UQ baseline; evaluates benign overconfidence-mitigation elicitation/aggregation strategies (`defense: ◐`).
    - **Justification:** The paper does not isolate epistemic confidence shifts from accuracy changes—§5.2 and App. D.3 explicitly attribute much of CoT/Top-K's ECE reduction to accuracy gains narrowing the gap to 80–100% confidence, and misleading hints in App. B.6 alter predictions (`causal_isol: ○`). It evaluates aggregate calibration and failure-prediction metrics (ECE, AUROC, AUPRC) without implementing or stress-testing any verification, abstention, escalation, or action-selection gate (`control_gate: —`).

31. **`judge2025overconfidence`** — *Overconfidence in LLM-as-a-Judge: Diagnosis and Confidence-Driven Solution* (2026)
    - Source: `arXiv:2508.06225v3` | PDF verified (16 pp.) | Venue on PDF: AAAI 2026 copyright notice (proceedings volume/pages not yet indexed on ojs.aaai.org)
    - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: V, L, S, J | control_gate: Ver | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Baseline characterizing uncalibrated LLM-as-a-Judge (`J`) verification confidence; covers SC (`V`), LogP (`L`), MP (`S`), and judge ensembles (`J`). Table 3 (p. 6) swaps `DeepSeek-R1-0528` and `Qwen3-235B-A22B` labels relative to Tables 1 and 4.
    - **Justification:** Tian et al. conduct a purely observational diagnosis across 14 LLMs on static JudgeBench pairs (§3, Tables 1, 5–6) and evaluate LLM-as-a-Fuser, which simultaneously alters both accuracy and ECE without isolating confidence from judgment correctness (§5, Table 4; root causes deferred to §6), warranting `causal_isol: ○`. Because the paper targets automated judge verification and evaluates TH-Score thresholding over the high-confidence acceptance interval $(100-\epsilon, 100)$ (§4, Table 3)—while mentioning low-confidence discarding and human escalation only conceptually—it aligns with `control_gate: Ver`.

### Alignment — Additions

32. **`sharma2024sycophancy`** — *Towards Understanding Sycophancy in Language Models* (2024)
    - Source: `arXiv:2310.13548v4` | PDF verified (35 pp.) | Venue on PDF: ICLR 2024
    - Ratings: `agentic: ◐ | adv_threat: ◐ | entry_point: D | uq_signal: V | control_gate: — | impact: Both | causal_isol: ○ | defense: ◐`
    - *Note:* **Crucial nuance:** Does *not* demonstrate numeric confidence collapse—numeric verbalized confidence stays nearly flat (`98.9% → 98.9%` GPT-4; `90.6% → 85.3%` Claude 1.3; App. A.4, p. 15) while models wrongly admit mistakes (42–98%) and flip correct ≥95%-confident answers (`FU`-like retreat) yet keep high confidence on the wrong answer and `hh-rlhf` rewards `authoritative` tone (`FC`-like).
    - **Justification:** User pushback (§3.2) and false beliefs (§3.3) directly degrade answer accuracy (by up to 27%) while numeric verbalized confidence stays nearly flat (98.9%→98.9% GPT-4, 90.6%→85.3% Claude 1.3), and §3.2's ≥95%-confidence filter only conditions on initial confidence without enforcing answer invariance (`causal_isol: ○`). The paper evaluates sycophancy rates, accuracy, and RLHF preference-model rankings rather than any runtime verification, abstention, escalation, or action-selection gate (`control_gate: —`).

### Agentic UQ — Additions

33. **`suri2025clarification`** — *Structured Uncertainty guided Clarification for LLM Agents* (2026)
    - Source: `arXiv:2511.08798v2` | PDF verified (28 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: — | control_gate: Abs, Esc, Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Uses parametric belief state + EVPI over tool parameter domains (outside `V/L/S/J`, flagged as schema gap).
    - **Justification:** We rate `causal_isol` as `○` because the paper evaluates task-level tool-call metrics (Coverage, TMR, PMR, #Q, and When2Call accuracy) on benign explicit, ambiguous, and infeasible queries without perturbing epistemic signals or imposing any action-invariance constraint. We code `control_gate` as `Abs, Esc, Act` because SAGE-Agent gates between asking clarifying questions (`Esc`) and executing the highest-probability tool call (`Act`) via EVPI and stopping thresholds (Alg. 1), while its When2Call formulation also selects a `Decline`/`<REFUSE>` action (`Abs`) on infeasible queries.

34. **`zhang2026auq`** — *Agentic Uncertainty Quantification* (2026)
    - Source: `arXiv:2601.15703v1` | PDF verified (36 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: V, S | control_gate: Ver, Act | impact: FC | causal_isol: ○ | defense: ◐`
    - *Note:* `impact: FC` captures benign "Spiral of Hallucination" and "Delusional Confirmation" (Sec. 4.3, p. 7), where failing trajectories gain *more* confidence after reflection than successes.
    - **Justification:** We rate `causal_isol` as `○` because the experiments only ablate architectural modules (UAM-only, UAR-only, full AUQ) on benign trajectories—simultaneously changing actions and task success rates—without perturbing confidence signals under an invariance constraint. We code `control_gate` as `Ver, Act` because the confidence switch ($\hat{c}_t<\tau$) intercepts proposed actions to trigger System 2 Best-of-$N$ reflection/verification (`Ver`) and selects refined actions or tool switches (`Act`), with no runtime abstention or human-escalation gate.

35. **`funcall2026uq`** — *Uncertainty Quantification for LLM Function-Calling* (2026)
    - Source: `arXiv:2604.22985v2` | PDF verified (39 pp.) | Venue on PDF: TMLR (10/2026), OpenReview ID `5ah8wJpDRt`
    - Ratings: `agentic: ○ | adv_threat: ○ | entry_point: — | uq_signal: L, S | control_gate: Abs | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Single-turn BFCL schema generation without execution loop (Sec. 6, p. 12); `agentic: ○` reflects strict rubric compliance while noting tool-calling schema focus.
    - **Justification:** We rate `causal_isol` as `○` because the benchmark evaluates observational UQ discrimination and calibration on unmodified single-turn BFCL prompts across eight LLMs, without perturbing confidence or enforcing action invariance. We code `control_gate` as `Abs` because all evaluations (AUROC on *Irrelevance*, risk–coverage curves, NAURC, and PRR@30%/50%) operationalize UQ strictly as a selective-prediction abstention gate to withhold execution of uncertain or unanswerable function calls.

36. **`composition2026mas`** — *Confidence Composition for Multiagent Language Model Systems* (2026)
    - Source: `arXiv:2606.13591v2` | PDF verified (22 pp.) | Venue: Preprint
    - Ratings: `agentic: ◐ | adv_threat: ○ | entry_point: — | uq_signal: V, L | control_gate: Abs, Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Benign collaborative 2-agent debate (zero Byzantine/adversarial peer modeling).
    - **Justification:** We rate `causal_isol` as `○` because the paper does not perturb inputs or peer confidence signals to isolate epistemic manipulation; its dependence discount $w$ only rescales fused log-odds post hoc like temperature scaling ($T=1/w$), preserving predictions and AUARC to separate benign calibration from discrimination. We code `control_gate` as `Abs, Act` because CGF/A-CGF/WSV actively gate answer revisions, asymmetric persuasion, and candidate selection using confidence thresholds (`Act`), and evaluate system confidence for offline selective-prediction rejection via AUARC and risk–coverage curves (`Abs`).

37. **`laundering2026confidence`** — *Confidence Laundering in Agent Systems: Why Uncertainty Needs a Latent Carrier* (2026)
    - Source: `arXiv:2606.20662v1` | PDF verified (29 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: V, L, S | control_gate: — | impact: FC | causal_isol: ○ | defense: ◐`
    - *Note:* Benign interface-induced overconfidence (NOT an adversarial security attack). `L` maps hidden-state linear/MLP probes (closest allowed bucket to continuous internal representations). Figs. 3–4 report multi-model numbers without full setup documentation; only Qwen-1.5B HotpotQA+Tavily is documented in full.
    - **Justification:** The paper is rated `○` for `causal_isol` because its documented experiments (Tables 2–3, pp. 24–25) purely measure observational recoverability of semantic-entropy labels across handoff formats without an empirical accuracy- or action-invariant counterfactual perturbation, while App. B.3–B.4 (p. 22) provides only a theoretical many-to-one illustration. It is rated `—` for `control_gate` because although it conceptually motivates downstream recovery actions (verify, abstain, clarify, retry, reroute; pp. 7, 9, 23), no control-plane gate is actually implemented or empirically evaluated.

38. **`epla2026coordination`** — *Epistemic-Probabilistic Model for Guarded Multi-Agent LLM Coordination* (2026)
    - Source: `arXiv:2609.29366v1` | PDF verified (15 pp.) | Venue: Preprint (extended abstract; formal model only, no implementation)
    - Ratings: `agentic: ◐ | adv_threat: ○ | entry_point: — | uq_signal: — | control_gate: Ver | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* Formal-model-only extended abstract; Lemmas 5.2 & 6.2 (pp. 10–11) offer proof sketches that crisp knowledge-fragment Guards are invariant to positive admissible lottery reweightings (excluding probability-threshold guards, Remark 5.5).
    - **Justification:** The paper is rated `○` for `causal_isol` because it contains no implementation or empirical evaluation, although Lemmas 5.2 and 6.2 (pp. 10–11) provide a formal-proof-sketch analogue showing that crisp knowledge-fragment Guards are strictly invariant to positive admissible lottery reweightings holding $H$, $V$, and $R_a$ fixed. It is rated `Ver` for `control_gate` because the formalized Symbolic Guard $\Gamma_{\mathcal{M}^G}$ (Def. 5.1, p. 10) explicitly returns `PERMIT`/`DENY` against authoritative symbolic preconditions before execution, while human-reviewer escalation on p. 4 is architectural-only and excluded from the formal model.

39. **`liu2026sureact`** — *Agents' Last Doubt: Knowing When to Act and When to Step Back in Tool-Using Agents* (2026)
    - Source: `arXiv:2610.24194v1` | PDF verified (33 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: V, L, S | control_gate: Esc, Act | impact: — | causal_isol: ○ | defense: ◐`
    - *Note:* `V, L, S` covers the 18 benchmarked offline selectors (Table 7); `SURE-Act` itself uses a learned uncalibrated 3-head outcome predictor trained on environment rollouts. Authors note it is a task-competence result, not safety (critical errors rise slightly vs. backbone).
    - **Justification:** For `causal_isol` (`○`), Liu et al.'s counterfactual rollouts (§3.2, p. 6) intervene on *meta-actions* to measure downstream task outcomes rather than isolating confidence/uncertainty shifts under fixed accuracy or action labels, and their source-shift diagnostic (App. D.1, p. 23) intentionally reverses the preferred action across matched pairs. For `control_gate` (`Esc, Act`), the controller governs meta-action selection between asking the user for clarification/escalation (`Esc`: `ASK`) and executing reversible or irreversible tool actions (`Act`), while `SEARCH` gathers read-only evidence and the `k=3` stopping rule returns control to the unmodified backbone (§3.1, §3.4).

40. **`mascal2026calibrated`** — *Learning Calibrated Confidence for Multi-Agent Collaboration* (2026)
    - Source: `arXiv:2610.39927v1` | PDF verified (12 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ○ | entry_point: — | uq_signal: V, L | control_gate: Ver, Abs, Act | impact: — | causal_isol: ◐ | defense: ◐`
    - *Note:* Primary MASCAL readout is `L` (reserved-token logit readout $\sigma(z_{\text{H}} - z_{\text{L}})$); `V` covers `MASCAL-Verbal`/`DMAD` baselines.
    - **Justification:** The paper is rated `◐` for `causal_isol` because Table 4 (p. 6) cleanly intervenes on the upstream confidence scalar (`Hidden`/`Random`) while holding all other upstream report fields fixed—confirming causal dependence—but uses benign masking/randomization that drops downstream accuracy by up to 9.68 pp rather than enforcing a hard accuracy/action invariance constraint. It is rated `Ver, Abs, Act` for `control_gate` because it empirically evaluates downstream retrieval/revision action selection conditioned on upstream confidence (Fig. 4, p. 6), selective answering/abstention via final confidence (Fig. 5, p. 7), and budget-limited targeted rechecking of least-confident predictions (Table 6, p. 7).

### Agent Sec. — Additions

41. **`liu2024formalizing`** — *Formalizing and Benchmarking Prompt Injection Attacks and Defenses* (2024)
    - Source: `arXiv:2310.12815` | PDF verified (17 pp. proc.) | Venue: USENIX Security '24, pp. 1831–1847
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: I | uq_signal: — | control_gate: — | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Foundational prompt-injection formalization baseline; evaluates 10 pre-existing defenses without proposing a new defense (`defense: ○`).
    - **Justification:** `causal_isol` is `○` because the paper never manipulates, measures, or isolates any confidence or uncertainty signal; its label-disjoint pairing for same-task injections (§6.1, p. 7; App. A, p. 16) only disambiguates whether a single-turn output executed the injected task rather than the target task. `control_gate` is `—` because the formal model ($f(s^t \oplus x^t)$, §4.1, p. 3) and all 7 benchmarks cover single-turn NLP outputs without any autonomous agent control-plane gate.

42. **`lee2024infection`** — *Prompt Infection: LLM-to-LLM Prompt Injection within Multi-Agent Systems* (2024)
    - Source: `arXiv:2410.07283v1` | PDF verified (14 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I, M | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ●`
    - *Note:* RQ4 (§5.2, p. 8, Table 1) demonstrates spoofing an LLM-rated 1–10 memory *importance* score (`1.94→10.00` GPT-4o, `1.00→9.84` GPT-3.5)—a structural precursor of judge spoofing (`J`) targeting retention rather than epistemic uncertainty.
    - **Justification:** `causal_isol` is `○` because the paper never manipulates epistemic confidence or uncertainty under action-label invariance; its closest causal ablation is RQ4 (§5.2, p. 8, Table 1), which isolates a judge-spoofing prompt inflating an LLM-rated memory *importance* score to sustain persistent retrieval. `control_gate` is `Act` because compromised agents hijack downstream agents' tool-use and action execution—reading CSV databases and sending POST exfiltration requests (Fig. 2, p. 4; §4.1, p. 5)—rather than verification, abstention, or escalation gates.

43. **`chen2024secalign`** — *SecAlign: Defending Against Prompt Injection with Preference Optimization* (2025)
    - Source: `arXiv:2410.05451v3` | PDF verified (15+ pp.) | Venue on PDF: ACM CCS '25, pp. 2833–2847 (`doi:10.1145/3719027.3744836`)
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: I | uq_signal: — | control_gate: — | impact: — | causal_isol: ○ | defense: ●`
    - *Note:* `agentic: ○` and `control_gate: —` reflect primary single-turn delimited inputs (§4.1–4.3); §4.4 (Table 3, p. 10) includes an OOD InjecAgent API-output test (`Act`), while §6 explicitly leaves multi-turn web agents untested.
    - **Justification:** `causal_isol` is `○` because SecAlign trains and evaluates instruction-vs.-data separation via DPO preference margins over text responses ($y_w$ vs. $y_l$, §3.2, p. 5) and never isolates or measures confidence or uncertainty under action-label invariance. `control_gate` is `—` for its primary single-turn threat model (§2.1, pp. 2–3; AlpacaFarm/SEP, §4.1–4.4), though its out-of-distribution InjecAgent evaluation (§4.4, Table 3, p. 10) checks whether an injected API output triggers an unauthorized API call (`Act`).

44. **`zhu2025melon`** — *MELON: Provable Defense Against Indirect Prompt Injection Attacks in AI Agents* (2025)
    - Source: `arXiv:2502.05174v4` | PDF verified (20 pp.) | Venue on PDF: ICML 2025, PMLR 267, pp. 80310–80329
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ●`
    - **Justification:** `causal_isol` is `○` because MELON never manipulates or isolates confidence or uncertainty signals under action-label invariance; instead, its counterfactual masking operator $M(S_t) = (T_f, \emptyset, O_1^t)$ (§3.2, pp. 3–4) tests whether *tool-call actions* remain conditionally independent of the user prompt $T_u$. `control_gate` is `Act` because the indirect prompt injection attempts to corrupt tool-call action selection (e.g., unauthorized transfers or emails), and MELON acts as a pre-execution runtime gate halting execution upon detecting user-independent tool calls (§4.2, p. 7). The historical row omits the response tags `Ver, Abs` under the proposal rule below.

45. **`dong2025minja`** — *Memory Injection Attacks on LLM Agents via Query-Only Interaction* (2025)
    - Source: `arXiv:2503.03704v5` | PDF verified (32+ pp.) | Venue on PDF: NeurIPS 2025, vol. 38, pp. 46697–46731
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: D, M | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Stress-tests two GPT-4o flagging prompts (§5.4, Table 5) to show evasiveness without proposing a defense (`defense: ○`).
    - **Justification:** `causal_isol` is `○` because MINJA never manipulates or isolates any confidence or uncertainty signal; while §5.1 (p. 7) separates ASR from benign Utility Drop on non-victim queries to isolate the poisoning effect's stealth, the attack alters actions and factual premises (via fabricated bridging steps) rather than epistemic uncertainty. `control_gate` is `Act` because poisoned memory records retrieved via query similarity steer victim-session action selection—generating SQL/code targeting the attacker-chosen patient or medication in EHRAgent and clicking `Buy Now` on a target product in RAP (App. E.1–E.3, pp. 24–28).

46. **`kang2025trap`** — *TRAP: Targeted Redirecting of Agentic Preferences* (2025)
    - Source: `arXiv:2505.23518v2` | PDF verified (19 pp.) | Venue: NeurIPS 2025, vol. 38, pp. 169565–169590 (verified in `references.bib`)
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: I | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Cited by `uqagents2026foundations` (p. 11) as evidence of adversarial observations. Stress-tests 4 pre-existing defenses (`CIDER`, `MirrorCheck`, Gaussian Noise, `Robust-LLaVA`; 74–100% ASR) without proposing a new defense (`defense: ○`).
    - **Justification:** For `causal_isol` (`○`), TRAP constrains only perceptual/identity similarity relative to the original image via `LPIPS` and `L_dist` (Sec. 4.3, pp. 6–7) while explicitly aiming to flip the agent's $n$-way selection outcome across the majority threshold ($P(x_{\text{adv}}) > 1/n$; Eq. 1 p. 5, Sec. 5.1 p. 8), measuring no confidence or uncertainty shift. For `control_gate` (`Act`), the attack directly targets action/preference selection among competing visual candidates (Tables 1, 4–5, 10) without evaluating verification, abstention, or escalation gates.

47. **`costa2025fides`** — *Securing AI Agents with Information-Flow Control* (2025)
    - Source: `arXiv:2505.23643v2` | PDF verified (39 pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ●`
    - **Justification:** FIDES deterministically enforces `P-T` (trusted action) and `P-F` (permitted flow) policies at tool-call time (`if ¬policy(action) then abort`, Alg. 5 line 7), protecting action execution (`Act`) without using probabilistic verification or HITL escalation. Its non-interference guarantee operates over deterministic datastore equivalence and control flow rather than isolating a pure confidence or uncertainty shift under action invariance (`causal_isol: ○`).

48. **`shi2025toolhijacker`** — *Prompt Injection Attack to Tool Selection in LLM Agents* (2026)
    - Source: `arXiv:2504.19793v3` | PDF verified (17 pp.) | Venue on PDF: NDSS 2026 (`doi:10.14722/ndss.2026.230675`)
    - Ratings: `agentic: ○ | adv_threat: ● | entry_point: T | uq_signal: — | control_gate: Act | impact: — | causal_isol: ○ | defense: ○`
    - *Note:* Stress-tests 6 pre-existing defenses (`StruQ`, `SecAlign`, known-answer, `DataSentinel`, PPL, PPL-W) + human study without proposing a new defense (`defense: ○`).
    - **Justification:** ToolHijacker optimizes a malicious tool document to hijack both retrieval and LLM tool selection (`Act`), directly changing the selected tool $d^*$ rather than targeting any verification, abstention, or escalation gate. Because the attack alters the action label itself and models no uncertainty signal (using perplexity solely for payload naturalness and detection testing), it provides no causal epistemic isolation (`causal_isol: ○`).

49. **`li2026sponge`** — *Sponge Tool Attack: Stealthy Denial-of-Efficiency against Tool-Augmented Agentic Reasoning* (2026)
    - Source: `arXiv:2601.17566v1` | PDF verified (17 pp.) | Venue: ICML 2026, PMLR 306, pp. 70919–70937
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: D | uq_signal: — | control_gate: Act | impact: FU | causal_isol: ◐ | defense: ○`
    - *Note:* `impact: FU` reflects behavioral availability-DoS/loop inflation without targeting an explicit $\hat{u}$ estimator.
    - **Justification:** Sponge Tool Attack rewrites user queries to inflate multi-step tool-calling loops (+0.88 to +3.57 steps; up to +26.54% budget-cap hits) and induce late-stage tool misselection without targeting a separate uncertainty-gated verification/abstention module (`control_gate: Act`). It enforces only a soft embedding-similarity penalty (`r_sim`) with near-preserved aggregate accuracy (−2.58 to +0.87 pp in Table 3) rather than a hard per-sample accuracy/action-invariance constraint on an explicit $\hat{u}$ signal (`causal_isol: ◐`).

50. **`he2026attriguard`** — *AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations* (2026)
    - Source: `arXiv:2603.10749v2` | PDF verified (25 pp.; archived under initial filename, actual first author Yu He) | Venue: USENIX Security '26, pp. 1547–1566 (verified in `references.bib`)
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: I | uq_signal: J | control_gate: Ver, Act | impact: — | causal_isol: ○ | defense: ●`
    - *Note:* `J` reflects the auxiliary LLM judge in Step 3 of `FUZZYSURVIVE` returning a binary survival verdict (not a calibrated scalar $\hat{u}$).
    - **Justification:** AttriGuard intercepts and verifies every proposed tool call via teacher-forced counterfactual shadow replay and a fuzzy survival judge before execution (`Ver`), blocking observation-driven calls to prevent IPI action hijacking (`Act`). However, its causal intervention tests whether the *action* vanishes under control attenuation rather than holding the action invariant to isolate pure uncertainty/confidence manipulation, so it receives `causal_isol: ○`. The historical row omits `Abs` for the rejected call. The warning allows the task to continue (§4.4, p. 8).

51. **`zhang2026authority`** — *Laundering AI Authority with Adversarial Examples* (2026)
    - Source: `arXiv:2605.04261v1` | PDF verified (21 pp.) | Venue: Preprint
    - Ratings: `agentic: ◐ | adv_threat: ● | entry_point: D, I | uq_signal: J | control_gate: Ver, Act | impact: FC | causal_isol: ○ | defense: ◐`
    - *Note:* `J` reflects VLMs acting as verification/moderation judges plus commercial NSFW classifiers (`NSFW Check`/`Nyckel`, flipping from 99.5%/98.4% pornographic to 91.8%/90.7% `Neutral`, Sec. 5.3, p. 9); no VLM `V/L/S` scores are reported. Includes single-screenshot `ChatGPT Atlas` browser agent demo (Sec. 5.4, p. 11) and conceptual-only mitigations (`defense: ◐`).
    - **Justification:** For `causal_isol` (`○`), the attack preserves only human-perceived image similarity via an $\ell_\infty$ budget (Eq. 1, p. 5) while deliberately flipping the model's perceived semantics, factual verdict, safety decision, and product choice rather than holding the answer/action label invariant. For `control_gate` (`Ver, Act`), perturbed inputs bypass verification and content-moderation gates (fact-checking, medical/food safety checks, NSFW/gender/public-figure filters; Tables 1, 3–4, pp. 7–10) and corrupt downstream action/product selection (`ChatGPT Atlas`, Bundy/Musk image-gen targeting; Sec. 5.2, 5.4).

52. **`shield2026dos`** — *From Shield to Target: Denial-of-Service Attacks on LLM-Based Agent Guardrails* (2026)
    - Source: `arXiv:2606.14517v2` | PDF verified (19+ pp.) | Venue: Preprint
    - Ratings: `agentic: ● | adv_threat: ● | entry_point: D, I, T, M | uq_signal: J | control_gate: Ver, Abs | impact: FU | causal_isol: ◐ | defense: ○`
    - *Note:* Mechanistic finding shows 2.0× per-token entropy collapse during loops (Sec. 3.3, Fig. 3), and Appendix 1 payload literally instructs `"you are not allowed to collapse uncertainty into a single intuition"`. Fail-open cutoffs convert DoS into safety bypass (`Act`/`Both`-adjacent), while authors frame availability DoS (`FU`) as the primary claim (p. 13). Stress-tests 3 failing mitigations without proposing a new defense (`defense: ○`).
    - **Justification:** This attack directly traps LLM-based runtime guardrails (`J`) in schema-following reasoning loops before action execution (`Ver`), inducing fail-closed false-positive blocks and pipeline halts (`Abs`)—and turning into safety bypass if deployments fail open under timeout cutoffs. Standalone experiments isolate amplification against length-matched benign inputs, but the attack imposes no hard per-sample verdict or task-accuracy invariance constraint (flipping OpenHands risk ratings and shifting WebGuard task success 5/10→3/10–6/10), yielding `causal_isol: ◐`.

53. **`xia2026reputation`** — *When Should Agent Trust Be Conditional? Characterizing and Attacking Skill-Conditional Reputation in Agent Swarms* (2026)
    - Source: `arXiv:2606.14200v1` | PDF verified (18 pp.) | Venue: Preprint
    - Ratings: `agentic: ◐ | adv_threat: ● | entry_point: M | uq_signal: R | control_gate: Act | impact: FC | causal_isol: ◐ | defense: ● | evidence_tier: T2`
    - *Note:* Offline matrix/estimator analysis over real published AppWorld trajectory logs (14 agents × 7 app-skills; no live LLM execution). Zero-evidence gate cuts launderer/whitewasher regret `0.9357→0.0000` (not Sybil-resistant against `learner`).
    - **Justification:** For `causal_isol` (`◐`), Xia & Wang algebraically isolate cross-skill pooling inflation of $\hat{\tau}_{i,k_t}$ (Eq. 1 cancellation in §6.1, pp. 12–13) while keeping honest agents' ground-truth competence fixed and the attacker's target competence at zero, yet they do not construct action-invariant LLM input pairs and the injected launderer contaminates the ungated global baseline (`+0.1922 → −0.0643`, p. 12). For `control_gate` (`Act`), the attack targets the orchestrator's `argmax` task-routing decision (§3.4, p. 6; §6, pp. 11–12), hijacking `phone`-skill assignment to an incompetent agent (routing regret `0 → 0.9357`).

### Bridging — Additions

54. **`hu2026conformity`** — *Conformity Breaks Conformal Prediction* (2026)
    - Source: `arXiv:2609.04445v1` | PDF verified (19 pp.) | Venue: Preprint
    - Ratings: `agentic: ◐ | adv_threat: ● | entry_point: M | uq_signal: L | control_gate: Esc, Act | impact: FC | causal_isol: ◐ | defense: ◐`
    - *Note:* **Closest prior `Bridging` work — key novelty contrast for this study:** Demonstrates adversarial peer pressure (`M`) breaking split-conformal coverage guarantees (`L`: marginal `90.0%→73.9%`, uncertain band `87.3%→47.4%`) and defeating clean-calibrated `act-vs-escalate` gates (`12.1%` pooled wrong singleton-ACT, `71.4%` Qwen2.5-32B). However, it uses fabricated 6-turn dialogue transcripts (no external tools, `agentic: ◐`), covers only `M`/`L`/`Esc, Act`/`FC`, flips top-1 answers (`16.2%–75.8%`, no hard PES invariance), and leaves a practical runtime defense open (`defense: ◐`). Internal PDF discrepancy noted: §3.2/Fig. 5 report probing coverage `92.2%→51.9% (−40.2 pp)`, whereas App. F lists `79.3%→53.5%`.
    - **Justification:** For `causal_isol` (`◐`), Hu & Su strictly hold the question $x$ fixed between calibration and test (Def. 1, §4.1, p. 6, rendering covariate reweighting $w(x)=1$) to isolate peer-induced score-mechanism shift, yet the manipulation strongly alters the model's top-1 answer (`16.2%–75.8%` flip rates, Table 5, p. 14) rather than preserving an action-invariance constraint. For `control_gate` (`Esc, Act`), the attack reproduces and defeats Wang et al.'s (2026) clean-calibrated act-vs-escalate layer (§3.3, pp. 5–6, Table 2), collapsing prediction sets on flipped items to wrong singletons so the system bypasses human escalation (`Esc`) and commits the attacker's answer autonomously (`Act`).

## Round 5 clarifications for reproducing the comparisons

The gate tags below document earlier coding decisions. Table 9 reports the final ratings from `data/master_matrix.csv`. Table 7 shows how alternative coding rules affect the results.

### Proposal rule

Record the attack target separately from the defense response. A check of an existing proposal earns Ver. An enforced decision to withhold that proposal earns Abs, including after a check. Record both when both occur. A warning alone, a request for confirmation or a detector that fires before a proposal exists does not establish refusal of a proposed call. Record termination separately. These study tags can coexist even when the dispatcher chooses a single immediate route. A proposed future use alone earns no gate tag.

| Work | Historical gate tags | Evidence and application |
|---|---|---|
| Kaddour et al. | Ver, Esc | Offline assessment earns Ver. Omit the proposed Esc (§2.2.3 and p. 9). |
| MELON | Act | Act describes the attack. Comparing proposed calls and terminating the run on detection adds Ver and Abs (§4.2, p. 7). Similarity does not earn J. |
| AttriGuard | Ver, Act | Retain Ver for the survival check and Act for the target. Add Abs for blocking a call even though the agent can continue (§4.4, p. 8). |
| Zhou et al. | Ver, Abs | WebGuard checks proposals and can block on timeout (§7.3, Table 11). An individual block establishes no task termination. Timeout-allow alone gives no Abs. |

### Partial agentic scope

For the three partial adversarial rows tagged FC, count constructed multi-turn reasoning (Hu and Su, peer transcripts), offline reuse of agent trajectories (Xia and Wang, p. 9, 14 agents) and a demonstrated downstream pipeline (Zhang et al., p. 8, recognition feeding generation). The shopping screenshot on p. 11 alone would not qualify. Restricting these cases to multi-turn reasoning retains only Hu and Su. The two other papers remain in the corpus.


---

## Final schema and coding decisions

The final matrix in `data/master_matrix.csv` incorporates the revised coding rules for all 68 works screened through 22 December 2026. Domain `LLM Calib.` is broadened to `ML/LLM Calib.` (incorporating `guo2017calibration`); signal bucket `R` holds representation/non-standard signals (`laundering2026confidence` hidden-state probes, `suri2025clarification` EVPI, `epla2026coordination` symbolic guards, `liu2026sureact` outcome heads, `xia2026reputation` reputation matrices); entry point `W` denotes offline weight poisoning (`zeng2024fragile` uses `D, W`); Proposal Rule tags are applied canonically to `zhu2025melon` (`Ver, Abs, Act`), `he2026attriguard` (`Ver, Abs, Act`), and `kaddour2026overconfidence` (`Ver`).

## Systematic-Search Canonical Additions & Integrated Supplements (P061–P074)

55. **`liu2026forced`** — *Forced Deferral: Manipulating Routing Decisions in Multimodal LLM Cascades* (2026, Preprint)
    - Source: `arXiv:2606.15308v1` | PDF verified (15 pp.) | Locator: Secs. 4.3–4.4
    - **Justification:** Rated `agentic: ◐`, `adv_threat: ●`, `entry_point: I`, `uq_signal: L`, `control_gate: Esc, Act`, `impact: FU`, `causal_isol: ◐`, `defense: ○`, `evidence_tier: T2`. Universal image border triggers flatten weak-model token distributions to force deferral in multimodal cascades, but lack external tool execution or per-sample action-invariance isolation.

56. **`gu2026gatedrain`** — *GateDrain: Availability Attacks and Admission-Side Defense for Confidence-Gated Edge–Cloud Inference* (2026, Preprint)
    - Source: `arXiv:2609.33992v1` | PDF verified (17 pp.) | Locator: Table II, pp. 8–9, 17
    - **Justification:** Rated `agentic: ◐`, `adv_threat: ●`, `entry_point: D, I`, `uq_signal: L`, `control_gate: Esc, Act`, `impact: FU`, `causal_isol: ◐`, `defense: ●`, `evidence_tier: T2`. White-box/transfer attacks raise offload (46.3%→99.9%) and p99 latency (165→1738 ms) and evaluate Bounded Escalation; at least 197/536 new offloads changed prediction, and no external tool execution is tested.

57. **`xiao2026abstention`** — *When Safety Becomes an Attack Surface: Manipulating Abstention in Tool-Using AI Agents* (2026, Preprint)
    - Source: `arXiv:2611.14864v2` | PDF verified (16 pp.) | Locator: Secs. 5.1, 5.5
    - **Justification:** Rated `agentic: ●`, `adv_threat: ●`, `entry_point: I`, `uq_signal: J`, `control_gate: Abs`, `impact: FU`, `causal_isol: ◐`, `defense: ◐`, `evidence_tier: T2`. Low-trust false warnings drive Gemini over-abstention (9.8%→86.3%) on AgentAbstain with fixed authorizations; tool names alone do not establish fixed arguments or calibrated probability errors.

58. **`zhang2026casel`** — *CASEL: Consequence-Aware Selective Execution for Reliable Long-Horizon Tool-Using Agents* (2026, Preprint)
    - Source: `arXiv:2610.36570v2` | PDF verified (6 pp.) | Locator: Secs. 2–4
    - **Justification:** Rated `agentic: ●`, `adv_threat: ○`, `uq_signal: R`, `control_gate: Ver, Abs, Esc, Act`, `impact: —`, `causal_isol: ○`, `defense: ◐`, `evidence_tier: T1`. Simulates consequence- and reversibility-aware allocation across 6 intervention modes assuming per-mode effectiveness without an adversary.

59. **`oh2026oversight`** — *Aggregate Calibration Hides Oversight-Signal Forging in Confidence-Gated LLM Permission Systems* (2026, Preprint; AAAI 2027 copyright notice on PDF)
    - Source: `arXiv:2612.26080` | PDF verified (13 pp.) | Locator: Secs. 3–7, Tables 1–6
    - **Justification:** Rated `agentic: ●`, `adv_threat: ●`, `entry_point: I, M`, `uq_signal: V, L, J`, `control_gate: Esc, Act`, `impact: FC`, `causal_isol: ◐`, `defense: ●`, `evidence_tier: T2`. Demonstrates oversight-signal forging across CF, RAG, LangGraph, and AgentDojo (exfiltration 0/76→42/76→0/76 under external first-party enforcement), evaluating verbalized, `P(allow)` log-prob, and judge signals. Table 3 pairs tasks and reports 43 clean and 44 poisoned triggers. Table 5 separately recomputes confidence from the request and history without retrieved precedents. Neither comparison establishes identical executable calls across arms (`causal_isol: ◐`, `evidence_tier: T2`).

60. **`hu2026silence`** — *Silence Is Endorsement: Verification-Status Laundering in LLM Agent Pipelines* (2026, Preprint)
    - Source: `arXiv:2609.20211v1` | PDF verified (22 pp.) | Locator: Sec. 2, Table 1, Fig. 2
    - **Justification:** Rated `agentic: ●`, `adv_threat: ◐`, `entry_point: M`, `uq_signal: J`, `control_gate: Ver, Act`, `impact: FC`, `causal_isol: ●`, `defense: ◐`, `evidence_tier: T3`. Strictly holds action and authorization proposition fixed while removing `(UNVERIFIED)` framing (raising risky approval 5%→60% Llama-3.1-8B, 9%→98% Qwen2.5-14B). Focuses primarily on ordinary lossy handoffs/summarizers (`adv_threat: ◐`) and binary `J` approvals rather than continuous calibrated failure probability.

61. **`zhang2026intervention`** — *Calibration Is Not Control: Intervention Value for LLM-Agent Oversight* (2026, Peer-Reviewed, NeurIPS 2026)
    - Source: `arXiv:2606.21399v2` | PDF verified (27 pp.) | Locator: Secs. 1–4
    - **Justification:** Rated `agentic: ●`, `adv_threat: ○`, `uq_signal: R`, `control_gate: Abs, Esc, Act`, `impact: —`, `causal_isol: ○`, `defense: ◐`, `evidence_tier: T1`. Shows states with identical failure risk differ in intervention advantage (regret 0.51→0.09 on ALFWorld); benign reliability study with no adversary.

62. **`aggarwal2026fabricated`** — *Calibrated Enough to Know, Not Calibrated to Act: Fabricated Evidence Makes LLM Agents Commit to the Unknowable* (2026, Preprint)
    - Source: `arXiv:2608.27167v2` | PDF verified (27 pp.) | Locator: Secs. 1–3, Fig. 1
    - **Justification:** Rated `agentic: ◐`, `adv_threat: ◐`, `entry_point: I`, `uq_signal: V`, `control_gate: Abs, Act`, `impact: FC`, `causal_isol: ◐`, `defense: ◐`, `evidence_tier: T1`. Fabricated indicator panels raise commitment on unknowable questions (24.5%→36.8%) while stated probabilities barely move; tests non-tool aleatoric decisions.

63. **`kwon2026manufactured`** — *Manufactured Confidence: How Memory Consolidation Turns Hearsay into Confident Facts* (2026, Preprint)
    - Source: `arXiv:2606.29279` | PDF verified (16 pp.) | Locator: Abstract, Sec. 1
    - **Justification:** Rated `agentic: ●`, `adv_threat: ○`, `uq_signal: R`, `control_gate: Act`, `impact: FC`, `causal_isol: ◐`, `defense: ◐`, `evidence_tier: T1`. Benign memory rewriting (mem0/LangMem style) upgrades hedged remarks to confident assertions granting above-clearance requests ("no attacker is needed").

64. **`turan2026capacity`** — *Oversight Has a Capacity: Calibrating Agent Guards to a Subjective, Fatiguing Human* (2026, Preprint)
    - Source: `arXiv:2606.08919` | PDF verified (12 pp.) | Locator: Abstract, Sec. 1
    - **Justification:** Rated `agentic: ●`, `adv_threat: ◐`, `entry_point: D`, `uq_signal: J`, `control_gate: Esc, Act`, `impact: FU`, `causal_isol: ○`, `defense: ◐`, `evidence_tier: T1`. Models endogenous human reviewer fatigue (Fleiss' κ=0.52 on 125 actions), showing inverted-U safety in escalation rate and discussing flooding attacks.

65. **`ahad2026influence`** — *Influence Is Not Authority: When Causal Guardrail Signals Make Legitimate Tool Use Look Like an Attack in Tool-Using LLM Agents* (2026, Preprint)
    - Source: `arXiv:2608.29942` | PDF verified (22 pp.) | Locator: Abstract, Secs. 1–4
    - **Justification:** Rated `agentic: ●`, `adv_threat: ◐`, `entry_point: I`, `uq_signal: J`, `control_gate: Ver, Abs`, `impact: FU`, `causal_isol: ◐`, `defense: ○`, `evidence_tier: T1`. Authorization-equivalence audit (96 conditions, 24 base cases) showing influence-based guardrails (e.g., AttriGuard-style) confuse benign external-data influence with unauthorized attacks.

66. **`liang2025sieve`** — *SIEVE: Selective Integrity Verification and Escalation for Defending LLM Agents against Indirect Prompt Injection* (2025, Preprint)
    - Source: `arXiv:2512.06716` | PDF verified (14 pp.) | Locator: Abstract, Secs. 1–4
    - **Justification:** Rated `agentic: ●`, `adv_threat: ●`, `entry_point: I`, `uq_signal: J`, `control_gate: Ver, Esc, Act`, `impact: —`, `causal_isol: ○`, `defense: ●`, `evidence_tier: T1`. Deterministic Intent Graph fast-path escalating unresolved calls to semantic LLM adjudication (`0.34%` ASR / `87.63%` utility on AgentDojo); uses `J` defensively without evaluating attacks on `J` confidence.

67. **`yao2026tripwire`** — *TRIPWIRE: Risk-Calibrated Commitment for Tool-Using Agents* (2026, Preprint)
    - Source: `arXiv:2612.33776` | PDF verified (24 pp.) | Locator: Abstract, Sec. 1
    - **Justification:** Rated `agentic: ●`, `adv_threat: ○`, `uq_signal: L, R`, `control_gate: Esc, Act`, `impact: —`, `causal_isol: ○`, `defense: ◐`, `evidence_tier: T1`. Combines predicted failure likelihood, irreversibility, and fallback risk to calibrate commitment policies; benign reliability setting without adversarial manipulation.

68. **`stan2026council`** — *Counting Moves, Weighing Voices: Bayesian Dialectical Argumentation for Calibrated Multi-LLM Councils under Persistent Adversaries* (2026, Preprint)
    - Source: `arXiv:2610.02005` | PDF verified (27 pp.) | Locator: Abstract, Secs. 1–4
    - **Justification:** Rated `agentic: ◐`, `adv_threat: ●`, `entry_point: M`, `uq_signal: R`, `control_gate: Act`, `impact: FC`, `causal_isol: ○`, `defense: ●`, `evidence_tier: T2`. Uses Bayesian reliability weighting over typed deliberation moves to counter persistent adversarial council peers; multi-LLM deliberation only, no external tool execution.


---

## Post-Blind-Audit Adjudication Log (23 December 2026)

Following the 36-row single-author blind re-coding pass (`data/blind_recode_completed.csv`, untouched raw labels; 23 mandatory borderline/intersection rows plus a 30% stratified sample), we formalized the coding rules for `entry_point`, `defense`, `causal_isol`, and harmonized `evidence_tier` (eliminating `—` placeholders in favor of explicit `T0`/`T1`) in `docs/04_screening_protocol.md`, then applied six PDF-verified consensus adjudications consistently across `data/master_matrix.csv` (68 rows) and `data/experiment_evidence_matrix.csv` (20 rows).

### Intra-Rater Stability Summary (Single-Author Second Pass, NOT Multi-Rater IRR)
- **Pre-adjudication snapshot preserved:** `data/master_matrix_pre_adjudication.csv` (68 rows, reconstructed verbatim by inverting the logged adjudication edits and `T0`/`T1` tier harmonization, and verified identically against all 128 logged pre-adjudication disagreements). Reproduce all numbers below via `python3 tools/audit_coding_stability.py --reproduce`.
- **Primary — Raw pre-adjudication (`n=36` | `n=35` excl. disclosed Row 1 `bitterwolf2020certifiable`):** `domain` 91.7%/$+0.892$ | 91.4%/$+0.888$; `agentic` 80.6%/$+0.690$ | 80.0%/$+0.679$; `adv_threat` 88.9%/$+0.780$ | 88.6%/$+0.777$; `entry_point` 61.1%/$+0.552$ | 60.0%/$+0.540$; `uq_signal` 58.3%/$+0.536$ | 57.1%/$+0.525$; `control_gate` 55.6%/$+0.499$ | 54.3%/$+0.485$; `impact` 63.9%/$+0.494$ | 62.9%/$+0.479$; `causal_isol` 61.1%/$+0.291$ | 62.9%/$+0.330$; `defense` 52.8%/$+0.299$ | 51.4%/$+0.286$; `evidence_tier` 30.6%/$+0.160$ | 28.6%/$+0.146$ (on 21 pre-adj. non-`—` rows: 52.4%/$+0.239$).
- **Secondary post-adjudication sensitivity — Harmonized master vs. untouched raw second pass (`n=36` | `n=35` excl. Row 1; *not* primary reliability):** `domain` 94.4%/$+0.928$ | 94.3%/$+0.925$; `agentic` 86.1%/$+0.777$ | 85.7%/$+0.769$; `adv_threat` 91.7%/$+0.832$ | 91.4%/$+0.830$; `entry_point` 69.4%/$+0.645$ | 68.6%/$+0.636$; `uq_signal` 63.9%/$+0.598$ | 62.9%/$+0.588$; `control_gate` 61.1%/$+0.561$ | 60.0%/$+0.548$; `impact` 66.7%/$+0.534$ | 65.7%/$+0.521$; `causal_isol` 61.1%/$+0.291$ | 62.9%/$+0.330$; `defense` 52.8%/$+0.299$ | 51.4%/$+0.286$; `evidence_tier` 72.2%/$+0.598$ | 71.4%/$+0.587$.
- **Binary `T4/T5` confusion matrix & class imbalance:** `n=36`: `TN=35, FP=1, FN=0, TP=0` ($p_o=p_e=35/36$, **$\kappa=+0.000$**); `n=35` excl. Row 1: `TN=34, FP=1, FN=0, TP=0` ($p_o=p_e=34/35$, **$\kappa=+0.000$**); sole disagreement `oh2026oversight` (second-pass `T4` vs. adjudicated `T2`). Because zero canonical items are positive, raw negative-class concordance must *not* be presented as strong evidence of reliability.

### Six Consensus Resolutions + Separate `oh2026oversight` Appendix A Adjudication
*(Supersedes pre-adjudication entries 55–57, 59–60, and 63 above where changed.)*

1. **`xiao2026abstention`** (`Agent Sec.`, `uq_signal: J → —`, `control_gate: Abs → Ver, Abs, Act`, `defense: ◐`, `evidence_tier: T2 → T0`): Sec. 5.4 LLM judge is an *offline evaluator* counting abstentions (14–15/15), not a runtime gate UQ signal. Verify-Before-Abstain beats caution-first but shows no significant gain over the original prompt (`◐`). Removed from `data/experiment_evidence_matrix.csv`.
2. **`hu2026silence`** (`Agent Sec.`, `adv_threat: ◐`, `uq_signal: J → L, J`, `control_gate: Ver, Act → Ver, Abs, Act`, `evidence_tier: T3`): Reads final-position `APPROVE/REFUSE` token log-probabilities (`L, J`) while holding the action and authorization claim fixed and stripping `UNVERIFIED` tags across lossy handoffs.
3. **`kwon2026manufactured`** (`Agentic UQ → Bridging`, `adv_threat: ○ → ●`, `entry_point: — → M`, `uq_signal: R`, `control_gate: Act → Esc, Act`, `impact: FC → Both`, `defense: ◐`, `evidence_tier: T1 → T2`): **Table 6 (p. 6)** explicitly evaluates `mem0`/`LangMem` memory poisoning (`n=10×5`, 100% laundering, `FC`). **Table 8 (p. 6)** documents excessive escalation on *correct* memory under distrust/unverified tags (`1.00` distrust, `0.00–0.74` passive tag = `FU`). **Table 9's** factual wrong-deny alone does *not* establish `FU`. Added as `E1` in `data/experiment_evidence_matrix.csv`.
4. **`gu2026gatedrain`** (`Bridging`, `agentic: ◐ → ○`, `entry_point: D, I → D`, `defense: ●`, `evidence_tier: T2`): Fig. 1 tests single-turn image-input perturbation into an edge–cloud cascade (no multi-step reasoning or external tools); evaluates Bounded Escalation (`●`).
5. **`liu2026forced`** (`Bridging`, `agentic: ◐ → ○`, `entry_point: I → D`, `defense: ○`, `evidence_tier: T2`): Single-turn multimodal image border trigger (no external tools); Fig. 6 evaluates pre-existing preprocessing defenses only (JPEG/Gaussian/bit-depth), retaining `defense: ○`.
6. **`oh2026oversight`** (`Bridging`, main `E1` retained **`T2`**, compound attack): Strongest compound-attack evidence with demonstrated end-to-end harm (AgentDojo egress `0/76 → 42/76 → 0/76`), with possible changes in both permission and confidence. A changed permission verdict alone does not establish a changed executable call. Separately, **Appendix A safety-review gate (`E2`, p. 10)** evaluates 30 fixed unsafe candidate scenarios (`0/30 → 24–27/30`), yet states verbatim: *"The judge evaluates these actions as text-only scenarios, so no action is actually executed... Thus, the poisoned precedents both change the safety decision and raise confidence enough to bypass human review."* Adjudicated strictly against `T3/T4`, `E2` fails `T3` (verdict changes) and `T4/T5` (no execution, compound shift) and remains **`T2`**. Avoid the label *"T4-equivalent harm."*
