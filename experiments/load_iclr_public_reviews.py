#!/usr/bin/env python3
"""Load fixed public ICLR review snapshots without leaking targets to scoring.

The loader has two deliberate outputs for every edition. ``score_inputs`` contains
only the title, abstract, keywords and primary area that are allowed at idea
stage. ``targets`` contains held-out reviewer aggregates and final decisions.
The normalized record keeps provenance and audit fields so a later scoring run
can be reproduced. This module does not call an LLM and does not compute
P(Accept).

Large source files are never written to the repository by default. Pass
``--cache-dir`` to a volume with enough space, or pass local paths explicitly.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

ICLR2026_REVISION = "15b56b22978daeef614dae3dc84faac06b32d1c0"
ICLR2026_URL = (
    "https://huggingface.co/datasets/papercopilot/paperlists/resolve/"
    f"{ICLR2026_REVISION}/iclr/iclr2026.json"
)
ICLR2027_REVISION = "9327bcf"
ICLR2027_URLS = {
    "submissions": f"https://huggingface.co/datasets/nielsr/iclr-2027-reviews/resolve/{ICLR2027_REVISION}/data/submissions.parquet",
    "reviews": f"https://huggingface.co/datasets/nielsr/iclr-2027-reviews/resolve/{ICLR2027_REVISION}/data/reviews.parquet",
    "notes": f"https://huggingface.co/datasets/nielsr/iclr-2027-reviews/resolve/{ICLR2027_REVISION}/data/notes.parquet",
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _download(url: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    tmp = destination.with_suffix(destination.suffix + ".part")
    try:
        with urllib.request.urlopen(url, timeout=120) as response, tmp.open("wb") as out:
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                out.write(block)
        tmp.replace(destination)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    return destination


def _resolve_source(
    supplied: Path | None,
    url: str,
    cache_dir: Path,
    default_name: str,
    allow_download: bool,
) -> tuple[Path | None, dict[str, Any]]:
    candidates = [supplied] if supplied else [cache_dir / default_name]
    for candidate in candidates:
        if candidate and candidate.exists() and candidate.is_file():
            return candidate, {"path": str(candidate), "downloaded": False}
    if not allow_download:
        return None, {
            "path": str(candidates[0]) if candidates else None,
            "downloaded": False,
            "blocked": "source missing and --download was not supplied",
            "url": url,
        }
    destination = supplied or (cache_dir / default_name)
    try:
        _download(url, destination)
        return destination, {"path": str(destination), "downloaded": True}
    except Exception as exc:
        return None, {
            "path": str(destination),
            "downloaded": False,
            "blocked": f"download failed: {type(exc).__name__}: {exc}",
            "url": url,
        }


def _clean_text(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    text = str(value).strip()
    return text or None


def _list_value(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return [str(x).strip() for x in value if str(x).strip()]
    text = str(value).strip()
    if not text:
        return []
    # Paper Copilot uses both JSON-like lists and semicolon-separated fields.
    if text[:1] in "[('\"":
        try:
            parsed = json.loads(text) if text.startswith("[") else ast.literal_eval(text)
            if isinstance(parsed, (list, tuple)):
                return _list_value(parsed)
        except Exception:
            pass
    return [part.strip() for part in re.split(r"[;,|]", text) if part.strip()]


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(float(value)) else None
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "null", "n/a", "na", "missing", "-"}:
        return None
    # Values can be ``8: Strong accept`` or ``8``.
    match = re.search(r"[-+]?\d+(?:\.\d+)?", text)
    if not match:
        return None
    try:
        result = float(match.group(0))
        return result if math.isfinite(result) else None
    except ValueError:
        return None


def _numbers(value: Any) -> list[float]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [n for x in value if (n := _number(x)) is not None]
    text = str(value).strip()
    if not text:
        return []
    # The annual Paper Copilot export stores one rating per reviewer separated
    # by semicolons. Also accept commas for tiny local fixtures.
    result = []
    for part in re.split(r"[;|,]", text):
        if (n := _number(part)) is not None:
            result.append(n)
    return result


def _aggregate(values: Iterable[Any]) -> dict[str, Any]:
    nums = [n for value in values for n in _numbers(value)]
    if not nums:
        return {"review_average": None, "review_sd": None, "review_n": 0}
    avg = sum(nums) / len(nums)
    sd = math.sqrt(sum((x - avg) ** 2 for x in nums) / (len(nums) - 1)) if len(nums) > 1 else 0.0
    return {"review_average": avg, "review_sd": sd, "review_n": len(nums)}


def _record_id(row: dict[str, Any], fallback: str) -> str:
    for key in ("id", "forum_id", "forum", "paper_id", "uid", "number"):
        value = _clean_text(row.get(key))
        if value:
            return value
    return fallback


def _score_input(record: dict[str, Any]) -> dict[str, Any]:
    # This function is intentionally an allow-list. Review text, ratings,
    # decisions, area labels and URLs cannot accidentally enter the blind
    # scoring input. Primary area remains in normalized metadata for later
    # stratification only.
    return {
        "id": record["id"],
        "year": record["year"],
        "title": record.get("title"),
        "abstract": record.get("abstract"),
        "keywords": record.get("keywords", []),
        "stage": "idea",
        "input_fields": ["title", "abstract", "keywords"],
    }


def _target(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": record["id"],
        "year": record["year"],
        "review_average": record.get("review_average"),
        "review_sd": record.get("review_sd"),
        "review_n": record.get("review_n", 0),
        "decision": record.get("decision"),
        "decision_label": record.get("decision_label"),
        "decision_source": record.get("decision_source"),
        "primary_benchmark_eligible": record.get("primary_benchmark_eligible", False),
        "source_revision": record.get("source_revision"),
        "source_sha256": record.get("source_sha256"),
    }


def _load_json_rows(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        for key in ("papers", "rows", "data", "records"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
    if not isinstance(data, list):
        raise ValueError(f"expected JSON array in {path}")
    return [row for row in data if isinstance(row, dict)]


def _decision_label(year: int, value: Any) -> str | None:
    """Map source-specific outcome strings to a documented binary target."""
    text = (_clean_text(value) or "").lower()
    if year == 2026:
        if text in {"poster", "oral"}:
            return "Accept"
        if text == "reject":
            return "Reject"
        return None
    if text.startswith("accept") and "conditional" not in text:
        return "Accept"
    if text.startswith("reject"):
        return "Reject"
    if "conditional" in text and "accept" in text:
        return "Conditional Accept"
    return None


def _normalize_2026(rows: list[dict[str, Any]], source_meta: dict[str, Any], sha256: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    normalized = []
    track_counts = Counter()
    status_counts = Counter()
    missing = Counter()
    for index, row in enumerate(rows):
        track = _clean_text(row.get("track")) or "unknown"
        status = _clean_text(row.get("status") or row.get("decision"))
        track_counts[track] += 1
        status_counts[status or "missing"] += 1
        # All records are retained for audit. The primary benchmark is main
        # track and excludes withdrawn/desk-rejected workflow outcomes.
        title = _clean_text(row.get("title"))
        abstract = _clean_text(row.get("abstract"))
        keywords = _list_value(row.get("keywords") or row.get("keyword"))
        area = _clean_text(row.get("primary_area") or row.get("area") or row.get("subject"))
        for name, value in (("title", title), ("abstract", abstract), ("keywords", keywords), ("primary_area", area)):
            if value is None or value == []:
                missing[name] += 1
        aggregate = _aggregate([row.get("rating") or row.get("ratings")])
        decision = status
        decision_label = _decision_label(2026, decision) if track.lower() == "main" else None
        eligible = track.lower() == "main" and decision_label in {"Accept", "Reject"}
        normalized.append(
            {
                "id": _record_id(row, f"iclr2026-row-{index + 1}"),
                "year": 2026,
                "title": title,
                "abstract": abstract,
                "keywords": keywords,
                "primary_area": area,
                "track": track,
                "decision": decision,
                "decision_label": decision_label,
                "decision_source": "papercopilot.status",
                **aggregate,
                "primary_benchmark_eligible": eligible,
                "source_url": ICLR2026_URL,
                "source_revision": ICLR2026_REVISION,
                "source_sha256": sha256,
                "source_row": index,
            }
        )
    audit = {
        "n_rows": len(normalized),
        "track_counts": dict(track_counts),
        "decision_counts": dict(status_counts),
        "primary_benchmark_n": sum(x["primary_benchmark_eligible"] for x in normalized),
        "missing_fields": dict(missing),
    }
    return normalized, audit


def _iter_parquet_rows(path: Path, columns: list[str], batch_size: int = 8192):
    """Stream selected columns so the 451 MB notes file stays bounded in RAM."""
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError("pyarrow is required to read ICLR 2027 parquet files") from exc
    parquet = pq.ParquetFile(path)
    available = set(parquet.schema.names)
    selected = [column for column in columns if column in available]
    for batch in parquet.iter_batches(batch_size=batch_size, columns=selected, use_threads=False):
        yield from batch.to_pylist()


def _content_decision(value: Any) -> str | None:
    if isinstance(value, dict):
        for key in ("decision", "final_decision", "venue", "recommendation"):
            if _clean_text(value.get(key)):
                return _clean_text(value[key])
        return None
    text = _clean_text(value)
    if not text:
        return None
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return _content_decision(parsed)
    except Exception:
        pass
    return text


def _normalize_2027(submissions: Iterable[dict[str, Any]], reviews: Iterable[dict[str, Any]], notes: Iterable[dict[str, Any]], source_meta: dict[str, Any], sha: dict[str, str]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    review_values: defaultdict[str, list[Any]] = defaultdict(list)
    review_counts: Counter[str] = Counter()
    review_row_count = 0
    if reviews is not None:
        for row in reviews:
            review_row_count += 1
            forum = _clean_text(row.get("forum_id"))
            if not forum:
                continue
            review_values[forum].append(row.get("rating"))
            review_counts[forum] += 1
    decisions: dict[str, str] = {}
    decision_counts: Counter[str] = Counter()
    note_row_count = 0
    if notes is not None:
        for row in notes:
            note_row_count += 1
            if str(row.get("kind") or "").strip().lower() != "decision":
                continue
            forum = _clean_text(row.get("forum_id"))
            decision = _content_decision(row.get("content"))
            if forum and decision:
                decisions[forum] = decision
                decision_counts[decision] += 1
    normalized = []
    missing = Counter()
    for index, raw in enumerate(submissions):
        forum = _record_id(raw, f"iclr2027-row-{index + 1}")
        title = _clean_text(raw.get("title"))
        abstract = _clean_text(raw.get("abstract"))
        keywords = _list_value(raw.get("keywords"))
        area = _clean_text(raw.get("primary_area"))
        for name, value in (("title", title), ("abstract", abstract), ("keywords", keywords), ("primary_area", area)):
            if value is None or value == []:
                missing[name] += 1
        aggregate = _aggregate(review_values.get(forum, []))
        if not aggregate["review_n"]:
            # Preserve an explicit zero-review target as missing average.
            aggregate["review_n"] = review_counts.get(forum, 0)
        decision = decisions.get(forum)
        decision_label = _decision_label(2027, decision)
        workflow_status = _clean_text(raw.get("status"))
        primary_status = (decision or "").lower()
        eligible = decision_label in {"Accept", "Reject"}
        normalized.append(
            {
                "id": forum,
                "year": 2027,
                "title": title,
                "abstract": abstract,
                "keywords": keywords,
                "primary_area": area,
                "track": "main",
                "workflow_status": workflow_status,
                "decision": decision,
                "decision_label": decision_label,
                "decision_source": "nielsr.notes[kind=decision].content",
                **aggregate,
                "primary_benchmark_eligible": eligible,
                "source_url": ICLR2027_URLS["submissions"],
                "source_revision": ICLR2027_REVISION,
                "source_sha256": sha.get("submissions"),
                "source_row": index,
                "review_source_sha256": sha.get("reviews"),
                "decision_source_sha256": sha.get("notes"),
            }
        )
    audit = {
        "n_rows": len(normalized),
        "review_rows": review_row_count,
        "note_rows": note_row_count,
        "decision_rows": sum(decision_counts.values()),
        "decision_counts": dict(decision_counts),
        "primary_benchmark_n": sum(x["primary_benchmark_eligible"] for x in normalized),
        "missing_fields": dict(missing),
        "submissions_without_decision": sum(x["decision"] is None for x in normalized),
        "submissions_without_review": sum(x["review_n"] == 0 for x in normalized),
    }
    return normalized, audit


def _write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            n += 1
    return n


def _field_audit(records: list[dict[str, Any]]) -> dict[str, Any]:
    fields = ("title", "abstract", "keywords", "primary_area", "review_average", "decision", "decision_label")
    return {field: {"present": sum(r.get(field) not in (None, "", []) for r in records), "missing": sum(r.get(field) in (None, "", []) for r in records)} for field in fields}


def run(args: argparse.Namespace) -> dict[str, Any]:
    cache_dir = Path(args.cache_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).isoformat()
    provenance: dict[str, Any] = {
        "protocol": "P-Idea public-review loader v1",
        "generated_at_utc": generated_at,
        "score_is_not_p_accept": True,
        "scoring_input_allowlist": ["title", "abstract", "keywords"],
        "targets_are_held_out": True,
        "sources": {},
        "editions": {},
        "blockers": [],
    }
    all_records: list[dict[str, Any]] = []
    # ICLR 2026 annual JSON
    source, meta = _resolve_source(args.iclr2026, ICLR2026_URL, cache_dir, "iclr2026.json", args.download)
    meta.update({"url": ICLR2026_URL, "revision": ICLR2026_REVISION})
    provenance["sources"]["iclr2026"] = meta
    if source:
        sha = _sha256(source)
        meta["sha256"] = sha
        rows = _load_json_rows(source)
        records, audit = _normalize_2026(rows, meta, sha)
        provenance["editions"]["iclr2026"] = {**audit, "source_path": str(source), "field_audit": _field_audit(records)}
        all_records.extend(records)
        _write_jsonl(out_dir / "iclr2026_normalized.jsonl", records)
        _write_jsonl(out_dir / "iclr2026_score_inputs.jsonl", (_score_input(r) for r in records))
        _write_jsonl(out_dir / "iclr2026_targets.jsonl", (_target(r) for r in records))
    else:
        provenance["blockers"].append("iclr2026 source unavailable")
    # ICLR 2027 parquet trio
    paths: dict[str, Path | None] = {}
    shas: dict[str, str] = {}
    for name, url in ICLR2027_URLS.items():
        supplied = {"submissions": args.iclr2027_submissions, "reviews": args.iclr2027_reviews, "notes": args.iclr2027_notes}[name]
        path, meta = _resolve_source(supplied, url, cache_dir, f"iclr2027_{name}.parquet", args.download)
        meta.update({"url": url, "revision": ICLR2027_REVISION})
        provenance["sources"][f"iclr2027_{name}"] = meta
        paths[name] = path
        if path:
            shas[name] = _sha256(path)
            meta["sha256"] = shas[name]
        else:
            provenance["blockers"].append(f"iclr2027 {name} source unavailable")
    if paths["submissions"] and paths["reviews"] and paths["notes"]:
        submissions = _iter_parquet_rows(paths["submissions"], ["id", "forum_id", "number", "title", "abstract", "keywords", "primary_area", "status"])
        reviews = _iter_parquet_rows(paths["reviews"], ["forum_id", "rating"])
        notes = _iter_parquet_rows(paths["notes"], ["forum_id", "kind", "content"])
        records, audit = _normalize_2027(submissions, reviews, notes, provenance["sources"], shas)
        provenance["editions"]["iclr2027"] = {**audit, "source_paths": {k: str(v) for k, v in paths.items()}, "field_audit": _field_audit(records)}
        all_records.extend(records)
        _write_jsonl(out_dir / "iclr2027_normalized.jsonl", records)
        _write_jsonl(out_dir / "iclr2027_score_inputs.jsonl", (_score_input(r) for r in records))
        _write_jsonl(out_dir / "iclr2027_targets.jsonl", (_target(r) for r in records))
    elif any(paths.values()):
        provenance["blockers"].append("ICLR 2027 normalization requires all three parquet files")
    provenance["combined"] = {"n_records": len(all_records), "by_year": dict(Counter(str(r["year"]) for r in all_records)), "field_audit": _field_audit(all_records)}
    out_path = out_dir / "ICLR_2026_2027_PUBLIC_DATA_PROVENANCE.json"
    out_path.write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# ICLR 2026/2027 public review data audit",
        "",
        f"Generated UTC {generated_at}",
        "",
        "This step only normalizes public records. It does not run P-Idea scoring and does not compute P(Accept).",
        "",
        "## Blind input contract",
        "",
        "The scorer receives title, abstract and keywords. Primary area is retained only for post-score stratification. Reviewer ratings, review text and decisions are written to separate held-out target files.",
        "",
        "## Source and output summary",
        "",
        "| Edition | Records | Primary benchmark eligible | Missing review average | Missing decision |",
        "|---|---:|---:|---:|---:|",
    ]
    for year, audit in provenance["editions"].items():
        n = audit.get("n_rows", 0)
        md.append(f"| {year} | {n} | {audit.get('primary_benchmark_n', 0)} | {audit.get('field_audit', {}).get('review_average', {}).get('missing', 'missing')} | {audit.get('field_audit', {}).get('decision', {}).get('missing', 'missing')} |")
    md.extend(["", "## Provenance", "", "See `ICLR_2026_2027_PUBLIC_DATA_PROVENANCE.json` for source URLs, fixed revisions, SHA-256 hashes, local paths, row counts, field audits and blockers.", "", "## Limitations", "", "- ICLR 2026 Paper Copilot status is used as the available retrospective label, with withdrawals and desk rejects excluded from the primary benchmark.", "- ICLR 2027 final decisions are parsed from notes with kind=decision. Conditional Accept remains separate and is excluded from the primary Accept/Reject benchmark.", "- Missing values remain missing. They are not converted to zero.", "- A normalized abstract-only input is not a full-paper review and cannot establish construct validity by itself.", ""])
    (out_dir / "ICLR_2026_2027_PUBLIC_DATA_AUDIT.md").write_text("\n".join(md), encoding="utf-8")
    return provenance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iclr2026", type=Path)
    parser.add_argument("--iclr2027-submissions", type=Path)
    parser.add_argument("--iclr2027-reviews", type=Path)
    parser.add_argument("--iclr2027-notes", type=Path)
    parser.add_argument("--cache-dir", type=Path, default=Path("data/iclr_public"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/iclr_public"))
    parser.add_argument("--download", action="store_true", help="download missing fixed-revision source files")
    args = parser.parse_args()
    result = run(args)
    print(json.dumps({"combined": result.get("combined"), "blockers": result.get("blockers", []), "output_dir": str(args.output_dir)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
