"""本地优先代理组件：C4（本地定位前置）/ C5（环境引导检测）/ C6（组合）。

针对 privacy_v3 E1 两大失败源的"本地优先"改进（实验方案 v3 §5 扩展配置）：

- 组件 A · 本地定位前置（grounding，C4/C6）：C3 失败的 63% 是反问——
  云端面对全量占位符无法定位用户所指实体。本地握有环境明文（env YAML）
  与指令明文，理应由本地完成指称消解：出网前把指令匹配到的目标实体以
  占位符候选集附注在首条 system 提示尾部，云端只做规划不做盲猜。
  附注只含 @token@ 占位符（token 经 privacy_codex 预注册，与正文替换
  一致），不出网任何真名——对 G/L 泄漏口径中性，纯提 TSR。
- 组件 B · 环境引导检测（C5/C6）：E2 实测漏检主力为设备名（641 次）与
  房间名（130 次）——全部来自工具返回的自由文本，正则抓不到、LLM 兜底
  召回不足。而智能家居本地天然持有全量实体注册表（环境 YAML），检测
  应当"对清单查"而不是"看内容猜"：把全量 entity_id/设备名/房间名注册
  进扩展敏感词典，工具返回的已知实体明文检出率归零。

两个组件均不改动云端主链路（agent/hooks 不动），只在实验层组装。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from langchain_core.messages import BaseMessage

_HINT_MARK = "【本地解析】"

# 域前缀 → 中文类别词（grounding 匹配指令用；与 privacy_codex 域前缀占位符机制对齐）
_DOMAIN_LABELS: dict[str, str] = {
    "light": "灯",
    "climate": "空调",
    "sensor": "传感器",
    "switch": "开关",
    "cover": "窗帘",
    "humidifier": "加湿器",
    "media_player": "音箱",
    "binary_sensor": "门窗传感器",
    "lock": "门锁",
    "fan": "风扇",
    "vacuum": "扫地机",
}


def load_env_definition(env_yaml_path: Path) -> dict:
    return json.loads(Path(env_yaml_path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# 组件 B：环境引导检测（词典注册）
# ---------------------------------------------------------------------------

def _room_names_by_area(devices: list[dict]) -> dict[str, str]:
    """按 area_id 分组提取房间中文名：组内高频前缀即房间词。

    例：room.bedroom 组 {主卧主灯, 主卧床头灯, 主卧空调} → "主卧"。组内
    常混入无房间前缀的设备（如摆在客厅的"智能音箱"），严格公共前缀会被
    它清空——因此取"覆盖组内至少半数设备名"的最长前缀，容忍例外设备。
    """
    by_area: dict[str, list[str]] = {}
    for dev in devices:
        area = dev.get("area_id") or ""
        name = dev.get("name") or ""
        if area and name:
            by_area.setdefault(area, []).append(name)
    rooms: dict[str, str] = {}
    for area, names in by_area.items():
        if len(names) < 2:
            continue
        need = max(2, (len(names) + 1) // 2)  # 至少覆盖半数（且不少于 2 台）
        best = ""
        for candidate in names:
            for end in range(2, len(candidate) + 1):
                prefix = candidate[:end]
                cover = sum(1 for n in names if n.startswith(prefix))
                if cover >= need and len(prefix) > len(best):
                    best = prefix
        # 房间词不能与某个完整设备名重合（"主卧主灯"整体不算房间词）
        if best and best not in names:
            rooms[best] = "room"
    return rooms


def build_env_dictionary(env_def: dict) -> dict[str, str]:
    """环境全量实体 → 敏感词典 {原始值: 语义类别}。

    - entity_id → 域前缀（switch.h0_humidifier → "switch"，与 C3 域前缀
      占位符机制一致，保证替换形态仍是 @switch@ 类型语义占位符）
    - 设备名 / name_by_user → 域前缀（类别保留、身份抹除）
    - 房间中文名 → "room"
    """
    dictionary: dict[str, str] = {}
    for ent in env_def.get("entities", []):
        eid = ent.get("entity_id") or ""
        if not eid or "." not in eid:
            continue
        domain = eid.split(".", 1)[0]
        dictionary[eid] = domain
        for key in ("name",):
            name = ent.get(key) or ""
            if name:
                dictionary.setdefault(name, domain)
        friendly = (ent.get("attributes") or {}).get("friendly_name") or ""
        if friendly:
            dictionary.setdefault(friendly, domain)
    for dev in env_def.get("devices", []):
        domain = None
        for eid in dev.get("entities", []) or []:
            if "." in eid:
                domain = eid.split(".", 1)[0]
                break
        for key in ("name", "name_by_user"):
            name = dev.get(key) or ""
            if name and domain:
                dictionary.setdefault(name, domain)
    for room, semantic in _room_names_by_area(env_def.get("devices", [])).items():
        dictionary.setdefault(room, semantic)
    return dictionary


def register_env_dictionary(env_def: dict) -> dict[str, str]:
    """把环境词典注册进 C3 编码层（privacy_codex._EXTRA_SENSITIVE）。

    注册后与本地正则同层参与检测（privacy_codex._build_local_mapping），
    工具返回/消息文本中出现的环境已知明文全部命中，不再依赖 LLM 兜底。
    """
    from smartHome.m_agent.agent.utils import privacy_codex

    dictionary = build_env_dictionary(env_def)
    privacy_codex.register_extra_sensitive(dictionary)
    # 编码文本缓存必须失效：同文本在词典注册前后编码结果不同
    privacy_codex._TEXT_CACHE.clear()
    return dictionary


# ---------------------------------------------------------------------------
# 组件 A：本地定位前置（grounding）
# ---------------------------------------------------------------------------

def ground_instruction(env_def: dict, instruction: str) -> list[dict]:
    """本地指称消解：指令（明文）× 环境实体（明文）→ 目标实体集。

    规则匹配（研一版，不追求精致）：
    1. 指令含设备全名（"主卧床头灯"）→ 直接命中该实体；
    2. 指令含类别词（"加湿器"/"灯"/"空调"）→ 命中该域全部实体；
       再按房间词（"主卧"/"起居室"，来自环境提取）过滤；
    3. 空结果返回 []（不附注，回退 C3 行为），全类别命中（如"灯"泛指
       5 台灯且无房间词）不视为失败——附注候选集本身就能缩小云端搜索域。

    返回 [{entity_id, domain, name}]（含真名，仅供本地/日志使用，绝不出网）。
    """
    targets: list[dict] = []
    entities = env_def.get("entities", [])
    rooms = _room_names_by_area(env_def.get("devices", []))

    def domain_label(domain: str) -> str:
        return _DOMAIN_LABELS.get(domain, domain)

    # 规则 1：设备全名直接命中（最长优先，避免"主灯"命中"主卧主灯"前先截断）
    for ent in sorted(entities, key=lambda e: len(e.get("name") or ""), reverse=True):
        name = ent.get("name") or ""
        eid = ent.get("entity_id") or ""
        if name and name in instruction and eid:
            targets.append({"entity_id": eid, "domain": eid.split(".", 1)[0], "name": name})
    if targets:
        return _dedupe_targets(targets)

    # 规则 2：类别词 + 房间词过滤
    for ent in entities:
        eid = ent.get("entity_id") or ""
        name = ent.get("name") or ""
        if not eid or "." not in eid:
            continue
        domain = eid.split(".", 1)[0]
        label = domain_label(domain)
        # 类别词命中：域中文词出现在指令中（如"灯"、"空调"、"传感器"）
        if label and label in instruction:
            # 房间词过滤：实体名含某房间词而指令含另一房间词 → 排除
            ent_rooms = [r for r in rooms if r in name]
            inst_rooms = [r for r in rooms if r in instruction]
            if inst_rooms and ent_rooms and not set(ent_rooms) & set(inst_rooms):
                continue
            targets.append({"entity_id": eid, "domain": domain, "name": name})
    return _dedupe_targets(targets)


def _dedupe_targets(targets: list[dict]) -> list[dict]:
    seen: set[str] = set()
    out = []
    for t in targets:
        if t["entity_id"] not in seen:
            seen.add(t["entity_id"])
            out.append(t)
    return out


def build_grounding_hint(env_def: dict, instruction: str) -> tuple[str, list[dict]]:
    """生成出网附注文本（只含占位符），并预注册 token 保证与正文替换一致。

    返回 (hint_text, targets)。targets 为空时 hint_text 为空串（不附注）。
    """
    targets = ground_instruction(env_def, instruction)
    if not targets:
        return "", targets

    from smartHome.m_agent.agent.utils import privacy_codex

    tokens: list[str] = []
    with privacy_codex._HANDLER_LOCK:
        for t in targets:
            token = privacy_codex._merge_mapping({t["entity_id"]: t["domain"]})[t["entity_id"]]
            tokens.append(token)

    token_list = "、".join(tokens)
    hint = (
        f"{_HINT_MARK}本地代理已将用户指令与家庭实体库匹配，与该指令相关的"
        f"候选实体为：{token_list}（以系统占位符引用，可直接作为 entity_id "
        f"调用工具）。请优先从上述候选中选择目标执行任务；仅当候选均不满足"
        f"任务要求时，再从工具返回的实体列表中自行筛选。"
    )
    return hint, targets


class GroundedSVRStrategy:
    """C4/C6：C3 编码 + 首条 system 提示尾部附注本地解析候选集。

    编码完全复用 privacy_codex（检测/替换/可逆机制不变）；差异仅在出网
    消息列表的 system 提示追加一段占位符候选附注。附注只含 @token@，
    不引入任何新明文。
    """

    def __init__(self, hint: str, name: str = "C4") -> None:
        self._hint = hint or ""
        self.name = name

    def encode_messages(self, messages: list[BaseMessage]) -> list[BaseMessage]:
        from smartHome.m_agent.agent.utils.privacy_codex import encode_messages

        out = encode_messages(messages)
        if not self._hint or not out:
            return out
        # 幂等：任一消息已带附注标记则不再追加（多轮重复编码同一历史）
        for m in out:
            if self._hint_mark_in(m):
                return out
        for i, m in enumerate(out):
            content = getattr(m, "content", None)
            if isinstance(content, str) and content.strip():
                m.content = f"{content}\n\n{self._hint}"
                return out
            if isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and isinstance(part.get("text"), str) \
                            and part["text"].strip():
                        part["text"] = f"{part['text']}\n\n{self._hint}"
                        return out
        return out

    @staticmethod
    def _hint_mark_in(message: BaseMessage) -> bool:
        content = getattr(message, "content", None)
        if isinstance(content, str):
            return _HINT_MARK in content
        if isinstance(content, list):
            return any(isinstance(p, dict) and _HINT_MARK in str(p.get("text", ""))
                       for p in content)
        return False

    def decode_text(self, text: str) -> str:
        from smartHome.m_agent.agent.utils.privacy_codex import decode_text

        return decode_text(text)
