from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import FontProperties
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
PDFDIR = ROOT / "output" / "pdf"
PDFDIR.mkdir(parents=True, exist_ok=True)
metric_path = OUT / "IDEA_BENCHMARK_MULTIMODEL_CALIBRATION.json"
metrics = json.loads(metric_path.read_text(encoding="utf-8"))

font_path = r"C:\Windows\Fonts\msyh.ttc"
try:
    pdfmetrics.registerFont(TTFont("MSYH", font_path, subfontIndex=0))
    FONT = "MSYH"
except Exception:
    FONT = "Helvetica"
MPL_FONT = FontProperties(fname=font_path)

# Consistency chart
chart = OUT / "IDEA_BENCHMARK_MULTIMODEL_CONSISTENCY.png"
years = ["ICLR 2026", "ICLR 2027"]
n0 = [metrics["by_year"]["2026"]["n0_complete_case"]["correlation"]["spearman"], metrics["by_year"]["2027"]["n0_complete_case"]["correlation"]["spearman"]]
quality = [metrics["by_year"]["2026"]["idea_quality_complete_case"]["correlation"]["spearman"], metrics["by_year"]["2027"]["idea_quality_complete_case"]["correlation"]["spearman"]]
fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=180)
fig.patch.set_facecolor("white"); ax.set_facecolor("white")
x = [0, 1]; width = 0.34
ax.bar([i-width/2 for i in x], n0, width, label="Ensemble N0", color="#2563EB")
ax.bar([i+width/2 for i in x], quality, width, label="Ensemble Idea Quality", color="#0F766E")
ax.axhline(0, color="#374151", linewidth=0.8)
ax.set_xticks(x, years, fontproperties=MPL_FONT, color="#1F2937")
ax.set_ylabel("Spearman correlation", fontproperties=MPL_FONT, color="#1F2937")
ax.set_title("Idea-Benchmark vs reviewer-average proxy", fontproperties=MPL_FONT, color="#111827")
ax.set_ylim(-0.08, 0.25); ax.grid(axis="y", alpha=0.2)
for spine in ax.spines.values(): spine.set_color("#9CA3AF")
ax.tick_params(colors="#1F2937")
ax.legend(prop=MPL_FONT, frameon=False)
for xx, vals in zip(x, zip(n0, quality)):
    for pos, val in zip([xx-width/2, xx+width/2], vals): ax.text(pos, val + (0.008 if val >= 0 else -0.015), f"{val:.3f}", ha="center", va="bottom" if val >= 0 else "top", color="#111827", fontsize=9)
fig.tight_layout(); fig.savefig(chart, bbox_inches="tight"); plt.close(fig)

# Workflow chart
workflow = OUT / "IDEA_BENCHMARK_WORKFLOW.png"
fig, ax = plt.subplots(figsize=(12, 6), dpi=180)
ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
boxes = [
    (0.3, 4.8, 2.0, 1.0, "1  Blind input\nTitle + abstract + keywords", "#DBEAFE"),
    (2.8, 4.8, 2.0, 1.0, "2  Idea scoring\nN0 + quality dimensions", "#DCFCE7"),
    (5.3, 4.8, 2.0, 1.0, "3  Evidence gates\nMissing stays missing", "#FEF3C7"),
    (7.8, 4.8, 2.0, 1.0, "4  Independent review\nOriginality + contribution", "#FCE7F3"),
    (10.3, 4.8, 1.4, 1.0, "5  Status\nPromising / Blocked", "#EDE9FE"),
    (2.8, 2.2, 2.0, 1.0, "6  Multi-model\nCodex agreement", "#E0F2FE"),
    (5.3, 2.2, 2.0, 1.0, "7  Holdout\nReviewer proxy only", "#F3F4F6"),
    (7.8, 2.2, 2.0, 1.0, "8  Update\nWeights + protocol log", "#E0E7FF"),
]
for x0,y0,w,h,text,color in boxes:
    patch=FancyBboxPatch((x0,y0),w,h,boxstyle="round,pad=0.04,rounding_size=0.08",facecolor=color,edgecolor="#374151",linewidth=1.1)
    ax.add_patch(patch); ax.text(x0+w/2,y0+h/2,text,ha="center",va="center",fontproperties=MPL_FONT,color="#111827",fontsize=10)
for a,b in [((2.3,5.3),(2.8,5.3)),((4.8,5.3),(5.3,5.3)),((7.3,5.3),(7.8,5.3)),((9.8,5.3),(10.3,5.3)),((6.3,4.8),(6.3,3.2)),((4.8,2.7),(5.3,2.7)),((7.3,2.7),(7.8,2.7)),((8.8,3.2),(8.8,4.8))]:
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=14,color="#4B5563",linewidth=1.2))
ax.text(6, 6.45, "Idea-Benchmark workflow / Idea-Benchmark 工作流", ha="center", va="center", fontproperties=MPL_FONT, fontsize=16, color="#111827")
fig.savefig(workflow, bbox_inches="tight", facecolor="white"); plt.close(fig)

# PDF report
pdf_path = PDFDIR / "IDEA_BENCHMARK_FINAL_REPORT.pdf"
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleDark", parent=styles["Title"], fontName=FONT, fontSize=19, leading=23, textColor=colors.HexColor("#111827"), alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="H2Dark", parent=styles["Heading2"], fontName=FONT, fontSize=13, leading=16, textColor=colors.HexColor("#111827"), spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle(name="BodyDark", parent=styles["BodyText"], fontName=FONT, fontSize=9.3, leading=13, textColor=colors.HexColor("#1F2937"), alignment=TA_LEFT, spaceAfter=5))
styles.add(ParagraphStyle(name="SmallDark", parent=styles["BodyText"], fontName=FONT, fontSize=7.8, leading=10, textColor=colors.HexColor("#374151"), spaceAfter=3))

def P(text, style="BodyDark"):
    return Paragraph(text, styles[style])

def footer(canvas, doc):
    canvas.saveState(); canvas.setFont(FONT, 7); canvas.setFillColor(colors.HexColor("#4B5563")); canvas.drawString(18*mm, 10*mm, "Idea-Benchmark v0.4 | P-Idea compatibility | Diagnostic only")
    canvas.drawRightString(192*mm, 10*mm, f"{doc.page}"); canvas.restoreState()

doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, rightMargin=16*mm, leftMargin=16*mm, topMargin=14*mm, bottomMargin=16*mm)
story=[]
story += [P("Idea-Benchmark 全量盲评校准报告", "TitleDark"), P("Idea-Benchmark Full Blind Calibration Report", "TitleDark")]
story += [P("版本 / Version 0.4。产品名已从 P-Idea 改为 Idea-Benchmark，p-idea 仍作为兼容命令。本文只报告 idea quality 与校准诊断，不输出任何 P(Accept)。"), Spacer(1,4)]
story += [P("1. 核心结论 / Executive conclusion", "H2Dark")]
story += [P("两个本地 Codex 模型对同一批摘要的排序高度一致，但与公开 reviewer average 的一致性只有中等偏弱的 2026 信号和很弱的 2027 信号。这个结果支持把 Idea-Benchmark 当作前置筛选与校准工具，不能把它当作人类创新性标签或接收判断器。")]
summary_data=[["指标 / Metric", "ICLR 2026", "ICLR 2027"], ["完整双模型 N0 n", f"{metrics['by_year']['2026']['n0_complete_case']['n']:,}", f"{metrics['by_year']['2027']['n0_complete_case']['n']:,}"], ["N0 Spearman", f"{n0[0]:.4f}", f"{n0[1]:.4f}"], ["IdeaQuality Spearman", f"{quality[0]:.4f}", f"{quality[1]:.4f}"], ["描述性 decision AUC", f"{metrics['by_year']['2026']['n0_complete_case']['descriptive_decision_auc']:.4f}", f"{metrics['by_year']['2027']['n0_complete_case']['descriptive_decision_auc']:.4f}"]]
t=Table(summary_data, colWidths=[75*mm,48*mm,48*mm]); t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),FONT),('FONTSIZE',(0,0),(-1,-1),8.5),('TEXTCOLOR',(0,0),(-1,-1),colors.HexColor('#1F2937')),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E5E7EB')),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#9CA3AF')),('ALIGN',(1,1),(-1,-1),'CENTER'),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F9FAFB')])]))
story += [t, Spacer(1,6), Image(str(chart), width=174*mm, height=98*mm)]
story += [P("2. 数据与盲评协议 / Data and blind protocol", "H2Dark"), P("ICLR 2026 使用公开快照中的 main-track 19,814 篇，ICLR 2027 使用公开 paper list 42,762 篇。模型只看到 title、abstract、keywords。reviewer average、review text 和 decision label 在模型评分后才合并。缺失评分保留为 missing，不替换成 0。")]
story += [P("模型 A 为 gpt-6.3-astra，模型 B 为 gpt-6.2-astra。模型间完整 N0 评分 62,354 条，Spearman 0.9080。IdeaQuality 完整评分同样为 62,354 条，Spearman 0.9368。第三个 gpt-6-sol 模型因 provider 返回 insufficient_user_quota=403 未完成，未被伪造为可用模型。")]
story += [PageBreak(), P("3. Idea-Benchmark 工作流 / Workflow", "H2Dark"), Image(str(workflow), width=178*mm, height=89*mm), P("流程先做摘要盲评，再单独记录证据门槛。独立专家标注任务只提供摘要内容，要求 originality、contribution、mechanism_specificity 和 confidence，并禁止看到模型分数或 reviewer 目标。当前专家样本是 Codex proxy，不是人类真值。")]
story += [P("4. 专家代理与校准 / Expert proxy calibration", "H2Dark")]
expert= json.loads((OUT/"IDEA_BENCHMARK_EXPERT_PROXY_CALIBRATION.json").read_text(encoding="utf-8"))
story += [P(f"当前有 {expert['rows']} 条 Codex proxy annotation，覆盖 {expert['unique_ids']} 个 idea，由 gpt-6.2-astra 和 gpt-6.3-astra 生成。两模型在 originality、contribution、mechanism_specificity 的 Spearman 分别为 0.8677、0.8174、0.8851。与 reviewer average 的 proxy 相关性分别为 0.0087、0.2421、-0.1487。后者说明 reviewer average 不是直接的 originality/contribution 标签。")]
story += [P("5. 限制与下一步 / Limitations and next calibration", "H2Dark"), P("摘要无法验证 nearest-prior novelty、因果干预、独立留出、负对照、伪影控制或复现性。因此所有 abstract-only 记录的 evidence_completion 仍为 missing，状态不能升级为 evidence-ready。公开 ICLR review alignment 已足够支持当前外部校准。human_expert 标注是可选增强层，仅在声称直接 originality/contribution validity 时需要。")]
story += [P("复现文件 / Reproducibility files", "H2Dark"), P("机器结果：outputs/IDEA_BENCHMARK_MULTIMODEL_CALIBRATION.json。报告：outputs/IDEA_BENCHMARK_MULTIMODEL_CALIBRATION.md。训练数据：F:/pidea_iclr_outputs/pidea_iclr_reviewer_dataset.jsonl。专家协议：docs/expert_annotation_protocol.md。完整 Codex 评分：F:/pidea_iclr_outputs/iclr_full_codex_scores.jsonl 与 iclr_full_codex62_only_scores.jsonl。")]
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(pdf_path)
print(chart)
print(workflow)


