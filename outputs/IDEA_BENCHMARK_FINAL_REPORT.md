# Idea-Benchmark 全量盲评校准报告 / Full Blind Calibration Report

**Product / 产品**: Idea-Benchmark v0.4. `p-idea` is retained as a compatibility command.

## Executive conclusion / 核心结论

Two local Codex models agree strongly on abstract-only scoring, but their agreement with the public reviewer-average proxy is modest for ICLR 2026 and weak for ICLR 2027. Idea-Benchmark is therefore a screening and calibration instrument. It is not a human originality label and it does not emit P(Accept).

两个本地 Codex 模型对摘要盲评排序高度一致，但与公开 reviewer-average 代理标签的相关性在 ICLR 2026 只有中等偏弱信号，在 ICLR 2027 很弱。Idea-Benchmark 当前适合前置筛选和校准，不能当作人类 originality/contribution 真值，也不输出 P(Accept)。

## Results / 结果

| Year | Complete-case n | Ensemble N0 Spearman | Ensemble IdeaQuality Spearman | Descriptive decision AUC |
|---|---:|---:|---:|---:|
| ICLR 2026 | 19,355 | **0.188052** | **0.120632** | 0.580201 / 0.552860 |
| ICLR 2026 coverage | 99.3893% | - | - | - |
| ICLR 2027 | 40,686 | **0.062553** | **-0.021962** | 0.526383 / 0.488007 |
| ICLR 2027 coverage | 99.7638% | - | - | - |

The two-model inter-rater proxy agreement is N0 Spearman **0.907978** and IdeaQuality Spearman **0.936805** on 62,354 complete cases. The pooled cross-year correlation is negative because year-specific score and reviewer distributions differ. Year-stratified metrics above are primary.

双模型在 62,354 条完整案例上的模型间一致性为 N0 Spearman **0.907978**，IdeaQuality Spearman **0.936805**。跨年度合并相关性为负，原因是两年的分数与 reviewer 分布不同，正式解释以分年度结果为准。

## Data and blind protocol / 数据与盲评协议

- ICLR 2026 public main-track snapshot: **19,814** papers.
- ICLR 2027 public paper list snapshot: **42,762** papers.
- Blind fields: `title`, `abstract`, `keywords`.
- Held-out after scoring: `review_average`, `review_text`, `decision_label`.
- Missing scores remain missing and are excluded from correlations.
- All abstract-only evidence completion remains `missing`.

Models used were `gpt-6.3-astra` and `gpt-6.2-astra` through the local Codex provider. A third `gpt-6-sol` run returned `403 insufficient_user_quota` and was not represented as a completed model.

## Independent expert calibration / 独立专家校准

The annotation schema is ready for two independent human labels per sampled idea. Human annotators receive only title, abstract, and keywords and label `originality`, `contribution`, `mechanism_specificity`, and `confidence`. Current 400 rows over 200 ideas are **Codex expert proxies**, not human labels.

The two proxy models agree at Spearman 0.867723 for originality, 0.817437 for contribution, and 0.885078 for mechanism specificity. Proxy-to-reviewer-average correlations are 0.008733, 0.242133, and -0.148725. This supports keeping reviewer-average calibration separate from originality/contribution calibration.

## Workflow / 工作流

![Idea-Benchmark workflow](IDEA_BENCHMARK_WORKFLOW.png)

1. Blind input / 摘要盲输入
2. Idea scoring / idea quality and N0 scoring
3. Evidence gates / missing remains missing
4. Independent expert annotation / originality and contribution
5. Status classification / promising, blocked, or stop/merge
6. Multi-model calibration / model agreement
7. Holdout evaluation / reviewer average only as a proxy
8. Protocol update / versioned changes and weight sensitivity

## Limitations and next step / 限制与下一步

Abstract-only inputs cannot verify nearest-prior novelty, causal intervention, independent holdout, negative controls, artifact controls, or reproducibility. Public ICLR review alignment is sufficient for the current external calibration. A human expert holdout with at least two independent annotations per idea is optional and becomes necessary only for direct originality/contribution validity claims. The current results are diagnostic and do not justify acceptance-probability claims.

## Reproducibility / 复现

- PDF report: `output/pdf/IDEA_BENCHMARK_FINAL_REPORT.pdf`
- Machine result: `outputs/IDEA_BENCHMARK_MULTIMODEL_CALIBRATION.json`
- Markdown result: `outputs/IDEA_BENCHMARK_MULTIMODEL_CALIBRATION.md`
- Workflow figure: `outputs/IDEA_BENCHMARK_WORKFLOW.png`
- Expert protocol: `docs/expert_annotation_protocol.md`
- Training dataset: `F:/pidea_iclr_outputs/pidea_iclr_reviewer_dataset.jsonl`
- Public source audit: `outputs/ICLR_2026_2027_PUBLIC_DATA_AUDIT.md`


