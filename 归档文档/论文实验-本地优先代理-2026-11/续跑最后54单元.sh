#!/usr/bin/env bash
# 续跑最后 54 单元（2026-11-30）：zhipu key 失效中断后的恢复流水线
# 前置：llm_config.ini [zhipu] api_key 已填新 key（控制台重建，旧 key 已被服务端删除=错误码1000）
# 用法：bash 续跑最后54单元.sh   （在 iot-agent-refactored_demo 目录下执行）
set -euo pipefail
PY=/home/yyp_unix/miniconda3/envs/mySmart_env/bin/python
RES=experiments/privacy_v3/results/e1_test_localfirst_s1
INI=smartHome/m_agent/common/llm_config.ini

echo "== ① curl 单发验证 key（先于跑批，防烧尸体）=="
KEY=$($PY -c "
import configparser
c = configparser.ConfigParser(); c.read('$INI', encoding='utf-8')
print(c.get('zhipu','api_key').strip())")
HTTPCODE=$(curl -s -o /tmp/zhipu_probe.json -w "%{http_code}" --max-time 20 \
  https://open.bigmodel.cn/api/paas/v4/chat/completions \
  -H "Content-Type: application/json" -H "Authorization: Bearer $KEY" \
  -d '{"model":"glm-5.3-flash","messages":[{"role":"user","content":"回复ok"}],"max_tokens":10}')
if [ "$HTTPCODE" != "200" ]; then
    echo "key 验证失败 HTTP=$HTTPCODE: $(cat /tmp/zhipu_probe.json | head -c 200)"
    echo "→ 去 https://open.bigmodel.cn/ 控制台重建 key 后重试"
    exit 1
fi
echo "key 有效 ✓"

echo ""
echo "== ② 清尸体（429/401/空 answer 单元移至 /tmp/corpse_backup_1130）=="
$PY - << 'EOF'
import json, shutil
from pathlib import Path
d = Path("experiments/privacy_v3/results/e1_test_localfirst_s1")
b = Path("/tmp/corpse_backup_1130"); b.mkdir(exist_ok=True)
n = 0
for f in list(d.glob("*.json")):
    try:
        r = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        shutil.move(str(f), str(b / f.name)); n += 1; continue
    err = str(r.get("error") or "")
    if err and ("429" in err or "1000" in err):
        shutil.move(str(f), str(b / f.name)); n += 1
print(f"清尸体 {n} 个，剩余 {len(list(d.glob('*.json')))} 个干净 json")
EOF

echo ""
echo "== ③ mock HA（8123 已在跑则跳过）=="
if ! curl -s -o /dev/null --max-time 3 http://127.0.0.1:8123/api/states; then
    (cd ../homeassitant_demo && PYTHONPATH=src setsid nohup $PY -m fake_homeassistant_v2 > /tmp/fake_ha.log 2>&1 &)
    sleep 5
fi
curl -s -o /dev/null -w "mock8123: HTTP %{http_code}\n" --max-time 5 http://127.0.0.1:8123/api/states

echo ""
echo "== ④ 3 路并行续跑（后台，日志 /tmp/e1_test_final54.log）=="
UNIT_TIMEOUT_S=1200 setsid nohup $PY -m experiments.privacy_v3.runner \
    --split test --configs C0,C3,C4,C5,C6 --repeats 1 --parallel 3 \
    --out-dir "$RES" > /tmp/e1_test_final54.log 2>&1 &
echo "runner PID=$! 已后台启动；进度查看：tail -f /tmp/e1_test_final54.log"
echo "跑完后执行 终版收尾：合成 timeout + plot_localfirst + bootstrap 复核（README 有流程）"
