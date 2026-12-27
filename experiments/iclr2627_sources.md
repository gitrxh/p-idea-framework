# ICLR 2026/2027 public-review source audit

Checked on **2026-12-26 UTC**. This note records only publicly verifiable
sources and separates submission status from final decision labels. It does
not treat a reviewer score as a P-Idea label and does not output any
acceptance probability.

## Executive summary

| Edition | Public source | Public review fields | Final decision availability |
|---|---|---|---|
| ICLR 2026 | [qhjqhj00/iclr-openreview-reviews](https://github.com/qhjqhj00/iclr-openreview-reviews), snapshot 2026-05-08 | Full OpenReview JSONL for papers, official reviews, meta-reviews, decisions and comments. The mirror reports 19,814 main submissions, 75,859 official reviews and 284,355 retained replies for 2026. | The mirror was fetched during the decision phase, so its 2026 decision notes are not a reliable final-label release. Use the Paper Copilot release below for retrospective labels. |
| ICLR 2026 | [Paper Copilot OpenReview archive](https://github.com/papercopilot/openreview) and fixed [Hugging Face ICLR 2026 JSON](https://huggingface.co/datasets/papercopilot/paperlists/resolve/15b56b22978daeef614dae3dc84faac06b32d1c0/iclr/iclr2026.json) | 22,748 records across main and workshops. Main-track rows expose title, abstract, keywords, `track`, `status`, ratings, confidence, soundness, presentation, reply counts and review lengths. | Final main-track labels are present. Local audit of the fixed file gives 19,814 main rows: Poster 5,127, Oral 224, Reject 8,345, Withdraw 5,210 and Desk Reject 908. Filter `track == "main"` before evaluation. |
| ICLR 2027 | [nielsr/iclr-2027-reviews](https://huggingface.co/datasets/nielsr/iclr-2027-reviews), latest checked dataset revision `9327bcf` | `submissions` 42,762 rows, `reviews` 126,407 rows, `notes` 518,030 rows. Reviews have summary/strengths/weaknesses/questions, rating, confidence, soundness, presentation, informativeness and timestamps. Notes include official reviews, meta-reviews, decisions and public comments. | Final decisions are recoverable from public `notes` rows with `kind == "decision"`. A local scan of the 2026-12-20 snapshot found 32,951 decision notes: Accept 10,876, Reject 22,056 and Conditional Accept 19. The `submissions.status` column itself remains only `Submission` 32,951, `Withdrawn_Submission` 7,561 and `Desk_Rejected_Submission` 2,250, so it must not be used as the final decision label. |

## ICLR 2026 sources

### 1. qhjqhj00 OpenReview dump

- Repository: <https://github.com/qhjqhj00/iclr-openreview-reviews>
- Release page: <https://github.com/qhjqhj00/iclr-openreview-reviews/releases>
- Release asset: `iclr.tar.bz2` (about 490 MB compressed, about 2.5 GB extracted)
- Layout after extraction: `data/iclr_2020/papers.jsonl`, `reviews.jsonl`, ..., `data/iclr_2026/papers.jsonl`, `reviews.jsonl`.
- `papers.jsonl` contains one full OpenReview note per submission. `reviews.jsonl` contains `Official_Review`, `Meta_Review`, `Decision` and `Official_Comment` notes, with helper fields `_year`, `_kind` and `_paper_forum`.
- The README reports for ICLR 2026 19,814 papers, 284,355 replies kept and 75,859 official reviews. Its snapshot was taken **2026-05-08**, while ICLR 2026 was still in the decision phase. Therefore use it for review-text and score experiments, but do not call its 2026 decision labels final.

Reproduction from the repository source:

```powershell
git clone --depth 1 https://github.com/qhjqhj00/iclr-openreview-reviews.git
cd iclr-openreview-reviews
python fetch_iclr.py --years 2020 2021 2022 2023 2024 2025 2026
```

The release asset is preferable for an exact historical snapshot. The fetch
script is useful when a fresh post-decision snapshot is needed.

### 2. Paper Copilot annual/daily archive

- Repository and methodology: <https://github.com/papercopilot/openreview>
- Fixed release index: <https://huggingface.co/datasets/papercopilot/paperlists/resolve/15b56b22978daeef614dae3dc84faac06b32d1c0/editions.csv>
- ICLR 2026 annual file: <https://huggingface.co/datasets/papercopilot/paperlists/resolve/15b56b22978daeef614dae3dc84faac06b32d1c0/iclr/iclr2026.json>
- The repository also publishes dated observations under `venues/iclr/iclr2026/`, useful for separating initial scores, rebuttal changes and post-discussion scores.
- The fixed index reports 22,748 ICLR 2026 records, of which 19,814 are `track == "main"`. A local parse of the fixed JSON gave these main-track labels:

```text
Poster       5127
Oral          224
Reject       8345
Withdraw     5210
Desk Reject   908
```

The file has all tracks, so workshop records must be removed for a main-track
benchmark. The record format uses semicolon-separated per-review scores, for
example `rating`, `confidence`, `soundness` and `presentation`; missing fields
are empty and should remain missing when loading them into the P-Idea schema.

## ICLR 2027 sources

### 1. nielsr Hugging Face snapshot

- Dataset card: <https://huggingface.co/datasets/nielsr/iclr-2027-reviews>
- Data tree: <https://huggingface.co/datasets/nielsr/iclr-2027-reviews/tree/9327bcf/data>
- Checked revision: `9327bcf` (dataset page reports a 2026-12-20 snapshot)
- Direct files:

```text
https://huggingface.co/datasets/nielsr/iclr-2027-reviews/resolve/9327bcf/data/submissions.parquet
https://huggingface.co/datasets/nielsr/iclr-2027-reviews/resolve/9327bcf/data/reviews.parquet
https://huggingface.co/datasets/nielsr/iclr-2027-reviews/resolve/9327bcf/data/notes.parquet
```

- License shown by the dataset card: CC BY 4.0. The card says only notes whose readers include `everyone` are retained.
- `submissions` columns include `id`, `number`, `title`, `abstract`, `keywords`, `primary_area`, `status`, `venue`, `forum_url`, `pdf_url`, license and timestamps.
- `reviews` columns include `forum_id`, `submission_number`, anonymous within-paper reviewer ID, `paper_summary`, `critical_strengths`, `critical_weaknesses`, `questions_for_authors`, `rating`, `confidence`, `soundness`, `presentation`, `informativeness`, word count and timestamps.
- `notes` columns include `forum_id`, `kind`, `signature`, JSON-string `content`, license and timestamps. `kind` includes `official_review`, `meta_review`, `decision`, `official_comment` and `public_comment`.

The official [ICLR 2027 Call for Papers](https://iclr.cc/Conferences/2027/CallForPapers)
and [Author Guidelines](https://iclr.cc/Conferences/2027/AuthorGuidelines)
set reviews released on November 5, 2026 and final decisions on December 16,
2026. The HF snapshot was updated after that date. However, its
`submissions.status` field remains `Submission`, `Withdrawn_Submission` or
`Desk_Rejected_Submission`, so the final label must be parsed from decision
notes.

Local audit of the downloaded Parquet files:

```text
submissions.status
  Submission              32951
  Withdrawn_Submission     7561
  Desk_Rejected_Submission 2250

notes.kind == "decision"
  Accept                  10876
  Reject                  22056
  Conditional Accept          19
```

All 32,951 decision notes in this snapshot have `created_at` and
`modified_at` on **2026-12-17**, immediately after the official Dec 16 final
decision date. They match the 32,951 non-withdrawn/non-desk-rejected
submission rows. This is evidence that decision notes are present, while the
submission status field is a stale workflow status rather than a final label.

Minimal Python extraction:

```python
import json
from datasets import load_dataset

rev = "9327bcf"
sub = load_dataset("nielsr/iclr-2027-reviews", "submissions",
                   revision=rev, split="train")
reviews = load_dataset("nielsr/iclr-2027-reviews", "reviews",
                       revision=rev, split="train")
notes = load_dataset("nielsr/iclr-2027-reviews", "notes",
                     revision=rev, split="train")

decisions = {}
for row in notes:
    if row["kind"] != "decision":
        continue
    payload = json.loads(row["content"] or "{}")
    decisions[row["forum_id"]] = payload.get("decision")

# Join reviews and decisions only by the public forum ID.
decision_by_forum = decisions
```

For a strict idea-stage experiment, do not feed `reviews` or `notes` into the
P-Idea scorer. Use title/abstract/keywords as the blinded input, and use
review scores and decision notes only as held-out reference outcomes.

### 2. Paper Copilot ICLR 2027 annual file

- Fixed index row: `iclr,2027,42762`
- Annual file: <https://huggingface.co/datasets/papercopilot/paperlists/resolve/15b56b22978daeef614dae3dc84faac06b32d1c0/iclr/iclr2027.json>
- This file is a convenient compact annual export with title, abstract, topic fields, status and semicolon-separated review scores. In the checked fixed release, its 42,762 rows are all `main` and the status values are workflow states such as `Active`, `Withdraw` and `Desk Reject`; it should not be assumed to contain final Accept/Reject labels. Use nielsr `notes` for the final decision labels.
- Paper Copilot also exposes dated observations under <https://huggingface.co/datasets/papercopilot/openreview/tree/main/venues/iclr/iclr2027>, useful for temporal leakage checks. Keep the exact file revision and capture date with every experiment.

## Recommended P-Idea validation samples

### ICLR 2026 retrospective benchmark

1. Filter the Paper Copilot file to `track == "main"`.
2. Remove `Withdraw` and `Desk Reject` from the primary ranking benchmark. Keep them as a separate coverage and failure-analysis table.
3. Blind the P-Idea scorer to reviewer text, ratings and decision fields. Give it only title, abstract and keywords.
4. Compare the frozen P-Idea score and state against `Poster`/`Oral` versus `Reject`. Report ranking metrics, coverage, missingness and blocked high-innovation cases separately.
5. Use the dated ICLR 2026 observations for a temporal split. Initial reviews are the safer held-out target for a pre-review simulation; post-rebuttal scores and decisions are a later calibration target.

### ICLR 2027 final-label benchmark

1. Join `submissions.id` to `reviews.forum_id` and `notes.forum_id`.
2. Define the final-label set from `notes.kind == "decision"` and parse `content["decision"]`. Do not derive the label from `submissions.status`.
3. For the primary idea-stage benchmark, input only `title`, `abstract` and `keywords`. Keep `primary_area` as a post-score stratification field, and keep official review text, reviewer scores and decision notes out of the scorer.
4. Stratify by `primary_area`, and include a temporal split that uses review creation timestamps before the final decision date. This avoids accidentally using post-rebuttal text as if it were available at idea time.
5. Extract a large-model subset by first selecting `primary_area` containing `foundation`, `frontier`, `LLM`, `language`, `NLP` or `agent`, then auditing title/abstract matches for terms such as `large language model`, `LLM`, `language model`, `instruction tuning`, `reasoning`, `tool use`, `RAG`, `RLHF`, `DPO` and `agent`. Report the matching rule and manual exclusions.
6. Keep `Conditional Accept` separate from `Accept` in the primary analysis. It is a real public decision value in the snapshot and should not be silently collapsed.

For a reproducible strict subset, use the exact ICLR subject area
`foundation or frontier models, including LLMs`. The checked snapshot contains
6,700 such submissions, with 5,420 `Submission`, 879 `Withdrawn_Submission` and
401 `Desk_Rejected_Submission` rows. The helper script in this workspace joins
the public reviews and decision notes while keeping them out of the idea-stage
input:

```powershell
python experiments/extract_iclr2027_llm_sample.py --revision 9327bcf --output work/iclr2627/iclr2027_llm_sample.jsonl

# Optional broader candidate pool, followed by a manual audit.
python experiments/extract_iclr2027_llm_sample.py --revision 9327bcf --include-text-matches --output work/iclr2627/iclr2027_llm_text_candidates.jsonl
```

Each emitted row has title/abstract/keywords for P-Idea input, plus
`decision`, `review_count` and source metadata for held-out evaluation. The
script does not pass review text or score fields into the scorer.

## Caveats and anti-leakage rules

- ICLR 2026 qhjqhj data is a May 8 snapshot taken before final decisions. It is not a current final-label release.
- ICLR 2027 HF `submissions.status` is a workflow status. Public final decisions are in `notes` and need a `kind == "decision"` parse.
- Annual Paper Copilot files mix main and workshop records for 2026. Always filter `track` and record the fixed revision.
- Reviewer IDs are anonymous within a paper and must not be interpreted as persistent identities across papers.
- Missing review fields are different from a numeric zero. Preserve null/empty values when converting to the P-Idea JSON schema.
- OpenReview forum pages may render only a loading shell to unauthenticated crawlers. The public mirrors above are the reproducible inputs used in this audit. Do not bypass access controls or infer private notes.
- These sources are public peer-review records under the stated licenses and OpenReview terms. Cite the forum URL when publishing paper-level examples.


