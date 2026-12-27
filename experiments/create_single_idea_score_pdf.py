#!/usr/bin/env python3
"""Create a bilingual, charted PDF scorecard for one P-Idea card."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Rect, String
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
OUTPUT = ROOT / "output" / "pdf" / "contamination_matched_gain_controls_score_report_bilingual_dark_text_v2.pdf"
sys.path.insert(0, str(ROOT))
import p_idea  # noqa: E402


def register_fonts():
    # Noto Sans SC keeps Chinese glyph coverage while the styles below use
    # explicit black/dark colors for readable body text.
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
    "title": ParagraphStyle("title", fontName=BOLD, fontSize=21, leading=27, textColor=colors.HexColor("#16324F"), alignment=TA_CENTER, spaceAfter=7),
    "subtitle": ParagraphStyle("subtitle", fontName=FONT, fontSize=9.5, leading=14, textColor=colors.HexColor("#111111"), alignment=TA_CENTER, spaceAfter=15),
    "h1": ParagraphStyle("h1", fontName=BOLD, fontSize=14, leading=20, textColor=colors.HexColor("#000000"), spaceAfter=7),
    "h2": ParagraphStyle("h2", fontName=BOLD, fontSize=10.5, leading=15, textColor=colors.HexColor("#000000"), spaceBefore=5, spaceAfter=4),
    "body": ParagraphStyle("body", fontName=FONT, fontSize=8.7, leading=13, textColor=colors.HexColor("#111111"), spaceAfter=5),
    "small": ParagraphStyle("small", fontName=FONT, fontSize=7.2, leading=10, textColor=colors.HexColor("#111111")),
    "callout": ParagraphStyle("callout", fontName=FONT, fontSize=9.3, leading=14, textColor=colors.HexColor("#111111"), backColor=colors.HexColor("#EAF4F8"), borderColor=colors.HexColor("#7FAFC2"), borderWidth=.6, borderPadding=7, spaceAfter=8),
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
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def score_chart(value: float, maximum: float, label: str, width: int = 470) -> Drawing:
    d = Drawing(width, 50)
    x, y, bar_w, bar_h = 4, 14, width - 16, 17
    d.add(String(x, 38, label, fontName=BOLD, fontSize=9, fillColor=colors.black))
    d.add(Rect(x, y, bar_w, bar_h, rx=3, ry=3, fillColor=colors.HexColor("#E7EEF2"), strokeColor=colors.HexColor("#B8C8D2")))
    filled = bar_w * max(0, min(1, value / maximum))
    d.add(Rect(x, y, filled, bar_h, rx=3, ry=3, fillColor=colors.HexColor("#2E86AB"), strokeColor=None))
    d.add(String(x + bar_w + 4, y + 3, f"{value:.1f}/{maximum:.0f} = {value / maximum * 100:.1f}%", fontName=FONT, fontSize=8, fillColor=colors.black))
    return d


def dimension_chart(result) -> Drawing:
    items = [("Novelty / 创新性", result["dimensions"]["novelty"]["score"], 10), ("Mechanism / 机制", result["dimensions"]["mechanism"]["score"], 5), ("Falsifiability / 可证伪", result["dimensions"]["falsifiability"]["score"], 5), ("Evidence / 证据", result["dimensions"]["evidence_readiness"]["score"], 5), ("Breadth / 广度", result["dimensions"]["breadth"]["score"], 5), ("Baseline / 基线", result["dimensions"]["baseline_separation"]["score"], 5), ("Feasibility / 可执行", result["dimensions"]["feasibility"]["score"], 5)]
    d = Drawing(500, 176)
    y = 154
    for label, score, maximum in items:
        d.add(String(4, y + 4, label, fontName=FONT, fontSize=7.5, fillColor=colors.black))
        x, w, h = 180, 220, 10
        d.add(Rect(x, y, w, h, fillColor=colors.HexColor("#EEF3F5"), strokeColor=colors.HexColor("#C7D5DC")))
        d.add(Rect(x, y, w * float(score or 0) / maximum, h, fillColor=colors.HexColor("#4EA5A5"), strokeColor=None))
        d.add(String(x + w + 8, y + 2, f"{score if score is not None else 'missing'} / {maximum}", fontName=FONT, fontSize=7.5, fillColor=colors.black))
        y -= 23
    return d


def gate_chart(result) -> Drawing:
    states = {"pass": 0, "partial": 0, "fail": 0, "unknown": 0}
    for value in result["gates"].values(): states[value] = states.get(value, 0) + 1
    d = Drawing(500, 54); x = 5; colors_map = {"pass": "#4EA5A5", "partial": "#E5A84B", "fail": "#C95A5A", "unknown": "#AAB7BF"}
    total = max(1, sum(states.values()))
    for state in ("pass", "partial", "fail", "unknown"):
        w = 470 * states[state] / total
        if w:
            d.add(Rect(x, 22, w, 18, fillColor=colors.HexColor(colors_map[state]), strokeColor=None))
            d.add(String(x + 3, 26, f"{state}: {states[state]}", fontName=BOLD, fontSize=7, fillColor=colors.white))
            x += w
    d.add(String(5, 7, "Gate distribution / 门槛分布", fontName=FONT, fontSize=8, fillColor=colors.black))
    return d


def footer(canvas, doc):
    canvas.saveState(); canvas.setStrokeColor(colors.HexColor("#C9D6DE")); canvas.line(18 * mm, 14 * mm, 192 * mm, 14 * mm)
    canvas.setFont(FONT, 7.3); canvas.setFillColor(colors.black); canvas.drawString(18 * mm, 9 * mm, "P-Idea v0.3 | Single idea scorecard / 单 idea 得分卡"); canvas.drawRightString(192 * mm, 9 * mm, f"Page {doc.page}"); canvas.restoreState()


def build(card, result):
    score = float(result["idea_score"]); n0 = float(result["p_accept_innovation"]["score_0_10"])
    quality = float(result["idea_quality_score"]); evidence = float(result["evidence_completion_score"])
    story = [Spacer(1, 16 * mm), para("P-Idea Single Idea Score Report", "title"), para("P-Idea 单 idea 得分报告", "title"), para(card["title"], "subtitle")]
    story += [para("Current result is provisional and based on the evidence recorded in the current pilot card. / 当前结果是基于现有 pilot 卡片证据的 provisional result。", "callout")]
    story += [para("1. Score summary / 得分摘要", "h1"), score_chart(quality, 100, "Idea Quality Score / idea 质量分"), score_chart(evidence, 100, "Evidence Completion Score / 证据完成度"), score_chart(n0, 10, "N0 Innovation Index / 创新性分量")]
    story += [table([["Field / 字段", "Result / 结果"], ["Idea ID", card["id"]], ["Stage / 阶段", result.get("stage", "idea")], ["Idea quality upper bound / idea 质量上限", "100 points = 100%"], ["Idea quality / idea 质量", f"{quality:.1f} / 100 = {quality:.1f}%"], ["Evidence completion upper bound / 证据上限", "100 points = 100%"], ["Evidence completion / 证据完成度", f"{evidence:.1f} / 100 = {evidence:.1f}%"], ["Evidence gate status / 证据门槛状态", result.get("evidence_gate_status", "unknown")], ["Legacy composite / 兼容总分", f"{score:.1f} / 100 = {score:.1f}%"], ["N0 upper bound / N0 上限", "10 points = 100%"], ["N0 / 创新性", f"{n0:.1f} / 10 = {n0 / 10 * 100:.1f}%"], ["Quality coverage / 质量覆盖率", f"{float(result['idea_quality_coverage']) * 100:.1f}%"], ["Evidence coverage / 证据覆盖率", f"{float(result['evidence_completion_coverage']) * 100:.1f}%"], ["Status / 状态", result["status"]]], [78 * mm, 92 * mm])]
    story += [para("Decision / 判断", "h2"), para("RESEARCH_READY means the idea is worth a bounded CPU/API validation. It does not mean all hard gates have passed. / RESEARCH_READY 表示值得继续做受控 CPU/API 验证，不表示所有硬门槛已经通过。", "body"), PageBreak()]

    story += [para("2. Claim and evidence / 主张与证据", "h1"), para("Claim / 核心主张", "h2"), para(card.get("claim", ""), "callout"), para("Closest prior work / 最接近工作", "h2")]
    prior_rows = [["Citation / 引用", "Delta / 差异", "Evidence / 证据"]]
    for prior in card.get("closest_prior", []): prior_rows.append([prior.get("citation", ""), prior.get("delta", ""), prior.get("evidence", "")])
    story += [table(prior_rows, [48 * mm, 80 * mm, 42 * mm]), para("Recorded evidence / 已记录证据", "h2")]
    for name, cell in card.get("dimensions", {}).items():
        if cell.get("status") == "rated": story.append(para(f"{name}: {cell.get('score')} / 5 - " + "; ".join(cell.get("evidence", [])), "body"))
    story += [PageBreak(), para("3. Dimension scores / 维度评分", "h1"), dimension_chart(result), para("The chart uses the per-dimension maximum as the denominator. / 图中每个维度都除以该维度的满分。", "small")]
    dim_rows = [["Dimension / 维度", "Score / 分数", "Max / 上限", "Weight / 权重", "Status / 状态", "Evidence / 证据数"]]
    for name, cell in result["dimensions"].items(): dim_rows.append([name, cell.get("score"), cell.get("max"), cell.get("weight"), cell.get("status"), cell.get("evidence_count")])
    story += [table(dim_rows, [42 * mm, 22 * mm, 20 * mm, 22 * mm, 28 * mm, 36 * mm]), para("Weight sensitivity / 权重敏感性", "h2")]
    sens = result["weight_sensitivity"]
    story += [table([["Scenario / 情景", "Conservative score / 保守分数"]] + [[x["scenario"], x["conservative_score"]] for x in sens["scenarios"]], [92 * mm, 78 * mm]), para(f"Range / 范围: {sens['conservative_range'][0]} to {sens['conservative_range'][1]}. / 单因子上下浮动 20% 后，范围为 {sens['conservative_range'][0]} 到 {sens['conservative_range'][1]}。", "body"), PageBreak()]

    story += [para("4. Hard gates and next validation / 硬门槛与下一步验证", "h1"), gate_chart(result)]
    gate_rows = [["Gate / 门槛", "State / 状态"]] + [[k, v] for k, v in result["gates"].items()]
    story += [table(gate_rows, [115 * mm, 55 * mm]), para("Next minimal validation / 下一步最小验证", "h2"), para("1. Add a second detector family. / 增加第二个 detector family。<br/>2. Add cross-language and time holdouts. / 增加跨语言和时间 holdout。<br/>3. Compare against strong ConStat/CLEAN-EVAL baselines. / 对照 ConStat/CLEAN-EVAL 等强 baseline。<br/>4. Turn independent_holdout and strong_baseline into auditable passes. / 让 independent_holdout 和 strong_baseline 变成可审计通过。", "callout")]
    story += [para("Resource decision / 资源决策", "h2"), para("Continue a bounded CPU/API pilot and do not expand to high-cost experiments yet. / 继续受控 CPU/API pilot，暂不扩大为高成本实验。", "body"), para("Boundary / 边界", "h2"), para("This report does not calculate paper acceptance probability. Scores are offline P-Idea diagnostics. / 本报告不计算论文接收概率，所有数值都是离线 P-Idea 诊断结果。", "small")]
    return story


def main():
    cards = json.loads(CARD_PATH.read_text(encoding="utf-8")); card = next(x for x in cards if x["id"] == "contamination_matched_gain_controls")
    result = p_idea.score_card(card, include_sensitivity=True); OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=16 * mm, bottomMargin=19 * mm, title="P-Idea single idea score report")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal"); doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=footer)]); doc.build(build(card, result)); print(OUTPUT)


if __name__ == "__main__": main()
