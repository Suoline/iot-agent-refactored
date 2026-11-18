"""本地优先代理（C4/C5/C6）实验分析与画图。

输入：E1 结果目录（含 C0/C3/C4/C5/C6 单元 JSON），复用 metrics.py 聚合。
输出（--out-dir，默认归档目录 figures/）：
  fig1_tsr_epr.png    TSR + EPR 柱状图（成功率与防护率双面板）
  fig2_detector_prf.png  检测器 Precision/Recall/F1 按配置分组柱状
  fig3_failure_modes.png 失败原因迁移堆叠图（反问/未行动/执行未达标）
  fig4_tradeoff.png   TSR-EPR 权衡散点（配置前沿）
  summary.json        全部聚合数字（论文表格数据源）

用法：
  python -m experiments.privacy_v3.plot_localfirst \
      --results experiments/privacy_v3/results/e1_dev_localfirst_v1 \
      --out-dir "归档目录/figures"
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 中文字体（实验图用中文标签；环境无中文字体时回退英文）
for _fp in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "C:/Windows/Fonts/msyh.ttc"]:
    try:
        font_manager.fontManager.addfont(_fp)
    except Exception:
        pass
try:
    font_manager.findfont("Noto Sans CJK JP", fallback_to_default=False)
    plt.rcParams["font.family"] = ["Noto Sans CJK JP"]
    _CN = True
except Exception:
    _CN = False

from experiments.privacy_v3.metrics import (
    load_units, _task_level, config_metrics, detector_prf,
)

CONFIG_ORDER = ["C0", "C3", "C4", "C5", "C6"]
CONFIG_LABEL = {
    "C0": "C0 No-Prot",
    "C3": "C3 SVR (base)",
    "C4": "C4 +Ground",
    "C5": "C5 +EnvDict",
    "C6": "C6 Both",
}
CONFIG_COLOR = {"C0": "#888888", "C3": "#4C72B0", "C4": "#DD8452",
                "C5": "#55A868", "C6": "#C44E52"}


def classify_failure(unit: dict) -> str | None:
    """失败单元的原因启发式：clarify（反问）/ no_action（未行动）/ wrong_result。"""
    if unit.get("tsr"):
        return None
    answer = str(unit.get("agent_answer", ""))
    n_tools = len(unit.get("tool_calls", []) or [])
    has_question = ("？" in answer) or ("?" in answer)
    if n_tools == 0:
        return "clarify/no_action"  # 反问或直接放弃（无工具调用）
    if has_question:
        return "clarify"            # 有工具调用但最终以问句收尾
    return "wrong_result"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()

    results_dir = Path(args.results)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    units = load_units(results_dir)
    if not units:
        print(f"无已完成单元：{results_dir}")
        return 1

    category_of: dict[str, str] = {}
    dataset = json.loads((Path(__file__).parent / "data" / "svrbench_dataset.json")
                         .read_text(encoding="utf-8"))
    for t in dataset["dev_tasks"] + dataset["test_tasks"]:
        category_of[t["task_id"]] = t["category"]

    present = [c for c in CONFIG_ORDER if any(u["config"] == c for u in units)]
    bucket = _task_level(units)
    summary: dict = {"n_units": len(units),
                     "configs": {}, "detector_prf": {}, "failure_modes": {}}

    # ---- 聚合 ----
    for cfg in present:
        summary["configs"][cfg] = config_metrics(bucket, cfg, category_of)
        cfg_units = [u for u in units if u["config"] == cfg]
        # E2 口径修正：grounding 预注册实体 ≠ 检测器检出，剔除后再算 P/R
        cfg_units_fixed = []
        for u in cfg_units:
            registered = set(u.get("audit", {}).get("grounding_registered", []) or [])
            if registered:
                u = dict(u)
                u["audit"] = dict(u["audit"])
                u["audit"]["detector_detections"] = [
                    d for d in u["audit"].get("detector_detections", [])
                    if d not in registered]
            cfg_units_fixed.append(u)
        if cfg != "C0":
            summary["detector_prf"][cfg] = detector_prf(cfg_units_fixed)
        # 失败原因分布
        modes: dict[str, int] = defaultdict(int)
        for u in cfg_units:
            mode = classify_failure(u)
            if mode:
                modes[mode] += 1
        n_fail = sum(modes.values())
        summary["failure_modes"][cfg] = {
            "counts": dict(modes),
            "total_failed": n_fail,
        }
        # 反问占比（clarify + clarify/no_action 均计入反问相关失败）
        clar = modes.get("clarify", 0) + modes.get("clarify/no_action", 0)
        summary["failure_modes"][cfg]["clarify_total"] = clar
        summary["failure_modes"][cfg]["clarify_share"] = round(
            clar / n_fail, 4) if n_fail else None

    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary["configs"], ensure_ascii=False, indent=1))
    print("已写出", out_dir / "summary.json")

    # ---- fig1: TSR + EPR ----
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    xs = range(len(present))
    tsr = [summary["configs"][c]["TSR"] for c in present]
    axes[0].bar([CONFIG_LABEL[c] for c in present], tsr,
                color=[CONFIG_COLOR[c] for c in present])
    axes[0].set_title("任务成功率 TSR" if _CN else "Task Success Rate (TSR)")
    axes[0].set_ylim(0, 1)
    for i, v in enumerate(tsr):
        axes[0].text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)
    epr = [summary["configs"][c].get("EPR") or 0 for c in present]
    axes[1].bar([CONFIG_LABEL[c] for c in present], epr,
                color=[CONFIG_COLOR[c] for c in present])
    axes[1].set_title("端到端防护率 EPR（1−L/G）" if _CN else "Egress Protection Rate (EPR)")
    axes[1].set_ylim(0, 1)
    for i, v in enumerate(epr):
        axes[1].text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)
    for ax in axes:
        ax.tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(out_dir / "fig1_tsr_epr.png", dpi=150)
    plt.close(fig)

    # ---- fig2: detector P/R/F1 ----
    det_cfgs = [c for c in present if c in summary["detector_prf"]]
    if det_cfgs:
        fig, ax = plt.subplots(figsize=(8, 4))
        width = 0.25
        xs = range(len(det_cfgs))
        for j, (metric, label) in enumerate([("precision", "精确率 P" if _CN else "Precision"),
                                             ("recall", "召回率 R" if _CN else "Recall"), ("f1", "F1" if _CN else "F1")]):
            vals = [summary["detector_prf"][c].get(metric) or 0 for c in det_cfgs]
            ax.bar([i + (j - 1) * width for i in xs], vals, width, label=label)
            for i, v in enumerate(vals):
                ax.text(i + (j - 1) * width, v + 0.02, f"{v:.2f}",
                        ha="center", fontsize=8)
        ax.set_xticks(list(xs))
        ax.set_xticklabels([CONFIG_LABEL[c] for c in det_cfgs], rotation=15)
        ax.set_ylim(0, 1.15)
        ax.set_title("敏感检测器 P/R/F1（漏检率 = 1−召回率）" if _CN else "Sensitive-span Detector P/R/F1")
        ax.legend()
        fig.tight_layout()
        fig.savefig(out_dir / "fig2_detector_prf.png", dpi=150)
        plt.close(fig)

        # ---- fig3: failure modes ----
        fig, ax = plt.subplots(figsize=(8, 4))
        mode_keys = ["clarify", "clarify/no_action", "wrong_result"]
        mode_labels = ["反问用户" if _CN else "Clarify", "未行动" if _CN else "No action", "结果错误" if _CN else "Wrong result"]
        bottoms = [0] * len(present)
        for mk, ml in zip(mode_keys, mode_labels):
            vals = [summary["failure_modes"][c]["counts"].get(mk, 0) for c in present]
            ax.bar([CONFIG_LABEL[c] for c in present], vals, bottom=bottoms, label=ml)
            bottoms = [b + v for b, v in zip(bottoms, vals)]
        ax.set_title("失败模式迁移（失败任务构成）" if _CN else "Failure Mode Migration")
        ax.set_ylabel("失败任务数" if _CN else "# failed tasks")
        ax.tick_params(axis="x", rotation=20)
        ax.legend()
        fig.tight_layout()
        fig.savefig(out_dir / "fig3_failure_modes.png", dpi=150)
        plt.close(fig)

        # ---- fig4: TSR-EPR tradeoff ----
        fig, ax = plt.subplots(figsize=(6, 5))
        for c in present:
            m = summary["configs"][c]
            ax.scatter(m.get("EPR") or 0, m["TSR"], s=140,
                       color=CONFIG_COLOR[c], zorder=3)
            ax.annotate(CONFIG_LABEL[c], (m.get("EPR") or 0, m["TSR"]),
                        textcoords="offset points", xytext=(8, 6), fontsize=9)
        ax.set_xlabel("端到端防护率 EPR →" if _CN else "EPR")
        ax.set_ylabel("任务成功率 TSR →" if _CN else "TSR")
        ax.set_title("隐私-效用权衡（右上为优）" if _CN else "Privacy-Utility Tradeoff")
        ax.set_xlim(-0.05, 1.05)
        ax.set_ylim(-0.05, 1.05)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(out_dir / "fig4_tradeoff.png", dpi=150)
        plt.close(fig)

    print("图已输出至", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
