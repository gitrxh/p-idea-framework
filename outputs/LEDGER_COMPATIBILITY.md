# Overnight ledger compatibility

P-Idea can consume the Markdown ledger at
`C:\Users\zrx\Documents\Codex\2026-12-24\new-chat-2\OVERNIGHT_IDEA_LEDGER_2026-12-27.md` through the dependency-free adapter.

```powershell
& 'D:\Anaconda\python.exe' experiments\ledger_to_cards.py `
  --input ..\OVERNIGHT_IDEA_LEDGER_2026-12-27.md `
  --output .\overnight_ledger.cards.json

& 'D:\Anaconda\python.exe' p_idea.py batch `
  --input .\overnight_ledger.cards.json `
  --output .\overnight_ledger.scores.json
```

The adapter keeps the following fields under `ledger_diagnostics` on every
card:

- `missing`
- `coverage`
- `blocking_gates`
- `evidence_level`
- `evidence_text`
- `next_falsifier`

If a row contains a historical `IDEA; score ...` label, it is retained as
`ledger_score_claimed` with `ledger_score_used: false`. The adapter never turns
that label into a current P-Idea score without explicit evidence mapping.

The ledger's `coverage` is retained as a provenance claim. It does not fill any
P-Idea dimension automatically. Until evidence is mapped to dimensions, the
card keeps `novelty` and all six score dimensions in `missing`, and records
those fields in `unmapped_score_fields`.

The evidence level is explicit. `missing` means that the row has no auditable
result. `mock_only` covers mock or synthetic signals. `single_model` and
`cross_model` record the number of model families represented. `real_task`
requires an explicit real-task or production marker in the source ledger.
Unclear rows are `unclassified` and remain unpromoted.

The current ledger snapshot check is available at
`outputs/OVERNIGHT_LEDGER_CHECK_2026-12-27.json`. It records the source hash,
row count, evidence-level counts, alias/merge candidate count, and the fact
that converted cards retain zero coverage because no dimension mapping was
provided.

Duplicate checking uses token overlap over the idea and nearest-overlap text,
with a review threshold of `0.25` chosen for recall. The threshold is a review
aid and can produce false positives.
The report gives `review_alias_or_merge` candidates. It never deletes or merges
rows automatically. Converted cards keep novelty and all dimensions as
`missing`, and gates as `unknown`, so a generated ledger row cannot receive a
score merely because it was generated.

## Current ledger check

The 2026-12-27 overnight snapshot contained 189 rows. Evidence levels were
20 `missing`, 1 `mock_only`, 168 `unclassified`, and no `single_model`,
`cross_model`, or `real_task` rows. The adapter reported 10 token-overlap
duplicate candidates for review. After batch scoring, all 189 rows had
coverage `0.0` and retained missing dimension evidence. The resulting
`STOP_OR_MERGE` labels are resource-triage outputs for an unverified ledger,
not claims that every idea is scientifically disproven.

The compact machine-readable check is
`outputs/OVERNIGHT_LEDGER_CHECK_2026-12-27.json`.
