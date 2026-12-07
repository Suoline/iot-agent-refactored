# -*- coding: utf-8 -*-
"""组会 PPT：统一日志系统(2026-10-20)。每页一个大观点,图示用形状拼,大白话。"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---------- 配色 ----------
BLUE   = RGBColor(0x1F, 0x4E, 0x79)   # 主色
GREEN  = RGBColor(0x00, 0x99, 0x66)   # 好
RED    = RGBColor(0xC0, 0x39, 0x2B)   # 坏
GRAY   = RGBColor(0x3C, 0x40, 0x48)   # 正文
LGRAY  = RGBColor(0x88, 0x88, 0x88)   # 弱化
BG     = RGBColor(0xF2, 0xF4, 0xF7)   # 卡片底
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
    ea = rPr.makeelement(qn('a:ea'), {'typeface': name})
    rPr.append(ea)

def slide():
    return prs.slides.add_slide(BLANK)

def text(s, x, y, w, h, txt, size=18, bold=False, color=GRAY,
         align=PP_ALIGN.LEFT, mono=False, anchor=MSO_ANCHOR.TOP, line_spacing=1.15):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = txt.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run(); r.text = ln
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
        cn(r, "Consolas" if mono else CN)
    return tb

def box(s, x, y, w, h, fill=BG, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, shadow=False):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line:
        sp.line.color.rgb = line; sp.line.width = Pt(1.5)
    else:
        sp.line.fill.background()
    sp.shadow.inherit = False
    return sp

def title(s, txt, sub=None):
    text(s, 0.6, 0.35, 12.1, 0.8, txt, size=30, bold=True, color=BLUE)
    if sub:
        text(s, 0.6, 1.05, 12.1, 0.5, sub, size=15, color=LGRAY)

def arrow_down(s, x, y, w=0.35, h=0.45, color=BLUE):
    sp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    sp.line.fill.background(); sp.shadow.inherit = False
    return sp

# ============ P1 封面 ============
s = slide()
box(s, 0, 2.4, 13.333, 2.6, fill=BLUE)
text(s, 1.0, 2.7, 11.3, 1.0, "给项目装上“行车记录仪”", size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 1.0, 3.8, 11.3, 0.7, "—— 统一日志系统：实验跑挂了，也能查", size=22, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 1.0, 5.6, 11.3, 0.5, "组会汇报 ｜ 2026-10-20", size=16, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P2 为什么要做 ============
s = slide()
title(s, "为什么要做日志？", "接下来的实验：1200 个小任务，连续跑 6~8 小时")
# 左：以前
box(s, 0.6, 1.9, 5.6, 4.4, fill=RGBColor(0xFD,0xEF,0xEC), line=RED)
text(s, 0.9, 2.15, 5.0, 0.6, "✗  以前：靠 print", size=22, bold=True, color=RED)
text(s, 0.9, 2.9, 5.0, 3.2,
     "屏幕输出滚过去就没了\n\n半夜跑挂几个任务：\n\n　 哪个任务挂的？不知道\n　 为什么挂的？不知道\n\n只能重跑一遍碰运气",
     size=16, color=GRAY, line_spacing=1.3)
# 右：现在
box(s, 7.1, 1.9, 5.6, 4.4, fill=RGBColor(0xE8,0xF5,0xEF), line=GREEN)
text(s, 7.4, 2.15, 5.0, 0.6, "✓  现在：统一日志", size=22, bold=True, color=GREEN)
text(s, 7.4, 2.9, 5.0, 3.2,
     "所有记录写进日志文件\n\n半夜跑挂几个任务：\n\n　 哪个任务挂的？一查便知\n　 为什么挂的？报错原文都在\n\n第二天打开文件接着查",
     size=16, color=GRAY, line_spacing=1.3)
text(s, 0.6, 6.6, 12.1, 0.5, "上周全量重跑时吃过这个亏，所以这次先把日志补上，再跑大实验", size=15, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P3 架构图 ============
s = slide()
title(s, "系统一共三层，都写进同一个文件夹", "logs/ 目录下，一个模块一个文件")
layers = [
    ("runner 总调度", "记：整体进度、哪个任务\n成了 / 挂了 / 超时", 0.7),
    ("任务单元层", "记：每个任务的耗时、\n结果、完整报错", 4.95),
    ("Agent 主链路", "记：任务开始 / 结束 /\n异常，带耗时", 9.2),
]
for name, desc, x in layers:
    box(s, x, 1.8, 3.4, 1.5, fill=WHITE, line=BLUE)
    text(s, x+0.2, 1.95, 3.0, 0.5, name, size=18, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.2, 2.5, 3.0, 0.8, desc, size=12.5, color=GRAY, align=PP_ALIGN.CENTER)
    arrow_down(s, x+1.55, 3.45)
files = ["e1_runner.log", "e1_unit.log", "agent_runtime.log"]
for f, x in zip(files, [0.7, 4.95, 9.2]):
    text(s, x, 4.05, 3.4, 0.4, f, size=13, color=BLUE, align=PP_ALIGN.CENTER, mono=True)
box(s, 3.2, 4.6, 6.9, 1.1, fill=BLUE)
text(s, 3.4, 4.78, 6.5, 0.7, "📁  logs/  文件夹（集中存放，随时打开看）", size=19, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.6, 6.1, 12.1, 0.9,
     "换台机器 / 分实验存放？改一个环境变量就行（IOT_AGENT_LOG_DIR）\n写满 50MB 自动换新文件，最多留 14 份 —— 磁盘最多占约 700MB，写不爆",
     size=14, color=LGRAY, align=PP_ALIGN.CENTER, line_spacing=1.3)

# ============ P4 日志长什么样 ============
s = slide()
title(s, "一行日志 = 五个信息")
box(s, 0.6, 2.2, 12.1, 1.2, fill=RGBColor(0x2B,0x30,0x38))
tb = s.shapes.add_textbox(Inches(0.85), Inches(2.45), Inches(11.7), Inches(0.8))
p = tb.text_frame.paragraphs[0]
parts = [
    ("2026-10-19 18:48:55", RGBColor(0x9C,0xC3,0xE5), False),
    (" - ", RGBColor(0x88,0x88,0x88), False),
    ("agent_runtime", RGBColor(0x6B,0xD4,0xA0), False),
    (" - ", RGBColor(0x88,0x88,0x88), False),
    ("INFO", RGBColor(0xF2,0xC1,0x4E), True),
    (" - ", RGBColor(0x88,0x88,0x88), False),
    ("base_home_easy_agent.py:456", RGBColor(0xF0,0x9A,0x6A), False),
    (" - ", RGBColor(0x88,0x88,0x88), False),
    ("Agent 任务开始：'打开客厅的灯'", RGBColor(0xFF,0xFF,0xFF), False),
]
for t, c, b in parts:
    r = p.add_run(); r.text = t
    r.font.size = Pt(15); r.font.color.rgb = c; r.font.bold = b
    r.font.name = "Consolas"; cn(r, "微软雅黑")
labels = [
    ("⏱ 什么时间", RGBColor(0x9C,0xC3,0xE5), 0.7),
    ("👤 是谁打的", RGBColor(0x6B,0xD4,0xA0), 3.3),
    ("⚠ 级别", RGBColor(0xF2,0xC1,0x4E), 5.9),
    ("📍 代码第几行", RGBColor(0xF0,0x9A,0x6A), 7.9),
    ("📝 发生了什么", WHITE, 10.3),
]
for name, c, x in labels:
    arrow_down(s, x+0.5, 3.55, w=0.3, h=0.4, color=c)
    text(s, x-0.6, 4.05, 2.6, 0.5, name, size=15, bold=True, color=(c if c!=WHITE else GRAY), align=PP_ALIGN.CENTER)
text(s, 0.6, 5.1, 12.1, 1.6,
     "出问题时的用法：先按“级别”搜 ERROR 找到挂的任务 →\n点开“代码第几行”直接跳到出事的代码 → 完整报错原文就在下面",
     size=17, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.4)

# ============ P5 三个设计亮点 ============
s = slide()
title(s, "三个贴心的设计")
cards = [
    ("1", "屏幕清爽，文件详细", "屏幕只显示重要信息\n细节全部写进文件\n→ 盯进度不刷屏，查问题有全量记录"),
    ("2", "磁盘写不爆", "单文件写满 50MB 自动换新\n最多保留 14 个文件\n→ 连跑几天也就占约 700MB"),
    ("3", "不会泄露隐私", "内容只记前 80 个字\n只存本机、不上传 git\n→ 日志自己不能变成新的泄漏口"),
]
for i, (num, t, d) in enumerate(cards):
    x = 0.7 + i * 4.25
    box(s, x, 1.8, 3.85, 4.3, fill=BG)
    c = box(s, x+1.55, 1.5, 0.75, 0.75, fill=BLUE, shape=MSO_SHAPE.OVAL)
    text(s, x+1.55, 1.58, 0.75, 0.6, num, size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    text(s, x+0.25, 2.6, 3.35, 0.6, t, size=19, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.35, 3.4, 3.15, 2.5, d, size=14.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.4)
text(s, 0.6, 6.5, 12.1, 0.5, "第 3 条和参赛作品的隐私原则一致：不给系统留任何多余的敏感信息出口", size=14, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P6 验证 ============
s = slide()
title(s, "怎么验证的？故意弄坏一次", "不启动模拟家居环境，直接跑一轮 —— 看日志能不能“破案”")
box(s, 0.6, 1.9, 12.1, 0.7, fill=BG)
text(s, 0.9, 2.02, 11.5, 0.5, "场景：模拟环境没开  →  任务必然连接失败  →  翻日志，看信息全不全", size=17, bold=True, color=GRAY)
box(s, 0.6, 2.9, 12.1, 2.9, fill=RGBColor(0x2B,0x30,0x38))
text(s, 0.9, 3.1, 11.5, 2.6,
     "18:38:16 - e1_runner - INFO  - [1/1] done h0_cc2 C0 r1 tsr=False (0s)   ← 调度层：谁跑完了\n"
     "18:38:16 - e1_unit   - ERROR - 单元执行失败：config=C0 task=h0_cc2\n"
     "                 URLError: Connection refused (连接被拒绝)     ← 一眼看出原因\n"
     "Traceback (most recent call last):                                ← 完整报错链条\n"
     "  File \"...urllib/request.py\", line 1348, in do_open\n"
     "  File \"...http/client.py\", line 1303, in request  ……（共 20 余行全在）",
     size=13.5, color=RGBColor(0xDD,0xDD,0xDD), mono=True, line_spacing=1.25)
box(s, 0.6, 6.1, 12.1, 0.8, fill=RGBColor(0xE8,0xF5,0xF0), line=GREEN)
text(s, 0.9, 6.28, 11.5, 0.5, "✓ 结论：以前这种问题只能干瞪眼，现在打开日志文件 30 秒定位", size=17, bold=True, color=GREEN)

# ============ P7 数据集总览 ============
s = slide()
title(s, "我们的实验数据集：120 条智能家居任务", "自己建的，叫 SVRBench —— 考“隐私保护做得好不好”用的题库")
cats = [
    ("💡", "单设备控制", "“打开客厅的主灯”", "24 条"),
    ("🎼", "组合控制", "“把所有灯关了，\n再停掉音乐”", "24 条"),
    ("❓", "信息查询", "“客厅现在多少度？”", "24 条"),
    ("⏰", "持久任务", "“温度超 30 度\n就自动开空调”", "24 条"),
    ("🌙", "个人习惯", "“我要睡了”\n（要猜出该干嘛）", "24 条"),
]
for i, (ico, t, e, n) in enumerate(cats):
    x = 0.55 + i * 2.55
    box(s, x, 1.75, 2.35, 3.1, fill=BG)
    text(s, x+0.1, 1.95, 2.15, 0.55, ico, size=26, align=PP_ALIGN.CENTER)
    text(s, x+0.1, 2.55, 2.15, 0.5, t, size=16.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.15, 3.1, 2.05, 1.1, e, size=12.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.2)
    text(s, x+0.1, 4.3, 2.15, 0.4, n, size=14, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)
text(s, 0.6, 5.05, 12.1, 0.45, "×  6 个不同的“家”（换房间名、设备、人名）  =  120 条", size=17, bold=True, color=GRAY, align=PP_ALIGN.CENTER)
box(s, 2.7, 5.6, 3.4, 0.75, fill=WHITE, line=BLUE)
text(s, 2.8, 5.78, 3.2, 0.5, "20 条平时调试用（dev）", size=14.5, color=BLUE, align=PP_ALIGN.CENTER)
box(s, 7.2, 5.6, 3.4, 0.75, fill=BLUE)
text(s, 7.3, 5.78, 3.2, 0.5, "100 条正式考试用（test）", size=14.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.6, 6.6, 12.1, 0.4, "难度：简单 36 条 ｜ 中等 54 条 ｜ 困难 30 条", size=14, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P8 数据集亮点与短板 ============
s = slide()
title(s, "这套题库好在哪，还要注意什么")
box(s, 0.6, 1.7, 5.9, 4.7, fill=RGBColor(0xE8,0xF5,0xEF), line=GREEN)
text(s, 0.9, 1.9, 5.3, 0.5, "✓  好在哪", size=20, bold=True, color=GREEN)
text(s, 0.95, 2.55, 5.2, 3.7,
     "① 真的动手查：不看回答“像不像”，\n　 直接查设备状态对不对\n\n"
     "② 换着 6 个家考：防止只会背\n　 一个家的答案\n\n"
     "③ 每家 36 个隐私点都提前标好：\n　 泄漏了多少，能算清楚账",
     size=15, color=GRAY, line_spacing=1.35)
box(s, 6.85, 1.7, 5.9, 4.7, fill=RGBColor(0xFD,0xF6,0xE7), line=ORANGE)
text(s, 7.15, 1.9, 5.3, 0.5, "△  要注意什么", size=20, bold=True, color=ORANGE)
text(s, 7.2, 2.55, 5.25, 3.7,
     "① 题目出自 34 个模板：说法固定，\n　 还考不了自由表达\n\n"
     "② 题偏难：不加保护裸跑，\n　 也只做对 25%\n\n"
     "③ “我要睡了”这类全挂：系统还\n　 没有用户习惯记忆，24 条送命题",
     size=15, color=GRAY, line_spacing=1.35)
text(s, 0.6, 6.65, 12.1, 0.4, "这三条也是下一步的改进方向：模板扩充、基础能力、习惯记忆", size=14, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P9 其他进展 ============
s = slide()
title(s, "其他进展速览")
cards = [
    ("🏆", "参赛作品已提交", "10 月 17 日完成提交\n作品报告 + 可执行程序\n等共 7 件交付物"),
    ("📊", "实验有结论了", "隐私泄漏率 90% → 75%\n(比随机编码方案显著更低)\n成功率下降的根源 =\n检测器漏检一半，已定位"),
    ("🧭", "研究方向定了", "调研 40 篇论文\n确定 3 条研究线\n全部建在现有系统上"),
]
for i, (ico, t, d) in enumerate(cards):
    x = 0.7 + i * 4.25
    box(s, x, 1.9, 3.85, 4.0, fill=BG)
    text(s, x+0.2, 2.2, 3.45, 0.7, ico, size=30, align=PP_ALIGN.CENTER)
    text(s, x+0.2, 3.0, 3.45, 0.6, t, size=19, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.3, 3.7, 3.25, 2.0, d, size=14.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.4)
text(s, 0.6, 6.3, 12.1, 0.5, "实验和调研的细节上份汇报材料里有，今天不展开，会后可以聊", size=14, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P8 下一步 ============
s = slide()
title(s, "下一步：三件事")
steps = [
    ("1", "跑大实验", "先用新日志跑一轮回归\n然后 test-100 全量：\n1200 个任务，6~8 小时\n（现在跑挂也不怕了）"),
    ("2", "启动论文 W1", "实验设计 + 写作\n调研结论：要尽快投出去占坑"),
    ("3", "比赛收尾", "更换 API 密钥\n清理历史大文件"),
]
for i, (num, t, d) in enumerate(steps):
    x = 0.7 + i * 4.25
    c = box(s, x+1.55, 1.7, 0.8, 0.8, fill=BLUE, shape=MSO_SHAPE.OVAL)
    text(s, x+1.55, 1.79, 0.8, 0.65, num, size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    box(s, x, 2.8, 3.85, 3.3, fill=BG)
    text(s, x+0.2, 3.0, 3.45, 0.6, t, size=20, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.35, 3.7, 3.15, 2.2, d, size=14.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.4)
text(s, 0.6, 6.4, 12.1, 0.6, "谢谢大家！", size=20, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

prs.save("/mnt/d/project/iot-agent-refactored/组会汇报PPT-2026-10-20.pptx")
print("saved", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
