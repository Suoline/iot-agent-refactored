# -*- coding: utf-8 -*-
"""小论文 docx 生成器 v3：中文期刊标准排版。
规范：正文小四宋体/两端对齐/1.5倍行距/首行缩进2字符(字符单位)；
一级标题黑体四号、二级黑体小四；表题居中表上方、图注居中图下方；
参考文献五号悬挂缩进；摘要段"摘要："引导。
"""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = Path("/mnt/d/project/iot-agent-refactored/归档文档/论文实验-本地优先代理-2026-11")
MD = BASE / "小论文初稿-本地优先代理-v1.md"
OUT = BASE / "小论文初稿-本地优先代理-v1.docx"
FIG = {"图 1": ("fig1_tsr_epr.png", "五配置任务成功率（TSR）与端到端防护率（EPR）"),
       "图 2": ("fig2_detector_prf.png", "敏感检测器 Precision/Recall/F1 按配置对比"),
       "图 3": ("fig3_failure_modes.png", "失败模式迁移（反问/未行动/结果错误）"),
       "图 4": ("fig4_tradeoff.png", "隐私-效用权衡散点（右上为优）"),
       "图 5": ("fig5_architecture.png", "本地优先代理系统架构与数据流")}

doc = Document()
for sec in doc.sections:
    sec.left_margin = sec.right_margin = Cm(2.6)
    sec.top_margin = sec.bottom_margin = Cm(2.8)

def set_font(run, cn="宋体", en="Times New Roman", size=12, bold=None, italic=None):
    run.font.name = en
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)  # 覆盖 Heading 样式的默认蓝色
    if bold is not None: run.font.bold = bold
    if italic is not None: run.font.italic = italic

def indent_chars(p, first=0, left=0, hanging=0):
    """按字符单位设置缩进（中文标准）。first 与 hanging 互斥，未传即不设。"""
    pPr = p._p.get_or_add_pPr()
    ind = pPr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind"); pPr.append(ind)
    if first:
        ind.set(qn("w:firstLineChars"), str(first))
        ind.attrib.pop(qn("w:hangingChars"), None)
    if left: ind.set(qn("w:leftChars"), str(left))
    if hanging:
        ind.set(qn("w:hangingChars"), str(hanging))
        ind.attrib.pop(qn("w:firstLineChars"), None)

def make_three_line(tb):
    """学术三线表：表级顶线/底线（1.5pt），表头行下线（0.75pt），无竖线。"""
    tblPr = tb._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, val, sz in [("top", "single", "12"), ("bottom", "single", "12"),
                          ("left", "none", "0"), ("right", "none", "0"),
                          ("insideH", "none", "0"), ("insideV", "none", "0")]:
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        if val == "single":
            el.set(qn("w:sz"), sz); el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)
    # 表头行下边框
    for cell in tb.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcB = OxmlElement("w:tcBorders")
        b = OxmlElement("w:bottom")
        b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "6"); b.set(qn("w:color"), "000000")
        tcB.append(b); tcPr.append(tcB)


def body_para():
    p = doc.add_paragraph()
    pf = p.paragraph_format
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0); pf.space_after = Pt(3)
    indent_chars(p, first=200)
    return p

def add_runs(p, text, size=12, cn="宋体"):
    for seg in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not seg: continue
        if seg.startswith("**") and seg.endswith("**"):
            r = p.add_run(seg[2:-2]); set_font(r, cn=cn, size=size, bold=True)
        elif seg.startswith("`") and seg.endswith("`"):
            r = p.add_run(seg[1:-1]); set_font(r, en="Consolas", size=size-1.5)
        else:
            r = p.add_run(seg); set_font(r, cn=cn, size=size)

def heading(text, size, cn="黑体", center=False):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(10); h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if center: h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = h.add_run(text); set_font(r, cn=cn, size=size, bold=True)
    h.style = doc.styles["Heading 2" if size >= 14 else "Heading 3"]
    # 重设 run 字体（套样式后）
    set_font(r, cn=cn, size=size, bold=True)
    return h

lines = MD.read_text(encoding="utf-8").splitlines()
i, n = 0, len(lines)
first_done = False
while i < n:
    s = lines[i].strip()
    if not s:
        i += 1; continue
    # 主标题
    if s.startswith("# ") and not first_done:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(12)
        r = p.add_run(s[2:]); set_font(r, cn="黑体", size=16, bold=True)
        first_done = True; i += 1; continue
    # 标题层级：## → 四号黑体（章），### → 小四黑体（节）
    if s.startswith("### "):
        heading(s[4:], 12); i += 1; continue
    if s.startswith("## "):
        heading(s[3:], 14); i += 1; continue
    # 代码块（算法伪代码）
    if s.startswith("```"):
        i += 1; code = []
        while i < n and not lines[i].strip().startswith("```"):
            code.append(lines[i]); i += 1
        i += 1
        for cl in code:
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.left_indent = Cm(0.75)
            r = p.add_run(cl if cl else " ")
            set_font(r, en="Consolas", size=10.5)
        doc.add_paragraph().paragraph_format.space_after = Pt(0)
        continue
    # 表题行（**表 N …**）
    m_tb = re.fullmatch(r"\*\*(表 \d+[^*]*)\*\*", s)
    if m_tb:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(4)
        r = p.add_run(m_tb.group(1)); set_font(r, cn="黑体", size=10.5, bold=True)
        i += 1; continue
    # 表格
    if s.startswith("|"):
        rows = []
        while i < n and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                rows.append(cells)
            i += 1
        if rows:
            tb = doc.add_table(rows=len(rows), cols=len(rows[0]))
            tb.style = "Normal Table"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
            for ri, row in enumerate(rows):
                for ci, cell in enumerate(row[:len(tb.columns)]):
                    c = tb.rows[ri].cells[ci]; c.text = ""
                    para = c.paragraphs[0]
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    add_runs(para, cell, size=10.5)
                    if ri == 0:
                        for r_ in para.runs: r_.font.bold = True
            make_three_line(tb)
            sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(6)
        continue
    # 引注/说明块（>）
    if s.startswith(">"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        p.paragraph_format.space_after = Pt(3)
        indent_chars(p, left=100)
        r_ = p.add_run(s.lstrip("> ").strip())
        set_font(r_, cn="楷体", size=10.5)
        r_.font.color.rgb = RGBColor(0x50, 0x50, 0x50)
        i += 1; continue
    if re.fullmatch(r"-{3,}", s):
        i += 1; continue
    # 参考文献条目：悬挂缩进五号；编号后补空格使 [1]-[36] 文字起点对齐
    if re.match(r"^\[\d+\]", s):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.space_after = Pt(2)
        indent_chars(p, left=440, hanging=440)
        s = re.sub(r"^\[(\d+)\]\s*",
                   lambda m: f"[{m.group(1)}]" + " " * (3 - len(m.group(1))), s)
        add_runs(p, s, size=10.5)
        i += 1; continue
    # 摘要/关键词引导段
    if s.startswith("**摘要**") or s.startswith("**关键词**"):
        p = body_para(); add_runs(p, s)
        i += 1; continue
    # 无序列表项（- ）：悬挂式——整体缩 2 字符、首行顶格于缩进位
    if s.startswith("- "):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.space_after = Pt(3)
        indent_chars(p, left=200, hanging=200)
        add_runs(p, "• " + s[2:])
        i += 1; continue
    # 有序列表（贡献 1. 2.）：同悬挂式
    if re.match(r"^\d+\.\s", s):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.space_after = Pt(3)
        indent_chars(p, left=200, hanging=200)
        add_runs(p, s)
        i += 1; continue
    # 普通正文段
    p = body_para(); add_runs(p, s)
    # 图片就近嵌入 + 规范图注
    for key, (fname, caption) in FIG.items():
        if f"（{key}" in s and (BASE / "figures" / fname).exists():
            pic_p = doc.add_paragraph(); pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pic_p.paragraph_format.space_before = Pt(6)
            run = pic_p.add_run()
            run.add_picture(str(BASE / "figures" / fname), width=Cm(12.8))
            cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.space_after = Pt(8)
            rc = cap.add_run(f"{key}　{caption}")
            set_font(rc, cn="宋体", size=10.5, bold=True)
    i += 1

doc.save(OUT)
print("已生成:", OUT)
