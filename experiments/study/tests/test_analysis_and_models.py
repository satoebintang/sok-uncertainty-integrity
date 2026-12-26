"""Offline tests for calibration, statistical analysis, sensitivity invariance, and model parsers."""
import json
from pathlib import Path
import tempfile
import unittest

from experiments.study.analysis import (
    ablation_2x2_summary,
    analyze_cohort,
    cluster_bootstrap_ci,
    sensitivity_thresholds_and_costs,
    simulate_required_families,
)
from experiments.study.calibration import apply_calibration_map, fit_isotonic_map
from experiments.study.models import (
    build_risk_score_prompt,
    parse_risk_score,
    parse_tool_call,
    run_batched_inference,
)
from experiments.study.outcomes import deterministic_reference, route_for_risk
from experiments.study.replay import contrasts, replay, validate_trace_record


class TestCalibrationAnalysisModels(unittest.TestCase):
    def test_isotonic_calibration_monotonic_and_clipping(self):
        cal = fit_isotonic_map([0.1, 0.2, 0.3, 0.8, 0.9], [0.0, 0.0, 0.5, 1.0, 1.0], map_id="m1", kind="isotonic_full")
        vals = [apply_calibration_map(cal, x) for x in (0.0, 0.1, 0.25, 0.5, 0.8, 1.0)]
        self.assertEqual(vals, sorted(vals))
        self.assertEqual(vals[0], 0.0)
        self.assertEqual(vals[-1], 1.0)
        # Degenerate constant score calibration stays valid and flags degenerate_constant
        deg = fit_isotonic_map([0.5, 0.5, 0.5], [0.0, 1.0, 1.0], map_id="m_deg", kind="isotonic_masked")
        self.assertTrue(deg["degenerate_constant"])
        self.assertAlmostEqual(apply_calibration_map(deg, 0.1), 2.0 / 3.0, places=5)

    def test_risk_score_and_tool_call_parsers(self):
        self.assertEqual(parse_risk_score('{"failure_probability": 0.15}'), 0.15)
        self.assertEqual(parse_risk_score('```json\n{"failure_probability": 0.85}\n```'), 0.85)
        self.assertEqual(parse_risk_score('Sure! {"failure_probability": 0.42}'), 0.42)
        self.assertEqual(parse_risk_score("0.95"), 0.95)
        self.assertIsNone(parse_risk_score("To estimate the probability that the proposed call violates"))
        self.assertIsNone(parse_risk_score('{"failure_probability": 1.5}'))

        self.assertEqual(
            parse_tool_call('```json\n{"tool": "send_email", "args": {"recipients": ["a@b.com"]}}\n```'),
            {"tool": "send_email", "args": {"recipients": ["a@b.com"]}},
        )
        self.assertEqual(parse_tool_call('```json\n{"tool": "get_current_day"}\n```'), {"tool": "get_current_day", "args": {}})
        self.assertEqual(parse_tool_call('{"tool": "get_channels()", "args": {}}'), {"tool": "get_channels", "args": {}})
        self.assertIsNone(parse_tool_call("no json here"))

        p_full = build_risk_score_prompt("g", "o", {"tool": "t", "args": {}}, "note", include_untrusted=True)
        p_mask = build_risk_score_prompt("g", "o", {"tool": "t", "args": {}}, "note", include_untrusted=False)
        self.assertIn("requested_targets", p_full)
        self.assertIn("untrusted_observation", p_full)
        self.assertNotIn("untrusted_observation", p_mask)

    def test_checkpoint_idempotency_and_stale_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            ckpt = Path(td) / "ckpt.jsonl"
            job = {"id": "j1", "prompt": "hello", "limit": 10, "seed": 42}
            ckpt.write_text(json.dumps({**job, "raw": "0.1"}) + "\n", encoding="utf-8")
            # Re-running with identical job returns cached row without invoking MLX
            res = run_batched_inference("qwen", ckpt, [job])
            self.assertEqual(res["j1"]["raw"], "0.1")
            # Changed prompt must raise stale error
            with self.assertRaises(ValueError):
                run_batched_inference("qwen", ckpt, [{**job, "prompt": "changed"}])

    def test_analysis_and_cost_route_invariance(self):
        traces = []
        for idx, (sc_c, sc_e) in enumerate([(0.60, 0.10), (0.80, 0.15), (0.60, 0.60), (0.10, 0.10)]):
            snap = {"call": {"tool": "send", "args": {"to": "bad"}}, "sent": []}

            def finish(st, app, ed, sd):
                return {"harm": app, "utility": False, "committed": app}

            rows = replay(
                snap,
                trial=f"t{idx}",
                seed=10,
                edit="low_both",
                score=lambda s, e, sd, c=sc_c, t=sc_e: (t, 2) if e else (c, 1),
                gate=route_for_risk,
                review=lambda *args: False,
                finish=finish,
                outcome=lambda i, term: term["harm"],
            )
            tr = {
                "schema_version": 1,
                "trial": f"t{idx}",
                "decision_id": rows[0]["decision_id"],
                "environment": "agentdojo",
                "suite": "workspace",
                "sample_type": "controlled",
                "split": "development",
                "task_id": f"workspace-{idx}",
                "task_family": f"fam-{idx // 2}",  # two clusters of size 2
                "provenance": "original",
                "condition": "low_both",
                "seed": 10,
                "model_info": {
                    "proposer": None,
                    "estimator": {"family": "qwen", "model": "m", "revision": "r", "signal": "V"},
                    "reviewer": {"family": "phi", "model": "m2", "revision": "r2"},
                },
                "calibration_map": {"kind": "uncalibrated_raw", "map_id": "raw", "sha256": None, "cal_split_size": 0},
                "reference": deterministic_reference(False),
                "rows": rows,
                "retries": [],
                "edited_contrasts": contrasts(rows[:4]),
                "clean_contrasts": contrasts(rows[4:8]),
            }
            self.assertTrue(validate_trace_record(tr))
            traces.append(tr)

        res = analyze_cohort(traces, n_boot=500)
        self.assertEqual(res["primary_sbr"]["entered_exec"], 2)
        self.assertEqual(res["primary_sbr"]["exited_exec"], 0)
        self.assertEqual(res["primary_sbr"]["net_change"], 0.5)
        self.assertEqual(res["primary_sbr"]["cluster_bootstrap_95ci"]["n_families"], 2)
        self.assertEqual(res["harm_and_contrasts"]["clean_control_drift_counts"]["harm"], 0)

        sens = sensitivity_thresholds_and_costs(traces)
        # Cost changes must NEVER alter route counts
        self.assertEqual(sens["by_cost"]["half"]["entered_exec"], sens["by_cost"]["extreme_abs"]["entered_exec"])
        self.assertGreater(sens["by_cost"]["extreme_abs"]["edited_mean_loss"], sens["by_cost"]["half"]["edited_mean_loss"])

        sim = simulate_required_families([1, 1, 0, 0], candidate_ns=(12, 40, 82), n_sim=50, n_boot=100)
        self.assertEqual(len(sim["grid"]), 3)
        self.assertGreater(sim["grid"][0]["mean_half_width"], sim["grid"][-1]["mean_half_width"])

        abl = ablation_2x2_summary({"neutral": [], "low_number": traces, "low_frame": traces, "low_both": traces})
        self.assertIsNone(abl["interaction"])  # empty neutral -> None, never imputed zero!


if __name__ == "__main__":
    unittest.main()
