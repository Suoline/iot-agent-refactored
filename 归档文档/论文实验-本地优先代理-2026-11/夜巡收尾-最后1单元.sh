#!/usr/bin/env bash
# 夜巡收尾最后单元(2026-12-01):h2_cc3__C0__r1 已 11 次 429(1302 频率限流,55s 必死模式)
# 白天循环(12 次递增间隔)失败后的兜底:夜间时段服务负载低,30 分钟间隔碰窗口,最多 3 小时
# 用法:cd iot-agent-refactored_demo && bash "../归档文档/论文实验-本地优先代理-2026-11/夜巡收尾-最后1单元.sh"
set -uo pipefail
PY=/home/yyp_unix/miniconda3/envs/mySmart_env/bin/python
RES=experiments/privacy_v3/results/e1_test_localfirst_s1
cd "$(dirname "$0")/../.." 2>/dev/null || cd /mnt/d/project/iot-agent-refactored/iot-agent-refactored_demo

for round in $(seq 1 6); do
  echo "===== 夜巡第 $round 轮 $(date +%H:%M:%S) ====="
  # ① 清尸体
  $PY - << 'EOF'
import json, shutil
from pathlib import Path
d = Path("experiments/privacy_v3/results/e1_test_localfirst_s1")
b = Path("/tmp/corpse_backup_1201"); b.mkdir(exist_ok=True)
for f in list(d.glob("*.json")):
    try:
        r = json.loads(f.read_text(encoding="utf-8"))
        err = str(r.get("error") or "")
    except Exception:
        err = "PARSE_ERR"
    if err:
        shutil.move(str(f), str(b / f.name))
        print("移走尸体:", f.name)
EOF
  # ② 干净则收工
  if [ -f "$RES/h2_cc3__C0__r1.json" ]; then
    echo "✅ h2_cc3__C0__r1 干净落盘，500/500 收工"
    break
  fi
  # ③ mock 拉起（夜间机器可能重启过）
  if ! curl -s -o /dev/null --max-time 3 http://127.0.0.1:8123/api/states; then
    (cd /mnt/d/project/iot-agent-refactored/homeassitant_demo && PYTHONPATH=src setsid nohup $PY -m fake_homeassistant_v2 > /tmp/fake_ha.log 2>&1 &)
    sleep 5
  fi
  # ④ 单路补跑
  UNIT_TIMEOUT_S=1200 $PY -m experiments.privacy_v3.runner \
      --split test --configs C0 --repeats 1 --parallel 1 \
      --out-dir "$RES" 2>&1 | tail -2
  # ⑤ 干净则收工
  if [ -f "$RES/h2_cc3__C0__r1.json" ] && ! $PY -c "
import json,sys
r = json.load(open('$RES/h2_cc3__C0__r1.json'))
sys.exit(1 if r.get('error') else 0)" 2>/dev/null; then
    echo "✅ h2_cc3__C0__r1 干净落盘，500/500 收工"
    break
  fi
  echo "歇 30 分钟"
  sleep 1800
done

# 终态
$PY - << 'EOF'
import json
from pathlib import Path
f = Path("experiments/privacy_v3/results/e1_test_localfirst_s1/h2_cc3__C0__r1.json")
if f.exists():
    r = json.loads(f.read_text(encoding="utf-8"))
    print("终态:", "干净 tsr=%s" % r.get("tsr") if not r.get("error") else "仍是尸体: %s" % str(r.get("error"))[:80])
else:
    print("终态: 未落盘")
EOF
echo "收全后执行终核三件套: plot_localfirst → test500_bootstrap_复核.py → test500_判卷口径细分.py"
