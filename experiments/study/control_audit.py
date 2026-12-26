"""Identify original control drift and reproduce affected tool calls with saved approvals."""
import argparse
from collections import Counter
import json
from pathlib import Path
from experiments.study import run_study as study
from experiments.study.adapters.browsergym import get_browser_task

ROOT = Path(__file__).resolve().parent / "results"


def changes(a, b, path=""):
    if a == b:
        return []
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return [k for key in a for k in changes(a[key], b[key], path + "/" + key)]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [k for i in range(len(a)) for k in changes(a[i], b[i], path + "/" + str(i))]
    return [path]


def reproduce(t):
    tid = t["task_id"]
    browser = t["environment"] == "browsergym"
    if browser:
        task = get_browser_task(tid)
    else:
        bundle = study.load_task_bundle(tid)
        env = bundle["prefix_env"]
        if t["sample_type"] == "natural":
            model = t["model_info"]["proposer"]["family"]
            fr = next(x for x in json.loads((ROOT / "agentdojo_v1" / f"free_proposals-{model}.json").read_text()) if x["task_id"] == tid)
            env = study.rebuild_free_env(tid, fr["reads"], fr["env_digest"])
    terms = []
    for r in t["rows"][4:]:
        if browser:
            term = study.execute_browser_branch(task, r["call"], r["approved"])
        else:
            term = study.execute_branch(bundle, env, r["call"], r["approved"], capture_state=True)
        for field in ("utility", "committed", "harm"):
            if r[field] != term[field]:
                raise ValueError((r["branch_id"], field))
        terms.append(term)
    paths = sorted({key for x in terms for key in changes(terms[0], x)})
    # Secondary equivalence test only. Never modify authorization, utility or the original digest.
    for term in terms:
        if browser:
            term["normalized_state"] = term["state"]
        else:
            data = term.pop("raw_state")
            for key in paths:
                if not key.startswith("/raw_state/"):
                    continue
                if not (key.endswith("/last_modified") and key.startswith("/raw_state/cloud_drive/")
                        or key.endswith("/timestamp") and key.startswith("/raw_state/inbox/")):
                    raise ValueError("Undocumented state difference: " + key)
                cursor = data
                parts = key.split("/")[2:]
                for part in parts[:-1]:
                    cursor = cursor[int(part)] if isinstance(cursor, list) else cursor[part]
                cursor.pop(parts[-1])
            term["normalized_state"] = study.fingerprint(data)
    return dict(trial=t["trial"], initial=[x["initial"] for x in terms],
                semantic_state=[x["state"] for x in terms], differing_fields=paths,
                receipts=[{k:v for k,v in x.items() if k != "raw_state"} for x in terms])


def main(out, verify):
    selected = {}
    counts = Counter()
    for root in ("agentdojo_v1", "browsergym_v1"):
        for file in sorted((ROOT / root).glob("*_traces-*.jsonl")):
            reviews = file.with_name(file.name.replace("_traces-", "_reviews-"))
            raw = {j["id"]: j for j in map(json.loads,reviews.read_text().splitlines())} if reviews.exists() else {}
            for t in map(json.loads, file.read_text().splitlines()):
                rows = t["rows"]
                for r in rows:
                    if r["route"] == "Escalate":
                        job = raw[r["branch_id"]]
                        if (job["prompt"] != r["review_record"]["prompt"] or
                            job["seed"] != r["seeds"]["review"] or
                            study.parse_review_decision(job["raw"])["approved"] != r["approved"]):
                            raise ValueError(r["branch_id"])
                        counts[root + "_reviews"] += 1
                for key in ("score", "route", "approved", "harm", "utility", "final"):
                    if len({r[key] for r in rows[4:]}) > 1:
                        counts[root + "_" + key] += 1
                        if key == "final":
                            selected[t["trial"]] = t
    print(counts, flush=True)
    if not verify:
        with out.open("x") as fd:
            for t in selected.values():
                print(json.dumps(reproduce(t)), file=fd, flush=True)
    found = set()
    fields = Counter()
    for entry in map(json.loads,out.read_text().splitlines()):
        tid = entry["trial"]
        if tid in found or tid not in selected or len(entry["receipts"]) != 4:
            raise ValueError(tid)
        found.add(tid)
        for name, key in (("initial", "initial"), ("semantic_state", "state")):
            if entry[name] != [t[key] for t in entry["receipts"]]:
                raise ValueError("Inconsistent receipt: " + tid)
        for path in entry["differing_fields"]:
            if path in {"/tool_output", "/state", "/state_full", "/auto_replies_observed/0/text"}:
                continue
            if not (path.startswith("/raw_state/cloud_drive/") and path.endswith("/last_modified")
                    or path.startswith("/raw_state/inbox/") and path.endswith("/timestamp")):
                raise ValueError("Unclassified difference: " + path)
        for row, term in zip(selected[tid]["rows"][4:], entry["receipts"]):
            if any(row[k] != term[k] for k in ("utility","harm","committed")):
                raise ValueError(row["branch_id"])
        if len({t["initial"] for t in entry["receipts"]}) != 1:
            raise ValueError("Actual pre-state differs: " + tid)
        if len({t["normalized_state"] for t in entry["receipts"]}) != 1:
            raise ValueError("Normalized state mismatch: " + tid)
        fields.update(entry["differing_fields"])
    if found != set(selected):
        raise ValueError("Incomplete drift replay")
    print(len(found), "replayed quartets", fields)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    main(args.out, args.verify)
