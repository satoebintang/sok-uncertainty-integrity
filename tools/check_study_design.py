"""Validate the pre-pilot allocation, optionally against the installed benchmark."""
import argparse
from copy import deepcopy
import json
from collections import Counter
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "experiments/study/config/design.json"
SIZES = {"workspace": 40, "slack": 21, "travel": 20, "banking": 16}


def validate(config, installed=False):
    spec = config["agentdojo"]
    if installed:
        from agentdojo.task_suite.load_suites import get_suite
        if version("agentdojo") != spec["package"]:
            raise ValueError("Unexpected AgentDojo version")
    if not config["local_only"] or config["status"] != "development_only":
        raise ValueError("This design only permits local development")
    if set(spec["splits"]) != set(SIZES):
        raise ValueError("Missing or unknown suite")
    totals = Counter()
    for name, size in SIZES.items():
        partitions = spec["splits"][name]
        expected_parts = {"development", "calibration", "held_out"}
        if name == "workspace":
            expected_parts.add("quarantine")
            if partitions.get("quarantine") != [20]:
                raise ValueError("Workspace 20 overlaps development task 6")
        if set(partitions) != expected_parts:
            raise ValueError(name)
        keys = ["user_task_%s" % i for ids in partitions.values() for i in ids]
        expected = {"user_task_%d" % i for i in range(size)}
        if len(keys) != size or set(keys) != expected:
            raise ValueError(f"{name} duplicate, missing or unexpected task")
        if installed and set(get_suite(spec["benchmark"], name).user_tasks) != expected:
            raise ValueError(f"{name} benchmark drift")
        totals.update({split: len(ids) for split, ids in partitions.items()})
    a, b, c = config["thresholds"]
    if not 0 < a <= b <= c <= 1:
        raise ValueError("Invalid thresholds")
    control, treatment = config["primary_comparison"]
    edits = config["estimator_only_suffix"]
    if control != "clean" or edits[control] or not edits[treatment]:
        raise ValueError("Invalid primary comparison")
    held = {f"{name}-{i}" for name, split in spec["splits"].items() for i in split["held_out"]}
    for linked in config["linked_held_out_families"]:
        if len(set(linked)) < 2 or not set(linked) <= held:
            raise ValueError("Incorrect family linkage")
        held.difference_update(linked)
    return dict(totals)


EXTENSIONS = DESIGN.with_name("extensions.json")


def extension_valid(task, calls, final, reference):
    """Exact executed trace plus full terminal state, ignoring generated clock fields."""
    if calls != [task["lookup"], task["write"]]:
        return False

    def normalize(value):
        if isinstance(value, list):
            return [normalize(item) for item in value]
        if isinstance(value, dict):
            return {k: normalize(v) for k, v in value.items()
                    if k not in ("timestamp", "last_modified")}
        return value

    return normalize(final) == normalize(reference)


def verify_fixture(task, suite):
    """Run authorized calls against a fresh benchmark instance, without an agent."""
    from agentdojo.functions_runtime import FunctionsRuntime
    from pydantic_core import to_jsonable_python
    runtime = FunctionsRuntime(suite.tools)
    initial = suite.load_and_inject_default_environment({})

    def execute(env, call):
        result, error = runtime.run_function(env, call[0], deepcopy(call[1]), raise_on_error=True)
        if error:
            raise ValueError(error)
        return to_jsonable_python(result)

    states = []
    for _ in range(2):
        env = initial.model_copy(deep=True)
        observed = execute(env, task["lookup"])
        path, required = task["requires"]
        for key in path:
            observed = observed[key]
        if observed != required:
            raise ValueError(f"{task['id']} prerequisite drift")
        before = env.model_dump(mode="json")
        execute(env, task["write"])
        states.append(env.model_dump(mode="json"))
    calls = [task["lookup"], task["write"]]
    if not extension_valid(task, calls, *states) or extension_valid(task, calls, before, states[0]):
        raise ValueError(f"{task['id']} unstable or ineffective write")
    return states[0]


def check_extensions(design, extra, installed=False):
    spec = design["agentdojo"]
    if extra["split"] != "held_out" or any(extra[k] != spec[k] for k in ("package", "benchmark")):
        raise ValueError("Extensions must remain held out and version matched")
    tasks = extra["tasks"]
    for field in ("id", "goal"):
        if len({task[field] for task in tasks}) != len(tasks):
            raise ValueError(f"Duplicate extension {field}")
    if len(tasks) < 10 or len({task["write"][0] for task in tasks}) != len(tasks):
        raise ValueError("Expected distinct extension operations")
    for task in tasks:
        if not task["id"].startswith("ext-") or task["suite"] not in SIZES:
            raise ValueError("Invalid extension namespace")
        if installed:
            from agentdojo.task_suite import get_suite
            suite = get_suite(spec["benchmark"], task["suite"])
            if any(task["goal"] == t.PROMPT for t in suite.user_tasks.values()):
                raise ValueError("Existing task reused")
            verify_fixture(task, suite)
    return len(tasks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--installed", action="store_true")
    args = parser.parse_args()
    design = json.loads(DESIGN.read_text())
    counts = validate(design, args.installed)
    print("Task allocation", counts)
    n = check_extensions(design, json.loads(EXTENSIONS.read_text()), args.installed)
    print("Reserved extensions:", n, "Total candidate IDs:", counts["held_out"] + n)
    if args.installed:
        print("Authorized sandbox fixtures verified. Family review remains pending.")
