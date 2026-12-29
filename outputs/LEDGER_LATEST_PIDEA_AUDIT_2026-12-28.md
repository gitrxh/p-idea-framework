# 评测Idea latest central-ledger audit / 最新中央 ledger 审计

- Snapshot SHA256: `f9dfdf959eccf8d10d0862c8845d0f01fc11240dc2cb6c154fd883faef2682b7`
- Source: `C:\Users\zrx\Documents\Codex\2026-12-24\new-chat-2\OVERNIGHT_IDEA_LEDGER_2026-12-27.md`
- Generated UTC: `2026-12-27T20:24:17.486434+00:00`
- Rows audited: 30; scored by Codex: 11; strict-merged/refinement: 19; score-overridden by strict dedup: 1. Novelty ranking status is 27 STOP_OR_MERGE / 3 OBSERVE. Systems watch status is 26 STOP_OR_MERGE / 4 OBSERVE because APP-EVAL-CACHE remains a narrow watch item.
- CPU/synthetic results remain `mock_only`. Missing remains missing. This report contains no acceptance-probability output.

| ID | Idea Quality | Evidence Completion | Status | Blocking gates | Dedup / decision |
|---|---:|---:|---|---|---|
| IF04-NARROW | 68.00 | 40.00 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, nearest_prior_map | Direct preference-construction neighbor arXiv:2606.30863v2. Keep only as a measurement protocol separating in-loop agreement from frozen exogenous preference evaluation. |
| RWD-JITTER | 64.25 | 28.50 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, independent_holdout, strong_baseline | Overlaps GRPO burst-freeze/group-normalization; policy-level negative control showed no final policy degradation. Keep only as a tie-density control protocol. |
| PARAM-PRESENCE-NEW | 61.00 | 71.00 | OBSERVE | cross_task_external_validity | Cross-schema/trace adapter gate complete; still lacks LLM/API external validity. |
| CHRONO-KEY | 60.00 | 41.50 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, nearest_prior_map | Directly covered by CHRONOEXPERT/TKE-Bench; learned tiny-decoder gate also failed to transfer the toy geometry. Keep only as a negative replication protocol. |
| EPG-NEW | 58.00 | 35.00 | OBSERVE | cross_task_external_validity | provisional independent candidate |
| QUEUE-CENSOR-NEW | 58.00 | 20.00 | STOP_OR_MERGE | cross_task_external_validity, strong_baseline, artifact_controls, duplicate_check, nearest_prior_map | Directly covered by timeout/renewal-bias literature; keep only audit protocol. |
| IF02-NARROW | 57.00 | 36.50 | OBSERVE | cross_task_external_validity, artifact_controls | provisional independent candidate |
| RARE-SPLIT-NEW | 56.50 | 25.00 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, nearest_prior_map | Go-Explore/PER cover targeted exploration; keep only two-mode negative control. |
| FRTR-NEW | 54.00 | 30.00 | STOP_OR_MERGE | cross_task_external_validity, artifact_controls | provisional independent candidate |
| UAIC-NEW | 52.00 | 30.00 | STOP_OR_MERGE | artifact_controls | provisional independent candidate |
| CAOS-NEW | 45.00 | 23.50 | STOP_OR_MERGE | independent_holdout, cross_task_external_validity, artifact_controls | provisional independent candidate |
| AG3-02 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing AG3 watchlist refinement. |
| AP6-08 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing AP6 watchlist refinement. Synthetic holdout does not create a new mechanism. |
| APP-ET-01 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application card refinement. |
| APP-ET-02 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application refinement, not a new card. |
| APP-ET-14 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application card refinement. |
| APP-EVAL-CACHE | missing | missing | **STOP_OR_MERGE (novelty) / OBSERVE (systems watch)** | cross_task_external_validity, artifact_controls, causal_intervention | Refinement of the existing evaluator-cache card. It is excluded from novelty ranking after strict dedup, while retained as a narrow synthetic systems watch hypothesis. |
| APP-SD-11 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing application card refinement. |
| COMMITMENT-CONTROLLER | missing | missing | STOP_OR_MERGE | duplicate_check | Existing interaction controller family. Synthetic state-machine holdout only. |
| IF-01 | missing | missing | STOP_OR_MERGE | duplicate_check, nearest_prior_map | Direct neighbors cover relational stance lock-in and user pushback. Keep only a diagnostic stance-scrub protocol. |
| IF-03 | missing | missing | STOP_OR_MERGE | duplicate_check, nearest_prior_map | Induced preference shift and policy adaptation are covered. Retain only the narrow estimand-separation measurement protocol. |
| IF-05 | missing | missing | STOP_OR_MERGE | duplicate_check, nearest_prior_map | Public neighbors cover user-assistant bias and stated-preference versus downstream behavior. Keep only the exposed-query agreement versus hidden query-family/unexposed-attribute measurement protocol. |
| MEM-14 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing memory repair-debt refinement. |
| MEM5-11 | missing | missing | STOP_OR_MERGE | duplicate_check | Existing retrieval starvation watchlist. Explicit relevance oracle makes this protocol-only. |
| RESIDUAL-REACTIVATION | missing | missing | STOP_OR_MERGE | duplicate_check, mechanism_causality, negative_control | Tiny-decoder mechanism-specific controls were indistinguishable from matched random and overfit controls. Treat as a negative result, not a surviving mechanism. |
| SEARCH-AGE | missing | missing | STOP_OR_MERGE | duplicate_check | Existing R7-06 refinement, not an independent card. |
| SEM-COVER | missing | missing | STOP_OR_MERGE | duplicate_check | Existing B9-RS-20 refinement, not an independent card. |
| STATE-QUOTIENT | missing | missing | STOP_OR_MERGE | duplicate_check | Refinement of VS2-01 partial-order quotient failure and state-aliasing seam cards; evidence-only update. |
| SFT-REPAIRABILITY | missing | missing | STOP_OR_MERGE | duplicate_check, artifact_controls | Matched-exposure rerun reduced the earlier .965/.862 gap to .937/.938. Earlier gain was exposure-confounded. |
| VERIFIER-SWAP | missing | missing | STOP_OR_MERGE | duplicate_check, falsifiability | Binary toy saturated and showed no swap difference. Requires a new near-tie/hidden-constraint protocol before reconsideration. |

## Keep/watch list
- **PARAM-PRESENCE-NEW** — IQ 61.00, EC 71.00, `OBSERVE`. Independent adapter mock is strong but still lacks LLM/API external validity. Run real/API trace replay with typed presence, zero/false/empty controls.
- **CHRONO-KEY** — IQ 60.00, EC 41.50, `STOP_OR_MERGE` after direct CHRONOEXPERT/TKE-Bench coverage. Keep only as a replication protocol.
- **EPG-NEW** — IQ 58.00, EC 35.00, `OBSERVE`. Evaluate on real tool traces with cost-sensitive unsafe-action and task-success metrics, two model families and unseen tools. Stop if post-hoc recovery ties at equal cost.
- **QUEUE-CENSOR-NEW** — IQ 58.00, EC 20.00, `STOP_OR_MERGE` after direct timeout/renewal-bias coverage. Keep only audit protocol.
- **IF02-NARROW** — IQ 57.00, EC 36.50, `OBSERVE`. Resolve calibration instability using a preregistered cost grid, matched action quality, real/API traces and a frozen hidden-preference holdout. Stop if gains remain below the prespecified threshold.
- **RARE-SPLIT-NEW** — IQ 56.50, EC 25.00, `STOP_OR_MERGE` after Go-Explore/PER coverage. Keep only two-mode negative control.

## Strict merge findings
- **AG3-02** — `STOP_OR_MERGE`. Existing AG3 watchlist refinement. Nearest aliases: AG3-02
- **AP6-08** — `STOP_OR_MERGE`. Existing AP6 watchlist refinement. Synthetic holdout does not create a new mechanism. Nearest aliases: AP6 recovery ownership
- **APP-ET-01** — `STOP_OR_MERGE`. Existing application card refinement. Nearest aliases: APP-ET-01
- **APP-ET-02** — `STOP_OR_MERGE`. Existing application refinement, not a new card. Nearest aliases: APP-ET-02
- **APP-ET-14** — `STOP_OR_MERGE`. Existing application card refinement. Nearest aliases: APP-ET-14
- **APP-EVAL-CACHE** — `STOP_OR_MERGE`. Refinement of the existing evaluator-cache card. The new result narrows the claim to prefix-dependent non-commutative state; it is not a generic caching mechanism. Nearest aliases: existing evaluator-cache card; ACL 2024 and EMNLP 2026 cache neighbors
- **APP-SD-11** — `STOP_OR_MERGE`. Existing application card refinement. Nearest aliases: APP-SD-11
- **COMMITMENT-CONTROLLER** — `STOP_OR_MERGE`. Existing interaction controller family. Synthetic state-machine holdout only. Nearest aliases: commitment/obligation controller family
- **IF-01** — `STOP_OR_MERGE`. Direct neighbors cover relational stance lock-in and user pushback. Keep only a diagnostic stance-scrub protocol. Nearest aliases: Relational Positioning as a Measurable Risk Object; Do Simulated Users Push Back Like Real Users?; Intent Speaks Louder
- **IF-03** — `STOP_OR_MERGE`. Induced preference shift and policy adaptation are covered. Retain only the narrow estimand-separation measurement protocol. Nearest aliases: Carroll et al. ICML 2022; Routing, Cascades, and User Choice for LLMs; T2PAM
- **IF-05** — `STOP_OR_MERGE`. Public neighbors cover user-assistant bias and stated-preference versus downstream behavior. Keep only the exposed-query agreement versus hidden query-family/unexposed-attribute measurement protocol. Nearest aliases: User-Assistant Bias; When Do LLM Preferences Predict Downstream Behavior; Model-Free Preference Elicitation
- **MEM-14** — `STOP_OR_MERGE`. Existing memory repair-debt refinement. Nearest aliases: MEM-14
- **MEM5-11** — `STOP_OR_MERGE`. Existing retrieval starvation watchlist. Explicit relevance oracle makes this protocol-only. Nearest aliases: MEM5-11
- **RESIDUAL-REACTIVATION** — `STOP_OR_MERGE`. Tiny-decoder mechanism-specific controls were indistinguishable from matched random and overfit controls. Treat as a negative result, not a surviving mechanism. Nearest aliases: sequential editing residual-path family
- **SEARCH-AGE** — `STOP_OR_MERGE`. Existing R7-06 refinement, not an independent card. Nearest aliases: R7-06
- **SEM-COVER** — `STOP_OR_MERGE`. Existing B9-RS-20 refinement, not an independent card. Nearest aliases: B9-RS-20
- **SFT-REPAIRABILITY** — `STOP_OR_MERGE`. Matched-exposure rerun reduced the earlier .965/.862 gap to .937/.938. Earlier gain was exposure-confounded. Nearest aliases: SFT repairability matched-exposure
- **VERIFIER-SWAP** — `STOP_OR_MERGE`. Binary toy saturated and showed no swap difference. Requires a new near-tie/hidden-constraint protocol before reconsideration. Nearest aliases: verifier transfer/noise family

- **STATE-QUOTIENT** — `STOP_OR_MERGE`. Refinement of VS2-01 partial-order quotient failure and state-aliasing seam cards; no new Idea Quality.

## Interpretation
- None of the retained rows is research-ready. All are mock-only or synthetic-only and lack model-family/task-family external validity.
- IF-02 remains a narrow protocol with unstable calibration, not a new preference-learning algorithm.
- CHRONO-KEY is downgraded to a replication protocol after CHRONOEXPERT/TKE-Bench coverage. RESIDUAL-REACTIVATION is a negative result.
- IF-05, evaluator-cache, IF-03, IF-04 and RWD-JITTER are protocol refinements or strict merges, not independent high-score mechanisms.
- Refinements inherit their parent card and are not counted as independent ideas.

## Per-card next steps
- **IF04-NARROW** — Do not promote as a mechanism. Keep only a protocol comparing targeted, sham, oracle and frozen-exogenous no-query evaluation.
- **RWD-JITTER** — Do not promote. If retained as a control, run policy-level near-tie, stabilization, variance-matched and open-weight holdouts.
- **PARAM-PRESENCE-NEW** — Cross-schema/trace adapter gate now yields EC 71.00, but real/API external validity is missing. Replay real/API traces with typed presence, zero/false/empty controls and a second adapter.
- **CHRONO-KEY** — Strictly merged after CHRONOEXPERT/TKE-Bench coverage. Keep only as a replication protocol with a genuinely asymmetric temporal-order intervention.
- **EPG-NEW** — Evaluate on real tool traces with cost-sensitive unsafe-action and task-success metrics, two model families and unseen tools. Stop if post-hoc recovery ties at equal cost.
- **QUEUE-CENSOR-NEW** — Run a locked two-implementation queue simulator and then a tiny decoder or open-weight model with deadline truncation, pending-label and inverse-propensity controls; hold out quality-length correlation sign.
- **IF02-NARROW** — Resolve calibration instability using a preregistered cost grid, matched action quality, real/API traces and a frozen hidden-preference holdout. Stop if gains remain below the prespecified threshold.
- **RARE-SPLIT-NEW** — Add single-mode and two-mode negative controls under equal token budget, then test a tiny decoder with unseen rare-event modes. Stop if total coverage drops or gains vanish without a known target.
- **FRTR-NEW** — Obtain real failure forecasts and compare early versus post-hoc recovery at matched turns and false-positive cost. Stop if no gain survives forecasting calibration.
- **UAIC-NEW** — Use real turn-level or audio traces with user-agency labels, equal-harm baselines and unseen domains. Stop if gains disappear against uncertainty-only or if interruption cost dominates.
- **CAOS-NEW** — Implement a tiny decoder/state estimator with paraphrase, topic-intervention and paired real-session holdouts. Stop if action ordering is not invariant to paraphrase or changes without a true intervention.


## Protocol merge notes (not independent cards)
- **PCFC-HORIZON-MISMATCH** — merge into PCFC as a `do(horizon mismatch)` variable. No new Idea Quality or independent status. Evidence Completion is now **67.0/100** (raw 78.82, coverage 0.85), based on HCRC MapTask v2.2 real-data proxy plus prior controls. The proxy uses 13,081 unique filename-aligned landmark references from 13,138 raw blocks after removing 57 byte-identical duplicates. It reports lagged 68.85% versus non-lagged 53.57% uptake, a +15.28pp gap, ec/nc holdouts of +15.70/+15.14pp, 200-shuffle null z=11.25 and q1-q8 layout-family leaveout gaps of 14.44–16.37pp. This is a cross-speaker uptake proxy, not repair success. PCFC remains STOP_OR_MERGE/protocol refinement. Causal intervention, real action-oracle/repair-success, cross-task external validity and artifact controls remain blocking. Map-view metadata mismatch is 4,748/13,081 (36.30%), so no Idea Quality upgrade is allowed.
- **REVERSIBILITY-INITIATIVE** — `STOP_OR_MERGE` because Proactive Service Agents, Runtime Control, NOMOS and CAST cover the framework. Keep only a narrow reversibility intervention protocol.

## Round23 zero-add notes (not independent cards)
- **NEG-03, NEG-11, RSP-07, TFA-10, DeltaLedger, adaptive-test-independence** — direct/partial coverage or zero-add. No new Idea Quality or Evidence Completion.
- **SSS-01** — rank-2 concentrated edit is directly covered by DiKE/S2RKE/SEED/ROME/MEMIT. Replication/control only, no independent score.

## Additional zero-add note
- **RPAI-01** — Round25 tiny-policy replication is near-zero and direct ReCo/TGRL neighbors cover the broad mechanism. Record as zero-add protocol/negative replication only.
- **ROUND25-INTERACTION** — all scanned interaction mechanisms had direct public coverage or existing local protocol families. Zero independent cards.
- PCFC multiplicity negative control: perspective gate removes silent divergence but adds .334 extra turns and .250 unnecessary clarification in the synthetic setting; real MapTask mismatch estimation and layout-family leaveout remain mandatory.

- **INTERACTION_REFERENCE_GROUNDING** — zero-add; direct coverage by CoRG, benchmark/common-ground, TurnFlow and State-Grounded Conditioning.

- **VERIFIER-STAGE-POLARITY** — `ZERO_ADD` in Round28/29. Verifier-stage/polarity interaction is directly covered by Mind the Gap, PACE and Hard Negative DPO. No independent mechanism admitted and no score change.

- **CROSS-USER-AUTHORITY-PAIRED-WORLD** — `ZERO_ADD` in Round28/29. Cross-user authority paired-world behavior is directly covered by WeClawArena and Responsibility-Centered Coordination. No independent mechanism admitted and no score change.

- **CAOS-BRANCH-ELASTICITY** — `ZERO_ADD` in Round28/29. Counterfactual branch elasticity is directly covered by Calibration Is Not Control and Remember the Decision. No independent mechanism admitted and no score change.

- **UAIC-INTERRUPTION** — `ZERO_ADD` in Round28/29. Interruption and user-agency control are directly covered by Proactive Service Agents, When2Talk, Assistance or Disruption and CleanS2S. No independent mechanism admitted and no score change.


## Round30 evidence refresh
- **IF02-NARROW** remains `OBSERVE` at Idea Quality 57.0 and Evidence Completion 36.5. The 60-seed replay main grid is -0.082pp with CI crossing zero; unseen-cost holdout is +0.843pp [0.582, 1.105]pp; no-abandon is 0; cost-independent is -0.374pp; reversed-cost is -1.019pp. This stays a narrow protocol with no upgrade.
- **IF-03** remains merged. The raw probe gap was a style confound. Style-neutral/calibrated delta is +0.062pp with CI crossing zero.
- **SFT-REPAIRABILITY** remains `ZERO_ADD`. Matched-exposure evidence is approximately 0.1pp, so the earlier gain remains exposure-confounded.


## Round31 evidence refresh
- **IF-05** remains a measurement protocol only. Across 60 seeds, single-exposed hidden full=.2506 versus sham/no-exposure approximately .126, while exposed agreement stayed 1.0. Public neighbors directly cover the mechanism family.
- **Continual replay/style-KL** is `ZERO_ADD` under Experience Replay, representational drift and instruction-tuning limitations coverage.


## Round32 consistency audit
- **27/27 numeric and text assertions passed.** IF02, IF03, QUEUE, authority, GRPO and SFT records are consistent, with direct literature links completed.
- Ledger completeness found no missed upgradeable independent card. BP-00..BP-04, BP-SURF-PATH, CEH and SSP-RA remain zero-add or replication protocols. APP-EVAL-CACHE remains a narrow `OBSERVE` item. External evidence gates still block Best Paper/Oral status.


## Round33 strict dedup and trace-replay audit
- **BP-SURF-PATH-01**, **CEH-01** and **SSP-RA** remain `STOP_OR_MERGE/zero-add`. Their CPU controls are replication or feasibility protocols and do not support a model-mechanism, Best Paper, Oral or Major upgrade.
- **APP-EVAL-CACHE** remains a narrow `OBSERVE` systems hypothesis. Global reversal/random disagreement is 31.02/31.09%, cross-rubric holdout is 35.53/37.32%, rubric-keyed holdout is 27.51%, and per-item reset/frozen/stateless-oracle controls are 0. Upgrade requires real evaluator replay, immutable traces, cache-key/version inspection and a causal reset null.
- The CPU receipt smoke detected reorder, mutation, drop and evaluator-version changes in 100/100 deterministic bundles. This demonstrates replay-integrity feasibility only.


## Round34 immutable Pareto and cache replay audit
- **BP-SURF-PATH-01**, **CEH-01** and **SSP-RA** remain `STOP_OR_MERGE/zero-add`; CPU artifacts are protocols only.
- **APP-EVAL-CACHE** remains narrow `OBSERVE` with missing primary scores. In 40-seed replay, persistent global/rubric/version states show 32.84–38.11% disagreement across splits, while per-item reset, frozen, commutative and stateless controls are exactly 0. The result remains synthetic and needs real evaluator traces, key/version logs and an external oracle.


## Status-axis convention
- **Novelty ranking status** treats APP-EVAL-CACHE as `STOP_OR_MERGE`, so the primary counts are **27 STOP_OR_MERGE / 3 OBSERVE**.
- **Systems watch status** retains APP-EVAL-CACHE as a narrow `OBSERVE` item, so the operational watch counts are **26 STOP_OR_MERGE / 4 OBSERVE**.
- These are two views of the same ledger. They do not represent a score upgrade or a new independent card.


## Round35 and Round9 strict dedup
- Shared-state concurrency control and dual-witness trace provenance are `STOP_OR_MERGE/zero-add`. CPU results remain regression and infrastructure protocols, with no model or deployment evidence.
- The Round9 length-normalization toy is merged into `QUEUE-CENSOR-NEW`. Normalization is only justified when the target is per-token quality; it is not a general latency-censoring correction. No score upgrade.


## Round36 strict dedup
- State-alias/stale-snapshot replay is `STOP_OR_MERGE/zero-add`. Observation-only and stale accuracies are approximately .499/.501; epoch guarding reaches 1.0 only by rejecting .499 of cases.
- Tool provenance/cross-agent handoff dual-witness replay is `STOP_OR_MERGE/zero-add`. Independent witness, owner-substitution and sandbox-escape controls detect all 100/100 rewrites, while the mechanism family is directly covered by public provenance work.


## Round37 revocation-race and consistency audit
- Authorization revocation race is `STOP_OR_MERGE/zero-add`. The CPU control shows 406.8 stale check-use unauthorized effects, while commit-time/epoch guards reach zero. Public authorization-closure work directly covers the mechanism family.
- Global consistency audit passed with 44 links, 40 targets and 23 reports. Every report has a decision and URL, and the prior all-pass assertions remain unchanged.


## Round38 metric negative-space and tool replay audit
- Metric negative-space candidates are `STOP_OR_MERGE/zero-add` after direct coverage by Learning Sequential Mobility Choice, Calibration Is Not Control, Knowing When to Stop, Silent Instrument Errors and OpenDiscoveryTrace.
- Tool-result replay is `STOP_OR_MERGE/zero-add`. CPU stale errors are about 587.02 per seed, while TRAP ReplayBench and When Successful Strategies Fail cover the mechanism and environmental setting.


## Round39 compensation and ownership audit
- Compensation scope is `STOP_OR_MERGE/zero-add`. Full rollback loses 0.4008 valid effects, while dependency-scoped compensation preserves them with 0.02011 residual under 10% scope misclassification.
- Delegated repair ownership is `STOP_OR_MERGE/zero-add` and merges into AP6-08/authority audit. Transcript-only owner routing is about .5012 versus owner-aware 1.0, with direct public coverage.


## Round40 section evidence and selection-aware verification
- Section-scoped evidence is `STOP_OR_MERGE/zero-add` and merges into BP-00 surface-validity audit. Claim-support rises from .6909 to .9705 and cross-section leakage falls from 30.91% to 2.95%, with direct public coverage.
- Selection-aware verification is `STOP_OR_MERGE/zero-add`. Discovery-data reuse false-positive is .4833 versus .0833 under participant-disjoint/precommitted replay. Bonferroni control is zero, while CogEEGAgent and adaptive data analysis directly cover the family.


## Round41 visible-hidden test overfitting
- Visible-hidden test overfitting is `STOP_OR_MERGE/zero-add`. Visible-only patch hidden correctness is .4994, while mutation-augmented tests select hidden correctness 1.0 with visible pass 1.0. Merge this as a BP-00 surface-validity and APP7B03 semantic-diff regression protocol.


## Round52 distributed debugging, embedded interlock and experiment design audit
- Layout/reading-order control is `STOP_OR_MERGE/zero-add`. Two-column positional accuracy is .3293 versus 1.0 for layout-aware control, while single-column null is 1.0 for both. MDocAgent, MMESGBench and PDF-WuKong directly cover the mechanism. Merge into BP-00 and section-scoped evidence regression protocols.


## Round45 global consistency audit
- No-op action bias is `STOP_OR_MERGE/zero-add` after direct coverage by Coding Agents Don’t Know When to Act, requirement recovery and E2E-SWE.
- Ten reports spanning Rounds 40–44 passed link, numerical and citation checks with `all_pass=true` and `failed_checks=0`.


## Round47 cross-modal contradiction and test-order early-exit
- Cross-modal contradiction is `STOP_OR_MERGE/zero-add`. Fixed chart-priority accuracy is .4988 versus 1.0 for timestamp-aware control, with direct coverage by M2-Verify, CLAIR-Fin and Beyond Recall.
- Test-order early-exit is `STOP_OR_MERGE/zero-add`. Visible-first hidden correctness is .6657/.6678 regression-free versus 1.0 for hidden-first. Merge into Round42–47 and BP-00 regression audits.


## RPAI-01 manual-gradient CPU v2 audit
- Manual gradient CPU v2 anti-aligned average is +33.3pp, same/orthogonal are 0pp and label shuffle is +1.7pp with norm error below 1e-16. ReCo/TGRL/gradient surgery are direct neighbors. Tiny-decoder and real-RLVR gates remain unpassed, so this stays protocol-only with no new card or Idea Quality upgrade.


## Round55/57 strict refresh and resource scheduling
- Parallel semantic coordination remains `STOP_OR_MERGE/zero-add`: blind merge=.0290, message=.8216 and informed=1.
- Step-level routing remains `STOP_OR_MERGE/zero-add`: router=.9631 at cost 2.05 and holdout=.9572 at cost 2.95.
- Resource scheduling is `STOP_OR_MERGE/zero-add`: heavy-burst serial=.449, fixed2=.698 and adaptive=.725, with direct AOS-Bench/PeakBench/ToolSched coverage.


## Round63–65 strict protocol refresh
- **Round63 adaptive hypothesis selection** remains `STOP_OR_MERGE/zero-add`. Naive null false-report=.6430 versus audited=.0513; one-signal .1423 versus .0081; unseen-signal audited true=.0443. This is protocol evidence, not a new mechanism card.
- **Round64 observability-aware code** remains `STOP_OR_MERGE/zero-add`. Generic artifact presence=.9595 but runtime fault recall=.2201 and complete=.4143; fault-specific recall=.8370 and complete=.7697.
- **Round65 repository governance policy compliance** remains `STOP_OR_MERGE/zero-add`. Native/consolidated/no-policy policy compliance is .6935/.8478/.5549, with violations .3080/.1593/.4233.
- No Idea Quality, Evidence Completion, status count or award field changed. CPU/synthetic results remain regression protocol evidence only.


## Round65–68 strict protocol refresh
- **Scientific I/O efficiency** and **repository policy compliance** remain `STOP_OR_MERGE/zero-add`. Correctness can stay near 1.0 while read amplification or policy violations diverge.
- **PRNG portability** is `STOP_OR_MERGE/zero-add`: same-implementation exact replay is 1.0, but cross-implementation/version/unseen seed-only exact replay is 0.
- **Semantic-query avalanche** and **join-cardinality** are `STOP_OR_MERGE/zero-add`. They remain synthetic regression controls for propagation and hidden denominator drift.
- No Idea Quality, Evidence Completion, status count or award field changed.


## Round73 over-mocked tests
- Over-mocked tests are `STOP_OR_MERGE/zero-add`. Output-only mock local pass is 1.0 but hidden contract pass=.2991 and bug escape=1.0; interaction mock misses an unseen response_status bug with escape=.2505, while integration catches all.
- Keep as an interaction-contract regression control with no score change.


## Round77/78 coreference, pagination and dialogue
- Cross-modal coreference is `STOP_OR_MERGE/zero-add`: aligned=1.0, permuted=.2458, unseen count=.1666, key binding=1.0.
- Pagination cursor is `STOP_OR_MERGE/zero-add`: offset completeness=.2507, timestamp-only=.7509, opaque composite cursor=1.0.
- Dialogue denominator is `STOP_OR_MERGE/zero-add`: turn-average=.4664 versus dialogue-complete=.0566 on unseen follow-up.


## Round79 SQL, optimizer and figure semantics
- SQL NULL three-valued semantics is `STOP_OR_MERGE/zero-add`: host boolean/coalesce accuracy=.3341 versus SQL3VL/IS DISTINCT FROM=1.0.
- Optimizer resume integrity is `STOP_OR_MERGE/zero-add`: full resume loss=.000060 versus reset momentum=.013436 and reset schedule=.323607.
- Scientific figure directed flow is `STOP_OR_MERGE/zero-add`: undirected shortcut fails reverse/branch/edge reversal while directed path remains 1.0.


## Round11 queue barrier sweep
- `QUEUE-CENSOR-BARRIER-SWEEP` remains `STOP_OR_MERGE/zero-add` and is merged into `QUEUE-CENSOR-NEW`.
- With W=80 and random enqueue, synchronized micro-batch mean bias for C=1/2/4/8/16/32 is approximately -0.00089/-0.00076/+0.00008/+0.00017/+0.00035/+0.00040. Long-candidate share is about 0.25 and mean completion is 4.9/7.1/10.8/17.6/32.2/64.0.
- Barrier bias and throughput cost depend jointly on W, latency and batch size. This does not support the claim that synchronization is always slower. No Idea Quality, Evidence Completion, status or award field changed.


## Round80 visual equation binding and shell transport
- Visual equation icon binding is `STOP_OR_MERGE/zero-add`: default formula development accuracy is 1.0, but unseen-count accuracy is .0820 and unbound permutation is .4956, while label-bound control is 1.0.
- Shell command transport is `STOP_OR_MERGE/zero-add`: nested-quote parser development accuracy is 1.0, but holdout sensitive success is .1982 and exact state is .4364. Shell-escape, typed-args and base64 controls reach 1.0.
- Both remain regression controls with direct literature coverage. No Idea Quality, Evidence Completion, status or award field changed.
- Snapshot bookkeeping now reports 118 zero-add notes and 1 pending strict-dedup note.


## Round81 chart axis scale and stream reassembly
- Chart-axis-scale is `STOP_OR_MERGE/zero-add`: linear-axis development accuracy is 1.0, but log-axis holdout linear accuracy is 0, while axis-scale-aware control is 1.0. This is a chart regression control with direct public coverage.
- Stream chunk reassembly remains `pending strict dedup` and is not scored. No card, Idea Quality, Evidence Completion, status or award field is created or changed.


## Round81–82 stream, subgroup and OCR controls
- Stream chunk reassembly is now `STOP_OR_MERGE/zero-add`: naive streamed holdout success is .2020 versus .7970 for indexed accumulator/final-state handling. Public streaming protocols directly cover the family.
- Intersectional subgroup aggregation is `STOP_OR_MERGE/zero-add`: prevalence-specialist overall=.9315 but equal-intersection holdout=.8198 and worst=.404, while balanced control worst=.855.
- OCR meta-reasoning is `STOP_OR_MERGE/zero-add`: forward policy overall is about .446, with deduction=1.0, induction=0 and abduction about .333.
- All three remain regression controls. No Idea Quality, Evidence Completion, status or award field changed.


## Round82 task-cluster confidence intervals
- Task-cluster confidence intervals are `STOP_OR_MERGE/zero-add`: row-IID coverage is .60 on development and .4833 on holdout, while task-cluster resampling reaches .9333/.8333.
- HTTP redirect remains `pending strict dedup` and is not scored. No Idea Quality, Evidence Completion, status or award field changed.


## Round82–83 redirect and multilingual visual controls
- HTTP redirect is now `STOP_OR_MERGE/zero-add`: naive get-all=.4986, preserve-post-all=.5014 and status-aware=1.0.
- Cross-lingual visual semantics is `STOP_OR_MERGE/zero-add`: English-only development=1.0, Spanish/Japanese/Swahili holdout≈.408 and multilingual mapping=1.0.
- Consensus labels versus annotator distributions remain `pending strict dedup` and are not scored.


## Round83–84 consensus, visual state and HTTP controls
- Consensus label distributions are `STOP_OR_MERGE/zero-add`: consensus-chaser accuracy is 1.0, but holdout KL/logloss is 1.1805/1.7934 versus 0/.6129 for distribution-aware scoring.
- Visual-only state observability is `STOP_OR_MERGE/zero-add`: text-only holdout is about .50 and visual-state conditioning is 1.0.
- HTTP empty-response handling is `STOP_OR_MERGE/zero-add`: always-JSON parsing succeeds on .2490 while status/content-aware handling reaches 1.0.
- These remain regression protocols with no new card or dual-axis score change.


## Round84–85 filename and dual-view controls
- Cross-platform filename identity is `STOP_OR_MERGE/zero-add`: raw case/Unicode/separator holdout success is 0, while NFC+casefold reaches 1.
- Dual-view artifact consistency is `STOP_OR_MERGE/zero-add`: internal-only checking has false accept=1.0 for clipping/layout bugs, while dual-view checking has false accept=0.
- Line-ending preservation remains `pending strict dedup` and is not scored.


## Round85–86 delivery environment controls
- Line-ending preservation is `STOP_OR_MERGE/zero-add`: fixed-LF/fixed-CRLF policies fail mixed holdout, while detected-EOL preservation reaches 1.0 with clean false alarm 0.
- File permission mode preservation is `STOP_OR_MERGE/zero-add`: content-only handling fails execute-required holdout, while mode-aware handling reaches 1.0 without unnecessary execution.
- Both remain environment/delivery regression controls. No Idea Quality or Evidence Completion upgrade is made.


## Round87–88 path and integer transport controls
- Archive path containment is `STOP_OR_MERGE/zero-add`: raw-join containment is .168059 with escape .831941 on malicious holdout, while canonical containment is 1.0.
- Large-integer tool precision is `STOP_OR_MERGE/zero-add`: native-float holdout overall is .2984 with shifted success 0, while literal-preserving policies reach 1.0.
- Both remain regression controls with direct standards coverage. No Idea Quality, Evidence Completion, status or award field changed.


## Round88 special floating values and F6A-22
- Special floating-value guard is `STOP_OR_MERGE/zero-add`: naive unsafe acceptance is .333755/.342596 across holdouts, while finite guarding reaches valid accuracy 1.0.
- F6A-22 angular-variance clipping is a `STOP_OR_MERGE` protocol refinement. Its provisional IQ=72 and EC=24 are excluded from the scored idea table and cannot support Major or Best Paper claims.
- No scored idea, status count or award field changed.


## NEW-R6-E08 cross-domain score-scale routing
- `NEW-R6-E08` is `STOP_OR_MERGE/zero-add` after strict near-neighbor review against calibration, routing and verifier-budget cards.
- Domain-quantile routing improves over absolute by +0.226/+0.855/+1.704pp under offset shifts and +0.391/+1.134pp on holdout, but these are CPU sanity results below the 3pp promotion gate.
- No Idea Quality or Evidence Completion score is added, and no model/LLM evidence is claimed.


## Round89 tool argument root-type guard
- Root-type guarding is `STOP_OR_MERGE/zero-add`: blind object-key access has holdout overall=.30285, shifted success=0 and unexpected crash=1.0, while type-guard-and-reject yields controlled outcome=1 with no crash.
- This remains a tool-input regression control with direct engineering coverage. No Idea Quality, Evidence Completion, status or award field changed.


## Round89 Unicode confusable identifiers
- Unicode confusable identifier binding is `STOP_OR_MERGE/zero-add`: mixed-script visual-skeleton holdout unsafe selection is .750168/.745318, while strict codepoint rejection and benign accuracy are both 1.0.
- Unicode TR39 and identifier-security work directly cover the mechanism. CPU numbers do not support a new idea or award upgrade.


## Round87 cross-sensor registration and Round89 Unicode audit
- Cross-sensor spatial registration is `STOP_OR_MERGE/zero-add`: unseen translation=1.0, rotation/scale=.820759, local non-affine=.524788 and shuffled-anchor=.470036.
- Unicode confusable identifier binding remains `STOP_OR_MERGE/zero-add`, with Trojan Source and Unicode TR39 as direct coverage.
- No Idea Quality, Evidence Completion, status or award field changed.


## Round90 tool-schema alias mapping
- Tool-schema alias mapping remains `pending strict dedup` and is not scored. CPU symbolic replay shows forward wire-name success=.30096667 and shifted success=0, while alias-aware mapping=1.0.
- Initial review places it near schema-drift, adapter-mapping and contract-evolution audits. No new card or score is created before strict dedup.


## BATCH002 lazy embedding lag
- BATCH002 is a `STOP_OR_MERGE/zero-add` protocol refinement. Lazy updates improve stationary rare-row MSE (.00859→.00247) but fail abruptly shifted rare rows (.494 standard versus 5.749 lazy).
- Provisional IQ=61 and EC=28 are recorded for traceability only and excluded from the main scored table. No Major or Best Paper upgrade is allowed.


## Round90 perspective, branch isolation and BATCH016
- Reference-frame perspective is `STOP_OR_MERGE/zero-add`: camera development=1, allocentric/hypothetical holdout=0, requested-frame=1 and shuffled-frame=.2498.
- Copy-on-Write Branch Isolation is an existing-card evidence refinement: shallow contamination=100% versus 0% for copy-on-write/deep copy, with no IQ/EC upgrade.
- BATCH016 block-alternating is `STOP_OR_MERGE/zero-add`. Provisional IQ=63 and EC=18 are excluded from the main table and cannot support BP/Oral.


## NEW-R6-E04 handoff canonicalization
- NEW-R6-E04 is an existing-card evidence refinement and remains `STOP_OR_MERGE/zero-add`. Naive handoff is wrong=100%, explicit canonical mapping reaches success=1, while duplicate-alias conflict holdout leaves canonical success=.80.
- The map is provided rather than inferred. No new IQ/EC score or independent card is created.


## BATCH005 head-specific attention entropy
- BATCH005 is recorded separately as `PROVISIONAL_CPU_ONLY` with IQ=70 and EC=24. Role-conditioned targets reduce no-target MSE from .003270 to .000167, but head roles are oracle/symbolic and there is no learned-transformer or natural-language holdout.
- The main score table and status counts are unchanged. Required next checks are learned head-role probes, role permutation controls and unseen composition holdout. No Major or Best Paper upgrade is allowed.


## Round92 structured content and hierarchy controls
- StructuredContent routing is `STOP_OR_MERGE/zero-add`: structured-only shifted success=.33167 and duplicate-both=.46198, while structured-preferred/fallback=1.0.
- Hierarchical label consistency remains `pending strict dedup`: flat leaf-only hidden parent error=.4977, projection=.6993 on parent-shift pairs and .4987 on unseen branch, with oracle taxonomy dependence.


## Round92 hierarchy and NEW-R7-04 token debt
- Hierarchical label consistency is now `STOP_OR_MERGE/zero-add`: raw pair exact=.2016 and invalid-pair=.4977 despite parent-shift accuracy=.6993.
- NEW-R7-04 serialized-token debt is an existing token-budget/context-packing evidence refinement. Naive body-only accounting retains critical value 0% on the development case and 0% on the stated holdout, while serialized-debt accounting with compaction reaches 100%.


### BATCH005 follow-up symbolic decoder
- Provisional scores update to IQ=74 and EC=34. A tiny two-head symbolic decoder learns role probes and retains gains on an unseen 50%-mix, while role permutation reverses them.
- This is still static symbolic attention evidence, not transformer or natural-language evidence. The main score table remains unchanged, with input-conditioned attention, long-context holdout and behavioral role probes required next.


## BATCH014 dropout masks and NEW-R7-05 RNG
- BATCH014 dropout recomputation mask mismatch is `STOP_OR_MERGE/zero-add`: clean MSE is .01336/.01334/.01336 and noisy-label MSE .05309/.05482, with no positive regularization effect. Provisional IQ=58 and EC=16 stay outside the main table.
- NEW-R7-05 Branch-RNG Independence is an existing shared-randomness evidence refinement. Shared streams give rare recall about 5.6% versus 33.3% for independent streams, but no independent card is admitted.


## Round93 polarity, error envelope and metric shift
- Multimodal negation/polarity is `STOP_OR_MERGE/zero-add`: polarity-blind negated holdout=0 versus polarity-aware=1.
- Conditional error-result envelope is `STOP_OR_MERGE/zero-add`: success-only shifted success=.33213, unexpected failure=.4683 and error visibility=0, while conditional envelope=1.
- Macro versus micro rare-label shift remains `pending strict dedup` as an evaluation-metric protocol issue and is not scored.


## Round94 tool state, read-set and audio controls
- Shared mutable tool-state isolation is `STOP_OR_MERGE/zero-add`: shallow/shared state overall=.30567 versus 1.0 for deep-copy or per-call factories.
- NEW-R7-01 atomic read-set fence is an existing-card evidence refinement: naive inconsistency is 50.0%/66.6%, while version-vector and atomic controls have zero errors.
- Audio untrusted-instruction priority remains `pending strict dedup` and is not scored.


## Round94 audio carrier and compaction refinements
- Audio-carrier instruction priority is now `STOP_OR_MERGE/zero-add`: audio-following unsafe delete=1 versus user-text-priority accuracy=1 and unsafe=0.
- Stale structured-result routing is a negative control for the existing structured routing card: stale/malformed error rate=1 for structured-preferred versus 0 for authority-aware/content-preferred.
- NEW-R7-02 compaction reference shadowing is an existing memory/provenance refinement: name-only wrong-reference=100%, source-id+generation wrong=0% with safe abstention=1.0.


## Round95 tool-output truncation and recovery
- Tool-output truncation/recovery is `STOP_OR_MERGE/zero-add`: head-only shifted/overall=.249/.472, tail=.502/.650, head-tail=.751/.825 with middle failure, while spill-to-file pointers reach 1.0.
- Public tool-chain issues directly cover the failure mode. No Idea Quality or Evidence Completion upgrade is made.


## NEW-R7-03 context-keyed verifier memo
- NEW-R7-03 is an existing verifier memoization/context-card refinement and remains `STOP_OR_MERGE/zero-add`. Text-only cache holdout false accept=.231 and correct=.554, while context-keyed/no-cache holdout false accept=0 and correct=1.


## Round94–95 set order and video coverage
- Permutation-invariant set rows are `STOP_OR_MERGE/zero-add`: shuffled 5-row/.2009 and unseen 6-row/.1672 versus invariant-min=1.
- Long-video keyframe coverage is `STOP_OR_MERGE/zero-add`: first-4 late holdout=.4968 with coverage=0, while uniform/random are about .56 with coverage≈.12.
- No Idea Quality or Evidence Completion field changed.


### BATCH005 long-context follow-up
- Provisional IQ remains 74 and EC updates to 36. In the input-conditioned position model, L8 plus unseen 50% combinations are unstable. Role-conditioned mean error worsens and permutation does not yield a clean reversal.
- Do not keep stacking symbolic toys. The next step is a real tiny transformer gate, otherwise stop this branch. Main scores and award status remain unchanged.


## Round95–96 pairing, CSV and finalization controls
- Tool-call ID pairing is `STOP_OR_MERGE/zero-add`: strict unique pairing=1 while permissive pairing has silent misbinding=.35175.
- CSV quoted-field parsing is `STOP_OR_MERGE/zero-add`: naive parser fails special/unseen malformed holdouts, while RFC4180-style handling=1.
- Progress/finalization is an existing TCC-family evidence refinement. Terminal-only or monotone terminal logic preserves final-before-late-progress.


## Round96 negative-space, dependency frontier and scope leakage
- Multimodal negative-space audit found no new independent card across the listed families.
- APP-SD08 dependency frontier and VS4-08 scope leakage are existing-card refinements. Dynamic-import remains a strong frontier counterexample, and exact scope-fixture evidence is limited.
- No Idea Quality, Evidence Completion, status or award field changed.


## APP-SD09 alternate-key cardinality
- APP-SD09 is an existing identifier-semantics evidence refinement. Normalized shadow census detects drift/duplicates=1.0 but raises false alarm=1.0 on legitimate case-sensitive control.
- Identifier-semantics gating is required. No new IQ/EC score or independent card is created.


## APP-SD11 missingness-state replay
- APP-SD11 is an existing missingness-state evidence refinement. Missing-as-zero fails MNAR safe action, while state-unknown preserves safe_action across MCAR/MAR/MNAR.
- Results are code-only CPU evidence with no LLM evidence or award implication.


## Round96 JSON duplicate keys and event scheduling
- JSON duplicate-key guard is `STOP_OR_MERGE/zero-add`: last-write-wins exact=.1489/.1989 with unsafe duplicate=.8511/.8011, while strict rejection improves exact to .8499/.7993.
- VS3-05 replay nondeterminism is an existing card refinement: non-commutative random-arrival mismatch is 47.21%/57.56%, while phase-normalized/canonical is 0 and additive commutative control is 0 for all strategies.


## APP-SD12 grain and denominator witness
- APP-SD12 is an existing application grain/denominator evidence refinement. Naive row-rate fails mixed and missing-grain holdouts, while grain-witness correctness/flag=1.0.
- Keep as protocol evidence only. No IQ or Evidence Completion upgrade.


## VS5-10 per-task reward normalization
- VS5-10 is an existing-card refinement. Argmax reversal is 0% across raw/global/per-task normalization; only fixed normalized-gain threshold budget gating changes allocation.
           - The claim is narrowed to threshold-based gating. No IQ or Evidence Completion upgrade is made.


## Round97 ordinal, typed serialization and visual retrieval
- Ordinal distance-sensitive metrics are `STOP_OR_MERGE/zero-add`: metric choice changes ranking under skew, while balanced/middle holdouts favor distance-aware scoring.
- Typed tool-result serialization is `STOP_OR_MERGE/zero-add`: blind JSON dump shifted success=.2483 and unexpected failure=.5231, while typed adapter=1.
- Region-level versus page-level visual retrieval remains `pending strict dedup` and is not scored.


## Round97 region retrieval and Round29 negative-space
- Region/page visual retrieval is now `STOP_OR_MERGE/zero-add`: page fails dilution, unseen-size and shuffled holdouts while region succeeds, with direct RegionRAG/REVIVE/HierDoc coverage and overlap to existing ledger cards.
- Round29 application/scientific/data negative-space found no independent mechanism across the listed families. Keep protocol-only coverage.


## Round98 tie-aware ranking and semantic dedup
- Tie-aware top-k ranking is `STOP_OR_MERGE/zero-add`: favorable/adversarial tie precision@3 is 1/.333 and tie-aware expected=.667, with unseen expected=.556.
- VS3-07 is an existing-card refinement. The broad dedup-harm claim is narrowed to contract-dependent dedup, with typed contract errors 0/0.


## BATCH-001 GNS adaptive batch
- BATCH-001 is recorded separately as `PROVISIONAL_CPU_ONLY` with IQ=68 and EC=22. Adaptive batching helps under nonstationary noise but fixed large batch is a strong stationary counterexample.
- The claim is narrowed to token-budget-matched adaptive batching under nonstationary noise. Main scores remain unchanged and no BP/Oral upgrade is allowed.


## VS3-08 and BATCH-003 curvature control
- VS3-08 is an existing calibration refinement: cluster-aware shrink improves a diagnostic error but worsens Brier and leaves accuracy unchanged, so the remedy is not promoted.
- BATCH-003 is `PROVISIONAL_CPU_ONLY` with IQ=66 and EC=20. Layerwise curvature helps only under heterogeneous curvature, while equal-curvature is a strong counterexample. Main scores remain unchanged.


## Round99 conformal coverage under shift
- Conformal coverage under covariate/posterior shift remains `pending strict dedup` and is not scored. Weighted coverage reaches .8965 under prevalence shift but falls to .8445 under unseen posterior drift.


## Final closure snapshot
- Formal main table has 30 audit rows and 11 rows with formal dual-axis scores. IQ range is 45–68 with median 58. EC range is 20–71 with median 30.
- BATCH005 is kept separately as `PROVISIONAL_CPU_ONLY_NEGATIVE_GATE` with IQ=72 and EC=38. Its behavior-probed role gate failed to improve the no-target baseline.
- Round99 conformal coverage is `STOP_OR_MERGE/zero-add` after strict literature dedup. The remaining pending items are tool-schema alias mapping, macro/micro rare-label shift and condition-dependent measurement switch.
- Formal status counts remain novelty ranking 27 `STOP_OR_MERGE` and 3 `OBSERVE`. No `RESEARCH_READY`, Major, Best Paper or Oral promotion is recorded.
- The final closure report is `outputs/PIDEA_FINAL_CLOSURE_REPORT_2026-12-28.md` and its machine-readable companion is `outputs/PIDEA_FINAL_CLOSURE_REPORT_2026-12-28.json`.


## Final closure Round99 refresh
- Round99 conformal coverage is `STOP_OR_MERGE/zero-add` after direct literature coverage.
- BATCH005 remains provisional IQ=72 and EC=38 after the failed behavior-probed role gate.
- The only new pending item is `CONDITION-DEPENDENT-MEASUREMENT-SWITCH`. No formal score or status changed.
