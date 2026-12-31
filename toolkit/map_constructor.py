"""Construct agent-authored Roblox maps and four built-in blockouts.

Custom layouts use existing project models, a ForgeKit lighting mood and continuous
single-level walkways. Static checks use the supplied model bounds and room graph.
"""

from __future__ import annotations

import json
import math
import re
from collections import deque
from pathlib import Path
from typing import Any

from .production_evaluators import evaluate_map_environment
from .production_intelligence import ROBLOX_ENGINE_METRICS
from .style_profiles import STYLE_PROFILES, get_style_profile

MAP_ARCHETYPES: tuple[str, ...] = (
    "horror_hospital_wing",
    "three_lane_arena",
    "boss_chamber",
    "hub_village",
)


# The same field definitions constrain tool input and validate direct Python calls.
_ID = {"type": "string", "pattern": "^[A-Za-z][A-Za-z0-9_-]{0,63}$"}
_POSITION = {"type": "array", "minItems": 3, "maxItems": 3,
             "items": {"type": "number", "minimum": -32768, "maximum": 32768}}
_SIZE = {**_POSITION, "items": {"type": "number", "minimum": 0.05, "maximum": 1024}}
_MOODS = sorted({m for p in STYLE_PROFILES.values() for m in (p["mood"], *p["alt_moods"])})


def _records(fields: dict[str, Any], required: list[str], limit: int, minimum: int = 0) -> dict[str, Any]:
    return {"type": "array", "minItems": minimum, "maxItems": limit, "items": {
        "type": "object", "properties": fields, "required": required, "additionalProperties": False,
    }}


MAP_SPEC_SCHEMA = {
    "type": "object",
    "description": (
        "Design a custom single-level map. Use XYZ studs, one spawn, flat room centers at floor height, "
        "room sizes >= 8x9x8 and clear straight routes between connected centers. Props reference static "
        "Models in ServerStorage/GameForgeAssets, positioned at bottom center and scaled to fit size_studs."
    ),
    "properties": {
        "title": {"type": "string", "pattern": r"^[^\x00-\x1f]{1,100}$"},
        "topology": _ID,
        "lighting_mood": {"type": "string", "enum": _MOODS},
        "rooms": _records({
            "id": _ID, "role": _ID, "center": _POSITION, "size_studs": _SIZE,
            "material": {"type": "string", "enum": ["Slate", "WoodPlanks", "Metal", "Concrete", "Grass", "Sandstone", "Cobblestone"]},
        }, ["id", "role", "center", "size_studs"], 64, 1),
        "connections": _records({
            "from": _ID, "to": _ID, "doorway_studs": _SIZE,
        }, ["from", "to"], 128),
        "props": _records({
            "preset": _ID, "pos": _POSITION, "size_studs": _SIZE,
            "yaw_deg": {"type": "number", "minimum": -360, "maximum": 360},
        }, ["preset", "pos", "size_studs"], 256),
    },
    "required": ["title", "rooms", "connections", "props"],
    "additionalProperties": False,
}

MAP_SPEC_EXAMPLE = {
    "title": "Tide bell crossing", "topology": "causeway", "lighting_mood": "DuskCoast",
    "rooms": [
        {"id": "pier", "role": "spawn", "center": [0, 0, 0], "size_studs": [20, 12, 18], "material": "WoodPlanks"},
        {"id": "belfry", "role": "objective", "center": [24, 0, -48], "size_studs": [40, 24, 30]},
    ],
    "connections": [{"from": "pier", "to": "belfry", "doorway_studs": [10, 12, 2]}],
    "props": [{"preset": "TideBell", "pos": [36, 0, -48], "size_studs": [6, 12, 6], "yaw_deg": 20}],
}


def _check_field(value: Any, schema: dict[str, Any], path: str) -> None:
    kind = schema["type"]
    if kind == "object" and isinstance(value, dict):
        fields = schema["properties"]
        missing = set(schema["required"]) - value.keys()
        extra = value.keys() - fields.keys()
        if missing or extra:
            raise ValueError(f"{path}: missing {sorted(missing)}, unexpected {sorted(extra)}")
        for name, item in value.items():
            _check_field(item, fields[name], f"{path}.{name}")
        return
    if kind == "array" and isinstance(value, list) and schema["minItems"] <= len(value) <= schema["maxItems"]:
        for index, item in enumerate(value):
            _check_field(item, schema["items"], f"{path}[{index}]")
        return
    if kind == "string" and isinstance(value, str):
        valid = value in schema["enum"] if "enum" in schema else re.fullmatch(schema["pattern"], value)
        if valid:
            return
    if kind == "number" and type(value) in (float, int) and schema["minimum"] <= value <= schema["maximum"]:
        return
    raise ValueError(f"Invalid {path}, expected {kind} matching the map schema")


def _custom_spec(data: dict[str, Any], style: str) -> dict[str, Any]:
    _check_field(data, MAP_SPEC_SCHEMA, "map_spec")
    rooms = {r["id"]: r for r in data["rooms"]}
    if len(rooms) != len(data["rooms"]) or sum(r["role"] == "spawn" for r in rooms.values()) != 1:
        raise ValueError("Use unique room IDs and exactly one spawn")
    if not data["title"].strip():
        raise ValueError("Map title must not be blank")
    if len({r["center"][1] for r in rooms.values()}) != 1:
        raise ValueError("Connected rooms must share a floor height")
    for r in rooms.values():
        w, h, d = r["size_studs"]
        if min(w, d) < 8 or h < 9:
            raise ValueError(f"Room {r['id']} must be at least 8x9x8 studs")

    links = set()
    for edge in data["connections"]:
        a, b = edge["from"], edge["to"]
        pair = frozenset((a, b))
        if a == b or not pair <= rooms.keys() or pair in links:
            raise ValueError(f"Invalid or duplicate connection {a} to {b}")
        links.add(pair)
        width, height, _ = edge.get("doorway_studs", [8, 9, 2])
        for room in (rooms[a], rooms[b]):
            w, h, d = room["size_studs"]
            if width > min(w, d) or height > h:
                raise ValueError(f"Opening exceeds room {room['id']} dimensions")
        distance = math.dist(rooms[a]["center"], rooms[b]["center"])
        if not 1 <= distance <= 2048:
            raise ValueError(f"Connection {a} to {b} must span 1 to 2048 studs")

    for prop in data["props"]:
        x, y, z = prop["pos"]
        w, h, d = prop["size_studs"]
        angle = math.radians(prop.get("yaw_deg", 0))
        c, s = abs(math.cos(angle)), abs(math.sin(angle))
        dx, dz = (c * w + s * d) / 2, (s * w + c * d) / 2
        if not any(y == r["center"][1] and h <= r["size_studs"][1]
                   and abs(x - r["center"][0]) + dx <= r["size_studs"][0] / 2
                   and abs(z - r["center"][2]) + dz <= r["size_studs"][2] / 2 for r in rooms.values()):
            raise ValueError(f"{prop['preset']} must fit on a room floor")
        for r in rooms.values():
            if abs(x - r["center"][0]) < dx + 3 and abs(z - r["center"][2]) < dz + 3:
                raise ValueError(f"{prop['preset']} blocks room center {r['id']}")
        for edge in data["connections"]:
            # Project the rotated prop bounds onto the route axes. A clear center strip
            # guarantees passage even before the project's exact collision mesh is loaded.
            ax, _, az = rooms[edge["from"]]["center"]
            bx, _, bz = rooms[edge["to"]]["center"]
            length = math.hypot(bx - ax, bz - az)
            u, v = (bx - ax) / length, (bz - az) / length
            along = (x - ax) * u + (z - az) * v
            across = abs((x - ax) * v - (z - az) * u)
            extent = dx * abs(u) + dz * abs(v)
            clearance = max(8, edge.get("doorway_studs", [8])[0]) / 2
            if -extent < along < length + extent and across < clearance + dx * abs(v) + dz * abs(u):
                raise ValueError(f"{prop['preset']} blocks route {edge['from']} to {edge['to']}")
    return {"topology": "custom", "lighting_mood": STYLE_PROFILES[style]["mood"], **data}


def _layout_spec(archetype: str) -> dict[str, Any]:
    if archetype == "horror_hospital_wing":
        return {
            "title": "Abandoned Hospital Wing",
            "topology": "loop_with_flanks",
            "rooms": [
                {"id": "spawn_lobby", "role": "spawn", "center": [0, 0, 0], "size_studs": [28, 14, 24], "landmark": "Flickering Reception Desk"},
                {"id": "west_corridor", "role": "corridor", "center": [-24, 0, -20], "size_studs": [12, 12, 40], "landmark": "Red Exit Sign"},
                {"id": "east_corridor", "role": "corridor", "center": [24, 0, -20], "size_studs": [12, 12, 40], "landmark": "Overturned Gurney"},
                {"id": "ward_center", "role": "encounter", "center": [0, 0, -28], "size_studs": [30, 14, 22], "landmark": "Central Nurse Station"},
                {"id": "breaker_room", "role": "objective", "center": [0, 0, -52], "size_studs": [22, 12, 18], "landmark": "Emergency Generator Panel"},
            ],
            "connections": [
                {"from": "spawn_lobby", "to": "west_corridor", "doorway_studs": [8, 10, 2]},
                {"from": "spawn_lobby", "to": "east_corridor", "doorway_studs": [8, 10, 2]},
                {"from": "west_corridor", "to": "ward_center", "doorway_studs": [8, 10, 2]},
                {"from": "east_corridor", "to": "ward_center", "doorway_studs": [8, 10, 2]},
                {"from": "west_corridor", "to": "breaker_room", "doorway_studs": [8, 10, 2]},
                {"from": "east_corridor", "to": "breaker_room", "doorway_studs": [8, 10, 2]},
                {"from": "ward_center", "to": "breaker_room", "doorway_studs": [10, 10, 2]},
            ],
            "props": [
                {"preset": "hospital_reception", "pos": [0, 0, -6], "size_studs": [10, 4, 4]},
                {"preset": "ward_door_west", "pos": [-14, 0, -8], "size_studs": [8, 10, 2]},
                {"preset": "ward_door_east", "pos": [14, 0, -8], "size_studs": [8, 10, 2]},
                {"preset": "nurse_station", "pos": [0, 0, -28], "size_studs": [12, 4.5, 8]},
                {"preset": "breaker_panel", "pos": [0, 0, -56], "size_studs": [5, 7, 2]},
                {"preset": "stalker_spawn_anchor", "pos": [0, 0, -40], "size_studs": [4, 7, 4]},
            ],
            "lighting_mood": "HorrorInterior",
        }
    if archetype == "three_lane_arena":
        return {
            "title": "Three-Lane Tactical Arena",
            "topology": "symmetric_three_lane",
            "rooms": [
                {"id": "spawn_south", "role": "spawn", "center": [0, 0, 48], "size_studs": [36, 16, 18], "landmark": "South Staging Arch"},
                {"id": "lane_west", "role": "lane", "center": [-32, 0, 0], "size_studs": [16, 14, 78], "landmark": "West Turret Overlook"},
                {"id": "lane_mid", "role": "encounter", "center": [0, 0, 0], "size_studs": [28, 18, 72], "landmark": "Central Reactor Spire"},
                {"id": "lane_east", "role": "lane", "center": [32, 0, 0], "size_studs": [16, 14, 78], "landmark": "East Crane Deck"},
                {"id": "spawn_north", "role": "objective", "center": [0, 0, -48], "size_studs": [36, 16, 18], "landmark": "North Beacon Gate"},
            ],
            "connections": [
                {"from": "spawn_south", "to": "lane_west", "doorway_studs": [12, 12, 2]},
                {"from": "spawn_south", "to": "lane_mid", "doorway_studs": [14, 14, 2]},
                {"from": "spawn_south", "to": "lane_east", "doorway_studs": [12, 12, 2]},
                {"from": "lane_west", "to": "lane_mid", "doorway_studs": [10, 10, 2]},
                {"from": "lane_east", "to": "lane_mid", "doorway_studs": [10, 10, 2]},
                {"from": "lane_west", "to": "spawn_north", "doorway_studs": [12, 12, 2]},
                {"from": "lane_mid", "to": "spawn_north", "doorway_studs": [14, 14, 2]},
                {"from": "lane_east", "to": "spawn_north", "doorway_studs": [12, 12, 2]},
            ],
            "props": [
                {"preset": "central_spire", "pos": [0, 0, 0], "size_studs": [10, 20, 10]},
                {"preset": "cover_west", "pos": [-30, 0, 8], "size_studs": [8, 4.5, 3]},
                {"preset": "cover_east", "pos": [30, 0, -8], "size_studs": [8, 4.5, 3]},
                {"preset": "arena_gate_south", "pos": [0, 0, 38], "size_studs": [14, 12, 2]},
                {"preset": "arena_gate_north", "pos": [0, 0, -38], "size_studs": [14, 12, 2]},
                {"preset": "turret_pedestal", "pos": [-28, 0, -14], "size_studs": [6, 5, 6]},
            ],
            "lighting_mood": "NeonDistrict",
        }
    if archetype == "boss_chamber":
        return {
            "title": "Sanctum Boss Chamber",
            "topology": "arena_with_cover_ring",
            "rooms": [
                {"id": "entry_vestibule", "role": "spawn", "center": [0, 0, 44], "size_studs": [24, 16, 18], "landmark": "Torched Entry Arch"},
                {"id": "boss_floor", "role": "encounter", "center": [0, 0, 0], "size_studs": [76, 28, 76], "landmark": "Runic Abyssal Altar"},
                {"id": "loot_alcove", "role": "objective", "center": [0, 0, -48], "size_studs": [24, 16, 18], "landmark": "Gilded Treasure Dais"},
            ],
            "connections": [
                {"from": "entry_vestibule", "to": "boss_floor", "doorway_studs": [12, 14, 2]},
                {"from": "boss_floor", "to": "loot_alcove", "doorway_studs": [10, 12, 2]},
            ],
            "props": [
                {"preset": "sanctum_gate", "pos": [0, 0, 35], "size_studs": [12, 14, 2]},
                {"preset": "cover_pillar_nw", "pos": [-20, 0, -18], "size_studs": [6, 22, 6]},
                {"preset": "cover_pillar_ne", "pos": [20, 0, -18], "size_studs": [6, 22, 6]},
                {"preset": "cover_pillar_sw", "pos": [-20, 0, 18], "size_studs": [6, 22, 6]},
                {"preset": "cover_pillar_se", "pos": [20, 0, 18], "size_studs": [6, 22, 6]},
                {"preset": "treasure_chest", "pos": [0, 0, -50], "size_studs": [6, 4.5, 4]},
            ],
            "lighting_mood": "CrimsonEclipse",
        }
    return {  # hub_village
        "title": "Crossroads Hub Plaza",
        "topology": "hub_and_spoke",
        "rooms": [
            {"id": "central_plaza", "role": "spawn", "center": [0, 0, 0], "size_studs": [54, 24, 54], "landmark": "Central Lantern Shrine"},
            {"id": "market_west", "role": "shop", "center": [-44, 0, 0], "size_studs": [28, 16, 28], "landmark": "Merchant Canopy Row"},
            {"id": "blacksmith_east", "role": "craft", "center": [44, 0, 0], "size_studs": [28, 16, 28], "landmark": "Glowing Forge Anvil"},
            {"id": "portal_north", "role": "objective", "center": [0, 0, -46], "size_studs": [28, 20, 26], "landmark": "Expedition Portal Arch"},
        ],
        "connections": [
            {"from": "central_plaza", "to": "market_west", "doorway_studs": [14, 14, 2]},
            {"from": "central_plaza", "to": "blacksmith_east", "doorway_studs": [14, 14, 2]},
            {"from": "central_plaza", "to": "portal_north", "doorway_studs": [14, 16, 2]},
        ],
        "props": [
            {"preset": "central_shrine", "pos": [0, 0, 0], "size_studs": [10, 14, 10]},
            {"preset": "market_stall", "pos": [-44, 0, -6], "size_studs": [12, 9, 8]},
            {"preset": "forge_anvil", "pos": [44, 0, -4], "size_studs": [8, 7, 8]},
            {"preset": "portal_gate", "pos": [0, 0, -48], "size_studs": [14, 16, 4]},
            {"preset": "street_lamp_w", "pos": [-18, 0, -16], "size_studs": [3, 12, 3]},
            {"preset": "street_lamp_e", "pos": [18, 0, -16], "size_studs": [3, 12, 3]},
        ],
        "lighting_mood": "KingdomSunlit",
    }


def verify_layout_navigability(spec: dict[str, Any]) -> dict[str, Any]:
    """Verify BFS reachability from spawn to every room + R15 doorway/corridor scale compliance."""
    rooms = {r["id"]: r for r in spec["rooms"]}
    adj: dict[str, list[str]] = {rid: [] for rid in rooms}
    scale_issues: list[str] = []

    for conn in spec["connections"]:
        u, v = conn["from"], conn["to"]
        if u in adj and v in adj:
            adj[u].append(v)
            adj[v].append(u)
        dw = conn.get("doorway_studs", [8, 10, 2])
        if dw[0] < ROBLOX_ENGINE_METRICS["min_doorway_width_studs"] or dw[1] < ROBLOX_ENGINE_METRICS["min_doorway_height_studs"]:
            scale_issues.append(f"Doorway {u}<->{v} ({dw[0]}x{dw[1]} studs) violates R15 min 7x9 studs")

    for r in spec["rooms"]:
        if r.get("role") == "corridor" and min(r["size_studs"][0], r["size_studs"][2]) < ROBLOX_ENGINE_METRICS["min_corridor_width_studs"]:
            scale_issues.append(f"Corridor {r['id']} narrower than 8 studs")

    spawn = next((r["id"] for r in spec["rooms"] if r.get("role") == "spawn"), next(iter(rooms)))
    visited: set[str] = {spawn}
    q: deque[str] = deque([spawn])
    while q:
        cur = q.popleft()
        for nxt in adj.get(cur, []):
            if nxt not in visited:
                visited.add(nxt)
                q.append(nxt)

    unreachable = sorted(set(rooms) - visited)
    return {
        "ok": (len(unreachable) == 0 and len(scale_issues) == 0),
        "spawn_room": spawn,
        "rooms_total": len(rooms),
        "rooms_reachable": len(visited),
        "unreachable_rooms": unreachable,
        "scale_issues": scale_issues,
    }


def _emit_studio_blockout_luau(spec: dict[str, Any], style: str) -> str:
    rooms_json = json.dumps(spec["rooms"])
    props_json = json.dumps(spec["props"])
    mood = spec.get("lighting_mood") or get_style_profile(style).get("lighting_mood", "HorrorInterior")
    return f"""--!strict
-- Generated by Game-Forge Map Constructor | Layout: {spec["title"]} | Style: {style}
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")

local ROOMS = HttpService:JSONDecode({json.dumps(rooms_json)})
local PROPS = HttpService:JSONDecode({json.dumps(props_json)})

local MapBlockout = {{}}

function MapBlockout.Build(parent: Instance?): Model
    local rootParent = parent or workspace
    local existing = rootParent:FindFirstChild("GameForgeMapBlockout")
    if existing then
        existing:Destroy()
    end

    local model = Instance.new("Model")
    model.Name = "GameForgeMapBlockout"
    model.Parent = rootParent

    if not Lighting:FindFirstChildOfClass("Atmosphere") then
        local atmo = Instance.new("Atmosphere")
        atmo.Density = 0.36
        atmo.Haze = 1.6
        atmo.Parent = Lighting
    end
    Lighting.GlobalShadows = true
    Lighting:SetAttribute("GameForgeMood", {json.dumps(mood)})

    for _, rm in ipairs(ROOMS) do
        local c = rm.center
        local s = rm.size_studs
        local floor = Instance.new("Part")
        floor.Name = "Floor_" .. tostring(rm.id)
        floor.Anchored = true
        floor.Material = Enum.Material.Concrete
        floor.Color = Color3.fromRGB(58, 62, 68)
        floor.Size = Vector3.new(s[1], 1.5, s[3])
        floor.CFrame = CFrame.new(c[1], c[2] - 0.75, c[3])
        floor.Parent = model

        if rm.role == "spawn" then
            local sp = Instance.new("SpawnLocation")
            sp.Name = "Spawn_" .. tostring(rm.id)
            sp.Anchored = true
            sp.Material = Enum.Material.Slate
            sp.Size = Vector3.new(6, 0.6, 6)
            sp.CFrame = CFrame.new(c[1], c[2] + 0.3, c[3])
            sp.Parent = model
        end
    end

    for _, pr in ipairs(PROPS) do
        local p = pr.pos
        local s = pr.size_studs
        local block = Instance.new("Part")
        block.Name = "Landmark_" .. tostring(pr.preset)
        block.Anchored = true
        block.Material = Enum.Material.Slate
        block.Color = Color3.fromRGB(92, 98, 112)
        block.Size = Vector3.new(s[1], s[2], s[3])
        block.CFrame = CFrame.new(p[1], p[2] + s[2] * 0.5, p[3])
        block.Parent = model
    end

    return model
end

return MapBlockout
"""


def _emit_custom_map(spec: dict[str, Any]) -> str:
    # Double-encode to keep all authored values in data, including non-ASCII titles.
    encoded = json.dumps(json.dumps(spec, separators=(",", ":")))
    return f"""--!strict
-- Build from a server Script with ReplicatedStorage.ForgeKit.LightingRig and static project Models.
local spec = game:GetService("HttpService"):JSONDecode({encoded})
local Map = {{}}

function Map.Build(parent: Instance?, assets: Instance?): Model
    local bank = assets or game:GetService("ServerStorage"):FindFirstChild("GameForgeAssets")
    local model = Instance.new("Model")
    model.Name = spec.title
    local centers: {{[string]: Vector3}} = {{}}

    for _, prop in spec.props do
        local template = bank and bank:FindFirstChild(prop.preset)
        assert(template and template:IsA("Model"), "Missing map Model " .. prop.preset)
        local clone = template:Clone()
        assert(clone and clone:FindFirstChildWhichIsA("BasePart", true), "Empty map Model " .. prop.preset)
        for _, child in clone:GetDescendants() do
            assert(not child:IsA("LuaSourceContainer"), "Expected static model " .. prop.preset)
            if child:IsA("BasePart") then child.Anchored = true end
        end
        local _, size = clone:GetBoundingBox()
        local s = prop.size_studs
        clone:ScaleTo(clone:GetScale() * math.min(s[1]/size.X, s[2]/size.Y, s[3]/size.Z))
        local bounds, fitted = clone:GetBoundingBox()
        local p = prop.pos
        local goal = CFrame.new(p[1], p[2] + fitted.Y/2, p[3]) * CFrame.Angles(0, math.rad(prop.yaw_deg or 0), 0)
        clone:PivotTo(goal * bounds:ToObjectSpace(clone:GetPivot()))
        clone.Parent = model
    end

    local function deck(name: string, frame: CFrame, size: Vector3, material: Enum.Material)
        local floor = Instance.new("Part")
        floor.Name = name
        floor.Anchored = true
        floor.Size = size
        floor.CFrame = frame * CFrame.new(0, -size.Y/2, 0)
        floor.Material = material
        floor.Parent = model
    end

    for _, room in spec.rooms do
        local c, s = room.center, room.size_studs
        local center = Vector3.new(c[1], c[2], c[3])
        centers[room.id] = center
        deck(room.id, CFrame.new(center), Vector3.new(s[1], 1, s[3]), (Enum.Material :: any)[room.material or "Slate"])
        if room.role == "spawn" then
            local spawn = Instance.new("SpawnLocation")
            spawn.Anchored = true
            spawn.Transparency = 1
            spawn.Size = Vector3.new(6, 0.2, 6)
            spawn.Position = center + Vector3.new(0, 0.1, 0)
            spawn.Parent = model
        end
    end

    for _, edge in spec.connections do
        local a, b = centers[edge.from], centers[edge.to]
        local mid = (a + b)/2 - Vector3.new(0, 0.05, 0)
        local width = if edge.doorway_studs then math.max(8, edge.doorway_studs[1]) else 8
        deck(edge.from .. "_" .. edge.to, CFrame.lookAt(mid, mid + (b - a)),
            Vector3.new(width, 1, (b - a).Magnitude), Enum.Material.Cobblestone)
    end

    local kit = game:GetService("ReplicatedStorage"):FindFirstChild("ForgeKit")
    local lighting = kit and kit:FindFirstChild("LightingRig")
    assert(lighting and lighting:IsA("ModuleScript"), "Missing ForgeKit.LightingRig")
    require(lighting).Apply(spec.lighting_mood)
    model.Parent = parent or workspace
    return model
end

return Map
"""


def construct_map_layout(
    archetype: str,
    out_dir: Path,
    *,
    style: str = "dark_fantasy",
    map_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate the map graph and emit its manifest and Studio builder."""
    custom = archetype == "custom"
    if custom != (map_spec is not None):
        raise ValueError("Provide map_spec only with archetype='custom' and always for custom maps")
    if not custom and archetype not in MAP_ARCHETYPES:
        raise ValueError(f"Unknown map archetype '{archetype}'. Valid: {[*MAP_ARCHETYPES, 'custom']}")
    if style not in STYLE_PROFILES:
        if custom:
            raise ValueError(f"Unknown map style '{style}'")
        style = "dark_fantasy"

    spec = _custom_spec(map_spec, style) if map_spec is not None else _layout_spec(archetype)
    nav = verify_layout_navigability(spec)
    if custom and not nav["ok"]:
        raise ValueError(f"Invalid map routes: {nav['unreachable_rooms']} unreachable, {nav['scale_issues']}")
    models = sorted({prop["preset"] for prop in spec["props"]}) if custom else []
    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)

    manifest = {
        "schema_version": 1,
        "archetype": archetype,
        "title": spec["title"],
        "style": style,
        "topology": spec["topology"],
        "lighting_mood": spec["lighting_mood"],
        "navigability": nav,
        "rooms": spec["rooms"],
        "connections": spec["connections"],
        "placements": spec["props"],
        "required_models": models,
    }
    man_path = out_p / f"{archetype}_manifest.json"
    luau_path = out_p / ("custom_map.luau" if custom else f"{archetype}_blockout.luau")
    if man_path.is_symlink() or luau_path.is_symlink():
        raise ValueError("Map output files cannot be symlinks")
    source = _emit_custom_map(spec) if custom else _emit_studio_blockout_luau(spec, style)
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    luau_path.write_text(source, encoding="utf-8")

    ev = evaluate_map_environment(scene_manifest=man_path)
    return {
        "ok": nav["ok"] and ev["passed"],
        "archetype": archetype,
        "style": style,
        "manifest_path": str(man_path.resolve()),
        "luau_builder": str(luau_path.resolve()),
        "required_models": models,
        "navigability": nav,
        "evaluation": ev,
    }
