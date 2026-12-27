# P-Idea v0.3 dual-axis re-evaluation

Snapshot date 2026-12-27. This report re-scores the richest available card representation per ID from the four idea-factory output roots, the batch7 pretrain work envelope, and the current ledger envelope.

## Why the axes changed

The legacy composite mixed idea quality and evidence completion. A promising idea with unfinished experiments could therefore look artificially weak. P-Idea v0.3 reports two primary axes.

- `idea_quality_score` uses the rated raw quality dimensions for novelty, mechanism, falsifiability, theoretical/application value, and feasibility. `idea_quality_coverage` and `idea_quality_conservative_score` expose missing quality fields.
- `evidence_completion_score` measures evidence readiness, breadth, baseline separation, causal intervention, independent holdout, negative control, artifact controls, and reproducibility. Missing evidence lowers this axis.
- `idea_score`, `raw_score`, `conservative_score`, and `coverage` remain under `legacy_composite` for compatibility and are not the sole primary ranking.

## Unified re-evaluation

- Card occurrences: 1,767
- Unique IDs after selection: 1,271
- Selection rule: prefer the representation with the most rated dimensions, then explicit novelty and required provenance fields
- Invalid selected cards: 166
- Application cards included: 150
- Application cards with `execution_mode=code_only`: 150
- Hardware demonstration requirement: not used as an evidence gate
- Batch7 application cards: included through `fast-pretrain-idea-factory/work/batch7_apps.json` after normalization from the legacy application envelope
- VLM application expansion: 48-card manifest is pending input because it has no complete P-Idea cards. No scores were fabricated for it
- VLM manifest status: pending input only, excluded from the 1,271 scored IDs

### Axis distributions

| Axis | Min | Median | Mean | Max |
|---|---:|---:|---:|---:|
| Idea quality | 0 | 43.53 | 32.34 | 90 |
| Evidence completion | 0 | 0 | 3.013 | 17.5 |

### Status distribution

| Status | Count |
|---|---:|
| `IDEA_PROMISING_EVIDENCE_MISSING` | 281 |
| `STOP_OR_MERGE` | 990 |

### Useful strata

- Top quality with evidence missing: 389 cards
- Evidence high with ordinary idea quality: 0 cards
- Both axes high but blocked: 0 cards in the unified collection
- Novelty-only unvalidated: 313 cards

The current 1,271-card source collection contains many generated cards with novelty or partial idea fields but little evidence completion. The zeros therefore describe missing or uncompleted evidence dimensions, not a claim that every idea has zero scientific value.

## Current 14-card queue

| Axis | Min | Median | Mean | Max |
|---|---:|---:|---:|---:|
| Idea quality | 36.47 | 60 | 60.01 | 80 |
| Evidence completion | 2.5 | 15 | 25.964 | 77 |

| Status | Count |
|---|---:|
| `HIGH_SCORE_BLOCKED` | 1 |
| `IDEA_PROMISING_EVIDENCE_MISSING` | 1 |
| `OBSERVE` | 2 |
| `STOP_OR_MERGE` | 10 |

Examples

- `internal_mechanism_identifiability` is top quality with evidence missing.
- `contamination_matched_gain_controls` has idea quality 72.9, evidence completion 77.0, and is `HIGH_SCORE_BLOCKED` because partial hard gates remain.

## Files

- Machine output `outputs/DUAL_AXIS_UNIFIED_REEVALUATION.json`
- Queue output `outputs/DUAL_AXIS_QUEUE_REEVALUATION.json`
- Reusable script `experiments/reevaluate_dual_axis.py`

All scores remain offline diagnostics. No acceptance probability is calculated.

