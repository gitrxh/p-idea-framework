# Duplicate and merge screening

`experiments/check_duplicate_merge.py` performs a conservative pairwise screen
over a batch ledger. It accepts a JSON list or an object containing `ideas`,
`cards`, `candidates`, or `ledger`.

Each row may contain `id`, `title`, `claim`, and `mechanism_aliases`. Text is
normalized for case, Unicode compatibility, punctuation, and whitespace. The
tool reports only pairs with strong normalized matches or high token overlap.

- `merge` requires an exact normalized claim, or an exact title with shared
  mechanism aliases.
- `observe` requires high title/claim overlap or substantial alias overlap plus
  claim overlap.
- A shared broad alias alone never triggers a merge suggestion.

The output contains signals and a review note. It does not modify `IdeaScore`,
`coverage`, hard gates, or status. A human reviewer must inspect the mechanism
delta before merging candidates.

```powershell
& 'D:\Anaconda\python.exe' experiments\check_duplicate_merge.py `
  --input examples\current_queue_cards.json `
  --output outputs\duplicate_merge_screen.json
```
