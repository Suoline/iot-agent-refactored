# -*- coding: utf-8 -*-
"""生成《后续研究方向与创新点总结》精简通俗版 Word 文档。
用法: python3 gen_direction_summary_docx.py [输出路径]
"""
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

OUT = sys.argv[1] if len(sys.argv) > 1 else "/mnt/d/project/iot-agent-refactored/后续研究方向与创新点总结-2026-10-29.docx"

ACCENT = RGBColor(0x0B, 0x62, 0x92)   # 深蓝
GRAY = RGBColor(0x66, 0x66, 0x66)

def set_font(run, size=12, bold=False, color=None, name="等线"):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)

def para(doc, text="", size=12, bold=False, color=None, space_after=6,
         space_before=0, align=None, indent=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if align:
        p.alignment = align
    if indent:
        p.paragraph_format.left_indent = Cm(indent)
    r = p.add_run(text)
    set_font(r, size=size, bold=bold, color=color)
    return p

def labeled(doc, label, text):
    """三段式:粗体前缀 + 正文"""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.5)
    r1 = p.add_run(label + "：")
    set_font(r1, size=11.5, bold=True, color=ACCENT)
    r2 = p.add_run(text)
    set_font(r2, size=11.5)
    return p

def idea(doc, num, title, direction, plan, innov):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"{num}、{title}")
    set_font(r, size=13.5, bold=True)
    labeled(doc, "方向", direction)
    labeled(doc, "计划怎么实现", plan)
    labeled(doc, "创新点", innov)

def section(doc, title):
    para(doc, title, size=15, bold=True, color=ACCENT, space_before=16, space_after=6)

doc = Document()
# 页边距
for s in doc.sections:
    s.left_margin = Cm(2.5); s.right_margin = Cm(2.5)
    s.top_margin = Cm(2.2); s.bottom_margin = Cm(2.2)

# 标题
para(doc, "后续研究方向与创新点总结（通俗版）", size=18, bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para(doc, "2026-10-29 · 依据 80 条真实实验数据整理 · 16 个方向，每个一分钟看完",
     size=10, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)

# 一分钟看懂
section(doc, "一分钟看懂")
para(doc, "我们的系统：家里的智能管家遇到复杂指令，打电话请教云端大模型。为了隐私，"
          "管家先把敏感词换成代号再打出去。", size=11.5, space_after=4)
para(doc, "两个毛病：① 换完代号任务老失败（成功率 25% → 5%，云端经常反问"
          "“哪个加湿器？”然后卡死）；② 有些敏感词根本没换成，明文就发给云端了"
          "（60 个测试里 50 个有泄漏）。", size=11.5, space_after=4)
para(doc, "病根是同一个：现在的做法是“先看全文，再删隐私”——删过头任务失败，"
          "删不干净隐私泄漏。下面 16 个方向就是治这两个毛病 + 把这套东西搬去更多场景。", size=11.5)

# ============ 第一部分 ============
section(doc, "第一部分：让任务成功率回升（治毛病①）")

idea(doc, 1, "按需披露（像过海关申报）",
     "别一刀切全换掉，任务需要什么就只给什么。“关加湿器”只需要知道“这是台加湿器”，不需要名字和位置。",
     "本地先分析指令真正需要哪些信息，设四档披露档位（全代号→留类型→留关系→最小必要），在测试集上逐档扫描，找最优档位。",
     "IoT 指令天然是“填表题”（动作+设备+数值），按表给信息没人做过；目标把成功率从 5% 拉回 50%。")

idea(doc, 2, "给云端看一个“假的家”",
     "不只换指令里的词，把设备清单、历史对话整套换成自洽的假名世界（主卧→房间A），云端在假世界里正常干活，本地把动作搬回真家。",
     "建一张“真家↔假家”映射表，出站内容整体渲染成假世界，云端返回的动作经映射表换回真设备执行。",
     "竞品只做文本换词，我们换整套世界；一个方案同时治“任务失败”和“明文泄漏”，一篇论文两个贡献。")

idea(doc, 3, "失败了就一点点放信息",
     "先捂最严实发出去；云端反问“哪个加湿器？”时，自动升一档披露再试，办成为止，每次多给的都记账。",
     "把“云端反问”识别为失败信号，写一个重试控制器；给总披露量设预算上限，防越放越多。",
     "现有研究都是发之前一次定死，“边干边调”的动态方式没人做；改动小、见效快。")

idea(doc, 4, "本地先把话说死（云端不用认识你家）",
     "设备清单就在本地，“哪个加湿器”本地自己就能答——本地先解析清楚，云端只收到明确的任务单。",
     "本地加指代解析模块；出站内容从“自然语言”改成“结构化任务单”，设备绑定留在本地做。",
     "架构级重构：云端彻底不需要看隐私也能干活，适合做毕业论文的框架章节。")

idea(doc, 5, "云端的提问要过前台",
     "云端想反问可以，问题先转到本地前台，本地代答且只答到够用为止（问“哪个加湿器”，答“湿度异常的那个”）。",
     "设计本地代答的问答协议：识别云端问的是类型级还是实例级问题，按披露策略过滤后代答注入对话。与方向 3 组合。",
     "把“被反问”从麻烦变成隐私控制的通道，角度新。")

# ============ 第二部分 ============
section(doc, "第二部分：堵住明文泄漏（治毛病②）")

idea(doc, 6, "白名单打包（行李箱里只放登记过的东西）",
     "别在打包好的行李里翻违禁品（总有漏的），改成行李箱里只放登记过的东西——出站内容全部由本地按白名单重新生成，明文根本进不了信道。",
     "定义“可以说的事实清单”（设备类型、关系等），写一个出站内容生成器；方向 2 的“假家”就是它的实现。",
     "从“猜隐私”变成“可证明没隐私”：泄漏率从碰运气变成硬保证。")

idea(doc, 7, "查来源，不查长相（给数据发身份证）",
     "泄漏的设备名都是管家自己查回来的，来源一清二楚——给所有数据标来源，出门只查标签，不看内容。",
     "中间件给每条数据打来源标签（用户说的/工具查的/网页抓的），出站时断言“没有敏感来源的数据”。",
     "内容怎么改写（音译、拆字、翻译）都逃不掉——“对抗改写攻击”对比实验是论文硬通货。")

idea(doc, 8, "出门前最后一道安检",
     "拿着敏感清单逐条问：“这句话还能让人读出这条信息吗？”读得出就退回重写，干净了才放行；拿不准一律拦。",
     "用语义蕴含判定代替关键词匹配（能抓“温度最高的房间”=主卧这类变相泄漏），写修复重试循环。",
     "“验证”比“识别”容易：识别要猜什么是隐私（永远猜不全），验证只需核对清单（闭卷考试）。")

idea(doc, 9, "拿不准时多几个选项",
     "安检员拿不准时不是只有放行/扣下，还可以问一句、走人工通道（本地处理）——把每种选择的代价算清楚再动。",
     "定义动作集（放行/说粗一点/换代号/转本地/拦下）和各自代价，做决策策略。作为方向 8 的配套。",
     "守卫从“二选一”变“精打细算”，给系统论文加一节理论深度，不单独成文。")

idea(doc, 10, "换把尺子量泄漏",
     "现在只查“敏感词出现没有”，但云端听到“温度最高的房间”照样能推出是主卧——没出现词 ≠ 没泄漏。",
     "让一个“攻击者模型”只看出站内容，尝试还原敏感信息，用还原成功率定义泄漏程度。",
     "能量化“明文清零后还剩多少隐性泄漏”，接上后续的抗推断攻击研究。")

# ============ 第三部分 ============
section(doc, "第三部分：搬去更多场景 + 防更多攻击")

idea(doc, "A", "一套方案搬进 6 个新家（跨场景泛化）",
     "车联网、老人健康、智能办公、工厂设备、机器人、手机助手——都是“本地管家+云端顾问”结构，方法论直接搬。",
     "把指令抽象成统一格式，新场景只写模拟器适配器；先做车联网和用药提醒两个（判卷=车控终态/提醒是否按医嘱送达）。",
     "单场景是应用论文，跨场景是方法论文，毕业论文格局升一级；两套模拟器是“换皮”，性价比最高。")

idea(doc, "B", "轨迹没法换词（连续数据的最小披露）",
     "位置、心率是连续数据，没有“词”可替换——按任务需要给精度：导航只要 500 米精度，就只给 500 米。",
     "定义每个任务需要的精度下限，实现粗化算法，用任务结果验证“粗了还能不能干活”。",
     "位置脱敏研究全是固定精度，“按任务动态定精度”是空白；打开车联网/健康新赛道。")

idea(doc, "C", "云端也可能是坏蛋（动作防火墙）",
     "云端被黑了返回“打开所有门锁”怎么办——每条云端命令执行前先过本地检查，越权当场拦下。",
     "给每个任务发“能碰哪些设备”的白名单；把现有判卷器改成执行前拦截（判卷器一鱼两吃）。",
     "补上“防恶意云端”这个没人碰的威胁；系统同时具备防泄漏（保密）+防乱指挥（完整）。")

idea(doc, "D", "一张身份证管两种坏人（注入×隐私统一防线，重点推荐）",
     "现在两种攻击各防各的：网页里埋恶意指令（注入）和隐私外泄。其实一套标签全管：进来的内容标“不可信”，永远不能变成指令；敏感来源的数据，永远不能流向门外。",
     "数据从出生就带来源标签；进门查“不可信的想冒充指令”，出门查“敏感的想去非白名单地址”；做四组对照实验（不设防/只防注入/只防泄漏/双防线）。",
     "“注入→诱导→泄漏”完整攻击链的统一防御没有成熟工作；老牌安全理论第一次搬进大模型智能体；底线保证——攻击最多让任务失败，永远偷不走数据。最像安全顶会论文。")

idea(doc, "E", "给“碎碎念”记账（跨会话隐私预算）",
     "单次看每次都合规，但云端攒一年几万条，作息、户型全拼出来了——累积泄漏要设总预算。",
     "出站记录按敏感类型记账，同类攒到上限自动收紧披露额度。",
     "“每次合规 ≠ 累积安全”是新叙事，接抗推断研究。")

idea(doc, "F", "出了事能追责（可验证审计链）",
     "现在的日志本地说了算、能删改——做成环环相扣的证据链，云端和用户都抵赖不了，还能自动出合规报告。",
     "每条出站记录加哈希“封条”（改一条整条链对不上）；把披露策略对接法规“最小必要”条款。",
     "“隐私系统+可问责”组合少见、工业界强需求；日志系统已有雏形，启动最快。")

# ============ 优先级 ============
section(doc, "先做哪个？")
table = doc.add_table(rows=5, cols=3)
table.style = "Table Grid"
head = ["目标", "先做", "一句话理由"]
rows = [
    ("第一篇论文", "方向 1+2+6", "“假的家”+按需披露+白名单生成三合一，成功率 5%→50% 的恢复数字是硬通货"),
    ("毕业论文厚度", "方向 A", "跨三场景复用现有代码，从应用论文升格为方法论文"),
    ("冲安全会议", "方向 D + C", "统一防线+动作防火墙，攻防故事完整、实验全在模拟器内"),
    ("快速见效", "方向 F 或 3", "日志已有雏形 / 重试控制器改动最小"),
]
for j, h in enumerate(head):
    cell = table.rows[0].cells[j]
    cell.paragraphs[0].add_run(h)
    for r in cell.paragraphs[0].runs: set_font(r, size=11, bold=True)
for i, row in enumerate(rows, start=1):
    for j, v in enumerate(row):
        cell = table.rows[i].cells[j]
        cell.paragraphs[0].add_run(v)
        for r in cell.paragraphs[0].runs: set_font(r, size=10.5)

para(doc, "", size=6, space_after=0)
para(doc, "提示：动笔前对每个方向的关键词做一轮查新（2026 年新论文出得快，上次调研就漏检过一整个方向）。",
     size=10, color=GRAY, space_before=8)

doc.save(OUT)
print("saved:", OUT)
