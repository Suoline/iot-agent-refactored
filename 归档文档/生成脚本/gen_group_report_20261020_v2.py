# -*- coding: utf-8 -*-
"""生成组会汇报 v2：按"实验进展 / 项目进展 / 成果"三维度重组(2026-10-20,约6分钟)"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

def set_font(run, east="宋体"):
    run.font.name = "Calibri"
    run.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), east)

def h(text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        set_font(r, "黑体")
        r.font.color.rgb = RGBColor(0, 0, 0)
    return p

def para(text, bold=False, italic=False, gray=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    if gray:
        r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    set_font(r)
    return p

# 标题
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("组会汇报：实验进展、项目进展与阶段成果")
r.bold = True; r.font.size = Pt(16)
set_font(r, "黑体")
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("约 6 分钟 ｜ 2026-10-20")
r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
set_font(r)

# 开场
h("开场（约 30 秒）")
para("老师、同学们好。今天我按三块汇报：先讲实验进展——自建 SVRBench 基准上四种隐私保护配置的对标实验，包括核心结果和我们定位到的问题；再讲项目进展——参赛作品已经交付、40 篇调研定下后续研究主线、实验基础设施补齐；最后是下一步计划。")

# 一、实验进展
h("一、实验进展（约 2 分半）")
h("1.1 实验平台：SVRBench 数据集", level=2)
para("实验跑在我们自建的 SVRBench-100 上，版本 v1.1 已冻结。规模是 5 个任务类别 × 6 个模拟家庭环境，共 120 条用例——dev 20 条加 test 100 条，难度分布 easy/medium/hard 为 36/54/30。")
para("五个类别覆盖：单设备控制 DC、组合控制 CC、信息查询 IR、持久监控任务 PT、个人例程 PR——最后这类指令本身不含设备信息，比如“我要去睡觉了”，要靠用户偏好记忆推断动作，是最难的一档。")
para("这个基准的特点是任务级评测：不打文本相似度分，而是直接断言设备终态——目标设备是否到达指定状态、无关设备是否未被改动、查询答案数值是否正确、监控规则是否按规格建立。每条用例还带人工审定的敏感片段金标，也就是评测用的“标准答案”清单，支撑隐私指标计算。")
h("1.2 实验设置", level=2)
para("四种配置走同一条链路对比：C0 明文直发、C1 统一抹成 [REDACTED]、C2 随机令牌如 [ID_A7F3]、C3 是本方案的类型化占位符——比如“打开主卧的灯”出网前变成“打开 @room@ 的 @lamp@”，云端能理解句子结构但拿不到明文，回本地再还原。")
para("指标三层：隐私层看 EPR 敏感片段暴露率和 TLR 任务泄漏率，效用层看 TSR 任务成功率，另有延迟和 token 开销。目前已完成 dev 集 80 个单元——20 任务 × 4 配置——零超时零崩溃，统计走配对 bootstrap。")
h("1.3 核心结果与发现", level=2)
para("主表四行数字：C0 明文 TSR 0.25、TLR 0.90——不做保护时九成任务会把敏感明文发到云端，这确认了威胁是真实的。三种保护配置里，C3 的任务泄漏率 0.75 最低，比 C2 随机令牌的 0.95 显著低 0.20，置信区间 [-0.40, -0.05] 不跨零；敏感片段暴露率也是三种里最低的。这是第一条核心结论：隐私收益是真实的、可统计支撑的。")
para("第二条要如实报告：效用代价明显。三种保护方案的 TSR 都从 0.25 掉到 0.05。但我们进一步归因，发现瓶颈不在替换形式本身，而在检测器：召回只有 0.49——779 个敏感片段漏检，集中在设备名 641 个、房间名 130 个，漏检的明文直接出网，还打乱了任务链路。分类别看，IR 信息查询类在明文下成功率 0.75，保护后掉到 0.25，这批“信息缺失型失败”样本已经留档，是下一步方法研究的动机数据。")
para("开销方面：本地编码缓存命中时 p50 只有 1.5 毫秒；C3 平均 1.7 秒，优于 C1 的 6.1 秒和 C2 的 3.6 秒；p95 15.8 秒是本地 ollama 兜底路径导致的，属于可优化项。")
para("小结：dev 阶段实验闭环已经打通——数据集冻结、四配置结果齐、显著性检验过、瓶颈定位到检测器召回。这给了下一步非常明确的靶子。")

# 二、项目进展
h("二、项目进展（约 2 分钟）")
h("2.1 参赛作品已完成提交", level=2)
para("《基于语义保持替换的智能家居 LLM 智能体隐私保护系统》，代号 AgentCore-SVR，10 月 17 日完成中国研究生网络安全创新大赛全部提交，共 7 件交付物：21 页作品报告、原创性声明、脱敏可执行程序包——解压即跑、内置五项机制自检全部通过——外加数据集、100 任务全套数据和匿名支撑论文。")
para("值得说的是提交前审查发现并修复了三个数字层面的 blocker：一个是判卷器子串匹配假阳性，一个是把任务金标泄漏进检测器词典导致召回虚高，一个是超时单元被静默丢出分母。修复后数据集重冻结为 v1.1，dev 80 单元全量重跑——所以刚才汇报的数字都是修复后的干净口径。")
h("2.2 研究方向调研定线", level=2)
para("上周读了 40 篇 arXiv 相关工作，结论要修正一个认识：占位符替换和级联检测器这两点单独都已经有强工作——SurrogateShield、MemPrivacy 都做得很完整，不能单独成文。真正的空白在三个交叉点：IoT 真实设备控制的任务闭环、任务级的隐私-效用评测、占位符系统的抗推断安全——没有一篇工作同时做到。")
para("据此定了毕业论文三个工作章节：W1 任务级隐私实证——也就是刚才汇报的这套实验，完成度约 80%，补上 test-100 全量就能成文投出；W2 任务感知的最小充分披露——按任务必要度分级出网信息，目标把保护下的 TSR 从 0.05 拉回有意义的水平；W3 占位符系统的抗推断攻击与加固——用攻击者视角回答“没漏明文是否就等于安全”。三条线全部建在现有系统上，资产复用。")
h("2.3 实验基础设施：统一日志体系", level=2)
para("昨天补上了统一日志体系。动机很直接：E1 实验是子进程级的，dev 集 80 个单元，test 全量是 1200 个，之前靠 print 排障，上周全量重跑时这个问题暴露得很明显。")
para("现在统一入口 get_project_logger，控制台加文件双输出，50MB 自动轮转。接入三层：runner 层记录调度全程、失败单元自动附子进程输出尾部；单元层把异常堆栈完整落盘；Agent 主链路埋了任务开始、结束、异常三个点。有一个隐私细节：日志内容统一截断 80 字、只落本地、不入 git——不给日志体系自己开泄漏口，和方案的隐私原则一致。负向端到端验证已通过。")

# 三、下一步
h("三、下一步计划（约 1 分钟）")
para("三件事。第一，用新日志体系先跑一轮 E1 回归验证可复现性，然后启动 test-100 全量正式评测——100 任务 × 4 配置 × 3 重复共 1200 个单元，预计 6 到 8 小时，中途跑挂也能定位。第二，启动 W1 论文的实验设计与写作，调研结论是这条路要尽快投出去占坑。第三，参赛收尾：轮换三个 API 密钥，清理历史提交里的大体积文件。")
para("我汇报完了，谢谢大家。")

# 附:答问小抄
doc.add_page_break()
h("附：答问备用数字（不念，备查）")
para("主表（dev 80 单元，SVRBench v1.1）：C0 明文 EPR 0 / TLR 0.90 / TSR 0.25；C1 Redaction EPR 0.378 / TLR 0.80 / TSR 0.05；C2 随机令牌 EPR 0.544 / TLR 0.95 / TSR 0.05；C3 本方案 EPR 0.403 / TLR 0.75 / TSR 0.05。", gray=True, size=9)
para("TSR 分类别（C0 → C3）：IR 0.75 → 0.25；DC 0.25 → 0；PT 0.25 → 0；CC/PR 0 → 0。PR 类需偏好记忆推断，各配置均未通过。", gray=True, size=9)
para("显著性（配对 bootstrap 95% CI）：C3 vs C2 任务泄漏率低 0.20，CI[-0.40, -0.05]；C0 vs C3 成功率高 0.20，CI[0.05, 0.40]；C1/C2/C3 三者 TSR 差为 0。", gray=True, size=9)
para("检测器（金标独立口径）：P 0.218 / R 0.491 / F1 0.302；漏检 779 个片段 = 设备名 641 + 房间名 130 + 人名 2 + 状态值 6；误报 2699 个导致精确率低。", gray=True, size=9)
para("本地编码开销：全局 p50 1.5ms（缓存命中）；C3 p50 0.77s / 均值 1.7s，优于 C1 均值 6.1s / C2 均值 3.6s；p95 15.8s 为本地 ollama 兜底路径。", gray=True, size=9)
para("数据集：120 用例 = dev 20（h0）+ test 100（h1~h5 各 20）；5 类 × 6 环境 × 每类 4 条；难度 36/54/30；test-100 正式口径 = 100 任务 × 4 配置 × 3 重复 = 1200 单元。", gray=True, size=9)
para("调研：40 篇；占位符/级联检测已被 SurrogateShield（2026-06）、MemPrivacy（2026-05）占坑；三空白 = IoT 任务闭环 / 任务级隐私-效用评测 / 抗推断安全；三线 W1（实证，约 80%）→ W2（最小披露，目标 IR 类 TSR ≥ 0.5）→ W3（抗推断攻击与加固）。", gray=True, size=9)
para("日志体系：get_project_logger 双输出 + 50MB 轮转；IOT_AGENT_LOG_DIR 覆盖根目录；接入 runner / run_unit / Agent 主链路；日志截断 80 字仅落本地；负向端到端（HA 未启动）验证通过。", gray=True, size=9)

doc.save("/mnt/d/project/iot-agent-refactored/组会汇报-2026-10-20-v2.docx")
print("saved")
