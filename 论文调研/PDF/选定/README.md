# 选定论文速查（小论文《本地优先代理》写作参考集，2026-12-08 定）

> 文件名格式：`论文名（用途标记）.pdf`。用途分三档：**主仿写**（写作范本，逐节对照）/ **候选记录**（顶会筛选的落选者，答辩被问"为什么不用 X"时引用）/ **对照系**（论文正文 §7 相关工作与最近邻划界的对象）。

## 一、主仿写

| 文件 | 论文 | 会议 | 用途 |
|---|---|---|---|
| `CaMeL（主仿写论文-EuroS&P2025-逐节仿写范本）.pdf` | Defeating Prompt Injections by Design (CaMeL) | **IEEE EuroS&P 2025**（arXiv:2503.18813，Google DeepMind/ETH） | 写作范本：威胁模型→形式化安全博弈→受信组件分解→utility/security 分离评估→侧信道主动披露→"问题解决了吗？没有"式结论，v5 逐节仿此骨架 |

## 二、候选记录（顶会筛选落选者）

| 文件 | 论文 | 会议 | 落选理由 |
|---|---|---|---|
| `TAPAssure（备选候选-实为SmartSP2025workshop非正会-场景对标未选）.pdf` | TAPAssure: Safe Automation in Smart Homes with LLMs and Formal Verification | EAI SmartSP 2025（IEEE S&P workshop 系）+ Springer 安全卷 | 场景最贴近（smart home+LLM）但主题是安全性验证非隐私；且 workshop 非正会（12-08 更正：此前误记 CCS 2025） |
| `Privacy_in_Action（仅引用-EMNLP2025-Findings非正会）.pdf` | Privacy in Action: Towards Realistic Privacy Mitigation and Evaluation for LLM-Powered Agents | EMNLP 2025 **Findings**（Microsoft） | 隐私方向最贴近但是 Findings 非正会，且是评测缓解框架不是防护系统；仅作文献引用 |

## 三、对照系（论文 §7 相关工作与机制级划界对象）

| 文件 | 论文 | 出处 | 在论文中的角色 |
|---|---|---|---|
| `SurrogateShield（对照-检测替换范式基线代表）.pdf` | SurrogateShield | arXiv:2606.29567 | "检测—替换"范式代表（正则→NER→LLM 三级级联+类型一致替代值）；§6.3 说明其效用口径（文本相似度）与本工作（设备终态判卷）不可换算 |
| `MemPrivacy（对照-类型占位符记忆管理）.pdf` | MemPrivacy | arXiv:2605.09530 | 类型感知占位符+边缘-云记忆管理，与本文占位符机制同源对照 |
| `Minim（最近邻划界-敏感度必要度裁剪）.pdf` | Minim | arXiv:2606.13949 | 最近邻划界之一：其动作接地依赖可见性裁剪，而裁剪正是 grounding 失效来源；本文组件 A 在裁剪后回补定位 |
| `PlanTwin（最近邻划界-环境投影与工具白名单）.pdf` | PlanTwin | arXiv:2603.18377 | 最近邻划界之一：其白名单是工具能力白名单（动作流），与本文检测词典（值流）不同层面 |

## 备注

- 原始调研库（40 篇）仍在 `论文调研/PDF/`；本目录是"写作直接相关"的精选子集，PDF 与库内版本相同，仅重命名标记用途。
- CaMeL 的精读拆解与仿写对照见 `归档文档/组会汇报/组会汇报-2026-12-08.html` 第二节；机制级划界的正文表述见小论文 v5 §7。
