#!/usr/bin/env python
# test 500 全量 bootstrap 终值复核（2026-12-01）
# 用法：cd iot-agent-refactored_demo && python "../归档文档/生成脚本/test500_bootstrap_复核.py"
# 复现组会汇报 11-24 §三 的两张 CI 表（468 单元版），收全 500 后以本脚本输出为准写入论文 §4。
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from experiments.privacy_v3.metrics import load_units, _task_level, paired_bootstrap

RES = Path("experiments/privacy_v3/results/e1_test_localfirst_s1")
CFGS = ["C0", "C3", "C4", "C5", "C6"]

units = load_units(RES)
bucket = _task_level(units)
n_cfg = {c: sum(1 for k in bucket if k[0] == c) for c in CFGS}
print(f"单元总数 {len(units)}，任务级 bucket 配置分布 {n_cfg}\n")

rows = [
    ("C5", "C3", "epr"), ("C6", "C3", "epr"), ("C5", "C0", "epr"), ("C6", "C0", "epr"),
    ("C5", "C0", "tsr"), ("C6", "C0", "tsr"), ("C6", "C3", "tsr"),
    ("C4", "C3", "tsr"), ("C5", "C3", "tsr"),
]
print(f"{'对比':10s} {'指标':4s} {'差值':>8s} {'95% CI':>20s}  结论")
for a, b, m in rows:
    key = "epr_like" if m == "epr" else m  # paired_bootstrap 的 metric 参数：tsr/tlr 之外走 EPR 分支
    r = paired_bootstrap(bucket, a, b, key, n_boot=10000, seed=20260925)
    if not r:
        print(f"{a} vs {b}  {m}   无共同任务"); continue
    lo, hi = r["ci95"]
    cross = "跨零（不显著）" if lo <= 0 <= hi else ("显著>0" if lo > 0 else "显著<0")
    print(f"{a}-{b:6s} {m:4s} {r['diff']:+8.3f}  [{lo:+.3f}, {hi:+.3f}]   {cross}")
