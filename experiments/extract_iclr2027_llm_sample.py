#!/usr/bin/env python3
"""Extract an ICLR 2027 large-language-model idea sample.

The scorer input is limited to public submission metadata. Review scores and
decision notes are attached as held-out reference fields so an idea-stage
run cannot leak reviewer text into its input.
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from datasets import load_dataset


LLM_AREA = "foundation or frontier models, including LLMs"
LLM_TERMS = re.compile(
    r"\b(large language model|language model|llm|foundation model|"
    r"instruction tuning|prompt engineering|retrieval[- ]augmented generation|"
    r"tool[- ]use|reinforcement learning from human feedback|rlhf|"
    r"direct preference optimization|dpo|language agent|llm agent|"
    r"agentic (?:ai|workflow)|chain[- ]of[- ]thought|test[- ]time compute|"
    r"reasoning model)\b",
    re.IGNORECASE,
)


def parse_decisions(notes):
    decisions = {}
    for row in notes:
        if row["kind"] != "decision":
            continue
        payload = json.loads(row["content"] or "{}")
        decisions[row["forum_id"]] = payload.get("decision")
    return decisions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--revision", default="9327bcf")
    parser.add_argument("--output", default="iclr2027_llm_sample.jsonl")
    parser.add_argument(
        "--include-text-matches",
        action="store_true",
        help="also include title/abstract matches outside the exact LLM area",
    )
    args = parser.parse_args()

    kwargs = {"revision": args.revision, "split": "train"}
    submissions = load_dataset("nielsr/iclr-2027-reviews", "submissions", **kwargs)
    reviews = load_dataset("nielsr/iclr-2027-reviews", "reviews", **kwargs)
    notes = load_dataset("nielsr/iclr-2027-reviews", "notes", **kwargs)
    decisions = parse_decisions(notes)

    review_counts = Counter(row["forum_id"] for row in reviews)
    output_path = Path(args.output)
    selected = 0
    status_counts = Counter()
    decision_counts = Counter()
    with output_path.open("w", encoding="utf-8") as f:
        for row in submissions:
            blob = f"{row['title'] or ''} {row['abstract'] or ''}"
            exact_area = (row["primary_area"] or "").lower() == LLM_AREA.lower()
            text_match = bool(LLM_TERMS.search(blob))
            if not (exact_area or (args.include_text_matches and text_match)):
                continue
            decision = decisions.get(row["id"])
            record = {
                "forum_id": row["id"],
                "submission_number": row["number"],
                "title": row["title"],
                "abstract": row["abstract"],
                "keywords": row["keywords"],
                "primary_area": row["primary_area"],
                "status_at_snapshot": row["status"],
                "decision": decision,
                "review_count": review_counts.get(row["id"], 0),
                "forum_url": row["forum_url"],
                "source_revision": args.revision,
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            selected += 1
            status_counts[row["status"]] += 1
            decision_counts[decision or "missing"] += 1

    print(
        json.dumps(
            {
                "selected": selected,
                "status_counts": status_counts,
                "decision_counts": decision_counts,
                "output": str(output_path),
                "revision": args.revision,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

