# Contamination-Matched Gain Controls
# 污染匹配增益对照：工作流与公开评审流程对比

## 1. 当前 idea 的一页结论 / One-page result

**Idea:** `contamination_matched_gain_controls`

| 输出 | 当前值 | 含义 |
|---|---:|---|
| Idea Quality Score | **72.9/100 = 72.9%** | Idea 本身的创新性、机制、可证伪性、价值和可行性 |
| Evidence Completion Score | **77.0/100 = 77.0%** | 证据完成度，包括干预、留出、强基线、负控、伪影控制和复现 |
| Evidence gate status | **partial** | 证据组件已有覆盖，但仍有 partial 门槛，不能理解为全部通过 |
| N0 | **7.0/10 = 70%** | P-Accept Innovation Index 的创新性分量，不是接收概率 |
| Legacy composite | **72.5/100 = 72.5%** | 旧版兼容分数，只作诊断，不作唯一主排序 |
| Current status | **HIGH_SCORE_BLOCKED** | 分数不错，但硬门槛尚未全部通过 |

当前阻断点是独立留出、第二检测器家族、强基线和部分伪影控制仍需要可审计证据。图中的流程把这些缺口放在“压力测试证据”和“硬门槛”之后，避免把高质量 idea 误当成已经验证的结果。

The current blockers are auditable evidence for an independent holdout, a second detector family, strong baselines, and some artifact controls. A high quality score cannot override these gates.

## 2. 工作流图 / Workflow diagram

![P-Idea workflow for contamination-matched gain controls](../output/figures/contamination_matched_gain_controls_workflow.png)

可下载矢量版本：[SVG workflow](../output/figures/contamination_matched_gain_controls_workflow.svg)。

### 图中每一步对应什么 / What each stage means

1. **定义主张 / Define the claim**
   - 把“污染带来的增益”写成可计算的 estimand。
   - 预先写出什么结果会证伪主张。
2. **构造匹配对照 / Build matched pairs**
   - 清洁数据和污染数据要匹配增益、数据规模、格式、训练预算。
   - 同时保留随机干预、格式扰动等负对照。
3. **运行干预矩阵 / Run the intervention matrix**
   - 至少记录模型家族、任务家族、随机种子、版本、提示词和成本。
4. **估计因果效应 / Estimate the causal effect**
   - 使用配对差分或 difference-in-differences，检查检测率、误报率和任务性能是否保持。
5. **压力测试证据 / Stress-test evidence**
   - 增加跨语言、跨时间或跨来源的独立留出。
   - 增加第二检测器家族、最强近邻基线、伪影控制和复现记录。
6. **应用硬门槛 / Apply hard gates**
   - 因果干预、负控、独立留出、强基线和复现记录必须达到协议要求。
   - `missing` 不等于 0，也不等于已验证。
7. **形成资源决策 / Form the resource decision**
   - 证据未完成但 idea 质量高，标记 `IDEA_PROMISING_EVIDENCE_MISSING`。
   - 关键门槛失败或重复，标记 `STOP_OR_MERGE`。
   - 全部门槛通过后，才可能进入 `RESEARCH_READY` 或 `ORAL_BP_CANDIDATE`。

## 3. 公开流程对比 / Public workflow comparison

下面的项目不是同一个评分器。它们分别代表文献接地、构念与证据审计、多代理 idea 评估、项目矩阵评分和论文红队。P-Idea 只吸收可迁移的流程部件，并保留自己的双轴分数和硬门槛。

| 来源 / Source | 原流程 / Their workflow | P-Idea 借鉴 / Adopted in P-Idea | P-Idea 的差异 / Difference |
|---|---|---|---|
| [ScholarEval](https://arxiv.org/abs/2510.16234) 和 [evaluation framework](https://github.com/K-Dense-AI/claude-scientific-writer/blob/main/.claude/skills/scholar-evaluation/references/evaluation_framework.md) | 用检索增强证据评估 **soundness** 和 **contribution**，并用专家标注 idea 数据集检查覆盖率。 | 最近邻证据、证据定位、soundness/贡献分离、missing 与 uncertainty。 | P-Idea 增加机制因果性、负对照、独立留出、强基线和伪影控制。它是离线协议，不复现 ScholarEval 的检索模型或实验结论。 |
| [InnoEval](https://arxiv.org/abs/2602.14367) 和 [官方代码](https://github.com/zjunlp/InnoEval) | 先把 idea 抽成六元组和时间戳，再做论文/网页/代码的异构深度搜索、细粒度 grounding、多视角评审委员会，输出单 idea、成对和分组报告。 | 结构化 idea、证据接地、评审角色分离、单 idea/成对/批量输出。 | P-Idea 不把多代理意见直接当真值，增加 machine-readable gates、coverage、双轴分离和阶段性更新。 |
| [research-hound evaluation guide](https://github.com/AlveeeRahman/research-hound/blob/main/guides/evaluation.md) | 先定义 construct，再定义 criteria；建立证据记录；独立评分；运行 traceability、agreement 和 weight-sensitivity 检查。 | 构念先行、证据 manifest、missing 与 not-applicable 区分、评审分歧和权重敏感性。 | P-Idea 面向大模型研究 idea，并把“可验证机制”作为硬门槛，给出 `HIGH_SCORE_BLOCKED` 等资源状态。 |
| [RISE project evaluation rubric](https://raw.githubusercontent.com/bhanneke/RISE/main/projects/EVALUATION.md) | 每个维度使用有界整数分数和一句 justification，生成 radar chart 与 comparison matrix，并保存 scored date、定期重评分。 | 有界量表、逐项理由、图表化输出、版本化重评分。 | RISE 评的是科研系统/项目景观。P-Idea 评的是单个 LLM idea，并把 evidence completion 作为独立轴而不是项目成熟度单项。 |
| [Meet-Reviewer-2 rubric](https://github.com/xf686/Meet-Reviewer-2/blob/main/skills/paper-redteam/references/reviewing-rubric.md) | 以 soundness、clarity、significance、originality 四维审稿，重点检查强基线、ablation、统计、混淆变量、过度承诺、复现、related work 和 claim–evidence 对齐。 | 反方审查、最强基线、混淆变量、claim–evidence 对齐、novelty delta 和停止条件。 | P-Idea 把论文阶段的红队检查提前到 idea 阶段，并要求干预和独立留出，不能只写“建议补实验”。 |
| [ICLR 2026 Reviewer Guide](https://iclr.cc/Conferences/2026/ReviewerGuide) | 读全文、定位目标和相关工作、回答四个核心问题、写初评、讨论/答辩后更新最终建议。 | 问题—动机—证据—意义四问，保留 reviewer 分歧与阶段性更新。 | ICLR 的建议面向完整论文和会议决策，P-Idea 只做前置资源筛选，不输出 `P(Accept)`。 |

## 4. 对当前 idea 的学习重点 / What to learn from the comparison

- **先找证据，再给分**。ScholarEval 和 research-hound 都把“找不到”与“低质量”分开。当前 idea 的独立留出缺口应写成 `missing/partial`，不能填成 0 后假装完成。
- **不要把一个总分当成结论**。InnoEval 的多维评审和 P-Idea 的双轴都说明 novelty、机制和证据完成度需要分开看。
- **反方优先找破坏主张的对照**。Meet-Reviewer-2 的混淆变量清单对应本 idea 的 matched-gain controls、长度/格式伪影和强基线。
- **重新评分应留下历史**。RISE 的版本化重评分适合当前队列。新实验只更新当前快照，并保留旧分数和证据变化。
- **最终状态由门槛决定**。当前 idea 的 72.9% 质量分和 77.0% 证据完成度说明它值得做最小验证，但不能越过 `HIGH_SCORE_BLOCKED`。

## 5. 当前不完美之处 / Current limitations

这些公开项目提供了可迁移的流程部件。它们的评分结果、数据集和验证结论不能直接证明 P-Idea 已经具备跨项目的量表有效性。

1. **构念有效性尚未建立 / Construct validity is not established**
   - `idea_quality_score` 和 `evidence_completion_score` 是内部开发量表，尚未经过足够的人类专家标注、认知访谈和跨领域验证。
2. **双轴仍可能重复计分 / The two axes can still be correlated**
   - 机制、可证伪性、因果干预和负对照之间存在关联。分开报告减少了混淆，但不保证统计独立。
3. **硬门槛有阶段偏差 / Hard gates can be phase-dependent**
   - idea 阶段通常没有完整实验。过早要求独立留出和强基线可能压低资源有限但值得探索的方向，过松又会放行没有机制证据的高分卡片。
4. **指标可能被优化 / Metrics can be gamed**
   - 研究者可以针对 matched-gain、负控或 coverage 字段设计输入。下一轮需要盲法审计、隐藏对照和预先锁定的停止规则。
5. **最近邻检索不是新颖性证明 / Prior-search coverage is not proof of novelty**
   - 搜索范围、术语、语言和数据库访问会影响近邻结果。`nearest_prior_map` 应保留来源范围和搜索日期。
6. **百分比不是概率 / Percentages are descriptive**
   - 72.9% 和 77.0% 是当前证据快照下的有界序数量表，不代表论文接收概率、成功概率或跨项目可比的绝对量。
7. **外部验证仍然有限 / External validation is limited**
   - ICLR 公开评审对照只能做诊断，不能替代真实 pilot 结果和专家判断。公开评审本身也受到年份、主题、评审噪声和选择偏差影响。
8. **门槛证据引用仍需加强 / Gate evidence references need hardening**
   - 当前卡片的 gate 状态可以先记录为 `pass/partial/fail/unknown`，但旧卡片未必附有逐门槛 evidence ID。`evidence_gate_status` 已把“覆盖率完整”和“门槛全部通过”分开，下一步仍应为每个 gate 增加 evidence locator 并在严格模式下阻断无引用的 `pass`。

## 6. 建议的校准计划 / Calibration plan

1. 由不同背景的专家对同一批 idea 进行盲法双评，记录逐维分数、证据引用和分歧原因。
2. 对已经完成 pilot 的 idea 建立 outcome label，包括机制是否成立、反例是否出现、是否需要合并或停止。
3. 在看到 outcome 之前冻结一版权重和门槛，随后做一次预注册的权重敏感性分析。
4. 使用跨项目留出评估排序稳定性和状态校准，避免只在当前 1000+ 卡片上自我验证。
5. 每次从 `idea` 到 `pilot` 或 `draft` 重新评分，同时保留旧快照和证据变更日志。
6. 只在校准报告显示一致性和决策有用性后，才考虑调整权重。调整必须记录原因、代码版本和受影响卡片。

## 7. 当前全量快照的警示 / Current full-queue warning

最新 v0.3 快照包含 1,271 个唯一 ID。按严格质量排序保护后，当前可行动的质量排序候选为 **0**。排除原因是 249 个 novelty-only、216 个输入校验失败、806 个质量覆盖率低于 0.85。这个结果首先说明当前批量卡片的结构和证据覆盖还不够完整，不能被解读成“所有方向都没有价值”。

The strict filter is intentionally conservative. It prevents incomplete or malformed cards from appearing in a Top-20 list, but it also means the next engineering task is to repair card completeness and evidence locators before comparing research directions.

## 8. 运行位置 / Files

- 图像 / PNG: `output/figures/contamination_matched_gain_controls_workflow.png`
- 矢量图 / SVG: `output/figures/contamination_matched_gain_controls_workflow.svg`
- 当前单 idea 双语评分 PDF: `output/pdf/contamination_matched_gain_controls_score_report_bilingual_dark_text_v2.pdf`
- 双轴机器结果: `outputs/DUAL_AXIS_UNIFIED_REEVALUATION.json`
- 协议全文: `docs/protocol.md`

本页和图只描述当前证据快照，不把分数解释成论文接收概率。
