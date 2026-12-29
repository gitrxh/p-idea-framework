# P-Idea 双面候选审计报告（2026-12-29）

## 结论摘要

- 本轮只审计候选，不扩充新方向。
- 索引声明 30 张，四份源文件实际提取 34 个唯一 ID。
- 全部双分数是 provisional CPU/synthetic 分数，不进入正式 30 行 ledger 主表。
- 没有 RESEARCH_READY、Major、Best Paper 或 Oral。

## 计数与口径

| 项目 | 数量 |
|---|---:|
| 索引声明 raw cards | 30 |
| 实际提取 heading cards | 34 |
| OBSERVE（候选轮 provisional） | 23 |
| STOP_OR_MERGE | 11 |
| 正式主表变更 | 0 |

Idea Quality 与 Evidence Completion 独立。CPU smoke 只证明机制可运行。

## 前 20 名（IQ 优先，EC 作为并列排序）

| Rank | ID | Domain | IQ | EC | Status | Positive / contrarian |
|---:|---|---|---:|---:|---|---|
| 1 | VEVAL-03 | VideoEval | 82 | 21 | OBSERVE | covered / narrow potential |
| 2 | VEVAL-01 | VideoEval | 80 | 20 | OBSERVE | covered / narrow potential |
| 3 | VGEN-02 | Video | 80 | 18 | OBSERVE | covered / narrow potential |
| 4 | H-05 | Harness | 79 | 22 | OBSERVE | covered / narrow potential |
| 5 | VGEN-03 | Video | 79 | 17 | OBSERVE | covered / narrow potential |
| 6 | H-02 | Harness | 78 | 18 | OBSERVE | covered / narrow potential |
| 7 | H-01 | Harness | 76 | 20 | OBSERVE | covered / narrow potential |
| 8 | AG-01 | Agent | 76 | 18 | OBSERVE | covered / narrow potential |
| 9 | AG-03 | Agent | 74 | 16 | OBSERVE | covered / narrow potential |
| 10 | VGEN-01 | Video | 73 | 15 | OBSERVE | covered / narrow potential |
| 11 | H-03 | Harness | 72 | 17 | OBSERVE | covered / narrow potential |
| 12 | VEVAL-02 | VideoEval | 72 | 16 | OBSERVE | covered / narrow potential |
| 13 | DLM-05 | Diffusion | 72 | 15 | OBSERVE | covered / narrow potential |
| 14 | VGEN-07 | Video | 72 | 14 | OBSERVE | covered / narrow potential |
| 15 | AG-02 | Agent | 71 | 20 | OBSERVE | covered / conditional narrow |
| 16 | UN-01-narrow | Unified | 71 | 13 | OBSERVE | covered / narrow potential |
| 17 | LT-01-narrow | Loop | 70 | 15 | OBSERVE | covered / narrow potential |
| 18 | DLM-02-narrow | Diffusion | 70 | 14 | OBSERVE | covered / narrow potential |
| 19 | AG-04 | Agent | 68 | 15 | STOP_OR_MERGE | covered / protocol refinement |
| 20 | LT-04 | Loop | 68 | 13 | OBSERVE | covered / narrow potential |

## STOP_OR_MERGE 理由

- **LT-02**（IQ 55，EC 10）。loop-depth phase transition covered; curriculum shift only CPU 只保留：loop curriculum 1/2/4/8 with depth holdout。
- **LT-03**（IQ 62，EC 12）。memory refresh/compaction family CPU 只保留：refresh period x latent lifetime。
- **LT-05**（IQ 56，EC 9）。boundary/serialization overlap CPU 只保留：all vs suffix looping with entity swap。
- **LT-06**（IQ 55，EC 8）。spectral routing overlaps early-exit/routing CPU 只保留：JVP radius x residual sign。
- **UN-02**（IQ 64，EC 10）。causal routing/uncertainty overlap CPU 只保留：do-mask bottleneck vs uncertainty。
- **VGEN-04**（IQ 65，EC 12）。boundary flicker overlaps temporal audits CPU 只保留：equal-compute phase continuity。
- **VGEN-06**（IQ 65，EC 11）。retrieval repetition overlap CPU 只保留：event-state vs appearance retrieval。
- **VGEN-08**（IQ 60，EC 10）。keyframe overlap CPU 只保留：soft anchors equal count。
- **AG-04**（IQ 68，EC 15）。delegation receipt/invariant overlap CPU 只保留：matched message global owner。
- **H-04**（IQ 66，EC 16）。NEW-R6-05/VS3-10 direct CPU 只保留：race timing regression only。
- **H-06**（IQ 64，EC 14）。recovery debt metrics direct CPU 只保留：metric refinement on fault graph。

## 正面主张与反直觉主张

- 正面主张大多是已有论文或 ledger 家族的宽泛版本。
- 独立增量集中在窄化反直觉机制，例如稳定错误、camera/object non-identifiability、future-event leakage、replay–intervention gap、commit-window fault timing 和 scope/negation precedence。
- 正面与反直觉结果必须用同一干预和 paired control 分别验证，不能把一侧结果当成整张卡成立。

## 优先 CPU 实验

| 优先级 | 卡片 | 实验 | 门槛 |
|---:|---|---|---|
| 1 | H-05 | Open-loop vs closed-loop simulator with action re-query and delayed side effects | repair rank correlation on unseen action branch |
| 2 | VGEN-02 | camera x object factorial with counterfactual intervention | world-coordinate motion remains identifiable |
| 3 | VEVAL-03 | exact reversed/argument-swapped event pairs | temporal checker beats frame average on unseen verbs |
| 4 | H-02 | pre/commit/post fault schedule matched budget | causal-window beats uniform on unseen graphs |
| 5 | LT-01-narrow | residual vs confidence vs two-perturbation matched FLOPs | separates stable correct from shared-error attractor |
| 6 | DLM-05 | dependency graph schedules with matched calls | treewidth effect survives graph holdout |

## 机制级去重

- Loop residual/depth/memory refresh/spectral routing 与 CHRONO、EPG、QUEUE、RWD、memory compaction 和 early-exit 家族重叠。
- Diffusion scheduling/re-noising/syntax-first/parallel denoising 需直接比 SAS、ME-DLM 和 x-prediction flow。
- Video consistency/keyframe/motion reward/retrieval echo 与 temporal sync、keyframe coverage、visual metric negative-space 重叠。
- Agent planning/compression/delegation/replay/recovery debt 与 state/memory、authority、provenance、cumulative replay 和 recovery metric 卡重叠。

## 收束决定

- 本轮候选不写入正式 ledger 主表。
- 候选轮 OBSERVE 只是 provisional 观察状态，不代表 RESEARCH_READY。
- 只做上面 6 个最小 CPU gate。未通过 tiny learned model、独立组合留出、强负控和匹配 compute 就 STOP_OR_MERGE。
- 不启动 NPU、SSH、API 工单或外部任务。
