import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import p_idea  # noqa: E402


def card(**overrides):
    value = p_idea.template()
    value.update(overrides)
    value["dimensions"]["mechanism"] = {"status": "rated", "score": 0, "evidence": ["zero is observed"]}
    return value


class PIdeaTests(unittest.TestCase):
    def test_missing_is_not_zero_and_coverage_is_explicit(self):
        result = p_idea.score_card(card())
        self.assertEqual(result["dimensions"]["mechanism"]["score"], 0.0)
        self.assertEqual(result["dimensions"]["falsifiability"]["status"], "missing")
        self.assertAlmostEqual(result["coverage"], 0.45)
        self.assertEqual(result["raw_score"], 0.0)
        self.assertEqual(result["conservative_score"], 0.0)

    def test_invalid_rated_value_does_not_inflate_coverage(self):
        value = card()
        value["dimensions"]["mechanism"] = {"status": "rated", "score": 9, "evidence": ["out of range"]}
        result = p_idea.score_card(value)
        self.assertEqual(result["dimensions"]["mechanism"]["status"], "invalid")
        self.assertAlmostEqual(result["coverage"], 0.25)
        self.assertFalse(result["input_validation"]["valid"])
        self.assertTrue(any("score must be numeric" in error for error in result["input_validation"]["errors"]))

    def test_nonzero_dimension_requires_evidence_reference(self):
        value = card()
        value["dimensions"]["mechanism"] = {"status": "rated", "score": 2, "evidence": []}
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertFalse(result["input_validation"]["valid"])
        self.assertTrue(any("evidence must contain at least one reference" in error for error in result["input_validation"]["errors"]))

    def test_input_validation_reports_missing_fields_without_changing_score(self):
        value = card()
        value.pop("claim")
        value["gates"]["negative_control"] = "unknown-value"
        result = p_idea.score_card(value)
        self.assertFalse(result["input_validation"]["valid"])
        self.assertIn("missing required field: claim", result["input_validation"]["errors"])
        self.assertTrue(any("gates.negative_control" in error for error in result["input_validation"]["errors"]))
        self.assertEqual(result["status"], "STOP_OR_MERGE")

    def test_invalid_high_novelty_card_is_blocked_and_labeled(self):
        value = card()
        value.pop("claim")
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 2}
        for key in p_idea.WEIGHTS:
            if key != "novelty":
                value["dimensions"][key] = {"status": "rated", "score": 5, "evidence": ["e"]}
        result = p_idea.score_card(value)
        self.assertEqual(result["status"], "STOP_OR_MERGE")
        self.assertTrue(result["status_layers"]["input_validation_blocked"])

    def test_novelty_only_score_is_explicitly_labeled(self):
        value = p_idea.template()
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 2}
        result = p_idea.score_card(value)
        self.assertEqual(result["status_layers"]["score_quality"], "novelty_only_unvalidated")
        self.assertFalse(result["quality_ranking_eligible"])
        self.assertEqual(result["quality_exclusion_reason"], "novelty_only")

    def test_missing_novelty_does_not_inflate_quality_coverage(self):
        value = p_idea.template()
        value["novelty"] = {"status": "missing"}
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertEqual(result["idea_quality_details"]["novelty"]["status"], "missing")
        self.assertEqual(result["idea_quality_coverage"], 0.0)
        self.assertEqual(result["idea_quality_score"], 0.0)

    def test_invalid_dimension_is_not_reported_as_rated_on_dual_axis(self):
        value = card()
        value["dimensions"]["mechanism"] = {"status": "rated", "score": 9, "evidence": ["invalid"]}
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertEqual(result["dimensions"]["mechanism"]["status"], "invalid")
        self.assertEqual(result["idea_quality_details"]["mechanism"]["status"], "invalid")
        self.assertNotIn("mechanism", [k for k, v in result["idea_quality_details"].items() if v["status"] == "rated"])

    def test_axis_status_metadata_distinguishes_missing_from_zero(self):
        result = p_idea.score_card(p_idea.template(), include_sensitivity=False)
        self.assertEqual(result["idea_quality_score_status"], "partial")
        self.assertEqual(result["evidence_completion_score_status"], "missing")
        self.assertEqual(result["status_layers"]["primary_axes"]["evidence_completion_score_status"], "missing")

    def test_partial_evidence_gate_is_not_called_complete(self):
        value = card()
        value["gates"] = {gate: "pass" for gate in p_idea.GATES}
        value["gates"]["independent_holdout"] = "partial"
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertEqual(result["evidence_gate_status"], "partial")
        self.assertEqual(result["evidence_completion_score_status"], "partial")
        self.assertEqual(result["evidence_completion_details"]["independent_holdout"]["source_gate_status"], "partial")

    def test_gate_evidence_audit_exposes_unreferenced_pass(self):
        value = card(gate_evidence={"mechanism_causality": ["results/table-1"]})
        value["gates"]["mechanism_causality"] = "pass"
        value["gates"]["negative_control"] = "pass"
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertEqual(result["gate_evidence_audit"]["status"], "partial")
        self.assertIn("negative_control", result["gate_evidence_audit"]["missing_gates"])

    def test_strict_gate_evidence_blocks_unreferenced_gate_pass(self):
        value = card(gate_evidence_mode="strict")
        value["gates"]["mechanism_causality"] = "pass"
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertEqual(result["status"], "HIGH_SCORE_BLOCKED")
        self.assertTrue(result["status_layers"]["strict_gate_evidence_blocked"])

    def test_scope_manifest_overrides_declared_counts(self):
        value = card()
        value["scope"] = {
            "model_families": 99,
            "task_families": 99,
            "independent_dimensions": 99,
            "independent_holdout": True,
            "causal_intervention": True,
            "strong_baseline": True,
            "scope_manifest": {
                "model_ids": ["qwen3-8b"],
                "task_ids": ["boolq"],
                "independent_dimension_ids": ["time"]
            },
        }
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertFalse(result["status_layers"]["scope_flags"]["two_model_families"])
        self.assertEqual(result["scope_manifest_audit"]["counts"]["model_ids"], 1)

    def test_high_signal_missing_prior_map_is_a_novelty_grounding_blocker(self):
        value = card()
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 2}
        for key in p_idea.WEIGHTS:
            if key != "novelty":
                value["dimensions"][key] = {"status": "rated", "score": 5, "evidence": ["e"]}
        value["dimensions"]["value"] = {"status": "rated", "score": 5, "evidence": ["e"]}
        value["gates"] = {gate: "pass" for gate in p_idea.GATES}
        value["gates"]["nearest_prior_map"] = "unknown"
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertEqual(result["status"], "HIGH_SCORE_BLOCKED")
        self.assertTrue(result["status_layers"]["novelty_grounding_blocked"])
        self.assertIn("nearest_prior_map", result["status_layers"]["blocking_gates"])

    def test_application_card_requires_code_only_audit_contract(self):
        value = card(idea_type="application", execution_mode="code_only")
        result = p_idea.score_card(value)
        self.assertFalse(result["input_validation"]["valid"])
        self.assertIn("application cards require application_audit", result["input_validation"]["errors"])
        self.assertEqual(result["status"], "STOP_OR_MERGE")

    def test_application_card_accepts_code_only_contract_without_hardware_demo(self):
        value = card(
            idea_type="application",
            execution_mode="code_only",
            application_audit={
                "runnable_script": {"path": "scripts/run.py", "command": "python scripts/run.py --input fixture.json"},
                "inputs": ["fixture.json"],
                "metrics": ["macro_f1"],
                "baselines": ["majority baseline"],
                "negative_controls": ["shuffled labels"],
                "stop_conditions": ["stop if baseline is not exceeded"],
                "hardware_demo_required": False,
            },
        )
        result = p_idea.score_card(value)
        self.assertTrue(result["input_validation"]["valid"])
        self.assertEqual(result["execution_mode"], "code_only")
        self.assertEqual(result["application_audit"]["runnable_script"]["path"], "scripts/run.py")

    def test_dual_axis_keeps_idea_quality_separate_from_missing_evidence(self):
        value = p_idea.template()
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 1}
        for key, score in {"mechanism": 4, "falsifiability": 4, "value": 4, "feasibility": 4}.items():
            value["dimensions"][key] = {"status": "rated", "score": score, "evidence": ["idea-level justification"]}
        # The idea-quality/evidence-separation assertion assumes the causal
        # mechanism itself is specified. Other evidence gates remain missing.
        for gate in ("mechanism_causality", "causal_intervention", "falsifiability"):
            value["gates"][gate] = "pass"
        result = p_idea.score_card(value)
        self.assertGreaterEqual(result["idea_quality_score"], 70)
        self.assertLess(result["evidence_completion_score"], 55)
        self.assertEqual(result["status"], "IDEA_PROMISING_EVIDENCE_MISSING")
        self.assertIn("legacy_composite", result)

    def test_alias_causal_intervention_keeps_old_cards_usable(self):
        value = card(gates={"causal_intervention": "pass"})
        result = p_idea.score_card(value)
        self.assertEqual(result["gates"]["mechanism_causality"], "pass")

    def test_high_score_is_blocked_without_all_hard_gates(self):
        value = card()
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 2}
        for key in p_idea.WEIGHTS:
            if key != "novelty":
                value["dimensions"][key] = {"status": "rated", "score": 5, "evidence": ["e"]}
        value["gates"] = {gate: "pass" for gate in p_idea.GATES}
        value["scope"] = {"model_families": 2, "task_families": 2, "independent_dimensions": 3, "independent_holdout": True, "causal_intervention": True, "strong_baseline": True}
        value["gates"]["cross_task_external_validity"] = "unknown"
        result = p_idea.score_card(value)
        self.assertEqual(result["status"], "HIGH_SCORE_BLOCKED")
        self.assertIn("cross_task_external_validity", result["status_layers"]["blocking_gates"])
        self.assertGreater(result["status_layers"]["blocking_gate_count"], 0)

    def test_partial_gates_are_actionable_for_high_score_block(self):
        value = card()
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 2}
        for key in p_idea.WEIGHTS:
            if key != "novelty":
                value["dimensions"][key] = {"status": "rated", "score": 5, "evidence": ["e"]}
        value["gates"] = {gate: "pass" for gate in p_idea.GATES}
        value["gates"]["independent_holdout"] = "partial"
        value["gates"]["strong_baseline"] = "partial"
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertEqual(result["status"], "HIGH_SCORE_BLOCKED")
        self.assertIn("independent_holdout", result["status_layers"]["blocking_gates"])
        self.assertIn("strong_baseline", result["status_layers"]["blocking_gates"])

    def test_moderate_quality_is_observe_when_legacy_composite_is_low(self):
        value = card()
        value["novelty"]["core"] = {"new_problem": 1, "new_paradigm": 0, "insight": 2, "new_scenario": 1, "new_algorithm": 0}
        for key, score in {"mechanism": 3.5, "falsifiability": 3.5, "value": 3, "feasibility": 4}.items():
            value["dimensions"][key] = {"status": "rated", "score": score, "evidence": ["idea-level rationale"]}
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertGreaterEqual(result["idea_quality_score"], 55)
        self.assertLessEqual(result["conservative_score"], 40)
        self.assertEqual(result["status"], "OBSERVE")

    def test_moderate_quality_is_observe_across_entire_low_composite_band(self):
        value = card()
        value["novelty"]["core"] = {"new_problem": 1, "new_paradigm": 0, "insight": 2, "new_scenario": 1, "new_algorithm": 0}
        for key, score in {"mechanism": 4, "falsifiability": 4, "value": 3, "feasibility": 4}.items():
            value["dimensions"][key] = {"status": "rated", "score": score, "evidence": ["idea-level rationale"]}
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertGreaterEqual(result["idea_quality_score"], 55)
        self.assertGreater(result["conservative_score"], 40)
        self.assertLess(result["conservative_score"], 55)
        self.assertEqual(result["status"], "OBSERVE")

    def test_gate_audit_separates_unknown_partial_and_failed(self):
        value = card()
        value["gates"] = {gate: "pass" for gate in p_idea.GATES}
        value["gates"]["negative_control"] = "unknown"
        value["gates"]["artifact_controls"] = "partial"
        value["gates"]["strong_baseline"] = "fail"
        result = p_idea.score_card(value)
        layers = result["status_layers"]
        self.assertIn("negative_control", layers["unknown_gates"])
        self.assertIn("artifact_controls", layers["partial_gates"])
        self.assertIn("strong_baseline", layers["failed_gates"])
        self.assertIn("strong_baseline", layers["blocking_gates"])
        self.assertIn("negative_control", layers["blocking_gates"])
        self.assertNotIn("artifact_controls", layers["blocking_gates"])

        value["gates"]["nearest_prior_map"] = "unknown"
        result = p_idea.score_card(value)
        self.assertIn("nearest_prior_map", result["status_layers"]["unknown_gates"])
        self.assertIn("nearest_prior_map", result["status_layers"]["blocking_gates"])

    def test_string_false_scope_value_is_invalid_and_not_true(self):
        value = card()
        value["scope"]["independent_holdout"] = "false"
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertFalse(result["input_validation"]["valid"])
        self.assertFalse(result["status_layers"]["scope_flags"]["independent_holdout"])

    def test_mechanism_failure_blocks_promising_label(self):
        value = p_idea.template()
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 1}
        for key, score in {"mechanism": 4, "falsifiability": 4, "value": 4, "feasibility": 4}.items():
            value["dimensions"][key] = {"status": "rated", "score": score, "evidence": ["idea-level justification"]}
        value["gates"]["mechanism_causality"] = "fail"
        result = p_idea.score_card(value, include_sensitivity=False)
        self.assertNotEqual(result["status"], "IDEA_PROMISING_EVIDENCE_MISSING")
        self.assertEqual(result["status"], "HIGH_SCORE_BLOCKED")
        self.assertTrue(result["status_layers"]["mechanism_blocked"])

    def test_oral_candidate_requires_every_hard_gate_and_scope(self):
        value = card()
        value["stage"] = "draft"
        value["novelty"]["core"] = {"new_problem": 2, "new_paradigm": 2, "insight": 2, "new_scenario": 2, "new_algorithm": 2}
        for key in p_idea.WEIGHTS:
            if key != "novelty":
                value["dimensions"][key] = {"status": "rated", "score": 5, "evidence": ["e"]}
        value["gates"] = {gate: "pass" for gate in p_idea.GATES}
        value["scope"] = {"model_families": 2, "task_families": 2, "independent_dimensions": 3, "independent_holdout": True, "causal_intervention": True, "strong_baseline": True}
        result = p_idea.score_card(value)
        self.assertEqual(result["status"], "ORAL_BP_CANDIDATE")
        self.assertTrue(result["status_layers"]["oral_bp_requirements_met"])

    def test_reviewer_disagreement_is_recorded(self):
        value = card(reviewers=[{"novelty_score": 2, "mechanism": 1}, {"novelty_score": 8, "mechanism": 4}])
        result = p_idea.score_card(value)
        self.assertEqual(result["reviewer_disagreement"]["flag"], "REVIEWER_DISAGREEMENT")
        self.assertEqual(result["reviewer_disagreement"]["dimensions"]["novelty"]["range"], 6.0)

    def test_compare_emits_pair(self):
        left = p_idea.score_card(card(id="a"))
        right = p_idea.score_card(card(id="b"))
        pairs = p_idea.compare_cards([left, right])
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0]["winner"], "tie_within_3_points")
        self.assertIn("idea_quality_delta_left_minus_right", pairs[0])
        self.assertIn("evidence_completion_delta_left_minus_right", pairs[0])
        self.assertIn("primary_winner", pairs[0])
        self.assertIn("dual_axis_relation", pairs[0])

    def test_cli_template_and_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = tmp / "card.json"
            output = tmp / "result.json"
            subprocess.run([sys.executable, str(ROOT / "p_idea.py"), "template", "--output", str(source)], check=True)
            subprocess.run([sys.executable, str(ROOT / "p_idea.py"), "score", "--input", str(source), "--output", str(output)], check=True)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertTrue(payload["score_is_not_p_accept"])
            self.assertIn("weight_sensitivity", payload)
            self.assertEqual(payload["score_scale"]["idea_quality"]["max"], 100)
            self.assertEqual(payload["score_scale"]["evidence_completion"]["unit"], "percent")

    def test_load_cards_accepts_ledger_envelope(self):
        value = {"protocol": "ledger adapter", "cards": [card(id="wrapped")], "ledger_diagnostics": {"n_cards": 1}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            cards = p_idea.load_cards(path)
        self.assertEqual([item["id"] for item in cards], ["wrapped"])

    def test_score_preserves_ledger_diagnostics(self):
        value = card(id="ledger-row", ledger_diagnostics={
            "missing": ["mechanism"], "coverage": None,
            "blocking_gates": ["independent_holdout"],
        })
        result = p_idea.score_card(value)
        self.assertEqual(result["ledger_diagnostics"]["missing"], ["mechanism"])
        self.assertIn("independent_holdout", result["ledger_diagnostics"]["blocking_gates"])


if __name__ == "__main__":
    unittest.main()
