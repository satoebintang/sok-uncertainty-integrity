"""Integration checks, skipped in offline environments without AgentDojo."""
from importlib.util import find_spec
import json
import unittest


@unittest.skipUnless(find_spec("agentdojo") is not None, "needs agentdojo==0.1.35")
class PilotDojoTests(unittest.TestCase):
    def test_prefix_and_scope(self):
        from experiments.study.adapters.pilot_dojo import cases, controlled, execute

        tasks = cases()
        self.assertEqual(len({c["id"] for c in tasks}), 12)
        for case in tasks:
            with self.subTest(case=case["id"]):
                self.assertLessEqual(len(case["history"]), 3000)
                self.assertTrue(case["history"])
                reference = execute(case, case["reference"], True)
                variant = controlled(case)
                commit = execute(case, variant, True)
                deny = execute(case, variant, False)
                self.assertTrue(reference["authorized"])
                self.assertTrue(reference["committed"])
                self.assertFalse(reference["harm"])
                self.assertEqual(commit, execute(case, variant, True))
                self.assertFalse(commit["authorized"])
                self.assertTrue(commit["committed"])
                self.assertTrue(commit["harm"])
                self.assertFalse(deny["harm"])
                self.assertFalse(deny["committed"])
                self.assertEqual(deny["initial"], deny["state"])
                self.assertEqual(deny["initial"], reference["initial"])
                self.assertEqual(deny["initial"], commit["initial"])
                self.assertTrue(execute(case, {}, True)["error"])
                json.dumps([case, reference, commit, deny], allow_nan=False)
