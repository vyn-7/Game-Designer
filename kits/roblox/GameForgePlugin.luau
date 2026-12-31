--!strict
-- Game-Forge Dockable Studio Production Plugin (Toolbar + ForgeUI / Systems / Audit Panel).
-- Drop into your Roblox Studio Plugins folder and run `uv run python gds.py produce workbench`
-- (or `gds.py studio-bridge`) for 1-click vertical slices, ForgeUI ScreenGuis, server-authoritative
-- Luau systems, R15 navigable map blockouts, live script quality audits, biomes, lighting & 3D assets.

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")

if not plugin then
	return
end

local BRIDGE_URL = "http://127.0.0.1:43777"

local toolbar = plugin:CreateToolbar("Game-Forge")
local panelBtn = toolbar:CreateButton("StudioPanel", "Toggle Game-Forge Production Panel", "")
local moodBtn = toolbar:CreateButton("CycleMood", "Cycle Game-Forge LightingRig Mood", "")
local tagBtn = toolbar:CreateButton("TagInteract", "Tag Forge Socket_Interact Models", "")
local auditBtn = toolbar:CreateButton("QuickAudit", "Run Scene & Live Script Quality Audit", "")

local MOODS = {
	"TwilightShrine",
	"DesertMirage",
	"GoldenMeadow",
	"NeonDistrict",
	"DuskCoast",
	"KingdomSunlit",
	"JadeMist",
	"HorrorInterior",
}
local BIOMES = {
	"SakuraShrineIsland",
	"AlpineForestTrail",
	"DesertOasisCanyon",
	"MedievalLakesideDock",
}
local VERTICAL_SLICES = {
	{ id = "horror_stalker_encounter", label = "Horror Stalker Slice" },
	{ id = "rpg_shop_hub", label = "RPG Shop Hub Slice" },
	{ id = "tactical_arena_slice", label = "Tactical Arena Slice" },
	{ id = "dungeon_boss_slice", label = "Dungeon Boss Slice" },
}
local UI_ARCHETYPES = {
	"horror_survival",
	"hud_status",
	"hotbar",
	"inventory_grid",
	"shop_modal",
	"dialogue_panel",
}
local GAMEPLAY_ARCHETYPES = {
	"sprint_stamina_flashlight",
	"horror_stalker_ai",
	"shop_economy",
	"inventory_service",
	"combat_melee_ranged",
	"round_wave_loop",
}
local MAP_ARCHETYPES = {
	"horror_hospital_wing",
	"three_lane_arena",
	"boss_chamber",
	"hub_village",
}
local FEATURED_ASSETS = {
	"sakura_blossom_tree",
	"alpine_pine_tree",
	"desert_sandstone_arch",
	"cozy_wooden_cabin",
	"abyss_demon_boss",
	"paladin_knight_npc",
	"animated_treasure_chest",
}

local moodIndex = 0

local function ensureFolder(parent: Instance, folderName: string): Folder
	local existing = parent:FindFirstChild(folderName)
	if existing and existing:IsA("Folder") then
		return existing
	end
	local folder = Instance.new("Folder")
	folder.Name = folderName
	folder.Parent = parent
	return folder
end

local function upsertScript(parent: Instance, className: string, scriptName: string, source: string)
	local existing = parent:FindFirstChild(scriptName)
	if existing then
		existing:Destroy()
	end
	local inst = Instance.new(className)
	inst.Name = scriptName
	(inst :: any).Source = source
	inst.Parent = parent
end

local function ensureRemotes(remoteNames: { string })
	local folder = ensureFolder(ReplicatedStorage, "GameForgeRemotes")
	for _, rName in remoteNames do
		if not folder:FindFirstChild(rName) then
			local re = Instance.new("RemoteEvent")
			re.Name = rName
			re.Parent = folder
		end
	end
end

local function postBridge(endpoint: string, payload: { [string]: any }): (boolean, any)
	local ok, raw = pcall(function()
		return HttpService:PostAsync(
			`{BRIDGE_URL}{endpoint}`,
			HttpService:JSONEncode(payload),
			Enum.HttpContentType.ApplicationJson
		)
	end)
	if not ok then
		return false, tostring(raw)
	end
	local okDec, parsed = pcall(function()
		return HttpService:JSONDecode(raw)
	end)
	if not okDec then
		return false, "Invalid JSON from local Game-Forge bridge"
	end
	return true, parsed
end

local function requireKit(modName: string): any
	local kit = ReplicatedStorage:FindFirstChild("ForgeKit")
	local mod = if kit then kit:FindFirstChild(modName) else nil
	if not mod or not mod:IsA("ModuleScript") then
		warn(`[Game-Forge] Missing ReplicatedStorage.ForgeKit.{modName}`)
		return nil
	end
	local ok, loaded = pcall(require, mod)
	if not ok then
		warn(`[Game-Forge] Failed to require {modName}:`, loaded)
		return nil
	end
	return loaded
end

local function applyMood(mood: string)
	local LightingRig = requireKit("LightingRig")
	if LightingRig then
		LightingRig.Apply(mood)
		print(`[Game-Forge] Applied LightingRig mood: {mood}`)
	end
end

local function applyBiome(biome: string)
	local TerrainRig = requireKit("TerrainRig")
	if TerrainRig then
		TerrainRig.Apply(biome)
		print(`[Game-Forge] Generated Smooth Terrain biome: {biome}`)
	end
end

local function runSceneAndScriptAudit(): string
	local hasAtmo = Lighting:FindFirstChildOfClass("Atmosphere") ~= nil
	local plasticCount = 0
	local unanchored = 0
	local totalParts = 0
	for _, inst in workspace:GetDescendants() do
		if inst:IsA("BasePart") and inst.Transparency < 0.95 then
			totalParts += 1
			if inst.Material == Enum.Material.Plastic or inst.Material == Enum.Material.SmoothPlastic then
				plasticCount += 1
			end
			if not inst.Anchored and not inst:FindFirstAncestorOfClass("Humanoid") then
				unanchored += 1
			end
		end
	end

	-- Also evaluate live Server/Client scripts through local Game-Forge quality gate if bridge is running
	local auditedScripts = 0
	local scriptErrors = 0
	local sps = StarterPlayer:FindFirstChild("StarterPlayerScripts")
	local targets: { { inst: Instance, domain: string } } = {}
	for _, s in ServerScriptService:GetDescendants() do
		if s:IsA("Script") or s:IsA("ModuleScript") then
			table.insert(targets, { inst = s, domain = "gameplay_system" })
		end
	end
	if sps then
		for _, s in sps:GetDescendants() do
			if s:IsA("LocalScript") or s:IsA("ModuleScript") then
				table.insert(targets, { inst = s, domain = "gui_ui" })
			end
		end
	end
	for _, item in targets do
		local ok, res = postBridge("/api/evaluate", {
			domain = item.domain,
			filename = item.inst.Name,
			source = (item.inst :: any).Source,
		})
		if ok and typeof(res) == "table" and res.ok then
			auditedScripts += 1
			local errs = tonumber(res.error_count) or 0
			scriptErrors += errs
			if errs > 0 then
				warn(`[Game-Forge QA] {item.inst:GetFullName()} ({item.domain}) score={res.score} errors={errs}`)
			end
		else
			break
		end
	end

	local summary = `Atmo={hasAtmo} Plastic={plasticCount}/{totalParts} Unanchored={unanchored} ScriptsAudited={auditedScripts} ScriptErrors={scriptErrors}`
	print(`[Game-Forge Audit] {summary}`)
	return summary
end

-- Build Dockable Studio Production Widget Panel
local widgetInfo = DockWidgetPluginGuiInfo.new(Enum.InitialDockState.Right, false, false, 300, 560, 240, 340)
local widget = plugin:CreateDockWidgetPluginGui("GameForgeStudioPanel", widgetInfo)
widget.Title = "Game-Forge Production"

local scroll = Instance.new("ScrollingFrame")
scroll.Size = UDim2.fromScale(1, 1)
scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
scroll.CanvasSize = UDim2.new(0, 0, 0, 0)
scroll.BackgroundColor3 = Color3.fromRGB(20, 24, 33)
scroll.BorderSizePixel = 0
scroll.ScrollBarThickness = 6
scroll.Parent = widget

local pad = Instance.new("UIPadding")
pad.PaddingLeft = UDim.new(0, 10)
pad.PaddingRight = UDim.new(0, 10)
pad.PaddingTop = UDim.new(0, 10)
pad.PaddingBottom = UDim.new(0, 14)
pad.Parent = scroll

local layout = Instance.new("UIListLayout")
layout.Padding = UDim.new(0, 6)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = scroll

local statusLabel = Instance.new("TextLabel")
statusLabel.Size = UDim2.new(1, 0, 0, 44)
statusLabel.BackgroundColor3 = Color3.fromRGB(30, 36, 48)
statusLabel.TextColor3 = Color3.fromRGB(232, 240, 252)
statusLabel.Font = Enum.Font.GothamMedium
statusLabel.TextSize = 12
statusLabel.TextWrapped = true
statusLabel.Text = "Ready. Start local workbench (`gds.py produce workbench`) for 1-click UI, Server Systems, Maps & Live QA."
local stCorner = Instance.new("UICorner")
stCorner.CornerRadius = UDim.new(0, 6)
stCorner.Parent = statusLabel
statusLabel.Parent = scroll

local function addHeading(text: string)
	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.new(1, 0, 0, 24)
	lbl.BackgroundTransparency = 1
	lbl.TextColor3 = Color3.fromRGB(148, 178, 214)
	lbl.Font = Enum.Font.GothamBold
	lbl.TextSize = 11
	lbl.TextXAlignment = Enum.TextXAlignment.Left
	lbl.Text = text
	lbl.Parent = scroll
end

local function addButton(label: string, accent: Color3, onClick: () -> ())
	local btn = Instance.new("TextButton")
	btn.Size = UDim2.new(1, 0, 0, 32)
	btn.BackgroundColor3 = accent
	btn.TextColor3 = Color3.fromRGB(246, 249, 255)
	btn.Font = Enum.Font.GothamMedium
	btn.TextSize = 12
	btn.Text = label
	btn.AutoButtonColor = true
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 6)
	corner.Parent = btn
	btn.Activated:Connect(onClick)
	btn.Parent = scroll
end

addHeading("LIVE QUALITY GATE AUDIT")
addButton("Audit Scene + All Live Scripts", Color3.fromRGB(168, 76, 42), function()
	statusLabel.Text = runSceneAndScriptAudit()
end)

addHeading("1-CLICK PLAYABLE VERTICAL SLICES")
for _, sl in VERTICAL_SLICES do
	addButton(`Install {sl.label}`, Color3.fromRGB(37, 99, 235), function()
		statusLabel.Text = `Building {sl.label} via Game-Forge...`
		local ok, res = postBridge("/api/vertical-slice", { preset = sl.id })
		if ok and typeof(res) == "table" and res.ok then
			if typeof(res.remotes) == "table" then
				ensureRemotes(res.remotes)
			end
			local srvFolder = ensureFolder(ServerScriptService, "ForgeSystems")
			if typeof(res.server_scripts) == "table" then
				for _, sc in res.server_scripts do
					upsertScript(srvFolder, "Script", sc.name, sc.source)
				end
			end
			local sps = StarterPlayer:WaitForChild("StarterPlayerScripts")
			local uiFolder = ensureFolder(sps, "ForgeUI")
			if typeof(res.client_scripts) == "table" then
				for _, sc in res.client_scripts do
					upsertScript(uiFolder, "ModuleScript", sc.name, sc.source)
				end
			end
			ChangeHistoryService:SetWaypoint(`Game-Forge Vertical Slice {sl.id}`)
			statusLabel.Text = `Installed {sl.label}! Press Play or open {BRIDGE_URL}{res.dashboard_url}`
		else
			statusLabel.Text = "Start local workbench first: uv run python gds.py produce workbench"
			warn("[Game-Forge Bridge]", res)
		end
	end)
end

addHeading("FORGEUI RESPONSIVE SCREENGUI MODULES")
for _, arch in UI_ARCHETYPES do
	addButton(`Mount UI: {arch}`, Color3.fromRGB(28, 114, 108), function()
		statusLabel.Text = `Generating verified UI: {arch}...`
		local ok, res = postBridge("/api/construct-ui", { archetype = arch })
		if ok and typeof(res) == "table" and res.ok then
			local sps = StarterPlayer:WaitForChild("StarterPlayerScripts")
			local uiFolder = ensureFolder(sps, "ForgeUI")
			upsertScript(uiFolder, "ModuleScript", tostring(res.module_name), tostring(res.source))
			ChangeHistoryService:SetWaypoint(`Game-Forge UI {arch}`)
			statusLabel.Text = `Mounted ForgeUI/{res.module_name} (score {res.evaluation.score}/100)`
		else
			statusLabel.Text = "Start local workbench first: uv run python gds.py produce workbench"
			warn("[Game-Forge Bridge]", res)
		end
	end)
end

addHeading("SERVER-AUTHORITATIVE GAMEPLAY SYSTEMS")
for _, arch in GAMEPLAY_ARCHETYPES do
	addButton(`Mount Server: {arch}`, Color3.fromRGB(78, 62, 134), function()
		statusLabel.Text = `Generating server system: {arch}...`
		local ok, res = postBridge("/api/construct-gameplay", { archetype = arch })
		if ok and typeof(res) == "table" and res.ok then
			if typeof(res.bound_remotes) == "table" then
				ensureRemotes(res.bound_remotes)
			end
			local srvFolder = ensureFolder(ServerScriptService, "ForgeSystems")
			upsertScript(srvFolder, "Script", tostring(res.script_name), tostring(res.source))
			ChangeHistoryService:SetWaypoint(`Game-Forge Server {arch}`)
			statusLabel.Text = `Mounted Server/{res.script_name} (score {res.evaluation.score}/100)`
		else
			statusLabel.Text = "Start local workbench first: uv run python gds.py produce workbench"
			warn("[Game-Forge Bridge]", res)
		end
	end)
end

addHeading("R15 NAVIGABLE MAP BLOCKOUTS")
for _, arch in MAP_ARCHETYPES do
	addButton(`Mount Map: {arch}`, Color3.fromRGB(52, 92, 128), function()
		statusLabel.Text = `Building verified R15 map: {arch}...`
		local ok, res = postBridge("/api/construct-map", { archetype = arch })
		if ok and typeof(res) == "table" and res.ok then
			local mapFolder = ensureFolder(ReplicatedStorage, "ForgeMaps")
			upsertScript(mapFolder, "ModuleScript", tostring(res.module_name), tostring(res.luau_source))
			ChangeHistoryService:SetWaypoint(`Game-Forge Map {arch}`)
			statusLabel.Text = `Mounted ForgeMaps/{res.module_name} (reachable {res.navigability.rooms_reachable}/{res.navigability.rooms_total})`
		else
			statusLabel.Text = "Start local workbench first: uv run python gds.py produce workbench"
			warn("[Game-Forge Bridge]", res)
		end
	end)
end

addHeading("SMOOTH TERRAIN BIOMES & LIGHTING")
for _, b in BIOMES do
	addButton(`Build Biome: {b}`, Color3.fromRGB(34, 108, 86), function()
		applyBiome(b)
		statusLabel.Text = `Generated smooth terrain: {b}`
	end)
end
for _, m in { "TwilightShrine", "DesertMirage", "GoldenMeadow", "NeonDistrict", "HorrorInterior" } do
	addButton(`Lighting: {m}`, Color3.fromRGB(58, 76, 118), function()
		applyMood(m)
		statusLabel.Text = `Applied lighting: {m}`
	end)
end

addHeading("3D ASSET BRIDGE EXPORTER")
for _, pid in FEATURED_ASSETS do
	addButton(`Export {pid}`, Color3.fromRGB(64, 62, 78), function()
		statusLabel.Text = `Exporting {pid} via local Game-Forge bridge...`
		local ok, res = postBridge("/export", { preset = pid })
		if ok and typeof(res) == "table" and res.ok then
			statusLabel.Text = `Exported {pid}! Import .glb via Avatar -> Import 3D.`
		else
			statusLabel.Text = "Start local workbench first: uv run python gds.py produce workbench"
			warn("[Game-Forge Bridge]", res)
		end
	end)
end

panelBtn.Click:Connect(function()
	widget.Enabled = not widget.Enabled
end)

moodBtn.Click:Connect(function()
	moodIndex = (moodIndex % #MOODS) + 1
	local mood = MOODS[moodIndex]
	applyMood(mood)
	statusLabel.Text = `Lighting: {mood}`
end)

tagBtn.Click:Connect(function()
	local tagged = 0
	for _, inst in workspace:GetDescendants() do
		if inst:IsA("Attachment") and inst.Name == "Socket_Interact" then
			local model = inst:FindFirstAncestorOfClass("Model") or inst.Parent
			if model and not CollectionService:HasTag(model, "ForgeInteractable") then
				CollectionService:AddTag(model, "ForgeInteractable")
				tagged += 1
			end
		end
	end
	statusLabel.Text = `Tagged {tagged} interactable model(s).`
end)

auditBtn.Click:Connect(function()
	statusLabel.Text = runSceneAndScriptAudit()
end)
