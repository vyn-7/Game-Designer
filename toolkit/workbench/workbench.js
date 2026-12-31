const $ = id => document.getElementById(id);
const library = {items: [], selected: 'crystal_golem_monster', exports: new Map()};
const mobile = matchMedia('(max-width:850px)');

// Each contact sheet has three rows of square renders with 30px captions.
// Index by preset so catalog filtering and reordering never change the artwork.
const sheets = {
  mob: 'abyss_demon_boss paladin_knight_npc crystal_golem_monster cyber_mecha_trooper_npc shrine_merchant_npc ember_drake_monster katana_blade animated_treasure_chest cyberpunk_turret',
  nature: 'sakura_blossom_tree alpine_pine_tree broadleaf_oak_tree autumn_maple_tree weeping_willow_tree tropical_palm_tree winter_snow_pine gnarled_horror_tree bamboo_grove mossy_boulder_cluster wildflower_shrub_pack japanese_torii_shrine carved_stone_lantern campfire_stone_ring wooden_dock_pier',
  world: 'saguaro_desert_cactus desert_sandstone_arch desert_oasis_spring desert_ruin_obelisk glowing_mushroom_cluster lily_pad_lotus_pond meadow_grass_wildflowers cozy_wooden_cabin stone_arch_bridge market_stall_canopy iron_street_lamp glowing_potion_rack obby_checkpoint_pad',
};
function artwork(item) {
  const index = sheets[item.source].split(' ').indexOf(item.id);
  if (index < 0) return '';
  const [cols, size] = item.source === 'mob' ? [3,420] : [5,360];
  const stride = size + 30;
  const x = (index % cols) * 100 / (cols - 1);
  const y = Math.floor(index / cols) * stride * 100 / (3 * stride - size);
  return `<span class="art" style="background-image:url(/art/${item.source});--cols:${cols};--height:${300 * stride / size}%;--x:${x}%;--y:${y}%"></span>`;
}
const readable = name => name.replace(/_/g, ' ').replace(/^./, ch => ch.toUpperCase());
function renderAssets() {
  const query = $('search').value.toLowerCase().trim().replace(/_/g,' ');
  const items = library.items.filter(i => (!$('category').value || i.group === $('category').value)
    && [i.title, i.style, i.id, i.description].join(' ').replace(/_/g,' ').toLowerCase().includes(query));
  if ($('order').value === 'name') items.sort((a,b) => a.title.localeCompare(b.title));
  $('count').textContent = `${items.length} of ${library.items.length} presets`;
  $('grid').innerHTML = items.map(i => `<button class="asset" data-id="${esc(i.id)}" title="${esc(i.title)}">
    ${artwork(i)}<strong>${esc(readable(i.id.replace(/_(npc|monster)$/, '')))}</strong><small>${esc(readable(i.style))}</small>
  </button>`).join('') || '<button class="btn btn-secondary" onclick="clearFilters()">Clear filters</button>';
  inspect(items.find(i => i.id === library.selected) || items[0]);
}
function clearFilters() {
  $('search').value = $('category').value = '';
  renderAssets();
}
function inspect(item) {
  const pane = $('inspector');
  if (!item) {
    pane.innerHTML = '<p>No matches. Try a different name or category.</p>';
    return;
  }
  library.selected = item.id;
  document.querySelectorAll('.asset').forEach(b => b.setAttribute('aria-pressed', b.dataset.id === item.id));
  pane.innerHTML = `<button class="close btn btn-secondary" onclick="closeInspector()">Back to library</button>
    ${artwork(item)}
    <h2>${esc(item.title)}</h2>
    <code>${esc(item.id)}</code>
    <p>${esc(item.description)}</p>
    <dl><dt>Category</dt><dd>${item.group}</dd><dt>Art style</dt><dd>${esc(readable(item.style))}</dd></dl>
    <button class="btn btn-primary" id="makeBrief">Use in project brief</button>
    <button class="btn btn-secondary" id="export">Export GLB locally</button>
    <div id="exportStatus" role="status"></div>`;
  pane.scrollTop = 0;
  $('makeBrief').onclick = () => {
    const request = `Create a Roblox ${item.group === 'Characters' ? 'mob' : 'mesh prop'} based on ${item.title}. Start with forge_blender action generate_${item.source}, preset ${item.id}. ${item.description}`;
    if (!state.edited) state.planRequest = request;
    else if (!state.planRequest.includes(item.id)) state.planRequest += '\n' + request;
    state.edited = true;
    state.style = item.style;
    switchTab('plan');
  };
  $('export').onclick = () => exportAsset(item);
  showExport();
}
function showExport() {
  const result = library.exports.get(library.selected);
  $('export').disabled = result === 'busy';
  $('exportStatus').textContent = result === 'busy' ? 'Exporting with Blender…' : result || 'Requires Blender. Re-exporting replaces this preset in the output folder.';
}
async function exportAsset(item) {
  library.exports.set(item.id, 'busy');
  showExport();
  try {
    const result = await api('/export', {preset:item.id});
    const audit = result.evaluation;
    const findings = audit.defects.map(d => d.message).join('\n');
    library.exports.set(item.id, `Prototype · ${audit.metrics.triangles} triangles\nStatic checks: ${audit.error_count} errors, ${audit.warning_count} warnings\n${result.glb}\n${findings}`);
  } catch (err) { library.exports.set(item.id, err.message); }
  if ($('export') && item.id === library.selected) showExport();
}
function closeInspector() {
  $('inspector').classList.remove('open');
  document.querySelector('.browser').inert = false;
  document.querySelector('.sidebar').inert = false;
  if (mobile.matches) document.querySelector('.asset[aria-pressed=true]')?.focus({preventScroll:true});
}
mobile.onchange = closeInspector;
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && $('inspector').classList.contains('open')) closeInspector();
});
$('grid').onclick = e => {
  const button = e.target.closest('.asset');
  if (!button) return;
  inspect(library.items.find(i => i.id === button.dataset.id));
  if (mobile.matches) {
    $('inspector').classList.add('open');
    document.querySelector('.browser').inert = true;
    document.querySelector('.sidebar').inert = true;
    document.querySelector('.close').focus();
  }
};
$('search').oninput = $('order').onchange = $('category').onchange = renderAssets;
async function loadAssets() {
  if (library.items.length) return;
  try {
    const {items} = await api('/catalog');
    for (const i of items) {
      i.group = i.source === 'mob' ? (i.is_character ? 'Characters' : 'Props') : readable(i.source);
    }
    library.items = items.sort((a,b) => Number(b.source === 'mob') - Number(a.source === 'mob'));
    renderAssets();
  } catch (err) { $('count').textContent = err.message; }
}
async function copyText(btn, text) {
  const original = btn.textContent;
  try {
    await navigator.clipboard.writeText(text);
    btn.textContent = 'Copied';
  } catch {
    window.prompt('Copy this text', text);
  }
  btn.disabled = true;
  setTimeout(() => {if (btn.textContent === 'Copied') btn.textContent = original; btn.disabled = false;}, 1400);
}
async function setupAgent() {
  if ($('client')) return;
  try {
    const {config, rules} = await api('/api/setup');
    const server = config.mcpServers['game-forge'];
    $('configBody').innerHTML = `
      <h2>Register the server</h2>
      <select id="client" aria-label="MCP client">
        <option value="json">Cursor, Claude Desktop or MCP JSON</option>
        <option value="codex">Codex</option>
        <option value="claude">Claude Code</option>
      </select>
      <p id="setupHelp"></p><pre id="snippet"></pre>
      <button class="btn btn-primary" onclick="copyText(this, $('snippet').textContent)">Copy setup</button>
      <h2>Check the connection</h2>
      <p>Restart your assistant, open your game project and send this request. Check that it calls Game-Forge and returns a plan.</p>
      <pre id="probe">Use game-forge's forge_production tool with action plan for a Roblox boss mob, arena map, sword mesh, impact VFX and health HUD. List the matched skills and planned checks. Stop before building.</pre>
      <button class="btn btn-secondary" onclick="copyText(this, $('probe').textContent)">Copy test request</button>
      <details><summary>Project instructions for future sessions</summary>
        <p>Add these rules to your project's agent instructions, such as AGENTS.md or CLAUDE.md.</p>
        <pre id="rules">${esc(rules)}</pre>
        <button class="btn btn-secondary" onclick="copyText(this, $('rules').textContent)">Copy rules</button>
      </details>`;
    $('client').onchange = () => {
      const type = $('client').value;
      const prefix = type === 'codex' ? 'codex mcp add game-forge' : 'claude mcp add --transport stdio --scope user game-forge';
      const quote = arg => "'" + arg.replaceAll("'", "'\\''") + "'";
      $('snippet').textContent = type === 'json' ? JSON.stringify(config,null,2)
        : prefix + ' -- ' + server.command + ' ' + server.args.map(quote).join(' ');
      $('setupHelp').textContent = (type === 'json' ? 'Merge the game-forge entry into your MCP settings. ' : 'Run this command in Bash or Zsh. ')
        + (server.command === 'uv' ? 'Keep this checkout in place and make uv available to the client.' : 'Install uv first. This starts the GitHub version using uvx.');
    };
    $('client').onchange();
  } catch (err) { $('configBody').textContent = err.message; }
}
function agentBrief() {
  const params = {action:'init_run', request:state.planRequest.trim(), style:state.style, device:state.device};
  return `Use Game-Forge in the current Roblox project. Inspect existing assets and scripts first. Call forge_production with these arguments and add a fresh absolute run_dir inside this project:\n${JSON.stringify(params,null,2)}
Follow execution_waves and matched skills. Set shared contracts, adapt the task mcp_calls to this brief and evaluate every artifact. Inspect all seven craft views for meshes, fix defects and re-evaluate. Report output paths and any unverified checks. Only claim live Studio results with evidence. Do not publish or mark human approval.`;
}

const state = {
  tab: 'assets',
  device: 'mobile',
  viewMode: 'visual',
  viewport: 'desktop',
  uiArch: 'horror_survival',
  style: 'dark_fantasy',
  gpArch: 'sprint_stamina_flashlight',
  mapArch: 'horror_hospital_wing',
  slicePreset: 'horror_stalker_encounter',
  planRequest: 'Build a Roblox horror hospital stalker encounter with stamina HUD, fog VFX, looping chase audio, and server-validated sprint',
  qaDomain: 'gameplay_system',
  qaSource: `Remote.OnServerEvent:Connect(function(player, target, dmg)\n    target.Humanoid:TakeDamage(dmg)\nend)\nstore:SetAsync("gold", 500)`,
  lastData: null,
  lastCode: '',
  sliceResult: null,
};
let activeReqId = 0;

function beginTask(statusText) {
  const rid = ++activeReqId;
  state.lastData = null;
  state.lastCode = '';
  $('codePane').textContent = $('jsonPane').textContent = '';
  setMetrics([]);
  setViewMode('visual');
  document.getElementById('sheetMeta').textContent = statusText;
  document.getElementById('sheetExtra').innerHTML = '';
  document.getElementById('visualPane').innerHTML = `<div class="loading-box">${esc(statusText)}</div>`;
  return rid;
}

function rgb(arr) { return `rgb(${arr[0]}, ${arr[1]}, ${arr[2]})`; }
function esc(s) { return String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function fmtInline(s) { return esc(s).replace(/`([^`]+)`/g, '<code style="font-family:var(--mono);font-size:11.5px;background:var(--subtle);padding:1px 5px;border-radius:4px">$1</code>'); }

async function api(url, body) {
  const res = await fetch(url, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || `Bridge error (${res.status})`);
  return data;
}

function setViewMode(mode) {
  state.viewMode = mode;
  $('copyBtn').textContent = mode === 'code' ? 'Copy Luau' : 'Copy JSON';
  document.getElementById('viewVisual').setAttribute('aria-pressed', String(mode === 'visual'));
  document.getElementById('viewCode').setAttribute('aria-pressed', String(mode === 'code'));
  document.getElementById('viewJson').setAttribute('aria-pressed', String(mode === 'json'));
  document.getElementById('visualPane').classList.toggle('hidden', mode !== 'visual');
  document.getElementById('codePane').classList.toggle('hidden', mode !== 'code');
  document.getElementById('jsonPane').classList.toggle('hidden', mode !== 'json');
}

function copyCurrentOutput() {
  const txt = state.viewMode === 'code' && state.lastCode ? state.lastCode : JSON.stringify(state.lastData ?? {}, null, 2);
  if (state.lastData) copyText($('copyBtn'), txt);
}

function setMetrics(items) {
  document.getElementById('metricsStrip').innerHTML = items.map(it =>
    `<div class="metric"><span class="k">${esc(it.k)}</span><span class="v ${it.cls || ''}">${esc(it.v)}</span></div>`
  ).join('');
}

function showError(err) {
  const msg = (err && err.message) ? err.message : String(err);
  document.getElementById('sheetMeta').textContent = 'Request failed';
  document.getElementById('visualPane').innerHTML = `<div class="err-banner">${esc(msg)}</div>`;
}

function renderStyleSwatches(onPick) {
  const featured = ['dark_fantasy', 'cyberpunk_neon', 'realistic_industrial', 'medieval_fantasy', 'mythic_eastern', 'desert_nomad'];
  const others = STYLES.filter(st => !featured.includes(st));
  const isOther = others.includes(state.style);
  return `<div class="swatch-grid">${featured.map(st => {
    const th = THEMES[st] || THEMES.dark_fantasy;
    const active = state.style === st;
    return `<button type="button" class="swatch-btn" aria-pressed="${active}" onclick="${onPick}('${st}')">
      <span class="swatch-dots"><i style="background:${rgb(th.bg)}"></i><i style="background:${rgb(th.accent)}"></i></span>
      <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(st.replace(/_/g, ' '))}</span>
    </button>`;
  }).join('')}</div>
  <select style="margin-top:6px;color:var(--ink-2)" aria-label="More art styles" onchange="if(this.value) ${onPick}(this.value)">
    <option value="" ${!isOther ? 'selected' : ''}>More styles (${others.length} others)…</option>
    ${others.map(st => `<option value="${st}" ${st===state.style?'selected':''}>${esc(st.replace(/_/g, ' '))}</option>`).join('')}
  </select>`;
}

function pickStyle(st) {
  state.style = st;
  renderRail();
  if (state.tab === 'ui') runUi();
  else if (state.tab === 'map') runMap();
  else if (state.tab === 'plan') runPlan();
  else if (state.tab === 'slice') renderSlicePreview();
}

function setViewport(vp) {
  state.viewport = vp;
  if (state.tab === 'ui' && state.lastData) renderUiVisual(state.lastData);
}

function firePreviewToast(msg) {
  const el = document.getElementById('vpToast');
  if (!el) return;
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove('show'), 1800);
}

/* ---------- 1. UI BUILDER ---------- */
function renderUiVisual(data) {
  const th = THEMES[state.style] || THEMES.dark_fantasy;
  const arch = state.uiArch;
  const isMob = state.viewport === 'mobile';
  const pad = isMob ? '10px' : '14px';

  let inner = '';
  if (arch === 'horror_survival' || arch === 'hud_status') {
    const title = arch === 'horror_survival' ? 'STAMINA & FLASHLIGHT' : 'STATUS & OBJECTIVE';
    const b1 = arch === 'horror_survival' ? 'SPRINT [SHIFT]' : 'ABILITY [Q]';
    const b2 = arch === 'horror_survival' ? 'LIGHT [F]' : 'MENU [TAB]';
    inner = `<div style="position:absolute;left:14px;bottom:14px;width:${isMob ? 'calc(100% - 28px)' : '290px'};background:${rgb(th.bg)};border:1.5px solid ${rgb(th.border)};border-radius:10px;padding:${pad};color:${rgb(th.text)}">
      <div style="font-size:12px;font-weight:700;letter-spacing:0.03em;margin-bottom:8px">${title}</div>
      <div style="height:10px;background:${rgb(th.card)};border-radius:5px;overflow:hidden;margin-bottom:10px">
        <div style="width:78%;height:100%;background:${rgb(th.accent)}"></div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
        <button type="button" onclick="firePreviewToast('Simulated: ${b1}')" style="min-height:44px;background:${rgb(th.card)};color:${rgb(th.text)};border:1px solid ${rgb(th.border)};border-radius:7px;font-size:11px;font-weight:700;cursor:pointer">${b1}</button>
        <button type="button" onclick="firePreviewToast('Simulated: ${b2}')" style="min-height:44px;background:${rgb(th.card)};color:${rgb(th.text)};border:1px solid ${rgb(th.border)};border-radius:7px;font-size:11px;font-weight:700;cursor:pointer">${b2}</button>
      </div>
    </div>`;
  } else if (arch === 'hotbar') {
    inner = `<div style="position:absolute;left:50%;bottom:14px;transform:translateX(-50%);width:${isMob ? 'calc(100% - 20px)' : '340px'};background:${rgb(th.bg)};border:1.5px solid ${rgb(th.border)};border-radius:10px;padding:8px;display:grid;grid-template-columns:repeat(5,1fr);gap:6px">
      ${[1,2,3,4,5].map(i => `<button type="button" onclick="firePreviewToast('EquipSlot -> ${i}')" style="min-height:46px;background:${rgb(th.card)};color:${rgb(th.text)};border:1px solid ${i === 1 ? rgb(th.accent) : rgb(th.border)};border-radius:7px;font-weight:700;cursor:pointer">${i}</button>`).join('')}
    </div>`;
  } else if (arch === 'shop_modal' || arch === 'inventory_grid') {
    const items = arch === 'shop_modal'
      ? [['Forged Blade', '150g'], ['Ward Charm', '90g'], ['Haste Tonic', '60g'], ['Lantern Oil', '45g']]
      : [['Medkit', 'x2'], ['Ward Key', 'x1'], ['Cell Pack', 'x3'], ['Lantern', 'x1']];
    const heading = arch === 'shop_modal' ? 'MERCHANT SHOP — 250g' : 'INVENTORY';
    inner = `<div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:${isMob ? 'calc(100% - 24px)' : '410px'};background:${rgb(th.bg)};border:1.5px solid ${rgb(th.border)};border-radius:12px;padding:14px;color:${rgb(th.text)}">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <strong style="font-size:13px">${heading}</strong>
        <button type="button" onclick="firePreviewToast('Closed modal')" style="min-height:36px;padding:0 10px;background:${rgb(th.card)};color:${rgb(th.text)};border:1px solid ${rgb(th.border)};border-radius:6px;font-size:11px;font-weight:700;cursor:pointer">CLOSE</button>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
        ${items.map(([lbl, sub]) => `<button type="button" onclick="firePreviewToast('Server intent: ${lbl}')" style="min-height:56px;background:${rgb(th.card)};color:${rgb(th.text)};border:1px solid ${rgb(th.border)};border-radius:8px;padding:8px;text-align:left;cursor:pointer"><div style="font-size:12px;font-weight:700">${lbl}</div><div style="font-size:11px;color:${rgb(th.accent2)};margin-top:2px">${sub}</div></button>`).join('')}
      </div>
    </div>`;
  } else {
    inner = `<div style="position:absolute;left:50%;bottom:16px;transform:translateX(-50%);width:${isMob ? 'calc(100% - 24px)' : '480px'};background:${rgb(th.bg)};border:1.5px solid ${rgb(th.border)};border-radius:11px;padding:14px;color:${rgb(th.text)}">
      <div style="font-size:12px;font-weight:700;color:${rgb(th.accent2)};margin-bottom:4px">WARD ARCHIVIST</div>
      <div style="font-size:12.5px;margin-bottom:10px">Stay sharp. Something is moving down the east corridor.</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
        <button type="button" onclick="firePreviewToast('DialogueChoice -> accept')" style="min-height:44px;background:${rgb(th.card)};color:${rgb(th.text)};border:1px solid ${rgb(th.border)};border-radius:7px;font-size:12px;font-weight:600;cursor:pointer">Accept Quest</button>
        <button type="button" onclick="firePreviewToast('DialogueChoice -> lore')" style="min-height:44px;background:${rgb(th.card)};color:${rgb(th.text)};border:1px solid ${rgb(th.border)};border-radius:7px;font-size:12px;font-weight:600;cursor:pointer">Ask About Ruins</button>
      </div>
    </div>`;
  }

  document.getElementById('sheetExtra').innerHTML = `<div class="seg">
    <button aria-pressed="${!isMob}" onclick="setViewport('desktop')">Desktop</button>
    <button aria-pressed="${isMob}" onclick="setViewport('mobile')">Phone</button>
  </div>`;
  document.getElementById('visualPane').innerHTML = `<div class="vp-frame-wrap">
    <div class="vp-screen ${state.viewport}">
      <span class="vp-tag">Mockup · ${esc(state.style)}</span>
      <span class="vp-toast" id="vpToast"></span>
      ${inner}
    </div>
  </div>`;
}

async function runUi() {
  const rid = beginTask('Constructing & auditing ScreenGui...');
  try {
    const data = await api('/api/construct-ui', { archetype: state.uiArch, style: state.style });
    if (rid !== activeReqId) return;
    state.lastData = data;
    state.lastCode = data.source || '';
    const ev = data.evaluation || {};
    const m = ev.metrics || {};
    setMetrics([
      { k: 'QA Gate', v: ev.passed ? 'Passed' : 'Failed', cls: ev.passed ? 'ok' : 'err' },
      { k: 'Score', v: `${ev.score ?? 0} / 100` },
      { k: 'Scale Sizing', v: `${m.scale_uses ?? 0} calls` },
      { k: 'Touch Min', v: m.min_touch_px == null ? 'Unknown' : `${m.min_touch_px} px` },
      { k: 'Activated Handlers', v: `${m.activated_handlers ?? 0}` },
    ]);
    document.getElementById('sheetMeta').textContent = `${data.module_name}.luau · Click buttons inside viewport to test intents`;
    document.getElementById('codePane').textContent = state.lastCode;
    document.getElementById('jsonPane').textContent = JSON.stringify(data, null, 2);
    renderUiVisual(data);
  } catch (err) { if (rid === activeReqId) showError(err); }
}

/* ---------- 2. PLAN DAG ---------- */
async function runPlan() {
  if (!state.planRequest.trim()) return invalidatePlan();
  const rid = beginTask('Finding tools and dependencies…');
  try {
    const data = await api('/api/plan', { request: state.planRequest, style: state.style, device: state.device });
    if (rid !== activeReqId) return;
    state.lastData = data;
    state.lastCode = '';
    const byId = Object.fromEntries((data.tasks || []).map(t => [t.id, t]));
    setMetrics([
      { k: 'Genre / Style', v: `${readable(data.context.genre)} · ${readable(data.context.style)}` },
      { k: 'Domains', v: `${(data.domains || []).length}` },
      { k: 'Execution Waves', v: `${(data.execution_waves || []).length}` },
      { k: 'Camera / Device', v: `${data.context.camera_m}m · ${data.context.device}` },
      { k: 'Blender', v: data.environment_capabilities.blender_available ? 'Detected' : 'Offline', cls: data.environment_capabilities.blender_available ? 'ok' : '' },
    ]);
    document.getElementById('sheetMeta').textContent = `Build order for ${data.tasks.length} ${data.tasks.length === 1 ? "task" : "tasks"}`;
    document.getElementById('sheetExtra').innerHTML = '';
    document.getElementById('codePane').textContent = '-- Select UI Builder, Gameplay, or Map Floorplan to inspect generated Luau.';
    document.getElementById('jsonPane').textContent = JSON.stringify(data, null, 2);

    document.getElementById('visualPane').innerHTML = `<div class="waves">${(data.execution_waves || []).map(w => `
      <div class="wave-box">
        <div class="wave-bar">
          <span>Wave ${w.wave}</span>
          <span style="color:var(--ink-3);font-weight:500">${w.parallelizable ? 'Can run together' : 'Single task'}</span>
        </div>
        <div class="wave-rows">${w.task_ids.map(tid => {
          const t = byId[tid];
          const prov = t.selected_provider ? t.selected_provider.id : 'auto';
          return `<div class="task-row">
            <div><div class="task-id">${esc(t.id)}</div><div class="task-dom">${esc(t.domain)}</div></div>
            <div class="task-body"><h4>${esc(t.title)}</h4><p>${fmtInline(t.purpose)}</p>
              <details><summary>Matched skills (${t.matched_skills.length})</summary>
              ${t.matched_skills.map(skill => `<p><b>${esc(skill.id)}</b><br>${esc(skill.summary)}</p>`).join('')}
              </details></div>
            <div class="task-prov"><code>${esc(prov)}</code><div style="margin-top:4px;font-size:11px;color:var(--ink-3)">deps: ${t.depends_on.length ? esc(t.depends_on.join(', ')) : 'none'}</div></div>
          </div>`;
        }).join('')}</div>
      </div>`).join('')}</div>`;
  } catch (err) { if (rid === activeReqId) showError(err); }
}

/* ---------- 3. GAMEPLAY CONSTRUCTOR ---------- */
async function runGameplay() {
  const rid = beginTask('Building & auditing server-authoritative Luau...');
  try {
    const data = await api('/api/construct-gameplay', { archetype: state.gpArch });
    if (rid !== activeReqId) return;
    state.lastData = data;
    state.lastCode = data.source || '';
    const ev = data.evaluation || {};
    setMetrics([
      { k: 'Security Audit', v: ev.passed ? 'Passed' : 'Failed', cls: ev.passed ? 'ok' : 'err' },
      { k: 'Score', v: `${ev.score} / 100` },
      { k: 'Server Handlers', v: `${ev.metrics.remote_server_handlers ?? 0}` },
      { k: 'Bound Remotes', v: (data.bound_remotes || []).join(', ') || 'None' },
    ]);
    document.getElementById('sheetMeta').textContent = `${data.script_name}.luau · ReplicatedStorage/GameForgeRemotes`;
    document.getElementById('sheetExtra').innerHTML = `<button class="btn btn-secondary btn-sm" onclick="setViewMode('code')">Inspect Luau</button>`;
    document.getElementById('codePane').textContent = state.lastCode;
    document.getElementById('jsonPane').textContent = JSON.stringify(data, null, 2);

    document.getElementById('visualPane').innerHTML = `<div class="table-wrap"><table class="data">
      <thead><tr><th>Contract Element</th><th>Specification</th><th>Status</th></tr></thead>
      <tbody>
        <tr><td class="mono">Script File</td><td class="mono">${esc(data.script_name)}.luau (ServerScriptService)</td><td><span class="status-pill st-ok">--!strict</span></td></tr>
        <tr><td class="mono">RemoteEvents</td><td class="mono">${esc((data.bound_remotes || []).join(', '))}</td><td><span class="status-pill st-ok">Type &amp; Cooldown Validated</span></td></tr>
        <tr><td class="mono">Audit Findings</td><td>${ev.error_count} errors, ${ev.warning_count} warnings</td><td><span class="status-pill ${ev.passed ? 'st-ok' : 'st-err'}">${ev.passed ? 'Ready for Playtest' : 'Needs Fix'}</span></td></tr>
      </tbody>
    </table></div>`;
  } catch (err) { if (rid === activeReqId) showError(err); }
}

/* ---------- 4. MAP FLOORPLAN (SCALED SVG R15 BLUEPRINT) ---------- */
async function runMap() {
  const rid = beginTask('Generating & BFS-verifying R15 floorplan...');
  try {
    const data = await api('/api/construct-map', { archetype: state.mapArch, style: state.style });
    if (rid !== activeReqId) return;
    state.lastData = data;
    state.lastCode = data.luau_source || '';
    const nav = data.navigability || {};
    const ev = data.evaluation || {};
    const man = data.manifest || {};
    const rooms = man.rooms || [];
    const conns = man.connections || [];
    const props = man.placements || [];

    setMetrics([
      { k: 'BFS Reachability', v: `${nav.rooms_reachable} / ${nav.rooms_total} rooms`, cls: nav.ok ? 'ok' : 'err' },
      { k: 'Softlocks', v: `${(nav.unreachable_rooms || []).length}` },
      { k: 'R15 Scale Issues', v: `${(nav.scale_issues || []).length}` },
      { k: 'Map QA Score', v: `${ev.score} / 100` },
    ]);
    document.getElementById('sheetMeta').textContent = `${man.title || data.archetype} · ${conns.length} doorways · 1 unit = 1 Roblox stud (R15 = 5.5 studs tall)`;
    document.getElementById('sheetExtra').innerHTML = '';
    document.getElementById('codePane').textContent = state.lastCode;
    document.getElementById('jsonPane').textContent = JSON.stringify(data, null, 2);

    const byId = Object.fromEntries(rooms.map(r => [r.id, r]));
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
    for (const r of rooms) {
      minX = Math.min(minX, r.center[0] - r.size_studs[0] / 2);
      maxX = Math.max(maxX, r.center[0] + r.size_studs[0] / 2);
      minZ = Math.min(minZ, r.center[2] - r.size_studs[2] / 2);
      maxZ = Math.max(maxZ, r.center[2] + r.size_studs[2] / 2);
    }
    const pad = 12;
    const vbW = Math.max(40, (maxX - minX) + pad * 2);
    const vbH = Math.max(40, (maxZ - minZ) + pad * 2);
    const vx = minX - pad, vz = minZ - pad;

    // 10-stud architectural drafting grid
    let gridLines = '';
    const gx0 = Math.floor(vx / 10) * 10, gz0 = Math.floor(vz / 10) * 10;
    for (let x = gx0; x <= vx + vbW; x += 10) {
      gridLines += `<line x1="${x}" y1="${vz}" x2="${x}" y2="${vz + vbH}" stroke="#232935" stroke-width="0.3"/>`;
    }
    for (let z = gz0; z <= vz + vbH; z += 10) {
      gridLines += `<line x1="${vx}" y1="${z}" x2="${vx + vbW}" y2="${z}" stroke="#232935" stroke-width="0.3"/>`;
    }

    // Draw BFS doorway links underneath rooms so they never cross over text
    const connLines = conns.map(c => {
      const a = byId[c.from], b = byId[c.to];
      if (!a || !b) return '';
      return `<line x1="${a.center[0]}" y1="${a.center[2]}" x2="${b.center[0]}" y2="${b.center[2]}" stroke="#526074" stroke-width="0.65" stroke-dasharray="1.8 1.4"/>`;
    }).join('');

    const roleFill = { spawn: '#1a4736', objective: '#612b1c', encounter: '#2b364f', corridor: '#232833', lane: '#232833', shop: '#483a1e', craft: '#3b2d47' };
    const roomBoxes = rooms.map(r => {
      const x = r.center[0] - r.size_studs[0] / 2;
      const z = r.center[2] - r.size_studs[2] / 2;
      const fill = roleFill[r.role] || '#252a34';
      return `<rect x="${x}" y="${z}" width="${r.size_studs[0]}" height="${r.size_studs[2]}" rx="1.4" fill="${fill}" fill-opacity="0.94" stroke="#9aa5b8" stroke-width="0.7"/>`;
    }).join('');

    // Draw subtle architectural landmark diamond markers BEFORE room labels so text always stays legible
    const propSvgs = props.map(p => {
      const px = p.pos[0], pz = p.pos[2];
      return `<g opacity="0.88">
        <polygon points="${px},${pz - 1.5} ${px + 1.5},${pz} ${px},${pz + 1.5} ${px - 1.5},${pz}" fill="#e28743" fill-opacity="0.28" stroke="#e28743" stroke-width="0.55"/>
        <circle cx="${px}" cy="${pz}" r="0.45" fill="#f6c18c"/>
        <title>${esc(p.preset)} (${p.size_studs[0]}×${p.size_studs[2]} studs)</title>
      </g>`;
    }).join('');

    // Fit room typography strictly inside each room; rotate tall vertical corridors by -90deg
    const roomLabels = rooms.map(r => {
      const w = r.size_studs[0], h = r.size_studs[2];
      const cx = r.center[0], cz = r.center[2];
      const vertical = h > w * 1.65;
      const span = vertical ? h - 4 : w - 3;
      const titleFs = Math.min(2.6, Math.max(1.5, span / (Math.max(8, r.id.length) * 0.68)));
      const subFs = Math.min(1.85, titleFs * 0.72);
      const tf = vertical ? ` transform="rotate(-90 ${cx} ${cz})"` : '';
      return `<g${tf}>
        <text x="${cx}" y="${cz - subFs * 0.9}" text-anchor="middle" fill="#f8fafc" font-size="${titleFs.toFixed(2)}" font-family="monospace" font-weight="700" paint-order="stroke" stroke="#14171d" stroke-width="0.8" stroke-linejoin="round">${esc(r.id)}</text>
        <text x="${cx}" y="${cz + subFs * 0.85}" text-anchor="middle" fill="#cbd5e1" font-size="${subFs.toFixed(2)}" font-family="sans-serif" paint-order="stroke" stroke="#14171d" stroke-width="0.65">${esc(r.landmark || r.role)}</text>
        <text x="${cx}" y="${cz + subFs * 2.35}" text-anchor="middle" fill="#94a3b8" font-size="${(subFs * 0.88).toFixed(2)}" font-family="monospace" paint-order="stroke" stroke="#14171d" stroke-width="0.55">${w}×${h} studs</text>
      </g>`;
    }).join('');

    // Small doorway dimension tags only on non-overlapping midpoints outside room interiors
    const connBadges = conns.map(c => {
      const a = byId[c.from], b = byId[c.to];
      if (!a || !b) return '';
      const mx = (a.center[0] + b.center[0]) / 2;
      const mz = (a.center[2] + b.center[2]) / 2;
      const dw = (c.doorway_studs || [8, 10])[0], dh = (c.doorway_studs || [8, 10])[1];
      return `<g>
        <rect x="${mx - 3.3}" y="${mz - 1.5}" width="6.6" height="3.0" rx="0.8" fill="#12151b" fill-opacity="0.92" stroke="#475569" stroke-width="0.35"/>
        <text x="${mx}" y="${mz + 0.65}" text-anchor="middle" fill="#cbd5e1" font-size="1.65" font-family="monospace">${dw}×${dh}</text>
      </g>`;
    }).join('');

    document.getElementById('visualPane').innerHTML = `<div class="svg-wrap">
      <svg viewBox="${vx} ${vz} ${vbW} ${vbH}" role="img" aria-label="Scaled R15 map layout">
        ${gridLines}
        ${connLines}
        ${roomBoxes}
        ${propSvgs}
        ${roomLabels}
        ${connBadges}
      </svg>
      <div class="svg-legend">
        <span><i style="background:#1a4736"></i>Spawn</span>
        <span><i style="background:#2b364f"></i>Encounter</span>
        <span><i style="background:#612b1c"></i>Objective</span>
        <span><i style="background:#232833;border:1px solid #9aa5b8"></i>Corridor / Lane</span>
        <span><i style="background:#e28743;transform:rotate(45deg)"></i>Landmark Prop (${props.length})</span>
        <span>Grid: 10 studs</span>
      </div>
    </div>`;
  } catch (err) { if (rid === activeReqId) showError(err); }
}

/* ---------- 5. LIVE SCRIPT QA ---------- */
function invalidateAudit() {
  beginTask('Run the audit to check the edited script.');
}

async function runQa() {
  const rid = beginTask('Running deterministic Luau quality & security gate...');
  try {
    const data = await api('/api/evaluate', { domain: state.qaDomain, filename: 'StudioScript', source: state.qaSource });
    if (rid !== activeReqId) return;
    state.lastData = data;
    state.lastCode = state.qaSource;
    setMetrics([
      { k: 'Verdict', v: data.passed ? 'Passed' : 'Blocked', cls: data.passed ? 'ok' : 'err' },
      { k: 'Score', v: `${data.score} / 100` },
      { k: 'Blocking Errors', v: `${data.error_count}`, cls: data.error_count ? 'err' : 'ok' },
      { k: 'Warnings', v: `${data.warning_count}` },
    ]);
    document.getElementById('sheetMeta').textContent = `Domain: ${data.domain} · ${data.defects.length} finding(s)`;
    document.getElementById('sheetExtra').innerHTML = '';
    document.getElementById('codePane').textContent = state.lastCode;
    document.getElementById('jsonPane').textContent = JSON.stringify(data, null, 2);

    const fixMap = Object.fromEntries((data.corrective_actions || []).map(a => [a.defect, a.corrective_action]));
    if (!data.defects.length) {
      document.getElementById('visualPane').innerHTML = `<div style="padding:18px;background:var(--ok-bg);color:var(--ok);border-radius:8px;font-weight:600">0 defects found. Script satisfies Game-Forge ${esc(data.domain)} quality standards.</div>`;
    } else {
      document.getElementById('visualPane').innerHTML = data.defects.map(d => `
        <div class="defect-item ${esc(d.severity)}">
          <div class="d-head"><span class="mono">${esc(d.code)}</span><span class="status-pill ${d.severity === 'error' ? 'st-err' : 'st-warn'}">${esc(d.severity)}</span></div>
          <p class="d-msg">${fmtInline(d.message)}</p>
          ${fixMap[d.code] ? `<div class="d-fix"><strong>Fix:</strong> ${fmtInline(fixMap[d.code])}</div>` : ''}
        </div>`).join('');
    }
  } catch (err) { if (rid === activeReqId) showError(err); }
}

/* ---------- 6. VERTICAL SLICE ---------- */
function renderSlicePreview() {
  ++activeReqId;
  setViewMode('visual');
  const spec = SLICES[state.slicePreset];
  if (state.sliceResult && state.sliceResult._preset === state.slicePreset && state.sliceResult._style === state.style) {
    renderSliceResult(state.sliceResult);
    return;
  }
  state.lastData = { preset: state.slicePreset, ...spec, style: state.style };
  state.lastCode = '-- Click "Build Complete Vertical Slice" to generate verified server + client Luau, .rbxlx place, and run dashboard.';
  setMetrics([
    { k: 'Preset', v: state.slicePreset.replace(/_/g, ' ') },
    { k: 'Style', v: state.style },
    { k: 'Domains Included', v: '6 planned' },
    { k: 'Remote Contracts', v: `${(spec.remotes || []).length} planned` },
  ]);
  document.getElementById('sheetMeta').textContent = 'Planned output: map, VFX, audio, HUD, gameplay and a Studio place';
  document.getElementById('sheetExtra').innerHTML = '<span style="font-size:12px;color:var(--ink-3)">Zero cloud upload</span>';
  document.getElementById('codePane').textContent = state.lastCode;
  document.getElementById('jsonPane').textContent = JSON.stringify(state.lastData, null, 2);
  document.getElementById('visualPane').innerHTML = `<div class="table-wrap"><table class="data">
    <thead><tr><th>Subsystem</th><th>Selected Blueprint</th><th>Automated Verification</th></tr></thead>
    <tbody>
      <tr><td class="mono">map_environment</td><td class="mono">${esc(spec.map)}</td><td>BFS reachability + 7×9 stud R15 doorway check</td></tr>
      <tr><td class="mono">gui_ui</td><td class="mono">${esc(spec.ui)}</td><td>Scale sizing + 48px mobile touch targets + WCAG contrast</td></tr>
      <tr><td class="mono">gameplay_system</td><td class="mono">${esc(spec.gameplay)}</td><td>Server type-checks, cooldowns, remote contract audit</td></tr>
      <tr><td class="mono">vfx_particles</td><td class="mono">Padded 4×4 flipbook atlas</td><td>Border-bleed &amp; non-clipping alpha evaluation</td></tr>
      <tr><td class="mono">audio_ambience</td><td class="mono">Normalized looping WAV</td><td>True-peak headroom &amp; sample-rate audit</td></tr>
      <tr><td class="mono">integrated_feature</td><td class="mono">Rojo + .rbxlx + dashboard.html</td><td>Cross-domain contract check (${esc((spec.remotes || []).join(', '))})</td></tr>
    </tbody>
  </table></div>`;
}

function renderSliceResult(data) {
  state.lastData = data;
  state.lastCode = (data.server_scripts && data.server_scripts[0]) ? data.server_scripts[0].source : '';
  setMetrics([
    { k: 'Slice Status', v: data.ok ? 'Verified' : 'Blocked', cls: data.ok ? 'ok' : 'err' },
    { k: 'Static Audit Errors', v: `${data.static_audit.errors}`, cls: data.static_audit.errors ? 'err' : 'ok' },
    { k: 'Map BFS', v: data.navigability.ok ? 'All Reachable' : 'Softlock', cls: data.navigability.ok ? 'ok' : 'err' },
    { k: 'Server / Client Scripts', v: `${(data.server_scripts || []).length} / ${(data.client_scripts || []).length}` },
  ]);
  document.getElementById('sheetMeta').textContent = data.rbxlx_place || data.assembled_project;
  document.getElementById('sheetExtra').innerHTML = data.dashboard_url
    ? `<a class="btn btn-secondary btn-sm" style="text-decoration:none" target="_blank" href="${esc(data.dashboard_url)}">Open Full Dashboard</a>`
    : '';
  document.getElementById('codePane').textContent = state.lastCode;
  document.getElementById('jsonPane').textContent = JSON.stringify(data, null, 2);

  const rows = Object.entries(data.scores || {}).map(([dom, sc]) =>
    `<tr><td class="mono">${esc(dom)}</td><td><strong>${sc} / 100</strong></td><td><span class="status-pill st-ok">Passed</span></td></tr>`
  ).join('');
  document.getElementById('visualPane').innerHTML = `<div class="table-wrap"><table class="data">
    <thead><tr><th>Production Domain</th><th>QA Score</th><th>Gate</th></tr></thead>
    <tbody>${rows}</tbody>
  </table></div>`;
}

async function runSlice() {
  const rid = beginTask('Building Map + VFX + Audio + ForgeUI + Gameplay + .rbxlx + Dashboard...');
  try {
    const data = await api('/api/vertical-slice', { preset: state.slicePreset, style: state.style });
    if (rid !== activeReqId) return;
    data._preset = state.slicePreset;
    data._style = state.style;
    state.sliceResult = data;
    renderSliceResult(data);
  } catch (err) { if (rid === activeReqId) showError(err); }
}

/* ---------- 7. PROVIDERS ---------- */
async function runProviders() {
  const rid = beginTask('Probing local tools and configured providers...');
  try {
    const data = await api('/api/providers');
    if (rid !== activeReqId) return;
    state.lastData = data;
    state.lastCode = '';
    const list = data.providers || [];
    const avail = list.filter(p => p.available).length;
    setMetrics([
      { k: 'Providers Registered', v: `${list.length}` },
      { k: 'Available', v: `${avail}`, cls: 'ok' },
      { k: 'External Optional', v: `${list.filter(p => p.cost === 'paid_api').length}` },
    ]);
    document.getElementById('sheetMeta').textContent = 'Pluggable backends ranked per domain · Configure custom providers in .game-forge/providers.json';
    document.getElementById('sheetExtra').innerHTML = '';
    document.getElementById('codePane').textContent = '// Custom providers can be registered in .game-forge/providers.json';
    document.getElementById('jsonPane').textContent = JSON.stringify(data, null, 2);

    document.getElementById('visualPane').innerHTML = `<div class="table-wrap"><table class="data">
      <thead><tr><th>Provider</th><th>Cost</th><th>Domains</th><th>Runtime Status</th></tr></thead>
      <tbody>${list.map(p => `<tr>
        <td><strong>${esc(p.name)}</strong><div class="mono" style="color:var(--ink-3)">${esc(p.id)}</div></td>
        <td class="mono">${esc(p.cost)}</td>
        <td class="mono">${esc((p.domains || []).slice(0, 4).join(', '))}${(p.domains || []).length > 4 ? '…' : ''}</td>
        <td><span class="status-pill ${p.available ? 'st-ok' : 'st-warn'}">${p.available ? 'Available' : 'Optional'}</span><div style="font-size:11.5px;color:var(--ink-3);margin-top:3px">${esc(p.availability_reason)}</div></td>
      </tr>`).join('')}</tbody>
    </table></div>`;
  } catch (err) { if (rid === activeReqId) showError(err); }
}

/* ---------- LEFT RAIL RENDERING ---------- */
function renderRail() {
  const rail = document.getElementById('rail');
  const h = document.getElementById('stageHeading');
  const s = document.getElementById('stageSub');
  if (state.tab === 'ui') {
    h.textContent = 'ForgeUI ScreenGui Builder';
    s.textContent = 'Browser mockup with static checks. Verify the generated Luau in Studio.';
    rail.innerHTML = `
      <div><h2>ScreenGui Spec</h2><p class="desc">Choose an archetype and style palette. Preview switches live between desktop and mobile viewports.</p></div>
      <div class="field"><label for="selUi">UI Archetype</label>
        <select id="selUi" onchange="state.uiArch=this.value;runUi()">${UI_ARCHS.map(a => `<option value="${a}" ${a===state.uiArch?'selected':''}>${a.replace(/_/g,' ')}</option>`).join('')}</select>
      </div>
      <div class="field"><label>Style Palette</label>${renderStyleSwatches('pickStyle')}</div>
      <div class="actions"><button class="btn btn-primary" onclick="runUi()">Generate &amp; Audit UI</button></div>`;
  } else if (state.tab === 'plan') {
    h.textContent = 'Production plan';
    s.textContent = 'Copy the brief into your connected assistant to start building.';
    rail.innerHTML = `
      <div><h2>Project brief</h2><p class="desc">Describe your meshes, mobs, maps, VFX or UI and how they should work together.</p></div>
      <div class="field"><label for="reqIn">Request</label><textarea id="reqIn" oninput="state.planRequest=this.value;state.edited=true;invalidatePlan()">${esc(state.planRequest)}</textarea></div>
      <div class="field"><label for="device">Target device</label><select id="device" onchange="state.device=this.value;invalidatePlan()">${['mobile','desktop','console'].map(d => `<option value="${d}" ${d===state.device?'selected':''}>${readable(d)}</option>`).join('')}</select></div>
      <div class="field"><label>Art style</label>${renderStyleSwatches('pickStyle')}</div>
      <div class="actions"><button class="btn btn-primary" onclick="runPlan()">Update plan</button>
      <button class="btn btn-secondary" onclick="copyText(this, agentBrief())" id="briefCopy">Copy agent brief</button></div>`;
  } else if (state.tab === 'gameplay') {
    h.textContent = 'Server gameplay';
    s.textContent = 'Generate rate-limited, exploit-checked Luau server modules wired to RemoteEvents.';
    rail.innerHTML = `
      <div><h2>Gameplay System</h2><p class="desc">Check remote validation, DataStore usage and strict Luau.</p></div>
      <div class="field"><label for="selGp">System Archetype</label>
        <select id="selGp" onchange="state.gpArch=this.value;runGameplay()">${GP_ARCHS.map(a => `<option value="${a}" ${a===state.gpArch?'selected':''}>${a.replace(/_/g,' ')}</option>`).join('')}</select>
      </div>
      <div class="actions"><button class="btn btn-primary" onclick="runGameplay()">Generate &amp; Audit Server</button></div>`;
  } else if (state.tab === 'map') {
    h.textContent = 'Map layout';
    s.textContent = 'Verify BFS reachability, 7×9 stud doorway minimums, and landmarks before building.';
    rail.innerHTML = `
      <div><h2>Level Topology</h2><p class="desc">Scaled blueprint in Roblox studs with automatic softlock detection.</p></div>
      <div class="field"><label for="selMap">Map Archetype</label>
        <select id="selMap" onchange="state.mapArch=this.value;runMap()">${MAP_ARCHS.map(a => `<option value="${a}" ${a===state.mapArch?'selected':''}>${a.replace(/_/g,' ')}</option>`).join('')}</select>
      </div>
      <div class="field"><label>Lighting / Style</label>${renderStyleSwatches('pickStyle')}</div>
      <div class="actions"><button class="btn btn-primary" onclick="runMap()">Build &amp; Verify Map</button></div>`;
  } else if (state.tab === 'qa') {
    h.textContent = 'Script checks';
    s.textContent = 'Paste any Roblox UI or server script to catch exploits, pixel-only layouts, and leaks.';
    rail.innerHTML = `
      <div><h2>Script Auditor</h2><p class="desc">Same engine used by GameForgePlugin.luau inside Roblox Studio.</p></div>
      <div class="field"><label for="qaDom">Domain</label>
        <select id="qaDom" onchange="state.qaDomain=this.value;invalidateAudit()"><option value="gameplay_system" ${state.qaDomain==='gameplay_system'?'selected':''}>Gameplay Server Script</option><option value="gui_ui" ${state.qaDomain==='gui_ui'?'selected':''}>GUI / ScreenGui Script</option></select>
      </div>
      <div class="field"><label for="qaSrc">Luau Source</label><textarea id="qaSrc" class="code-in" oninput="state.qaSource=this.value;invalidateAudit()">${esc(state.qaSource)}</textarea></div>
      <div class="actions">
        <button class="btn btn-primary" onclick="runQa()">Audit Script</button>
        <button class="btn btn-secondary btn-sm" onclick="loadQaExample('bad')">Broken Example</button>
        <button class="btn btn-secondary btn-sm" onclick="loadQaExample('good')">Clean Example</button>
      </div>`;
  } else if (state.tab === 'slice') {
    h.textContent = 'Vertical slice';
    s.textContent = 'Builds Map, padded VFX, normalized audio, ForgeUI, server gameplay, .rbxlx place, and run dashboard.';
    rail.innerHTML = `
      <div><h2>Vertical Slice Preset</h2><p class="desc">Assembles a verified Rojo project + double-click .rbxlx place in one pass.</p></div>
      <div class="field"><label for="selSl">Slice Preset</label>
        <select id="selSl" onchange="state.slicePreset=this.value;state.style=SLICES[this.value].style;renderRail();renderSlicePreview()">${Object.keys(SLICES).map(k => `<option value="${k}" ${k===state.slicePreset?'selected':''}>${k.replace(/_/g,' ')}</option>`).join('')}</select>
      </div>
      <div class="field"><label>Style</label>${renderStyleSwatches('pickStyle')}</div>
      <div class="actions"><button class="btn btn-primary" onclick="runSlice()">Build Complete Vertical Slice</button></div>`;
  } else {
    h.textContent = 'Build tools';
    s.textContent = 'Auto-discovered local tools and optional external generative providers.';
    rail.innerHTML = `
      <div><h2>Provider Registry</h2><p class="desc">Game-Forge runs locally with zero API keys and supports pluggable external backends via <code>.game-forge/providers.json</code>.</p></div>
      <div class="actions"><button class="btn btn-primary" onclick="runProviders()">Re-probe Runtime</button></div>`;
  }
}

function loadQaExample(kind) {
  if (kind === 'bad') {
    state.qaDomain = 'gameplay_system';
    state.qaSource = `Remote.OnServerEvent:Connect(function(player, target, dmg)\n    target.Humanoid:TakeDamage(dmg)\nend)\nstore:SetAsync("gold", 500)`;
  } else {
    state.qaDomain = 'gameplay_system';
    state.qaSource = `--!strict\nlocal last: {[Player]: number} = {}\nSprintRemote.OnServerEvent:Connect(function(player: Player, active: unknown)\n    if typeof(active) ~= "boolean" then return end\n    local now = os.clock()\n    if last[player] and now - last[player] < 0.15 then return end\n    last[player] = now\nend)\npcall(function()\n    store:UpdateAsync("k", function(old) return (old or 0) + 1 end)\nend)`;
  }
  renderRail();
  runQa();
}

function invalidatePlan() {
  beginTask('Update the plan to see tasks for this brief.');
  $('briefCopy').disabled = !state.planRequest.trim();
}

function switchTab(tab) {
  ++activeReqId;
  if ($('inspector').classList.contains('open')) closeInspector();
  state.tab = tab;
  $('toolPicker').value = tab;
  $('library').hidden = tab !== 'assets';
  $('setup').hidden = tab !== 'setup';
  $('tools').hidden = ['setup', 'assets'].includes(tab);
  $('viewCode').hidden = ['plan','providers'].includes(tab);
  window.scrollTo(0,0);
  history.replaceState(null, '', '#' + tab);
  document.querySelectorAll('.tab').forEach(b => b.setAttribute('aria-current', b.dataset.tab === tab ? 'page' : 'false'));
  if (tab === 'assets') return loadAssets();
  if (tab === 'setup') return setupAgent();
  setViewMode('visual');
  renderRail();
  if (tab === 'ui') runUi();
  else if (tab === 'plan') runPlan();
  else if (tab === 'gameplay') runGameplay();
  else if (tab === 'map') runMap();
  else if (tab === 'qa') runQa();
  else if (tab === 'slice') renderSlicePreview();
  else runProviders();
}

const tabButtons = Array.from(document.querySelectorAll('.tab'));
$('toolPicker').onchange = e => switchTab(e.target.value);
tabButtons.forEach((b, idx) => {
  $('toolPicker').add(new Option(b.textContent, b.dataset.tab));
  b.addEventListener('click', () => switchTab(b.dataset.tab));
  b.addEventListener('keydown', (ev) => {
    if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
      ev.preventDefault();
      const next = tabButtons[(idx + (ev.key === 'ArrowRight' ? 1 : -1) + tabButtons.length) % tabButtons.length];
      next.focus();
      switchTab(next.dataset.tab);
    }
  });
});


api('/health').then(() => {
  document.getElementById('connText').textContent = 'Bridge online';
}).catch(() => {
  document.getElementById('connDot').classList.add('err');
  document.getElementById('connText').textContent = 'Offline';
});
function openSection() {
  switchTab(tabButtons.find(b => '#' + b.dataset.tab === location.hash)?.dataset.tab || 'assets');
}
window.addEventListener('hashchange', openSection);
openSection();
