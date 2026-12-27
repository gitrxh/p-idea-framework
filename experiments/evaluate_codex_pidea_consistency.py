#!/usr/bin/env python3
"""Evaluate Codex P-Idea abstract scores against held-out public ratings."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import kendalltau, pearsonr, spearmanr


def read_jsonl(paths: list[Path]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for path in paths:
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line); out[str(row["id"])] = row
    return out


def corr(pairs: list[tuple[float, float]]) -> dict[str, Any]:
    if len(pairs) < 3:
        return {"n": len(pairs), "spearman": None, "kendall": None, "pearson": None}
    x = [a for a, _ in pairs]; y = [b for _, b in pairs]
    return {"n": len(pairs), "spearman": round(float(spearmanr(x, y).statistic), 6), "kendall": round(float(kendalltau(x, y).statistic), 6), "pearson": round(float(pearsonr(x, y).statistic), 6)}


def bootstrap(pairs: list[tuple[float, float]], n_boot: int, seed: int) -> dict[str, Any]:
    if len(pairs) < 3: return {"n": len(pairs), "spearman_95ci": None}
    x = np.asarray([a for a, _ in pairs]); y = np.asarray([b for _, b in pairs]); rng = np.random.default_rng(seed); vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(x), len(x)); vals.append(float(spearmanr(x[idx], y[idx]).statistic))
    return {"n": len(pairs), "spearman_95ci": [round(float(np.quantile(vals, .025)), 6), round(float(np.quantile(vals, .975)), 6)], "seed": seed, "n_boot": n_boot}


def auc(rows: list[dict[str, Any]]) -> float | None:
    pairs = [(r["score"]["idea_quality_score"], 1 if r["target"].get("decision_label") == "Accept" else 0) for r in rows if r["target"].get("decision_label") in {"Accept", "Reject"}]
    pos = [x for x, y in pairs if y == 1]; neg = [x for x, y in pairs if y == 0]
    if not pos or not neg: return None
    return round((sum(x > y for x in pos for y in neg) + .5 * sum(x == y for x in pos for y in neg)) / (len(pos) * len(neg)), 6)


def summarize(rows: list[dict[str, Any]], year: int) -> dict[str, Any]:
    sub = [r for r in rows if r["year"] == year]
    pairs_n0 = [(r["score"]["n0_innovation"], r["target"]["review_average"]) for r in sub if r["target"].get("review_average") is not None]
    pairs_q = [(r["score"]["idea_quality_score"], r["target"]["review_average"]) for r in sub if r["target"].get("review_average") is not None]
    eligible = [r for r in sub if r["target"].get("decision_label") in {"Accept", "Reject"}]
    return {"n_scored": len(sub), "n_reviewer_average": len(pairs_q), "n_primary_decision_subset": len(eligible), "n0_vs_reviewer_average": corr(pairs_n0), "idea_quality_vs_reviewer_average": corr(pairs_q), "n0_bootstrap": bootstrap(pairs_n0, 1000, 20261228 + year), "idea_quality_bootstrap": bootstrap(pairs_q, 1000, 20261228 + year), "decision_counts": {k: sum(r["target"].get("decision_label") == k for r in sub) for k in ("Accept", "Reject")}, "descriptive_decision_auc": auc(sub)}


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--scores", type=Path, required=True); ap.add_argument("--inputs", nargs="+", type=Path, required=True); ap.add_argument("--targets", nargs="+", type=Path, required=True); ap.add_argument("--output", type=Path, required=True); ap.add_argument("--markdown", type=Path, required=True); args = ap.parse_args()
    scores = read_jsonl([args.scores]); inputs = read_jsonl(args.inputs); targets = read_jsonl(args.targets)
    rows=[]; parser_counts={}
    for id_value, score in scores.items():
        parser_counts[score.get("parser_status", "missing")] = parser_counts.get(score.get("parser_status", "missing"), 0) + 1
        if score.get("parser_status") not in {"ok", "split_after_error"} or score.get("n0_innovation") is None or id_value not in inputs or id_value not in targets: continue
        rows.append({"id": id_value, "year": int(inputs[id_value]["year"]), "score": score, "target": targets[id_value]})
    models = sorted({str(row.get("model")) for row in scores.values() if row.get("model")})
    result={"protocol":"P-Idea v0.3 Codex abstract-only blind consistency","model":models[0] if len(models) == 1 else models,"blind_input_fields":["title","abstract","keywords"],"held_out_fields":["reviewer_average","review_text","decision_label"],"score_role":"diagnostic_until_originality_calibration","p_accept_emitted":False,"score_rows":len(scores),"valid_joined_rows":len(rows),"parser_status_counts":parser_counts,"by_year":{str(y):summarize(rows,y) for y in (2026,2027)},"construct_warning":"reviewer_average is an overall rating proxy, not a direct human innovation label","evidence_completion":"missing for all abstract-only scores"}
    args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# Codex P-Idea ICLR 2026/2027 blind consistency / Codex P-Idea 盲评一致性', '', '评分只使用 title、abstract、keywords。reviewer average、review text 和 decision label 在评分后合并。reviewer average 是综合评审代理标签。', '', '| Year | scored | reviewer average n | N0 Spearman | IdeaQuality Spearman | decision AUC |', '|---|---:|---:|---:|---:|---:|']
    for y in (2026,2027):
        s=result['by_year'][str(y)]; lines.append(f"| ICLR {y} | {s['n_scored']:,} | {s['n_reviewer_average']:,} | {s['n0_vs_reviewer_average']['spearman']} | {s['idea_quality_vs_reviewer_average']['spearman']} | {s['descriptive_decision_auc']} |")
    lines += ['', '模型分数属于 `ABSTRACT_ONLY_DIAGNOSTIC`，evidence_completion 保持 missing，primary ranking eligibility 为 false。该报告不输出 P(Accept)。', '', 'Codex scores remain diagnostic until an independent human originality/contribution holdout is available.']
    args.markdown.write_text('\n'.join(lines)+'\n',encoding='utf-8'); print(json.dumps(result,ensure_ascii=False,indent=2)); return 0


if __name__ == '__main__': raise SystemExit(main())
