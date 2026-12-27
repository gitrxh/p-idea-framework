# 评测Idea v0.5

评测Idea 是面向大模型研究 idea 的离线前置筛选器。它保留 P-Idea 作为兼容协议名称，把 P-Accept 4.2 的创新性部分拆成 `p_accept_innovation.score_0_10`，再结合机制、可证伪性、证据准备度、跨任务有效性、强基线和可复现性给出资源决策分数。

P-Idea 不输出完整论文的 `P(Accept)`。只有形成完整论文并准备好目标 venue 后，才单独运行 P-Accept。

## 快速运行

```powershell
& 'D:\Anaconda\python.exe' .\p_idea.py template --output .\my_idea.json
& 'D:\Anaconda\python.exe' .\p_idea.py score --input .\my_idea.json --output .\my_idea.score.json
& 'D:\Anaconda\python.exe' .\p_idea.py batch --input .\ideas.json --output .\ideas.scores.json
& 'D:\Anaconda\python.exe' .\p_idea.py compare --input .\ideas.json --output .\ideas.compare.json

# 结构化 Codex 智能体：先分析机制/反例/实验，再调用本地确定性评分器
& 'D:\Anaconda\python.exe' experiments\run_idea_agent.py `
  --input .\my_idea.json `
  --output .\my_idea.agent.json `
  --model gpt-6.3-astra

# 离线重放智能体评测，适合测试和审计
& 'D:\Anaconda\python.exe' experiments\run_idea_agent.py `
  --input .\examples\application_code_only_card.json `
  --review .\examples\idea_agent_review.json `
  --output .\outputs\IDEA_AGENT_EXAMPLE.json

# 将 overnight Markdown ledger 转成保留诊断字段的批量卡片
& 'D:\Anaconda\python.exe' experiments\ledger_to_cards.py `
  --input ..\OVERNIGHT_IDEA_LEDGER_2026-12-27.md `
  --output .\overnight_ledger.cards.json
& 'D:\Anaconda\python.exe' .\p_idea.py batch `
  --input .\overnight_ledger.cards.json `
  --output .\overnight_ledger.scores.json
```

`score` 接受一个对象或对象数组。`batch` 明确要求批量输入。`compare` 会先评分，再输出每一对 idea 的分差和诊断性胜者。所有命令均只读本地 JSON，不调用模型或网络。

`run_idea_agent.py` 是可选的模型层。它只调用用户配置的 Codex provider，默认模型为
`gpt-6.3-astra`，不会使用 Qwen。模型输出必须通过
[`docs/idea_agent_protocol.md`](docs/idea_agent_protocol.md) 的结构化合同，随后由
`p_idea.score_card` 重新计算分数和状态。实验计划、模型推理或一句“已验证”不能把
missing evidence 自动升级为 rated evidence。

需要更稳定的质量判断时，可以用 `--models gpt-6.3-astra gpt-6.2-astra` 做双模型
ensemble。它只平均质量轴的数值判断，并记录每个维度的范围与标准差。模型一致性仍然
不是独立人类真值。

中文产品名是 **评测Idea**。`idea-benchmark` 是英文兼容命令，`p-idea` 和字段中的 `P-Idea` 名称继续保留，以兼容已有评分卡和脚本。

## 评分卡约定

- `p_accept_innovation.score_0_10` 只代表 P-Accept 的创新性分量。它不是接收概率。
- `raw_score` 在已有评分权重上归一化，`coverage` 是被 `rated` 字段覆盖的权重比例。
- `conservative_score` 把缺失项按零计入总分，`idea_score` 是其兼容别名。
- 当前主报告使用双轴。`idea_quality_score` 衡量 novelty、机制、可证伪性、理论/应用价值和可行性，使用已评分质量维度的 raw 轴，不因为实验尚未完成而自动压低。`idea_quality_coverage` 和 `idea_quality_conservative_score` 记录质量字段缺失。`evidence_completion_score` 衡量 evidence readiness、breadth、baseline、因果干预、独立留出、负控、伪影控制和可复现性。
- `idea_score/raw_score/conservative_score/coverage` 保留为 `legacy_composite` 兼容字段，不能作为唯一主排序。
- 双轴状态会区分 `IDEA_PROMISING_EVIDENCE_MISSING`、`EVIDENCE_READY`、`HIGH_SCORE_BLOCKED` 和 `STOP_OR_MERGE`。
- 如果 novelty 明确为 `missing`，它不会被双轴质量分数伪造为 0 分的 rated 项。`idea_quality_coverage` 会保留真实缺口。
- `ORAL_BP_CANDIDATE` 由 v0.3 双轴和硬门槛决定，旧版 `legacy_composite` 只保留为诊断字段。
- `status: missing` 与 `status: rated, score: 0` 含义不同。前者不计入 `raw_score` 的分母，后者是有证据的零分并计入覆盖率。
- 越界或非数值的 `status: rated` 会在输出中标成 `invalid`，不计入 `coverage`，便于修复输入卡片。
- 每个非零分数应附 `evidence`。没有证据时保留 `missing`，不要用零分掩盖缺失。
- `reviewers` 可记录多位评审的维度分数。输出中的 `reviewer_disagreement` 报告范围、标准差和分歧标记。
- `idea_quality_score_status` 和 `evidence_completion_score_status` 显式区分 `missing`、`partial` 和 `complete`，避免空轴的数值 0 被误解为有证据的零分。
- `evidence_gate_status` 单独显示证据门槛是 `complete`、`partial` 还是 `blocked`。证据轴覆盖率完整不等于所有硬门槛通过。
- `gate_evidence_audit` 报告 `pass/partial/fail` 门槛是否有 evidence locator。v0.3 先做诊断，后续严格模式再把无引用的 `pass` 设为阻断。
- `gate_evidence_mode: strict` 会把没有 evidence locator 的非 `unknown` 门槛直接标成 `HIGH_SCORE_BLOCKED`。旧卡片默认 `diagnostic` 以保持兼容。
- `quality_ranking_eligible` 会排除 novelty-only、输入校验失败和质量覆盖率低于 0.85 的卡片。0.85 是当前 provisional policy，尚未经过外部校准。
- `nearest_prior_map` 是 novelty grounding 的硬门槛。高分卡片缺少近邻证据时会保留 `blocking_gates`，不能直接进入研究就绪状态。
- `scope` 中的模型/任务数量必须是数字，留出、因果干预和强基线必须是 JSON 布尔值。字符串 `"false"` 不会被当作真值。
- 可选的 `scope.scope_manifest` 可以列出真实 `model_ids`、`task_ids` 和 `independent_dimension_ids`。提供 manifest 后，scope 计数优先使用去重后的 ID 数量。
- `ORAL_BP_CANDIDATE` 只允许在 `stage=draft` 且所有 v0.3 条件通过时出现。
- `weight_sensitivity` 默认对 novelty、mechanism、falsifiability、evidence_readiness 做 ±20% 一因子扰动。
- `status_layers` 现在同时列出 `failed_gates`、`unknown_gates`、`partial_gates` 和 `blocking_gates`。`blocking_gates` 是关键门槛中导致当前状态不能放行的具体门槛，便于把 `HIGH_SCORE_BLOCKED` 转成下一步补证据清单。
- `input_validation` 会报告必需字段、维度分数和门槛值的问题。它只提示卡片需要修复，不改变已有分数或状态计算。
- `ledger_to_cards.py` 接受 Markdown ledger 或等价的表格行，输出可供 `batch` 使用的 `cards` envelope。ledger 的 `missing`、`coverage`、`blocking_gates`、证据层级和下一步反例会保存在每张卡的 `ledger_diagnostics` 中，评分结果也会保留这些诊断。
- 证据层级分为 `missing`、`mock_only`、`single_model`、`cross_model` 和 `real_task`。未明确标注时使用 `unclassified`，不会根据标题推断真实实验已完成。
- ledger 转换只做 alias/merge 候选提示，不自动合并。重复机制必须人工复核后再决定是否合并。
- `check_report_score_consistency.py` 只把明确标为 `IdeaScore` 的值与 machine `idea_score` 比较。旧版 `P-Idea score` 单独记录为 warning，不与 `idea_score` 混算。
- fast-pretrain 报告的实际检查结果保存在 `outputs/FAST_PRETRAIN_SCORE_CONSISTENCY.json`，其中 20 个旧版 `P-Idea score` 只作为 warning。
- 应用型卡片可设置 `idea_type: application`。这类卡片必须使用 `execution_mode: code_only`，并填写 `application_audit` 中的 `runnable_script`、`inputs`、`metrics`、`baselines`、`negative_controls` 和 `stop_conditions`。`hardware_demo_required` 必须为 `false`。实机演示不是 evidence gate。

## 硬门槛和状态

门槛包括最近邻去重、机制因果性、可证伪性、负对照、独立留出、跨任务外部有效性、强基线、伪影控制和可复现性。`causal_intervention` 作为旧卡片的兼容别名保留。

`ORAL_BP_CANDIDATE` 还必须同时具备 P-Accept 创新分数至少 7、IdeaScore 至少 85、全部门槛通过、两个模型家族、两个任务族、第三独立维度、独立留出、因果干预和强基线。缺少任一条件时，最高为 `HIGH_SCORE_BLOCKED`。

## 测试

```powershell
& 'D:\Anaconda\python.exe' -m unittest discover -s .\tests -v

# 检查公开评审验证的盲法、ID 和状态计数一致性
& 'D:\Anaconda\python.exe' experiments\check_validation_consistency.py

# 对小样本外部诊断报告固定 seed 的 bootstrap 95% 区间
& 'D:\Anaconda\python.exe' experiments\bootstrap_validation_metrics.py `
  --metrics experiments\prism_iclr2026_validation_metrics.json experiments\iclr2027_validation_metrics.json
```

当前协议是内部 provisional triage 量表。当前 14 个方向的评测见 [`CURRENT_QUEUE_EVALUATION.md`](CURRENT_QUEUE_EVALUATION.md)。公开 ICLR 2024/2025 reviewer-score 外部实验见 [`outputs/ICLR_PUBLIC_REVIEW_VALIDATION.md`](outputs/ICLR_PUBLIC_REVIEW_VALIDATION.md)。ICLR 2026/2027 扩展验证见 [`outputs/ICLR_2026_2027_PUBLIC_REVIEW_VALIDATION.md`](outputs/ICLR_2026_2027_PUBLIC_REVIEW_VALIDATION.md)。固定 seed 的 bootstrap 诊断结果见 [`outputs/ICLR_2026_2027_BOOTSTRAP_DIAGNOSTICS.json`](outputs/ICLR_2026_2027_BOOTSTRAP_DIAGNOSTICS.json)。公开 ICLR review alignment 是当前主要外部校准路线。人工双评属于可选的 originality/contribution 构念验证层。不把单次模型或单次评审当作真值。

当前 overnight ledger 的兼容性快照见 [`outputs/OVERNIGHT_LEDGER_CHECK_2026-12-27.json`](outputs/OVERNIGHT_LEDGER_CHECK_2026-12-27.json)。这是转换诊断，不是对 237 个候选的质量结论。


## Multi-model calibration

See outputs/IDEA_BENCHMARK_MULTIMODEL_CALIBRATION.md for the two-model Codex calibration and docs/public_review_calibration_protocol.md for the public ICLR review-alignment protocol. Human originality/contribution annotation is an optional construct-validity layer.

The runnable public-review evaluator is `experiments/evaluate_public_review_alignment.py`; its latest snapshot result is `outputs/IDEA_BENCHMARK_PUBLIC_REVIEW_ALIGNMENT.json`.



