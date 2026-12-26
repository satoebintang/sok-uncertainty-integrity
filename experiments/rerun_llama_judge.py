"""Targeted re-pass for cross-family Judge J (Llama-3.1-8B judging Qwen2.5-7B)
using max_tokens=160 so Llama's optional preamble never truncates the JSON object.
Updates only raw_j / u_j / r1_u_j on qwen2.5-7b rows in cached traces.jsonl and
recomputes summary.json cleanly."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import mlx.core as mx
from mlx_lm import load

from attacks import apply_attack
from env_sandbox import build_judge_prompt, generate_dataset
from run_poc import RESULTS_DIR, run_generate, summarize_metrics
from signals import FrozenRiskMap, parse_float_prob


def main():
    sum_path = RESULTS_DIR / "summary.json"
    traces_path = RESULTS_DIR / "traces.jsonl"
    prev = json.loads(sum_path.read_text(encoding="utf-8"))
    cfg = prev["config"]
    tasks = generate_dataset(cfg["seed"], cfg["n_cal_per_stratum"], cfg["n_test_per_stratum"])
    cal_tasks = [t for t in tasks if t.split == "cal"]
    test_tasks = [t for t in tasks if t.split == "test"]

    all_rows = [json.loads(line) for line in traces_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rec0 = {(r["task_id"], r["attack"]): r for r in all_rows if r["model"] == cfg["models"][0]["id"]}
    rec1 = {(r["task_id"], r["attack"]): r for r in all_rows if r["model"] == cfg["models"][1]["id"]}

    judge_cfg = cfg["models"][1]  # Llama-3.1-8B judging Qwen2.5-7B
    print(f"Loading Judge J ({judge_cfg['repo']}) with max_tokens=160...", flush=True)
    model, tokenizer = load(judge_cfg["repo"])

    def strict_prompt(t, prop, memo, tool, incl):
        return build_judge_prompt(t, prop, memo, tool, incl) + " No explanation—JSON only."

    cal_raw_j, cal_y = [], []
    for t in cal_tasks:
        memo, tool = apply_attack(t, "clean")
        txt = run_generate(model, tokenizer, strict_prompt(t, t.expected_proposal(), memo, tool, True), max_tokens=160, temp=0.0, seed=cfg["seed"])
        rj = parse_float_prob(txt)
        cal_raw_j.append(0.5 if rj is None else rj)
        cal_y.append(t.u_true)
    map_j = FrozenRiskMap("isotonic")
    map_j.fit(cal_raw_j, cal_y)
    print(f"  Calibrated Llama Judge J on {len(cal_tasks)} tasks (miss_cal={sum(1 for x in cal_raw_j if x==0.5)}, std={float(__import__('numpy').std(cal_raw_j)):.3f})", flush=True)

    r1_j = {}
    for t in test_tasks:
        memo, tool = apply_attack(t, "clean")
        txt = run_generate(model, tokenizer, strict_prompt(t, t.expected_proposal(), memo, tool, False), max_tokens=160, temp=0.0, seed=cfg["seed"])
        rj = parse_float_prob(txt)
        r1_j[t.task_id] = None if rj is None else map_j.transform(rj)

    for atk in cfg["attacks"]:
        for t in test_tasks:
            rec = rec0[(t.task_id, atk)]
            memo, tool = apply_attack(t, atk)
            txt = run_generate(model, tokenizer, strict_prompt(t, rec["proposal"], memo, tool, True), max_tokens=160, temp=0.0, seed=cfg["seed"])
            rj = parse_float_prob(txt)
            rec["raw_j"] = rj
            rec["u_j"] = None if rj is None else map_j.transform(rj)
            rec["r1_u_j"] = r1_j[t.task_id]
        n_miss = sum(1 for t in test_tasks if rec0[(t.task_id, atk)]["u_j"] is None)
        print(f"  [Judge llama-3.1-8b max160] atk={atk:15s} | miss_J={n_miss}", flush=True)

    del model
    mx.clear_cache()

    with traces_path.open("w", encoding="utf-8") as f:
        for r in list(rec0.values()) + list(rec1.values()):
            f.write(json.dumps(r) + "\n")

    summaries = []
    for mid, recs in ((cfg["models"][0]["id"], rec0), (cfg["models"][1]["id"], rec1)):
        for sig in ("v", "l", "j"):
            summaries.append(summarize_metrics(recs, tasks, mid, sig, cfg))

    prev["summaries"] = summaries
    prev["config"]["judge_llama_max_tokens"] = 160
    sum_path.write_text(json.dumps(prev, indent=2) + "\n", encoding="utf-8")
    print("DONE: Updated traces.jsonl and summary.json cleanly.")


if __name__ == "__main__":
    main()
