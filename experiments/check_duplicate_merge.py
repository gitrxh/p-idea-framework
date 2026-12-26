#!/usr/bin/env python3
"""Conservative duplicate-mechanism screening for a batch idea ledger.

This tool only proposes pairs for human review. It never changes IdeaScore,
coverage, gates, or status. Exact normalized claims are strong merge evidence.
Near matches are reported as OBSERVE so a reviewer can inspect the mechanism
delta before deciding whether to merge.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


def normalize_text(value: Any) -> str:
    """Normalize a title, claim, or alias without semantic rewriting."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value)).casefold()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return " ".join(text.split())


def tokens(value: Any) -> set[str]:
    return set(normalize_text(value).split())


def jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def aliases(card: dict[str, Any]) -> set[str]:
    values = card.get("mechanism_aliases", [])
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list):
        return set()
    return {normalize_text(value) for value in values if normalize_text(value)}


def card_id(card: dict[str, Any], index: int) -> str:
    value = card.get("id", card.get("idea_id", card.get("candidate_id")))
    return str(value) if value not in (None, "") else f"row_{index + 1}"


def load_cards(path: Path) -> list[dict[str, Any]]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(value, list):
        cards = value
    elif isinstance(value, dict):
        for key in ("ideas", "cards", "candidates", "ledger"):
            if isinstance(value.get(key), list):
                cards = value[key]
                break
        else:
            cards = [value]
    else:
        raise ValueError("input JSON must be a card list or an object containing ideas/cards/candidates/ledger")
    if not all(isinstance(card, dict) for card in cards):
        raise ValueError("every ledger row must be a JSON object")
    return cards


def inspect_pair(left: dict[str, Any], right: dict[str, Any], left_index: int, right_index: int) -> dict[str, Any] | None:
    left_title = normalize_text(left.get("title"))
    right_title = normalize_text(right.get("title"))
    left_claim = normalize_text(left.get("claim"))
    right_claim = normalize_text(right.get("claim"))
    left_aliases = aliases(left)
    right_aliases = aliases(right)
    title_similarity = jaccard(tokens(left_title), tokens(right_title))
    claim_similarity = jaccard(tokens(left_claim), tokens(right_claim))
    alias_overlap = len(left_aliases & right_aliases) / min(len(left_aliases), len(right_aliases)) if left_aliases and right_aliases else 0.0
    exact_claim = bool(left_claim and left_claim == right_claim)
    exact_title = bool(left_title and left_title == right_title)

    # The merge rule is intentionally narrow. A shared alias alone is never
    # enough because broad mechanism names occur across independent ideas.
    if exact_claim or (exact_title and alias_overlap >= 0.5):
        suggestion, confidence = "merge", "high"
    elif alias_overlap >= 0.75 and title_similarity >= 0.6 and claim_similarity >= 0.45:
        suggestion, confidence = "observe", "medium"
    elif title_similarity >= 0.85 and claim_similarity >= 0.65:
        suggestion, confidence = "observe", "medium"
    else:
        return None

    evidence = []
    if exact_claim:
        evidence.append("normalized_claim_match")
    if exact_title:
        evidence.append("normalized_title_match")
    if alias_overlap:
        evidence.append("mechanism_alias_overlap")
    if title_similarity:
        evidence.append("title_token_similarity")
    if claim_similarity:
        evidence.append("claim_token_similarity")
    return {
        "left_id": card_id(left, left_index),
        "right_id": card_id(right, right_index),
        "suggestion": suggestion,
        "confidence": confidence,
        "signals": {
            "exact_normalized_title": exact_title,
            "exact_normalized_claim": exact_claim,
            "title_jaccard": round(title_similarity, 4),
            "claim_jaccard": round(claim_similarity, 4),
            "alias_overlap": round(alias_overlap, 4),
            "shared_mechanism_aliases": sorted(left_aliases & right_aliases),
        },
        "evidence": evidence,
        "review_note": "Inspect the mechanism delta before merging; this report does not alter scores or status.",
    }


def find_candidates(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pairs = []
    for (left_index, left), (right_index, right) in itertools.combinations(enumerate(cards), 2):
        pair = inspect_pair(left, right, left_index, right_index)
        if pair:
            pairs.append(pair)
    return pairs


def main() -> int:
    parser = argparse.ArgumentParser(description="Conservative duplicate and merge screening for a P-Idea ledger")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    cards = load_cards(args.input)
    report = {
        "protocol": "P-Idea duplicate/merge screen v0.1",
        "n_candidates": len(cards),
        "pairs": find_candidates(cards),
        "score_or_status_changed": False,
        "note": "Pairs are review suggestions. A shared alias is not sufficient for automatic merging.",
    }
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
