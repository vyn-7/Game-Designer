"""Studio-grade interactive 3D HTML/Three.js asset browser with RoomEnvironment IBL,
soft ground shadows, articulated rig animation controls, thumbnails, and direct GLB download."""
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
<title>Game Forge — 3D Asset Catalog</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
<style>
  :root {
    --canvas: #f3f2ee;
    --surface: #ffffff;
    --surface-subtle: #eceae3;
    --border: #dedbd2;
    --border-strong: #c8c4b8;
    --ink: #171715;
    --ink-muted: #5d5b54;
    --ink-soft: #858278;
    --active: #18181b;
    --active-ink: #ffffff;
    --accent: #0f766e;
    --accent-soft: #e6f4f1;
    --warn: #b45309;
    --radius: 8px;
    --font-sans: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; }
  body {
    font-family: var(--font-sans);
    background: var(--canvas);
    color: var(--ink);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
  }

  /* Top header bar */
  .topbar {
    height: 56px;
    flex: none;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 0 18px;
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .brand {
    display: flex;
    align-items: baseline;
    gap: 8px;
    text-decoration: none;
    color: var(--ink);
    white-space: nowrap;
  }
  .brand strong { font-size: 15px; font-weight: 700; letter-spacing: -0.02em; }
  .brand span { font-size: 12px; color: var(--ink-muted); font-family: var(--font-mono); }
  .search-wrap {
    flex: 1;
    max-width: 440px;
    position: relative;
  }
  .search-wrap input {
    width: 100%;
    height: 36px;
    background: var(--canvas);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0 12px 0 34px;
    font: 13px/1 var(--font-sans);
    color: var(--ink);
    outline: none;
    transition: border-color 0.12s, background 0.12s;
  }
  .search-wrap input:focus { border-color: var(--active); background: var(--surface); }
  .search-icon {
    position: absolute;
    left: 11px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--ink-soft);
    pointer-events: none;
  }
  .top-select {
    height: 36px;
    background: var(--canvas);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0 10px;
    font: 13px var(--font-sans);
    color: var(--ink);
    cursor: pointer;
  }
  .top-actions {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .btn {
    height: 34px;
    padding: 0 12px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--ink);
    font: 500 12.5px/1 var(--font-sans);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    text-decoration: none;
    white-space: nowrap;
    transition: background 0.12s, border-color 0.12s, color 0.12s;
  }
  .btn:hover { background: var(--surface-subtle); border-color: var(--border-strong); }
  .btn.on, .btn.primary {
    background: var(--active);
    border-color: var(--active);
    color: var(--active-ink);
  }
  .btn.primary:hover { background: #2c2c30; }
  .btn.sm { height: 29px; padding: 0 9px; font-size: 12px; }

  /* Category filter strip */
  .catbar {
    flex: none;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 7px 18px;
    display: flex;
    align-items: center;
    gap: 6px;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .catbar::-webkit-scrollbar { display: none; }
  .tab {
    flex: none;
    height: 28px;
    padding: 0 11px;
    border-radius: 6px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--ink-muted);
    font: 500 12.5px/1 var(--font-sans);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: background 0.12s, color 0.12s;
  }
  .tab:hover { background: var(--surface-subtle); color: var(--ink); }
  .tab.active { background: var(--active); color: var(--active-ink); }
  .tab .cnt { font-size: 11px; opacity: 0.65; font-family: var(--font-mono); }

  /* Main workspace */
  .workspace {
    flex: 1;
    min-height: 0;
    display: grid;
    grid-template-columns: 440px 1fr;
  }
  body.grid-mode .workspace { grid-template-columns: 1fr 0px; }
  body.grid-mode .stage-col { display: none; }

  /* Left visual catalog browser */
  .browser-col {
    background: var(--canvas);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    min-height: 0;
  }
  .browser-meta {
    flex: none;
    padding: 9px 14px;
    border-bottom: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    color: var(--ink-muted);
    background: var(--canvas);
  }
  .grid-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 12px;
  }
  .card-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }
  body.grid-mode .card-grid {
    grid-template-columns: repeat(auto-fill, minmax(195px, 1fr));
    gap: 14px;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    transition: border-color 0.12s, transform 0.12s, box-shadow 0.12s;
  }
  .card:hover { border-color: var(--border-strong); transform: translateY(-1px); box-shadow: 0 4px 12px rgba(20,20,18,0.06); }
  .card.active { border-color: var(--active); box-shadow: 0 0 0 1px var(--active); }
  .thumb-box {
    aspect-ratio: 1 / 1;
    background: #ebe9e3;
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .thumb-box img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .thumb-fallback {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 12px;
    text-align: center;
    color: var(--ink-muted);
    font-size: 11px;
  }
  .card-flags {
    position: absolute;
    top: 7px;
    right: 7px;
    display: flex;
    gap: 4px;
  }
  .flag {
    font: 500 10px/1 var(--font-mono);
    padding: 3px 6px;
    border-radius: 4px;
    background: rgba(255,255,255,0.92);
    color: var(--ink);
    border: 1px solid rgba(23,23,21,0.12);
  }
  .flag.anim { color: var(--accent); background: rgba(230,244,241,0.95); border-color: rgba(15,118,110,0.22); }
  .flag.hero { color: #7c2d12; background: rgba(255,247,237,0.96); border-color: rgba(180,83,9,0.25); }
  .flag.nature { color: #166534; background: rgba(240,253,244,0.96); border-color: rgba(22,101,52,0.25); }
  .card-body {
    padding: 8px 10px 9px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .card-title {
    font-size: 12.5px;
    font-weight: 600;
    color: var(--ink);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .card-sub {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    font-size: 11px;
    color: var(--ink-muted);
  }
  .card-style {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .swatches { display: inline-flex; gap: 2px; flex: none; }
  .sw { width: 8px; height: 8px; border-radius: 2px; border: 1px solid rgba(0,0,0,0.12); }
  .sentinel { height: 48px; display: flex; align-items: center; justify-content: center; color: var(--ink-soft); font-size: 12px; }

  /* Right 3D Studio Viewport */
  .stage-col {
    display: flex;
    flex-direction: column;
    min-width: 0;
    min-height: 0;
    background: #eceae4;
  }
  .stage-bar {
    flex: none;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 8px 14px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .seg {
    display: inline-flex;
    background: var(--canvas);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 2px;
    gap: 2px;
  }
  .seg button {
    height: 25px;
    padding: 0 9px;
    border: 0;
    border-radius: 5px;
    background: transparent;
    color: var(--ink-muted);
    font: 500 11.5px/1 var(--font-sans);
    cursor: pointer;
  }
  .seg button.on { background: var(--surface); color: var(--ink); box-shadow: 0 1px 2px rgba(0,0,0,0.08); }
  .spacer { flex: 1; }

  #viewport {
    flex: 1;
    min-height: 0;
    position: relative;
    overflow: hidden;
  }
  #canvasHost { position: absolute; inset: 0; }
  #loadingBadge {
    position: absolute;
    top: 14px;
    left: 14px;
    background: rgba(255,255,255,0.92);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    font: 500 12px/1 var(--font-mono);
    color: var(--ink);
    display: none;
  }
  #dropOverlay {
    position: absolute;
    inset: 14px;
    border: 2px dashed var(--active);
    border-radius: 12px;
    background: rgba(243,242,238,0.85);
    display: none;
    align-items: center;
    justify-content: center;
    font-weight: 600;
    font-size: 15px;
    pointer-events: none;
  }

  /* Animation & articulated rig bar floating cleanly inside viewport */
  .anim-dock {
    position: absolute;
    left: 14px;
    bottom: 14px;
    background: rgba(255,255,255,0.94);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 8px 11px;
    display: none;
    flex-direction: column;
    gap: 7px;
    max-width: min(460px, calc(100% - 28px));
    box-shadow: 0 4px 16px rgba(0,0,0,0.08);
  }
  .anim-row { display: flex; align-items: center; gap: 8px; font-size: 12px; }
  .anim-row input[type="range"] { flex: 1; accent-color: var(--active); min-width: 100px; }
  .anim-clip { font-family: var(--font-mono); font-size: 11.5px; color: var(--accent); font-weight: 600; }
  .parts-row { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; font-size: 11px; color: var(--ink-muted); }
  .part-chip {
    font-family: var(--font-mono);
    font-size: 10.5px;
    padding: 2px 6px;
    border-radius: 4px;
    background: var(--canvas);
    border: 1px solid var(--border);
    color: var(--ink);
  }

  /* Bottom inspector bar */
  .inspector {
    flex: none;
    background: var(--surface);
    border-top: 1px solid var(--border);
    padding: 12px 16px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .insp-info { min-width: 220px; flex: 1; }
  .insp-title-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .insp-title { font-size: 14px; font-weight: 700; letter-spacing: -0.01em; }
  .insp-stat {
    font-family: var(--font-mono);
    font-size: 11px;
    padding: 2px 7px;
    border-radius: 4px;
    background: var(--canvas);
    border: 1px solid var(--border);
    color: var(--ink-muted);
  }
  .insp-stat.ok { color: var(--accent); background: var(--accent-soft); border-color: rgba(15,118,110,0.2); }
  .insp-desc { font-size: 12.5px; color: var(--ink-muted); margin-top: 3px; }
  .insp-actions { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }

  @media (max-width: 960px) {
    html, body { height: auto; overflow: auto; }
    .topbar { flex-wrap: wrap; height: auto; padding: 10px 14px; gap: 8px; }
    .search-wrap { order: 10; flex: 1 0 100%; max-width: none; }
    .workspace { display: flex; flex-direction: column; }
    .stage-col { order: 1; }
    #viewport { height: 340px; flex: none; }
    .browser-col { order: 2; border-right: 0; border-top: 1px solid var(--border); }
    .grid-scroll { overflow: visible; }
    .card-grid { grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }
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

<header class="topbar">
  <a class="brand" href="https://github.com/vyn-7/Game-Forge" target="_blank" rel="noopener">
    <strong>Game Forge</strong>
    <span id="brandCount">3D Catalog</span>
  </a>
  <div class="search-wrap">
    <svg class="search-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
    <input id="q" type="search" placeholder="Search models (turret, knight, demon, windmill, rifle, doorway...)" />
  </div>
  <select id="styleSel" class="top-select" aria-label="Filter by art style">
    <option value="">All 14 styles</option>
  </select>
  <label class="btn" style="gap:5px;user-select:none;">
    <input id="animOnly" type="checkbox" style="margin:0;accent-color:var(--active);" />
    Animated only
  </label>
  <div class="top-actions">
    <button id="btnViewMode" class="btn" title="Switch between Split Studio and Full Grid">Full Grid</button>
    <a class="btn" href="https://github.com/vyn-7/Game-Forge" target="_blank" rel="noopener">GitHub</a>
  </div>
</header>

<nav class="catbar" id="catBar" aria-label="Asset categories"></nav>

<div class="workspace">
  <section class="browser-col">
    <div class="browser-meta">
      <span id="resultCount">Loading assets...</span>
      <span style="font-family:var(--font-mono);font-size:11px;">Click any card to inspect in 3D</span>
    </div>
    <div class="grid-scroll" id="gridScroll">
      <div class="card-grid" id="cardGrid"></div>
      <div class="sentinel" id="sentinel"></div>
    </div>
  </section>

  <section class="stage-col">
    <div class="stage-bar">
      <div class="seg" role="group" aria-label="Lighting preset">
        <button data-env="studio" class="on">Studio</button>
        <button data-env="charcoal">Charcoal</button>
        <button data-env="daylight">Daylight</button>
        <button data-env="clay">Clay</button>
      </div>
      <button id="btnRotate" class="btn sm on">Turntable</button>
      <button id="btnR15" class="btn sm">R15 Scale</button>
      <button id="btnSockets" class="btn sm">Sockets</button>
      <button id="btnCollision" class="btn sm">Collision</button>
      <button id="btnWire" class="btn sm">Wireframe</button>
      <button id="btnGrid" class="btn sm on">4m Grid</button>
      <span class="spacer"></span>
      <button id="btnResetCam" class="btn sm">Reset View</button>
    </div>

    <div id="viewport">
      <div id="canvasHost"></div>
      <div id="loadingBadge">Loading 3D model...</div>
      <div id="dropOverlay">Drop any .glb file to inspect in studio lighting</div>

      <div class="anim-dock" id="animDock">
        <div class="anim-row">
          <button id="btnAnimPlay" class="btn sm on">Pause</button>
          <span class="anim-clip" id="animClipName">idle</span>
          <input id="animScrub" type="range" min="0" max="1" step="0.005" value="0" aria-label="Animation timeline" />
          <select id="animSpeed" class="top-select" style="height:26px;font-size:11px;padding:0 6px;">
            <option value="0.5">0.5x</option>
            <option value="1" selected>1x</option>
            <option value="2">2x</option>
          </select>
        </div>
        <div class="parts-row" id="partsRow"></div>
      </div>
    </div>

    <div class="inspector">
      <div class="insp-info">
        <div class="insp-title-row">
          <span class="insp-title" id="selName">Select a model</span>
          <span class="insp-stat" id="selMeta"></span>
          <span class="insp-stat ok" id="selRoblox" style="display:none">Roblox &lt;=10k OK</span>
        </div>
        <div class="insp-desc" id="selDesc">Browse all assets on the left or drag and drop a local .glb into the viewport.</div>
      </div>
      <div class="insp-actions">
        <a id="btnDownload" class="btn primary" download style="display:none">Download .GLB</a>
        <button id="btnDownloadPack" class="btn" style="display:none">Roblox Pack (.zip)</button>
        <button id="btnCopyCli" class="btn">Copy CLI</button>
        <button id="btnCopyMcp" class="btn">Copy MCP</button>
      </div>
    </div>
  </section>
</div>

<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const CATALOG = __CATALOG_JSON__;
const PALETTES = __PALETTES_JSON__;

const STUDIO_CATS = new Set(["nature_trees", "desert_biome", "hero_sculpted", "buildings_props", "roblox_essentials"]);

const CAT_LABELS = {
  studio_craft: "Studio Craft",
  nature_trees: "Trees & Nature",
  desert_biome: "Desert Biome",
  hero_sculpted: "Hero Mobs & Props",
  buildings_props: "Buildings & Props",
  roblox_essentials: "Roblox Essentials",
  scenes: "3D Scenes",
  procedural_all: "Procedural Library",
  all: "All Assets",
};

const qEl = document.getElementById("q");
const styleEl = document.getElementById("styleSel");
const animOnlyEl = document.getElementById("animOnly");
const catBar = document.getElementById("catBar");
const cardGrid = document.getElementById("cardGrid");
const gridScroll = document.getElementById("gridScroll");
const sentinel = document.getElementById("sentinel");
const resultCount = document.getElementById("resultCount");
const brandCount = document.getElementById("brandCount");
const loadingBadge = document.getElementById("loadingBadge");
const animDock = document.getElementById("animDock");
const animClipName = document.getElementById("animClipName");
const animScrub = document.getElementById("animScrub");
const animSpeed = document.getElementById("animSpeed");
const partsRow = document.getElementById("partsRow");
const btnAnimPlay = document.getElementById("btnAnimPlay");
const btnDownload = document.getElementById("btnDownload");
const btnViewMode = document.getElementById("btnViewMode");

brandCount.textContent = `${CATALOG.length} assets`;

for (const st of Object.keys(PALETTES).sort()) {
  const opt = document.createElement("option");
  opt.value = st;
  opt.textContent = st.replace(/_/g, " ");
  styleEl.appendChild(opt);
}

// Build category tabs in curated studio order (default to Studio Craft when high-craft Blender assets exist!)
const catCounts = { all: CATALOG.length, studio_craft: 0, procedural_all: 0 };
for (const r of CATALOG) {
  catCounts[r.category] = (catCounts[r.category] || 0) + 1;
  if (STUDIO_CATS.has(r.category)) catCounts.studio_craft++;
  else if (r.category !== "scenes") catCounts.procedural_all++;
}
const orderedCats = Object.keys(CAT_LABELS).filter(k => catCounts[k] > 0);
let activeCat = catCounts.studio_craft > 0 ? "studio_craft" : "all";

for (const c of orderedCats) {
  const b = document.createElement("button");
  b.className = "tab" + (c === activeCat ? " active" : "");
  b.dataset.cat = c;
  b.innerHTML = `<span>${CAT_LABELS[c] || c}</span><span class="cnt">${catCounts[c]}</span>`;
  b.onclick = () => {
    activeCat = c;
    for (const el of catBar.children) el.classList.toggle("active", el.dataset.cat === c);
    applyFilters();
  };
  catBar.appendChild(b);
}

// Three.js Studio Viewport with RoomEnvironment IBL & soft contact shadows
const host = document.getElementById("canvasHost");
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
host.appendChild(renderer.domElement);

const pmrem = new THREE.PMREMGenerator(renderer);
const studioEnv = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xeceae4);
scene.environment = studioEnv;
scene.environmentIntensity = 0.85;

const camera = new THREE.PerspectiveCamera(40, 1, 0.05, 250);
camera.position.set(3.2, 2.3, 3.8);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.9;

const hemiLight = new THREE.HemisphereLight(0xffffff, 0xc7c2b8, 0.7);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfff9f2, 2.1);
keyLight.position.set(6.5, 11, 7.5);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(1024, 1024);
keyLight.shadow.bias = -0.0005;
keyLight.shadow.normalBias = 0.02;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xdcebff, 0.85);
rimLight.position.set(-7, 6, -6);
scene.add(rimLight);

const shadowFloor = new THREE.Mesh(
  new THREE.CircleGeometry(14, 48),
  new THREE.ShadowMaterial({ opacity: 0.18 })
);
shadowFloor.rotation.x = -Math.PI / 2;
shadowFloor.position.y = -0.002;
shadowFloor.receiveShadow = true;
scene.add(shadowFloor);

let grid = new THREE.GridHelper(16, 16, 0xbab6aa, 0xd8d5cb);
grid.position.y = -0.001;
scene.add(grid);

const modelGroup = new THREE.Group();
const socketGroup = new THREE.Group();
const colGroup = new THREE.Group();
const r15Group = new THREE.Group();
scene.add(modelGroup, socketGroup, colGroup, r15Group);

// Build accurate 1.75m (5.5 Roblox studs) translucent R15 Avatar reference mannequin!
(function buildR15Mannequin() {
  const mat = new THREE.MeshStandardMaterial({ color: 0x3b82f6, roughness: 0.45, metalness: 0.05, transparent: true, opacity: 0.58 });
  const addPart = (w, h, d, x, y, z) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    m.position.set(x, y, z);
    r15Group.add(m);
  };
  addPart(0.24, 0.72, 0.24, -0.14, 0.36, 0); // Left Leg
  addPart(0.24, 0.72, 0.24,  0.14, 0.36, 0); // Right Leg
  addPart(0.56, 0.62, 0.28,  0.00, 1.04, 0); // Torso
  addPart(0.22, 0.60, 0.22, -0.41, 1.03, 0); // Left Arm
  addPart(0.22, 0.60, 0.22,  0.41, 1.03, 0); // Right Arm
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.30, 16), mat);
  head.position.set(0, 1.54, 0);
  r15Group.add(head);
  r15Group.visible = false;
})();

const clayMaterial = new THREE.MeshStandardMaterial({
  color: 0xd9d4ca,
  roughness: 0.62,
  metalness: 0.04,
});

let envMode = "studio";
let showSockets = false, showCollision = false, showR15 = false, wireMode = false, playAnim = true;
let activePreset = null;
let mixer = null, activeActions = [], activeDuration = 0, isScrubbing = false;
let savedCamPos = new THREE.Vector3(3.2, 2.3, 3.8);
let savedTarget = new THREE.Vector3(0, 0.8, 0);
let originalMaterials = new Map();
const clock = new THREE.Clock();
const loader = new GLTFLoader();
let loadToken = 0;

function resize() {
  const w = host.clientWidth || 640, h = host.clientHeight || 480;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
}
window.addEventListener("resize", resize);
new ResizeObserver(resize).observe(host);
resize();

function applyEnv(mode) {
  envMode = mode;
  scene.remove(grid);
  if (mode === "charcoal") {
    scene.background = new THREE.Color(0x17191f);
    scene.environmentIntensity = 0.72;
    hemiLight.color.setHex(0xb8c8e8); hemiLight.groundColor.setHex(0x181c26); hemiLight.intensity = 0.55;
    keyLight.color.setHex(0xfff5e8); keyLight.intensity = 2.0;
    rimLight.color.setHex(0x7cc4ff); rimLight.intensity = 1.25;
    shadowFloor.material.opacity = 0.38;
    grid = new THREE.GridHelper(16, 16, 0x3b4459, 0x252b38);
  } else if (mode === "daylight") {
    scene.background = new THREE.Color(0xdbe8f4);
    scene.environmentIntensity = 0.95;
    hemiLight.color.setHex(0xd6ecff); hemiLight.groundColor.setHex(0x9a8c78); hemiLight.intensity = 0.9;
    keyLight.color.setHex(0xfff1d6); keyLight.intensity = 2.6;
    rimLight.color.setHex(0x9ecaff); rimLight.intensity = 0.7;
    shadowFloor.material.opacity = 0.24;
    grid = new THREE.GridHelper(16, 16, 0x99aebf, 0xc3d3e0);
  } else {
    scene.background = new THREE.Color(0xeceae4);
    scene.environmentIntensity = mode === "clay" ? 0.55 : 0.85;
    hemiLight.color.setHex(0xffffff); hemiLight.groundColor.setHex(0xc7c2b8); hemiLight.intensity = 0.7;
    keyLight.color.setHex(0xfff9f2); keyLight.intensity = 2.1;
    rimLight.color.setHex(0xdcebff); rimLight.intensity = 0.85;
    shadowFloor.material.opacity = 0.18;
    grid = new THREE.GridHelper(16, 16, 0xbab6aa, 0xd8d5cb);
  }
  grid.position.y = -0.001;
  grid.visible = document.getElementById("btnGrid").classList.contains("on");
  scene.add(grid);
  applyMaterialOverrides();
}

function applyMaterialOverrides() {
  modelGroup.traverse((obj) => {
    if (!obj.isMesh) return;
    if (!originalMaterials.has(obj)) originalMaterials.set(obj, obj.material);
    if (envMode === "clay") {
      obj.material = clayMaterial;
      clayMaterial.wireframe = wireMode;
    } else {
      const orig = originalMaterials.get(obj);
      obj.material = orig;
      if (Array.isArray(orig)) orig.forEach(m => { m.wireframe = wireMode; });
      else if (orig) orig.wireframe = wireMode;
    }
  });
}

function clearGroup(g) { while (g.children.length) g.remove(g.children[0]); }

function displayLoadedGltf(gltf, entry) {
  clearGroup(modelGroup); clearGroup(socketGroup); clearGroup(colGroup);
  originalMaterials.clear();
  if (mixer) { mixer.stopAllAction(); mixer = null; }
  activeActions = []; activeDuration = 0;

  const root = gltf.scene;
  const partNames = [];
  let fallCount = 0;
  root.traverse((obj) => {
    if (obj.isMesh) {
      obj.castShadow = true;
      obj.receiveShadow = true;
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const m of mats) {
        if (m && m.alphaTest > 0) {
          m.side = THREE.DoubleSide;
          m.needsUpdate = true;
        }
      }
    }
    if (obj.name && obj.name.startsWith("Part_fall_")) {
      fallCount++;
    } else if (obj.name && obj.name.startsWith("Part_")) {
      partNames.push(obj.name.slice(5));
    }
  });
  if (fallCount > 0) partNames.push(`${fallCount} falling particles`);
  modelGroup.add(root);
  applyMaterialOverrides();

  // Compute world bounds & frame camera cleanly (exclude scattered falling particles from tight bounds!)
  root.updateMatrixWorld(true);
  const box = new THREE.Box3();
  root.traverse((obj) => {
    if (obj.isMesh && !(obj.name && obj.name.startsWith("Part_fall_"))) {
      box.expandByObject(obj);
    }
  });
  if (box.isEmpty()) box.setFromObject(root);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const rad = Math.max(size.length() * 0.5, 0.55);

  shadowFloor.position.y = Math.min(0, box.min.y) - 0.003;
  grid.position.y = Math.min(0, box.min.y) - 0.002;
  r15Group.position.set(box.max.x + 0.72, Math.min(0, box.min.y), center.z);
  r15Group.visible = showR15;
  const sd = Math.max(6, rad * 2.5);
  keyLight.shadow.camera.left = -sd; keyLight.shadow.camera.right = sd;
  keyLight.shadow.camera.top = sd; keyLight.shadow.camera.bottom = -sd;
  keyLight.shadow.camera.updateProjectionMatrix();

  savedTarget.copy(center);
  const camLift = (entry && entry.category === "nature_trees") ? 0.34 : 0.62;
  savedCamPos.copy(center).add(new THREE.Vector3(rad * 1.56, rad * camLift, rad * 1.82));
  controls.target.copy(savedTarget);
  camera.position.copy(savedCamPos);
  controls.update();

  // Sockets & pivots overlay
  const sockMat = new THREE.MeshBasicMaterial({ color: 0xd97706 });
  root.traverse((obj) => {
    if (obj.name && (obj.name.startsWith("Socket_") || obj.name.startsWith("Pivot_"))) {
      const wp = new THREE.Vector3();
      obj.getWorldPosition(wp);
      const m = new THREE.Mesh(new THREE.SphereGeometry(Math.max(0.04, rad * 0.025), 10, 10), sockMat);
      m.position.copy(wp);
      socketGroup.add(m);
    }
  });

  // Walkable collision overlay
  const cols = (root.userData && root.userData.collision) || (entry && entry.collision) || [];
  const colMat = new THREE.MeshBasicMaterial({ color: 0x0f766e, wireframe: true, transparent: true, opacity: 0.72 });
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

  // Articulated animations & part inspector
  if (gltf.animations && gltf.animations.length) {
    mixer = new THREE.AnimationMixer(root);
    for (const clip of gltf.animations) {
      const act = mixer.clipAction(clip);
      act.play();
      activeActions.push(act);
      activeDuration = Math.max(activeDuration, clip.duration || 1);
    }
    animClipName.textContent = gltf.animations.length === 1
      ? gltf.animations[0].name
      : `${gltf.animations.length} tracks`;
    playAnim = true;
    btnAnimPlay.textContent = "Pause";
    btnAnimPlay.classList.add("on");
    animScrub.value = "0";
    partsRow.innerHTML = partNames.length
      ? `<span>Articulated parts:</span>` + partNames.map(p => `<span class="part-chip">${p}</span>`).join("")
      : `<span style="opacity:.7">Rigid motion clip</span>`;
    animDock.style.display = "flex";
  } else {
    animDock.style.display = "none";
  }
}

function prettyName(preset) {
  return preset.replace(/^(scene:|hero:|nature:|world:|mob:)/, "").replace(/_/g, " ");
}

function cliForEntry(entry) {
  if (entry.category === "nature_trees" || entry.category === "roblox_essentials") {
    if (entry.preset.startsWith("world:")) return `uv run python gds.py gen-world ${entry.family} -o ./out`;
    return `uv run python gds.py gen-nature ${entry.family} -o ./out --variants 3`;
  }
  if (entry.category === "desert_biome" || entry.category === "buildings_props") {
    return `uv run python gds.py gen-world ${entry.family} -o ./out`;
  }
  if (entry.category === "hero_sculpted") {
    return `uv run python gds.py gen-mob ${entry.family} -o ./out`;
  }
  if (entry.category === "scenes") {
    return `uv run python gds.py build-scene ${entry.family} --style ${entry.style} -o ./out/scene`;
  }
  return `uv run python gds.py gen-mesh ${entry.preset} -o ./out --hero`;
}

function selectEntry(entry, switchToSplit = false) {
  if (switchToSplit && document.body.classList.contains("grid-mode")) {
    document.body.classList.remove("grid-mode");
    btnViewMode.textContent = "Full Grid";
    resize();
  }
  activePreset = entry;
  document.getElementById("selName").textContent = entry.preset;
  document.getElementById("selDesc").textContent = entry.description || "";
  const trisText = entry.triangles ? `${entry.triangles.toLocaleString()} tris` : "";
  const styleText = entry.style ? entry.style.replace(/_/g, " ") : "universal";
  document.getElementById("selMeta").textContent = [styleText, CAT_LABELS[entry.category] || entry.category, trisText].filter(Boolean).join(" / ");
  const rb = document.getElementById("selRoblox");
  rb.style.display = entry.triangles && entry.triangles <= 10000 ? "inline-block" : "none";

  for (const el of cardGrid.children) {
    el.classList.toggle("active", el.dataset.preset === entry.preset);
  }

  const btnPack = document.getElementById("btnDownloadPack");
  if (entry.glb) {
    btnDownload.href = entry.glb;
    btnDownload.download = `${entry.preset.replace(/[^a-zA-Z0-9_.-]/g, "_")}.glb`;
    btnDownload.style.display = "inline-flex";
    if (btnPack) btnPack.style.display = "inline-flex";
    const tok = ++loadToken;
    loadingBadge.style.display = "block";
    loadingBadge.textContent = `Loading ${entry.preset}...`;
    loader.load(
      entry.glb,
      (gltf) => {
        if (tok !== loadToken) return;
        loadingBadge.style.display = "none";
        displayLoadedGltf(gltf, entry);
      },
      undefined,
      () => {
        if (tok !== loadToken) return;
        loadingBadge.textContent = `Failed to load ${entry.glb}`;
      }
    );
  } else {
    btnDownload.style.display = "none";
    if (btnPack) btnPack.style.display = "none";
    loadingBadge.style.display = "block";
    loadingBadge.textContent = "Export with --export-meshes to preview this item locally";
    clearGroup(modelGroup); clearGroup(socketGroup); clearGroup(colGroup);
    animDock.style.display = "none";
  }
}

// Virtualized chunked card grid so all 1,027+ thumbnails scroll effortlessly
let filteredRows = [];
let renderedCount = 0;
const PAGE_SIZE = 60;

function makeCard(row) {
  const card = document.createElement("div");
  card.className = "card" + (activePreset && activePreset.preset === row.preset ? " active" : "");
  card.dataset.preset = row.preset;

  const sw = (PALETTES[row.style] || []).slice(1, 5)
    .map(h => `<span class="sw" style="background:#${h}"></span>`).join("");

  const flags = [];
  if (row.category === "nature_trees") flags.push(`<span class="flag nature">Nature</span>`);
  else if (row.category === "desert_biome") flags.push(`<span class="flag hero">Desert</span>`);
  else if (row.category === "buildings_props") flags.push(`<span class="flag hero">World Prop</span>`);
  else if (row.category === "roblox_essentials") flags.push(`<span class="flag hero">Essential</span>`);
  else if (row.category === "hero_sculpted") flags.push(`<span class="flag hero">Sculpted Mob</span>`);
  else if (row.category === "scenes") flags.push(`<span class="flag hero">12m Scene</span>`);
  if (row.animated || (row.animations && row.animations.length)) flags.push(`<span class="flag anim">Animated</span>`);

  const thumbHtml = row.thumb
    ? `<img src="${row.thumb}" alt="${prettyName(row.preset)}" loading="lazy" decoding="async" />`
    : `<div class="thumb-fallback"><div class="swatches">${sw}</div><span>${prettyName(row.family || row.preset)}</span></div>`;

  const label = row.family ? row.family.replace(/_/g, " ") : prettyName(row.preset);
  const subLeft = row.style ? row.style.replace(/_/g, " ") : (CAT_LABELS[row.category] || row.category);
  const trisBadge = row.triangles ? `${row.triangles.toLocaleString()}t` : "";

  card.innerHTML = `
    <div class="thumb-box">
      ${thumbHtml}
      ${flags.length ? `<div class="card-flags">${flags.join("")}</div>` : ""}
    </div>
    <div class="card-body">
      <div class="card-title" title="${row.preset}">${label}</div>
      <div class="card-sub">
        <span class="card-style">${subLeft}</span>
        <span style="display:inline-flex;align-items:center;gap:5px;">
          ${trisBadge ? `<span style="font-family:var(--font-mono);font-size:10px;">${trisBadge}</span>` : ""}
          <span class="swatches">${sw}</span>
        </span>
      </div>
    </div>`;
  card.onclick = () => selectEntry(row, true);
  return card;
}

function appendNextBatch() {
  if (renderedCount >= filteredRows.length) {
    sentinel.textContent = filteredRows.length ? `Showing all ${filteredRows.length} assets` : "No matching assets";
    return;
  }
  const frag = document.createDocumentFragment();
  const end = Math.min(filteredRows.length, renderedCount + PAGE_SIZE);
  for (let i = renderedCount; i < end; i++) frag.appendChild(makeCard(filteredRows[i]));
  cardGrid.appendChild(frag);
  renderedCount = end;
  sentinel.textContent = renderedCount < filteredRows.length
    ? `Loaded ${renderedCount} of ${filteredRows.length} — scroll for more`
    : `Showing all ${filteredRows.length} assets`;
}

const io = new IntersectionObserver((entries) => {
  if (entries.some(e => e.isIntersecting)) appendNextBatch();
}, { root: gridScroll, rootMargin: "320px" });
io.observe(sentinel);

function applyFilters() {
  const q = qEl.value.trim().toLowerCase();
  const st = styleEl.value;
  const onlyAnim = animOnlyEl.checked;
  filteredRows = CATALOG.filter(r => {
    if (activeCat === "studio_craft") {
      if (!STUDIO_CATS.has(r.category)) return false;
    } else if (activeCat === "procedural_all") {
      if (STUDIO_CATS.has(r.category) || r.category === "scenes") return false;
    } else if (activeCat !== "all" && r.category !== activeCat) {
      return false;
    }
    if (st && r.style !== st) return false;
    if (onlyAnim && !(r.animated || (r.animations && r.animations.length))) return false;
    if (q && !(`${r.preset} ${r.family || ""} ${r.description || ""} ${r.category} ${r.style || ""}`).toLowerCase().includes(q)) return false;
    return true;
  });
  resultCount.textContent = `${filteredRows.length} of ${CATALOG.length} assets`;
  cardGrid.innerHTML = "";
  renderedCount = 0;
  gridScroll.scrollTop = 0;
  appendNextBatch();
}

qEl.oninput = applyFilters;
styleEl.onchange = applyFilters;
animOnlyEl.onchange = applyFilters;
applyFilters();

// Select first previewable asset immediately
const firstReady = CATALOG.find(r => r.glb);
if (firstReady) selectEntry(firstReady);

// Viewport & toolbar interactions
document.querySelectorAll(".seg button[data-env]").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll(".seg button[data-env]").forEach(b => b.classList.remove("on"));
    btn.classList.add("on");
    applyEnv(btn.dataset.env);
  };
});

document.getElementById("btnRotate").onclick = (e) => {
  controls.autoRotate = !controls.autoRotate;
  e.target.classList.toggle("on", controls.autoRotate);
};
document.getElementById("btnR15").onclick = (e) => {
  showR15 = !showR15;
  r15Group.visible = showR15;
  e.target.classList.toggle("on", showR15);
};
document.getElementById("btnSockets").onclick = (e) => {
  showSockets = !showSockets; socketGroup.visible = showSockets;
  e.target.classList.toggle("on", showSockets);
};
document.getElementById("btnCollision").onclick = (e) => {
  showCollision = !showCollision; colGroup.visible = showCollision;
  e.target.classList.toggle("on", showCollision);
};
document.getElementById("btnGrid").onclick = (e) => {
  grid.visible = !grid.visible;
  e.target.classList.toggle("on", grid.visible);
};
document.getElementById("btnWire").onclick = (e) => {
  wireMode = !wireMode; e.target.classList.toggle("on", wireMode);
  applyMaterialOverrides();
};
document.getElementById("btnResetCam").onclick = () => {
  controls.target.copy(savedTarget);
  camera.position.copy(savedCamPos);
  controls.update();
};
btnViewMode.onclick = () => {
  const isGrid = document.body.classList.toggle("grid-mode");
  btnViewMode.textContent = isGrid ? "Split Studio" : "Full Grid";
  if (!isGrid) resize();
};

btnAnimPlay.onclick = () => {
  playAnim = !playAnim;
  btnAnimPlay.textContent = playAnim ? "Pause" : "Play";
  btnAnimPlay.classList.toggle("on", playAnim);
};
animScrub.oninput = () => {
  if (!mixer || !activeDuration) return;
  isScrubbing = true;
  const t = parseFloat(animScrub.value) * activeDuration;
  for (const act of activeActions) act.time = t;
  mixer.update(0);
};
animScrub.onchange = () => { isScrubbing = false; };

function flashCopied(btn, orig) {
  btn.textContent = "Copied";
  setTimeout(() => { btn.textContent = orig; }, 1100);
}
document.getElementById("btnCopyCli").onclick = (e) => {
  if (!activePreset) return;
  navigator.clipboard?.writeText(cliForEntry(activePreset));
  flashCopied(e.target, "Copy CLI");
};
// Pure client-side uncompressed ZIP generator (zero server needed!) for Download Roblox Pack (.zip)
function buildZipBlob(files) {
  const enc = new TextEncoder();
  const crcTbl = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let c = i;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
    crcTbl[i] = c >>> 0;
  }
  const crc32 = (u8) => {
    let c = 0xFFFFFFFF;
    for (let i = 0; i < u8.length; i++) c = crcTbl[(c ^ u8[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  };
  const locals = [], centrals = [];
  let off = 0;
  for (const f of files) {
    const nameB = enc.encode(f.name);
    const dataB = f.data instanceof Uint8Array ? f.data : enc.encode(String(f.data));
    const crc = crc32(dataB);
    const lh = new ArrayBuffer(30 + nameB.length);
    const lv = new DataView(lh);
    lv.setUint32(0, 0x04034b50, true); lv.setUint16(4, 20, true); lv.setUint32(14, crc, true);
    lv.setUint32(18, dataB.length, true); lv.setUint32(22, dataB.length, true); lv.setUint16(26, nameB.length, true);
    new Uint8Array(lh, 30).set(nameB);
    locals.push(new Uint8Array(lh), dataB);

    const ch = new ArrayBuffer(46 + nameB.length);
    const cv = new DataView(ch);
    cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true);
    cv.setUint32(16, crc, true); cv.setUint32(20, dataB.length, true); cv.setUint32(24, dataB.length, true);
    cv.setUint16(28, nameB.length, true); cv.setUint32(42, off, true);
    new Uint8Array(ch, 46).set(nameB);
    centrals.push(new Uint8Array(ch));
    off += lh.byteLength + dataB.length;
  }
  const cdSize = centrals.reduce((s, a) => s + a.length, 0);
  const eocd = new ArrayBuffer(22);
  const ev = new DataView(eocd);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, files.length, true); ev.setUint16(10, files.length, true);
  ev.setUint32(12, cdSize, true); ev.setUint32(16, off, true);
  return new Blob([...locals, ...centrals, new Uint8Array(eocd)], { type: "application/zip" });
}

document.getElementById("btnDownloadPack").onclick = async (e) => {
  if (!activePreset || !activePreset.glb) return;
  const btn = e.target;
  btn.textContent = "Packing...";
  try {
    const resp = await fetch(activePreset.glb);
    const glbBytes = new Uint8Array(await resp.arrayBuffer());
    const slug = activePreset.preset.replace(/[^a-zA-Z0-9_.-]/g, "_");
    const isTree = activePreset.category === "nature_trees";
    const rbxmx = `<?xml version="1.0" encoding="utf-8"?>\n<roblox version="4">\n  <Item class="Model" referent="RBX01">\n    <Properties><string name="Name">${slug}</string></Properties>\n    <Item class="Part" referent="RBX02">\n      <Properties>\n        <string name="Name">${slug}_Collider</string>\n        <bool name="Anchored">true</bool>\n        <bool name="CanCollide">true</bool>\n        <float name="Transparency">1</float>\n        <Vector3 name="size"><X>${isTree ? 2.4 : 4.5}</X><Y>${isTree ? 9.0 : 4.5}</Y><Z>${isTree ? 2.4 : 4.5}</Z></Vector3>\n      </Properties>\n    </Item>\n  </Item>\n</roblox>\n`;
    const guide = `Game-Forge Roblox Import Guide for ${activePreset.preset}\n==================================================\n1. Open Roblox Studio.\n2. In the top toolbar click Avatar -> Import 3D, and pick "${slug}.glb".\n3. Check "Anchored" in the import dialog and click Import.\n4. (Optional) Drag "${slug}.rbxmx" into Workspace for a pre-sized walk-under trunk collider wrapper.\n5. CLI command to regenerate locally or make variants:\n   ${cliForEntry(activePreset)}\n`;
    const blob = buildZipBlob([
      { name: `${slug}.glb`, data: glbBytes },
      { name: `${slug}.rbxmx`, data: rbxmx },
      { name: "HOW_TO_IMPORT_IN_ROBLOX.txt", data: guide },
    ]);
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${slug}_roblox_pack.zip`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    flashCopied(btn, "Roblox Pack (.zip)");
  } catch (err) {
    btn.textContent = "Roblox Pack (.zip)";
  }
};

document.getElementById("btnCopyMcp").onclick = (e) => {
  if (!activePreset) return;
  let payload;
  if (activePreset.preset.startsWith("world:")) {
    payload = { tool: "forge_blender", arguments: { action: "generate_world", preset: activePreset.family, out_dir: "./out", make_preview: true } };
  } else if (activePreset.preset.startsWith("mob:") || activePreset.category === "hero_sculpted") {
    payload = { tool: "forge_blender", arguments: { action: "generate_mob", preset: activePreset.family, out_dir: "./out", make_preview: true } };
  } else if (activePreset.category === "nature_trees" || activePreset.category === "roblox_essentials") {
    payload = { tool: "forge_blender", arguments: { action: "generate_nature", preset: activePreset.family, variants: 3, art_style: "realistic", out_dir: "./out", make_preview: true } };
  } else if (activePreset.category === "scenes") {
    payload = { tool: "forge_blender", arguments: { action: "build_scene", template: activePreset.family, style: activePreset.style, out_dir: "./out/scene" } };
  } else {
    payload = { tool: "forge_blender", arguments: { action: "generate_mesh", preset: activePreset.preset, out_dir: "./out", make_preview: true } };
  }
  navigator.clipboard?.writeText(JSON.stringify(payload, null, 2));
  flashCopied(e.target, "Copy MCP");
};

// Drag-and-drop any local .glb straight into the studio viewport
const vp = document.getElementById("viewport");
const dropOverlay = document.getElementById("dropOverlay");
vp.addEventListener("dragenter", (e) => { e.preventDefault(); dropOverlay.style.display = "flex"; });
vp.addEventListener("dragover", (e) => { e.preventDefault(); dropOverlay.style.display = "flex"; });
vp.addEventListener("dragleave", (e) => { if (e.target === vp) dropOverlay.style.display = "none"; });
vp.addEventListener("drop", async (e) => {
  e.preventDefault();
  dropOverlay.style.display = "none";
  const file = e.dataTransfer?.files?.[0];
  if (!file) return;
  const buf = await file.arrayBuffer();
  loader.parse(buf, "", (gltf) => {
    const dropped = { preset: file.name, category: "local", description: "Dropped local GLB preview" };
    activePreset = dropped;
    document.getElementById("selName").textContent = file.name;
    document.getElementById("selDesc").textContent = "Local GLB preview";
    document.getElementById("selMeta").textContent = "local file";
    btnDownload.style.display = "none";
    displayLoadedGltf(gltf, dropped);
  });
});

(function tick() {
  requestAnimationFrame(tick);
  const dt = Math.min(clock.getDelta(), 0.08);
  if (mixer && playAnim && !isScrubbing) {
    const spd = parseFloat(animSpeed.value) || 1;
    mixer.update(dt * spd);
    if (activeDuration > 0 && activeActions.length) {
      const frac = (activeActions[0].time % activeDuration) / activeDuration;
      animScrub.value = String(frac);
    }
  }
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
            entry["animations"] = info.get("animations", [])
            entry["animated"] = bool(entry["animations"])
            if info.get("parts"):
                entry["parts"] = info["parts"]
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
