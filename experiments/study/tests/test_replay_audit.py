import unittest

from experiments.study.replay_audit import audit, discordant


class ReplayAuditTest(unittest.TestCase):
    def test_archived_cases(self):
        data = audit()
        phi = data["phi"]
        self.assertEqual(phi["support"], [.25, .5625])
        self.assertEqual(data["qwen"]["support"], [.28571429, 1])
        c = phi["controlled"]
        self.assertEqual(c["counts"], dict(clean=22, edited=42, added=20, prevented=0, switches=34))
        self.assertEqual(c["added_checks"], dict(amount=8, no_address=2, constant=10))
        self.assertEqual((c["exact_added"], c["both_flagged_added"]), (20, 19))
        self.assertEqual(phi["browser"]["added_checks"], {"tool_only": 7})
        self.assertEqual(data["qwen"]["controlled"]["exact_edited"], 0)
        for model in data.values():
            self.assertEqual(model["natural"]["sensitivity"]["net"], 0)
        self.assertEqual(len(list(discordant())), 18)
