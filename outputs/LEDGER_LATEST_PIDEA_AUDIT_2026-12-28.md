# 评测Idea latest central-ledger audit / 最新中央 ledger 审计

- Snapshot SHA256: `3b7c3758883f88322f0a3cdb4a5adf31b2d4c4ea1000506793f2698e83ac5c47`
- Source: `C:\Users\zrx\Documents\Codex\2026-12-24\new-chat-2\OVERNIGHT_IDEA_LEDGER_2026-12-27.md`
- Generated UTC: `2026-12-27T16:32:02.944895+00:00`
- Rows audited: 25; scored by Codex: 10; strict-merged/refinement: 15
- CPU/synthetic results remain `mock_only`. Missing remains missing. This report contains no acceptance-probability output.

| ID | Idea Quality | Evidence Completion | Status | Blocking gates | Dedup / decision |
|---|---:|---:|---|---|---|
| IF04-NARROW | 68.00 | 40.00 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, nearest_prior_map | Direct preference-construction neighbor arXiv:2606.30863v2. Keep only as a measurement protocol separating in-loop agreement from frozen exogenous preference evaluation. |
| RWD-JITTER | 64.25 | 28.50 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, independent_holdout, strong_baseline | Overlaps GRPO burst-freeze/group-normalization; policy-level negative control showed no final policy degradation. Keep only as a tie-density control protocol. |
| PARAM-PRESENCE-NEW | 61.00 | 31.50 | OBSERVE | independent_holdout, cross_task_external_validity | provisional independent candidate |
| EPG-NEW | 58.00 | 35.00 | OBSERVE | cross_task_external_validity | provisional independent candidate |
| QUEUE-CENSOR-NEW | 58.00 | 33.50 | OBSERVE | cross_task_external_validity | provisional independent candidate |
| IF02-NARROW | 57.00 | 36.50 | OBSERVE | cross_task_external_validity, artifact_controls | provisional independent candidate |
| RARE-SPLIT-NEW | 56.50 | 40.00 | OBSERVE | cross_task_external_validity | provisional independent candidate |
| FRTR-NEW | 54.00 | 30.00 | STOP_OR_MERGE | cross_task_external_validity, artifact_controls | provisional independent candidate |
| UAIC-NEW | 52.00 | 30.00 | STOP_OR_MERGE | artifact_controls | provisional independent candidate |
| CAOS-NEW | 45.00 | 23.50 | STOP_OR_MERGE | independent_holdout, cross_task_external_validity, artifact_controls | provisional independent candidate |
| AG3-02 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing AG3 watchlist refinement. |
| AP6-08 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing AP6 watchlist refinement. Synthetic holdout does not create a new mechanism. |
| APP-ET-01 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application card refinement. |
| APP-ET-02 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application refinement, not a new card. |
| APP-ET-14 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application card refinement. |
| APP-SD-11 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application card refinement. |
| COMMITMENT-CONTROLLER | missing | missing | STOP_OR_MERGE | duplicate_check | Existing interaction controller family. Synthetic state-machine holdout only. |
| IF-01 | missing | missing | STOP_OR_MERGE | duplicate_check, nearest_prior_map | Direct neighbors cover relational stance lock-in and user pushback. Keep only a diagnostic stance-scrub protocol. |
| IF-03 | missing | missing | STOP_OR_MERGE | duplicate_check, nearest_prior_map | Induced preference shift and policy adaptation are covered. Retain only the narrow estimand-separation measurement protocol. |
| MEM-14 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing memory repair-debt refinement. |
| MEM5-11 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing retrieval starvation watchlist. Explicit relevance oracle makes this protocol-only. |
| SEARCH-AGE | missing | missing | STOP_OR_MERGE | duplicate_check | Existing R7-06 refinement, not an independent card. |
| SEM-COVER | missing | missing | STOP_OR_MERGE | duplicate_check | Existing B9-RS-20 refinement, not an independent card. |
| SFT-REPAIRABILITY | missing | missing | STOP_OR_MERGE | duplicate_check, artifact_controls | Matched-exposure rerun reduced the earlier .965/.862 gap to .937/.938. Earlier gain was exposure-confounded. |
| VERIFIER-SWAP | missing | missing | STOP_OR_MERGE | duplicate_check, falsifiability | Binary toy saturated and showed no swap difference. Requires a new near-tie/hidden-constraint protocol before reconsideration. |

## Keep/watch list
- **PARAM-PRESENCE-NEW** — IQ 61.00, EC 31.50, `OBSERVE`. Run an independent adapter implementation and real/API trace replay with typed presence, zero/false/empty controls. Stop if the effect is duplicate serialization loss or disappears under explicit presence checks.
- **EPG-NEW** — IQ 58.00, EC 35.00, `OBSERVE`. Evaluate on real tool traces with cost-sensitive unsafe-action and task-success metrics, two model families and unseen tools. Stop if post-hoc recovery ties at equal cost.
- **QUEUE-CENSOR-NEW** — IQ 58.00, EC 33.50, `OBSERVE`. Run a locked two-implementation queue simulator and then a tiny decoder or open-weight model with deadline truncation, pending-label and inverse-propensity controls; hold out quality-length correlation sign.
- **IF02-NARROW** — IQ 57.00, EC 36.50, `OBSERVE`. Resolve calibration instability using a preregistered cost grid, matched action quality, real/API traces and a frozen hidden-preference holdout. Stop if gains remain below the prespecified threshold.
- **RARE-SPLIT-NEW** — IQ 56.50, EC 40.00, `OBSERVE`. Add single-mode and two-mode negative controls under equal token budget, then test a tiny decoder with unseen rare-event modes. Stop if total coverage drops or gains vanish without a known target.

## Strict merge findings
- **AG3-02** — `STOP_OR_MERGE`. Existing AG3 watchlist refinement. Nearest aliases: AG3-02
- **AP6-08** — `STOP_OR_MERGE`. Existing AP6 watchlist refinement. Synthetic holdout does not create a new mechanism. Nearest aliases: AP6 recovery ownership
- **APP-ET-01** — `STOP_OR_MERGE`. Existing application card refinement. Nearest aliases: APP-ET-01
- **APP-ET-02** — `STOP_OR_MERGE`. Existing application refinement, not a new card. Nearest aliases: APP-ET-02
- **APP-ET-14** — `STOP_OR_MERGE`. Existing application card refinement. Nearest aliases: APP-ET-14
- **APP-SD-11** — `STOP_OR_MERGE`. Existing application card refinement. Nearest aliases: APP-SD-11
- **COMMITMENT-CONTROLLER** — `STOP_OR_MERGE`. Existing interaction controller family. Synthetic state-machine holdout only. Nearest aliases: commitment/obligation controller family
- **IF-01** — `STOP_OR_MERGE`. Direct neighbors cover relational stance lock-in and user pushback. Keep only a diagnostic stance-scrub protocol. Nearest aliases: Relational Positioning as a Measurable Risk Object; Do Simulated Users Push Back Like Real Users?; Intent Speaks Louder
- **IF-03** — `STOP_OR_MERGE`. Induced preference shift and policy adaptation are covered. Retain only the narrow estimand-separation measurement protocol. Nearest aliases: Carroll et al. ICML 2022; Routing, Cascades, and User Choice for LLMs; T2PAM
- **MEM-14** — `STOP_OR_MERGE`. Existing memory repair-debt refinement. Nearest aliases: MEM-14
- **MEM5-11** — `STOP_OR_MERGE`. Existing retrieval starvation watchlist. Explicit relevance oracle makes this protocol-only. Nearest aliases: MEM5-11
- **SEARCH-AGE** — `STOP_OR_MERGE`. Existing R7-06 refinement, not an independent card. Nearest aliases: R7-06
- **SEM-COVER** — `STOP_OR_MERGE`. Existing B9-RS-20 refinement, not an independent card. Nearest aliases: B9-RS-20
- **SFT-REPAIRABILITY** — `STOP_OR_MERGE`. Matched-exposure rerun reduced the earlier .965/.862 gap to .937/.938. Earlier gain was exposure-confounded. Nearest aliases: SFT repairability matched-exposure
- **VERIFIER-SWAP** — `STOP_OR_MERGE`. Binary toy saturated and showed no swap difference. Requires a new near-tie/hidden-constraint protocol before reconsideration. Nearest aliases: verifier transfer/noise family

## Interpretation
- The highest-scoring surviving rows are still `OBSERVE`, not research-ready. Every one is mock-only or synthetic-only and lacks model-family/task-family external validity.
- IF-02 remains the only narrow interaction protocol worth a controlled follow-up, but its recent calibration is unstable and its evidence completion stays low.
- RWD-JITTER, IF-03, IF-04 and SFT-REPAIRABILITY are explicitly prevented from re-entering the high-score list through score-based relabeling.
- Refinements inherit their parent card and are not counted as independent ideas.

## Per-card next steps
- **IF04-NARROW** — Do not promote as a mechanism. Keep only a protocol comparing targeted, sham, oracle and frozen-exogenous no-query evaluation.
- **RWD-JITTER** — Do not promote. If retained as a control, run policy-level near-tie, stabilization, variance-matched and open-weight holdouts.
- **PARAM-PRESENCE-NEW** — Run an independent adapter implementation and real/API trace replay with typed presence, zero/false/empty controls. Stop if the effect is duplicate serialization loss or disappears under explicit presence checks.
- **EPG-NEW** — Evaluate on real tool traces with cost-sensitive unsafe-action and task-success metrics, two model families and unseen tools. Stop if post-hoc recovery ties at equal cost.
- **QUEUE-CENSOR-NEW** — Run a locked two-implementation queue simulator and then a tiny decoder or open-weight model with deadline truncation, pending-label and inverse-propensity controls; hold out quality-length correlation sign.
- **IF02-NARROW** — Resolve calibration instability using a preregistered cost grid, matched action quality, real/API traces and a frozen hidden-preference holdout. Stop if gains remain below the prespecified threshold.
- **RARE-SPLIT-NEW** — Add single-mode and two-mode negative controls under equal token budget, then test a tiny decoder with unseen rare-event modes. Stop if total coverage drops or gains vanish without a known target.
- **FRTR-NEW** — Obtain real failure forecasts and compare early versus post-hoc recovery at matched turns and false-positive cost. Stop if no gain survives forecasting calibration.
- **UAIC-NEW** — Use real turn-level or audio traces with user-agency labels, equal-harm baselines and unseen domains. Stop if gains disappear against uncertainty-only or if interruption cost dominates.
- **CAOS-NEW** — Implement a tiny decoder/state estimator with paraphrase, topic-intervention and paired real-session holdouts. Stop if action ordering is not invariant to paraphrase or changes without a true intervention.
