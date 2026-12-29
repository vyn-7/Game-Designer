--!strict
-- Run via Roblox Studio MCP `execute_luau` (datamodel_type = "Edit" or "Client")
-- to dump live visual, lighting, material, VFX, and camera-bookmark JSON telemetry.
-- Feed the JSON output into `uv run python gds.py audit-roblox --studio-dump dump.json`
-- and capture each returned `camera_shots` bookmark via `screen_capture`.

local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local MaterialService = game:GetService("MaterialService")

local function readLightingStyle(): string
	local ok, val = pcall(function()
		return tostring((Lighting :: any).LightingStyle)
	end)
	if ok and val then
		return val
	end
	local ok2, val2 = pcall(function()
		return tostring((Lighting :: any).Technology)
	end)
	return if ok2 and val2 then val2 else "Unknown"
end

local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
local bloom = Lighting:FindFirstChildOfClass("BloomEffect")
local colorCorrection = Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
local sunRays = Lighting:FindFirstChildOfClass("SunRaysEffect")

local materialVariants: { string } = {}
for _, child in MaterialService:GetChildren() do
	if child:IsA("MaterialVariant") then
		table.insert(materialVariants, child.Name)
	end
end

local stats = {
	total_parts = 0,
	mesh_parts = 0,
	surface_appearances = 0,
	raw_plastic_parts = 0,
	material_variant_parts = 0,
	unanchored_static_suspects = 0,
	particle_emitters = 0,
	default_sparkle_emitters = 0,
	flipbook_emitters = 0,
	beams = 0,
	trails = 0,
	shadow_lights = 0,
}

local sampleRawPlastic: { string } = {}
local sampleDefaultVfx: { string } = {}
local heroBounds: { { name: string, center: { number }, size: { number } } } = {}

for _, desc in workspace:GetDescendants() do
	if desc:IsA("BasePart") and not desc:IsA("Terrain") then
		stats.total_parts += 1
		if desc:IsA("MeshPart") then
			stats.mesh_parts += 1
			if desc:FindFirstChildOfClass("SurfaceAppearance") then
				stats.surface_appearances += 1
			end
		end
		if desc.MaterialVariant ~= "" then
			stats.material_variant_parts += 1
		elseif (desc.Material == Enum.Material.Plastic or desc.Material == Enum.Material.SmoothPlastic)
			and desc.Transparency < 0.95
			and not desc:IsA("MeshPart")
		then
			stats.raw_plastic_parts += 1
			if #sampleRawPlastic < 12 then
				table.insert(sampleRawPlastic, desc:GetFullName())
			end
		end
	elseif desc:IsA("ParticleEmitter") then
		stats.particle_emitters += 1
		local tex = desc.Texture
		if tex == "" or string.find(tex, "sparkles", 1, true) then
			stats.default_sparkle_emitters += 1
			if #sampleDefaultVfx < 10 then
				table.insert(sampleDefaultVfx, desc:GetFullName())
			end
		end
		if desc.FlipbookLayout ~= Enum.ParticleFlipbookLayout.None then
			stats.flipbook_emitters += 1
		end
	elseif desc:IsA("Beam") then
		stats.beams += 1
	elseif desc:IsA("Trail") then
		stats.trails += 1
	elseif desc:IsA("Light") and desc.Shadows then
		stats.shadow_lights += 1
	elseif desc:IsA("Model") and desc.Parent == workspace and #heroBounds < 8 then
		local cf, sz = desc:GetBoundingBox()
		if sz.Magnitude > 2 then
			table.insert(heroBounds, {
				name = desc.Name,
				center = { cf.Position.X, cf.Position.Y, cf.Position.Z },
				size = { sz.X, sz.Y, sz.Z },
			})
		end
	end
end

-- Suggest multi-angle screen_capture camera shots (overview + close oblique per hero model)
local cameraShots: { { label: string, position: { number }, look_at: { number } } } = {}
for _, hero in heroBounds do
	local cx, cy, cz = hero.center[1], hero.center[2], hero.center[3]
	local radius = math.max(hero.size[1], hero.size[2], hero.size[3]) * 1.45
	table.insert(cameraShots, {
		label = `oblique_{hero.name}`,
		position = { cx + radius * 0.85, cy + radius * 0.45, cz + radius * 0.85 },
		look_at = { cx, cy, cz },
	})
end

local report = {
	lighting = {
		style = readLightingStyle(),
		clock_time = Lighting.ClockTime,
		brightness = Lighting.Brightness,
		global_shadows = Lighting.GlobalShadows,
		env_diffuse = Lighting.EnvironmentDiffuseScale,
		env_specular = Lighting.EnvironmentSpecularScale,
		has_atmosphere = atmosphere ~= nil,
		has_bloom = bloom ~= nil,
		has_color_correction = colorCorrection ~= nil,
		has_sun_rays = sunRays ~= nil,
	},
	material_variants = materialVariants,
	stats = stats,
	sample_raw_plastic_parts = sampleRawPlastic,
	sample_default_vfx = sampleDefaultVfx,
	camera_shots = cameraShots,
}

return HttpService:JSONEncode(report)
