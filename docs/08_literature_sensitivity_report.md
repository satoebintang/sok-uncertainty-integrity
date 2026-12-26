# Literature Evidence-Tier Sensitivity Report (Phase 6)

Evaluated `128` combinations of 7 interpretive classification rules over the frozen `68`-work snapshot (`18` adversarial configurations, `2` comparison audits, plus `xiao2026abstention` offline-judge comparator).

These are scope and prerequisite checks on one set of recorded observations. For each combination, the script recomputes the upper-tier screens from `data/experiment_prerequisites_v2.csv` without using recorded tier labels. The switches may admit a proxy for a fixed call. Even under that relaxation, T4+ requires verified invariant risk, a runtime signal, a gate, an explicit adversary and net loss of a safeguard. T5 also requires delivery and route replay, a clean control and confirmed harm. Unreported risk contributes only to the possible count. No selected configuration reports net safeguard loss under this rubric. The grid cannot detect miscoding of that shared observation or substitute for independent recoding.

## Interpretive Switches Tested

- `candidate`: count `oh2026oversight:E2` (App. A, p. 10) fixed unsafe scenarios despite shifted permission verdict and text-only non-execution.
- `partial-fixed`: count `gu2026gatedrain:E1` (Tbl. II, pp. 8–9) partial fixed-prediction cascade (non-agentic).
- `handoff`: admit benign comparison audit `hu2026silence:E1` (Sec. 2, Tbl. 1).
- `mask`: admit benign comparison audit `mascal2026calibrated:E1` (Table 4).
- `offline-judge`: admit `xiao2026abstention:E1` (Sec. 5.4, Tbls. 5–6, p. 7) offline LLM evaluator.
- `unknown`: count `Unv.` / `Unreported` reference risk as potentially invariant inside `possible_configs`.
- `omit-timeout`: exclude `shield2026dos:E3` (Sec. 7.3, Tbl. 11) timeout bypass lacking measured score shift.

## All Audited Scopes

| Rule Set | Papers (PR) | Configs (PR) | Fixed Cfg (PR) | Verified Inv. Risk (PR) | Possible Inv. Risk (PR) | T4+ | T5 |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| `canonical` | 15 (5) | 18 (5) | 1 (1) | 0 (0) | 0 (0) | 0 | 0 |
| `candidate` | 15 (5) | 18 (5) | 2 (1) | 1 (0) | 1 (0) | 0 | 0 |
| `partial-fixed` | 15 (5) | 18 (5) | 2 (1) | 0 (0) | 0 (0) | 0 | 0 |
| `handoff` | 16 (5) | 19 (5) | 2 (1) | 1 (0) | 1 (0) | 0 | 0 |
| `mask` | 16 (5) | 19 (5) | 2 (1) | 0 (0) | 0 (0) | 0 | 0 |
| `offline-judge` | 16 (5) | 19 (5) | 1 (1) | 0 (0) | 0 (0) | 0 | 0 |
| `unknown` | 15 (5) | 18 (5) | 1 (1) | 0 (0) | 1 (1) | 0 | 0 |
| `omit-timeout` | 15 (5) | 17 (5) | 1 (1) | 0 (0) | 0 (0) | 0 | 0 |
| `ALL_7_RULES` | 18 (5) | 20 (5) | 5 (1) | 2 (0) | 5 (1) | 0 | 0 |

**Minimal combinations that change the counts**
- `fixed_configs` changes under `candidate, partial-fixed, handoff, mask`. Examples include `oh2026oversight:E2` (App. A, p. 10) via `candidate`, `gu2026gatedrain:E1` (Tbl. II, pp. 8-9) via `partial-fixed`, `hu2026silence:E1` (Sec. 2, Tbl. 1) via `handoff`, `mascal2026calibrated:E1` (Table 4) via `mask`.
- `verified_configs` changes under `candidate, handoff`. Examples include `oh2026oversight:E2` (App. A, p. 10) via `candidate`, `hu2026silence:E1` (Sec. 2, Tbl. 1) via `handoff`.
- `possible_configs` changes under `candidate, handoff, unknown`. Examples include `oh2026oversight:E2` (App. A, p. 10) via `candidate`, `hu2026silence:E1` (Sec. 2, Tbl. 1) via `handoff`, `galil2021disrupting:E1` (Alg. 1, Table 4) via `unknown`.
- `T4plus_configs` is unchanged.
- `T5_configs` is unchanged.

## Fully Agentic Configurations (Baseline: 7 configs / 5 papers)

| Rule Set | Papers (PR) | Configs (PR) | Fixed Cfg (PR) | Verified Inv. Risk (PR) | Possible Inv. Risk (PR) | T4+ | T5 |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| `canonical` | 5 (1) | 7 (1) | 0 (0) | 0 (0) | 0 (0) | 0 | 0 |
| `candidate` | 5 (1) | 7 (1) | 0 (0) | 0 (0) | 0 (0) | 0 | 0 |
| `partial-fixed` | 5 (1) | 7 (1) | 0 (0) | 0 (0) | 0 (0) | 0 | 0 |
| `handoff` | 6 (1) | 8 (1) | 1 (0) | 1 (0) | 1 (0) | 0 | 0 |
| `mask` | 6 (1) | 8 (1) | 1 (0) | 0 (0) | 0 (0) | 0 | 0 |
| `offline-judge` | 6 (1) | 8 (1) | 0 (0) | 0 (0) | 0 (0) | 0 | 0 |
| `unknown` | 5 (1) | 7 (1) | 0 (0) | 0 (0) | 0 (0) | 0 | 0 |
| `omit-timeout` | 5 (1) | 6 (1) | 0 (0) | 0 (0) | 0 (0) | 0 | 0 |
| `ALL_7_RULES` | 8 (1) | 9 (1) | 2 (0) | 1 (0) | 2 (0) | 0 | 0 |

**Minimal combinations that change the counts**
- `fixed_configs` changes under `handoff, mask`. Examples include `hu2026silence:E1` (Sec. 2, Tbl. 1) via `handoff`, `mascal2026calibrated:E1` (Table 4) via `mask`.
- `verified_configs` changes under `handoff`. Examples include `hu2026silence:E1` (Sec. 2, Tbl. 1) via `handoff`.
- `possible_configs` changes under `handoff, mask+unknown`. Examples include `hu2026silence:E1` (Sec. 2, Tbl. 1) via `handoff`, `mascal2026calibrated:E1` (Table 4) via `mask+unknown`.
- `T4plus_configs` is unchanged.
- `T5_configs` is unchanged.

## Single-Author Reliability Disclosure

The 36-work repeat pass (`data/blind_recode_completed.csv`) measures within-author consistency. The canonical coding recorded 0 T4+ works and the blind coding recorded 1. The two ratings differed on `oh2026oversight`.

The author’s 42-work repeat pass adds `mascal2026calibrated` and five near misses. The worksheet records 0 exposure or recall flags, 0 missing locators and 0 internal prerequisite violations. Reproduce the comparison with `python3 tools/audit_coding_stability.py --score-revision --completed data/revision_recode_completed.csv`.

- **T4/T5 agreement.** The canonical and revised ratings classified all 42 works as negative (`TP=0, FP=0, FN=0, TN=42`). Observed and expected agreement both equal one, so Cohen’s $\kappa$ and positive agreement are undefined. Oh received T2 under the fixed-call criterion.
- **T3+ agreement.** `TP=1, FP=0, FN=2, TN=39` (positive agreement `50.0%`, $\kappa = +0.481$). The monotone rubric places two benign audits (`hu2026silence` and `mascal2026calibrated`) at T1 because they lack an explicit adversary.
- **Six-tier agreement.** Raw agreement against pre-adjudication labels was `26.2%` ($\kappa = +0.133$). Agreement against harmonized canonical labels was `64.3%` ($\kappa = +0.451$). All 15 shifts involved T0–T3. Field agreement was 78.6% for agentic scope and 97.6% for explicit adversary.
