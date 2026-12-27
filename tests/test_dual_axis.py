from __future__ import annotations

import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("reevaluate_dual_axis", ROOT / "experiments" / "reevaluate_dual_axis.py")
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class DualAxisTests(unittest.TestCase):
    def test_summary_has_two_axes_and_strata(self):
        card = {
            "id": "X-1", "title": "x", "claim": "claim", "closest_prior": [],
            "novelty": {"routing_mode": "strict_novelty_ruler", "core": {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 1}, "pioneer_bonus": 0, "penalties": {}},
            "dimensions": {
                "mechanism": {"status": "rated", "score": 4, "evidence": ["e"]},
                "falsifiability": {"status": "rated", "score": 4, "evidence": ["e"]},
                "value": {"status": "rated", "score": 4, "evidence": ["e"]},
                "feasibility": {"status": "rated", "score": 4, "evidence": ["e"]},
            },
            "gates": {}, "scope": {},
        }
        import sys
        sys.path.insert(0, str(ROOT))
        import p_idea
        result = p_idea.score_card(card, include_sensitivity=False)
        summary = MODULE.summarize([result])
        self.assertIn("idea_quality", summary)
        self.assertIn("evidence_completion", summary)
        self.assertEqual(summary["strata_counts"]["top_quality_evidence_missing"], 1)

    def test_collection_prefers_rated_card_over_raw_ledger(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            raw = {"id": "X-1", "title": "x", "claim": "x"}
            rich = {"id": "X-1", "title": "x", "claim": "x", "novelty": {"core": {"insight": 1}}, "dimensions": {"mechanism": {"status": "rated", "score": 3}}}
            (root / "cards.json").write_text(json.dumps([rich]), encoding="utf-8")
            ledger = root / "ledger.json"; ledger.write_text(json.dumps({"cards": [raw]}), encoding="utf-8")
            cards, provenance = MODULE.load_collection([root], ledger)
            self.assertEqual(len(cards), 1)
            self.assertEqual(cards[0]["dimensions"]["mechanism"]["score"], 3)
            self.assertEqual(provenance["unique_ids"], 1)


if __name__ == "__main__":
    unittest.main()
