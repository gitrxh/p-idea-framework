#!/usr/bin/env python3
"""Convert the overnight Markdown idea ledger into P-Idea batch cards.

The adapter is deliberately conservative. Ledger rows become cards with missing
scores and unknown gates unless the row explicitly supplies evidence. Ledger
metadata is retained under ``ledger_diagnostics`` so coverage and blockers are
not lost during conversion.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
from pathlib import Path
from typing import Any


DIMENSIONS = (
    "mechanism", "falsifiability", "evidence_readiness", "breadth",
    "baseline_separation", "feasibility",
)
GATES = (
    "duplicate_check", "nearest_prior_map", "mechanism_causality",
    "causal_intervention", "falsifiability", "negative_control",
    "independent_holdout", "cross_task_external_validity", "strong_baseline",
    "artifact_controls", "reproducibility",
)
EVIDENCE_LEVELS = {"missing", "mock_only", "single_model", "cross_model", "real_task", "unclassified"}
STOPWORDS = {
    "the", "and", "for", "with", "from", "into", "under", "only", "may", "can",
    "的", "与", "在", "和", "对", "中", "将", "把", "或", "一个", "模型", "任务",
}


def _cells(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip().replace("\\|", "|") for cell in text.split("|")]


def _key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def parse_markdown_table(text: str) -> tuple[list[str], list[dict[str, str]]]:
    """Return normalized headers and rows from the first Markdown table."""
    lines = [line for line in text.splitlines() if line.lstrip().startswith("|")]
    for index, line in enumerate(lines[:-1]):
        headers = _cells(line)
        normalized = [_key(header) for header in headers]
        if "id" not in normalized or not any("idea" in item or "mechanism" in item for item in normalized):
            continue
        rows: list[dict[str, str]] = []
        for candidate in lines[index + 1 :]:
            cells = _cells(candidate)
            if not cells or all(set(cell) <= {"-", ":", " "} for cell in cells):
                continue
            if len(cells) < len(normalized):
                cells += [""] * (len(normalized) - len(cells))
            row = {normalized[pos]: cells[pos] for pos in range(len(normalized))}
            if row.get("id") and row["id"].lower() not in {"id", "---"}:
                rows.append(row)
        return normalized, rows
    raise ValueError("no Markdown ledger table with an ID and idea/mechanism column found")


def _first(row: dict[str, str], *names: str) -> str:
    for name in names:
        value = row.get(name, "").strip()
        if value:
            return value
    return ""


def _parse_coverage(value: str) -> float | None:
    if not value or value.lower() in {"missing", "unknown", "none", "-"}:
        return None
    cleaned = value.strip().rstrip("%")
    try:
        number = float(cleaned)
    except ValueError:
        return None
    if value.strip().endswith("%"):
        number /= 100.0
    return round(number, 3) if 0 <= number <= 1 else None


def _list_value(value: str) -> list[str]:
    if not value or value.lower() in {"missing", "unknown", "none", "-"}:
        return []
    return [item.strip() for item in re.split(r"[,;、]", value) if item.strip()]


def infer_evidence_level(row: dict[str, str]) -> str:
    explicit = _first(row, "evidence_level", "evidence_tier", "evidence_layer").lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "mock": "mock_only", "mockonly": "mock_only", "single": "single_model",
        "cross": "cross_model", "crossmodel": "cross_model", "real": "real_task",
        "realtask": "real_task",
    }
    explicit = aliases.get(explicit, explicit)
    if explicit in EVIDENCE_LEVELS:
        return explicit
    status = _first(row, "p_idea_status", "status").lower()
    evidence = _first(row, "evidence_pilot", "evidence", "pilot").lower()
    if "missing" in evidence or status in {"", "missing", "unknown"} and evidence in {"", "unknown", "none", "-"}:
        return "missing"
    if "mock" in evidence or "cpu/api" in evidence or "synthetic" in evidence or "pilot" in status:
        return "mock_only"
    if re.search(r"\b(single|one|1)\s*model\b", evidence):
        return "single_model"
    if any(token in evidence for token in ("cross-model", "cross model", "two model", "multiple model")):
        return "cross_model"
    if any(token in evidence for token in ("real task", "real-task", "production", "live task")):
        return "real_task"
    return "unclassified"


def _tokens(value: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]{2,}", value.lower())
    return {token for token in tokens if token not in STOPWORDS and len(token) > 1}


def duplicate_candidates(cards: list[dict[str, Any]], threshold: float = 0.5) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    token_rows = []
    for card in cards:
        ledger = card.get("ledger_diagnostics", {})
        token_rows.append(_tokens(f"{card.get('title', '')} {ledger.get('nearest_overlap', '')}"))
    for left, right in itertools.combinations(range(len(cards)), 2):
        union = token_rows[left] | token_rows[right]
        if not union:
            continue
        similarity = len(token_rows[left] & token_rows[right]) / len(union)
        if similarity >= threshold:
            candidates.append({
                "left_id": cards[left].get("id"), "right_id": cards[right].get("id"),
                "token_jaccard": round(similarity, 3), "action": "review_alias_or_merge",
            })
    return candidates


def row_to_card(row: dict[str, str], source: str) -> dict[str, Any]:
    idea = _first(row, "idea_mechanism", "idea", "mechanism", "title") or row.get("id", "ledger_candidate")
    simple_value = _first(row, "simple_value", "value", "claim")
    overlap = _first(row, "nearest_overlap", "overlap", "nearest_prior")
    evidence = _first(row, "evidence_pilot", "evidence", "pilot")
    next_falsifier = _first(row, "next_falsifier", "falsifier", "next_test")
    pidea_status = _first(row, "p_idea_status", "status") or "missing"
    score_match = re.search(r"score\s*([0-9]+(?:\.[0-9]+)?)", pidea_status, flags=re.IGNORECASE)
    ledger_score = float(score_match.group(1)) if score_match else None
    coverage_raw = _first(row, "coverage")
    coverage = _parse_coverage(coverage_raw)
    explicit_missing = _list_value(_first(row, "missing", "missing_evidence"))
    # Ledger coverage is provenance metadata. It is not a dimension-level
    # rating, so every score field remains missing until a card edit maps
    # evidence to that field explicitly.
    unmapped_score_fields = ["novelty", *DIMENSIONS]
    missing = sorted(set(explicit_missing) | set(unmapped_score_fields))
    blocking = _list_value(_first(row, "blocking_gates", "blocking_gate", "blockers"))
    evidence_level = infer_evidence_level(row)
    evaluation_surface_raw = _first(row, "evaluation_surface", "evaluation", "surface")
    closest_prior_source_count = 1 if overlap else 0
    prior_text = overlap or "nearest prior map not supplied in ledger"
    return {
        "id": row.get("id", "ledger_candidate"),
        "title": idea,
        "domain": "LLM/VLM research",
        "claim": simple_value or f"Ledger claim for {idea}",
        "stage": "idea",
        "evaluation_surface": {
            "status": "provided" if evaluation_surface_raw else "missing",
            "description": evaluation_surface_raw or None,
            "model_families": [],
            "task_families": [],
            "independent_dimensions": [],
        },
        "closest_prior": [
            {"citation": prior_text, "delta": "ledger overlap; exact comparison pending", "evidence": source},
            {"citation": "unresolved nearest prior", "delta": "missing", "evidence": source},
            {"citation": "unresolved mechanism alias", "delta": "missing", "evidence": source},
        ],
        "novelty": {
            "status": "missing", "routing_mode": "strict_novelty_ruler",
            "core": {name: 0 for name in ("new_problem", "new_paradigm", "insight", "new_scenario", "new_algorithm", "field_impact")},
            "pioneer_bonus": 0,
            "penalties": {name: 0 for name in ("textbook_assembly_exercise", "artificial_closed_assumption_tautology", "zero_gain_overcomplexity")},
        },
        "dimensions": {name: {"status": "missing", "score": None, "evidence": []} for name in DIMENSIONS},
        "gates": {gate: "unknown" for gate in GATES},
        "scope": {"model_families": 0, "task_families": 0, "independent_dimensions": 0, "independent_holdout": False, "causal_intervention": False, "strong_baseline": False},
        "ledger_diagnostics": {
            "source": source,
            "p_idea_status": pidea_status,
            "ledger_score_claimed": ledger_score,
            "ledger_score_used": False,
            "coverage": coverage,
            "coverage_raw": coverage_raw or None,
            "missing": missing,
            "unmapped_score_fields": unmapped_score_fields,
            "ledger_coverage_is_claimed": coverage is not None,
            "blocking_gates": blocking,
            "closest_prior_source_count": closest_prior_source_count,
            "closest_prior_padding_count": max(0, 3 - closest_prior_source_count),
            "evaluation_surface": evaluation_surface_raw or None,
            "evidence_level": evidence_level,
            "evidence_text": evidence or None,
            "nearest_overlap": overlap or None,
            "next_falsifier": next_falsifier or None,
            "major": _first(row, "major") or None,
            "source_thread": _first(row, "source_thread") or None,
        },
    }


def convert(text: str, source: str = "ledger") -> dict[str, Any]:
    headers, rows = parse_markdown_table(text)
    cards = [row_to_card(row, source) for row in rows]
    # A low recall-safe threshold surfaces review candidates. It is not a
    # merge decision and intentionally tolerates false positives.
    duplicate_threshold = 0.25
    duplicate_rows = duplicate_candidates(cards, threshold=duplicate_threshold)
    missing_ids = [card["id"] for card in cards if card["ledger_diagnostics"]["missing"]]
    coverage_missing_ids = [card["id"] for card in cards if card["ledger_diagnostics"]["coverage"] is None]
    blocking = {card["id"]: card["ledger_diagnostics"]["blocking_gates"] for card in cards if card["ledger_diagnostics"]["blocking_gates"]}
    prior_padding = sum(card["ledger_diagnostics"]["closest_prior_padding_count"] > 0 for card in cards)
    missing_surfaces = sum(card["evaluation_surface"]["status"] == "missing" for card in cards)
    return {
        "protocol": "P-Idea ledger adapter v0.1",
        "source": source,
        "headers": headers,
        "cards": cards,
        "ledger_diagnostics": {
            "n_cards": len(cards),
            "missing_ids": missing_ids,
            "coverage_missing_ids": coverage_missing_ids,
            "blocking_gates": blocking,
            "duplicate_candidates": duplicate_rows,
            "duplicate_threshold": duplicate_threshold,
            "closest_prior_padding_rows": prior_padding,
            "evaluation_surface_missing_rows": missing_surfaces,
            "evidence_level_counts": {level: sum(card["ledger_diagnostics"]["evidence_level"] == level for card in cards) for level in sorted(EVIDENCE_LEVELS)},
            "score_policy": "all scores and gates remain missing/unknown unless explicitly supplied in a later card edit",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a Markdown idea ledger to P-Idea batch cards")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = convert(args.input.read_text(encoding="utf-8"), str(args.input))
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"cards": len(payload["cards"]), "duplicate_candidates": len(payload["ledger_diagnostics"]["duplicate_candidates"]), "output": str(args.output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
