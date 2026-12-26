# P-Idea independent audit packet

Review target is P-Idea v0.2, an offline triage protocol for large-language-model research ideas. It keeps a P-Accept Innovation Index N0 in [0,10] separate from a 0-100 IdeaScore. It uses seven weighted dimensions: novelty 25, mechanism 20, falsifiability 15, evidence readiness 15, breadth 10, baseline separation 10, feasibility 5. It distinguishes missing from observed zero, reports raw_score, conservative_score, coverage, weight sensitivity, reviewer disagreement, and A/B-B/A pairwise comparisons. Hard gates cover duplicate_check, nearest_prior_map, mechanism_causality, causal_intervention, falsifiability, negative_control, independent_holdout, cross_task_external_validity, strong_baseline, artifact_controls, and reproducibility. ORAL_BP_CANDIDATE additionally requires N0>=7, IdeaScore>=85, all gates, two model families, two task families, a third independent dimension, independent holdout, causal intervention, and strong baseline. Idea-stage output never includes paper P(Accept).

Current provisional queue (N0, IdeaScore, coverage, status)
- contamination_matched_gain_controls: 7, 72.5, 1.00, RESEARCH_READY
- verifier_budget: 8, 68.0, 1.00, OBSERVE
- source_arbitration: 7, 66.5, 1.00, OBSERVE
- internal_mechanism_identifiability: 8, 55.0, 1.00, OBSERVE
- serialization_format_interface: 5, 46.5, 1.00, STOP_OR_MERGE
- refusal_cross_lingual_asymmetry: 5, 34.5, 0.90, STOP_OR_MERGE
- multilingual_confidence_hidden_state: 4, 28.0, 0.90, STOP_OR_MERGE
- transfer_neuron_causal_bridge: 7, 20.5, 0.30, STOP_OR_MERGE
- entity_attribute_binding_loop: 7, 20.5, 0.30, STOP_OR_MERGE
- shared_visual_evidence_subspace: 7, 19.5, 0.30, STOP_OR_MERGE
- cross_modal_task_vector_invariance: 6, 17.0, 0.30, STOP_OR_MERGE
- data_order_lag_response_matrix: 6, 17.0, 0.30, STOP_OR_MERGE
- language_reasoning_routing_collapse: 5, 16.5, 0.30, STOP_OR_MERGE
- cot_cross_language_causal_faithfulness: 5, 16.5, 0.30, STOP_OR_MERGE

Known pilot evidence
- matched-gain contamination controls have BoolQ DID=0.066 with bootstrap CI [0.049,0.083], OpenBookQA field-order control, GPT-2 and Contam-Small, but still lack second detector family, cross-language/time holdout and strong external baseline.
- internal mechanism identifiability is conceptual only and lacks runtime, negative control, independent holdout and strong baseline.
- source arbitration has a 100-case nonce-source behavior pilot with 100/100 parseable in batch mode, but no parameter/context-null or weight intervention. It tests prompt-rule compliance, not memory causality.
- serialization pilot uses tiny-GPT2, 3 domains, 8 equivalent formats, exact 160-token control, and finds <2pp effect. Stop rule fired. It is model-specific.
- verifier-budget toy pilot under fixed total budget shows inverted-U and unseen-trap coverage/accuracy divergence, but is not a real-language-model result.
- data-order/sequential sensitivity has no completed real pilot.

Do not infer acceptance probability. Do not assume missing evidence is zero. Do not recommend NPU, 910C2, or work orders.
