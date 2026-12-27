import json
from pathlib import Path

import pytest

from experiments.run_idea_agent import build_prompt, evaluate, merge_reviews, parse_object, validate_review


ROOT = Path(__file__).resolve().parents[1]


def load_card():
    return json.loads((ROOT / "examples" / "application_code_only_card.json").read_text(encoding="utf-8"))


def load_review():
    return json.loads((ROOT / "examples" / "idea_agent_review.json").read_text(encoding="utf-8"))


def test_agent_offline_evaluation_keeps_two_axes_and_no_accept_probability():
    result = evaluate(load_card(), load_review())
    score = result["score_result"]
    assert result["product_name"] == "评测Idea"
    assert result["p_accept_emitted"] is False
    assert result["acceptance_probability_emitted"] is False
    assert 0 <= score["idea_quality_score"] <= 100
    assert score["evidence_completion_score"] == 0.0
    assert score["score_is_not_p_accept"] is True
    assert score["input_validation"]["valid"] is True


def test_agent_does_not_upgrade_missing_evidence_from_experiment_plan():
    result = evaluate(load_card(), load_review())
    details = result["score_result"]["evidence_completion_details"]
    assert details["evidence_readiness"]["status"] == "missing"
    assert details["baseline_separation"]["status"] == "missing"
    assert result["score_input"]["gates"]["causal_intervention"] == "unknown"


def test_agent_review_contract_rejects_missing_gate():
    review = load_review()
    review["gate_audit"].pop("reproducibility")
    errors = validate_review(review)
    assert any("gate_audit.reproducibility" in error for error in errors)


def test_prompt_is_blind_to_review_targets_and_acceptance_probability():
    card = load_card()
    card["reviewer_average"] = 8.5
    card["decision"] = "Accept"
    prompt = build_prompt(card)
    assert "8.5" not in prompt
    assert '"decision":"Accept"' not in prompt
    assert "P(Accept)" in prompt
    assert "INPUT_CARD" in prompt


def test_parse_object_accepts_fenced_json():
    parsed = parse_object("```json\n{\"review_summary\": \"ok\"}\n```")
    assert parsed["review_summary"] == "ok"


def test_invalid_quality_score_is_rejected():
    review = load_review()
    review["quality_dimensions"]["mechanism"]["score"] = 9
    errors = validate_review(review)
    assert any("quality_dimensions.mechanism.score" in error for error in errors)


def test_ensemble_records_disagreement_and_averages_quality():
    first = load_review()
    second = load_review()
    second["quality_dimensions"]["mechanism"]["score"] = 4.0
    merged, meta = merge_reviews([first, second])
    assert merged["quality_dimensions"]["mechanism"]["score"] == 3.4
    assert meta["status"] == "ensemble"
    assert meta["dimensions"]["mechanism"]["range"] == 1.2
    assert "model_comparison" in merged
