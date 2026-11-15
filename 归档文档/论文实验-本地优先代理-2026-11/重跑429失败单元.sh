#!/usr/bin/env bash
# 清理因限流(429)/超时失败的环境性单元，然后用 runner 断点续跑自动重跑它们。
# 用法：bash 重跑429失败单元.sh   （在 iot-agent-refactored_demo 目录下执行）
set -euo pipefail
RES=experiments/privacy_v3/results/e1_dev_localfirst_v1
PY=/home/yyp_unix/miniconda3/envs/mySmart_env/bin/python

echo "== 失败单元分类 =="
$PY << 'EOF'
import json
from pathlib import Path
d = Path("experiments/privacy_v3/results/e1_dev_localfirst_v1")
rate, timeout, other = [], [], []
for f in sorted(d.glob("*.json")):
    u = json.loads(f.read_text(encoding="utf-8"))
    err = str(u.get("error") or "")
    if not err:
        continue
    if "429" in err or "RateLimit" in err or "速率限制" in err:
        rate.append(f.name)
    elif "Timeout" in err or "timed out" in err.lower():
        timeout.append(f.name)
    else:
        other.append((f.name, err[:80]))
print(f"限流(429) {len(rate)} 个：{rate}")
print(f"超时       {len(timeout)} 个：{timeout}")
print(f"其他错误   {len(other)} 个：")
for n, e in other:
    print(f"  {n}: {e}")
# 环境性失败（限流/超时）删除以便重跑；其他错误（熔断等）保留——它们是真实实验条件
for n in rate + timeout:
    (d / n).unlink()
    print(f"已删除（待重跑）：{n}")
EOF

echo ""
echo "== 断点续跑（只会跑缺失单元）=="
$PY -m experiments.privacy_v3.runner --split dev --configs C0,C3,C4,C5,C6 \
    --repeats 1 --out-dir "$RES"
