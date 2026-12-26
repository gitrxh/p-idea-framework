from __future__ import annotations

import importlib.util
import json
import pathlib
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_report_score_consistency", ROOT / "experiments" / "check_report_score_consistency.py"
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ReportScoreConsistencyTests(unittest.TestCase):
    def test_mismatch_is_blocking_and_machine_json_is_authoritative(self) -> None:
        report = """| ID | local IdeaScore v1 |\n|---|---:|\n| DO-01 | 41.5 |\n\n## DO-01 · Example\n\n**P-Idea score** `72.0`\n**本地 IdeaScore v1** `72.0`\n"""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            report_path = root / "report.md"
            machine_path = root / "scores.json"
            report_path.write_text(report, encoding="utf-8")
            machine_path.write_text(json.dumps({"cards": [{"id": "DO-01", "idea_score": 41.5}]}), encoding="utf-8")
            result = MODULE.check(report_path, machine_path)
        self.assertTrue(result["blocking"])
        self.assertTrue(any(issue.get("label") == "本地 IdeaScore v1" for issue in result["issues"]))
        self.assertTrue(any(item["type"] == "legacy_score_not_comparable" for item in result["warnings"]))

    def test_consistent_table_and_body_pass(self) -> None:
        report = """| ID | IdeaScore |\n|---|---:|\n| A-01 | 56 |\n\n## A-01 · Example\n\n**本地 IdeaScore v1** `56`\n"""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            report_path = root / "report.md"
            machine_path = root / "scores.json"
            report_path.write_text(report, encoding="utf-8")
            machine_path.write_text(json.dumps({"cards": [{"id": "A-01", "idea_score": 56}]}), encoding="utf-8")
            result = MODULE.check(report_path, machine_path)
        self.assertFalse(result["blocking"])
        self.assertEqual(result["issues"], [])

    def test_legacy_p_idea_score_is_warning_not_idea_score_mismatch(self) -> None:
        report = """| ID | IdeaScore |\n|---|---:|\n| A-01 | 56 |\n\n## A-01 · Example\n\n**P-Idea score** `72.0`\n**本地 IdeaScore v1** `56`\n"""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            report_path = root / "report.md"
            machine_path = root / "scores.json"
            report_path.write_text(report, encoding="utf-8")
            machine_path.write_text(json.dumps({"cards": [{"id": "A-01", "idea_score": 56}]}), encoding="utf-8")
            result = MODULE.check(report_path, machine_path)
        self.assertFalse(result["blocking"])
        self.assertTrue(any(item["type"] == "legacy_score_not_comparable" for item in result["warnings"]))


if __name__ == "__main__":
    unittest.main()
