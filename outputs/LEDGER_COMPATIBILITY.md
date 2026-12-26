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

The overnight ledger is append-only and can change while a batch is being
processed. The adapter therefore records the exact source hash, line count,
row count, evidence-level counts, alias/merge candidate count, and score
coverage in the compact check. Read outputs/OVERNIGHT_LEDGER_CHECK_2026-12-27.json
for the latest checked snapshot instead of copying counts from an earlier run.
The check also records whether all converted scores remain missing and whether
ledger_diagnostics survived batch scoring.

## P-Idea v0.2 revision note

The card schema keeps closest_prior.minItems = 3. Current ledger rows often
contain only one or two evidence-backed nearest overlaps. The adapter therefore
uses explicit unresolved placeholders to satisfy the structural schema, while
recording closest_prior_source_count and closest_prior_padding_count so
placeholder rows cannot be mistaken for prior-work evidence. In the next card
revision, add an valuation_surface object with model families, task families,
and independent dimensions. It remains status: missing until those surfaces
are explicitly specified and auditable.

## R6 protocol hardening

R6-E-02, R6-C-02 and R6-E-05 are documented in
outputs/R6_PROTOCOL_HARDENING_2026-12-27.md. The accompanying CPU-FSM smoke
results are in outputs/R6_PROTOCOL_SMOKE_RESULTS.json. They check protocol and
statistical wiring only. Their vidence_status remains missing, so they do
not upgrade P-Idea evidence or scientific validation.

## Mock pilot registration

The pretrain sanity run, MEM2-08/VS2-10/AG3X-06 agent simulations, and
FVLM-083/FVLM-091 checks are registered as mock_only or
protocol_sanity_only. They do not upgrade scientific evidence. FVLM-083
showed a 38.5% shared-judge padding rank flip. FVLM-091 showed 84.93% OOD
false-positive retrieval and remains stopped.
