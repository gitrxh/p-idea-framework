# P-Idea 最终双分数收束报告

## 1. 口径

- 正式评分使用两个独立轴。Idea Quality 和 Evidence Completion 都是 0–100。
- CPU 或 synthetic 结果不能直接当作 LLM 证据。missing 不转换成 0。
- 本报告不产生接收概率。

## 2. 正式主表统计

- 审计行数：30
- 正式有双分数：11
- 严格合并：19
- Idea Quality：{'min': 45.0, 'median': 58.0, 'max': 68.0}
- Evidence Completion：{'min': 20.0, 'median': 30.0, 'max': 71.0}
- novelty ranking：{'STOP_OR_MERGE': 27, 'OBSERVE': 3}
- systems watch：{'STOP_OR_MERGE': 26, 'OBSERVE': 4}
- RESEARCH_READY：0
- Major/Best Paper/Oral：0

## 3. 正式双分数卡片

| ID | Idea Quality | Evidence Completion | 状态 | 主要阻塞 |
|---|---:|---:|---|---|
| IF04-NARROW | 68.00 | 40.00 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, nearest_prior_map |
| RWD-JITTER | 64.25 | 28.50 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, independent_holdout, strong_baseline |
| PARAM-PRESENCE-NEW | 61.00 | 71.00 | OBSERVE | cross_task_external_validity |
| CHRONO-KEY | 60.00 | 41.50 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, nearest_prior_map |
| EPG-NEW | 58.00 | 35.00 | OBSERVE | cross_task_external_validity |
| QUEUE-CENSOR-NEW | 58.00 | 20.00 | STOP_OR_MERGE | artifact_controls, cross_task_external_validity, duplicate_check, nearest_prior_map, strong_baseline |
| IF02-NARROW | 57.00 | 36.50 | OBSERVE | cross_task_external_validity, artifact_controls |
| RARE-SPLIT-NEW | 56.50 | 25.00 | STOP_OR_MERGE | cross_task_external_validity, duplicate_check, nearest_prior_map |
| FRTR-NEW | 54.00 | 30.00 | STOP_OR_MERGE | cross_task_external_validity, artifact_controls |
| UAIC-NEW | 52.00 | 30.00 | STOP_OR_MERGE | artifact_controls |
| CAOS-NEW | 45.00 | 23.50 | STOP_OR_MERGE | independent_holdout, cross_task_external_validity, artifact_controls |

## 4. Provisional CPU-only

| ID | IQ | EC | 状态 | 结论 |
|---|---:|---:|---|---|
| BATCH005-HEAD-SPECIFIC-ATTENTION-ENTROPY | 72 | 38 | PROVISIONAL_CPU_ONLY_NEGATIVE_GATE | Lower IQ to 72 and update EC to 38. Do not stack more symbolic toys. Continue only with a real tiny transformer gate, otherwise stop. |
| BATCH-001-GNS-ADAPTIVE-BATCH | 68 | 22 | PROVISIONAL_CPU_ONLY | None |
| BATCH-003-HESSIAN-TRACE-LAYERWISE-LR | 66 | 20 | PROVISIONAL_CPU_ONLY | None |

BATCH005 的最新行为探针没有改善 no-target。其 provisional IQ 从 74 调整为 72，EC 调整为 38。继续时只能转向真实 tiny transformer，或者停止 symbolic toy 累积。

## 5. 真正可继续的项目

- `PARAM-PRESENCE-NEW`。继续做跨模型、跨 schema 和真实工具链留出。
- `EPG-NEW`。继续做机制干预、强基线和独立任务留出。
- `IF02-NARROW`。只保留 reversal-cost 下的窄 protocol，不扩展成通用偏好学习算法。

这三项仍是 OBSERVE，当前没有一项达到 RESEARCH_READY。

## 6. 其余结果如何处理

- `zero_add_notes`：180。这些条目是直接文献覆盖、负控、协议 refinement 或重复机制。
- active pending：3。 TOOL-SCHEMA-ALIAS-MAPPING, MACRO-MICRO-RARE-LABEL-SHIFT, CONDITION-DEPENDENT-MEASUREMENT-SWITCH
- existing-card refinement 不创建新卡，只更新父卡证据和阻塞门。
- 典型被阻断原因包括独立留出缺失、因果干预缺失、强基线缺失、真实模型外部有效性缺失和 artifact controls 缺失。

## 7. 已知限制和下一步校准

- 这是当前时间点的 30 行审计快照，中央 ledger 仍可能继续追加。
- 目前多数新结果用于发现评测伪影和重复方向，不能把数量当作质量。
- 下一轮只接受真正新的因果对象，或能通过真实模型/任务留出的外部有效性结果。
- 不再继续堆叠同一 symbolic toy。


## 收束刷新
Round99 conformal coverage 已归入 `STOP_OR_MERGE/zero-add`。BATCH005 保持 provisional IQ=72、EC=38。唯一新增 pending 为 `CONDITION-DEPENDENT-MEASUREMENT-SWITCH`。
