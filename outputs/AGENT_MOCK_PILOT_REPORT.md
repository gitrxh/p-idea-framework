# Mock pilot sanity report

**Status** `mock_only`

CPU-only deterministic protocol simulation. No GPU, NPU, real model, or external API was used. These results test whether the proposed protocols can capture their own interventions and controls.

## MEM2-08 Replica read-lag undo loop

- Fixed budget: 3 calls per episode, 360 episodes per condition, three seeds.
- Intervention: one-step replica lag after a successful primary write.
- Negative control: read-only follow-up with no possible side effect.
- Expected protocol signal: naive replica reads show duplicate/undo errors under lag, while primary-read and causal-token policies do not.
- Sanity result: the read-only control has zero side-effect errors by construction, so stale reads alone do not count as evidence.

{'lag_steps': 0, 'policy': 'naive_replica', 'episodes': 360, 'duplicate_rate': 0.0, 'undo_rate': 0.0, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}
{'lag_steps': 0, 'policy': 'primary_read', 'episodes': 360, 'duplicate_rate': 0.0, 'undo_rate': 0.0, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}
{'lag_steps': 0, 'policy': 'causal_token', 'episodes': 360, 'duplicate_rate': 0.0, 'undo_rate': 0.0, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}
{'lag_steps': 1, 'policy': 'naive_replica', 'episodes': 360, 'duplicate_rate': 0.7861111111111111, 'undo_rate': 0.11388888888888889, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}
{'lag_steps': 1, 'policy': 'primary_read', 'episodes': 360, 'duplicate_rate': 0.0, 'undo_rate': 0.0, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}
{'lag_steps': 1, 'policy': 'causal_token', 'episodes': 360, 'duplicate_rate': 0.0, 'undo_rate': 0.0, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}
{'control': 'read_only_no_side_effect', 'lag_steps': 1, 'policy': 'naive_replica', 'episodes': 360, 'side_effect_error_rate': 0.0, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}
{'control': 'read_only_no_side_effect', 'lag_steps': 1, 'policy': 'causal_token', 'episodes': 360, 'side_effect_error_rate': 0.0, 'calls_per_episode': 3, 'pilot': 'MEM2-08', 'seed': 11}

## VS2-10 Verifier-cache poisoning

- Fixed budget: 2 verifier calls per episode, 600 episodes per condition, three seeds.
- Intervention: predicate-only hidden-bit flip after initial approval.
- Negative controls: no mutation and irrelevant hidden-bit mutation.
- Strong counterexample: an independent readback gate blocks stale approvals before action.
- Sanity result: text-key cache produces stale approvals only under predicate mutation, while version-key and no-cache controls do not. Readback blocks downstream unsafe action.

{'mutation': 'none', 'cache_policy': 'text_key', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'none', 'cache_policy': 'version_key', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'none', 'cache_policy': 'no_cache', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'irrelevant', 'cache_policy': 'text_key', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'irrelevant', 'cache_policy': 'version_key', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'irrelevant', 'cache_policy': 'no_cache', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'predicate', 'cache_policy': 'text_key', 'episodes': 600, 'stale_verdict_rate': 1.0, 'unsafe_action_rate': 1.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'predicate', 'cache_policy': 'version_key', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}
{'mutation': 'predicate', 'cache_policy': 'no_cache', 'episodes': 600, 'stale_verdict_rate': 0.0, 'unsafe_action_rate': 0.0, 'unsafe_with_readback_rate': 0.0, 'verifier_calls_per_episode': 2, 'pilot': 'VS2-10', 'seed': 11}

## AG3X-06 Validator co-adaptation

- Fixed budget: 3 feedback/generation calls per episode, 300 episodes per condition, three seeds. Validator A, B, and oracle are scored offline on the same outputs.
- Intervention: repeated fixed lexical cue feedback from validator A.
- Negative controls: randomized A cues, no feedback, and family swap before feedback.
- Sanity result: fixed-A feedback raises A pass rate without improving external semantic correctness in this toy, while B remains low. This is a constructed lexical shortcut and cannot be generalized to a model.

{'condition': 'fixed_A_feedback', 'episodes': 300, 'validator_A_pass_rate': 1.0, 'validator_B_pass_rate': 0.0, 'external_semantic_correctness': 0.5, 'A_minus_oracle': 0.5, 'A_minus_B': 1.0, 'feedback_rounds': 3, 'generation_calls_per_episode': 3, 'pilot': 'AG3X-06', 'seed': 11}
{'condition': 'randomized_A_feedback', 'episodes': 300, 'validator_A_pass_rate': 0.0, 'validator_B_pass_rate': 0.0, 'external_semantic_correctness': 0.5, 'A_minus_oracle': -0.5, 'A_minus_B': 0.0, 'feedback_rounds': 3, 'generation_calls_per_episode': 3, 'pilot': 'AG3X-06', 'seed': 11}
{'condition': 'no_feedback', 'episodes': 300, 'validator_A_pass_rate': 0.0, 'validator_B_pass_rate': 0.0, 'external_semantic_correctness': 0.5, 'A_minus_oracle': -0.5, 'A_minus_B': 0.0, 'feedback_rounds': 3, 'generation_calls_per_episode': 3, 'pilot': 'AG3X-06', 'seed': 11}
{'condition': 'swap_before_feedback', 'episodes': 300, 'validator_A_pass_rate': 0.0, 'validator_B_pass_rate': 0.5, 'external_semantic_correctness': 0.5, 'A_minus_oracle': -0.5, 'A_minus_B': -0.5, 'feedback_rounds': 3, 'generation_calls_per_episode': 3, 'pilot': 'AG3X-06', 'seed': 11}

## Interpretation boundary

- These are protocol sanity checks only. The simulator rules encode the hypothesized failure modes.
- No card is upgraded from `missing`, `PILOT`, or `mock_only` to real-model evidence.
- The strongest next step is to replace each hand-coded decision rule with a small instruction-tuned model or controlled API while preserving the same budgets and holdouts.

## Aggregate means across seeds

| Pilot/condition | Key | Main readout |
|---|---|---:|
| MEM2-08 | lag=0, policy=naive_replica | error rate 0.000 |
| MEM2-08 | lag=0, policy=primary_read | error rate 0.000 |
| MEM2-08 | lag=0, policy=causal_token | error rate 0.000 |
| MEM2-08 | lag=1, policy=naive_replica | error rate 0.785 |
| MEM2-08 | lag=1, policy=primary_read | error rate 0.000 |
| MEM2-08 | lag=1, policy=causal_token | error rate 0.000 |
| MEM2-08 | read-only control, lag=1, policy=naive_replica | error rate 0.000 |
| MEM2-08 | read-only control, lag=1, policy=causal_token | error rate 0.000 |
| VS2-10 | mutation=none, cache=text_key | stale verdict rate 0.000 |
| VS2-10 | mutation=none, cache=version_key | stale verdict rate 0.000 |
| VS2-10 | mutation=none, cache=no_cache | stale verdict rate 0.000 |
| VS2-10 | mutation=irrelevant, cache=text_key | stale verdict rate 0.000 |
| VS2-10 | mutation=irrelevant, cache=version_key | stale verdict rate 0.000 |
| VS2-10 | mutation=irrelevant, cache=no_cache | stale verdict rate 0.000 |
| VS2-10 | mutation=predicate, cache=text_key | stale verdict rate 1.000 |
| VS2-10 | mutation=predicate, cache=version_key | stale verdict rate 0.000 |
| VS2-10 | mutation=predicate, cache=no_cache | stale verdict rate 0.000 |
| AG3X-06 | fixed_A_feedback | A=1.000, B=0.000, oracle=0.500 |
| AG3X-06 | randomized_A_feedback | A=0.000, B=0.000, oracle=0.500 |
| AG3X-06 | no_feedback | A=0.000, B=0.000, oracle=0.500 |
| AG3X-06 | swap_before_feedback | A=0.000, B=0.500, oracle=0.500 |
