#!/usr/bin/env python3
"""P-Idea, an offline and deterministic research-idea triage CLI.

P-Idea computes a provisional innovation/triage score for LLM research ideas.
It never estimates a paper's acceptance probability. The implementation is
dependency-free so the same JSON card produces the same output offline.
"""
from __future__ import annotations

import argparse
import itertools
import json
import statistics
from pathlib import Path
from typing import Any, Iterable

PRODUCT_NAME = "评测Idea"
VERSION = "评测Idea v0.5 (Idea-Benchmark/P-Idea compatible)"
MAX_DIMENSION_SCORE = 5.0
WEIGHTS: dict[str, float] = {
    "novelty": 25.0,
    "mechanism": 20.0,
    "falsifiability": 15.0,
    "evidence_readiness": 15.0,
    "breadth": 10.0,
    "baseline_separation": 10.0,
    "feasibility": 5.0,
}
IDEA_QUALITY_WEIGHTS: dict[str, float] = {
    "novelty": 30.0,
    "mechanism": 25.0,
    "falsifiability": 20.0,
    "value": 15.0,
    "feasibility": 10.0,
}
EVIDENCE_COMPLETION_WEIGHTS: dict[str, float] = {
    "evidence_readiness": 20.0,
    "breadth": 15.0,
    "baseline_separation": 15.0,
    "causal_intervention": 15.0,
    "independent_holdout": 10.0,
    "negative_control": 10.0,
    "artifact_controls": 10.0,
    "reproducibility": 5.0,
}
# A quality score is eligible for the primary ranking only when it is based on
# more than a novelty-only signal and covers at least four of the five quality
# dimensions.  The raw axis remains available for diagnostics, but it is not a
# ranking score below this threshold.
MIN_PRIMARY_QUALITY_COVERAGE = 0.85
# Keep causal_intervention as a compatibility alias for v0.1 cards.
GATES = [
    "duplicate_check", "nearest_prior_map", "mechanism_causality",
    "causal_intervention", "falsifiability", "negative_control",
    "independent_holdout", "cross_task_external_validity", "strong_baseline",
    "artifact_controls", "reproducibility",
]
GATE_VALUES = {"pass", "partial", "fail", "unknown"}
CLAIM_CLASSES = {"method", "mechanism", "diagnostic", "benchmark", "application", "theory"}
GATE_EVIDENCE_MODES = {"diagnostic", "strict"}
# Novelty grounding is a hard gate. A missing nearest-prior map can otherwise
# let a high novelty number pass through without traceable comparison evidence.
CRITICAL_GATES = set(GATES)
REQUIRED_CARD_FIELDS = {
    "id", "title", "claim", "closest_prior", "novelty", "dimensions", "gates", "scope",
}
DIMENSION_FIELDS = tuple(name for name in WEIGHTS if name != "novelty") + ("value",)


def _number(value: Any, default: float = 0.0) -> float:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else default


def _strict_bool(value: Any) -> bool:
    """Read only real booleans as true/false."""
    return value if isinstance(value, bool) else False


def validate_card(card: Any) -> list[str]:
    """Return input issues without changing the score or status calculation."""
    if not isinstance(card, dict):
        return ["card must be a JSON object"]
    errors: list[str] = []
    for field in sorted(REQUIRED_CARD_FIELDS - set(card)):
        errors.append(f"missing required field: {field}")
    if "closest_prior" in card and not isinstance(card.get("closest_prior"), list):
        errors.append("closest_prior must be an array")
    novelty = card.get("novelty")
    if "novelty" in card and not isinstance(novelty, dict):
        errors.append("novelty must be an object")
    dimensions = card.get("dimensions")
    if "dimensions" in card and not isinstance(dimensions, dict):
        errors.append("dimensions must be an object")
    elif isinstance(dimensions, dict):
        for name in DIMENSION_FIELDS:
            cell = dimensions.get(name)
            if cell is None:
                continue
            if not isinstance(cell, dict):
                errors.append(f"dimensions.{name} must be an object")
                continue
            status = cell.get("status", "missing")
            if status == "rated":
                value = cell.get("score")
                if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= float(value) <= MAX_DIMENSION_SCORE:
                    errors.append(f"dimensions.{name}.score must be numeric in [0, 5] when rated")
                if "evidence" in cell and not isinstance(cell.get("evidence"), list):
                    errors.append(f"dimensions.{name}.evidence must be an array")
                elif isinstance(value, (int, float)) and not isinstance(value, bool) and float(value) > 0 and not cell.get("evidence"):
                    errors.append(f"dimensions.{name}.evidence must contain at least one reference when score is nonzero")
            elif status not in {"missing", "rated"}:
                errors.append(f"dimensions.{name}.status must be missing or rated")
    gates = card.get("gates")
    if "gates" in card and not isinstance(gates, dict):
        errors.append("gates must be an object")
    elif isinstance(gates, dict):
        for gate, value in gates.items():
            if gate in GATES and value not in GATE_VALUES:
                errors.append(f"gates.{gate} must be one of {sorted(GATE_VALUES)}")
    gate_evidence = card.get("gate_evidence")
    if gate_evidence is not None:
        if not isinstance(gate_evidence, dict):
            errors.append("gate_evidence must be an object")
        else:
            for gate, refs in gate_evidence.items():
                if gate in GATES and (not isinstance(refs, list) or not refs or not all(isinstance(ref, str) and ref.strip() for ref in refs)):
                    errors.append(f"gate_evidence.{gate} must be a non-empty string array")
    scope = card.get("scope")
    if "scope" in card and not isinstance(scope, dict):
        errors.append("scope must be an object")
    elif isinstance(scope, dict):
        for name in ("model_families", "task_families", "independent_dimensions"):
            if name in scope and (not isinstance(scope[name], (int, float)) or isinstance(scope[name], bool)):
                errors.append(f"scope.{name} must be numeric")
        for name in ("independent_holdout", "causal_intervention", "strong_baseline"):
            if name in scope and not isinstance(scope[name], bool):
                errors.append(f"scope.{name} must be boolean")
        manifest = scope.get("scope_manifest")
        if manifest is not None:
            if not isinstance(manifest, dict):
                errors.append("scope.scope_manifest must be an object")
            else:
                for name in ("model_ids", "task_ids", "independent_dimension_ids"):
                    if name in manifest and (not isinstance(manifest[name], list) or not manifest[name] or not all(isinstance(x, str) and x.strip() for x in manifest[name])):
                        errors.append(f"scope.scope_manifest.{name} must be a non-empty string array")
    novelty_obj = card.get("novelty")
    if isinstance(novelty_obj, dict) and "status" in novelty_obj and novelty_obj["status"] not in {"missing", "rated"}:
        errors.append("novelty.status must be missing or rated")
    idea_type = card.get("idea_type")
    execution_mode = card.get("execution_mode")
    if "stage" in card and card.get("stage") not in {"idea", "pilot", "draft"}:
        errors.append("stage must be idea, pilot, or draft")
    if "claim_class" in card and card.get("claim_class") not in CLAIM_CLASSES:
        errors.append(f"claim_class must be one of {sorted(CLAIM_CLASSES)}")
    if "gate_evidence_mode" in card and card.get("gate_evidence_mode") not in GATE_EVIDENCE_MODES:
        errors.append("gate_evidence_mode must be diagnostic or strict")
    if idea_type is not None and idea_type not in {"research", "application"}:
        errors.append("idea_type must be research or application")
    if execution_mode is not None and execution_mode not in {"code_only", "interactive_demo", "mixed"}:
        errors.append("execution_mode must be code_only, interactive_demo, or mixed")
    # Application ideas have a code-only execution contract. A live or
    # hardware demonstration is deliberately excluded from evidence gates.
    if idea_type == "application" or execution_mode == "code_only":
        if execution_mode != "code_only":
            errors.append("application cards require execution_mode=code_only")
        audit = card.get("application_audit")
        required_audit = ("runnable_script", "inputs", "metrics", "baselines", "negative_controls", "stop_conditions")
        if not isinstance(audit, dict):
            errors.append("application cards require application_audit")
        else:
            for field in required_audit:
                value = audit.get(field)
                if field == "runnable_script":
                    if not isinstance(value, dict) or not isinstance(value.get("path"), str) or not value.get("path") or not isinstance(value.get("command"), str) or not value.get("command"):
                        errors.append("application_audit.runnable_script requires path and command")
                elif not isinstance(value, list) or not value or not all(isinstance(item, str) and item.strip() for item in value):
                    errors.append(f"application_audit.{field} must be a non-empty string array")
            if audit.get("hardware_demo_required", False) is not False:
                errors.append("application_audit.hardware_demo_required must be false")
    return errors


def innovation_index(novelty: dict[str, Any] | None) -> tuple[int, dict[str, Any]]:
    """Return only P-Accept's innovation component on a 0--10 scale."""
    novelty = novelty or {}
    route = novelty.get("routing_mode", "strict_novelty_ruler")
    core = novelty.get("core", {}) or {}
    pioneer = _number(novelty.get("pioneer_bonus"))
    penalties = novelty.get("penalties", {}) or {}
    penalty = min(2.0, sum(max(0.0, _number(penalties.get(k))) for k in (
        "textbook_assembly_exercise", "artificial_closed_assumption_tautology",
        "zero_gain_overcomplexity",
    )))
    if route == "fallback_default":
        axes = novelty.get("benchmark_axes", {}) or {}
        base = sum(_number(v) for v in axes.values())
        return int(max(0.0, min(10.0, base - penalty))), {"route": route, "base": base, "penalty": penalty}
    if route == "analytical_diagnostic_route":
        gate_a_sum = sum(_number(core.get(k)) for k in ("new_problem", "new_paradigm", "insight"))
        base = gate_a_sum + _number(core.get("field_impact")) + pioneer
        return int(max(0.0, min(10.0, base - penalty))), {
            "route": route, "base": base, "penalty": penalty,
            "gate_a_sum": gate_a_sum, "gate_a_passed": gate_a_sum >= 5,
        }
    base = sum(_number(core.get(k)) for k in (
        "new_problem", "new_paradigm", "insight", "new_scenario", "new_algorithm",
    )) + pioneer
    return int(max(0.0, min(10.0, base - penalty))), {"route": route, "base": base, "penalty": penalty}


def _valid_dimension(cell: Any) -> tuple[bool, float | None, str]:
    if not isinstance(cell, dict):
        return False, None, "missing"
    status = str(cell.get("status", "missing"))
    value = cell.get("score")
    valid = status == "rated" and isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= float(value) <= MAX_DIMENSION_SCORE
    # A cell that claims to be rated but has an invalid value is neither a
    # measured zero nor missing evidence. Keep that distinction explicit so
    # dual-axis coverage and diagnostics cannot treat malformed input as rated.
    if status == "rated" and not valid:
        status = "invalid"
    return valid, float(value) if valid else None, status


def _novelty_present(novelty_obj: Any) -> bool:
    """Whether the novelty object contains an explicit assessable result."""
    return (
        isinstance(novelty_obj, dict)
        and novelty_obj.get("status", "rated") != "missing"
        and bool(novelty_obj.get("core") or novelty_obj.get("benchmark_axes"))
    )


def _gate_summary(card: dict[str, Any]) -> dict[str, str]:
    given = card.get("gates", {}) or {}
    result: dict[str, str] = {}
    for gate in GATES:
        value = given.get(gate)
        if value is None and gate == "mechanism_causality":
            value = given.get("causal_intervention")
        if value is None and gate == "causal_intervention":
            value = given.get("mechanism_causality")
        result[gate] = value if value in GATE_VALUES else "unknown"
    return result


def _gate_evidence_audit(card: dict[str, Any], gates: dict[str, str]) -> dict[str, Any]:
    """Report whether non-unknown gate states have traceable evidence refs.

    This is diagnostic in v0.3. It does not silently rewrite a gate or score,
    which preserves compatibility with older cards while making unsupported
    ``pass`` claims visible for the next strict-input revision.
    """
    manifest = card.get("gate_evidence", {})
    if not isinstance(manifest, dict):
        manifest = {}
    missing = []
    provided = []
    for gate, state in gates.items():
        refs = manifest.get(gate)
        if state == "unknown":
            continue
        if isinstance(refs, list) and refs and all(isinstance(ref, str) and ref.strip() for ref in refs):
            provided.append(gate)
        else:
            missing.append(gate)
    if not provided and not missing:
        status = "not_applicable"
    elif missing:
        status = "partial" if provided else "missing"
    else:
        status = "complete"
    return {"status": status, "provided_gates": provided, "missing_gates": missing}


def _scope_manifest_audit(scope: dict[str, Any]) -> dict[str, Any]:
    manifest = scope.get("scope_manifest") if isinstance(scope, dict) else None
    if not isinstance(manifest, dict):
        return {"status": "missing", "model_ids": [], "task_ids": [], "independent_dimension_ids": []}
    values = {
        "model_ids": list(dict.fromkeys(manifest.get("model_ids", []))) if isinstance(manifest.get("model_ids"), list) else [],
        "task_ids": list(dict.fromkeys(manifest.get("task_ids", []))) if isinstance(manifest.get("task_ids"), list) else [],
        "independent_dimension_ids": list(dict.fromkeys(manifest.get("independent_dimension_ids", []))) if isinstance(manifest.get("independent_dimension_ids"), list) else [],
    }
    return {
        "status": "complete" if all(values.values()) else "partial",
        **values,
        "counts": {name: len(items) for name, items in values.items()},
    }


def _scope_flags(scope: dict[str, Any]) -> dict[str, bool]:
    manifest = _scope_manifest_audit(scope)
    counts = manifest.get("counts", {})
    model_count = counts.get("model_ids", _number(scope.get("model_families"))) if manifest.get("status") != "missing" else _number(scope.get("model_families"))
    task_count = counts.get("task_ids", _number(scope.get("task_families"))) if manifest.get("status") != "missing" else _number(scope.get("task_families"))
    dimension_count = counts.get("independent_dimension_ids", _number(scope.get("independent_dimensions"))) if manifest.get("status") != "missing" else _number(scope.get("independent_dimensions"))
    return {
        "two_model_families": int(model_count) >= 2,
        "two_task_families": int(task_count) >= 2,
        "third_independent_dimension": int(dimension_count) >= 3,
        "independent_holdout": _strict_bool(scope.get("independent_holdout", False)),
        "causal_intervention": _strict_bool(scope.get("causal_intervention", False)),
        "strong_baseline": _strict_bool(scope.get("strong_baseline", False)),
    }


def _weighted_score(card: dict[str, Any], weights: dict[str, float]) -> tuple[float, float, dict[str, Any]]:
    novelty, _ = innovation_index(card.get("novelty", {}))
    novelty_obj = card.get("novelty")
    novelty_present = _novelty_present(novelty_obj)
    dimensions = card.get("dimensions", {}) or {}
    weighted = 0.0
    rated_weight = 0.0
    details: dict[str, Any] = {}
    # Sensitivity scenarios perturb a single weight. Renormalize here so their
    # conservative scores remain comparable with the 0--100 baseline.
    normalizer = 100.0 / sum(weights.values()) if weights and sum(weights.values()) else 1.0
    for name, weight in weights.items():
        effective_weight = weight * normalizer
        if name == "novelty":
            details[name] = {"status": "rated" if novelty_present else "missing", "score": novelty if novelty_present else None, "max": 10, "weight": effective_weight, "evidence_count": 0}
            if novelty_present:
                weighted += effective_weight * novelty / 10.0
                rated_weight += effective_weight
            continue
        valid, score, status = _valid_dimension(dimensions.get(name, {}))
        cell = dimensions.get(name, {}) if isinstance(dimensions.get(name, {}), dict) else {}
        details[name] = {
            # A malformed rated cell must not inflate coverage. Keep it
            # visible as invalid so the reviewer can repair the card.
            "status": status if valid or status != "rated" else "invalid",
            "score": score if valid else None,
            "max": MAX_DIMENSION_SCORE, "weight": effective_weight,
            "evidence_count": len(cell.get("evidence", []) or []),
        }
        if valid and score is not None:
            weighted += effective_weight * score / MAX_DIMENSION_SCORE
            rated_weight += effective_weight
    coverage = rated_weight / sum(weights.values()) if weights else 0.0
    raw_score = weighted / coverage if coverage else 0.0
    return raw_score, weighted, details


def _axis_from_components(components: dict[str, tuple[str, float | None, float]], weights: dict[str, float]) -> tuple[float, float, dict[str, Any]]:
    """Return raw, conservative and component details for a separate axis."""
    weighted = 0.0
    rated_weight = 0.0
    details: dict[str, Any] = {}
    for name, (status, score, maximum) in components.items():
        weight = weights[name]
        valid = status == "rated" and score is not None and 0 <= float(score) <= maximum
        details[name] = {"status": "rated" if valid else status, "score": float(score) if valid else None, "max": maximum, "weight": weight}
        if valid:
            weighted += weight * float(score) / maximum
            rated_weight += weight
    coverage = rated_weight / 100.0
    raw = weighted / coverage if coverage else 0.0
    return round(raw, 2), round(weighted, 2), details


def _gate_component(gates: dict[str, str], gate: str) -> tuple[str, float | None, float]:
    status = gates.get(gate, "unknown")
    if status == "pass":
        return "rated", 5.0, 5.0
    if status == "partial":
        return "rated", 2.5, 5.0
    if status == "fail":
        return "rated", 0.0, 5.0
    return "missing", None, 5.0


def _dual_axis_scores(card: dict[str, Any], novelty: int, gates: dict[str, str]) -> dict[str, Any]:
    dimensions = card.get("dimensions", {}) or {}
    def dimension(name: str) -> tuple[str, float | None, float]:
        valid, score, status = _valid_dimension(dimensions.get(name, {}))
        return ("rated", score, MAX_DIMENSION_SCORE) if valid else (status, None, MAX_DIMENSION_SCORE)
    novelty_obj = card.get("novelty")
    novelty_status = "rated" if _novelty_present(novelty_obj) else "missing"
    quality_components = {
        # Do not manufacture a rated zero when a ledger/card explicitly marks
        # novelty as missing. This keeps quality coverage honest.
        "novelty": (novelty_status, float(novelty) if novelty_status == "rated" else None, 10.0),
        "mechanism": dimension("mechanism"),
        "falsifiability": dimension("falsifiability"),
        "value": dimension("value"),
        "feasibility": dimension("feasibility"),
    }
    quality_raw, quality_conservative, quality_details = _axis_from_components(quality_components, IDEA_QUALITY_WEIGHTS)
    evidence_components = {
        "evidence_readiness": dimension("evidence_readiness"),
        "breadth": dimension("breadth"),
        "baseline_separation": dimension("baseline_separation"),
        "causal_intervention": _gate_component(gates, "causal_intervention"),
        "independent_holdout": _gate_component(gates, "independent_holdout"),
        "negative_control": _gate_component(gates, "negative_control"),
        "artifact_controls": _gate_component(gates, "artifact_controls"),
        "reproducibility": _gate_component(gates, "reproducibility"),
    }
    evidence_raw, evidence_conservative, evidence_details = _axis_from_components(evidence_components, EVIDENCE_COMPLETION_WEIGHTS)
    def axis_status(details: dict[str, Any]) -> str:
        rated_weight = sum(float(cell["weight"]) for cell in details.values() if cell.get("status") == "rated")
        if rated_weight <= 0:
            return "missing"
        if rated_weight < 100:
            return "partial"
        return "complete"
    evidence_gate_states = [gates[name] for name in ("causal_intervention", "independent_holdout", "negative_control", "artifact_controls", "reproducibility")]
    if any(state in {"fail", "unknown"} for state in evidence_gate_states):
        evidence_gate_status = "blocked"
    elif any(state == "partial" for state in evidence_gate_states):
        evidence_gate_status = "partial"
    else:
        evidence_gate_status = "complete"
    evidence_score_status = axis_status(evidence_details)
    if evidence_score_status != "missing" and evidence_gate_status in {"blocked", "partial"}:
        evidence_score_status = evidence_gate_status
    for name, gate_name in {
        "causal_intervention": "causal_intervention",
        "independent_holdout": "independent_holdout",
        "negative_control": "negative_control",
        "artifact_controls": "artifact_controls",
        "reproducibility": "reproducibility",
    }.items():
        evidence_details[name]["source_gate_status"] = gates[gate_name]
    return {
        # Quality is reported as the evidence-conditioned raw axis so an
        # unfinished experiment does not silently become a low-quality idea.
        # Coverage and the conservative companion remain explicit.
        "idea_quality_score": quality_raw,
        "idea_quality_raw_score": quality_raw,
        "idea_quality_conservative_score": quality_conservative,
        "idea_quality_coverage": round(sum(v["weight"] for v in quality_details.values() if v["status"] == "rated") / 100.0, 3),
        "idea_quality_score_status": axis_status(quality_details),
        "idea_quality_details": quality_details,
        "evidence_completion_score": evidence_conservative,
        "evidence_completion_raw_score": evidence_raw,
        "evidence_completion_coverage": round(sum(v["weight"] for v in evidence_details.values() if v["status"] == "rated") / 100.0, 3),
        "evidence_completion_score_status": evidence_score_status,
        "evidence_gate_status": evidence_gate_status,
        "evidence_completion_details": evidence_details,
    }


def _sensitivity(card: dict[str, Any]) -> dict[str, Any]:
    scenarios: list[dict[str, Any]] = []
    for changed in (None, "novelty", "mechanism", "falsifiability", "evidence_readiness"):
        directions = (("baseline", 1.0),) if changed is None else (("up20", 1.2), ("down20", 0.8))
        for label, factor in directions:
            weights = dict(WEIGHTS)
            scenario = "baseline" if changed is None else f"{changed}_{label}"
            if changed:
                weights[changed] *= factor
            raw, conservative, _ = _weighted_score(card, weights)
            scenarios.append({"scenario": scenario, "raw_score": round(raw, 2), "conservative_score": round(conservative, 2)})
    scores = [row["conservative_score"] for row in scenarios]
    return {
        "method": "one-factor weight perturbation by +/-20 percent",
        "scenarios": scenarios,
        "conservative_range": [round(min(scores), 2), round(max(scores), 2)] if scores else [0.0, 0.0],
    }


def _reviewer_disagreement(card: dict[str, Any]) -> dict[str, Any]:
    reviewers = card.get("reviewers", card.get("reviewer_ratings", [])) or []
    if not isinstance(reviewers, list) or len(reviewers) < 2:
        return {"n_reviewers": len(reviewers) if isinstance(reviewers, list) else 0, "status": "not_recorded", "dimensions": {}}
    rows: dict[str, list[float]] = {name: [] for name in WEIGHTS}
    for reviewer in reviewers:
        if not isinstance(reviewer, dict):
            continue
        if isinstance(reviewer.get("novelty_score"), (int, float)):
            rows["novelty"].append(float(reviewer["novelty_score"]))
        for name in WEIGHTS:
            if name == "novelty":
                continue
            cell = reviewer.get("dimensions", {}).get(name, reviewer.get(name)) if isinstance(reviewer.get("dimensions", {}), dict) else reviewer.get(name)
            if isinstance(cell, dict):
                cell = cell.get("score")
            if isinstance(cell, (int, float)):
                rows[name].append(float(cell))
    result: dict[str, Any] = {}
    for name, values in rows.items():
        if len(values) >= 2:
            result[name] = {"n": len(values), "mean": round(statistics.mean(values), 3), "stdev": round(statistics.pstdev(values), 3), "min": min(values), "max": max(values), "range": round(max(values) - min(values), 3)}
    ranges = [v["range"] for v in result.values()]
    return {"n_reviewers": len(reviewers), "status": "recorded", "dimensions": result, "max_dimension_range": max(ranges) if ranges else 0.0, "flag": "REVIEWER_DISAGREEMENT" if any(r > 2 for r in ranges) else "within_2_points"}


def _classify_status(conservative: float, novelty: int, gates: dict[str, str], scope: dict[str, Any], idea_quality: float | None = None, evidence_completion: float | None = None, stage: str = "idea") -> tuple[str, dict[str, Any]]:
    flags = _scope_flags(scope)
    critical_fail = any(gates[g] == "fail" for g in CRITICAL_GATES)
    critical_unknown = any(gates[g] == "unknown" for g in CRITICAL_GATES)
    all_pass = all(gates[g] == "pass" for g in GATES)
    broad_scope = all(flags[k] for k in ("two_model_families", "two_task_families", "third_independent_dimension"))
    # The v0.3 primary axes govern the oral gate. The legacy composite is
    # retained as a diagnostic and must not silently veto a two-axis decision.
    oral_requirements = stage == "draft" and novelty >= 7 and (idea_quality is None or idea_quality >= 85) and (evidence_completion is None or evidence_completion >= 85) and all_pass and broad_scope and all(flags[k] for k in ("independent_holdout", "causal_intervention", "strong_baseline"))
    mechanism_blocked = any(gates[g] in {"fail", "unknown"} for g in ("mechanism_causality", "causal_intervention", "falsifiability"))
    if gates["duplicate_check"] == "fail":
        status = "STOP_OR_MERGE"
    elif idea_quality is not None and idea_quality >= 70 and evidence_completion is not None and evidence_completion < 55 and not mechanism_blocked:
        status = "IDEA_PROMISING_EVIDENCE_MISSING"
    elif idea_quality is not None and idea_quality >= 70 and (critical_fail or critical_unknown):
        # A high-quality idea with an unverified or failed hard gate is
        # blocked for evidence. Legacy conservative_score must not collapse
        # this case into STOP_OR_MERGE, which loses the distinction between
        # “promising but blocked” and “merge/stop”.
        status = "HIGH_SCORE_BLOCKED"
    elif conservative <= 40:
        # The legacy composite treats every missing evidence cell as zero. Do
        # not let that diagnostic veto a moderately credible idea. Keep truly
        # weak ideas in STOP_OR_MERGE, while ideas with an independently
        # assessed quality axis of at least 55 remain OBSERVE until evidence
        # improves.
        status = "OBSERVE" if idea_quality is not None and idea_quality >= 55 else "STOP_OR_MERGE"
    elif evidence_completion is not None and evidence_completion >= 70 and idea_quality is not None and idea_quality < 55 and not (critical_fail or critical_unknown):
        status = "EVIDENCE_READY"
    elif idea_quality is not None and idea_quality >= 70 and evidence_completion is not None and evidence_completion >= 70 and (critical_fail or critical_unknown or not all_pass):
        status = "HIGH_SCORE_BLOCKED"
    elif conservative < 55:
        # Continue the two-axis policy for the rest of the low legacy band.
        # A moderate quality signal should remain observable even when the
        # composite is depressed by missing evidence fields.
        status = "OBSERVE" if idea_quality is not None and idea_quality >= 55 else "STOP_OR_MERGE"
    elif critical_fail or critical_unknown:
        status = "HIGH_SCORE_BLOCKED" if conservative >= 70 else "OBSERVE"
    elif conservative < 70:
        status = "OBSERVE"
    elif conservative < 85:
        status = "RESEARCH_READY"
    elif oral_requirements:
        status = "ORAL_BP_CANDIDATE"
    else:
        status = "HIGH_SCORE_BLOCKED"
    failed_gates = [gate for gate, value in gates.items() if value == "fail"]
    unknown_gates = [gate for gate, value in gates.items() if value == "unknown"]
    partial_gates = [gate for gate, value in gates.items() if value == "partial"]
    novelty_grounding_status = gates["nearest_prior_map"]
    novelty_grounding_blocked = novelty_grounding_status in {"fail", "unknown"}
    # A missing prior map is a novelty-grounding blocker once an idea has a
    # high-quality signal. Keep low-score cards compatible with the legacy
    # audit, while preventing a promising/high-score card from hiding this
    # specific gap among non-blocking diagnostics.
    high_signal = conservative >= 70 or (idea_quality is not None and idea_quality >= 70)
    # Expose concrete evidence gaps so HIGH_SCORE_BLOCKED is actionable.
    blocking_gates = [
        gate for gate in GATES
        if gate in CRITICAL_GATES and (gate in failed_gates or gate in unknown_gates)
    ]
    if novelty_grounding_blocked and high_signal and "nearest_prior_map" not in blocking_gates:
        blocking_gates.append("nearest_prior_map")
    # A high-quality card can be blocked by partial gates even when there are
    # no explicit fail/unknown values. Surface those partial gates as the
    # actionable completion list instead of returning an unexplained
    # HIGH_SCORE_BLOCKED status.
    if status == "HIGH_SCORE_BLOCKED" and not blocking_gates and partial_gates:
        blocking_gates.extend(partial_gates)
    return status, {
        "score_band": "low" if conservative < 55 else "moderate" if conservative < 70 else "high" if conservative < 85 else "very_high",
        "evidence_band": "sparse" if not flags["independent_holdout"] else "complete" if all_pass else "developing",
        "gate_band": "failed" if critical_fail else "complete" if all_pass else "partial",
        "critical_fail": critical_fail, "critical_unknown": critical_unknown, "all_gates_pass": all_pass,
        "mechanism_blocked": mechanism_blocked,
        "failed_gates": failed_gates, "unknown_gates": unknown_gates,
        "partial_gates": partial_gates, "blocking_gates": blocking_gates,
        "blocking_gate_count": len(blocking_gates),
        "novelty_grounding_status": novelty_grounding_status,
        "novelty_grounding_blocked": novelty_grounding_blocked,
        "stage": stage, "broad_scope": broad_scope, "oral_bp_requirements_met": oral_requirements,
        "scope_manifest": _scope_manifest_audit(scope),
        "scope_flags": flags,
    }


def score_card(card: dict[str, Any], include_sensitivity: bool = True) -> dict[str, Any]:
    if not isinstance(card, dict):
        raise TypeError("card must be a JSON object")
    input_errors = validate_card(card)
    novelty, novelty_meta = innovation_index(card.get("novelty", {}))
    raw_score, conservative_score, details = _weighted_score(card, WEIGHTS)
    rated_weight = sum(float(cell["weight"]) for cell in details.values() if cell.get("status") == "rated")
    coverage = rated_weight / 100.0
    gates = _gate_summary(card)
    gate_evidence_audit = _gate_evidence_audit(card, gates)
    strict_gate_evidence = card.get("gate_evidence_mode", "diagnostic") == "strict"
    dual_axis = _dual_axis_scores(card, novelty, gates)
    stage = card.get("stage", "idea")
    status, layers = _classify_status(conservative_score, novelty, gates, card.get("scope", {}) or {}, dual_axis["idea_quality_score"], dual_axis["evidence_completion_score"], stage)
    # A malformed card is not eligible for research triage. Keep its numeric
    # diagnostics visible for repair, but force a blocked state so a high
    # novelty component cannot mask missing required fields.
    if input_errors:
        status = "STOP_OR_MERGE"
        layers["input_validation_blocked"] = True
        layers["input_validation_errors"] = input_errors
    elif strict_gate_evidence and gate_evidence_audit["missing_gates"]:
        status = "HIGH_SCORE_BLOCKED"
        layers["strict_gate_evidence_blocked"] = True
        layers["strict_gate_evidence_missing_gates"] = gate_evidence_audit["missing_gates"]
    non_novelty = [name for name in dual_axis["idea_quality_details"] if name != "novelty"]
    novelty_only = bool(dual_axis["idea_quality_details"].get("novelty", {}).get("status") == "rated") and all(
        dual_axis["idea_quality_details"][name].get("status") in {"missing", "invalid"} for name in non_novelty
    )
    layers["score_quality"] = "novelty_only_unvalidated" if novelty_only else "mixed_or_evidence_rated"
    quality_coverage = float(dual_axis["idea_quality_coverage"])
    if novelty_only:
        quality_ranking_eligible = False
        quality_exclusion_reason = "novelty_only"
    elif quality_coverage < MIN_PRIMARY_QUALITY_COVERAGE:
        quality_ranking_eligible = False
        quality_exclusion_reason = "quality_coverage_below_0.85"
    else:
        quality_ranking_eligible = True
        quality_exclusion_reason = None
    if input_errors:
        quality_ranking_eligible = False
        quality_exclusion_reason = "input_validation"
    layers["quality_ranking_eligible"] = quality_ranking_eligible
    layers["quality_exclusion_reason"] = quality_exclusion_reason
    layers["quality_ranking_policy"] = "exclude novelty-only, input-invalid, and quality coverage below 0.85"
    layers["primary_axes"] = {
        "idea_quality_score": dual_axis["idea_quality_score"],
        "idea_quality_score_status": dual_axis["idea_quality_score_status"],
        "evidence_completion_score": dual_axis["evidence_completion_score"],
        "evidence_completion_score_status": dual_axis["evidence_completion_score_status"],
        "evidence_gate_status": dual_axis["evidence_gate_status"],
        "quality_ranking_eligible": quality_ranking_eligible,
        "quality_exclusion_reason": quality_exclusion_reason,
        "interpretation": "Use the two axes for primary triage. Legacy composite fields remain for compatibility.",
    }
    result: dict[str, Any] = {
        "protocol": VERSION, "id": card.get("id"), "title": card.get("title"),
        "stage": card.get("stage", "idea"),
        "claim_class": card.get("claim_class"),
        "p_accept_innovation": {"score_0_10": novelty, **novelty_meta},
        "score_scale": {
            "idea_quality": {"min": 0, "max": 100, "unit": "percent", "interpretation": "descriptive ordinal score"},
            "evidence_completion": {"min": 0, "max": 100, "unit": "percent", "interpretation": "descriptive completion score"},
            "n0_innovation": {"min": 0, "max": 10, "unit": "points", "percent_equivalent": True},
        },
        "idea_score": round(conservative_score, 2), "raw_score": round(raw_score, 2),
        "conservative_score": round(conservative_score, 2), "coverage": round(coverage, 3),
        "legacy_composite": {"idea_score": round(conservative_score, 2), "raw_score": round(raw_score, 2), "coverage": round(coverage, 3), "note": "Compatibility composite. Do not use as the sole primary ranking."},
        "idea_quality_score": dual_axis["idea_quality_score"],
        "idea_quality_raw_score": dual_axis["idea_quality_raw_score"],
        "idea_quality_conservative_score": dual_axis["idea_quality_conservative_score"],
        "idea_quality_coverage": dual_axis["idea_quality_coverage"],
        "idea_quality_score_status": dual_axis["idea_quality_score_status"],
        "idea_quality_details": dual_axis["idea_quality_details"],
        "quality_ranking_eligible": quality_ranking_eligible,
        "quality_exclusion_reason": quality_exclusion_reason,
        "evidence_completion_score": dual_axis["evidence_completion_score"],
        "evidence_completion_raw_score": dual_axis["evidence_completion_raw_score"],
        "evidence_completion_coverage": dual_axis["evidence_completion_coverage"],
        "evidence_completion_score_status": dual_axis["evidence_completion_score_status"],
        "evidence_gate_status": dual_axis["evidence_gate_status"],
        "evidence_completion_details": dual_axis["evidence_completion_details"],
        "status": status, "status_layers": layers, "dimensions": details,
        "gates": gates, "scope": card.get("scope", {}) or {},
        "scope_manifest_audit": _scope_manifest_audit(card.get("scope", {}) or {}),
        "gate_evidence_audit": gate_evidence_audit,
        "gate_evidence_mode": card.get("gate_evidence_mode", "diagnostic"),
        "reviewer_disagreement": _reviewer_disagreement(card),
        "input_validation": {"valid": not input_errors, "errors": input_errors},
        "execution_mode": card.get("execution_mode"),
        "application_audit": card.get("application_audit") if card.get("idea_type") == "application" or card.get("execution_mode") == "code_only" else None,
        "score_is_not_p_accept": True,
    }
    # Preserve provenance from batch ledger adapters so missingness, claimed
    # coverage, and blocking gates remain visible after scoring.
    if isinstance(card.get("ledger_diagnostics"), dict):
        result["ledger_diagnostics"] = card["ledger_diagnostics"]
    if include_sensitivity:
        result["weight_sensitivity"] = _sensitivity(card)
    return result


def load_cards(path: str | Path) -> list[dict[str, Any]]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        # Ledger adapters and other batch producers may wrap cards with
        # provenance and diagnostics. Preserve the envelope on disk while
        # scoring its cards through the normal batch path.
        if isinstance(value.get("cards"), list):
            return value["cards"]
        return [value]
    raise ValueError("input JSON must be an object or an array")


def write_json(path: str | Path, value: Any) -> None:
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def compare_cards(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    def axis_winner(delta: float, threshold: float = 3.0) -> str:
        return "tie_within_3_points" if abs(delta) < threshold else ("left" if delta > 0 else "right")
    for left, right in itertools.combinations(results, 2):
        delta = float(left["conservative_score"]) - float(right["conservative_score"])
        quality_delta = float(left["idea_quality_score"]) - float(right["idea_quality_score"])
        evidence_delta = float(left["evidence_completion_score"]) - float(right["evidence_completion_score"])
        quality_winner = axis_winner(quality_delta)
        evidence_winner = axis_winner(evidence_delta)
        if quality_winner == evidence_winner and quality_winner in {"left", "right"}:
            dual_axis_relation = f"{quality_winner}_dominates"
            primary_winner = quality_winner
        elif quality_winner == "tie_within_3_points" and evidence_winner != "tie_within_3_points":
            dual_axis_relation = "evidence_axis_only"
            primary_winner = evidence_winner
        elif evidence_winner == "tie_within_3_points" and quality_winner != "tie_within_3_points":
            dual_axis_relation = "quality_axis_only"
            primary_winner = quality_winner
        elif quality_winner == evidence_winner == "tie_within_3_points":
            dual_axis_relation = "tie_or_close"
            primary_winner = "tie_within_3_points"
        else:
            dual_axis_relation = "tradeoff"
            primary_winner = "tradeoff_or_tie"
        legacy_winner = axis_winner(delta)
        pairs.append({
            "left": left.get("id"), "right": right.get("id"),
            "left_status": left.get("status"), "right_status": right.get("status"),
            "conservative_score_delta_left_minus_right": round(delta, 2),
            "raw_score_delta_left_minus_right": round(float(left["raw_score"]) - float(right["raw_score"]), 2),
            "innovation_delta_left_minus_right": left["p_accept_innovation"]["score_0_10"] - right["p_accept_innovation"]["score_0_10"],
            "idea_quality_delta_left_minus_right": round(quality_delta, 2),
            "evidence_completion_delta_left_minus_right": round(evidence_delta, 2),
            "idea_quality_winner": left.get("id") if quality_winner == "left" else right.get("id") if quality_winner == "right" else quality_winner,
            "evidence_completion_winner": left.get("id") if evidence_winner == "left" else right.get("id") if evidence_winner == "right" else evidence_winner,
            "dual_axis_relation": dual_axis_relation,
            "primary_winner": left.get("id") if primary_winner == "left" else right.get("id") if primary_winner == "right" else primary_winner,
            # Keep the legacy winner field for old consumers. The explicit
            # disagreement flag prevents it from being mistaken for the
            # dual-axis decision.
            "winner": "tie_within_3_points" if legacy_winner == "tie_within_3_points" else (left.get("id") if legacy_winner == "left" else right.get("id")),
            "legacy_winner": left.get("id") if legacy_winner == "left" else right.get("id") if legacy_winner == "right" else legacy_winner,
            "legacy_primary_disagreement": legacy_winner in {"left", "right"} and primary_winner in {"left", "right"} and legacy_winner != primary_winner,
            "status_note": "Pairwise comparison is diagnostic and does not replace evidence gates.",
        })
    return pairs


def template() -> dict[str, Any]:
    return {
        "id": "example_id", "title": "One-sentence LLM research idea", "domain": "LLM research",
        "claim": "A falsifiable claim with a predicted direction and boundary", "stage": "idea", "claim_class": "method", "gate_evidence_mode": "diagnostic",
        "closest_prior": [{"citation": f"Primary paper {i}", "delta": "Exact difference", "evidence": "URL or local locator"} for i in range(1, 4)],
        "novelty": {"routing_mode": "strict_novelty_ruler", "core": {"new_problem": 0, "new_paradigm": 0, "insight": 0, "new_scenario": 0, "new_algorithm": 0, "field_impact": 0}, "pioneer_bonus": 0, "penalties": {"textbook_assembly_exercise": 0, "artificial_closed_assumption_tautology": 0, "zero_gain_overcomplexity": 0}},
        "dimensions": {name: {"status": "missing", "score": None, "evidence": []} for name in DIMENSION_FIELDS},
        "gates": {gate: "unknown" for gate in GATES},
        "scope": {"model_families": 0, "task_families": 0, "independent_dimensions": 0, "independent_holdout": False, "causal_intervention": False, "strong_baseline": False},
        "reviewers": [], "idea_type": "research",
    }


def main(argv: Iterable[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="idea-benchmark", description="评测Idea offline LLM research-idea triage. idea-benchmark and p-idea remain compatibility commands. Never outputs P(Accept).")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("score", "score one card or a JSON array"), ("batch", "score a JSON array of cards"), ("compare", "score cards and emit all pairwise comparisons")):
        cmd = sub.add_parser(name, help=help_text); cmd.add_argument("--input", required=True); cmd.add_argument("--output", required=True); cmd.add_argument("--no-sensitivity", action="store_true")
    template_parser = sub.add_parser("template", help="write a blank card"); template_parser.add_argument("--output", required=True)
    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.command == "template":
        write_json(args.output, template()); return
    cards = load_cards(args.input)
    results = [score_card(card, include_sensitivity=not args.no_sensitivity) for card in cards]
    if args.command == "compare":
        write_json(args.output, {"protocol": VERSION, "items": results, "pairs": compare_cards(results), "score_is_not_p_accept": True})
    elif args.command == "batch" or len(results) > 1:
        write_json(args.output, results)
    else:
        write_json(args.output, results[0])


if __name__ == "__main__":
    main()

