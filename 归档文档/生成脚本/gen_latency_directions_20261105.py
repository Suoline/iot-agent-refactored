# -*- coding: utf-8 -*-
"""云端耗时归因 + 安全研究方向（通俗版）Word"""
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

def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text); r.font.size = Pt(11); set_cjk(r)
    return p

def box(text):
    p = doc.add_paragraph()
    r1 = p.add_run('👉 打个比方：')
    r1.font.bold = True; r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(0xB0, 0x50, 0x10); set_cjk(r1)
    r2 = p.add_run(text); r2.font.size = Pt(11); set_cjk(r2)
    return p

def make_table(headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Table Grid'
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]; c.text = ''
        r = c.paragraphs[0].add_run(h)
        r.font.bold = True; r.font.size = Pt(9.5); set_cjk(r, '黑体')
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.rows[i + 1].cells[j]; c.text = ''
            r = c.paragraphs[0].add_run(v)
            r.font.size = Pt(9.5); set_cjk(r)
    return t

# ============ 标题 ============
title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run('云端耗时为什么最长？——归因分析与安全研究方向')
r.font.size = Pt(17); r.font.bold = True; set_cjk(r, '黑体')
sub = doc.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run('整理日期：2026-11-05 ｜ 数据来源：阶段耗时埋点（80 单元冻结数据 + 2026-11-03 云端终验）｜ 通俗版')
r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66); set_cjk(r)

# ============ 一、现象 ============
h1('一、现象：时间几乎全耗在云端')
para('上次给实验各阶段装了「秒表」（耗时埋点），统计结果很扎眼：一个典型任务总共 263.9 秒，其中本地处理只花了不到 0.03 秒——剩下的时间全在等云端大模型「思考」。')
box('整个过程就像打电话请教一位远程顾问：你这边说话、转接、记录几乎不花时间，但你一半以上的时间都在「等对方想」。慢的不是路，是顾问的大脑。')

# ============ 二、归因 ============
h1('二、为什么慢？三个层层叠加的原因')
make_table(
    ['原因', '数据证据', '通俗解释'],
    [
        ['① 模型推理本身慢（大头，约 76%）', '6 次云端往返分别 12.7/35.4/43.0/68.8/16.0/24.4 秒；9 轮只产出 1147 个字，却等了约 200 秒', '顾问「想」得久、说得少——时间花在思考上，不在传输上'],
        ['② 隐私保护让云端依赖翻倍（约 56%）', '隐私检查（敏感词检测+映射）本身也是云端 LLM，9 次共 148.6 秒', '每句话出门前还得先请「另一位顾问」审一遍改一遍——两位顾问都要等'],
        ['③ 失败任务「原地空转」（放大器）', '最惨单元：136 个回合 / 385 秒 / 10 万 token 全白费；回合数≥15 的任务 78% 是失败的', '顾问反复打电话确认同一件事，聊了 136 个回合也没把事办成——越失败越慢，越慢越烧钱'],
    ],
)
para('还有一个技术细节：老配置 C1/C2 的隐私检查是「逐条」发云端查（每条 2~20 秒），新配置 C3 改成「批量一次查+结果缓存」后，隐私检查耗时占比从 38% 压到了 23%——说明隐私层延迟是可以优化的工程问题。')
para('但这次统计真正的价值不是「优化性能」，而是发现了下面这件事——', bold=True)

# ============ 三、转折 ============
h1('三、关键转折：在这套系统里，「慢」本身就是安全问题')
para('常规思路里延迟只是性能问题（用户体验差）。但我们盯着数据多问了一层：这些时间信息、回合信息，云端全都看得见——它能从中推断出什么？以及，这套「为了隐私而变慢」的机制，能不能被攻击者反过来利用？')
box('安全研究的好嗅觉就是：把「性能数据」翻过来看背面。我们涂黑了信的内容，但写信的节奏、涂改的次数、每段想多久——对方照样看得一清二楚。')

# ============ 四、三个方向 ============
h1('四、由此挖出的三个安全研究方向')

h2('方向 α【最快出成果，2~4 周】：内容涂干净了，「时间形状」还在泄密')
para('核心想法：就算所有敏感词都换成了代号，云端仍能从「节奏」里猜出你在干嘛——几个回合、每回合多慢、每次多少字、隐私检查调了几次。把这些数字拼起来，足以推断出任务类型（查状态/控制设备/定时任务）、家里有什么设备、甚至这次任务成没成功。', bold=True)
box('就像电话窃听听不清内容，但能数出：一天打了几通、每通几分钟、几点打的——照样能猜出你在跟谁谈什么。')
para('为什么说数据现成：80 个测试任务的耗时记录本身就是「攻击数据集」——扮演云端攻击者，只看时间数字，训练一个分类器去猜任务类型，看能猜多准。所有实验离线就能跑，2~4 周出核心表格。')
para('防御侧再补一刀：把回合数「凑整」、往节奏里掺假请求（加点噪音），测「多花多少延迟」能换「泄漏下降多少」——一张延迟换隐私的权衡曲线，故事就完整了。')

h2('方向 β【网安味最正，1.5~2 个月】：把隐私服务拖慢，让防线自己退位')
para('核心想法：系统里埋着一个真实的隐患——隐私检查如果超时（比如 100 秒没响应），会自动「降级」成简单规则检查，而简单规则的召回率只有 49%。攻击者根本不用破译任何代号，只要故意把网络拖慢（恶意 WiFi、抢占带宽），或者塞进大量内容让隐私检查变慢，一旦超时降级，明文就大摇大摆出门了。', bold=True)
box('就像安检通道一堵车就改成「不查直接放行」——那堵车本身就成了武器：恐怖分子不用带炸弹，带一群人去排队就行。')
para('要做的实验：①人为注入网络延迟，证明存在某个超时阈值，让泄漏率从接近 0% 跳到 50% 以上；②构造「让隐私检查次数翻几倍」的恶意输入，测多久触发降级；③设计正确防御——超时时宁可中断任务也不能放松隐私（宁停不漏），并测这样损失多少任务成功率。')
para('卖点：这是经典的「资源压力型攻击」在 LLM Agent 隐私系统上的第一次登场（需查新确认），审稿人秒懂；而且我们系统里真的发生过一次超时降级事故——不是假设，是现实。')

h2('方向 γ【与已有「动作防火墙」合并，约 2 个月】：恶意环境让你「聊到破产」')
para('核心想法：Agent 跟云端的对话没有硬性「话费上限」（同一问题反复问、404 了反复重试，136 个回合没人拦）。恶意或被黑的设备只要故意返回模糊、残缺的响应，就能诱导 Agent 无限空转——用户的云端账单被放大十倍百倍。这叫经济型拒绝服务（EDoS）。', bold=True)
box('相当于你家某个坏掉的智能插座故意装聋，让管家跟收费顾问煲了 136 个回合的电话粥——账单归你付。')
para('防御思路：本地装一个「话费+权限」双门卫——除了已有的动作权限检查，再加回合数/token/时长三维预算，超限强制收口（要么要求用户澄清、要么换便宜方案重试）。在模拟器里注入恶意设备做攻防实验，零伦理风险。')

# ============ 五、总表 ============
h1('五、三个方向怎么选')
make_table(
    ['方向', '一句话', '工作量', '最大卖点'],
    [
        ['α 元数据泄漏', '时间节奏会泄密', '2~4 周（数据现成）', '把顺手做的耗时统计升格成「发现新泄漏信道」，最漂亮的废物利用'],
        ['β 降级攻击', '拖慢你就让你裸奔', '1.5~2 个月', '纯正网安故事（QoS/EDoS 攻击家族），且有真实事故佐证'],
        ['γ 话费防火墙', '防止聊到破产', '2 个月', '与已有「动作防火墙」方向合并成一篇「恶意环境双门卫」'],
    ],
)
para('推荐路径：先做 α（零新增设施、最快出表）；β 作为 α 的续集——α 证明「时间信息有泄漏价值」，β 证明「这个信道还能被主动武器化」，两篇串成「时间与资源维度的 LLM Agent 隐私」完整一条线，直接衔接毕业论文的抗推断章节。', bold=True)

out = '/mnt/d/project/iot-agent-refactored/temp/云端耗时归因与安全研究方向-通俗版-2026-11-05.docx'
doc.save(out)
print('saved:', out)
