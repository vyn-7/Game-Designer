"""Review and revision contracts. Synthetic evidence is confined to temporary test folders."""

import json
from pathlib import Path

import pytest
from PIL import Image

from mcp.roblox_forge_mcp import dispatch_tool
from toolkit import cli, craft
from toolkit.craft_metrics import measure_glb
from toolkit.mesh_generator import build_mesh, write_glb

BRIEF = Path(__file__).parents[1] / "docs/sentry-brief.json"


@pytest.fixture
def case(tmp_path, monkeypatch):
    def views(glb, out, *, size):
        image = Image.new("RGBA", (size, size))
        for x in range(size // 4, 3 * size // 4):
            image.paste((x * 255 // size, 100, 180, 255), (x, size // 4, x + 1, 3 * size // 4))
        for name in craft.VIEWS:
            image.save(out / f"{name}.png")
        return {v: f"{v}.png" for v in craft.VIEWS}

    monkeypatch.setattr(craft, "render_views", views)
    brief = json.loads(BRIEF.read_text())
    path = tmp_path / "sentry.glb"
    write_glb(build_mesh(brief["asset"]), path)
    return path, tmp_path / "library", brief


def form(folder, passed=True):
    data = json.loads((folder / "review-template.json").read_text())
    data["reviewer"] = "Test fixture"
    for key, check in data["checks"].items():
        check.update(passed=passed, observation=f"fixture {key}")
    return data


@pytest.mark.parametrize("style", ["realistic_industrial", "mecha_scifi", "cyberpunk_neon"])
def test_sentry_contact_mapping_and_pivots(tmp_path, style):
    mesh = build_mesh(style + "_defense_turret")
    parts = {p["name"]: p for p in mesh.parts}
    assert mesh.sockets["Pivot_Yaw"] == parts["turret_head"]["pivot"]
    assert mesh.sockets["Pivot_Pitch"] == parts["turret_barrels"]["pivot"]
    for label in ("L", "R"):
        x, y, z = mesh.sockets["Socket_Muzzle_" + label]
        radii = [((a - x) ** 2 + (b - y) ** 2) ** 0.5 for a, b, c in mesh.positions if abs(c - z) < 1e-6]
        assert min(radii) == pytest.approx(0.055)
    path = tmp_path / "test.glb"
    write_glb(mesh, path)
    m = measure_glb(path)
    assert not m["geometry_audit"]["floating_parts"]
    assert m["metrics"]["stretched_uv_area_fraction"] < 0.01
    assert m["metrics"]["nonmanifold_edges"] == m["metrics"]["open_edges"] == 0
    assert m["triangles"] <= 3500


def test_failed_budget_review_and_revision(case):
    path, library, brief = case
    first = craft.inspect(path, library, dict(brief, max_triangles=42))
    folder = Path(first["folder"])
    assert not first["automated_passed"]
    assert "PROJECT_BUDGET" in {d["code"] for d in first["defects"]}
    assert craft.review(folder, form(folder))["quality_level"] == "prototype"
    with pytest.raises(ValueError, match="refined"):
        craft.integrate(folder)
    with pytest.raises(ValueError, match="same brief"):
        craft.inspect(path, library, brief, previous=folder)


def test_review_regression_and_changed_evidence(case):
    path, library, brief = case
    first = craft.inspect(path, library, brief)
    folder = Path(first["folder"])
    assert first["automated_passed"] and first["quality_level"] == "prototype"
    incomplete = form(folder)
    incomplete["checks"].pop("assembly")
    with pytest.raises(ValueError, match="criterion"):
        craft.review(folder, incomplete)
    reject = form(folder)
    reject["checks"]["assembly"]["passed"] = False
    assert "assembly" in craft.review(folder, reject)["failures"]
    with pytest.raises(ValueError, match="unchanged"):
        craft.inspect(path, library, brief, previous=folder)
    write_glb(build_mesh(brief["asset"], scale=2), path)
    second = craft.inspect(path, library, brief, previous=folder)
    assert second["revision"] == 1 and "repair_assembly" in second["rules"]
    assert not second["automated_passed"] and "DIMENSIONS" in second["new_signals"]
    current = Path(second["folder"])
    with pytest.raises(ValueError, match="digest"):
        craft.review(current, form(folder))
    (current / "clay.png").write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed"):
        craft.review(current, form(current))


def test_studio_required_and_references(case, tmp_path):
    path, library, brief = case
    report = craft.inspect(path, library, brief)
    folder = Path(report["folder"])
    assert craft.review(folder, form(folder))["quality_level"] == "refined"
    assert not craft.references(library)
    with pytest.raises(ValueError, match="accepted"):
        craft.inspect(path, library, dict(brief, reference=str(folder)))
    project = tmp_path / "project"
    project.mkdir()
    kit = BRIEF.parents[1] / "kits/roblox/LightingRig.luau"
    (project / kit.name).write_bytes(kit.read_bytes())
    assert craft.integrate(folder, project=project)["quality_level"] == "production_candidate"
    assert not craft.references(library)
    dump = tmp_path / "dump.json"
    dump.write_text("{}")
    args = {
        "project": project,
        "studio_dump": dump,
        "capture": folder / "front.png",
        "reviewer": "test",
        "observation": "fixture",
    }
    with pytest.raises(ValueError, match="audit failed"):
        craft.integrate(folder, **args)
    dump.write_text(
        json.dumps(
            {"lighting": {"has_atmosphere": True, "global_shadows": True}, "stats": {"total_parts": 3}}
        )
    )
    with pytest.raises(ValueError, match="Explicit approval"):
        craft.integrate(folder, **args)
    with pytest.raises(ValueError, match="archived inspection"):
        craft.integrate(folder, approve=True, **args)
    image = Image.new("RGB", (128, 128), (30, 44, 64))
    for x in range(32, 96):
        image.paste((x * 2, 140, 165), (x, 32, x + 1, 96))
    args["capture"] = tmp_path / "gameplay.png"
    image.save(args["capture"])
    assert craft.integrate(folder, approve=True, **args)["quality_level"] == "accepted"
    assert craft.references(library, category="hard_surface")[0]["brief"] == brief
    assert not craft.references(library, category="organic")
    (folder / "asset.glb").write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed"):
        craft.references(library)


def test_cli_and_mcp_inspection(case, capsys):
    path, library, brief = case
    assert cli.main(["craft", "inspect", str(path), "-o", str(library), "--brief", str(BRIEF)]) == 0
    assert json.loads(capsys.readouterr().out)["quality_level"] == "prototype"
    result, image = dispatch_tool(
        "forge_audit", {"glb_path": str(path), "review_dir": str(library), "craft_brief": brief}
    )
    assert image.is_file() and result["passed"]
    assert result["craft"]["quality_level"] == "prototype"
    assert result["visual_qa"]["passed"]


def test_brief_build_and_category_standards(case):
    _, library, brief = case
    report = craft.build(library, dict(brief, dimensions_m=[x / 2 for x in brief["dimensions_m"]]))
    assert report["qa"]["glb_qa"]["inspection"]["metrics"]["dimensions"][1] == pytest.approx(0.96)
    assert "assembly" in report["rules"]
    organic = craft.standards(dict(brief, category="organic", direction="stylized"))
    assert {"expression", "deformation", "shape_language"} <= set(organic)
    assert "assembly" not in organic
    with pytest.raises(ValueError, match="matching"):
        craft.build(library, dict(brief, style="voxel_craft"))
