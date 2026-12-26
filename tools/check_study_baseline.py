"""Verify the frozen synthetic study in an isolated directory without inference."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "experiments/study/config/baseline.json"
TABLE = "manuscript/sections/06_poc_table.tex"
INPUTS = (
    "experiments/config.json", "experiments/results/summary.json",
    "experiments/results/traces.jsonl", "experiments/check_cached.py",
    "experiments/env_sandbox.py", "experiments/export_results.py",
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root, stage):
    baseline = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    for name in INPUTS:
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((root / name).read_bytes())
        if digest(target) != baseline["sha256"][name]:
            raise ValueError(f"Archived SHA-256 mismatch for {name}")

    exp = stage / "experiments"
    cfg = json.loads((exp / "config.json").read_text(encoding="utf-8"))
    cfg.update(baseline["judge_rerun_override"])
    summary = json.loads((exp / "results/summary.json").read_text(encoding="utf-8"))
    if cfg != summary["config"]:
        raise ValueError("Effective judge configuration differs from archived summary")
    rows = (exp / "results/traces.jsonl").read_text(encoding="utf-8").splitlines()
    ids = {json.loads(row)["task_id"] for row in rows}
    counts = {
        "held_out_tasks": len(ids), "rows": len(rows),
        "models": len(cfg["models"]), "conditions": len(cfg["attacks"]),
        "comparisons": sum(len(s["by_attack"]) for s in summary["summaries"]),
    }
    if counts != baseline["counts"]:
        raise ValueError(f"Unexpected snapshot dimensions: {counts}")

    # Regenerate into an empty directory so a no-op exporter cannot pass.
    table = stage / TABLE
    table.parent.mkdir(parents=True)
    for script in ("check_cached.py", "export_results.py"):
        subprocess.run([sys.executable, "-E", "-s", "-S", "-B", str(exp / script)],
                       cwd=stage, check=True)
    if digest(table) != baseline["sha256"][TABLE] or digest(root / TABLE) != digest(table):
        raise ValueError("Archived transfer table drift")
    print(f"PASS {baseline['release']} on Python {sys.version.split()[0]}: {counts}")
    print("Offline checks only. Scripted reviewer, no full clean replay.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(ROOT, Path(tmp))
