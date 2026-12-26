#!/usr/bin/env python3
"""Reproduce ICLR 2026/2027 abstract-only P-Idea validation and decision diagnostics.

The CLI is run blind. Reviewer aggregates and decisions are joined only after scoring.
Decision AUC is a descriptive diagnostic for this purposive sample, never P(Accept).
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--cards", type=Path, required=True)
    p.add_argument("--sample", type=Path, required=True)
    p.add_argument("--cli", type=Path, required=True)
    p.add_argument("--results", type=Path, required=True)
    p.add_argument("--metrics", type=Path, required=True)
    args = p.parse_args()
    base_runner = Path(__file__).with_name("run_iclr_abstract_review_validation.py")
    subprocess.run([
        sys.executable, str(base_runner), "--cards", str(args.cards),
        "--sample", str(args.sample), "--cli", str(args.cli),
        "--results", str(args.results), "--metrics", str(args.metrics)
    ], check=True)
    metrics = json.loads(args.metrics.read_text(encoding="utf-8"))
    targets = json.loads(args.sample.read_text(encoding="utf-8"))
    by_id = {str(x.get("id", x.get("paper_id"))): x for x in targets}
    rows = []
    for row in metrics.get("rows", []):
        t = by_id[str(row["id"])]
        merged = dict(row)
        merged["decision"] = t.get("decision")
        merged["decision_available"] = bool(t.get("decision_available", t.get("decision") is not None))
        rows.append(merged)
    y = [1 if str(x.get("decision", "")).lower().startswith("accept") else 0 for x in rows]
    scores = [float(x["idea_score"]) for x in rows]
    pos = [s for s, label in zip(scores, y) if label]
    neg = [s for s, label in zip(scores, y) if not label]
    auc = (sum(1 if a > b else .5 if a == b else 0 for a in pos for b in neg) /
           (len(pos) * len(neg))) if pos and neg else None
    metrics["rows"] = rows
    metrics["decision_metrics"] = {
        "accept_n": sum(y), "reject_n": len(y) - sum(y),
        "IdeaScore_auc": auc, "label": "final public decision when present",
        "warning": "descriptive diagnostic for a purposive abstract-only sample; never P(Accept)"
    }
    args.metrics.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"n": len(rows), "IdeaScore": metrics.get("IdeaScore"),
                      "InnovationIndex": metrics.get("InnovationIndex"),
                      "decision_metrics": metrics["decision_metrics"],
                      "status_counts": metrics.get("status_counts")}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
