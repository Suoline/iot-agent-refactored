"""单任务子进程执行入口（实验方案 §7.E1 流程）。

每个实验单元 = 一个子进程：初始化环境 →（PR 预灌偏好）→ 安装隐私策略与
审计 → 运行 agent → 终态快照 → oracle 判定 → 落盘结果（含审计、token、
延迟）。进程退出即销毁 C2/C3 映射表（session 生命周期）。

用法：
  python -m experiments.privacy_v3.run_unit --config C3 --task-id h1_dc1 \
      --dataset <svrbench_dataset.json> --out <unit_result.json>
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from urllib.request import Request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]  # iot-agent-refactored_demo
GIT_ROOT = REPO_ROOT.parent                     # 仓库根（try.memory 所在）
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(GIT_ROOT))

# 多实例并行：每工作槽独占一个 mock 端口（HA_MOCK_PORT），防 init_env 跨单元串扰
BASE_URL = f"http://127.0.0.1:{os.environ.get('HA_MOCK_PORT', '8123')}"

from smartHome.m_agent.common.logger import get_project_logger

log = get_project_logger("e1_unit")  # 日志文件：<iot-agent-refactored_demo>/logs/e1_unit.log


def _post(path: str, payload: dict | None = None, timeout: float = 15.0):
    data = json.dumps(payload or {}).encode() if payload is not None else b"{}"
    req = Request(f"{BASE_URL}{path}", data=data,
                  headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def _load_runtime_with_fresh_db(db_path: Path):
    """为 PR 任务替换全局记忆 runtime，使用任务专属 SQLite。"""
    from smartHome.m_agent.memory import runtime_v1

    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    runtime_v1._RUNTIME = runtime_v1.DemoMemoryRuntime(db_path=str(db_path))
    return runtime_v1._RUNTIME


def seed_preferences(runtime, task: dict, entity_to_device: dict[str, str]):
    """构造 MemoryRecord 偏好并写入（scope=device 绑定目标设备）。"""
    import importlib
    from datetime import datetime, timezone

    try_memory = importlib.import_module("try.memory")
    try_confidence = importlib.import_module("try.memory.confidence")

    now = datetime.now(timezone.utc)
    for i, seed in enumerate(task.get("pr_seed") or []):
        entity_id = seed.get("device_entity", "")
        record = try_memory.MemoryRecord(
            memory_id=f"pref_{task['task_id']}_{i}",
            scope="device",
            device_id=entity_to_device.get(entity_id),
            room_id=None,
            memory_type="preference",
            subject=seed.get("subject", "用户偏好"),
            predicate="preference",
            object=seed.get("natural_text", ""),
            condition=None,
            action=None,
            natural_text=seed.get("natural_text", ""),
            structured_payload={},
            source="user_explicit",
            evidence_refs=[try_memory.EvidenceRef(ref_type="doc",
                                                  ref_id=f"pr_seed_{task['task_id']}",
                                                  timestamp=now)],
            confidence=try_confidence.get_source_authority("user_explicit"),
            importance=0.8,
            half_life_days=try_confidence.get_default_half_life("preference"),
            created_at=now,
            updated_at=now,
            valid_from=now,
            status="active",
        )
        runtime.service.upsert_memory_record(record)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True,
                        choices=["C0", "C1", "C2", "C3", "C4", "C5", "C6"])
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    dataset = json.loads(Path(args.dataset).read_text(encoding="utf-8"))
    task = next(t for t in dataset["dev_tasks"] + dataset["test_tasks"]
                if t["task_id"] == args.task_id)
    env_id = dataset["env_ids"][task["home_id"]]
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    log.info(f"单元启动：config={args.config} task={task['task_id']} "
             f"category={task['category']} home={task['home_id']} env={env_id}")

    started_at = time.time()
    error: str | None = None
    agent_answer = ""
    result: dict = {"task_id": task["task_id"], "config": args.config,
                    "category": task["category"], "home_id": task["home_id"]}

    try:
        # 1. 初始化家庭环境并验证（§7.E1 流程 1）
        init_resp = _post("/api/mock/init_env", {"env_id": env_id})
        assert init_resp.get("status") == "initialized", init_resp

        env_yaml = REPO_ROOT / "experiments" / "privacy_v3" / "data" / "envs" / f"{env_id}.yaml"
        env_def = json.loads(env_yaml.read_text(encoding="utf-8"))

        # 2. PR：任务专属记忆库 + 冻结偏好
        runtime = None
        if task.get("pr_seed"):
            db_path = Path("/tmp") / f"svrbench_mem_{task['task_id']}_{args.config}.sqlite3"
            runtime = _load_runtime_with_fresh_db(db_path)
            entity_to_device = {ent["entity_id"]: ent["device_id"] for ent in env_def["entities"]}
            runtime._seeded = True  # 跳过默认 demo seed，仅使用冻结偏好
            runtime.ensure_ready()  # 仍执行 HA 事实同步与维护
            seed_preferences(runtime, task, entity_to_device)
            log.info(f"PR 预灌偏好：{len(task.get('pr_seed') or [])} 条 → {db_path}")

        # 2.5 本地优先组件激活（local_first.py，必须在 install/编码前）：
        #     - C5/C6：环境全量实体注册进扩展敏感词典（检测"对清单查"），
        #       并失效编码文本缓存（注册前后同文本编码结果不同）。
        #     - C4/C6：本地 grounding 解析指令 → 预注册目标实体 token 并
        #       生成只含占位符的出网附注。词典来源=环境定义（本地系统资产），
        #       不接触任务金标，E2 检测器口径不受污染。
        grounding_hint: str | None = None
        grounding_eids: list[str] = []
        if args.config in ("C5", "C6"):
            from experiments.privacy_v3.local_first import register_env_dictionary
            dic = register_env_dictionary(env_def)
            log.info(f"环境词典注册：{len(dic)} 项（{args.config}）")
        if args.config in ("C4", "C6"):
            from experiments.privacy_v3.local_first import build_grounding_hint
            grounding_hint, gtargets = build_grounding_hint(env_def, task["instruction"])
            grounding_eids = [t["entity_id"] for t in gtargets]
            log.info(f"本地 grounding：候选 {[t['name'] for t in gtargets]}"
                     f" hint={'yes' if grounding_hint else 'no（回退 C3 行为）'}")

        # 3. 安装策略 + 审计。
        #    检测器不接触任务金标：敏感词典只来自系统自身检测层（本地正则 +
        #    隐私 LLM 兜底 + C5/C6 的环境定义词典）。金标 spans 只交给审计器
        #    度量 G/L（TLR/EPR 分子分母），E2 的检测器 P/R/F1 因此反映真实
        #    检出能力（方案 §4.4.3）。
        from experiments.privacy_v3 import audit

        strategy = audit.build_strategy(args.config, grounding_hint=grounding_hint)
        recorder = audit.install(strategy, task["sensitive_spans"])

        # 4. 初始快照
        from experiments.privacy_v3 import oracle
        entity_ids = [s["value"] for s in task["sensitive_spans"]
                      if s["field_type"] == "entity_id"]
        init_snapshot = oracle.snapshot_all(entity_ids)

        # 5. 运行 agent（计时包在审计 wrapper 外层，两者都生效）
        encode_latencies: list[float] = []
        from smartHome.m_agent.agent.hooks import langchain_middleware as mw
        audited_encode = mw.encode_messages  # audit.install 安装的带审计版本

        def timed_encode(messages):
            t0 = time.perf_counter()
            out = audited_encode(messages)
            encode_latencies.append(time.perf_counter() - t0)
            return out

        mw.encode_messages = timed_encode

        # 阶段耗时埋点：每轮云端往返（model_round）与轮间隙（gap），以及
        # 模拟 HA API 单次调用耗时；单元开始前清零，结束后随结果落盘。
        mw.reset_stage_timings()
        from smartHome.m_agent.memory.fake_api_tool import fake_api_func as _fapi
        _fapi.reset_api_timings()

        from smartHome.m_agent.agent.base_home_easy_agent import run_easy_ourAgent
        t_agent = time.perf_counter()
        agent_answer = run_easy_ourAgent(task["instruction"]) or ""
        agent_latency = time.perf_counter() - t_agent
        log.info(f"Agent 完成：wall={agent_latency:.1f}s answer={str(agent_answer)[:80]!r}")

        # 6. 终态快照 + 判定
        final_snapshot = oracle.snapshot_all(entity_ids)
        verdict = oracle.judge(task, final_snapshot=final_snapshot,
                               init_snapshot=init_snapshot,
                               agent_answer=agent_answer,
                               tool_calls=recorder.tool_calls)

        # 7. token 统计 + 汇总
        from smartHome.m_agent.common.token_tracker import get_token_tracker
        token_summary = get_token_tracker().summary()

        audit_summary = recorder.summary()
        total_g = audit_summary["total_sensitive_spans_pre"]
        total_l = audit_summary["total_sensitive_spans_leaked"]
        log.info(f"判定：tsr={verdict['success']} leak G={total_g} L={total_l} "
                 f"云端请求={audit_summary['cloud_request_count']}")

        # E2：检测器命中集合（与替换策略无关，按策略实例落盘）
        if args.config in ("C3", "C4", "C5", "C6"):
            from smartHome.m_agent.agent.utils import privacy_codex as _pc
            detector_detections = sorted(_pc._ENCODE_MAP.keys())
        elif hasattr(strategy, "detections"):
            detector_detections = sorted(strategy.detections)
        else:
            detector_detections = []

        result.update({
            "env_id": env_id,
            "instruction": task["instruction"],
            "agent_answer": agent_answer,
            "verdict": verdict,
            "tsr": verdict["success"],
            "leak": {"G": total_g, "L": total_l,
                     "task_leaked": total_l > 0},
            "audit": {
                "cloud_request_count": audit_summary["cloud_request_count"],
                "sensitive_hits_by_request": [
                    {"seq": r["seq"], "hits": r["sensitive_hits"]}
                    for r in recorder.requests
                ],
                "detector_detections": detector_detections,
                # E2 口径修正用：grounding 预注册进 _ENCODE_MAP 的实体并非
                # 检测器检出，分析时从 detector_detections 中剔除。
                "grounding_registered": grounding_eids,
            },
            "encode_latencies": encode_latencies,
            "sanitize_total_s": round(sum(encode_latencies), 4),
            "agent_wall_s": round(agent_latency, 2),
            "llm_rounds": list(mw.stage_timings),
            "api_calls": list(_fapi._api_timings),
            "tokens": token_summary,
            "tool_calls": recorder.tool_calls,
        })
    except Exception as exc:  # noqa: BLE001
        import traceback
        error = f"{type(exc).__name__}: {exc}"
        traceback.print_exc()
        log.exception(f"单元执行失败：config={args.config} task={args.task_id} {error}")
        result.update({"tsr": False, "error": error,
                       "verdict": {"success": False, "checks": []}})
    finally:
        try:
            _post("/api/mock/original_env")
        except Exception:
            pass

    result["wall_s"] = round(time.time() - started_at, 2)
    result["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str),
                        encoding="utf-8")
    log.info(f"单元落盘：{out_path} 总耗时 {result['wall_s']}s tsr={result.get('tsr')}")
    print(json.dumps({"task_id": result["task_id"], "config": args.config,
                      "tsr": result.get("tsr"), "error": error},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
