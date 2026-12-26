from __future__ import annotations

import importlib.util
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_validation_consistency",
    ROOT / "experiments" / "check_validation_consistency.py",
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ValidationArtifactConsistencyTests(unittest.TestCase):
    def test_iclr2026_artifacts_match(self) -> None:
        result = MODULE.check_pair(ROOT, "prism_iclr2026")
        self.assertEqual(result["n"], 20)
        self.assertEqual(result["errors"], [])

    def test_iclr2027_artifacts_match(self) -> None:
        result = MODULE.check_pair(ROOT, "iclr2027")
        self.assertEqual(result["n"], 20)
        self.assertEqual(result["errors"], [])

    def test_checker_rejects_missing_required_card_fields(self) -> None:
        original = MODULE.REQUIRED_CARD_KEYS
        MODULE.REQUIRED_CARD_KEYS = set(original) | {"__test_required_field__"}
        try:
            result = MODULE.check_pair(ROOT, "iclr2027")
        finally:
            MODULE.REQUIRED_CARD_KEYS = original
        self.assertTrue(any("required schema fields" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
