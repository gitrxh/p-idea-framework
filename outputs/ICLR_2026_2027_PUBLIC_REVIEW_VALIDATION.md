# P-Idea 外部验证扩展：ICLR 2026 与 ICLR 2027

## 目标与边界

本轮实验检验 P-Idea 对大模型研究 idea 的前置筛选能力。评分阶段只使用标题、摘要、关键词和研究领域。公开 reviewer score、review text、meta-review 与最终决定保存在独立目标文件，CLI 完成后才连接。所有结果都是 reviewer-average 一致性或诊断性标签分析。ICLR 2026 reviewer average 使用 1–10 量表，ICLR 2027 公开 review rating 使用 1–4 量表，两年均值不直接横向比较。绝不输出论文 P(Accept)。

本轮采用了学术研究与同行评审工作流，并固定了数据快照、抽样规则和防泄漏步骤。ICLR 2026 与 ICLR 2027 使用了不同公开来源，避免把中期快照误当成最终标签。

## 公开来源审计

- ICLR 2026 的公开数据来自 [PRISM ICLR 2026 子集](https://huggingface.co/datasets/anoyresearcher/prism_paper_data)。该数据集在 2026-12-23 更新，包含 ICLR 2026 的论文摘要、公开 reviewer aggregate 与决策字段。完整来源与字段审计见 [`experiments/iclr2627_sources.md`](../experiments/iclr2627_sources.md)。
- ICLR 2026 的 [ICLR 官方回顾](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/)确认评审和选择已经结束。完整 OpenReview 镜像 [qhjqhj00/iclr-openreview-reviews](https://github.com/qhjqhj00/iclr-openreview-reviews) 的 ICLR 2026 部分是 2026-05-08 的决策中期快照，因此本轮不把它的决定字段当作最终标签。
- ICLR 2027 使用 [nielsr/iclr-2027-reviews](https://huggingface.co/datasets/nielsr/iclr-2027-reviews) revision `9327bcf`。该快照含 42,762 条 submission、126,407 条 official review 和 518,030 条公开 note。`submissions.status` 仍是工作流状态，最终决定从 `notes` 中 `kind == decision` 的公开记录解析。快照本地得到 Accept 10,876、Reject 22,056 和 Conditional Accept 19。
- [ICLR 2027 官方时间表](https://iclr.cc/Conferences/2027/CallForPapers)列出 2026-11-05 发布 reviews，2026-12-16 发布 final decisions。当前日期为 2026-12-26，因此 2027 的决定 notes 已可用于外部核对，但仍不进入 P-Idea 评分输入。

## 实验 A：ICLR 2026

### 样本与盲评

PRISM 子集有 200 条 ICLR 2026 记录。标题、摘要和关键词过滤出 48 条大模型相关候选，按 reviewer-average 的四个区间各取 5 条，固定种子为 `20261226`，得到 20 条样本。评分卡只读取 `grobid_title`、`grobid_abstract`、关键词、venue 和 primary area。`reviews_json`、`meta_review`、全文和 review text 都没有进入评分。

样本包含 11 篇 Reject、7 篇 Accept (Poster) 和 2 篇 Accept (Oral)。决定字段只作为事后描述。

### 结果

| 指标 | 结果 |
|---|---:|
| n | 20 |
| IdeaScore 与 reviewer average 的 Spearman rho | 0.635 |
| Kendall tau | 0.453 |
| Pearson r | 0.685 |
| Innovation Index 与 reviewer average 的 Spearman rho | 0.312 |
| top-5 overlap | 0.80 |
| top-10 overlap | 0.60 |
| IdeaScore 对最终决定的诊断 AUC | 0.727 |
| 状态 | `HIGH_SCORE_BLOCKED` 17，`OBSERVE` 2，`STOP_OR_MERGE` 1 |

最低 reviewer-score 四分位的 reviewer average / IdeaScore 均值为 `2.966 / 70.1`。最高四分位为 `6.334 / 85.7`。Innovation Index 单独的排序信号弱于完整 IdeaScore，支持保留机制、可证伪性、证据准备度、基线分离和广度等独立维度。

### 解释

ICLR 2026 的结果支持 P-Idea 具有有限的排序诊断能力。其 reviewer average 量表与 ICLR 2027 不同，相关系数可以比较方向，均值不能直接横向比较。它不能只靠创新性轴复原 reviewer 排序。17/20 条目仍被硬门槛阻断，说明摘要中出现强主张和丰富实验描述时，独立留出、因果干预、伪影控制和可复现性仍需要单独证据。

## 实验 B：ICLR 2027

### 样本与最终决定解析

从 ICLR 2027 `foundation or frontier models, including LLMs` 中筛出至少 3 条公开 official review 的 submission，按 reviewer-average 分层抽取 20 条。抽样时只使用 submission 的标题、摘要、关键词、领域和固定的 2026-12-20 数据快照。reviewer-average 和最终决定分开保存，评分后才合并。

由于 `submissions.status` 不是最终决定字段，本轮从公开 `notes.parquet` 的 decision note 解析最终标签。20 条样本中有 7 Accept 和 13 Reject。没有把 `Conditional Accept` 静默合并到这 20 条样本的 Accept 类别。

### 结果

| 指标 | 结果 |
|---|---:|
| n | 20 |
| IdeaScore 与 reviewer average 的 Spearman rho | 0.345 |
| Kendall tau | 0.249 |
| Pearson r | 0.514 |
| Innovation Index 与 reviewer average 的 Spearman rho | 0.363 |
| top-5 overlap | 0.20 |
| top-10 overlap | 0.60 |
| IdeaScore 对最终决定的诊断 AUC | 0.736 |
| 状态 | `HIGH_SCORE_BLOCKED` 19，`OBSERVE` 1 |

最低 reviewer-score 四分位的 reviewer average / IdeaScore 均值为 `1.833 / 78.3`。最高四分位为 `3.217 / 86.9`。高分论文大量聚集在 `HIGH_SCORE_BLOCKED`，与协议要求一致。摘要层的丰富主张不能替代因果性和独立验证证据。

### 解释

ICLR 2027 的相关性弱于 ICLR 2026。这个差异不能归因于单一机制，因为样本来源、抽样分层和 reviewer score 分布都不同。它更适合作为跨年份稳健性检查，结果提醒我们不要把 IdeaScore 当作 reviewer score 或决定预测器。真正稳定的信号是硬门槛对证据缺口的识别，而不是对最终决定的排序。

## 跨年份结论

1. ICLR 2026 的 IdeaScore 相关性为中等强度，ICLR 2027 为中等偏弱。两者都不支持把 P-Idea 解释成接收预测模型。
2. Innovation Index 的排序弱于或接近完整 IdeaScore，说明创新性拆分必须与机制、可证伪性、证据准备度和强基线一起使用。
3. 两个年份的摘要盲评都产生大量 `HIGH_SCORE_BLOCKED`。高创新和高 IdeaScore 没有越过独立留出、因果干预、负对照、强基线、伪影控制与复现门槛。
4. ICLR 2027 的 final decision notes 可用于外部核对，但不参与评分。submission workflow status 不能代替 decision note。
5. 本轮没有修改 P-Idea 权重和状态规则。小规模、分层、单标注者样本不足以支持协议变更。

## Bootstrap 不确定性诊断

使用固定 seed `20261226`，在每个年份内部对 20 条已完成盲评分的记录进行 2000 次有放回重采样。区间是百分位 bootstrap 95% 区间，属于外部诊断，不参与评分和状态计算。

| 年份 | 指标 | 点估计 | 95% 区间 | 有效重采样数 |
|---|---|---:|---:|---:|
| ICLR 2026 | IdeaScore Spearman | 0.635 | 0.208–0.858 | 2000 |
| ICLR 2026 | InnovationIndex Spearman | 0.312 | -0.189–0.699 | 2000 |
| ICLR 2026 | decision AUC | 0.727 | 0.480–0.927 | 2000 |
| ICLR 2027 | IdeaScore Spearman | 0.345 | -0.150–0.714 | 2000 |
| ICLR 2027 | InnovationIndex Spearman | 0.363 | -0.101–0.730 | 2000 |
| ICLR 2027 | decision AUC | 0.736 | 0.447–0.976 | 1999 |

区间较宽，说明当前样本只能支持方向性诊断。`decision AUC` 只描述本轮分层样本中的排序表现，不是 `P(Accept)`，也不应转译为论文接收概率。机器可读结果保存在 [`ICLR_2026_2027_BOOTSTRAP_DIAGNOSTICS.json`](ICLR_2026_2027_BOOTSTRAP_DIAGNOSTICS.json)。

## 已知限制

- 两个年份都使用公开镜像或数据集子集，不是全会议随机留出。
- 评分卡为单标注者的摘要盲评，尚未完成双标注者一致性和预注册的独立复核。
- reviewer average 存在评审分歧，不能当作绝对真值。
- 2026 PRISM 子集和 2027 HF snapshot 的来源、时间和字段不同，跨年份数值不能直接比较大小。
- 诊断 AUC 只针对本轮 purposive sample，不是 `P(Accept)`，也不应转译为论文接收概率。

## 复现命令

在仓库根目录运行

```powershell
& 'D:\Anaconda\python.exe' -m unittest discover -s tests -q

& 'D:\Anaconda\python.exe' experiments\run_iclr2627_validation.py `
  --cards experiments\prism_iclr2026_abstract_only_cards.json `
  --sample experiments\prism_iclr2026_targets.json `
  --cli p_idea.py `
  --results experiments\prism_iclr2026_abstract_only_scores.json `
  --metrics experiments\prism_iclr2026_validation_metrics.json

& 'D:\Anaconda\python.exe' experiments\run_iclr2627_validation.py `
  --cards experiments\iclr2027_abstract_only_cards.json `
  --sample experiments\iclr2027_review_targets.json `
  --cli p_idea.py `
  --results experiments\iclr2027_abstract_only_results.json `
  --metrics experiments\iclr2027_validation_metrics.json

& 'D:\Anaconda\python.exe' experiments\bootstrap_validation_metrics.py `
  --metrics experiments\prism_iclr2026_validation_metrics.json experiments\iclr2027_validation_metrics.json `
  --replicates 2000 --seed 20261226 `
  --output outputs\ICLR_2026_2027_BOOTSTRAP_DIAGNOSTICS.json
```

ICLR 2024 和 ICLR 2025 的原始摘要盲评仍保留在 [`outputs/ICLR_PUBLIC_REVIEW_VALIDATION.md`](ICLR_PUBLIC_REVIEW_VALIDATION.md)。



