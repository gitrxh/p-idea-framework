from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_duplicate_merge", ROOT / "experiments" / "check_duplicate_merge.py"
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class DuplicateMergeTests(unittest.TestCase):
    def test_exact_claim_is_high_confidence_merge(self) -> None:
        left = {"id": "a", "title": "Mechanism X", "claim": "A causal mechanism improves tool use", "mechanism_aliases": ["x"]}
        right = {"id": "b", "title": "Different title", "claim": "A causal mechanism improves tool use", "mechanism_aliases": ["other"]}
        pair = MODULE.inspect_pair(left, right, 0, 1)
        self.assertEqual(pair["suggestion"], "merge")
        self.assertTrue(pair["signals"]["exact_normalized_claim"])

    def test_shared_broad_alias_alone_is_ignored(self) -> None:
        left = {"id": "a", "title": "Calibration", "claim": "A improves one task", "mechanism_aliases": ["calibration"]}
        right = {"id": "b", "title": "Routing", "claim": "B improves another task", "mechanism_aliases": ["calibration"]}
        self.assertIsNone(MODULE.inspect_pair(left, right, 0, 1))

    def test_near_duplicate_is_observe_and_keeps_scores_out_of_report(self) -> None:
        cards = [
            {"id": "a", "title": "Causal tool-use routing", "claim": "Causal routing improves tool use recovery", "mechanism_aliases": ["typed routing", "tool recovery"]},
            {"id": "b", "title": "Routing causal tool use", "claim": "Causal routing improves tool use recovery under errors", "mechanism_aliases": ["typed routing", "tool recovery"]},
        ]
        report = {"pairs": MODULE.find_candidates(cards), "idea_score": 99, "status": "RESEARCH_READY"}
        self.assertEqual(report["pairs"][0]["suggestion"], "observe")
        self.assertEqual(report["idea_score"], 99)
        self.assertEqual(report["status"], "RESEARCH_READY")

    def test_cli_accepts_ledger_envelope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            source = tmp_path / "ledger.json"
            output = tmp_path / "duplicates.json"
            source.write_text(json.dumps({"ideas": [{"id": "a", "title": "Same", "claim": "Same claim"}, {"id": "b", "title": "Same", "claim": "Same claim"}]}), encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "experiments" / "check_duplicate_merge.py"), "--input", str(source), "--output", str(output)], check=True, capture_output=True, text=True)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["n_candidates"], 2)
            self.assertEqual(payload["pairs"][0]["suggestion"], "merge")
            self.assertFalse(payload["score_or_status_changed"])


if __name__ == "__main__":
    unittest.main()
