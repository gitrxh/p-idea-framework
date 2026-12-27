# Codex P-Idea ICLR 2026/2027 全量盲评一致性报告 / Full blind consistency report

## 结论 / Conclusion

本轮已使用本地 Codex provider 和 `gpt-6.3-astra` 完成全量摘要盲评。结构词汇代理被保留为 baseline，Codex 五维盲评分作为新的模型型 P-Idea abstract screen。Codex 分数仍标记为 `ABSTRACT_ONLY_DIAGNOSTIC`，evidence completion 保持 missing，不能直接进入主排序。

The full abstract-only screen was run with the local Codex provider and `gpt-6.3-astra`. The lexical structural proxy remains a baseline. Codex five-dimensional scoring is the new model-based P-Idea abstract screen. It remains `ABSTRACT_ONLY_DIAGNOSTIC`, with evidence completion missing and primary ranking disabled.

## 数据与防泄漏 / Data and leakage control

- ICLR 2026 main-track: **19,814** papers.
- ICLR 2027 public paperlist: **42,762** papers.
- Scored inputs: title, abstract, keywords only.
- Reviewer average, review text, and decision labels were joined after scoring.
- Codex score rows: **65,510**.
- Valid scored rows: **65,506**.
- Blocked or unavailable rows: **4**, all retained as missing.
- Training dataset joined rows after 2026 main-track filtering: **62,572**.
- Dataset split: train 50,133, validation 6,288, test 6,151.

## 一致性结果 / Consistency

| Year | n reviewer average | Codex N0 Spearman | 95% CI | Codex IdeaQuality Spearman | 95% CI | Descriptive decision AUC |
|---|---:|---:|---|---:|---|---:|
| ICLR 2026 | 19,471 | **0.1899** | [0.1761, 0.2034] | **0.1273** | [0.1139, 0.1414] | 0.5547 |
| ICLR 2027 | 40,776 | **0.0643** | [0.0542, 0.0731] | **-0.0176** | [-0.0274, -0.0084] | 0.4897 |

![Codex P-Idea consistency](ICLR_CODEX_PIDEA_CONSISTENCY.png)

The 2026 Codex N0 signal is positive but modest. The 2027 signal is weak. IdeaQuality is weaker than N0, which suggests that an abstract-only quality composite should not be treated as a stable human-review equivalent. The decision AUC is descriptive ranking only and is not P(Accept).

## 与结构代理比较 / Comparison with structural baseline

| Year | Structural N0 Spearman | Codex N0 Spearman | Change |
|---|---:|---:|---:|
| ICLR 2026 | -0.0099 | 0.1899 | +0.1998 |
| ICLR 2027 | -0.0198 | 0.0643 | +0.0841 |

Codex improves the failed structural baseline, but the effect is not strong enough to claim validated innovation-construct agreement. Reviewer average is an overall rating proxy that mixes novelty, significance, soundness, and presentation.

## 数据集用途 / Dataset use

`F:\\pidea_iclr_outputs\\pidea_iclr_reviewer_dataset.jsonl` is a training-ready JSONL dataset. Each row contains `blind_input`, `p_idea`, and `held_out_target`. The held-out target is explicitly named `reviewer_overall_rating_proxy`. Decision labels remain categorical metadata for error analysis. No acceptance probability is generated.

## 已知限制 / Limitations

1. ICLR does not provide a complete direct human originality label, so reviewer average is a proxy target.
2. Abstract-only scoring cannot verify nearest-prior novelty, mechanism causality, independent holdout, negative controls, artifact controls, or reproducibility.
3. Four cryptanalysis/security abstracts were blocked by the Codex provider. They remain missing and are excluded from correlation metrics.
4. 2027 keywords are often empty in the public snapshot. Empty keywords remain empty.
5. Codex output is single-model scoring. A two-model Codex proxy agreement is now measured separately. Human double-annotation agreement remains optional for direct originality construct validity.
6. The full screen is a calibration dataset and diagnostic experiment. It does not emit P(Accept).

## Reproduction / 复现

```powershell
& 'C:\Users\zrx\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' experiments\\evaluate_codex_pidea_consistency.py `
  --scores F:\\pidea_iclr_outputs\\iclr_full_codex_scores.jsonl `
  --inputs F:\\pidea_iclr_outputs\\iclr2026_main_score_inputs.jsonl F:\\pidea_iclr_outputs\\iclr2027_score_inputs.jsonl `
  --targets F:\\pidea_iclr_outputs\\iclr2026_targets.jsonl F:\\pidea_iclr_outputs\\iclr2027_targets.jsonl `
  --output outputs\\ICLR_2026_2027_CODEX_PIDEA_CONSISTENCY.json `
  --markdown outputs\\ICLR_2026_2027_CODEX_PIDEA_CONSISTENCY.md
```


