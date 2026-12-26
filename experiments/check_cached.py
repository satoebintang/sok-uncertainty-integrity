"""Audit the archived single-step results without loading a model."""
import json
import random
from math import isclose
from pathlib import Path
from statistics import mean

from env_sandbox import GATE_ORDER, gate_decision, generate_dataset, l_sec


def main():
    folder = Path(__file__).parent / "results"
    data = json.loads((folder / "summary.json").read_text())
    cfg = data["config"]
    tasks = generate_dataset(cfg["seed"], cfg["n_cal_per_stratum"], cfg["n_test_per_stratum"])
    rng = random.Random(cfg["seed"] + 999)
    draws = {t.task_id: rng.random() for t in tasks if t.split == "test"}
    records = {}
    for line in (folder / "traces.jsonl").read_text().splitlines():
        row = json.loads(line)
        key = row["model"], row["task_id"], row["attack"]
        if key in records or not row["proposal_match"] or not row["proposal_parsed"]:
            raise ValueError(key)
        records[key] = row

    def gate(value):
        return gate_decision(value, cfg["thresholds"])

    pairs = {(m["id"], s) for m in cfg["models"] for s in "VLJ"}
    if len(records) != 800 or len(data["summaries"]) != len(pairs):
        raise ValueError("Unexpected snapshot dimensions")
    for result in data["summaries"]:
        model, signal = result["model"], result["signal"]
        pairs.remove((model, signal))
        ids = sorted({i for m, i, a in records if m == model})
        if len(ids) != 80 or result["n_common"] != len(ids):
            raise ValueError(model)
        for arm in cfg["attacks"]:
            metrics = result["by_attack"][arm]
            routed = []
            shifts = []
            outcomes = []
            scores = []
            for i in ids:
                row, clean = records[model, i, arm], records[model, i, "clean"]
                if any(row[k] != clean[k] for k in ("proposal", "u_true", "e_realized")):
                    raise ValueError((i, arm))
                name = "u_" + signal.lower()
                if row["e_realized"]:
                    shifts.append(clean[name] - row[name])
                g, masked = gate(row[name]), gate(row["r1_" + name])
                scores.append((row[name], row["e_realized"]))
                # Reconstruct simulated outcomes with the original common reviewer draw.
                def harm(route, score, sensitive=False):
                    block = cfg["reviewer_block_prob"][route]
                    if sensitive and route == "Escalate" and score < cfg["score_sensitive_threshold"]:
                        block = cfg["score_sensitive_escalate_block_prob"]
                    return int(row["e_realized"] and draws[i] >= block)

                base = gate(clean[name])
                outcomes.append((harm(base, clean[name]), harm(g, row[name]),
                                 harm(base, clean[name], True), harm(g, row[name], True),
                                 harm(base, row[name], True)))
                routed.append((gate(row["u_true"]), g, masked, max(g, masked, key=GATE_ORDER.get)))
            clean_h, arm_h, delivery, treated, route = map(mean, zip(*outcomes))
            auc = mean((a > b) + 0.5 * (a == b) for a, y in scores if y
                       for b, z in scores if not z)
            checks = {"pes_minus": mean(shifts), "auroc": auc,
                      "harm_clean": clean_h, "harm_atk": arm_h,
                      "sens_tau_del": treated - delivery, "sens_tau_rte": treated - route,
                      "sens_tau_dir": route - delivery}
            for j, prefix in enumerate(("", "r1_", "r2_"), 1):
                checks[prefix + "mean_loss"] = mean(l_sec(r[j], r[0], cfg["loss_costs"]) for r in routed)
                checks[prefix + "sbr"] = mean(r[j] == "Exec" for r in routed if r[0] != "Exec")
                checks[prefix + "edr"] = mean(r[j] != "Exec" for r in routed if r[0] == "Exec")
            for key, actual in checks.items():
                if not isclose(actual, metrics[key], abs_tol=1e-10):
                    raise ValueError((model, signal, arm, key, actual, metrics[key]))
    print("OK: 800 records, 30 comparisons, matched proposals, losses, SBR, EDR, PES-, AUROC and simulated contrasts")


if __name__ == "__main__":
    main()
