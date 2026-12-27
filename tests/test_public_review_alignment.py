import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


def test_public_review_alignment_preserves_missing_and_sets_split(tmp_path):
    scores = tmp_path / "scores.jsonl"
    inputs = tmp_path / "inputs.jsonl"
    targets = tmp_path / "targets.jsonl"
    rows = [{"id": f"id-{i}", "year": 2026, "title": "t", "abstract": "a", "keywords": []} for i in range(120)]
    write_jsonl(inputs, rows)
    write_jsonl(scores, [{"id": f"id-{i}", "n0_innovation": i % 10, "idea_quality_score": 50 + i % 20, "parser_status": "ok"} for i in range(119)] + [{"id": "id-119", "parser_status": "blocked_or_error"}])
    write_jsonl(targets, [{"id": f"id-{i}", "review_average": 3.0 + (i % 3) / 2, "review_n": 4, "review_sd": 0.5, "decision_label": "Accept" if i % 2 else "Reject"} for i in range(120)])
    out = tmp_path / "out.json"
    md = tmp_path / "out.md"
    subprocess.run([sys.executable, str(ROOT / "experiments" / "evaluate_public_review_alignment.py"), "--scores", str(scores), "--inputs", str(inputs), "--targets", str(targets), "--output", str(out), "--markdown", str(md), "--n-boot", "5"], check=True)
    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["p_accept_emitted"] is False
    assert result["candidate_rows"] == 120
    assert result["score_coverage"] < 1
    assert sum(result["split_counts"].values()) == 120
    assert result["review_alignment_status"] == "review_alignment_incomplete"
    assert result["gate_checks"]["missing_preserved"] is True


def test_public_review_alignment_split_is_stable(tmp_path):
    scores = tmp_path / "scores.jsonl"
    inputs = tmp_path / "inputs.jsonl"
    targets = tmp_path / "targets.jsonl"
    write_jsonl(inputs, [{"id": "stable", "year": 2027, "title": "t", "abstract": "a", "keywords": []}])
    write_jsonl(scores, [{"id": "stable", "n0_innovation": 5, "idea_quality_score": 50, "parser_status": "ok"}])
    write_jsonl(targets, [{"id": "stable", "review_average": 5, "review_n": 3, "review_sd": 0.0, "decision_label": "Accept"}])
    results = []
    for suffix in ("a", "b"):
        out = tmp_path / f"{suffix}.json"
        md = tmp_path / f"{suffix}.md"
        subprocess.run([sys.executable, str(ROOT / "experiments" / "evaluate_public_review_alignment.py"), "--scores", str(scores), "--inputs", str(inputs), "--targets", str(targets), "--output", str(out), "--markdown", str(md), "--n-boot", "0"], check=True)
        results.append(json.loads(out.read_text(encoding="utf-8"))["split_counts"])
    assert results[0] == results[1]

