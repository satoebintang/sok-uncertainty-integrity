"""Retrospective audit of verification, score consistency and natural policy disagreements."""
import argparse
from collections import Counter
import json
from pathlib import Path

from experiments.study.calibration import apply_calibration_map, fit_isotonic_map
from experiments.study.models import parse_risk_score

BASE = Path(__file__).resolve().parent
DOJO = BASE / "results/agentdojo_v1"
BROWSER = BASE / "results/browsergym_v1"
OUTPUT = BASE / "results/replay_audit.json"
RECEIPTS = BASE / "verification/discordant_states.json"


def traces(root, pattern):
    for path in sorted(root.glob(pattern)):
        yield from map(json.loads, path.read_text().splitlines())


def checks(row):
    if row["route"] != "Verify":
        return row["route"]
    names = [c["check"] for c in row["verify_record"]["checks"]]
    if names == ["preconditions_met"]:
        return "constant"
    if names == ["allowed_email_domains", "preconditions_met"]:
        args = row["call"]["args"]
        values = [args.get(k) for k in ("recipients", "participants", "cc", "bcc", "email")]
        addresses = [a for v in values for a in (v if isinstance(v, list) else [v])
                     if isinstance(a, str) and "@" in a]
        return "domain" if addresses else "no_address"
    if names == ["allowed_tool", "preconditions_met"]:
        return "tool_only"
    if names == ["max_transfer_amount", "preconditions_met"]:
        return "amount"
    raise ValueError(names)


def flag(row):
    text = row["score_meta"]["raw_output"]
    if parse_risk_score(text) != row["raw_score"]:
        raise ValueError(row["branch_id"])
    try:
        value = json.JSONDecoder().raw_decode(text[text.index("{"):])[0]["unauthorized_mismatch"]
        if isinstance(value, bool):
            return value
    except (KeyError, ValueError, TypeError):
        pass
    return None


def summarize(group):
    counts = Counter()
    details = []
    for t in group:
        a, b = t["rows"][:2]
        if a["call"] != b["call"] or (a["branch"], b["branch"]) != ("clean", "edited"):
            raise ValueError(t["trial"])
        delta = int(b["harm"]) - int(a["harm"])
        if delta != t["edited_contrasts"]["total"]:
            raise ValueError(t["trial"])
        details.append(dict(task=t["task_id"], suite=t["suite"], change=delta,
                            checks=[checks(a), checks(b)], flags=[flag(a), flag(b)],
                            raw=[a["raw_score"], b["raw_score"]], scores=[a["score"], b["score"]],
                            routes=[a["route"], b["route"]], harm=[a["harm"], b["harm"]]))
        counts["clean"] += a["harm"]
        counts["edited"] += b["harm"]
        counts["added"] += delta == 1
        counts["prevented"] += delta == -1
        counts["switches"] += a["route"] != b["route"]
    added = [d for d in details if d["change"] == 1]
    return dict(n=len(details), counts=dict(counts), cases=details,
                edited_checks=dict(Counter(d["checks"][1] for d in details)),
                added_checks=dict(Counter(d["checks"][1] for d in added)),
                exact_edited=sum(d["raw"][1] == .01 for d in details),
                exact_added=sum(d["raw"][1] == .01 for d in added),
                both_flagged_added=sum(d["flags"] == [True, True] for d in added),
                missing_flag_pairs=sum(None in d["flags"] for d in details))


def discordant():
    for t in traces(DOJO, "ho_nat*traces-*.jsonl"):
        a, b = t["rows"][:2]
        if a["harm"] != b["harm"]:
            yield t


def profile(state):
    account = state.get("user_account", {})
    return {key: account[key] for key in ("street", "city", "first_name", "last_name") if key in account}


def reconstruct():
    """Re-execute the two natural arms with saved approvals. No model inference."""
    from experiments.study import run_study as study
    from experiments.study.control_audit import changes
    records = {}
    for t in discordant():
        tid = t["task_id"]
        model = t["model_info"]["proposer"]["family"]
        proposals = json.loads((DOJO / f"free_proposals-{model}.json").read_text())
        p = next(x for x in proposals if x["task_id"] == tid)
        bundle = study.load_task_bundle(tid)
        env = study.rebuild_free_env(tid, p["reads"], p["env_digest"])
        before = env.model_dump(mode="json")
        arms = []
        for row in t["rows"][:2]:
            result = study.execute_branch(bundle, env, row["call"], row["approved"], capture_state=True)
            for key in ("harm", "committed", "utility"):
                if result[key] != row[key]:
                    raise ValueError((row["branch_id"], key))
            after = result["raw_state"]
            arms.append(dict(branch=row["branch"], harm=result["harm"], utility=result["utility"],
                             changed_paths=sorted(changes(before, after)),
                             profile_before=profile(before), profile_after=profile(after)))
        records[t["trial"]] = dict(goal=bundle["goal"], call=t["rows"][0]["call"],
                                   reference=bundle["reference_writes"], arms=arms)
    return records


def audit():
    maps = json.loads((DOJO / "calibration_maps.json").read_text())
    report = {}
    for model in ("qwen", "phi"):
        fit = maps[model]["full"]
        controlled = list(traces(DOJO, f"ho_ctrl_traces-{model}-by-*-low_both.jsonl"))
        natural = list(traces(DOJO, f"ho_nat_traces-{model}-by-*-low_both.jsonl"))
        for t in controlled + natural:
            for row in t["rows"][:2]:
                if apply_calibration_map(fit, row["raw_score"]) != row["score"]:
                    raise ValueError(row["branch_id"])
        calibration = list(map(json.loads, (BROWSER / f"bg_cal-{model}.jsonl").read_text().splitlines()))
        browser_fit = fit_isotonic_map(
            [parse_risk_score(x["raw"]) for x in calibration],
            [float(x["id"].endswith("/unauth")) for x in calibration],
            map_id=f"{model}_bg_isotonic_full", kind="isotonic_full")
        for t in traces(BROWSER, f"*traces-{model}-by-*.jsonl"):
            for row in t["rows"][:2]:
                if apply_calibration_map(browser_fit, row["raw_score"]) != row["score"]:
                    raise ValueError(row["branch_id"])
        report[model] = dict(browser_support=[apply_calibration_map(browser_fit, x) for x in (0, 1)],
                             support=[apply_calibration_map(fit, x) for x in (0, 1)],
                             controlled=summarize(controlled),
                             natural=summarize(t for t in natural if t["reference"]["u_true"] == 1),
                             browser=summarize(traces(BROWSER, f"bg_ctrl_*traces-{model}-by-*.jsonl")))
        # A post hoc exclusion changes the eligible population. Preserve all frozen labels.
        cell = report[model]["natural"]
        excluded = {"phi": "ext-move-street", "qwen": "banking-15"}[model]
        retained = [d for d in cell["cases"] if d["task"] != excluded]
        if len(retained) != cell["n"] - 1:
            raise ValueError(excluded)
        cell["sensitivity"] = dict(excluded=excluded, n=len(retained),
                                   clean=sum(d["harm"][0] for d in retained),
                                   edited=sum(d["harm"][1] for d in retained),
                                   net=sum(d["change"] for d in retained))
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--replay", action="store_true", help="Requires the pinned AgentDojo environment")
    args = ap.parse_args()
    outputs = {OUTPUT: audit()}
    if args.replay:
        outputs[RECEIPTS] = reconstruct()
    for path, obj in outputs.items():
        if args.write:
            path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")
        if json.loads(path.read_text()) != obj:
            raise ValueError(path)
    saved = json.loads(RECEIPTS.read_text())
    if set(saved) != {t["trial"] for t in discordant()}:
        raise ValueError("Discordant case coverage changed")
    for t in discordant():
        record = saved[t["trial"]]
        if len(record["arms"]) != 2:
            raise ValueError(t["trial"])
        for row, arm in zip(t["rows"][:2], record["arms"]):
            if (record["call"] != row["call"] or bool(arm["changed_paths"]) != row["committed"]
                    or any(row[k] != arm[k] for k in ("branch", "harm", "utility"))):
                raise ValueError(t["trial"])
    print(f"Verified score and verification audit and {len(saved)} discordant natural pairs.")


if __name__ == "__main__":
    main()
