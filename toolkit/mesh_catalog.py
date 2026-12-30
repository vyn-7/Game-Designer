"""Registry of original, style-specific low-poly models."""
from __future__ import annotations

from typing import NamedTuple

from . import (
    styled_architecture,
    styled_creatures,
    styled_foliage,
    styled_gameplay,
    styled_gear,
    styled_levelkit,
    styled_objects,
    styled_vehicles,
)
from .mesh_workshop import FINISHES, Workshop


class Design(NamedTuple):
    style: str
    category: str
    family: str
    description: str


_PACKS = {
    "architecture": styled_architecture,
    "gear": styled_gear,
    "objects": styled_objects,
    "creatures": styled_creatures,
    "gameplay": styled_gameplay,
    "levelkit": styled_levelkit,
    "foliage": styled_foliage,
}
DESIGNS = {
    f"{style}_{family}": Design(style, category, family, description)
    for category, pack in _PACKS.items()
    for family, description in pack.FAMILIES.items()
    for style in FINISHES
}
DESIGNS.update({
    f"{style}_{family}": Design(style, "vehicles", family, description)
    for family, (style, description) in styled_vehicles.VEHICLES.items()
})
PRESETS = {name: entry.description for name, entry in DESIGNS.items()}
CATEGORIES = (*_PACKS, "vehicles")


def build(mesh):
    from .mesh_animation import compute_animations
    from .mesh_collision import compute_collision
    from .mesh_shading import apply_auto_smooth_normals, bake_cavity_and_wear
    from .mesh_sockets import compute_sockets

    entry = DESIGNS[mesh.name]
    pack = styled_vehicles if entry.category == "vehicles" else _PACKS[entry.category]
    pack.build(Workshop(mesh, entry.style), entry.family)
    apply_auto_smooth_normals(mesh, entry)
    mesh.shade = bake_cavity_and_wear(mesh, entry)
    mesh.sockets = compute_sockets(mesh, entry)
    mesh.collision = compute_collision(mesh, entry)
    mesh.animations = compute_animations(mesh, entry)
