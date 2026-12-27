#!/usr/bin/env python3
"""Calibrate a blinded LLM abstract screen on a small held-out sample.

This is a calibration audit, not a replacement for the full-corpus structural
screen. Reviewer averages are never included in prompts. The targets are joined
only after each model response is parsed.
"""
from __future__ import annotations

import argparse, concurrent.futures, json, random, re, subprocess, sys
from pathlib import Path
from scipy.stats import kendalltau, pearsonr, spearmanr

JSON_RE = re.compile(r"\{.*\}", re.S)


def parse_content(text: str) -> dict:
    m = JSON_RE.search(text or "")
    if not m: raise ValueError("no JSON object")
    obj = json.loads(m.group(0))
    for k in ("n0", "mechanism", "falsifiability", "value", "feasibility"):
        if not isinstance(obj.get(k), (int, float)): raise ValueError(f"missing numeric {k}")
    return {k: float(obj[k]) for k in ("n0", "mechanism", "falsifiability", "value", "feasibility")}


def prompt_for(row: dict) -> str:
    title = str(row.get("title", ""))[:500]
    abstract = str(row.get("abstract", ""))[:3500]
    keywords = str(row.get("keywords", ""))[:700]
    return ("You are an idea-stage research reviewer. Use only the title, abstract, keywords, and area below. "
            "Do not infer acceptance and do not use any review or decision information. Return JSON only with "
            "n0 on 0-10 and mechanism, falsifiability, value, feasibility on 0-5. Missing evidence must not be "
            "treated as experimental confirmation.\nTITLE: " + title + "\nABSTRACT: " + abstract + "\nKEYWORDS: " + keywords +
            "\nJSON keys: n0, mechanism, falsifiability, value, feasibility")


def run_one(row: dict, py: str, api: str, model: str) -> dict:
    cmd = [py, "-X", "utf8", "-B", api, "--model", model, "--prompt", prompt_for(row), "--max-tokens", "300", "--json"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=100)
        envelope = json.loads(p.stdout)
        parsed = parse_content(envelope.get("content", ""))
        q = 100 * (.30 * parsed["n0"] / 10 + .25 * parsed["mechanism"] / 5 + .20 * parsed["falsifiability"] / 5 + .15 * parsed["value"] / 5 + .10 * parsed["feasibility"] / 5)
        return {"id": row["id"], "year": row["year"], "reviewer_average": row.get("reviewer_average"), "llm": {**parsed, "idea_quality_proxy": round(q, 4)}, "status": "ok", "returned_model": envelope.get("returned_model"), "finish_reason": envelope.get("finish_reason")}
    except Exception as e:
        return {"id": row.get("id"), "year": row.get("year"), "reviewer_average": row.get("reviewer_average"), "status": "error", "error": str(e)}


def corr(rows, key):
    pairs = [(r["llm"][key], r["reviewer_average"]) for r in rows if r.get("status") == "ok" and r.get("reviewer_average") is not None]
    if len(pairs) < 3: return {"n": len(pairs), "spearman": None, "kendall": None, "pearson": None}
    x=[a for a,_ in pairs]; y=[b for _,b in pairs]
    return {"n":len(pairs),"spearman":round(float(spearmanr(x,y).statistic),6),"kendall":round(float(kendalltau(x,y).statistic),6),"pearson":round(float(pearsonr(x,y).statistic),6)}


def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("--input",type=Path,required=True); ap.add_argument("--output",type=Path,required=True); ap.add_argument("--sample-per-year",type=int,default=100); ap.add_argument("--workers",type=int,default=8); ap.add_argument("--python",default=sys.executable); ap.add_argument("--api",required=True); ap.add_argument("--model",default="qwen3.8-flash-next-2"); args=ap.parse_args()
    data=json.loads(args.input.read_text(encoding="utf-8")); rng=random.Random(20261227); selected=[]
    for year in (2026,2027):
        rows=[r for r in data["rows"] if r["year"]==year and r.get("reviewer_average") is not None]
        rows.sort(key=lambda r:r["reviewer_average"])
        # Equal-size rank strata prevent the calibration sample from being dominated by the modal rating.
        strata=[rows[i*len(rows)//4:(i+1)*len(rows)//4] for i in range(4)]
        n=args.sample_per_year//4
        for s in strata: selected.extend(rng.sample(s,min(n,len(s))))
    results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs=[ex.submit(run_one,r,args.python,args.api,args.model) for r in selected]
        for fut in concurrent.futures.as_completed(futs): results.append(fut.result())
    summary={str(y):{"n":sum(r.get("status")=="ok" and r["year"]==y for r in results),"n0":corr([r for r in results if r["year"]==y],"n0"),"idea_quality_proxy":corr([r for r in results if r["year"]==y],"idea_quality_proxy")} for y in (2026,2027)}
    out={"protocol":"P-Idea v0.3 blinded LLM abstract calibration","model":args.model,"sample_per_year":args.sample_per_year,"workers":args.workers,"input":str(args.input),"held_out_target":"reviewer_average joined after model scoring","summary":summary,"results":results}
    args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    md=args.output.with_suffix('.md'); lines=["# LLM abstract calibration / LLM 摘要盲评校准", "", "只向模型提供标题、摘要和关键词。reviewer average 在调用后才加入。", "", f"Model: `{args.model}`; sample/year: {args.sample_per_year}; workers: {args.workers}"]
    for y in (2026,2027): lines += ["",f"## ICLR {y}","",f"- N0: {summary[str(y)]['n0']}",f"- Idea quality proxy: {summary[str(y)]['idea_quality_proxy']}"]
    lines += ["", "这是小样本校准，不是对全量的替代，也不是人类创新性真值。"]
    md.write_text("\n".join(lines)+"\n",encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2)); return 0

if __name__=='__main__': raise SystemExit(main())
