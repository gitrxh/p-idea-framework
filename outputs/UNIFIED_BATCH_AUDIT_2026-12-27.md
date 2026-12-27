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
- Full test suite 34 passed

## 1000-unique-ID check

The refreshed central ledger adapter contains exactly 1,000 rows and 1,000 unique IDs with zero exact ID duplicates. The larger unified view contains additional source-file occurrences and therefore has 1,121 unique IDs with 391 duplicate extra occurrences. The 1,000-unique claim is valid for the central ledger snapshot, while the unified source collection is larger and contains duplicate representations.

## Overall distributions

- IdeaScore distribution {'n': 1121, 'min': 0.0, 'median': 0.0, 'max': 51.0, 'mean': 11.3711}
- Coverage distribution {'n': 1121, 'min': 0.0, 'median': 0.0, 'max': 0.65, 'mean': 0.1604}
- Evidence levels on authoritative unique cards {'missing': 863, 'mock_only': 42, 'single_model': 0, 'cross_model': 0, 'real_task': 0, 'unclassified': 216}
- Evidence levels across all occurrences {'missing': 1018, 'mock_only': 42, 'single_model': 0, 'cross_model': 0, 'real_task': 0, 'unclassified': 452}
- Score quality labels {'novelty_only_unvalidated': 263, 'mixed_or_evidence_rated': 858}
- Statuses {'STOP_OR_MERGE': 1121}

## Field consistency

The consistency pass found 27 invalid authoritative unique cards and 66 invalid card occurrences. These are retained for audit and are not silently repaired.

Machine score field is `idea_score`. Legacy prose labels such as `P-Idea score` are not compared to that field without an explicit mapping.

## Self-audit findings and changes

P-Idea now labels novelty-only scores as `novelty_only_unvalidated`, forces malformed cards into `STOP_OR_MERGE` even when their novelty component is high, and preserves input-validation errors. The near-duplicate audit now separates high-confidence merge suggestions from medium-confidence observe suggestions. No cards are auto-merged.

Most cards still have no independent mechanism, causal, holdout, cross-task, strong-baseline, artifact-control, or reproducibility evidence. All unified records remain `STOP_OR_MERGE`. A nonzero IdeaScore reflects rated idea dimensions and does not establish empirical validation.

## Reproducibility

Run `python experiments/ledger_to_cards.py` to refresh the central ledger snapshot, then run `python experiments/audit_unified_batches.py` with the four source roots and the refreshed card envelope. The test suite covers duplicate counting, missing preservation, machine-score provenance, malformed-card blocking, novelty-only labeling, and merge-count semantics.
