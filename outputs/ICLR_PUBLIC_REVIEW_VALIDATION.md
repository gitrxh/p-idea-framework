# P-Idea 外部验证实验：ICLR 公开评审

## 目的

本实验检验 P-Idea 作为研究 idea 前置审查器的诊断能力。它把公开 ICLR reviewer average 当作外部一致性参照，评分阶段不读取 reviewer score、review text 或最终决定，也不输出论文 `P(Accept)`。

## 数据与公开来源

- ICLR 2024 使用公开的 OpenReview 解析快照 [astenuz/iclr2024-openreview](https://github.com/astenuz/iclr2024-openreview)。该快照包含论文元数据和 `iclr2024_reviews_20231110.csv` 的 reviewer average、标准差与 individual scores。
- ICLR 2025 使用公开镜像 [demfier/reviewertoo-iclr2025](https://huggingface.co/datasets/demfier/reviewertoo-iclr2025)。8 篇样本的 OpenReview forum URL、reviewer scores 和决定保存在 `examples/iclr2025_public_review_targets.json`。
- 本次直接访问 OpenReview forum/API 时遇到浏览器 verification challenge，因此没有绕过验证。实验使用公开解析快照，并保留每篇论文的 OpenReview URL。

## 盲评协议

1. P-Idea 卡片只包含标题、摘要、研究主张和摘要中可见的证据。
2. reviewer average、review text 和 decision 单独保存为 target 文件。
3. 运行 CLI 前剥离 `source` 和 `annotation_note`，运行后才把 reviewer average 合并进 metrics。
4. 统计目标是 reviewer-average 一致性。决定字段只作为描述性附加信息，不参与评分。

## 实验 A：ICLR 2024，20 篇摘要盲评

样本按公开 reviewer average 分成四个区间，每个区间固定抽 5 篇，随机种子为 `20261226`。这是分层诊断样本，适合检查排序和阻断行为，不能视作自然随机样本。

| 指标 | 结果 |
|---|---:|
| n | 20 |
| IdeaScore 与 reviewer average 的 Spearman rho | 0.702 |
| Kendall tau | 0.559 |
| Pearson r | 0.728 |
| Innovation Index 与 reviewer average 的 Spearman rho | 0.650 |
| top-5 overlap | 0.40 |
| top-10 overlap | 0.70 |
| 状态 | `HIGH_SCORE_BLOCKED` 12，`OBSERVE` 5，`STOP_OR_MERGE` 3 |

最低四分位的 reviewer average / IdeaScore 均值为 `2.10 / 50.5`。最高四分位为 `7.08 / 77.0`。这个结果支持一个有限结论，摘要层的证据结构与公开 reviewer average 有中等到较强的排序一致性。

## 实验 B：ICLR 2025，8 篇摘要盲评压力测试

这 8 篇论文来自 LLM 方向，包含 4 篇最终接收和 4 篇最终拒稿。主目标仍然是 reviewer average，不把最终决定当训练标签。

| 论文 | reviewer average | IdeaScore | 状态 |
|---|---:|---:|---|
| Rewarding Progress | 7.14 | 84.0 | `HIGH_SCORE_BLOCKED` |
| Walk the Talk? | 7.50 | 78.0 | `HIGH_SCORE_BLOCKED` |
| Monitoring Latent World States | 7.50 | 78.0 | `HIGH_SCORE_BLOCKED` |
| LiveBench | 7.33 | 86.0 | `HIGH_SCORE_BLOCKED` |
| Bitune | 7.25 | 76.0 | `HIGH_SCORE_BLOCKED` |
| Understanding Chain-of-Thought | 6.40 | 81.0 | `HIGH_SCORE_BLOCKED` |
| Task Calibration | 7.00 | 77.0 | `HIGH_SCORE_BLOCKED` |
| Model Swarms | 6.75 | 86.0 | `HIGH_SCORE_BLOCKED` |

IdeaScore 与 reviewer average 的 Spearman rho 为 `-0.230`，Innovation Index 的 rho 为 `0.127`。8 篇全部被 `HIGH_SCORE_BLOCKED`，因为仅凭摘要无法证明独立留出、因果干预、强基线和伪影控制。

这个失败模式很重要。摘要可以让许多论文看起来高创新，但无法完成硬门槛审查。P-Idea 的缺失证据和阻断逻辑在这里发挥了作用，IdeaScore 不能被当成接收预测器。

## 结论

- ICLR 2024 分层样本显示，P-Idea 摘要层评分对 reviewer average 有可见的排序信号。
- ICLR 2025 压力测试显示，摘要层无法区分多个高创新 LLM idea。全部阻断比强行排序更符合协议边界。
- 这支持两阶段流程。第一阶段做摘要盲筛，第二阶段补充公开评审中的机制、反例、留出、强基线和复现证据，再更新状态。
- 这些实验没有估计、拟合或输出 `P(Accept)`。

## 限制与下一步

- 两组样本都不是完整会议的随机留出。ICLR 2024 是按 reviewer average 分层的 20 篇诊断样本，ICLR 2025 是固定的 8 篇 LLM 压力样本。
- 卡片由单一标注者整理，尚未完成双标注者一致性和盲法复核。
- reviewer average 本身有评审分歧，不能视为绝对真值。
- 下一轮应预注册完整 ICLR 年份的随机抽样，先完成两名标注者的摘要盲评，再揭示 reviewer data，最后用独立年份做留出校准。
- 后续版本可加入 `rubric_coverage` 与 `evidence_coverage` 的明确区分，避免把摘要字段填满误解为实验证据已完成。

## 可复现命令

```powershell
& 'D:\Anaconda\python.exe' experiments\run_iclr_abstract_review_validation.py `
  --cards examples\iclr2024_abstract_only_cards.json `
  --sample examples\iclr2024_review_targets.json `
  --cli .\p_idea.py `
  --results .\outputs\iclr2024_abstract_only_results.rerun.json `
  --metrics .\outputs\iclr2024_validation_metrics.rerun.json

& 'D:\Anaconda\python.exe' experiments\run_iclr_abstract_review_validation.py `
  --cards examples\iclr2025_abstract_only_cards.json `
  --sample examples\iclr2025_public_review_targets.json `
  --cli .\p_idea.py `
  --results .\outputs\iclr2025_abstract_only_results.rerun.json `
  --metrics .\outputs\iclr2025_validation_metrics.rerun.json
```
