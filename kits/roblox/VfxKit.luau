--!strict
-- Studio-grade client Roblox VFX spawner across 8 visual palettes (Fire, Arcane, Frost,
-- Void, Gold, Poison, Sakura, Cyber). Combines volumetric MeshParts, cubic Bezier Beams,
-- Trails, mip-padded Grid4x4 Flipbook ParticleEmitters, dark-smoke-behind-additive-core
-- ZOffset layering, rotating magic rune circles, anime impact bursts, and aura pillars.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

export type VfxAssets = {
	FireBurstFlipbook: string,
	SmokePlumeFlipbook: string,
	ImpactBurstFlipbook: string,
	LightningFlipbook: string?,
	AnimeImpactFlipbook: string?,
	PetalEmberFlipbook: string?,
	SlashCrescent: string,
	FlameScrollTile: string,
	ShockwaveRing: string,
	SoftSpark: string,
	MagicRuneCircle: string?,
	CausticEnergyTile: string?,
}

export type Palette = {
	Core: Color3,
	Mid: Color3,
	Edge: Color3,
	Smoke: Color3,
	Light: Color3,
}

local VfxKit = {}

VfxKit.Palettes = table.freeze({
	Fire = {
		Core = Color3.fromRGB(255, 248, 210),
		Mid = Color3.fromRGB(255, 118, 20),
		Edge = Color3.fromRGB(162, 24, 10),
		Smoke = Color3.fromRGB(48, 44, 52),
		Light = Color3.fromRGB(255, 148, 56),
	},
	Arcane = {
		Core = Color3.fromRGB(238, 246, 255),
		Mid = Color3.fromRGB(164, 70, 255),
		Edge = Color3.fromRGB(64, 20, 134),
		Smoke = Color3.fromRGB(36, 30, 56),
		Light = Color3.fromRGB(182, 98, 255),
	},
	Frost = {
		Core = Color3.fromRGB(244, 252, 255),
		Mid = Color3.fromRGB(92, 210, 255),
		Edge = Color3.fromRGB(26, 92, 168),
		Smoke = Color3.fromRGB(58, 76, 96),
		Light = Color3.fromRGB(122, 220, 255),
	},
	Void = {
		Core = Color3.fromRGB(246, 212, 255),
		Mid = Color3.fromRGB(146, 34, 242),
		Edge = Color3.fromRGB(24, 8, 44),
		Smoke = Color3.fromRGB(18, 12, 28),
		Light = Color3.fromRGB(162, 62, 255),
	},
	Gold = {
		Core = Color3.fromRGB(255, 252, 228),
		Mid = Color3.fromRGB(255, 198, 42),
		Edge = Color3.fromRGB(148, 86, 16),
		Smoke = Color3.fromRGB(66, 56, 42),
		Light = Color3.fromRGB(255, 216, 96),
	},
	Poison = {
		Core = Color3.fromRGB(238, 255, 192),
		Mid = Color3.fromRGB(128, 238, 46),
		Edge = Color3.fromRGB(24, 84, 34),
		Smoke = Color3.fromRGB(32, 46, 34),
		Light = Color3.fromRGB(144, 242, 72),
	},
	Sakura = {
		Core = Color3.fromRGB(255, 238, 246),
		Mid = Color3.fromRGB(255, 116, 178),
		Edge = Color3.fromRGB(156, 30, 82),
		Smoke = Color3.fromRGB(64, 42, 56),
		Light = Color3.fromRGB(255, 148, 196),
	},
	Cyber = {
		Core = Color3.fromRGB(240, 252, 255),
		Mid = Color3.fromRGB(46, 224, 255),
		Edge = Color3.fromRGB(204, 24, 158),
		Smoke = Color3.fromRGB(28, 34, 52),
		Light = Color3.fromRGB(82, 230, 255),
	},
	Jade = {
		Core = Color3.fromRGB(226, 255, 244),
		Mid = Color3.fromRGB(48, 228, 168),
		Edge = Color3.fromRGB(14, 96, 74),
		Smoke = Color3.fromRGB(24, 52, 46),
		Light = Color3.fromRGB(78, 242, 186),
	},
	Crimson = {
		Core = Color3.fromRGB(255, 222, 214),
		Mid = Color3.fromRGB(242, 34, 62),
		Edge = Color3.fromRGB(118, 10, 24),
		Smoke = Color3.fromRGB(46, 22, 28),
		Light = Color3.fromRGB(255, 68, 86),
	},
})

local defaultPaletteName = "Fire"

local configuredAssets: VfxAssets = {
	FireBurstFlipbook = "",
	SmokePlumeFlipbook = "",
	ImpactBurstFlipbook = "",
	LightningFlipbook = "",
	AnimeImpactFlipbook = "",
	PetalEmberFlipbook = "",
	SlashCrescent = "",
	FlameScrollTile = "",
	ShockwaveRing = "",
	SoftSpark = "",
	MagicRuneCircle = "",
	CausticEnergyTile = "",
}

local function resolvePalette(paletteName: string?): Palette
	local key = paletteName or defaultPaletteName
	local direct = (VfxKit.Palettes :: { [string]: Palette })[key]
	if direct then
		return direct
	end
	local lower = string.lower(key)
	for name, pal in VfxKit.Palettes :: { [string]: Palette } do
		if string.lower(name) == lower then
			return pal
		end
	end
	return VfxKit.Palettes.Fire
end

function VfxKit.SetDefaultPalette(paletteName: string)
	defaultPaletteName = paletteName
end

function VfxKit.Configure(assets: VfxAssets)
	configuredAssets = table.clone(assets)
end

local function setTex(inst: Instance, assetId: string?)
	if not assetId or assetId == "" then
		return
	end
	local ok = pcall(function()
		(inst :: any).TextureContent = Content.fromUri(assetId)
	end)
	if not ok then
		(inst :: any).Texture = assetId
	end
end

local function makeAnchor(cframe: CFrame, name: string): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = cframe
	return p
end

local function makeFlipbookEmitter(
	textureId: string?,
	colorSeq: ColorSequence,
	sizeSeq: NumberSequence,
	lifetime: NumberRange,
	lightEmission: number,
	zOffset: number,
	mode: Enum.ParticleFlipbookMode
): ParticleEmitter
	local em = Instance.new("ParticleEmitter")
	em.Enabled = false
	em.Rate = 0
	setTex(em, textureId)
	if textureId and textureId ~= "" then
		em.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		em.FlipbookMode = mode
		em.FlipbookFramerate = NumberRange.new(24, 30)
		em.FlipbookStartRandom = (mode == Enum.ParticleFlipbookMode.Loop)
	end
	em.Color = colorSeq
	em.Size = sizeSeq
	em.Lifetime = lifetime
	em.LightEmission = lightEmission
	em.LightInfluence = if lightEmission > 0.5 then 0 else 0.85
	em.Brightness = if lightEmission > 0.5 then 2.2 else 1.0
	em.ZOffset = zOffset
	em.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.12),
		NumberSequenceKeypoint.new(0.15, 0),
		NumberSequenceKeypoint.new(0.82, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	return em
end

local function getMeshTemplate(meshName: string): MeshPart?
	local assets = ReplicatedStorage:FindFirstChild("ForgeAssets")
	local meshes = assets and assets:FindFirstChild("Meshes")
	local template = meshes and meshes:FindFirstChild(meshName)
	if template and template:IsA("MeshPart") then
		return template
	end
	return nil
end

-- 1. Curved volumetric slash arc + dark backing smoke + eroding flame burst + VelocityParallel sparks.
function VfxKit.PlayFireSlash(originCFrame: CFrame, paletteName: string?, scale: number?)
	local pal = resolvePalette(paletteName)
	local s = scale or 1.0
	local anchor = makeAnchor(originCFrame, "ForgeFireSlash")

	local smoke = makeFlipbookEmitter(
		configuredAssets.SmokePlumeFlipbook,
		ColorSequence.new(pal.Smoke),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.4 * s), NumberSequenceKeypoint.new(1, 3.2 * s) }),
		NumberRange.new(0.35, 0.55),
		0,
		-0.5,
		Enum.ParticleFlipbookMode.OneShot
	)
	smoke.Speed = NumberRange.new(4 * s, 9 * s)
	smoke.SpreadAngle = Vector2.new(55, 20)
	smoke.Drag = 4
	smoke.Parent = anchor

	local flame = makeFlipbookEmitter(
		configuredAssets.FireBurstFlipbook,
		ColorSequence.new({
			ColorSequenceKeypoint.new(0, pal.Core),
			ColorSequenceKeypoint.new(0.45, pal.Mid),
			ColorSequenceKeypoint.new(1, pal.Edge),
		}),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.8 * s), NumberSequenceKeypoint.new(0.3, 2.4 * s), NumberSequenceKeypoint.new(1, 0.6 * s) }),
		NumberRange.new(0.22, 0.36),
		1,
		0.45,
		Enum.ParticleFlipbookMode.OneShot
	)
	flame.Speed = NumberRange.new(6 * s, 12 * s)
	flame.SpreadAngle = Vector2.new(65, 18)
	flame.Drag = 5
	flame.Parent = anchor

	local sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.Rate = 0
	setTex(sparks, configuredAssets.SoftSpark)
	sparks.Orientation = Enum.ParticleOrientation.VelocityParallel
	sparks.Squash = NumberSequence.new(-0.55)
	sparks.Color = ColorSequence.new(pal.Core, pal.Mid)
	sparks.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32 * s), NumberSequenceKeypoint.new(1, 0.05 * s) })
	sparks.Lifetime = NumberRange.new(0.25, 0.5)
	sparks.Speed = NumberRange.new(14 * s, 26 * s)
	sparks.SpreadAngle = Vector2.new(75, 28)
	sparks.Acceleration = Vector3.new(0, -18, 0)
	sparks.Drag = 2.5
	sparks.LightEmission = 1
	sparks.Brightness = 3
	sparks.ZOffset = 0.7
	sparks.Parent = anchor

	local light = Instance.new("PointLight")
	light.Color = pal.Light
	light.Brightness = 4.5
	light.Range = 14 * s
	light.Shadows = false
	light.Parent = anchor

	local slashTemplate = getMeshTemplate("slash_arc")
	if slashTemplate then
		local arc = slashTemplate:Clone()
		arc.Name = "SlashArcMesh"
		arc.Anchored = true
		arc.CanCollide = false
		arc.CanQuery = false
		arc.CanTouch = false
		arc.CastShadow = false
		arc.Material = Enum.Material.Neon
		arc.Color = pal.Mid
		arc.Size = arc.Size * (1.2 * s)
		arc.CFrame = originCFrame * CFrame.Angles(0, math.rad(-55), 0)
		if configuredAssets.SlashCrescent ~= "" then
			setTex(arc, configuredAssets.SlashCrescent)
		end
		arc.Parent = anchor
		TweenService:Create(arc, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			CFrame = originCFrame * CFrame.Angles(0, math.rad(65), 0),
			Size = arc.Size * 1.25,
			Transparency = 1,
		}):Play()
	else
		local a0 = Instance.new("Attachment")
		a0.Position = Vector3.new(-3.2 * s, 0, -1.6 * s)
		a0.Parent = anchor
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.new(3.2 * s, 0, -1.6 * s)
		a1.Parent = anchor
		local beam = Instance.new("Beam")
		beam.Attachment0 = a0
		beam.Attachment1 = a1
		beam.CurveSize0 = 2.6 * s
		beam.CurveSize1 = 2.6 * s
		beam.Width0 = 0.25 * s
		beam.Width1 = 1.8 * s
		beam.Segments = 20
		beam.LightEmission = 1
		beam.Brightness = 2.8
		beam.TextureSpeed = 3.2
		beam.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, pal.Edge),
			ColorSequenceKeypoint.new(0.55, pal.Mid),
			ColorSequenceKeypoint.new(1, pal.Core),
		})
		setTex(beam, configuredAssets.SlashCrescent)
		beam.Parent = anchor
	end

	anchor.Parent = workspace
	smoke:Emit(6)
	flame:Emit(10)
	sparks:Emit(16)
	TweenService:Create(light, TweenInfo.new(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()

	task.delay(0.75, function()
		if anchor.Parent then
			anchor:Destroy()
		end
	end)
end

-- 2. Expanding ground shockwave ring + impact burst flipbook + smoke backing.
function VfxKit.PlayGroundShockwave(position: Vector3, paletteName: string?, radius: number?)
	local pal = resolvePalette(paletteName)
	local r = radius or 8
	local anchor = makeAnchor(CFrame.new(position + Vector3.new(0, 0.15, 0)), "ForgeShockwave")

	local burst = makeFlipbookEmitter(
		configuredAssets.ImpactBurstFlipbook,
		ColorSequence.new(pal.Core, pal.Mid),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, r * 0.4), NumberSequenceKeypoint.new(1, r * 1.1) }),
		NumberRange.new(0.28, 0.36),
		1,
		0.8,
		Enum.ParticleFlipbookMode.OneShot
	)
	burst.Orientation = Enum.ParticleOrientation.FacingCamera
	burst.Parent = anchor

	local smoke = makeFlipbookEmitter(
		configuredAssets.SmokePlumeFlipbook,
		ColorSequence.new(pal.Smoke),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, r * 0.3), NumberSequenceKeypoint.new(1, r * 0.8) }),
		NumberRange.new(0.45, 0.7),
		0,
		-0.6,
		Enum.ParticleFlipbookMode.OneShot
	)
	smoke.Speed = NumberRange.new(r * 1.4, r * 2.4)
	smoke.SpreadAngle = Vector2.new(88, 12)
	smoke.Drag = 4.5
	smoke.Parent = anchor

	local ringTemplate = getMeshTemplate("shockwave_ring")
	if ringTemplate then
		local ring = ringTemplate:Clone()
		ring.Anchored = true
		ring.CanCollide = false
		ring.CanQuery = false
		ring.CanTouch = false
		ring.CastShadow = false
		ring.Material = Enum.Material.Neon
		ring.Color = pal.Mid
		ring.Size = Vector3.new(1.5, 0.5, 1.5)
		ring.CFrame = CFrame.new(position + Vector3.new(0, 0.12, 0))
		ring.Parent = anchor
		TweenService:Create(ring, TweenInfo.new(0.38, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out), {
			Size = Vector3.new(r * 2.1, 0.18, r * 2.1),
			Transparency = 1,
		}):Play()
	end

	local light = Instance.new("PointLight")
	light.Color = pal.Light
	light.Brightness = 6
	light.Range = r * 2.4
	light.Shadows = false
	light.Parent = anchor

	anchor.Parent = workspace
	burst:Emit(3)
	smoke:Emit(12)
	TweenService:Create(light, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
	task.delay(0.95, function()
		if anchor.Parent then
			anchor:Destroy()
		end
	end)
end

-- 3. Anime battlegrounds finisher: X-slash / starburst mesh + speed-spike flipbook + spark spray.
function VfxKit.PlayAnimeImpact(originCFrame: CFrame, paletteName: string?, scale: number?)
	local pal = resolvePalette(paletteName)
	local s = scale or 1.0
	local anchor = makeAnchor(originCFrame, "ForgeAnimeImpact")

	local spikeTex = if configuredAssets.AnimeImpactFlipbook and configuredAssets.AnimeImpactFlipbook ~= ""
		then configuredAssets.AnimeImpactFlipbook
		else configuredAssets.ImpactBurstFlipbook
	local spikes = makeFlipbookEmitter(
		spikeTex,
		ColorSequence.new({
			ColorSequenceKeypoint.new(0, pal.Core),
			ColorSequenceKeypoint.new(0.5, pal.Mid),
			ColorSequenceKeypoint.new(1, pal.Edge),
		}),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 3.2 * s), NumberSequenceKeypoint.new(1, 6.4 * s) }),
		NumberRange.new(0.18, 0.24),
		1,
		1.0,
		Enum.ParticleFlipbookMode.OneShot
	)
	spikes.Parent = anchor

	local crossTemplate = getMeshTemplate("double_slash_x") or getMeshTemplate("hit_starburst")
	if crossTemplate then
		local mesh = crossTemplate:Clone()
		mesh.Anchored = true
		mesh.CanCollide = false
		mesh.CanQuery = false
		mesh.CanTouch = false
		mesh.CastShadow = false
		mesh.Material = Enum.Material.Neon
		mesh.Color = pal.Core
		mesh.Size = mesh.Size * (0.9 * s)
		mesh.CFrame = originCFrame
		mesh.Parent = anchor
		TweenService:Create(mesh, TweenInfo.new(0.20, Enum.EasingStyle.Expo, Enum.EasingDirection.Out), {
			Size = mesh.Size * 1.9,
			Transparency = 1,
		}):Play()
	end

	local sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.Rate = 0
	setTex(sparks, configuredAssets.SoftSpark)
	sparks.Orientation = Enum.ParticleOrientation.VelocityParallel
	sparks.Squash = NumberSequence.new(-0.7)
	sparks.Color = ColorSequence.new(pal.Core, pal.Mid)
	sparks.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.36 * s), NumberSequenceKeypoint.new(1, 0.04 * s) })
	sparks.Lifetime = NumberRange.new(0.22, 0.42)
	sparks.Speed = NumberRange.new(20 * s, 38 * s)
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Drag = 4.2
	sparks.LightEmission = 1
	sparks.Brightness = 3.2
	sparks.ZOffset = 0.85
	sparks.Parent = anchor

	local light = Instance.new("PointLight")
	light.Color = pal.Light
	light.Brightness = 6.5
	light.Range = 18 * s
	light.Shadows = false
	light.Parent = anchor

	anchor.Parent = workspace
	spikes:Emit(2)
	sparks:Emit(20)
	TweenService:Create(light, TweenInfo.new(0.20, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
	task.delay(0.65, function()
		if anchor.Parent then
			anchor:Destroy()
		end
	end)
end

-- 4. Rotating ground arcane/celestial casting rune circle + rising motes.
function VfxKit.PlayMagicCircle(position: Vector3, paletteName: string?, radius: number?, duration: number?)
	local pal = resolvePalette(paletteName)
	local r = radius or 7
	local dur = duration or 2.4

	local plate = Instance.new("Part")
	plate.Name = "ForgeMagicCircle"
	plate.Anchored = true
	plate.CanCollide = false
	plate.CanQuery = false
	plate.CanTouch = false
	plate.CastShadow = false
	plate.Transparency = 1
	plate.Size = Vector3.new(r * 2, 0.1, r * 2)
	plate.CFrame = CFrame.new(position + Vector3.new(0, 0.08, 0))

	local decal = Instance.new("Decal")
	decal.Face = Enum.NormalId.Top
	decal.Color3 = pal.Mid
	decal.Transparency = 0.15
	setTex(decal, configuredAssets.MagicRuneCircle)
	decal.Parent = plate

	local motes = Instance.new("ParticleEmitter")
	setTex(motes, configuredAssets.SoftSpark)
	motes.Color = ColorSequence.new(pal.Core, pal.Mid)
	motes.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.24), NumberSequenceKeypoint.new(1, 0.04) })
	motes.Lifetime = NumberRange.new(0.8, 1.4)
	motes.Rate = 18
	motes.Speed = NumberRange.new(3.5, 6.5)
	motes.LightEmission = 1
	motes.Brightness = 2.8
	motes.Parent = plate

	local light = Instance.new("PointLight")
	light.Color = pal.Light
	light.Brightness = 3.2
	light.Range = r * 2.2
	light.Shadows = false
	light.Parent = plate

	plate.Parent = workspace

	local elapsed = 0
	local conn: RBXScriptConnection? = nil
	conn = RunService.Heartbeat:Connect(function(dt: number)
		if not plate.Parent then
			if conn then
				conn:Disconnect()
			end
			return
		end
		elapsed += dt
		plate.CFrame *= CFrame.Angles(0, dt * 1.15, 0)
		if elapsed >= dur then
			if conn then
				conn:Disconnect()
			end
			motes.Enabled = false
			TweenService:Create(decal, TweenInfo.new(0.35), { Transparency = 1 }):Play()
			TweenService:Create(light, TweenInfo.new(0.35), { Brightness = 0 }):Play()
			task.delay(0.6, function()
				if plate.Parent then
					plate:Destroy()
				end
			end)
		end
	end)
end

-- 5. Rising anime powerup / domain expansion aura pillar + ground shockwave.
function VfxKit.PlayAuraPillar(position: Vector3, paletteName: string?, scale: number?, duration: number?)
	local pal = resolvePalette(paletteName)
	local s = scale or 1.0
	local dur = duration or 1.6
	VfxKit.PlayGroundShockwave(position, paletteName, 7 * s)

	local anchor = makeAnchor(CFrame.new(position), "ForgeAuraPillar")
	local pillarTemplate = getMeshTemplate("aura_pillar") or getMeshTemplate("fire_cone")
	if pillarTemplate then
		local pillar = pillarTemplate:Clone()
		pillar.Anchored = true
		pillar.CanCollide = false
		pillar.CanQuery = false
		pillar.CanTouch = false
		pillar.CastShadow = false
		pillar.Material = Enum.Material.Neon
		pillar.Color = pal.Mid
		pillar.Transparency = 0.25
		pillar.Size = pillar.Size * (1.2 * s)
		pillar.CFrame = CFrame.new(position + Vector3.new(0, pillar.Size.Y * 0.45, 0))
		pillar.Parent = anchor
		TweenService:Create(pillar, TweenInfo.new(dur, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), {
			CFrame = pillar.CFrame * CFrame.Angles(0, math.rad(220), 0),
			Size = pillar.Size * Vector3.new(1.35, 1.5, 1.35),
			Transparency = 1,
		}):Play()
	end

	local flame = makeFlipbookEmitter(
		configuredAssets.FireBurstFlipbook,
		ColorSequence.new(pal.Core, pal.Edge),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 2.2 * s), NumberSequenceKeypoint.new(1, 0.5 * s) }),
		NumberRange.new(0.45, 0.75),
		1,
		0.5,
		Enum.ParticleFlipbookMode.OneShot
	)
	flame.Speed = NumberRange.new(10 * s, 18 * s)
	flame.SpreadAngle = Vector2.new(24, 24)
	flame.Parent = anchor

	anchor.Parent = workspace
	flame:Emit(16)
	task.delay(dur + 0.5, function()
		if anchor.Parent then
			anchor:Destroy()
		end
	end)
end

-- 6. Persistent looping fire for braziers/torches with smoke-behind-flame layering & flickering PointLight.
function VfxKit.AttachBrazierFire(targetPart: BasePart, paletteName: string?, scale: number?): () -> ()
	local pal = resolvePalette(paletteName)
	local s = scale or 1.0
	local root = Instance.new("Attachment")
	root.Name = "ForgeBrazierFire"
	root.Position = Vector3.new(0, targetPart.Size.Y * 0.5 + 0.15, 0)

	local smoke = makeFlipbookEmitter(
		configuredAssets.SmokePlumeFlipbook,
		ColorSequence.new(pal.Smoke),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.1 * s), NumberSequenceKeypoint.new(1, 2.8 * s) }),
		NumberRange.new(1.2, 1.8),
		0,
		-0.5,
		Enum.ParticleFlipbookMode.Loop
	)
	smoke.Enabled = true
	smoke.Rate = 6
	smoke.Speed = NumberRange.new(2.2 * s, 3.8 * s)
	smoke.SpreadAngle = Vector2.new(18, 18)
	smoke.Parent = root

	local fire = makeFlipbookEmitter(
		configuredAssets.FireBurstFlipbook,
		ColorSequence.new({
			ColorSequenceKeypoint.new(0, pal.Core),
			ColorSequenceKeypoint.new(0.5, pal.Mid),
			ColorSequenceKeypoint.new(1, pal.Edge),
		}),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.4 * s), NumberSequenceKeypoint.new(0.4, 1.7 * s), NumberSequenceKeypoint.new(1, 0.35 * s) }),
		NumberRange.new(0.55, 0.85),
		1,
		0.4,
		Enum.ParticleFlipbookMode.Loop
	)
	fire.Enabled = true
	fire.Rate = 12
	fire.Speed = NumberRange.new(2.6 * s, 4.4 * s)
	fire.SpreadAngle = Vector2.new(14, 14)
	fire.Parent = root

	local embers = Instance.new("ParticleEmitter")
	setTex(embers, configuredAssets.SoftSpark)
	embers.Color = ColorSequence.new(pal.Core, pal.Mid)
	embers.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.18 * s), NumberSequenceKeypoint.new(1, 0.04 * s) })
	embers.Lifetime = NumberRange.new(0.9, 1.6)
	embers.Rate = 7
	embers.Speed = NumberRange.new(3 * s, 5.5 * s)
	embers.SpreadAngle = Vector2.new(26, 26)
	embers.LightEmission = 1
	embers.Brightness = 2.6
	embers.ZOffset = 0.65
	embers.Parent = root

	local light = Instance.new("PointLight")
	light.Color = pal.Light
	light.Brightness = 3.2
	light.Range = 20 * s
	light.Shadows = false
	light.Parent = root

	root.Parent = targetPart

	local t = 0
	local conn = RunService.Heartbeat:Connect(function(dt: number)
		if not root.Parent then
			return
		end
		t += dt
		light.Brightness = 3.0 + math.noise(t * 7.5, 0.5) * 0.75
	end)

	return function()
		conn:Disconnect()
		if root.Parent then
			root:Destroy()
		end
	end
end

-- 7. Motion trail for dashes and weapon sweeps.
function VfxKit.PlayDashTrail(rootPart: BasePart, duration: number, paletteName: string?)
	local pal = resolvePalette(paletteName)
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(0, 1.1, 0)
	a0.Parent = rootPart
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(0, -1.1, 0)
	a1.Parent = rootPart

	local trail = Instance.new("Trail")
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Lifetime = 0.24
	trail.FaceCamera = true
	trail.LightEmission = 1
	trail.Brightness = 2.4
	trail.Color = ColorSequence.new(pal.Core, pal.Edge)
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(1, 1),
	})
	setTex(trail, configuredAssets.FlameScrollTile)
	trail.Parent = rootPart

	task.delay(duration, function()
		trail.Enabled = false
		task.delay(0.35, function()
			trail:Destroy()
			a0:Destroy()
			a1:Destroy()
		end)
	end)
end

return VfxKit
