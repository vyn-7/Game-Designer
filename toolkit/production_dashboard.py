"""Zero-dependency, self-contained HTML Production Dashboard (`dashboard.html`).

Renders an offline production report for any Game-Forge
Production Run (`run_dir`), showing execution waves, per-domain QA scores,
cross-domain interface contracts, defect details, and embedded visual evidence.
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

    def _status_cls(status: str) -> str:
        if status in ("accepted", "evaluated", "studio_verified"):
            return "st-ok"
        if status in ("revising", "blocked"):
            return "st-err"
        return "st-neutral"

    # Execution waves as structured ledger rows (matches Workbench Plan DAG aesthetic)
    wave_blocks: list[str] = []
    for w in plan.get("execution_waves", []):
        rows: list[str] = []
        for tid in w.get("task_ids", []):
            t = tasks.get(tid, {})
            pt = plan_tasks.get(tid, {})
            ev = t.get("latest_evaluation") or {}
            prov = (pt.get("selected_provider") or {}).get("id", "auto")
            score = ev.get("score")
            score_txt = f"{score} / 100" if score is not None else "Pending"
            revs = int(t.get("revision_count", 0))
            status = str(t.get("status", "planned"))
            defects = ev.get("defects", [])
            defect_html = ""
            if defects:
                d_items = "".join(
                    f'<li class="d-{html.escape(d.get("severity", "error"))}">'
                    f'<code>{html.escape(d.get("code", ""))}</code> '
                    f'{html.escape(d.get("message", ""))}</li>'
                    for d in defects[:6]
                )
                defect_html = f'<ul class="defects">{d_items}</ul>'
            rows.append(
                f"""<div class="task-row">
  <div class="task-id-col">
    <div class="mono tid">{html.escape(tid)}</div>
    <div class="dom">{html.escape(str(t.get("domain", "")))}</div>
  </div>
  <div class="task-main">
    <div class="ttitle">{html.escape(str(t.get("title", tid)))}</div>
    <div class="tmeta">Backend <code>{html.escape(str(prov))}</code> · Revisions {revs}</div>
    {defect_html}
  </div>
  <div class="task-right">
    <div class="tscore">{score_txt}</div>
    <span class="status-pill {_status_cls(status)}">{html.escape(status)}</span>
  </div>
</div>"""
            )
        par = "Parallel workstreams" if w.get("parallelizable") else "Sequential gate"
        wave_blocks.append(
            f"""<section class="sheet wave-sheet">
  <div class="sheet-head">
    <strong>Wave {w["wave"]}</strong>
    <span class="muted">{par}</span>
  </div>
  <div class="wave-rows">{"".join(rows)}</div>
</section>"""
        )

    def _contract_list(items: list[str]) -> str:
        if not items:
            return '<span class="muted">None declared</span>'
        return ", ".join(f"<code>{html.escape(str(i))}</code>" for i in items)

    # Embedded visual evidence (Studio captures, visual critique plates, revision diffs)
    gallery_cards: list[str] = []
    seen_imgs: set[str] = set()
    for tid, t in tasks.items():
        candidates: list[tuple[str, str]] = []
        sv = t.get("studio_verification") or {}
        if sv.get("preview"):
            candidates.append((f"{tid} · Live Studio Capture", sv["preview"]))
        for vc in t.get("visual_critiques", []):
            if vc.get("critique_sheet"):
                candidates.append((f"{tid} · Visual Critique Plate", vc["critique_sheet"]))
        for ap in t.get("artifacts", []):
            if str(ap).lower().endswith((".png", ".jpg", ".jpeg")):
                candidates.append((f"{tid} · Artifact Preview", ap))
        for label, img_str in candidates:
            if img_str in seen_imgs:
                continue
            seen_imgs.add(img_str)
            uri = _img_data_uri(Path(img_str))
            if uri:
                gallery_cards.append(
                    f'<figure class="img-card"><img src="{uri}" alt="{html.escape(label)}">'
                    f'<figcaption>{html.escape(label)}</figcaption></figure>'
                )
    for png in sorted((rdir / "revisions").glob("*_vs_*.png")):
        if str(png) not in seen_imgs:
            uri = _img_data_uri(png)
            if uri:
                gallery_cards.append(
                    f'<figure class="img-card"><img src="{uri}" alt="{html.escape(png.name)}">'
                    f'<figcaption>Revision Diff · {html.escape(png.name)}</figcaption></figure>'
                )

    gallery_section = (
        f"""<section class="sheet">
  <div class="sheet-head"><strong>Visual Evidence</strong><span class="muted">{len(gallery_cards)} embedded capture(s)</span></div>
  <div class="gallery">{"".join(gallery_cards)}</div>
</section>"""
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
  :root {{
    --paper: #f4f6f9;
    --surface: #ffffff;
    --subtle: #edf0f5;
    --ink: #161e31;
    --ink-2: #465167;
    --ink-3: #606c83;
    --line: #dce1eb;
    --accent: #5146cf;
    --ok: #1d6b45;
    --ok-bg: #e7f4ed;
    --warn: #8f5310;
    --err: #a82424;
    --err-bg: #fcebeb;
    --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font-family: var(--sans);
    font-size: 14px;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }}
  .topbar {{
    background: var(--surface);
    border-bottom: 1px solid var(--line);
    padding: 14px 24px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: baseline;
    gap: 10px 18px;
  }}
  .topbar h1 {{ margin: 0; font-size: 16px; font-weight: 700; letter-spacing: -0.02em; }}
  .topbar .plan-id {{ font-family: var(--mono); font-size: 12px; color: var(--ink-3); overflow-wrap: anywhere; word-break: break-word; }}
  .wrap {{ max-width: 1120px; margin: 0 auto; padding: 22px 24px 40px; display: flex; flex-direction: column; gap: 18px; }}
  .req-block h2 {{ margin: 0 0 4px; font-size: 19px; font-weight: 700; letter-spacing: -0.02em; }}
  .req-block p {{ margin: 0; color: var(--ink-2); max-width: 78ch; }}

  .metrics-strip {{
    display: flex;
    flex-wrap: wrap;
    gap: 16px 28px;
    padding: 14px 18px;
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 8px;
  }}
  .metric {{ display: flex; flex-direction: column; gap: 2px; }}
  .metric .k {{ font-size: 11.5px; font-weight: 600; color: var(--ink-3); }}
  .metric .v {{ font-size: 17px; font-weight: 700; font-variant-numeric: tabular-nums; }}
  .metric .v.ok {{ color: var(--ok); }}

  .sheet {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 10px;
    overflow: hidden;
  }}
  .sheet-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    padding: 10px 16px;
    background: #f7f9fc;
    border-bottom: 1px solid var(--line);
    font-size: 13px;
  }}
  .muted {{ color: var(--ink-3); font-size: 12.5px; }}
  .mono {{ font-family: var(--mono); }}
  code {{
    font-family: var(--mono);
    font-size: 12px;
    background: var(--subtle);
    padding: 1px 6px;
    border-radius: 4px;
    color: var(--ink);
  }}

  .table-wrap {{ width: 100%; overflow-x: auto; }}
  table.contracts {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  table.contracts th {{
    text-align: left;
    width: 190px;
    padding: 10px 16px;
    font-size: 12px;
    font-weight: 600;
    color: var(--ink-2);
    border-bottom: 1px solid var(--line);
    background: #fcfbf9;
  }}
  table.contracts td {{
    padding: 10px 16px;
    border-bottom: 1px solid var(--line);
  }}
  table.contracts tr:last-child th, table.contracts tr:last-child td {{ border-bottom: none; }}

  .task-row {{
    display: grid;
    grid-template-columns: 165px 1fr 130px;
    gap: 14px;
    padding: 13px 16px;
    border-top: 1px solid var(--line);
    align-items: start;
  }}
  .task-row:first-child {{ border-top: none; }}
  .tid {{ font-size: 12px; font-weight: 600; color: var(--ink); }}
  .dom {{ font-size: 12px; color: var(--ink-3); margin-top: 2px; }}
  .ttitle {{ font-weight: 650; font-size: 14px; }}
  .tmeta {{ font-size: 12px; color: var(--ink-2); margin-top: 3px; }}
  .task-right {{ text-align: right; display: flex; flex-direction: column; align-items: flex-end; gap: 5px; }}
  .tscore {{ font-size: 14px; font-weight: 700; font-variant-numeric: tabular-nums; }}

  .status-pill {{
    display: inline-block;
    font-size: 11.5px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 4px;
    white-space: nowrap;
  }}
  .st-ok {{ background: var(--ok-bg); color: var(--ok); }}
  .st-err {{ background: var(--err-bg); color: var(--err); }}
  .st-neutral {{ background: var(--subtle); color: var(--ink-2); }}

  .defects {{ margin: 8px 0 0; padding-left: 18px; font-size: 12.5px; color: var(--ink-2); }}
  .defects li {{ margin-bottom: 4px; }}
  .d-error code {{ background: var(--err-bg); color: var(--err); }}
  .d-warning code {{ background: #fbf2e3; color: var(--warn); }}

  .gallery {{
    padding: 16px;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 360px));
    gap: 14px;
  }}
  .img-card {{ margin: 0; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--paper); }}
  .img-card img {{ width: 100%; display: block; background: #161e31; image-rendering: auto; }}
  .img-card figcaption {{ padding: 8px 12px; font-size: 12px; color: var(--ink-2); border-top: 1px solid var(--line); background: var(--surface); }}

  @media (max-width: 760px) {{
    .topbar {{ padding: 12px 14px; }}
    .wrap {{ padding: 16px 14px 32px; }}
    .task-row {{ grid-template-columns: 1fr; gap: 8px; }}
    .task-right {{ align-items: flex-start; text-align: left; flex-direction: row; justify-content: space-between; }}
    table.contracts th {{ width: 130px; }}
    .gallery {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
  <header class="topbar">
    <h1>Game-Forge Production Dashboard</h1>
    <span class="plan-id">{html.escape(str(run.get("plan_id", "")))}</span>
  </header>

  <main class="wrap">
    <section class="req-block">
      <h2>Production Run Summary</h2>
      <p>{html.escape(str(run.get("request", "")))}</p>
    </section>

    <section class="metrics-strip">
      <div class="metric"><span class="k">Style / Genre</span><span class="v">{html.escape(str(ctx.get("style", "")))} · {html.escape(str(ctx.get("genre", "")))}</span></div>
      <div class="metric"><span class="k">Tasks Passed</span><span class="v ok">{passed_cnt} / {len(tasks)}</span></div>
      <div class="metric"><span class="k">Average QA Score</span><span class="v">{avg_score} / 100</span></div>
      <div class="metric"><span class="k">Studio Verified</span><span class="v">{studio_cnt}</span></div>
    </section>

    <section class="sheet">
      <div class="sheet-head"><strong>Cross-Domain Interface Contracts</strong><span class="muted">Shared names verified across UI, server, and assets</span></div>
      <div class="table-wrap">
        <table class="contracts">
          <tbody>
            <tr><th>RemoteEvents</th><td>{_contract_list(contracts.get("required_remotes", []))}</td></tr>
            <tr><th>UI State Signals</th><td>{_contract_list(contracts.get("required_ui_signals", []))}</td></tr>
            <tr><th>Referenced Assets</th><td>{_contract_list(contracts.get("required_assets", []))}</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    {"".join(wave_blocks)}
    {gallery_section}
  </main>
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
