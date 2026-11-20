"""E1 实验主调度：config × task × repeat 单元矩阵，随机交错，断点续跑。

- 每单元独立子进程（C2/C3 映射表随进程销毁 = session 生命周期）
- 随机交错避免 API 时间漂移只影响单一配置（§7.E1 流程 2）
- 已完成单元（输出含 finished_at）自动跳过
用法：
  python -m experiments.privacy_v3.runner --split dev --configs C0,C1,C2,C3 --repeats 1
  python -m experiments.privacy_v3.runner --split test --configs C0,C1,C2,C3 --repeats 3
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
# 单元预算默认 600s；可环境变量覆盖（2026-11-17：PR 场景编排/开放式规则类
# 任务在保护配置下普遍 350-580s 贴上限，600s 系统性偏紧，重跑放宽 1200s）
UNIT_TIMEOUT_S = int(os.environ.get("UNIT_TIMEOUT_S", "600"))

sys.path.insert(0, str(HERE.parents[1]))  # 直接以脚本方式运行时也能 import smartHome
from smartHome.m_agent.common.logger import get_project_logger

log = get_project_logger("e1_runner")  # 日志文件：<iot-agent-refactored_demo>/logs/e1_runner.log


def build_units(dataset: dict, split: str, configs: list[str], repeats: int) -> list[dict]:
    tasks = dataset[f"{split}_tasks"]
    units = [
        {"config": cfg, "task_id": t["task_id"], "repeat": rep}
        for rep in range(1, repeats + 1)
        for cfg in configs
        for t in tasks
    ]
    random.Random(20260925).shuffle(units)  # 固定 seed：交错顺序可复现
    return units


def unit_path(out_dir: Path, unit: dict) -> Path:
    return out_dir / f"{unit['task_id']}__{unit['config']}__r{unit['repeat']}.json"


def is_complete(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return bool(data.get("finished_at"))
    except Exception:
        return False


def _is_rate_limited(output_tail: str) -> bool:
    """识别限流类失败（429 / RateLimit / quota），用于触发指数退避重试。"""
    markers = ("429", "rate limit", "ratelimit", "rate_limit",
               "too many requests", "quota exceeded", "限流")
    lowered = output_tail.lower()
    return any(m in lowered for m in markers)


def _start_mock(port: int):
    """在指定端口预启动一个 mock 实例（幂等：已监听则跳过）。"""
    import subprocess as _sp
    import urllib.request as _rq
    try:
        with _rq.urlopen(f"http://127.0.0.1:{port}/api/", timeout=2) as r:
            if r.status == 200:
                return None  # 已在运行
    except Exception:
        pass
    import os as _os
    env = dict(_os.environ, HA_MOCK_PORT=str(port), PYTHONPATH="src")
    log_f = open(f"/tmp/mock_{port}.log", "w", encoding="utf-8")
    proc = _sp.Popen(
        [sys.executable, "-m", "fake_homeassistant_v2"],
        cwd=str(HERE.parents[2] / "homeassitant_demo"),
        env=env, stdout=log_f, stderr=_sp.DEVNULL,
        start_new_session=True)
    import time as _t
    for _ in range(20):  # 等就绪 ≤10s
        _t.sleep(0.5)
        try:
            with _rq.urlopen(f"http://127.0.0.1:{port}/api/", timeout=2) as r:
                if r.status == 200:
                    return proc
        except Exception:
            continue
    raise RuntimeError(f"mock 实例 {port} 端口启动超时")


def run_parallel(pending: list[dict], out_dir: Path, n_workers: int) -> int:
    """N 槽并行：每个工作槽独占一个 mock 端口，跑完归还；断点续跑同串行口径。"""
    import os
    import subprocess as _sp
    import threading
    import time as _t
    from concurrent.futures import ThreadPoolExecutor

    ports = [8123 + i for i in range(n_workers)]
    mocks = []
    for p in ports:
        mp = _start_mock(p)
        if mp is not None:
            mocks.append(mp)
    print(f"并行 {n_workers} 槽：mock 端口 {ports}（新起 {len(mocks)} 个实例）")
    log.info(f"并行模式：{n_workers} 槽，端口 {ports}")

    port_pool = threading.Semaphore(n_workers)
    port_lock = threading.Lock()
    port_avail = list(ports)
    done_cnt = [0]
    cnt_lock = threading.Lock()
    t0 = _t.time()

    def worker(unit):
        with port_lock:
            port = port_avail.pop()
        try:
            _t.sleep((port - 8123) * 5)  # 槽位错峰：避免多实例同时 init 触发服务端竞态
            out = unit_path(out_dir, unit)
            env = dict(os.environ, HA_MOCK_PORT=str(port))
            cmd = [sys.executable, "-m", "experiments.privacy_v3.run_unit",
                   "--config", unit["config"], "--task-id", unit["task_id"],
                   "--dataset", str(HERE / "data" / "svrbench_dataset.json"),
                   "--out", str(out)]
            started = _t.time()
            try:
                proc = _sp.run(cmd, capture_output=True, text=True,
                               timeout=UNIT_TIMEOUT_S, cwd=str(HERE.parents[1]), env=env)
                verdict = None
                if proc.returncode == 0:
                    try:
                        verdict = json.loads(out.read_text(encoding="utf-8")).get("tsr")
                    except Exception:
                        pass
                msg = (f"[{unit['task_id']} {unit['config']} r{unit['repeat']}] "
                       f"port={port} tsr={verdict} ({_t.time()-started:.0f}s)")
            except _sp.TimeoutExpired:
                out.with_suffix(".timeout").write_text("timeout", encoding="utf-8")
                msg = f"[{unit['task_id']} {unit['config']}] port={port} TIMEOUT"
            with cnt_lock:
                done_cnt[0] += 1
                k = done_cnt[0]
            print(f"[{k}/{len(pending)}] {msg}")
            log.info(f"[{k}/{len(pending)}] {msg}")
        finally:
            with port_lock:
                port_avail.append(port)
            port_pool.release()

    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        pool.map(worker, pending)

    print(f"\n并行完成：{len(pending)} 单元，总耗时 {(_t.time()-t0)/60:.1f} min")
    log.info(f"并行完成：{len(pending)} 单元，总耗时 {(_t.time()-t0)/60:.1f} min")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--configs", default="C0,C1,C2,C3")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--limit", type=int, default=0, help="只跑前 N 个单元（调试）")
    parser.add_argument("--out-dir", default="")
    parser.add_argument("--parallel", type=int, default=1,
                        help="并行度 N>1：预启动 N 个 mock 实例（8123..8123+N-1），N 槽并行跑单元")
    args = parser.parse_args()

    dataset = json.loads((HERE / "data" / "svrbench_dataset.json").read_text(encoding="utf-8"))
    configs = [c.strip() for c in args.configs.split(",") if c.strip()]
    out_dir = Path(args.out_dir) if args.out_dir else HERE / "results" / f"e1_{args.split}"
    out_dir.mkdir(parents=True, exist_ok=True)

    units = build_units(dataset, args.split, configs, args.repeats)
    if args.limit:
        units = units[: args.limit]

    pending = [u for u in units if not is_complete(unit_path(out_dir, u))]
    print(f"矩阵 {len(units)} 单元（{args.split} × {configs} × r{args.repeats}），"
          f"已完成 {len(units) - len(pending)}，待跑 {len(pending)}")
    log.info(f"E1 启动：split={args.split} configs={configs} repeats={args.repeats} "
             f"limit={args.limit} out_dir={out_dir} parallel={args.parallel}")
    log.info(f"矩阵 {len(units)} 单元，已完成 {len(units) - len(pending)}，待跑 {len(pending)}")

    if args.parallel > 1:
        return run_parallel(pending, out_dir, args.parallel)

    failures: list[str] = []
    t0 = time.time()
    for i, unit in enumerate(pending, 1):
        out = unit_path(out_dir, unit)
        cmd = [sys.executable, "-m", "experiments.privacy_v3.run_unit",
               "--config", unit["config"], "--task-id", unit["task_id"],
               "--dataset", str(HERE / "data" / "svrbench_dataset.json"),
               "--out", str(out)]
        started = time.time()
        # 限流退避：429/RateLimit 类失败指数退避重跑（E1 v1.2 全量重跑中断教训：
        # 11/320 单元后因 429 连片失败）。超时不算限流，不重试。
        proc = None
        for attempt in range(1, 4):
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True,
                                      timeout=UNIT_TIMEOUT_S, cwd=str(HERE.parents[1]))
            except subprocess.TimeoutExpired:
                proc = None
                break
            if proc.returncode == 0:
                break
            tail_full = (proc.stderr or proc.stdout or "")[-2000:]
            if attempt < 3 and _is_rate_limited(tail_full):
                wait_s = min(120, 20 * (2 ** (attempt - 1)))  # 20s → 40s
                print(f"[{i}/{len(pending)}] 限流 {unit['task_id']} {unit['config']}"
                      f" r{unit['repeat']}，退避 {wait_s}s 重试（{attempt}/3）")
                log.warning(f"限流退避：{unit['task_id']} {unit['config']} "
                            f"r{unit['repeat']} 第 {attempt} 次失败，等 {wait_s}s 重试")
                time.sleep(wait_s)
                continue
            break
        try:
            if proc is None:
                raise subprocess.TimeoutExpired(cmd, UNIT_TIMEOUT_S)
            if proc.returncode != 0:
                failures.append(f"{unit['task_id']}|{unit['config']}|r{unit['repeat']}: rc={proc.returncode}")
                tail = (proc.stderr or proc.stdout or "")[-300:]
                print(f"[{i}/{len(pending)}] FAIL {unit['task_id']} {unit['config']} r{unit['repeat']}\n  {tail}")
                log.error(f"[{i}/{len(pending)}] FAIL {unit['task_id']} {unit['config']} "
                          f"r{unit['repeat']} rc={proc.returncode}")
                log.debug(f"FAIL 子进程输出尾部：\n{tail}")
            else:
                # 读取单元结论
                verdict = ""
                try:
                    verdict = json.loads(out.read_text(encoding="utf-8")).get("tsr")
                except Exception:
                    pass
                print(f"[{i}/{len(pending)}] done {unit['task_id']} {unit['config']} "
                      f"r{unit['repeat']} tsr={verdict} ({time.time()-started:.0f}s)")
                log.info(f"[{i}/{len(pending)}] done {unit['task_id']} {unit['config']} "
                         f"r{unit['repeat']} tsr={verdict} ({time.time()-started:.0f}s)")
        except subprocess.TimeoutExpired:
            failures.append(f"{unit['task_id']}|{unit['config']}|r{unit['repeat']}: timeout")
            out.with_suffix(".timeout").write_text("timeout", encoding="utf-8")
            print(f"[{i}/{len(pending)}] TIMEOUT {unit['task_id']} {unit['config']} r{unit['repeat']}")
            log.warning(f"[{i}/{len(pending)}] TIMEOUT(>{UNIT_TIMEOUT_S}s) {unit['task_id']} "
                        f"{unit['config']} r{unit['repeat']}")

    print(f"\n完成：{len(pending) - len(failures)}/{len(pending)}，失败 {len(failures)}，"
          f"总耗时 {(time.time()-t0)/60:.1f} min")
    log.info(f"完成：{len(pending) - len(failures)}/{len(pending)}，失败 {len(failures)}，"
             f"总耗时 {(time.time()-t0)/60:.1f} min")
    if failures:
        (out_dir / "_failures.json").write_text(json.dumps(failures, ensure_ascii=False, indent=2),
                                                encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
