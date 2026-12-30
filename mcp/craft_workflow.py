"""Craft discovery shared by tool-only clients and clients with MCP resources."""

from pathlib import Path

from toolkit import craft
from toolkit.craft_render import VIEWS

GUIDE_URI = "forge://craft/workflow"
START = (
    "For 3D assets start with forge_audit(action='craft_guide') or read forge://craft/workflow. "
    "Use craft_build for styled presets or craft_inspect on the exported GLB. Inspect the seven views "
    "with craft_view. Repair specific defects and compare using previous_revision. "
    "Use craft_studio_verify (or craft_studio_preview) to inspect the exact GLB SHA-256 live in Roblox Studio via EditableMesh + SurfaceAppearance without cloud uploads. "
    "An automated pass leaves a prototype. Never fill in human decisions or claim Studio acceptance."
)
EXAMPLE = {
    "asset": "realistic_industrial_defense_turret",
    "category": "hard_surface",
    "direction": "realistic",
    "style": "realistic_industrial",
    "genre": "arena_shooter",
    "function": "A grounded sentry with independent yaw and pitch",
    "silhouette": "Wide three-foot stance, low receiver and one hooded optic",
    "features": "Continuous bearing, hollow muzzles, anchored outriggers and visible recoil travel",
    "materials": "Painted shell, brushed slide metal, rubber pads and a luminous lens",
    "geometry_style": "machined",
    "detail_density": "midground",
    "platform": "roblox",
    "camera_m": 5,
    "device": "mobile",
    "max_triangles": 3500,
    "dimensions_m": [2.3, 1.92, 3.1],
}
BRIEF = {
    "type": "object",
    "description": "Project design constraints. Call craft_guide for a complete example.",
    "required": [*craft.TEXT, "category", "direction", "platform", "camera_m", "max_triangles"],
    "properties": {
        **{key: {"type": "string", "minLength": 1} for key in craft.TEXT},
        "category": {"type": "string", "enum": list(craft.CATEGORIES)},
        "direction": {"type": "string", "enum": list(craft.DIRECTIONS)},
        "platform": {"type": "string", "enum": ["roblox", "other"]},
        "camera_m": {"type": "number", "exclusiveMinimum": 0},
        "max_triangles": {"type": "integer", "minimum": 1, "maximum": 9999},
        "dimensions_m": {"type": "array", "items": {"type": "number", "exclusiveMinimum": 0},
                         "minItems": 3, "maxItems": 3},
        "reference": {"type": "string", "description": "Accepted revision folder from craft_references"},
    },
}
PROPERTIES = {
    "action": {"type": "string", "enum": ["audit", "craft_guide", "craft_build", "craft_inspect",
                                          "craft_view", "craft_status", "craft_references",
                                          "craft_studio_preview", "craft_studio_verify"]},
    "glb_path": {"type": "string", "description": "Path to a self-contained .glb file for inspection, grading, or Studio preview"},
    "craft_brief": BRIEF,
    "review_dir": {"type": "string", "description": "Library folder for builds, inspections and reference search"},
    "previous_revision": {"type": "string", "description": "Previous folder for comparison with identical brief and size"},
    "revision": {"type": "string", "description": "Exact craft.folder from a build or inspection"},
    "out_path": {"type": "string", "description": "Output .luau path (craft_studio_preview) or directory (craft_studio_verify)"},
    "texture_size": {"type": "integer", "minimum": 16, "maximum": 256, "default": 96,
                     "description": "Max texture side in pixels for Studio EditableImage packing"},
    "studs_per_meter": {"type": "number", "exclusiveMinimum": 0,
                        "description": "Optional scale override for Studio preview (defaults to 1/0.28 Roblox studs/m)"},
    "pose_time": {"type": "number", "minimum": 0,
                  "description": "Optional animation timestamp in seconds for Edit-mode pose preview"},
    "origin_offset": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3,
                      "description": "Optional [X, Y, Z] stud offset for multi-asset diorama staging"},
    "model_name": {"type": "string", "default": "GameForgeStudioPreview",
                   "description": "Workspace Model name for Studio preview staging"},
    "playtest": {"type": "boolean", "default": False,
                 "description": "For craft_studio_verify: start Play mode, verify live RenderStepped animation on Client + console output, and stop Play"},
    "studio_mcp": {"type": "string", "description": "Optional explicit path to local Roblox Studio MCP binary for craft_studio_verify"},
    "keep_in_workspace": {"type": "boolean", "default": False,
                          "description": "For craft_studio_verify: leave GameForgeStudioPreview in Edit Workspace after capture"},
    "view": {"type": "string", "enum": list(VIEWS)},
    "size": {"type": "integer", "minimum": 64, "maximum": 2048, "default": 384},
    "filters": {"type": "object", "description": "Exact brief fields for craft_references"},
}


def guide():
    return {
        "tool": "forge_audit",
        "workflow": START,
        "routing": [
            "Find approved examples with craft_references. Select the art direction, role, camera and device.",
            "For authored Blender models use forge_blender list_mobs, list_nature or list_world and the matching generate action. Then inspect the resulting GLB.",
            "For procedural assets find the exact preset and style with forge_blender list_meshes. Use craft_build to export and inspect together.",
            "Read defects, rules and all views. Examine silhouette first, then joints, mapping and motion. Treat review signals as questions.",
            "Rebuild only affected features. Keep the prior report and supply its folder as previous_revision. Check resolved and new signals.",
            "Verify live in Roblox Studio using craft_studio_verify (connects to running Studio MCP, spawns EditableMesh + SurfaceAppearance in Edit mode with baked COLOR_0, captures multi-angle + animated-pose PNGs, runs StudioInspect, and cleans up) or craft_studio_preview to emit a standalone Luau script. Report missing checks explicitly.",
        ],
        "examples": [
            {"action": "craft_references", "review_dir": "./reviews", "filters": {"category": "hard_surface"}},
            {"action": "craft_build", "review_dir": "./reviews", "craft_brief": EXAMPLE},
            {"action": "craft_inspect", "glb_path": "./model.glb", "review_dir": "./reviews", "craft_brief": EXAMPLE},
            {"action": "craft_view", "revision": "<craft.folder>", "view": "clay"},
            {"action": "craft_status", "revision": "<craft.folder>"},
            {"action": "craft_studio_preview", "revision": "<craft.folder>", "out_path": "./out/preview.luau"},
            {"action": "craft_studio_verify", "revision": "<craft.folder>", "out_path": "./out/studio_verify"},
        ],
        "views": list(VIEWS),
        "categories": craft.CATEGORIES,
        "directions": craft.DIRECTIONS,
        "limits": "Self-contained triangle GLBs and rigid rest poses only. Check animation extremes separately. Skins and morphs require independent review.",
        "human_review": "A reviewer completes review-template.json separately. Use gds.py craft review, then craft integrate. Acceptance requires verified gameplay evidence and explicit human approval.",
    }


def discovery(action, args):
    if action == "craft_guide":
        return guide(), None
    if action == "craft_references":
        if not args.get("review_dir") or not isinstance(args.get("filters", {}), dict):
            raise ValueError("Provide review_dir and optional filters object")
        return craft.references(args["review_dir"], **args.get("filters", {})), None
    if action == "craft_studio_preview":
        from toolkit.studio_preview import DEFAULT_STUDS_PER_METER, generate_studio_preview_luau

        target = args.get("revision") or args.get("glb_path")
        if not target:
            raise ValueError("Provide revision (craft.folder) or glb_path for craft_studio_preview")
        out_path = args.get("out_path")
        if not out_path:
            tpath = Path(target)
            out_path = str((tpath if tpath.is_dir() else tpath.parent) / "studio_preview.luau")
        offset = tuple(float(v) for v in args["origin_offset"]) if args.get("origin_offset") else None
        return generate_studio_preview_luau(
            Path(target),
            Path(out_path),
            texture_size=int(args.get("texture_size", 96)),
            studs_per_meter=float(args.get("studs_per_meter", DEFAULT_STUDS_PER_METER)),
            pose_time=float(args["pose_time"]) if args.get("pose_time") is not None else None,
            origin_offset=offset,
            model_name=str(args.get("model_name") or "GameForgeStudioPreview"),
        ), None
    if action == "craft_studio_verify":
        from toolkit.studio_mcp_client import verify_asset_in_studio
        from toolkit.studio_preview import DEFAULT_STUDS_PER_METER

        target = args.get("revision") or args.get("glb_path")
        if not target:
            raise ValueError("Provide revision (craft.folder) or glb_path for craft_studio_verify")
        out_path = args.get("out_path")
        if not out_path:
            tpath = Path(target)
            out_path = str((tpath if tpath.is_dir() else tpath.parent) / "studio_verify")
        offset = tuple(float(v) for v in args["origin_offset"]) if args.get("origin_offset") else None
        res = verify_asset_in_studio(
            Path(target),
            Path(out_path),
            studio_mcp=args.get("studio_mcp"),
            texture_size=int(args.get("texture_size", 96)),
            studs_per_meter=float(args.get("studs_per_meter", DEFAULT_STUDS_PER_METER)),
            origin_offset=offset,
            model_name=str(args.get("model_name") or "GameForgeStudioPreview"),
            playtest=bool(args.get("playtest", False)),
            keep_in_workspace=bool(args.get("keep_in_workspace", False)),
        )
        prev = Path(res["preview"]) if res.get("preview") else None
        return res, (prev if prev and prev.is_file() else None)
    if not args.get("revision"):
        raise ValueError("Provide the revision folder returned in craft.folder")
    folder = Path(args["revision"])
    report, level = craft._status(folder)
    result = {"quality_level": level, "automated_passed": report["automated_passed"],
              "defects": report["defects"], "rules": report["rules"], "views": list(VIEWS)}
    if (folder / "decision.json").exists():
        result["failed_checks"] = craft._read(folder / "decision.json")["failures"]
    if action == "craft_status":
        return result, None
    if args.get("view") not in VIEWS:
        raise ValueError(f"Choose a view from {VIEWS}")
    result["view"] = args["view"]
    return result, folder / (args["view"] + ".png")
