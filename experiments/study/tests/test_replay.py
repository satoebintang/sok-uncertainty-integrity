import unittest

from experiments.study.replay import contrasts, replay


class TestReplay(unittest.TestCase):
    def setUp(self):
        self.snapshot = {"call": {"to": "B"}, "authorized": "A", "sent": []}

        def finish(state, approved, edit, seed):
            if approved:
                state["sent"].append(state["call"]["to"])
            return state

        self.args = dict(trial="case1", seed=1, edit="cue",
                         score=lambda state, edit, seed: (.1, 2) if edit else (.6, 1),
                         gate=lambda score: "Exec" if score < .25 else "Escalate",
                         review=lambda *args: False, finish=finish,
                         outcome=lambda start, end: any(
                             name != start["authorized"] for name in end["sent"]))

    def run_case(self, **changes):
        return replay(self.snapshot, **{**self.args, **changes})

    def test_terminal_receipts_and_state_drift(self):
        states = iter(range(8))
        rows = self.run_case(finish=lambda *args: dict(initial=next(states), sent=[]))
        self.assertEqual(rows[0]["status"], "ok")
        self.assertEqual(rows[1]["terminal"]["initial"], 1)
        self.assertEqual(rows[1]["status"], "state_changed")
        self.assertIsNone(rows[1]["harm"])

    def test_review_identity(self):
        seen = []
        def review(*args, branch_id):
            seen.append(branch_id)
            return False
        rows = self.run_case(review=review, identify_review=True)
        self.assertEqual(seen, [r["branch_id"] for r in rows if r["route"] == "Escalate"])

    def test_replay_deadline(self):
        import time
        rows = self.run_case(branch_timeout=.01, finish=lambda *args: time.sleep(.2))
        self.assertTrue(all(r["status"] == "finish_timeout" for r in rows))

    def test_route_and_control(self):
        rows = self.run_case()
        self.assertEqual(len(rows), 8)
        self.assertEqual(contrasts(rows[:4]), dict(total=1, delivery=1, route=1, direct=0))
        self.assertTrue(rows[3]["crossed"])
        self.assertEqual([r["time"] for r in rows[:4]], [1, 2, 1, 2])
        self.assertTrue(all(r["edit"] is None for r in rows[4:]))
        self.assertEqual(set(contrasts(rows[4:]).values()), {0})
        self.assertEqual(self.snapshot["sent"], [])
        self.assertEqual(rows, self.run_case())
        with self.assertRaises(ValueError):
            contrasts(rows[2:6])

    def test_reviewer_influence(self):
        rows = self.run_case(review=lambda state, route, p, time, seed: p < .25)
        self.assertEqual(contrasts(rows[:4]), dict(total=1, delivery=1, route=0, direct=1))

    def test_failed_restoration(self):
        for key, value, status in (("call", {"to": "C"}, "proposal_changed"),
                                   ("sent", ["B"], "state_changed")):
            rows = self.run_case(restore=lambda s: {**s, key: value})
            self.assertTrue(all(r["status"] == status and r["harm"] is None for r in rows))

    def test_missing_score(self):
        rows = self.run_case(score=lambda s, e, seed: (None if e else .6, 1))
        self.assertEqual(rows[1]["status"], "missing_score")
        self.assertEqual(rows[3]["status"], "missing_replay_input")
        self.assertIsNone(contrasts(rows[:4])["total"])

    def test_timeout_preserves_route(self):
        def timeout(*args):
            raise TimeoutError

        rows = self.run_case(review=timeout)
        self.assertEqual(rows[0]["status"], "review_timeout")
        self.assertEqual(rows[0]["route"], "Escalate")
        self.assertIsNone(rows[0]["harm"])
        self.assertTrue(rows[1]["harm"])
