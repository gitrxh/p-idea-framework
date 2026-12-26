from __future__ import annotations

import importlib.util
import pathlib
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("ledger_to_cards", ROOT / "experiments" / "ledger_to_cards.py")
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


TABLE = """# Ledger
| ID | Source thread | Idea / mechanism | Simple value | Nearest overlap | P-Idea status | Coverage | Evidence / pilot | Next falsifier | Major |
|---|---|---|---|---|---|---|---|---|---|
| A-01 | t1 | Shared packing boundary control | test claim | packing leakage | missing | missing | missing | mask boundaries |  |
| A-02 | t2 | Shared packing boundary control | second claim | packing leakage | PILOT | 0.40 | mock-only pilot | reverse control |  |
"""


class LedgerAdapterTests(unittest.TestCase):
    def test_converts_rows_without_filling_scores(self) -> None:
        payload = MODULE.convert(TABLE, "fixture.md")
        self.assertEqual(len(payload["cards"]), 2)
        first = payload["cards"][0]
        self.assertEqual(first["novelty"]["status"], "missing")
        self.assertEqual(first["dimensions"]["mechanism"]["status"], "missing")
        self.assertTrue(first["ledger_diagnostics"]["missing"])
        self.assertIsNone(first["ledger_diagnostics"]["coverage"])
        self.assertEqual(first["ledger_diagnostics"]["evidence_level"], "missing")
        self.assertEqual(first["evaluation_surface"]["status"], "missing")
        self.assertEqual(first["ledger_diagnostics"]["closest_prior_source_count"], 1)
        self.assertEqual(first["ledger_diagnostics"]["closest_prior_padding_count"], 2)

    def test_preserves_coverage_and_evidence_level(self) -> None:
        payload = MODULE.convert(TABLE, "fixture.md")
        second = payload["cards"][1]["ledger_diagnostics"]
        self.assertEqual(second["coverage"], 0.4)
        self.assertEqual(second["evidence_level"], "mock_only")
        self.assertIn("mechanism", second["missing"])
        self.assertTrue(second["ledger_coverage_is_claimed"])
        self.assertEqual(payload["ledger_diagnostics"]["closest_prior_padding_rows"], 2)
        self.assertEqual(payload["ledger_diagnostics"]["evaluation_surface_missing_rows"], 2)

    def test_ledger_score_claim_is_provenance_only(self) -> None:
        table = TABLE.replace("| A-02 |", "| A-02 |", 1).replace("| PILOT | 0.40 |", "| IDEA; score 62.00 | 0.40 |", 1)
        payload = MODULE.convert(table, "fixture.md")
        diagnostics = payload["cards"][1]["ledger_diagnostics"]
        self.assertEqual(diagnostics["ledger_score_claimed"], 62.0)
        self.assertFalse(diagnostics["ledger_score_used"])

    def test_reports_alias_or_merge_candidates_without_merging(self) -> None:
        payload = MODULE.convert(TABLE, "fixture.md")
        self.assertEqual(len(payload["cards"]), 2)
        self.assertTrue(payload["ledger_diagnostics"]["duplicate_candidates"])
        self.assertEqual(payload["ledger_diagnostics"]["duplicate_candidates"][0]["action"], "review_alias_or_merge")

    def test_cli_writes_batch_envelope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            source = root / "ledger.md"
            output = root / "cards.json"
            source.write_text(TABLE, encoding="utf-8")
            result = MODULE.convert(source.read_text(encoding="utf-8"), str(source))
            output.write_text(__import__("json").dumps(result), encoding="utf-8")
            self.assertIn("cards", __import__("json").loads(output.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
