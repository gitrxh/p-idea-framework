from __future__ import annotations

import importlib.util
import pathlib
import random
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "bootstrap_validation_metrics", ROOT / "experiments" / "bootstrap_validation_metrics.py"
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class BootstrapValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = [
            {"idea_score": 10, "innovation_index": 5, "review_average": 4, "decision": "Accept"},
            {"idea_score": 8, "innovation_index": 4, "review_average": 3, "decision": "Accept"},
            {"idea_score": 3, "innovation_index": 2, "review_average": 2, "decision": "Reject"},
            {"idea_score": 1, "innovation_index": 1, "review_average": 1, "decision": "Reject"},
        ]

    def test_rank_correlation_and_auc(self) -> None:
        self.assertAlmostEqual(MODULE.spearman(self.rows), 1.0)
        self.assertAlmostEqual(MODULE.spearman(self.rows, "innovation_index"), 1.0)
        self.assertAlmostEqual(MODULE.decision_auc(self.rows), 1.0)

    def test_bootstrap_is_deterministic_and_bounded(self) -> None:
        first = MODULE.bootstrap_interval(self.rows, MODULE.spearman, 100, random.Random(7))
        second = MODULE.bootstrap_interval(self.rows, MODULE.spearman, 100, random.Random(7))
        self.assertEqual(first, second)
        self.assertEqual(first["valid_replicates"], 100)
        self.assertEqual(first["ci95_percentile"], [1.0, 1.0])


if __name__ == "__main__":
    unittest.main()
