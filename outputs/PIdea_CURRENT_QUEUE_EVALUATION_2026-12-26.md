# P-Idea 当前大模型方向评测

日期为 2026-12-26。输入来自当前工作区的 14 个大模型方向卡片。分数是当前证据下的 provisional result，不是 P-Accept，也不是论文录用概率。

## 总结

- `RESEARCH_READY` 1 项
- `OBSERVE` 3 项
- `STOP_OR_MERGE` 10 项
- `ORAL_BP_CANDIDATE` 0 项

P-Idea 当前优先把资源给 **matched-gain contamination controls**。它是唯一进入 `RESEARCH_READY` 的方向，IdeaScore 为 **72.5/100**，`N0=7/10`。已有两个 benchmark、两个模型检查点和反事实控制，但第二 detector family、时间留出、跨语言固定配对和完整强基线仍未完成。

三个 `OBSERVE` 方向是 **internal mechanism identifiability**、**source arbitration** 和 **verifier budget**。它们有机制价值或较强 toy 证据，但都没有完成真实模型或独立留出闭环。其余方向先停或合并。

## 逐项结果

| 方向 | N0 | IdeaScore | coverage | 状态 | 处理 |
|---|---:|---:|---:|---|---|
| Matched-gain contamination controls | 7 | 72.5 | 1.00 | `RESEARCH_READY` | 继续最小 CPU/API 验证 |
| Verifier budget | 8 | 68.0 | 1.00 | `OBSERVE` | 从 toy 转真实固定预算 pilot |
| Source arbitration | 7 | 66.5 | 1.00 | `OBSERVE` | 只验证信源因果性，不再把行为合规当记忆因果 |
| Internal mechanism identifiability | 8 | 55.0 | 1.00 | `OBSERVE` | 修复 runtime 后做 tiny causal decoder |
| Refusal cross-lingual asymmetry | 5 | 34.5 | 0.90 | `STOP_OR_MERGE` | 并入跨语言安全子实验 |
| Multilingual confidence hidden state | 4 | 28.0 | 0.90 | `STOP_OR_MERGE` | 当前 output-layer proxy 停止 |
| Serialization format interface | 5 | 46.5 | 1.00 | `STOP_OR_MERGE` | tiny-GPT2 机制主张停止 |
| Transfer-neuron causal bridge | 7 | 20.5 | 0.30 | `STOP_OR_MERGE` | 并入内部机制可辨识性 |
| Entity–attribute binding loop | 7 | 20.5 | 0.30 | `STOP_OR_MERGE` | 并入内部机制可辨识性 |
| Shared visual evidence subspace | 7 | 19.5 | 0.30 | `STOP_OR_MERGE` | 与跨模态 task-vector 合并 |
| Cross-modal task-vector invariance | 6 | 17.0 | 0.30 | `STOP_OR_MERGE` | 等待可控 VLM 和图像反事实 |
| Data-order lag response matrix | 6 | 17.0 | 0.30 | `STOP_OR_MERGE` | 等待固定数据集训练协议 |
| Language reasoning routing collapse | 5 | 16.5 | 0.30 | `STOP_OR_MERGE` | 并入跨语言干扰组 |
| CoT cross-language causal faithfulness | 5 | 16.5 | 0.30 | `STOP_OR_MERGE` | 并入跨语言干扰组 |

机器可读结果在 [`examples/current_queue_scores.json`](../examples/current_queue_scores.json)，成对比较在 [`examples/current_queue_pairwise.json`](../examples/current_queue_pairwise.json)。

## 为什么 P-Idea 比只拆 P-Accept 创新性更好

P-Accept 的创新性部分适合回答“这个 idea 是否有新意”。它保留了 `new_problem`、`new_paradigm`、`insight`、`new_scenario`、`new_algorithm`、`field_impact`、`pioneer_bonus` 和三类惩罚。

P-Idea 额外回答四个资源决策问题。

1. 机制能否被干预，而不是只有相关性。
2. 失败条件、负对照和停止规则是否已经写清。
3. 开发结果锁定后是否有独立任务、域、语言或模型留出。
4. 分数是由真实证据支撑，还是由缺失项和单一评审掩盖。

因此，`internal mechanism identifiability` 的 `N0=8` 高于 contamination 的 `N0=7`，但它只有 `55.0`，仍然是 `OBSERVE`。`transfer-neuron`、`entity binding` 和 `shared visual subspace` 的 `N0` 也不低，但 `coverage=0.30`，没有可执行证据，直接进入 `STOP_OR_MERGE`。只看创新性会把这些方向误判为值得马上投入。

反过来，P-Idea 也不会因为方向不够“宏大”就删掉有证据的结果。contamination controls 的创新分数不是最高，却因为已经有 matched-gain 反事实、留出和可审计 CPU 结果，获得继续验证资格。

## 重复和合并

### 内部机制可辨识性簇

`internal mechanism identifiability`、`transfer-neuron causal bridge` 和 `entity–attribute binding loop` 都在问内部中介是否能被稳定因果识别。保留 identifiability 作为主线，另外两个作为编辑预测和绑定任务子实验。

### 跨语言簇

`language reasoning routing collapse`、`multilingual confidence hidden state`、`refusal cross-lingual asymmetry` 和 `CoT cross-language causal faithfulness` 都涉及语言变化后的路由或行为差异。当前证据只支持不对称性观察，不支持统一机制。合并成一个跨语言干扰实验包，先统一 tokenization、长度、安全边界和 rationale 控制。

### 跨模态簇

`cross-modal task-vector invariance` 与 `shared visual evidence subspace` 都依赖可控 VLM、最小图像反事实和跨任务留出，暂不拆成两条主线。

### 独立保留

`matched-gain contamination controls` 是评测可识别性方向，`internal mechanism identifiability` 是模型内部解释可识别性方向。两者共享因果和反例门槛，但不能合并成一个主张。

## 下一步最小验证

### Matched-gain contamination controls

1. 加入第二类 detector family，并正面对比现有 contamination audit。
2. 加入时间留出和跨语言固定配对。
3. 保留现有 matched-gain 反事实，预先锁定阈值和停止规则。
4. 两个模型家族、第二 detector、独立留出和伪影控制都通过后再重算 P-Idea。

### Verifier budget

1. 使用能控制采样和 verifier 相关性的真实模型或 API。
2. 固定总预算，保留候选数、候选多样性和 verifier 相关性的 factorial 设计。
3. 以未见陷阱题为独立留出，不能把 toy 倒 U 当语言模型定律。

### Source arbitration

1. 加入 context-null 和 weight-intervention 条件。
2. 分离“遵守最新工具证据”与“参数记忆源被改变”。
3. 如果只得到 prompt 规则合规，停止 memory-causality 主张。

### Internal mechanism identifiability

1. 先修复 PyTorch/Transformers 运行时。
2. 用 tiny causal decoder 做 function-equivalent transform、causal tracing 和 editing 三联实验。
3. 预先写出随机干预、无关事实和未见实体负对照。

## 约束

本轮没有运行 P-Accept，没有启动 NPU，没有连接 910C2，也没有提交 NPU 工单。当前结果只用于选择下一步 CPU/API 研究。
