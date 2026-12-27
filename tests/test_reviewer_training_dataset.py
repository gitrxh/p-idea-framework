import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dataset_builder_keeps_targets_out_of_blind_input(tmp_path):
    inp = tmp_path / "inputs.jsonl"
    tgt = tmp_path / "targets.jsonl"
    scores = tmp_path / "scores.jsonl"
    inp.write_text(json.dumps({"id": "p1", "year": 2026, "title": "A", "abstract": "B", "keywords": ["C"]}) + "\n", encoding="utf-8")
    tgt.write_text(json.dumps({"id": "p1", "year": 2026, "review_average": 5.0, "review_n": 2, "review_sd": 0.5, "decision_label": "Accept", "decision_source": "test", "source_revision": "r", "source_sha256": "s"}) + "\n", encoding="utf-8")
    scores.write_text(json.dumps({"id": "p1", "year": 2026, "model": "gpt-6.3-astra", "score_type": "abstract_only_codex_v1", "n0_innovation": 6, "idea_quality_score": 70, "dimensions": {}, "status": "ABSTRACT_ONLY_DIAGNOSTIC", "calibration_status": "uncalibrated_codex_abstract_screen", "parser_status": "ok"}) + "\n", encoding="utf-8")
    out = tmp_path / "out.jsonl"
    summary = tmp_path / "summary.json"
    subprocess.run([sys.executable, str(ROOT / "experiments" / "build_pidea_reviewer_dataset.py"), "--inputs", str(inp), "--targets", str(tgt), "--scores", str(scores), "--output", str(out), "--summary", str(summary)], check=True)
    row = json.loads(out.read_text(encoding="utf-8"))
    assert set(row["blind_input"]) == {"title", "abstract", "keywords"}
    assert row["p_idea"]["evidence_completion"] is None
    assert row["p_idea"]["primary_ranking_eligible"] is False
    assert row["held_out_target"]["reviewer_average"] == 5.0
    assert row["held_out_target"]["calibration_target"] == "public_iclr_review_alignment"
    assert row["provenance"]["review_text_in_input"] is False
