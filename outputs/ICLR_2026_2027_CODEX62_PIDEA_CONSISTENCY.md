# Codex P-Idea ICLR 2026/2027 blind consistency / Codex P-Idea 盲评一致性

评分只使用 title、abstract、keywords。reviewer average、review text 和 decision label 在评分后合并。reviewer average 是综合评审代理标签。

| Year | scored | reviewer average n | N0 Spearman | IdeaQuality Spearman | decision AUC |
|---|---:|---:|---:|---:|---:|
| ICLR 2026 | 19,693 | 19,355 | 0.178387 | 0.110506 | 0.549856 |
| ICLR 2027 | 42,662 | 40,687 | 0.059105 | -0.024604 | 0.487302 |

模型分数属于 `ABSTRACT_ONLY_DIAGNOSTIC`，evidence_completion 保持 missing，primary ranking eligibility 为 false。该报告不输出 P(Accept)。

Codex scores remain diagnostic until an independent human originality/contribution holdout is available.
