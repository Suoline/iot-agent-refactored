# -*- coding: utf-8 -*-
"""组会 PPT(6页,汇报语气版)：日志为主线 + 数据集一页 + 进展/计划一页。"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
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
    text(s, 0.6, 0.3, 12.1, 0.7, txt, size=26, bold=True, color=BLUE)
    if sub: text(s, 0.6, 0.98, 12.1, 0.45, sub, size=13, color=LGRAY)

def arrow_down(s, x, y, w=0.3, h=0.38, color=BLUE):
    sp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    sp.line.fill.background(); sp.shadow.inherit = False

# ============ P1 封面 ============
s = prs.slides.add_slide(BLANK)
box(s, 0, 2.5, 13.333, 2.4, fill=BLUE)
text(s, 1.0, 2.8, 11.3, 0.9, "统一日志系统建设与项目进展汇报", size=38, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 1.0, 3.8, 11.3, 0.6, "面向 E1 大规模实验的日志记录与故障回溯", size=19, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 1.0, 5.5, 11.3, 0.5, "组会汇报 ｜ 2026-10-20", size=15, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P2 背景与架构 ============
s = prs.slides.add_slide(BLANK)
title(s, "背景：实验规模大、耗时长，日志需要可回溯", "每个实验单元以独立子进程运行；test-100 全量 1200 个单元，预计连续运行 6~8 小时")
box(s, 0.6, 1.55, 12.1, 0.72, fill=RGBColor(0xFD,0xEF,0xEC), line=RED)
text(s, 0.9, 1.68, 11.5, 0.5, "此前：排障依赖 print 输出，控制台信息不可留存，单元失败后无法定位原因", size=15, bold=True, color=RED)
box(s, 0.6, 2.4, 12.1, 0.72, fill=RGBColor(0xE8,0xF5,0xEF), line=GREEN)
text(s, 0.9, 2.53, 11.5, 0.5, "现在：统一日志系统完整记录每个单元的成败、耗时与报错信息，可随时查阅", size=15, bold=True, color=GREEN)
layers = [
    ("runner 调度层", "记录：整体进度、各单元\n成功 / 失败 / 超时", "e1_runner.log", 0.7),
    ("实验单元层", "记录：单元耗时、判定\n结果、完整异常堆栈", "e1_unit.log", 4.95),
    ("Agent 主链路", "记录：任务开始 / 结束 /\n异常，含耗时", "agent_runtime.log", 9.2),
]
for name, desc, fname, x in layers:
    box(s, x, 3.45, 3.4, 1.35, fill=WHITE, line=BLUE)
    text(s, x+0.2, 3.58, 3.0, 0.45, name, size=16, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.2, 4.08, 3.0, 0.7, desc, size=11.5, color=GRAY, align=PP_ALIGN.CENTER)
    arrow_down(s, x+1.55, 4.9, w=0.3, h=0.35)
    text(s, x, 5.32, 3.4, 0.35, fname, size=12, color=BLUE, align=PP_ALIGN.CENTER, mono=True)
box(s, 3.2, 5.75, 6.9, 0.85, fill=BLUE)
text(s, 3.4, 5.92, 6.5, 0.55, "logs/ 目录（集中存放，按模块分文件）", size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.6, 6.8, 12.1, 0.45, "日志根目录可通过环境变量配置 ｜ 单文件 50MB 自动轮转、保留 14 份，磁盘占用上限约 700MB", size=13, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P3 日志格式与设计要点 ============
s = prs.slides.add_slide(BLANK)
title(s, "日志格式与三个设计要点")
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
    ("时间", RGBColor(0x9C,0xC3,0xE5), 0.8),
    ("模块", RGBColor(0x6B,0xD4,0xA0), 3.4),
    ("级别", RGBColor(0xF2,0xC1,0x4E), 6.0),
    ("代码位置", RGBColor(0xF0,0x9A,0x6A), 8.2),
    ("内容", GRAY, 10.6),
]
for name, c, x in labels:
    arrow_down(s, x+0.45, 2.5, w=0.26, h=0.34, color=c)
    text(s, x-0.5, 2.92, 2.4, 0.4, name, size=13.5, bold=True, color=c, align=PP_ALIGN.CENTER)
cards = [
    ("分级输出", "控制台仅输出 INFO 级关键信息，\nDEBUG 级细节全部写入文件：\n监控进度不刷屏，排查有全量记录"),
    ("磁盘占用可控", "单文件写满 50MB 自动轮转，\n最多保留 14 个文件，\n磁盘占用上限约 700MB"),
    ("隐私安全约束", "日志内容统一截断 80 字，\n仅存本地、不入 git：\n日志系统自身不产生新的泄漏出口"),
]
for i, (t, d) in enumerate(cards):
    x = 0.7 + i * 4.25
    box(s, x, 3.7, 3.85, 2.9, fill=BG)
    text(s, x+0.5, 3.9, 2.85, 0.75, f"{i+1}", size=24, bold=True, color=BLUE)
    text(s, x+0.2, 4.55, 3.45, 0.5, t, size=17, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.35, 5.15, 3.15, 1.35, d, size=12.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.3)
text(s, 0.6, 6.85, 12.1, 0.4, "排查路径：按 ERROR 级别定位失败单元 → 依据代码行号定位出错位置 → 查看完整异常堆栈", size=13, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P4 验证 ============
s = prs.slides.add_slide(BLANK)
title(s, "验证：故障场景端到端测试", "不启动模拟家居环境直接运行一轮（任务必然连接失败），检验日志能否完整记录故障")
box(s, 0.6, 1.6, 12.1, 0.6, fill=BG)
text(s, 0.9, 1.7, 11.5, 0.42, "预期：单元连接失败 → 检查日志是否记录失败单元、原因与完整调用栈", size=15, bold=True, color=GRAY)
box(s, 0.6, 2.4, 12.1, 2.9, fill=RGBColor(0x2B,0x30,0x38))
text(s, 0.9, 2.6, 11.5, 2.6,
     "18:38:16 - e1_runner - INFO  - [1/1] done h0_cc2 C0 r1 tsr=False (0s)   ← 调度记录\n"
     "18:38:16 - e1_unit   - ERROR - 单元执行失败：config=C0 task=h0_cc2\n"
     "                 URLError: Connection refused (连接被拒绝)      ← 失败原因\n"
     "Traceback (most recent call last):                              ← 完整调用栈\n"
     "  File \"...urllib/request.py\", line 1348, in do_open\n"
     "  File \"...http/client.py\", line 1303, in request  ……（共 20 余行均在）",
     size=13, color=RGBColor(0xDD,0xDD,0xDD), mono=True, line_spacing=1.25)
box(s, 0.6, 5.55, 12.1, 0.75, fill=RGBColor(0xE8,0xF5,0xF0), line=GREEN)
text(s, 0.9, 5.7, 11.5, 0.5, "验证通过：失败单元的异常类型与完整调用栈均已落盘，满足大规模实验的故障回溯需求", size=16, bold=True, color=GREEN)
text(s, 0.6, 6.6, 12.1, 0.4, "另：三模块 import 冒烟通过；agent_runtime.log 完整记录了一次真实任务（16.8 秒）的执行全程", size=13, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P5 数据集 ============
s = prs.slides.add_slide(BLANK)
title(s, "实验数据集：SVRBench（120 条用例）", "自建评测基准，用于衡量隐私保护方案的隐私收益与任务效用")
cats = [
    ("单设备控制", "“打开客厅的主灯”"),
    ("组合控制", "“把所有灯关掉，\n再暂停音乐”"),
    ("信息查询", "“客厅现在多少度？”"),
    ("持久任务", "“温度超 30 度\n自动开空调”"),
    ("个人习惯", "“我要睡了”\n（需结合偏好记忆推断）"),
]
for i, (t, e) in enumerate(cats):
    x = 0.55 + i * 2.55
    box(s, x, 1.6, 2.35, 2.0, fill=BG)
    text(s, x+0.1, 1.75, 2.15, 0.42, t, size=14.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.12, 2.25, 2.11, 0.85, e, size=11, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.2)
    text(s, x+0.1, 3.2, 2.15, 0.3, "24 条", size=12, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)
box(s, 2.7, 3.85, 3.6, 0.62, fill=WHITE, line=BLUE)
text(s, 2.8, 3.98, 3.4, 0.4, "20 条开发调试用（dev）", size=13, color=BLUE, align=PP_ALIGN.CENTER)
box(s, 7.0, 3.85, 3.6, 0.62, fill=BLUE)
text(s, 7.1, 3.98, 3.4, 0.4, "100 条正式评测用（test）", size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.6, 4.55, 12.1, 0.35, "难度：简单 36 ｜ 中等 54 ｜ 困难 30（每个家庭的敏感实体已全部标注，共 4100 余个，泄漏可量化）", size=12, color=LGRAY, align=PP_ALIGN.CENTER)
box(s, 0.6, 5.0, 5.9, 1.95, fill=RGBColor(0xE8,0xF5,0xEF), line=GREEN)
text(s, 0.9, 5.12, 5.3, 0.4, "特点", size=16, bold=True, color=GREEN)
text(s, 0.95, 5.58, 5.2, 1.3,
     "① 任务级评测：以设备终态判定任务成败，\n　 不依赖文本相似度\n"
     "② 覆盖 6 个家庭环境：避免过拟合单一环境",
     size=12.5, color=GRAY, line_spacing=1.3)
box(s, 6.85, 5.0, 5.9, 1.95, fill=RGBColor(0xFD,0xF6,0xE7), line=ORANGE)
text(s, 7.15, 5.12, 5.3, 0.4, "局限（后续改进方向）", size=16, bold=True, color=ORANGE)
text(s, 7.2, 5.58, 5.25, 1.3,
     "① 用例由 34 个模板生成，指令表述固定，\n　 未覆盖自由表达\n"
     "② 基线成功率偏低：明文配置 TSR 仅 25%；\n　 个人习惯类依赖偏好记忆，当前均未通过",
     size=12.5, color=GRAY, line_spacing=1.3)

# ============ P6 重点论文精讲 ============
s = prs.slides.add_slide(BLANK)
title(s, "重点论文：五篇代表作具体做了什么", "40 篇中与我们关系最近的 5 篇；全部 40 篇的分组情况见下一页")
papers = [
    ("SurrogateShield", "2026-06",
     "在本地把敏感词换成同类型的假值（人名换假名、地名换假地名），\n云端处理完再换回来；敏感信息检出准确率 98.87%。\n局限：只检查“改写后句子意思没跑偏”，从不验证任务是否真的完成",
     "架构最像", ORANGE),
    ("MemPrivacy", "2026-05",
     "把占位符替换用在智能体的“记忆”上：记忆存到云端前先脱敏，\n取回时还原；配套建了 20 万条记忆数据的评测集。\n局限：只管记忆的存取，不碰设备控制任务",
     "思路撞车", ORANGE),
    ("AgentDoxx", "2026-10",
     "让带联网搜索的 LLM 去攻击匿名化处理过的文本，\n成功把“匿名”的当事人重新识别出来。\n意义：证明“替换过 ≠ 安全”，匿名化系统必须经得起攻击检验",
     "攻击警示", RED),
    ("Minim", "2026-06",
     "给界面上的每条信息打两个分数——“多敏感”×“任务需不需要”，\n再决定发原值、模糊值还是直接删掉。\n意义：“按任务需要决定披露多少”的思想源头（UI 场景，未进 IoT）",
     "思想借鉴", GREEN),
    ("OverAct", "2026-10",
     "开始测量智能体调用工具时“权限给过头”的现象，并提出缓解方法。\n意义：权限方向刚起步（目前只做测量）；\n“按任务动态授权的系统 + IoT 设备评测”仍然空白",
     "方向一近邻", BLUE),
]
for i, (name, yr, desc, tag, tc) in enumerate(papers):
    y = 1.5 + i * 1.08
    box(s, 0.6, y, 12.1, 0.98, fill=BG)
    text(s, 0.85, y+0.13, 2.6, 0.75, name, size=14, bold=True, color=BLUE)
    text(s, 0.85, y+0.5, 2.6, 0.35, yr, size=10.5, color=LGRAY)
    text(s, 3.6, y+0.08, 6.9, 0.85, desc, size=10.5, color=GRAY, line_spacing=1.15)
    box(s, 10.75, y+0.26, 1.75, 0.46, fill=tc)
    text(s, 10.75, y+0.33, 1.75, 0.35, tag, size=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# ============ P7 调研全景 ============
s = prs.slides.add_slide(BLANK)
title(s, "调研全景：40 篇按主题分六组", "2026-10 系统调研 arXiv 40 篇（PDF 已全部存档）")
groups = [
    ("① 出网前处理（8 篇）",
     "完整链路：本地检出敏感信息 → 替换 → 云端处理 → 本地还原，\n与我们的架构同类；只测文本质量，不测任务执行",
     "代表：SurrogateShield、MemPrivacy"),
    ("② 攻击研究（4 篇）",
     "用 LLM + 联网搜索对匿名文本做重新识别攻击，\n证明“替换后仍可能被还原”，动摇“替换即安全”的假设",
     "代表：AgentDoxx、TournamentDeanon"),
    ("③ 评测基准（9 篇）",
     "定义并测量智能体各环节的隐私泄漏：网页操作、对话行为、\n多用户场景（含智能家居多成员，与我们场景最贴）",
     "代表：AgentDAM、PrivacyLens、PiSAs"),
    ("④ 综述（3 篇）",
     "三份全景图：agent 隐私（数据视角）、文本匿名化、\nagent 长期记忆安全（跨会话威胁）",
     "代表：Agents That Know Too Much"),
    ("⑤ 方法组件（15 篇）",
     "具体技术零件：强化学习训练匿名器、树搜索改写、\n差分隐私改写、数据最小化的形式化建模等",
     "代表：RUPTA、Minim、OverAct"),
    ("⑥ 智能家居系统（2 篇）",
     "云边协作的家居助手，隐私是主要卖点，\n但都没有做系统化的隐私评测",
     "代表：AdaHome、CoSense-LLM"),
]
for i, (t, d, rep) in enumerate(groups):
    x = 0.6 + (i % 2) * 6.3
    y = 1.55 + (i // 2) * 1.58
    box(s, x, y, 5.95, 1.42, fill=BG)
    text(s, x+0.25, y+0.08, 5.5, 0.38, t, size=14, bold=True, color=BLUE)
    text(s, x+0.25, y+0.48, 5.55, 0.62, d, size=10.5, color=GRAY, line_spacing=1.15)
    text(s, x+0.25, y+1.1, 5.5, 0.3, rep, size=10, color=LGRAY)
box(s, 0.6, 6.4, 12.1, 0.8, fill=RGBColor(0xE8,0xF5,0xEF), line=GREEN)
text(s, 0.9, 6.56, 11.5, 0.5, "结论：出网前处理已拥挤；权限约束与执行验证两个维度在 IoT 场景仍空白 → 下一步转向的依据", size=14.5, bold=True, color=GREEN)

# ============ P8 后续研究方向 ============
s = prs.slides.add_slide(BLANK)
title(s, "后续研究方向", "统一叙事：云端大脑好用但不可全信 —— 信息 / 权限 / 验证三层递进")
frames = [
    ("发出之前：隐私脱敏", "已完成（参赛作品）\n敏感信息替换为占位符", GREEN),
    ("执行之前：权限约束", "方向一\n只授予任务所需的最小设备权限", BLUE),
    ("执行之后：生效验证", "方向二\n用传感器旁证动作真正生效", BLUE),
]
for i, (t, d, c) in enumerate(frames):
    x = 0.7 + i * 4.25
    box(s, x, 1.55, 3.85, 1.45, fill=WHITE, line=c)
    text(s, x+0.2, 1.68, 3.45, 0.45, t, size=15, bold=True, color=c, align=PP_ALIGN.CENTER)
    text(s, x+0.2, 2.18, 3.45, 0.75, d, size=11.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.25)
    if i < 2:
        text(s, x+3.85, 1.95, 0.45, 0.5, "→", size=22, bold=True, color=LGRAY, align=PP_ALIGN.CENTER)
dirs = [
    ("方向一：任务感知的动态权限", [
        "问题：云端返回什么动作，本地就执行什么，无设备级限制",
        "做法：按任务临时授予最小设备权限集，任务结束收回；研究权限收紧后 agent 的降级行为与权衡曲线",
        "格局：仅 1 篇 position paper（2025-10）；OverAct（2026-10）刚开始测“过度授权”；IoT 闭环无人做",
        "复用：tool_filter 节点即权限过滤雏形；assert_unchanged 即越权检测指标",
    ]),
    ("方向二：动作生效验证", [
        "问题：设备可能“谎报”成功（fake_success），动作是否真正生效无核查机制",
        "做法：用周边传感器旁证（状态一致 + 时间接近）；研究无金标判定与验证的轻量化",
        "格局：GroundAct 仅做事前可行性；事后生效验证在调研的 40 篇中为 0 篇",
        "复用：既有的验证原型（传感器旁证规则）与 fake_success 测试场景",
    ]),
]
for i, (t, items) in enumerate(dirs):
    x = 0.6 + i * 6.3
    box(s, x, 3.25, 6.05, 3.35, fill=BG)
    text(s, x+0.3, 3.4, 5.5, 0.45, t, size=15.5, bold=True, color=BLUE)
    text(s, x+0.3, 3.95, 5.55, 2.6,
         "\n".join(items), size=11.5, color=GRAY, line_spacing=1.28)
text(s, 0.6, 6.85, 12.1, 0.4, "两个方向均复用现有系统与 SVRBench，预实验可在 dev 80 单元上快速启动；目标会议：安全（权限）/ AI（验证）", size=12.5, color=LGRAY, align=PP_ALIGN.CENTER)

# ============ P8 进展与计划 ============
s = prs.slides.add_slide(BLANK)
title(s, "其他进展与下一步计划")
cards = [
    ("参赛作品已提交", "10 月 17 日完成提交，\n共 7 件交付物（作品报告、\n可执行程序包等）"),
    ("实验阶段结论", "任务泄漏率 90% → 75%；\n效用下降主因为检测器\n召回不足（漏检约半数）"),
    ("研究方向调整", "调研 40 篇：原三条研究线\n已被竞品挤压，转向\n权限约束与执行验证两方向"),
]
for i, (t, d) in enumerate(cards):
    x = 0.7 + i * 4.25
    box(s, x, 1.5, 3.85, 2.5, fill=BG)
    box(s, x+0.45, 1.75, 0.5, 0.5, fill=BLUE, shape=MSO_SHAPE.OVAL)
    text(s, x+0.45, 1.81, 0.5, 0.4, f"{i+1}", size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    text(s, x+1.1, 1.8, 2.6, 0.45, t, size=16, bold=True, color=BLUE)
    text(s, x+0.3, 2.5, 3.25, 1.4, d, size=12.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.35)
steps = [
    ("全量评测", "先回归验证可复现性，\n再运行 test-100（1200 单元，\n6~8 小时），日志保障故障定位"),
    ("新方向预研", "精读 OverAct 等近邻工作，\n在 dev 80 单元上设计\n权限/验证方向的预实验"),
    ("参赛收尾", "轮换 API 密钥，\n清理历史大体积文件"),
]
for i, (t, d) in enumerate(steps):
    x = 0.7 + i * 4.25
    box(s, x+1.5, 4.15, 0.7, 0.7, fill=BLUE, shape=MSO_SHAPE.OVAL)
    text(s, x+1.5, 4.22, 0.7, 0.55, f"{i+1}", size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    box(s, x, 5.0, 3.85, 1.75, fill=WHITE, line=BLUE)
    text(s, x+0.2, 5.12, 3.45, 0.45, t, size=15.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, x+0.3, 5.62, 3.25, 1.05, d, size=12, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.3)
text(s, 0.6, 6.95, 12.1, 0.45, "以上是本次汇报内容，谢谢大家", size=17, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

prs.save("/mnt/d/project/iot-agent-refactored/组会汇报PPT-2026-10-20.pptx")
print("saved 6 slides")
