#!/usr/bin/env python3
"""Check that rendered report scores agree with machine-readable card scores.

The machine-readable JSON is authoritative. A mismatch in a Markdown table or
card body is reported as a blocking presentation error. This tool never edits
scores and never infers a replacement value.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


SCORE_CLAIM_RE = re.compile(
    r"(?P<label>(?:本地\s*)?IdeaScore(?:\s+v\d+(?:\.\d+)*)?|P-Idea\s+score)"
    r"\**\s*(?:=|:)?\s*`?\s*(?P<value>[0-9]+(?:\.[0-9]+)?)\s*`?",
    re.IGNORECASE,
)
HEADING_RE = re.compile(r"^##\s+([^\s·|]+)", re.MULTILINE)


def load_machine_scores(path: Path) -> dict[str, float]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(value, dict):
        rows = value.get("cards", value.get("items", value.get("results")))
        if rows is None and "id" in value:
            rows = [value]
    else:
        rows = value
    if not isinstance(rows, list):
        raise ValueError("machine JSON must contain cards/items/results or a card object")
    scores: dict[str, float] = {}
    for row in rows:
        if not isinstance(row, dict) or "id" not in row or "idea_score" not in row:
            raise ValueError("every machine score row must contain id and idea_score")
        identifier = str(row["id"])
        if identifier in scores:
            raise ValueError(f"duplicate machine score id: {identifier}")
        scores[identifier] = float(row["idea_score"])
    return scores


def split_markdown_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip().replace("\\|", "|") for cell in text.split("|")]


def classify_label(label: str) -> str:
    normalized = re.sub(r"\s+", "", label).casefold()
    return "legacy_p_idea_score" if normalized.startswith("p-idea") else "idea_score"


def parse_table_scores(text: str) -> dict[str, dict[str, Any]]:
    lines = [line for line in text.splitlines() if line.lstrip().startswith("|")]
    for index, line in enumerate(lines[:-1]):
        headers = split_markdown_row(line)
        score_index = next((i for i, header in enumerate(headers) if "ideascore" in header.casefold()), None)
        if score_index is None or not any(header.casefold() == "id" for header in headers):
            continue
        id_index = next(i for i, header in enumerate(headers) if header.casefold() == "id")
        result: dict[str, dict[str, Any]] = {}
        label = headers[score_index]
        for row_line in lines[index + 1 :]:
            cells = split_markdown_row(row_line)
            if not cells or all(set(cell) <= {"-", ":", " "} for cell in cells):
                continue
            if max(id_index, score_index) >= len(cells):
                continue
            identifier = cells[id_index]
            value = cells[score_index].replace("`", "").strip()
            if not identifier or not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
                continue
            result[identifier] = {"label": label, "field": classify_label(label), "score": float(value)}
        return result
    return {}


def parse_body_scores(text: str) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {}
    headings = list(HEADING_RE.finditer(text))
    for index, heading in enumerate(headings):
        identifier = heading.group(1).strip()
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        claims = [
            {
                "label": match.group("label"),
                "field": classify_label(match.group("label")),
                "score": float(match.group("value")),
            }
            for match in SCORE_CLAIM_RE.finditer(text, heading.end(), end)
        ]
        if claims:
            result[identifier] = claims
    return result


def compare_table_claims(machine: dict[str, float], rendered: dict[str, dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    comparable = {identifier: claim for identifier, claim in rendered.items() if claim["field"] == "idea_score"}
    for identifier, claim in rendered.items():
        if claim["field"] == "legacy_p_idea_score":
            warnings.append({"source": "markdown_table", "id": identifier, "type": "legacy_score_not_comparable", "label": claim["label"], "rendered_score": claim["score"]})
    for identifier in sorted(set(machine) | set(comparable)):
        if identifier not in machine:
            issues.append({"source": "markdown_table", "id": identifier, "type": "rendered_id_missing_from_machine_json", "rendered_score": comparable[identifier]["score"]})
        elif identifier not in comparable:
            issues.append({"source": "markdown_table", "id": identifier, "type": "machine_id_missing_from_rendered_report", "machine_score": machine[identifier]})
        elif abs(machine[identifier] - comparable[identifier]["score"]) > 1e-9:
            issues.append({"source": "markdown_table", "id": identifier, "type": "score_mismatch", "label": comparable[identifier]["label"], "machine_score": machine[identifier], "rendered_score": comparable[identifier]["score"]})
    return issues, warnings


def compare_body_claims(machine: dict[str, float], rendered: dict[str, list[dict[str, Any]]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    issues: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    for identifier, claims in rendered.items():
        if identifier not in machine:
            issues.append({"source": "card_body", "id": identifier, "type": "rendered_id_missing_from_machine_json", "claims": claims})
            continue
        for claim in claims:
            if claim["field"] == "legacy_p_idea_score":
                warnings.append({"source": "card_body", "id": identifier, "type": "legacy_score_not_comparable", "label": claim["label"], "rendered_score": claim["score"], "message": "Legacy P-Idea score is a separate field and must not be compared with machine idea_score."})
            elif abs(machine[identifier] - float(claim["score"])) > 1e-9:
                issues.append({
                    "source": "card_body", "id": identifier, "type": "score_mismatch",
                    "label": claim["label"], "machine_score": machine[identifier],
                    "rendered_score": claim["score"],
                })
    for identifier in sorted(set(machine) - set(rendered)):
        issues.append({"source": "card_body", "id": identifier, "type": "machine_id_missing_from_rendered_report", "machine_score": machine[identifier]})
    return issues, warnings


def check(report_path: Path, machine_path: Path) -> dict[str, Any]:
    text = report_path.read_text(encoding="utf-8")
    machine = load_machine_scores(machine_path)
    table = parse_table_scores(text)
    body = parse_body_scores(text)
    table_issues, table_warnings = compare_table_claims(machine, table)
    body_issues, body_warnings = compare_body_claims(machine, body)
    issues = table_issues + body_issues
    warnings = table_warnings + body_warnings
    return {
        "protocol": "P-Idea report/card score consistency v0.1",
        "authoritative_source": "machine_json",
        "report": str(report_path),
        "machine_json": str(machine_path),
        "machine_count": len(machine),
        "table_count": len(table),
        "body_count": len(body),
        "body_claim_count": sum(len(claims) for claims in body.values()),
        "blocking": bool(issues),
        "issues": issues,
        "warnings": warnings,
        "warning_count": len(warnings),
        "field_policy": "machine idea_score is comparable only with explicit IdeaScore labels. Legacy P-Idea score is a separate field.",
        "policy": "Never silently replace machine scores. Resolve rendering or card provenance before publication.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check report and machine score consistency")
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--machine-json", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args.report, args.machine_json)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["blocking"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
