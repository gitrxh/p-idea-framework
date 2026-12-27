#!/usr/bin/env python3
"""Freeze and audit the current multi-line P-Idea batch collection.

The audit is conservative. It treats ``missing`` as missing, keeps score files
separate from card evidence, and never computes or emits P(Accept).
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from p_idea import score_card, validate_card
from check_duplicate_merge import find_candidates


EVIDENCE_LEVELS = ("missing", "mock_only", "single_model", "cross_model", "real_task", "unclassified")
DIMENSIONS = ("mechanism", "falsifiability", "evidence_readiness", "breadth", "baseline_separation", "feasibility")


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _rows(payload: Any, key: str) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [row for row in payload if isinstance(row, dict)]
    if isinstance(payload, dict) and isinstance(payload.get(key), list):
        return [row for row in payload[key] if isinstance(row, dict)]
    return []


def _evidence(card: dict[str, Any]) -> str:
    value = card.get("evidence_level")
    if value in EVIDENCE_LEVELS:
        return value
    diag = card.get("ledger_diagnostics")
    if isinstance(diag, dict) and diag.get("evidence_level") in EVIDENCE_LEVELS:
        return str(diag["evidence_level"])
    # A dimension marked missing is still missing evidence. Rated dimensions
    # without an explicit study tier remain unclassified.
    dimensions = card.get("dimensions")
    if isinstance(dimensions, dict) and dimensions and all(
        isinstance(v, dict) and v.get("status") == "missing" for v in dimensions.values()
    ):
        return "missing"
    return "unclassified"


def _number(value: Any) -> float | None:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _norm_text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip().lower())


def _discover(roots: list[Path], ledger: Path | None) -> tuple[list[tuple[Path, list[dict[str, Any]]]], list[tuple[Path, list[dict[str, Any]]]]]:
    card_files: list[Path] = []
    score_files: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.glob("*.json")):
            name = path.name.lower()
            if "card" in name and "score" not in name:
                card_files.append(path)
            if "score" in name:
                score_files.append(path)
    if ledger is not None and ledger.exists():
        card_files.append(ledger)
    cards: list[tuple[Path, list[dict[str, Any]]]] = []
    scores: list[tuple[Path, list[dict[str, Any]]]] = []
    for path in card_files:
        try:
            rows = _rows(_load(path), "cards")
        except (OSError, json.JSONDecodeError):
            continue
        if rows:
            cards.append((path, rows))
    for path in score_files:
        try:
            rows = _rows(_load(path), "scores")
            if not rows and isinstance(_load(path), dict):
                payload = _load(path)
                rows = _rows(payload, "results") or _rows(payload, "items")
        except (OSError, json.JSONDecodeError):
            continue
        if rows and any("id" in row for row in rows):
            scores.append((path, rows))
    return cards, scores


def _summary(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"n": 0, "min": None, "median": None, "max": None, "mean": None}
    return {
        "n": len(values),
        "min": min(values),
        "median": statistics.median(values),
        "max": max(values),
        "mean": round(statistics.mean(values), 4),
    }


def audit(roots: list[Path], ledger: Path | None) -> dict[str, Any]:
    card_files, score_files = _discover(roots, ledger)
    occurrences: list[tuple[str, Path, dict[str, Any]]] = []
    by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_source: dict[str, list[str]] = defaultdict(list)
    for path, rows in card_files:
        source = path.parent.name + "/" + path.name
        for row in rows:
            if row.get("id"):
                ident = str(row["id"])
                occurrences.append((ident, path, row))
                by_id[ident].append({"source": source, "card": row})
                by_source[source].append(ident)

    score_occurrences: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for path, rows in score_files:
        source = path.parent.name + "/" + path.name
        for row in rows:
            ident = row.get("id")
            if ident:
                score_occurrences[str(ident)].append({"source": source, "row": row})
    score_by_id = {ident: rows[0]["row"] for ident, rows in score_occurrences.items()}
    score_source_by_id = {ident: rows[0]["source"] for ident, rows in score_occurrences.items()}
    score_conflicts: dict[str, list[dict[str, Any]]] = {}
    for ident, rows in score_occurrences.items():
        signatures = {
            (row["row"].get("idea_score"), row["row"].get("coverage"), row["row"].get("status"))
            for row in rows
        }
        if len(signatures) > 1:
            score_conflicts[ident] = rows

    # Central ledger is the preferred card occurrence. Otherwise retain the
    # first source occurrence and report all exact duplicates separately.
    authoritative: dict[str, dict[str, Any]] = {}
    for ident, records in by_id.items():
        chosen = next((r["card"] for r in records if "current_ledger.cards.json" in r["source"]), records[0]["card"])
        authoritative[ident] = chosen

    records: list[dict[str, Any]] = []
    for ident, card in authoritative.items():
        score = score_by_id.get(ident)
        if score is None:
            scored = score_card(card, include_sensitivity=False)
            score_source = "computed_from_card"
        else:
            scored = score
            score_source = score_source_by_id.get(ident, "score_file")
        details = scored.get("dimensions", scored.get("dimension_details", {}))
        novelty_only = bool(isinstance(details, dict) and details.get("novelty", {}).get("status") == "rated" and all(
            isinstance(details.get(name), dict) and details[name].get("status") in {"missing", "invalid"}
            for name in DIMENSIONS
        ))
        records.append({
            "id": ident,
            "title": card.get("title", ""),
            "score": _number(scored.get("idea_score")),
            "raw_score": _number(scored.get("raw_score")),
            "coverage": _number(scored.get("coverage", card.get("coverage"))),
            "status": scored.get("status", card.get("status", "unknown")),
            "evidence_level": _evidence(card),
            "score_source": score_source,
            "score_quality": "novelty_only_unvalidated" if novelty_only else "mixed_or_evidence_rated",
            "card_sources": [r["source"] for r in by_id[ident]],
            "validation_errors": validate_card(card),
        })

    dup_ids = {ident: [r["source"] for r in rows] for ident, rows in by_id.items() if len(rows) > 1}
    card_conflicts = {
        ident: [
            {"source": row["source"], "title": row["card"].get("title"), "claim": row["card"].get("claim")}
            for row in rows
        ]
        for ident, rows in by_id.items()
        if len({_norm_text(row["card"].get("title")) for row in rows}) > 1
        or len({_norm_text(row["card"].get("claim")) for row in rows}) > 1
    }
    unique_cards = list(authoritative.values())
    near = find_candidates(unique_cards)
    near_sorted = sorted(near, key=lambda row: row.get("token_jaccard", 0), reverse=True)
    ledger_reported_near_duplicates = None
    if ledger is not None and ledger.exists():
        try:
            ledger_payload = _load(ledger)
            diagnostics = ledger_payload.get("ledger_diagnostics", {}) if isinstance(ledger_payload, dict) else {}
            if isinstance(diagnostics, dict) and isinstance(diagnostics.get("duplicate_candidates"), list):
                ledger_reported_near_duplicates = len(diagnostics["duplicate_candidates"])
        except (OSError, json.JSONDecodeError):
            ledger_reported_near_duplicates = None

    evidence_counts = Counter(row["evidence_level"] for row in records)
    quality_counts = Counter(row["score_quality"] for row in records)
    status_counts = Counter(str(row["status"]) for row in records)
    coverage_values = [row["coverage"] for row in records if row["coverage"] is not None]
    score_values = [row["score"] for row in records if row["score"] is not None]

    batch_summary: dict[str, Any] = {}
    for source, ids in by_source.items():
        vals = [records_by_id[ident]["score"] for ident in ids if (records_by_id := {r["id"]: r for r in records}).get(ident, {}).get("score") is not None]
        batch_summary[source] = {
            "occurrences": len(ids),
            "unique_ids_in_file": len(set(ids)),
            "score_distribution": _summary(vals),
            "evidence_levels": dict(Counter(records_by_id[ident]["evidence_level"] for ident in set(ids) if ident in records_by_id)),
            "score_quality": dict(Counter(records_by_id[ident]["score_quality"] for ident in set(ids) if ident in records_by_id)),
            "status_counts": dict(Counter(str(records_by_id[ident]["status"]) for ident in set(ids) if ident in records_by_id)),
        }

    invalid = [row for row in records if row["validation_errors"]]
    occurrence_validation_errors = [
        {"id": ident, "errors": validate_card(card)}
        for ident, _path, card in occurrences
        if validate_card(card)
    ]
    occurrence_evidence_counts = Counter(_evidence(card) for _ident, _path, card in occurrences)
    return {
        "protocol": "P-Idea v0.2 unified batch audit",
        "snapshot_policy": "point-in-time freeze; future ledger additions are not included",
        "score_is_not_p_accept": True,
        "missing_policy": "missing remains missing and is never promoted to validation",
        "sources": {
            "card_files": [str(path) for path, _ in card_files],
            "score_files": [str(path) for path, _ in score_files],
        },
        "counts": {
            "card_files": len(card_files),
            "score_files": len(score_files),
            "card_occurrences": len(occurrences),
            "unique_ids": len(authoritative),
            "exact_duplicate_ids": len(dup_ids),
            "exact_duplicate_extra_occurrences": sum(len(v) - 1 for v in dup_ids.values()),
            "near_duplicate_candidates": len(near_sorted),
            "near_duplicate_merge_candidates": sum(1 for row in near_sorted if row.get("suggestion") == "merge" or row.get("action") == "merge"),
            "near_duplicate_observe_candidates": sum(1 for row in near_sorted if row.get("suggestion") == "observe" or row.get("action") == "review_alias_or_merge"),
            "central_ledger_reported_near_duplicates": ledger_reported_near_duplicates,
        },
        "overall": {
            "score_distribution": _summary(score_values),
            "coverage_distribution": _summary(coverage_values),
            "evidence_levels": {key: evidence_counts.get(key, 0) for key in EVIDENCE_LEVELS},
            "evidence_levels_all_occurrences": {key: occurrence_evidence_counts.get(key, 0) for key in EVIDENCE_LEVELS},
            "score_quality": dict(quality_counts),
            "status_counts": dict(status_counts),
            "invalid_cards": len(invalid),
            "invalid_card_occurrences": len(occurrence_validation_errors),
            "score_records_available": len(score_by_id),
            "score_conflict_ids": len(score_conflicts),
            "card_conflict_ids": len(card_conflicts),
        },
        "per_batch": batch_summary,
        "exact_duplicate_examples": dict(list(dup_ids.items())[:30]),
        "score_conflict_examples": {
            ident: [{"source": row["source"], "idea_score": row["row"].get("idea_score"), "coverage": row["row"].get("coverage"), "status": row["row"].get("status")} for row in rows]
            for ident, rows in list(score_conflicts.items())[:20]
        },
        "card_conflict_examples": dict(list(card_conflicts.items())[:20]),
        "near_duplicate_examples": near_sorted[:50],
        "field_consistency": {
            "invalid_cards": len(invalid),
            "invalid_card_occurrences": len(occurrence_validation_errors),
            "examples": [{"id": row["id"], "errors": row["validation_errors"]} for row in invalid[:20]],
            "machine_score_field": "idea_score",
            "legacy_label_warning": "legacy 'P-Idea score' labels must not be compared with machine idea_score unless explicitly mapped",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", action="append", type=Path, required=True)
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.root, args.ledger)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "counts": report["counts"], "overall": report["overall"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
