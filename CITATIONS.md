# Citations and reuse boundaries

P-Idea is an independent implementation. It does not copy source code from the projects below. The links document the ideas that informed the protocol.

## Core inspiration

1. **P-Accept 4.2**. Internal protocol used by our research workflow. P-Idea extracts the innovation ruler and routing logic from the local P-Accept 4.2 materials, while keeping paper acceptance probability out of the idea-stage score. The local source is not redistributed here.
2. **ScholarEval**. Moussa et al., *ScholarEval: Research Idea Evaluation Grounded in Literature*, [arXiv:2510.16234](https://arxiv.org/abs/2510.16234), with public project materials at [skai-research/ScholarEval](https://github.com/skai-research/ScholarEval). P-Idea adopts literature grounding, soundness/contribution separation, evidence coverage, and actionability checks.
3. **InnoEval**. Qiao et al., *InnoEval: On Research Idea Evaluation as a Knowledge-Grounded, Multi-Perspective Reasoning Problem*, [ICML 2026 PMLR page](https://proceedings.mlr.press/v306/qiao26h.html), [public code](https://github.com/zjunlp/InnoEval). P-Idea adopts structured idea extraction, evidence grounding, decoupled dimensions, multi-perspective review, and point/pair/group comparison as design patterns.

## Process and review references

4. [research-hound evaluation guide](https://github.com/AlveeeRahman/research-hound/blob/main/guides/evaluation.md). Used for construct-first design, traceability, missingness, uncertainty, agreement, and weight sensitivity.
5. [RISE project evaluation rubric](https://github.com/bhanneke/RISE/blob/main/projects/EVALUATION.md). Used for bounded integer ratings, one-line justifications, positioning, distinctive contribution, and limitations fields.
6. [Meet-Reviewer-2 reviewing rubric](https://github.com/xf686/Meet-Reviewer-2/blob/main/skills/paper-redteam/references/reviewing-rubric.md). Used for novelty delta, claim–evidence alignment, confound controls, strong baselines, reproducibility checks, and a fairness firewall against invalid criticisms.

## Public external validation sources

7. [ICLR 2024 OpenReview parsed snapshot](https://github.com/astenuz/iclr2024-openreview). The validation experiment uses its public reviewer-score snapshot for a small abstract-only diagnostic sample.
8. [ICLR 2025 reviewer dataset mirror](https://huggingface.co/datasets/demfier/reviewertoo-iclr2025). The validation experiment uses its public paper metadata and reviewer-score fields, with the original OpenReview forum URLs retained per paper.

## What P-Idea does not claim

- The external projects do not validate P-Idea's weights.
- A score is not a publication decision, a funding recommendation, or a person assessment.
- Agreement between model reviewers is not ground truth.
- `P(Accept)` must come from a separate P-Accept run on a complete paper and a compliant peer pool.

## ICLR 2026/2027 public-review validation

- [PRISM paper data, ICLR 2026 subset](https://huggingface.co/datasets/anoyresearcher/prism_paper_data) — public paper metadata, reviewer aggregates and decisions used as held-out references. The P-Idea scorer used only abstract-side fields.
- [ICLR 2026 review-process retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/) — official confirmation that the ICLR 2026 selection process concluded.
- [ICLR OpenReview reviews 2020–2026](https://github.com/qhjqhj00/iclr-openreview-reviews) — public OpenReview mirror. Its ICLR 2026 data was fetched during the decision phase, so it is not used as the final-label source in this validation.
- [nielsr/iclr-2027-reviews](https://huggingface.co/datasets/nielsr/iclr-2027-reviews) — public ICLR 2027 submission, review and note snapshot. Final decision labels were parsed from public `decision` notes, not from the stale `submissions.status` field.
- [ICLR 2027 Call for Papers and dates](https://iclr.cc/Conferences/2027/CallForPapers) — official review-release and final-decision dates.
- [Paper Copilot OpenReview archive](https://github.com/papercopilot/openreview) — public annual and daily OpenReview snapshots used in the source audit for ICLR 2026/2027.
