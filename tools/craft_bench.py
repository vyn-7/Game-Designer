"""Matched inspection of a frozen, representative baseline and current Game-Forge exports."""

import argparse
import json
from pathlib import Path
from time import monotonic

from toolkit.craft import _status, inspect
from toolkit.mesh_catalog import DESIGNS
from toolkit.mesh_generator import generate_mesh_asset

CASES = {
    "realistic_industrial_defense_turret": (
        "hard_surface",
        "Tripod with a single hooded optic",
        "Check bearing contact and twin bores",
    ),
    "mecha_scifi_defense_turret": (
        "hard_surface",
        "Broad armored shoulders",
        "Check pivot clearance and trunnions",
    ),
    "cyberpunk_neon_defense_turret": (
        "hard_surface",
        "Low pod and long barrels",
        "Separate the visor from its housing",
    ),
    "retro_psx_horror_defense_turret": (
        "hard_surface",
        "Faceted sentry",
        "Keep the stepped profile readable",
    ),
    "stylized_adventure_lantern_fox": (
        "organic",
        "Seated fox with curled brush",
        "Check paw contact and facial expression",
    ),
    "medieval_fantasy_windmill": (
        "environment",
        "Tapered mill with projecting sails",
        "Check axle and balcony joins",
    ),
    "pixel_3d_hd2d_war_helm": (
        "equipment",
        "Stepped visor with winged trim",
        "Preserve intentional grid steps",
    ),
    "dark_fantasy_scythe": ("equipment", "Hooked blade with a long haft", "Check edge and grip separation"),
}


def design(name):
    category, silhouette, features = CASES[name]
    d = DESIGNS[name]
    return {
        "asset": name,
        "category": category,
        "function": d.description,
        "silhouette": silhouette,
        "features": features,
        "materials": "Separate structural surfaces, trim and focal features",
        "style": d.style,
        "direction": "realistic" if d.style == "realistic_industrial" else "stylized",
        "platform": "roblox",
        "genre": "action",
        "camera_m": 5,
        "device": "desktop",
        "geometry_style": "faceted" if d.style in ("pixel_3d_hd2d", "retro_psx_horror") else "contoured",
        "detail_density": "midground",
        "max_triangles": 600 if d.style == "retro_psx_horror" else 6000,
    }


def summarize(path):
    report, level = _status(path)
    qa = report["qa"]["glb_qa"]
    metrics = qa["inspection"]["metrics"]
    reviewed = (path / "decision.json").is_file()
    checks = json.loads((path / "decision.json").read_text())["checks"] if reviewed else {}
    return {
        "level": level,
        "technical": qa["passed"],
        "automated": report["automated_passed"],
        "reference_fit": checks.get("reference_fit", {}).get("passed"),
        "visual": not json.loads((path / "decision.json").read_text())["failures"] if reviewed else None,
        "studio": True if level == "accepted" else None,
        "revision": report["revision"],
        "signals": [d["code"] for d in report["defects"]],
        "triangles": qa["triangles"],
        "detached": qa["inspection"]["geometry_audit"]["floating_parts"],
        "sharp_fraction": metrics["sharp_edge_fraction"],
        "stretched_fraction": metrics["stretched_uv_area_fraction"],
        "bytes": report["bytes"],
        "inspection_seconds": report["seconds"],
        "folder": str(path),
    }


def run(baseline, out, size):
    out.mkdir(parents=True, exist_ok=False)
    results = {}
    for name in CASES:
        spec = design(name)
        original = baseline / (name + ".glb")
        start = monotonic()
        generate_mesh_asset(name, out / "exports", formats=("glb",))
        elapsed = monotonic() - start
        current = out / "exports" / original.name
        first = inspect(original, out / name, spec, size=size)
        changed = original.read_bytes() != current.read_bytes()
        final = (
            inspect(current, out / name, spec, previous=first["folder"], size=size) if changed else first
        )
        results[name] = {
            "changed": changed,
            "generation_seconds": round(elapsed, 3),
            "baseline": summarize(Path(first["folder"])),
            "current": summarize(Path(final["folder"])),
        }
        print(name, results[name]["current"]["signals"], flush=True)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--size", type=int, default=192)
    parser.add_argument(
        "--refresh", action="store_true", help="Read later reviews without overwriting the run"
    )
    args = parser.parse_args()
    if args.refresh:
        result = json.loads((args.out / "results.json").read_text())
        for pair in result.values():
            for phase in ("baseline", "current"):
                pair[phase] = summarize(Path(pair[phase]["folder"]))
        print(json.dumps(result, indent=2))
    else:
        result = run(args.baseline, args.out, args.size)
        (args.out / "results.json").write_text(json.dumps(result, indent=2))
