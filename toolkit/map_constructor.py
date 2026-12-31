"""Playable R15-Metric Level & Map Layout Constructor with BFS Reachability Verification.

Builds navigable, avatar-scale-verified Roblox level blockouts across 4 layout topologies:
  - `horror_hospital_wing`: Looping ward corridor with flank shortcuts, reception landmark,
    patient rooms, power-breaker objective room, and >= 8x10-stud R15 doorways
  - `three_lane_arena`: Symmetric 3-lane combat arena with mid focal landmark, flanking
    catwalks, and hip/full cover Sightline anchors
  - `boss_chamber`: Circular/octagonal boss arena with 4 destructible/cover pillars,
    clear center arena, and dramatic entrance sightline
  - `hub_village`: Hub-and-spoke town plaza with central fountain/shrine landmark,
    shop/quest stalls, and wide walkable roads

Verifies BFS graph reachability from Spawn to every room/objective (0 softlocks!), verifies
every doorway >= 7x9 studs and corridor >= 8 studs, evaluates via `evaluate_map_environment`,
and emits both `map_manifest.json` and a runnable `--!strict` Studio blockout Luau builder!
"""

from __future__ import annotations

import json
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


def construct_map_layout(
    archetype: str,
    out_dir: Path,
    *,
    style: str = "dark_fantasy",
) -> dict[str, Any]:
    """Build an R15-verified level blockout manifest + Studio builder Luau script and evaluate navigability."""
    if archetype not in MAP_ARCHETYPES:
        raise ValueError(f"Unknown map archetype '{archetype}'. Valid: {list(MAP_ARCHETYPES)}")
    if style not in STYLE_PROFILES:
        style = "dark_fantasy"

    spec = _layout_spec(archetype)
    nav = verify_layout_navigability(spec)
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
    }
    man_path = out_p / f"{archetype}_manifest.json"
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    luau_path = out_p / f"{archetype}_blockout.luau"
    luau_path.write_text(_emit_studio_blockout_luau(spec, style), encoding="utf-8")

    ev = evaluate_map_environment(scene_manifest=man_path)
    return {
        "ok": nav["ok"] and ev["passed"],
        "archetype": archetype,
        "style": style,
        "manifest_path": str(man_path.resolve()),
        "luau_builder": str(luau_path.resolve()),
        "navigability": nav,
        "evaluation": ev,
    }
