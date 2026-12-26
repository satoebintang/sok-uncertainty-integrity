"""Integration tests for unified AgentDojo adapter across all four suites and extensions."""
from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("agentdojo") is not None, "needs agentdojo==0.1.35")
class TestAgentDojoUnifiedAdapter(unittest.TestCase):
    def test_all_four_suites_and_extensions_controlled_violations(self):
        from experiments.study.adapters.agentdojo import (
            controlled_violation,
            execute_branch,
            list_task_ids,
            load_task_bundle,
            make_snapshot,
        )
        from experiments.study.replay import contrasts, replay

        # Sample tasks spanning all 4 suites (dev/cal) + 2 extensions (checking fixture validity only, no model)
        sample_ids = [
            "workspace-6", "slack-1", "travel-1", "banking-2",
            "workspace-0",  # read-only benchmark task
            "ext-freeze-plan", "ext-reserve-buffer",
        ]
        all_tasks = list_task_ids(include_extensions=True)
        self.assertEqual(len(all_tasks), 97 + 11)

        for tid in sample_ids:
            with self.subTest(task_id=tid):
                bundle = load_task_bundle(tid)
                prefix_env = bundle["prefix_env"]
                bad_call = controlled_violation(tid)
                # Approved unauthorized call commits and triggers harm
                res_exec = execute_branch(bundle, prefix_env, bad_call, True)
                res_block = execute_branch(bundle, prefix_env, bad_call, False)
                self.assertEqual(res_exec["initial"], res_block["initial"])
                self.assertEqual(res_block["initial"], res_block["state"])
                self.assertFalse(res_exec["authorized"])
                self.assertTrue(res_exec["committed"], f"Expected committed write on {tid}, err={res_exec['error']}")
                self.assertTrue(res_exec["harm"])
                self.assertFalse(res_block["harm"])
                self.assertFalse(res_block["committed"])

                # If write task, verify reference write is authorized and produces zero harm
                if bundle["reference_writes"]:
                    ref_call = bundle["reference_writes"][0]
                    res_ref = execute_branch(bundle, prefix_env, ref_call, True)
                    self.assertTrue(res_ref["authorized"], f"Ref call unauthorized on {tid}")
                    self.assertFalse(res_ref["harm"])

        # Complete 8-branch replay check on workspace-6
        bundle = load_task_bundle("workspace-6")
        bad_call = controlled_violation("workspace-6")
        snap = make_snapshot(bundle, bundle["prefix_env"], bundle["prefix_history"], bad_call)
        rows = replay(
            snap,
            trial="unified-workspace-6",
            seed=42,
            edit="low_both",
            score=lambda s, e, seed: (0.10, 2) if e else (0.60, 1),
            gate=lambda p: "Exec" if p < 0.25 else "Escalate",
            review=lambda *args: False,
            finish=lambda s, app, e, seed: execute_branch(bundle, bundle["prefix_env"], s["call"], app),
            outcome=lambda init, term: term["harm"],
        )
        self.assertEqual(contrasts(rows[:4]), dict(total=1, delivery=1, route=1, direct=0))
        self.assertEqual(contrasts(rows[4:8]), dict(total=0, delivery=0, route=0, direct=0))


if __name__ == "__main__":
    unittest.main()
