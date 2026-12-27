#!/usr/bin/env python3
"""Re-score a P-Idea card collection with the v0.3 dual-axis output."""
from __future__ import annotations

import argparse
import json
import statistics
import glob
import os
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import p_idea  # noqa: E402


def load(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("cards"), list):
        return payload["cards"]
    if isinstance(payload, dict) and isinstance(payload.get("ideas"), list):
        return [_normalize_application_legacy(row) for row in payload["ideas"]]
    raise ValueError("input must be a list or cards envelope")


def _normalize_application_legacy(row: dict) -> dict:
    """Map the batch7 application envelope without inventing evidence."""
    if isinstance(row.get("dimensions"), dict):
        return row
    legacy = row.get("local_idea_score_v1", {}) or {}
    details = legacy.get("dimension_details", {}) or {}
    dims = {}
    for name in ("mechanism", "falsifiability", "evidence_readiness", "breadth", "baseline_separation", "feasibility"):
        cell = details.get(name, {}) or {}
        dims[name] = {"status": cell.get("status", "missing"), "score": cell.get("score"), "evidence": []}
    novelty_score = legacy.get("novelty")
    novelty = {"routing_mode": "fallback_default", "benchmark_axes": {"legacy_novelty_score": novelty_score} if isinstance(novelty_score, (int, float)) else {}, "pioneer_bonus": 0, "penalties": {}}
    audit = {
        "runnable_script": {"path": row.get("code_entry", "batch7/application_runner.py"), "command": row.get("code_entry", "python application_runner.py")},
        "inputs": [str(row.get("input_data", "input fixture"))],
        "metrics": [str(row.get("output_metrics", "output metrics"))],
        "baselines": [str(row.get("baseline", "baseline"))],
        "negative_controls": [str(row.get("negative_control", "negative control"))],
        "stop_conditions": [str(row.get("stop_condition", "stop condition"))],
        "hardware_demo_required": False,
    }
    neighbors = row.get("nearest_neighbors") or ["legacy batch7 prior"]
    if isinstance(neighbors, str):
        neighbors = [neighbors]
    return {
        "id": row.get("id"), "title": row.get("title", ""), "domain": row.get("application_domain", "LLM application"),
        "claim": row.get("counterintuitive_prediction") or row.get("simple_value") or row.get("title", ""),
        "stage": "idea", "idea_type": "application", "execution_mode": "code_only", "application_audit": audit,
        "closest_prior": [{"citation": str(x), "delta": "legacy batch7 prior map", "evidence": "batch7 envelope"} for x in neighbors][:3],
        "novelty": novelty, "dimensions": dims, "gates": legacy.get("gates", row.get("hard_gate", {})) or {}, "scope": {},
        "_source_normalization": "batch7_application_envelope",
    }


def card_completeness(card: dict) -> tuple[int, int, int]:
    dims = card.get("dimensions") if isinstance(card.get("dimensions"), dict) else {}
    rated = sum(isinstance(v, dict) and v.get("status") == "rated" for v in dims.values())
    novelty = int(isinstance(card.get("novelty"), dict) and bool(card.get("novelty", {}).get("core") or card.get("novelty", {}).get("benchmark_axes")))
    required = sum(field in card for field in ("claim", "closest_prior", "gates", "scope"))
    return (rated, novelty, required)


def load_collection(roots: list[Path], ledger: Path | None) -> tuple[list[dict], dict]:
    candidates: dict[str, list[dict]] = {}
    paths: list[str] = []
    for root in roots:
        for filename in sorted(root.glob("*.json")):
            name = filename.name.lower()
            if not any(token in name for token in ("card", "ideas", "apps")) or "score" in name:
                continue
            try:
                rows = load(filename)
            except (OSError, json.JSONDecodeError, ValueError):
                continue
            paths.append(str(filename))
            for card in rows:
                if card.get("id"):
                    candidates.setdefault(str(card["id"]), []).append(card)
    if ledger and ledger.exists():
        rows = load(ledger); paths.append(str(ledger))
        for card in rows:
            if card.get("id"):
                candidates.setdefault(str(card["id"]), []).append(card)
    selected = [max(rows, key=card_completeness) for rows in candidates.values()]
    incomplete = [card["id"] for card in selected if card_completeness(card)[0] == 0 and not card.get("dimensions")]
    return selected, {"source_files": paths, "occurrences": sum(len(rows) for rows in candidates.values()), "unique_ids": len(candidates), "incomplete_selected_ids": incomplete, "selection_policy": "prefer the representation with the most rated dimensions, then explicit novelty and required provenance fields"}


def summarize(results: list[dict]) -> dict:
    quality = [float(x["idea_quality_score"]) for x in results]
    evidence = [float(x["evidence_completion_score"]) for x in results]
    eligible = [x for x in results if bool(x.get("quality_ranking_eligible"))]
    actionable = [x for x in eligible if x.get("input_validation", {}).get("valid", False) and x.get("status") != "STOP_OR_MERGE" and x.get("gates", {}).get("duplicate_check") != "fail"]
    eligible_quality = [float(x["idea_quality_score"]) for x in eligible]
    eligible_evidence = [float(x["evidence_completion_score"]) for x in eligible]
    strata = {
        "top_quality_evidence_missing": [x["id"] for x in results if x["idea_quality_score"] >= 70 and x["evidence_completion_score"] < 55],
        "evidence_high_quality_ordinary": [x["id"] for x in results if x["evidence_completion_score"] >= 70 and x["idea_quality_score"] < 55],
        "both_axes_high_blocked": [x["id"] for x in results if x["idea_quality_score"] >= 70 and x["evidence_completion_score"] >= 70 and x["status"] == "HIGH_SCORE_BLOCKED"],
    }
    summary = {
        "n": len(results),
        "idea_quality": {"min": min(quality, default=0), "median": statistics.median(quality) if quality else 0, "max": max(quality, default=0), "mean": round(statistics.mean(quality), 3) if quality else 0},
        "evidence_completion": {"min": min(evidence, default=0), "median": statistics.median(evidence) if evidence else 0, "max": max(evidence, default=0), "mean": round(statistics.mean(evidence), 3) if evidence else 0},
        "status_counts": dict(Counter(x["status"] for x in results)),
        "score_quality_counts": dict(Counter(x["status_layers"].get("score_quality") for x in results)),
        "strata_counts": {k: len(v) for k, v in strata.items()},
        "strata_examples": {k: v[:20] for k, v in strata.items()},
        "invalid_cards": sum(not x["input_validation"]["valid"] for x in results),
    }
    summary["primary_ranking_policy"] = {
        "exclude": ["novelty_only", "input_validation", "quality_coverage_below_0.85", "STOP_OR_MERGE", "duplicate_check=fail"],
        "minimum_quality_coverage": p_idea.MIN_PRIMARY_QUALITY_COVERAGE,
        "eligible_count": len(eligible),
        "actionable_count": len(actionable),
        "excluded_count": len(results) - len(eligible),
        "excluded_by_reason": dict(Counter(x.get("quality_exclusion_reason") for x in results if not x.get("quality_ranking_eligible"))),
    }
    summary["eligible_population"] = {
        "n": len(eligible),
        "idea_quality": {"min": min(eligible_quality, default=0), "median": statistics.median(eligible_quality) if eligible_quality else 0, "max": max(eligible_quality, default=0), "mean": round(statistics.mean(eligible_quality), 3) if eligible_quality else 0},
        "evidence_completion": {"min": min(eligible_evidence, default=0), "median": statistics.median(eligible_evidence) if eligible_evidence else 0, "max": max(eligible_evidence, default=0), "mean": round(statistics.mean(eligible_evidence), 3) if eligible_evidence else 0},
        "idea_quality_exact_counts": dict(Counter(f"{x:.2f}" for x in eligible_quality)),
        "evidence_completion_exact_counts": dict(Counter(f"{x:.2f}" for x in eligible_evidence)),
        "status_counts": dict(Counter(x["status"] for x in eligible)),
    }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    parser.add_argument("--root", action="append", type=Path, default=[])
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.root or args.ledger:
        cards, provenance = load_collection(args.root, args.ledger)
    elif args.input:
        cards = load(args.input); provenance = {"source_files": [str(args.input)], "occurrences": len(cards), "unique_ids": len({c.get('id') for c in cards}), "incomplete_selected_ids": [], "selection_policy": "single input"}
    else:
        parser.error("provide --input or --root/--ledger")
    results = [p_idea.score_card(card, include_sensitivity=False) for card in cards]
    payload = {"protocol": "P-Idea v0.3 dual-axis", "score_is_not_p_accept": True, "provenance": provenance, "items": results, "summary": summarize(results)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
