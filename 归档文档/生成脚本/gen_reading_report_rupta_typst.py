# -*- coding: utf-8 -*-
"""用 typst 生成阅读报告 PDF（中文 justify 需要字距补偿，reportlab 做不到）"""
import os
import typst

def esc(t):
    for c in "\\#_$*%<>@^~`[]'\"":
        t = t.replace(c, "\\" + c)
    return t

TITLE = ("从写作规范角度看《Robust Utility-Preserving Text Anonymization "
         "Based on Large Language Models》")

Q1 = ("Yang, Tianyu, Xiaodan Zhu, and Iryna Gurevych. 2025. Robust Utility-Preserving Text "
      "Anonymization Based on Large Language Models. In Proceedings of the 63rd Annual Meeting of the "
      "Association for Computational Linguistics (Volume 1: Long Papers), pages 26041–26059, "
      "Bangkok, Thailand. Association for Computational Linguistics.（ACL Anthology 编号 "
      "2025.acl-long.1404；预印本 arXiv:2407.11770）")

H = []   # (kind, text)
def h1(t): H.append(("h1", t))
def p(t):  H.append(("p", t))
def q(t):  H.append(("q", t))

h1("一、选题说明"); q(Q1)
p("这篇文章发表在 ACL 2025 主会，走的是正经的双盲评审，符合“经同行评议、正式发表”的要求。"
  "另外它的主题——做文本匿名化的时候怎么在隐私和可用性之间取舍，跟我自己的研究方向直接相关，内容我读得比较透。"
  "因此选定这篇论文作为本次写作规范评析的对象。")

h1("二、论文做了什么")
p("这篇论文处理一个两头堵的问题：大模型记性好、会推理，能把匿名化过的文本里的个人信息猜出来；"
  "可为了防它抹得太狠，文本对下游任务（比如职业分类）又没用了。作者让三个大模型组件配合干活："
  "一个试攻击，看能不能推出个人信息，推出来就反馈哪里漏了；一个看匿名后的文本还能不能支撑原来的分类任务；"
  "最后一个拿着两边的反馈反复改写文本，先把隐私做达标，再往回补可用性。他们还把这套能力蒸馏到小模型上（省钱的考虑），"
  "并用 DBpedia 名人传记做了一个带职业标签的新数据集 DB-bio。结果：跟最强的基线 AF 比，"
  "攻击成功率差不多（52.67% 对 52.91%），下游任务保得好不少（F1 约 95.9 对 91.8）。下面重点谈写作。")

h1("三、写得好的地方")
p("结构上没毛病：摘要、引言、相关工作、方法、实验、结论一样不少，ACL 强制要求的 Limitations（局限性）"
  "和 Ethics Statement（伦理声明）也都有；算力账、提示词原文、数据集统计全放进附录，正文读起来不累，"
  "想复查又有据可查。这个“正文讲故事、附录放证据”的分法值得照着学。")
p("最欣赏图 1 的写法：把一段网球运动员传记的原文、基线方法匿名后的版本、他们的版本三段并排摆着，"
  "一眼就能看出基线连“这人是个网球运动员”这种分类正要用的信息也抹掉了，而他们的方法留住了。"
  "先让读者看到问题疼在哪，再讲方法怎么解，接受起来顺得多。引言的走法也清楚：从 GDPR 这些法律背景一步步缩到"
  "“没人认真评下游效用”这个空当上，末尾三条贡献，不多不少。")
p("方法部分有公式、框架图、伪代码，三样对着看，模块之间谁给谁传什么大致能看明白，不是纯靠提示词的玄学。"
  "实验表格做得很规矩：最好的结果加粗、次优下划线、指标标了箭头、跟基线的比较做了 t 检验；"
  "基线既有微软 Azure 这种工业方案，也有 AF、IncogniText 这些学术前沿，还换了四个骨干模型各跑一遍。"
  "代码和数据集都开源，提示词全文贴在附录，又找了三个不是作者的人给一百个样本打分，比只报自动指标扎实。"
  "Limitations 把四条短处（算力贵、数据面窄、假设对手不变强、没有形式化保证）一条条摆出来，敢说透。")

h1("四、写得有毛病的地方，以及怎么改")
p("最扎眼的是低级错误。一篇正式发表的顶会论文，随手就能找到四处：第 2 页写着 “deploying an simulated "
  "adversarial LLM”，an 应该是 a；第 8 页 “We due this to...”，due 应该是 attribute；第 7 页把人家的方法名 "
  "IncogniText 拼成了 IncognitText，跟自己表格里的拼法都对不上；摘要说代码“将会公开”，可论文见刊时仓库早就开了，"
  "应该用现在时，而且 GitHub 的大小写也写错了。这些错不影响科学内容，但读者看到难免犯嘀咕："
  "连这个都没校对，别的细节还靠得住吗？改法不复杂——投稿前找个没参与写作的人通读一遍，专有名词全程统一。")
p("摘要里没有一个数字。“outperforms existing baselines”——超了多少？这篇论文最硬的卖点就是"
  "“攻击防得差不多的情况下，效用少丢四个点”，这样的数字放进摘要不亏。摘要里给一两个关键数，说服力强，"
  "别人引用转述时也不容易走样。")
p("贡献第一条说这是“第一个在 LLM 场景下全面研究匿名化与效用”的工作，这话说过头了：他们自己引的相关工作里，"
  "IncogniText 就带了早停机制来保效用，AF 那篇也讨论过效用。要么改成“最早的一批”，"
  "要么把“第一个”的范围收窄到真正站得住的地方（比如“第一个把字典序优化用在 LLM 匿名化上”）。"
  "首创声明写得越宽，越容易被审稿人抓住反驳。")
p("符号太密。方法部分一口气用了十几个符号：文本 x_t、隐私分 p_t、效用分 u_t，还有六个提示词变体 I_p、I_pa、I_u、I_r、"
  "I_me、I_ur。这六个 I 只在图 2 的图注里定义过一次，读到后面早忘了，得翻回去查。加一张符号表能解决大半问题。"
  "另外图 2 里优化器叫 “L-Optimizer”，正文从头到尾叫 “lexicographic optimizer”，从来没正式介绍过前面那个叫法，"
  "图文对不上，读者得自己在脑子里做一次对应。")
p("图表有几处不照顾读者：图 4 的图题没说横轴是什么，不看正文根本不知道画的是什么；图 1 靠红蓝颜色区分敏感信息和"
  "任务关键信息，黑白打印出来或者色弱的读者就分不清了，加个下划线之类的第二重标记就解决；图 5 两个子图的纵轴范围不一样"
  "（一个 50–65%，一个 50–100%），并排放着容易看串；表 3 一共就四个数，单独占一张表，不如并进正文一句话说完。")
p("人工评估少了一样关键东西：三个标注者之间打得像不像（标注者间一致性，比如 Fleiss' κ）。只报平均分，"
  "读者没法判断这三个人的打分是不是碰巧凑齐的。按 ACL 的惯例这是要报的，审稿人大概率会问。"
  "顺带一提，标注者是谁、怎么培训、分歧怎么裁决，文中也都没交代。")
p("结论只挑好听的说。表 2 里 RUPTA 在 PersonalReddit 数据集上的准确率只有 35.75%，原始数据是 58.45%，"
  "掉得很厉害，跟 DB-bio 上的漂亮故事完全是两回事。正文解释过原因（这个数据集里敏感信息藏得深，更难处理），"
  "但结论一段对这事只字不提。结论应该跟 Limitations 呼应，把丑话也带上，不然前后叙事就断了一截。")
p("附录的编号顺序跟正文引用的先后对不上：第 3 节就引用了附录 G.2（提示词），而附录 A（算力分析）到 5.4 节才被提到，"
  "读者按字母翻附录时先后是乱的。另外“扩展相关工作”塞在“实现细节”附录 G 的下面，归类有点怪，"
  "按正文引用顺序重排、相关工作独立成附录会更顺。")
p("相关工作那节本身写得规范：两段分别讲传统文本匿名化和 LLM 时代的匿名化，每段结尾都点了前人缺什么。"
  "要是最后再补一小段（或一张小表）说清“跟这些方法比，我们新在哪”，读者能更快抓住重点，也自然过渡到方法章。")

h1("五、总体印象")
p("总的来说，这篇论文结构规矩、材料扎实、可复现，Limitations 也敢写，写作上算得上乘。"
  "毛病几乎全在“最后一遍没检查干净”上：错别字、摘要没数字、符号没表、图题不全、人工评估没报一致性、"
  "结论避重就轻——这些不涉及研究本身的好坏，纯粹是打磨的功夫没下够，但恰恰决定了读者和审稿人的第一印象。"
  "给我的提醒是：交稿前找人通读，专抓错别字和专有名词；摘要里必须放数字；“第一个”这种话要么不说，"
  "要说就把范围钉死；符号多了就列表；图要假设读者不看正文也能看懂；结论里把不利的结果也认了。"
  "论文是写给人看的，替读者省力、对读者诚实，比什么修辞都重要。")

# ---- 生成 typst 源 ----
L = []
L.append('#set page(paper: "a4", margin: (top: 2.2cm, bottom: 2.2cm, x: 2.3cm),')
L.append('  footer: context align(center, text(size: 9pt)[第 #counter(page).display() 页]))')
L.append('#set text(font: ("Microsoft YaHei", "Noto Sans CJK SC"), size: 10.5pt, lang: "zh")')
L.append('#set par(justify: true, leading: 7.5pt, spacing: 1em)')
L.append('#set heading(numbering: none)')
L.append('#show heading: set block(above: 1em, below: 1em)')
L.append('#show heading: set text(size: 13pt, weight: 700, fill: rgb("#1a1a1a"))')
L.append('#align(center)[#text(size: 15.5pt, weight: 700)[' + esc(TITLE) + ']]')
L.append('#v(6pt)')
for kind, t in H:
    if kind == "h1":
        L.append('= ' + esc(t))
    elif kind == "p":
        L.append('#par(first-line-indent: (amount: 21pt, all: true))[' + esc(t) + ']')
    else:
        L.append(esc(t) + '\n')
typ_src = '\n'.join(L)

src_path = "/tmp/report_rupta.typ"
open(src_path, "w").write(typ_src)

out_dir = "/mnt/d/project/iot-agent-refactored/学术道德与写作-分论"
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "颜宇鹏 2026E8008682009.pdf")
typst.compile(src_path, output=out_path, font_paths=["/mnt/c/Windows/Fonts"])
print("saved:", out_path)
