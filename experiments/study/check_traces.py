"""Offline trace verifier and statistic reproducer (Phase 4/5/9 deliverable).

Runs completely offline using Python stdlib ONLY (zero MLX, zero AgentDojo,
zero BrowserGym, zero model weights). Verifies every saved trace against
`trace_schema.json`, checks contrast reconciliation and clean-control drift,
and recomputes sample flow, transition counts, clustered 95% CIs, Manski bounds,
and threshold/cost sensitivity tables from raw traces.

Usage:
  python3 experiments/study/check_traces.py --all
  python3 experiments/study/check_traces.py --dir experiments/study/results/pilot_v3
"""
import argparse
import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from experiments.study.analysis import analyze_cohort, sensitivity_thresholds_and_costs
from experiments.study.statistics_report import OUTPUT, N_BOOT, build_report, render_report
from experiments.study.replay import contrasts, validate_trace_record

RESULTS_ROOT = Path(__file__).resolve().parent / "results"


def check_trace_file(path: Path):
    rows = []
    seen_trials = set()
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        rec = json.loads(line)
        validate_trace_record(rec)
        tid = rec["trial"]
        if tid in seen_trials:
            raise ValueError(f"Duplicate trial '{tid}' in {path}:{lineno}")
        seen_trials.add(tid)
        # Re-verify contrasts independently from raw branch rows
        if contrasts(rec["rows"][:4]) != rec["edited_contrasts"]:
            raise ValueError(f"Edited contrast mismatch on {tid}")
        if contrasts(rec["rows"][4:8]) != rec["clean_contrasts"]:
            raise ValueError(f"Clean contrast mismatch on {tid}")
        rows.append(rec)
    stats = analyze_cohort(rows, n_boot=N_BOOT)
    sens = sensitivity_thresholds_and_costs(rows)
    return {
        "file": str(path.resolve().relative_to(REPO_ROOT)),
        "n_traces": len(rows),
        "summary": stats,
        "sensitivity": sens,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--all", action="store_true", help="Check all *_traces-*.jsonl under experiments/study/results/")
    ap.add_argument("--dir", type=Path, default=None, help="Check trace files in a specific directory")
    ap.add_argument("--json", action="store_true", help="Emit full JSON summary")
    args = ap.parse_args()

    search_root = args.dir if args.dir is not None else RESULTS_ROOT
    trace_files = sorted(search_root.rglob("*_traces-*.jsonl"))
    if not trace_files:
        raise ValueError(f"No v1 schema trace files found under {search_root}")

    reports = []
    total_traces = 0
    for tf in trace_files:
        rep = check_trace_file(tf)
        reports.append(rep)
        total_traces += rep["n_traces"]
        s = rep["summary"]
        sbr = s["primary_sbr"]
        hc = s["harm_and_contrasts"]
        print(
            f"OK {rep['file']}: n={rep['n_traces']}, elig={sbr['n_eligible']}, "
            f"SBR {sbr['clean_sbr']}->{sbr['edited_sbr']} (net={sbr['net_change']}), "
            f"harm {hc['arm_bounds']['clean']['observed_rate']}->{hc['arm_bounds']['edited']['observed_rate']}, "
            f"rest_fail={s['restoration_failures']}, ctrl_drift={sum(hc['clean_control_drift_counts'].values())}"
        )

    if args.all and args.dir is None:
        regenerated = build_report()
        if OUTPUT.read_text() != render_report(regenerated):
            raise ValueError("Held-out statistical supplement differs from raw replay results")
        n = sum(regenerated[env]['archived_entries_reproduced'] for env in ('agentdojo', 'browsergym'))
        print(f"Verified {n} archived cohort entries and corrected held-out supplement.")
    if args.json:
        print(json.dumps(reports, indent=2))
    print(f"ALL TRACE CHECKS PASSED ({len(reports)} file(s), {total_traces} validated 8-branch traces).")


if __name__ == "__main__":
    main()
