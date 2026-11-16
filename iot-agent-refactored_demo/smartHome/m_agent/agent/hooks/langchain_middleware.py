from dataclasses import dataclass
from typing import Any

from smartHome.m_agent.agent.utils.privacy_codex import transform_messages, encode_messages, decode_text
from smartHome.m_agent.common.global_config import GLOBALCONFIG
from smartHome.m_agent.common.logger import get_project_logger

# 云端出入站审计日志（DEBUG 级）：记录每次发给云端模型的完整 payload
# （隐私替换前原文与替换后出站文），仅落盘 logs/llm_egress.log，
# 控制台级别为 INFO，因此敏感明文不会刷到终端，只在本地日志文件可查。
_egress_log = get_project_logger("llm_egress")

# 每轮云端往返耗时埋点：before_model 入栈、after_model 出栈配对，嵌套
# 子 agent 后进先出；gap 为本轮开始距上一轮模型响应结束的间隔（≈工具
# 执行+调度）。run_unit 在单元开始前 reset、结束后收集落盘（llm_rounds
# 字段），生产链路仅追加数据、不影响行为。
stage_timings: list[dict[str, Any]] = []
_model_t0_stack: list[float] = []
_last_model_end: float | None = None

# 同参数重复调用熔断：同一 (工具名, 参数) 连续调用到该次数即拦截并返回
# 引导文案，截断"抄示例名/猜惯例名 → 404 → 原参数重试"的空转循环。
# 第二层按「工具×目标实体」计数（ENTITY_REPEAT_TOOL_LIMIT）：堵参数轮换
# 绕过——同一实体换着 service/entity 写法轮换调用（turn_off↔toggle ×
# humidifier↔humidifier.turn_off）同样是空转。豁免幂等的只读查询工具：
# 状态查询重复无害（PT/PR 任务复查是合理行为，C0-C6 皆有误伤实测），
# 熔断它们反而截断查询类任务；实体层阈值 4→8（场景任务对同一实体
# 开→调音量→暂停等多步不同操作是正常序列，4 次太紧）。
REPEAT_TOOL_CALL_LIMIT = 3
ENTITY_REPEAT_TOOL_LIMIT = 8
_REPEAT_EXEMPT_TOOLS = {"tool_get_all_entities_states", "tool_get_states_by_entity_id"}
_tool_call_counts: dict[tuple, int] = {}

import json


def _entity_call_key(name: str, args) -> tuple | None:
    """提取「工具×目标实体」计数键：entity_id 参数或 body JSON 内的 entity_id。"""
    if not isinstance(args, dict):
        return None
    eid = args.get("entity_id")
    if not (isinstance(eid, str) and eid):
        body = args.get("body")
        if isinstance(body, str):
            try:
                payload = json.loads(body)
                eid = payload.get("entity_id") if isinstance(payload, dict) else None
            except Exception:
                eid = None
    if isinstance(eid, str) and eid:
        return (name, f"entity:{eid}")
    return None


def reset_stage_timings() -> None:
    stage_timings.clear()
    _model_t0_stack.clear()
    _tool_call_counts.clear()
    global _last_model_end
    _last_model_end = None



def _fmt_messages(messages) -> str:
    return "\n".join(repr(m) for m in messages)
from langchain.agents.middleware import before_model, after_model, AgentState, before_agent, after_agent, wrap_model_call, wrap_tool_call
from langchain_core.messages import HumanMessage
from langgraph.runtime import Runtime
import time

@dataclass
class AgentContext:
    agent_name: str


def _is_retryable_upstream_unavailable(exc: Exception) -> bool:
    text = str(exc).lower()
    # Only transport failures observed from the configured OpenAI-compatible
    # proxy are repaired. Model/tool/validation failures remain single-shot.
    return any(
        marker in text
        for marker in (
            "upstream_unavailable",
            "上游服务暂时不可用",
            "request timed out",
            "apitimeouterror",
            "get_channel_failed",
            "可用渠道不存在",
        )
    )


def _record_transport_attempt(attempt: int, outcome: str, error: str | None = None) -> None:
    try:
        from smartHome.m_agent.memory import get_demo_memory_runtime

        get_demo_memory_runtime().record_transport_attempt(attempt, outcome, error)
    except Exception:
        pass


@wrap_model_call
def retry_upstream_unavailable(request, handler):
    """Repair one transient upstream failure without replaying Agent tools."""
    try:
        return handler(request)
    except Exception as exc:
        if not _is_retryable_upstream_unavailable(exc):
            raise
        _record_transport_attempt(1, "retryable_failure", f"{type(exc).__name__}:{str(exc)[:300]}")
        time.sleep(0.75)
        try:
            response = handler(request)
        except Exception as retry_exc:
            _record_transport_attempt(2, "failure", f"{type(retry_exc).__name__}:{str(retry_exc)[:300]}")
            raise
        _record_transport_attempt(2, "success")
        return response

@before_agent
def log_before_agent(state: AgentState, runtime: Runtime) -> None:
    GLOBALCONFIG.add_agent_name(runtime.context.agent_name)
    GLOBALCONFIG.print_nested_log("进入 "+runtime.context.agent_name+" ======================================")

@after_agent
def log_after_agent(state: AgentState, runtime: Runtime) -> None:
    GLOBALCONFIG.delete_agent_name(runtime.context.agent_name)


@wrap_tool_call
def decode_tool_args(request, handler):
    """工具执行前解码 args 中的隐私占位符。

    after_model 的解码只更新消息历史（下一轮 LLM 输入），工具节点派发时
    消费的是云端原始 AIMessage——若模型按提示词引导直接返回 @xxx@ 占位符，
    不在此层解码的话占位符会原样进入工具参数（如 GET /api/states/@entity_id_22@
    → 404 循环）。C0/无占位符时 decode_text 为 no-op。
    """
    try:
        from smartHome.m_agent.agent.utils.privacy_codex import transform_obj
        if GLOBALCONFIG.privacy_protection_enabled:
            request.tool_call["args"] = transform_obj(
                request.tool_call.get("args"), decode_text)
    except Exception:
        # 解码失败不得阻断工具执行
        pass

    # 同参数重复调用熔断（解码后计数，相同占位符视为相同语义调用）
    # ＋「工具×目标实体」第二层计数（堵参数轮换绕过）
    name = request.tool_call.get("name", "")
    if name and name not in _REPEAT_EXEMPT_TOOLS:
        args = request.tool_call.get("args")
        try:
            key = (name, json.dumps(args, ensure_ascii=False,
                                    sort_keys=True, default=str))
        except Exception:
            key = (name, repr(args))
        seen = _tool_call_counts.get(key, 0) + 1
        _tool_call_counts[key] = seen

        entity_key = _entity_call_key(name, args)
        entity_seen = 0
        if entity_key is not None:
            entity_seen = _tool_call_counts.get(entity_key, 0) + 1
            _tool_call_counts[entity_key] = entity_seen

        if seen >= REPEAT_TOOL_CALL_LIMIT or entity_seen >= ENTITY_REPEAT_TOOL_LIMIT:
            if name == "query_tool":
                raise RuntimeError(
                    f"已以相同关键词调用记忆库查询 {seen} 次且均无结果，已熔断。"
                    "记忆库不存放实体 ID/设备注册信息，请勿再次查询记忆库；"
                    "请直接使用 tool_filter 返回的候选实体集中的实体执行任务。")
            target_hint = ""
            if entity_key is not None:
                target_hint = f"（目标实体 {entity_key[1]} 已被以不同参数调用 {entity_seen} 次）"
            raise RuntimeError(
                f"工具 {name} 已以完全相同的参数调用 {seen} 次，已熔断不再执行。{target_hint}"
                "该实体/查询大概率不存在：请调用 tool_get_all_entities_states "
                "获取当前环境的真实实体列表，并原样引用其中的实体 ID（@xxx@ 占位符）；"
                "禁止猜测、编造或使用示例中的 ID。")
    return handler(request)

@before_model
def log_before(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    _now = time.perf_counter()
    global _last_model_end
    if _last_model_end is not None:
        stage_timings.append({
            "agent": getattr(runtime.context, "agent_name", "unknown"),
            "phase": "gap_since_last_model",
            "s": round(_now - _last_model_end, 4),
        })
    _model_t0_stack.append(_now)

    message = state['messages'][-1]
    s = repr(message)
    GLOBALCONFIG.print_nested_log(s)

    messages = state["messages"]
    # 智谱 GLM 等严格校验 messages 的 provider 不接受“仅 system 消息”的请求；
    # 本仓库各子 agent 均以 system-only 输入启动，这里统一补一条最小 user
    # 消息，保证消息序列对所有 provider 合法（对宽容 provider 无行为影响）。
    needs_user_padding = bool(messages) and not any(isinstance(m, HumanMessage) for m in messages)
    if needs_user_padding:
        messages = list(messages) + [HumanMessage(content="请根据上述系统指令开始执行任务。")]
        GLOBALCONFIG.print_nested_log("已补充 user 消息以满足 provider 的 messages 校验")

    if(GLOBALCONFIG.privacy_protection_enabled):
        _egress_log.debug("[出站-替换前] 发送给云端模型的原始 payload（含敏感明文，仅本地落盘）:\n%s",
                          _fmt_messages(messages))
        encoded_messages = encode_messages(messages)
        _egress_log.debug("[出站-替换后] 实际出站 payload（敏感值已替换为占位符）:\n%s",
                          _fmt_messages(encoded_messages))
        # 关键：返回更新后的 state
        return {"messages": encoded_messages}
    if needs_user_padding:
        return {"messages": messages}
    return None

@after_model
def log_response(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    _now = time.perf_counter()
    global _last_model_end
    if _model_t0_stack:
        stage_timings.append({
            "agent": getattr(runtime.context, "agent_name", "unknown"),
            "phase": "model_round",
            "s": round(_now - _model_t0_stack.pop(), 4),
        })
    _last_model_end = _now

    message=state['messages'][-1]
    # The product runtime owns task-scoped audit state; importing lazily avoids
    # a module cycle while preserving the unmodified Agent execution path.
    try:
        from smartHome.m_agent.memory import get_demo_memory_runtime

        get_demo_memory_runtime().record_llm_response(message)
    except Exception:
        # Telemetry must not alter the behavior of a product Agent request.
        pass
    # 进程级 token 统计：不依赖任务上下文，任何入口的每次模型响应都计数，
    # 进程退出时自动打印摘要（同样不得影响 Agent 行为）。
    try:
        from smartHome.m_agent.common.token_tracker import get_token_tracker

        get_token_tracker().record(message, getattr(runtime.context, "agent_name", "unknown"))
    except Exception:
        pass
    s=repr(message)
    GLOBALCONFIG.print_nested_log(s)

    if (GLOBALCONFIG.privacy_protection_enabled):
        messages = state["messages"]

        decoded_messages = transform_messages(messages, decode_text)

        _egress_log.debug("[入站-解码后] 云端模型响应（占位符已还原）:\n%s",
                          _fmt_messages(decoded_messages))
        return {"messages": decoded_messages}
    return None
