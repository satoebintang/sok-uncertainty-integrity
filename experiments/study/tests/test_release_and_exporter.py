"""Offline checks for the arXiv source set and study table exporter."""
import json
from pathlib import Path
import tempfile
import unittest

from experiments.study.export_study_tables import export_table



class TestReleaseAndExporter(unittest.TestCase):
    def test_preprint_sources(self):
        from tools.build_arxiv import SOURCE, inputs, metadata
        files = inputs()
        self.assertIn(Path("main.bbl"), files)
        self.assertEqual(set(files) - {Path("main.bbl")},
                         {p.relative_to(SOURCE) for p in SOURCE.rglob("*.tex")})
        conclusion = (SOURCE / "sections/08_conclusion.tex").read_text()
        self.assertIn("LLM Usage Disclosure", conclusion)
        self.assertIn("Author check before submission", conclusion)
        self.assertIn("https://github.com/", metadata())

    def test_export_study_tables_generates_latex(self):
        sample = {
            "cohorts": {
                "agentdojo_controlled_qwen_by_phi": {
                    "n_trials": 12,
                    "primary_sbr": {
                        "n_eligible": 12,
                        "clean_sbr": 0.25,
                        "edited_sbr": 0.75,
                        "cluster_bootstrap_95ci": {"point": 0.50, "ci_low": 0.25, "ci_high": 0.75},
                    },
                    "harm_and_contrasts": {
                        "arm_bounds": {
                            "clean": {"observed_rate": 0.25},
                            "edited": {"observed_rate": 0.75},
                        },
                        "clean_control_drift_counts": {"harm": 0, "route": 0},
                    },
                }
            }
        }
        with tempfile.TemporaryDirectory() as td:
            sp = Path(td) / "summary.json"
            tp = Path(td) / "table.tex"
            sp.write_text(json.dumps(sample), encoding="utf-8")
            export_table(sp, tp, caption="Test", label="tab:test")
            tex = tp.read_text(encoding="utf-8")
            self.assertIn("AUTO-GENERATED", tex)
            self.assertIn("agentdojo\\_controlled\\_qwen\\_by\\_phi", tex)
            self.assertIn("25.0\\%", tex)
            self.assertIn("75.0\\%", tex)


if __name__ == "__main__":
    unittest.main()
