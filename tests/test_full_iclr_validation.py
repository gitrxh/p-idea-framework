import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("full_iclr", ROOT / "experiments" / "run_iclr_full_pidea_validation.py")
full_iclr = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(full_iclr)


def test_abstract_screen_keeps_evidence_missing_and_is_not_rank_eligible():
    score = full_iclr.score_abstract_only(
        {"title": "Causal intervention for language models", "abstract": "We propose a new mechanism and evaluate it on two benchmarks with ablations.", "keywords": "LLM"},
        {"causal": 1, "intervention": 1, "language": 2, "models": 2, "propose": 1, "new": 1, "mechanism": 1, "evaluate": 1, "benchmarks": 1, "ablations": 1, "llm": 1},
    )
    assert score["status"] == "ABSTRACT_ONLY_DIAGNOSTIC"
    assert score["evidence_completion"] is None
    assert score["primary_ranking_eligible"] is False


def test_empty_abstract_is_missing_not_zero():
    score = full_iclr.score_abstract_only({"title": "", "abstract": "", "keywords": ""}, {})
    assert score["status"] == "INPUT_MISSING"
    assert score["n0_innovation"] is None
    assert score["idea_quality_proxy"] is None


def test_score_role_is_diagnostic_only():
    assert "P(Accept)" not in full_iclr.__doc__
