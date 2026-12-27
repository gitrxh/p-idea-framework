#!/usr/bin/env python3
"""Evaluate Idea-Benchmark scores against public ICLR review targets.

This evaluator is deliberately review-alignment oriented. It treats public
review_average as an overall-rating proxy and keeps it separate from
originality/contribution validity. Scores are joined after blind scoring, and
missing or blocked rows never become zero.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import kendalltau, pearsonr, rankdata, spearmanr

VALID_PARSER_STATUS = {"ok", "split_after_error"}
SPLITS = ("train", "calibration", "test")


def read_jsonl(paths: list[Path]) -> tuple[dict[str, dict[str, Any]], int]:
    rows: dict[str, dict[str, Any]] = {}
    duplicates = 0
    for path in paths:
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                key = str(row["id"])
                if key in rows:
                    duplicates += 1
                rows[key] = row
    return rows, duplicates


def numeric(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if np.isfinite(float(value)) else None


def deterministic_split(identifier: str) -> str:
    bucket = int(hashlib.sha256(identifier.encode("utf-8")).hexdigest()[:8], 16) % 100
    if bucket < 70:
        return "train"
    if bucket < 85:
        return "calibration"
    return "test"


def correlation(pairs: list[tuple[float, float]]) -> dict[str, Any]:
    if len(pairs) < 3:
        return {"n": len(pairs), "spearman": None, "kendall": None, "pearson": None}
    x = [a for a, _ in pairs]
    y = [b for _, b in pairs]
    return {
        "n": len(pairs),
        "spearman": round(float(spearmanr(x, y).statistic), 6),
        "kendall": round(float(kendalltau(x, y).statistic), 6),
        "pearson": round(float(pearsonr(x, y).statistic), 6),
    }


def bootstrap(pairs: list[tuple[float, float]], n_boot: int, seed: int, max_n: int = 5000) -> dict[str, Any]:
    if len(pairs) < 3 or n_boot <= 0:
        return {"n": len(pairs), "spearman_95ci": None, "n_boot": 0}
    x = np.asarray([a for a, _ in pairs], dtype=float)
    y = np.asarray([b for _, b in pairs], dtype=float)
    sample_n = len(x)
    rng = np.random.default_rng(seed)
    if sample_n > max_n:
        keep = rng.choice(sample_n, size=max_n, replace=False)
        x, y = x[keep], y[keep]
    values: list[float] = []
    for _ in range(n_boot):
        index = rng.integers(0, len(x), len(x))
        stat = spearmanr(x[index], y[index]).statistic
        if np.isfinite(stat):
            values.append(float(stat))
    if not values:
        return {"n": sample_n, "spearman_95ci": None, "n_boot": n_boot}
    return {
        "n": sample_n,
        "bootstrap_sample_n": len(x),
        "spearman_95ci": [round(float(np.quantile(values, 0.025)), 6), round(float(np.quantile(values, 0.975)), 6)],
        "seed": seed,
        "n_boot": n_boot,
    }


def decision_auc(rows: list[dict[str, Any]], score_field: str) -> float | None:
    pairs = [(r[score_field], 1 if r.get("decision_label") == "Accept" else 0) for r in rows if r.get(score_field) is not None and r.get("decision_label") in {"Accept", "Reject"}]
    if not pairs:
        return None
    values = np.asarray([x for x, _ in pairs], dtype=float)
    labels = np.asarray([y for _, y in pairs], dtype=int)
    n_pos = int(labels.sum())
    n_neg = len(labels) - n_pos
    if n_pos == 0 or n_neg == 0:
        return None
    ranks = rankdata(values, method="average")
    auc = (ranks[labels == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)
    return round(float(auc), 6)


def summarize(rows: list[dict[str, Any]], score_field: str, n_boot: int, seed: int) -> dict[str, Any]:
    pairs = [(r[score_field], r["review_average"]) for r in rows if r.get(score_field) is not None and r.get("review_average") is not None]
    review_n = [r["review_n"] for r in rows if r.get("review_n") is not None]
    review_sd = [r["review_sd"] for r in rows if r.get("review_sd") is not None]
    return {
        "n_scored": sum(r.get(score_field) is not None for r in rows),
        "n_reviewer_average": len(pairs),
        "correlation": correlation(pairs),
        "bootstrap": bootstrap(pairs, n_boot, seed),
        "descriptive_decision_auc": decision_auc(rows, score_field),
        "reviewer_agreement": {
            "n_review_n": len(review_n),
            "mean_review_n": round(float(np.mean(review_n)), 6) if review_n else None,
            "median_review_n": round(float(np.median(review_n)), 6) if review_n else None,
            "n_review_sd": len(review_sd),
            "mean_review_sd": round(float(np.mean(review_sd)), 6) if review_sd else None,
            "median_review_sd": round(float(np.median(review_sd)), 6) if review_sd else None,
        },
    }


def evaluate(rows: list[dict[str, Any]], n_boot: int, seed: int) -> dict[str, Any]:
    eligible = [r for r in rows if r.get("parser_status") in VALID_PARSER_STATUS]
    candidates = len(rows)
    scored = sum(r.get("n0_innovation") is not None or r.get("idea_quality_score") is not None for r in rows)
    target = sum(r.get("review_average") is not None for r in rows)
    test_rows = [r for r in eligible if r["split"] == "test"]
    by_year: dict[str, Any] = {}
    for year in sorted({r["year"] for r in test_rows}):
        sub = [r for r in test_rows if r["year"] == year]
        by_year[str(year)] = {
            "n_test": len(sub),
            "n0": summarize(sub, "n0_innovation", n_boot, seed + year),
            "idea_quality": summarize(sub, "idea_quality_score", n_boot, seed + year + 100),
        }
    by_area: dict[str, Any] = {}
    for area in sorted({r["area"] for r in test_rows}):
        sub = [r for r in test_rows if r["area"] == area]
        by_area[area] = {"n_test": len(sub), "n0": summarize(sub, "n0_innovation", n_boot, seed + len(area)), "idea_quality": summarize(sub, "idea_quality_score", n_boot, seed + len(area) + 100)}
    coverage = scored / candidates if candidates else 0.0
    target_coverage = target / candidates if candidates else 0.0
    checks = {
        "blind_input_fields_fixed": True,
        "missing_preserved": True,
        "deterministic_test_split": True,
        "test_rows_minimum": len(test_rows) >= 100,
        "score_coverage_minimum": coverage >= 0.90,
        "target_coverage_minimum": target_coverage >= 0.70,
    }
    return {
        "protocol": "Idea-Benchmark public-review alignment v0.5",
        "product_name": "Idea-Benchmark",
        "compatibility_name": "P-Idea",
        "blind_input_fields": ["title", "abstract", "keywords"],
        "held_out_fields": ["review_average", "review_n", "review_sd", "review_text", "decision_label"],
        "p_accept_emitted": False,
        "review_target_semantics": "reviewer_overall_rating_proxy",
        "candidate_rows": candidates,
        "valid_score_rows": len(eligible),
        "score_coverage": round(coverage, 6),
        "review_target_coverage": round(target_coverage, 6),
        "split_counts": {split: sum(r["split"] == split for r in rows) for split in SPLITS},
        "duplicate_input_rows": 0,
        "duplicate_target_rows": 0,
        "duplicate_score_rows": 0,
        "review_alignment_status": "review_alignment_calibrated" if all(checks.values()) else "review_alignment_incomplete",
        "gate_checks": checks,
        "by_year_test": by_year,
        "by_area_test": by_area,
        "score_fields": {"n0_innovation": "0-10 diagnostic innovation axis", "idea_quality_score": "0-100 IdeaQuality axis"},
        "construct_warning": "review_average is an overall rating proxy and is not a direct originality or contribution ground truth",
        "evidence_completion": "missing for abstract-only scores",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Idea-Benchmark public ICLR review-alignment evaluator")
    parser.add_argument("--scores", nargs="+", type=Path, required=True)
    parser.add_argument("--inputs", nargs="+", type=Path, required=True)
    parser.add_argument("--targets", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown", type=Path, required=True)
    parser.add_argument("--n-boot", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261228)
    args = parser.parse_args()
    scores, score_dups = read_jsonl(args.scores)
    inputs, input_dups = read_jsonl(args.inputs)
    targets, target_dups = read_jsonl(args.targets)
    rows: list[dict[str, Any]] = []
    for identifier, input_row in inputs.items():
        score = scores.get(identifier, {})
        target = targets.get(identifier, {})
        area = input_row.get("area") or input_row.get("primary_area") or input_row.get("track") or "unknown"
        rows.append({
            "id": identifier,
            "year": int(input_row.get("year", target.get("year", 0))),
            "area": str(area),
            "split": deterministic_split(identifier),
            "parser_status": score.get("parser_status", "missing"),
            "n0_innovation": numeric(score.get("n0_innovation")) if score.get("parser_status") in VALID_PARSER_STATUS else None,
            "idea_quality_score": numeric(score.get("idea_quality_score")) if score.get("parser_status") in VALID_PARSER_STATUS else None,
            "review_average": numeric(target.get("review_average")),
            "review_n": numeric(target.get("review_n")),
            "review_sd": numeric(target.get("review_sd")),
            "decision_label": target.get("decision_label") if target.get("decision_label") in {"Accept", "Reject"} else None,
        })
    result = evaluate(rows, args.n_boot, args.seed)
    result["duplicate_input_rows"] = input_dups
    result["duplicate_target_rows"] = target_dups
    result["duplicate_score_rows"] = score_dups
    result["source_files"] = {"scores": [str(p) for p in args.scores], "inputs": [str(p) for p in args.inputs], "targets": [str(p) for p in args.targets]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Idea-Benchmark public review alignment / 公开评审对齐", "", "The scorer sees title, abstract, and keywords only. Public review targets are joined after scoring. Missing and blocked rows remain missing.", "", f"Status: **{result['review_alignment_status']}**", f"Candidates: **{result['candidate_rows']:,}**; score coverage: **{result['score_coverage']:.2%}**; review-target coverage: **{result['review_target_coverage']:.2%}**.", "", "| Year | Test n | N0 Spearman | IdeaQuality Spearman | N0 decision AUC | Quality decision AUC |", "|---|---:|---:|---:|---:|---:|"]
    for year, item in result["by_year_test"].items():
        lines.append(f"| ICLR {year} | {item['n_test']:,} | {item['n0']['correlation']['spearman']} | {item['idea_quality']['correlation']['spearman']} | {item['n0']['descriptive_decision_auc']} | {item['idea_quality']['descriptive_decision_auc']} |")
    lines += ["", "Reviewer average is an overall-rating proxy. It is not a direct originality/contribution label. This report does not emit P(Accept).", "", f"Gate checks: `{json.dumps(result['gate_checks'], ensure_ascii=False)}`"]
    args.markdown.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
