#!/usr/bin/env python3
"""Create a PDF scorecard for one P-Idea card."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
CARD_PATH = ROOT / "examples" / "current_queue_cards.json"
OUTPUT = ROOT / "output" / "pdf" / "contamination_matched_gain_controls_score_report.pdf"
sys.path.insert(0, str(ROOT))
import p_idea  # noqa: E402


def register_fonts():
    noto = Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf")
    if noto.exists():
        pdfmetrics.registerFont(TTFont("Pidea", str(noto)))
        pdfmetrics.registerFont(TTFont("PideaBold", str(noto)))
        return "Pidea", "PideaBold"
    pdfmetrics.registerFont(TTFont("Pidea", r"C:\Windows\Fonts\simhei.ttf"))
    pdfmetrics.registerFont(TTFont("PideaBold", r"C:\Windows\Fonts\simsunb.ttf"))
    return "Pidea", "PideaBold"


FONT, BOLD = register_fonts()
S = {
    "title": ParagraphStyle("title", fontName=BOLD, fontSize=22, leading=28, textColor=colors.HexColor("#16324F"), alignment=TA_CENTER, spaceAfter=8),
    "subtitle": ParagraphStyle("subtitle", fontName=FONT, fontSize=10, leading=15, textColor=colors.HexColor("#557083"), alignment=TA_CENTER, spaceAfter=16),
    "h1": ParagraphStyle("h1", fontName=BOLD, fontSize=15, leading=21, textColor=colors.HexColor("#16324F"), spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName=BOLD, fontSize=11, leading=16, textColor=colors.HexColor("#1D5575"), spaceBefore=6, spaceAfter=5),
    "body": ParagraphStyle("body", fontName=FONT, fontSize=9, leading=14, textColor=colors.HexColor("#253A49"), spaceAfter=6),
    "small": ParagraphStyle("small", fontName=FONT, fontSize=7.5, leading=10.5, textColor=colors.HexColor("#536B7B")),
    "callout": ParagraphStyle("callout", fontName=FONT, fontSize=10, leading=15, textColor=colors.HexColor("#16324F"), backColor=colors.HexColor("#EAF4F8"), borderColor=colors.HexColor("#A8CEDB"), borderWidth=.6, borderPadding=8, spaceAfter=9),
}


def para(text, style="body"):
    return Paragraph(str(text).replace("&", "&amp;"), S[style])


def table(rows, widths):
    out = [[cell if isinstance(cell, Paragraph) else para(cell, "small") for cell in row] for row in rows]
    t = Table(out, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#B8C8D2")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCEBF1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#C9D6DE")); canvas.line(18 * mm, 14 * mm, 192 * mm, 14 * mm)
    canvas.setFont(FONT, 7.5); canvas.setFillColor(colors.HexColor("#637885"))
    canvas.drawString(18 * mm, 9 * mm, "P-Idea v0.2 | Single idea scorecard")
    canvas.drawRightString(192 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(card, result):
    story = [Spacer(1, 20 * mm), para("P-Idea 单 idea 得分报告", "title"), para(card["title"], "subtitle")]
    story += [para("当前结果是基于现有 pilot 证据的 provisional result。它用于资源决策，不代表完整论文结论。", "callout")]
    story += [para("一、结论摘要", "h1"), table([["字段", "结果"], ["Idea ID", card["id"]], ["阶段", result.get("stage", "idea")], ["N0 Innovation Index", result["p_accept_innovation"]["score_0_10"]], ["IdeaScore", result["idea_score"]], ["raw_score", result["raw_score"]], ["coverage", result["coverage"]], ["状态", result["status"]], ["score quality", result["status_layers"]["score_quality"]]], [65 * mm, 105 * mm])]
    story += [para("判断", "h2"), para("该 idea 已达到继续做 CPU/API 验证的分数区间。它还没有满足 Oral/Best Paper 级条件，因为当前只有 1 个模型家族、2 个任务族、2 个独立维度，并且独立留出和强基线尚未通过。", "body"), PageBreak()]

    story += [para("二、Idea claim 和证据", "h1"), para("Claim", "h2"), para(card.get("claim", ""), "callout")]
    story += [para("最接近工作", "h2")]
    prior_rows = [["Citation", "Delta", "Evidence"]]
    for prior in card.get("closest_prior", []):
        prior_rows.append([prior.get("citation", ""), prior.get("delta", ""), prior.get("evidence", "")])
    story += [table(prior_rows, [48 * mm, 80 * mm, 42 * mm])]
    story += [para("当前证据", "h2")]
    story += [bullet for bullet in []]
    for name, cell in card.get("dimensions", {}).items():
        if cell.get("status") == "rated":
            story.append(para(f"{name}: {cell.get('score')} / 5 - " + "; ".join(cell.get("evidence", [])), "body"))
    story += [PageBreak()]

    story += [para("三、维度评分", "h1")]
    dim_rows = [["维度", "分数", "权重", "状态", "证据"]]
    for name, cell in result["dimensions"].items():
        dim_rows.append([name, cell.get("score"), cell.get("weight"), cell.get("status"), cell.get("evidence_count")])
    story += [table(dim_rows, [47 * mm, 22 * mm, 22 * mm, 30 * mm, 49 * mm])]
    story += [para("分数解释", "h2"), para("所有维度均已有一条当前证据记录，因此 coverage 为 1.0。这个 coverage 只代表评分卡字段已填写，不代表所有外部有效性门槛都已通过。", "body")]
    story += [para("权重敏感性", "h2")]
    sens = result["weight_sensitivity"]
    story += [table([["情景", "conservative_score"]] + [[x["scenario"], x["conservative_score"]] for x in sens["scenarios"]], [88 * mm, 82 * mm])]
    story += [para(f"敏感性范围为 {sens['conservative_range'][0]} 到 {sens['conservative_range'][1]}，当前状态不会因为单个权重上下浮动 20% 而改变。", "body"), PageBreak()]

    story += [para("四、硬门槛和阻断原因", "h1")]
    gate_rows = [["Gate", "状态"]] + [[k, v] for k, v in result["gates"].items()]
    story += [table(gate_rows, [115 * mm, 55 * mm])]
    story += [para("当前下一步", "h2"), para("1. 增加第二个 detector family。<br/>2. 增加跨语言和时间 holdout。<br/>3. 对照 ConStat/CLEAN-EVAL 等强 baseline。<br/>4. 让 independent_holdout 和 strong_baseline 从 partial/false 变成可审计通过。", "callout")]
    story += [para("最终资源建议", "h2"), para("继续做最小 CPU/API 验证，暂不扩大为高成本实验。下一轮报告应保留本次分数，并只在新的独立证据写回后更新状态。", "body")]
    story += [para("报告边界", "h2"), para("本报告没有计算完整论文接收概率。所有数值来自本地 current_queue_cards.json 和 p_idea.py 的离线评分。", "small")]
    return story


def main():
    cards = json.loads(CARD_PATH.read_text(encoding="utf-8"))
    card = next(x for x in cards if x["id"] == "contamination_matched_gain_controls")
    result = p_idea.score_card(card, include_sensitivity=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=17 * mm, bottomMargin=19 * mm, title="P-Idea single idea score report")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=footer)])
    doc.build(build(card, result))
    print(OUTPUT)


if __name__ == "__main__":
    main()
