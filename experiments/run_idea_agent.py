#!/usr/bin/env python3
"""Structured Codex-backed agent for judging one research idea.

The agent is deliberately split into two stages.  Codex produces a structured
review of the idea and proposes quality-side cells.  The local deterministic
``p_idea.score_card`` function then computes every score and status.  The model
never sees public-review targets and is never asked for an acceptance
probability.  Experimental evidence is copied only from the input card, so a
model's prose cannot turn missing evidence into completed evidence.
"""
from __future__ import annotations

import argparse
import copy
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import p_idea

ENDPOINT = "https://agent-team-api.lingjing-os.cn/v1/responses"
DEFAULT_MODEL = "gpt-6.3-astra"
PROTOCOL = "评测Idea agent v0.6"
QUALITY_FIELDS = ("mechanism", "falsifiability", "value", "feasibility")
EVIDENCE_FIELDS = ("evidence_readiness", "breadth", "baseline_separation")
GATE_FIELDS = tuple(p_idea.GATES)


def get_token(credential_script: Path) -> str:
    powershell = r"C:\WINDOWS\System32\WindowsPowerShell\v1.0\powershell.exe"
    token = subprocess.check_output(
        [powershell, "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(credential_script)],
        text=True,
    ).strip()
    if not token:
        raise RuntimeError("Codex credential script returned an empty token")
    return token


def _card_view(card: dict[str, Any]) -> dict[str, Any]:
    """Return the blind input view used in the Codex prompt.

    Reviewer targets, decisions, and review text are intentionally removed.
    Existing dimensions/gates are shown as claimed input evidence so the model
    can challenge them, while the scorer later decides what is countable.
    """
    allowed = {
        "id", "title", "domain", "claim", "abstract", "keywords", "stage",
        "claim_class", "closest_prior", "novelty", "dimensions", "gates",
        "gate_evidence", "scope", "evaluation_surface", "idea_type",
        "execution_mode", "application_audit",
    }
    view = {k: card[k] for k in allowed if k in card}
    view.pop("reviewers", None)
    view.pop("reviewer_ratings", None)
    view.pop("reviewer_average", None)
    view.pop("decision", None)
    view.pop("acceptance_probability", None)
    view.pop("p_accept", None)
    return view


def build_prompt(card: dict[str, Any]) -> str:
    view = _card_view(card)
    return (
        "You are the structured reviewer for the product 评测Idea. "
        "Judge one LLM/VLM research idea at idea stage. Use only INPUT_CARD. "
        "Do not use reviewer scores, decisions, acceptance rates, or external lookup. "
        "Do not output P(Accept) or any acceptance probability. "
        "Separate idea quality from evidence completion. A clear hypothesis can have "
        "high quality while missing experiments. Do not claim an experiment was run. "
        "For quality dimensions, give provisional 0-5 judgments with short rationales "
        "anchored to fields in INPUT_CARD. For evidence dimensions and hard gates, "
        "report only what is explicitly supported by INPUT_CARD. If unsupported, use "
        "status=missing or gate=unknown. Produce JSON only with exactly these top-level keys:\n"
        "{\n"
        "  \"problem\": {\"statement\": str, \"importance\": str},\n"
        "  \"novelty\": {\"routing_mode\": \"strict_novelty_ruler\", \"core\": {\"new_problem\": 0-2, \"new_paradigm\": 0-2, \"insight\": 0-2, \"new_scenario\": 0-2, \"new_algorithm\": 0-2, \"field_impact\": 0-4}, \"pioneer_bonus\": 0-2, \"penalties\": {\"textbook_assembly_exercise\": 0-1, \"artificial_closed_assumption_tautology\": 0-1, \"zero_gain_overcomplexity\": 0-1}, \"rationale\": str, \"confidence\": 0-1},\n"
        "  \"nearest_prior_analysis\": {\"strongest_overlap\": str, \"delta\": str, \"missing_search\": bool, \"confidence\": 0-1},\n"
        "  \"mechanism_analysis\": {\"hypothesis\": str, \"causal_chain\": [str], \"intervention\": str, \"alternative_explanations\": [str], \"confidence\": 0-1},\n"
        "  \"falsifiability\": {\"prediction\": str, \"strongest_counterexample\": str, \"stop_condition\": str, \"confidence\": 0-1},\n"
        "  \"experiment_plan\": {\"minimal_experiment\": str, \"metrics\": [str], \"baselines\": [str], \"negative_controls\": [str], \"holdouts\": [str]},\n"
        "  \"quality_dimensions\": {each of mechanism/falsifiability/value/feasibility: {\"score\": 0-5, \"rationale\": str, \"evidence\": [str]}},\n"
        "  \"evidence_audit\": {each of evidence_readiness/breadth/baseline_separation: {\"status\": \"rated\" or \"missing\", \"score\": 0-5 or null, \"evidence\": [str]}},\n"
        "  \"gate_audit\": {each gate name: \"pass\", \"partial\", \"fail\", or \"unknown\"},\n"
        "  \"scope_audit\": {\"model_families\": number, \"task_families\": number, \"independent_dimensions\": number, \"independent_holdout\": bool, \"causal_intervention\": bool, \"strong_baseline\": bool},\n"
        "  \"uncertainties\": [str], \"review_summary\": str\n"
        "}\nINPUT_CARD=" + json.dumps(view, ensure_ascii=False, separators=(",", ":"))
    )


def extract_text(envelope: dict[str, Any]) -> str:
    texts: list[str] = []
    for item in envelope.get("output", []) or []:
        for content in item.get("content", []) or []:
            if content.get("type") in {"output_text", "text"} and isinstance(content.get("text"), str):
                texts.append(content["text"])
    return "\n".join(texts)


def parse_object(text: str) -> dict[str, Any]:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("Codex response did not contain a JSON object")
    value = json.loads(text[start:end + 1])
    if not isinstance(value, dict):
        raise ValueError("Codex output object expected")
    return value


def _bounded(value: Any, lo: float, hi: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    value = float(value)
    if not lo <= value <= hi:
        raise ValueError(f"{name} outside [{lo}, {hi}]")
    return value


def validate_review(review: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in ("problem", "novelty", "nearest_prior_analysis", "mechanism_analysis", "falsifiability", "experiment_plan", "quality_dimensions", "evidence_audit", "gate_audit", "scope_audit", "uncertainties", "review_summary"):
        if key not in review:
            errors.append(f"missing review key: {key}")
    quality = review.get("quality_dimensions", {})
    if not isinstance(quality, dict):
        errors.append("quality_dimensions must be an object")
    else:
        for name in QUALITY_FIELDS:
            cell = quality.get(name)
            if not isinstance(cell, dict):
                errors.append(f"quality_dimensions.{name} must be an object")
                continue
            try:
                _bounded(cell.get("score"), 0, 5, f"quality_dimensions.{name}.score")
            except ValueError as exc:
                errors.append(str(exc))
            if not isinstance(cell.get("evidence", []), list):
                errors.append(f"quality_dimensions.{name}.evidence must be an array")
    novelty = review.get("novelty", {})
    if not isinstance(novelty, dict):
        errors.append("novelty must be an object")
    else:
        core = novelty.get("core", {})
        for name, hi in (("new_problem", 2), ("new_paradigm", 2), ("insight", 2), ("new_scenario", 2), ("new_algorithm", 2), ("field_impact", 4)):
            try:
                _bounded(core.get(name), 0, hi, f"novelty.core.{name}")
            except ValueError as exc:
                errors.append(str(exc))
        for name, hi in (("pioneer_bonus", 2), ("textbook_assembly_exercise", 1), ("artificial_closed_assumption_tautology", 1), ("zero_gain_overcomplexity", 1)):
            source = novelty.get("pioneer_bonus") if name == "pioneer_bonus" else novelty.get("penalties", {}).get(name)
            try:
                _bounded(source, 0, hi, f"novelty.{name}")
            except ValueError as exc:
                errors.append(str(exc))
    gates = review.get("gate_audit", {})
    if not isinstance(gates, dict):
        errors.append("gate_audit must be an object")
    else:
        for gate in GATE_FIELDS:
            if gates.get(gate) not in p_idea.GATE_VALUES:
                errors.append(f"gate_audit.{gate} must be one of {sorted(p_idea.GATE_VALUES)}")
    return errors


def _cell(score: float, rationale: str, evidence: list[str]) -> dict[str, Any]:
    return {"status": "rated", "score": round(score, 3), "evidence": [str(x) for x in evidence if str(x).strip()], "provenance": "codex_idea_judgment", "rationale": rationale}


def review_to_card(card: dict[str, Any], review: dict[str, Any]) -> dict[str, Any]:
    """Merge a review into a scoreable card without upgrading evidence claims."""
    merged = dict(card)
    novelty = review["novelty"]
    merged["novelty"] = {
        "status": "rated",
        "routing_mode": "strict_novelty_ruler",
        "core": {k: float(novelty["core"][k]) for k in ("new_problem", "new_paradigm", "insight", "new_scenario", "new_algorithm", "field_impact")},
        "pioneer_bonus": float(novelty.get("pioneer_bonus", 0)),
        "penalties": {k: float(novelty.get("penalties", {}).get(k, 0)) for k in ("textbook_assembly_exercise", "artificial_closed_assumption_tautology", "zero_gain_overcomplexity")},
    }
    dimensions = dict(merged.get("dimensions", {}) or {})
    quality = review.get("quality_dimensions", {})
    for name in QUALITY_FIELDS:
        cell = quality[name]
        dimensions[name] = _cell(float(cell["score"]), str(cell.get("rationale", "")), cell.get("evidence", []))
    # Evidence completion is never upgraded by the model's proposed plan. Keep
    # explicit input evidence and missing statuses exactly as supplied.
    for name in EVIDENCE_FIELDS:
        if name not in dimensions:
            dimensions[name] = {"status": "missing", "score": None, "evidence": []}
    merged["dimensions"] = dimensions
    original_gates = card.get("gates", {}) if isinstance(card.get("gates", {}), dict) else {}
    merged["gates"] = {gate: original_gates.get(gate, "unknown") for gate in GATE_FIELDS}
    merged["scope"] = dict(card.get("scope", {}) or {})
    merged["agent_review"] = review
    return merged


def call_codex(card: dict[str, Any], token: str, model: str, retries: int = 1) -> tuple[dict[str, Any], dict[str, Any]]:
    prompt = build_prompt(card)
    body = {"model": model, "input": [{"role": "user", "content": [{"type": "input_text", "text": prompt}]}], "reasoning": {"effort": "medium"}, "max_output_tokens": 5000, "store": False}
    request = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode("utf-8"), headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"}, method="POST")
    last_error = ""
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                envelope = json.loads(response.read().decode("utf-8"))
            if envelope.get("status") != "completed":
                raise RuntimeError(f"Codex response status={envelope.get('status')}")
            review = parse_object(extract_text(envelope))
            errors = validate_review(review)
            if errors:
                raise ValueError("invalid review: " + "; ".join(errors))
            return review, {"status": "ok", "attempt": attempt + 1, "model": envelope.get("model", model), "response_id": envelope.get("id"), "prompt_sha256": __import__("hashlib").sha256(prompt.encode("utf-8")).hexdigest()}
        except Exception as exc:
            last_error = str(exc)
            if attempt < retries:
                time.sleep(2 ** attempt)
    raise RuntimeError(last_error)


def merge_reviews(reviews: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Average numeric quality judgments and expose model disagreement.

    Textual analysis is kept from the first model for a stable audit trail.
    The score is based on the mean of independent Codex judgments, while the
    per-dimension range and standard deviation remain visible.  Evidence and
    gates are still copied from the input card by ``review_to_card``.
    """
    if not reviews:
        raise ValueError("at least one review is required")
    if len(reviews) == 1:
        return reviews[0], {"n_models": 1, "status": "single_model", "dimensions": {}}
    merged = copy.deepcopy(reviews[0])
    disagreement: dict[str, Any] = {}
    for name in QUALITY_FIELDS:
        values = [float(review["quality_dimensions"][name]["score"]) for review in reviews]
        mean = sum(values) / len(values)
        variance = sum((value - mean) ** 2 for value in values) / len(values)
        cell = merged["quality_dimensions"][name]
        cell["score"] = round(mean, 3)
        cell["rationale"] = "Ensemble mean of independent Codex judgments. " + str(cell.get("rationale", ""))
        disagreement[name] = {"n": len(values), "mean": round(mean, 3), "stdev": round(variance ** 0.5, 3), "range": round(max(values) - min(values), 3), "values": [round(value, 3) for value in values]}
    for name, hi in (("new_problem", 2), ("new_paradigm", 2), ("insight", 2), ("new_scenario", 2), ("new_algorithm", 2), ("field_impact", 4)):
        values = [float(review["novelty"]["core"][name]) for review in reviews]
        mean = sum(values) / len(values)
        merged["novelty"]["core"][name] = round(mean, 3)
        disagreement[f"novelty.core.{name}"] = {"n": len(values), "mean": round(mean, 3), "stdev": round((sum((value - mean) ** 2 for value in values) / len(values)) ** 0.5, 3), "range": round(max(values) - min(values), 3), "values": [round(value, 3) for value in values]}
    merged["review_summary"] = "Ensemble of %d independent Codex reviews. %s" % (len(reviews), merged.get("review_summary", ""))
    merged["model_comparison"] = disagreement
    return merged, {"n_models": len(reviews), "status": "ensemble", "dimensions": disagreement}


def evaluate(card: dict[str, Any], review: dict[str, Any], meta: dict[str, Any] | None = None) -> dict[str, Any]:
    errors = validate_review(review)
    if errors:
        raise ValueError("invalid review: " + "; ".join(errors))
    merged = review_to_card(card, review)
    score = p_idea.score_card(merged)
    return {
        "protocol": PROTOCOL,
        "product_name": "评测Idea",
        "id": card.get("id"),
        "title": card.get("title"),
        "model": (meta or {}).get("model", "offline_review") ,
        "review_metadata": meta or {"status": "offline_review"},
        "analysis": review,
        "score_input": merged,
        "score_result": score,
        "p_accept_emitted": False,
        "acceptance_probability_emitted": False,
        "quality_interpretation": "provisional structured idea judgment, not P(Accept)",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="评测Idea structured Codex agent for one idea")
    ap.add_argument("--input", type=Path, required=True, help="one idea card JSON")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--review", type=Path, help="offline Codex review JSON")
    ap.add_argument("--credential-script", type=Path, default=Path(r"C:\Users\zrx\AppData\Local\CodexCLI-Lingjing\credential.ps1"))
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--models", nargs="+", help="optional independent Codex models for an ensemble")
    args = ap.parse_args()
    card = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(card, dict):
        raise SystemExit("input must be one JSON object")
    if args.review:
        review = json.loads(args.review.read_text(encoding="utf-8"))
        result = evaluate(card, review, {"status": "offline_review", "model": "offline_review"})
    else:
        token = get_token(args.credential_script)
        models = args.models or [args.model]
        reviews, metas = [], []
        for model in models:
            current_review, current_meta = call_codex(card, token, model)
            reviews.append(current_review)
            metas.append(current_meta)
        review, ensemble_meta = merge_reviews(reviews)
        ensemble_meta["models"] = [meta.get("model", model) for meta, model in zip(metas, models)]
        ensemble_meta["children"] = metas
        result = evaluate(card, review, ensemble_meta)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"id": result["id"], "title": result["title"], "idea_quality_score": result["score_result"].get("idea_quality_score"), "evidence_completion_score": result["score_result"].get("evidence_completion_score"), "status": result["score_result"].get("status"), "output": str(args.output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
