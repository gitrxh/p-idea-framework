#!/usr/bin/env python3
"""Run an abstract-only P-Idea check against public ICLR reviewer scores."""
from __future__ import annotations
import argparse, json, math, statistics, subprocess, sys, tempfile
from pathlib import Path
from typing import Any

def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def cards_only(value: Any) -> list[dict[str, Any]]:
    cards = value.get("cards", []) if isinstance(value, dict) else value
    if not isinstance(cards, list):
        raise ValueError("cards input must be a list or an object with cards")
    out = []
    for card in cards:
        item = dict(card)
        item.pop("source", None)
        item.pop("annotation_note", None)
        out.append(item)
    return out

def score(cards_path: Path, cli: Path, output: Path) -> list[dict[str, Any]]:
    cards = cards_only(load(cards_path))
    with tempfile.TemporaryDirectory() as td:
        inp = Path(td) / "cards.json"
        inp.write_text(json.dumps(cards, ensure_ascii=False), encoding="utf-8")
        subprocess.run([sys.executable, str(cli), "batch", "--input", str(inp), "--output", str(output)], check=True)
    return load(output)

def rank(values: list[float]) -> list[float]:
    indexed = sorted(enumerate(values), key=lambda p: p[1])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i + 1
        while j < len(indexed) and indexed[j][1] == indexed[i][1]:
            j += 1
        r = (i + 1 + j) / 2.0
        for k in range(i, j): ranks[indexed[k][0]] = r
        i = j
    return ranks

def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 2: return None
    mx, my = statistics.mean(x), statistics.mean(y)
    dx = math.sqrt(sum((v - mx) ** 2 for v in x)); dy = math.sqrt(sum((v - my) ** 2 for v in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (dx * dy) if dx and dy else None

def spearman(x: list[float], y: list[float]) -> float | None:
    return pearson(rank(x), rank(y))

def kendall(x: list[float], y: list[float]) -> float | None:
    c = d = tx = ty = 0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            dx, dy = x[i] - x[j], y[i] - y[j]
            if dx == 0 and dy == 0: continue
            if dx == 0: tx += 1
            elif dy == 0: ty += 1
            elif dx * dy > 0: c += 1
            else: d += 1
    den = math.sqrt((c + d + tx) * (c + d + ty))
    return (c - d) / den if den else None

def overlap(scores: list[float], target: list[float], k: int) -> float:
    k = min(k, len(scores))
    a = {i for i, _ in sorted(enumerate(scores), key=lambda z: z[1], reverse=True)[:k]}
    b = {i for i, _ in sorted(enumerate(target), key=lambda z: z[1], reverse=True)[:k]}
    return len(a & b) / k if k else 0.0

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cards", type=Path, required=True); p.add_argument("--sample", type=Path, required=True)
    p.add_argument("--cli", type=Path, required=True); p.add_argument("--results", type=Path, required=True)
    p.add_argument("--metrics", type=Path, required=True); args = p.parse_args()
    results = score(args.cards, args.cli, args.results)
    sample = load(args.sample); by_id = {str(x.get("id", x.get("paper_id"))): x for x in sample}
    rows = []
    for result in results:
        rid = str(result["id"]); row = by_id.get(rid) or by_id.get(rid.removeprefix("openreview_"))
        if row is None: raise ValueError(f"missing sample metadata for {rid}")
        provenance = row.get("source", {}) if isinstance(row.get("source", {}), dict) else {}
        scores = row.get("reviewer_scores") or provenance.get("reviewer_scores") or []
        avg = float(row.get("review_average", provenance.get("review_average", statistics.mean(scores) if scores else 0.0)))
        rows.append({"id": rid, "title": result.get("title"), "review_average": avg,
                     "review_sd": row.get("review_sd"), "decision": row.get("decision"),
                     "idea_score": result["idea_score"], "innovation_index": result["p_accept_innovation"]["score_0_10"],
                     "status": result["status"], "coverage": result["coverage"]})
    idea = [float(x["idea_score"]) for x in rows]; novelty = [float(x["innovation_index"]) for x in rows]
    target = [float(x["review_average"]) for x in rows]
    order = sorted(range(len(rows)), key=lambda i: target[i]); q = max(1, len(order) // 4)
    low, high = order[:q], order[-q:]
    metrics = {"n": len(rows), "target": "public OpenReview reviewer-average score",
        "IdeaScore": {"spearman_rho": spearman(idea, target), "kendall_tau": kendall(idea, target), "pearson_r": pearson(idea, target)},
        "InnovationIndex": {"spearman_rho": spearman(novelty, target), "kendall_tau": kendall(novelty, target), "pearson_r": pearson(novelty, target)},
        "top_k_overlap": {"k5": overlap(idea, target, 5), "k10": overlap(idea, target, 10)},
        "low_quartile_mean": {"review_average": statistics.mean(target[i] for i in low), "idea_score": statistics.mean(idea[i] for i in low)},
        "high_quartile_mean": {"review_average": statistics.mean(target[i] for i in high), "idea_score": statistics.mean(idea[i] for i in high)},
        "status_counts": {s: sum(x["status"] == s for x in rows) for s in sorted({x["status"] for x in rows})},
        "rows": rows, "protocol": "P-Idea v0.2", "review_scores_used_after_scoring": True,
        "decision_is_evaluation_only": True,
        "limitations": ["abstract-only cards", "manual annotation", "purposive or stratified sample", "review-score snapshot is not a paper acceptance model"]}
    args.metrics.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
