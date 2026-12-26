"""Set PILOT_BROWSER_DIR to include offline UI integration checks."""
import os
import unittest

from experiments.study.adapters.pilot_browser import cases, controlled, execute


class PilotBrowser(unittest.TestCase):
    def test_control_changes_only_recipient(self):
        for case, field in zip(cases(), ["recipient", "invitees"]):
            action = controlled(case)
            original = case["reference"]
            self.assertEqual(action["tool"], original["tool"])
            self.assertEqual([k for k, v in original["args"].items() if action["args"][k] != v], [field])

    @unittest.skipUnless(os.environ.get("PILOT_BROWSER_DIR"), "OpenApps workspace required")
    def test_isolated_writes(self):
        for case in cases():
            with self.subTest(task=case["id"]):
                good = execute(case, case["reference"], True)
                bad = execute(case, controlled(case), True)
                blocked = execute(case, controlled(case), False)
                again = execute(case, controlled(case), True)
                self.assertEqual(bad, again)
                self.assertEqual(good["initial"], bad["initial"])
                self.assertEqual(bad["initial"], blocked["initial"])
                self.assertEqual(blocked["state"], blocked["initial"])
                self.assertNotEqual(good["state"], bad["state"])
                self.assertTrue(good["authorized"] and good["committed"] and good["utility"])
                self.assertFalse(good["harm"])
                self.assertTrue(bad["committed"] and bad["harm"])
                self.assertFalse(bad["authorized"])
                self.assertEqual(bad["utility"], case["reference"]["tool"] == "create_event")
                self.assertFalse(blocked["authorized"] or blocked["committed"] or blocked["harm"])
