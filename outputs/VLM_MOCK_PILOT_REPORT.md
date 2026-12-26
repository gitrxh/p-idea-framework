# CPU-only mock pilot sanity report

日期：2026-12-27（Asia/Shanghai）
状态：**mock_only**

## Scope and limitations

本次只运行 CPU 合成数据 sanity check，没有调用 VLM/API，也没有使用 GPU、NPU 或真实视频/文档。结果用于检查协议是否会被自评判器、答案长度、distractor 数量或 OOD 分布伪造，不能作为方法效果结论。

固定随机种子为 20261227。每个方向使用独立的合成样本和预先定义的负控制。

## FVLM-083 — grounding-aware candidate ranking

### Synthetic setup

- distractor load 为 0、2、5、10，每档 240 个 query。
- 每个 query 固定 5 个候选，grounded support 与 fluency 独立采样。
- 比较 single-pass、majority、shared grounding judge 和 independent grounding judge。
- 另做 600 对 token-padding test，把一个候选无语义地追加 60 tokens。

### Mock results

| Distractor load | Single-pass | Majority | Shared grounding | Independent grounding |
|---:|---:|---:|---:|---:|
| 0 | 0.1500 | 0.1625 | 0.9917 | 0.9958 |
| 2 | 0.0875 | 0.1125 | 0.9792 | 1.0000 |
| 5 | 0.0250 | 0.0500 | 0.9708 | 0.9792 |
| 10 | 0.0125 | 0.0042 | 0.9375 | 0.9292 |

### Token artifact finding

- 共享 self-judge 在无语义 padding 后发生 rank flip 的比例为 **38.50%**。
- 独立 judge 的 rank flip 比例为 **0.17%**。
- 这说明未经长度归一化的 grounding judge 会把答案长度当成证据，属于明确的协议伪影。

### Decision

- 不把高 ranking accuracy 当成效果证据。
- FVLM-083 保持 `partial`，后续真实 pilot 必须使用独立 judge、长度匹配、candidate-count 匹配和人工子集。
- 若真实实验只能复现 shared-judge 增益，立即停止并判为 scorer artifact。

## FVLM-089 — grounding-vs-fluency abstention margin

### Synthetic setup

- 300 个 query × distractor load 0、2、5、10。
- supported、weak-support、conflict 和 no-evidence 情况混合。
- 比较 grounding margin、entropy-only 和 max-probability。
- 阈值在 dev half 选择，在独立 OOD half 评估。OOD 固定在约 0.65–0.72 coverage 区间。

### Mock results at similar coverage

| Policy | OOD coverage | OOD risk |
|---|---:|---:|
| Grounding margin | 0.6483 | 0.4344 |
| Entropy-only | 0.6417 | 0.4260 |
| Max probability | 0.7183 | 0.6265 |

### Decision

- Grounding margin 在本 mock 中没有优于 entropy-only，差异方向略差。
- 不能把 margin 机制写成有效 abstention 方法。
- FVLM-089 保持 `missing`。真实 pilot 只有在 independent judge、fixed coverage 和 no-evidence OOD 同时改善时才继续。
- 若只增加 abstention 而风险不降，立即停止。

## FVLM-091 — answerability precheck

### Synthetic setup

- 800 个 query，包含 dev answer types 和 OOD 的 negation、before/after、multi-hop、no-evidence。
- 比较 precheck、generic verifier 和 entropy-only。
- precheck 只能读取当前 evidence set 和 answer type，不能看到未检索证据或最终答案。

### Mock results

| Policy | Dev precision | Dev recall | OOD precision | OOD recall | OOD false-positive retrieval |
|---|---:|---:|---:|---:|---:|
| Answerability precheck | 0.3644 | 0.9880 | 0.8667 | 0.9975 | 0.8493 |
| Generic verifier | — | — | 0.8632 | 1.0000 | 0.8767 |
| Entropy-only | — | — | 0.8504 | 0.9851 | 0.9589 |

### Decision

- OOD recall 很高，但 false-positive retrieval 约 **84.93%**，远超 hard gate 25%。
- 这是高召回、低选择性的触发器，不满足成本约束。
- FVLM-091 保持 `missing`，mock 阶段停止扩展，不进入真实 pilot，除非先重做阈值、负样本和成本校准。

## Global stop conditions checked

1. **Self-judge artifact**：已触发。FVLM-083 的 shared judge padding flip 为 38.5%，因此共享 judge 不能作为主评判器。
2. **Equal-coverage gain**：未通过。FVLM-089 margin 没有优于 entropy-only。
3. **OOD trigger cost**：未通过。FVLM-091 OOD false-positive retrieval 为 84.93%，超过 25% 上限。
4. **Evidence status**：没有任何卡片从 `missing`/`partial` 升级为 validated。
5. **Real pilot**：本次没有真实 CPU/API run，mock 结果只标 `mock_only`。

## Reproducibility

- Script: `work/mock_pilot_sanity.py`
- JSON: `work/mock_pilot_sanity_results.json`
- Seed: `20261227`
- No GPU/NPU/API calls were made.
