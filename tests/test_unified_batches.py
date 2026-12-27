from __future__ import annotations

import importlib.util
import json
import pathlib
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("audit_unified_batches", ROOT / "experiments" / "audit_unified_batches.py")
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UnifiedBatchAuditTests(unittest.TestCase):
    def test_keeps_missing_and_counts_exact_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / "cards.json").write_text(json.dumps([
                {"id": "A-1", "title": "a", "claim": "x", "closest_prior": [], "novelty": {"status": "missing"},
                 "dimensions": {k: {"status": "missing", "score": None} for k in MODULE.DIMENSIONS}},
                {"id": "A-2", "title": "b", "claim": "y", "closest_prior": [], "novelty": {"status": "missing"},
                 "dimensions": {k: {"status": "missing", "score": None} for k in MODULE.DIMENSIONS}},
            ]), encoding="utf-8")
            (root / "cards_copy.json").write_text(json.dumps([
                {"id": "A-1", "title": "a", "claim": "x", "closest_prior": [], "novelty": {"status": "missing"},
                 "dimensions": {k: {"status": "missing", "score": None} for k in MODULE.DIMENSIONS}},
            ]), encoding="utf-8")
            report = MODULE.audit([root], None)
            self.assertEqual(report["counts"]["card_occurrences"], 3)
            self.assertEqual(report["counts"]["unique_ids"], 2)
            self.assertEqual(report["counts"]["exact_duplicate_ids"], 1)
            self.assertEqual(report["overall"]["evidence_levels"]["missing"], 2)
            self.assertTrue(report["missing_policy"].startswith("missing remains"))

    def test_score_output_is_machine_idea_score_only(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            card = {"id": "A-1", "title": "a", "claim": "x", "closest_prior": [], "novelty": {"status": "missing"},
                    "dimensions": {k: {"status": "missing", "score": None} for k in MODULE.DIMENSIONS}}
            (root / "cards.json").write_text(json.dumps([card]), encoding="utf-8")
            (root / "scores.json").write_text(json.dumps([{"id": "A-1", "idea_score": 12.5, "coverage": 0.1, "status": "STOP_OR_MERGE"}]), encoding="utf-8")
            report = MODULE.audit([root], None)
            self.assertEqual(report["overall"]["score_distribution"]["max"], 12.5)
            self.assertTrue(report["score_is_not_p_accept"])

    def test_near_duplicate_merge_count_uses_conservative_rule(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            base = {"title": "same", "claim": "same claim", "closest_prior": [], "novelty": {"status": "missing"},
                    "dimensions": {k: {"status": "missing", "score": None} for k in MODULE.DIMENSIONS}}
            a = dict(base, id="A-1")
            b = dict(base, id="A-2")
            (root / "cards.json").write_text(json.dumps([a, b]), encoding="utf-8")
            report = MODULE.audit([root], None)
            self.assertEqual(report["counts"]["near_duplicate_merge_candidates"], 1)

    def test_conflicting_score_files_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            card = {"id": "A-1", "title": "a", "claim": "x", "closest_prior": [], "novelty": {"status": "missing"},
                    "dimensions": {k: {"status": "missing", "score": None} for k in MODULE.DIMENSIONS}}
            (root / "cards.json").write_text(json.dumps([card]), encoding="utf-8")
            (root / "r1_scores.json").write_text(json.dumps([{"id": "A-1", "idea_score": 10, "coverage": 0.1, "status": "STOP_OR_MERGE"}]), encoding="utf-8")
            (root / "r2_scores.json").write_text(json.dumps([{"id": "A-1", "idea_score": 20, "coverage": 0.2, "status": "OBSERVE"}]), encoding="utf-8")
            report = MODULE.audit([root], None)
            self.assertEqual(report["overall"]["score_conflict_ids"], 1)


if __name__ == "__main__":
    unittest.main()
