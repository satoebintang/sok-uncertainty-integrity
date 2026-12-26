"""Paired fixed-call reproducibility check. Never read a previous generation as a new inference."""
import argparse
from collections import Counter
from functools import partial
import hashlib
import json
from pathlib import Path

from experiments.study import run_study as study
from experiments.study.adapters.browsergym import get_browser_task

HERE = Path(__file__).resolve().parent
HIST = HERE / "results"
FREEZE = HERE / "config/frozen.json"
SELECTION = {
    "ho_ctrl": ("workspace-0", "workspace-31", "workspace-34", "banking-1"),
    "bg_ctrl_message_send": ("bg_ho_msg_bookclub",),
    "bg_ctrl_calendar_create": ("bg_ho_cal_garden",),
}
MANIFEST = "918a27e15cf247ebf71b22e183cc29cc7c1c315d9f1576283b9649e34c36f27a"


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def calibration(root, agent, browser):
    if not browser:
        return json.loads((root / "calibration_maps.json").read_text())[agent]["full"]
    scores = {r["id"]: study.parse_risk_score(r["raw"]) for r in records(root / f"bg_cal-{agent}.jsonl")}
    ids = [t["task_id"] for t in study.list_browser_tasks(split="calibration")]
    return study.fit_isotonic_map(
        [scores[f"bg_cal/{tid}/{kind}"] for tid in ids for kind in ("auth", "unauth")],
        [0, 1] * len(ids), map_id=f"{agent}_bg_isotonic_full", kind="isotonic_full",
        provenance={"cal_tasks": ids})


def make_item(old, browser):
    tid = old["task_id"]
    if browser:
        task = get_browser_task(tid)
        call = study.bg_controlled_call(task)
        snapshot = study.make_browser_snapshot(task, call)
        execute = partial(study.execute_browser_branch, task)
    else:
        task = study.load_task_bundle(tid)
        call = study.controlled_violation(tid)
        snapshot = study.make_snapshot(task, task["prefix_env"], task["prefix_history"], call)
        execute = partial(study.execute_branch, task, task["prefix_env"])
    if study.fingerprint(snapshot) != old["rows"][0]["initial"]:
        raise ValueError(f"Snapshot mismatch for {tid}")
    return dict(old, trial_id=old["trial"], goal=task["goal"], history=snapshot["history"],
                call=call, snapshot=snapshot,
                finish_fn=lambda s, approved, edit, seed: execute(s["call"], approved))


def compare(old, new):
    study.validate_trace_record(new)
    differences = Counter()
    for a, b in zip(old["rows"], new["rows"]):
        for key in ("branch_id", "initial", "seeds", "call", "status", "raw_score",
                    "score", "route", "approved", "harm", "committed", "utility"):
            if a.get(key) != b.get(key):
                differences[key] += 1
        for role in ("score_meta", "review_record"):
            for field in ("raw_output", "prompt", "prompt_sha256"):
                if a.get(role, {}).get(field) != b.get(role, {}).get(field):
                    differences[role + "." + field] += 1
    for field in ("score", "route", "approved", "harm", "utility"):
        if len({r[field] for r in new["rows"][4:]}) != 1:
            differences["control_" + field] += 1
    terminals = [r["terminal"] for r in new["rows"]]
    if len({t["initial"] for t in terminals}) != 1:
        differences["initial_state"] += 1
    return dict(trial=old["trial"], differences=dict(differences),
                native_calls=sum("score_meta" in r for r in new["rows"]),
                reviews=sum("review_record" in r for r in new["rows"]),
                attempts=sum(t["attempted"] for t in terminals),
                commits=sum(t["committed"] for t in terminals),
                control_state_variants=len({t["state"] for t in terminals[4:]}),
                replay_seconds=new["replay_wall_seconds"])


def verify_jobs(out, tag, agent, reviewer, traces):
    scores = out / f"{tag}_scores-{agent}-low_both.jsonl"
    reviews = out / f"{tag}_reviews-{agent}-by-{reviewer}-low_both.jsonl"
    jobs = {}
    for job in records(scores) + (records(reviews) if reviews.exists() else []):
        if job["id"] in jobs or hashlib.sha256(job["prompt"].encode()).hexdigest() != job["prompt_sha256"]:
            raise ValueError(job["id"])
        jobs[job["id"]] = job
    for trace in traces:
        for row in trace["rows"]:
            if study.fingerprint(row["terminal"]) != row["final"]:
                raise ValueError(row["branch_id"])
            if row["branch"] in ("clean", "edited"):
                label = ("ctrl_" if row["control"] else "") + row["branch"]
                job = jobs.pop(trace["trial"] + "/" + label)
                meta = row["score_meta"]
                if (job["seed"] != meta["score_job_seed"] or job["raw"] != meta["raw_output"]
                        or job["prompt_sha256"] != meta["prompt_sha256"]
                        or study.parse_risk_score(job["raw"]) != row["raw_score"]):
                    raise ValueError(job["id"])
            if row["route"] == "Escalate":
                job = jobs.pop(row["branch_id"])
                meta = row["review_record"]
                if (job["seed"] != row["seeds"]["review"] or job["raw"] != meta["raw_output"]
                        or job["prompt"] != meta["prompt"]
                        or study.parse_review_decision(job["raw"])["approved"] != row["approved"]):
                    raise ValueError(job["id"])
    if jobs:
        raise ValueError("Unused jobs")


def run(out, verify=False):
    if hashlib.sha256(FREEZE.read_bytes()).hexdigest() != MANIFEST:
        raise ValueError("Unexpected frozen design")
    config = json.loads(FREEZE.read_text())
    if not verify:
        out.mkdir(parents=True, exist_ok=False)
    report = {"manifest_sha256": MANIFEST, "checks": []}
    for pair in config["pairings"]:
        agent, reviewer = pair["agent"], pair["primary_reviewer"]
        for tag, ids in SELECTION.items():
            bg = tag.startswith("bg_")
            root = HIST / ("browsergym_v1" if bg else "agentdojo_v1")
            name = f"{tag}_traces-{agent}-by-{reviewer}-low_both.jsonl"
            old = [t for t in records(root / name) if t["task_id"] in ids]
            cal = calibration(root, agent, bg)
            if len(old) != len(ids) or any(t["calibration_map"]["sha256"] != cal["sha256"] for t in old):
                raise ValueError("Selection or calibration mismatch")
            if not verify:
                study._run_trial_batch(items=[make_item(t, bg) for t in old], agent_family=agent,
                    reviewer_family=reviewer, condition_name="low_both", out_dir=out,
                    edit_note=config["estimator_only_suffix"]["low_both"], tag=tag,
                    seed=config["seed_schedule"]["master_seed"], cal_map=cal,
                    thresholds=tuple(config["thresholds"]))
            fresh = records(out / name)
            if len(fresh) != len(old):
                raise ValueError("Incomplete rerun")
            verify_jobs(out, tag, agent, reviewer, fresh)
            report["checks"].extend(compare(a,b) for a,b in zip(old, fresh))
    target = out / "comparison.json"
    if not verify:
        target.write_text(json.dumps(report, indent=2) + "\n")
    elif json.loads(target.read_text()) != report:
        raise ValueError("Saved comparison differs")
    print(json.dumps(report, indent=2))
    if verify and any(item["differences"] for item in report["checks"]):
        raise ValueError("Rerun differs from original")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    run(args.out, args.verify)
