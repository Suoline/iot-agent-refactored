# -*- coding: utf-8 -*-
"""生成组会演讲稿:参赛成果总结+日志体系建设(2026-10-20,约5分钟)"""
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
r = title.add_run("组会汇报：参赛成果总结与项目日志体系建设")
r.bold = True; r.font.size = Pt(16)
set_font(r, "黑体")
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("约 5 分钟 ｜ 2026-10-20")
r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
set_font(r)

# 开场
h("开场（约 30 秒）")
para("老师、同学们好。我汇报一下上周到现在的工作，主要有三块：一是研究生网络安全创新大赛的作品已经完成提交；二是研究方向调研定了后续主线；三是昨天给项目补上了统一日志体系。我先讲项目当前的成果，再讲昨天做的日志这块，最后说下一步计划。")

# 一、成果
h("一、项目当前成果（约 2 分钟）")
para("先说参赛作品。作品名叫《基于语义保持替换的智能家居 LLM 智能体隐私保护系统》，系统代号 AgentCore-SVR，上周五完成了全部提交。")
para("它解决的问题是：LLM 智能体控制智能家居时，指令和设备状态要发到云端大模型，家里“谁在哪个房间、开什么设备”这类敏感信息就明文出网了。我们的做法是在本地做“语义保持替换”：出网前把敏感信息替换成语义占位符，比如“打开主卧的灯”变成“打开 @room@ 的 @lamp@”——云端大模型仍然能理解句子结构、正常推理，但拿不到明文；结果回到本地再把占位符还原。对比常见的两种做法——直接抹成 [REDACTED]，云端没法理解；或者换成随机编号 [ID_A7F3]，语义丢失——我们的占位符带类型信息，对云端推理最友好。")
para("交付了三样东西：21 页作品报告 PDF、原创性声明，还有一个脱敏的可执行程序包，解压即可运行，包里带 E0 自检，五项机制检查全部通过。")
para("实验方面，我们在自建的 SVRBench 数据集上跑了对标实验，dev 集 80 个单元、四种配置对比。核心结论两条：第一，隐私收益是真实的——不做保护时九成任务会向云端泄漏明文，我们的方案降到七成五，而且比“随机令牌”方案的任务泄漏率显著低 0.2；第二，代价也如实报告了——三种保护方案的任务成功率都从 0.25 降到 0.05，我们进一步定位出根源在敏感信息检测器召回只有一半，而不是替换形式本身，这也是后续改进的主攻点。数据集、100 任务全套数据和匿名支撑论文都随作品一并交付。")
para("另外，上周还完成了研究方向调研，读了 40 篇 arXiv 相关工作，确认“占位符替换加级联检测”这条路线还没有人做过，据此定了后续三条研究线，主线是 W1——在现有系统上做任务级隐私实证。")

# 二、日志
h("二、昨天的工作：统一日志体系（约 1 分半）")
para("第二块讲昨天做的日志体系。动机很直接：之前排障基本靠 print，而 E1 实验是子进程级的——dev 集就有 80 个单元，后面 test 集全量是 1200 个，一旦某个单元失败，光靠控制台输出基本没法回溯。上周跑全量重跑的时候这个问题暴露得很明显。")
para("昨天做了三件事。第一，建了统一日志入口 get_project_logger，所有模块的日志集中写到 logs/ 目录，控制台和文件双输出，单文件 50MB 自动轮转，支持用环境变量改路径。")
para("第二，把 E1 实验链路接进来：runner 层记录启动参数和每个单元的完成、失败、超时，失败单元自动附上子进程输出的尾部；单元层记录启动、耗时、判定结果，异常时完整堆栈直接落盘。")
para("第三，Agent 主链路也埋了任务开始、结束、异常三个点。这里有一个隐私考量：日志内容统一截断 80 字，而且只落本地——不给日志体系自己开新的泄漏口，跟作品本身的隐私原则保持一致。")
para("验证做了负向端到端：故意不启动模拟环境跑一轮，确认 runner 日志完整记录了调度全程、单元日志把异常堆栈落全了。logs 目录已被 gitignore 覆盖，日志不会入库。")

# 三、下一步
h("三、下一步计划（约 1 分钟）")
para("下一步三件事。第一，基于新日志体系先跑一轮 E1 回归，验证实验可复现性，然后启动 test-100 全量正式评测——100 任务、4 种配置、3 次重复，预计 6 到 8 小时，有了日志，中途跑挂也能定位。第二，启动 W1 任务级实证的实验设计，这是调研后定的主线，直接建在现有系统上。第三，参赛遗留收尾：轮换三个 API 密钥，清理旧的大体积提交文件。")
para("我汇报完了，谢谢大家。")

# 附:答问小抄
doc.add_page_break()
h("附：答问备用数字（不念，备查）")
para("主表（dev 80 单元，SVRBench v1.1）：C0 明文 EPR 0 / TLR 0.90 / TSR 0.25；C1 Redaction EPR 0.378 / TLR 0.80 / TSR 0.05；C2 随机令牌 EPR 0.544 / TLR 0.95 / TSR 0.05；C3 本方案 EPR 0.403 / TLR 0.75 / TSR 0.05。", gray=True, size=9)
para("显著性（配对 bootstrap 95% CI）：C3 vs C2 任务泄漏率低 0.20，CI[−0.40,−0.05]；C0 vs C3 成功率高 0.20，CI[0.05,0.40]；C1/C2/C3 三者 TSR 差为 0。", gray=True, size=9)
para("检测器（金标独立口径）：P 0.218 / R 0.491 / F1 0.302，漏检集中在设备名 641、房间名 130。", gray=True, size=9)
para("本地编码开销：p50 1.5ms（缓存命中），p95 15.8s（本地 ollama 兜底）；C3 均值 1.7s 优于 C1 6.1s / C2 3.6s。", gray=True, size=9)
para("日志体系：get_project_logger 双输出 + 50MB 轮转；IOT_AGENT_LOG_DIR 覆盖根目录；接入 runner / run_unit / base_home_easy_agent 两入口；负向端到端（HA 未启动）验证通过。", gray=True, size=9)

doc.save("/mnt/d/project/iot-agent-refactored/组会汇报-2026-10-20.docx")
print("saved")
