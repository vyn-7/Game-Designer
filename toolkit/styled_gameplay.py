"""Genre-essential gameplay meshes for shooter, horror, MOBA, MMORPG, simulation and pixel games."""
from __future__ import annotations

from typing import NamedTuple

from . import gameplay_combat, gameplay_world

FAMILIES = {
    "tactical_rifle": "Contoured rifle or arcane firearm with receiver, magazine, optic and muzzle brake",
    "defense_turret": "Armored automated sentry turret or arcane lane tower on a braced pedestal",
    "nexus_obelisk": "Stepped MOBA nexus or MMORPG waypoint obelisk with braced crystal core and buttresses",
    "ward_totem": "Carved open-cage vision ward or beacon lantern with suspended core lens",
    "field_generator": "Tubular-frame portable power generator or brass arcane dynamo with tank and muffler",
    "iron_cage": "Forged ribbed dungeon gibbet cage or pressurized specimen containment pod",
    "supply_crate": "Ribbed tactical weapon case or barrel-vaulted iron-strapped treasure chest",
    "vintage_terminal": "Curved-bezel CRT security terminal or mechanical runic scrying console",
    "forge_anvil": "Continuous-profile blacksmith anvil on a hooped stump with hammer and tongs",
    "alchemy_cauldron": "Hollow bilge-curved cauldron on tripod legs over a hearth with potion and ladle",
    "guild_banner": "Fluted war standard with weighted plinth and S-curved waving cloth pennant",
    "vending_kiosk": "Chamfered vendor kiosk with recessed stocked display window, keypad and chute",
    "cargo_barrel": "Ribbed steel hazmat drum with bung caps or hooped bilge-curved oak tavern keg",
    "workbench": "Angled-trestle crafting station with front vise, pegboard tools and work lamp",
}


class Spec(NamedTuple):
    archetype: str   # tech, fantasy, eastern, desert, horror, pixel
    scale_x: float
    scale_y: float
    flare: float
    ribs: int


SPECS = {
    "realistic_industrial": Spec("tech", 1.02, 1.00, 1.04, 5),
    "anime_action": Spec("eastern", 1.06, 1.08, 1.16, 4),
    "dark_fantasy": Spec("fantasy", 0.94, 1.16, 1.14, 5),
    "cyberpunk_neon": Spec("tech", 1.05, 0.98, 1.12, 4),
    "stylized_adventure": Spec("fantasy", 1.04, 0.98, 1.08, 4),
    "lowpoly_vibrant": Spec("fantasy", 1.02, 0.94, 1.06, 3),
    "retro_psx_horror": Spec("horror", 0.92, 0.96, 0.95, 3),
    "voxel_craft": Spec("pixel", 1.00, 0.96, 1.02, 4),
    "mecha_scifi": Spec("tech", 1.10, 1.06, 1.18, 6),
    "cel_cartoon": Spec("fantasy", 1.12, 0.92, 1.22, 4),
    "pixel_3d_hd2d": Spec("pixel", 0.96, 1.02, 1.05, 4),
    "medieval_fantasy": Spec("fantasy", 0.98, 1.06, 1.04, 5),
    "mythic_eastern": Spec("eastern", 1.08, 1.12, 1.20, 6),
    "desert_nomad": Spec("desert", 1.00, 1.04, 1.10, 5),
}


def build(b, family: str) -> None:
    spec = SPECS[b.style]
    if family in gameplay_combat.BUILDERS:
        gameplay_combat.BUILDERS[family](b, spec)
    else:
        gameplay_world.BUILDERS[family](b, spec)
