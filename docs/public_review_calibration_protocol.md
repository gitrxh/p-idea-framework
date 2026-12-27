# Public ICLR review calibration protocol

## Decision

Idea-Benchmark may use public ICLR reviews as its primary external calibration
source. Human expert annotation is optional for a later construct-validity check.
The public-review route is sufficient for measuring **review-alignment**.

## What the public labels mean

The current normalized targets contain the following fields.

- `review_average` is an overall reviewer-rating proxy. It mixes novelty,
  significance, soundness, clarity, confidence, and area-specific standards.
- `review_n` and `review_sd` describe the amount and disagreement of available
  reviewer ratings.
- `decision_label` is a held-out categorical retrospective label. It is used for
  descriptive ranking and error analysis only.
- Review text, when available, is held out from the blind scorer and can be used
  after scoring for error analysis.

The current public snapshots do not provide a complete, directly comparable
human originality or contribution label. Therefore `review_average` must never
be renamed to `originality`, and a decision label must never be converted into
`P(Accept)`.

## Review-alignment mode

1. Freeze the blind input to `title`, `abstract`, and `keywords`.
2. Score every eligible public record without reviewer targets in the prompt.
3. Preserve blocked and missing rows as missing.
4. Join reviewer targets only after scoring.
5. Report per-year and per-area Spearman, Kendall, Pearson, calibration plots,
   reviewer disagreement, and descriptive decision AUC.
6. Keep a new holdout split by paper ID and time snapshot. Never tune weights on
   the final test split.
7. Record source revision, SHA-256, filters, excluded rows, and parser status.

The primary external result is the year-stratified correlation with
`review_average`. Pooled correlations are secondary because score distributions
can shift between ICLR editions. A high model-to-model agreement is model
stability evidence. It is not evidence that the construct is human originality.

## Status interpretation

A model can be marked `review_alignment_calibrated` for a fixed snapshot after
it passes the leakage, missingness, bootstrap, and holdout checks above. This
status does not upgrade abstract-only evidence completion and does not permit
`EVIDENCE_READY`, `ORAL_BP_CANDIDATE`, or an acceptance probability.

## Optional human layer

Human labels are useful when the project needs a direct originality or
contribution construct. They are optional for the review-alignment benchmark.
If collected, experts must be blinded to model scores and reviewer targets, and
the human results must be reported separately as `human_expert`.

## Reproducible evaluator

Run `experiments/evaluate_public_review_alignment.py` with score, blind-input, and target JSONL files. The evaluator assigns each paper ID to `train`, `calibration`, or `test` with a SHA-256 split. It reports score coverage, review-target coverage, reviewer disagreement, per-year and per-area test metrics, and a machine-readable status. A calibrated status is diagnostic for the fixed public snapshot and does not change abstract-only evidence gates.

```powershell
python experiments/evaluate_public_review_alignment.py `
  --scores F:\pidea_iclr_outputs\iclr_full_codex_scores.jsonl `
  --inputs F:\pidea_iclr_outputs\iclr2026_main_score_inputs.jsonl F:\pidea_iclr_outputs\iclr2027_score_inputs.jsonl `
  --targets F:\pidea_iclr_outputs\iclr2026_targets.jsonl F:\pidea_iclr_outputs\iclr2027_targets.jsonl `
  --output outputs\IDEA_BENCHMARK_PUBLIC_REVIEW_ALIGNMENT.json `
  --markdown outputs\IDEA_BENCHMARK_PUBLIC_REVIEW_ALIGNMENT.md
```

