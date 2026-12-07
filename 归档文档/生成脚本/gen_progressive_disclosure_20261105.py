# -*- coding: utf-8 -*-
"""按需提高信息披露度：机制设计 + 例子详解 -> Word"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

def set_cjk(run, font='宋体'):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font)

def h1(text):
    p = doc.add_heading(level=1)
    r = p.add_run(text); r.font.size = Pt(15); r.font.bold = True
    r.font.color.rgb = RGBColor(0x1F, 0x3B, 0x73); set_cjk(r, '黑体')

def h2(text):
    p = doc.add_heading(level=2)
    r = p.add_run(text); r.font.size = Pt(12.5); r.font.bold = True
    r.font.color.rgb = RGBColor(0x2E, 0x54, 0x95); set_cjk(r, '黑体')

def para(text, bold=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text); r.font.size = Pt(size); r.font.bold = bold; set_cjk(r)
    return p

def bullet(text, style_name='List Bullet'):
    p = doc.add_paragraph(style=style_name)
    r = p.add_run(text); r.font.size = Pt(11); set_cjk(r)
    return p

def mono(text):
    """等宽示意框"""
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = 'Consolas'; r.font.size = Pt(9.5)
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    p.paragraph_format.left_indent = Pt(18)
    return p

def box(text):
    p = doc.add_paragraph()
    r1 = p.add_run('👉 打个比方：')
    r1.font.bold = True; r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(0xB0, 0x50, 0x10); set_cjk(r1)
    r2 = p.add_run(text); r2.font.size = Pt(11); set_cjk(r2)
    return p

def make_table(headers, rows, font_size=9.5):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Table Grid'
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]; c.text = ''
        r = c.paragraphs[0].add_run(h)
        r.font.bold = True; r.font.size = Pt(font_size); set_cjk(r, '黑体')
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.rows[i + 1].cells[j]; c.text = ''
            r = c.paragraphs[0].add_run(v)
            r.font.size = Pt(font_size); set_cjk(r)
    return t

# ============ 标题 ============
title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run('按需提高信息披露度：具体机制与完整例子')
r.font.size = Pt(17); r.font.bold = True; set_cjk(r, '黑体')
sub = doc.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run('整理日期：2026-11-05 ｜ 对应论文②（失败感知的渐进披露）｜ 通俗版机制设计')
r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66); set_cjk(r)

# ============ 一、为什么 ============
h1('一、为什么「按需披露」能救成功率')
para('先把病因说清：现在的做法（C3 语义占位符）是无差别替换——把「主卧的加湿器」换成「房间A的设备A-3」。实验发现失败主因不是「代号难懂」，而是「云端缺信息」：家里有两个加湿器时，云端不知道该关哪个，只能反问或乱猜，一乱猜就 404 死循环。而「关加湿器」这个动作真正需要的信息其实非常少——知道「有个加湿器要关」就够下规划了，房间名、设备昵称都是多余的。')
box('现在的方案像「所有问题一律只给一句话」，不管问题难易；按需披露像「先给最少的必要信息，对方追问什么就精确补什么」——跟房产中介先说两居室、被追问再说预算，一个道理。')
para('核心公式：成功率 = 云端拿到的信息 ≥ 任务实际需要的信息；泄漏量 = 给出去的超出需要的那部分。静态替换两头都错——要么给多了（泄漏），要么给少了（失败）。按需披露就是让「给出去的」动态贴着「需要的」走。', bold=True)

# ============ 二、四档披露 ============
h1('二、披露档位怎么定：四级旋钮')
make_table(
    ['档位', '云端看到的指令', '泄漏了什么', '什么时候够用'],
    [
        ['L0 全占位（现在的 C3）', '「关闭 LOC_07 的 DEV_12」', '几乎为零', '基本永远不够（两个代号无任何消歧线索）'],
        ['L1 类型级', '「关闭加湿器」', '家里有一台加湿器（设备类型）', '家里该类型设备唯一时——大多数任务在这档就能成'],
        ['L2 类型+关系', '「关闭主卧的加湿器」', '房间用途 + 房间里有加湿器', '同类型设备多台、需房间区分时'],
        ['L3 最小充分（含绑定）', '「关闭设备 #3（加湿器，主卧）」+ 操作绑定句柄', '设备实例级标识（假名句柄，非真实 entity_id）', '云端需要精确指定某台设备下发参数时'],
    ],
)
para('两个关键设计点：', bold=True)
bullet('升档只补「这一档新增的维度」，之前给过的信息不重复计费；')
bullet('L3 也不给真实 entity_id——给本地可逆映射的假名句柄（如 DEV-3），真实绑定始终留在本地。这样即使升到顶，泄漏的也只是「有 3 台设备、第 3 台是主卧加湿器」这个事实，而不是可直接攻击的设备标识。')

# ============ 三、怎么按需 ============
h1('三、「按需」怎么实现：三个环节')

h2('环节 1：出发前——本地先算「这题大概要多少信息」（初始档位）')
para('本地有一个轻量槽位分析器（规则 + 小模型即可，不出网），解析指令抽出四个槽位：动作（关/开/查/设定）、设备类型、房间/指称、数值。然后查本地设备表做「歧义检查」：')
mono('指令：关掉主卧的加湿器\n抽出：动作=关闭, 类型=加湿器, 房间=主卧\n本地查表：家中加湿器 2 台 → 指令自带房间限定 → 判定 L2 起步\n对照：指令「关掉加湿器」且家中仅 1 台 → 判定 L1 起步')
para('原则：起步档取「本地能预判的最小可能档」，宁低不高——反正升档的代价只是多一轮，而起步给多的代价是白白泄漏。')

h2('环节 2：执行中——怎么发现「信息不够了」（三类失败信号）')
make_table(
    ['信号', '云端表现', '本地识别方式', '可信度'],
    [
        ['① 显式反问', '回答里出现「请告诉我…是哪个」「请澄清」', '对云端回复做意图分类（小模型/模板）', '最高（云端亲口说缺信息）'],
        ['② 空转无动作', '超时（如 20s）没有发出任何工具调用', '轮次计时器 + 工具调用计数', '中（也可能只是慢）'],
        ['③ 查询死循环', '反复用错误/猜测的实体名查询 → 404 → 再猜', '连续 N 次同参数或同模式的 404 检测', '高（猜名 = 典型缺实例信息）'],
    ],
)
para('我们实验数据里三类信号都有现成样本：反问型失败「1 轮 7~12 秒快速死亡」；404 死循环型（终验单元里云端抄说明书示例名查了 9 轮）；空转型（136 轮 385 秒）。信号分类器本身的开销接近零——都是本地对已有回包做判断，不新增出站。')

h2('环节 3：升档与记账——补什么、记什么、何时停')
bullet('补什么：按缺失维度精确补，不整句重发。反问「哪个加湿器」→ 只升关系维度（补房间）；404 猜名 → 只升实例维度（补绑定句柄）。重发的指令由本地按新档位重新渲染，云端看到的是一条自洽的新指令，不是打补丁的旧指令。')
bullet('记什么（隐私账本）：每次升档记录「新增披露的维度 + 涉及实体 + 时间戳」。账本是「累积泄漏」指标的原始数据——任务结束时账本总额就是这次任务的真实隐私代价。')
bullet('何时停：两个保险丝——档位保险丝（最多升到 L3，到顶仍失败就转人工/本地兜底）；预算保险丝（累积披露达到预设上限强制收敛，防止恶意诱导把信息一层层骗光，衔接降级攻击的防御）。')

# ============ 四、完整例子 ============
h1('四、完整例子：一个任务从头走到尾')
para('场景：家里有 2 台加湿器——主卧一台（真实 ID: switch.h0_humidifier，昵称「小雾」）、客厅一台。用户对管家说：')
mono('用户：「主卧太干了，把加湿器关小点」   ← 注意：这句话本身没说"主卧的加湿器"，\n                                           但"主卧太干"暗示了位置')

h2('第 0 步：本地槽位分析，定起步档')
mono('解析：动作=设定/关闭, 类型=加湿器, 线索="主卧"(语境暗示), 数值=调低\n歧义检查：加湿器×2 → 有语境线索 → L2 起步（类型+关系）\n渲染出站：「调低 LOC_A 的加湿器档位」→「调低主卧的加湿器档位」')

h2('第 1 轮：云端规划，L2 信息不够（缺实例）')
para('云端知道要关「主卧的加湿器」，下发工具调用时需要指定设备。它按经验猜了个名字去查——404。再猜——又 404。本地检测到信号③（连续 2 次 404 猜名），判定缺「实例维度」。')
mono('升档：L2 → L3（只补实例维度）\n重渲染：「调低主卧加湿器(DEV-3)档位」  ← DEV-3 是本地假名句柄\n账本记录：[+实例: 加湿器×1(主卧)]')

h2('第 2 轮：云端拿到句柄，规划成功')
para('云端下发「set_device(DEV-3, mode=low)」，本地中间件把 DEV-3 逆映射为 switch.h0_humidifier，真实执行。设备状态改变，判卷器查终态：加湿器档位确实调低 → TSR=True。')
mono('任务完成。总账本：类型(加湿器)+关系(主卧)+实例(DEV-3)\n泄漏对照：静态 C3 把全部信息一次性全给（含客厅设备清单、昵称、真实ID）；\n          按需披露从头到尾没让云端看到客厅那台、昵称「小雾」、真实 entity_id。')

h2('对照例子：同样的任务，家庭不同，档位自动不同')
make_table(
    ['', '家庭 A：只有 1 台加湿器', '家庭 B：3 个房间都有加湿器'],
    [
        ['指令', '「把加湿器关小点」（没提房间）', '「把加湿器关小点」（没提房间）'],
        ['起步档', 'L1（类型唯一，无歧义）', 'L1（先按最少的给）'],
        ['云端反应', '1 台设备无歧义，直接规划成功', '反问：「哪个房间的加湿器？」→ 信号①'],
        ['本地动作', '无需升档', '升 L2；但语境里没有位置线索 → 反问用户「哪个房间？」（这个问题转给真人，不算泄漏）'],
        ['最终档位/轮数', 'L1 / 1 轮', 'L2 / 2 轮 + 1 次用户澄清'],
        ['泄漏量', '只有「家里有加湿器」1 个事实', '「有加湿器」+「3 个房间分布」2 个事实'],
    ],
)
para('这张对照表就是论文的核心卖点：同样的机制，信息需求不同时自动给不同的量——需求少的家庭少泄漏，需求多的家庭多花一轮但任务照样完成，而静态替换两种情况都给全量。', bold=True)

# ============ 五、与静态对比 ============
h1('五、预期效果与验证实验')
make_table(
    ['配置', '预期 TSR', '预期单任务泄漏事实数', '预期轮数'],
    [
        ['C3 静态全替换（现状）', '5%', '全量（≈家中设备清单）', '多（失败后空转 8+ 轮）'],
        ['L1 固定档', '中（无歧义任务全成，有歧义全败）', '最少', '少'],
        ['按需渐进（本研究）', '目标 ≥50%', '仅必要事实（账本计量）', '成功任务 2~3 轮'],
    ],
)
para('验证实验三件套：', bold=True)
bullet('静态扫描：4 档 × 80 单元全跑，画「披露档位–成功率/泄漏量」曲线，证明档位与效用单调相关（论文主图）；')
bullet('渐进 vs 固定：同样平均披露量下，渐进策略的成功率显著高于任一固定档（配对 bootstrap 检验）；')
bullet('信号消融：三类失败信号逐个关掉/换随机升级，证明「反问信号」贡献最大——把失败症状变成控制信号正是本文区别于静态权衡工作的核心。')

# ============ 六、风险 ============
h1('六、风险与开放问题（提前想好，审稿人必问）')
bullet('反问可被滥用：恶意云端故意反问骗升档？→ 预算保险丝 + 「同维度只补一次」规则 + 账本跨会话累计；这条直接衔接降级攻击/诱导披露的研究线。')
bullet('升档重发会不会让云端拼接新旧指令看出更多信息？→ 重发是重新渲染的完整指令，云端只见最新版；但「档位变化本身」是元数据泄漏（时序方向 α 已覆盖），论文里要诚实讨论。')
bullet('槽位分析器错了怎么办？→ 起步档判低只损失一轮；判高的场景（罕见指令）设「降档复查」，失败信号同样能触发。')

out = '/mnt/d/project/iot-agent-refactored/temp/按需信息披露机制与例子-2026-11-05.docx'
doc.save(out)
print('saved:', out)
