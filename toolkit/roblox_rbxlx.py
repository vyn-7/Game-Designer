"""Direct Roblox Studio .rbxlx Place and .rbxmx Model XML exporter (zero external dependencies).

Exports double-click-to-open Roblox Studio places pre-populated with:
  - Calibrated Lighting, Atmosphere, BloomEffect, ColorCorrectionEffect & SunRaysEffect
  - All 10 --!strict ForgeKit Luau modules in ReplicatedStorage/ForgeKit
  - Playable genre Server/Client bootstrap scripts (arena_shooter, dungeon_rpg, survival_horror, town_sim)
  - 4m grid scene placements scaled to Roblox studs (default 3.57 studs/m) with walkable decomposed
    collision parts, real Attachment sockets, and ProximityPrompts on Socket_Interact props
"""
from __future__ import annotations

import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .mesh_catalog import DESIGNS
from .mesh_generator import build_mesh
from .mesh_workshop import FINISHES
from .nature_forge import NATURE_PRESETS
from .scene_assembler import SCENE_TEMPLATES, _template_placements
from .style_profiles import get_style_profile

REPO_ROOT = Path(__file__).resolve().parents[1]
ROBLOX_KIT_DIR = REPO_ROOT / "kits/roblox"

ROBLOX_GENRES: dict[str, dict[str, str]] = {
    "arena_shooter": {
        "scene": "combat_arena",
        "description": "Fast 3-lane combat arena with server-validated ranged CombatKit, crosshair HUD, cover & turrets",
    },
    "dungeon_rpg": {
        "scene": "dungeon_room",
        "description": "Atmospheric RPG chamber with melee CombatKit, loot InteractKit crates, DataKit gold/XP & hotbar HUD",
    },
    "survival_horror": {
        "scene": "dungeon_room",
        "description": "Tense survival chamber with moody lighting, stamina/health HUD, locked cages & ambient audio",
    },
    "town_sim": {
        "scene": "town_square",
        "description": "Living hub plaza with crafting InteractKit stations, DataKit gold economy, water pool & vehicle",
    },
}

ROBLOX_BIOMES: dict[str, dict[str, str]] = {
    "sakura_shrine": {
        "terrain": "SakuraShrineIsland",
        "style": "mythic_eastern",
        "mood": "TwilightShrine",
        "particle": "sakura_petals",
        "description": "Rolling emerald hills, tranquil lotus pond, stone garden path, shrine lighting & falling sakura petals",
    },
    "alpine_trail": {
        "terrain": "AlpineForestTrail",
        "style": "realistic_industrial",
        "mood": "GoldenMeadow",
        "particle": "snowflakes",
        "description": "Snow-capped alpine peaks, rocky pine ridges, mountain creek, dirt forest trail & gentle snow flurries",
    },
    "desert_oasis": {
        "terrain": "DesertOasisCanyon",
        "style": "desert_nomad",
        "mood": "DesertMirage",
        "particle": "ash_motes",
        "description": "Golden desert sand dunes, Navajo sandstone canyon mesas, sunken turquoise oasis spring & sunlit desert dust",
    },
    "medieval_dock": {
        "terrain": "MedievalLakesideDock",
        "style": "medieval_fantasy",
        "mood": "KingdomSunlit",
        "particle": "oak_leaves",
        "description": "Grassy lakeside bluff sloping down to a sandy cove, cobblestone road, deep water & woodland leaves",
    },
}

# Roblox Enum.Material numeric tokens (avoiding raw Plastic=256 / SmoothPlastic=272!).
_STYLE_MATERIALS: dict[str, tuple[int, int, int]] = {
    # (primary_body, trim, accent) -> Metal=1088, Slate=800, WoodPlanks=528, Concrete=816, Cobblestone=880, Sandstone=912, Neon=288
    "realistic_industrial": (816, 1088, 288),
    "anime_action":         (800, 528,  288),
    "dark_fantasy":         (800, 1088, 288),
    "cyberpunk_neon":       (1088, 816, 288),
    "stylized_adventure":   (528, 880,  288),
    "lowpoly_vibrant":      (816, 528,  288),
    "retro_psx_horror":     (816, 528,  288),
    "voxel_craft":          (528, 880,  288),
    "mecha_scifi":          (1088, 816, 288),
    "cel_cartoon":          (816, 528,  288),
    "pixel_3d_hd2d":        (528, 880,  288),
    "medieval_fantasy":     (880, 528,  288),
    "mythic_eastern":       (528, 800,  288),
    "desert_nomad":         (912, 528,  288),
}

_MOOD_CLOCK: dict[str, tuple[float, float]] = {
    "TwilightShrine": (17.9, 2.2),
    "DuskCoast": (17.5, 2.6),
    "BlueHourRain": (18.4, 1.9),
    "NeonDistrict": (21.5, 1.5),
    "HorrorInterior": (22.8, 1.1),
    "SunlitStylized": (14.2, 3.0),
    "TacticalOvercast": (11.5, 2.4),
    "AnimeDaylight": (13.6, 3.1),
    "CrimsonEclipse": (18.6, 1.7),
    "GothicMoonlight": (22.0, 1.4),
    "GoldenMeadow": (16.4, 2.9),
    "ArcadeCrisp": (13.0, 3.0),
    "BackroomsFluorescent": (12.0, 1.6),
    "OrbitalStation": (20.5, 1.9),
    "ComicDaylight": (13.4, 3.1),
    "KingdomSunlit": (14.8, 3.0),
    "JadeMist": (15.8, 2.5),
    "DesertMirage": (15.2, 3.2),
}


def _hex_to_floats(hex_str: str) -> tuple[float, float, float]:
    b = bytes.fromhex(hex_str.lstrip("#"))
    return (round(b[0] / 255.0, 4), round(b[1] / 255.0, 4), round(b[2] / 255.0, 4))


class _RefGen:
    def __init__(self) -> None:
        self.n = 0

    def next(self) -> str:
        self.n += 1
        return f"RBXFORGE{self.n:06d}"


def _item(parent: ET.Element, class_name: str, name: str, refs: _RefGen) -> tuple[ET.Element, ET.Element]:
    el = ET.SubElement(parent, "Item", {"class": class_name, "referent": refs.next()})
    props = ET.SubElement(el, "Properties")
    _p_str(props, "Name", name)
    return el, props


def _p_str(props: ET.Element, name: str, val: str) -> None:
    el = ET.SubElement(props, "string", {"name": name})
    el.text = val


def _p_source(props: ET.Element, src: str) -> None:
    el = ET.SubElement(props, "ProtectedString", {"name": "Source"})
    el.text = src


def _p_bool(props: ET.Element, name: str, val: bool) -> None:
    el = ET.SubElement(props, "bool", {"name": name})
    el.text = "true" if val else "false"


def _p_float(props: ET.Element, name: str, val: float) -> None:
    el = ET.SubElement(props, "float", {"name": name})
    el.text = f"{val:.4f}"


def _p_int(props: ET.Element, name: str, val: int) -> None:
    el = ET.SubElement(props, "int", {"name": name})
    el.text = str(int(val))


def _p_token(props: ET.Element, name: str, val: int) -> None:
    el = ET.SubElement(props, "token", {"name": name})
    el.text = str(int(val))


def _p_vec3(props: ET.Element, name: str, x: float, y: float, z: float) -> None:
    el = ET.SubElement(props, "Vector3", {"name": name})
    for tag, v in (("X", x), ("Y", y), ("Z", z)):
        c = ET.SubElement(el, tag)
        c.text = f"{v:.4f}"


def _p_color3(props: ET.Element, name: str, r: float, g: float, b: float) -> None:
    el = ET.SubElement(props, "Color3", {"name": name})
    for tag, v in (("R", r), ("G", g), ("B", b)):
        c = ET.SubElement(el, tag)
        c.text = f"{v:.4f}"


def _p_color3uint8(props: ET.Element, name: str, r: float, g: float, b: float) -> None:
    ri = max(0, min(255, int(round(r * 255.0))))
    gi = max(0, min(255, int(round(g * 255.0))))
    bi = max(0, min(255, int(round(b * 255.0))))
    el = ET.SubElement(props, "Color3uint8", {"name": name})
    el.text = str((0xFF << 24) | (ri << 16) | (gi << 8) | bi)


def _p_cframe(props: ET.Element, name: str, x: float, y: float, z: float, yaw_deg: float = 0.0) -> None:
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    el = ET.SubElement(props, "CoordinateFrame", {"name": name})
    vals = (
        ("X", x), ("Y", y), ("Z", z),
        ("R00", c), ("R01", 0.0), ("R02", s),
        ("R10", 0.0), ("R11", 1.0), ("R12", 0.0),
        ("R20", -s), ("R21", 0.0), ("R22", c),
    )
    for tag, v in vals:
        sub = ET.SubElement(el, tag)
        sub.text = f"{v:.5f}"


def _p_number_range(props: ET.Element, name: str, low: float, high: float) -> None:
    el = ET.SubElement(props, "NumberRange", {"name": name})
    el.text = f"{low:.3f} {high:.3f} "


def _p_number_seq(props: ET.Element, name: str, pairs: list[tuple[float, float]]) -> None:
    el = ET.SubElement(props, "NumberSequence", {"name": name})
    el.text = " ".join(f"{t:.3f} {v:.3f} 0" for t, v in pairs) + " "


def _p_color_seq(props: ET.Element, name: str, stops: list[tuple[float, float, float, float]]) -> None:
    el = ET.SubElement(props, "ColorSequence", {"name": name})
    el.text = " ".join(f"{t:.3f} {r:.3f} {g:.3f} {b:.3f} 0" for t, r, g, b in stops) + " "


_PARTICLE_PRESETS: dict[str, dict[str, Any]] = {
    "sakura_petals": {
        "name": "FallingSakuraPetals",
        "colors": [(0.0, 1.0, 0.86, 0.93), (0.6, 0.97, 0.64, 0.78), (1.0, 0.92, 0.56, 0.72)],
        "size": [(0.0, 0.15), (0.15, 0.48), (0.85, 0.42), (1.0, 0.05)],
        "rate": 14.0,
        "lifetime": (4.0, 6.5),
        "speed": (0.8, 2.2),
        "accel": (1.6, -2.4, 0.9),
        "drag": 1.2,
        "light_emission": 0.15,
    },
    "maple_leaves": {
        "name": "FallingAutumnLeaves",
        "colors": [(0.0, 0.96, 0.36, 0.12), (0.5, 0.98, 0.66, 0.14), (1.0, 0.78, 0.18, 0.12)],
        "size": [(0.0, 0.20), (0.15, 0.55), (0.85, 0.48), (1.0, 0.05)],
        "rate": 12.0,
        "lifetime": (4.0, 6.0),
        "speed": (0.9, 2.0),
        "accel": (1.8, -2.8, 0.8),
        "drag": 1.1,
        "light_emission": 0.08,
    },
    "oak_leaves": {
        "name": "FallingOakLeaves",
        "colors": [(0.0, 0.36, 0.68, 0.22), (0.6, 0.48, 0.74, 0.26), (1.0, 0.28, 0.52, 0.18)],
        "size": [(0.0, 0.18), (0.15, 0.46), (0.85, 0.42), (1.0, 0.05)],
        "rate": 8.0,
        "lifetime": (4.2, 6.2),
        "speed": (0.7, 1.8),
        "accel": (1.2, -2.6, 0.7),
        "drag": 1.2,
        "light_emission": 0.0,
    },
    "willow_leaves": {
        "name": "FallingWillowLeaves",
        "colors": [(0.0, 0.46, 0.74, 0.28), (1.0, 0.34, 0.60, 0.22)],
        "size": [(0.0, 0.16), (0.2, 0.42), (0.85, 0.38), (1.0, 0.05)],
        "rate": 9.0,
        "lifetime": (4.0, 6.0),
        "speed": (0.6, 1.6),
        "accel": (1.4, -2.2, 0.6),
        "drag": 1.3,
        "light_emission": 0.0,
    },
    "bamboo_leaves": {
        "name": "FallingBambooLeaves",
        "colors": [(0.0, 0.34, 0.68, 0.26), (1.0, 0.52, 0.78, 0.34)],
        "size": [(0.0, 0.18), (0.2, 0.44), (0.85, 0.38), (1.0, 0.05)],
        "rate": 10.0,
        "lifetime": (3.8, 5.8),
        "speed": (0.8, 2.0),
        "accel": (1.5, -2.4, 0.8),
        "drag": 1.2,
        "light_emission": 0.0,
    },
    "snowflakes": {
        "name": "FallingSnowflakes",
        "colors": [(0.0, 0.94, 0.97, 1.0), (1.0, 0.84, 0.92, 1.0)],
        "size": [(0.0, 0.12), (0.2, 0.34), (0.85, 0.30), (1.0, 0.04)],
        "rate": 18.0,
        "lifetime": (4.5, 7.0),
        "speed": (0.5, 1.4),
        "accel": (0.8, -1.6, 0.5),
        "drag": 1.4,
        "light_emission": 0.35,
    },
    "ash_motes": {
        "name": "DriftingAshMotes",
        "colors": [(0.0, 0.68, 0.64, 0.58), (1.0, 0.40, 0.38, 0.36)],
        "size": [(0.0, 0.10), (0.25, 0.28), (0.85, 0.22), (1.0, 0.02)],
        "rate": 12.0,
        "lifetime": (4.0, 6.5),
        "speed": (0.4, 1.2),
        "accel": (0.9, -1.1, 0.6),
        "drag": 1.5,
        "light_emission": 0.1,
    },
    "fire_sparks": {
        "name": "RisingCampfireSparks",
        "colors": [(0.0, 1.0, 0.92, 0.52), (0.45, 1.0, 0.48, 0.10), (1.0, 0.72, 0.12, 0.04)],
        "size": [(0.0, 0.16), (0.2, 0.26), (0.8, 0.16), (1.0, 0.02)],
        "rate": 18.0,
        "lifetime": (1.6, 3.0),
        "speed": (2.2, 4.4),
        "accel": (0.4, 3.2, 0.3),
        "drag": 0.6,
        "light_emission": 1.0,
    },
}


def attach_roblox_particle_emitter(
    parent_el: ET.Element,
    effect_kind: str,
    refs: _RefGen,
    texture_asset_id: str | None = None,
) -> ET.Element:
    """Attach a pre-tuned native Roblox Studio <ParticleEmitter> for falling leaves, sakura, snow, or sparks."""
    cfg = _PARTICLE_PRESETS.get(effect_kind, _PARTICLE_PRESETS["sakura_petals"])
    em_el, eprops = _item(parent_el, "ParticleEmitter", cfg["name"], refs)
    _p_color_seq(eprops, "Color", cfg["colors"])
    _p_number_seq(eprops, "Size", cfg["size"])
    _p_number_seq(eprops, "Transparency", [(0.0, 1.0), (0.14, 0.05), (0.82, 0.10), (1.0, 1.0)])
    _p_float(eprops, "Rate", cfg["rate"])
    _p_number_range(eprops, "Lifetime", *cfg["lifetime"])
    _p_number_range(eprops, "Speed", *cfg["speed"])
    _p_number_range(eprops, "RotSpeed", -120.0, 120.0)
    _p_number_range(eprops, "Rotation", 0.0, 360.0)
    _p_vec3(eprops, "Acceleration", *cfg["accel"])
    _p_float(eprops, "Drag", cfg["drag"])
    _p_float(eprops, "LightEmission", cfg["light_emission"])
    _p_bool(eprops, "Enabled", True)
    if texture_asset_id:
        _p_str(eprops, "Texture", texture_asset_id)
    return em_el


def _add_string_value(parent: ET.Element, name: str, value: str, refs: _RefGen) -> None:
    _, props = _item(parent, "StringValue", name, refs)
    _p_str(props, "Value", value)


def _append_asset_model(
    parent: ET.Element,
    model_name: str,
    preset: str,
    world_pos_m: tuple[float, float, float],
    yaw_deg: float,
    scale: float,
    studs_per_meter: float,
    refs: _RefGen,
    mesh_asset_id: str | None = None,
) -> dict[str, Any]:
    """Append a Roblox Model with walkable decomposed collision parts, Attachment sockets & Prompt."""
    mesh = build_mesh(preset, scale=scale)
    design = DESIGNS.get(preset)
    style = design.style if design else "dark_fantasy"
    swatches = [_hex_to_floats(h) for h in FINISHES[style][1].split()]
    mat_body, mat_trim, _mat_neon = _STYLE_MATERIALS.get(style, (800, 1088, 288))

    model_el, _ = _item(parent, "Model", model_name, refs)
    _add_string_value(model_el, "ForgePreset", preset, refs)
    if design:
        _add_string_value(model_el, "ForgeCategory", design.category, refs)
    if mesh_asset_id:
        _add_string_value(model_el, "ForgeAssetId", mesh_asset_id, refs)

    rad = math.radians(yaw_deg)
    cy, sy = math.cos(rad), math.sin(rad)
    wx0, wy0, wz0 = (v * studs_per_meter for v in world_pos_m)

    def to_world(lx: float, ly: float, lz: float) -> tuple[float, float, float]:
        rx = (lx * cy + lz * sy) * studs_per_meter
        ry = ly * studs_per_meter
        rz = (-lx * sy + lz * cy) * studs_per_meter
        return (wx0 + rx, wy0 + ry, wz0 + rz)

    colliders = mesh.collision or [
        {"type": "box", "name": "hull", "center": [0.0, 0.5, 0.0], "size": [1.0, 1.0, 1.0]}
    ]

    primary_part_el: ET.Element | None = None
    for idx, col in enumerate(colliders):
        part_el, props = _item(model_el, "Part", f"{model_name}_{col['name']}", refs)
        cx, cy_l, cz = col["center"]
        px, py, pz = to_world(cx, cy_l, cz)
        if col["type"] == "cylinder":
            r = col["radius"] * studs_per_meter
            h = col["height"] * studs_per_meter
            # Roblox Cylinder shape has its axis along local X, so use Block collider or rotated cylinder.
            _p_vec3(props, "size", r * 2.0, h, r * 2.0)
            _p_token(props, "shape", 1)  # Block (axis-aligned upright collision)
        else:
            sx, sy_l, sz = (v * studs_per_meter for v in col["size"])
            _p_vec3(props, "size", sx, sy_l, sz)
            _p_token(props, "shape", 1)
        _p_cframe(props, "CFrame", px, py, pz, yaw_deg)
        _p_bool(props, "Anchored", True)
        _p_bool(props, "CanCollide", True)
        _p_float(props, "Transparency", 0.0)
        _p_token(props, "Material", mat_body if idx % 2 == 0 else mat_trim)
        col_rgb = swatches[1 if idx % 2 == 0 else 2]
        _p_color3uint8(props, "Color3uint8", *col_rgb)
        _p_color3(props, "Color", *col_rgb)
        if primary_part_el is None:
            primary_part_el = part_el

    # Attach all named Forge Socket_* / Pivot_* coordinates as real Roblox Attachment nodes!
    if primary_part_el is not None and mesh.sockets:
        c0 = colliders[0]["center"]
        for sname, (sx, sy_s, sz) in mesh.sockets.items():
            att_el, aprops = _item(primary_part_el, "Attachment", sname, refs)
            _p_cframe(
                aprops,
                "CFrame",
                (sx - c0[0]) * studs_per_meter,
                (sy_s - c0[1]) * studs_per_meter,
                (sz - c0[2]) * studs_per_meter,
                0.0,
            )
            if sname == "Socket_Interact":
                _, pprops = _item(att_el, "ProximityPrompt", "ForgePrompt", refs)
                _p_str(pprops, "ActionText", "Interact")
                _p_str(pprops, "ObjectText", model_name)
                _p_float(pprops, "HoldDuration", 0.15)
                _p_float(pprops, "MaxActivationDistance", 12.0)

    return {
        "name": model_name,
        "preset": preset,
        "parts": len(colliders),
        "sockets": len(mesh.sockets),
    }


def build_genre_scripts(
    genre: str,
    style: str,
    mood: str,
    vfx_palette: str,
    biome: str | None = None,
) -> tuple[str, str]:
    """Return modern --!strict (ServerMain, ClientMain) Luau scripts tailored to the chosen Roblox genre & optional smooth biome terrain."""
    show_crosshair = "true" if genre == "arena_shooter" else "false"
    weapon_id = "default_rifle" if genre == "arena_shooter" else "default_melee"
    banner_titles = {
        "arena_shooter": ("ARENA SKIRMISH", "Left-click to fire • Use cover & high ground"),
        "dungeon_rpg": ("SANCTUM DELVE", "Left-click to strike • Press E on crates & altars"),
        "survival_horror": ("CONTAINMENT SECTOR", "Stay alert • Inspect terminals & cages with E"),
        "town_sim": ("FRONTIER PLAZA", "Press E at stalls, forge & workbench to earn Gold"),
    }
    b_title, b_sub = banner_titles.get(genre, ("GAME FORGE", "Press Play to explore"))
    terrain_block = ""
    if biome and biome in ROBLOX_BIOMES:
        t_name = ROBLOX_BIOMES[biome]["terrain"]
        terrain_block = f'local TerrainRig = require(ForgeKit:WaitForChild("TerrainRig"))\nTerrainRig.Apply("{t_name}")\n'

    server_src = f"""--!strict
-- Game-Forge {genre} server bootstrapper ({style} / {mood}).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ForgeKit = ReplicatedStorage:WaitForChild("ForgeKit")

local LightingRig = require(ForgeKit:WaitForChild("LightingRig"))
local DataKit = require(ForgeKit:WaitForChild("DataKit"))
local CombatKit = require(ForgeKit:WaitForChild("CombatKit"))
local InteractKit = require(ForgeKit:WaitForChild("InteractKit"))

{terrain_block}LightingRig.Apply("{mood}")
DataKit.StartServer()
CombatKit.StartServer()

InteractKit.RegisterHandler("default", function(player: Player, target: Instance)
	DataKit.AddGold(player, 25)
	DataKit.AddXP(player, 20)
	print(`[Forge] {{player.Name}} interacted with {{target.Name}} (+25 Gold, +20 XP)`)
end)

InteractKit.StartServer()
"""

    client_src = f"""--!strict
-- Game-Forge {genre} client bootstrapper ({style} / {vfx_palette}).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local ForgeKit = ReplicatedStorage:WaitForChild("ForgeKit")
local CameraFeel = require(ForgeKit:WaitForChild("CameraFeel"))
local StyleKit = require(ForgeKit:WaitForChild("StyleKit"))
local VfxKit = require(ForgeKit:WaitForChild("VfxKit"))
local AudioKit = require(ForgeKit:WaitForChild("AudioKit"))
local HudKit = require(ForgeKit:WaitForChild("HudKit"))
local CombatKit = require(ForgeKit:WaitForChild("CombatKit"))

CameraFeel.Start()
VfxKit.SetDefaultPalette("{vfx_palette}")
local _styleConfig = StyleKit.GetConfig("{style}")

local registryMod = ForgeKit:FindFirstChild("AssetRegistry")
local uiAssets = nil
if registryMod and registryMod:IsA("ModuleScript") then
	local ok, reg = pcall(require, registryMod)
	if ok and typeof(reg) == "table" then
		if reg.Vfx then
			VfxKit.Configure(reg.Vfx)
		end
		if reg.Audio then
			AudioKit.Configure(reg.Audio)
		end
		uiAssets = reg.Ui
	end
end

local hud = HudKit.CreateHud({{
	ShowCrosshair = {show_crosshair},
	SlotCount = 5,
	Assets = uiAssets,
}})
hud:ShowBanner("{b_title}", "{b_sub}", 4.5)
AudioKit.StartAmbience("ambience_loop", 0.30, 1.2)

local localPlayer = Players.LocalPlayer
local function bindCharacter(character: Model)
	local hum = character:WaitForChild("Humanoid") :: Humanoid
	hud:SetHealth(hum.Health, hum.MaxHealth)
	hum.HealthChanged:Connect(function(hp: number)
		hud:SetHealth(hp, hum.MaxHealth)
	end)
end

if localPlayer.Character then
	task.spawn(bindCharacter, localPlayer.Character)
end
localPlayer.CharacterAdded:Connect(bindCharacter)

UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessed: boolean)
	if gameProcessed then
		return
	end
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		local cam = workspace.CurrentCamera
		if not cam then
			return
		end
		local aimPoint = cam.CFrame.Position + cam.CFrame.LookVector * 160
		CombatKit.RequestAttack("{weapon_id}", aimPoint)
		CameraFeel.Kick(cam.CFrame.LookVector, 0.25, 0.14, 1.4)
		AudioKit.Play2D("weapon_fire", 0.65, 0.05)
	end
end)

local combatRemote = ReplicatedStorage:WaitForChild("ForgeCombatEvent") :: RemoteEvent
combatRemote.OnClientEvent:Connect(function(kind: string, _attackerId: number, _weaponId: string, pos: Vector3)
	if kind == "Hit" then
		hud:PulseHitmarker()
		AudioKit.PlayAt("impact_hit", pos, 0.85, 0.08)
	elseif kind == "WorldHit" then
		AudioKit.PlayAt("impact_hit", pos, 0.55, 0.10)
	end
end)
"""
    return server_src, client_src


def export_rbxmx_model(
    preset: str,
    out_path: Path,
    studs_per_meter: float = 3.57,
    asset_id: str | None = None,
    particle_texture_id: str | None = None,
) -> dict[str, Any]:
    """Export any of the 1,012 presets OR 15 Blender Nature/Essential presets as a drag-and-drop
    Roblox Studio .rbxmx Model XML file (with walkable collision, Attachment sockets & native ParticleEmitter!)."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    root = ET.Element("roblox", {
        "xmlns:xmime": "http://www.w3.org/2005/05/xmlmime",
        "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
        "xsi:noNamespaceSchemaLocation": "http://www.roblox.com/roblox.xsd",
        "version": "4",
    })
    refs = _RefGen()
    if preset in NATURE_PRESETS:
        meta = NATURE_PRESETS[preset]
        model_el, _ = _item(root, "Model", preset, refs)
        _add_string_value(model_el, "ForgePreset", preset, refs)
        _add_string_value(model_el, "ForgeCategory", meta["category"], refs)
        if asset_id:
            _add_string_value(model_el, "ForgeAssetId", asset_id, refs)
        # Grounded trunk/base collision part + elevated canopy emitter volume (walk-under friendly!)
        is_tree = meta["kind"] in ("sakura", "pine", "oak", "maple", "willow", "palm", "snow_pine", "horror", "bamboo")
        base_el, bprops = _item(model_el, "Part", f"{preset}_TrunkCollider" if is_tree else f"{preset}_Collider", refs)
        _p_vec3(bprops, "size", 2.4 if is_tree else 5.0, 9.0 if is_tree else 4.0, 2.4 if is_tree else 5.0)
        _p_token(bprops, "shape", 1)
        _p_cframe(bprops, "CFrame", 0.0, 4.5 if is_tree else 2.0, 0.0, 0.0)
        _p_bool(bprops, "Anchored", True)
        _p_bool(bprops, "CanCollide", True)
        _p_float(bprops, "Transparency", 1.0 if asset_id else 0.25)
        _p_token(bprops, "Material", 528 if is_tree else 800)
        has_emitter = False
        if meta.get("falling"):
            em_part, em_props = _item(model_el, "Part", f"{preset}_EmitterVolume", refs)
            em_y = 14.0 if is_tree else (12.5 if meta["kind"] == "torii" else 1.4)
            em_span = 14.0 if is_tree else (12.0 if meta["kind"] == "torii" else 3.0)
            _p_vec3(em_props, "size", em_span, 2.0, em_span)
            _p_cframe(em_props, "CFrame", 0.0, em_y, 0.0, 0.0)
            _p_bool(em_props, "Anchored", True)
            _p_bool(em_props, "CanCollide", False)
            _p_float(em_props, "Transparency", 1.0)
            attach_roblox_particle_emitter(em_part, meta["falling"], refs, texture_asset_id=particle_texture_id)
            has_emitter = True
        ET.indent(root, space="  ")
        out.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n")
        return {
            "ok": True,
            "file": str(out),
            "name": preset,
            "preset": preset,
            "parts": 2 if has_emitter else 1,
            "sockets": 0,
            "particle_emitter": meta.get("falling"),
            "studs_per_meter": studs_per_meter,
        }

    info = _append_asset_model(
        root, preset, preset, (0.0, 0.0, 0.0), 0.0, 1.0, studs_per_meter, refs, mesh_asset_id=asset_id
    )
    ET.indent(root, space="  ")
    out.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n")
    return {"ok": True, "file": str(out), "studs_per_meter": studs_per_meter, **info}


def export_rbxlx_place(
    out_path: Path,
    style: str = "cyberpunk_neon",
    genre: str = "arena_shooter",
    scene_template: str | None = None,
    name: str = "GameForgePlace",
    studs_per_meter: float = 3.57,
    asset_ids: dict[str, str] | None = None,
    biome: str | None = None,
) -> dict[str, Any]:
    """Export a double-click-to-open playable Roblox Studio .rbxlx Place XML file (with optional Smooth Terrain Biome!)."""
    if genre not in ROBLOX_GENRES:
        raise ValueError(f"Unknown genre '{genre}'. Choose from: {', '.join(ROBLOX_GENRES)}")
    if biome is not None and biome not in ROBLOX_BIOMES:
        raise ValueError(f"Unknown biome '{biome}'. Choose from: {', '.join(ROBLOX_BIOMES)}")
    if biome:
        style = ROBLOX_BIOMES[biome]["style"]
    tpl = scene_template or ROBLOX_GENRES[genre]["scene"]
    if tpl not in SCENE_TEMPLATES:
        raise ValueError(f"Unknown scene template '{tpl}'. Choose from: {', '.join(SCENE_TEMPLATES)}")

    profile = get_style_profile(style)
    mood = ROBLOX_BIOMES[biome]["mood"] if biome else profile["mood"]
    vfx_palette = profile["vfx_palette"]
    swatches = [_hex_to_floats(h) for h in FINISHES[style][1].split()]
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    root = ET.Element("roblox", {
        "xmlns:xmime": "http://www.w3.org/2005/05/xmlmime",
        "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
        "xsi:noNamespaceSchemaLocation": "http://www.roblox.com/roblox.xsd",
        "version": "4",
    })
    refs = _RefGen()

    # 1. Workspace with SpawnLocation + 4m grid scene placements (walkable collision + Attachments).
    ws, ws_props = _item(root, "Workspace", "Workspace", refs)
    _p_bool(ws_props, "StreamingEnabled", True)

    _, sp_props = _item(ws, "SpawnLocation", "ForgeSpawn", refs)
    _p_vec3(sp_props, "size", 6.0, 1.0, 6.0)
    _p_cframe(sp_props, "CFrame", 0.0, 0.20 * studs_per_meter + 0.5, 4.8 * studs_per_meter, 180.0)
    _p_bool(sp_props, "Anchored", True)
    _p_bool(sp_props, "CanCollide", True)
    _p_float(sp_props, "Transparency", 0.65)
    _p_token(sp_props, "Material", 1088)
    _p_color3(sp_props, "Color", *swatches[4])

    scene_folder, _ = _item(ws, "Model", f"ForgeScene_{tpl}", refs)
    placements = _template_placements(tpl, style)
    total_parts = 0
    total_sockets = 0
    id_map = asset_ids or {}
    for pl in placements:
        rec = _append_asset_model(
            scene_folder,
            pl["id"],
            pl["preset"],
            tuple(pl["position"]),
            float(pl.get("yaw_deg", 0.0)),
            float(pl.get("scale", 1.0)),
            studs_per_meter,
            refs,
            mesh_asset_id=id_map.get(pl["preset"]),
        )
        total_parts += rec["parts"]
        total_sockets += rec["sockets"]

    # Attach native Roblox ambient falling-petal/leaf/snow/ash emitter above atmospheric outdoor scenes
    style_effect = ROBLOX_BIOMES[biome]["particle"] if biome else {
        "mythic_eastern": "sakura_petals",
        "stylized_adventure": "oak_leaves",
        "medieval_fantasy": "oak_leaves",
        "dark_fantasy": "ash_motes",
        "retro_psx_horror": "ash_motes",
    }.get(style)
    if style_effect:
        amb_el, amb_props = _item(scene_folder, "Part", "ForgeAmbientEmitter", refs)
        _p_vec3(amb_props, "size", 36.0, 2.0, 36.0)
        _p_cframe(amb_props, "CFrame", 0.0, 24.0, 0.0, 0.0)
        _p_bool(amb_props, "Anchored", True)
        _p_bool(amb_props, "CanCollide", False)
        _p_float(amb_props, "Transparency", 1.0)
        attach_roblox_particle_emitter(amb_el, style_effect, refs)

    # 2. Calibrated Lighting + Atmosphere + Post-Processing children.
    clock_t, bright = _MOOD_CLOCK.get(mood, (17.5, 2.4))
    lt, lt_props = _item(root, "Lighting", "Lighting", refs)
    _p_bool(lt_props, "GlobalShadows", True)
    _p_float(lt_props, "ClockTime", clock_t)
    _p_float(lt_props, "Brightness", bright)
    _p_float(lt_props, "EnvironmentDiffuseScale", 0.80)
    _p_float(lt_props, "EnvironmentSpecularScale", 0.90)
    _p_color3(lt_props, "Ambient", *swatches[0])
    _p_color3(lt_props, "OutdoorAmbient", *swatches[1])

    _, at_props = _item(lt, "Atmosphere", "ForgeAtmosphere", refs)
    _p_float(at_props, "Density", 0.34)
    _p_float(at_props, "Offset", 0.20)
    _p_color3(at_props, "Color", *swatches[2])
    _p_color3(at_props, "Decay", *swatches[0])
    _p_float(at_props, "Haze", 1.5)

    _, bl_props = _item(lt, "BloomEffect", "ForgeBloom", refs)
    _p_float(bl_props, "Intensity", 0.42)
    _p_float(bl_props, "Size", 22.0)
    _p_float(bl_props, "Threshold", 1.10)

    _, cc_props = _item(lt, "ColorCorrectionEffect", "ForgeColorCorrection", refs)
    _p_float(cc_props, "Contrast", 0.12)
    _p_float(cc_props, "Saturation", 0.10)

    # 3. ReplicatedStorage/ForgeKit with all 11 --!strict Luau modules (including Smooth TerrainRig)!
    rs, _ = _item(root, "ReplicatedStorage", "ReplicatedStorage", refs)
    kit_folder, _ = _item(rs, "Folder", "ForgeKit", refs)
    kit_modules = (
        "LightingRig", "TerrainRig", "VfxKit", "StyleKit", "PbrBinder", "CameraFeel",
        "AudioKit", "HudKit", "CombatKit", "InteractKit", "DataKit",
    )
    for mod in kit_modules:
        mod_path = ROBLOX_KIT_DIR / f"{mod}.luau"
        if mod_path.is_file():
            _, mprops = _item(kit_folder, "ModuleScript", mod, refs)
            _p_source(mprops, mod_path.read_text())

    # 4. ServerScriptService & StarterPlayerScripts playable genre bootstrappers.
    server_src, client_src = build_genre_scripts(genre, style, mood, vfx_palette, biome=biome)
    sss, _ = _item(root, "ServerScriptService", "ServerScriptService", refs)
    _, sprops = _item(sss, "Script", "Main", refs)
    _p_source(sprops, server_src)

    sp, _ = _item(root, "StarterPlayer", "StarterPlayer", refs)
    sps, _ = _item(sp, "StarterPlayerScripts", "StarterPlayerScripts", refs)
    _, cprops = _item(sps, "LocalScript", "Main", refs)
    _p_source(cprops, client_src)

    ET.indent(root, space="  ")
    out.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n")

    return {
        "ok": True,
        "name": name,
        "file": str(out),
        "style": style,
        "genre": genre,
        "biome": biome,
        "scene_template": tpl,
        "mood": mood,
        "studs_per_meter": studs_per_meter,
        "placements": len(placements),
        "collision_parts": total_parts,
        "attachment_sockets": total_sockets,
        "kit_modules": list(kit_modules),
    }


_LUAU_UI_MODULE_RE = re.compile(r"function\s+[A-Za-z_][A-Za-z0-9_]*\.Create\s*\(")
_LUAU_MAP_MODULE_RE = re.compile(r"function\s+[A-Za-z_][A-Za-z0-9_]*\.Build\s*\(")
_LUAU_RETURN_TAIL_RE = re.compile(r"return\s+[A-Za-z_][A-Za-z0-9_]*\s*$")
_LUAU_FOLDER_CONST_RE = re.compile(r"""(?:FOLDER_NAME|FolderName)\s*=\s*["']([A-Za-z_][A-Za-z0-9_]*)["']""")


def _detect_project_lighting_mood(project_dir: Path, style: str, explicit_mood: str | None) -> str:
    if explicit_mood:
        return explicit_mood
    assets_dir = project_dir / "assets"
    if assets_dir.is_dir():
        for mf in sorted(assets_dir.glob("*manifest*.json")):
            try:
                data = json.loads(mf.read_text(encoding="utf-8"))
            except Exception:
                continue
            lm = data.get("lighting_mood")
            if isinstance(lm, str) and lm.strip():
                return lm.strip()
    return get_style_profile(style)["mood"]


def _verify_project_rbxlx(
    out_path: Path,
    expected_sources: list[tuple[str, str, str]],
    expected_remotes: list[str],
) -> dict[str, Any]:
    """Re-parse the written .rbxlx XML and verify every project script and RemoteEvent verbatim."""
    tree = ET.parse(out_path)
    root = tree.getroot()
    found_scripts: list[tuple[str, str, str]] = []
    found_remotes: set[str] = set()
    for item in root.iter("Item"):
        cls = item.attrib.get("class", "")
        props = item.find("Properties")
        if props is None:
            continue
        name_el = props.find("string[@name='Name']")
        iname = name_el.text if name_el is not None and name_el.text else ""
        if cls in ("Script", "LocalScript", "ModuleScript"):
            src_el = props.find("ProtectedString[@name='Source']")
            src = src_el.text if src_el is not None and src_el.text is not None else ""
            found_scripts.append((cls, iname, src))
        elif cls == "RemoteEvent" and iname:
            found_remotes.add(iname)

    missing_scripts: list[str] = []
    mismatched_scripts: list[str] = []
    for cls, iname, src in expected_sources:
        matches = [s for c, n, s in found_scripts if c == cls and n == iname]
        if not matches:
            missing_scripts.append(f"{cls}:{iname}")
        elif src not in matches:
            mismatched_scripts.append(f"{cls}:{iname}")

    missing_remotes = [r for r in expected_remotes if r not in found_remotes]
    ok = not missing_scripts and not mismatched_scripts and not missing_remotes
    if not ok:
        raise RuntimeError(
            f"Exported .rbxlx verification failed: missing_scripts={missing_scripts}, "
            f"mismatched_scripts={mismatched_scripts}, missing_remotes={missing_remotes}"
        )
    return {
        "ok": True,
        "scripts_verified": len(expected_sources),
        "remotes_verified": sorted(set(expected_remotes)),
        "missing_scripts": [],
        "mismatched_scripts": [],
        "missing_remotes": [],
    }


def export_rbxlx_from_project(
    project_dir: Path,
    out_path: Path,
    *,
    style: str = "dark_fantasy",
    mood: str | None = None,
    name: str = "GameForgePlace",
    remotes: list[str] | None = None,
    remote_folders: list[str] | None = None,
    verify: bool = True,
) -> dict[str, Any]:
    """Export an assembled Game-Forge Rojo project directly into a verifiable `.rbxlx` place.

    Packages the run's actual Server/Client/Shared `.luau` scripts, `ReplicatedStorage` modules,
    declared `RemoteEvent` folders, calibrated `Lighting`, and minimal auto-bootstrappers for
    custom UI (`ModuleScript.Create`) and Map (`ModuleScript.Build`) modules — never falling
    back to stock genre starter templates.
    """
    pdir = Path(project_dir)
    src_root = pdir / "src"
    if not src_root.is_dir():
        raise ValueError(f"Expected Rojo src/ directory inside {pdir}")

    style_key = style if style in FINISHES else "dark_fantasy"
    resolved_mood = _detect_project_lighting_mood(pdir, style_key, mood)
    swatches = [_hex_to_floats(h) for h in FINISHES[style_key][1].split()]

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    root = ET.Element("roblox", {
        "xmlns:xmime": "http://www.w3.org/2005/05/xmlmime",
        "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
        "xsi:noNamespaceSchemaLocation": "http://www.roblox.com/roblox.xsd",
        "version": "4",
    })
    refs = _RefGen()
    expected_sources: list[tuple[str, str, str]] = []
    discovered_folders: list[str] = list(remote_folders or [])
    all_luau_texts: list[str] = []

    for lf in sorted(src_root.rglob("*.luau")):
        txt = lf.read_text(encoding="utf-8", errors="replace")
        all_luau_texts.append(txt)
        for m in _LUAU_FOLDER_CONST_RE.finditer(txt):
            if m.group(1) not in discovered_folders:
                discovered_folders.append(m.group(1))
    if not discovered_folders:
        discovered_folders.append("GameForgeRemotes")

    # 1. Workspace (StreamingEnabled + grounded SpawnLocation fallback if map builder doesn't spawn one)
    ws, ws_props = _item(root, "Workspace", "Workspace", refs)
    _p_bool(ws_props, "StreamingEnabled", True)
    has_map_spawn = any("SpawnLocation" in txt for txt in all_luau_texts)
    if not has_map_spawn:
        _, sp_props = _item(ws, "SpawnLocation", "ForgeSpawn", refs)
        _p_vec3(sp_props, "size", 6.0, 1.0, 6.0)
        _p_cframe(sp_props, "CFrame", 0.0, 0.5, 0.0, 0.0)
        _p_bool(sp_props, "Anchored", True)
        _p_bool(sp_props, "CanCollide", True)
        _p_token(sp_props, "Material", 800)

    # 2. Calibrated Lighting + Atmosphere + Post-Processing
    clock_t, bright = _MOOD_CLOCK.get(resolved_mood, (17.5, 2.4))
    lt, lt_props = _item(root, "Lighting", "Lighting", refs)
    _p_bool(lt_props, "GlobalShadows", True)
    _p_float(lt_props, "ClockTime", clock_t)
    _p_float(lt_props, "Brightness", bright)
    _p_float(lt_props, "EnvironmentDiffuseScale", 0.80)
    _p_float(lt_props, "EnvironmentSpecularScale", 0.90)
    _p_color3(lt_props, "Ambient", *swatches[0])
    _p_color3(lt_props, "OutdoorAmbient", *swatches[1])

    _, at_props = _item(lt, "Atmosphere", "ForgeAtmosphere", refs)
    _p_float(at_props, "Density", 0.34)
    _p_float(at_props, "Offset", 0.20)
    _p_color3(at_props, "Color", *swatches[2])
    _p_color3(at_props, "Decay", *swatches[0])
    _p_float(at_props, "Haze", 1.5)

    _, bl_props = _item(lt, "BloomEffect", "ForgeBloom", refs)
    _p_float(bl_props, "Intensity", 0.42)
    _p_float(bl_props, "Size", 22.0)
    _p_float(bl_props, "Threshold", 1.10)

    _, cc_props = _item(lt, "ColorCorrectionEffect", "ForgeColorCorrection", refs)
    _p_float(cc_props, "Contrast", 0.12)
    _p_float(cc_props, "Saturation", 0.10)

    # 3. ReplicatedStorage: mirror every folder & ModuleScript from src/ReplicatedStorage + declared RemoteEvents
    rs, _ = _item(root, "ReplicatedStorage", "ReplicatedStorage", refs)
    src_rs = src_root / "ReplicatedStorage"
    map_modules: list[tuple[list[str], str]] = []
    contracts_rel: list[str] | None = None

    def _mirror_rs(dir_path: Path, parent_el: ET.Element, rel_parts: list[str]) -> None:
        nonlocal contracts_rel
        for entry in sorted(dir_path.iterdir()):
            if entry.is_dir():
                f_el, _ = _item(parent_el, "Folder", entry.name, refs)
                _mirror_rs(entry, f_el, [*rel_parts, entry.name])
            elif entry.is_file() and entry.suffix.lower() == ".luau":
                src = entry.read_text(encoding="utf-8", errors="replace")
                _, mprops = _item(parent_el, "ModuleScript", entry.stem, refs)
                _p_source(mprops, src)
                expected_sources.append(("ModuleScript", entry.stem, src))
                if entry.stem == "Contracts":
                    contracts_rel = [*rel_parts, entry.stem]
                elif _LUAU_MAP_MODULE_RE.search(src):
                    map_modules.append((rel_parts, entry.stem))

    if src_rs.is_dir():
        _mirror_rs(src_rs, rs, [])

    rem_list = list(dict.fromkeys(r for r in (remotes or []) if isinstance(r, str) and r.strip()))
    if rem_list:
        for fname in discovered_folders:
            rf, _ = _item(rs, "Folder", fname, refs)
            for rname in rem_list:
                _item(rf, "RemoteEvent", rname, refs)

    # 4. ServerScriptService: emit every actual server script + minimal bootstrapper for custom Map modules
    sss, _ = _item(root, "ServerScriptService", "ServerScriptService", refs)
    src_srv = src_root / "ServerScriptService"
    server_texts: list[str] = []
    if src_srv.is_dir():
        for sf in sorted(src_srv.rglob("*.luau")):
            src = sf.read_text(encoding="utf-8", errors="replace")
            server_texts.append(src)
            _, sprops = _item(sss, "Script", sf.stem, refs)
            _p_source(sprops, src)
            expected_sources.append(("Script", sf.stem, src))

    unbootstrapped_maps = [
        (parts, mname)
        for parts, mname in map_modules
        if not any(f"{mname}" in txt and ".Build(" in txt for txt in server_texts)
    ]
    if unbootstrapped_maps or (contracts_rel and not any("EnsureRemotes" in txt for txt in server_texts)):
        boot_lines = ["--!strict", 'local ReplicatedStorage = game:GetService("ReplicatedStorage")']
        if contracts_rel:
            chain = "".join(f":WaitForChild({json.dumps(p)})" for p in contracts_rel)
            boot_lines.append(f"local Contracts = require(ReplicatedStorage{chain} :: ModuleScript)")
            boot_lines.append("Contracts.EnsureRemotes()")
        for idx, (parts, mname) in enumerate(unbootstrapped_maps, 1):
            chain = "".join(f":WaitForChild({json.dumps(p)})" for p in [*parts, mname])
            boot_lines.append(f"local MapMod{idx} = require(ReplicatedStorage{chain} :: ModuleScript)")
            boot_lines.append(f"MapMod{idx}.Build(workspace)")
        boot_src = "\n".join(boot_lines) + "\n"
        _, bprops = _item(sss, "Script", "GameForgeBootstrap", refs)
        _p_source(bprops, boot_src)

    # 5. StarterPlayer/StarterPlayerScripts: emit every client script (auto-mounting UI ModuleScripts via .Create)
    sp, _ = _item(root, "StarterPlayer", "StarterPlayer", refs)
    sps, _ = _item(sp, "StarterPlayerScripts", "StarterPlayerScripts", refs)
    src_cli = src_root / "StarterPlayer" / "StarterPlayerScripts"
    ui_modules: list[str] = []
    client_texts: list[str] = []
    if src_cli.is_dir():
        for cf in sorted(src_cli.rglob("*.luau")):
            src = cf.read_text(encoding="utf-8", errors="replace")
            client_texts.append(src)
            is_ui_mod = bool(_LUAU_UI_MODULE_RE.search(src) and _LUAU_RETURN_TAIL_RE.search(src.strip()))
            cls = "ModuleScript" if is_ui_mod else "LocalScript"
            _, cprops = _item(sps, cls, cf.stem, refs)
            _p_source(cprops, src)
            expected_sources.append((cls, cf.stem, src))
            if is_ui_mod:
                ui_modules.append(cf.stem)

    if ui_modules and not any(".Create(" in txt and "PlayerGui" in txt for txt in client_texts):
        ui_lines = [
            "--!strict",
            'local Players = game:GetService("Players")',
            "local player = Players.LocalPlayer",
            'local playerGui = player:WaitForChild("PlayerGui")',
        ]
        for idx, mname in enumerate(ui_modules, 1):
            ui_lines.append(f"local Ui{idx} = require(script.Parent:WaitForChild({json.dumps(mname)}) :: ModuleScript)")
            ui_lines.append(f"Ui{idx}.Create(playerGui)")
        ui_boot_src = "\n".join(ui_lines) + "\n"
        _, ubprops = _item(sps, "LocalScript", "GameForgeUiMount", refs)
        _p_source(ubprops, ui_boot_src)

    ET.indent(root, space="  ")
    out.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n", encoding="utf-8")

    verification = _verify_project_rbxlx(out, expected_sources, rem_list) if verify else None
    return {
        "ok": True,
        "name": name,
        "file": str(out.resolve()),
        "style": style_key,
        "mood": resolved_mood,
        "scripts_exported": len(expected_sources),
        "remotes_exported": rem_list,
        "remote_folders": discovered_folders,
        "verification": verification,
    }
