"""Tests for Phase 6 literature sensitivity and blinded revision recode scoring."""
import csv
import io
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout

from tools.audit_coding_stability import (
    REVISION_KEY_DEFAULT,
    REVISION_SHEET_DEFAULT,
    score_revision_sheet,
)
from tools.check_tier_sensitivity import analyze_all


class TestPhase6LiteratureTools(unittest.TestCase):
    def test_sensitivity_128_combinations_and_counterexamples(self):
        rep = analyze_all()
        self.assertEqual(rep["n_combinations"], 128)
        self.assertEqual(rep["corpus_papers"], 68)
        self.assertEqual(rep["canonical_adversarial_configs"], 18)
        self.assertEqual(rep["canonical_comparison_audits"], 2)

        for pop in ("all_scopes", "fully_agentic"):
            p = rep["populations"][pop]
            # T4+ and T5 remain strictly 0 across all 128 rule combinations
            self.assertEqual(p["minimal_changes"]["T4plus_configs"], [])
            self.assertEqual(p["minimal_changes"]["T5_configs"], [])
            self.assertEqual(p["all_rules"]["T4plus_configs"], 0)
            self.assertEqual(p["all_rules"]["T5_configs"], 0)

        # Fully agentic baseline: 7 configs / 5 papers, 0 fixed
        fa = rep["populations"]["fully_agentic"]["canonical"]
        self.assertEqual(fa["configs"], 7)
        self.assertEqual(fa["papers"], 5)
        self.assertEqual(fa["fixed_configs"], 0)
        # First counterexample for fully agentic fixed_configs comes from handoff/mask
        fa_ce_exps = {x["experiment"] for x in rep["populations"]["fully_agentic"]["first_counterexamples"]["fixed_configs"]}
        self.assertEqual(fa_ce_exps, {"hu2026silence:E1", "mascal2026calibrated:E1"})

    def test_revision_sheet_includes_mascal_and_scores_cleanly(self):
        with REVISION_SHEET_DEFAULT.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 42)
        labels = {r["work_label"] for r in rows}
        self.assertTrue(any("MASCAL" in lbl or "Calibrated" in lbl for lbl in labels))
        # Verify prior labels are completely stripped (blank)
        self.assertTrue(all(r["tier"] == "" for r in rows))

        # Smoke test --score-revision on a temporary mock completed sheet
        with tempfile.TemporaryDirectory() as td:
            mock = Path(td) / "completed.csv"
            with mock.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                for i, r in enumerate(rows[:5]):
                    r2 = dict(r)
                    r2["locator"] = "Sec. 4"
                    r2["tier"] = "T2"
                    r2.update(runtime_signal="Yes", gate="Yes", explicit_adversary="Yes", fixed_call="No")
                    r2["exposure"] = "prior" if i == 0 else "none"
                    w.writerow(r2)
            buf = io.StringIO()
            with redirect_stdout(buf):
                score_revision_sheet(mock, REVISION_KEY_DEFAULT)
            out = buf.getvalue()
            self.assertIn("Within-author revision recode report", out)
            self.assertIn("Unexposed works only", out)
            self.assertIn("Positive-class T4/T5", out)


if __name__ == "__main__":
    unittest.main()
