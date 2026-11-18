#!/usr/bin/env bash
# 终版收尾流水线：重出图（中文标签版）→ 与上一版数字对比 → 提示论文需更新的位置
# 用法：bash 终版收尾.sh   （在 iot-agent-refactored_demo 目录下执行）
set -euo pipefail
PY=/home/yyp_unix/miniconda3/envs/mySmart_env/bin/python
RES=experiments/privacy_v3/results/e1_dev_localfirst_v1
OUT="../归档文档/论文实验-本地优先代理-2026-11/figures"

echo "== ① 出图（中文标签）+ 汇总 =="
$PY -m experiments.privacy_v3.plot_localfirst --results "$RES" --out-dir "$OUT" | tail -5

echo ""
echo "== ② 超时单元合成（计入 TSR 分母）+ 重出 =="
$PY << 'EOF'
import json
from pathlib import Path
d = Path("experiments/privacy_v3/results/e1_dev_localfirst_v1")
ds = json.loads(Path("experiments/privacy_v3/data/svrbench_dataset.json").read_text(encoding="utf-8"))
tasks = {t["task_id"]: t for t in ds["dev_tasks"]}
n = 0
for tf in d.glob("*.timeout"):
    tid, cfg, r = tf.stem.split("__")
    if (d / f"{tf.stem}.json").exists():
        continue
    synth = {"task_id": tid, "config": cfg, "category": tasks[tid]["category"],
             "tsr": False, "missing": True, "error": "timeout",
             "finished_at": "synthesized"}
    (d / f"{tf.stem}.json").write_text(json.dumps(synth, ensure_ascii=False), encoding="utf-8")
    n += 1
print(f"合成超时单元 {n} 个（1200s 预算下仍超时才会计入）")
EOF
$PY -m experiments.privacy_v3.plot_localfirst --results "$RES" --out-dir "$OUT" | tail -3

echo ""
echo "== ③ 关键数字（回填论文/汇报用）=="
$PY << 'EOF'
import json
s = json.load(open("../归档文档/论文实验-本地优先代理-2026-11/figures/summary.json"))
print(f"{'配置':6s} {'TSR':>6s} {'EPR':>7s} {'TLR':>6s} {'检测R':>6s}")
for c in ["C0", "C3", "C4", "C5", "C6"]:
    m = s["configs"].get(c)
    d = s["detector_prf"].get(c, {})
    if m:
        print(f"{c:6s} {m['TSR']:6.2f} {m['EPR'] or 0:7.3f} {m['TLR']:6.2f} {d.get('recall', 0):6.3f}")
EOF
echo ""
echo "完成后手工更新：论文摘要/表1/表2/表4 + 组会汇报〇章总表 + 归档 README，再重新生成 docx"
