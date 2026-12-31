"""Offline workbench for the local Studio bridge."""
from __future__ import annotations

import json
from pathlib import Path

from .gameplay_constructor import GAMEPLAY_ARCHETYPES
from .map_constructor import MAP_ARCHETYPES
from .style_profiles import STYLE_PROFILES
from .ui_constructor import UI_ARCHETYPES, _STYLE_UI_THEMES
from .vertical_slice import VERTICAL_SLICE_PRESETS


_WEB = Path(__file__).with_name("workbench")


def render_workbench_html() -> str:
    data = {
        "STYLES": sorted(STYLE_PROFILES),
        "THEMES": _STYLE_UI_THEMES,
        "UI_ARCHS": list(UI_ARCHETYPES),
        "GP_ARCHS": list(GAMEPLAY_ARCHETYPES),
        "MAP_ARCHS": list(MAP_ARCHETYPES),
        "SLICES": {
            key: {
                "style": preset["style"],
                "genre": preset["genre"],
                "ui": preset["ui_archetype"],
                "gameplay": preset["gameplay_archetype"],
                "map": preset["map_archetype"],
                "remotes": preset["remotes"],
            }
            for key, preset in VERTICAL_SLICE_PRESETS.items()
        },
    }
    template = (_WEB / "index.html").read_text(encoding="utf-8")
    return (
        template.replace("__CSS__", (_WEB / "workbench.css").read_text(encoding="utf-8"))
        .replace("__JS__", (_WEB / "workbench.js").read_text(encoding="utf-8"))
        .replace("__DATA__", json.dumps(data).replace("<", r"\u003c"))
    )
