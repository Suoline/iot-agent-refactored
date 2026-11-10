# -*- coding: utf-8 -*-
"""E1 各单元阶段耗时统计。

动机：token 消耗只反映文本量，不反映任务进展（失败单元常为循环空转，
token/轮数虚高）。本脚本从冻结单元结果中提取时间维度的拆解：

  wall_s = agent_wall_s(agent 执行) + encode_sum(出站编码) + overhead(环境+判卷+落盘)

每轮均值 per_round_s = agent_wall_s / cloud_request_count，
配合轮数与 tsr 可以直接看出"空转"（轮数多、耗时长、不成功）。

用法：
  python latency_stats.py [--src results/e1_dev] [--out results/e1_dev]
产出：
  latency_units.csv   每单元明细
  latency_report.md   汇总报告（按配置/任务类型/成败分组）
"""
import argparse
import glob
import json
import os

import numpy as np
import pandas as pd

STATS = ["mean", "median", "p95", "max", "sum"]


def load_units(src_dir: str) -> pd.DataFrame:
    rows = []
    for path in sorted(glob.glob(os.path.join(src_dir, "h0_*__*.json"))):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        enc = d.get("encode_latencies") or []
        rounds = d.get("audit", {}).get("cloud_request_count", 0)
        agent_s = d.get("agent_wall_s", 0.0) or 0.0
        # 阶段埋点（复跑新数据才有）：每轮云端往返 model_round / 轮间隙 gap / API 调用
        llm_rounds = d.get("llm_rounds") or []
        model_s = [r["s"] for r in llm_rounds if r.get("phase") == "model_round"]
        gap_s = [r["s"] for r in llm_rounds if r.get("phase") == "gap_since_last_model"]
        api = d.get("api_calls") or []
        rows.append({
            "unit": os.path.basename(path).replace(".json", ""),
            "task_id": d.get("task_id"),
            "config": d.get("config"),
            "category": d.get("category"),
            "tsr": bool(d.get("tsr")),
            "wall_s": d.get("wall_s", 0.0),
            "agent_wall_s": agent_s,
            "encode_sum_s": round(sum(enc), 3),
            "encode_p95_s": round(float(np.percentile(enc, 95)), 3) if enc else 0.0,
            "overhead_s": round(d.get("wall_s", 0.0) - agent_s, 2),
            "rounds": rounds,
            "per_round_s": round(agent_s / rounds, 2) if rounds else 0.0,
            "tool_calls": len(d.get("tool_calls") or []),
            "tokens_total": d.get("tokens", {}).get("total_tokens", 0),
            "model_round_s_sum": round(sum(model_s), 2),
            "model_round_s_mean": round(sum(model_s) / len(model_s), 2) if model_s else None,
            "gap_s_sum": round(sum(gap_s), 2),
            "api_s_sum": round(sum(a["s"] for a in api), 3),
        })
    return pd.DataFrame(rows)


def agg(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    cols = ["wall_s", "agent_wall_s", "encode_sum_s", "overhead_s", "rounds",
            "per_round_s", "tokens_total"]
    # 阶段埋点列仅在新数据（复跑带 llm_rounds/api_calls）存在时纳入统计
    stage_cols = [c for c in ("model_round_s_sum", "model_round_s_mean",
                              "gap_s_sum", "api_s_sum")
                  if c in df.columns and df[c].notna().any()]
    g = df.groupby(by)
    out = g[cols + stage_cols].agg(["mean", "median", lambda x: x.quantile(0.95), "max", "sum"])
    out.columns = [f"{c}_{s}" if s != "<lambda_0>" else f"{c}_p95" for c, s in out.columns]
    if "tsr" in df.columns:
        out.insert(0, "n", g.size())
        out.insert(1, "tsr", g["tsr"].mean().round(3))
    return out.round(2)


def fmt_table(df: pd.DataFrame, index_width: int = 18) -> str:
    return df.to_string()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(os.path.dirname(__file__), "results", "e1_dev"))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out_dir = args.out or args.src

    df = load_units(args.src)
    csv_path = os.path.join(out_dir, "latency_units.csv")
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    lines = ["# E1 单元耗时统计（v1.1 冻结数据）", ""]
    lines.append(f"- 数据源：`{os.path.relpath(args.src)}`，共 {len(df)} 单元"
                 f"（{df['config'].nunique()} 配置 × {df['category'].nunique()} 任务类型）")
    lines.append("- 时间口径：wall_s = agent_wall_s + encode_sum_s + overhead_s；"
                 "per_round_s = agent_wall_s / cloud_request_count")
    lines.append(f"- 单元总耗时合计 {df['wall_s'].sum() / 60:.1f} min，"
                 f"均值 {df['wall_s'].mean():.1f}s，p95 {df['wall_s'].quantile(0.95):.1f}s")
    lines.append("")

    for title, by in [("按配置", ["config"]), ("按任务类型", ["category"]),
                      ("配置 × 任务类型（agent 执行耗时均值 / 轮数均值 / TSR）",
                       ["config", "category"])]:
        lines += [f"## {title}", "", "```", fmt_table(agg(df, by)), "```", ""]

    ok = df[df["tsr"]]; bad = df[~df["tsr"]]
    lines += ["## 成功 vs 失败（token 看不出进展，耗时与轮次能）", "",
              "```", fmt_table(agg(df, ["tsr"])), "```", ""]
    lines.append(f"- 失败单元轮数均值 {bad['rounds'].mean():.1f} vs 成功 {ok['rounds'].mean():.1f}；"
                 f"失败 token 均值 {bad['tokens_total'].mean():.0f} vs 成功 {ok['tokens_total'].mean():.0f}")
    lines.append(f"- 轮数 ≥15 的单元 {int((df['rounds'] >= 15).sum())} 个，"
                 f"其中失败占比 {(df[df['rounds'] >= 15]['tsr'] == False).mean():.0%}"
                 f"（整体失败率 {(df['tsr'] == False).mean():.0%}）——高空转单元集中在失败侧")
    lines += ["", "## 耗时 Top 10（疑似空转）", "",
              "```",
              df.nlargest(10, "wall_s")[["unit", "tsr", "wall_s", "rounds",
                                         "per_round_s", "tokens_total"]].to_string(index=False),
              "```", ""]

    report_path = os.path.join(out_dir, "latency_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"OK units={len(df)} -> {csv_path}\nOK -> {report_path}")


if __name__ == "__main__":
    main()
