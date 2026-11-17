# -*- coding: utf-8 -*-
"""小论文初稿 v1 → Word 文档（解析 md 结构：标题/段落/表格/代码块/图片就近嵌入）。"""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = Path("/mnt/d/project/iot-agent-refactored/归档文档/论文实验-本地优先代理-2026-11")
MD = BASE / "小论文初稿-本地优先代理-v1.md"
OUT = BASE / "小论文初稿-本地优先代理-v1.docx"
FIG = {"图 1": "fig1_tsr_epr.png", "图 2": "fig2_detector_prf.png",
       "图 3": "fig3_failure_modes.png", "图 4": "fig4_tradeoff.png"}

doc = Document()
# 全局字体：中文宋体、西文 Times New Roman
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
for i, sz in [(1, 14), (2, 12), (3, 11)]:
    hs = doc.styles[f"Heading {i}"]
    hs.font.name = "Times New Roman"
    hs.font.size = Pt(sz)
    hs.font.bold = True
    hs.font.color.rgb = RGBColor(0, 0, 0)
    if hs.element.rPr is not None and hs.element.rPr.rFonts is not None:
        hs.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

def add_runs(p, text):
    """处理 **bold** 与 `code` 内联标记。"""
    for seg in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not seg:
            continue
        if seg.startswith("**") and seg.endswith("**"):
            r = p.add_run(seg[2:-2]); r.bold = True
        elif seg.startswith("`") and seg.endswith("`"):
            r = p.add_run(seg[1:-1]); r.font.name = "Consolas"
            r.font.size = Pt(9.5)
        else:
            p.add_run(seg)

lines = MD.read_text(encoding="utf-8").splitlines()
i, n = 0, len(lines)
first_heading_done = False
while i < n:
    ln = lines[i]
    s = ln.strip()
    if not s:
        i += 1; continue
    # 主标题（首个 # 行）
    if s.startswith("# ") and not first_heading_done:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(s[2:]); r.bold = True; r.font.size = Pt(16)
        first_heading_done = True
        i += 1; continue
    if s.startswith("### "):
        doc.add_heading(s[4:], level=3); i += 1; continue
    if s.startswith("## "):
        doc.add_heading(s[3:], level=2); i += 1; continue
    if s.startswith("# "):
        doc.add_heading(s[2:], level=1); i += 1; continue
    # 代码块
    if s.startswith("```"):
        i += 1
        code = []
        while i < n and not lines[i].strip().startswith("```"):
            code.append(lines[i]); i += 1
        i += 1
        for cl in code:
            p = doc.add_paragraph()
            r = p.add_run(cl if cl else " ")
            r.font.name = "Consolas"; r.font.size = Pt(9)
            p.paragraph_format.space_after = Pt(0)
        continue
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
            tb.style = "Table Grid"
            for ri, row in enumerate(rows):
                for ci, cell in enumerate(row[:len(tb.columns)]):
                    c = tb.rows[ri].cells[ci]
                    c.text = ""
                    para = c.paragraphs[0]
                    add_runs(para, cell)
                    if ri == 0:
                        for r_ in para.runs:
                            r_.bold = True
            doc.add_paragraph()
        continue
    # 引注块 >
    if s.startswith(">"):
        p = doc.add_paragraph()
        r_ = p.add_run(s.lstrip("> ").strip())
        r_.italic = True; r_.font.size = Pt(9.5)
        r_.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        i += 1; continue
    # 分隔线
    if re.fullmatch(r"-{3,}", s):
        i += 1; continue
    # 普通段落（含列表项）
    p = doc.add_paragraph()
    if re.match(r"^\d+\.\s", s):
        p.paragraph_format.left_indent = Cm(0.5)
    add_runs(p, s)
    # 图片就近嵌入：段落提及"（图 N"时，其后插入对应 png
    for key, fname in FIG.items():
        if key in s and (BASE / "figures" / fname).exists():
            doc.add_picture(str(BASE / "figures" / fname), width=Cm(12.5))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rc = cap.add_run(fname.replace(".png", ""))
            rc.font.size = Pt(9); rc.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    i += 1

doc.save(OUT)
print("已生成:", OUT)
