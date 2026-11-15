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
