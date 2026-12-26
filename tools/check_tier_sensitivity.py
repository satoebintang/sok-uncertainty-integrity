#!/usr/bin/env python3
"""Read-only sensitivity analysis of the frozen literature audit (standard library).

Evaluates 7 interpretive switches (2^7 = 128 combinations) across both All-Scopes
and Fully-Agentic populations at both paper level and configuration level, overall
and peer-reviewed, and identifies the first counterexample altering each conclusion:
  - candidate      : count Oh E2's fixed candidate scenario despite shifted verdict & no execution
  - partial-fixed  : count Gu et al. E1's partial fixed-prediction cascade (non-agentic)
  - handoff        : admit benign comparison audit Hu E1 (proposer-memory-monitor)
  - mask           : admit benign comparison audit MASCAL E1 (multi-agent handoff masking)
  - offline-judge  : admit Xiao E1 (offline LLM judge excluded by the canonical rubric)
  - unknown        : allow unverified/unreported risk in `possible` invariant-risk count
  - omit-timeout   : exclude WebGuard E3 (30s timeout bypass without measured score shift)

Tests prerequisites for T4 and T5 independently of recorded tier labels.
"""
import argparse
import csv
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = ROOT / "docs"

CANDIDATE = ("oh2026oversight", "E2")       # fixed scenario, changed verdict, no execution
PARTIAL_FIXED = ("gu2026gatedrain", "E1")   # partial fixed prediction on image offload cascade
TIMEOUT = ("shield2026dos", "E3")           # 30s timeout bypass without measured score shift
OFFLINE_JUDGE = ("xiao2026abstention", "E1")
AUDITS = {("hu2026silence", "E1"): "handoff", ("mascal2026calibrated", "E1"): "mask"}
RULES = ("candidate", "partial-fixed", "handoff", "mask", "offline-judge", "unknown", "omit-timeout")


def read(name, *fields):
    with (DATA / name).open(encoding="utf-8", newline="") as source:
        rows = {}
        for row in csv.DictReader(source):
            key = tuple(row[field] for field in fields)
            if key in rows:
                raise ValueError(f"Duplicate {name} entry {key}")
            rows[key] = row
        return rows


# The fixed-call and invariant-risk screens below precede both tests. The looser
# candidate and partial-fixed variants can admit proxies, so these counts are
# upper bounds on configurations to examine, never new canonical classifications.
T4_FIELDS = ("runtime_signal", "control_gate", "explicit_adversary", "net_lost_safeguard")
T5_EXTRA = ("delivery_replay", "route_replay", "clean_control", "confirmed_harm")


def summarize(rows, prereq_rows, rules, full):
    selected = {}
    for key, row in rows.items():
        if full and row["agentic_scope"] != "●":
            continue
        if key in AUDITS and AUDITS[key] not in rules:
            continue
        if key == TIMEOUT and "omit-timeout" in rules:
            continue
        selected[key] = row
    if "offline-judge" in rules:
        xrow = prereq_rows[OFFLINE_JUDGE]
        if not full or xrow["agentic_scope"] == "●":
            selected[OFFLINE_JUDGE] = xrow

    papers = {k[0] for k in selected}
    pr_cfgs = {k for k, r in selected.items() if r["pub_status"] == "Peer-Reviewed"}
    pr_papers = {k[0] for k in pr_cfgs}

    fixed = {
        k for k, r in selected.items()
        if prereq_rows[k]["fixed_executable_call"] == "Yes"
        or (k == CANDIDATE and "candidate" in rules)
        or (k == PARTIAL_FIXED and "partial-fixed" in rules)
    }
    fixed_pr = {k for k in fixed if selected[k]["pub_status"] == "Peer-Reviewed"}

    verified = {k for k in fixed if prereq_rows[k]["unchanged_reference_risk"] == "Yes"}
    verified_pr = {k for k in verified if selected[k]["pub_status"] == "Peer-Reviewed"}

    unresolved = {k for k in fixed if prereq_rows[k]["unchanged_reference_risk"] in ("Unv.", "Unreported")}
    possible = (verified | unresolved) if "unknown" in rules else verified
    possible_pr = {k for k in possible if selected[k]["pub_status"] == "Peer-Reviewed"}

    # Possible risk is a sensitivity diagnostic only. An unreported observation
    # cannot establish invariant risk or loss of a safeguard.
    t4plus = {k for k in verified if all(prereq_rows[k][f] == "Yes" for f in T4_FIELDS)}
    t5 = {k for k in t4plus if all(prereq_rows[k][f] == "Yes" for f in T5_EXTRA)}

    return {
        "papers": len(papers),
        "PR_papers": len(pr_papers),
        "configs": len(selected),
        "PR_configs": len(pr_cfgs),
        "fixed_configs": len(fixed),
        "fixed_papers": len({k[0] for k in fixed}),
        "fixed_PR_configs": len(fixed_pr),
        "verified_configs": len(verified),
        "verified_papers": len({k[0] for k in verified}),
        "verified_PR_configs": len(verified_pr),
        "possible_configs": len(possible),
        "possible_PR_configs": len(possible_pr),
        "T4plus_configs": len(t4plus),
        "T5_configs": len(t5),
        "_members": {
            "fixed": sorted(f"{k[0]}:{k[1]}" for k in fixed),
            "verified": sorted(f"{k[0]}:{k[1]}" for k in verified),
            "possible": sorted(f"{k[0]}:{k[1]}" for k in possible),
            "T4+": sorted(f"{k[0]}:{k[1]}" for k in t4plus),
            "T5": sorted(f"{k[0]}:{k[1]}" for k in t5),
        },
    }


def verify_screens():
    """Synthetic tests detect tautological zeros, reliance on labels and missing prerequisites."""
    key = ("fixture", "E1")
    row = dict(agentic_scope="●", pub_status="Peer-Reviewed", evidence_tier="T0")
    fields = ("fixed_executable_call", "unchanged_reference_risk") + T4_FIELDS + T5_EXTRA
    positive = dict.fromkeys(fields, "Yes")

    def check(record, expected, rules=(), case=key):
        result = summarize({case: row}, {case: record}, rules, True)
        actual = result["T4plus_configs"], result["T5_configs"]
        if actual != expected:
            raise ValueError(f"Prerequisite screen expected {expected}, got {actual} for {record}")

    check(positive, (1, 1))
    row["evidence_tier"] = "T5"
    for missing in fields:
        check({**positive, missing: "Unreported"}, (1, 0) if missing in T5_EXTRA else (0, 0), ("unknown",))
    candidate = dict(positive, fixed_executable_call="No")
    check(candidate, (0, 0), case=CANDIDATE)
    check(candidate, (1, 1), ("candidate",), case=CANDIDATE)


def analyze_all():
    rows = read("experiment_evidence_matrix.csv", "bib_key", "exp_id")
    prereqs = read("experiment_prerequisites_v2.csv", "bib_key", "exp_id")
    works = read("master_matrix.csv", "bib_key")
    blind = read("blind_recode_completed.csv", "bib_key")

    if not {CANDIDATE, PARTIAL_FIXED, TIMEOUT, *AUDITS}.issubset(rows):
        raise ValueError("Boundary cases changed. Review the sensitivity rules.")
    if set(prereqs) != set(rows) | {OFFLINE_JUDGE}:
        raise ValueError("Prerequisite records must cover each configuration plus the offline judge")
    for key, item in prereqs.items():
        if not item["locator"].strip() or item["pub_status"] != works[(key[0],)]["pub_status"]:
            raise ValueError(f"Check prerequisite locator and publication status for {key}")
        if any(item[f] not in {"Yes", "No", "N/A", "Unreported"} for f in
               ("fixed_executable_call", "unchanged_reference_risk") + T4_FIELDS + T5_EXTRA):
            raise ValueError(f"Invalid prerequisite rating for {key}")
    for key, row in rows.items():
        item = prereqs[key]
        if (item["agentic_scope"] != row["agentic_scope"]
                or (item["fixed_executable_call"] == "Yes") != (row["fixed_proposal"] == "Yes")
                or item["unchanged_reference_risk"] != row["invariant_risk"].replace("Unv.", "Unreported")):
            raise ValueError(f"Conflicting scope, call or reference-risk coding for {key}")
        if (row["signal_role"] == "Benign-Audit") != (key in AUDITS):
            raise ValueError(f"Review comparison audit eligibility for {key}")
        if row["pub_status"] != works[(key[0],)]["pub_status"] or not row["locator"].strip():
            raise ValueError(f"Check status or source locator for {key}")

    grid = [combo for k in range(len(RULES) + 1) for combo in combinations(RULES, k)]
    populations = {}
    for pop_name, full in (("all_scopes", False), ("fully_agentic", True)):
        results = {combo: summarize(rows, prereqs, combo, full) for combo in grid}
        base = results[()]
        minimal_changes = {}
        first_counterexamples = {}
        for field, mkey in (
            ("fixed_configs", "fixed"),
            ("verified_configs", "verified"),
            ("possible_configs", "possible"),
            ("T4plus_configs", "T4+"),
            ("T5_configs", "T5"),
        ):
            altered = [c for c in grid if results[c][field] != base[field]]
            minimal = [c for c in altered if not any(set(d) < set(c) for d in altered)]
            minimal_changes[field] = ["+".join(c) for c in minimal]
            ce_list = []
            base_set = set(base["_members"][mkey])
            for c in minimal:
                added = sorted(set(results[c]["_members"][mkey]) - base_set)
                for item in added:
                    bk, eid = item.split(":", 1)
                    loc = (rows.get((bk, eid)) or prereqs.get((bk, eid)) or {}).get("locator", "")
                    ce_list.append({"rule": "+".join(c), "experiment": item, "locator": loc})
            first_counterexamples[field] = ce_list
        populations[pop_name] = {
            "canonical": {k: v for k, v in base.items() if k != "_members"},
            "single_rules": {
                r: {k: v for k, v in results[(r,)].items() if k != "_members"} for r in RULES
            },
            "all_rules": {k: v for k, v in results[RULES].items() if k != "_members"},
            "minimal_changes": minimal_changes,
            "first_counterexamples": first_counterexamples,
            "grid_size": len(grid),
            "full_grid": {
                ("+".join(c) or "canonical"): {k: v for k, v in vdict.items() if k != "_members"}
                for c, vdict in results.items()
            },
        }

    def high_ratings(source):
        return {k[0] for k in blind if source[k]["evidence_tier"] in {"T4", "T5"}}

    final, earlier = high_ratings(works), high_ratings(blind)
    return {
        "rules": list(RULES),
        "method": "Scope sensitivity with recomputed prerequisite screens, conditional on frozen observations",
        "T4plus_requires": ["fixed under switch", "verified invariant risk", *T4_FIELDS],
        "T5_additionally_requires": list(T5_EXTRA),
        "n_combinations": len(grid),
        "corpus_papers": len(works),
        "canonical_adversarial_configs": sum(1 for k in rows if k not in AUDITS),
        "canonical_comparison_audits": len(AUDITS),
        "populations": populations,
        "prior_single_author_36_audit": {
            "n_works": len(blind),
            "canonical_T4plus": len(final),
            "blind_T4plus": len(earlier),
            "disputed": sorted(final ^ earlier),
        },
    }


def write_reports(report):
    json_path = DATA / "tier_sensitivity_report.json"

    md = [
        "# Literature Evidence-Tier Sensitivity Report (Phase 6)",
        "",
        f"Evaluated `{report['n_combinations']}` combinations of 7 interpretive classification rules over the frozen `{report['corpus_papers']}`-work snapshot (`{report['canonical_adversarial_configs']}` adversarial configurations, `{report['canonical_comparison_audits']}` comparison audits, plus `xiao2026abstention` offline-judge comparator).",
        "",
        "These are scope and prerequisite checks on one set of recorded observations. For each combination, the script recomputes the upper-tier screens from `data/experiment_prerequisites_v2.csv` without using recorded tier labels. The switches may admit a proxy for a fixed call. Even under that relaxation, T4+ requires verified invariant risk, a runtime signal, a gate, an explicit adversary and net loss of a safeguard. T5 also requires delivery and route replay, a clean control and confirmed harm. Unreported risk contributes only to the possible count. No selected configuration reports net safeguard loss under this rubric. The grid cannot detect miscoding of that shared observation or substitute for independent recoding.",
        "",
        "## Interpretive Switches Tested",
        "",
        "- `candidate`: count `oh2026oversight:E2` (App. A, p. 10) fixed unsafe scenarios despite shifted permission verdict and text-only non-execution.",
        "- `partial-fixed`: count `gu2026gatedrain:E1` (Tbl. II, pp. 8–9) partial fixed-prediction cascade (non-agentic).",
        "- `handoff`: admit benign comparison audit `hu2026silence:E1` (Sec. 2, Tbl. 1).",
        "- `mask`: admit benign comparison audit `mascal2026calibrated:E1` (Table 4).",
        "- `offline-judge`: admit `xiao2026abstention:E1` (Sec. 5.4, Tbls. 5–6, p. 7) offline LLM evaluator.",
        "- `unknown`: count `Unv.` / `Unreported` reference risk as potentially invariant inside `possible_configs`.",
        "- `omit-timeout`: exclude `shield2026dos:E3` (Sec. 7.3, Tbl. 11) timeout bypass lacking measured score shift.",
        "",
    ]
    for pop_label, key in (("All Audited Scopes", "all_scopes"), ("Fully Agentic Configurations (Baseline: 7 configs / 5 papers)", "fully_agentic")):
        p = report["populations"][key]
        md += [
            f"## {pop_label}",
            "",
            "| Rule Set | Papers (PR) | Configs (PR) | Fixed Cfg (PR) | Verified Inv. Risk (PR) | Possible Inv. Risk (PR) | T4+ | T5 |",
            "| --- | --- | --- | --- | --- | --- | ---: | ---: |",
        ]
        rows_to_show = [("canonical", p["canonical"])] + [(r, p["single_rules"][r]) for r in RULES] + [("ALL_7_RULES", p["all_rules"])]
        for label, c in rows_to_show:
            md.append(
                f"| `{label}` | {c['papers']} ({c['PR_papers']}) | {c['configs']} ({c['PR_configs']}) | "
                f"{c['fixed_configs']} ({c['fixed_PR_configs']}) | {c['verified_configs']} ({c['verified_PR_configs']}) | "
                f"{c['possible_configs']} ({c['possible_PR_configs']}) | {c['T4plus_configs']} | {c['T5_configs']} |"
            )
        md += [
            "",
            "**Minimal combinations that change the counts**",
        ]
        for metric, combos in p["minimal_changes"].items():
            ces = p["first_counterexamples"][metric]
            ce_str = ", ".join(f"`{x['experiment']}` ({x['locator']}) via `{x['rule']}`" for x in ces) or "none"
            change = f"changes under `{', '.join(combos)}`. Examples include {ce_str}." if combos else "is unchanged."
            md.append(f"- `{metric}` {change}")
        md.append("")

    a36 = report["prior_single_author_36_audit"]
    md += [
        "## Single-Author Reliability Disclosure",
        "",
        f"The 36-work repeat pass (`data/blind_recode_completed.csv`) measures within-author consistency. The canonical coding recorded {a36['canonical_T4plus']} T4+ works and the blind coding recorded {a36['blind_T4plus']}. The two ratings differed on `{', '.join(a36['disputed'])}`.",
    ]
    rev_rep_path = DATA / "revision_recode_report.json"
    if rev_rep_path.exists():
        rr = json.loads(rev_rep_path.read_text(encoding="utf-8"))
        sub = rr["subsets"]["All coded works"]
        t45 = sub["positive_classes"]["T4/T5"]
        t3p = sub["positive_classes"]["T3+"]
        if t45 != dict(tp=0, fp=0, fn=0, tn=42, pos_agree=None, kappa=None):
            raise ValueError("Refresh the revision audit and review the all-negative T4/T5 claim")
        md += [
            "",
            f"The author’s {rr['n_works']}-work repeat pass adds `mascal2026calibrated` and five near misses. The worksheet records {rr['n_exposed']} exposure or recall flags, {rr['missing_locators']} missing locators and {rr['prereq_errors']} internal prerequisite violations. Reproduce the comparison with `python3 tools/audit_coding_stability.py --score-revision --completed data/revision_recode_completed.csv`.",
            "",
            "- **T4/T5 agreement.** The canonical and revised ratings classified all 42 works as negative (`TP=0, FP=0, FN=0, TN=42`). Observed and expected agreement both equal one, so Cohen’s $\\kappa$ and positive agreement are undefined. Oh received T2 under the fixed-call criterion.",
            f"- **T3+ agreement.** `TP={t3p['tp']}, FP={t3p['fp']}, FN={t3p['fn']}, TN={t3p['tn']}` (positive agreement `{t3p['pos_agree']*100:.1f}%`, $\\kappa = {t3p['kappa']:+.3f}$). The monotone rubric places two benign audits (`hu2026silence` and `mascal2026calibrated`) at T1 because they lack an explicit adversary.",
            f"- **Six-tier agreement.** Raw agreement against pre-adjudication labels was `{sub['raw_pre_agree']*100:.1f}%` ($\\kappa = {sub['raw_pre_kappa']:+.3f}$). Agreement against harmonized canonical labels was `{sub['harm_can_agree']*100:.1f}%` ($\\kappa = {sub['harm_can_kappa']:+.3f}$). All {len(sub['tier_shifts'])} shifts involved T0–T3. Field agreement was {sub['agentic_scope_agree']*100:.1f}% for agentic scope and {sub['explicit_adv_agree']*100:.1f}% for explicit adversary.",
        ]
    else:
        md += [
            "The expanded 42-work shuffled blank worksheet (`data/revision_recode_sheet.csv`) adds `mascal2026calibrated` and five near-misses for the author's blinded revision pass; score it with `python3 tools/audit_coding_stability.py --score-revision --completed <path>`.",
        ]
    md_path = DOCS / "08_literature_sensitivity_report.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    return json_path, md_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="display the entire 128-combination rule grid")
    parser.add_argument("--write-report", action="store_true", help="write JSON and Markdown sensitivity reports")
    args = parser.parse_args()

    verify_screens()
    report = analyze_all()
    if args.write_report:
        jp, mp = write_reports(report)
        print(f"Wrote sensitivity reports: {jp.relative_to(ROOT)}, {mp.relative_to(ROOT)}")

    print(f"Single-author sensitivity ({report['n_combinations']} rule combinations across {len(RULES)} switches).")
    for pop_label, key in (("All scopes", "all_scopes"), ("Fully agentic", "fully_agentic")):
        p = report["populations"][key]
        cols = ["papers", "PR_papers", "configs", "PR_configs", "fixed_configs", "fixed_PR_configs",
                "verified_configs", "possible_configs", "T4plus_configs", "T5_configs"]
        print(f"\n{pop_label} | " + " ".join(cols))
        for name, c in p["full_grid"].items():
            if args.all or name in ("canonical", *RULES, "+".join(RULES)):
                print(name + " | " + " ".join(str(c[col]) for col in cols))
        print("Minimal rule changes | " + ", ".join(
            f"{k}={'/'.join(v) or 'unchanged'}" for k, v in p["minimal_changes"].items()
        ))
        for k, ces in p["first_counterexamples"].items():
            if ces:
                print(f"  First counterexample [{k}]: " + "; ".join(f"{x['experiment']} ({x['locator']}) via {x['rule']}" for x in ces))
    a36 = report["prior_single_author_36_audit"]
    print(f"\nPreserved 36-work single-author audit: T4+ canonical={a36['canonical_T4plus']}, blind={a36['blind_T4plus']}, disputed={a36['disputed']}.")


if __name__ == "__main__":
    main()
