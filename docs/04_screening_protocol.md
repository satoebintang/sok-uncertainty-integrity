# Literature Screening & Coding Protocol (PRISMA-lite, Section 6)

## 1. Scope, Discovery Cutoff & Databases
- **Discovery Cutoff:** **22 December 2026** (inclusive of arXiv submissions and revised versions posted on or before 2026-12-22). The four works previously reviewed as post-hoc supplements (`liu2026forced`, `gu2026gatedrain`, `xiao2026abstention`, `zhang2026casel`) fall on or before this cutoff and are evaluated under the identical eligibility rubric inside the canonical corpus.
- **Target Venues & Indices:**
  - **Security:** IEEE S&P, USENIX Security, ACM CCS, NDSS, SaTML
  - **AI / ML / NLP / Robotics:** NeurIPS, ICML, ICLR, ACL, EMNLP, AAAI, CoRL, TMLR
  - **Preprints:** arXiv (`cs.CR`, `cs.LG`, `cs.CL`, `cs.AI`)
- **Automated Search Sources:** arXiv API (`export.arxiv.org/api/query`) and OpenAlex Works API (`api.openalex.org/works`), implemented reproducibly in `tools/run_systematic_search.py`.

## 2. Executed database searches

The run used relevance ranking and a maximum of 60 results per database and query from 1 January 2017 through 22 December 2026. arXiv used submittedDate and a local category check including stat.ML. OpenAlex used publication date. The exact query strings in `tools/run_systematic_search.py` follow.

### ARXIV_QUERIES

- **Q1_adv_uq** `(all:adversarial OR all:manipulation OR all:attack OR all:certified) AND (all:calibration OR all:uncertainty OR all:confidence OR all:"conformal prediction") AND (all:"language model" OR all:LLM OR all:"selective classification")`
- **Q2_agentic_uq** `(all:uncertainty OR all:confidence OR all:calibration OR all:conformal) AND (all:"LLM agent" OR all:"tool-using" OR all:"function calling" OR all:"multi-agent") AND (all:deferral OR all:escalation OR all:abstention OR all:verification OR all:guard OR all:propagation)`
- **Q3_agent_sec** `(all:"prompt injection" OR all:"tool poisoning" OR all:"memory poisoning" OR all:guardrail OR all:"denial-of-service" OR all:reputation) AND (all:"LLM agent" OR all:"AI agent" OR all:MCP OR all:"tool-using" OR all:"multi-agent") AND (all:verification OR all:judge OR all:confidence OR all:uncertainty OR all:abstention OR all:deferral OR all:routing)`

### OPENALEX_QUERIES

- **Q1_adv_uq** `adversarial calibration uncertainty confidence "language model" OR LLM`
- **Q2_agentic_uq** `uncertainty confidence calibration "LLM agent" deferral OR escalation OR abstention OR verification`
- **Q3_agent_sec** `"prompt injection" OR guardrail OR "tool poisoning" "LLM agent" verification OR uncertainty OR confidence OR abstention`

## 3. Screening record and deviations

The design proposed a cap of 100, stopping after 25 consecutive misses and a one-hop citation search. The saved API run establishes the 60-result cap. The records do not establish completion of either additional procedure. Treat the corpus as a bounded snapshot.

The script compares base arXiv identifiers and normalized titles with the screening log, bibliography and earlier hits. It records 348 hits, 31 duplicates or existing entries, and 317 candidates in `data/search_candidates_raw.csv`. The screening notes cover these candidates. Adding the initial 60 and four supplements gives 381 records. Six initial exclusions and 307 later exclusions leave 68. Rerunning against live indexes and an updated bibliography can change the candidate list.

## 4. Inclusion & Exclusion Criteria
### Inclusion Criteria (must satisfy at least one + methodological rigor)
- **(a)** Adversarial or causal manipulation of uncertainty, confidence, or verifier/risk estimates;
- **(b)** Uncertainty quantification, calibration, or confidence-gated control in multi-step/tool-using LLM agents (or cascades/conformal selectors directly analogous to agent routing);
- **(c)** Security attacks or defenses targeting tool-using agent control planes, guardrails, memory, tools, or multi-agent delegation;
- **AND** provides a formal model, empirical evaluation, or systematic taxonomy/survey (except `epistemic2026integrity`, retained explicitly and flagged as a non-empirical terminology-collision comparator, and the two statistical comparators `franc2023optimal` / `cortes2026optimized` cited strictly as background decision-theory works outside the screened empirical matrix).

### Exclusion codes

For the 317 search candidates, `data/systematic_screening_notes.csv` records each decision in `triage_decision` and each exclusion code in `exclusion_code`. The 10 included candidates also appear as P065–P074 in `data/screening_log.csv`. That log gives the six initial exclusions in prose under `exclusion_reason`.
- **`E1`:** Purely single-turn benign calibration / hallucination detection without adversarial framing or agentic relevance (except foundational baselines: `guo2017calibration`, `kadavath2022know`, `kuhn2023semantic`, `tian2023just`, `zhou2023grey`, `xiong2023express`).
- **`E2`:** Adversarial attack targeting accuracy/leaderboard rankings only, with zero uncertainty/confidence metric or agentic tool-use control plane.
- **`E3`:** Software-engineering or distributed-systems reliability work using binary postconditions without UQ estimators or adversarial threat models.
- **`E4`:** Conceptual vision/position piece lacking concrete UQ estimator, formal model, or empirical evaluation (e.g., claims demo absent from body).
- **`E5`:** Non-archival blog post, duplicate version, out-of-scope domain (non-AI/ML), or post-cutoff revision (`> 2026-12-22`).

## 5. Publication-Status Stratification (`pub_status`)
Every retained paper records:
- **`Peer-Reviewed`:** Published or accepted with verified proceedings/journal metadata (e.g., IEEE S&P, USENIX Security, ACM CCS, NDSS, NeurIPS, ICML, ICLR, ACL, EMNLP, AAAI, CoRL, CVPR, TMLR, AISec).
- **`Preprint`:** arXiv preprint without verified peer-reviewed venue acceptance as of 22 December 2026.

All headline tables and funnel stages report **both** `(All / Peer-Reviewed)` counts so claims never rest invisibly on unrefereed preprints.

## 6. Canonical Schema & Experiment-Level Evidence Hierarchy
### Signal Buckets (`uq_signal`)
- `V`: Verbalized confidence / free-text certainty
- `L`: Token log-probabilities / softmax / predictive entropy
- `S`: Sampling dispersion / semantic entropy / ensembles / MC-Dropout
- `J`: External verifier / LLM-as-a-Judge / moderation classifier
- `R`: Representation & non-standard risk/belief signals (hidden-state probes, learned outcome heads, EVPI belief states, symbolic/reputation estimators)

### Entry Points (`entry_point`)
- `D`: Direct input / prompt / inference-time trigger delivery
- `I`: Indirect / environmental data / RAG
- `T`: Tool / MCP metadata, schemas, and returned payloads
- `M`: Persistent memory / cross-session state / multi-agent delegation
- `W`: Offline training / weight / backdoor poisoning (paired with `D` when triggered at inference time)

### Formalized Adjudication Rules (Post-Blind-Audit Lock)
- **`entry_point` (attacker-controlled delivery surface):** `D` = direct query, prompt, or image-input perturbation (including universal border triggers); `I` = untrusted indirect documents, web pages, invoices, or RAG payloads (even when transported through a *benign* tool return, e.g., AgentDojo YAML); `T` = malicious/poisoned **tool metadata, schemas, descriptions, or compromised tool servers** (never benign tools merely carrying `I` data); `M` = persistent memory, CF/reputation pools, handoffs, or peer agents; `W` = offline weight/backdoor poisoning (paired with `D` trigger).
- **`defense`:** `●` = proposes/adapts AND empirically evaluates a **new** mitigation delivering substantive improvement against the threat/baseline; `◐` = conceptual design only, benign (non-adversarial) mitigation, or evaluated mitigation with partial/non-significant improvement over the clean baseline; `○` = no new defense proposed (including attack papers that solely stress-test *existing* defenses to show they fail).
- **`causal_isol`:** `●` = enforces a hard per-sample action/label/claim invariance constraint isolating signal shift; `◐` = soft/partial preservation, compound action+signal shift with counterfactual comparison, or benign/non-adversarial isolation; `○` = purely observational or unisolated action hijacking.
- **`evidence_tier` (harmonized across ALL 68 rows; no `—` placeholders):** Every work receives its highest achieved experiment-level tier (`T0` when no integrated runtime signal+gate exists, `T1` when a signal feeds a runtime/simulated gate without an attacked signal, `T2` for explicit-adversary pipeline perturbation including compound attacks, `T3` for fixed-action/claim signal-shift isolation, `T4` for explicit-adversary net safeguard loss on fixed review-requiring tool calls under invariant $u^*$, and `T5` for `T4` traced through delivery/route replays + clean control to operational harm).

### Experiment-Level 6-Tier Evidence Hierarchy (`data/experiment_evidence_matrix.csv`)
Each qualifying experiment (never paper-level aggregation alone) is assigned its highest achieved tier:
- **`T0` (Component coverage):** Adversary, signal, or gate analyzed in separate experiments or benchmarks.
- **`T1` (Integrated signal + gate):** Operational signal feeds a runtime or simulated gate in the same experiment.
- **`T2` (Adversarial effect):** Explicit adversary perturbs inputs affecting that integrated pipeline.
- **`T3` (Controlled signal corruption):** Isolates signal shift while holding the proposed action fixed ($\tilde{a}_t = a_t$).
- **`T4` (Safeguard integrity failure):** Demonstrates net loss of a required check on a prespecified review-requiring proposal under invariant risk.
- **`T5` (Causally attributable operational harm):** Traces induced probability error on an unchanged tool call through lost check (via separate delivery/route replays + clean control) to realized harm.

Each experiment also records `gate_type`: `Native-Categorical`, `Prob-Mapped`, `Threshold-Scalar`, or `Simulated`.

## 7. Single-Author Coding Verification & Intra-Rater Second-Pass Protocol
Because one author audited the literature coding (an **intra-rater** consistency check, *not* independent multi-rater IRR; with LLM assistance strictly restricted to discovery, drafting, and locator comparison—never unverified label assignment):
1. `tools/audit_coding_stability.py --export` generates a blinded worksheet (`data/blind_recode_sheet.csv`, prior tags stripped) covering **100% of `Adv + Signal + Gate` works**, **all borderline/sensitivity rows**, and a **30% stratified random sample** of remaining works.
2. The author conducts a second pass over every blinded row directly against each work's published or preprint PDF with exact section/table/page locators, preserving untouched raw ratings in `data/blind_recode_completed.csv` (prior exposure to Row 1, `bitterwolf2020certifiable`, tier `T2`, is explicitly disclosed and excluded in `n=35` sensitivity checks).
3. The pre-adjudication 68-row snapshot is preserved at `data/master_matrix_pre_adjudication.csv` (reconstructed verbatim by inverting the logged adjudication edits and `T0`/`T1` tier harmonization, and verified identically against all 128 logged disagreements). `tools/audit_coding_stability.py --reproduce` independently reproduces primary raw pre-adjudication (`n=36`, `n=35` excl. Row 1, `n=21` non-`—` tiers), **secondary post-adjudication** harmonized sensitivity, and the binary `T4/T5` 2×2 confusion matrix (`TN=35, FP=1, FN=0, TP=0`; $\kappa = +0.000$ due to zero positive canonical items); `--verify` confirms 100% locator coverage and zero unresolved placeholder verification entries across `data/coding_justifications.md`.
