# 评测Idea independent expert annotation protocol

## Canonical name

The project display name is **评测Idea**. **Idea-Benchmark** remains the technical compatibility name, and `p-idea` remains a legacy command and protocol identifier.

## Optional human annotation

Human experts receive only `title`, `abstract`, and `keywords`. They do not see reviewer ratings, decisions, the existing Codex score, or the other annotators' labels. Each sampled idea receives at least two independent annotations.

Each expert records four fields on 0-5 scales.

- `originality` measures how much the central idea departs from the closest familiar approach described in the abstract.
- `contribution` measures the expected scientific or practical contribution if the claim is correct.
- `mechanism_specificity` measures whether the abstract identifies a concrete explanatory or intervention mechanism.
- `confidence` is a 0-1 self-reported confidence.

Experts must write a short rationale and cite an abstract span or state `evidence_refs=[]`. A missing rationale does not become a zero score. Consensus is the median after an independent disagreement review. The final human label is stored as `human_expert`, never mixed with `codex_expert_proxy`.

## Codex proxy calibration

Until human labels are collected, up to three local Codex models can produce a separate `codex_expert_proxy` sample. The current run completed with two Codex models. A third model was unavailable because the provider returned an insufficient-quota response. This proxy is useful for measuring model disagreement and prompt stability. It is not a human expert annotation and it cannot promote a 评测Idea score into the primary ranking by itself.

## Optional construct-validity layer

The 评测Idea abstract screen can use the public ICLR review-alignment protocol as its primary external calibration. A direct originality claim requires human labels only when that construct is needed. If collected, the annotation manifest must contain two independent human labels per idea, report inter-rater agreement, and use a new holdout split. Reviewer average remains an overall-rating proxy and is reported separately.
