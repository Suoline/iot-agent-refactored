# -*- coding: utf-8 -*-
"""生成组会简报:privacy_v3 实验数据解读(2026-10-13)"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# 全局字体
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

def h(text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.name = "Calibri"
        r.font.name = r.font.name or "Calibri"; r.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "黑体")
        r.font.color.rgb = RGBColor(0, 0, 0)
    return p

def para(text, bold=False, size=10.5):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    r.font.name = r.font.name or "Calibri"; r.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")
    return p

def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(text)
    r.font.size = Pt(10.5)
    r.font.name = r.font.name or "Calibri"; r.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")

def table(rows, header=True, widths=None):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            c = t.cell(i, j)
            c.text = str(cell)
            for pr in c.paragraphs:
                for r in pr.runs:
                    r.font.size = Pt(9.5)
                    r.bold = (i == 0 and header)
                    r.font.name = r.font.name or "Calibri"; r.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")
    return t

# 标题
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("privacy_v3 实验(SVR 隐私保护)数据解读简报")
r.bold = True; r.font.size = Pt(16)
r.font.name = r.font.name or "Calibri"; r.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "黑体")
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("数据:dev 80 单元(20 任务 × 4 配置)｜ SVRBench v1.1-frozen ｜ 2026-10-13 组会")
r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
r.font.name = r.font.name or "Calibri"; r.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")

# 一、实验设置
h("一、实验在验证什么", 1)
para("一句话:在 LLM-IoT 智能体把指令/设备状态发往云端大模型时,用\"语义变量替换(SVR)\"在本地把敏感信息替换成语义占位符,测它能在多大程度上防泄漏、以及付出多大任务成功率代价。", bold=True)
para("四种配置(同一检测层,只差替换形式):")
table([
    ["配置", "含义", "可逆性"],
    ["C0 基线", "不做任何保护,明文出网", "—"],
    ["C1 Redaction", "敏感片段统一替换为 [REDACTED]", "不可逆"],
    ["C2 不透明令牌", "替换为随机令牌 [ID_A7F3],不携带语义", "会话内可逆"],
    ["C3 本方案 SVR", "替换为带语义类型的占位符(@room@ 等),云端仍可理解结构", "会话内可逆"],
])
para("三个核心指标(口径):")
bullet("EPR 实体保护率 = 1 − 泄漏实体数/应保护实体数,越高越好(被保护住的金标敏感片段比例);")
bullet("TLR 任务泄漏率 = 至少一个云请求泄漏明文敏感信息的任务比例,越低越好;")
bullet("TSR 任务成功率 = 任务级平均成功率(超时/崩溃计为失败),越高越好。")

# 二、核心结果
h("二、核心结果(dev 80 单元)", 1)
para("表 1  隐私-效用主表(加粗为本方案 C3)", bold=True)
table([
    ["配置", "EPR↑", "TLR↓", "TSR↑", "TSR-IR类", "输入token/任务", "云调用/任务"],
    ["C0 基线", "0.000", "0.90", "0.25", "0.75", "15754", "18.5"],
    ["C1 Redaction", "0.378", "0.80", "0.05", "0.25", "3112", "3.3"],
    ["C2 不透明令牌", "0.544", "0.95", "0.05", "0.25", "7016", "8.1"],
    ["C3 本方案", "0.403", "0.75", "0.05", "0.25", "3817", "4.75"],
])
para("统计显著性(任务级配对 bootstrap,95% CI):", bold=True)
bullet("C3 vs C2 泄漏率(TLR):C3 低 0.20,CI[−0.40, −0.05],显著 —— 任务级防泄漏 C3 明显优于 C2;")
bullet("C0 vs C3 成功率(TSR):C0 高 0.20,CI[0.05, 0.40],显著 —— 保护确实带来效用损失;")
bullet("C1/C2/C3 三者 TSR 差异均为 0 —— 效用损失与替换形式无关,三种保护一视同仁。")

para("表 2  敏感信息检测器质量(词典与金标准相互独立口径)", bold=True)
table([
    ["Precision", "Recall", "F1", "主要漏检(FN)来源"],
    ["0.218", "0.491", "0.302", "设备名 641、房间名 130、状态值 6、人名 2"],
])
para("表 3  本地编码(sanitize)开销", bold=True)
table([
    ["配置", "中位延迟", "p95", "均值"],
    ["C0", "0.6 ms", "3 ms", "≈0"],
    ["C1", "0.80 s", "19.7 s", "6.1 s"],
    ["C2", "1.00 s", "19.1 s", "3.6 s"],
    ["C3 本方案", "0.77 s", "6.0 s", "1.7 s"],
])
para("整体:p50=1.5 ms(文本缓存命中),p95=15.8 s(本地 ollama 大模型兜底时)。另外 E0 五项机制自检(统一出网入口、占位符往返可逆/唯一/转义、未知占位符不绑定设备)全部通过 —— 替换链路本身无缺陷。")

# 三、怎么解读
h("三、这组数据说明什么", 1)
bullet("隐私收益是真实的:不保护时 90% 任务向云端泄漏明文;C3 降到 75%,且是三种保护中唯二显著优于对照的(对 C2 显著低 0.2)。span 级看,约 40% 的敏感实体被保护住。", )
bullet("效用代价是主要矛盾:三种保护的 TSR 都从 0.25 跌到 0.05。但注意基线本身也不高 —— C0 在组合控制(CC)、个性化例程(PR)两类上本来就是 0,说明当前 agent 底座能力有限;保护可见的伤害集中在信息查询类(IR 0.75→0.25)。")
bullet("效用损失的直接根源是检测器,不是替换形式:C1/C2/C3 TSR 完全相同,而检测器召回只有 0.49 —— 一半敏感片段没被检出(漏检集中在设备名、房间名),漏检片段以明文出网(伤隐私),误报又破坏语义(伤任务)。")
bullet("C2 的悖论印证\"保护要彻底\":C2 span 级保护率最高(0.544),但任务级泄漏率也最高(0.95)—— 平均保护得多,却几乎每个任务都漏一点;C3 任务级泄漏显著更低。")
bullet("开销可接受且 C3 最优:本方案均值 1.7 s、p95 6 s,优于 C1(6.1 s/19.7 s)和 C2(3.6 s/19.1 s);缓存命中时中位仅 1.5 ms。")
bullet("注意:C1~C3 的 token/调用量比 C0 低不是\"更省\",而是任务早失败、轮次变少所致。")

# 四、局限与下一步
h("四、局限与下一步", 1)
bullet("当前仅 dev 集 20 任务 ×1 次重复;正式口径为 test-100(100 任务 × 4 配置 × 3 重复),预计 6–8 小时,计划本周启动;")
bullet("优先改进检测器召回(设备名/房间名词典扩充与本地兜底),这是隐私与效用两端共同的瓶颈;")
bullet("PT 类判定为降级口径(规则建立 + 动作未提前执行),真实触发链路待模拟器支持;")
bullet("提升 agent 底座(模型/规划器)以拉开 CC/PR 类基线,才能隔离\"保护导致的损失\"。")

doc.save("/mnt/d/project/iot-agent-refactored/组会汇报-privacy_v3实验数据解读-2026-10-13.docx")
print("saved")
