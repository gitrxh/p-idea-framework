# P-Idea v0.2 unified batch audit

Snapshot date 2026-12-27. This is a point-in-time freeze of the four idea-factory output roots and the current central ledger card snapshot.

## Scope and policy

- This report audits P-Idea `IdeaScore`, coverage, evidence labels, statuses, exact ID duplication, mechanism near-duplicate candidates, and card field consistency.
- `IdeaScore` is an idea-stage diagnostic and is not P(Accept). No acceptance probability is emitted.
- `missing` remains `missing`. A score file or a mock pilot does not promote missing evidence to model or real-task evidence.
- Near-duplicate pairs are review candidates. The audit does not auto-merge cards.

## Counts

- Card files 33, score files 33
- Card occurrences 1196, unique IDs 951
- Exact duplicate IDs 242, extra duplicate occurrences 245
- Mechanism near-duplicate review candidates 682, automatic merges 0
- Score records available 515, invalid card records 27

## Overall distributions

- IdeaScore distribution {'n': 951, 'min': 0.0, 'median': 17.5, 'max': 51.0, 'mean': 13.4038}
- Coverage distribution {'n': 951, 'min': 0.0, 'median': 0.25, 'max': 0.65, 'mean': 0.1891}
- Evidence levels {'missing': 697, 'mock_only': 15, 'single_model': 0, 'cross_model': 0, 'real_task': 0, 'unclassified': 239}
- Score quality labels {'novelty_only_unvalidated': 263, 'mixed_or_evidence_rated': 688}
- Statuses {'STOP_OR_MERGE': 951}

## Per-batch distributions

| Batch file | Rows | Unique IDs | Score min/median/max/mean | Evidence levels | Score quality | Statuses |
|---|---:|---:|---|---|---|---|
| `outputs/ag3_batch_pidea_cards.json` | 10 | 10 | 17.5/17.5/20.0/18.25 | {'missing': 10} | {'novelty_only_unvalidated': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/ag3x_batch_pidea_cards.json` | 10 | 10 | 17.5/17.5/20.0/18.25 | {'missing': 10} | {'novelty_only_unvalidated': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/agent_longhorizon_pidea_cards_batch3.json` | 12 | 12 | 47.0/47.0/47.0/47.0 | {'missing': 12} | {'mixed_or_evidence_rated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/ap6_pidea_cards.json` | 9 | 9 | 17.5/17.5/20.0/18.3333 | {'missing': 9} | {'novelty_only_unvalidated': 9} | {'STOP_OR_MERGE': 9} |
| `outputs/ap7_pidea_cards.json` | 9 | 9 | 17.5/17.5/20.0/18.3333 | {'missing': 9} | {'novelty_only_unvalidated': 9} | {'STOP_OR_MERGE': 9} |
| `outputs/ap8_batch_pidea_cards.json` | 9 | 9 | 17.5/17.5/20.0/18.0556 | {'missing': 9} | {'novelty_only_unvalidated': 9} | {'STOP_OR_MERGE': 9} |
| `outputs/b9_ag_pidea_cards.json` | 30 | 30 | 12.5/12.5/12.5/12.5 | {'missing': 30} | {'novelty_only_unvalidated': 30} | {'STOP_OR_MERGE': 30} |
| `outputs/b9_mt_pidea_cards.json` | 30 | 30 | 17.5/17.5/20.0/18.0 | {'missing': 30} | {'novelty_only_unvalidated': 30} | {'STOP_OR_MERGE': 30} |
| `outputs/b9_rs_batch_pidea_cards.json` | 30 | 30 | 17.5/17.5/17.5/17.5 | {'missing': 30} | {'novelty_only_unvalidated': 30} | {'STOP_OR_MERGE': 30} |
| `outputs/mem3_batch_pidea_cards.json` | 12 | 12 | 20.0/20.0/20.0/20.0 | {'missing': 12} | {'novelty_only_unvalidated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/mem4_batch_pidea_cards.json` | 12 | 12 | 20.0/20.0/20.0/20.0 | {'missing': 12} | {'novelty_only_unvalidated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/mem5_batch_pidea_cards.json` | 12 | 12 | 17.5/17.5/20.0/18.3333 | {'missing': 12} | {'novelty_only_unvalidated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/memory_tool_pidea_cards.json` | 14 | 14 | 47.0/47.0/47.0/47.0 | {'missing': 14} | {'mixed_or_evidence_rated': 14} | {'STOP_OR_MERGE': 14} |
| `outputs/memory_tool_pidea_cards_batch2.json` | 13 | 13 | 47.0/47.0/47.0/47.0 | {'unclassified': 13} | {'mixed_or_evidence_rated': 13} | {'STOP_OR_MERGE': 13} |
| `outputs/memory_tool_pidea_cards_batch2_v2.json` | 13 | 13 | 47.0/47.0/47.0/47.0 | {'missing': 13} | {'mixed_or_evidence_rated': 13} | {'STOP_OR_MERGE': 13} |
| `outputs/next6_batch_pidea_cards.json` | 10 | 10 | 17.5/17.5/20.0/18.25 | {'missing': 10} | {'novelty_only_unvalidated': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/r7_batch_pidea_cards.json` | 10 | 10 | 17.5/17.5/20.0/18.0 | {'missing': 10} | {'novelty_only_unvalidated': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/r8_batch_pidea_cards.json` | 8 | 8 | 17.5/17.5/20.0/18.125 | {'missing': 8} | {'novelty_only_unvalidated': 8} | {'STOP_OR_MERGE': 8} |
| `outputs/tcc_batch_01_pidea_cards.json` | 14 | 14 | 20.0/20.0/22.5/20.8929 | {'missing': 14} | {'novelty_only_unvalidated': 14} | {'STOP_OR_MERGE': 14} |
| `outputs/verifier_search_batch_02.cards.json` | 12 | 12 | 17.5/20.0/22.5/20.0 | {'missing': 12} | {'novelty_only_unvalidated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/verifier_search_batch_20261226.cards.json` | 12 | 12 | 21.5/21.5/21.5/21.5 | {'missing': 12} | {'mixed_or_evidence_rated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/vs3_batch_pidea_cards.json` | 12 | 12 | 17.5/17.5/20.0/18.3333 | {'missing': 12} | {'novelty_only_unvalidated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/vs4_batch_pidea_cards.json` | 12 | 12 | 17.5/17.5/20.0/18.5417 | {'missing': 12} | {'novelty_only_unvalidated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/vs5_batch_pidea_cards.json` | 12 | 12 | 17.5/17.5/20.0/17.7083 | {'missing': 12} | {'novelty_only_unvalidated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/iteration_r6_selected_cards.json` | 3 | 3 | 28.0/28.0/28.0/28.0 | {'missing': 3} | {'mixed_or_evidence_rated': 3} | {'STOP_OR_MERGE': 3} |
| `outputs/overnight_batch_2026-12-27_01_cards.json` | 19 | 19 | 27.0/27.0/27.0/27.0 | {'missing': 19} | {'mixed_or_evidence_rated': 19} | {'STOP_OR_MERGE': 19} |
| `outputs/overnight_batch_2026-12-27_02_cards.json` | 18 | 18 | 27.0/28.0/28.0/27.8333 | {'missing': 18} | {'mixed_or_evidence_rated': 18} | {'STOP_OR_MERGE': 18} |
| `outputs/overnight_batch_2026-12-27_03_cards.json` | 20 | 20 | 27.0/28.0/28.0/27.85 | {'missing': 20} | {'mixed_or_evidence_rated': 20} | {'STOP_OR_MERGE': 20} |
| `outputs/overnight_batch_2026-12-27_04_cards.json` | 14 | 14 | 27.0/28.0/28.0/27.9286 | {'missing': 14} | {'mixed_or_evidence_rated': 14} | {'STOP_OR_MERGE': 14} |
| `outputs/overnight_batch_2026-12-27_05_cards.json` | 12 | 12 | 27.0/28.0/28.0/27.8333 | {'missing': 12} | {'mixed_or_evidence_rated': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/overnight_batch_2026-12-27_06_cards.json` | 13 | 13 | 27.0/28.0/28.0/27.8462 | {'missing': 13} | {'mixed_or_evidence_rated': 13} | {'STOP_OR_MERGE': 13} |
| `outputs/overnight_batch_2026-12-27_B8_cards.json` | 86 | 86 | 27.0/28.0/28.0/27.8605 | {'unclassified': 86} | {'mixed_or_evidence_rated': 86} | {'STOP_OR_MERGE': 86} |
| `outputs/current_ledger.cards.json` | 684 | 684 | 0.0/0.0/51.0/9.9525 | {'missing': 529, 'unclassified': 140, 'mock_only': 15} | {'mixed_or_evidence_rated': 589, 'novelty_only_unvalidated': 95} | {'STOP_OR_MERGE': 684} |

## Field consistency

The consistency pass found 27 invalid card records. These are retained for audit and are not silently repaired.

Machine score field is `idea_score`. Legacy prose labels such as `P-Idea score` are not compared to that field without an explicit mapping.

Examples of invalid records
- `MEM-15` missing required field: claim, missing required field: closest_prior
- `MEM-16` missing required field: claim, missing required field: closest_prior
- `MEM-17` missing required field: claim, missing required field: closest_prior
- `MEM-18` missing required field: claim, missing required field: closest_prior
- `MEM-19` missing required field: claim, missing required field: closest_prior
- `MEM-20` missing required field: claim, missing required field: closest_prior
- `MEM-21` missing required field: claim, missing required field: closest_prior
- `MEM-22` missing required field: claim, missing required field: closest_prior
- `MEM-23` missing required field: claim, missing required field: closest_prior
- `MEM-24` missing required field: claim, missing required field: closest_prior
- `MEM-25` missing required field: claim, missing required field: closest_prior
- `MEM-26` missing required field: claim, missing required field: closest_prior
- `MEM-27` missing required field: claim, missing required field: closest_prior
- `TCC-01-falsifier-portfolio` missing required field: closest_prior
- `TCC-02-branch-resurrection` missing required field: closest_prior
- `TCC-03-depth-aliasing` missing required field: closest_prior
- `TCC-04-plan-entropy-deceptive-stop` missing required field: closest_prior
- `TCC-05-self-test-overfit` missing required field: closest_prior
- `TCC-06-retry-hazard-reserve` missing required field: closest_prior
- `TCC-07-idempotence-probe` missing required field: closest_prior

## Self-audit findings and changes

This batch exposed real protocol weaknesses. P-Idea now labels novelty-only scores as `novelty_only_unvalidated`, forces malformed cards into `STOP_OR_MERGE` even when their novelty component is high, and preserves the input-validation errors. These changes affect interpretation and triage, not the underlying claims.

The 682 near-duplicate candidates are token-overlap diagnostics and include false positives from shared protocol vocabulary. They remain review candidates and are not counted as merges.

Most newly generated cards have high novelty-only components but no independent mechanism, causal, holdout, cross-task, strong-baseline, artifact-control, or reproducibility evidence. The resulting conservative status is `STOP_OR_MERGE` across this freeze. A nonzero IdeaScore in a batch therefore reflects rated idea dimensions, not empirical validation.

## Reproducibility

Run `python experiments/audit_unified_batches.py` from the repository root with the same four source roots and current ledger card snapshot. Tests cover duplicate counting, missing preservation, machine-score provenance, malformed-card blocking, and novelty-only labeling.
