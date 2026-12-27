#!/usr/bin/env python3
"""Create a readable PDF overview of the current P-Idea protocol and audit."""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "P_IDEA_v0_2_report.pdf"
AUDIT = ROOT / "outputs" / "UNIFIED_BATCH_AUDIT_2026-12-27.json"


def register_fonts() -> str:
    noto = Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf")
    if noto.exists():
        # Noto's Unicode cmap improves copy/search behavior for Chinese text.
        pdfmetrics.registerFont(TTFont("PideaSans", str(noto)))
        pdfmetrics.registerFont(TTFont("PideaSansBold", str(noto)))
        return "PideaSans"
    regular = Path(r"C:\Windows\Fonts\simhei.ttf")
    bold = Path(r"C:\Windows\Fonts\simsunb.ttf")
    if regular.exists():
        pdfmetrics.registerFont(TTFont("PideaSans", str(regular)))
        if bold.exists():
            pdfmetrics.registerFont(TTFont("PideaSansBold", str(bold)))
        return "PideaSans"
    return "Helvetica"


FONT = register_fonts()
BOLD = "PideaSansBold" if "PideaSansBold" in pdfmetrics.getRegisteredFontNames() else FONT


def styles() -> dict[str, ParagraphStyle]:
    return {
        "title": ParagraphStyle("title", fontName=BOLD, fontSize=24, leading=31, textColor=colors.HexColor("#16324F"), alignment=TA_CENTER, spaceAfter=12),
        "subtitle": ParagraphStyle("subtitle", fontName=FONT, fontSize=11, leading=17, textColor=colors.HexColor("#49657A"), alignment=TA_CENTER, spaceAfter=22),
        "h1": ParagraphStyle("h1", fontName=BOLD, fontSize=16, leading=22, textColor=colors.HexColor("#16324F"), spaceBefore=4, spaceAfter=9),
        "h2": ParagraphStyle("h2", fontName=BOLD, fontSize=12, leading=17, textColor=colors.HexColor("#1D5575"), spaceBefore=7, spaceAfter=5),
        "body": ParagraphStyle("body", fontName=FONT, fontSize=9.3, leading=15, textColor=colors.HexColor("#233746"), spaceAfter=6),
        "small": ParagraphStyle("small", fontName=FONT, fontSize=7.8, leading=11, textColor=colors.HexColor("#536B7B"), spaceAfter=4),
        "callout": ParagraphStyle("callout", fontName=FONT, fontSize=10, leading=16, textColor=colors.HexColor("#16324F"), backColor=colors.HexColor("#EAF4F8"), borderColor=colors.HexColor("#A8CEDB"), borderWidth=0.6, borderPadding=9, spaceAfter=10),
        "code": ParagraphStyle("code", fontName="Courier", fontSize=7.5, leading=11, textColor=colors.HexColor("#18354A"), backColor=colors.HexColor("#F1F4F6"), borderColor=colors.HexColor("#D2DCE2"), borderWidth=0.5, borderPadding=7, spaceAfter=8),
    }


S = styles()


def p(text: str, style: str = "body") -> Paragraph:
    return Paragraph(text, S[style])


def bullet(text: str) -> Paragraph:
    return p(f"• {text}")


def table(data, widths, header=True, font_size=7.7):
    converted = []
    for r, row in enumerate(data):
        converted.append([cell if isinstance(cell, Paragraph) else p(str(cell), "small") for cell in row])
    t = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B8C8D2")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCEBF1")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#16324F"))]
    for idx in range(1 if header else 0, len(data)):
        if idx % 2 == 0:
            commands.append(("BACKGROUND", (0, idx), (-1, idx), colors.HexColor("#F7FAFB")))
    t.setStyle(TableStyle(commands))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#C9D6DE"))
    canvas.line(18 * mm, 14 * mm, 192 * mm, 14 * mm)
    canvas.setFont(FONT, 7.5)
    canvas.setFillColor(colors.HexColor("#637885"))
    canvas.drawString(18 * mm, 9 * mm, "P-Idea v0.2 | Offline LLM research-idea triage")
    canvas.drawRightString(192 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_story(audit: dict) -> list:
    counts = audit["counts"]
    overall = audit["overall"]
    story = []
    story += [Spacer(1, 30 * mm), p("P-Idea v0.2", "title"), p("大模型研究 idea 的离线前置筛选报告", "subtitle")]
    story += [p("当前版本说明", "h2"), p("本报告说明 P-Idea 如何把创新性、机制、反例、证据和执行合同合并为一个可审计的 idea 阶段资源决策工具。它用于决定一个方向是否值得继续验证，不用于替代完整论文评审。", "callout")]
    story += [p("报告快照", "h2"), table([["项目", "当前值"], ["协议版本", "P-Idea v0.2"], ["中央 ledger", "1,000 个唯一 ID"], ["统一源文件视图", f"{counts['unique_ids']} 个唯一 ID，{counts['card_occurrences']} 条记录"], ["测试", "35 passed"], ["接收概率", "本报告不计算"], ["最新提交", "d6ba938"],], [52 * mm, 118 * mm])]
    story += [Spacer(1, 15 * mm), p("适用范围", "h2"), p("只面向大模型相关研究 idea。应用型 idea 可以使用 code-only 执行合同，用脚本、固定输入和离线指标完成审计，不要求实机演示。", "body"), PageBreak()]

    story += [p("一、P-Idea 报告包含什么", "h1")]
    story += [p("一份单 idea 报告有六个层次", "body")]
    story += [table([["层次", "报告内容", "作用"], ["N0", "P-Accept Innovation Index，0 到 10", "只描述创新性位置"], ["IdeaScore", "raw_score、coverage、conservative_score", "综合资源筛选信号"], ["维度证据", "机制、反例、留出、基线、复现", "说明分数由什么支持"], ["硬门槛", "pass、partial、fail、unknown", "防止高分绕过关键证据"], ["状态", "STOP_OR_MERGE 到 ORAL_BP_CANDIDATE", "给出继续、观察或阻断动作"], ["审计诊断", "分歧、敏感性、输入校验、来源 provenance", "保留不确定性和复核线索"]], [34 * mm, 82 * mm, 54 * mm])]
    story += [Spacer(1, 6), p("典型 JSON 结果", "h2")]
    story += [p('{"p_accept_innovation": {"score_0_10": 7},<br/>"idea_score": 62.5, "raw_score": 78.1,<br/>"conservative_score": 62.5, "coverage": 0.80,<br/>"status": "HIGH_SCORE_BLOCKED",<br/>"score_is_not_p_accept": true}', "code")]
    story += [p("关键约束", "h2"), bullet("missing 和有证据的零分严格区分"), bullet("没有证据的维度保留 missing，不用 0 掩盖缺失"), bullet("高分但关键门槛 unknown 时只能阻断"), bullet("重复候选只给人工复核建议，不自动合并")]
    story += [PageBreak(), p("二、评分方法", "h1")]
    story += [p("第一层是 N0 创新性分量", "h2"), p("标准路线包含 new_problem、new_paradigm、insight、new_scenario、new_algorithm 和 pioneer_bonus，并扣除三类惩罚。分析型 idea 只有在基础问题、范式和 insight 同时达到门槛时，才使用 field_impact 路线。", "body")]
    story += [p("第二层是 IdeaScore", "h2"), table([["维度", "权重"], ["创新性 N0", "25"], ["机制因果性与可辨识性", "20"], ["可证伪性与反例设计", "15"], ["证据准备度与独立留出", "15"], ["跨任务外部有效性", "10"], ["强基线区分度", "10"], ["可复现性与资源效率", "5"]], [120 * mm, 50 * mm])]
    story += [p("计算关系", "h2"), p("raw_score 是已经评分维度的加权平均。coverage 是已经覆盖的权重比例。conservative_score 把未覆盖部分按保守方式计入。idea_score 是 conservative_score 的兼容别名。", "callout")]
    story += [p("状态分层", "h2"), table([["分数区间", "状态", "动作"], ["0-54", "STOP_OR_MERGE", "停止或并入已有方向"], ["55-69", "OBSERVE", "先补最近邻和反例"], ["70-84", "RESEARCH_READY", "可以继续 CPU/API 验证"], ["85-100", "ORAL_BP_CANDIDATE", "只有全部硬门槛通过才可使用"]], [35 * mm, 52 * mm, 83 * mm])]
    story += [PageBreak(), p("三、从 idea 到报告的产出流程", "h1")]
    flow = [["1. 建卡", "固定 claim、近邻、预测和停止条件"], ["2. 结构校验", "检查必填字段、分数范围和 gate 枚举"], ["3. 创新评审", "独立填写 N0 和 novelty route"], ["4. 机制红队", "检查干预、中介、方向性预测和最强反例"], ["5. 证据审计", "检查负控、独立留出、强基线和伪影控制"], ["6. 计算分数", "输出 raw、coverage、conservative 和敏感性"], ["7. 状态分类", "生成 blocking_gates 和下一步验证动作"], ["8. 批量冻结", "去重、冲突检查、分批统计并保存历史"]]
    story += [table([["阶段", "产出"]] + flow, [34 * mm, 136 * mm])]
    story += [p("CLI 入口", "h2"), p("单 idea 评分", "small"), p("python p_idea.py score --input my_idea.json --output my_idea.score.json", "code"), p("批量评分", "small"), p("python p_idea.py batch --input ideas.json --output ideas.scores.json", "code"), p("成对比较", "small"), p("python p_idea.py compare --input ideas.json --output ideas.compare.json", "code"), p("ledger 转换和统一审计", "small"), p("python experiments/ledger_to_cards.py ...<br/>python experiments/audit_unified_batches.py ...", "code")]
    story += [PageBreak(), p("四、应用型 idea 的 code-only 合同", "h1")]
    story += [p("应用型卡片使用 idea_type=application 和 execution_mode=code_only。application_audit 必须包含六类字段", "callout")]
    story += [table([["字段", "要求"], ["runnable_script", "脚本 path 和 command"], ["inputs", "固定、可复用的输入文件或 fixture"], ["metrics", "可计算的输出指标"], ["baselines", "朴素 baseline 和最接近的强 baseline"], ["negative_controls", "随机、打乱或无关干预控制"], ["stop_conditions", "何时停止，不继续消耗资源"], ["hardware_demo_required", "必须为 false"]], [52 * mm, 118 * mm])]
    story += [p("这是一份执行合同，不是科学证据本身。脚本可运行只说明 idea 可以进入离线验证。机制因果性、负控有效性、独立留出和强基线仍然要通过独立证据门槛。", "body")]
    story += [p("应用卡示例", "h2"), p('{"idea_type": "application",<br/>"execution_mode": "code_only",<br/>"application_audit": {<br/>  "runnable_script": {"path": "scripts/run.py", "command": "python scripts/run.py --input fixtures/"},<br/>  "inputs": ["fixtures/"], "metrics": ["macro_f1"],<br/>  "baselines": ["majority baseline"],<br/>  "negative_controls": ["shuffled labels"],<br/>  "stop_conditions": ["stop if baseline is not exceeded"],<br/>  "hardware_demo_required": false<br/>}}', "code")]
    story += [PageBreak(), p("五、最新 1,000 卡审计快照", "h1")]
    story += [p("中央 ledger 与统一源文件视图必须分开理解。中央 ledger 是 1,000 个唯一 ID。四条主线的所有源文件合并后包含重复表示，因此是更大的审计集合。", "callout")]
    story += [table([["指标", "当前值"], ["中央 ledger", "1,000 rows / 1,000 unique IDs"], ["统一记录", f"{counts['card_occurrences']}"], ["统一唯一 ID", f"{counts['unique_ids']}"], ["exact duplicate groups", f"{counts['exact_duplicate_ids']}"], ["近重复候选", f"{counts['near_duplicate_candidates']}"], ["高置信合并建议", f"{counts['near_duplicate_merge_candidates']}"], ["自动合并", "0"], ["invalid unique cards", f"{overall['invalid_cards']}"], ["invalid occurrences", f"{overall['invalid_card_occurrences']}"], ["novelty-only 未验证", f"{overall['score_quality']['novelty_only_unvalidated']}"], ["status", "全部 STOP_OR_MERGE"]], [78 * mm, 92 * mm])]
    story += [p("证据层级", "h2"), table([["集合", "missing", "mock_only", "unclassified", "其他"], ["authoritative unique cards", overall["evidence_levels"]["missing"], overall["evidence_levels"]["mock_only"], overall["evidence_levels"]["unclassified"], "0"], ["all occurrences", overall["evidence_levels_all_occurrences"]["missing"], overall["evidence_levels_all_occurrences"]["mock_only"], overall["evidence_levels_all_occurrences"]["unclassified"], "0"]], [65 * mm, 25 * mm, 25 * mm, 35 * mm, 20 * mm])]
    story += [p("这份快照中的 missing 没有升级为验证证据。mock_only 只表示协议或 mock 层面的结果。", "body")]
    story += [PageBreak(), p("六、边界、限制和使用建议", "h1")]
    story += [p("当前 P-Idea 是内部 provisional triage 协议，主要用途是减少无效实验和重复选题。它仍然需要更多人工双评、已完成 pilot 结果和独立留出任务做校准。", "callout")]
    story += [p("已知限制", "h2"), bullet("近重复检测是审计候选，不等于科学上的同一机制"), bullet("不同批次可能为同一 ID 提供不同 title 或 claim，冲突会被保留"), bullet("应用型 code-only 合同保证可运行性，不保证研究 claim 成立"), bullet("coverage 很低时，IdeaScore 只能作为保守的资源筛选信号"), bullet("报告是时间点快照，后续 ledger 增长需要重新冻结")]
    story += [p("建议的下一步", "h2"), bullet("对高置信重复建议逐条核对机制 delta，决定合并、保留或重写 ID"), bullet("先补 mechanism、negative_control 和 independent_holdout，再考虑提高状态"), bullet("为应用卡运行 code-only 最小脚本，并把输出、版本、seed 和停止条件写回卡片"), bullet("用独立评审和已完成 pilot 结果进行权重敏感性校准")]
    story += [p("仓库位置", "h2"), p("C:/Users/zrx/Documents/Codex/2026-12-24/new-chat-2/p-idea-repo", "code"), p("本 PDF 由 experiments/create_pdf_report.py 生成。它是当前协议和审计快照的可视化摘要，机器可读结果仍以 outputs/*.json 为准。", "small")]
    return story


def main() -> None:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=17 * mm, bottomMargin=19 * mm, title="P-Idea v0.2 Report", author="P-Idea")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=footer)])
    doc.build(build_story(audit))
    print(OUTPUT)


if __name__ == "__main__":
    main()
