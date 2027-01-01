"""Stateful Production Orchestrator & Iterative Revision Tracker for Game-Forge.

Manages persistent Production Runs (`plan.json`, `run.json`, versioned task revisions,
before/after defect diffs, live Studio verification attachments, and cross-domain
project reference library preservation). Never fabricates human approval.
"""

from __future__ import annotations

import datetime as dt
import json
import shutil
from pathlib import Path
from typing import Any

from .production_evaluators import (
    artifact_changed,
    artifact_digest,
    evaluate_3d_asset,
    evaluate_audio_ambience,
    evaluate_gameplay_system,
    evaluate_gui_ui,
    evaluate_integrated_feature,
    evaluate_map_environment,
    evaluate_rig_animation,
    evaluate_vfx_particles,
    evaluate_vfx_sequence,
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
        tex, scr, seq_json = None, None, None
        for p in (artifact_path, secondary_path):
            if p is None:
                continue
            pp = Path(p)
            if pp.is_dir() and (pp / "vfx_sequence_spec.json").is_file():
                seq_json = pp / "vfx_sequence_spec.json"
                if (pp / "ForgeVfxSequencer.luau").is_file():
                    scr = pp / "ForgeVfxSequencer.luau"
            elif pp.suffix.lower() == ".json":
                seq_json = pp
            elif pp.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                tex = pp
            else:
                scr = pp
        if seq_json is not None:
            ev = evaluate_vfx_sequence(seq_json, script_path=scr)
        else:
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
    hashes = {ap: artifact_digest(Path(ap)) for ap in artifacts}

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
    preview = _find_revision_preview(rev_record)
    if preview:
        snapshot = rdir / "revisions" / f"{rev_id}{preview.suffix}"
        shutil.copyfile(preview, snapshot)
        rev_record["preview"] = str(snapshot.resolve())
    rev_file = rdir / "revisions" / f"{rev_id}.json"
    rev_file.write_text(json.dumps(rev_record, indent=2), encoding="utf-8")

    task["revision_count"] = rev_num
    task["artifacts"] = artifacts
    task["hashes"] = hashes
    task["studio_verification"] = None
    task["approval"] = None
    task["visual_review"] = "pending" if task.get("visual_review") else None
    # An older integrated result cannot attest to newly evaluated inputs.
    for dependent in run["tasks"].values():
        if dependent["domain"] == "integrated_feature" and task_id in dependent["depends_on"]:
            dependent.update(status="planned", latest_evaluation=None, approval=None, studio_verification=None)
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
    task["status"] = "evaluated" if ev["passed"] and not task.get("review_blockers") else "revising"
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
    if artifact_changed(task):
        raise ValueError("Re-evaluate modified artifacts before attaching Studio evidence")
    task["studio_verification"] = {
        "revision_id": task["revisions"][-1]["revision_id"] if task["revisions"] else None,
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
    if not studio_result.get("ok"):
        task["status"] = "revising"
        task["approval"] = None
    elif (task.get("latest_evaluation") or {}).get("passed") and not task.get("review_blockers"):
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
    if task["status"] == "revising" or artifact_changed(task):
        raise ValueError("Resolve outstanding reviews and re-evaluate changed artifacts before approval")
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


def get_task_context(run_dir: Path, task_id: str) -> dict[str, Any]:
    """Return one task's design decisions, actual inputs and next verification step."""
    from .visual_critique import visual_rubric

    plan, run = _load_run(run_dir)
    tasks = run["tasks"]
    if task_id not in tasks:
        raise ValueError(f"Unknown task_id {task_id}")
    spec = next(t for t in plan["tasks"] if t["id"] == task_id)
    task = tasks[task_id]
    stale = artifact_changed(task)
    blocked = [d for d in task["depends_on"] if tasks[d]["status"] not in
               ("evaluated", "accepted", "studio_verified") or artifact_changed(tasks[d])]
    detail = {
        "run_dir": run["run_dir"], "request": run["request"], "context": run["context"],
        "contracts": run["cross_domain_contracts"], "blocked_by": blocked,
        "inputs": {d: tasks[d]["artifacts"] for d in task["depends_on"] if d not in blocked},
        "task": {**spec, "status": "revising" if stale else task["status"]},
        "artifacts": task["artifacts"], "artifact_changed": stale,
        "revision_count": task["revision_count"], "visual_findings": task.get("review_blockers", []),
        "visual_review": "stale" if stale else task.get("visual_review"),
        "studio_verified": not stale and bool((task.get("studio_verification") or {}).get("ok")),
    }
    if task["latest_evaluation"]:
        detail["corrections"] = task["latest_evaluation"]["corrective_actions"]
    rubric = visual_rubric(task["domain"])
    if not stale and rubric and task["artifacts"] and task.get("visual_review") != "passed":
        args = {"run_dir": run["run_dir"], "task_id": task_id}
        out = Path(run["run_dir"]) / "reviews" / task["revisions"][-1]["revision_id"]
        artifact = task["artifacts"][0]
        preview = (task.get("studio_verification") or {}).get("preview")
        if rubric == "gui_ui" and not preview:
            detail["studio_call"] = {"name": "forge_production", "arguments": {
                **args, "action": "studio_verify_ui", "artifact_path": artifact, "out_dir": str(out),
            }}
        if rubric == "3d_asset" and artifact.lower().endswith(".glb"):
            detail["inspect_call"] = {"name": "forge_audit", "arguments": {
                "action": "craft_inspect", "glb_path": artifact, "review_dir": str(out),
                "craft_brief": "<complete from craft_guide using the task spec_contract>",
            }}
        if rubric == "vfx_particles":
            preview = next((a for a in task["artifacts"] if Path(a).suffix.lower() in (".png", ".webp")), None)
        detail["review_call"] = {"name": "forge_production", "arguments": {
            **args, "action": "visual_critique", "rubric_kind": rubric, "out_dir": str(out),
            "artifact_path": preview or "<actual render or Studio capture for this revision>",
        }}
    return detail


def get_run_status(run_dir: Path) -> dict[str, Any]:
    """Report readiness, evidence and unresolved findings for the current revisions."""
    from .visual_critique import visual_rubric

    plan, run = _load_run(run_dir)
    tasks = run["tasks"]
    counts = {st: 0 for st in TASK_STATES}
    ready_next: list[str] = []
    open_defects: list[dict[str, Any]] = []

    changed = {tid for tid, t in tasks.items() if artifact_changed(t)}
    for tid, t in tasks.items():
        st = "revising" if tid in changed else t["status"]
        counts[st] = counts.get(st, 0) + 1
        deps_ok = all(d not in changed and tasks[d]["status"] in ("evaluated", "studio_verified", "accepted") for d in t["depends_on"])
        if st in ("planned", "revising") and deps_ok:
            ready_next.append(tid)
        latest = t.get("latest_evaluation")
        if tid in changed:
            open_defects.append({"task_id": tid, "domain": t["domain"], "reason": "Re-evaluate changed or missing artifacts"})
        if t.get("review_blockers"):
            open_defects.append({"task_id": tid, "domain": t["domain"], "visual_findings": t["review_blockers"]})
        if t.get("studio_verification") and not t["studio_verification"]["ok"]:
            open_defects.append({"task_id": tid, "domain": t["domain"], "studio_failure": t["studio_verification"]})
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
        "pending_visual_reviews": [
            tid for tid, task in tasks.items() if visual_rubric(task["domain"])
            and task["artifacts"] and tid not in changed and task.get("visual_review") != "passed"
        ],
        "execution_waves": plan["execution_waves"],
        "tasks": [
            {
                "id": tid,
                "domain": t["domain"],
                "wave": t["wave"],
                "status": "revising" if tid in changed else t["status"],
                "visual_review": "stale" if tid in changed else t.get("visual_review"),
                "revisions": t["revision_count"],
                "score": (t.get("latest_evaluation") or {}).get("score"),
                "studio_verified": tid not in changed and bool((t.get("studio_verification") or {}).get("ok")),
            }
            for tid, t in tasks.items()
        ],
    }


def _find_revision_preview(rev_record: dict[str, Any]) -> Path | None:
    if rev_record.get("preview"):
        path = Path(rev_record["preview"])
        return path if path.is_file() else None
    for ap in rev_record.get("artifacts", []):
        p = Path(ap)
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            return p
        for cand in (p.with_name(f"{p.stem}_preview.png"), p.parent / "three_quarter.png", p.parent / "ui_studio_capture.png"):
            if cand.is_file():
                return cand
    return None


def compare_revisions(
    run_dir: Path,
    task_id: str,
    *,
    rev_a: str | None = None,
    rev_b: str | None = None,
    out_png: Path | None = None,
) -> dict[str, Any]:
    """Compare two revisions of a task with metric/defect diffs and an optional Before/After PNG sheet."""
    rdir = Path(run_dir)
    _, run = _load_run(rdir)
    if task_id not in run["tasks"]:
        raise ValueError(f"Unknown task_id `{task_id}`")
    revs = run["tasks"][task_id].get("revisions", [])
    if len(revs) < 2:
        raise ValueError(f"Task `{task_id}` needs at least 2 recorded revisions to compare (found {len(revs)})")

    id_a = rev_a or revs[-2]["revision_id"]
    id_b = rev_b or revs[-1]["revision_id"]
    if not {id_a, id_b} <= {rev["revision_id"] for rev in revs}:
        raise ValueError("Both revision IDs must belong to the requested task")
    path_a = rdir / "revisions" / f"{id_a}.json"
    path_b = rdir / "revisions" / f"{id_b}.json"
    if not path_a.is_file() or not path_b.is_file():
        raise ValueError(f"Revision file not found ({id_a} vs {id_b})")

    rec_a = json.loads(path_a.read_text())
    rec_b = json.loads(path_b.read_text())
    ev_a, ev_b = rec_a["evaluation"], rec_b["evaluation"]
    codes_a = {d["code"] for d in ev_a.get("defects", [])}
    codes_b = {d["code"] for d in ev_b.get("defects", [])}

    metric_diffs: dict[str, dict[str, Any]] = {}
    all_keys = sorted(set(ev_a.get("metrics", {})) | set(ev_b.get("metrics", {})))
    for k in all_keys:
        va = ev_a.get("metrics", {}).get(k)
        vb = ev_b.get("metrics", {}).get(k)
        if va != vb:
            metric_diffs[k] = {"before": va, "after": vb}

    diff_png_path: str | None = None
    img_a = _find_revision_preview(rec_a)
    img_b = _find_revision_preview(rec_b)
    if img_a and img_b:
        from PIL import Image, ImageDraw

        tw, th, pad, hdr = 480, 320, 16, 48
        canvas = Image.new("RGB", (tw * 2 + pad * 3, th + hdr + pad * 2), (16, 20, 28))
        draw = ImageDraw.Draw(canvas)
        draw.text(
            (pad, 14),
            f"{task_id}: {id_a} (score {ev_a['score']})  ->  {id_b} (score {ev_b['score']})  |  resolved={len(codes_a - codes_b)} new={len(codes_b - codes_a)}",
            fill=(238, 244, 255),
        )
        for idx, (im_p, tag) in enumerate(((img_a, f"BEFORE: {id_a}"), (img_b, f"AFTER: {id_b}"))):
            im = Image.open(im_p).convert("RGB")
            im.thumbnail((tw, th), Image.Resampling.LANCZOS)
            x = pad + idx * (tw + pad)
            y = hdr + pad
            draw.rectangle([x - 1, y - 1, x + tw, y + th], fill=(24, 30, 42), outline=(64, 78, 108))
            canvas.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
            draw.text((x + 8, y + 8), tag, fill=(255, 224, 130))
        dest = Path(out_png) if out_png else (rdir / "revisions" / f"{id_a}_vs_{id_b}.png")
        canvas.save(dest, optimize=True)
        diff_png_path = str(dest.resolve())

    return {
        "ok": True,
        "task_id": task_id,
        "before_revision": id_a,
        "after_revision": id_b,
        "score_before": ev_a["score"],
        "score_after": ev_b["score"],
        "score_delta": ev_b["score"] - ev_a["score"],
        "passed_before": ev_a["passed"],
        "passed_after": ev_b["passed"],
        "resolved_defects": sorted(codes_a - codes_b),
        "remaining_defects": sorted(codes_a & codes_b),
        "new_defects": sorted(codes_b - codes_a),
        "metric_diffs": metric_diffs,
        "preview": diff_png_path,
    }
