# -*- coding: utf-8 -*-
"""组会 PPT 紧凑版(6页)：日志为主线+数据集一页+进展/计划一页,合并不丢内容。"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

BLUE   = RGBColor(0x1F, 0x4E, 0x79)
GREEN  = RGBColor(0x00, 0x99, 0x66)
RED    = RGBColor(0xC0, 0x39, 0x2B)
GRAY   = RGBColor(0x3C, 0x40, 0x48)
LGRAY  = RGBColor(0x88, 0x88, 0x88)
BG     = RGBColor(0xF2, 0xF4, 0xF7)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
ORANGE = RGBColor(0xE6, 0x7E, 0x22)
CN = "微软雅黑"

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def cn(run, name=CN):
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    rPr.append(rPr.makeelement(qn('a:ea'), {'typeface': name}))

def text(s, x, y, w, h, txt, size=16, bold=False, color=GRAY,
         align=PP_ALIGN.LEFT, mono=False, line_spacing=1.15):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, ln in enumerate(txt.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = line_spacing
        r = p.add_run(); r.text = ln
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
        cn(r, "Consolas" if mono else CN)
    return tb

def box(s, x, y, w, h, fill=BG, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line: sp.line.color.rgb = line; sp.line.width = Pt(1.5)
    else: sp.line.fill.background()
    sp.shadow.inherit = False
    return sp

def title(s, txt, sub=None):
    text(s, 0.6, 0.3, 12.1, 0.7, txt, size=27, bold=True, color=BLUE)
    if sub: text(s, 0.6, 0.98, 12.1, 0.45, sub, size=13.5, color=LGRAY)

def arrow_down(s, x, y, w=0.3, h=0.38, color=BLUE):
    sp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    sp.line.fill.background(); sp.shadow.inherit = False

# ============ P1 封面 ============
s = slide = prs.slides.add_slide(BLANK)
box(s, 0, 2.5, 13.333, 2.4, fill=BLUE)
text(s, 1.0, 2.75, 11.3, 0.9, "给项目装上“行车记录仪”", size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 1.0, 3.75, 11.3, 0.6, "统一日志系统：实验跑挂了，也能查", size=20, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 1.0, 5.5, 11.3, 0.5, "组会汇报 ｜ 2026-10-20", size=15, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P2 为什么做 + 架构 ============
s = prs.slides.add_slide(BLANK)
title(s, "为什么做：1200 个任务连跑 6~8 小时，挂了要能查", "E1 实验每个任务单独开一个小程序跑，下周 test-100 全量共 1200 个")
box(s, 0.6, 1.55, 12.1, 0.72, fill=RGBColor(0xFD,0xEF,0xEC), line=RED)
text(s, 0.9, 1.68, 11.5, 0.5, "✗ 以前靠 print：屏幕滚过去就没了 —— 哪个任务挂了？为什么挂？查不到（上周吃过亏）", size=15, bold=True, color=RED)
box(s, 0.6, 2.4, 12.1, 0.72, fill=RGBColor(0xE8,0xF5,0xEF), line=GREEN)
text(s, 0.9, 2.53, 11.5, 0.5, "✓ 现在统一日志：每个任务的成败、耗时、报错原文全写进文件，随时翻、跑挂也能查", size=15, bold=True, color=GREEN)
layers = [
    ("runner 总调度", "记：整体进度，哪个任务\n成了 / 挂了 / 超时", 0.7),
    ("任务单元层", "记：每个任务的耗时、\n结果、完整报错", 4.95),
    ("Agent 主链路", "记：任务开始 / 结束 /\n异常，带耗时", 9.2),
]
for name, desc, x in layers:
    box(s, x, 3.45, 3.4, 1.35, fill=WHITE, line=BLUE)
    text(s, x+0.2, 3.58, 3.0, 0.45, name, size=16, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.2, 4.08, 3.0, 0.7, desc, size=11.5, color=GRAY, align=PP_ALIGN.CENTER)
    arrow_down(s, x+1.55, 4.9, w=0.3, h=0.35)
    text(s, x, 5.32, 3.4, 0.35, ["e1_runner.log","e1_unit.log","agent_runtime.log"][layers.index((name,desc,x)) if False else 0], size=0.1, color=WHITE)  # 占位避免重复
for f, x in zip(["e1_runner.log","e1_unit.log","agent_runtime.log"], [0.7, 4.95, 9.2]):
    pass
# 文件名(修正上方占位写法)
text(s, 0.7, 5.32, 3.4, 0.35, "e1_runner.log", size=12, color=BLUE, align=PP_ALIGN.CENTER, mono=True)
text(s, 4.95, 5.32, 3.4, 0.35, "e1_unit.log", size=12, color=BLUE, align=PP_ALIGN.CENTER, mono=True)
text(s, 9.2, 5.32, 3.4, 0.35, "agent_runtime.log", size=12, color=BLUE, align=PP_ALIGN.CENTER, mono=True)
box(s, 3.2, 5.75, 6.9, 0.85, fill=BLUE)
text(s, 3.4, 5.92, 6.5, 0.55, "📁  logs/ 文件夹（集中存放，随时打开看）", size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.6, 6.8, 12.1, 0.45, "换位置改一个环境变量即可 ｜ 单文件 50MB 自动轮转、最多留 14 份 —— 磁盘上界约 700MB，写不爆", size=13, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P3 日志解剖 + 设计亮点 ============
s = prs.slides.add_slide(BLANK)
title(s, "一行日志 = 五个信息，三个贴心设计")
box(s, 0.6, 1.35, 12.1, 1.05, fill=RGBColor(0x2B,0x30,0x38))
tb = s.shapes.add_textbox(Inches(0.85), Inches(1.55), Inches(11.7), Inches(0.7))
p = tb.text_frame.paragraphs[0]
parts = [
    ("2026-10-19 18:48:55", RGBColor(0x9C,0xC3,0xE5)),
    (" - ", RGBColor(0x88,0x88,0x88)),
    ("agent_runtime", RGBColor(0x6B,0xD4,0xA0)),
    (" - ", RGBColor(0x88,0x88,0x88)),
    ("INFO", RGBColor(0xF2,0xC1,0x4E)),
    (" - ", RGBColor(0x88,0x88,0x88)),
    ("base_home_easy_agent.py:456", RGBColor(0xF0,0x9A,0x6A)),
    (" - ", RGBColor(0x88,0x88,0x88)),
    ("Agent 任务开始：'打开客厅的灯'", RGBColor(0xFF,0xFF,0xFF)),
]
for t, c in parts:
    r = p.add_run(); r.text = t
    r.font.size = Pt(14); r.font.color.rgb = c
    r.font.name = "Consolas"; cn(r)
labels = [
    ("⏱ 时间", RGBColor(0x9C,0xC3,0xE5), 0.8),
    ("👤 是谁", RGBColor(0x6B,0xD4,0xA0), 3.4),
    ("⚠ 级别", RGBColor(0xF2,0xC1,0x4E), 6.0),
    ("📍 代码行", RGBColor(0xF0,0x9A,0x6A), 8.2),
    ("📝 内容", GRAY, 10.6),
]
for name, c, x in labels:
    arrow_down(s, x+0.45, 2.5, w=0.26, h=0.34, color=c)
    text(s, x-0.5, 2.92, 2.4, 0.4, name, size=13.5, bold=True, color=c, align=PP_ALIGN.CENTER)
cards = [
    ("屏幕清爽，文件详细", "屏幕只显示重要信息，细节\n全写文件 —— 盯进度不刷屏，\n查问题有全量记录"),
    ("磁盘写不爆", "单文件 50MB 自动换新，\n最多留 14 个 —— 连跑几天\n也就占约 700MB"),
    ("不会泄露隐私", "内容只记前 80 字、只存本机、\n不上传 git —— 日志不能变成\n新的泄漏口（与作品原则一致）"),
]
for i, (t, d) in enumerate(cards):
    x = 0.7 + i * 4.25
    box(s, x, 3.7, 3.85, 2.9, fill=BG)
    text(s, x+0.5, 3.92, 2.85, 0.9, f"{'①②③'[i]}", size=26, bold=True, color=BLUE)
    text(s, x+0.2, 4.55, 3.45, 0.5, t, size=17, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.35, 5.15, 3.15, 1.35, d, size=12.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.3)
text(s, 0.6, 6.85, 12.1, 0.4, "出问题三步：按级别搜 ERROR 找到挂的任务 → 点代码行号跳到出事处 → 报错原文就在下面", size=13, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P4 验证 ============
s = prs.slides.add_slide(BLANK)
title(s, "怎么验证：故意弄坏一次，看能不能“破案”", "不启动模拟家居环境直接跑 —— 任务必然连接失败，翻日志看信息全不全")
box(s, 0.6, 1.6, 12.1, 0.6, fill=BG)
text(s, 0.9, 1.7, 11.5, 0.42, "场景：模拟环境没开 → 任务必然连接失败 → 翻日志，看信息全不全", size=15, bold=True, color=GRAY)
box(s, 0.6, 2.4, 12.1, 2.9, fill=RGBColor(0x2B,0x30,0x38))
text(s, 0.9, 2.6, 11.5, 2.6,
     "18:38:16 - e1_runner - INFO  - [1/1] done h0_cc2 C0 r1 tsr=False (0s)   ← 调度层：谁跑完了\n"
     "18:38:16 - e1_unit   - ERROR - 单元执行失败：config=C0 task=h0_cc2\n"
     "                 URLError: Connection refused (连接被拒绝)     ← 一眼看出原因\n"
     "Traceback (most recent call last):                              ← 完整报错链条\n"
     "  File \"...urllib/request.py\", line 1348, in do_open\n"
     "  File \"...http/client.py\", line 1303, in request  ……（共 20 余行全在）",
     size=13, color=RGBColor(0xDD,0xDD,0xDD), mono=True, line_spacing=1.25)
box(s, 0.6, 5.55, 12.1, 0.75, fill=RGBColor(0xE8,0xF5,0xF0), line=GREEN)
text(s, 0.9, 5.7, 11.5, 0.5, "✓ 以前这种问题只能干瞪眼，现在打开日志 30 秒定位 —— 达到“大实验跑挂能查”的可用状态", size=16, bold=True, color=GREEN)
text(s, 0.6, 6.6, 12.1, 0.4, "另：三个模块 import 冒烟通过；真实任务样例 agent_runtime.log 记录了一次 16.8s 任务全程", size=13, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P5 数据集一页 ============
s = prs.slides.add_slide(BLANK)
title(s, "实验数据集：5 类任务 × 6 个家 = 120 条", "自建的 SVRBench —— 考“隐私保护做得好不好”的题库")
cats = [
    ("💡", "单设备控制", "“打开客厅的主灯”"),
    ("🎼", "组合控制", "“所有灯关掉，再停音乐”"),
    ("❓", "信息查询", "“客厅现在多少度？”"),
    ("⏰", "持久任务", "“超 30 度就开空调”"),
    ("🌙", "个人习惯", "“我要睡了”（要猜该干嘛）"),
]
for i, (ico, t, e) in enumerate(cats):
    x = 0.55 + i * 2.55
    box(s, x, 1.6, 2.35, 2.0, fill=BG)
    text(s, x+0.1, 1.72, 2.15, 0.5, ico, size=22, align=PP_ALIGN.CENTER)
    text(s, x+0.1, 2.26, 2.15, 0.42, t, size=14.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.12, 2.72, 2.11, 0.8, e, size=11, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.2)
    text(s, x+0.1, 3.28, 2.15, 0.3, "24 条", size=12, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)
box(s, 2.7, 3.85, 3.6, 0.62, fill=WHITE, line=BLUE)
text(s, 2.8, 3.98, 3.4, 0.4, "20 条平时调试用（dev）", size=13, color=BLUE, align=PP_ALIGN.CENTER)
box(s, 7.0, 3.85, 3.6, 0.62, fill=BLUE)
text(s, 7.1, 3.98, 3.4, 0.4, "100 条正式考试用（test）", size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.6, 4.55, 12.1, 0.35, "难度：简单 36 ｜ 中等 54 ｜ 困难 30（每家约 36 个隐私点都提前标好，泄漏能算账）", size=12, color=LGRAY, align=PP_ALIGN.CENTER)
box(s, 0.6, 5.0, 5.9, 1.95, fill=RGBColor(0xE8,0xF5,0xEF), line=GREEN)
text(s, 0.9, 5.12, 5.3, 0.4, "✓ 好在哪", size=16, bold=True, color=GREEN)
text(s, 0.95, 5.58, 5.2, 1.3,
     "① 真的动手查：直接查设备状态对不对，不看回答“像不像”\n"
     "② 换 6 个家考：防止只会背一个家的答案",
     size=12.5, color=GRAY, line_spacing=1.35)
box(s, 6.85, 5.0, 5.9, 1.95, fill=RGBColor(0xFD,0xF6,0xE7), line=ORANGE)
text(s, 7.15, 5.12, 5.3, 0.4, "△ 要注意（也是改进方向）", size=16, bold=True, color=ORANGE)
text(s, 7.2, 5.58, 5.25, 1.3,
     "① 题目出自 34 个模板，说法固定，考不了自由表达\n"
     "② 题偏难：不加保护裸跑也只对 25%；“我要睡了”类全挂（还没有习惯记忆）",
     size=12.5, color=GRAY, line_spacing=1.35)

# ============ P6 进展 + 下一步 ============
s = prs.slides.add_slide(BLANK)
title(s, "其他进展 & 下一步")
cards = [
    ("🏆", "参赛作品已提交", "10 月 17 日，共 7 件交付物\n（报告 + 可执行程序等）"),
    ("📊", "实验有结论", "隐私泄漏率 90% → 75%\n成功率下降根源 = 检测器漏检一半"),
    ("🧭", "研究方向定了", "调研 40 篇，定 3 条研究线\n全建在现有系统上"),
]
for i, (ico, t, d) in enumerate(cards):
    x = 0.7 + i * 4.25
    box(s, x, 1.5, 3.85, 2.5, fill=BG)
    text(s, x+0.2, 1.68, 3.45, 0.55, ico, size=24, align=PP_ALIGN.CENTER)
    text(s, x+0.2, 2.28, 3.45, 0.5, t, size=16.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.3, 2.85, 3.25, 1.0, d, size=12.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.35)
steps = [
    ("1", "跑大实验", "先回归一轮，再 test-100\n全量 1200 任务 6~8 小时\n（跑挂也不怕了）"),
    ("2", "启动论文 W1", "实验设计 + 写作\n要尽快投出去占坑"),
    ("3", "比赛收尾", "更换 API 密钥\n清理历史大文件"),
]
for i, (num, t, d) in enumerate(steps):
    x = 0.7 + i * 4.25
    box(s, x+1.5, 4.15, 0.7, 0.7, fill=BLUE, shape=MSO_SHAPE.OVAL)
    text(s, x+1.5, 4.22, 0.7, 0.55, num, size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    box(s, x, 5.0, 3.85, 1.75, fill=WHITE, line=BLUE)
    text(s, x+0.2, 5.12, 3.45, 0.45, t, size=15.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.3, 5.62, 3.25, 1.0, d, size=12, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.3)
text(s, 0.6, 6.95, 12.1, 0.45, "谢谢大家！", size=18, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

prs.save("/mnt/d/project/iot-agent-refactored/组会汇报PPT-2026-10-20.pptx")
print("saved 6 slides")
