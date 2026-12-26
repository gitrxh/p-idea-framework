# ICLR 2026/2027 40篇样本逐篇分析

## 口径

本表复用已经完成的摘要盲评结果。IdeaScore 是 0–100。ICLR 2026 reviewer average 使用该数据集的 1–10 量表，ICLR 2027 使用公开 review 的 1–4 量表。两者量纲不同，不直接相减。排名背离使用同一年内的百分位排名差。最终决定只作为评分完成后的外部核对标签。HIGH_SCORE_BLOCKED 表示证据门槛未被摘要证明，不表示 P-Idea 预测该论文拒稿。

## 摘要

- ICLR 2026 共 20 篇，IdeaScore 与 reviewer average 的 Spearman ρ 为 0.635。
- ICLR 2027 共 20 篇，Spearman ρ 为 0.345。
- 40 篇中有 16 篇属于高分阻断但接收。
- 按同年份 IdeaScore 底部四分位定义，低分但接收有 2 篇。绝对阈值 IdeaScore ≤75 时只有 2027 的 QEI9S25Ec2。
- 2027 的高分拒稿案例说明摘要层高分不能替代独立留出、因果干预、强基线和伪影控制。

## 逐篇表
| 年份 | ID | 论文 | IdeaScore | reviewer avg | 最终决定 | P-Idea状态 | 案例类别 |
|---|---|---|---:|---:|---|---|---|
| 2026 | `GCd5v3ehmr` | MARSHAL: INCENTIVIZING MULTI-AGENT REASON-ING VIA SELF-PLAY WITH STRATEGIC LLMS | 91.0 | 6.00 | Accept (Poster) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `EQhUvWH78U` | SHOOT FIRST, ASK QUESTIONS LATER? BUILDING RATIONAL AGENTS THAT EXPLORE AND ACT LIKE PEOPLE | 89.0 | 6.67 | Accept (Oral) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `ZfdnZhOP0k` | HUBBLE: A MODEL SUITE TO ADVANCE THE STUDY OF LLM MEMORIZATION | 85.0 | 7.50 | Accept (Oral) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `uBThjlbzxS` | DOXING VIA THE LENS: REVEALING LOCATION-RELATED PRIVACY LEAKAGE ON MULTI-MODAL LARGE REASONING MODELS | 85.0 | 6.00 | Accept (Poster) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `lM3dNuwy2r` | WHAT IS PREFERENCE OPTIMIZATION DOING, HOW AND WHY? | 84.0 | 4.00 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2026 | `KxSBc0ESFU` | UNIAPL: A UNIFIED ADVERSARIAL PREFERENCE LEARNING FRAMEWORK FOR INSTRUCT-FOLLOWING Anonymous | 84.0 | 4.00 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2026 | `UYm4DvmxBj` | SPLIT-VLM: SALIENCE-GUIDED PARTITIONING TO-WARDS LOCAL COVERAGE FOR IMPORTANCE-AWARE TOKEN DROPPING IN VISION-LANGUAGE MODELS | 83.0 | 4.00 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2026 | `GECUTH82ze` | STYLITRUTH: UNLOCKING STYLIZED YET TRUTHFUL LLM GENERATION VIA DISENTANGLED STEERING | 82.0 | 4.67 | Accept (Poster) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `f9R6eIsGh1` | PRIMAL-DUAL DIRECT PREFERENCE OPTIMIZATION FOR CONSTRAINED LLM ALIGNMENT | 81.0 | 3.00 | Reject | `HIGH_SCORE_BLOCKED` | 排名明显背离 |
| 2026 | `LUhzOlwAEa` | TIR-BENCH: A COMPREHENSIVE BENCHMARK FOR AGENTIC THINKING-WITH-IMAGES REASONING | 81.0 | 4.50 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2026 | `a9dngZLqGS` | FROST: FILTERING REASONING OUTLIERS WITH AT-TENTION FOR EFFICIENT REASONING | 80.5 | 5.00 | Accept (Poster) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `SsUjdSVdUl` | CRITIQUE-RL: TRAINING LANGUAGE MODELS FOR CRITIQUING THROUGH TWO-STAGE REINFORCEMENT LEARNING | 80.5 | 5.00 | Accept (Poster) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `VgYEM6IkLZ` | REPO: DETOXIFYING LLMS VIA REPRESENTATION ERASURE-BASED PREFERENCE OPTIMIZATION | 79.5 | 3.33 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2026 | `R8A12kykPG` | FOLLOWING THE NAVIGATION: ENHANCING SMALL LANGUAGE MODELS CONTEXTUAL REASONING WITH LLM GUIDANCE | 78.5 | 5.50 | Accept (Poster) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `hkZpskx9mL` | OPTIMIZATION-BASED TRAJECTORY DEVIATION AT-TACKS IN AGENTIC LLM SYSTEMS | 77.0 | 3.50 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2026 | `bBus2TbuWY` | ADAPTIVE DECODING VIA LATENT PREFERENCE OPTIMIZATION | 76.5 | 4.00 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2026 | `rdE9qxGfIv` | MAD-LOGIC: MULTI-AGENT DEBATE ENHANCES SYMBOLIC TRANSLATION AND REASONING | 75.5 | 4.50 | Accept (Poster) | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2026 | `kPzHDirm8M` | HIGHER-ORDER COGNITIVE CHAIN-OF-THOUGHT IS ENOUGH: EVALUATION, ANALYSIS, AND OPTIMIZA-TION | 66.5 | 4.00 | Reject | `OBSERVE` | 低分且拒稿 |
| 2026 | `loP9q6E5kQ` | DISSECTING IMPLICIT CHAIN OF THOUGHT: CAN TRANSFORMERS LEARN IT SPONTANEOUSLY? | 62.5 | 3.00 | Reject | `OBSERVE` | 低分且拒稿 |
| 2026 | `viySlQiXEA` | AN APPROACH FOR LARGE LANGUAGE MODEL DEPLOYMENT IN DISTRIBUTED EDGE ENVIRONMENTS Anonymous authors Paper under double-blind review | 50.5 | 2.00 | Reject | `STOP_OR_MERGE` | 低分且拒稿 |
| 2027 | `zqc9KEjVtT` | Where Should LLM Agents Adapt at Test Time? In Context, in Weights, or Both | 97.0 | 2.67 | Accept | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2027 | `mztlVxoA85` | Carve VFM: Carving Specialists out of Generalists, Automatic Task-Specific Compression of Vision Foundation Models | 94.0 | 4.00 | Accept | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2027 | `yl1XFtnTn4` | Auditing Harness Evolution: Selected Gains, Persistent Edits, and Runtime Behavior | 92.5 | 2.25 | Accept | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2027 | `SmGx4xzBpU` | Test-Time Scaling via Error Localization | 90.0 | 2.17 | Reject | `HIGH_SCORE_BLOCKED` | 高分但拒稿 |
| 2027 | `UeqjOP0eqf` | Tracing Arrow-of-Time: Diagnosing and Addressing Temporal Information Loss in Video-LLMs | 88.0 | 2.33 | Reject | `HIGH_SCORE_BLOCKED` | 高分但拒稿 |
| 2027 | `13FlZnpjSN` | Attention-Derived Memory-Use Traces for Agent Memory Refinement | 88.0 | 2.75 | Accept | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2027 | `01xQfhQPAk` | Can LLMs Learn to Reason Robustly under Noisy Labels? | 88.0 | 3.33 | Reject | `HIGH_SCORE_BLOCKED` | 高分但拒稿 |
| 2027 | `002z9w7Cev` | Task-Oriented Memory Compilation: Executable State Representations for Long-Context Language Models | 87.0 | 2.33 | Reject | `HIGH_SCORE_BLOCKED` | 高分但拒稿 |
| 2027 | `bDk97oNoCj` | Unbundling the Vision Encoder in Multimodal LLMs | 87.0 | 3.00 | Accept | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2027 | `zxN7uhwRY0` | RepRSI: Can Internal Learning Progress Guide Recursive Self-Improvement? | 83.0 | 2.00 | Reject | `HIGH_SCORE_BLOCKED` | 排名明显背离 |
| 2027 | `1gTlmbMVek` | Instruction Retrieval at Inference Time for Small Language Models | 81.5 | 2.00 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2027 | `2NYg6XW9mZ` | SeekJudge: A Practical Reward Framework for Reinforcement Learning in Computer-Use Agents | 80.5 | 2.33 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2027 | `A45WQo73BD` | Doing More with Less Tokens: Hierarchical Reinforcement Learning for Efficient Coding Agents | 78.5 | 2.40 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2027 | `0XYSiwbjue` | GHGPO: Finite-Budget Graph-Hit Credit Assignment for Multi-turn Agentic Tasks | 77.5 | 3.00 | Accept | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2027 | `UdK5PffTBI` | Sparse RL Relaxation for LLM Reasoning | 76.5 | 2.25 | Reject | `HIGH_SCORE_BLOCKED` | 常规 |
| 2027 | `1BGsVqZmAl` | AbridgeKV: Compressing Long Reasoning into the KV Cache of Learned Pause Tokens | 75.5 | 2.67 | Reject | `HIGH_SCORE_BLOCKED` | 排名明显背离 |
| 2027 | `zvlokcL4Sk` | HAPRL: Human-Anchored Process Reinforcement Learning for Visual Search Agent | 72.5 | 2.33 | Reject | `HIGH_SCORE_BLOCKED` | 低分且拒稿 |
| 2027 | `QEI9S25Ec2` | Scaling to Tens of Thousands of Test-Time Iterations with Loop-Native Attention Residuals | 72.5 | 2.67 | Accept | `HIGH_SCORE_BLOCKED` | 高分阻断但接收 |
| 2027 | `2XDUbuZOTH` | Kronecker Delta Rule for Long Context Linear Attention | 70.5 | 2.00 | Reject | `HIGH_SCORE_BLOCKED` | 低分且拒稿 |
| 2027 | `0GRFyS79go` | Typed Retry Trajectories: Structuring Agent Context for Tool-Use Recovery | 66.5 | 1.00 | Reject | `OBSERVE` | 低分且拒稿 |

## 重点案例

### 高分阻断但接收

- ICLR 2026 `GCd5v3ehmr` MARSHAL: INCENTIVIZING MULTI-AGENT REASON-ING VIA SELF-PLAY WITH STRATEGIC LLMS。IdeaScore 91.0，reviewer average 6.00，决定 Accept (Poster)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.12。
- ICLR 2026 `EQhUvWH78U` SHOOT FIRST, ASK QUESTIONS LATER? BUILDING RATIONAL AGENTS THAT EXPLORE AND ACT LIKE PEOPLE。IdeaScore 89.0，reviewer average 6.67，决定 Accept (Oral)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.00。
- ICLR 2026 `ZfdnZhOP0k` HUBBLE: A MODEL SUITE TO ADVANCE THE STUDY OF LLM MEMORIZATION。IdeaScore 85.0，reviewer average 7.50，决定 Accept (Oral)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.12。
- ICLR 2026 `uBThjlbzxS` DOXING VIA THE LENS: REVEALING LOCATION-RELATED PRIVACY LEAKAGE ON MULTI-MODAL LARGE REASONING MODELS。IdeaScore 85.0，reviewer average 6.00，决定 Accept (Poster)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.00。
- ICLR 2026 `GECUTH82ze` STYLITRUTH: UNLOCKING STYLIZED YET TRUTHFUL LLM GENERATION VIA DISENTANGLED STEERING。IdeaScore 82.0，reviewer average 4.67，决定 Accept (Poster)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.00。
- ICLR 2026 `a9dngZLqGS` FROST: FILTERING REASONING OUTLIERS WITH AT-TENTION FOR EFFICIENT REASONING。IdeaScore 80.5，reviewer average 5.00，决定 Accept (Poster)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.25。
- ICLR 2026 `SsUjdSVdUl` CRITIQUE-RL: TRAINING LANGUAGE MODELS FOR CRITIQUING THROUGH TWO-STAGE REINFORCEMENT LEARNING。IdeaScore 80.5，reviewer average 5.00，决定 Accept (Poster)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.25。
- ICLR 2026 `R8A12kykPG` FOLLOWING THE NAVIGATION: ENHANCING SMALL LANGUAGE MODELS CONTEXTUAL REASONING WITH LLM GUIDANCE。IdeaScore 78.5，reviewer average 5.50，决定 Accept (Poster)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.45。
- ICLR 2026 `rdE9qxGfIv` MAD-LOGIC: MULTI-AGENT DEBATE ENHANCES SYMBOLIC TRANSLATION AND REASONING。IdeaScore 75.5，reviewer average 4.50，决定 Accept (Poster)，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.37。
- ICLR 2027 `zqc9KEjVtT` Where Should LLM Agents Adapt at Test Time? In Context, in Weights, or Both。IdeaScore 97.0，reviewer average 2.67，决定 Accept，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.30。
- ICLR 2027 `mztlVxoA85` Carve VFM: Carving Specialists out of Generalists, Automatic Task-Specific Compression of Vision Foundation Models。IdeaScore 94.0，reviewer average 4.00，决定 Accept，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.05。
- ICLR 2027 `yl1XFtnTn4` Auditing Harness Evolution: Selected Gains, Persistent Edits, and Runtime Behavior。IdeaScore 92.5，reviewer average 2.25，决定 Accept，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.57。
- ICLR 2027 `13FlZnpjSN` Attention-Derived Memory-Use Traces for Agent Memory Refinement。IdeaScore 88.0，reviewer average 2.75，决定 Accept，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.05。
- ICLR 2027 `bDk97oNoCj` Unbundling the Vision Encoder in Multimodal LLMs。IdeaScore 87.0，reviewer average 3.00，决定 Accept，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.25。
- ICLR 2027 `0XYSiwbjue` GHGPO: Finite-Budget Graph-Hit Credit Assignment for Multi-turn Agentic Tasks。IdeaScore 77.5，reviewer average 3.00，决定 Accept，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.53。
- ICLR 2027 `QEI9S25Ec2` Scaling to Tens of Thousands of Test-Time Iterations with Loop-Native Attention Residuals。IdeaScore 72.5，reviewer average 2.67，决定 Accept，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.52。

### 低分但接收

按绝对阈值 IdeaScore <80，有 4 篇。按同年份 IdeaScore 底部四分位，则其中 2 篇属于底部四分位。

- ICLR 2026 `rdE9qxGfIv` MAD-LOGIC，IdeaScore 75.5，reviewer average 4.50，Accept (Poster)。
- ICLR 2026 `R8A12kykPG` Following the Navigation，IdeaScore 78.5，reviewer average 5.50，Accept (Poster)。
- ICLR 2027 `QEI9S25Ec2` InfiLoop，IdeaScore 72.5，reviewer average 2.67，Accept。
- ICLR 2027 `0XYSiwbjue` GHGPO，IdeaScore 77.5，reviewer average 3.00，Accept。

它们都仍是 `HIGH_SCORE_BLOCKED`。这是排序层的低分接收样本，不是硬门槛层误放行。

### 高分但拒稿

- ICLR 2027 `SmGx4xzBpU` Test-Time Scaling via Error Localization。IdeaScore 90.0，reviewer average 2.17，决定 Reject，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.60。
- ICLR 2027 `UeqjOP0eqf` Tracing Arrow-of-Time: Diagnosing and Addressing Temporal Information Loss in Video-LLMs。IdeaScore 88.0，reviewer average 2.33，决定 Reject，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.28。
- ICLR 2027 `01xQfhQPAk` Can LLMs Learn to Reason Robustly under Noisy Labels?。IdeaScore 88.0，reviewer average 3.33，决定 Reject，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.20。
- ICLR 2027 `002z9w7Cev` Task-Oriented Memory Compilation: Executable State Representations for Long-Context Language Models。IdeaScore 87.0，reviewer average 2.33，决定 Reject，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.15。

### 排名明显背离

- ICLR 2026 `f9R6eIsGh1` PRIMAL-DUAL DIRECT PREFERENCE OPTIMIZATION FOR CONSTRAINED LLM ALIGNMENT。IdeaScore 81.0，reviewer average 3.00，决定 Reject，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.45。
- ICLR 2027 `zxN7uhwRY0` RepRSI: Can Internal Learning Progress Guide Recursive Self-Improvement?。IdeaScore 83.0，reviewer average 2.00，决定 Reject，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 +0.40。
- ICLR 2027 `1BGsVqZmAl` AbridgeKV: Compressing Long Reasoning into the KV Cache of Learned Pause Tokens。IdeaScore 75.5，reviewer average 2.67，决定 Reject，状态 HIGH_SCORE_BLOCKED。同年份分位排名差 -0.45。


## 重点案例分析

### 高分阻断但接收

这类样本不是状态错误。摘要提供了较强创新和实验线索，但没有逐项证明 P-Idea 的硬门槛。2026 的 MARSHAL、Shoot First、Hubble 和 Doxing，以及 2027 的 test-time adaptation、Auditing Harness Evolution、Attention-Derived Memory-Use Traces、Unbundling the Vision Encoder 和 Carve VFM 都属于这一类。它们的共同点是摘要中可见多任务、多个模型或控制实验，但 independent holdout、causal intervention、artifact controls 和 reproducibility 仍有至少一项为 unknown。

### 低分但接收

- ICLR 2026 MAD-LOGIC 的 IdeaScore 为 75.5，reviewer average 为 4.50，最终为 Accept (Poster)。它位于本年度 IdeaScore 底部四分位。卡片 note 明确指出多智能体 debate 的因果贡献在摘要中不清楚，因此阻断仍然合理。
- ICLR 2027 InfiLoop 的 IdeaScore 为 72.5，reviewer average 为 2.67，最终为 Accept。它位于本年度底部四分位。摘要给出了 loop residual 机制和两个任务，但独立留出与因果干预仍没有被摘要证明。

这两条是 P-Idea 排序层的假阴性样本，却不是硬门槛层的假阴性。它们提醒我们把 reviewer alignment 与 resource-readiness 分开校准。

### 高分但拒稿

- ICLR 2027 TTEL 的 IdeaScore 为 90，reviewer average 为 2.17。摘要声称 error localization、多个任务和模型，但卡片仍把因果干预、独立留出和外部有效性记为 unknown。
- ICLR 2027 Arrow-of-Time 的 IdeaScore 为 88，reviewer average 为 2.33。摘要有 encoder/projector/LLM 定位分析，但 baseline separation 只有 3，硬门槛没有完成。
- ICLR 2027 TOMC 的 IdeaScore 为 87，reviewer average 为 2.33。摘要有三类 reader 和多种 baseline，但没有可见的独立留出、因果干预和伪影控制。
- ICLR 2027 noisy-label reasoning 的 IdeaScore 为 88，reviewer average 为 3.33。摘要给出六个 ID、三个 OOD 任务和 early-correctness 现象，但复现与独立留出仍未证实。
- ICLR 2026 的 constrained DPO、preference optimization 诊断也显示相同模式。它们的创新和机制分不低，但 reviewer average 偏低，说明摘要证据容易高估成熟度。

这些案例属于摘要层的高分错配，不能直接称为 P-Idea 的“拒稿误判”，因为 P-Idea 的状态是 HIGH_SCORE_BLOCKED，其含义是要求补证据。

### 低分且拒稿

ICLR 2026 的 distributed LLM deployment、implicit CoT 和 higher-order CoT，以及 ICLR 2027 的 typed retry trajectories、KronLSTM 和 HAPRL，都同时拥有较低 IdeaScore 和较低最终 reviewer average。它们提供了一个有利的 sanity check，说明低分区并非全部由硬门槛造成。

## 结论

这 40 条样本支持把 P-Idea 看成两层机制。IdeaScore 提供一个有证据覆盖修正的资源排序信号，状态层负责阻断证据不足的高创新 idea。高分阻断但接收说明状态层比最终接收标签更保守。低分但接收说明排序层仍需更多年份和双标注校准。任何后续权重调整都应使用更大、预注册、跨年份留出样本，并记录评审分歧。

这些表格和分析不输出 P(Accept)。

