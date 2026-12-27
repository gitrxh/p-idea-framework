# 评测Idea reviewer training dataset

The Codex-scored ICLR records are exported as JSONL for calibration and later
reviewer-model training. Each record has three independent sections.

- `blind_input` contains only title, abstract, and keywords.
- `p_idea` contains the Codex 评测Idea abstract-only score. Evidence completion
  remains `null` and primary ranking eligibility is `false`.
- `held_out_target` contains reviewer average, reviewer disagreement metadata,
  and a categorical decision label after scoring.

`reviewer_average` is labelled `reviewer_overall_rating_proxy` and `calibration_target` is `public_iclr_review_alignment`. ICLR does not
publish a direct human originality ground truth for every paper. A model trained
on this target learns agreement with overall review rating, not a validated
innovation construct. Decision labels remain metadata for error analysis and
must never be transformed into `P(Accept)`.

The deterministic split is 80% train, 10% validation, and 10% test by a
year-and-paper-ID hash. The exact source revisions and SHA-256 values are
preserved in each record.

Build command

```powershell
& 'C:\Users\zrx\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' experiments\build_pidea_reviewer_dataset.py `
  --inputs F:\pidea_iclr_outputs\iclr2026_score_inputs.jsonl F:\pidea_iclr_outputs\iclr2027_score_inputs.jsonl `
  --targets F:\pidea_iclr_outputs\iclr2026_targets.jsonl F:\pidea_iclr_outputs\iclr2027_targets.jsonl `
  --scores F:\pidea_iclr_outputs\iclr_full_codex_scores.jsonl `
  --output F:\pidea_iclr_outputs\pidea_iclr_reviewer_dataset.jsonl `
  --summary outputs\PIDEA_ICLR_REVIEWER_DATASET_SUMMARY.json
```


Public-review alignment is the primary external calibration route. Human double annotation is optional and is reserved for direct originality/contribution construct validity.

