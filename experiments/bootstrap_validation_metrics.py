#!/usr/bin/env python3
"""Report uncertainty for post-score external validation diagnostics.

The script resamples already joined metric rows after blind scoring. It never
changes P-Idea scores and never converts a decision AUC into P(Accept).
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any, Callable, Sequence

Row = dict[str, Any]


def load_rows(path: Path) -> list[Row]:
    value = json.loads(path.read_text(encoding="utf-8"))
    rows = value.get("rows") if isinstance(value, dict) else value
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError(f"{path} must contain a list of metric rows")
    return rows


def average_ranks(values: Sequence[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        rank = (start + 1 + end) / 2.0
        for index in order[start:end]:
            ranks[index] = rank
        start = end
    return ranks


def pearson(left: Sequence[float], right: Sequence[float]) -> float | None:
    if len(left) < 2 or len(left) != len(right):
        return None
    left_mean = sum(left) / len(left)
    right_mean = sum(right) / len(right)
    numerator = sum((a - left_mean) * (b - right_mean) for a, b in zip(left, right))
    left_var = sum((a - left_mean) ** 2 for a in left)
    right_var = sum((b - right_mean) ** 2 for b in right)
    denominator = (left_var * right_var) ** 0.5
    return numerator / denominator if denominator else None


def spearman(rows: Sequence[Row], score_key: str = "idea_score") -> float | None:
    pairs = [(float(row[score_key]), float(row["review_average"])) for row in rows if score_key in row and "review_average" in row]
    if len(pairs) < 2:
        return None
    return pearson(average_ranks([x for x, _ in pairs]), average_ranks([y for _, y in pairs]))


def decision_auc(rows: Sequence[Row]) -> float | None:
    pairs = []
    for row in rows:
        decision = str(row.get("decision", "")).strip().lower()
        if decision.startswith("accept") and "idea_score" in row:
            pairs.append((float(row["idea_score"]), 1))
        elif decision.startswith("reject") and "idea_score" in row:
            pairs.append((float(row["idea_score"]), 0))
    positives = [score for score, label in pairs if label]
    negatives = [score for score, label in pairs if not label]
    if not positives or not negatives:
        return None
    wins = sum(1.0 if positive > negative else 0.5 if positive == negative else 0.0 for positive in positives for negative in negatives)
    return wins / (len(positives) * len(negatives))


def percentile(values: Sequence[float], probability: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def bootstrap_interval(
    rows: Sequence[Row], metric: Callable[[Sequence[Row]], float | None], replicates: int, rng: random.Random
) -> dict[str, Any]:
    estimate = metric(rows)
    samples: list[float] = []
    if rows:
        for _ in range(replicates):
            resample = [rows[rng.randrange(len(rows))] for _ in rows]
            value = metric(resample)
            if value is not None:
                samples.append(value)
    interval = [percentile(samples, 0.025), percentile(samples, 0.975)]
    return {
        "estimate": round(estimate, 6) if estimate is not None else None,
        "ci95_percentile": [round(value, 6) if value is not None else None for value in interval],
        "valid_replicates": len(samples), "replicates": replicates,
    }


def summarize(path: Path, replicates: int, seed: int) -> dict[str, Any]:
    rows = load_rows(path)
    rng = random.Random(seed)
    return {
        "path": str(path), "n": len(rows),
        "metrics": {
            "IdeaScore_spearman": bootstrap_interval(rows, spearman, replicates, rng),
            "InnovationIndex_spearman": bootstrap_interval(rows, lambda sample: spearman(sample, "innovation_index"), replicates, rng),
            "decision_auc": bootstrap_interval(rows, decision_auc, replicates, rng),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap uncertainty for post-score P-Idea validation diagnostics")
    parser.add_argument("--metrics", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--replicates", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=20261226)
    args = parser.parse_args()
    if args.replicates < 1:
        parser.error("--replicates must be positive")
    report = {
        "protocol": "post-score bootstrap diagnostic",
        "seed": args.seed,
        "resampling": "rows with replacement within each year/source",
        "metrics_are_not_p_accept": True,
        "files": [summarize(path, args.replicates, args.seed + index) for index, path in enumerate(args.metrics)],
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
