#!/usr/bin/env python3
"""Join Codex P-Idea scores with public held-out targets for training use.

This command is deliberately post-score. Reviewer scores and decisions are
never present in the blind input object sent to Codex. The resulting dataset
labels reviewer average as an overall-rating proxy and keeps decision labels as
categorical metadata. It does not create P(Accept).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def read_jsonl(paths: list[Path]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for path in paths:
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line); out[str(row["id"])] = row
    return out


def split_for(id_value: str, year: int) -> str:
    bucket = int(hashlib.sha256(f"{year}:{id_value}".encode()).hexdigest()[:8], 16) % 100
    return "train" if bucket < 80 else "validation" if bucket < 90 else "test"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", type=Path, required=True)
    ap.add_argument("--targets", nargs="+", type=Path, required=True)
    ap.add_argument("--scores", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--summary", type=Path, required=True)
    args = ap.parse_args()
    inputs = read_jsonl(args.inputs); targets = read_jsonl(args.targets); scores = read_jsonl([args.scores])
    score_models = sorted({str(row.get("model")) for row in scores.values() if row.get("model")})
    counts = {"input_rows": len(inputs), "target_rows": len(targets), "score_rows": len(scores), "joined": 0, "missing_target": 0, "invalid_score": 0}
    split_counts: dict[str, int] = {}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as out:
        for id_value, score in scores.items():
            source = inputs.get(id_value); target = targets.get(id_value)
            if source is None or target is None:
                counts["missing_target"] += 1; continue
            if score.get("parser_status") not in {"ok", "split_after_error"} or score.get("n0_innovation") is None:
                counts["invalid_score"] += 1; continue
            year = int(source["year"]); split = split_for(id_value, year); split_counts[split] = split_counts.get(split, 0) + 1
            record = {
                "id": id_value,
                "year": year,
                "split": split,
                "blind_input": {"title": source.get("title", ""), "abstract": source.get("abstract", ""), "keywords": source.get("keywords", [])},
                "p_idea": {"model": score.get("model"), "score_type": score.get("score_type"), "n0_innovation": score.get("n0_innovation"), "idea_quality_score": score.get("idea_quality_score"), "dimensions": score.get("dimensions"), "evidence_completion": None, "status": score.get("status"), "calibration_status": score.get("calibration_status"), "primary_ranking_eligible": False},
                "held_out_target": {"label_type": "reviewer_overall_rating_proxy", "calibration_target": "public_iclr_review_alignment", "reviewer_average": target.get("review_average"), "reviewer_scale": "1-10" if year == 2026 else "1-4", "reviewer_n": target.get("review_n"), "reviewer_sd": target.get("review_sd"), "decision_label": target.get("decision_label"), "decision_source": target.get("decision_source")},
                "provenance": {"input_fields": ["title", "abstract", "keywords"], "review_text_in_input": False, "decision_in_input": False, "source_revision": target.get("source_revision"), "source_sha256": target.get("source_sha256")},
            }
            out.write(json.dumps(record, ensure_ascii=False) + "\n"); counts["joined"] += 1
    summary = {"dataset": "评测Idea ICLR 2026/2027 Codex reviewer calibration", "counts": counts, "split_counts": split_counts, "score_model": score_models[0] if len(score_models) == 1 else score_models, "calibration_target": "public_iclr_review_alignment", "input_filter": {"iclr2026": "track == main, 19,814 rows", "iclr2026_excluded_non_main": 2934, "iclr2027": "public paperlist rows, 42,762 rows"}, "target_warning": "reviewer_average is an overall-rating proxy, not a human innovation ground truth", "decision_warning": "decision_label is held-out categorical metadata and must not be converted to P(Accept)", "output": str(args.output)}
    args.summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2)); return 0


if __name__ == "__main__": raise SystemExit(main())




