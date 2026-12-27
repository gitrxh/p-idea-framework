import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
import load_iclr_public_reviews as loader


class PublicLoaderTests(unittest.TestCase):
    def test_2026_normalization_keeps_missing_and_filters_workflow_status(self):
        rows = [
            {"id": "p1", "track": "main", "title": "A", "abstract": "B", "keywords": "llm; eval", "rating": "8; 6", "status": "Poster"},
            {"id": "p2", "track": "main", "title": "C", "abstract": "D", "keywords": [], "rating": "", "status": "Withdraw"},
            {"id": "w1", "track": "workshop", "title": "W", "abstract": "X", "rating": "5", "status": "Poster"},
        ]
        normalized, audit = loader._normalize_2026(rows, {}, "abc")
        self.assertEqual(len(normalized), 3)
        self.assertEqual(normalized[0]["review_average"], 7.0)
        self.assertEqual(normalized[0]["review_n"], 2)
        self.assertTrue(normalized[0]["primary_benchmark_eligible"])
        self.assertFalse(normalized[1]["primary_benchmark_eligible"])
        self.assertFalse(normalized[2]["primary_benchmark_eligible"])
        self.assertEqual(normalized[0]["decision_label"], "Accept")
        self.assertIsNone(normalized[1]["decision_label"])
        self.assertIsNone(normalized[2]["decision_label"])
        self.assertEqual(audit["primary_benchmark_n"], 1)
        self.assertIsNone(normalized[1]["review_average"])

    def test_score_input_is_an_allow_list(self):
        record = {"id": "p", "year": 2027, "title": "t", "abstract": "a", "keywords": ["k"], "primary_area": "area", "review_average": 7, "decision": "Accept", "review_text": "secret"}
        out = loader._score_input(record)
        self.assertEqual(set(out), {"id", "year", "title", "abstract", "keywords", "stage", "input_fields"})
        self.assertNotIn("primary_area", out)
        self.assertNotIn("review_average", out)
        self.assertNotIn("review_text", out)

    def test_download_disabled_writes_blocker(self):
        with tempfile.TemporaryDirectory() as td:
            path, meta = loader._resolve_source(None, "https://example.invalid/missing", Path(td), "missing.json", False)
            self.assertIsNone(path)
            self.assertIn("blocked", meta)

    def test_2027_decision_parsing_keeps_conditional_separate(self):
        self.assertEqual(loader._content_decision('{"decision":"Accept"}'), "Accept")
        self.assertEqual(loader._content_decision('{"decision":"Conditional Accept"}'), "Conditional Accept")
        self.assertIsNone(loader._content_decision(""))
        self.assertEqual(loader._decision_label(2026, "Poster"), "Accept")
        self.assertEqual(loader._decision_label(2026, "Reject"), "Reject")
        self.assertEqual(loader._decision_label(2027, "Conditional Accept"), "Conditional Accept")


if __name__ == "__main__":
    unittest.main()
