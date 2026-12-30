"""Self-contained interactive 3D HTML/Three.js mesh gallery with socket & collision gizmos."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .mesh_catalog import CATEGORIES, DESIGNS
from .mesh_generator import MESH_PRESETS, generate_mesh_asset, list_meshes
from .mesh_workshop import FINISHES

_GALLERY_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Game-Forge Interactive 3D Mesh Gallery</title>
<style>
  :root {
    --bg: #0c1018; --panel: #131926; --card: #1a2233; --border: #263147;
    --text: #e8eef8; --muted: #8ea0be; --accent: #58b4ff; --good: #38f29c;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    background: var(--bg); color: var(--text); height: 100vh; display: grid;
    grid-template-columns: 370px 1fr; overflow: hidden;
  }
  aside {
    background: var(--panel); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; overflow: hidden;
  }
  header { padding: 14px 16px; border-bottom: 1px solid var(--border); }
  header h1 { margin: 0 0 4px; font-size: 16px; letter-spacing: 0.03em; }
  header .sub { font-size: 12px; color: var(--muted); }
  .controls { padding: 10px 14px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 8px; }
  input[type="search"], select {
    width: 100%; background: var(--bg); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 7px 10px; font-size: 13px;
  }
  .row { display: flex; gap: 6px; }
  .list { flex: 1; overflow-y: auto; padding: 8px; display: flex; flex-direction: column; gap: 6px; }
  .item {
    background: var(--card); border: 1px solid transparent; border-radius: 7px;
    padding: 9px 11px; cursor: pointer; transition: border-color .12s, background .12s;
  }
  .item:hover { border-color: var(--accent); }
  .item.active { border-color: var(--good); background: #1e2a3f; }
  .item .title { font-size: 13px; font-weight: 600; display: flex; justify-content: space-between; gap: 6px; }
  .item .meta { font-size: 11px; color: var(--muted); margin-top: 3px; display: flex; gap: 8px; align-items: center; }
  .swatches { display: inline-flex; gap: 2px; }
  .sw { width: 9px; height: 9px; border-radius: 2px; display: inline-block; }
  main { position: relative; display: flex; flex-direction: column; overflow: hidden; }
  #viewport { flex: 1; position: relative; }
  #canvasHost { position: absolute; inset: 0; }
  .toolbar {
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 10px 14px;
    background: var(--panel); border-bottom: 1px solid var(--border); font-size: 12px;
  }
  button {
    background: var(--card); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 6px 10px; font-size: 12px; cursor: pointer;
  }
  button:hover { border-color: var(--accent); }
  button.on { background: #1b3648; border-color: var(--accent); color: #fff; }
  .hud {
    position: absolute; left: 14px; bottom: 14px; right: 14px; pointer-events: none;
    display: flex; justify-content: space-between; align-items: flex-end; gap: 12px;
  }
  .card {
    pointer-events: auto; background: rgba(19,25,38,0.92); backdrop-filter: blur(8px);
    border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px;
    max-width: 560px; font-size: 12px;
  }
  .card pre {
    margin: 6px 0 0; padding: 7px 8px; background: var(--bg); border-radius: 5px;
    font-size: 11px; overflow-x: auto; color: #b7d7ff;
  }
  .badge { font-size: 10px; padding: 2px 6px; border-radius: 99px; background: #22304a; color: #9ecbff; }
  #dropHint {
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    text-align: center; pointer-events: none; color: var(--muted); font-size: 14px; padding: 24px;
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<aside>
  <header>
    <h1>GAME-FORGE 3D GALLERY</h1>
    <div class="sub" id="summary">Loading catalog...</div>
  </header>
  <div class="controls">
    <input id="q" type="search" placeholder="Search presets (rifle, doorway, skiff, dragon...)" />
    <div class="row">
      <select id="styleSel"><option value="">All 14 styles</option></select>
      <select id="catSel"><option value="">All categories</option></select>
    </div>
  </div>
  <div class="list" id="list"></div>
</aside>
<main>
  <div class="toolbar">
    <button id="btnRotate" class="on">Auto-Rotate</button>
    <button id="btnAnim" class="on">Play Anim</button>
    <button id="btnSockets" class="on">Sockets</button>
    <button id="btnCollision" class="on">Collision Hulls</button>
    <button id="btnWire">Wireframe</button>
    <button id="btnGrid" class="on">4m Grid</button>
    <span style="flex:1"></span>
    <span id="animBadge" class="badge" style="display:none"></span>
    <button id="btnCopyCli">Copy CLI</button>
    <button id="btnCopyMcp">Copy MCP JSON</button>
  </div>
  <div id="viewport">
    <div id="canvasHost"></div>
    <div id="dropHint">Select an exported preset on the left — or drag &amp; drop any <b>.glb</b> file here to inspect PBR, emissive, sockets &amp; collision.</div>
    <div class="hud">
      <div class="card" id="infoCard">
        <div style="font-weight:600" id="selName">No mesh selected</div>
        <div style="color:var(--muted);margin-top:2px" id="selDesc">Browse 1,012 sculpted presets across 14 styles.</div>
        <pre id="selCmd">python3 gds.py gen-mesh dark_fantasy_doorway_wall -o ./out --hero</pre>
      </div>
    </div>
  </div>
</main>
<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const CATALOG = __CATALOG_JSON__;
const PALETTES = __PALETTES_JSON__;

const qEl = document.getElementById("q");
const styleEl = document.getElementById("styleSel");
const catEl = document.getElementById("catSel");
const listEl = document.getElementById("list");
const summaryEl = document.getElementById("summary");
const dropHint = document.getElementById("dropHint");

for (const st of Object.keys(PALETTES).sort()) {
  const opt = document.createElement("option");
  opt.value = st; opt.textContent = st; styleEl.appendChild(opt);
}
const cats = [...new Set(CATALOG.map(r => r.category))].sort();
for (const c of cats) {
  const opt = document.createElement("option");
  opt.value = c; opt.textContent = c; catEl.appendChild(opt);
}

// Three.js viewport setup
const host = document.getElementById("canvasHost");
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
host.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f1522);
const camera = new THREE.PerspectiveCamera(42, 1, 0.05, 200);
camera.position.set(3.6, 2.8, 4.4);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.autoRotate = true;
controls.autoRotateSpeed = 1.2;

scene.add(new THREE.HemisphereLight(0x9fc4ff, 0x1e2230, 0.95));
const key = new THREE.DirectionalLight(0xfff4e6, 2.3); key.position.set(6, 10, 7); scene.add(key);
const rim = new THREE.DirectionalLight(0x6ec5ff, 1.15); rim.position.set(-7, 6, -6); scene.add(rim);

const grid = new THREE.GridHelper(16, 16, 0x3b4d70, 0x1f293d);
scene.add(grid);

const modelGroup = new THREE.Group();
const socketGroup = new THREE.Group();
const colGroup = new THREE.Group();
scene.add(modelGroup, socketGroup, colGroup);

let showSockets = true, showCollision = true, wireMode = false, playAnim = true;
let activePreset = CATALOG[0] || null;
let mixer = null;
const clock = new THREE.Clock();
const loader = new GLTFLoader();
const animBadge = document.getElementById("animBadge");

function resize() {
  const w = host.clientWidth || 640, h = host.clientHeight || 480;
  camera.aspect = w / h; camera.updateProjectionMatrix(); renderer.setSize(w, h);
}
window.addEventListener("resize", resize);
resize();

function clearGroup(g) { while (g.children.length) g.remove(g.children[0]); }

function displayLoadedGltf(gltf, entry) {
  clearGroup(modelGroup); clearGroup(socketGroup); clearGroup(colGroup);
  if (mixer) { mixer.stopAllAction(); mixer = null; }
  dropHint.style.display = "none";
  const root = gltf.scene;
  modelGroup.add(root);
  if (gltf.animations && gltf.animations.length) {
    mixer = new THREE.AnimationMixer(root);
    for (const clip of gltf.animations) mixer.clipAction(clip).play();
    animBadge.textContent = `anim: ${gltf.animations.map(a => a.name).join(", ")}`;
    animBadge.style.display = "inline-block";
  } else {
    animBadge.style.display = "none";
  }

  const box = new THREE.Box3().setFromObject(root);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const rad = Math.max(size.length() * 0.5, 0.6);
  controls.target.copy(center);
  camera.position.copy(center).add(new THREE.Vector3(rad * 1.45, rad * 0.95, rad * 1.75));

  const sockMat = new THREE.MeshBasicMaterial({ color: 0xffb84d });
  root.traverse((obj) => {
    if (obj.isMesh && obj.material) {
      obj.material.wireframe = wireMode;
    }
    if (obj.name && (obj.name.startsWith("Socket_") || obj.name.startsWith("Pivot_"))) {
      const m = new THREE.Mesh(new THREE.SphereGeometry(Math.max(0.05, rad * 0.03), 10, 10), sockMat);
      m.position.copy(obj.position);
      socketGroup.add(m);
    }
  });

  const cols = (root.userData && root.userData.collision) || (entry && entry.collision) || [];
  const colMat = new THREE.MeshBasicMaterial({ color: 0x38f29c, wireframe: true, transparent: true, opacity: 0.7 });
  for (const c of cols) {
    const geom = c.type === "cylinder"
      ? new THREE.CylinderGeometry(c.radius || 0.5, c.radius || 0.5, c.height || 1, 12)
      : new THREE.BoxGeometry(...(c.size || [1, 1, 1]));
    const m = new THREE.Mesh(geom, colMat);
    m.position.set(...(c.center || [0, 0, 0]));
    colGroup.add(m);
  }
  socketGroup.visible = showSockets;
  colGroup.visible = showCollision;
}

function selectEntry(entry) {
  activePreset = entry;
  document.getElementById("selName").textContent = `${entry.preset} (${entry.category})`;
  document.getElementById("selDesc").textContent = entry.description;
  document.getElementById("selCmd").textContent = `python3 gds.py gen-mesh ${entry.preset} -o ./out --hero`;
  for (const el of listEl.children) el.classList.toggle("active", el.dataset.preset === entry.preset);
  if (entry.glb) {
    loader.load(entry.glb, (gltf) => displayLoadedGltf(gltf, entry), undefined, () => {
      dropHint.style.display = "flex";
      dropHint.innerHTML = `Could not fetch <b>${entry.glb}</b>. Serve this folder via <code>python3 -m http.server</code> or drag-drop a .glb here.`;
    });
  } else {
    clearGroup(modelGroup); clearGroup(socketGroup); clearGroup(colGroup);
    dropHint.style.display = "flex";
    dropHint.innerHTML = `Run <code>python3 gds.py gen-mesh ${entry.preset} -o ./out</code> (or regenerate gallery with <code>--export-meshes</code>) — or drag &amp; drop any <b>.glb</b> here.`;
  }
}

function renderList() {
  const q = qEl.value.trim().toLowerCase();
  const st = styleEl.value;
  const cat = catEl.value;
  const filtered = CATALOG.filter(r => {
    if (st && r.style !== st) return false;
    if (cat && r.category !== cat) return false;
    if (q && !(`${r.preset} ${r.description} ${r.category}`).toLowerCase().includes(q)) return false;
    return true;
  });
  summaryEl.textContent = `${filtered.length} / ${CATALOG.length} sculpted presets`;
  listEl.innerHTML = "";
  for (const row of filtered.slice(0, 250)) {
    const div = document.createElement("div");
    div.className = "item" + (activePreset && activePreset.preset === row.preset ? " active" : "");
    div.dataset.preset = row.preset;
    const sw = (PALETTES[row.style] || []).map(h => `<span class="sw" style="background:#${h}"></span>`).join("");
    div.innerHTML = `<div class="title"><span>${row.preset}</span><span class="badge">${row.category}</span></div>`
      + `<div class="meta"><span class="swatches">${sw}</span><span>${row.glb ? "GLB ready" : "catalog"}</span></div>`;
    div.onclick = () => selectEntry(row);
    listEl.appendChild(div);
  }
}

qEl.oninput = renderList; styleEl.onchange = renderList; catEl.onchange = renderList;
renderList();
if (activePreset && activePreset.glb) selectEntry(activePreset);

document.getElementById("btnRotate").onclick = (e) => { controls.autoRotate = !controls.autoRotate; e.target.classList.toggle("on", controls.autoRotate); };
document.getElementById("btnAnim").onclick = (e) => { playAnim = !playAnim; e.target.classList.toggle("on", playAnim); };
document.getElementById("btnSockets").onclick = (e) => { showSockets = !showSockets; socketGroup.visible = showSockets; e.target.classList.toggle("on", showSockets); };
document.getElementById("btnCollision").onclick = (e) => { showCollision = !showCollision; colGroup.visible = showCollision; e.target.classList.toggle("on", showCollision); };
document.getElementById("btnGrid").onclick = (e) => { grid.visible = !grid.visible; e.target.classList.toggle("on", grid.visible); };
document.getElementById("btnWire").onclick = (e) => {
  wireMode = !wireMode; e.target.classList.toggle("on", wireMode);
  modelGroup.traverse(o => { if (o.isMesh && o.material) o.material.wireframe = wireMode; });
};
document.getElementById("btnCopyCli").onclick = () => {
  if (activePreset) navigator.clipboard?.writeText(`python3 gds.py gen-mesh ${activePreset.preset} -o ./out --hero`);
};
document.getElementById("btnCopyMcp").onclick = () => {
  if (activePreset) navigator.clipboard?.writeText(JSON.stringify({
    tool: "forge_blender", arguments: { action: "generate_mesh", preset: activePreset.preset, out_dir: "./out", make_preview: true }
  }, null, 2));
};

// Drag & drop any local .glb directly into the viewer!
const vp = document.getElementById("viewport");
vp.addEventListener("dragover", (e) => e.preventDefault());
vp.addEventListener("drop", async (e) => {
  e.preventDefault();
  const file = e.dataTransfer?.files?.[0];
  if (!file) return;
  const buf = await file.arrayBuffer();
  loader.parse(buf, "", (gltf) => {
    displayLoadedGltf(gltf, { preset: file.name, category: "dropped", description: "Local GLB preview" });
    document.getElementById("selName").textContent = file.name;
  });
});

(function tick() {
  requestAnimationFrame(tick);
  const dt = clock.getDelta();
  if (mixer && playAnim) mixer.update(dt);
  controls.update();
  renderer.render(scene, camera);
})();
</script>
</body>
</html>
"""


def build_mesh_gallery(
    out_dir: Path,
    style: str | None = None,
    category: str | None = None,
    query: str = "",
    export_meshes: bool = False,
    limit: int | None = None,
) -> dict[str, Any]:
    """Generate a self-contained interactive 3D HTML gallery + catalog.json (optionally exporting GLBs)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = list_meshes(style=style, category=category, query=query)
    if limit is not None and limit > 0:
        rows = rows[: int(limit)]

    meshes_dir = out_dir / "meshes"
    exported = 0
    catalog_rows: list[dict[str, Any]] = []
    for row in rows:
        entry = dict(row)
        if export_meshes:
            info = generate_mesh_asset(row["preset"], meshes_dir, formats=("glb",))
            entry["glb"] = f"meshes/{info['files']['glb']}"
            entry["vertices"] = info["vertices"]
            entry["triangles"] = info["triangles"]
            entry["sockets"] = info.get("sockets", {})
            entry["collision"] = info.get("collision", [])
            exported += 1
        catalog_rows.append(entry)

    palettes = {st: val[1].split() for st, val in FINISHES.items()}
    catalog_path = out_dir / "catalog.json"
    catalog_path.write_text(json.dumps(catalog_rows, indent=2) + "\n")

    html = _GALLERY_HTML.replace("__CATALOG_JSON__", json.dumps(catalog_rows))
    html = html.replace("__PALETTES_JSON__", json.dumps(palettes))
    html_path = out_dir / "index.html"
    html_path.write_text(html)

    return {
        "ok": True,
        "out_dir": str(out_dir),
        "index_html": str(html_path),
        "catalog_json": str(catalog_path),
        "entries": len(catalog_rows),
        "meshes_exported": exported,
        "categories": ["classic", *CATEGORIES],
        "total_presets_in_forge": len(MESH_PRESETS),
        "styled_presets_in_forge": len(DESIGNS),
    }
