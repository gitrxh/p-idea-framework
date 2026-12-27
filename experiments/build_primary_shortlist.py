#!/usr/bin/env python3
"""Build the primary P-Idea ranking after applying the v0.3 quality filter."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--json-output", type=Path, required=True)
    parser.add_argument("--markdown-output", type=Path, required=True)
    parser.add_argument("--top", type=int, default=20)
    parser.add_argument("--family-cap", type=int, default=4)
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    items = payload.get("items", [])
    quality_eligible = [
        item for item in items
        if item.get("quality_ranking_eligible") is True
        and item.get("quality_exclusion_reason") is None
    ]
    eligible = [
        item for item in quality_eligible
        if item.get("input_validation", {}).get("valid", False)
        and item.get("status") != "STOP_OR_MERGE"
        and item.get("gates", {}).get("duplicate_check") != "fail"
    ]
    eligible.sort(key=lambda x: (
        -float(x.get("idea_quality_score", 0)),
        -float(x.get("evidence_completion_score", 0)),
        str(x.get("id", "")),
    ))
    def family(item: dict) -> str:
        return str(item.get("id", "")).split("-", 1)[0]

    # Scores are heavily quantized. When the cutoff is tied, use a small
    # per-family cap so the shortlist does not become an arbitrary prefix of
    # one batch. Remaining slots are filled by the global score order.
    selected_pool = []
    counts: dict[str, int] = {}
    for item in eligible:
        fam = family(item)
        if counts.get(fam, 0) >= args.family_cap:
            continue
        selected_pool.append(item)
        counts[fam] = counts.get(fam, 0) + 1
        if len(selected_pool) >= args.top:
            break
    if len(selected_pool) < args.top:
        selected_ids = {item.get("id") for item in selected_pool}
        selected_pool.extend(item for item in eligible if item.get("id") not in selected_ids)
        selected_pool = selected_pool[: args.top]
    selected = []
    for rank, item in enumerate(selected_pool, start=1):
        selected.append({
            "rank": rank,
            "id": item.get("id"),
            "title": item.get("title"),
            "idea_quality_score": item.get("idea_quality_score"),
            "quality_coverage": item.get("idea_quality_coverage"),
            "evidence_completion_score": item.get("evidence_completion_score"),
            "evidence_coverage": item.get("evidence_completion_coverage"),
            "status": item.get("status"),
            "family": family(item),
            "quality_ranking_eligible": item.get("quality_ranking_eligible"),
            "reason": item.get("ledger_diagnostics", {}).get("reason") if isinstance(item.get("ledger_diagnostics"), dict) else None,
        })
    out = {
        "protocol": "P-Idea v0.3 dual-axis primary ranking",
        "selection_rule": "Exclude novelty-only cards, low quality coverage, invalid cards, STOP_OR_MERGE cards, and duplicate_check=fail. Rank the remaining cards by Idea Quality descending, then Evidence Completion descending. For tied scores, cap each ID family at four cards before filling remaining slots by ID.",
        "total_scored": len(items),
        "quality_eligible_count": len(quality_eligible),
        "eligible_count": len(eligible),
        "excluded_count": len(items) - len(eligible),
        "excluded_after_quality_filter": len(quality_eligible) - len(eligible),
        "quality_exclusion_counts": dict(Counter(item.get("quality_exclusion_reason") for item in items if item.get("quality_exclusion_reason"))),
        "top_n": len(selected),
        "items": selected,
    }
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# P-Idea v0.3 primary ranking",
        "",
        "Selection rule: exclude novelty-only, low-coverage, invalid, STOP_OR_MERGE, and duplicate_check=fail cards. Rank by Idea Quality, then Evidence Completion. Tied scores use a four-card-per-family diversity cap.",
        "",
        f"- Total scored: {len(items)}",
        f"- Quality-ranking eligible: {len(quality_eligible)}",
        f"- Actionable ranking-eligible: {len(eligible)}",
        f"- Excluded: {len(items) - len(eligible)}",
        f"- Exclusion reasons: {dict(Counter(item.get('quality_exclusion_reason') for item in items if item.get('quality_exclusion_reason')))}",
        "",
        "| Rank | Family | ID | Idea Quality | Quality coverage | Evidence completion | Evidence coverage | Status | Title |",
        "|---:|---|---|---:|---:|---:|---:|---|---|",
    ]
    for item in selected:
        title = str(item.get("title") or "").replace("|", "\\|")
        lines.append(
            f"| {item['rank']} | `{item['family']}` | `{item['id']}` | {item['idea_quality_score']:.2f} | {item['quality_coverage']:.2f} | {item['evidence_completion_score']:.2f} | {item['evidence_coverage']:.2f} | {item['status']} | {title} |"
        )
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"total_scored": len(items), "eligible": len(eligible), "excluded": len(items) - len(eligible), "top": selected}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
