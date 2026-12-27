#!/usr/bin/env python3
"""Run a reproducible, blind, full-corpus ICLR 2026/2027 P-Idea screen.

The scorer only consumes title, abstract, keywords, and area.  Reviewer ratings
and decisions are joined after scoring as held-out targets.  The abstract-only
screen is intentionally a structural proxy for an idea-stage P-Idea score.  It
does not claim to recover a human originality label and it never emits
acceptance probabilities.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pyarrow.parquet as pq
from scipy.stats import kendalltau, pearsonr, spearmanr


WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9_+-]{2,}")
NOVELTY_WORDS = ("novel", "new", "first", "introduce", "propose", "unified", "framework", "paradigm")
MECHANISM_WORDS = ("mechanism", "causal", "intervention", "identify", "identifiability", "explain", "derive", "theorem", "dynamics", "counterfactual", "ablation")
FALSIFY_WORDS = ("evaluate", "experiment", "benchmark", "dataset", "metric", "ablation", "compare", "baseline", "error", "accuracy", "recall", "precision", "robust")
VALUE_WORDS = ("improve", "improvement", "significant", "generalize", "generalization", "scalable", "efficient", "practical", "state-of-the-art", "sota", "impact")
FEAS_WORDS = ("algorithm", "training", "inference", "implementation", "code", "open-source", "parameter", "complexity", "architecture", "model", "loss", "optimization")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _words(text: str) -> list[str]:
    return [m.group(0).lower() for m in WORD_RE.finditer(text or "")]


def _mean_rating(row: dict[str, Any]) -> float | None:
    value = row.get("rating_avg")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    raw = row.get("rating")
    if isinstance(raw, str):
        vals = []
        for x in raw.split(";"):
            try:
                if x.strip(): vals.append(float(x))
            except ValueError:
                pass
        return statistics.mean(vals) if vals else None
    return None


def _decision_2026(status: str | None) -> str | None:
    if status in {"Poster", "Oral"}: return "Accept"
    if status == "Reject": return "Reject"
    if status in {"Withdraw", "Desk Reject"}: return status
    return status


def load_2026(path: Path) -> list[dict[str, Any]]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for row in rows:
        if row.get("track") != "main":
            continue
        out.append({
            "year": 2026, "id": row.get("id") or row.get("paper_id"),
            "title": row.get("title", ""), "abstract": row.get("abstract", ""),
            "keywords": row.get("keywords", ""), "area": row.get("primary_area", ""),
            "reviewer_average": _mean_rating(row), "soundness_average": row.get("soundness_avg"),
            "decision": _decision_2026(row.get("status")),
            "source_status": row.get("status"), "forum_url": row.get("openreview_forum"),
        })
    return out


def _parse_decision_notes(path: Path) -> dict[str, str]:
    decisions: dict[str, str] = {}
    for batch in pq.ParquetFile(path).iter_batches(batch_size=8192, columns=["forum_id", "kind", "content"]):
        for row in batch.to_pylist():
            if row.get("kind") != "decision":
                continue
            try:
                payload = json.loads(row.get("content") or "{}")
            except (TypeError, json.JSONDecodeError):
                continue
            decision = payload.get("decision")
            if decision:
                decisions[str(row.get("forum_id"))] = str(decision)
    return decisions


def load_2027(paperlist_path: Path, notes_path: Path) -> tuple[list[dict[str, Any]], int]:
    rows = json.loads(paperlist_path.read_text(encoding="utf-8"))
    decisions = _parse_decision_notes(notes_path)
    out = []
    for row in rows:
        # The annual export is main-track for 2027. Keep the filter defensive.
        if row.get("track") not in {None, "main"}:
            continue
        forum = row.get("openreview_forum") or row.get("id") or row.get("paper_id")
        out.append({
            "year": 2027, "id": row.get("id") or row.get("paper_id"),
            "title": row.get("title", ""), "abstract": row.get("abstract", ""),
            "keywords": row.get("keywords", ""), "area": row.get("primary_area", ""),
            "reviewer_average": _mean_rating(row), "soundness_average": row.get("soundness_avg"),
            "decision": decisions.get(str(forum)), "source_status": row.get("status"),
            "forum_url": row.get("openreview_forum"),
        })
    return out, len(decisions)


def _clip(x: float, lo: float = 0.0, hi: float = 5.0) -> float:
    return max(lo, min(hi, x))


def _density(tokens: list[str], vocab: tuple[str, ...]) -> float:
    if not tokens: return 0.0
    hit = sum(1 for t in tokens if any(v in t for v in vocab))
    return hit / max(1.0, math.sqrt(len(tokens)))


def score_abstract_only(row: dict[str, Any], corpus_df: Counter[str]) -> dict[str, Any]:
    """P-Idea abstract-only structural proxy, all inputs are pre-review fields."""
    text = " ".join([str(row.get("title", "")), str(row.get("abstract", "")), str(row.get("keywords", ""))])
    toks = _words(text)
    if not toks:
        return {"n0_innovation": None, "idea_quality_proxy": None, "coverage": 0.0, "status": "INPUT_MISSING", "primary_ranking_eligible": False, "calibration_status": "uncalibrated"}
    unique_ratio = len(set(toks)) / max(1, len(toks))
    rare_ratio = sum(1 for t in toks if corpus_df.get(t, 0) <= 3) / max(1, len(toks))
    claim_density = _density(toks, NOVELTY_WORDS)
    novelty = _clip(1.1 + 2.2 * unique_ratio + 1.2 * rare_ratio + 0.7 * claim_density)
    mechanism = _clip(0.4 + 1.55 * _density(toks, MECHANISM_WORDS))
    falsifiability = _clip(0.5 + 1.45 * _density(toks, FALSIFY_WORDS))
    value = _clip(0.5 + 1.5 * _density(toks, VALUE_WORDS))
    feasibility = _clip(0.5 + 1.4 * _density(toks, FEAS_WORDS))
    quality = 100.0 * (0.30 * novelty / 5 + 0.25 * mechanism / 5 + 0.20 * falsifiability / 5 + 0.15 * value / 5 + 0.10 * feasibility / 5)
    # N0 is the novelty-only index, deliberately distinct from the dual-axis score.
    n0 = _clip(2.0 * novelty, 0.0, 10.0)
    return {
        "n0_innovation": round(n0, 4), "idea_quality_proxy": round(quality, 4),
        "coverage": 1.0, "status": "ABSTRACT_ONLY_DIAGNOSTIC",
        "primary_ranking_eligible": False,
        "calibration_status": "uncalibrated_structural_proxy",
        "dimensions": {"novelty": round(novelty, 4), "mechanism": round(mechanism, 4),
                       "falsifiability": round(falsifiability, 4), "value": round(value, 4),
                       "feasibility": round(feasibility, 4)},
        "evidence_completion": None,
    }


def _corr(xs: list[float], ys: list[float]) -> dict[str, Any]:
    n = len(xs)
    if n < 3:
        return {"n": n, "spearman": None, "kendall": None, "pearson": None}
    return {"n": n, "spearman": round(float(spearmanr(xs, ys).statistic), 6),
            "kendall": round(float(kendalltau(xs, ys).statistic), 6),
            "pearson": round(float(pearsonr(xs, ys).statistic), 6)}


def _bootstrap(xs: list[float], ys: list[float], n_boot: int = 500, seed: int = 20261227) -> dict[str, Any]:
    if len(xs) < 3: return {"n": len(xs), "spearman_95ci": None}
    rng = np.random.default_rng(seed)
    x = np.asarray(xs); y = np.asarray(ys); vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(x), len(x))
        vals.append(float(spearmanr(x[idx], y[idx]).statistic))
    return {"n": len(xs), "spearman_95ci": [round(float(np.quantile(vals, .025)), 6), round(float(np.quantile(vals, .975)), 6)], "seed": seed, "n_boot": n_boot}


def _summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    pairs = [(r["score"]["n0_innovation"], r["reviewer_average"]) for r in rows if r["score"].get("n0_innovation") is not None and r.get("reviewer_average") is not None]
    q_pairs = [(r["score"]["idea_quality_proxy"], r["reviewer_average"]) for r in rows if r["score"].get("idea_quality_proxy") is not None and r.get("reviewer_average") is not None]
    decisions = [(r["score"]["n0_innovation"], 1 if r.get("decision") == "Accept" else 0) for r in rows if r["score"].get("n0_innovation") is not None and r.get("decision") in {"Accept", "Reject"}]
    out = {"n_input": len(rows), "n_reviewer_average": len(pairs), "n_final_decision": len(decisions),
           "n0_vs_reviewer_average": _corr([x for x, _ in pairs], [y for _, y in pairs]),
           "idea_quality_proxy_vs_reviewer_average": _corr([x for x, _ in q_pairs], [y for _, y in q_pairs]),
           "n0_bootstrap": _bootstrap([x for x, _ in pairs], [y for _, y in pairs]),
           "decision_counts": dict(Counter(r.get("decision") for r in rows)),
           "decision_target_note": "Descriptive Accept/Reject discrimination only. This is not P(Accept)."}
    if decisions:
        # rank-biserial proxy, avoiding an extra dependency on sklearn metrics.
        a = [x for x, y in decisions if y == 1]; b = [x for x, y in decisions if y == 0]
        auc = (sum(1 for x in a for y in b if x > y) + .5 * sum(1 for x in a for y in b if x == y)) / max(1, len(a) * len(b))
        out["descriptive_decision_auc"] = round(float(auc), 6)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--iclr2026", type=Path, required=True)
    ap.add_argument("--iclr2027", type=Path, required=True)
    ap.add_argument("--iclr2027-notes", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    rows26 = load_2026(args.iclr2026)
    rows27, n_decisions = load_2027(args.iclr2027, args.iclr2027_notes)
    all_rows = rows26 + rows27
    df = Counter()
    for row in all_rows:
        text = " ".join([str(row.get("title", "")), str(row.get("abstract", "")), str(row.get("keywords", ""))])
        df.update(set(_words(text)))
    results = []
    for row in all_rows:
        score = score_abstract_only(row, df)
        results.append({**row, "score": score})
    by_year = {str(y): _summary([r for r in results if r["year"] == y]) for y in (2026, 2027)}
    output = {
        "protocol": "P-Idea v0.3 abstract-only structural screen",
        "score_role": "diagnostic_baseline_only",
        "primary_ranking_eligible": False,
        "calibration_status": "uncalibrated_structural_proxy",
        "blind_input_fields": ["title", "abstract", "keywords"],
        "post_score_stratification_field": "primary_area",
        "held_out_fields": ["reviewer_average", "soundness_average", "review_text", "decision"],
        "construct_warning": "Reviewer average is an overall review score, not a direct human innovation label. This experiment is descriptive consistency, not construct validation.",
        "score_scale": {"n0_innovation": {"min": 0, "max": 10, "unit": "points"}, "idea_quality_proxy": {"min": 0, "max": 100, "unit": "percent"}, "evidence_completion": {"min": 0, "max": 100, "missing_allowed": True}},
        "data_provenance": {
            "iclr2026_source": str(args.iclr2026), "iclr2027_source": str(args.iclr2027), "iclr2027_notes_source": str(args.iclr2027_notes),
            "iclr2026_sha256": _sha256(args.iclr2026), "iclr2027_sha256": _sha256(args.iclr2027), "iclr2027_notes_sha256": _sha256(args.iclr2027_notes),
            "iclr2027_decision_notes": n_decisions,
        },
        "counts": {"iclr2026_main": len(rows26), "iclr2027_main": len(rows27), "total": len(results)},
        "by_year": by_year,
        "rows": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    md = args.output.with_suffix(".md")
    lines = ["# ICLR 2026/2027 P-Idea 全量公开评审一致性实验 / Full Public-Review Consistency Experiment", "", "## 口径 / Scope", "", "本实验在盲评分阶段只使用标题、摘要、关键词和领域。reviewer average、评审文本和决定在评分完成后才加入，作为 held-out targets。reviewer average 是综合评审分，不是直接的人类创新性标签。因此相关系数只能解释为描述性一致性，不能解释为创新性构念效度。", "", "The blind scorer uses only title, abstract, keywords, and area. Reviewer averages, review text, and decisions are joined only after scoring as held-out targets. Reviewer average is an overall review score, not a direct human originality label. Correlations are descriptive consistency diagnostics, not construct validity.", "", "## 数据规模 / Data", "", f"- ICLR 2026 main-track: **{len(rows26):,}**", f"- ICLR 2027 public-paperlist rows: **{len(rows27):,}**", f"- Total: **{len(results):,}**", f"- ICLR 2027 decision notes parsed: **{n_decisions:,}**", "", "## 结果 / Results"]
    for y in (2026, 2027):
        s = by_year[str(y)]
        c = s["n0_vs_reviewer_average"]
        q = s["idea_quality_proxy_vs_reviewer_average"]
        lines += ["", f"### ICLR {y}", "", f"- N0 vs reviewer average: n={c['n']:,}, Spearman={c['spearman']}, Kendall={c['kendall']}, Pearson={c['pearson']}", f"- Idea-quality proxy vs reviewer average: n={q['n']:,}, Spearman={q['spearman']}, Kendall={q['kendall']}, Pearson={q['pearson']}", f"- N0 bootstrap 95% CI: {s['n0_bootstrap'].get('spearman_95ci')}", f"- Decision counts: {s['decision_counts']}", f"- Descriptive decision AUC: {s.get('descriptive_decision_auc')}"]
    lines += ["", "## 解释限制 / Limitations", "", "1. abstract-only structural proxy 不是经过专家标注的创新性评分。", "2. reviewer average 混合了 novelty、significance、soundness、clarity 等维度。", "3. 2026/2027 数据集的公开快照、字段和决定解析必须随 provenance 一起复核。", "4. evidence_completion 在盲评分中保持 missing，不能把没有实验证据误写成 0 或验证完成。", "5. 接受/拒绝区分只做描述性 AUC，绝不输出 P(Accept)。"]
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "counts": output["counts"], "by_year": by_year}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
