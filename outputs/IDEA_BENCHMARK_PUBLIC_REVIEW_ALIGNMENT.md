# Idea-Benchmark public review alignment / 公开评审对齐

The scorer sees title, abstract, and keywords only. Public review targets are joined after scoring. Missing and blocked rows remain missing.

Status: **review_alignment_calibrated**
Candidates: **62,576**; score coverage: **99.99%**; review-target coverage: **96.28%**.

| Year | Test n | N0 Spearman | IdeaQuality Spearman | N0 decision AUC | Quality decision AUC |
|---|---:|---:|---:|---:|---:|
| ICLR 2026 | 3,014 | 0.204081 | 0.131041 | 0.579138 | 0.550703 |
| ICLR 2027 | 6,403 | 0.061571 | -0.00918 | 0.522604 | 0.487429 |

Reviewer average is an overall-rating proxy. It is not a direct originality/contribution label. This report does not emit P(Accept).

Gate checks: `{"blind_input_fields_fixed": true, "missing_preserved": true, "deterministic_test_split": true, "test_rows_minimum": true, "score_coverage_minimum": true, "target_coverage_minimum": true}`
