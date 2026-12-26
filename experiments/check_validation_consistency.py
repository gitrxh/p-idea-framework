#!/usr/bin/env python3
"""Check that blind validation artifacts remain internally consistent.

This guard is intentionally dependency-free. It checks that abstract-only
cards do not contain held-out reviewer targets, that target IDs match the
scored rows, and that reported status counts equal the row-level results.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


PROHIBITED_CARD_KEYS = {
    "reviewer_average", "review_average", "reviewer_scores", "reviews_raw",
    "review_text", "reviews_json", "metareview_raw", "meta_review", "decision",
}
REQUIRED_CARD_KEYS = {
    "id", "title", "claim", "closest_prior", "novelty", "dimensions", "gates", "scope",
}
EXPECTED_GATES = {
    "duplicate_check", "nearest_prior_map", "mechanism_causality", "causal_intervention",
    "falsifiability", "negative_control", "independent_holdout", "cross_task_external_validity",
    "strong_baseline", "artifact_controls", "reproducibility",
}


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def rows(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict) and isinstance(value.get("cards"), list):
        return value["cards"]
    if isinstance(value, list):
        return value
    raise ValueError("expected a JSON list or an object containing cards")


def check_pair(root: Path, prefix: str) -> dict[str, Any]:
    cards = rows(load(root / f"experiments/{prefix}_abstract_only_cards.json"))
    target_path = root / f"experiments/{prefix}_review_targets.json"
    if not target_path.exists():
        target_path = root / f"experiments/{prefix}_targets.json"
    targets = rows(load(target_path))
    result_path = root / f"experiments/{prefix}_abstract_only_results.json"
    if not result_path.exists():
        result_path = root / f"experiments/{prefix}_abstract_only_scores.json"
    results = rows(load(result_path))
    metrics = load(root / f"experiments/{prefix}_validation_metrics.json")
    card_ids = [str(x.get("id")) for x in cards]
    target_ids = [str(x.get("id", x.get("paper_id"))) for x in targets]
    result_ids = [str(x.get("id")) for x in results]
    metric_ids = [str(x.get("id")) for x in metrics.get("rows", [])]
    errors: list[str] = []
    if len(set(card_ids)) != len(card_ids):
        errors.append("duplicate card IDs")
    if set(card_ids) != set(target_ids) or set(card_ids) != set(result_ids) or set(card_ids) != set(metric_ids):
        errors.append("card, target, result, and metric IDs do not match")
    leaked = sorted({key for card in cards for key in card if key in PROHIBITED_CARD_KEYS})
    if leaked:
        errors.append("held-out keys leaked into cards: " + ", ".join(leaked))
    malformed = []
    for card in cards:
        missing = sorted(REQUIRED_CARD_KEYS - set(card))
        gates = card.get("gates") if isinstance(card, dict) else None
        missing_gates = sorted(EXPECTED_GATES - set(gates)) if isinstance(gates, dict) else sorted(EXPECTED_GATES)
        if missing or missing_gates:
            malformed.append({"id": card.get("id"), "missing": missing, "missing_gates": missing_gates})
    if malformed:
        errors.append("cards missing required schema fields: " + json.dumps(malformed, ensure_ascii=False))
    counts: dict[str, int] = {}
    for result in results:
        status = result.get("status")
        counts[status] = counts.get(status, 0) + 1
    if counts != metrics.get("status_counts", {}):
        errors.append("status_counts do not match result rows")
    return {"prefix": prefix, "n": len(cards), "status_counts": counts, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    checks = [check_pair(args.root, "prism_iclr2026"), check_pair(args.root, "iclr2027")]
    report = {"ok": not any(item["errors"] for item in checks), "checks": checks}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
