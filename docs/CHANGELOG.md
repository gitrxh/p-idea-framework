# P-Idea change log

## 2026-12-26 — ICLR 2026/2027 external validation audit

### Evidence reviewed

- ICLR 2026 abstract-only sample, n=20. IdeaScore versus public reviewer average had Spearman rho 0.635 and top-5 overlap 0.80. Innovation Index alone had rho 0.312. Seventeen cards were HIGH_SCORE_BLOCKED.
- ICLR 2027 abstract-only sample, n=20. IdeaScore versus public reviewer average had Spearman rho 0.345 and top-5 overlap 0.20. Innovation Index alone had rho 0.363. Nineteen cards were HIGH_SCORE_BLOCKED.
- Sixteen accepted papers across the two samples remained HIGH_SCORE_BLOCKED. Four accepted papers had IdeaScore below 80. Four ICLR 2027 papers had high IdeaScore and low reviewer average while being rejected.
- Reviewer scales differ across the sources. ICLR 2026 and ICLR 2027 values are interpreted only within year.

### Decision

No P-Idea weight or status threshold was changed. The evidence is sufficient to separate two reporting questions, but insufficient to recalibrate weights.

1. **Reviewer alignment** measures agreement between IdeaScore ranking and a public reviewer-average reference. It is an external diagnostic and is computed after blind scoring.
2. **Resource readiness** is represented by the P-Idea state and hard gates. HIGH_SCORE_BLOCKED remains a valid outcome when an idea looks promising but the abstract does not prove independent holdout, causal intervention, negative controls, strong baselines, external validity, artifact controls or reproducibility.

A final decision label is not treated as a state target. Accepted papers can remain HIGH_SCORE_BLOCKED, and rejected papers can have high IdeaScore.

### Calibration actions

- Add the 40 papers to the counterexample replay set with separate tags for low-score acceptance, high-score rejection and high-score blocked acceptance.
- Run a second-stage blind review on full paper sections. Reveal reviewer text only after P-Idea scoring, then record which missing gates were actually supported.
- Use two independent annotators and report agreement for each dimension and gate. Keep missing distinct from rated zero.
- Pre-register a larger cross-year sample with venue-specific reviewer-scale normalization. Compare within-year rank metrics, not raw reviewer averages across years.
- Do not change weights until the larger sample provides stable direction across reviewer alignment and resource-readiness metrics.

### Reproducibility

The underlying metrics are in `experiments/prism_iclr2026_validation_metrics.json` and `experiments/iclr2027_validation_metrics.json`. The per-paper audit is in `outputs/ICLR_2026_2027_CASE_TABLE.md`.

## 2026-12-26 — Actionable gate audit output

The 40-paper ICLR 2026/2027 replay showed that `HIGH_SCORE_BLOCKED` needs an
auditable reason list. The CLI now emits `failed_gates`, `unknown_gates`,
`partial_gates`, `blocking_gates`, and `blocking_gate_count` in
`status_layers`. Only failed or unknown critical gates enter
`blocking_gates`. `nearest_prior_map` remains visible as an evidence status,
but its unknown value does not independently block a state under the protocol.

This is an additive reporting change. It does not modify weights, score
thresholds, or the meaning of `IdeaScore`. Tests cover the separation of
unknown, partial, failed, and non-blocking gate states.

## 2026-12-26 — Input validation diagnostics

The CLI now emits `input_validation` with required-field, dimension-range, and
gate-enum diagnostics. Invalid input remains visible in the scored output so a
reviewer can repair the card without silently converting missing evidence to a
zero score. The validation layer does not change weights, thresholds, or status
classification.

## 2026-12-26 — Bootstrap uncertainty for external diagnostics

Added `experiments/bootstrap_validation_metrics.py`, a dependency-free,
fixed-seed bootstrap report for the post-score ICLR validation artifacts. It
reports percentile 95% intervals for IdeaScore and InnovationIndex Spearman
correlations and for the descriptive decision AUC when both labels are present.
The intervals quantify uncertainty in the small purposive samples and do not
alter card scores, status thresholds, or the meaning of IdeaScore.

## 2026-12-27 — Overnight ledger compatibility

Added `experiments/ledger_to_cards.py` and `schema/ledger_candidate.schema.json`.
The adapter preserves ledger missingness, coverage, blocking gates, evidence
text, next falsifier and evidence level in `ledger_diagnostics`. It recognizes
`missing`, `mock_only`, `single_model`, `cross_model` and `real_task` without
promoting an unclassified row. Token-overlap duplicate candidates are reported
for alias or merge review, while no candidate is merged automatically. The
batch loader now accepts a JSON envelope containing `cards`.

## 2026-12-27 — Report and card score consistency

Added xperiments/check_report_score_consistency.py. Machine-readable
idea_score is authoritative. Explicit IdeaScore values in tables and card
bodies are compared and mismatches return a blocking result. A legacy
P-Idea score label is kept separate and reported as a warning, because it is
not directly comparable to machine idea_score. The fast-pretrain report
check found no same-field blocking mismatch and 20 legacy-label warnings.

## 2026-12-27 — v0.2 ledger surface audit

The ledger adapter now records how many nearest-prior entries came from the
source and how many are structural placeholders. The card schema minimum of
three closest priors is treated as a shape constraint, not evidence of three
verified priors. The audit recommends an valuation_surface field for model
families, task families and independent dimensions, with missing status until
those surfaces are auditable.
