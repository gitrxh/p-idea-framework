# ICLR 2026/2027 public review data audit

Generated UTC 2026-12-27T07:59:00.294783+00:00

This step only normalizes public records. It does not run P-Idea scoring and does not compute P(Accept).

## Blind input contract

The scorer receives title, abstract and keywords. Primary area is retained only for post-score stratification. Reviewer ratings, review text and decisions are written to separate held-out target files.

## Source and output summary

| Edition | Records | Primary benchmark eligible | Missing review average | Missing decision |
|---|---:|---:|---:|---:|
| iclr2026 | 22748 | 13696 | 2977 | 0 |
| iclr2027 | 42762 | 32932 | 1985 | 9811 |

## Provenance

See `ICLR_2026_2027_PUBLIC_DATA_PROVENANCE.json` for source URLs, fixed revisions, SHA-256 hashes, local paths, row counts, field audits and blockers.

## Limitations

- ICLR 2026 Paper Copilot status is used as the available retrospective label, with withdrawals and desk rejects excluded from the primary benchmark.
- ICLR 2027 final decisions are parsed from notes with kind=decision. Conditional Accept remains separate and is excluded from the primary Accept/Reject benchmark.
- Missing values remain missing. They are not converted to zero.
- A normalized abstract-only input is not a full-paper review and cannot establish construct validity by itself.
