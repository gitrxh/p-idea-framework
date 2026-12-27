# ICLR public-review loader

`experiments/load_iclr_public_reviews.py` pins the public ICLR 2026 and ICLR
2027 sources used by the consistency experiment. It records the source URL,
dataset revision, local path and SHA-256 hash in
`ICLR_2026_2027_PUBLIC_DATA_PROVENANCE.json`.

## Reproducible command

The loader can work from a local cache. A download is explicit because the
2027 Parquet files are large.

```powershell
python experiments/load_iclr_public_reviews.py `
  --cache-dir E:\pidea-cache\iclr-public `
  --output-dir outputs\iclr_public `
  --download
```

The cache contains the fixed-revision files below.

- ICLR 2026 Paper Copilot JSON at revision
  `15b56b22978daeef614dae3dc84faac06b32d1c0`.
- ICLR 2027 `submissions.parquet`, `reviews.parquet` and `notes.parquet` at
  revision `9327bcf`.

For an offline run, place those files in the cache directory or pass each path
with `--iclr2026`, `--iclr2027-submissions`, `--iclr2027-reviews` and
`--iclr2027-notes`. Missing files are recorded as blockers. The loader never
silently substitutes a latest revision.

## Anti-leakage outputs

For each available edition, three JSONL files are written.

- `*_normalized.jsonl` contains paper metadata, held-out aggregates, decisions
  and provenance.
- `*_score_inputs.jsonl` contains only `id`, `year`, `title`, `abstract`,
  `keywords`, `stage` and the allow-list declaration. Primary area remains in
  normalized metadata for post-score stratification.
- `*_targets.jsonl` contains reviewer mean, spread, count, the raw final
  decision and a normalized `decision_label`. The binary label is `Accept` for
  ICLR 2026 Poster/Oral and ICLR 2027 Accept, `Reject` for the corresponding
  rejection values. Conditional Accept, withdrawn and desk-rejected rows keep
  their raw outcome and have a missing binary label.

The scorer must read only `*_score_inputs.jsonl`. Targets are joined after the
blind score is frozen. A missing reviewer score remains `null` with count zero.
It is never changed to a numeric zero.

## Eligibility rules

For 2026, all rows are retained for audit. The primary benchmark is main-track
rows and excludes `Withdraw` and `Desk Reject` workflow outcomes. For 2027,
final decisions come from `notes` records with `kind == "decision"`, not from
the stale submission workflow status. `Conditional Accept` is retained and
reported separately, then excluded from the binary Accept/Reject benchmark.

This loader performs no model scoring and does not calculate `P(Accept)`.
