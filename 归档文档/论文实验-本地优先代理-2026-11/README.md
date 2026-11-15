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
