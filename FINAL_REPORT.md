# P-Idea v0.2 最终报告

## 交付内容

- `p_idea.py`：依赖标准库的离线 CLI，支持 `template`、`score`、`batch`、`compare`。
- `schema.json`：idea 输入卡片的 JSON Schema。
- `README.md`：协议说明、命令、状态和使用约束。
- `RESEARCH_NOTES.md`：ScholarEval、InnoEval、research-hound、RISE、Meet-Reviewer-2 的公开来源、可复用机制和限制。
- `tests/test_p_idea.py`：8 个离线单元与 CLI smoke tests。
- `examples/current_examples.json`：两个当前方向的输入样例。
- `examples/current_results.json`：对应的当前证据下 provisional 结果。

## 协议边界

P-Idea 只评估大模型研究 idea 的创新性和前置研究准备度。`p_accept_innovation.score_0_10` 是 P-Accept 创新性部分的拆分值，不能解释为完整论文的 `P(Accept)`。输出固定包含 `score_is_not_p_accept: true`，idea 阶段不产生接收概率。

评分卡保留三路由和字段 `new_problem`、`new_paradigm`、`insight`、`new_scenario`、`new_algorithm`、`field_impact`、`pioneer_bonus`，并记录 `textbook_assembly_exercise`、`artificial_closed_assumption_tautology`、`zero_gain_overcomplexity` 三类惩罚。机制因果性、可证伪性、负对照、独立留出、跨任务外部有效性、强基线、伪影控制、可复现性是独立门槛。

评分结果区分 `missing` 和观测到的数值 0，报告 `coverage`、`raw_score`、`conservative_score`、权重敏感性和评审分歧。状态集合为 `STOP_OR_MERGE`、`OBSERVE`、`RESEARCH_READY`、`HIGH_SCORE_BLOCKED`、`ORAL_BP_CANDIDATE`。最后一个状态要求至少两个模型家族、两个任务家族、三个独立维度、独立留出、因果干预、强基线和全部硬门槛通过。

## 当前样例结果

以下分数只代表样例文件中现有证据，属于 provisional result。

| idea | Innovation Index | conservative_score | coverage | 状态 | 主要阻断项 |
| --- | ---: | ---: | ---: | --- | --- |
| contamination matched-gain controls | 7/10 | 72.5 | 1.00 | `HIGH_SCORE_BLOCKED` | 仅 1 个模型家族，独立维度不足，部分门槛仍为 `partial/unknown` |
| internal mechanism identifiability | 8/10 | 55.0 | 1.00 | `OBSERVE` | 运行时和跨模型/跨任务证据未完成，负对照、独立留出、强基线等未证实 |

高创新性不会自动升级状态。缺少硬门槛时，分数只表示当前证据的筛选信号，不能替代实验结果。

## 验证命令

在 `p-idea` 目录执行：

```powershell
& 'D:\Anaconda\python.exe' -m unittest discover -s tests -v
& 'D:\Anaconda\python.exe' .\p_idea.py batch --input .\examples\current_examples.json --output .\current_results.json
& 'D:\Anaconda\python.exe' .\p_idea.py compare --input .\examples\current_examples.json --output .\pairwise_results.json
```

当前测试结果为 8/8 通过，主包和 repo 镜像均已运行。样例卡片通过 JSON Schema 校验。CLI 不联网、不启动 NPU、不连接 910C2，也不提交 NPU 工单。

## 已知限制

1. 当前权重和阈值是内部协议初值，尚未完成心理测量学或真实投稿结果校准。
2. 离线 CLI 不会自动发现最近邻文献，`closest_prior` 和 evidence id 需要由输入卡片提供。
3. 当前样例的 `coverage=1.00` 表示评分维度已填写，不表示所有硬门槛已通过。门槛状态仍由 gates 和 scope 单独决定。
4. 评审分歧统计依赖输入的 reviewer ratings，缺少双评审时会报告 `not_recorded`。
5. 成对比较是诊断和排序辅助，不能替代证据门槛，也不产生接收概率。

## 下一步校准计划

1. 为每个 idea 保存版本化证据包，记录文献快照、实验计划、负对照和独立留出结果。
2. 在至少两个模型家族和两个任务家族上进行盲评，记录单项分歧、跨模型稳定性和状态迁移。
3. 用人工双评与实际 pilot 成败做外部校准，估计权重敏感性、阈值稳定性和误阻断率。
4. 对 matched-gain controls 和 internal mechanism identifiability 追加独立维度、强基线、因果干预与伪影控制，再重新运行同一版本 CLI。
5. 只有在上述证据闭环后，才考虑把状态升级为 `ORAL_BP_CANDIDATE`。该状态仍然不是论文 `P(Accept)`。


## Gemini / Antigravity audit

The local Antigravity CLI was found at `E:\Antigravity\CLI\agy.exe`, version 1.6.4, but it required interactive Google authentication and produced no model output. Separately, the local `adrs-gemini.cmd` gateway completed three role-separated Gemini reviews with reported model `gemini-4-carbon` for innovation, mechanism/causal, and experiment design. The strongest-opposition gateway round failed the wrapper model-version check. Those three memos were compared against the deterministic queue. They suggested future evidence-coverage and claim-class fields, but did not justify changing v0.2 weights, gates, statuses, or the 14-item results.

## Queue artifacts

- `CURRENT_QUEUE_EVALUATION.md` contains the 14-direction report with dimension evidence, gates, decisions, next minimum validation, and merge groups.
- `examples/current_queue_cards.json` is the input card set.
- `examples/current_queue_scores.json` is the deterministic batch output.
- `examples/current_queue_pairwise.json` is the pairwise audit output.
- `examples/current_queue_evaluation.json` is the structured report index.

## Gemini / Antigravity audit

GEMINI_AUDIT.md records CLI discovery, three completed Gemini role reviews, one authentication-only Antigravity check, one failed strongest-opposing gateway round, and the decision to keep v0.2 weights/statuses unchanged pending calibration. The completed reviews support a future v0.3 split between rubric coverage and evidence coverage, claim-class gates, stage-tiered gates, and an INSUFFICIENT_EVIDENCE distinction. They did not justify changing current results.




