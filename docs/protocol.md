# IdeaScore v1.0

## 用途

这是一套给大模型研究 idea 做早期筛选的机制。它回答的是“这个 idea 是否值得继续投入验证资源”，不回答“论文能否录用”，也不输出伪造的 `P(Accept)`。

完整论文和目标 venue 准备好后，才使用 P-Accept 4.2。IdeaScore 与 P-Accept 的接收概率必须分开保存。

## 两层结果

### 1. P-Accept Innovation Index

先保留 P-Accept 4.2 的创新性部分，得到 `N0 ∈ [0,10]`。

标准研究 idea 默认使用 `strict_novelty_ruler`。

| 轴 | 范围 | 问题 |
|---|---:|---|
| `new_problem` | 0–2 | 是否识别了外部约束、关键瓶颈或错误共识 |
| `new_paradigm` | 0–2 | 是否改变了问题的作用位置或揭示不可替代的机制耦合 |
| `insight` | 0–2 | 是否有相对于论文发表前共识的反直觉发现 |
| `new_scenario` | 0–2 | 是否存在真实的新操作约束，而不是人为封闭协议 |
| `new_algorithm` | 0–2 | 是否有为该瓶颈设计的因果机制或求解器 |
| `pioneer_bonus` | 0–2 | 是否是跨子领域或跨支柱的先驱性结合 |

计算方式是

```text
N0 = max(0, min(10,
    new_problem + new_paradigm + insight + new_scenario + new_algorithm + pioneer_bonus
) - penalty)
```

`penalty` 为以下三项之和，最高扣 2 分。

- `textbook_assembly_exercise`。只是把经典工具拼接起来做静态账目。
- `artificial_closed_assumption_tautology`。结论依赖人为封闭的假设，放松假设后问题消失。
- `zero_gain_overcomplexity`。复杂方案在现实规模上没有超过朴素基线。

分析或诊断型 idea 只有在 `new_problem + new_paradigm + insight >= 5` 且确实触及主研究轨道的基础问题时，才把 `new_scenario + new_algorithm` 替换为 `field_impact ∈ {2,3,4}`。否则回到标准路线。

### 2. IdeaScore

`N0` 只测创新性。IdeaScore 还要测机制、反例、证据和可执行性。

| 维度 | 权重 | 0 分锚点 | 5 分锚点 |
|---|---:|---|---|
| P-Accept Innovation `N0` | 25 | `N0=0` | `N0=10` |
| 因果机制与可辨识性 | 20 | 只有相关性或描述 | 有明确干预、可观测中介和方向性预测 |
| 可证伪性与反例设计 | 15 | 没有失败条件 | 有最强反例、负对照和停止规则 |
| 证据准备度与独立留出 | 15 | 没有可审计证据 | 有锁定后的独立任务、域或模型留出 |
| 跨任务与外部有效性 | 10 | 单一模板或单一任务 | 两类任务加第三独立维度，且机制解释一致 |
| 基线区分度 | 10 | 只和弱基线比 | 有朴素、最强近邻和反事实基线，预期差异可测 |
| 可复现性与资源效率 | 5 | 依赖不可得内部信号 | CPU/API 可先验证，版本、成本、种子和停止条件可审计 |
| **合计** | **100** |  |  |

每个维度使用 0–5 的整数。每个非零分数必须绑定证据或明确的验证计划。证据不足时记为 `missing`，不要把缺失伪装成 0。

报告同时给出两个数。

```text
raw_score = 已评分维度的加权平均
coverage = 已评分权重 / 100
conservative_score = raw_score × coverage
```

`raw_score` 说明现有证据支持的质量，`coverage` 说明还缺多少信息。筛选状态使用 `conservative_score`，避免一个只填了创新性而没有实验协议的 idea 得到虚高分。

v0.3 的两个主轴还会输出 `idea_quality_score_status` 和 `evidence_completion_score_status`。`missing` 表示该轴没有任何可评分项，`partial` 表示部分维度有可审计分数，`complete` 表示该轴的维度都已填写。`evidence_gate_status` 单独记录证据门槛是 `complete`、`partial` 还是 `blocked`，因此 `evidence_completion_score_status=complete` 不代表所有硬门槛都通过。百分比是描述性序数量表，不能解释为概率。

### v0.3 双轴评分

v0.3 把主排序拆成两个互补轴。`idea_quality_score` 只衡量 idea 本身的质量，包含 novelty、机制、可证伪性、理论/应用价值和可行性。它使用已评分质量维度的 raw 轴，不因为实验尚未完成而自动把 idea 质量压低。`idea_quality_coverage` 和 `idea_quality_conservative_score` 显式记录质量字段缺失。`evidence_completion_score` 单独衡量证据完成度，包含 evidence readiness、breadth、baseline separation、causal intervention、independent holdout、negative control、artifact controls 和 reproducibility。

主排序还会输出 `quality_ranking_eligible`。novelty-only、输入校验失败和质量覆盖率低于 0.85 的卡片不进入质量排序。0.85 是当前 provisional policy，用于防止低覆盖率卡片被误排在前面，后续必须用盲法专家评分和已完成 pilot 结果校准。

旧的 `idea_score`、`raw_score`、`conservative_score` 和 `coverage` 仍然输出为 `legacy_composite`，用于兼容旧脚本和历史报告。新的主报告必须同时展示两个轴，不能只按旧 composite 排序。高 `idea_quality_score` 加低 `evidence_completion_score` 会进入 `IDEA_PROMISING_EVIDENCE_MISSING`。高证据完成度但普通 idea quality 会进入 `EVIDENCE_READY`。两个轴都高但关键门槛未通过会进入 `HIGH_SCORE_BLOCKED`。

CLI 还会输出 `input_validation`。它检查必需字段、已评分维度的取值范围和门槛枚举值。输入问题会被记录为诊断信息，不会替代 `missing`、改变评分权重或自动修改状态。

## 硬门槛

每个门槛的状态只能是 `pass`、`partial`、`fail` 或 `unknown`。

卡片可以用 `gate_evidence` 将门槛映射到 evidence locator。CLI 会输出 `gate_evidence_audit`，显示哪些 `pass/partial/fail` 缺少引用。v0.3 先保留旧卡片兼容性并做诊断，严格模式会把没有引用的 `pass` 设为不可放行。

设置 `gate_evidence_mode: strict` 后，缺少 evidence locator 的非 `unknown` 门槛会直接进入 `HIGH_SCORE_BLOCKED`。`scope.scope_manifest` 可以提供真实模型、任务和独立维度 ID，评分器会优先使用去重后的 manifest 数量。`ORAL_BP_CANDIDATE` 仅允许在 `stage=draft` 时出现。

1. `duplicate_check`。最近邻工作已经把核心主张做完时直接停止或合并。
2. `nearest_prior_map`。至少有三条相关的一手工作和逐条差异，不把“没搜到”当成新颖性证明。该门槛的 `fail` 或 `unknown` 会阻断高分 idea 的研究就绪状态。
3. `causal_intervention`。存在反事实、do-style、matched-gain 或路径干预。
4. `negative_control`。有最强反例、随机干预或伪影控制。
5. `independent_holdout`。开发阶段锁定后，在未见任务、域、语言或模型上验证。
6. `strong_baseline`。同时包含朴素基线和最接近的强方法。
7. `artifact_controls`。控制长度、tokenization、解析器、数据污染、调用预算、OCR 或 judge 伪影。
8. `reproducibility`。记录模型版本、原始输出、成本、随机种子、配置和停止规则。

以下情况是硬上限。

- 核心重复，`conservative_score ≤ 40`，状态为 `STOP_OR_MERGE`。
- 没有可执行的反例或干预，`conservative_score ≤ 54`，状态为 `STOP_OR_MERGE`。
- 只有一个模型、一个任务或一个模板，且没有独立留出，`conservative_score ≤ 69`。
- 有高分但关键门槛仍为 `unknown`，只能标记为 `HIGH_SCORE_BLOCKED`，不能进入论文或 NPU 资源申请。

## 状态分层

| conservative_score | 状态 | 含义 |
|---:|---|---|
| 0–54 | `STOP_OR_MERGE` | 停止，或并入已有方向 |
| 55–69 | `OBSERVE` | 保留观察，先补最近邻和反例 |
| 70–84 | `RESEARCH_READY` | 值得继续做 CPU/API 验证 |
| 85–100 | `ORAL_BP_CANDIDATE` | 只有所有硬门槛通过才可使用此标签 |

`ORAL_BP_CANDIDATE` 额外要求 `N0 >= 7`，两个模型家族、两个任务族、第三独立维度、独立留出、因果干预和强基线都已经通过。机制因果性、因果干预或可证伪性为 `fail/unknown` 时，高质量低证据卡片不能使用 `IDEA_PROMISING_EVIDENCE_MISSING`，而应保留为阻断状态。否则降级为 `HIGH_SCORE_BLOCKED`。

### 门槛审计输出

CLI 输出的 `status_layers` 会显式记录 `failed_gates`、`unknown_gates`、`partial_gates` 和 `blocking_gates`。其中 `blocking_gates` 只包含关键门槛中的 `fail` 或 `unknown`，用于生成下一步补证据清单。`partial_gates` 会保留在审计记录中，但不会单独触发阻断。这样高分 idea 的 `HIGH_SCORE_BLOCKED` 状态可追溯到具体证据缺口。

## 批量候选 ledger 兼容

`experiments/ledger_to_cards.py` 可以把 overnight Markdown ledger 转成带 `cards` 数组的 JSON envelope。每张卡保留 `ledger_diagnostics`，其中包括 `missing`、`coverage`、`blocking_gates`、`evidence_level`、证据原文和下一步反例。`p_idea.py batch` 会识别这个 envelope，不需要手工拆分卡片，评分结果也会保留这些来源诊断。

证据层级按以下顺序记录：

1. `missing`。没有可审计结果，或 ledger 只给出计划。
2. `mock_only`。mock、合成或占位信号，不能称作真实验证。
3. `single_model`。一个模型家族或一个模型上的结果。
4. `cross_model`。至少两个模型家族上的结果，仍需检查任务外部有效性。
5. `real_task`。真实任务或生产约束下的可审计结果，仍需独立留出和因果门槛。

未能从 ledger 明确分类时记为 `unclassified`。转换器只报告 token overlap 的 alias/merge 候选，不自动删除或合并任何方向。候选卡的分数保持 `missing`，门槛保持 `unknown`，直到有明确证据写回卡片。

### 应用型 idea 的 code-only 执行合同

应用型卡片使用 `idea_type: application` 和 `execution_mode: code_only`。卡片必须提供 `application_audit`，其中包含可运行脚本的路径与命令、输入、指标、baseline、负对照和停止条件。这个合同用于确保 idea 可以用脚本和固定输入完成离线验证。`hardware_demo_required` 必须为 `false`，实机演示不属于 evidence gate，也不会因为没有演示而自动降低证据等级。应用价值和安全/评测价值仍在不同字段中分别记录。

### v0.2 revision note

`closest_prior.minItems = 3` 是结构约束，不等于已经找到三条证据充分的近邻工作。ledger 转换器会记录真实的 `closest_prior_source_count` 和占位数量。建议增加 `evaluation_surface` 字段，显式记录模型家族、任务家族和第三独立维度。字段缺失时保持 `status: missing`。

## 评审流程

1. **结构化 idea 卡片**。固定问题、机制、最接近工作、可证伪预测、最小实验和停止条件。
2. **独立创新评审**。至少两名不同模型家族的评审分别填写 `N0`，不先看对方分数。
3. **最近邻红队**。专门搜索最接近的工作，记录支持和反驳证据。
4. **实验红队**。只检查干预、负对照、留出、强基线和伪影控制。
5. **合并报告**。报告中保留每个维度的证据、缺失项、评审分歧和权重敏感性。
6. **阶段更新**。idea、pilot、draft 三个阶段分别重算。旧分数保留，不覆盖历史。

### 多 idea 的比较方式

单个 idea 得分之外，保留两种比较报告。

- **点评报告**。每个 idea 单独给出维度分数、证据和停止条件。
- **成对报告**。只比较一对 idea 的同一维度，先做 A/B，再做 B/A，记录胜、平、负和分歧原因。

不要把一批 idea 直接按一个总分排序。先做最近邻去重，再做成对比较。这样可以发现“总分接近但机制不同”的方向，也能防止一个评审模型的分数尺度决定整个队列。

## 公平性和解释边界

- 不用 venue、作者、机构、引用量或模型名声给 idea 加分。
- “没有超过 SOTA”“方法太简单”“结果为负”“只测一种语言”本身不能作为硬伤。只有当这些事实直接破坏当前 claim 时，才记录为相关证据。
- 负结果可以提高机制可信度，但不能自动提高创新性。
- 分数是资源筛选用的序数量表，不是心理测量，也不是录用概率。
- 缺失证据与低分严格区分。任何聚合分数都必须附 `coverage` 和证据清单。

## 对当前研究队列的使用规则

现有十项验证队列先按这套机制重算，不再凭“看起来有意思”继续开新线。只有达到 `RESEARCH_READY` 且没有关键门槛失败的方向继续 CPU/API pilot。达到 `ORAL_BP_CANDIDATE` 前，不写成 Best Paper/Oral 级结论，也不启动 NPU。

## 来源和吸收内容

- P-Accept 4.2 的 `novelty_system_prompt.md`。吸收了三路由、Q1–Q4、核心轴、分析通道双门槛、先驱加分和三类惩罚。
- [ScholarEval evaluation framework](https://github.com/K-Dense-AI/claude-scientific-writer/blob/main/.claude/skills/scholar-evaluation/references/evaluation_framework.md)。吸收了 soundness/contribution 分离、证据可追溯、missingness、uncertainty、独立评分和权重敏感性。
- [research-hound evaluation guide](https://github.com/AlveeeRahman/research-hound/blob/main/guides/evaluation.md)。吸收了“先定义 construct、再定义 criteria”和不把 composite score 当作决策结论。
- [RISE project evaluation rubric](https://github.com/bhanneke/RISE/blob/main/projects/EVALUATION.md)。吸收了有界整数评分、逐项 justification、narrative positioning 和 limitations 字段。
- [Meet-Reviewer-2 reviewing rubric](https://github.com/xf686/Meet-Reviewer-2/blob/main/skills/paper-redteam/references/reviewing-rubric.md)。吸收了 novelty delta、claim–evidence 对齐、强基线、混淆变量、独立留出和公正性防火墙。
- [InnoEval paper notes and code pointer](https://github.com/zhaoyang97/Paper-Notes/blob/main/docs/ICML2026/llm_evaluation/innoeval_on_research_idea_evaluation_as_a_knowledge-grounded_multi-perspective_r.md)。吸收了 idea 六元组、论文/网页/代码的异构检索、证据接地、五维解耦评审、多人格委员会，以及点评、成对和分组比较三种输出。

本版本是内部研究筛选工具，尚未通过跨项目的人类标注校准。后续需要用已知 pilot 结果和独立评审做权重敏感性与一致性检查。
## External abstract-only validation

The ICLR 2026/2027 full-corpus experiment is documented in
`docs/abstract_screen_protocol.md`. It uses an explicit blind allow-list and
keeps the abstract-only structural score diagnostic-only until an independent
originality calibration is available. Reviewer averages are held-out overall
ratings, not human innovation labels.

