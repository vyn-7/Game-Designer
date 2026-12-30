--!strict
-- Game-Forge Dockable Studio Plugin (Toolbar + Panel Widget).
-- Drop into your Roblox Studio Plugins folder for 1-click Smooth Biome Terrain,
-- Lighting Moods, Socket_Interact tagging, Craft Audits, and Local Asset Bridge export.

local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

if not plugin then
	return
end

local BRIDGE_URL = "http://127.0.0.1:43777"

local toolbar = plugin:CreateToolbar("Game-Forge")
local panelBtn = toolbar:CreateButton("StudioPanel", "Toggle Game-Forge Studio Panel", "")
local moodBtn = toolbar:CreateButton("CycleMood", "Cycle Game-Forge LightingRig Mood", "")
local tagBtn = toolbar:CreateButton("TagInteract", "Tag Forge Socket_Interact Models", "")
local auditBtn = toolbar:CreateButton("QuickAudit", "Check Lighting & Material Craft", "")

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
local FEATURED_ASSETS = {
	"sakura_blossom_tree",
	"alpine_pine_tree",
	"broadleaf_oak_tree",
	"saguaro_desert_cactus",
	"desert_sandstone_arch",
	"desert_oasis_spring",
	"cozy_wooden_cabin",
	"stone_arch_bridge",
	"abyss_demon_boss",
	"paladin_knight_npc",
	"crystal_golem_monster",
	"animated_treasure_chest",
}

local moodIndex = 0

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

local function runAudit(): string
	local hasAtmo = Lighting:FindFirstChildOfClass("Atmosphere") ~= nil
	local plasticCount = 0
	local totalParts = 0
	for _, inst in workspace:GetDescendants() do
		if inst:IsA("BasePart") and inst.Transparency < 0.95 then
			totalParts += 1
			if inst.Material == Enum.Material.Plastic or inst.Material == Enum.Material.SmoothPlastic then
				plasticCount += 1
			end
		end
	end
	local summary = `Atmosphere={hasAtmo} Shadows={Lighting.GlobalShadows} Parts={totalParts} Plastic={plasticCount}`
	print(`[Game-Forge Audit] {summary}`)
	return summary
end

-- Build Dockable Studio Widget Panel
local widgetInfo = DockWidgetPluginGuiInfo.new(Enum.InitialDockState.Right, false, false, 280, 480, 220, 320)
local widget = plugin:CreateDockWidgetPluginGui("GameForgeStudioPanel", widgetInfo)
widget.Title = "Game-Forge Studio"

local scroll = Instance.new("ScrollingFrame")
scroll.Size = UDim2.fromScale(1, 1)
scroll.CanvasSize = UDim2.new(0, 0, 0, 920)
scroll.BackgroundColor3 = Color3.fromRGB(28, 30, 36)
scroll.BorderSizePixel = 0
scroll.ScrollBarThickness = 6
scroll.Parent = widget

local pad = Instance.new("UIPadding")
pad.PaddingLeft = UDim.new(0, 10)
pad.PaddingRight = UDim.new(0, 10)
pad.PaddingTop = UDim.new(0, 10)
pad.Parent = scroll

local layout = Instance.new("UIListLayout")
layout.Padding = UDim.new(0, 6)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = scroll

local statusLabel = Instance.new("TextLabel")
statusLabel.Size = UDim2.new(1, 0, 0, 36)
statusLabel.BackgroundColor3 = Color3.fromRGB(38, 42, 52)
statusLabel.TextColor3 = Color3.fromRGB(220, 232, 245)
statusLabel.Font = Enum.Font.GothamMedium
statusLabel.TextSize = 12
statusLabel.TextWrapped = true
statusLabel.Text = "Ready. Click a Biome, Lighting Mood, or Asset export below."
statusLabel.Parent = scroll

local function addHeading(text: string)
	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.new(1, 0, 0, 24)
	lbl.BackgroundTransparency = 1
	lbl.TextColor3 = Color3.fromRGB(160, 185, 210)
	lbl.Font = Enum.Font.GothamBold
	lbl.TextSize = 12
	lbl.TextXAlignment = Enum.TextXAlignment.Left
	lbl.Text = text
	lbl.Parent = scroll
end

local function addButton(label: string, accent: Color3, onClick: () -> ())
	local btn = Instance.new("TextButton")
	btn.Size = UDim2.new(1, 0, 0, 30)
	btn.BackgroundColor3 = accent
	btn.TextColor3 = Color3.fromRGB(245, 248, 252)
	btn.Font = Enum.Font.GothamMedium
	btn.TextSize = 12
	btn.Text = label
	btn.AutoButtonColor = true
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 6)
	corner.Parent = btn
	btn.MouseButton1Click:Connect(onClick)
	btn.Parent = scroll
end

addHeading("SMOOTH TERRAIN BIOMES (1-CLICK)")
for _, b in BIOMES do
	addButton(`Build {b}`, Color3.fromRGB(34, 118, 96), function()
		applyBiome(b)
		statusLabel.Text = `Generated smooth terrain: {b}`
	end)
end

addHeading("LIGHTING MOODS")
for _, m in { "TwilightShrine", "DesertMirage", "GoldenMeadow", "NeonDistrict", "HorrorInterior" } do
	addButton(`Lighting: {m}`, Color3.fromRGB(58, 76, 118), function()
		applyMood(m)
		statusLabel.Text = `Applied lighting: {m}`
	end)
end

addHeading("LOCAL BRIDGE ASSET EXPORTER (gds.py studio-bridge)")
for _, pid in FEATURED_ASSETS do
	addButton(`Export {pid}`, Color3.fromRGB(68, 62, 82), function()
		statusLabel.Text = `Exporting {pid} via local Game-Forge bridge...`
		local ok, raw = pcall(function()
			return HttpService:PostAsync(
				`{BRIDGE_URL}/export`,
				HttpService:JSONEncode({ preset = pid }),
				Enum.HttpContentType.ApplicationJson
			)
		end)
		if ok then
			statusLabel.Text = `Exported {pid}! Import .glb via Avatar -> Import 3D.`
			print(`[Game-Forge Bridge] {raw}`)
		else
			statusLabel.Text = "Start local bridge first: uv run python gds.py studio-bridge"
			warn("[Game-Forge Bridge]", raw)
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
	print(`[Game-Forge] Tagged {tagged} interactable model(s) with ForgeInteractable.`)
end)

auditBtn.Click:Connect(function()
	statusLabel.Text = runAudit()
end)
