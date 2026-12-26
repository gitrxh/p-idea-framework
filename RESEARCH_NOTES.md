# 公共项目研究笔记（P-Idea 参考）

本文件只记录可由公开仓库或论文页面核对的机制。它们用于设计 P-Idea 的前置筛选协议，不构成对任何项目性能的独立复现，也不把外部项目的结果转写为 P-Idea 的验证结果。

## 1. ScholarEval

- 官方仓库：[skai-research/ScholarEval](https://github.com/skai-research/ScholarEval)
- 论文：[ScholarEval: Research Idea Evaluation Grounded in Literature](https://arxiv.org/abs/2510.16234)
- 公开材料描述的核心是检索增强的 idea 评估，拆成 soundness（方法基于现有文献的经验有效性）和 contribution（相对先前工作的推进程度）。
- 仓库同时发布 ScholarIdeas，包含 117 个跨 AI、神经科学、生物化学、生态学的专家标注 idea，按多条 rubric 组织，并提供 coverage、reference invalidity、actionability、depth、evidence support 等评估脚本。
- 可复用到 P-Idea 的协议点
  1. 先建立文献证据包，再打分，避免把“模型记忆中的新颖”当作 novelty 证据。
  2. 记录每个 rubric 的 evidence id、覆盖率和引用失效情况。
  3. 把 soundness 与 contribution 分开，映射到 P-Accept 的方法可信度路由和创新性路由。
- 边界
  - 公开仓库依赖检索服务和模型网关，P-Idea 的离线 CLI 不会假装复现其在线检索。
  - 该框架强调 soundness/contribution，未直接提供 P-Accept 所需的 `new_problem/new_paradigm/insight/new_scenario/new_algorithm/field_impact/pioneer_bonus` 结构，P-Idea 需保留自己的评分卡。

## 2. InnoEval

- 官方仓库：[zjunlp/InnoEval](https://github.com/zjunlp/InnoEval)
- 论文页面：[ICML 2026 PMLR 页面](https://proceedings.mlr.press/v306/qiao26h.html)
- 公开 README 将 InnoEval 描述为 knowledge-grounded、multi-perspective 的 idea 评估框架。流程包括 Extraction、Research、Report Extraction、Grounding、Evaluation、Report 六类步骤。公开维度包括 clarity、novelty、validity、feasibility、significance，并支持 point-wise、group-wise、pair-wise 评估。
- 可复用到 P-Idea 的协议点
  1. 将“抽取 idea 结构”和“评估”分离，先生成可审计的 problem/method/evidence 表。
  2. 使用多角色或多视角评审，但把角色结果保留为分歧记录，而不是简单平均后丢失冲突。
  3. 同时支持单 idea、批量和成对比较，适合将成对比较作为排序稳定性检查。
  4. 将 web、代码仓库和论文证据分开登记，防止一个来源类型替代全部证据。
- 边界
  - 其公开流程是在线、多源检索型系统。P-Idea 当前实现是离线、输入证据由用户提供或预先固化，不把在线搜索结果当作自动真值。
  - 多角色“共识”仍可能共享模型偏差，因此 P-Idea 额外要求负对照、独立留出和评审分歧记录。

## 3. research-hound

- 官方仓库：[AlveeeRahman/research-hound](https://github.com/AlveeeRahman/research-hound)
- 评估指南：[guides/evaluation.md](https://github.com/AlveeeRahman/research-hound/blob/main/guides/evaluation.md)
- 仓库强调五阶段流程和可重复 CLI，包含 citation verification、claim audit、manuscript linting、rubric scoring、inter-rater agreement、weight sensitivity、traceability 等检查。评估指南明确要求区分 `rated`、`missing`、`not_applicable`，不能用零编码缺失，并要求记录证据引用、局部理由、不确定性和评审分歧。
- 可复用到 P-Idea 的协议点
  1. `missing` 与 `0` 分离。缺少因果干预或独立留出时不得伪装成“零贡献”，应降低 coverage 并触发阻断门槛。
  2. 计算权重敏感性和顺序不稳定性，避免单组权重把边界 idea 排名锁死。
  3. 通过稳定 evidence id 做可追溯审计，报告观察证据、解释和反证。
  4. CLI 失败时 fail closed，避免无证据时给出看似精确的结论。
- 边界
  - research-hound 是方法学/写作与评估工具箱，不是专门的大模型 idea innovation index。P-Idea 只借用其可重复性和审计结构。
  - 其部分 citation verification 可联网，P-Idea 离线模式不联网，需把文献快照作为显式输入。

## 4. RISE

“RISE”在公开生态中有歧义。与 research-idea 评估最直接相关的公开仓库是：

- [bhanneke/RISE — Research Information Systems Engineering](https://github.com/bhanneke/RISE)
- 研究 ideation skill 页面：[Research ideation](https://bhanneke.github.io/RISE/skills/evoskills/research-ideation/)
- 配套 Elo 说明：[EvoSkills Elo ranking guide](https://github.com/EvoScientist/EvoSkills/blob/main/skills/research-ideation/references/elo-ranking-guide.md)

该流程公开描述了 literature grounding、按方向生成并迭代 idea、使用 innovator/pragmatist/critic 等视角，以及以四个维度（novelty、feasibility、relevance、clarity）进行三场 round-robin Elo 成对比较。可复用点是保留 pairwise 记录和排名更新过程，而不是只发布一个绝对分数。

- P-Idea 采用成对比较记录和稳定性检查，但不把 Elo 当作 Innovation Index。Elo 只用于候选排序，绝不输出完整论文 `P(Accept)`。
- RISE 仓库本身是研究信息系统知识库，不能被当作大模型 idea 评估器的实验验证。

另一个同名项目是 [Recursive Introspection (RISE)](https://cohenqu.github.io/rise.github.io/)。它研究 LLM 多轮自我修正，核心是多轮 MDP、失败后改写、奖励加权训练和多轮结果提升。若用户指的是这个 RISE，它对 P-Idea 的借鉴是把“反事实修正/失败后再评估”作为一个可选评审轮次，不能直接当作 idea novelty 证据。

## 5. Meet-Reviewer-2

- 官方仓库：[xf686/Meet-Reviewer-2](https://github.com/xf686/Meet-Reviewer-2)
- 公开 README 将其描述为模拟一个互相存在分歧的评审组，包括 champion、methodological skeptic 和 novelty-hawk area chair，并生成带草稿定位的 red-team findings 与按 impact × effort 排序的修复清单。
- 该仓库还强调将批评与 ACL 官方 H1–H17 不当批评清单对照，遇到“没有引用就说不新”“只要求 SOTA”“方法太简单”等不当批评时丢弃或降级。
- 可复用到 P-Idea 的协议点
  1. 把“实质性缺陷”和“可能被误读”分开，分别进入 hard gate 与建议项。
  2. 对每条负面结论保留定位、证据和反驳，避免无证据 veto。
  3. 输出优先级清单，帮助把筛选结果转为下一轮研究动作。
- 边界
  - 这是 red-team 工作流，不提供可校准的绝对接收概率。P-Idea 保留同样的限制，idea 阶段不会输出 `P(Accept)`。
  - 它面向完整论文草稿，P-Idea 只把其中的证据契约与反方审查前移到 idea 阶段。

## 对 P-Idea 的收敛设计

综合以上项目，P-Idea 采用以下可执行约束：

1. **证据优先**。每个分项必须引用 evidence id，缺失使用 `missing`，明确的反证或失败结果可以是数值 0。
2. **三路由保留**。Innovation Index 仍沿用 P-Accept 的 `new_problem`、`new_paradigm`、`insight`、`new_scenario`、`new_algorithm`、`field_impact`、`pioneer_bonus`，并单独记录 contamination、overclaim、dependency 等惩罚。
3. **机制门槛前置**。机制因果性、可证伪性、负对照、独立留出、跨任务外部有效性、强基线、伪影控制和可复现性均是独立字段，不允许用总分抵消硬门槛失败。
4. **分数只表示 idea 阶段证据**。报告 `raw_score`、`conservative_score`、`coverage`、敏感性区间和状态分层，绝不映射为论文 `P(Accept)`。
5. **成对比较与分歧可审计**。保留每场比较的胜负、理由、评审身份/模型家族、置信度和冲突，必要时用 Elo 只做排序辅助。
6. **高分仍可阻断**。缺少硬门槛时状态为 `HIGH_SCORE_BLOCKED`，而不是把高分直接升级为研究就绪或 oral 候选。

## 公开来源的共同局限

这些项目大多依赖 LLM 评审或在线文献检索，公开报告里的“与专家一致”不能替代 P-Idea 的本地复核。P-Idea 的 provisional result 只在当前输入证据下成立，校准计划需要后续盲评、跨模型家族复核、真实执行结果回填和独立留出。
