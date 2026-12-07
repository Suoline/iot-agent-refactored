# -*- coding: utf-8 -*-
"""生成《学术道德与写作-分论》课程阅读报告 PDF：RUPTA (ACL 2025) 写作规范评析"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, HRFlowable)

FONT_DIR = "/mnt/c/Windows/Fonts"
pdfmetrics.registerFont(TTFont("MSYH", os.path.join(FONT_DIR, "msyh.ttc"), subfontIndex=0))
pdfmetrics.registerFont(TTFont("MSYH-B", os.path.join(FONT_DIR, "msyhbd.ttc"), subfontIndex=0))

S_TITLE = ParagraphStyle("t", fontName="MSYH-B", fontSize=15.5, leading=23,
                         alignment=TA_CENTER, spaceAfter=4)
S_H1 = ParagraphStyle("h1", fontName="MSYH-B", fontSize=13, leading=20,
                      spaceBefore=14, spaceAfter=6, textColor="#1a1a1a")
S_BODY = ParagraphStyle("body", fontName="MSYH", fontSize=10.5, leading=18,
                        alignment=TA_JUSTIFY, wordWrap="CJK", firstLineIndent=21, spaceAfter=4)
S_QUOTE = ParagraphStyle("quote", fontName="MSYH", fontSize=9.8, leading=16.5,
                         alignment=TA_LEFT, leftIndent=18, rightIndent=18,
                         spaceBefore=4, spaceAfter=4, textColor="#222222",
                         borderPadding=6, backColor="#f5f5f5")

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("MSYH", 9)
    canvas.drawCentredString(A4[0] / 2, 1.1 * cm, f"第 {doc.page} 页")
    canvas.restoreState()

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

story = []
def title(t): story.append(Paragraph(t, S_TITLE))
def h1(t): story.append(Paragraph(t, S_H1))
def p(t): story.append(Paragraph(esc(t), S_BODY))
def q(t): story.append(Paragraph(esc(t), S_QUOTE))

title("从写作规范角度看《Robust Utility-Preserving Text Anonymization<br/>Based on Large Language Models》")
story.append(HRFlowable(width="100%", thickness=0.8, color="#888888", spaceBefore=6, spaceAfter=8))

h1("一、选的是哪篇，为什么选它")
q("Yang, Tianyu, Xiaodan Zhu, and Iryna Gurevych. 2025. Robust Utility-Preserving Text "
  "Anonymization Based on Large Language Models. In Proceedings of the 63rd Annual Meeting of the "
  "Association for Computational Linguistics (Volume 1: Long Papers), pages 26041–26059, "
  "Bangkok, Thailand. Association for Computational Linguistics.（ACL Anthology 编号 "
  "2025.acl-long.1404；预印本 arXiv:2407.11770）")
p("这篇文章是我之前做论文调研时下载的四十篇里的一篇。它发表在 ACL 2025 主会，走的是正经的双盲评审，"
  "论文集里能查到，符合“经同行评议、正式发表”的要求。另外它的主题——做文本匿名化的时候怎么在隐私和可用性之间取舍——"
  "跟我自己的研究方向直接相关，内容我读得比较透，这样评价写作的时候，不至于因为看不懂内容而冤枉人家。")

h1("二、论文做了什么")
p("简单说，这篇论文处理一个两头堵的问题：大模型记性好、会推理，把匿名化过的文本拿给它，它能猜出被抹掉的人是谁；"
  "可要是为了防它而抹得太狠，文本对下游任务（比如职业分类）就没用了。作者的办法是让三个基于大模型的组件配合干活："
  "一个专门试攻击，看能不能从匿名文本里推出个人信息，推出来就给反馈说哪里漏了；一个专门看匿名后的文本还能不能支撑原来的分类任务；"
  "最后一个拿着两边的反馈反复改写文本。改的时候有先后：先把隐私做达标，达标了再往回补可用性（论文里的说法叫“隐私优先的字典序优化”）。"
  "他们还把 GPT-4 的这套本事蒸馏到小模型上（省钱、能实时的考虑），并用 DBpedia 的名人传记做了一个带职业标签的新数据集 DB-bio。"
  "实验结论是：跟最强的基线 AF 比，攻击成功率差不多（52.67% 对 52.91%），但下游任务保得好不少（F1 约 95.9 对 91.8）。")
p("下面只谈写作，不谈方法本身的高低。")

h1("三、写得好的地方")
p("结构上没毛病。摘要、引言、相关工作、方法、实验、结论一样不少；ACL 现在强制要求写的 Limitations（局限性）"
  "和 Ethics Statement（伦理声明）也都有；细节全放进七个附录——算力账、提示词原文、数据集统计都在，"
  "正文读起来不累，想复查时又什么都能查到。这个“正文讲故事、附录放证据”的分法值得照着学。")
p("我最欣赏的是图 1 的写法。很多论文上来就摆公式，这篇是先给你看一段网球运动员的传记：原文、基线方法匿名后的版本、"
  "他们方法匿名后的版本，三段并排放着。一眼就能看出基线连“这人是个网球运动员”这种分类正要用的信息也抹掉了，"
  "而他们的方法留住了。读者先看到问题疼在哪，再去看方法怎么解，接受起来顺得多。")
p("引言的走法也清楚：从 GDPR、CCPA 这些法律背景说起，一步步缩到“现有工作只评文本通不通顺，没人认真评下游任务还能不能用”"
  "这个空当上，然后介绍方法，最后三条贡献列出来，不多不少，每条都答得上问。")
p("方法部分有公式、有框架图、有伪代码，三样对着看，模块之间谁给谁传什么大致能看明白。"
  "把匿名化写成多目标优化问题，让整个流程有个数学上的说法，不是纯靠提示词的玄学。")
p("实验表格做得很规矩：最好的结果加粗、第二名的下划线，每个指标标了箭头说明是越高越好还是越低越好，"
  "跟基线的比较做了 t 检验，显著的打了 † 号。基线也选得全：既有微软 Azure 这种工业方案，也有 AF、IncogniText 这些学术前沿；"
  "还换了四个不同的大模型当骨干各跑一遍，说明不是只有 GPT-4 才玩得转。")
p("代码和数据集都开源了，提示词全文贴在附录里，别人想复现是有路可走的。在自动指标之外，"
  "还找了三个不是作者的人给一百个随机样本打分（语义保住了多少、文本通不通顺），这比只报自动指标扎实。")
p("Limitations 写得诚恳，四条局限一条条摆着：迭代调大模型太贵；名人传记数据代表不了所有场景；假设对手一直不变强，"
  "实际上对手会进化；没有形式化的隐私保证，只有实验意义上的。敢把短处说透，这在顶会论文里算做得好的。")

h1("四、写得有毛病的地方，以及怎么改")
p("最扎眼的是低级错误。一篇正式发表的顶会论文，我随手就找到四处：第 2 页写着 “deploying an simulated adversarial LLM”，"
  "an 应该是 a；第 8 页 “We due this to...”，due 应该是 attribute，这个错挺离谱；第 7 页把人家的方法名 IncogniText "
  "拼成了 IncognitText，跟自己表格里的拼法都对不上；摘要最后说代码 “will be made publicly available”（将会公开），"
  "可论文见刊时仓库早就开了，应该用现在时，而且 GitHub 的大小写也写错了。这些错不影响科学内容，"
  "但读者看到难免犯嘀咕：连这个都没校对，别的细节还靠得住吗？改法不复杂——投稿前找个没参与写作的人通读一遍，"
  "专有名词全程统一。")
p("摘要是另一个可惜的地方：整段没有一个数字。“outperforms existing baselines”——超了多少？"
  "这篇论文最硬的卖点就是“攻击防得差不多的情况下，效用少丢四个点”，这样的数字放进摘要不亏。"
  "摘要里给一两个关键数，说服力强，别人引用转述时也不容易走样。")
p("贡献第一条说这是“第一个在 LLM 场景下全面研究匿名化与效用”的工作。这话说过头了：他们自己引的相关工作里，"
  "IncogniText 就带了早停机制来缓解效用变差，AF 那篇也讨论过效用。要么改成“最早的一批”，"
  "要么把“第一个”的范围收窄到真正站得住的地方（比如“第一个把字典序优化用在 LLM 匿名化上”）。"
  "首创性声明写得越宽，越容易被审稿人抓住反驳。")
p("符号太密。方法部分一口气用了十几个符号：文本 x_t、隐私分 p_t、效用分 u_t，还有六个提示词变体 I_p、I_pa、I_u、I_r、I_me、I_ur。"
  "这六个 I 只在图 2 的图注里定义过一次，读到后面早忘了，得翻回去查。加一张符号表能解决大半问题。")
p("图和正文叫法不一致。图 2 里优化器叫 “L-Optimizer”，正文从头到尾都说 “lexicographic optimizer”，"
  "从来没正式介绍过 L-Optimizer 这个叫法。不是大事，但读者得自己在脑子里做一次对应。")
p("图表有几处可以更照顾读者：图 4 的图题没说横轴是什么，不看正文根本不知道画的是什么；"
  "图 1 靠红字蓝字区分敏感信息和任务关键信息，黑白打印出来或者色弱的读者就分不清了，"
  "加个下划线之类的第二重标记就解决；图 5 两个子图的纵轴范围不一样（一个 50–65%，一个 50–100%），"
  "并排放着容易看串；表 3 一共就四个数，单独占一张表，不如并进正文一句话说完。")
p("人工评估少了一样关键东西：三个标注者之间打得像不像（标注者间一致性，比如 Fleiss' κ）。只报平均分，"
  "读者没法判断这三个人的打分是不是碰巧凑齐的。按 ACL 的惯例这是要报的，审稿人大概率会问。")
p("结论只挑好听的说。表 2 里 RUPTA 在 PersonalReddit 数据集上的准确率只有 35.75%，原始数据是 58.45%，掉得很厉害，"
  "跟 DB-bio 上的漂亮故事完全是两回事。正文解释过原因（这个数据集里敏感信息藏得深，更难处理），"
  "但结论一段对这事只字不提。结论应该跟 Limitations 呼应，把丑话也带上，不然前后叙事就断了一截。")
p("附录的编号顺序跟正文引用的先后对不上：第 3 节就引用了附录 G.2（提示词），而附录 A（算力分析）到 5.4 节才被提到；"
  "另外“扩展相关工作”塞在“实现细节”附录 G 的下面，归类有点怪。按正文引用顺序重排一遍会更顺。")
p("相关工作那节本身写得规范：两段分别讲传统文本匿名化和 LLM 时代的匿名化，每段结尾都点了前人缺什么。"
  "要是最后再补一小段（或一张小表）说清“跟这些方法比，我们新在哪”，读者能更快抓住重点，也自然过渡到方法章。")

h1("五、总体印象")
p("这篇论文结构规矩、材料扎实、可复现，Limitations 也敢写，写作上算是上乘的顶会论文。"
  "毛病几乎全在“最后一遍没检查干净”上：错别字、摘要没数字、符号没表、图题不全、人工评估没报一致性、结论避重就轻。"
  "这些都不涉及研究本身的好坏，纯粹是打磨的功夫没下够——但恰恰是这些地方决定了读者（和审稿人）对论文的第一印象。")
p("对我自己写论文的直接提醒是：交稿前找个人帮着通读，专抓错别字和专有名词；摘要里必须放数字；"
  "“第一个”这种话要么不说，要说就把范围钉死；符号多了就画张表；图要假设读者不看正文也能看懂；"
  "找人打分就得报告打分的人之间像不像；结论里把不利的结果也认了。论文是写给人看的，"
  "替读者省力、对读者诚实，比什么修辞都重要。")

out_dir = "/mnt/d/project/iot-agent-refactored/学术道德与写作-分论"
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "阅读报告-RUPTA-ACL2025-写作规范评析.pdf")
doc = SimpleDocTemplate(out, pagesize=A4,
                        leftMargin=2.3 * cm, rightMargin=2.3 * cm,
                        topMargin=2.2 * cm, bottomMargin=2.2 * cm,
                        title="阅读报告：RUPTA (ACL 2025) 写作规范评析",
                        author="yyp")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("saved:", out)
