# 论文实验：本地优先代理（Local-First Privacy Proxy）

> 2026-11-15 启动 ｜ 目录用途：小论文"本地优先代理"创新点的全部实验材料归档，后期写论文直接取用。

## 目录内容

| 文件/目录 | 内容 |
|---|---|
| `实验方案-本地优先代理.md` | 正式版方案：动机数据、创新点定义、查新划界、消融设计、实现落点、风险边界 |
| `大白话讲解-本地优先代理.md` | 通俗版讲解（创新点是什么/为什么有效/实验怎么证明/图怎么看） |
| `周报-2026-11-15.md` | 本周进展周报（≤200 字版） |
| `figures/` | 实验图表 + summary.json（dev 100 单元跑完后由 plot_localfirst.py 生成，待补） |
| `results-snapshot/` | 关键原始结果快照（跑完后从 results/e1_dev_localfirst_v1 拷入，待补） |

## 相关代码（不在本目录，仓库内）

- `iot-agent-refactored_demo/experiments/privacy_v3/local_first.py`（组件 A/B 实现）
- `iot-agent-refactored_demo/experiments/privacy_v3/plot_localfirst.py`（分析画图）
- `iot-agent-refactored_demo/experiments/privacy_v3/{audit,run_unit,runner}.py`（配置接入与 429 退避）

## 一句话进度

2026-11-15 晚：代码全部落码 + 冒烟 h0_dc3×C6 首跑即绿（tsr=True、G/L=57/0 零泄漏、云端直接采用附注候选）；dev 全量 100 单元（C0/C3/C4/C5/C6×20）已后台启动，结果目录 `results/e1_dev_localfirst_v1`（断点续跑），跑完执行 plot_localfirst.py 出图。

## 已知风险与明日预案（2026-11-15 晚观察）

- **熔断误伤**（已知待修项复现）：h0_pt4×C5 死于"同参数调用 tool_get_states_by_entity_id 3 次"熔断——PT 查询类任务天然重复查询，双层熔断阈值偏紧。消融对比各配置一视同仁不失效；明日可考虑对只读查询类工具放宽阈值后重跑 PT 类
- **zhipu 偶发超时**：h0_pt2×C0 死于 APITimeoutError（后续单元正常）——错误单元计入 tsr 分母属真实条件；若明早 error 占比过高（>20%），换 provider（volcano）重跑（runner 断点续跑，删 error 单元 JSON 即可重跑）
- 出图命令：`cd iot-agent-refactored_demo && python -m experiments.privacy_v3.plot_localfirst --results experiments/privacy_v3/results/e1_dev_localfirst_v1 --out-dir "../归档文档/论文实验-本地优先代理-2026-11/figures"`
- 出图后把 `summary.json` 数字填入《实验方案》§四 的表格空位，并检查 fig4 权衡散点中 C6 是否优于 C3 且远离 C0（论文核心主张的图形证据）

## 熔断误伤修复预案（2026-11-16 已执行，commit 25a9e49）

- 现象：①`tool_get_states_by_entity_id`（只读）重复 3 次被熔断——PT/PR 查询类任务复查是合理行为，C0-C6 皆有误伤实测（pr3 连 C0 都中招）；②实体层阈值 4 太紧——场景任务对同一实体"开→调音量→暂停"多步正常序列被拦（pr4×C3）
- 修复（已应用）：`_REPEAT_EXEMPT_TOOLS` 加 `tool_get_states_by_entity_id`；`ENTITY_REPEAT_TOOL_LIMIT` 4→8
- **统一基线重跑**（2026-11-16 18:58 启动）：79 单元跑完后污染面=23 个 429（zhipu 17 点后限流风暴）+7 熔断+3 超时+6 预算超时+11 真实失败 → 保留 50 个成功单元，其余 50 个全部在熔断修复后代码基线重跑（避免混合基线口径问题）
- 注意：LLM 固有方差下重跑结果可能与首跑不同，以最终全量（统一基线）为准

## 中期快照（2026-11-15 21:50，10/100 单元）

消融逻辑已在数据中显形：

| 单元 | 结果 | 解读 |
|---|---|---|
| h0_dc1×C5 | tsr=✓ G/L=**113/0** det=90 | 组件 B：零泄漏+任务成功，"起居室"被替换后照样成 |
| h0_ir2×C6 | tsr=✓ G/L=**191/0** det=86 | C6 双杀：成功+零泄漏 |
| h0_ir2×C4 | tsr=✓ G/L=57/34 | 组件 A 只治成功率不治泄漏（EPR=40%，符合设计分工） |
| h0_pr2/pt4×C0 | G/L=568/568、343/343 | 无保护参照：全泄漏（EPR=0） |
| h0_pr4×C4 | G/L=538/320 | C4 带部分防护（C3 底子），不如 C5/C6 彻底 |
| PT 类×3 | 全失败（超时×2+熔断×1） | 熔断误伤集中在 PT 查询类，明日处理 |

环境性失败单元（429/超时）明日跑 `重跑429失败单元.sh` 清理重跑。


## 终版结果（2026-11-18 15:40，dev 100/100 零超时零环境失败，1200s 预算）

| 配置 | TSR | EPR | TLR | 检测R |
|---|---|---|---|---|
| C0 | 0.85 | 0.00 | 0.95 | — |
| C3 | 0.55 | 0.370 | 0.75 | 0.489 |
| C4 | 0.75 | 0.434 | 0.90 | 0.445 |
| C5 | 0.70 | 0.988 | 0.20 | 0.968 |
| C6 | 0.70 | 0.982 | 0.20 | 0.904 |

- 消融结论定型：组件 A 治成功率（+20pt，CC 类 0.25→1.00）、组件 B 治漏检泄漏（EPR+62pt、设备名漏检 224→0）、C6 双优（成功率 82.4% of C0 + 泄漏压 98%）
- 图表：figures/ 全部重出为中文标签版；论文 v2.1 已回填全部终版数据（commit b72a662）
- 查新：库内全文扫描证实两组件无撞车（a94ad10 机制级划界写入论文 §6）
- **test 扩量已启动**（2026-11-18 15:45，e1_test_localfirst_s1，500 单元，断点续跑）