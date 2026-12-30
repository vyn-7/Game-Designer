"""Evidence-bound review of versioned meshes. Review decisions come from people."""

from __future__ import annotations

import hashlib
import json
import math
import tempfile
from io import BytesIO
from pathlib import Path
from time import monotonic

from PIL import Image

from .craft_render import VIEWS, render_views
from .roblox_auditor import run_roblox_audit
from .visual_qa import grade_render_image, grade_visual_artifact

# Values are the correction to request if the criterion fails.
CATEGORIES = {
    "hard_surface": {
        "edge_treatment": "Inspect highlights on shoulders. Roll exposed edges and keep functional cutting edges crisp.",
        "assembly": "Rebuild joints, recesses and supports so loads transfer through actual contact.",
        "mechanism": "Align sockets to pivots. Check clearances and attachments through the entire motion.",
    },
    "organic": {
        "anatomy": "Reconstruct connected shoulder, limb and jaw volumes before smoothing.",
        "expression": "Separate brow, eye sockets and mouth planes at gameplay scale.",
        "deformation": "Check grip, ground contact and joint loops through extreme poses. Repair weights or pivots.",
    },
    "environment": {
        "structure": "Restore credible spans, thickness, support and architectural rhythm.",
        "module_fit": "Test adjacent modules and avatar scale. Match edges, entrances and ground lines.",
        "surface_breakup": "Align courses, grain and weathering with construction and exposure.",
    },
    "equipment": {
        "handling": "Fit grip, attachments and clearance to the intended hand and stance.",
        "edge_definition": "Separate cutting edge, fuller, guard and fastening transitions where applicable.",
        "readability": "Check the profile at gameplay distance and separate important material regions.",
    },
}
DIRECTIONS = {
    "realistic": {
        "physical_scale": "Compare proportions, wall thickness and edge radii against measured forms.",
        "response": "Compare specular response under neutral light. Localize wear to plausible contact points.",
    },
    "stylized": {
        "shape_language": "Compare exaggeration, facet rhythm and proportion against the approved collection.",
        "palette": "Simplify competing noise and preserve deliberate pixel steps and value groups.",
    },
}
CORE = {
    "silhouette": "Rework the main volumes in front, side and rear clay views before detailing.",
    "proportions": "Check dimensions and negative spaces against the brief. Rebuild incorrect sections.",
    "transitions": "Inspect wire and clay for overlaps, gaps, abrupt changes and pinching.",
    "detail": "Model functional secondary forms before adding small decoration.",
    "materials": "Check seams, density, grain and roughness on the detail view. Reproject stretched areas.",
}
TEXT = (
    "asset",
    "function",
    "silhouette",
    "features",
    "materials",
    "style",
    "genre",
    "device",
    "detail_density",
    "geometry_style",
)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def standards(brief):
    if not isinstance(brief, dict) or not all(_text(brief.get(key)) for key in TEXT):
        raise ValueError(f"Missing design fields: {TEXT}")
    if brief.get("category") not in CATEGORIES or brief.get("direction") not in DIRECTIONS:
        raise ValueError("Unknown asset category or art direction")
    if brief.get("platform") not in ("roblox", "other"):
        raise ValueError("Specify platform roblox or other")
    if type(brief.get("max_triangles")) is not int or not 0 < brief["max_triangles"] < 10000:
        raise ValueError("Use a positive triangle budget below 10000")
    dims = brief.get("dimensions_m")
    if "dimensions_m" in brief and (not isinstance(dims, list) or len(dims) != 3):
        raise ValueError("Expected dimensions_m [width, height, depth]")
    for x in [brief.get("camera_m"), *(dims or [])]:
        if type(x) not in (float, int) or not math.isfinite(x) or x <= 0:
            raise ValueError("Expected positive finite metres")
    rules = CORE | CATEGORIES[brief["category"]] | DIRECTIONS[brief["direction"]]
    if brief.get("reference"):
        rules["reference_fit"] = (
            "Compare proportions, material response and detail density with the reference."
        )
    return rules


def _read(path):
    return json.loads(path.read_text())


def _write(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, indent=2, allow_nan=False)


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verified(folder):
    report = _read(folder / "report.json")
    files = ["asset.glb", *(f"{v}.png" for v in VIEWS)]
    if report["hashes"] != {f: _digest(folder / f) for f in files}:
        raise ValueError("Asset or inspection views changed. Start a fresh inspection.")
    return report


def _status(folder):
    report = _verified(folder)
    if not (folder / "decision.json").exists():
        return report, "prototype"
    decision = _read(folder / "decision.json")
    if decision["report_sha256"] != _digest(folder / "report.json"):
        raise ValueError("Review does not match inspection")
    level = decision["quality_level"]
    for filename in ("candidate.json", "integration.json"):
        if not (folder / filename).exists():
            continue
        integration = _read(folder / filename)
        if integration["decision_sha256"] != _digest(folder / "decision.json"):
            raise ValueError("Integration does not match review")
        level = integration["quality_level"]
        if level == "accepted" and integration["capture_sha256"] != _digest(folder / "gameplay.png"):
            raise ValueError("Gameplay capture changed")
    return report, level


def references(library, **filters):
    """The local review archive doubles as an index of accepted project examples."""
    results = []
    for path in sorted(Path(library).glob("rev-*/decision.json")):
        report, level = _status(path.parent)
        brief = report["brief"]
        if level == "accepted" and all(brief.get(k) == v for k, v in filters.items()):
            results.append(
                {
                    "folder": str(path.parent),
                    "brief": brief,
                    "metrics": report["qa"]["glb_qa"]["inspection"]["metrics"],
                }
            )
    return results


def build(library, brief, *, previous=None, size=384):
    """Use a named offline design and optional measured height, then inspect the exact export."""
    from .mesh_catalog import DESIGNS
    from .mesh_generator import build_mesh, write_glb

    standards(brief)
    design = DESIGNS.get(brief["asset"])
    if not design or design.style != brief["style"]:
        raise ValueError("Choose a styled preset matching the design brief")
    mesh = build_mesh(brief["asset"])
    if "dimensions_m" in brief:
        heights = [p[1] for p in mesh.positions]
        scale = brief["dimensions_m"][1] / (max(heights) - min(heights))
        if abs(scale - 1) > 1e-6:
            mesh = build_mesh(brief["asset"], scale=scale)
    with tempfile.TemporaryDirectory(prefix="forge_build_") as tmp:
        source = Path(tmp) / "asset.glb"
        write_glb(mesh, source)
        return inspect(source, library, brief, previous=previous, size=size)


def inspect(glb, library, brief, *, previous=None, size=384):
    start = monotonic()
    rules = standards(brief)
    library = Path(library)
    library.mkdir(parents=True, exist_ok=True)
    report = {"brief": brief, "revision": 0, "quality_level": "prototype", "size": size}
    if brief.get("reference"):
        ref = Path(brief["reference"])
        example, level = _status(ref)
        if level != "accepted":
            raise ValueError("Reference requires an accepted review")
        report["reference_sha256"] = example["hashes"]["asset.glb"]
        report["reference_brief"] = example["brief"]
        report["reference_dimensions_m"] = example["qa"]["glb_qa"]["inspection"]["metrics"]["dimensions"]
    if previous:
        previous = Path(previous)
        prior = _verified(previous)
        if prior["brief"] != brief or prior["size"] != size:
            raise ValueError("Use the same brief and viewing conditions across revisions")
        report["revision"] = prior["revision"] + 1
        report["previous"] = str(previous.resolve())
        rules["improvement"] = (
            "Compare both revisions. Identify the corrected defect and check for regressions."
        )
        if (previous / "decision.json").exists():
            _status(previous)
            report["previous_failures"] = _read(previous / "decision.json")["failures"]
            for key, correction in report["previous_failures"].items():
                rules["repair_" + key] = correction
    folder = Path(tempfile.mkdtemp(dir=library, prefix="rev-"))
    asset = folder / "asset.glb"
    asset.write_bytes(Path(glb).read_bytes())
    qa = grade_visual_artifact(glb_path=asset)
    if not qa["ok"]:
        raise ValueError(qa["reason"])
    glb_qa = qa["glb_qa"]
    inspection = glb_qa["inspection"]
    defects = list(inspection["findings"])
    if inspection["triangles"] > brief["max_triangles"]:
        defects.append(
            {
                "code": "PROJECT_BUDGET",
                "severity": "error",
                "evidence": str(inspection["triangles"]),
                "correction": "Simplify hidden loops and preserve the silhouette and working joints.",
            }
        )
    if "dimensions_m" in brief and any(
        abs(a - b) > b * 0.05 for a, b in zip(inspection["metrics"]["dimensions"], brief["dimensions_m"])
    ):
        defects.append(
            {
                "code": "DIMENSIONS",
                "severity": "error",
                "evidence": str(inspection["metrics"]["dimensions"]),
                "correction": "Correct the primary form to within 5% of the specified dimensions.",
            }
        )
    if previous and prior["hashes"]["asset.glb"] == _digest(asset):
        raise ValueError("An unchanged export is not a refinement")
    views = render_views(asset, folder, size=size)
    images = {v: grade_render_image(folder / views[v], True) for v in VIEWS}
    for key, image in images.items():
        if not image["passed"]:
            defects.append(
                {
                    "code": "RENDER_" + key,
                    "severity": "error",
                    "evidence": str(image.get("warnings")),
                    "correction": "Inspect framing, visibility and tonal separation in this view.",
                }
            )
    if previous:
        prior_errors = {f["code"] for f in prior["defects"]}
        report["resolved_signals"] = sorted(prior_errors - {f["code"] for f in defects})
        report["new_signals"] = sorted({f["code"] for f in defects} - prior_errors)
        for code in report["resolved_signals"]:
            rules["verify_" + code] = (
                "Verify the previous defect is actually corrected in the matching view."
            )
    for f in defects:
        if f["severity"] == "review":
            rules[f["code"]] = f["correction"]
    report.update(
        qa=qa,
        views=images,
        defects=defects,
        rules=rules,
        automated_passed=qa["passed"] and not any(f["severity"] == "error" for f in defects),
        hashes={f: _digest(folder / f) for f in ["asset.glb", *views.values()]},
        seconds=round(monotonic() - start, 3),
        bytes=asset.stat().st_size,
    )
    _write(folder / "report.json", report)
    _write(
        folder / "review-template.json",
        {
            "report_sha256": _digest(folder / "report.json"),
            "reviewer": "",
            "checks": {k: {"passed": None, "observation": ""} for k in rules},
        },
    )
    return {"folder": str(folder), **report}


def review(folder, form):
    folder = Path(folder)
    report = _verified(folder)
    if (
        not isinstance(form, dict)
        or form.get("report_sha256") != _digest(folder / "report.json")
        or not _text(form.get("reviewer"))
    ):
        raise ValueError("Supply reviewer and matching inspection digest")
    checks = form.get("checks", {})
    if (
        not isinstance(checks, dict)
        or set(checks) != set(report["rules"])
        or any(
            not isinstance(c, dict) or type(c.get("passed")) is not bool or not _text(c.get("observation"))
            for c in checks.values()
        )
    ):
        raise ValueError("Every criterion needs a boolean decision and a concrete observation")
    failures = {k: report["rules"][k] for k, c in checks.items() if not c["passed"]}
    if len({c["observation"].strip().casefold() for c in checks.values()}) != len(checks):
        raise ValueError("Supply individual observations for each criterion")
    level = "prototype"
    if report["automated_passed"] and not failures:
        level = "refined"
    decision = dict(form, quality_level=level, failures=failures)
    _write(folder / "decision.json", decision)
    return decision


def integrate(
    folder, *, project=None, studio_dump=None, capture=None, observation=None, reviewer=None, approve=False
):
    """Record project checks, then optionally attest a verified gameplay view."""
    folder = Path(folder)
    report, level = _status(folder)
    if level not in ("refined", "production_candidate"):
        raise ValueError("Integration requires a refined revision")
    roblox = report["brief"]["platform"] == "roblox"
    result = {"decision_sha256": _digest(folder / "decision.json"), "quality_level": "production_candidate"}
    if roblox:
        if not project or not Path(project).is_dir():
            raise ValueError("Supply the Roblox project directory")
        audit = run_roblox_audit(Path(project), Path(studio_dump) if studio_dump else None)
        if audit.errors or not audit.metrics.get("script_count"):
            raise ValueError(f"Project has no scripts or audit failed: {audit.to_dict()}")
        result["audit"] = audit.to_dict()
    if approve or capture or studio_dump or observation or reviewer:
        if approve is not True:
            raise ValueError("Explicit approval required after verifying the asset in gameplay")
        if not (capture and _text(observation) and _text(reviewer)) or (roblox and not studio_dump):
            raise ValueError(
                "Supply gameplay capture, reviewer and observation, plus Studio dump for Roblox"
            )
        if roblox and not audit.metrics["studio_stats"].get("total_parts", 0):
            raise ValueError("Studio inspection has no scene parts")
        if not grade_render_image(Path(capture))["passed"]:
            raise ValueError("Gameplay capture did not pass image QA")
        data = Path(capture).read_bytes()
        if hashlib.sha256(data).hexdigest() in report["hashes"].values():
            raise ValueError("Use a gameplay capture, not an archived inspection view")
        with Image.open(BytesIO(data)) as im:
            if im.format != "PNG":
                raise ValueError("Gameplay evidence must be PNG")
            im.verify()
        with (folder / "gameplay.png").open("xb") as f:
            f.write(data)
        if roblox:
            result["studio_sha256"] = _digest(Path(studio_dump))
        result.update(
            quality_level="accepted",
            reviewer=reviewer,
            observation=observation,
            capture_sha256=_digest(folder / "gameplay.png"),
        )
    _write(
        folder / ("integration.json" if result["quality_level"] == "accepted" else "candidate.json"), result
    )
    return result
