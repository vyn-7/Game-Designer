"""Stateful Production Orchestrator & Iterative Revision Tracker for Game-Forge.

Manages persistent Production Runs (`plan.json`, `run.json`, versioned task revisions,
before/after defect diffs, live Studio verification attachments, and cross-domain
project reference library preservation). Never fabricates human approval.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from .production_evaluators import (
    evaluate_3d_asset,
    evaluate_audio_ambience,
    evaluate_gameplay_system,
    evaluate_gui_ui,
    evaluate_integrated_feature,
    evaluate_map_environment,
    evaluate_rig_animation,
    evaluate_vfx_particles,
)
from .production_intelligence import PRODUCTION_DOMAINS
from .production_planner import build_production_plan

TASK_STATES: tuple[str, ...] = (
    "planned",
    "constructed",
    "evaluated",
    "revising",
    "studio_verified",
    "accepted",
    "blocked",
)


def _now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def _file_sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_run(run_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    rdir = Path(run_dir)
    plan_path = rdir / "plan.json"
    run_path = rdir / "run.json"
    if not plan_path.is_file() or not run_path.is_file():
        raise ValueError(f"Production run not initialized in {rdir} (missing plan.json or run.json)")
    return json.loads(plan_path.read_text()), json.loads(run_path.read_text())


def _save_run(run_dir: Path, run_state: dict[str, Any]) -> None:
    run_state["updated_at"] = _now_iso()
    (Path(run_dir) / "run.json").write_text(json.dumps(run_state, indent=2), encoding="utf-8")


def init_production_run(
    request: str,
    run_dir: Path,
    *,
    style: str | None = None,
    genre: str | None = None,
    device: str = "mobile",
    camera_m: float | None = None,
    domains: list[str] | None = None,
    review_dir: Path | None = None,
    allow_paid_external: bool = False,
    config_dir: Path | None = None,
    probe_runtime: bool = True,
) -> dict[str, Any]:
    """Create a new persistent Production Run workspace from a natural-language game/feature request."""
    rdir = Path(run_dir)
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "revisions").mkdir(exist_ok=True)

    plan = build_production_plan(
        request,
        style=style,
        genre=genre,
        device=device,
        camera_m=camera_m,
        domains=domains,
        review_dir=review_dir,
        allow_paid_external=allow_paid_external,
        config_dir=config_dir,
        probe_runtime=probe_runtime,
    )
    (rdir / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")

    now = _now_iso()
    tasks_state: dict[str, Any] = {}
    for t in plan["tasks"]:
        tasks_state[t["id"]] = {
            "id": t["id"],
            "domain": t["domain"],
            "title": t["title"],
            "wave": t["wave"],
            "depends_on": t["depends_on"],
            "status": "planned",
            "artifacts": [],
            "revision_count": 0,
            "revisions": [],
            "latest_evaluation": None,
            "studio_verification": None,
            "approval": None,
        }

    run_state: dict[str, Any] = {
        "schema_version": 1,
        "plan_id": plan["plan_id"],
        "run_dir": str(rdir.resolve()),
        "request": plan["request"],
        "context": plan["context"],
        "created_at": now,
        "updated_at": now,
        "cross_domain_contracts": plan["cross_domain_contracts"],
        "tasks": tasks_state,
    }
    _save_run(rdir, run_state)
    return {
        "ok": True,
        "run_dir": str(rdir.resolve()),
        "plan_id": plan["plan_id"],
        "context": plan["context"],
        "execution_waves": plan["execution_waves"],
        "task_count": len(plan["tasks"]),
        "tasks": [{"id": t["id"], "domain": t["domain"], "wave": t["wave"], "provider": (t["selected_provider"] or {}).get("id")} for t in plan["tasks"]],
        "next_actions": plan["next_actions"],
    }


def set_cross_domain_contracts(
    run_dir: Path,
    *,
    required_remotes: list[str] | None = None,
    required_ui_signals: list[str] | None = None,
    required_assets: list[str] | None = None,
) -> dict[str, Any]:
    """Declare explicit cross-domain contracts verified by evaluate_integrated_feature."""
    _, run = _load_run(run_dir)
    contracts = run.setdefault("cross_domain_contracts", {})
    if required_remotes is not None:
        contracts["required_remotes"] = list(required_remotes)
    if required_ui_signals is not None:
        contracts["required_ui_signals"] = list(required_ui_signals)
    if required_assets is not None:
        contracts["required_assets"] = list(required_assets)
    _save_run(run_dir, run)
    return {"ok": True, "cross_domain_contracts": contracts}


def evaluate_task(
    run_dir: Path,
    task_id: str,
    artifact_path: Path | None = None,
    *,
    secondary_path: Path | None = None,
    notes: str = "",
    is_looping: bool = False,
    require_skinned: bool = False,
    expected_signals: list[str] | None = None,
    expected_remotes: list[str] | None = None,
    expected_exports: list[str] | None = None,
    studio_ui_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run the domain evaluator for a task, record a revision, and compute before/after defect deltas."""
    rdir = Path(run_dir)
    plan, run = _load_run(rdir)
    if task_id not in run["tasks"]:
        raise ValueError(f"Unknown task_id `{task_id}`. Valid: {list(run['tasks'])}")

    task = run["tasks"][task_id]
    plan_task = next(t for t in plan["tasks"] if t["id"] == task_id)
    domain = task["domain"]
    contracts = run.get("cross_domain_contracts", {})

    if domain == "gui_ui":
        if artifact_path is None:
            raise ValueError("gui_ui evaluation requires artifact_path (.luau script or directory)")
        ev = evaluate_gui_ui(
            Path(artifact_path),
            expected_signals=expected_signals or contracts.get("required_ui_signals") or None,
            studio_ui_report=studio_ui_report,
        )
    elif domain == "vfx_particles":
        tex, scr = None, None
        for p in (artifact_path, secondary_path):
            if p is None:
                continue
            pp = Path(p)
            if pp.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                tex = pp
            else:
                scr = pp
        max_live = int(plan_task.get("spec_contract", {}).get("max_live_particles", 60))
        ev = evaluate_vfx_particles(texture_path=tex, script_path=scr, max_live_particles=max_live)
    elif domain == "gameplay_system":
        if artifact_path is None:
            raise ValueError("gameplay_system evaluation requires artifact_path (.luau script or project dir)")
        ev = evaluate_gameplay_system(
            Path(artifact_path),
            expected_remotes=expected_remotes or contracts.get("required_remotes") or None,
            expected_exports=expected_exports,
        )
    elif domain == "map_environment":
        if artifact_path is None:
            raise ValueError("map_environment evaluation requires artifact_path (studio_dump.json, .rbxlx, or manifest.json)")
        ap = Path(artifact_path)
        if ap.suffix.lower() == ".rbxlx":
            ev = evaluate_map_environment(rbxlx_path=ap)
        else:
            raw = json.loads(ap.read_text())
            if "lighting" in raw and "stats" in raw:
                ev = evaluate_map_environment(studio_dump=ap)
            else:
                ev = evaluate_map_environment(scene_manifest=ap)
    elif domain == "audio_ambience":
        wav_p, scr_p = None, None
        for p in (artifact_path, secondary_path):
            if p is None:
                continue
            pp = Path(p)
            if pp.suffix.lower() == ".wav":
                wav_p = pp
            else:
                scr_p = pp
        ev = evaluate_audio_ambience(wav_path=wav_p, script_path=scr_p, is_looping=is_looping)
    elif domain == "rig_animation":
        glb_p, scr_p = None, None
        for p in (artifact_path, secondary_path):
            if p is None:
                continue
            pp = Path(p)
            if pp.suffix.lower() == ".glb":
                glb_p = pp
            else:
                scr_p = pp
        ev = evaluate_rig_animation(glb_path=glb_p, script_path=scr_p, require_skinned=require_skinned)
    elif domain in ("mesh_prop", "character_mob", "material_texture"):
        if artifact_path is None:
            raise ValueError(f"{domain} evaluation requires artifact_path (.glb)")
        max_tris = int(plan_task.get("spec_contract", {}).get("max_triangles", 9999))
        ev = evaluate_3d_asset(Path(artifact_path), domain=domain, max_triangles=max_tris)
    elif domain == "integrated_feature":
        ev = evaluate_integrated_feature(rdir)
    else:
        raise ValueError(f"Unsupported domain: {domain}")

    # Compute delta against previous revision (if any)
    prev_codes: set[str] = set()
    prev_score: int | None = None
    if task["latest_evaluation"]:
        prev_codes = {d["code"] for d in task["latest_evaluation"].get("defects", [])}
        prev_score = task["latest_evaluation"].get("score")
    cur_codes = {d["code"] for d in ev.get("defects", [])}
    delta = {
        "previous_score": prev_score,
        "current_score": ev["score"],
        "score_change": (ev["score"] - prev_score) if prev_score is not None else None,
        "resolved_defects": sorted(prev_codes - cur_codes),
        "remaining_defects": sorted(prev_codes & cur_codes),
        "new_defects": sorted(cur_codes - prev_codes),
    }

    rev_num = int(task["revision_count"]) + 1
    rev_id = f"{task_id}_rev_{rev_num:03d}"
    artifacts = [str(Path(p).resolve()) for p in (artifact_path, secondary_path) if p is not None]
    hashes = {ap: _file_sha256(Path(ap)) for ap in artifacts}

    rev_record = {
        "revision_id": rev_id,
        "revision_number": rev_num,
        "task_id": task_id,
        "domain": domain,
        "recorded_at": _now_iso(),
        "notes": notes,
        "artifacts": artifacts,
        "hashes": hashes,
        "evaluation": ev,
        "delta": delta,
    }
    rev_file = rdir / "revisions" / f"{rev_id}.json"
    rev_file.write_text(json.dumps(rev_record, indent=2), encoding="utf-8")

    task["revision_count"] = rev_num
    if artifacts:
        task["artifacts"] = artifacts
    task["latest_evaluation"] = ev
    task["revisions"].append(
        {
            "revision_id": rev_id,
            "file": str(rev_file.name),
            "passed": ev["passed"],
            "score": ev["score"],
            "error_count": ev["error_count"],
            "warning_count": ev["warning_count"],
            "recorded_at": rev_record["recorded_at"],
        }
    )
    task["status"] = "evaluated" if ev["passed"] else "revising"
    _save_run(rdir, run)

    return {
        "ok": True,
        "run_dir": str(rdir.resolve()),
        "task_id": task_id,
        "domain": domain,
        "revision_id": rev_id,
        "status": task["status"],
        "evaluation": ev,
        "delta": delta,
    }


def record_studio_verification(
    run_dir: Path,
    task_id: str,
    studio_result: dict[str, Any],
) -> dict[str, Any]:
    """Attach real Roblox Studio verification evidence to a task."""
    rdir = Path(run_dir)
    _, run = _load_run(rdir)
    if task_id not in run["tasks"]:
        raise ValueError(f"Unknown task_id `{task_id}`")
    task = run["tasks"][task_id]
    task["studio_verification"] = {
        "recorded_at": _now_iso(),
        "ok": bool(studio_result.get("ok")),
        "mode": studio_result.get("mode"),
        "preview": studio_result.get("preview"),
        "console_output": studio_result.get("console_output", ""),
        "summary": {
            k: studio_result[k]
            for k in ("asset_sha256", "mesh_parts", "total_triangles", "ground_clearance_studs", "studio_metrics")
            if k in studio_result
        },
    }
    if studio_result.get("ok") and task.get("latest_evaluation", {}).get("passed"):
        task["status"] = "studio_verified"
    _save_run(rdir, run)
    return {"ok": True, "task_id": task_id, "status": task["status"], "studio_verification": task["studio_verification"]}


def approve_task(
    run_dir: Path,
    task_id: str,
    *,
    reviewer: str,
    observation: str,
    reference_dir: Path | None = None,
) -> dict[str, Any]:
    """Explicit human approval promoting a verified task to `accepted` and preserving reusable design context."""
    if not reviewer.strip() or not observation.strip():
        raise ValueError("Human approval requires non-empty reviewer name and distinct observation")

    rdir = Path(run_dir)
    plan, run = _load_run(rdir)
    if task_id not in run["tasks"]:
        raise ValueError(f"Unknown task_id `{task_id}`")
    task = run["tasks"][task_id]
    latest = task.get("latest_evaluation")
    if not latest or not latest.get("passed"):
        raise ValueError(f"Cannot approve `{task_id}`: latest evaluation has not passed.")

    task["approval"] = {
        "reviewer": reviewer.strip(),
        "observation": observation.strip(),
        "approved_at": _now_iso(),
    }
    task["status"] = "accepted"
    _save_run(rdir, run)

    ref_entry = None
    if reference_dir is not None:
        ref_root = Path(reference_dir)
        ref_root.mkdir(parents=True, exist_ok=True)
        entry_dir = ref_root / f"{run['plan_id']}_{task_id}"
        entry_dir.mkdir(parents=True, exist_ok=True)
        copied_artifacts: list[str] = []
        for ap in task.get("artifacts", []):
            src = Path(ap)
            if src.is_file():
                dst = entry_dir / src.name
                shutil.copy2(src, dst)
                copied_artifacts.append(str(dst.resolve()))
        ref_entry = {
            "id": f"{run['plan_id']}_{task_id}",
            "domain": task["domain"],
            "title": task["title"],
            "request": run["request"],
            "context": run["context"],
            "artifacts": copied_artifacts,
            "score": latest["score"],
            "metrics": latest["metrics"],
            "studio_verified": bool((task.get("studio_verification") or {}).get("ok")),
            "approval": task["approval"],
        }
        (entry_dir / "reference.json").write_text(json.dumps(ref_entry, indent=2), encoding="utf-8")

    return {"ok": True, "task_id": task_id, "status": "accepted", "approval": task["approval"], "reference_saved": ref_entry}


def search_project_references(
    reference_dir: Path,
    *,
    domain: str | None = None,
    style: str | None = None,
    genre: str | None = None,
) -> list[dict[str, Any]]:
    """Query accepted cross-domain project references saved by `approve_task`."""
    root = Path(reference_dir)
    if not root.is_dir():
        return []
    out: list[dict[str, Any]] = []
    for rf in sorted(root.glob("*/reference.json")):
        try:
            entry = json.loads(rf.read_text())
        except Exception:
            continue
        if domain and entry.get("domain") != domain:
            continue
        if style and entry.get("context", {}).get("style") != style:
            continue
        if genre and entry.get("context", {}).get("genre") != genre:
            continue
        out.append(entry)
    return out


def get_run_status(run_dir: Path) -> dict[str, Any]:
    """Return a concise production status dashboard with ready-to-execute tasks and open defects."""
    plan, run = _load_run(run_dir)
    tasks = run["tasks"]
    counts = {st: 0 for st in TASK_STATES}
    ready_next: list[str] = []
    open_defects: list[dict[str, Any]] = []

    for tid, t in tasks.items():
        st = t["status"]
        counts[st] = counts.get(st, 0) + 1
        deps_ok = all(tasks[d]["status"] in ("evaluated", "studio_verified", "accepted") for d in t["depends_on"])
        if st in ("planned", "revising") and deps_ok:
            ready_next.append(tid)
        latest = t.get("latest_evaluation")
        if latest and not latest.get("passed"):
            open_defects.append({
                "task_id": tid,
                "domain": t["domain"],
                "score": latest["score"],
                "defects": latest["defects"],
                "corrective_actions": latest["corrective_actions"],
            })

    return {
        "ok": True,
        "plan_id": run["plan_id"],
        "run_dir": run["run_dir"],
        "request": run["request"],
        "context": run["context"],
        "status_counts": counts,
        "ready_next_tasks": ready_next,
        "open_defects": open_defects,
        "execution_waves": plan["execution_waves"],
        "tasks": [
            {
                "id": tid,
                "domain": t["domain"],
                "wave": t["wave"],
                "status": t["status"],
                "revisions": t["revision_count"],
                "score": (t.get("latest_evaluation") or {}).get("score"),
                "studio_verified": bool((t.get("studio_verification") or {}).get("ok")),
            }
            for tid, t in tasks.items()
        ],
    }
