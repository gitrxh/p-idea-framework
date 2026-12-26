# P-Idea 当前大模型方向评测

日期为 2026-12-26。评测输入是当前工作区已有的方向记录和 validation queue。所有分数都是当前证据下的 provisional result，不是 P-Accept，也不是录用概率。

## 结论

- `RESEARCH_READY` 1 项
- `OBSERVE` 1 项
- `STOP_OR_MERGE` 9 项
- `ORAL_BP_CANDIDATE` 0 项

当前最值得继续的是 **matched-gain contamination controls**。它的 IdeaScore 是 **72.5/100**，`N0=7/10`，已经有两个 benchmark、两个模型检查点和反事实控制。它还缺第二 detector family、时间留出、跨语言固定配对和完整强基线，因此只进入 CPU/API 验证。

**internal mechanism identifiability** 的 `N0=8/10` 比 contamination 方向高，但 IdeaScore 只有 **55.0/100**，状态是 `OBSERVE`。它的概念新意强，运行时、独立留出、强基线和可复现证据都没有完成。这个差异正是 P-Idea 要捕捉的内容。

## 逐项结果

| 方向 | N0 | IdeaScore | coverage | 状态 | 当前动作 |
|---|---:|---:|---:|---|---|
| Matched-gain contamination controls | 7 | 72.5 | 1.00 | `RESEARCH_READY` | 继续最小 CPU/API 验证 |
| Internal mechanism identifiability | 8 | 55.0 | 1.00 | `OBSERVE` | 先修 runtime，再做 tiny causal decoder |
| Refusal cross-lingual asymmetry | 5 | 34.5 | 0.90 | `STOP_OR_MERGE` | 保留为安全评测子实验，不单列主线 |
| Multilingual confidence hidden state | 4 | 28.0 | 0.90 | `STOP_OR_MERGE` | 当前 output-layer proxy 停止 |
| Transfer-neuron causal bridge | 7 | 20.5 | 0.30 | `STOP_OR_MERGE` | 并入 internal mechanism identifiability |
| Entity–attribute binding loop | 7 | 20.5 | 0.30 | `STOP_OR_MERGE` | 并入 internal mechanism identifiability |
| Shared visual evidence subspace | 7 | 19.5 | 0.30 | `STOP_OR_MERGE` | 与跨模态 task-vector 合并后再考虑 |
| Cross-modal task-vector invariance | 6 | 17.0 | 0.30 | `STOP_OR_MERGE` | 暂停，等待可控 VLM 和反事实图像集 |
| Data-order lag response matrix | 6 | 17.0 | 0.30 | `STOP_OR_MERGE` | 暂停，等待固定多集训练协议 |
| Language reasoning routing collapse | 5 | 16.5 | 0.30 | `STOP_OR_MERGE` | 并入跨语言干扰组，先不投入 |
| CoT cross-language causal faithfulness | 5 | 16.5 | 0.30 | `STOP_OR_MERGE` | 并入跨语言干扰组，先不投入 |

完整 JSON 结果见 [`examples/current_queue_scores.json`](../examples/current_queue_scores.json)，成对结果见 [`examples/current_queue_pairwise.json`](../examples/current_queue_pairwise.json)。

## 重复和合并

### 机制可辨识性簇

`internal mechanism identifiability`、`transfer-neuron causal bridge` 和 `entity–attribute binding loop` 都在问“内部中介是否能被因果干预稳定识别”。前两个候选不应各自开一条主线。保留 identifiability 作为主线，另外两个作为编辑预测和绑定任务的子实验。

### 跨语言簇

`language reasoning routing collapse`、`multilingual confidence hidden state`、`refusal cross-lingual asymmetry` 和 `CoT cross-language causal faithfulness` 都涉及语言变化后的内部路由或行为差异。当前证据只支持不对称性观察，不支持统一机制。应合并成一个跨语言干扰实验包，先做共同的 tokenization、长度和安全边界控制。

### 跨模态簇

`cross-modal task-vector invariance` 与 `shared visual evidence subspace` 都依赖可控 VLM、最小图像反事实和跨任务留出。当前没有真实 pilot，暂不拆成两篇论文。

### 独立保留

`matched-gain contamination controls` 与内部机制可辨识性研究的问题对象不同。前者是评测可识别性，后者是模型内部解释可识别性。它们可以共享证据账本和因果门槛，不能合并成一个主张。

## 继续项的最小验证

### Matched-gain contamination controls

1. 加入第二类 detector family，并与现有审计方法做正面对比。
2. 加入时间留出和跨语言固定配对。
3. 保留现有 matched-gain 反事实，预先锁定阈值和停止规则。
4. 只有在两个模型家族、第二 detector、独立留出和伪影控制都通过后，才重新计算 P-Idea。

### Internal mechanism identifiability

1. 先修复 PyTorch/Transformers 运行时。
2. 用 tiny causal decoder 做 function-equivalent transform、causal tracing 和 editing 三联实验。
3. 预先写出随机干预、无关事实和未见实体的负对照。
4. 未见模型家族和任务族前，保持 `OBSERVE`。

## 为什么这比只看创新性更好

只看 `N0` 会把 transfer-neuron、entity binding 和 shared visual subspace 误认为“高创新，应该继续”。P-Idea 看到它们的 `coverage=0.30`，并且因果、独立留出、强基线均未知，所以把它们阻断。

只看实验成熟度也会忽略 internal mechanism identifiability 的高概念价值。P-Idea 保留 `N0=8`，但不允许它越过 `OBSERVE`，直到验证协议真正运行。

因此 P-Idea 的排序不是“谁的故事最漂亮”，而是“创新性、可证伪性和证据准备度共同支持谁先获得验证资源”。

## 约束

本轮没有运行 P-Accept，没有启动 NPU，没有连接 910C2，也没有提交 NPU 工单。当前结果只用于选择下一步 CPU/API 研究。
