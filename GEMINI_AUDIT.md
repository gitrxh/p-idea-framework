# Gemini / Antigravity independent audit log

## Discovery

Checked on 2026-12-26. `gemini`, `antigravity`, `agy`, and `google-gemini` were not shell commands. A local wrapper `C:\Users\zrx\AppData\Roaming\npm\adrs-gemini.cmd` was available and used. It calls the configured Gemini gateway without exposing the local key. The wrapper reported `gemini-4-carbon-high` configured, and its model listing included Gemini 4 Carbon, Neon, Argon, Hydrogen, and other Gemini models. A separate Antigravity CLI was found at `E:\Antigravity\CLI\agy.exe`, version 1.6.4. `agy models` and a non-interactive `agy --print` probe stopped at Google authentication. No OAuth URL, code, or credential was recorded.

## Input and command record

All successful gateway rounds used the same non-sensitive packet at `GEMINI_AUDIT_PACKET.md`. It contained the P-Idea v0.2 rubric summary, current 14-card score table, and short pilot evidence summaries. It did not contain API keys, raw dangerous prompts, or private credentials. The role commands were:

```text
adrs-gemini.cmd select --model gemini-4-carbon-high
adrs-gemini.cmd ask --session pidea-innovation-20261226 --prompt <innovation role> --file GEMINI_AUDIT_PACKET.md --out gemini_innovation_review.md
adrs-gemini.cmd ask --session pidea-mechanism-20261226 --prompt <mechanism/causal role> --file GEMINI_AUDIT_PACKET.md --out gemini_mechanism_review.md
adrs-gemini.cmd ask --session pidea-experiment-20261226 --prompt <experimental-design role> --file GEMINI_AUDIT_PACKET.md --out gemini_experiment_review.md
adrs-gemini.cmd ask --session pidea-contrarian-20261226 --prompt <strongest-opposing role> --file GEMINI_AUDIT_PACKET.md --out gemini_contrarian_review.md
```

## Role-separated results

| round | role | reported model | UTC time | outcome |
|---:|---|---|---|---|
| 1 | innovation reviewer | `gemini-4-carbon` | 2026-12-26T12:39:45Z | completed |
| 2 | mechanism / causal reviewer | `gemini-4-carbon` | 2026-12-26T12:41:48Z | completed |
| 3 | experimental-design reviewer | `gemini-4-carbon` | 2026-12-26T12:42:05Z | completed |
| 4 | strongest opposing reviewer | configured `gemini-4-carbon-high` | same batch | failed after gateway response because the wrapper rejected a missing or mismatched reported model version |

The three completed memos are `gemini_innovation_review.md`, `gemini_mechanism_review.md`, and `gemini_experiment_review.md`. The fourth role has no accepted model output and is recorded as a failure rather than silently retried.

## Cross-review findings

1. The architecture of separate Innovation Index, IdeaScore, missingness, hard gates, sensitivity, disagreement, and pairwise comparison was supported.
2. All three completed reviewers identified a semantic gap in `coverage=1.00`. It currently means all rubric fields were filled, not that the underlying mechanism, holdout, or causal evidence was executed. Conceptual, toy, and prompt-compliance cards should expose an additional evidence-coverage or evidence-tier field in a future protocol version.
3. The reviewers repeatedly flagged seven `coverage=0.30` cards. Their `STOP_OR_MERGE` label is a conservative resource decision, but it should not be described as an empirical falsification. A future version could distinguish `STOPPED_NULL` from `INSUFFICIENT_EVIDENCE`.
4. `source_arbitration` is a prompt-rule compliance pilot until parameter/context-null and weight-intervention controls exist. `verifier_budget` is a toy fixed-budget mechanism screen until a real-model replication. `serialization_format_interface` is a scoped tiny-GPT2 null result, not a universal invariance result.
5. Suggested future protocol additions were claim-class-specific causal gates, stage-tiered gates, MDE/CI requirements for null claims, and explicit duplicate checks for cross-lingual and cross-modal clusters.

## Change decision

No weights, thresholds, statuses, or current 14-card results were changed from P-Idea v0.2 in response to these reviews. The reviewers did not provide an external calibration set, and changing the queue statuses would mix an advisory red-team with the deterministic scoring run. The queue report remains provisional and records the review concerns as follow-up actions. The next protocol candidate is v0.3 with `rubric_coverage` plus `evidence_coverage`, `claim_class`, stage-tiered gates, and a split between stopped nulls and insufficient evidence. Any such change requires a new version, rerun, and changelog.

No NPU was started, no 910C2 connection was made, no NPU work order was submitted, and no P-Accept probability was produced.

