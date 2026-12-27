import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_consistency_evaluator_joins_held_out_targets(tmp_path):
    scores = tmp_path / "scores.jsonl"; inputs = tmp_path / "inputs.jsonl"; targets = tmp_path / "targets.jsonl"
    scores.write_text(json.dumps({"id": "a", "year": 2026, "n0_innovation": 6, "idea_quality_score": 70, "parser_status": "ok"}) + "\n", encoding="utf-8")
    inputs.write_text(json.dumps({"id": "a", "year": 2026, "title": "x", "abstract": "y", "keywords": []}) + "\n", encoding="utf-8")
    targets.write_text(json.dumps({"id": "a", "year": 2026, "reviewer_average": 6.0, "decision_label": "Accept"}) + "\n", encoding="utf-8")
    out = tmp_path / "out.json"; md = tmp_path / "out.md"
    subprocess.run([sys.executable, str(ROOT / "experiments" / "evaluate_codex_pidea_consistency.py"), "--scores", str(scores), "--inputs", str(inputs), "--targets", str(targets), "--output", str(out), "--markdown", str(md)], check=True)
    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["p_accept_emitted"] is False
    assert result["valid_joined_rows"] == 1
    assert result["by_year"]["2026"]["n_reviewer_average"] == 1
