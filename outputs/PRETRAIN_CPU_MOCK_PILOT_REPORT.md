# CPU-only pilot sanity report

状态是 `mock_only`。运行耗时 56 ms。没有 GPU、NPU 或真实预训练。

## NS-03 · Coverage-adjusted scaling coordinate

test MAE token-only = 0.2444
test MAE byte-only = 0.1359
test MAE coverage-adjusted = 0.0102
test MAE shuffled-coverage control = 0.1614

解释：该 toy 的生成方程显式含 coverage 项，因此结果只能说明回归指标与 negative control 能运行。

## NS-04 · Spectral-complementarity mixture

spectral pair loss = 0.0000
entropy baseline loss = 2.1213
random pair losses = 0.0000, 2.1213, 0.7071, 0.7071, 2.1213, 0.0000

解释：domain spectrum 和 target 都是人工构造，结果不能支持真实语料机制。

## OD-R2-01 · Residual-triggered low-rank optimizer state

- full: final errors 0.0005, 0.0004, 0.0006，final rank 1, 1, 1
- fixed1: final errors 0.7516, 0.7518, 0.7508，final rank 1, 1, 1
- adaptive: final errors 0.0005, 0.0004, 0.0006，final rank 4, 4, 4
- random: final errors 0.0003, 0.0003, 0.0004，final rank 4, 4, 4

解释：toy 只模拟从 rank 1 到 rank 4 的目标切换。它不能替代 AdamW、低秩状态或 matched wall-clock 实验。

## 结论
- 三个主指标都可计算。
- 三个 negative-control 路径都能运行。
- 账本可记录 token budget、OOD holdout、stop condition 和额外开销。
- 证据状态保持 `mock_only`，没有升级为科学验证或 ⭐。