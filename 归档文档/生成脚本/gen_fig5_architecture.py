# -*- coding: utf-8 -*-
"""系统架构图（Design 章 A 小节配图）：本地优先代理三段出站管线 + 云端 + 回传执行。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager

# 注册中文字体（ttc 首个 face 为 JP，family 名与其一致）
for fp in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
           "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]:
    try:
        font_manager.fontManager.addfont(fp)
    except Exception:
        pass
plt.rcParams["font.family"] = ["Noto Sans CJK JP"]

fig, ax = plt.subplots(figsize=(12.5, 7.2))
ax.set_xlim(0, 128); ax.set_ylim(0, 74); ax.axis("off")

C_LOCAL = "#e8f3ea"; C_LOCAL_E = "#4a8a5c"
C_STEP = "#f0f6ff"; C_STEP_E = "#4a6fa5"
C_CLOUD = "#f2f2f2"; C_CLOUD_E = "#8a8a8a"
C_EXEC = "#fdf3e7"; C_EXEC_E = "#c48a4a"

def box(x, y, w, h, fc, ec, text, size=10.5, bold=False, radius=1.6):
    b = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.35,rounding_size={radius}",
                       fc=fc, ec=ec, lw=1.4)
    ax.add_patch(b)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=size,
            fontweight="bold" if bold else "normal", linespacing=1.5)

def arrow(x1, y1, x2, y2, color="#444", style="-|>", lw=1.8, ls="-"):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=16,
                        color=color, lw=lw, linestyle=ls)
    ax.add_patch(a)

# ===== 家庭侧（出站，明文域）大框 =====
box(3, 40, 96, 30, C_LOCAL, C_LOCAL_E, "", radius=2.5)
ax.text(6.5, 65.8, "家庭侧 · 本地明文域", fontsize=12, fontweight="bold", color=C_LOCAL_E)

ax.text(6.5, 42.5, "环境注册表 E（15 台设备/实体/房间，永不出网）+ 用户指令原文",
        fontsize=9.5, color="#3a6a4a", style="italic")

box(8, 47, 20, 13, C_STEP, C_STEP_E, "① 实体定位前置\nE × 指令 → 候选集 T\n（规则，毫秒级）", 9.5)
box(31, 47, 20, 13, C_STEP, C_STEP_E, "② 词典注册\nE 全量实体 →\n检测词典 D（32 项）", 9.5)
box(54, 47, 21, 13, C_STEP, C_STEP_E, "③ 出站编码\nD 匹配 + 正则 +\n模型兜底 → @占位符@", 9.5)
box(78, 47, 18, 13, C_STEP, C_STEP_E, "④ 候选附注注入\nT → @token@ 纸条\n（幂等，零明文）", 9.5)
for x1, x2 in [(28, 31), (51, 54), (75, 78)]:
    arrow(x1, 53.5, x2, 53.5, C_STEP_E)

# 用户输入
arrow(4, 58.5, 8, 55.5, "#2a2a2a")
ax.text(3.0, 60.3, "用户指令\n「把加湿器关掉」", fontsize=9, color="#2a2a2a", ha="left")

# ===== 出网（垂直短箭头，标注水平放右侧）=====
arrow(87, 47, 87, 35.5, "#b03a3a", lw=2.4)
ax.text(89.2, 40.8, "出网：全代号 + 附注（无一处真名）", fontsize=9.5, color="#b03a3a",
        fontweight="bold", ha="left")

# ===== 云端（移至出站域正下方）=====
box(62, 20, 42, 15, C_CLOUD, C_CLOUD_E,
    "云端 LLM（诚实但好奇）\n任务理解 · 实体筛选 · 工具规划\n只见 @switch@ 等代号", 9.5)
ax.text(107, 35.6, "外部信道（受控）", fontsize=8.5, color="#777", ha="center")

# ===== 回传（云端左侧短斜虚线到执行域）=====
arrow(66, 24.5, 52, 17.5, "#8a6d3b", lw=2.0, ls="--")
ax.text(55.5, 22.0, "回传：占位符工具调用", fontsize=9.5, color="#8a6d3b", ha="center")

# ===== 家庭侧（执行）大框 =====
box(3, 2, 96, 16, C_EXEC, C_EXEC_E, "", radius=2.5)
ax.text(6.5, 15.2, "家庭侧 · 回传执行", fontsize=12, fontweight="bold", color=C_EXEC_E)
box(8, 4.5, 22, 8, "white", C_EXEC_E, "⑤ 解码\n@switch@ → 真名", 9.5)
box(33, 4.5, 22, 8, "white", C_EXEC_E, "⑥ 工具执行\n设备状态变更", 9.5)
box(58, 4.5, 36, 8, "white", C_EXEC_E, "⑦ 判卷与审计：终态断言 TSR ｜ 出网计数 EPR", 9.5)
arrow(30, 8.5, 33, 8.5, C_EXEC_E); arrow(55, 8.5, 58, 8.5, C_EXEC_E)

# 口径隔离说明（底部水平注释，替代斜穿线）
ax.text(3.2, 0.8, "注：任务金标（判卷答案与敏感 span 标注）仅被 ⑦ 审计器读取；组件 ①/② 的输入为环境注册表与指令原文，与金标无涉。",
        fontsize=8.8, color="#777", ha="left")

fig.tight_layout()
out = "/mnt/d/project/iot-agent-refactored/归档文档/论文实验-本地优先代理-2026-11/figures/fig5_architecture.png"
fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
print("已生成:", out)
