"""Spec-driven, server-authoritative `--!strict` Roblox Luau Gameplay System Constructor.

Pairs directly with `ui_constructor.py` (`ForgeUI`) and `production_assembler.py`
(`Contracts.luau`) to generate exploit-resistant, rate-limited, leak-free Luau server
systems across 6 high-demand Roblox game archetypes:
  - `sprint_stamina_flashlight`: Server-validated sprint speed, stamina regen, battery drain
  - `horror_stalker_ai`: Server NPC Patrol -> Investigate -> Chase -> Attack state machine
  - `shop_economy`: Race-safe `pcall(UpdateAsync)` ledger + server-side price table
  - `inventory_service`: Atomic slot/stack inventory with validated Equip/Use/Drop
  - `combat_melee_ranged`: Server raycast/distance-validated hit & weapon damage table
  - `round_wave_loop`: Intermission -> Active Round -> Cleanup match controller
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

from .production_evaluators import evaluate_gameplay_system

GAMEPLAY_ARCHETYPES: tuple[str, ...] = (
    "sprint_stamina_flashlight",
    "horror_stalker_ai",
    "shop_economy",
    "inventory_service",
    "combat_melee_ranged",
    "round_wave_loop",
)

_ID_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")

GAMEPLAY_SPEC_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["title", "player_state", "remotes"],
    "additionalProperties": False,
    "properties": {
        "title": {"type": "string", "minLength": 1, "maxLength": 120},
        "remote_folder": {"type": "string", "pattern": "^[A-Za-z_][A-Za-z0-9_]{0,63}$"},
        "player_state": {
            "type": "array",
            "minItems": 1,
            "maxItems": 16,
            "items": {
                "type": "object",
                "required": ["id", "kind", "default"],
                "additionalProperties": False,
                "properties": {
                    "id": {"type": "string", "pattern": "^[A-Za-z_][A-Za-z0-9_]{0,63}$"},
                    "kind": {"type": "string", "enum": ["number", "boolean", "string"]},
                    "default": {},
                    "min": {"type": "number"},
                    "max": {"type": "number"},
                    "allowed": {"type": "array", "items": {"type": "string"}},
                    "attribute": {"type": "boolean"},
                    "leaderstat": {"type": "boolean"},
                },
            },
        },
        "remotes": {
            "type": "array",
            "minItems": 1,
            "maxItems": 12,
            "items": {
                "type": "object",
                "required": ["name", "effects"],
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string", "pattern": "^[A-Za-z_][A-Za-z0-9_]{0,63}$"},
                    "cooldown_s": {"type": "number", "minimum": 0.05, "maximum": 60.0},
                    "args": {
                        "type": "array",
                        "maxItems": 6,
                        "items": {
                            "type": "object",
                            "required": ["name", "kind"],
                            "additionalProperties": False,
                            "properties": {
                                "name": {"type": "string", "pattern": "^[A-Za-z_][A-Za-z0-9_]{0,63}$"},
                                "kind": {"type": "string", "enum": ["number", "boolean", "string"]},
                                "min": {"type": "number"},
                                "max": {"type": "number"},
                                "allowed": {"type": "array", "items": {"type": "string"}},
                            },
                        },
                    },
                    "effects": {
                        "type": "array",
                        "minItems": 1,
                        "maxItems": 10,
                        "items": {
                            "type": "object",
                            "required": ["op"],
                            "additionalProperties": False,
                            "properties": {
                                "op": {"type": "string", "enum": ["set", "add", "toggle", "catalog_purchase"]},
                                "field": {"type": "string"},
                                "value": {},
                                "from_arg": {"type": "string"},
                                "require_field": {"type": "string"},
                                "require_min": {"type": "number"},
                                "require_eq": {},
                                "arg": {"type": "string"},
                                "cost_field": {"type": "string"},
                                "reward_field": {"type": "string"},
                                "catalog": {"type": "object"},
                            },
                        },
                    },
                    "broadcast_remote": {"type": "string"},
                },
            },
        },
        "tick": {
            "type": "object",
            "required": ["interval_s", "rules"],
            "additionalProperties": False,
            "properties": {
                "interval_s": {"type": "number", "minimum": 0.1, "maximum": 60.0},
                "rules": {
                    "type": "array",
                    "minItems": 1,
                    "maxItems": 10,
                    "items": {
                        "type": "object",
                        "required": ["field", "delta"],
                        "additionalProperties": False,
                        "properties": {
                            "field": {"type": "string"},
                            "delta": {"type": "number"},
                            "when_field": {"type": "string"},
                            "when_eq": {},
                        },
                    },
                },
            },
        },
        "persistence": {
            "type": "object",
            "required": ["datastore", "fields"],
            "additionalProperties": False,
            "properties": {
                "datastore": {"type": "string", "minLength": 1, "maxLength": 50},
                "key_prefix": {"type": "string", "minLength": 1, "maxLength": 32},
                "fields": {"type": "array", "minItems": 1, "maxItems": 16, "items": {"type": "string"}},
            },
        },
    },
}

GAMEPLAY_SPEC_EXAMPLE: dict[str, Any] = {
    "title": "Deep Dive Oxygen & Salvage System",
    "remote_folder": "GameForgeRemotes",
    "player_state": [
        {"id": "Oxygen", "kind": "number", "default": 100, "min": 0, "max": 100, "attribute": True},
        {"id": "Diving", "kind": "boolean", "default": False, "attribute": True},
        {"id": "Salvage", "kind": "number", "default": 0, "min": 0, "max": 100000, "attribute": True, "leaderstat": True},
        {"id": "GearTier", "kind": "number", "default": 1, "min": 1, "max": 5, "attribute": True},
    ],
    "remotes": [
        {
            "name": "ToggleDive",
            "cooldown_s": 0.25,
            "args": [{"name": "active", "kind": "boolean"}],
            "effects": [{"op": "set", "field": "Diving", "from_arg": "active"}],
        },
        {
            "name": "CollectSalvage",
            "cooldown_s": 0.5,
            "effects": [
                {"op": "add", "field": "Salvage", "value": 25, "require_field": "Diving", "require_eq": True},
            ],
        },
        {
            "name": "UpgradeGear",
            "cooldown_s": 0.5,
            "args": [{"name": "itemId", "kind": "string", "allowed": ["rebreather", "suit_mk2"]}],
            "effects": [
                {
                    "op": "catalog_purchase",
                    "arg": "itemId",
                    "cost_field": "Salvage",
                    "reward_field": "GearTier",
                    "catalog": {
                        "rebreather": {"cost": 50, "reward": 1},
                        "suit_mk2": {"cost": 120, "reward": 1},
                    },
                }
            ],
        },
    ],
    "tick": {
        "interval_s": 1.0,
        "rules": [
            {"field": "Oxygen", "delta": -4, "when_field": "Diving", "when_eq": True},
            {"field": "Oxygen", "delta": 10, "when_field": "Diving", "when_eq": False},
        ],
    },
    "persistence": {
        "datastore": "DeepDiveSalvage_v1",
        "key_prefix": "diver_",
        "fields": ["Salvage", "GearTier"],
    },
}


def _is_finite_num(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _luau_lit(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if _is_finite_num(value):
        return repr(int(value) if isinstance(value, int) else float(value))
    if isinstance(value, str):
        if re.search(r"[\x00-\x1f\ud800-\udfff]", value):
            raise ValueError("String literal contains control or surrogate characters")
        return json.dumps(value, ensure_ascii=False)
    raise ValueError(f"Unsupported Luau literal value: {value!r}")


def _check_fields(obj: Any, allowed: tuple[str, ...] | dict[str, Any], label: str) -> None:
    if not isinstance(obj, dict):
        raise ValueError(f"Expected object for {label}")
    unknown = sorted(set(obj) - set(allowed))
    if unknown:
        raise ValueError(f"Unknown fields in {label}: {unknown}")


def _valid_id(val: Any, label: str) -> str:
    if not isinstance(val, str) or not _ID_RE.fullmatch(val):
        raise ValueError(f"Invalid identifier for {label}: {val!r}")
    return val


def _compile_custom_gameplay(
    spec: dict[str, Any],
    *,
    sys_name: str,
    remote_folder: str,
    required_remotes: list[str] | None,
) -> tuple[str, list[str]]:
    _check_fields(spec, GAMEPLAY_SPEC_SCHEMA["properties"], "gameplay_spec")
    title = spec.get("title")
    if not isinstance(title, str) or not title.strip() or len(title) > 120 or re.search(r"[\x00-\x1f\ud800-\udfff]", title):
        raise ValueError("gameplay_spec.title must be 1-120 printable characters")
    folder = _valid_id(spec.get("remote_folder", remote_folder), "remote_folder")

    raw_states = spec.get("player_state")
    if not isinstance(raw_states, list) or not 1 <= len(raw_states) <= 16:
        raise ValueError("gameplay_spec.player_state must contain 1-16 fields")
    state_map: dict[str, dict[str, Any]] = {}
    state_list: list[dict[str, Any]] = []
    for idx, st in enumerate(raw_states):
        _check_fields(st, GAMEPLAY_SPEC_SCHEMA["properties"]["player_state"]["items"]["properties"], f"player_state[{idx}]")
        fid = _valid_id(st.get("id"), f"player_state[{idx}].id")
        if fid in state_map:
            raise ValueError(f"Duplicate player_state field '{fid}'")
        kind = st.get("kind")
        if kind not in ("number", "boolean", "string"):
            raise ValueError(f"Invalid kind for player_state '{fid}': {kind!r}")
        if "default" not in st:
            raise ValueError(f"player_state '{fid}' requires default")
        default = st["default"]
        entry: dict[str, Any] = {
            "id": fid,
            "kind": kind,
            "default": default,
            "attribute": bool(st.get("attribute", True)),
            "leaderstat": bool(st.get("leaderstat", False)),
        }
        if kind == "number":
            if not _is_finite_num(default):
                raise ValueError(f"Numeric player_state '{fid}' requires finite numeric default")
            lo = st.get("min")
            hi = st.get("max")
            if lo is not None and not _is_finite_num(lo):
                raise ValueError(f"Invalid min for player_state '{fid}'")
            if hi is not None and not _is_finite_num(hi):
                raise ValueError(f"Invalid max for player_state '{fid}'")
            if lo is not None and hi is not None and float(lo) > float(hi):
                raise ValueError(f"min > max for player_state '{fid}'")
            if lo is not None and float(default) < float(lo):
                raise ValueError(f"default < min for player_state '{fid}'")
            if hi is not None and float(default) > float(hi):
                raise ValueError(f"default > max for player_state '{fid}'")
            entry["min"] = float(lo) if lo is not None else None
            entry["max"] = float(hi) if hi is not None else None
        elif kind == "boolean":
            if not isinstance(default, bool):
                raise ValueError(f"Boolean player_state '{fid}' requires boolean default")
        else:
            if not isinstance(default, str) or len(default) > 120:
                raise ValueError(f"String player_state '{fid}' requires string default")
            allowed = st.get("allowed")
            if allowed is not None:
                if not isinstance(allowed, list) or not allowed or not all(isinstance(a, str) and 1 <= len(a) <= 64 for a in allowed):
                    raise ValueError(f"Invalid allowed list for player_state '{fid}'")
                if default not in allowed:
                    raise ValueError(f"default for player_state '{fid}' must be in allowed")
                entry["allowed"] = list(dict.fromkeys(allowed))
        state_map[fid] = entry
        state_list.append(entry)

    raw_remotes = spec.get("remotes")
    if not isinstance(raw_remotes, list) or not 1 <= len(raw_remotes) <= 12:
        raise ValueError("gameplay_spec.remotes must contain 1-12 remote handlers")

    bound_remotes: list[str] = []
    seen_remotes: set[str] = set()
    handler_blocks: list[str] = []
    broadcast_remotes: list[str] = []

    for ridx, rem in enumerate(raw_remotes):
        _check_fields(rem, GAMEPLAY_SPEC_SCHEMA["properties"]["remotes"]["items"]["properties"], f"remotes[{ridx}]")
        rname = _valid_id(rem.get("name"), f"remotes[{ridx}].name")
        if rname in seen_remotes:
            raise ValueError(f"Duplicate remote handler '{rname}'")
        seen_remotes.add(rname)
        bound_remotes.append(rname)
        cd = rem.get("cooldown_s", 0.2)
        if not _is_finite_num(cd) or not (0.05 <= float(cd) <= 60.0):
            raise ValueError(f"cooldown_s for remote '{rname}' must be in [0.05, 60.0]")

        bcast = rem.get("broadcast_remote")
        if bcast is not None:
            bcast = _valid_id(bcast, f"remotes[{ridx}].broadcast_remote")
            if bcast not in broadcast_remotes:
                broadcast_remotes.append(bcast)

        raw_args = rem.get("args", [])
        if not isinstance(raw_args, list) or len(raw_args) > 6:
            raise ValueError(f"remotes[{ridx}].args must have 0-6 entries")
        arg_map: dict[str, dict[str, Any]] = {}
        param_sig: list[str] = ["player: Player"]
        val_lines: list[str] = []
        for aidx, arg in enumerate(raw_args):
            _check_fields(arg, GAMEPLAY_SPEC_SCHEMA["properties"]["remotes"]["items"]["properties"]["args"]["items"]["properties"], f"remotes[{ridx}].args[{aidx}]")
            aname = _valid_id(arg.get("name"), f"remotes[{ridx}].args[{aidx}].name")
            if aname in arg_map:
                raise ValueError(f"Duplicate arg '{aname}' in remote '{rname}'")
            akind = arg.get("kind")
            if akind not in ("number", "boolean", "string"):
                raise ValueError(f"Invalid arg kind for '{rname}.{aname}'")
            vvar = f"arg_{aname}"
            param_sig.append(f"{vvar}: unknown")
            if akind == "number":
                alo, ahi = arg.get("min"), arg.get("max")
                if not _is_finite_num(alo) or not _is_finite_num(ahi) or float(alo) > float(ahi):
                    raise ValueError(f"Numeric remote arg '{rname}.{aname}' requires finite min <= max bounds")
                val_lines.append(f'    if typeof({vvar}) ~= "number" or not math.isfinite({vvar}) then return end')
                val_lines.append(f"    local val_{aname}: number = math.clamp({vvar}, {_luau_lit(float(alo))}, {_luau_lit(float(ahi))})")
            elif akind == "boolean":
                val_lines.append(f'    if typeof({vvar}) ~= "boolean" then return end')
                val_lines.append(f"    local val_{aname}: boolean = {vvar}")
            else:
                allowed = arg.get("allowed")
                if not isinstance(allowed, list) or not allowed or not all(isinstance(a, str) and 1 <= len(a) <= 64 for a in allowed):
                    raise ValueError(f"String remote arg '{rname}.{aname}' requires non-empty allowed list")
                cond = " and ".join(f"{vvar} ~= {_luau_lit(a)}" for a in dict.fromkeys(allowed))
                val_lines.append(f'    if typeof({vvar}) ~= "string" then return end')
                val_lines.append(f"    if {cond} then return end")
                val_lines.append(f"    local val_{aname}: string = {vvar}")
            arg_map[aname] = {"kind": akind, "allowed": arg.get("allowed"), "min": arg.get("min"), "max": arg.get("max")}

        raw_effects = rem.get("effects")
        if not isinstance(raw_effects, list) or not 1 <= len(raw_effects) <= 10:
            raise ValueError(f"Remote '{rname}' requires 1-10 effects")
        eff_lines: list[str] = []
        for eidx, eff in enumerate(raw_effects):
            _check_fields(eff, GAMEPLAY_SPEC_SCHEMA["properties"]["remotes"]["items"]["properties"]["effects"]["items"]["properties"], f"remotes[{ridx}].effects[{eidx}]")
            op = eff.get("op")
            guard_conds: list[str] = []
            if "require_field" in eff:
                rf = _valid_id(eff["require_field"], f"{rname}.effects[{eidx}].require_field")
                if rf not in state_map:
                    raise ValueError(f"Unknown require_field '{rf}' in remote '{rname}'")
                if "require_min" in eff:
                    if state_map[rf]["kind"] != "number" or not _is_finite_num(eff["require_min"]):
                        raise ValueError(f"require_min on '{rf}' requires numeric field and finite number")
                    guard_conds.append(f"(st[{_luau_lit(rf)}] :: number) >= {_luau_lit(eff['require_min'])}")
                if "require_eq" in eff:
                    guard_conds.append(f"st[{_luau_lit(rf)}] == {_luau_lit(eff['require_eq'])}")
                if not guard_conds:
                    raise ValueError(f"require_field '{rf}' needs require_min or require_eq")

            indent = "        " if guard_conds else "    "
            body: list[str] = []
            if op == "set":
                fid = _valid_id(eff.get("field"), f"{rname}.effects[{eidx}].field")
                if fid not in state_map:
                    raise ValueError(f"Unknown field '{fid}' in remote '{rname}'")
                fdef = state_map[fid]
                if "from_arg" in eff:
                    if fdef["leaderstat"]:
                        raise ValueError(f"Refusing to set leaderstat field '{fid}' directly from client arg")
                    an = _valid_id(eff["from_arg"], f"{rname}.effects[{eidx}].from_arg")
                    if an not in arg_map or arg_map[an]["kind"] != fdef["kind"]:
                        raise ValueError(f"from_arg '{an}' must exist and match kind of '{fid}'")
                    rhs = f"val_{an}"
                elif "value" in eff:
                    val = eff["value"]
                    if fdef["kind"] == "number" and not _is_finite_num(val):
                        raise ValueError(f"Numeric set on '{fid}' requires finite value")
                    if fdef["kind"] == "boolean" and not isinstance(val, bool):
                        raise ValueError(f"Boolean set on '{fid}' requires boolean value")
                    if fdef["kind"] == "string" and not isinstance(val, str):
                        raise ValueError(f"String set on '{fid}' requires string value")
                    rhs = _luau_lit(val)
                else:
                    raise ValueError(f"set effect on '{fid}' needs value or from_arg")
                body.append(f"{indent}st[{_luau_lit(fid)}] = {rhs}")
            elif op == "add":
                fid = _valid_id(eff.get("field"), f"{rname}.effects[{eidx}].field")
                if fid not in state_map or state_map[fid]["kind"] != "number":
                    raise ValueError(f"add effect requires numeric state field '{fid}'")
                if "from_arg" in eff:
                    raise ValueError("add effect does not accept raw client from_arg; use server value or catalog_purchase")
                if not _is_finite_num(eff.get("value")):
                    raise ValueError(f"add effect on '{fid}' requires finite server-side numeric value")
                body.append(f"{indent}st[{_luau_lit(fid)}] = (st[{_luau_lit(fid)}] :: number) + {_luau_lit(eff['value'])}")
            elif op == "toggle":
                fid = _valid_id(eff.get("field"), f"{rname}.effects[{eidx}].field")
                if fid not in state_map or state_map[fid]["kind"] != "boolean":
                    raise ValueError(f"toggle effect requires boolean state field '{fid}'")
                body.append(f"{indent}st[{_luau_lit(fid)}] = not (st[{_luau_lit(fid)}] :: boolean)")
            elif op == "catalog_purchase":
                an = _valid_id(eff.get("arg"), f"{rname}.effects[{eidx}].arg")
                cf = _valid_id(eff.get("cost_field"), f"{rname}.effects[{eidx}].cost_field")
                rf = _valid_id(eff.get("reward_field"), f"{rname}.effects[{eidx}].reward_field")
                if an not in arg_map or arg_map[an]["kind"] != "string":
                    raise ValueError(f"catalog_purchase arg '{an}' must be a validated string arg")
                if cf not in state_map or state_map[cf]["kind"] != "number":
                    raise ValueError(f"catalog_purchase cost_field '{cf}' must be a numeric state field")
                if rf not in state_map or state_map[rf]["kind"] != "number":
                    raise ValueError(f"catalog_purchase reward_field '{rf}' must be a numeric state field")
                cat = eff.get("catalog")
                if not isinstance(cat, dict) or not 1 <= len(cat) <= 32:
                    raise ValueError(f"catalog_purchase requires 1-32 catalog items")
                cname = f"CATALOG_{ridx}_{eidx}"
                entries = []
                for k, v in cat.items():
                    if not isinstance(k, str) or not 1 <= len(k) <= 64 or not isinstance(v, dict):
                        raise ValueError(f"Invalid catalog item {k!r}")
                    cost, rew = v.get("cost"), v.get("reward")
                    if not _is_finite_num(cost) or float(cost) < 0 or not _is_finite_num(rew) or float(rew) < 0:
                        raise ValueError(f"Catalog item {k!r} requires non-negative finite cost and reward")
                    entries.append(f"[{_luau_lit(k)}] = {{ cost = {_luau_lit(cost)}, reward = {_luau_lit(rew)} }}")
                body.append(f"{indent}local {cname} = {{ {', '.join(entries)} }}")
                body.append(f"{indent}local entry = {cname}[val_{an}]")
                body.append(f"{indent}if entry and (st[{_luau_lit(cf)}] :: number) >= entry.cost then")
                body.append(f"{indent}    st[{_luau_lit(cf)}] = (st[{_luau_lit(cf)}] :: number) - entry.cost")
                body.append(f"{indent}    st[{_luau_lit(rf)}] = (st[{_luau_lit(rf)}] :: number) + entry.reward")
                body.append(f"{indent}end")
            else:
                raise ValueError(f"Unknown effect op: {op!r}")

            if guard_conds:
                eff_lines.append(f"    if {' and '.join(guard_conds)} then")
                eff_lines.extend(body)
                eff_lines.append("    end")
            else:
                eff_lines.extend(body)

        bcast_line = (
            f"\n    rem_{bcast}:FireClient(player, snapshotState(st))"
            if bcast
            else ""
        )
        handler_blocks.append(
            f"""local rem_{rname} = ensureRemote(folder, {_luau_lit(rname)})
rem_{rname}.OnServerEvent:Connect(function({', '.join(param_sig)})
    local st = states[player]
    if not st then return end
    local now = os.clock()
    local prev = lastInput[player][{_luau_lit(rname)}] or 0
    if now - prev < {_luau_lit(float(cd))} then return end
    lastInput[player][{_luau_lit(rname)}] = now
{chr(10).join(val_lines)}
{chr(10).join(eff_lines)}
    syncPlayer(player, st){bcast_line}
end)"""
        )

    for br in broadcast_remotes:
        if br not in bound_remotes:
            bound_remotes.append(br)

    if required_remotes:
        missing = set(required_remotes) - set(bound_remotes)
        if missing:
            raise ValueError(f"gameplay_spec is missing required remotes: {sorted(missing)}")

    # Optional tick loop
    tick_block = ""
    if "tick" in spec:
        tk = spec["tick"]
        _check_fields(tk, GAMEPLAY_SPEC_SCHEMA["properties"]["tick"]["properties"], "tick")
        interval = tk.get("interval_s")
        if not _is_finite_num(interval) or not (0.1 <= float(interval) <= 60.0):
            raise ValueError("tick.interval_s must be in [0.1, 60.0]")
        rules = tk.get("rules")
        if not isinstance(rules, list) or not 1 <= len(rules) <= 10:
            raise ValueError("tick.rules must contain 1-10 rules")
        rule_lines: list[str] = []
        for idx, r in enumerate(rules):
            _check_fields(r, GAMEPLAY_SPEC_SCHEMA["properties"]["tick"]["properties"]["rules"]["items"]["properties"], f"tick.rules[{idx}]")
            fid = _valid_id(r.get("field"), f"tick.rules[{idx}].field")
            if fid not in state_map or state_map[fid]["kind"] != "number":
                raise ValueError(f"tick rule field '{fid}' must be a numeric player_state field")
            if not _is_finite_num(r.get("delta")):
                raise ValueError(f"tick rule delta for '{fid}' must be finite")
            upd = f"st[{_luau_lit(fid)}] = (st[{_luau_lit(fid)}] :: number) + {_luau_lit(r['delta'])}"
            if "when_field" in r:
                wf = _valid_id(r["when_field"], f"tick.rules[{idx}].when_field")
                if wf not in state_map or "when_eq" not in r:
                    raise ValueError(f"Invalid when_field/when_eq in tick.rules[{idx}]")
                rule_lines.append(f"            if st[{_luau_lit(wf)}] == {_luau_lit(r['when_eq'])} then {upd} end")
            else:
                rule_lines.append(f"            {upd}")
        tick_block = f"""
task.spawn(function()
    while true do
        task.wait({_luau_lit(float(interval))})
        for player, st in pairs(states) do
            if player.Parent then
{chr(10).join(rule_lines)}
                syncPlayer(player, st)
            end
        end
    end
end)
"""

    # Optional DataStore persistence
    ds_service = ""
    ds_load = ""
    ds_save_fn = ""
    ds_save_call = ""
    ds_close = ""
    if "persistence" in spec:
        pers = spec["persistence"]
        _check_fields(pers, GAMEPLAY_SPEC_SCHEMA["properties"]["persistence"]["properties"], "persistence")
        ds_name = pers.get("datastore")
        if not isinstance(ds_name, str) or not ds_name.strip() or len(ds_name) > 50 or re.search(r"[\x00-\x1f\ud800-\udfff]", ds_name):
            raise ValueError("Invalid persistence.datastore name")
        prefix = pers.get("key_prefix", "p_")
        if not isinstance(prefix, str) or not prefix.strip() or len(prefix) > 32 or re.search(r"[\x00-\x1f\ud800-\udfff]", prefix):
            raise ValueError("Invalid persistence.key_prefix")
        pfields = pers.get("fields")
        if not isinstance(pfields, list) or not 1 <= len(pfields) <= 16:
            raise ValueError("persistence.fields must list 1-16 state fields")
        for pf in pfields:
            if pf not in state_map:
                raise ValueError(f"persistence field '{pf}' not found in player_state")
        ds_service = 'local DataStoreService = game:GetService("DataStoreService")\nlocal store = DataStoreService:GetDataStore(' + _luau_lit(ds_name) + ")\n"
        load_lines = "\n".join(
            f'            if typeof(saved[{_luau_lit(pf)}]) == {_luau_lit(state_map[pf]["kind"])} then st[{_luau_lit(pf)}] = saved[{_luau_lit(pf)}] end'
            for pf in pfields
        )
        ds_load = f"""    local ok, saved = pcall(function()
        return store:GetAsync({_luau_lit(prefix)} .. tostring(player.UserId))
    end)
    if ok and typeof(saved) == "table" then
{load_lines}
    end"""
        save_lines = "\n".join(f"                merged[{_luau_lit(pf)}] = st[{_luau_lit(pf)}]" for pf in pfields)
        ds_save_fn = f"""local function savePlayer(player: Player, st: {{ [string]: any }})
    pcall(function()
        store:UpdateAsync({_luau_lit(prefix)} .. tostring(player.UserId), function(old)
            local merged: {{ [string]: any }} = if typeof(old) == "table" then old else {{}}
{save_lines}
            return merged
        end)
    end)
end
"""
        ds_save_call = "    if st then savePlayer(player, st) end\n"
        ds_close = """game:BindToClose(function()
    for player, st in pairs(states) do
        savePlayer(player, st)
    end
end)
"""

    default_lines = "\n".join(f"        [{_luau_lit(f['id'])}] = {_luau_lit(f['default'])}," for f in state_list)
    clamp_lines: list[str] = []
    attr_lines: list[str] = []
    ls_create_lines: list[str] = []
    ls_sync_lines: list[str] = []
    has_leaderstats = any(f["leaderstat"] for f in state_list)

    for f in state_list:
        fid = f["id"]
        if f["kind"] == "number":
            lo = f["min"] if f["min"] is not None else -1e9
            hi = f["max"] if f["max"] is not None else 1e9
            clamp_lines.append(f"    st[{_luau_lit(fid)}] = math.clamp(st[{_luau_lit(fid)}] :: number, {_luau_lit(lo)}, {_luau_lit(hi)})")
        if f["attribute"]:
            attr_lines.append(f"    player:SetAttribute({_luau_lit(fid)}, st[{_luau_lit(fid)}])")
        if f["leaderstat"]:
            vcls = "NumberValue" if f["kind"] == "number" else ("BoolValue" if f["kind"] == "boolean" else "StringValue")
            ls_create_lines.append(
                f'    local ls_{fid} = Instance.new("{vcls}")\n'
                f'    ls_{fid}.Name = {_luau_lit(fid)}\n'
                f'    ls_{fid}.Value = st[{_luau_lit(fid)}]\n'
                f'    ls_{fid}.Parent = ls'
            )
            ls_sync_lines.append(
                f'        local v = ls:FindFirstChild({_luau_lit(fid)})\n'
                f'        if v and v:IsA("{vcls}") then v.Value = st[{_luau_lit(fid)}] end'
            )

    ls_init_block = ""
    ls_sync_block = ""
    if has_leaderstats:
        ls_init_block = f"""    local ls = Instance.new("Folder")
    ls.Name = "leaderstats"
    ls.Parent = player
{chr(10).join(ls_create_lines)}"""
        ls_sync_block = f"""    local ls = player:FindFirstChild("leaderstats")
    if ls then
{chr(10).join(ls_sync_lines)}
    end"""

    bcast_decls = "\n".join(
        f"local rem_{br} = ensureRemote(folder, {_luau_lit(br)})"
        for br in broadcast_remotes
        if br not in seen_remotes
    )

    src = f"""--!strict
-- Generated by Game-Forge Custom Gameplay Constructor | System: {title}
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
{ds_service}
local FOLDER_NAME = {_luau_lit(folder)}

local states: {{ [Player]: {{ [string]: any }} }} = {{}}
local lastInput: {{ [Player]: {{ [string]: number }} }} = {{}}

local function ensureRemote(parentFolder: Folder, remoteName: string): RemoteEvent
    local existing = parentFolder:FindFirstChild(remoteName)
    if existing and existing:IsA("RemoteEvent") then
        return existing
    end
    local re = Instance.new("RemoteEvent")
    re.Name = remoteName
    re.Parent = parentFolder
    return re
end

local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) :: Folder?
if not folder then
    folder = Instance.new("Folder")
    folder.Name = FOLDER_NAME
    folder.Parent = ReplicatedStorage
end
assert(folder ~= nil)
{bcast_decls}

local function snapshotState(st: {{ [string]: any }}): {{ [string]: any }}
    local copy: {{ [string]: any }} = {{}}
    for k, v in pairs(st) do
        copy[k] = v
    end
    return copy
end

local function syncPlayer(player: Player, st: {{ [string]: any }})
{chr(10).join(clamp_lines)}
{chr(10).join(attr_lines)}
{ls_sync_block}
end

{ds_save_fn}
local function initPlayer(player: Player)
    local st: {{ [string]: any }} = {{
{default_lines}
    }}
    states[player] = st
    lastInput[player] = {{}}
{ds_load}
{ls_init_block}
    syncPlayer(player, st)
end

Players.PlayerAdded:Connect(initPlayer)
for _, p in ipairs(Players:GetPlayers()) do
    initPlayer(p)
end

Players.PlayerRemoving:Connect(function(player: Player)
    local st = states[player]
{ds_save_call}    states[player] = nil
    lastInput[player] = nil
end)
{ds_close}
{chr(10).join(handler_blocks)}
{tick_block}
return {{ Name = {_luau_lit(sys_name)} }}
"""
    return src, bound_remotes


def _ident(text: str, fallback: str = "ForgeSystem") -> str:
    clean = re.sub(r"[^A-Za-z0-9_]", "", text)
    if not clean or clean[0].isdigit():
        clean = fallback + clean
    return clean


def build_gameplay_module_source(
    archetype: str,
    *,
    name: str | None = None,
    remote_folder: str = "GameForgeRemotes",
    remotes: list[str] | None = None,
    config: dict[str, Any] | None = None,
    gameplay_spec: dict[str, Any] | None = None,
) -> tuple[str, list[str]]:
    """Generate a strict, server-authoritative Luau system script and return `(source, bound_remotes)`."""
    if (archetype == "custom") != (gameplay_spec is not None):
        raise ValueError("Custom gameplay requires gameplay_spec. Preset archetypes do not accept gameplay_spec.")
    if archetype != "custom" and archetype not in GAMEPLAY_ARCHETYPES:
        raise ValueError(f"Unknown gameplay archetype '{archetype}'. Valid: {list(GAMEPLAY_ARCHETYPES)}")
    cfg = config or {}
    sys_name = _ident(name or f"{archetype.title().replace('_', '')}Server")
    if archetype == "custom":
        assert gameplay_spec is not None
        return _compile_custom_gameplay(
            gameplay_spec,
            sys_name=sys_name,
            remote_folder=remote_folder,
            required_remotes=remotes,
        )

    if archetype == "sprint_stamina_flashlight":
        rem_list = list(remotes or ("SprintToggle", "FlashlightToggle"))
        r_sprint = rem_list[0]
        r_light = rem_list[min(1, len(rem_list) - 1)]
        walk_spd = float(cfg.get("walk_speed", 14.0))
        sprint_spd = float(cfg.get("sprint_speed", 22.0))
        src = f"""--!strict
-- Generated by Game-Forge Gameplay Constructor | Archetype: {archetype}
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FOLDER_NAME = {json.dumps(remote_folder)}
local WALK_SPEED = {walk_spd}
local SPRINT_SPEED = {sprint_spd}
local COOLDOWN_S = 0.12

type PlayerState = {{
    sprinting: boolean,
    flashlightOn: boolean,
    stamina: number,
    battery: number,
    lastInput: number,
}}

local states: {{ [Player]: PlayerState }} = {{}}

local function ensureRemote(folder: Folder, remoteName: string): RemoteEvent
    local existing = folder:FindFirstChild(remoteName)
    if existing and existing:IsA("RemoteEvent") then
        return existing
    end
    local re = Instance.new("RemoteEvent")
    re.Name = remoteName
    re.Parent = folder
    return re
end

local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) :: Folder?
if not folder then
    folder = Instance.new("Folder")
    folder.Name = FOLDER_NAME
    folder.Parent = ReplicatedStorage
end
assert(folder ~= nil)

local { _ident(r_sprint) } = ensureRemote(folder, {json.dumps(r_sprint)})
local { _ident(r_light) } = ensureRemote(folder, {json.dumps(r_light)})

local function initPlayer(player: Player)
    states[player] = {{
        sprinting = false,
        flashlightOn = false,
        stamina = 1.0,
        battery = 1.0,
        lastInput = 0,
    }}
    player:SetAttribute("StaminaRatio", 1.0)
    player:SetAttribute("BatteryRatio", 1.0)
    player:SetAttribute("FlashlightActive", false)
end

Players.PlayerAdded:Connect(initPlayer)
for _, p in ipairs(Players:GetPlayers()) do
    initPlayer(p)
end
Players.PlayerRemoving:Connect(function(player: Player)
    states[player] = nil
end)

{ _ident(r_sprint) }.OnServerEvent:Connect(function(player: Player, wantsSprint: unknown)
    if typeof(wantsSprint) ~= "boolean" then
        return
    end
    local st = states[player]
    if not st then
        return
    end
    local now = os.clock()
    if (now - st.lastInput) < COOLDOWN_S then
        return
    end
    st.lastInput = now
    st.sprinting = wantsSprint and st.stamina > 0.12
end)

{ _ident(r_light) }.OnServerEvent:Connect(function(player: Player, wantsLight: unknown)
    if typeof(wantsLight) ~= "boolean" then
        return
    end
    local st = states[player]
    if not st then
        return
    end
    local now = os.clock()
    if (now - st.lastInput) < COOLDOWN_S then
        return
    end
    st.lastInput = now
    st.flashlightOn = wantsLight and st.battery > 0.02
    player:SetAttribute("FlashlightActive", st.flashlightOn)
end)

RunService.Heartbeat:Connect(function(dt: number)
    local step = math.clamp(dt, 0, 0.2)
    for player, st in pairs(states) do
        if st.sprinting then
            st.stamina = math.max(0, st.stamina - step * 0.24)
            if st.stamina <= 0.01 then
                st.sprinting = false
            end
        else
            st.stamina = math.min(1, st.stamina + step * 0.16)
        end
        if st.flashlightOn then
            st.battery = math.max(0, st.battery - step * 0.03)
            if st.battery <= 0.005 then
                st.flashlightOn = false
                player:SetAttribute("FlashlightActive", false)
            end
        end
        local char = player.Character
        local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
        if hum then
            hum.WalkSpeed = if st.sprinting then SPRINT_SPEED else WALK_SPEED
        end
        player:SetAttribute("StaminaRatio", math.floor(st.stamina * 100) / 100)
        player:SetAttribute("BatteryRatio", math.floor(st.battery * 100) / 100)
    end
end)

return {{ Name = {json.dumps(sys_name)} }}
"""
        return src, rem_list

    if archetype == "horror_stalker_ai":
        rem_list = list(remotes or ("StalkerAlert",))
        r_alert = rem_list[0]
        detect_dist = float(cfg.get("detect_distance", 48.0))
        attack_dist = float(cfg.get("attack_distance", 5.5))
        damage = float(cfg.get("attack_damage", 35.0))
        src = f"""--!strict
-- Generated by Game-Forge Gameplay Constructor | Archetype: {archetype}
local CollectionService = game:GetService("CollectionService")
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FOLDER_NAME = {json.dumps(remote_folder)}
local DETECT_DISTANCE = {detect_dist}
local ATTACK_DISTANCE = {attack_dist}
local ATTACK_DAMAGE = {damage}
local ATTACK_COOLDOWN_S = 1.6

type AIState = "Patrol" | "Investigate" | "Chase" | "Attack"

local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) :: Folder?
if not folder then
    folder = Instance.new("Folder")
    folder.Name = FOLDER_NAME
    folder.Parent = ReplicatedStorage
end
assert(folder ~= nil)

local { _ident(r_alert) } = folder:FindFirstChild({json.dumps(r_alert)}) :: RemoteEvent?
if not { _ident(r_alert) } then
    local re = Instance.new("RemoteEvent")
    re.Name = {json.dumps(r_alert)}
    re.Parent = folder
    { _ident(r_alert) } = re
end

local function hasLineOfSight(origin: Vector3, targetPos: Vector3, ignoreModel: Instance): boolean
    local params = RaycastParams.new()
    params.FilterType = Enum.RaycastFilterType.Exclude
    params.FilterDescendantsInstances = {{ ignoreModel }}
    local res = workspace:Raycast(origin, targetPos - origin, params)
    if not res then
        return true
    end
    local hitPlayer = Players:GetPlayerFromCharacter(res.Instance:FindFirstAncestorOfClass("Model"))
    return hitPlayer ~= nil
end

local function attachStalker(npc: Model)
    local hum = npc:FindFirstChildOfClass("Humanoid")
    local root = npc:FindFirstChild("HumanoidRootPart") :: BasePart?
    if not hum or not root then
        return
    end
    local state: AIState = "Patrol"
    local lastAttack = 0.0
    local path = PathfindingService:CreatePath({{ AgentRadius = 2.0, AgentHeight = 6.0, AgentCanJump = false }})

    task.spawn(function()
        while npc.Parent and hum.Health > 0 do
            local bestPlayer: Player? = nil
            local bestDist = DETECT_DISTANCE
            local bestPos: Vector3? = nil

            for _, plr in ipairs(Players:GetPlayers()) do
                local char = plr.Character
                local hrp = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
                local pHum = if char then char:FindFirstChildOfClass("Humanoid") else nil
                if hrp and pHum and pHum.Health > 0 then
                    local d = (hrp.Position - root.Position).Magnitude
                    local pulse = math.clamp(1.0 - (d / DETECT_DISTANCE), 0, 1)
                    plr:SetAttribute("HeartbeatIntensity", math.floor(pulse * 100) / 100)
                    if d < bestDist and hasLineOfSight(root.Position + Vector3.new(0, 2, 0), hrp.Position + Vector3.new(0, 1.5, 0), npc) then
                        bestDist = d
                        bestPlayer = plr
                        bestPos = hrp.Position
                    end
                end
            end

            if bestPlayer and bestPos then
                if bestDist <= ATTACK_DISTANCE then
                    state = "Attack"
                    local now = os.clock()
                    if (now - lastAttack) >= ATTACK_COOLDOWN_S then
                        lastAttack = now
                        local char = bestPlayer.Character
                        local pHum = if char then char:FindFirstChildOfClass("Humanoid") else nil
                        if pHum and pHum.Health > 0 then
                            pHum:TakeDamage(ATTACK_DAMAGE)
                            if { _ident(r_alert) } then
                                ({ _ident(r_alert) } :: RemoteEvent):FireClient(bestPlayer, "Strike", bestDist)
                            end
                        end
                    end
                else
                    state = "Chase"
                    hum.WalkSpeed = 18
                    local ok = pcall(function()
                        path:ComputeAsync(root.Position, bestPos)
                    end)
                    if ok and path.Status == Enum.PathStatus.Success then
                        local wps = path:GetWaypoints()
                        if #wps >= 2 then
                            hum:MoveTo(wps[2].Position)
                        end
                    else
                        hum:MoveTo(bestPos)
                    end
                end
            else
                state = "Patrol"
                hum.WalkSpeed = 10
            end

            npc:SetAttribute("AIState", state)
            task.wait(0.25)
        end
    end)
end

for _, tagged in ipairs(CollectionService:GetTagged("ForgeStalkerNPC")) do
    if tagged:IsA("Model") then
        attachStalker(tagged)
    end
end
CollectionService:GetInstanceAddedSignal("ForgeStalkerNPC"):Connect(function(inst: Instance)
    if inst:IsA("Model") then
        attachStalker(inst)
    end
end)

return {{ Name = {json.dumps(sys_name)}, Attach = attachStalker }}
"""
        return src, rem_list

    if archetype == "shop_economy":
        rem_list = list(remotes or ("PurchaseItem",))
        r_buy = rem_list[0]
        src = f"""--!strict
-- Generated by Game-Forge Gameplay Constructor | Archetype: {archetype}
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FOLDER_NAME = {json.dumps(remote_folder)}
local STORE_NAME = "GameForgeEconomy_v1"
local STARTING_GOLD = 250
local COOLDOWN_S = 0.4

-- Authoritative server catalog (client NEVER supplies item prices)
local CATALOG: {{ [string]: {{ price: number, label: string }} }} = {{
    iron_blade = {{ price = 150, label = "Forged Blade" }},
    ward_charm = {{ price = 90, label = "Ward Charm" }},
    speed_tonic = {{ price = 60, label = "Haste Tonic" }},
}}

local balances: {{ [Player]: number }} = {{}}
local owned: {{ [Player]: {{ [string]: number }} }} = {{}}
local lastPurchase: {{ [Player]: number }} = {{}}
local okStore, store = pcall(function()
    return DataStoreService:GetDataStore(STORE_NAME)
end)

local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) :: Folder?
if not folder then
    folder = Instance.new("Folder")
    folder.Name = FOLDER_NAME
    folder.Parent = ReplicatedStorage
end
assert(folder ~= nil)

local { _ident(r_buy) } = folder:FindFirstChild({json.dumps(r_buy)}) :: RemoteEvent?
if not { _ident(r_buy) } then
    local re = Instance.new("RemoteEvent")
    re.Name = {json.dumps(r_buy)}
    re.Parent = folder
    { _ident(r_buy) } = re
end

local function loadPlayer(player: Player)
    local gold = STARTING_GOLD
    local items: {{ [string]: number }} = {{}}
    if okStore and store then
        local okGet, saved = pcall(function()
            return store:GetAsync("u_" .. tostring(player.UserId))
        end)
        if okGet and typeof(saved) == "table" then
            if typeof(saved.gold) == "number" and saved.gold >= 0 then
                gold = math.floor(saved.gold)
            end
            if typeof(saved.items) == "table" then
                items = saved.items
            end
        end
    end
    balances[player] = gold
    owned[player] = items
    player:SetAttribute("CurrencyBalance", gold)
end

local function savePlayer(player: Player)
    local gold = balances[player]
    local items = owned[player]
    balances[player] = nil
    owned[player] = nil
    lastPurchase[player] = nil
    if okStore and store and gold ~= nil then
        pcall(function()
            store:UpdateAsync("u_" .. tostring(player.UserId), function(_old: any)
                return {{ gold = gold, items = items or {{}} }}
            end)
        end)
    end
end

Players.PlayerAdded:Connect(loadPlayer)
for _, p in ipairs(Players:GetPlayers()) do
    loadPlayer(p)
end
Players.PlayerRemoving:Connect(savePlayer)

({ _ident(r_buy) } :: RemoteEvent).OnServerEvent:Connect(function(player: Player, itemId: unknown)
    if typeof(itemId) ~= "string" then
        return
    end
    local entry = CATALOG[itemId]
    if not entry then
        return
    end
    local now = os.clock()
    if lastPurchase[player] and (now - lastPurchase[player]) < COOLDOWN_S then
        return
    end
    lastPurchase[player] = now

    local bal = balances[player]
    if bal == nil or bal < entry.price then
        return
    end
    balances[player] = bal - entry.price
    local bag = owned[player]
    if bag then
        bag[itemId] = (bag[itemId] or 0) + 1
    end
    player:SetAttribute("CurrencyBalance", balances[player])
end)

return {{ Name = {json.dumps(sys_name)}, Catalog = CATALOG }}
"""
        return src, rem_list

    if archetype == "inventory_service":
        rem_list = list(remotes or ("EquipItem", "UseItem"))
        r_eq = rem_list[0]
        r_use = rem_list[min(1, len(rem_list) - 1)]
        src = f"""--!strict
-- Generated by Game-Forge Gameplay Constructor | Archetype: {archetype}
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FOLDER_NAME = {json.dumps(remote_folder)}
local COOLDOWN_S = 0.2
local ALLOWED_ITEMS: {{ [string]: boolean }} = {{ medkit = true, keycard = true, battery = true, lantern = true }}

local bags: {{ [Player]: {{ [string]: number }} }} = {{}}
local equipped: {{ [Player]: string }} = {{}}
local lastUse: {{ [Player]: number }} = {{}}

local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) :: Folder?
if not folder then
    folder = Instance.new("Folder")
    folder.Name = FOLDER_NAME
    folder.Parent = ReplicatedStorage
end
assert(folder ~= nil)

local function ensureRemote(rName: string): RemoteEvent
    local r = folder:FindFirstChild(rName)
    if r and r:IsA("RemoteEvent") then return r end
    local re = Instance.new("RemoteEvent")
    re.Name = rName
    re.Parent = folder
    return re
end

local { _ident(r_eq) } = ensureRemote({json.dumps(r_eq)})
local { _ident(r_use) } = ensureRemote({json.dumps(r_use)})

local function setup(player: Player)
    bags[player] = {{ medkit = 2, keycard = 1, battery = 3, lantern = 1 }}
    equipped[player] = ""
    player:SetAttribute("SelectedItem", "")
end
Players.PlayerAdded:Connect(setup)
for _, p in ipairs(Players:GetPlayers()) do setup(p) end
Players.PlayerRemoving:Connect(function(p: Player)
    bags[p] = nil; equipped[p] = nil; lastUse[p] = nil
end)

{ _ident(r_eq) }.OnServerEvent:Connect(function(player: Player, itemId: unknown)
    if typeof(itemId) ~= "string" or not ALLOWED_ITEMS[itemId] then return end
    local now = os.clock()
    if lastUse[player] and (now - lastUse[player]) < COOLDOWN_S then return end
    lastUse[player] = now
    local bag = bags[player]
    if not bag or (bag[itemId] or 0) <= 0 then return end
    equipped[player] = itemId
    player:SetAttribute("SelectedItem", itemId)
end)

{ _ident(r_use) }.OnServerEvent:Connect(function(player: Player, itemId: unknown)
    if typeof(itemId) ~= "string" or not ALLOWED_ITEMS[itemId] then return end
    local now = os.clock()
    if lastUse[player] and (now - lastUse[player]) < COOLDOWN_S then return end
    lastUse[player] = now
    local bag = bags[player]
    if not bag or (bag[itemId] or 0) <= 0 then return end
    bag[itemId] -= 1
    if itemId == "medkit" and player.Character then
        local hum = player.Character:FindFirstChildOfClass("Humanoid")
        if hum and hum.Health > 0 then
            hum.Health = math.min(hum.MaxHealth, hum.Health + 35)
        end
    end
end)

return {{ Name = {json.dumps(sys_name)} }}
"""
        return src, rem_list

    if archetype == "combat_melee_ranged":
        rem_list = list(remotes or ("WeaponFire",))
        r_fire = rem_list[0]
        src = f"""--!strict
-- Generated by Game-Forge Gameplay Constructor | Archetype: {archetype}
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FOLDER_NAME = {json.dumps(remote_folder)}
local WEAPONS: {{ [string]: {{ damage: number, range: number, cooldown: number }} }} = {{
    katana = {{ damage = 28, range = 9.0, cooldown = 0.45 }},
    carbine = {{ damage = 18, range = 120.0, cooldown = 0.16 }},
}}

local lastShot: {{ [Player]: number }} = {{}}
Players.PlayerRemoving:Connect(function(p: Player) lastShot[p] = nil end)

local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) :: Folder?
if not folder then
    folder = Instance.new("Folder")
    folder.Name = FOLDER_NAME
    folder.Parent = ReplicatedStorage
end
assert(folder ~= nil)

local { _ident(r_fire) } = folder:FindFirstChild({json.dumps(r_fire)}) :: RemoteEvent?
if not { _ident(r_fire) } then
    local re = Instance.new("RemoteEvent")
    re.Name = {json.dumps(r_fire)}
    re.Parent = folder
    { _ident(r_fire) } = re
end

({ _ident(r_fire) } :: RemoteEvent).OnServerEvent:Connect(function(player: Player, weaponId: unknown, aimDir: unknown)
    if typeof(weaponId) ~= "string" or typeof(aimDir) ~= "Vector3" then return end
    local spec = WEAPONS[weaponId]
    if not spec then return end
    if aimDir.Magnitude < 1e-4 or aimDir.X ~= aimDir.X or aimDir.Y ~= aimDir.Y or aimDir.Z ~= aimDir.Z then
        return
    end
    local now = os.clock()
    if lastShot[player] and (now - lastShot[player]) < spec.cooldown then return end
    lastShot[player] = now

    local char = player.Character
    local hrp = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
    local pHum = if char then char:FindFirstChildOfClass("Humanoid") else nil
    if not char or not hrp or not pHum or pHum.Health <= 0 then return end

    local params = RaycastParams.new()
    params.FilterType = Enum.RaycastFilterType.Exclude
    params.FilterDescendantsInstances = {{ char }}
    local ray = workspace:Raycast(hrp.Position + Vector3.new(0, 1.5, 0), aimDir.Unit * spec.range, params)
    if not ray then return end
    local victimModel = ray.Instance:FindFirstAncestorOfClass("Model")
    local vHum = if victimModel then victimModel:FindFirstChildOfClass("Humanoid") else nil
    if vHum and vHum.Health > 0 then
        vHum:TakeDamage(spec.damage)
    end
end)

return {{ Name = {json.dumps(sys_name)}, Weapons = WEAPONS }}
"""
        return src, rem_list

    # round_wave_loop
    rem_list = list(remotes or ("RoundStateUpdate",))
    r_state = rem_list[0]
    src = f"""--!strict
-- Generated by Game-Forge Gameplay Constructor | Archetype: {archetype}
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FOLDER_NAME = {json.dumps(remote_folder)}
local INTERMISSION_S = 10
local ROUND_S = 120

local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME) :: Folder?
if not folder then
    folder = Instance.new("Folder")
    folder.Name = FOLDER_NAME
    folder.Parent = ReplicatedStorage
end
assert(folder ~= nil)

local { _ident(r_state) } = folder:FindFirstChild({json.dumps(r_state)}) :: RemoteEvent?
if not { _ident(r_state) } then
    local re = Instance.new("RemoteEvent")
    re.Name = {json.dumps(r_state)}
    re.Parent = folder
    { _ident(r_state) } = re
end

local function broadcast(phase: string, remaining: number)
    ReplicatedStorage:SetAttribute("RoundPhase", phase)
    ReplicatedStorage:SetAttribute("RoundRemaining", remaining)
    ({ _ident(r_state) } :: RemoteEvent):FireAllClients(phase, remaining)
end

task.spawn(function()
    while true do
        for t = INTERMISSION_S, 1, -1 do
            broadcast("Intermission", t)
            task.wait(1)
        end
        if #Players:GetPlayers() == 0 then
            broadcast("WaitingForPlayers", 0)
            task.wait(2)
            continue
        end
        for t = ROUND_S, 1, -1 do
            broadcast("ActiveRound", t)
            task.wait(1)
            if #Players:GetPlayers() == 0 then
                break
            end
        end
        broadcast("RoundComplete", 3)
        task.wait(3)
    end
end)

return {{ Name = {json.dumps(sys_name)} }}
"""
    return src, rem_list


def construct_gameplay_module(
    archetype: str,
    out_path: Path,
    *,
    name: str | None = None,
    remote_folder: str = "GameForgeRemotes",
    remotes: list[str] | None = None,
    config: dict[str, Any] | None = None,
    gameplay_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a server-authoritative `--!strict` Luau module and immediately audit it with `evaluate_gameplay_system`."""
    src, bound_remotes = build_gameplay_module_source(
        archetype,
        name=name,
        remote_folder=remote_folder,
        remotes=remotes,
        config=config,
        gameplay_spec=gameplay_spec,
    )
    dest = Path(out_path)
    if dest.is_symlink():
        raise ValueError("Refusing to write gameplay script through symlinks")
    if dest.is_dir() or dest.suffix.lower() != ".luau":
        dest.mkdir(parents=True, exist_ok=True)
        fname = f"{_ident(name or archetype.title().replace('_', '') + 'Server')}.luau"
        dest = dest / fname
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink():
        raise ValueError("Refusing to write gameplay script through symlinks")

    dest.write_text(src, encoding="utf-8")
    ev = evaluate_gameplay_system(dest, expected_remotes=bound_remotes)
    return {
        "ok": ev["passed"],
        "archetype": archetype,
        "script_path": str(dest.resolve()),
        "bound_remotes": bound_remotes,
        "evaluation": ev,
    }
