#!/usr/bin/env bash
# 开机收尾最后单元(2026-12-01):11-30 深夜关机时 499/500,差 h2_cc3__C0__r1(六次 429 阵亡)
# 用法:开机后在 iot-agent-refactored_demo 目录执行:bash "/mnt/d/project/iot-agent-refactored/归档文档/论文实验-本地优先代理-2026-11/开机收尾-最后1单元.sh"
# 教训:重建的 zhipu key 限流极严,3 路并行失败率 84~96%,只能单路;收尾必有零星 429,循环补跑至归零
set -uo pipefail
PY=/home/yyp_unix/miniconda3/envs/mySmart_env/bin/python
RES=/mnt/d/project/iot-agent-refactored/iot-agent-refactored_demo/experiments/privacy_v3/results/e1_test_localfirst_s1
INI=/mnt/d/project/iot-agent-refactored/iot-agent-refactored_demo/smartHome/m_agent/common/llm_config.ini
DEMO=/mnt/d/project/iot-agent-refactored/iot-agent-refactored_demo
cd "$DEMO"

for round in 1 2 3 4 5 6 7 8; do
  echo "===== 第 $round 轮 $(date +%H:%M:%S) ====="
  # ① 清尸体(error json 移走,runner 才会重跑;/tmp 重启已清空,备份目录重建无妨)
  $PY - << EOF
import json, shutil
from pathlib import Path
d = Path("$RES")
b = Path("/tmp/corpse_backup_1201"); b.mkdir(exist_ok=True)
n = 0
for f in list(d.glob("*.json")):
    try:
        r = json.loads(f.read_text(encoding="utf-8"))
        err = str(r.get("error") or "")
    except Exception:
        err = "PARSE_ERR"
    if err:
        shutil.move(str(f), str(b / f.name)); n += 1
left = len(list(d.glob("*.json")))
print("清尸体", n, "个，剩余", left, "个干净 json")
import sys; sys.exit(0 if n == 0 else 1)
EOF
  [ $? -eq 0 ] && { echo "✅ 500 全部干净,进入终版收尾"; break; }
  # ② 探活 key(错误码 1000=key 被删需重建;429/1302=限流需等待)
  KEY=$($PY -c "
import configparser
c = configparser.ConfigParser(); c.read(\"$INI\", encoding=\"utf-8\")
print(c.get(\"zhipu\",\"api_key\").strip())")
  HTTPCODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 20 \
    https://open.bigmodel.cn/api/paas/v4/chat/completions \
    -H "Content-Type: application/json" -H "Authorization: Bearer $KEY" \
    -d '{"model":"glm-5.3-flash","messages":[{"role":"user","content":"回复ok"}],"max_tokens":10}')
  echo "探活: HTTP $HTTPCODE"
  if [ "$HTTPCODE" != "200" ]; then echo "key 未就绪,30 分钟后重试"; sleep 1800; continue; fi
  # ③ mock HA(重启后必死,先拉起)
  if ! curl -s -o /dev/null --max-time 3 http://127.0.0.1:8123/api/states; then
    (cd /mnt/d/project/iot-agent-refactored/homeassitant_demo && PYTHONPATH=src setsid nohup $PY -m fake_homeassistant_v2 > /tmp/fake_ha.log 2>&1 &)
    sleep 5
  fi
  curl -s -o /dev/null -w "mock8123: HTTP %{http_code}\n" --max-time 5 http://127.0.0.1:8123/api/states
  # ④ 单路补跑(禁用并行!3 路对当前 key 失败率 84~96%)
  UNIT_TIMEOUT_S=1200 $PY -m experiments.privacy_v3.runner \
      --split test --configs C0,C3,C4,C5,C6 --repeats 1 --parallel 1 \
      --out-dir "$RES" 2>&1 | tail -2
  echo "--- 歇 10 分钟(限流窗口喘息) ---"
  sleep 600
done

# ⑤ 最终状态
$PY - << EOF
import json
from pathlib import Path
d = Path("$RES")
bad = 0; total = 0; names = []
for f in d.glob("*.json"):
    total += 1
    try:
        r = json.loads(f.read_text(encoding="utf-8"))
        if r.get("error"): bad += 1; names.append(f.name)
    except Exception:
        bad += 1; names.append(f.name)
print(f"最终:落盘 {total}，尸体 {bad}，干净 {total-bad} {names}")
EOF
echo "全干净后接终版收尾(README 有流程):合成 timeout → plot_localfirst → bootstrap 复核"
