# -*- coding: utf-8 -*-
"""2026-11-05 后续小论文方向分析 -> Word 文档"""
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# 全局中文字体
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

def set_cjk(run, font='宋体'):
    run.font.name = 'Times New Roman'
    r = run._element.rPr.rFonts
    r.set(qn('w:eastAsia'), font)

def h1(text):
    p = doc.add_heading(level=1)
    run = p.add_run(text)
    run.font.size = Pt(15); run.font.bold = True
    run.font.color.rgb = RGBColor(0x1F, 0x3B, 0x73)
    set_cjk(run, '黑体')

def h2(text):
    p = doc.add_heading(level=2)
    run = p.add_run(text)
    run.font.size = Pt(12.5); run.font.bold = True
    run.font.color.rgb = RGBColor(0x2E, 0x54, 0x95)
    set_cjk(run, '黑体')

def para(text, bold=False, size=10.5):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(size); run.font.bold = bold
    set_cjk(run)
    return p

def kv(label, text):
    p = doc.add_paragraph()
    r1 = p.add_run(f"【{label}】")
    r1.font.bold = True; r1.font.size = Pt(10.5)
    set_cjk(r1, '宋体')
    r2 = p.add_run(text)
    r2.font.size = Pt(10.5)
    set_cjk(r2, '宋体')
    return p

def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(10.5)
    set_cjk(run)
    return p

def make_table(headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Table Grid'
    for j, htxt in enumerate(headers):
        cell = t.rows[0].cells[j]
        cell.text = ''
        run = cell.paragraphs[0].add_run(htxt)
        run.font.bold = True; run.font.size = Pt(9.5)
        set_cjk(run, '黑体')
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.rows[i + 1].cells[j]
            cell.text = ''
            run = cell.paragraphs[0].add_run(val)
            run.font.size = Pt(9.5)
            set_cjk(run)
    return t

# ===================== 封面标题 =====================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('后续可选研究方向分析（小论文规划）')
run.font.size = Pt(18); run.font.bold = True
set_cjk(run, '黑体')
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run('整理日期：2026-11-05 ｜ 数据基础：SVRBench dev 80 单元（v1.1 冻结口径）｜ 定向查新已更新')
run.font.size = Pt(9.5); run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
set_cjk(run)

# ===================== 一、资产盘点 =====================
h1('一、现有资产盘点（决定方向性价比）')
make_table(
    ['资产', '状态', '对小论文的意义'],
    [
        ['已发表 IEEE 论文（SVR 四层架构）', '已占坑', '后续每篇都是其续篇，动机章节现成'],
        ['SVRBench 80 单元 + oracle 终态断言判卷', '可用', '评测型论文核心资产，已约 80% 完成'],
        ['反直觉发现：C3(语义占位符)=C2(乱码)，TSR 均 0.05', '已验证', '挑战 SurrogateShield/MemPrivacy 核心卖点'],
        ['判卷口径落差：宽松 70% vs 严格终态 5%', '已验证', '「口径决定结论」单点即可支撑一篇实证文'],
        ['泄漏审计：50/60 单元泄漏明文，检测召回仅 49.1%', '已验证', '出站控制类论文的动机表'],
        ['统计基建：paired_bootstrap / detector_prf / overhead / latency', '可用', '后续论文的显著性检验无需重写'],
    ],
)
para('小论文筛选标准（区别于毕业大论文全景规划）：单点创新、不动大架构、3 个月内能跑完主表、有明确 baseline 可比。', bold=True)

# ===================== 二、查新变化 =====================
h1('二、本轮定向查新带来的两个优先级变化')
h2('变化 1：任务感知披露方向升温，IoT 槽位结构仍是空白')
bullet('新命中 arXiv 2610.18007（2026-10）已把隐私执行形式化为「成本感知的策略性信息释放」，但在邮件生成域——证明思路成立、热度上升，IoT 槽位结构版本（设备终态可断言，邮件域做不到）必须加速并引用划界。')
bullet('渐进披露（progressive disclosure）在 agent 领域语义均为 context/skill 管理（2607.17598 / 2609.35692）；隐私语境仅 2602.05016 顺带一提。「失败信号驱动的在线披露升级」仍为空白。')
h2('变化 2：污点追踪单独成文空间被压缩')
bullet('Silent Egress（arXiv 2602.22450，2026-02）已提出 provenance-based taint tracking 替代内容过滤防外泄，与原方向 7 核心主张重合；ACL 2026 Findings「Backdoored Tool Use」证明绕过出站监控的外泄攻击面也很热。')
bullet('结论：污点追踪降级为组件，不再独立成文；「注入×隐私统一防线」投稿前必须精读 Silent Egress 划界，差异点只剩 IoT 设备终态验证 + 双向信息流 + 动作防火墙。')

# ===================== 三、论文一 =====================
h1('三、论文①【评测实证型·最快】判卷口径对照')
para('核心主张：同一系统、同一任务集，宽松文本口径 TSR=70% vs 设备终态断言 TSR=5%——privacy-utility 研究的结论由判卷口径决定；且 C3=C2 证明「占位符语义性」在任务级度量下不能恢复效用。', bold=True)
kv('与已发表论文关系', '直接回应 IEEE 论文中「70% negligible」的口径落差，是系列论文的自我纠偏，叙事顺畅。')
kv('核心实验', '① SVRBench 扩充至 test-100（dev 80 冻结不动）；② 同一任务集×两种判卷口径配对对照，paired bootstrap 给置信区间；③ 六类任务（IR/DC/CC/PR/PT/SIC）×两口径分解表，展示「税」集中在哪类；④ 失败归因人工标注 100 条（信息缺失型/误替换型/消歧失败型），给出分布。')
kv('Baseline', 'onePrompt / Sasha / SAGE（已发表论文三基线直接复用跑严格口径）。')
kv('图表', '口径×配置 TSR 瀑布图；C3 vs C2 置信区间图；失败归因分布图；延迟/开销表。')
kv('工作量', '约 0.5–1.5 个月（判卷器、指标、80 单元、三基线全部现成，只补数据与标注）。')
kv('审稿风险与预防', '「只是换指标」质疑 → 用归因分析证明失败是结构性（消歧线索丢失）；措辞学 AgentBoundary：「IoT 隐私域首个设备终态断言评测」，不用「first task-level」。')
kv('投稿定位', 'measurement/benchmark 方向，IoT/安全类会议或期刊起步。')

# ===================== 四、论文二 =====================
h1('四、论文②【方法型·主攻】失败感知的渐进披露')
para('核心主张：静态一次性脱敏深度必然在「删过头→任务失败」与「删不够→泄漏」之间二选一；把披露粒度做成在线旋钮，以失败信号（云端反问/超时无工具调用）触发升档重试，隐私账本约束累积泄漏。', bold=True)
kv('查新状态', '「在线动态权衡」确认为空白（现有工作全是静态一次性权衡）；实现门槛最低（不动架构，本地仅加槽位分析器+重试控制器）。')
kv('披露粒度谱系', 'L0 乱码占位 → L1 类型级（「加湿器」，无实例名）→ L2 类型+关系（「主卧的加湿器」）→ L3 最小充分（含实例绑定）。')
kv('核心实验', '① 静态扫描：4 档×80 单元，画「披露量–TSR/泄漏」权衡曲线（主图）；② 渐进策略 vs 固定档：TSR、累积泄漏（账本口径）、期望披露档位三条曲线；③ 反问信号作为触发器的精确率/召回率（失败样本 h0_dc3 现成）；④ 消融：触发器换超时/随机升级；⑤ 不同隐私预算下的 Pareto 前沿。')
kv('Baseline', 'C3（静态语义替换）、L0–L3 各固定档、oracle 披露（已知任务必要槽位的上界）。')
kv('指标', 'TSR（终态断言）、累积泄漏（隐私账本口径，非单次 EPR）、重试轮数、p95 延迟。')
kv('工作量', '约 2–3 个月（槽位分析器 2–3 周 + 控制器 2 周 + 实验 1 个月）。')
kv('审稿风险与预防', '「策略简单/工程感强」→ 形式化为在线最优停止问题，给阈值策略竞争比下界（哪怕只证 2 档情形）；引用 ToolPrivacyBench 划界（其测披露行为，本文做披露策略）。')
kv('投稿定位', 'CCF-B/C 会议或 SCI 期刊；加率失真形式化可冲更高。')

# ===================== 五、论文三 =====================
h1('五、论文③【安全型·第二梯队】构造式出站 + 蕴含校验')
para('核心主张：删除式脱敏的两个失败模式（召回 49.1% 的漏检泄漏 / TSR 崩塌至 0.05）同源；构造式出站（白名单合成 + NLI 蕴含校验 + 修复回路，fail-closed）可证零明文，且不牺牲 TSR。', bold=True)
kv('必做前置实验', 'detection-ceiling baseline：设备注册表直接接入敏感词典后重测 EPR——回应「为什么不直接用设备表当词典」，同时证明内容驱动范式的天花板（组合推理泄漏如「温度最高的房间=主卧」仍漏）。')
kv('核心实验', '① C3 vs 构造式的 EPR + TSR 对比；② 改写攻击集（音译/拆字/中英混写/指代）下 span 检测召回崩塌 vs 蕴含校验对比；③ EPR-span 与 EPR-inference（攻击者 LLM 重构成功率）差值 = 语义泄漏量（同时是 W3 动机实验）。')
kv('工作量', '约 3 个月以上（合成器+校验器两个新组件）；建议在论文②之后做——渐进披露的 L1/L2 档位即白名单合成雏形，代码复用。')
kv('审稿风险与预防', '与 RUPTA 等匿名化流水线相似 → 差异点在「闭集验证 vs 开集识别」理论支点 + 设备终态断言；必须引 Silent Egress 并把污点追踪吸收为组件（来源标签决定白名单），不单写污点追踪。')

# ===================== 六、大论文储备 =====================
h1('六、毕业大论文章节储备（不作为小论文先做）')
make_table(
    ['方向', '定位', '原因'],
    [
        ['镜像世界（设备图同构匿名）', '大论文第 4 章素材', '最漂亮但工作量≈重写世界模型；是论文②③的自然延伸'],
        ['注入×隐私统一防线 + 动作防火墙', '安全向章节', 'Silent Egress 已占大半；判卷器改运行时拦截层可作实验章节'],
        ['指称解析前置（架构重构）', '大论文章节', '架构级改动，周期长'],
        ['连续值/流式最小披露（车联/健康）', '大论文扩展章', '需新建模拟器，周期最长'],
        ['跨会话隐私预算 / 可问责审计链', '扩展素材', '「每次合规≠累积安全」叙事留给毕业论文收尾'],
    ],
)

# ===================== 七、执行顺序 =====================
h1('七、建议执行顺序')
make_table(
    ['时间', '事项'],
    [
        ['2026-11 ~ 12', '论文①：扩充 test-100 + 失败归因标注 + 两口径对照主表（投稿与查新并行）'],
        ['2026-12 ~ 2027-02', '论文②：槽位分析器 → 4 档扫描主图 → 渐进控制器 → 最优停止形式化'],
        ['2027-02 ~ 05', '论文③：detection-ceiling baseline 先行（1 周，无论是否做③都值得跑）→ 构造式合成器 + 蕴含校验 + 改写攻击集'],
    ],
)
para('三条原则：', bold=True)
bullet('论文①是占位动作——评测文先立起「终态断言」判卷标准，论文②③均引用它，形成系列；')
bullet('detection-ceiling 与失败归因标注下周即可启动，同时服务于①②③三篇的动机章节，是杠杆最高的两个小实验；')
bullet('每篇动笔前重跑定向查新（漏检史：ToolPrivacyBench(purpose-bound 盲区)、2610.18007、Silent Egress 均为后补命中，检索盲区每月都在产生新风险）。')

# ===================== 附：查新来源 =====================
h1('附：本轮查新来源')
bullet('arXiv 2610.18007 — Cost-Efficient Privacy Enforcement for Email-Generating LLM Agents（2026-10）')
bullet('arXiv 2602.22450 — Silent Egress: When Implicit Prompt Injection Makes LLM Agents Leak Without a Trace（2026-02）')
bullet('ACL 2026 Findings — Data Exfiltration via Backdoored Tool Use')
bullet('arXiv 2607.17598 / 2609.35692 — Progressive Disclosure（agent 领域均为 context/skill 管理语义）')
bullet('arXiv 2602.05016 — Human-as-a-Service agent 隐私策略（渐进披露仅顺带提及）')
bullet('Agents That Know Too Much: A Data-Centric Survey of Privacy in LLM Agents（2026，必引综述）')

out = '/mnt/d/project/iot-agent-refactored/temp/后续可选研究方向分析-2026-11-05.docx'
doc.save(out)
print('saved:', out)
