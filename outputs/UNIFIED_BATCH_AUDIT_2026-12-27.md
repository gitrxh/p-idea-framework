# P-Idea v0.2 unified batch audit

Snapshot date 2026-12-27. This is a point-in-time freeze of the four idea-factory output roots and the refreshed central ledger card snapshot.

## Scope and policy

- This report audits P-Idea `IdeaScore`, coverage, evidence labels, statuses, exact ID duplication, mechanism near-duplicate candidates, and card field consistency.
- `IdeaScore` is an idea-stage diagnostic and is not P(Accept). No acceptance probability is emitted.
- `missing` remains `missing`. A score file or a mock pilot does not promote missing evidence to model or real-task evidence.
- Near-duplicate pairs are review candidates. The audit does not auto-merge cards.

## Counts

- Central ledger rows 1,000, central ledger unique IDs 1,000, central ledger exact ID duplicate groups 0
- Card files 33, score files 33
- Unified card occurrences 1512, unified unique IDs 1121
- Unified exact duplicate IDs 388, extra duplicate occurrences 391
- Unified mechanism near-duplicate candidates 682 with 680 high-confidence merge suggestions and 2 observe suggestions
- Central ledger adapter near-duplicate candidates 1018
- Automatic merges performed 0
- Score records available 515, invalid unique cards 27, invalid card occurrences 66
- Full test suite 35 passed
- Conflicting score-file IDs 0
- Conflicting card title/claim IDs 233

## 1000-unique-ID check

The refreshed central ledger adapter contains exactly 1,000 rows and 1,000 unique IDs with zero exact ID duplicates. The larger unified view contains additional source-file occurrences and therefore has 1,121 unique IDs with 391 duplicate extra occurrences. The 1,000-unique claim is valid for the central ledger snapshot, while the unified source collection is larger and contains duplicate representations.

## Overall distributions

- IdeaScore distribution {'n': 1121, 'min': 0.0, 'median': 0.0, 'max': 51.0, 'mean': 11.3711}
- Coverage distribution {'n': 1121, 'min': 0.0, 'median': 0.0, 'max': 0.65, 'mean': 0.1604}
- Evidence levels on authoritative unique cards {'missing': 863, 'mock_only': 42, 'single_model': 0, 'cross_model': 0, 'real_task': 0, 'unclassified': 216}
- Evidence levels across all occurrences {'missing': 1018, 'mock_only': 42, 'single_model': 0, 'cross_model': 0, 'real_task': 0, 'unclassified': 452}
- Score quality labels {'novelty_only_unvalidated': 263, 'mixed_or_evidence_rated': 858}
- Statuses {'STOP_OR_MERGE': 1121}


## Per-batch machine-score distributions

| Batch | Rows | Unique IDs | Score min / median / max / mean | Evidence levels | Statuses |
|---|---:|---:|---|---|---|
| `outputs/ag3_batch_pidea_cards.json` | 10 | 10 | 17.5 / 17.5 / 20.0 / 18.25 | {'missing': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/ag3x_batch_pidea_cards.json` | 10 | 10 | 17.5 / 17.5 / 20.0 / 18.25 | {'missing': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/agent_longhorizon_pidea_cards_batch3.json` | 12 | 12 | 47.0 / 47.0 / 47.0 / 47.0 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/ap6_pidea_cards.json` | 9 | 9 | 17.5 / 17.5 / 20.0 / 18.3333 | {'missing': 9} | {'STOP_OR_MERGE': 9} |
| `outputs/ap7_pidea_cards.json` | 9 | 9 | 17.5 / 17.5 / 20.0 / 18.3333 | {'missing': 9} | {'STOP_OR_MERGE': 9} |
| `outputs/ap8_batch_pidea_cards.json` | 9 | 9 | 17.5 / 17.5 / 20.0 / 18.0556 | {'missing': 9} | {'STOP_OR_MERGE': 9} |
| `outputs/b9_ag_pidea_cards.json` | 30 | 30 | 12.5 / 12.5 / 12.5 / 12.5 | {'missing': 30} | {'STOP_OR_MERGE': 30} |
| `outputs/b9_mt_pidea_cards.json` | 30 | 30 | 17.5 / 17.5 / 20.0 / 18.0 | {'missing': 30} | {'STOP_OR_MERGE': 30} |
| `outputs/b9_rs_batch_pidea_cards.json` | 30 | 30 | 17.5 / 17.5 / 17.5 / 17.5 | {'missing': 30} | {'STOP_OR_MERGE': 30} |
| `outputs/mem3_batch_pidea_cards.json` | 12 | 12 | 20.0 / 20.0 / 20.0 / 20.0 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/mem4_batch_pidea_cards.json` | 12 | 12 | 20.0 / 20.0 / 20.0 / 20.0 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/mem5_batch_pidea_cards.json` | 12 | 12 | 17.5 / 17.5 / 20.0 / 18.3333 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/memory_tool_pidea_cards.json` | 14 | 14 | 47.0 / 47.0 / 47.0 / 47.0 | {'missing': 14} | {'STOP_OR_MERGE': 14} |
| `outputs/memory_tool_pidea_cards_batch2.json` | 13 | 13 | 47.0 / 47.0 / 47.0 / 47.0 | {'unclassified': 13} | {'STOP_OR_MERGE': 13} |
| `outputs/memory_tool_pidea_cards_batch2_v2.json` | 13 | 13 | 47.0 / 47.0 / 47.0 / 47.0 | {'missing': 13} | {'STOP_OR_MERGE': 13} |
| `outputs/next6_batch_pidea_cards.json` | 10 | 10 | 17.5 / 17.5 / 20.0 / 18.25 | {'missing': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/r7_batch_pidea_cards.json` | 10 | 10 | 17.5 / 17.5 / 20.0 / 18.0 | {'missing': 10} | {'STOP_OR_MERGE': 10} |
| `outputs/r8_batch_pidea_cards.json` | 8 | 8 | 17.5 / 17.5 / 20.0 / 18.125 | {'missing': 8} | {'STOP_OR_MERGE': 8} |
| `outputs/tcc_batch_01_pidea_cards.json` | 14 | 14 | 20.0 / 20.0 / 22.5 / 20.8929 | {'missing': 14} | {'STOP_OR_MERGE': 14} |
| `outputs/verifier_search_batch_02.cards.json` | 12 | 12 | 17.5 / 20.0 / 22.5 / 20.0 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/verifier_search_batch_20261226.cards.json` | 12 | 12 | 21.5 / 21.5 / 21.5 / 21.5 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/vs3_batch_pidea_cards.json` | 12 | 12 | 17.5 / 17.5 / 20.0 / 18.3333 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/vs4_batch_pidea_cards.json` | 12 | 12 | 17.5 / 17.5 / 20.0 / 18.5417 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/vs5_batch_pidea_cards.json` | 12 | 12 | 17.5 / 17.5 / 20.0 / 17.7083 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/iteration_r6_selected_cards.json` | 3 | 3 | 28.0 / 28.0 / 28.0 / 28.0 | {'missing': 3} | {'STOP_OR_MERGE': 3} |
| `outputs/overnight_batch_2026-12-27_01_cards.json` | 19 | 19 | 27.0 / 27.0 / 27.0 / 27.0 | {'missing': 19} | {'STOP_OR_MERGE': 19} |
| `outputs/overnight_batch_2026-12-27_02_cards.json` | 18 | 18 | 27.0 / 28.0 / 28.0 / 27.8333 | {'missing': 18} | {'STOP_OR_MERGE': 18} |
| `outputs/overnight_batch_2026-12-27_03_cards.json` | 20 | 20 | 27.0 / 28.0 / 28.0 / 27.85 | {'missing': 20} | {'STOP_OR_MERGE': 20} |
| `outputs/overnight_batch_2026-12-27_04_cards.json` | 14 | 14 | 27.0 / 28.0 / 28.0 / 27.9286 | {'missing': 14} | {'STOP_OR_MERGE': 14} |
| `outputs/overnight_batch_2026-12-27_05_cards.json` | 12 | 12 | 27.0 / 28.0 / 28.0 / 27.8333 | {'missing': 12} | {'STOP_OR_MERGE': 12} |
| `outputs/overnight_batch_2026-12-27_06_cards.json` | 13 | 13 | 27.0 / 28.0 / 28.0 / 27.8462 | {'missing': 13} | {'STOP_OR_MERGE': 13} |
| `outputs/overnight_batch_2026-12-27_B8_cards.json` | 86 | 86 | 27.0 / 28.0 / 28.0 / 27.8605 | {'missing': 86} | {'STOP_OR_MERGE': 86} |
| `outputs/current_ledger.cards.json` | 1000 | 1000 | 0.0 / 0.0 / 51.0 / 10.1035 | {'unclassified': 203, 'missing': 755, 'mock_only': 42} | {'STOP_OR_MERGE': 1000} |
## Field consistency

The consistency pass found 27 invalid authoritative unique cards and 66 invalid card occurrences. It also found 233 IDs whose duplicate card representations disagree in title or claim. These records are retained for audit and are not silently repaired.

Machine score field is `idea_score`. Legacy prose labels such as `P-Idea score` are not compared to that field without an explicit mapping.

## Self-audit findings and changes

P-Idea now labels novelty-only scores as `novelty_only_unvalidated`, forces malformed cards into `STOP_OR_MERGE` even when their novelty component is high, preserves input-validation errors, and reports conflicting duplicate card content. The near-duplicate audit now separates high-confidence merge suggestions from medium-confidence observe suggestions. No cards are auto-merged.

Most cards still have no independent mechanism, causal, holdout, cross-task, strong-baseline, artifact-control, or reproducibility evidence. All unified records remain `STOP_OR_MERGE`. A nonzero IdeaScore reflects rated idea dimensions and does not establish empirical validation.

## Reproducibility

Run `python experiments/ledger_to_cards.py` to refresh the central ledger snapshot, then run `python experiments/audit_unified_batches.py` with the four source roots and the refreshed card envelope. The test suite covers duplicate counting, missing preservation, machine-score provenance, malformed-card blocking, novelty-only labeling, and merge-count semantics.
