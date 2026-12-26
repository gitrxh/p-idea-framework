# R6 protocol hardening iteration — 2026-12-27

本轮只迭代三个 R6 机制，未扩充泛化候选，也未运行完整 P-Accept。CPU smoke test 只验证协议和统计 wiring，不能升级 evidence。

## Selected mechanisms

| ID | execution surface | hardening focus |
|---|---|---|
| R6-E-02 | CPU-FSM | pooled 与 per-task pass@k/pass^k 同时报，task-cluster bootstrap，禁止 pooled plug-in 作为唯一结论 |
| R6-C-02 | CPU/API | clean control exchangeability matrix，language/format/difficulty/generator matched，DID 与 permutation test 并列 |
| R6-E-05 | CPU-FSM/API | surface confirmation 与 durable backend state 双 oracle，注入 surface-only 与 backend-only 反例 |

## Hardened protocol

### R6-E-02
- Unit of analysis is task. Each task has a fixed number of independent attempts and a frozen environment snapshot.
- Report pooled plug-in, macro-average of per-task pass@k, macro-average of per-task pass^k, and task-cluster bootstrap intervals.
- Clean negative control uses equal pooled rate with different task-rate variance. Stop if aggregation order never changes rank or threshold decisions on the OOD task-rate holdout.

### R6-C-02
- Generate contaminated and clean items with matched language, format, difficulty, generator, and option count.
- Run an exchangeability matrix by swapping one control attribute at a time. Report DID, randomization inference, false positive rate, and detector recall.
- Keep a nonce-language and nonce-format OOD holdout. Stop if matched and shifted controls give indistinguishable estimates and error rates.

### R6-E-05
- Define surface success, durable backend commit, and dual-oracle success as separate outcomes.
- Inject surface-only success, backend-only success, delayed commit, and rollback-after-confirmation cases in a CPU FSM.
- Report false-pass, false-fail, and latency by oracle. Stop if surface-only and backend-only graders agree with the dual oracle across all injected cases.

## CPU smoke-test output

- R6-E-02 synthetic heterogeneity produced a pooled pass@3 tie while macro per-task pass@3 ranked B>A.
- R6-C-02 a deliberately shifted control added 0.15 DID bias relative to the matched-control effect.
- R6-E-05 synthetic surface/backend disagreement produced non-zero false-pass and false-fail rates for single-surface graders.
- These are deterministic protocol checks. They are not model evidence, so all P-Idea evidence fields remain missing.

## Schema update

Added optional `evaluation_surface` to `p-idea/schema.json` with values `API`, `CPU-FSM`, `judge-service`, and `white-box`. It is planning metadata only and does not change P-Idea scores or acceptance routing.

## Files

- schema: `C:\Users\zrx\Documents\Codex\2026-12-24\new-chat-2\p-idea\schema.json`
- smoke output: `C:\Users\zrx\Documents\Codex\2026-12-27\fast-alignment-eval-idea-factory\outputs\iteration_r6_protocol_smoke_results.json`
- Existing R6 cards and scores remain unchanged.
