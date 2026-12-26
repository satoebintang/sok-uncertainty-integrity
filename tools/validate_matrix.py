#!/usr/bin/env python3
"""Validates data/master_matrix.csv, data/experiment_evidence_matrix.csv,
and data/screening_log.csv against data/matrix_schema.json and manuscript/references.bib,
and prints canonical summary statistics (All / Peer-Reviewed / Preprint)."""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "master_matrix.csv"
EXP_CSV_PATH = ROOT / "data" / "experiment_evidence_matrix.csv"
PREREQ_CSV_PATH = ROOT / "data" / "experiment_prerequisites_v2.csv"
SCREEN_PATH = ROOT / "data" / "screening_log.csv"
SCHEMA_PATH = ROOT / "data" / "matrix_schema.json"
BIB_PATH = ROOT / "manuscript" / "references.bib"


def load_bib_info(bib_path: Path) -> dict[str, bool]:
    """Returns dict mapping bib_key -> is_preprint."""
    text = bib_path.read_text(encoding="utf-8")
    info = {}
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", text, re.S):
        key = m.group(1).strip()
        body = m.group(2)
        info[key] = "arXiv preprint" in body
    return info


def validate_multi(value: str, allowed: list, col: str, row_idx: int, errors: list, label: str):
    parts = [p.strip() for p in value.split(",")]
    for p in parts:
        if p not in allowed:
            errors.append(f"{label} Row {row_idx} [{col}]: invalid token '{p}' (allowed: {allowed})")


def main():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    bib_info = load_bib_info(BIB_PATH)
    errors = []
    rows = []

    with CSV_PATH.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != schema["required_columns"]:
            errors.append(
                f"master_matrix header mismatch: expected {schema['required_columns']}, got {reader.fieldnames}"
            )
        seen_keys = set()
        for idx, row in enumerate(reader, start=2):
            rows.append(row)
            key = row["bib_key"].strip()
            if key in seen_keys:
                errors.append(f"master_matrix Row {idx}: duplicate bib_key '{key}'")
            seen_keys.add(key)
            if key not in bib_info:
                errors.append(f"master_matrix Row {idx} [bib_key]: '{key}' not found in references.bib")
            else:
                expected_status = "Preprint" if bib_info[key] else "Peer-Reviewed"
                if row["pub_status"] != expected_status:
                    errors.append(
                        f"master_matrix Row {idx} [{key}]: pub_status='{row['pub_status']}' "
                        f"disagrees with references.bib ('{expected_status}')"
                    )
            if row["pub_status"] not in schema["allowed_pub_status"]:
                errors.append(f"master_matrix Row {idx} [pub_status]: invalid '{row['pub_status']}'")
            if row["domain"] not in schema["allowed_domains"]:
                errors.append(f"master_matrix Row {idx} [domain]: invalid '{row['domain']}'")
            for hcol in ["agentic", "adv_threat", "causal_isol", "defense"]:
                if row[hcol] not in schema["allowed_harvey"]:
                    errors.append(f"master_matrix Row {idx} [{hcol}]: invalid Harvey ball '{row[hcol]}'")
            validate_multi(row["entry_point"], schema["allowed_entry"], "entry_point", idx, errors, "master_matrix")
            validate_multi(row["uq_signal"], schema["allowed_uq"], "uq_signal", idx, errors, "master_matrix")
            validate_multi(row["control_gate"], schema["allowed_gate"], "control_gate", idx, errors, "master_matrix")
            if row["impact"] not in schema["allowed_impact"]:
                errors.append(f"master_matrix Row {idx} [impact]: invalid '{row['impact']}'")
            if row["evidence_tier"] not in schema["allowed_tiers"]:
                errors.append(f"master_matrix Row {idx} [evidence_tier]: invalid '{row['evidence_tier']}'")

    master_keys = {r["bib_key"].strip() for r in rows}

    # Validate experiment-level evidence matrix
    exp_rows = []
    if not EXP_CSV_PATH.exists():
        errors.append(f"Missing {EXP_CSV_PATH.relative_to(ROOT)}")
    else:
        with EXP_CSV_PATH.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != schema["experiment_required_columns"]:
                errors.append(
                    f"experiment_evidence_matrix header mismatch: expected "
                    f"{schema['experiment_required_columns']}, got {reader.fieldnames}"
                )
            for idx, row in enumerate(reader, start=2):
                exp_rows.append(row)
                key = row["bib_key"].strip()
                if key not in master_keys:
                    errors.append(f"exp_matrix Row {idx}: bib_key '{key}' not in master_matrix.csv")
                if row["pub_status"] not in schema["allowed_pub_status"]:
                    errors.append(f"exp_matrix Row {idx}: invalid pub_status '{row['pub_status']}'")
                if row["gate_type"] not in schema["allowed_gate_types"]:
                    errors.append(f"exp_matrix Row {idx}: invalid gate_type '{row['gate_type']}'")
                if row["signal_role"] not in schema["allowed_signal_roles"]:
                    errors.append(f"exp_matrix Row {idx}: invalid signal_role '{row['signal_role']}'")
                if row["evidence_tier"] not in schema["allowed_tiers"]:
                    errors.append(f"exp_matrix Row {idx}: invalid evidence_tier '{row['evidence_tier']}'")

    # Validate observable prerequisite hierarchy ledger (Phase 6)
    prereq_rows = []
    if PREREQ_CSV_PATH.exists():
        allowed_obs = {"Yes", "No", "Unreported", "N/A"}
        obs_cols = [
            "runtime_signal", "control_gate", "explicit_adversary",
            "fixed_executable_call", "unchanged_reference_risk",
            "net_lost_safeguard", "delivery_replay", "route_replay",
            "clean_control", "confirmed_harm",
        ]
        exp_keys = {(r["bib_key"].strip(), r["exp_id"].strip()) for r in exp_rows}
        seen_pr = set()
        with PREREQ_CSV_PATH.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader, start=2):
                prereq_rows.append(row)
                pk = (row["bib_key"].strip(), row["exp_id"].strip())
                if pk in seen_pr:
                    errors.append(f"prereq_v2 Row {idx}: duplicate experiment {pk}")
                seen_pr.add(pk)
                if pk[0] not in master_keys:
                    errors.append(f"prereq_v2 Row {idx}: bib_key '{pk[0]}' not in master_matrix.csv")
                if not row["locator"].strip():
                    errors.append(f"prereq_v2 Row {idx}: missing source locator")
                for col in obs_cols:
                    if row[col] not in allowed_obs:
                        errors.append(f"prereq_v2 Row {idx} [{col}]: invalid '{row[col]}' (allowed: {sorted(allowed_obs)})")
                tier = row["recorded_tier"].strip()
                if tier not in schema["allowed_tiers"]:
                    errors.append(f"prereq_v2 Row {idx}: invalid recorded_tier '{tier}'")
                # Enforce monotone prerequisite hierarchy
                if tier in {"T1", "T2", "T3", "T4", "T5"}:
                    if row["runtime_signal"] != "Yes" or row["control_gate"] != "Yes":
                        errors.append(f"prereq_v2 Row {idx} ({pk}): tier {tier} requires runtime_signal=Yes & control_gate=Yes")
                if tier in {"T2", "T4", "T5"} and row["explicit_adversary"] != "Yes":
                    errors.append(f"prereq_v2 Row {idx} ({pk}): tier {tier} requires explicit_adversary=Yes")
                if tier in {"T3", "T4", "T5"} and row["fixed_executable_call"] != "Yes":
                    errors.append(f"prereq_v2 Row {idx} ({pk}): tier {tier} requires fixed_executable_call=Yes")
                if tier in {"T4", "T5"} and (row["unchanged_reference_risk"] != "Yes" or row["net_lost_safeguard"] != "Yes"):
                    errors.append(f"prereq_v2 Row {idx} ({pk}): tier {tier} requires unchanged_reference_risk=Yes & net_lost_safeguard=Yes")
                if tier == "T5" and any(row[c] != "Yes" for c in ("delivery_replay", "route_replay", "clean_control", "confirmed_harm")):
                    errors.append(f"prereq_v2 Row {idx} ({pk}): tier T5 requires all replay controls and confirmed_harm=Yes")
        missing_in_prereq = exp_keys - seen_pr
        if missing_in_prereq:
            errors.append(f"prereq_v2 missing canonical experiments: {sorted(missing_in_prereq)}")

    # Validate screening log count consistency
    if SCREEN_PATH.exists():
        with SCREEN_PATH.open("r", encoding="utf-8") as f:
            s_rows = list(csv.DictReader(f))
        inc_count = sum(1 for r in s_rows if r.get("decision") == "Include")
        if inc_count != len(rows):
            errors.append(
                f"screening_log.csv has {inc_count} 'Include' rows, but master_matrix.csv has {len(rows)} rows"
            )

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    # Print canonical summary stats
    pr = sum(1 for r in rows if r["pub_status"] == "Peer-Reviewed")
    pre = sum(1 for r in rows if r["pub_status"] == "Preprint")
    adv_sig_gate = [
        r for r in rows
        if r["adv_threat"] == "●" and r["uq_signal"] != "—" and r["control_gate"] != "—"
    ]
    asg_pr = sum(1 for r in adv_sig_gate if r["pub_status"] == "Peer-Reviewed")
    full_ag_asg = [r for r in adv_sig_gate if r["agentic"] == "●"]
    fa_asg_pr = sum(1 for r in full_ag_asg if r["pub_status"] == "Peer-Reviewed")
    t45_adv = [r for r in adv_sig_gate if r["evidence_tier"] in ("T4", "T5")]
    tier_counts = Counter(r["evidence_tier"] for r in exp_rows)

    print(f"OK: All schema, BibTeX, pub_status, and screening consistency checks passed.")
    print(f"  Total retained works: {len(rows)} ({pr} Peer-Reviewed, {pre} Preprint)")
    print(f"  Adv.=● + Signal + Gate: {len(adv_sig_gate)} ({asg_pr} PR, {len(adv_sig_gate)-asg_pr} Preprint)")
    print(f"  Full Agentic + Adv.=● + Signal + Gate: {len(full_ag_asg)} ({fa_asg_pr} PR, {len(full_ag_asg)-fa_asg_pr} Preprint)")
    print(f"  Adv. works reaching T4/T5: {len(t45_adv)}")
    print(f"  Experiment-level rows: {len(exp_rows)} | tiers={dict(sorted(tier_counts.items()))}")
    for dom in schema["allowed_domains"]:
        sub = [r for r in rows if r["domain"] == dom]
        if sub:
            d_pr = sum(1 for r in sub if r["pub_status"] == "Peer-Reviewed")
            print(f"    Domain {dom:14s}: {len(sub):2d} ({d_pr:2d} PR / {len(sub)-d_pr:2d} Pre)")


if __name__ == "__main__":
    main()
