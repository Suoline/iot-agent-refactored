# -*- coding: utf-8 -*-
"""生成组会汇报 v3：重点讲统一日志功能实现，实验/项目进展压缩为速览(2026-10-20,约6分钟)"""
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

def mono(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    return p

# 标题
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("组会汇报：统一日志功能实现与项目进展速览")
r.bold = True; r.font.size = Pt(16)
set_font(r, "黑体")
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("约 6 分钟（日志实现约 3 分半）｜ 2026-10-20")
r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
set_font(r)

# 开场
h("开场（约 20 秒）")
para("老师、同学们好。今天重点讲昨天完成的统一日志功能：为什么做、三层架构怎么实现、几个关键设计决策，以及验证结果。实验和项目进展在后面快速过一遍。")

# 一、背景与动机
h("一、背景：为什么需要统一日志（约 40 秒）")
para("先说动机。E1 实验是子进程级的——每个单元起一个独立 Python 子进程，跑一个任务的一种配置。dev 集就是 80 个单元；接下来的 test-100 全量是 100 任务 × 4 配置 × 3 重复，共 1200 个单元，预计连续跑 6 到 8 小时。")
para("之前的排障方式基本靠 print，上周跑全量重跑时问题暴露得很清楚：子进程输出混在控制台里一闪而过，某个单元失败后基本无法回溯。所以需求很明确：失败可回溯——异常堆栈要完整落盘；全程可监控——进度和耗时实时可见；磁盘有界——不能把盘写爆；最后，不能给隐私保护方案自己开一个新的泄漏口。")

# 二、架构与实现
h("二、架构与实现（约 2 分钟）")
h("2.1 统一入口 get_project_logger", level=2)
para("在 common/logger.py 里新增了项目统一日志入口 get_project_logger。传一个名字，日志就落到项目根的 logs/ 目录下，比如 e1_runner 对应 logs/e1_runner.log。两个要点：")
para("第一，环境变量 IOT_AGENT_LOG_DIR 可以覆盖日志根目录——这样每次实验 run 可以分目录存日志，不同 run 不互相覆盖。第二，路径安全：子目录参数禁止绝对路径、禁止 ../ 上跳，和项目里旧日志入口同一套防护，防止日志被写到预期目录之外。")
para("实现上复用了 setup_logger：控制台加文件双输出；logger 级 propagate 关掉防止向 root logger 重复传递；重复初始化时直接返回已有实例，不会重复挂 handler。旧的 get_logger 调用点保持不动，新旧日志互不干扰。")
h("2.2 三个关键设计决策", level=2)
para("决策一，分级分流：控制台走 INFO、文件走 DEBUG。控制台保持干净、适合盯进度；细节信息——比如失败单元的子进程输出尾部——只写进文件，不刷屏。一个 logger 同时服务交互监控和事后取证两个场景。")
para("决策二，按大小轮转：文件 handler 用 RotatingFileHandler，单文件 50MB、保留 13 个备份，单条日志链路的磁盘占用上界约 700MB，长时间跑也不会写爆盘；编码强制 utf-8，中文日志不乱码。")
para("决策三，格式带代码定位：每行日志带“文件名:行号”，出问题时从日志直接跳到代码行，不用再猜是哪里打的。")
h("2.3 三层接入", level=2)
para("runner 层（e1_runner.log）：记录启动参数、矩阵规模；每个单元一条进度日志，带序号 [i/N]、配置、重复号、判定结果和耗时；失败单元在 ERROR 级记录退出码，子进程输出尾部 300 字符以 DEBUG 级落盘；超时单元打 TIMEOUT 标记文件；跑完写汇总和失败清单 _failures.json。它和断点续跑配合：启动时按已有结果文件跳过已完成单元，日志里明确“已完成多少、待跑多少”。")
para("单元层（e1_unit.log）：记录单元启动的任务、类别、家庭环境；PR 类任务的偏好预灌条数；Agent 完成的耗时和答案摘要；判定结果的成败与泄漏计数；关键是异常路径用 log.exception，完整堆栈直接落盘。")
para("Agent 主链路（agent_runtime.log）：两个入口各埋任务开始、结束、异常三个点，结束点带耗时。")
h("2.4 隐私一致性设计", level=2)
para("单独说一个和作品原则相关的细节：日志内容统一截断 80 字——任务指令、Agent 回答都只记前 80 字符；日志只落本地；logs/ 目录在 .gitignore 里覆盖，不会入库。这样日志体系自身不会成为敏感信息的新出口，和“隐私不出户”的方案原则保持一致。")

# 三、验证
h("三、验证：真实日志样例（约 1 分钟）")
para("验证做了负向端到端：故意不启动模拟环境跑一轮，看日志能不能把故障完整记下来。三个文件各就各位——")
para("runner 日志记录调度全程：", bold=True)
mono("2026-10-19 18:38:16 - e1_runner - INFO - runner.py:76 - E1 启动：split=dev configs=['C0'] repeats=1 limit=1 out_dir=/tmp/e1_log_verify")
mono("2026-10-19 18:38:16 - e1_runner - INFO - runner.py:108 - [1/1] done h0_cc2 C0 r1 tsr=False (0s)")
para("单元日志把连接拒绝的完整堆栈落全——这正是 print 时代会丢的信息：", bold=True)
mono("2026-10-19 18:38:16 - e1_unit - ERROR - run_unit.py:219 - 单元执行失败：config=C0 task=h0_cc2 URLError: <urlopen error [Errno 111] Connection refused>")
mono("Traceback (most recent call last):  File \"...urllib/request.py\", line 1348, in do_open …（完整 20 余行调用链均在日志内）")
para("正向样例，Agent 主链路真实记录了一次 16.8 秒任务的开始和结束：", bold=True)
mono("2026-10-19 18:48:55 - agent_runtime - INFO - base_home_easy_agent.py:456 - Agent 任务开始：'打开客厅的灯'")
mono("2026-10-19 18:49:12 - agent_runtime - INFO - base_home_easy_agent.py:485 - Agent 任务完成：耗时 16.8s answer='客厅的灯没有对应的实体ID，无法执行打开客厅的灯的任务。'")
para("另外三个模块在 mySmart_env 下 import 冒烟通过。结论：这套日志已经达到“test-100 跑 6 到 8 小时、中途挂掉能定位”的可用状态。")

# 四、进展速览
h("四、实验与项目进展速览（约 1 分半）")
para("参赛：作品《基于语义保持替换的智能家居 LLM 智能体隐私保护系统》10 月 17 日完成全部提交，共 7 件交付物；提交前修复了三个数字层面的 blocker，数据集重冻结 v1.1、dev 全量重跑。")
para("实验：dev 集 80 单元完成、零超时。核心结论两条——隐私收益真实：本方案任务泄漏率 0.75，比随机令牌显著低 0.2，置信区间不跨零；效用代价已归因：三种保护配置成功率都从 0.25 降到 0.05，瓶颈定位在检测器召回 0.49（漏检集中在设备名 641、房间名 130），不是替换形式本身。")
para("调研：读了 40 篇相关工作，确认占位符替换和级联检测器已有强工作，空白在“IoT 任务闭环 + 任务级评测 + 抗推断安全”，据此定了毕业论文三个工作章节 W1、W2、W3，全部建在现有系统上。")

# 五、下一步
h("五、下一步计划（约 40 秒）")
para("第一，基于新日志体系先跑一轮 E1 回归验证可复现性，然后启动 test-100 全量正式评测——1200 个单元、6 到 8 小时，现在中途跑挂也能定位了。第二，启动 W1 论文的实验设计与写作。第三，参赛收尾：轮换三个 API 密钥、清理历史提交里的大体积文件。")
para("我汇报完了，谢谢大家。")

# 附:答问小抄
doc.add_page_break()
h("附：答问备用（不念，备查）")
para("日志实现：", bold=True, size=10)
para("入口：get_project_logger(name, log_subdir=\"\") → <iot-agent-refactored_demo>/logs/<name>.log；IOT_AGENT_LOG_DIR 环境变量覆盖根目录（按实验 run 分目录）；subdir 禁绝对路径/禁 ../（与旧 get_logger 同款防护）。", gray=True, size=9)
para("setup_logger 细节：控制台 INFO / 文件 DEBUG 分级；RotatingFileHandler maxBytes=50MB、backupCount=13（单链路磁盘上界约 700MB）；encoding=utf-8；propagate=False；已挂 handler 则直接复用（幂等）。", gray=True, size=9)
para("日志格式：%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s（带代码行定位）。", gray=True, size=9)
para("runner 层：启动参数/矩阵规模/进度 [i/N] done/FAIL/TIMEOUT/汇总；FAIL 附子进程输出尾部 300 字符（DEBUG 级）；TIMEOUT 写 .timeout 标记；失败清单落 _failures.json；按结果文件断点续跑（is_complete 跳过）。", gray=True, size=9)
para("单元层：启动（config/task/category/home/env）/PR 预灌条数/Agent 耗时与答案摘要/判定 tsr+泄漏计数/异常 log.exception 完整堆栈/落盘 wall_s。", gray=True, size=9)
para("Agent 层：base_home_easy_agent 两入口（full_result/普通）× 三点（开始/结束含耗时/异常）；内容截断 80 字。", gray=True, size=9)
para("隐私一致性：截断 80 字、仅落本地、.gitignore 第 5 行 logs/ 覆盖不入库。", gray=True, size=9)
para("验证：负向 E2E（HA 未启动）——runner 记录调度全程、单元层完整堆栈落盘；正向 agent_runtime.log 记录 16.8s 任务生命周期；三模块 mySmart_env import 冒烟通过。", gray=True, size=9)
para("实验数字：", bold=True, size=10)
para("主表（dev 80 单元，SVRBench v1.1）：C0 明文 EPR 0 / TLR 0.90 / TSR 0.25；C1 Redaction EPR 0.378 / TLR 0.80 / TSR 0.05；C2 随机令牌 EPR 0.544 / TLR 0.95 / TSR 0.05；C3 本方案 EPR 0.403 / TLR 0.75 / TSR 0.05。", gray=True, size=9)
para("显著性（配对 bootstrap 95% CI）：C3 vs C2 任务泄漏率低 0.20，CI[-0.40, -0.05]；C0 vs C3 成功率高 0.20，CI[0.05, 0.40]。", gray=True, size=9)
para("检测器（金标独立口径）：P 0.218 / R 0.491 / F1 0.302；漏检 779 = 设备名 641 + 房间名 130 + 人名 2 + 状态值 6；误报 2699。", gray=True, size=9)
para("开销：全局 p50 1.5ms（缓存命中）；C3 均值 1.7s 优于 C1 6.1s / C2 3.6s；p95 15.8s 为本地 ollama 兜底。", gray=True, size=9)
para("数据集与调研：SVRBench 120 用例 = dev 20 + test 100；5 类 × 6 环境；test-100 = 1200 单元；调研 40 篇 → W1（实证，约 80%）/ W2（最小披露，目标 IR 类 TSR ≥ 0.5）/ W3（抗推断攻击与加固）。", gray=True, size=9)

doc.save("/mnt/d/project/iot-agent-refactored/组会汇报-2026-10-20-v3.docx")
print("saved")
