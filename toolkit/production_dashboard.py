"""Zero-dependency, self-contained HTML Production Dashboard (`dashboard.html`).

Renders a live dark-studio visual inspector for any Game-Forge Production Run (`run_dir`),
showing execution waves, per-domain scorecards, cross-domain contract matrices, revision
defect deltas, embedded visual critique plates & Studio PNGs, and open corrective actions.
"""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path
from typing import Any


def _img_data_uri(path: Path) -> str | None:
    if not path.is_file() or path.stat().st_size > 4_000_000:
        return None
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{b64}"


def render_production_dashboard(run_dir: Path, out_html: Path | None = None) -> dict[str, Any]:
    """Build a self-contained offline HTML Production Inspector dashboard for a run directory."""
    rdir = Path(run_dir)
    plan_p = rdir / "plan.json"
    run_p = rdir / "run.json"
    if not plan_p.is_file() or not run_p.is_file():
        raise ValueError(f"Production run not found in {rdir}")

    plan = json.loads(plan_p.read_text())
    run = json.loads(run_p.read_text())
    tasks = run.get("tasks", {})
    plan_tasks = {t["id"]: t for t in plan.get("tasks", [])}
    ctx = run.get("context", {})
    contracts = run.get("cross_domain_contracts") or {}

    scores = [
        int(t["latest_evaluation"]["score"])
        for t in tasks.values()
        if t.get("latest_evaluation") and isinstance(t["latest_evaluation"].get("score"), (int, float))
    ]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0
    passed_cnt = sum(1 for t in tasks.values() if (t.get("latest_evaluation") or {}).get("passed"))
    studio_cnt = sum(1 for t in tasks.values() if (t.get("studio_verification") or {}).get("ok"))

    def _pill(status: str) -> str:
        colors = {
            "accepted": ("#064e3b", "#6ee7b7"),
            "studio_verified": ("#1e3a5f", "#7dd3fc"),
            "evaluated": ("#14532d", "#86efac"),
            "revising": ("#7f1d1d", "#fca5a5"),
            "planned": ("#27272a", "#d4d4d8"),
            "blocked": ("#78350f", "#fcd34d"),
        }
        bg, fg = colors.get(status, ("#27272a", "#e4e4e7"))
        return f'<span class="pill" style="background:{bg};color:{fg}">{html.escape(status)}</span>'

    # Render waves + task cards
    wave_blocks: list[str] = []
    for w in plan.get("execution_waves", []):
        cards: list[str] = []
        for tid in w.get("task_ids", []):
            t = tasks.get(tid, {})
            pt = plan_tasks.get(tid, {})
            ev = t.get("latest_evaluation") or {}
            prov = (pt.get("selected_provider") or {}).get("id", "auto")
            score = ev.get("score")
            score_txt = f"{score}/100" if score is not None else "—"
            defects = ev.get("defects", [])
            defect_html = ""
            if defects:
                d_items = "".join(
                    f'<li><span class="sev-{html.escape(d.get("severity", "error"))}">{html.escape(d.get("code", ""))}</span> {html.escape(d.get("message", ""))}</li>'
                    for d in defects[:6]
                )
                defect_html = f'<ul class="defects">{d_items}</ul>'
            cards.append(
                f"""<div class="card">
  <div class="card-top">
    <div><div class="tid">{html.escape(tid)}</div><div class="ttitle">{html.escape(t.get("title", tid))}</div></div>
    {_pill(str(t.get("status", "planned")))}
  </div>
  <div class="meta">
    <span>Domain: <b>{html.escape(str(t.get("domain", "")))}</b></span>
    <span>Score: <b>{score_txt}</b></span>
    <span>Revs: <b>{int(t.get("revision_count", 0))}</b></span>
    <span>Backend: <code>{html.escape(str(prov))}</code></span>
  </div>
  {defect_html}
</div>"""
            )
        par = "Parallelizable" if w.get("parallelizable") else "Sequential Gate"
        wave_blocks.append(
            f"""<section class="wave">
  <div class="wave-head"><h3>Wave {w['wave']}</h3><span class="badge">{par}</span></div>
  <div class="grid">{"".join(cards)}</div>
</section>"""
        )

    # Contracts chips
    def _chips(items: list[str], kind: str) -> str:
        if not items:
            return '<span class="muted">None declared</span>'
        return "".join(f'<span class="chip chip-{kind}">{html.escape(str(i))}</span>' for i in items)

    # Gather embedded visual evidence (critique sheets, revision diffs, Studio captures)
    gallery_cards: list[str] = []
    seen_imgs: set[str] = set()
    for tid, t in tasks.items():
        candidates: list[tuple[str, str]] = []
        sv = t.get("studio_verification") or {}
        if sv.get("preview"):
            candidates.append((f"{tid} — Live Studio Capture", sv["preview"]))
        for vc in t.get("visual_critiques", []):
            if vc.get("critique_sheet"):
                candidates.append((f"{tid} — Visual Critique Plate", vc["critique_sheet"]))
        for ap in t.get("artifacts", []):
            if str(ap).lower().endswith((".png", ".jpg", ".jpeg")):
                candidates.append((f"{tid} — Artifact Preview", ap))
        for label, img_str in candidates:
            if img_str in seen_imgs:
                continue
            seen_imgs.add(img_str)
            uri = _img_data_uri(Path(img_str))
            if uri:
                gallery_cards.append(
                    f'<figure class="img-card"><img src="{uri}" alt="{html.escape(label)}"><figcaption>{html.escape(label)}</figcaption></figure>'
                )
    for png in sorted((rdir / "revisions").glob("*_vs_*.png")):
        if str(png) not in seen_imgs:
            uri = _img_data_uri(png)
            if uri:
                gallery_cards.append(
                    f'<figure class="img-card"><img src="{uri}" alt="{html.escape(png.name)}"><figcaption>Revision Diff: {html.escape(png.name)}</figcaption></figure>'
                )

    gallery_section = (
        f'<section class="panel"><h2>Visual Evidence &amp; Critique Plates</h2><div class="gallery">{"".join(gallery_cards)}</div></section>'
        if gallery_cards
        else ""
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Game-Forge Production Dashboard — {html.escape(str(run.get("plan_id", "Run")))}</title>
<style>
  :root {{ --bg:#0d1117; --surface:#151b26; --card:#1b2332; --border:#2b364d; --text:#e6edf7; --muted:#92a2bd; --accent:#58a6ff; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); padding:28px; line-height:1.45; }}
  .wrap {{ max-width:1280px; margin:0 auto; }}
  header {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:22px 26px; margin-bottom:22px; }}
  h1 {{ margin:0 0 6px; font-size:22px; letter-spacing:-0.01em; }}
  h2 {{ margin:0 0 14px; font-size:16px; color:#cfe0ff; }}
  h3 {{ margin:0; font-size:15px; color:#dbe8ff; }}
  .req {{ color:var(--muted); margin:0 0 16px; font-size:14px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; }}
  .kpi {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:12px 14px; }}
  .kpi .lbl {{ font-size:11px; text-transform:uppercase; color:var(--muted); letter-spacing:0.06em; }}
  .kpi .val {{ font-size:20px; font-weight:700; margin-top:4px; }}
  .panel {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:18px 22px; margin-bottom:20px; }}
  .wave {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:18px 22px; margin-bottom:18px; }}
  .wave-head {{ display:flex; align-items:center; justify-content:space-between; margin-bottom:14px; }}
  .badge {{ font-size:11px; padding:3px 9px; border-radius:999px; background:#1e293b; color:#93c5fd; border:1px solid #334155; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(310px,1fr)); gap:14px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:11px; padding:14px 16px; }}
  .card-top {{ display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:10px; }}
  .tid {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; color:#7dd3fc; }}
  .ttitle {{ font-weight:600; font-size:15px; margin-top:2px; }}
  .pill {{ font-size:11px; font-weight:600; padding:3px 9px; border-radius:999px; white-space:nowrap; }}
  .meta {{ display:flex; flex-wrap:wrap; gap:10px; font-size:12px; color:var(--muted); }}
  .meta b {{ color:var(--text); }}
  code {{ background:#0f1623; padding:1px 6px; border-radius:5px; font-size:11px; color:#c4d7ff; }}
  .defects {{ margin:10px 0 0; padding-left:18px; font-size:12px; color:#fca5a5; }}
  .sev-warning {{ color:#fcd34d; font-weight:600; }}
  .sev-error {{ color:#f87171; font-weight:600; }}
  .contracts-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:14px; }}
  .chip {{ display:inline-block; font-family:ui-monospace,monospace; font-size:12px; padding:4px 9px; margin:3px 4px 3px 0; border-radius:6px; border:1px solid var(--border); background:#111827; }}
  .chip-rem {{ color:#93c5fd; border-color:#2563eb66; }}
  .chip-sig {{ color:#86efac; border-color:#16a34a66; }}
  .chip-ast {{ color:#fcd34d; border-color:#d9770666; }}
  .muted {{ color:var(--muted); font-size:12px; }}
  .gallery {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; }}
  .img-card {{ margin:0; background:var(--card); border:1px solid var(--border); border-radius:10px; overflow:hidden; }}
  .img-card img {{ width:100%; display:block; background:#0b0f17; }}
  .img-card figcaption {{ padding:8px 12px; font-size:12px; color:var(--muted); }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Game-Forge Production Dashboard</h1>
    <p class="req">{html.escape(str(run.get("request", "")))}</p>
    <div class="kpis">
      <div class="kpi"><div class="lbl">Plan ID</div><div class="val" style="font-size:14px">{html.escape(str(run.get("plan_id", "")))}</div></div>
      <div class="kpi"><div class="lbl">Style / Genre</div><div class="val" style="font-size:14px">{html.escape(str(ctx.get("style", "")))} / {html.escape(str(ctx.get("genre", "")))}</div></div>
      <div class="kpi"><div class="lbl">Tasks Passed</div><div class="val">{passed_cnt} / {len(tasks)}</div></div>
      <div class="kpi"><div class="lbl">Average QA Score</div><div class="val">{avg_score}</div></div>
      <div class="kpi"><div class="lbl">Studio Verified</div><div class="val">{studio_cnt}</div></div>
    </div>
  </header>

  <section class="panel">
    <h2>Cross-Domain Interface Contracts</h2>
    <div class="contracts-grid">
      <div><div class="muted" style="margin-bottom:6px">RemoteEvents</div>{_chips(contracts.get("required_remotes", []), "rem")}</div>
      <div><div class="muted" style="margin-bottom:6px">UI State Signals</div>{_chips(contracts.get("required_ui_signals", []), "sig")}</div>
      <div><div class="muted" style="margin-bottom:6px">Referenced Assets</div>{_chips(contracts.get("required_assets", []), "ast")}</div>
    </div>
  </section>

  {"".join(wave_blocks)}
  {gallery_section}
</div>
</body>
</html>
"""

    dest = Path(out_html) if out_html else (rdir / "dashboard.html")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8")
    return {
        "ok": True,
        "dashboard_html": str(dest.resolve()),
        "tasks_total": len(tasks),
        "tasks_passed": passed_cnt,
        "average_score": avg_score,
        "embedded_images": len(gallery_cards),
    }
