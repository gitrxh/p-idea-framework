# ICLR 2026 PRISM external validation for P-Idea

## Provenance

- Source file: `work/datasets/prism_subset_1000.parquet`
- Retrieval timestamp: `2026-12-26` UTC-local workspace date
- Venue filter: `venue == ICLR_2026`
- Venue rows available: 200
- LLM-related candidate rows after title/abstract/keyword filtering: 48
- Final sample: 20 papers
- Selection seed: `20261226`

The PRISM subset contains paper metadata, public reviewer aggregate fields and review-related records. This experiment used only `grobid_title`, `grobid_abstract`, keyword fields, venue and primary area to construct P-Idea cards. It did not use `reviews_json`, `meta_review`, `full_text`, `grobid_fulltext`, or any review text for scoring. `rating_avg` and `decision` were kept in a separate target file and joined only after the CLI run.

## Sampling

The LLM filter required title and abstract evidence for terms such as `large language`, `LLM`, `language model`, `chain-of-thought`, `instruction`, `retrieval`, `long-context`, `reasoning`, `preference`, `agent`, or `multimodal`. Five papers were sampled from each score bin using `random_state=20261226`.

- low `0–3.99`
- middle-low `4–4.49`
- middle-high `4.5–5.49`
- high `5.5–10`

The sample contains 11 rejects, 7 poster accepts and 2 oral accepts. This decision field is an evaluation label only. P-Idea did not produce an acceptance probability.

## Abstract-only results

| metric | IdeaScore | Innovation Index |
|---|---:|---:|
| Spearman rho | 0.635 | 0.312 |
| Kendall tau | 0.453 | 0.270 |
| Pearson r | 0.685 | 0.494 |
| n | 20 | 20 |

Top-k overlap with reviewer-average ranking is 0.80 for `k=5` and 0.60 for `k=10`. The low reviewer-score quartile has mean reviewer average `2.966` and mean IdeaScore `70.1`. The high reviewer-score quartile has mean reviewer average `6.334` and mean IdeaScore `85.7`.

The status distribution is `HIGH_SCORE_BLOCKED` 17, `OBSERVE` 2 and `STOP_OR_MERGE` 1. This is expected for abstract-only cards because independent holdout, causal intervention, artifact controls and reproducibility cannot be established from the abstract alone. No card is eligible for `ORAL_BP_CANDIDATE`.

## Interpretation

The ICLR 2026 PRISM result provides a second external check after the ICLR 2024 snapshot. IdeaScore has a moderate positive relationship with public reviewer averages and separates the high and low score quartiles. Innovation Index alone is weaker, which supports retaining evidence-readiness, falsifiability, baseline separation and breadth as independent dimensions.

The large number of `HIGH_SCORE_BLOCKED` statuses is a useful audit outcome. A paper can look novel and technically plausible from an abstract while still lacking the evidence required for research-ready status. The target decision is not used to relax those gates.

## Reproduction

```powershell
& 'D:\Anaconda\python.exe' experiments\run_iclr_abstract_review_validation.py `
  --cards experiments\prism_iclr2026_abstract_only_cards.json `
  --sample experiments\prism_iclr2026_targets.json `
  --cli p_idea.py `
  --results experiments\prism_iclr2026_abstract_only_scores.json `
  --metrics experiments\prism_iclr2026_validation_metrics.json
```

## Limitations

- The PRISM file is a 1,000-row subset, not the full ICLR 2026 corpus.
- The 20-paper sample is stratified and deterministic, not a random estimate of the venue.
- The cards are abstract-only and manually annotated.
- Public reviewer averages are a retrospective validation target. They are not `P(Accept)`.
- The current protocol does not ingest review weaknesses for this run. A later second stage can add those weaknesses as evidence records while preserving this abstract-only baseline.
