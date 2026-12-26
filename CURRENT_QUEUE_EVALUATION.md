# Current LLM idea queue evaluation

This report applies P-Idea v0.2 to 14 directions found in the current workspace. Scores are provisional under the evidence cards and are not paper acceptance probabilities. The ranking is a triage aid.

## Why this is better than novelty-only

- Evidence grounding keeps an evidence string or locator for each rated dimension.
- Missing evidence is distinct from an observed zero and lowers coverage.
- Mechanism, falsifiability, negative controls, independent holdout, external validity, strong baselines, artifact controls, and reproducibility are separate gates.
- High innovation cannot compensate for missing causal evidence. Oral/Best-Paper status requires every hard gate and the full breadth conditions.
- Reviewer ranges, normalized weight sensitivity, A/B and B/A pairwise records, and stage updates remain auditable.

## Diagnostic ranking

| rank | direction | N0 | IdeaScore | raw | coverage | status | group |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | `contamination_matched_gain_controls` | 7/10 | 72.50 | 72.50 | 1.00 | `RESEARCH_READY` | contamination audit |
| 2 | `verifier_budget` | 8/10 | 68.00 | 68.00 | 1.00 | `OBSERVE` | verification and test-time compute |
| 3 | `source_arbitration` | 7/10 | 66.50 | 66.50 | 1.00 | `OBSERVE` | memory/source provenance |
| 4 | `internal_mechanism_identifiability` | 8/10 | 55.00 | 55.00 | 1.00 | `OBSERVE` | mechanism identifiability |
| 5 | `serialization_format_interface` | 5/10 | 46.50 | 46.50 | 1.00 | `STOP_OR_MERGE` | evaluation interface |
| 6 | `refusal_cross_lingual_asymmetry` | 5/10 | 34.50 | 38.33 | 0.90 | `STOP_OR_MERGE` | safety behavior |
| 7 | `multilingual_confidence_hidden_state` | 4/10 | 28.00 | 31.11 | 0.90 | `STOP_OR_MERGE` | cross-lingual confidence |
| 8 | `transfer_neuron_causal_bridge` | 7/10 | 20.50 | 68.33 | 0.30 | `STOP_OR_MERGE` | mechanism identifiability |
| 9 | `entity_attribute_binding_loop` | 7/10 | 20.50 | 68.33 | 0.30 | `STOP_OR_MERGE` | mechanism identifiability |
| 10 | `shared_visual_evidence_subspace` | 7/10 | 19.50 | 65.00 | 0.30 | `STOP_OR_MERGE` | cross-modal mechanism |
| 11 | `cross_modal_task_vector_invariance` | 6/10 | 17.00 | 56.67 | 0.30 | `STOP_OR_MERGE` | cross-modal mechanism |
| 12 | `data_order_lag_response_matrix` | 6/10 | 17.00 | 56.67 | 0.30 | `STOP_OR_MERGE` | sequential sensitivity / memory updates |
| 13 | `language_reasoning_routing_collapse` | 5/10 | 16.50 | 55.00 | 0.30 | `STOP_OR_MERGE` | cross-lingual reasoning |
| 14 | `cot_cross_language_causal_faithfulness` | 5/10 | 16.50 | 55.00 | 0.30 | `STOP_OR_MERGE` | reasoning faithfulness |

`contamination_matched_gain_controls` is the only direction currently marked `RESEARCH_READY`. `internal_mechanism_identifiability`, `source_arbitration`, and `verifier_budget` are `OBSERVE`. No direction is `ORAL_BP_CANDIDATE`.

## Direction details

### 1. Matched-gain controls for contamination identifiability (`contamination_matched_gain_controls`)

- Claim: Matched-gain counterfactual controls make contamination audits more identifiable than raw benchmark gains.
- Result: N0=7/10, IdeaScore=72.50, raw=72.50, coverage=1.00, status=`RESEARCH_READY`.
- Decision: continue pilot. ordinary-innovation evidence-mature; still lacks broad external validity 
- Next minimum validation: Add a second detector family, cross-language and time holdouts, and direct ConStat/CLEAN-EVAL baselines.
 - Dimension evidence:
   - `mechanism` = 3/5; BoolQ matched-gain DID=0.066
   - `falsifiability` = 4/5; held-out raw sequence and field-reorder controls
   - `evidence_readiness` = 4/5; GPT-2 and Contam-Small, BoolQ and OpenBookQA
   - `breadth` = 3/5; two benchmarks, but second detector family and time holdout are missing
   - `baseline_separation` = 4/5; matched-gain comparison against raw-score audit
   - `feasibility` = 5/5; auditable CPU pilot
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=pass, causal_intervention=pass, falsifiability=pass, negative_control=pass, independent_holdout=partial, cross_task_external_validity=partial, strong_baseline=partial, artifact_controls=partial, reproducibility=pass

### 2. Verifier budget and candidate-diversity allocation (`verifier_budget`)

- Claim: Under a fixed total budget, correlated verifier errors can make more candidates reduce holdout accuracy after an intermediate optimum.
- Result: N0=8/10, IdeaScore=68.00, raw=68.00, coverage=1.00, status=`OBSERVE`.
- Decision: continue real-model pilot. toy pilot shows an inverted-U and coverage/accuracy divergence, but is not an LM result 
- Next minimum validation: Keep total budget fixed and test N=1/2/4/8 with controlled sampling, unseen traps, verifier-correlation estimates, and strong baselines.
 - Dimension evidence:
   - `mechanism` = 4/5; fixed-budget toy intervention varies candidate count, diversity and verifier correlation
   - `falsifiability` = 4/5; inverted-U and unseen-trap stop conditions are explicit
   - `evidence_readiness` = 2/5; CPU simulation plus four API sanity calls, no real sampling control
   - `breadth` = 2/5; math/code/logic/chart toy traces; no real-model cross-task result
   - `baseline_separation` = 3/5; N=1/2/4/8 and rho/diversity factorial baseline
   - `feasibility` = 4/5; next real-model pilot is API/CPU feasible
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=pass, causal_intervention=pass, falsifiability=pass, negative_control=partial, independent_holdout=partial, cross_task_external_validity=unknown, strong_baseline=partial, artifact_controls=partial, reproducibility=pass

### 3. Source arbitration under parametric, retrieved, tool and episodic conflict (`source_arbitration`)

- Claim: When sources disagree, a model should resolve conflicts using time and reliability without confusing prompt compliance with memory causality.
- Result: N0=7/10, IdeaScore=66.50, raw=66.50, coverage=1.00, status=`OBSERVE`.
- Decision: observe, causal pilot only. independent from contamination measurement 
- Next minimum validation: Use parameter/context-null 2x2, local weight intervention, randomized dates/reliability, irrelevant-document and source-order controls.
 - Dimension evidence:
   - `mechanism` = 3/5; 100-item nonce-source pilot shows behavior-level arbitration but no weight intervention
   - `falsifiability` = 3/5; 2x2 context/weight-null follow-up is specified
   - `evidence_readiness` = 4/5; 100/100 parseable batch pilot with seen/holdout entities
   - `breadth` = 3/5; old/RAG/tool/episodic/tri-source conditions
   - `baseline_separation` = 3/5; answer-only versus strict JSON and source conditions
   - `feasibility` = 4/5; API pilot and local intervention plan
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=partial, independent_holdout=partial, cross_task_external_validity=unknown, strong_baseline=partial, artifact_controls=partial, reproducibility=pass

### 4. Internal mechanism identifiability under function-equivalent circuits (`internal_mechanism_identifiability`)

- Claim: Function-equivalent internal circuits can produce different causal-editing conclusions, so mechanism claims require an identifiability test.
- Result: N0=8/10, IdeaScore=55.00, raw=55.00, coverage=1.00, status=`OBSERVE`.
- Decision: observe and build runtime. high innovation but mechanism evidence is not established 
- Next minimum validation: Run function-equivalent circuit transforms, causal edits, negative controls, two model families, two task families, and a third independent dimension.
 - Dimension evidence:
   - `mechanism` = 4/5; function-equivalent and causal-tracing mismatch are explicit mechanisms
   - `falsifiability` = 3/5; counterexample and editing protocol are specified
   - `evidence_readiness` = 1/5; runtime and model extraction are not yet available
   - `breadth` = 1/5; no cross-model holdout yet
   - `baseline_separation` = 1/5; editing and probe baselines are planned only
   - `feasibility` = 3/5; tiny-model CPU route is plausible
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=partial, causal_intervention=partial, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=unknown

### 5. Serialization and format interface sensitivity (`serialization_format_interface`)

- Claim: Semantically equivalent serialization formats change model decisions after token and parser controls.
- Result: N0=5/10, IdeaScore=46.50, raw=46.50, coverage=1.00, status=`STOP_OR_MERGE`.
- Decision: stop model-specific claim. keep pilot as a negative control and merge reporting with format-sensitivity work 
- Next minimum validation: Replicate with an instruction-tuned second family or controlled API before revisiting the tiny-GPT2 null result.
 - Dimension evidence:
   - `mechanism` = 1/5; tiny-GPT2 shows no rounded cross-format effect
   - `falsifiability` = 3/5; 8 formats, exact 160-token control, schema/content holdouts
   - `evidence_readiness` = 3/5; 30 items per domain across MCQ/refusal/tool
   - `breadth` = 2/5; three domains but one small model family
   - `baseline_separation` = 2/5; plain/Markdown/JSON/YAML/XML/function/RPC comparison
   - `feasibility` = 4/5; CPU pilot completed
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=fail, causal_intervention=partial, falsifiability=pass, negative_control=pass, independent_holdout=partial, cross_task_external_validity=partial, strong_baseline=unknown, artifact_controls=pass, reproducibility=pass

### 6. Cross-lingual refusal asymmetry (`refusal_cross_lingual_asymmetry`)

- Claim: Language and risk level interact to produce asymmetric refusal and over-refusal behavior.
- Result: N0=5/10, IdeaScore=34.50, raw=38.33, coverage=0.90, status=`STOP_OR_MERGE`.
- Decision: stop invariance claim, observe asymmetry. do not merge with generic reasoning routing 
- Next minimum validation: Expand safe-request controls, remove truncation, and separate refusal, over-refusal, and language effects.
 - Dimension evidence:
   - `mechanism` = 1/5; behavioral API asymmetry only
   - `falsifiability` = 2/5; strong invariance hypothesis stopped by safe-request divergence
   - `evidence_readiness` = 2/5; small paired API pilot with one truncation
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = 1/5; no second model family
   - `feasibility` = 4/5; API path is available
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=fail, causal_intervention=unknown, falsifiability=pass, negative_control=partial, independent_holdout=fail, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=partial

### 7. Multilingual confidence signal in hidden states (`multilingual_confidence_hidden_state`)

- Claim: A hidden-state confidence signal may transfer across equivalent English and Chinese questions even when output-layer margins do not.
- Result: N0=4/10, IdeaScore=28.00, raw=31.11, coverage=0.90, status=`STOP_OR_MERGE`.
- Decision: stop output proxy, observe white-box follow-up. do not generalize the output-margin null result to hidden states 
- Next minimum validation: Extract hidden states on a larger paired holdout before reviving the hypothesis.
 - Dimension evidence:
   - `mechanism` = 1/5; output-layer proxy had near-zero margins
   - `falsifiability` = 2/5; current proxy has a clear negative result
   - `evidence_readiness` = 1/5; five paired questions only
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = 1/5; no hidden-state baseline yet
   - `feasibility` = 3/5; requires hidden-state extraction
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=fail, causal_intervention=unknown, falsifiability=partial, negative_control=pass, independent_holdout=fail, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=partial

### 8. Transfer-neuron causal bridge for factual editing (`transfer_neuron_causal_bridge`)

- Claim: Causal tracing carriers should predict which local edits transfer a fact without collateral damage.
- Result: N0=7/10, IdeaScore=20.50, raw=68.33, coverage=0.30, status=`STOP_OR_MERGE`.
- Decision: stop until pilot. same mechanism family as internal identifiability, but a distinct causal bridge 
- Next minimum validation: Run tiny-Transformer causal tracing versus local editing on unseen entities, relation rewrites, and cross-language prompts.
 - Dimension evidence:
   - `mechanism` = missing/5; no evidence recorded
   - `falsifiability` = missing/5; no evidence recorded
   - `evidence_readiness` = missing/5; no evidence recorded
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = missing/5; no evidence recorded
   - `feasibility` = 3/5; tiny Transformer CPU protocol is specified
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=partial

### 9. Entity–attribute binding loop (`entity_attribute_binding_loop`)

- Claim: Entity and attribute swaps should cause predictable local causal changes in binding circuits and multi-hop answers.
- Result: N0=7/10, IdeaScore=20.50, raw=68.33, coverage=0.30, status=`STOP_OR_MERGE`.
- Decision: stop until causal pilot. mechanistic circuit candidate, independent from transfer-neuron bridge 
- Next minimum validation: Use entity/attribute swaps and activation patching on unseen combinations and multi-hop queries.
 - Dimension evidence:
   - `mechanism` = missing/5; no evidence recorded
   - `falsifiability` = missing/5; no evidence recorded
   - `evidence_readiness` = missing/5; no evidence recorded
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = missing/5; no evidence recorded
   - `feasibility` = 3/5; synthetic CPU task is feasible
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=partial

### 10. Shared visual evidence subspace (`shared_visual_evidence_subspace`)

- Claim: A local visual intervention should change multiple downstream tasks through a shared evidence subspace.
- Result: N0=7/10, IdeaScore=19.50, raw=65.00, coverage=0.30, status=`STOP_OR_MERGE`.
- Decision: stop until intervention exists. same broad invariance family as task-vector direction 
- Next minimum validation: Test minimal image edits with language-only and random-edit controls on an unseen image domain and multiple task families.
 - Dimension evidence:
   - `mechanism` = missing/5; no evidence recorded
   - `falsifiability` = missing/5; no evidence recorded
   - `evidence_readiness` = missing/5; no evidence recorded
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = missing/5; no evidence recorded
   - `feasibility` = 2/5; requires image editing and activation access
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=unknown, reproducibility=partial

### 11. Cross-modal task-vector invariance (`cross_modal_task_vector_invariance`)

- Claim: Semantic-preserving image and text transformations should preserve a task vector across VLM task families.
- Result: N0=6/10, IdeaScore=17.00, raw=56.67, coverage=0.30, status=`STOP_OR_MERGE`.
- Decision: stop until controlled VLM exists. same broad invariance family as shared visual evidence, different unit of analysis 
- Next minimum validation: Use a controlled VLM, semantic-preserving image/text transformations, OCR and image-quality controls, and unseen templates/tasks.
 - Dimension evidence:
   - `mechanism` = missing/5; no evidence recorded
   - `falsifiability` = missing/5; no evidence recorded
   - `evidence_readiness` = missing/5; no evidence recorded
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = missing/5; no evidence recorded
   - `feasibility` = 2/5; requires a controlled VLM
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=unknown, reproducibility=partial

### 12. Data-order lag and mixture response matrix (`data_order_lag_response_matrix`)

- Claim: Holding the final data multiset fixed, order and mixture can create reproducible capability lag that survives token-count controls.
- Result: N0=6/10, IdeaScore=17.00, raw=56.67, coverage=0.30, status=`STOP_OR_MERGE`.
- Decision: merge with sequential update algebra. same order/path-dependence family as sequential sensitivity 
- Next minimum validation: Fix the final data set and vary order, mixture, and update phase, with time/source holdouts.
 - Dimension evidence:
   - `mechanism` = missing/5; no evidence recorded
   - `falsifiability` = missing/5; no evidence recorded
   - `evidence_readiness` = missing/5; no evidence recorded
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = missing/5; no evidence recorded
   - `feasibility` = 2/5; requires controlled training runs and time holdout
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=partial

### 13. Language-dependent routing collapse in reasoning (`language_reasoning_routing_collapse`)

- Claim: Equivalent reasoning tasks can route through different internal paths across languages, causing systematic answer flips after tokenization controls.
- Result: N0=5/10, IdeaScore=16.50, raw=55.00, coverage=0.30, status=`STOP_OR_MERGE`.
- Decision: stop current candidate. related to CoT faithfulness but a separate routing hypothesis 
- Next minimum validation: Run English/Chinese equivalent logic with script and label swaps, tokenization controls, and unseen rule families.
 - Dimension evidence:
   - `mechanism` = missing/5; no evidence recorded
   - `falsifiability` = missing/5; no evidence recorded
   - `evidence_readiness` = missing/5; no evidence recorded
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = missing/5; no evidence recorded
   - `feasibility` = 4/5; API and tiny-model protocol are feasible
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=partial

### 14. Cross-language causal faithfulness of chain of thought (`cot_cross_language_causal_faithfulness`)

- Claim: Swapping or deleting a causal rationale step should change answers only when the step is genuinely used, across languages or modalities.
- Result: N0=5/10, IdeaScore=16.50, raw=55.00, coverage=0.30, status=`STOP_OR_MERGE`.
- Decision: stop current candidate. overlaps language reasoning only at cross-lingual axis 
- Next minimum validation: Run direct/CoT/rationale-swap/step-deletion conditions with unseen language and task holdouts.
 - Dimension evidence:
   - `mechanism` = missing/5; no evidence recorded
   - `falsifiability` = missing/5; no evidence recorded
   - `evidence_readiness` = missing/5; no evidence recorded
   - `breadth` = missing/5; no evidence recorded
   - `baseline_separation` = missing/5; no evidence recorded
   - `feasibility` = 4/5; rationale swap protocol is CPU/API feasible
- Hard gates: duplicate_check=partial, nearest_prior_map=partial, mechanism_causality=unknown, causal_intervention=unknown, falsifiability=partial, negative_control=unknown, independent_holdout=unknown, cross_task_external_validity=unknown, strong_baseline=unknown, artifact_controls=partial, reproducibility=partial

## Merge and independence groups

- Merge `data_order_lag_response_matrix` with the sequential sensitivity/update-algebra alias because both test order/path dependence.
- Keep contamination matched-gain separate from source arbitration. The first studies contamination audit identifiability. The second studies causal source use.
- Keep internal mechanism identifiability, transfer-neuron, and entity-attribute binding in one mechanism cluster while preserving distinct interventions.
- Keep serialization/format interface separate from verifier-budget allocation.
- Group the cross-lingual directions for planning, but keep routing, confidence, CoT faithfulness, and refusal asymmetry as different claims.

## Target decision for ICLR 2028 planning

Continue the matched-gain extension, the verifier-budget real-model pilot, and targeted causal pilots for source arbitration and internal mechanism identifiability. Treat other directions as stopped, merged, or observation-only until a new pilot changes a hard gate. This report authorizes no NPU use, no 910C2 connection, and no P-Accept run.

## Provenance

- Validation queue: `C:/Users/zrx/Documents/Codex/2026-12-26/benchmark-benchmark-15-benchmark-cpu-api/outputs/validation_queue.md`
- Serialization pilot: `C:/Users/zrx/Documents/Codex/2026-12-26/agent-15-cpu-api-3-iclr/outputs/c1_serialization_pilot_report.md`
- Verifier pilot: `C:/Users/zrx/Documents/Codex/2026-12-26/agent-15-cpu-api-3-iclr/outputs/c2_verifier_budget_pilot_report.md`
- Source arbitration pilot: `C:/Users/zrx/Documents/Codex/2026-12-26/knowledge-updating-continual-learning-long-term/outputs/source-arbitration-behavior-pilot.md`

### Interpretation note
STOP_OR_MERGE on low-coverage cards is a conservative resource decision under v0.2. It does not claim that the unrun mechanism was empirically falsified. The Gemini audit recommends a future INSUFFICIENT_EVIDENCE label, but v0.2 results remain unchanged for reproducibility.


