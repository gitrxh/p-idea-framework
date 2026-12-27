# Idea-Benchmark multi-model Codex calibration

This report uses two direct Codex model runs on title, abstract, and keywords only. Public reviewer averages and decisions are merged after scoring. Scores are abstract-only diagnostics and this report never emits P(Accept).

Models: `gpt-6.2-astra, gpt-6.3-astra`.
Candidate IDs after the ICLR 2026 main-track filter and ICLR 2027 public-paper filter: **62,576**. Complete-case ensemble rows: N0 **62,354**, IdeaQuality **62,354**.

## Inter-model agreement

- N0 Spearman **0.907978** (n=62,354).
- IdeaQuality Spearman **0.936805** (n=62,354).

## Ensemble versus reviewer-average proxy

| Year | N0 complete n | N0 Spearman | N0 95% CI | IdeaQuality complete n | IdeaQuality Spearman | IdeaQuality 95% CI |
|---|---:|---:|---|---:|---:|---|
| ICLR 2026 | 19,355 | 0.188052 | [0.175382, 0.226095] | 19,355 | 0.120632 | [0.098738, 0.15137] |
| ICLR 2027 | 40,686 | 0.062553 | [0.036629, 0.088675] | 40,686 | -0.021962 | [-0.061961, -0.00776] |

Pooled complete-case N0 Spearman **-0.069858** (n=60,041), IdeaQuality Spearman **-0.139289** (n=60,041).

### Interpretation

Year-stratified metrics are primary. The pooled statistic is descriptive because the 2026 and 2027 reviewer-score distributions differ, so it can be affected by between-year distribution shift.

The ensemble improves robustness only when both model scores exist. It does not establish human originality validity. The public-review protocol is the primary external calibration layer. Human-expert annotation remains optional for direct originality validity, and missing rows stay missing.

