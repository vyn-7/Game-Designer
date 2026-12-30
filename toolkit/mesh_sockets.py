"""Engine-ready glTF attachment socket and pivot coordinates for all styled meshes."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .mesh_catalog import Design
    from .mesh_generator import MeshData

Vec3 = tuple[float, float, float]


def _r3(x: float, y: float, z: float) -> Vec3:
    return (round(x, 4), round(y, 4), round(z, 4))


def compute_sockets(mesh: MeshData, design: Design) -> dict[str, Vec3]:
    """Derive accurate named socket and pivot transforms from the built mesh bounds."""
    if not mesh.positions:
        return {}
    xs = [p[0] for p in mesh.positions]
    ys = [p[1] for p in mesh.positions]
    zs = [p[2] for p in mesh.positions]
    lo_x, hi_x = min(xs), max(xs)
    lo_y, hi_y = min(ys), max(ys)
    lo_z, hi_z = min(zs), max(zs)
    cx = (lo_x + hi_x) * 0.5
    cy = (lo_y + hi_y) * 0.5
    cz = (lo_z + hi_z) * 0.5
    w = hi_x - lo_x
    h = hi_y - lo_y
    d = hi_z - lo_z

    fam = design.family
    cat = design.category
    tech = design.style in ("realistic_industrial", "cyberpunk_neon", "mecha_scifi", "retro_psx_horror")

    sockets: dict[str, Vec3] = {
        "Socket_Ground": _r3(0.0, lo_y, 0.0),
        "Socket_Top": _r3(cx, hi_y, cz),
    }

    if fam == "tactical_rifle":
        sockets["Socket_Grip"] = _r3(lo_x + w * 0.30, lo_y + h * 0.38, 0.0)
        sockets["Socket_Muzzle"] = _r3(hi_x, lo_y + h * 0.68, 0.0)
        sockets["Socket_Optic"] = _r3(cx, hi_y, 0.0)
    elif fam == "defense_turret":
        sockets["Pivot_Yaw"] = _r3(0.0, lo_y + h * 0.44, 0.0)
        if tech:
            parts = {p["name"]: p for p in mesh.parts}
            sockets["Pivot_Yaw"] = _r3(*parts["turret_head"]["pivot"])
            barrels = parts["turret_barrels"]
            sockets["Pivot_Pitch"] = _r3(*barrels["pivot"])
            rim = {mesh.positions[v] for t in barrels["tris"] for v in mesh.indices[3*t:3*t+3]
                   if abs(mesh.positions[v][2]-hi_z) < 1e-6}
            for side, label in ((-1,"L"),(1,"R")):
                xs = [x for x,y,z in rim if x*side > 0]
                sockets["Socket_Muzzle_"+label] = _r3((min(xs)+max(xs))/2, barrels["pivot"][1], hi_z)
        else:
            sockets["Pivot_Pitch"] = _r3(0.0, lo_y + h * 0.82, 0.0)
            sockets["Socket_Effect"] = _r3(0.0, lo_y + h * 0.84, 0.0)
    elif fam in ("nexus_obelisk", "ward_totem", "shrine_altar", "signal_mast", "candelabrum", "armillary", "garden_fountain"):
        ef_y = lo_y + h * (0.64 if fam in ("nexus_obelisk", "ward_totem", "shrine_altar") else 0.78)
        sockets["Socket_Effect"] = _r3(0.0, ef_y, 0.0)
    elif fam == "alchemy_cauldron":
        sockets["Socket_Effect"] = _r3(0.0, lo_y + h * 0.64, 0.0)
        sockets["Socket_Interact"] = _r3(0.0, lo_y + h * 0.50, hi_z + 0.15)
    elif fam == "guild_banner":
        sockets["Socket_Grip"] = _r3(0.0, lo_y + h * 0.42, 0.0)
        sockets["Socket_Emblem"] = _r3(0.0, lo_y + h * 0.56, hi_z)
    elif fam in ("forge_anvil", "workbench", "apothecary_table"):
        sockets["Socket_WorkSurface"] = _r3(0.0, lo_y + h * (0.90 if fam == "forge_anvil" else 0.52), 0.0)
        sockets["Socket_Interact"] = _r3(0.0, lo_y + h * 0.48, hi_z + 0.25)
    elif fam == "vintage_terminal":
        sockets["Socket_Screen"] = _r3(0.0, lo_y + h * 0.74, hi_z * 0.45)
        sockets["Socket_Interact"] = _r3(0.0, lo_y + h * 0.50, hi_z + 0.30)
    elif fam in ("vending_kiosk", "field_generator", "supply_crate", "iron_cage", "cargo_barrel"):
        sockets["Socket_Interact"] = _r3(0.0, cy, hi_z + 0.20)
        if fam == "supply_crate":
            sockets["Socket_Lid"] = _r3(0.0, hi_y, 0.0)
        elif fam == "iron_cage":
            sockets["Socket_Interior"] = _r3(0.0, lo_y + h * 0.45, 0.0)
        elif fam == "cargo_barrel":
            sockets["Socket_Spout"] = _r3(0.0, lo_y + h * (0.96 if tech else 0.28), hi_z)
    elif fam == "war_helm":
        sockets["Socket_Head"] = _r3(0.0, lo_y + h * 0.42, 0.0)
    elif fam == "gauntlet":
        sockets["Socket_Wrist"] = _r3(0.0, lo_y + h * 0.16, 0.0)
    elif fam in ("expedition_pack", "quiver", "glider"):
        sockets["Socket_Back"] = _r3(0.0, cy, lo_z)
    elif fam in ("spear", "scythe", "trident"):
        sockets["Socket_Grip"] = _r3(0.0, lo_y + h * 0.42, 0.0)
        sockets["Socket_Tip"] = _r3(lo_x if fam == "scythe" else 0.0, hi_y, 0.0)
    elif fam == "longbow":
        sockets["Socket_Grip"] = _r3(0.0, cy, 0.0)
        sockets["Socket_Nock"] = _r3(hi_x, cy, 0.0)
    elif fam == "crossbow":
        sockets["Socket_Grip"] = _r3(0.0, lo_y + h * 0.32, 0.0)
        sockets["Socket_Muzzle"] = _r3(0.0, hi_y, hi_z * 0.65)
    elif fam in ("battle_harp", "spellbook", "concert_harp", "book_lectern"):
        sockets["Socket_Grip"] = _r3(0.0, lo_y + h * 0.46, 0.0)
        sockets["Socket_Effect"] = _r3(cx, cy, hi_z)
    elif fam == "windmill":
        sockets["Pivot_Rotor"] = _r3(0.0, lo_y + h * 0.68, hi_z * 0.85)
    elif fam in ("throne", "park_bench", "waystation"):
        sockets["Socket_Seat"] = _r3(0.0, lo_y + h * (0.28 if fam == "throne" else 0.42), cz + d * 0.06)
    elif cat == "vehicles":
        sockets["Socket_Seat"] = _r3(0.0, lo_y + h * (0.22 if fam == "balloon_ferry" else 0.52), 0.0)
        sockets["Socket_Front"] = _r3(hi_x, cy, 0.0)
    elif cat == "creatures":
        sockets["Socket_Head"] = _r3(0.0, lo_y + h * 0.72, cz + d * 0.14)
        sockets["Socket_Center"] = _r3(cx, cy, cz)
    elif cat == "foliage":
        if fam == "hero_tree":
            sockets["Socket_Canopy"] = _r3(cx, lo_y + h * 0.72, cz)
        elif fam == "ruin_arch":
            sockets["Socket_Passage"] = _r3(0.0, lo_y, 0.0)
            sockets["Socket_Effect"] = _r3(cx, lo_y + h * 0.65, cz)
        elif fam == "water_pool":
            sockets["Socket_WaterSurface"] = _r3(0.0, lo_y + 0.26, 0.0)
        else:
            sockets["Socket_Effect"] = _r3(cx, lo_y + h * 0.62, cz)
    elif cat == "levelkit":
        if fam == "floor_tile":
            sockets["Socket_Snap_N"] = _r3(0.0, lo_y, -2.0)
            sockets["Socket_Snap_S"] = _r3(0.0, lo_y, 2.0)
            sockets["Socket_Snap_W"] = _r3(-2.0, lo_y, 0.0)
            sockets["Socket_Snap_E"] = _r3(2.0, lo_y, 0.0)
            sockets["Socket_Deck"] = _r3(0.0, hi_y, 0.0)
        elif fam == "doorway_wall":
            sockets["Socket_Snap_L"] = _r3(-2.0, lo_y, 0.0)
            sockets["Socket_Snap_R"] = _r3(2.0, lo_y, 0.0)
            sockets["Socket_Doorway"] = _r3(0.0, lo_y, 0.0)
        elif fam == "corner_wall":
            sockets["Socket_Snap_E"] = _r3(2.0, lo_y, -1.65)
            sockets["Socket_Snap_S"] = _r3(-1.65, lo_y, 2.0)
            sockets["Socket_Corner"] = _r3(-1.65, lo_y, -1.65)
        elif fam == "cover_barricade":
            sockets["Socket_Cover_Front"] = _r3(0.0, lo_y, hi_z + 0.35)
            sockets["Socket_Cover_Back"] = _r3(0.0, lo_y, lo_z - 0.35)
        elif fam == "ramp_module":
            sockets["Socket_RampBottom"] = _r3(0.0, lo_y, 2.0)
            sockets["Socket_RampTop"] = _r3(0.0, 2.0, -2.0)
        elif fam == "catwalk_span":
            sockets["Socket_Snap_W"] = _r3(-2.0, 2.0, 0.0)
            sockets["Socket_Snap_E"] = _r3(2.0, 2.0, 0.0)
            sockets["Socket_Deck"] = _r3(0.0, 2.0, 0.0)
    elif cat == "architecture":
        sockets["Socket_Entry"] = _r3(0.0, lo_y, hi_z)
        sockets["Socket_Snap_L"] = _r3(lo_x, lo_y, 0.0)
        sockets["Socket_Snap_R"] = _r3(hi_x, lo_y, 0.0)
    else:
        sockets["Socket_Center"] = _r3(cx, cy, cz)

    return sockets
