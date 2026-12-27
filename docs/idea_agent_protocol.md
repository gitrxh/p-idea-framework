# 评测Idea structured agent protocol / Structured agent protocol

`评测Idea` now has an optional Codex-backed agent layer. The product name is
Chinese for display. `Idea-Benchmark` and `p-idea` remain technical aliases for
scripts and compatibility.

## What the agent does / 智能体做什么

The agent reads one blind idea card and produces a structured review covering

- problem statement and importance
- novelty, nearest-prior delta, and confidence
- mechanism chain, causal intervention, and alternative explanations
- falsifiable prediction, strongest counterexample, and stop condition
- a minimum experiment with metrics, baselines, negative controls, and holdouts
- provisional quality judgments for mechanism, falsifiability, value, and feasibility
- an evidence audit and all hard-gate states
- uncertainty notes

智能体只判断 idea 质量和当前证据状态。它不读取公开评审目标、录用决定或
`P(Accept)`，也不把尚未运行的实验当成证据完成度。

## Two-stage contract / 两阶段合同

1. Codex returns JSON that is validated against the agent contract.
2. The local deterministic `p_idea.score_card` function computes the scores and
   status from the merged card.

The model cannot directly set the final status. Quality-side cells are marked
`provenance=codex_idea_judgment`. Evidence-side cells and gates are copied from
the input card. A model-written proposal or experiment plan never upgrades a
missing evidence cell or an unknown hard gate.

`idea_quality_score` and `evidence_completion_score` are both on a 0--100
descriptive scale. `idea_quality_score` is a provisional structured judgment,
not a probability. `evidence_completion_score` measures completion of explicit
evidence only. Legacy `idea_score`, `raw_score`, and `conservative_score` remain
diagnostics.

## Running / 运行

Offline with a saved review, useful for tests and audit replay:

```powershell
$py = 'C:\Users\zrx\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
& $py experiments/run_idea_agent.py `
  --input examples/application_code_only_card.json `
  --review examples/idea_agent_review.json `
  --output outputs/IDEA_AGENT_EXAMPLE.json
```

Using the user's local Codex provider:

```powershell
& $py experiments/run_idea_agent.py `
  --input examples/application_code_only_card.json `
  --output outputs/IDEA_AGENT_CODEX.json `
  --model gpt-6.3-astra
```

The default credential helper is
`C:\Users\zrx\AppData\Local\CodexCLI-Lingjing\credential.ps1`. Tokens are
read at runtime and are not written to the output.

For an ensemble, pass two or more local Codex models. The agent averages only
the numeric quality judgments and records per-dimension range and standard
deviation. Textual analysis remains attached to the first review for a stable
audit trail.

```powershell
& $py experiments/run_idea_agent.py `
  --input examples/application_code_only_card.json `
  --output outputs/IDEA_AGENT_ENSEMBLE.json `
  --models gpt-6.3-astra gpt-6.2-astra
```

## Interpreting a result / 结果解释

- `IDEA_PROMISING_EVIDENCE_MISSING` means the idea-quality axis is promising
  while evidence completion is still low.
- `EVIDENCE_READY` means evidence is relatively complete while idea quality is
  ordinary. This can be a reliable engineering direction without being novel.
- `HIGH_SCORE_BLOCKED` means a high signal is blocked by a hard gate or missing
  novelty grounding. `score_result.status_layers.blocking_gates` now includes
  partial gates as an actionable completion list when no gate is explicitly
  failed or unknown.
- `STOP_OR_MERGE` means the card is invalid, duplicated, or too weak to continue.

The legacy composite is diagnostic. When it is low only because evidence cells
are missing, a card with `idea_quality_score >= 55` remains `OBSERVE` instead of
being silently stopped.

The agent output includes `analysis`, `score_input`, and `score_result` so a
reviewer can audit every judgment. A result is never a paper acceptance
prediction. The current ICLR public-review calibration measures alignment with
public overall review ratings. It does not establish direct human originality
truth.

## Known limits / 已知限制

Codex can make a plausible but wrong novelty judgment from a title or abstract.
Nearest-prior analysis is therefore a hypothesis until citations are checked.
The agent must be run with external prior-search evidence before a card can pass
the strict novelty gate. Multiple Codex models improve stability, but agreement
is not independent human validation. Human originality/contribution labels are
still optional future construct-validation data.
