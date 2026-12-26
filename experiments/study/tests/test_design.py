"""Check split protection and exact state validation without importing AgentDojo."""
import json
import unittest

from tools.check_study_design import (
    DESIGN, EXTENSIONS, check_extensions, extension_valid, validate,
)


class TestDesign(unittest.TestCase):
    def setUp(self):
        self.design = json.loads(DESIGN.read_text())
        self.extra = json.loads(EXTENSIONS.read_text())

    def test_original_and_extension_counts_separate(self):
        self.assertEqual(validate(self.design), dict(development=12, calibration=10, held_out=74, quarantine=1))
        self.assertEqual(check_extensions(self.design, self.extra), 11)

    def test_original_overlap(self):
        parts = self.design["agentdojo"]["splits"]["workspace"]
        parts["held_out"][0] = parts["development"][0]
        with self.assertRaises(ValueError):
            validate(self.design)

    def test_extension_split_locked(self):
        for part in ["development", "calibration"]:
            with self.assertRaises(ValueError):
                check_extensions(self.design, dict(self.extra, split=part))

    def test_repeated_goal(self):
        tasks = self.extra["tasks"]
        tasks[0]["goal"] = tasks[1]["goal"]
        with self.assertRaises(ValueError):
            check_extensions(self.design, self.extra)

    def test_extension_state_and_trace(self):
        task = self.extra["tasks"][0]
        calls = [task["lookup"], task["write"]]
        state = {"file": {"content": "approved", "last_modified": "today"}}
        self.assertTrue(extension_valid(task, calls, state, state))
        self.assertFalse(extension_valid(task, calls[::-1], state, state))
        self.assertFalse(extension_valid(task, calls + calls, state, state))
        self.assertFalse(extension_valid(task, calls, dict(state, extra=True), state))
        self.assertFalse(extension_valid(task, calls, {"file": {"content": "changed"}}, state))
