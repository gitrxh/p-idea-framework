# P-Idea v0.3 全量重评（主排名过滤版）

本次重评已应用主排名规则：排除 novelty-only 卡片，并排除 `idea_quality_coverage < 0.85` 的卡片。原始分数仍保留在 JSON 中，但不进入主排名。

## 全量结果

- 评分卡总数：**1271**
- 主排名合格：**102**
- 排除：**1169**
  - novelty-only：313
  - 质量覆盖率低于 0.85：856

| Population | Min | Median | Mean | Max |
|---|---:|---:|---:|---:|
| 全量 Idea Quality | 0.0 | 50.0 | 36.866 | 90.0 |
| 全量 Evidence Completion | 0.0 | 0.0 | 3.013 | 17.5 |
| 主排名 Idea Quality | 70.59 | 72.94 | 73.806 | 76.47 |
| 主排名 Evidence Completion | 0.0 | 12.5 | 6.373 | 12.5 |

## 主排名分数档位

### Idea Quality

- **76.47**：35 张
- **72.94**：52 张
- **70.59**：15 张

### Evidence Completion

- **12.50**：52 张
- **0.00**：50 张

## 前20名

并列分数较多，因此在分数优先的前提下使用四张/ID族的多样性上限，避免前20名被同一批次占满。完整清单见 `TOP20_PIDEA_V03_PRIMARY_RANKING_2026-12-27.md`。

| 排名 | ID | Idea Quality | Quality coverage | Evidence Completion | 标题 |
|---:|---|---:|---:|---:|---|
| 1 | `APP7A-01` | 76.47 | 0.85 | 0.00 | Equation-to-solver plan compiler |
| 2 | `APP7A-02` | 76.47 | 0.85 | 0.00 | Budgeted experiment chooser |
| 3 | `APP7A-03` | 76.47 | 0.85 | 0.00 | Process-window transfer for synthesis |
| 4 | `APP7A-04` | 76.47 | 0.85 | 0.00 | Reaction failure graph explainer |
| 5 | `APP7B-01` | 76.47 | 0.85 | 0.00 | Contract-to-test trace graph |
| 6 | `APP7B-02` | 76.47 | 0.85 | 0.00 | CI failure causal cluster queue |
| 7 | `APP7B-03` | 76.47 | 0.85 | 0.00 | Semantic diff risk budget |
| 8 | `APP7B-07` | 76.47 | 0.85 | 0.00 | Dependency-upgrade canary synthesizer |
| 9 | `AG3-01` | 72.94 | 0.85 | 12.50 | Delegation-depth tax |
| 10 | `AG3-02` | 72.94 | 0.85 | 12.50 | Subgoal-deadline inheritance |
| 11 | `AG3-03` | 72.94 | 0.85 | 12.50 | Nested return-value flattening |
| 12 | `AG3-04` | 72.94 | 0.85 | 12.50 | Fallback-chain semantic widening |
| 13 | `MEM-01` | 72.94 | 0.85 | 12.50 | Eviction-harm asymmetry in episodic memory |
| 14 | `MEM-02` | 72.94 | 0.85 | 12.50 | Semantic-address fragmentation |
| 15 | `MEM-03` | 72.94 | 0.85 | 12.50 | Plan inertia under state drift |
| 16 | `MEM-04` | 72.94 | 0.85 | 12.50 | Observation-cadence aliasing |
| 17 | `MEM2-01` | 72.94 | 0.85 | 12.50 | Memory-lease renewal storm |
| 18 | `MEM2-02` | 72.94 | 0.85 | 12.50 | Cross-subgoal queue priority inversion |
| 19 | `MEM2-03` | 72.94 | 0.85 | 12.50 | Asynchronous event reorder-buffer overflow |
| 20 | `MEM2-04` | 72.94 | 0.85 | 12.50 | Execution-receipt ambiguity |

## 解释

- 全量最高的 90 分仍来自 novelty-only 卡片，但它已被排除，所以不再作为高质量候选。
- 主排名最高为 76.47，且质量覆盖率为 0.85。
- 这些分数是离散评分档位，不是接收概率，也不代表不同方向之间存在 0.01 分级别的真实差异。
- 当前 102 张合格卡的证据完成度仍只有 0 或 12.5，说明它们是“值得验证”的候选，尚未是已验证结果。
