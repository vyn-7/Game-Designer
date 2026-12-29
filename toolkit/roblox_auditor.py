"""Deterministic static Luau/Rojo + live Roblox Studio MCP scene craft auditor.

Enforces concrete visual, PBR material, VFX, lighting, and modern-Luau quality gates
so agents cannot silently ship raw Plastic part stacks, default white sparkle VFX,
flat unlit scenes, or deprecated Roblox APIs.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class AuditFinding:
    severity: str  # "ERROR" | "WARN"
    code: str
    location: str
    message: str


@dataclass
class AuditReport:
    project_dir: str | None = None
    studio_dump: str | None = None
    findings: list[AuditFinding] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)
    camera_shots: list[dict[str, Any]] = field(default_factory=list)

    @property
    def errors(self) -> list[AuditFinding]:
        return [f for f in self.findings if f.severity == "ERROR"]

    @property
    def warnings(self) -> list[AuditFinding]:
        return [f for f in self.findings if f.severity == "WARN"]

    def passed(self, strict: bool = False) -> bool:
        return len(self.errors) == 0 and (not strict or len(self.warnings) == 0)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed(strict=False),
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "project_dir": self.project_dir,
            "studio_dump": self.studio_dump,
            "metrics": self.metrics,
            "findings": [
                {"severity": f.severity, "code": f.code, "location": f.location, "message": f.message}
                for f in self.findings
            ],
            "camera_shots": self.camera_shots,
        }


LEGACY_API_CHECKS: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "ERROR",
        "LEGACY_WAIT_SPAWN_DELAY",
        re.compile(r"(?<![.\w:])(?:wait|spawn|delay)\s*\("),
        "Deprecated global wait/spawn/delay detected; use task.wait / task.spawn / task.delay.",
    ),
    (
        "ERROR",
        "INSTANCE_NEW_TWO_ARG",
        re.compile(r'Instance\.new\s*\(\s*"[^"]+"\s*,'),
        "2-arg Instance.new(class, parent) detected; configure all properties first and set .Parent last.",
    ),
    (
        "ERROR",
        "LEGACY_SET_PRIMARY_PART_CFRAME",
        re.compile(r":SetPrimaryPartCFrame\s*\("),
        "Deprecated Model:SetPrimaryPartCFrame(); use Model:PivotTo().",
    ),
    (
        "ERROR",
        "LEGACY_BODY_MOVER",
        re.compile(r'"(?:BodyVelocity|BodyPosition|BodyGyro|BodyForce|BodyThrust)"'),
        "Deprecated BodyMover detected; use LinearVelocity / AlignPosition / AlignOrientation.",
    ),
    (
        "WARN",
        "LEGACY_GAME_SERVICE_DOT",
        re.compile(r"\bgame\.(?:Players|ReplicatedStorage|Lighting|RunService|TweenService|UserInputService|ServerScriptService)\b"),
        "Direct game.<Service> lookup; prefer game:GetService(\"...\").",
    ),
]


def _strip_luau_comments(src: str) -> str:
    # Remove block comments --[[ ... ]] and line comments -- ...
    no_block = re.sub(r"--\[\[.*?\]\]", "", src, flags=re.S)
    return re.sub(r"--[^\n]*", "", no_block)


def audit_luau_project(project_dir: Path, report: AuditReport) -> None:
    root = Path(project_dir)
    report.project_dir = str(root)
    scripts = sorted(
        p for p in root.rglob("*")
        if p.suffix in (".luau", ".lua")
        and "Packages" not in p.parts
        and "ServerPackages" not in p.parts
        and "studio_tools" not in p.parts
    )
    report.metrics["script_count"] = len(scripts)
    if not scripts:
        report.findings.append(
            AuditFinding("WARN", "NO_SCRIPTS_FOUND", str(root), "No .luau/.lua scripts found in project.")
        )
        return

    combined_clean = []
    part_spawns = 0
    plastic_refs = 0
    pbr_refs = 0
    mesh_refs = 0
    lighting_refs = 0
    vfx_emitters = 0
    vfx_custom_tex = 0

    for script in scripts:
        rel = str(script.relative_to(root))
        raw = script.read_text(errors="replace")
        clean = _strip_luau_comments(raw)
        combined_clean.append(clean)

        if script.suffix == ".luau" and not raw.lstrip().startswith("--!strict"):
            report.findings.append(
                AuditFinding("WARN", "MISSING_STRICT_DIRECTIVE", rel, "Add --!strict at the top of Luau modules/scripts.")
            )

        for sev, code, pat, msg in LEGACY_API_CHECKS:
            for m in pat.finditer(clean):
                line_no = clean[: m.start()].count("\n") + 1
                report.findings.append(AuditFinding(sev, code, f"{rel}:{line_no}", msg))
                break  # one finding per code per file keeps reports crisp

        part_spawns += len(re.findall(r'Instance\.new\s*\(\s*"Part"\s*\)', clean))
        plastic_refs += len(re.findall(r"Enum\.Material\.(?:Plastic|SmoothPlastic)", clean))
        pbr_refs += len(re.findall(r"SurfaceAppearance|MaterialVariant|PbrBinder", clean))
        mesh_refs += len(re.findall(r"MeshPart|CreateEditableMesh|ForgeAssets", clean))
        lighting_refs += len(re.findall(r"LightingStyle|Atmosphere|LightingRig|BloomEffect|ColorCorrectionEffect", clean))
        vfx_emitters += len(re.findall(r'Instance\.new\s*\(\s*"ParticleEmitter"\s*\)', clean))
        vfx_custom_tex += len(re.findall(r"FlipbookLayout|TextureContent|\.Texture\s*=", clean))

    # Check generated asset directories
    assets_pbr = list((root / "assets/pbr").glob("*/albedo.png")) if (root / "assets/pbr").exists() else []
    assets_vfx = list((root / "assets/vfx").glob("*.png")) if (root / "assets/vfx").exists() else []
    assets_meshes = list((root / "assets/meshes").glob("*.glb")) if (root / "assets/meshes").exists() else []
    report.metrics.update({
        "part_spawns_in_code": part_spawns,
        "plastic_refs_in_code": plastic_refs,
        "pbr_refs_in_code": pbr_refs,
        "mesh_refs_in_code": mesh_refs,
        "lighting_refs_in_code": lighting_refs,
        "vfx_emitters_in_code": vfx_emitters,
        "generated_pbr_packs": len(assets_pbr),
        "generated_vfx_textures": len(assets_vfx),
        "generated_glb_meshes": len(assets_meshes),
    })

    if part_spawns >= 3 and pbr_refs == 0 and mesh_refs == 0:
        report.findings.append(
            AuditFinding(
                "ERROR",
                "RAW_PRIMITIVE_BUILD",
                str(root),
                f"Found {part_spawns} raw Part spawns with zero MeshPart, SurfaceAppearance, or MaterialVariant usage. Generate sculpted meshes (`gds.py gen-mesh`) and PBR textures (`gds.py gen-pbr`).",
            )
        )
    if plastic_refs >= 2 and pbr_refs == 0:
        report.findings.append(
            AuditFinding(
                "ERROR",
                "DEFAULT_PLASTIC_MATERIALS",
                str(root),
                f"Found {plastic_refs} Plastic/SmoothPlastic references with zero PBR MaterialVariant or SurfaceAppearance bindings.",
            )
        )
    if lighting_refs == 0:
        report.findings.append(
            AuditFinding(
                "ERROR",
                "NO_ATMOSPHERE_OR_LIGHTING_RIG",
                str(root),
                "No LightingStyle, Atmosphere, or LightingRig setup found. Apply a calibrated preset from ForgeKit/LightingRig.luau.",
            )
        )
    if vfx_emitters > 0 and vfx_custom_tex == 0:
        report.findings.append(
            AuditFinding(
                "ERROR",
                "DEFAULT_SPARKLE_VFX",
                str(root),
                "ParticleEmitter spawned without custom Texture/TextureContent or FlipbookLayout (defaults to Roblox white sparkle). Generate flipbooks via `gds.py gen-vfx`.",
            )
        )

    # Check rokit.toml rojo version (>= 7.7.1 required for Content refs since Nov 2026)
    rokit = root / "rokit.toml"
    if rokit.is_file():
        m = re.search(r'rojo\s*=\s*"[^"@]+@(\d+)\.(\d+)\.(\d+)"', rokit.read_text())
        if m and tuple(int(g) for g in m.groups()) < (7, 7, 1):
            report.findings.append(
                AuditFinding(
                    "WARN",
                    "OUTDATED_ROJO_VERSION",
                    "rokit.toml",
                    f"Rojo {m.group(1)}.{m.group(2)}.{m.group(3)} is below 7.7.1 (required for modern Roblox Content asset references).",
                )
            )


def audit_studio_dump(dump_path: Path, report: AuditReport) -> None:
    """Audit live Workspace/Lighting JSON produced by kits/roblox/StudioInspect.luau."""
    data = json.loads(Path(dump_path).read_text())
    report.studio_dump = str(dump_path)
    lighting = data.get("lighting", {})
    stats = data.get("stats", {})
    report.metrics["studio_lighting"] = lighting
    report.metrics["studio_stats"] = stats
    report.camera_shots = data.get("camera_shots", [])

    if not lighting.get("has_atmosphere"):
        report.findings.append(
            AuditFinding("ERROR", "STUDIO_MISSING_ATMOSPHERE", "Lighting", "Lighting has no Atmosphere child; apply LightingRig preset.")
        )
    if not lighting.get("global_shadows"):
        report.findings.append(
            AuditFinding("ERROR", "STUDIO_NO_GLOBAL_SHADOWS", "Lighting", "Lighting.GlobalShadows is disabled; enable shadows for ground contact.")
        )
    if lighting.get("env_diffuse", 0) == 0 and lighting.get("env_specular", 0) == 0:
        report.findings.append(
            AuditFinding("WARN", "STUDIO_ZERO_ENV_IBL", "Lighting", "EnvironmentDiffuseScale and EnvironmentSpecularScale are both 0; metallic PBR surfaces will reflect black.")
        )

    total_parts = int(stats.get("total_parts", 0))
    raw_plastic = int(stats.get("raw_plastic_parts", 0))
    sa_count = int(stats.get("surface_appearances", 0))
    mv_count = int(stats.get("material_variant_parts", 0))
    if total_parts >= 4 and (raw_plastic / total_parts) > 0.35 and sa_count == 0 and mv_count == 0:
        samples = ", ".join(data.get("sample_raw_plastic_parts", [])[:5])
        report.findings.append(
            AuditFinding(
                "ERROR",
                "STUDIO_RAW_PLASTIC_DOMINANCE",
                "Workspace",
                f"{raw_plastic}/{total_parts} parts use raw Plastic/SmoothPlastic with zero SurfaceAppearance or MaterialVariant bindings (e.g. {samples}).",
            )
        )

    default_vfx = int(stats.get("default_sparkle_emitters", 0))
    if default_vfx > 0:
        samples = ", ".join(data.get("sample_default_vfx", [])[:5])
        report.findings.append(
            AuditFinding(
                "ERROR",
                "STUDIO_DEFAULT_SPARKLE_VFX",
                "Workspace",
                f"{default_vfx} ParticleEmitter(s) use default sparkle/blank textures ({samples}). Assign generated flipbook PNGs.",
            )
        )

    if int(stats.get("shadow_lights", 0)) > 6:
        report.findings.append(
            AuditFinding(
                "WARN",
                "STUDIO_EXCESS_SHADOW_LIGHTS",
                "Workspace",
                f"{stats['shadow_lights']} local lights have Shadows=true; keep shadow-casting local lights sparse for mobile/client FPS.",
            )
        )


def run_roblox_audit(project_dir: Path | None = None, studio_dump: Path | None = None) -> AuditReport:
    report = AuditReport()
    if project_dir is not None:
        audit_luau_project(project_dir, report)
    if studio_dump is not None:
        audit_studio_dump(studio_dump, report)
    return report
