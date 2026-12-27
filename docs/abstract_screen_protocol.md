# P-Idea abstract-only external validation protocol

## Purpose

The full ICLR 2026/2027 experiment is an external consistency diagnostic. It
is not a replacement for a complete P-Idea card. At idea time the scorer may
see only `title`, `abstract`, and `keywords`. Reviewer text, reviewer ratings,
meta-reviews, and decisions are held out until after scoring.

## Score roles

The abstract-only structural score emits `n0_innovation` on a 0–10 scale and
an `idea_quality_proxy` on a 0–100 descriptive scale. It keeps
`evidence_completion` missing, marks the result `ABSTRACT_ONLY_DIAGNOSTIC`,
and sets `primary_ranking_eligible=false`. This prevents a convenient
abstract signal from being mistaken for a fully evidenced research idea.

## Calibration gate

An abstract-only score remains `uncalibrated_structural_proxy` until a frozen,
stratified sample has been compared with an explicit human originality label
or a clearly named proxy. ICLR reviewer average is an overall rating that mixes
novelty, significance, soundness, and presentation. It is therefore a useful
descriptive target, but it is not a human innovation ground truth. A correlation
with reviewer average cannot by itself establish construct validity.

The current full-corpus structural baseline failed this diagnostic. Spearman
correlation with reviewer average was approximately -0.010 for ICLR 2026 and
-0.020 for ICLR 2027. These results are recorded as a failed baseline rather
than hidden by retuning on the same target.

## Promotion rule

No abstract-only score may enter the primary P-Idea ranking or change a hard
gate until all of the following are recorded.

1. The exact data revision and blind input allow-list are recorded.
2. A held-out human originality/contribution annotation exists, or the target
   is explicitly labelled as an overall-rating proxy.
3. The sample, prompt/model version, parser failures, and bootstrap interval
   are saved.
4. A pre-registered promotion threshold is met on a new holdout.
5. The score remains separate from evidence completion and acceptance
   decisions.

The current structural baseline also uses corpus-wide token frequencies. This
is unsupervised transductive normalization, not a prior-literature novelty map,
and it must be replaced by a frozen prior corpus before any prospective use.

## Current decision

Keep the structural proxy as a reproducible baseline only. Use the existing
20+20 P-Idea abstract-card pilot and future blinded expert annotations to
calibrate a model-based abstract screen. Do not infer P(Accept) from any of
these measurements.

