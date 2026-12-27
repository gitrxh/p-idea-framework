#!/usr/bin/env python3
"""Full ICLR blind P-Idea scoring through the user's local Codex provider.

The provider is the configured Codex CLI/Lingjing endpoint and model
(`gpt-6.3-astra`). This script calls the Responses API directly so a batch of
abstracts is handled in one Codex turn. It never includes reviewer targets in a
prompt and never asks for acceptance probabilities.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import requests

QUALITY_WEIGHTS = {"n0_innovation": 0.30, "mechanism": 0.25, "falsifiability": 0.20, "value": 0.15, "feasibility": 0.10}
ENDPOINT = "https://agent-team-api.lingjing-os.cn/v1/responses"


def load_jsonl(paths: list[Path], limit: int | None = None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in paths:
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))
                    if limit and len(rows) >= limit:
                        return rows
    return rows


def get_token(credential_script: Path) -> str:
    powershell = r"C:\WINDOWS\System32\WindowsPowerShell\v1.0\powershell.exe"
    token = subprocess.check_output([powershell, "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(credential_script)], text=True).strip()
    if not token:
        raise RuntimeError("Codex credential script returned an empty token")
    return token


def build_prompt(batch: list[dict[str, Any]], max_abstract_chars: int) -> tuple[str, str]:
    items = []
    for row in batch:
        abstract = str(row.get("abstract", ""))
        keywords = row.get("keywords", [])
        if isinstance(keywords, list):
            keywords = keywords[:20]
        else:
            keywords = str(keywords)[:500]
        items.append({"id": row.get("id"), "year": row.get("year"), "title": str(row.get("title", ""))[:500], "abstract": abstract[:max_abstract_chars], "keywords": keywords})
    prompt = (
        "Act as the P-Idea idea-stage reviewer. Read only the title, abstract, and keywords in INPUTS. "
        "Do not use reviewer scores, review text, decisions, or external lookup. Score every item independently. "
        "Missing experiments remain missing and cannot count as evidence completion. Return one compact JSON array "
        "and no prose. Preserve id and year. Use n0_innovation in [0,10] and mechanism, falsifiability, value, "
        "feasibility in [0,5]. n0 is the novelty index. mechanism is an explanatory or intervention claim. "
        "falsifiability is the presence of a discriminating test or prediction. value is scientific or practical "
        "importance. feasibility is implementation concreteness. Do not output acceptance odds.\nINPUTS="
        + json.dumps(items, ensure_ascii=False, separators=(",", ":"))
        + "\nOUTPUT KEYS=id,year,n0_innovation,mechanism,falsifiability,value,feasibility"
    )
    return prompt, hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def extract_text(response: dict[str, Any]) -> str:
    texts: list[str] = []
    for item in response.get("output", []) or []:
        for content in item.get("content", []) or []:
            if content.get("type") in {"output_text", "text"} and isinstance(content.get("text"), str):
                texts.append(content["text"])
    return "\n".join(texts)


def parse_array(text: str, ids: set[str]) -> list[dict[str, Any]]:
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end <= start:
        raise ValueError("Codex response did not contain a JSON array")
    values = json.loads(text[start:end + 1])
    if not isinstance(values, list):
        raise ValueError("Codex output array expected")
    out, seen = [], set()
    for value in values:
        if not isinstance(value, dict) or str(value.get("id")) not in ids:
            raise ValueError("unknown or malformed id")
        item = {"id": str(value["id"]), "year": int(value["year"]), "n0_innovation": float(value["n0_innovation"]), "mechanism": float(value["mechanism"]), "falsifiability": float(value["falsifiability"]), "value": float(value["value"]), "feasibility": float(value["feasibility"])}
        if not 0 <= item["n0_innovation"] <= 10:
            raise ValueError("n0 out of range")
        if any(not 0 <= item[k] <= 5 for k in ("mechanism", "falsifiability", "value", "feasibility")):
            raise ValueError("dimension out of range")
        if item["id"] in seen:
            raise ValueError("duplicate id")
        seen.add(item["id"]); out.append(item)
    if seen != ids:
        raise ValueError("Codex omitted one or more ids")
    return out


def call_batch(batch: list[dict[str, Any]], token: str, model: str, max_chars: int, max_output_tokens: int, retries: int) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    prompt, prompt_hash = build_prompt(batch, max_chars)
    ids = {str(r["id"]) for r in batch}
    last_error = ""
    for attempt in range(retries + 1):
        try:
            response = requests.post(ENDPOINT, headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"}, json={"model": model, "input": [{"role": "user", "content": [{"type": "input_text", "text": prompt}]}], "reasoning": {"effort": "low"}, "max_output_tokens": max_output_tokens, "store": False}, timeout=120)
            response.raise_for_status()
            envelope = response.json()
            if envelope.get("status") != "completed":
                raise RuntimeError(f"Codex response status={envelope.get('status')}")
            values = parse_array(extract_text(envelope), ids)
            return values, {"status": "ok", "prompt_sha256": prompt_hash, "attempt": attempt + 1, "model": envelope.get("model"), "response_id": envelope.get("id"), "usage": envelope.get("usage")}
        except Exception as exc:
            last_error = str(exc)
            time.sleep(min(2 ** attempt, 8))
    if len(batch) > 1:
        mid = len(batch) // 2
        left, lm = call_batch(batch[:mid], token, model, max_chars, max_output_tokens, retries)
        right, rm = call_batch(batch[mid:], token, model, max_chars, max_output_tokens, retries)
        return left + right, {"status": "split_after_error", "prompt_sha256": prompt_hash, "error": last_error, "children": [lm, rm]}
    return [], {"status": "error", "prompt_sha256": prompt_hash, "error": last_error}


def make_result(row: dict[str, Any], item: dict[str, Any], meta: dict[str, Any]) -> dict[str, Any]:
    quality = 100 * (QUALITY_WEIGHTS["n0_innovation"] * item["n0_innovation"] / 10 + sum(QUALITY_WEIGHTS[k] * item[k] / 5 for k in ("mechanism", "falsifiability", "value", "feasibility")))
    return {"id": item["id"], "year": row["year"], "model": meta.get("model", "gpt-6.3-astra"), "score_type": "abstract_only_codex_v1", "n0_innovation": round(item["n0_innovation"], 4), "idea_quality_score": round(quality, 4), "dimensions": {k: round(item[k], 4) for k in ("mechanism", "falsifiability", "value", "feasibility")}, "evidence_completion": None, "coverage": 1.0, "status": "ABSTRACT_ONLY_DIAGNOSTIC", "primary_ranking_eligible": False, "calibration_status": "uncalibrated_codex_abstract_screen", "prompt_sha256": meta.get("prompt_sha256"), "response_id": meta.get("response_id"), "parser_status": meta.get("status")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--credential-script", type=Path, default=Path(r"C:\Users\zrx\AppData\Local\CodexCLI-Lingjing\credential.ps1"))
    ap.add_argument("--model", default="gpt-6.3-astra")
    ap.add_argument("--batch-size", type=int, default=20)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--max-abstract-chars", type=int, default=700)
    ap.add_argument("--max-output-tokens", type=int, default=3000)
    ap.add_argument("--retries", type=int, default=1)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    rows = load_jsonl(args.inputs, args.limit)
    done: dict[str, dict[str, Any]] = {}
    if args.output.exists():
        with args.output.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    item = json.loads(line); done[str(item["id"])] = item
    pending = [row for row in rows if str(row["id"]) not in done]
    batches = [pending[i:i + args.batch_size] for i in range(0, len(pending), args.batch_size)]
    token = get_token(args.credential_script)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with args.output.open("a", encoding="utf-8") as out:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            future_map = {pool.submit(call_batch, batch, token, args.model, args.max_abstract_chars, args.max_output_tokens, args.retries): batch for batch in batches}
            for index, future in enumerate(concurrent.futures.as_completed(future_map), 1):
                batch = future_map[future]
                values, meta = future.result()
                by_id = {str(row["id"]): row for row in batch}
                for item in values:
                    out.write(json.dumps(make_result(by_id[item["id"]], item, meta), ensure_ascii=False) + "\n")
                out.flush(); written += len(values)
                if index % 10 == 0 or index == len(batches):
                    print(json.dumps({"batches_done": index, "batches_total": len(batches), "rows_written_this_run": written, "pending_rows": len(pending), "last_batch_status": meta.get("status")}, ensure_ascii=False), flush=True)
    print(json.dumps({"input_rows": len(rows), "existing_rows": len(done), "new_batches": len(batches), "rows_written_this_run": written, "output": str(args.output), "model": args.model}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
