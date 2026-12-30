"""Decomposed engine-ready collision primitives derived from sculpted mesh geometry."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .mesh_catalog import Design
    from .mesh_generator import MeshData


def _r(val: float) -> float:
    return round(val, 4)


def _box(name: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> dict[str, Any]:
    sx = max(0.02, x1 - x0)
    sy = max(0.02, y1 - y0)
    sz = max(0.02, z1 - z0)
    return {
        "type": "box",
        "name": name,
        "center": [_r((x0 + x1) * 0.5), _r((y0 + y1) * 0.5), _r((z0 + z1) * 0.5)],
        "size": [_r(sx), _r(sy), _r(sz)],
    }


def _cyl(name: str, cx: float, cz: float, y0: float, y1: float, radius: float) -> dict[str, Any]:
    h = max(0.02, y1 - y0)
    return {
        "type": "cylinder",
        "name": name,
        "center": [_r(cx), _r((y0 + y1) * 0.5), _r(cz)],
        "radius": _r(max(0.02, radius)),
        "height": _r(h),
    }


def _band_box(name: str, positions: list[tuple[float, float, float]], y_lo: float, y_hi: float) -> dict[str, Any] | None:
    pts = [p for p in positions if y_lo - 1e-4 <= p[1] <= y_hi + 1e-4]
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    zs = [p[2] for p in pts]
    return _box(name, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def scale_collision(colliders: list[dict[str, Any]], scale: float) -> list[dict[str, Any]]:
    """Uniformly scale a list of collision primitives."""
    if scale == 1.0:
        return colliders
    out: list[dict[str, Any]] = []
    for c in colliders:
        item = dict(c)
        item["center"] = [_r(v * scale) for v in c["center"]]
        if c["type"] == "box":
            item["size"] = [_r(v * scale) for v in c["size"]]
        elif c["type"] == "cylinder":
            item["radius"] = _r(c["radius"] * scale)
            item["height"] = _r(c["height"] * scale)
        out.append(item)
    return out


_CYLINDRICAL_FAMILIES = {
    "cargo_barrel", "alchemy_cauldron", "courtyard_well", "windmill",
    "iron_cage", "ward_totem", "nexus_obelisk", "signal_mast",
    "candelabrum", "armillary", "garden_fountain", "field_generator",
    "flower_planter", "cliff_boulder", "shrub_cluster", "mushroom_grove",
    "water_pool",
}

_PORTAL_ARCH_FAMILIES = {
    "arcade_window", "waystation", "market_stall", "lookout_platform", "shrine_altar",
}


def compute_collision(mesh: MeshData, design: Design | None) -> list[dict[str, Any]]:
    """Build tight decomposed collision hulls (walkable portals, ramps, cylinders, compound boxes)."""
    pos = mesh.positions
    if not pos:
        return []
    xs = [p[0] for p in pos]
    ys = [p[1] for p in pos]
    zs = [p[2] for p in pos]
    lo_x, hi_x = min(xs), max(xs)
    lo_y, hi_y = min(ys), max(ys)
    lo_z, hi_z = min(zs), max(zs)
    w, h, d = hi_x - lo_x, hi_y - lo_y, hi_z - lo_z
    cx, cz = (lo_x + hi_x) * 0.5, (lo_z + hi_z) * 0.5

    fam = design.family if design else mesh.name
    cat = design.category if design else "classic"

    # Walkable modular level kit pieces: NEVER one solid blocking AABB!
    if fam == "doorway_wall":
        return [
            _box("pier_left", lo_x, -1.00, lo_y, hi_y, lo_z, hi_z),
            _box("pier_right", 1.00, hi_x, lo_y, hi_y, lo_z, hi_z),
            _box("lintel", -1.00, 1.00, 2.24, hi_y, lo_z, hi_z),
        ]
    if fam == "corner_wall":
        return [
            _box("wing_x", lo_x, hi_x, lo_y, hi_y, lo_z, lo_z + 0.86),
            _box("wing_z", lo_x, lo_x + 0.86, lo_y, hi_y, lo_z + 0.86, hi_z),
        ]
    if fam == "floor_tile":
        return [_box("deck", lo_x, hi_x, lo_y, hi_y, lo_z, hi_z)]
    if fam == "cover_barricade":
        split_y = lo_y + h * 0.54
        lower = _band_box("base_wall", pos, lo_y, split_y)
        upper = _band_box("upper_crest", pos, split_y, hi_y)
        return [c for c in (lower, upper) if c]
    if fam == "ramp_module":
        # 5 walkable stepped deck slices + side curbs + rear bulkhead.
        cols: list[dict[str, Any]] = []
        steps = 5
        dz = (hi_z - lo_z) / steps
        for i in range(steps):
            z1 = hi_z - i * dz
            z0 = z1 - dz
            y_top = 0.08 + 1.92 * ((i + 1) / steps)
            y_bot = max(lo_y, y_top - 0.34)
            cols.append(_box(f"ramp_step_{i}", lo_x + 0.16, hi_x - 0.16, y_bot, y_top, z0, z1))
        cols.append(_box("curb_left", lo_x, lo_x + 0.24, lo_y, hi_y, lo_z, hi_z))
        cols.append(_box("curb_right", hi_x - 0.24, hi_x, lo_y, hi_y, lo_z, hi_z))
        cols.append(_box("rear_bulkhead", lo_x, hi_x, lo_y, 2.00, lo_z, lo_z + 0.30))
        return cols
    if fam == "catwalk_span":
        cols = [
            _box("deck", lo_x, hi_x, 1.72, 2.08, -1.16, 1.16),
            _box("rail_north", lo_x, hi_x, 2.08, hi_y, -1.16, -0.96),
            _box("rail_south", lo_x, hi_x, 2.08, hi_y, 0.96, 1.16),
        ]
        for sx, tag_x in ((-1, "w"), (1, "e")):
            for sz, tag_z in ((-1, "n"), (1, "s")):
                px, pz = sx * 1.84, sz * 1.08
                cols.append(_box(f"stanchion_{tag_x}{tag_z}", px - 0.14, px + 0.14, lo_y, 1.72, pz - 0.14, pz + 0.14))
        return cols

    # Walkable fractured ruin arch & organic biome hero tree.
    if fam == "ruin_arch":
        return [
            _box("pier_left", lo_x, -0.92, lo_y, hi_y, lo_z, hi_z),
            _box("pier_right", 0.92, hi_x, lo_y, lo_y + h * 0.56, lo_z, hi_z),
            _box("broken_arch", lo_x, 0.35, lo_y + h * 0.72, hi_y, lo_z, hi_z),
        ]
    if fam == "hero_tree":
        return [
            _cyl("trunk", cx * 0.35, cz * 0.35, lo_y, lo_y + h * 0.62, max(0.28, min(w, d) * 0.16)),
            _cyl("canopy", cx, cz, lo_y + h * 0.58, hi_y, max(w, d) * 0.44),
        ]

    # Walkable open bridges and architectural portals.
    if fam == "garden_bridge":
        return [
            _box("deck_left", lo_x, lo_x + w * 0.32, lo_y, lo_y + h * 0.38, lo_z, hi_z),
            _box("deck_crown", lo_x + w * 0.28, hi_x - w * 0.28, lo_y + h * 0.24, lo_y + h * 0.48, lo_z, hi_z),
            _box("deck_right", hi_x - w * 0.32, hi_x, lo_y, lo_y + h * 0.38, lo_z, hi_z),
            _box("rail_front", lo_x, hi_x, lo_y + h * 0.34, hi_y, hi_z - 0.20, hi_z),
            _box("rail_back", lo_x, hi_x, lo_y + h * 0.34, hi_y, lo_z, lo_z + 0.20),
        ]
    if fam in _PORTAL_ARCH_FAMILIES:
        pier_w = max(0.24, w * 0.22)
        return [
            _box("pier_left", lo_x, lo_x + pier_w, lo_y, hi_y * 0.72, lo_z, hi_z),
            _box("pier_right", hi_x - pier_w, hi_x, lo_y, hi_y * 0.72, lo_z, hi_z),
            _box("roof_header", lo_x, hi_x, lo_y + h * 0.68, hi_y, lo_z, hi_z),
        ]

    # Cylindrical props: plinth + shaft cylinders fitted to mesh slices.
    if fam in _CYLINDRICAL_FAMILIES:
        r_all = max(w, d) * 0.5
        if h > 1.35:
            split = lo_y + h * 0.35
            lo_pts = [p for p in pos if p[1] <= split]
            hi_pts = [p for p in pos if p[1] >= split]
            cols = []
            if lo_pts:
                r_lo = max(max(p[0] for p in lo_pts) - min(p[0] for p in lo_pts),
                           max(p[2] for p in lo_pts) - min(p[2] for p in lo_pts)) * 0.5
                cols.append(_cyl("base", cx, cz, lo_y, split, r_lo))
            if hi_pts:
                r_hi = max(max(p[0] for p in hi_pts) - min(p[0] for p in hi_pts),
                           max(p[2] for p in hi_pts) - min(p[2] for p in hi_pts)) * 0.5
                cols.append(_cyl("body", cx, cz, split, hi_y, r_hi))
            if cols:
                return cols
        return [_cyl("body", cx, cz, lo_y, hi_y, r_all)]

    # Vehicles: lower hull/wheelbase + tighter upper cabin/sail.
    if cat == "vehicles":
        split_y = lo_y + h * (0.34 if fam in ("cloud_junk", "sand_sled", "balloon_ferry") else 0.48)
        lower = _band_box("chassis", pos, lo_y, split_y)
        upper = _band_box("superstructure", pos, split_y, hi_y)
        return [c for c in (lower, upper) if c]

    # Tall/compound props, furniture, turrets, weapons, creatures: 2-band tight vertex-fitted hull.
    if h >= 0.75 and (w >= 0.45 or d >= 0.45):
        split_y = lo_y + h * 0.48
        lower = _band_box("lower_hull", pos, lo_y, split_y)
        upper = _band_box("upper_hull", pos, split_y, hi_y)
        if lower and upper:
            return [lower, upper]

    return [_box("hull", lo_x, hi_x, lo_y, hi_y, lo_z, hi_z)]
