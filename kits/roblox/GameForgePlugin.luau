--!strict
-- Drop-in Roblox Studio Toolbar Plugin for Game-Forge.
-- Copy into your local Roblox Studio Plugins folder to cycle LightingRig moods,
-- auto-tag Socket_Interact models for InteractKit, and audit scene craft live.

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

if not plugin then
	return
end

local toolbar = plugin:CreateToolbar("Game-Forge")
local moodBtn = toolbar:CreateButton("CycleMood", "Cycle Game-Forge LightingRig Mood", "")
local tagBtn = toolbar:CreateButton("TagInteract", "Tag Forge Socket_Interact Models", "")
local auditBtn = toolbar:CreateButton("QuickAudit", "Check Lighting & Material Craft", "")

local MOODS = {
	"TwilightShrine",
	"NeonDistrict",
	"DuskCoast",
	"KingdomSunlit",
	"JadeMist",
	"HorrorInterior",
	"SunlitStylized",
	"OrbitalStation",
}
local moodIndex = 0

moodBtn.Click:Connect(function()
	local kit = ReplicatedStorage:FindFirstChild("ForgeKit")
	local rigMod = if kit then kit:FindFirstChild("LightingRig") else nil
	if not rigMod or not rigMod:IsA("ModuleScript") then
		warn("[Game-Forge] Missing ReplicatedStorage.ForgeKit.LightingRig")
		return
	end
	local ok, LightingRig = pcall(require, rigMod)
	if not ok then
		warn("[Game-Forge] Failed to require LightingRig:", LightingRig)
		return
	end
	moodIndex = (moodIndex % #MOODS) + 1
	local mood = MOODS[moodIndex]
	LightingRig.Apply(mood)
	print(`[Game-Forge] Applied LightingRig mood: {mood}`)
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
	print(`[Game-Forge] Tagged {tagged} interactable model(s) with ForgeInteractable.`)
end)

auditBtn.Click:Connect(function()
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
	print(
		`[Game-Forge Audit] Atmosphere={hasAtmo} GlobalShadows={Lighting.GlobalShadows} VisibleParts={totalParts} RawPlastic={plasticCount}`
	)
end)
