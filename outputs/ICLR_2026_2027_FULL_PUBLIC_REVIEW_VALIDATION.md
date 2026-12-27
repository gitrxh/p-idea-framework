# ICLR 2026/2027 P-Idea 全量公开评审一致性实验 / Full Public-Review Consistency Experiment

## 口径 / Scope

盲评分阶段只使用 `title`、`abstract`、`keywords`。`primary_area` 仅在评分后用于分层。reviewer average、评审文本和决定在评分完成后才加入，作为 held-out targets。reviewer average 是综合评审分，不是直接的人类创新性标签。

The blind scorer uses only `title`, `abstract`, and `keywords`. `primary_area` is used only for post-score stratification. Reviewer averages, review text, and decisions are joined only after scoring as held-out targets. Reviewer average is an overall review score, not a direct human originality label.

## 数据规模 / Data

- ICLR 2026 main-track: **19,814**
- ICLR 2027 public-paperlist rows: **42,762**
- Total: **62,576**
- ICLR 2027 decision notes parsed: **32,951**

## 全量 structural baseline 结果 / Full structural baseline

![P-Idea consistency comparison](ICLR_PIDEA_CONSISTENCY_COMPARISON.png)

图中蓝色是已有 20+20 card pilot，橙色是 62,576 篇的全量 structural proxy。The blue bars are the existing 20+20 card pilot, and the orange bars are the 62,576-paper structural proxy.

| 年份 / Year | N0–reviewer Spearman | Kendall | Pearson | bootstrap 95% CI | Idea-quality proxy Spearman | descriptive decision AUC |
|---|---:|---:|---:|---|---:|---:|
| ICLR 2026 | -0.009861 | -0.006928 | -0.012855 | [-0.024415, 0.005703] | -0.010229 | 0.504365 |
| ICLR 2027 | -0.019824 | -0.014118 | -0.019200 | [-0.028958, -0.009028] | -0.009203 | 0.494030 |

该结果说明当前词汇结构代理无法代表人类评审排序，已登记为失败 baseline。它不能被称为 P-Idea 的最终创新性能力。

These results show that the lexical structural proxy does not reproduce reviewer ranking. It is recorded as a failed baseline and must not be presented as the final P-Idea innovation capability.

### Accept/Reject primary subset

为避免把 Withdraw/Desk Reject 混入主标签，另计算只保留最终 Accept/Reject 且有 reviewer average 的子集。ICLR 2026 n=13,696，N0 Spearman=0.002411；ICLR 2027 n=32,932，N0 Spearman=0.001141。该过滤没有改变结论。

To avoid mixing workflow outcomes into the primary label, we also restricted the analysis to final Accept/Reject rows with a reviewer average. ICLR 2026 has n=13,696 and N0 Spearman=0.002411. ICLR 2027 has n=32,932 and N0 Spearman=0.001141. The conclusion is unchanged.


## 解释限制 / Limitations

1. abstract-only structural proxy 不是专家标注的创新性评分。
2. reviewer average 混合 novelty、significance、soundness、clarity 等维度。
3. evidence completion 在盲评分中保持 missing，不能把没有实验证据误写成 0 或验证完成。
4. 接受/拒绝区分只做描述性 AUC，绝不输出 P(Accept)。
5. 完整逐论文结果已压缩保存到 `F:\pidea_iclr_outputs\ICLR_2026_2027_FULL_PUBLIC_REVIEW_VALIDATION.json.gz`，仓库内保留本摘要和 provenance，避免把 160 MB 原始输出写入 Git。
6. structural baseline 使用全量摘要的词频做无监督归一化，属于 transductive baseline，不是冻结的 prior-literature novelty map。

## 下一步 / Next step

保留现有 20+20 P-Idea abstract-card pilot，新增冻结的专家 originality/contribution 标注，再校准模型型 abstract screen。未通过新 holdout 校准前，abstract-only 分数不得进入主排序或改变 hard gate。
