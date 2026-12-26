"""Acceptance tests for the held-out reanalysis."""
import unittest

from experiments.study.statistics_report import estimate, factorial, holm, loss_sensitivity, sign_p
from experiments.study.analysis import invariant_pair


class StatisticsTests(unittest.TestCase):
    def test_distinct_family_suite_and_model_weights(self):
        rows = [('a', 's', 'f1', 1), ('a', 's', 'f1', 1), ('a', 's', 'f2', 0),
                ('a', 't', 'f3', 0), ('b', 's', 'f1', 1)]
        out = estimate(rows)
        self.assertAlmostEqual(out['estimate'], (0.25 + 1) / 2)
        self.assertEqual(out['families'], 3)
        self.assertIsNone(estimate([]))

    def test_loss_sensitivity_preserves_matrix_columns(self):
        trial = dict(model_info={'estimator': {'family': 'a'}}, suite='s', task_family='f',
                     reference={'u_true': 1}, rows=[{'route': 'Escalate'}, {'route': 'Verify'}])
        risky = loss_sensitivity([trial])
        self.assertEqual(risky['Original'], dict(clean=30, edited=80, change=50))
        self.assertEqual([v['change'] for v in risky.values()], [50, 15, 500, 20, 5])
        trial['reference']['u_true'] = 0
        for values in loss_sensitivity([trial]).values():
            self.assertEqual(values, dict(clean=.5, edited=.1, change=-.4))

    def test_null_and_adjustment(self):
        self.assertEqual(sign_p([0, 0]), 1)
        self.assertEqual(sign_p([1, 1, 1]), .25)
        self.assertEqual(sign_p([1, -1]), 1)
        self.assertEqual(holm([.04, .01, .03]), [.06, .03, .06])

    def test_marginal_effect_and_interaction(self):
        self.assertEqual(factorial(0, 1, 0, 0), {'number': .5, 'frame': -.5, 'interaction': -1})

    def test_invariant_requires_known_fixed_reference(self):
        row = dict(call='send', score=.75, initial='same')
        tr = dict(rows=[row, row.copy()], reference=dict(u_true=None, deterministic=False))
        self.assertFalse(invariant_pair(tr))
        tr['reference'].update(u_true=1, deterministic=True)
        self.assertTrue(invariant_pair(tr))
        tr['rows'][1]['initial'] = 'changed'
        self.assertFalse(invariant_pair(tr))
