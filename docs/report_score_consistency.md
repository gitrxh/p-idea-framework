# Report and card score consistency

`experiments/check_report_score_consistency.py` checks a rendered Markdown
report against the machine-readable score JSON. The JSON is authoritative.
Table values and per-card body values are compared separately. Any mismatch or
missing ID for the same `idea_score` field returns `blocking: true` and a
non-zero exit code. A legacy `P-Idea score` claim is reported as a warning
because it is a separate field and cannot be compared with machine
`idea_score`. The tool does not rewrite either source.

```powershell
& 'D:\Anaconda\python.exe' experiments\check_report_score_consistency.py `
  --report C:\path\to\report.md `
  --machine-json C:\path\to\scores.json `
  --output outputs\report_score_consistency.json
```

This protects against a rendered report retaining an older score after a card
was rescored. Resolve the source mismatch before publishing the report.
