#!/usr/bin/env python3
"""Calibrate two Codex Idea-Benchmark scorers against held-out public ratings.

The inputs are abstract-only, blind scores.  This evaluator never emits an
acceptance probability and keeps rows with missing scores out of correlations.
It reports model agreement, complete-case ensemble performance, and coverage so
that a failed model call cannot silently become a zero score.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import kendalltau, pearsonr, spearmanr, rankdata


VALID_PARSER_STATUS = {"ok", "split_after_error"}


def read_jsonl(paths: list[Path]) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for path in paths:
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    row = json.loads(line)
                    rows[str(row["id"])] = row
    return rows


def read_input_meta(paths: list[Path]) -> dict[str, dict[str, Any]]:
    """Read only year metadata so abstracts are not retained in memory."""
    rows: dict[str, dict[str, Any]] = {}
    for path in paths:
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    row = json.loads(line)
                    rows[str(row["id"])] = {"year": row["year"]}
    return rows


def read_target_meta(paths: list[Path]) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for path in paths:
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    row = json.loads(line)
                    rows[str(row["id"])] = {
                        "review_average": row.get("review_average"),
                        "decision_label": row.get("decision_label"),
                    }
    return rows


def read_score_jsonl(path: Path, allowed_ids: set[str]) -> dict[str, dict[str, Any]]:
    """Read compact score fields for the eligible IDs only."""
    rows: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            raw = json.loads(line)
            id_value = str(raw["id"])
            if id_value not in allowed_ids:
                continue
            rows[id_value] = {
                "id": id_value,
                "model": raw.get("model"),
                "parser_status": raw.get("parser_status", "missing"),
                "n0_innovation": raw.get("n0_innovation"),
                "idea_quality_score": raw.get("idea_quality_score"),
            }
    return rows


def numeric(row: dict[str, Any] | None, field: str) -> float | None:
    if not row or row.get("parser_status") not in VALID_PARSER_STATUS:
        return None
    value = row.get(field)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def corr(x: list[float], y: list[float]) -> dict[str, Any]:
    if len(x) < 3:
        return {"n": len(x), "spearman": None, "kendall": None, "pearson": None}
    return {
        "n": len(x),
        "spearman": round(float(spearmanr(x, y).statistic), 6),
        "kendall": round(float(kendalltau(x, y).statistic), 6),
        "pearson": round(float(pearsonr(x, y).statistic), 6),
    }


def bootstrap(x: list[float], y: list[float], seed: int, n_boot: int = 100, max_n: int = 5000) -> dict[str, Any]:
    if len(x) < 3:
        return {"n": len(x), "spearman_95ci": None}
    xa = np.asarray(x, dtype=float); ya = np.asarray(y, dtype=float)
    if len(xa) > max_n:
        rng0 = np.random.default_rng(seed)
        keep = rng0.choice(len(xa), size=max_n, replace=False)
        xa = xa[keep]; ya = ya[keep]
    rng = np.random.default_rng(seed); values: list[float] = []
    for _ in range(n_boot):
        index = rng.integers(0, len(xa), len(xa))
        stat = spearmanr(xa[index], ya[index]).statistic
        if np.isfinite(stat):
            values.append(float(stat))
    if not values:
        return {"n": len(x), "spearman_95ci": None, "seed": seed, "n_boot": n_boot}
    return {
        "n": len(x),
        "bootstrap_sample_n": len(xa),
        "spearman_95ci": [round(float(np.quantile(values, .025)), 6), round(float(np.quantile(values, .975)), 6)],
        "seed": seed,
        "n_boot": n_boot,
    }


def decision_auc(scores: list[float], labels: list[str | None]) -> float | None:
    pairs = [(float(s), 1 if label == "Accept" else 0) for s, label in zip(scores, labels) if label in {"Accept", "Reject"}]
    if not pairs:
        return None
    values = np.asarray([p[0] for p in pairs], dtype=float)
    y = np.asarray([p[1] for p in pairs], dtype=int)
    n_pos = int(y.sum()); n_neg = int(len(y) - n_pos)
    if n_pos == 0 or n_neg == 0:
        return None
    ranks = rankdata(values, method="average")
    auc = (ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)
    return round(float(auc), 6)

def summary(rows: list[dict[str, Any]], year: int, field: str, n_boot: int) -> dict[str, Any]:
    subset = [row for row in rows if row["year"] == year and row.get(field) is not None and row.get("review_average") is not None]
    scores = [float(row[field]) for row in subset]; targets = [float(row["review_average"]) for row in subset]
    labels = [row.get("decision_label") for row in subset]
    return {
        "n": len(subset),
        "correlation": corr(scores, targets),
        "bootstrap": bootstrap(scores, targets, 20261228 + year, n_boot=n_boot),
        "descriptive_decision_auc": decision_auc(scores, labels),
    }


def model_metadata(rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    counts: dict[str, int] = {}
    models: set[str] = set()
    for row in rows.values():
        status = row.get("parser_status", "missing")
        counts[status] = counts.get(status, 0) + 1
        if row.get("model"):
            models.add(str(row["model"]))
    return {"models": sorted(models), "score_rows": len(rows), "parser_status_counts": counts}


def main() -> int:
    parser = argparse.ArgumentParser(description="Idea-Benchmark two-model Codex calibration")
    parser.add_argument("--scores-a", type=Path, required=True)
    parser.add_argument("--scores-b", type=Path, required=True)
    parser.add_argument("--inputs", nargs="+", type=Path, required=True)
    parser.add_argument("--targets", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markdown", type=Path, required=True)
    parser.add_argument("--n-boot", type=int, default=50, help="bootstrap repetitions per ensemble metric")
    args = parser.parse_args()

    inputs = read_input_meta(args.inputs); targets = read_target_meta(args.targets)
    candidate_ids = set(inputs) & set(targets)
    scores_a = read_score_jsonl(args.scores_a, candidate_ids)
    scores_b = read_score_jsonl(args.scores_b, candidate_ids)
    rows: list[dict[str, Any]] = []
    for id_value in sorted(candidate_ids):
        a = scores_a.get(id_value); b = scores_b.get(id_value)
        if not a and not b:
            continue
        va_n0 = numeric(a, "n0_innovation"); vb_n0 = numeric(b, "n0_innovation")
        va_q = numeric(a, "idea_quality_score"); vb_q = numeric(b, "idea_quality_score")
        row: dict[str, Any] = {
            "id": id_value,
            "year": int(inputs[id_value]["year"]),
            "review_average": targets[id_value].get("review_average"),
            "decision_label": targets[id_value].get("decision_label"),
            "a_n0": va_n0, "b_n0": vb_n0, "a_quality": va_q, "b_quality": vb_q,
        }
        if va_n0 is not None and vb_n0 is not None:
            row["ensemble_n0"] = (va_n0 + vb_n0) / 2
        if va_q is not None and vb_q is not None:
            row["ensemble_quality"] = (va_q + vb_q) / 2
        rows.append(row)

    def paired(field_a: str, field_b: str) -> tuple[list[float], list[float]]:
        x: list[float] = []; y: list[float] = []
        for row in rows:
            if row.get(field_a) is not None and row.get(field_b) is not None:
                x.append(float(row[field_a])); y.append(float(row[field_b]))
        return x, y

    a_n0, b_n0 = paired("a_n0", "b_n0")
    a_q, b_q = paired("a_quality", "b_quality")
    result: dict[str, Any] = {
        "protocol": "Idea-Benchmark v0.4 two-model Codex calibration",
        "product_name": "Idea-Benchmark",
        "compatibility_name": "P-Idea",
        "models": {"model_a": model_metadata(scores_a), "model_b": model_metadata(scores_b)},
        "blind_input_fields": ["title", "abstract", "keywords"],
        "held_out_fields": ["review_average", "review_text", "decision_label"],
        "p_accept_emitted": False,
        "candidate_ids_after_main_track_filter": len(candidate_ids),
        "joined_rows_with_any_model_score": len(rows),
        "complete_case_rows": {
            "n0": sum(row.get("ensemble_n0") is not None for row in rows),
            "idea_quality": sum(row.get("ensemble_quality") is not None for row in rows),
        },
        "inter_model_agreement": {
            "n0": corr(a_n0, b_n0),
            "idea_quality": corr(a_q, b_q),
        },
        "by_year": {},
        "coverage_note": "The ensemble is complete-case only. A blocked or missing model score is retained as missing and excluded from the ensemble correlation.",
        "construct_warning": "review_average is an overall-rating proxy, not a direct human originality/contribution label",
        "evidence_completion": "missing for all abstract-only scores",
        "calibration_status": "two_model_codex_proxy; independent human originality/contribution holdout still required",
    }
    for year in (2026, 2027):
        year_rows = [r for r in rows if r["year"] == year]
        n_any = len(year_rows)
        result["by_year"][str(year)] = {
            "rows_with_any_model_score": n_any,
            "n0_complete_case": summary(year_rows, year, "ensemble_n0", args.n_boot),
            "idea_quality_complete_case": summary(year_rows, year, "ensemble_quality", args.n_boot),
            "model_a_n0": summary(year_rows, year, "a_n0", 0),
            "model_b_n0": summary(year_rows, year, "b_n0", 0),
        }
        result["by_year"][str(year)]["complete_case_coverage"] = {
            "n0": round(sum(r.get("ensemble_n0") is not None for r in year_rows) / n_any, 6) if n_any else None,
            "idea_quality": round(sum(r.get("ensemble_quality") is not None for r in year_rows) / n_any, 6) if n_any else None,
        }
    result["all_years"] = {
        "n0_complete_case": summary(rows, -1, "ensemble_n0") if False else None,
        "idea_quality_complete_case": summary(rows, -1, "ensemble_quality") if False else None,
    }
    # Use pooled metrics explicitly instead of a sentinel year in summary().
    for field, key in (("ensemble_n0", "n0_complete_case"), ("ensemble_quality", "idea_quality_complete_case")):
        pool = [r for r in rows if r.get(field) is not None and r.get("review_average") is not None]
        vals = [float(r[field]) for r in pool]; targets_pool = [float(r["review_average"]) for r in pool]
        result["all_years"][key] = {"n": len(pool), "correlation": corr(vals, targets_pool), "bootstrap": bootstrap(vals, targets_pool, 20261301, n_boot=args.n_boot), "descriptive_decision_auc": decision_auc(vals, [r.get("decision_label") for r in pool])}

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Idea-Benchmark multi-model Codex calibration",
        "",
        "This report uses two direct Codex model runs on title, abstract, and keywords only. Public reviewer averages and decisions are merged after scoring. Scores are abstract-only diagnostics and this report never emits P(Accept).",
        "",
        f"Models: `{', '.join(sorted(set(result['models']['model_a']['models'] + result['models']['model_b']['models'])))}`.",
        f"Candidate IDs after the ICLR 2026 main-track filter and ICLR 2027 public-paper filter: **{len(candidate_ids):,}**. Complete-case ensemble rows: N0 **{result['complete_case_rows']['n0']:,}**, IdeaQuality **{result['complete_case_rows']['idea_quality']:,}**.",
        "",
        "## Inter-model agreement",
        "",
        f"- N0 Spearman **{result['inter_model_agreement']['n0']['spearman']}** (n={result['inter_model_agreement']['n0']['n']:,}).",
        f"- IdeaQuality Spearman **{result['inter_model_agreement']['idea_quality']['spearman']}** (n={result['inter_model_agreement']['idea_quality']['n']:,}).",
        "",
        "## Ensemble versus reviewer-average proxy",
        "",
        "| Year | N0 complete n | N0 Spearman | N0 95% CI | IdeaQuality complete n | IdeaQuality Spearman | IdeaQuality 95% CI |",
        "|---|---:|---:|---|---:|---:|---|",
    ]
    for year in (2026, 2027):
        item = result["by_year"][str(year)]
        n0 = item["n0_complete_case"]; quality = item["idea_quality_complete_case"]
        lines.append(f"| ICLR {year} | {n0['n']:,} | {n0['correlation']['spearman']} | {n0['bootstrap']['spearman_95ci']} | {quality['n']:,} | {quality['correlation']['spearman']} | {quality['bootstrap']['spearman_95ci']} |")
    pooled = result["all_years"]
    lines += ["", f"Pooled complete-case N0 Spearman **{pooled['n0_complete_case']['correlation']['spearman']}** (n={pooled['n0_complete_case']['n']:,}), IdeaQuality Spearman **{pooled['idea_quality_complete_case']['correlation']['spearman']}** (n={pooled['idea_quality_complete_case']['n']:,}).", "", "### Interpretation", "", "Year-stratified metrics are primary. The pooled statistic is descriptive because the 2026 and 2027 reviewer-score distributions differ, so it can be affected by between-year distribution shift.", "", "The ensemble improves robustness only when both model scores exist. It does not establish human originality validity. The human-expert annotation task package remains the required next calibration layer, and missing rows stay missing.", ""]
    args.markdown.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())












