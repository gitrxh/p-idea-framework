# ICLR public-review consistency diagnostics

This report joins P-Idea machine scores to held-out public reviewer aggregates after blind scoring. It reports descriptive consistency only and never computes P(Accept).

| Year | Axis | n usable | coverage | Spearman | Kendall | Pearson | top-5 | top-10 | decision AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ICLR2026 | IdeaScore | 20 | 1.000 | 0.6349 | 0.4532 | 0.6849 | 0.8000 | 0.6000 | 0.7273 |
| ICLR2026 | InnovationIndex | 20 | 1.000 | 0.3119 | 0.2696 | 0.4935 | 0.0000 | 0.5000 | 0.5253 |
| ICLR2026 | IdeaQuality | 0 | 0.000 | missing | missing | missing | missing | missing | missing |
| ICLR2026 | EvidenceCompletion | 0 | 0.000 | missing | missing | missing | missing | missing | missing |
| ICLR2027 | IdeaScore | 20 | 1.000 | 0.3451 | 0.2494 | 0.5141 | 0.2000 | 0.6000 | 0.7363 |
| ICLR2027 | InnovationIndex | 20 | 1.000 | 0.3629 | 0.3018 | 0.6325 | 0.2000 | 0.6000 | 0.7582 |
| ICLR2027 | IdeaQuality | 0 | 0.000 | missing | missing | missing | missing | missing | missing |
| ICLR2027 | EvidenceCompletion | 0 | 0.000 | missing | missing | missing | missing | missing | missing |

## Interpretation boundaries

- Reviewer averages are retrospective public targets, not ground-truth quality labels.
- Different ICLR years can use different rating scales and release snapshots. Metrics are interpreted within year.
- Abstract-only scoring can omit methods, experiments, rebuttals and review discussion.
- Bootstrap intervals are diagnostic and do not establish construct validity.
