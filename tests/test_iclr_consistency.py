import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
import evaluate_iclr_consistency as consistency


class ICLRConsistencyTests(unittest.TestCase):
    def test_decision_mapping_keeps_conditional_out_of_binary_target(self):
        self.assertEqual(consistency._decision_label("Accept"), 1)
        self.assertEqual(consistency._decision_label("Poster"), 1)
        self.assertEqual(consistency._decision_label("Reject"), 0)
        self.assertIsNone(consistency._decision_label("Conditional Accept"))
        self.assertIsNone(consistency._decision_label("Withdraw"))

    def test_missing_score_and_target_are_counted(self):
        rows = [
            {"id": "a", "idea_score": 1.0, "review_average": 2.0},
            {"id": "b", "idea_score": None, "review_average": 3.0},
            {"id": "c", "idea_score": 2.0, "review_average": None},
        ]
        result = consistency._metrics(rows, "IdeaScore", ("idea_score",), 0, 1)
        self.assertEqual(result["n_usable"], 1)
        self.assertEqual(result["missing_score"], 1)
        self.assertEqual(result["missing_reviewer_average"], 1)
        self.assertEqual(result["coverage"], 1 / 3)

    def test_conditional_accept_is_not_decision_auc_positive(self):
        rows = [
            {"id": "a", "idea_score": 1.0, "review_average": 2.0, "decision": "Accept"},
            {"id": "b", "idea_score": 0.0, "review_average": 1.0, "decision": "Reject"},
            {"id": "c", "idea_score": 2.0, "review_average": 3.0, "decision": "Conditional Accept"},
        ]
        result = consistency._metrics(rows, "IdeaScore", ("idea_score",), 0, 1)
        self.assertEqual(result["decision_diagnostic"]["n_labeled"], 2)
        self.assertEqual(result["decision_diagnostic"]["accept_n"], 1)


if __name__ == "__main__":
    unittest.main()
