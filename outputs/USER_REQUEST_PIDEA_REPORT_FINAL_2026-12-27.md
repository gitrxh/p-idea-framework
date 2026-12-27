# P-Idea v0.3 全量重评最终报告

## 规则

主排名只保留 `quality_ranking_eligible=true` 的卡片，即排除 novelty-only 和 `idea_quality_coverage < 0.85`。输入校验、实验状态和硬门槛仍作为诊断字段，但不改变本次 Idea Quality 主排名。

## 分布

- 全量评分卡：**1271**
- 主排名合格：**102**
- 排除：**1169**（novelty-only 313，质量覆盖不足 856）

| Population | Min | Median | Mean | Max |
|---|---:|---:|---:|---:|
| 全量 Idea Quality | 0.0 | 50.0 | 36.866 | 90.0 |
| 全量 Evidence Completion | 0.0 | 0.0 | 3.013 | 17.5 |
| 主排名 Idea Quality | 70.59 | 72.94 | 73.806 | 76.47 |
| 主排名 Evidence Completion | 0.0 | 12.5 | 6.373 | 12.5 |

### 主排名 Idea Quality 档位

- **76.47**：35 张
- **72.94**：52 张
- **70.59**：15 张

### 主排名 Evidence Completion 档位

- **12.50**：52 张
- **0.00**：50 张

## 前20名

分数存在大量并列，因此使用四张/ID族的多样性上限。完整表见 `USER_REQUEST_PIDEA_TOP20_FINAL_2026-12-27.md`。

| Rank | ID | Idea Quality | Quality coverage | Evidence Completion | Title |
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

- 全量原始最高 90 分仍来自 novelty-only 卡片，已被排除。
- 新主排名最高 76.47，共 35 张。
- 主排名中 72.94 有 52 张，70.59 有 15 张。
- 主排名的证据完成度只有 0 或 12.5，说明这些是优先验证候选，不是已经完成验证的结果。
- 状态字段仍显示 STOP_OR_MERGE，原因是现有卡片的硬门槛与输入证据尚未补齐。它不改变本次按照用户要求建立的 Idea Quality 排名。
