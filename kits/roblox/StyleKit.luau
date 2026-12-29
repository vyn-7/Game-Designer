--!strict
-- Multi-style Roblox presentation kit: calibrated Highlight cel/rim outlines,
-- 2-frame anime hit-flashes, style color palettes, and lightweight ambient weather
-- (petals, embers, rain sparks, fireflies, spores, dust) matched to Forge style profiles.

local TweenService = game:GetService("TweenService")

export type StyleConfig = {
	OutlineMode: string,
	OutlineColor: Color3,
	OutlineTransparency: number,
	FillColor: Color3,
	FillTransparency: number,
	WeatherKind: string,
	Palette: {
		Primary: Color3,
		Secondary: Color3,
		Accent: Color3,
		Surface: Color3,
		Ink: Color3,
	},
}

local StyleKit = {}

StyleKit.Styles = table.freeze({
	realistic_industrial = {
		OutlineMode = "none",
		OutlineColor = Color3.fromRGB(32, 34, 38),
		OutlineTransparency = 1,
		FillColor = Color3.fromRGB(255, 255, 255),
		FillTransparency = 1,
		WeatherKind = "dust",
		Palette = {
			Primary = Color3.fromRGB(142, 48, 39),
			Secondary = Color3.fromRGB(108, 114, 122),
			Accent = Color3.fromRGB(238, 168, 56),
			Surface = Color3.fromRGB(56, 59, 66),
			Ink = Color3.fromRGB(26, 28, 32),
		},
	},
	anime_action = {
		OutlineMode = "anime_cel",
		OutlineColor = Color3.fromRGB(34, 24, 48),
		OutlineTransparency = 0.22,
		FillColor = Color3.fromRGB(255, 244, 236),
		FillTransparency = 0.94,
		WeatherKind = "petals",
		Palette = {
			Primary = Color3.fromRGB(255, 116, 178),
			Secondary = Color3.fromRGB(78, 112, 198),
			Accent = Color3.fromRGB(255, 212, 72),
			Surface = Color3.fromRGB(186, 182, 174),
			Ink = Color3.fromRGB(34, 24, 48),
		},
	},
	dark_fantasy = {
		OutlineMode = "subtle_rim",
		OutlineColor = Color3.fromRGB(122, 102, 168),
		OutlineTransparency = 0.68,
		FillColor = Color3.fromRGB(48, 36, 72),
		FillTransparency = 0.96,
		WeatherKind = "embers",
		Palette = {
			Primary = Color3.fromRGB(146, 62, 236),
			Secondary = Color3.fromRGB(218, 164, 92),
			Accent = Color3.fromRGB(255, 132, 48),
			Surface = Color3.fromRGB(74, 78, 92),
			Ink = Color3.fromRGB(22, 20, 32),
		},
	},
	cyberpunk_neon = {
		OutlineMode = "neon_rim",
		OutlineColor = Color3.fromRGB(46, 224, 255),
		OutlineTransparency = 0.42,
		FillColor = Color3.fromRGB(32, 84, 148),
		FillTransparency = 0.95,
		WeatherKind = "rain_sparks",
		Palette = {
			Primary = Color3.fromRGB(46, 224, 255),
			Secondary = Color3.fromRGB(228, 42, 168),
			Accent = Color3.fromRGB(255, 224, 64),
			Surface = Color3.fromRGB(48, 54, 68),
			Ink = Color3.fromRGB(18, 22, 36),
		},
	},
	stylized_adventure = {
		OutlineMode = "warm_rim",
		OutlineColor = Color3.fromRGB(255, 228, 178),
		OutlineTransparency = 0.62,
		FillColor = Color3.fromRGB(255, 242, 214),
		FillTransparency = 0.96,
		WeatherKind = "fireflies",
		Palette = {
			Primary = Color3.fromRGB(108, 176, 84),
			Secondary = Color3.fromRGB(184, 126, 74),
			Accent = Color3.fromRGB(255, 198, 54),
			Surface = Color3.fromRGB(134, 144, 162),
			Ink = Color3.fromRGB(48, 52, 74),
		},
	},
	lowpoly_vibrant = {
		OutlineMode = "clean_pop",
		OutlineColor = Color3.fromRGB(246, 248, 255),
		OutlineTransparency = 0.58,
		FillColor = Color3.fromRGB(255, 255, 255),
		FillTransparency = 0.97,
		WeatherKind = "sparkles",
		Palette = {
			Primary = Color3.fromRGB(84, 186, 255),
			Secondary = Color3.fromRGB(255, 188, 56),
			Accent = Color3.fromRGB(122, 224, 96),
			Surface = Color3.fromRGB(214, 210, 202),
			Ink = Color3.fromRGB(44, 52, 72),
		},
	},
	retro_psx_horror = {
		OutlineMode = "none",
		OutlineColor = Color3.fromRGB(24, 28, 24),
		OutlineTransparency = 1,
		FillColor = Color3.fromRGB(255, 255, 255),
		FillTransparency = 1,
		WeatherKind = "spores",
		Palette = {
			Primary = Color3.fromRGB(162, 154, 108),
			Secondary = Color3.fromRGB(122, 74, 46),
			Accent = Color3.fromRGB(134, 198, 72),
			Surface = Color3.fromRGB(136, 144, 132),
			Ink = Color3.fromRGB(22, 24, 20),
		},
	},
	voxel_craft = {
		OutlineMode = "voxel_ink",
		OutlineColor = Color3.fromRGB(36, 38, 52),
		OutlineTransparency = 0.35,
		FillColor = Color3.fromRGB(255, 255, 255),
		FillTransparency = 1,
		WeatherKind = "sparkles",
		Palette = {
			Primary = Color3.fromRGB(96, 162, 74),
			Secondary = Color3.fromRGB(156, 108, 68),
			Accent = Color3.fromRGB(255, 198, 42),
			Surface = Color3.fromRGB(146, 152, 168),
			Ink = Color3.fromRGB(36, 38, 52),
		},
	},
	mecha_scifi = {
		OutlineMode = "neon_rim",
		OutlineColor = Color3.fromRGB(92, 208, 255),
		OutlineTransparency = 0.52,
		FillColor = Color3.fromRGB(34, 62, 96),
		FillTransparency = 0.96,
		WeatherKind = "dust",
		Palette = {
			Primary = Color3.fromRGB(168, 178, 194),
			Secondary = Color3.fromRGB(54, 64, 82),
			Accent = Color3.fromRGB(46, 224, 255),
			Surface = Color3.fromRGB(64, 72, 86),
			Ink = Color3.fromRGB(18, 24, 34),
		},
	},
	cel_cartoon = {
		OutlineMode = "comic_ink",
		OutlineColor = Color3.fromRGB(20, 18, 28),
		OutlineTransparency = 0.12,
		FillColor = Color3.fromRGB(255, 248, 232),
		FillTransparency = 0.94,
		WeatherKind = "sparkles",
		Palette = {
			Primary = Color3.fromRGB(255, 92, 56),
			Secondary = Color3.fromRGB(56, 162, 255),
			Accent = Color3.fromRGB(255, 214, 42),
			Surface = Color3.fromRGB(224, 214, 196),
			Ink = Color3.fromRGB(20, 18, 28),
		},
	},
	pixel_3d_hd2d = {
		OutlineMode = "voxel_ink",
		OutlineColor = Color3.fromRGB(42, 34, 54),
		OutlineTransparency = 0.32,
		FillColor = Color3.fromRGB(255, 242, 214),
		FillTransparency = 0.96,
		WeatherKind = "fireflies",
		Palette = {
			Primary = Color3.fromRGB(228, 162, 68),
			Secondary = Color3.fromRGB(98, 148, 92),
			Accent = Color3.fromRGB(255, 214, 78),
			Surface = Color3.fromRGB(134, 126, 118),
			Ink = Color3.fromRGB(42, 34, 54),
		},
	},
	medieval_fantasy = {
		OutlineMode = "warm_rim",
		OutlineColor = Color3.fromRGB(234, 206, 152),
		OutlineTransparency = 0.66,
		FillColor = Color3.fromRGB(255, 240, 212),
		FillTransparency = 0.97,
		WeatherKind = "dust",
		Palette = {
			Primary = Color3.fromRGB(172, 42, 46),
			Secondary = Color3.fromRGB(196, 162, 78),
			Accent = Color3.fromRGB(255, 208, 72),
			Surface = Color3.fromRGB(122, 120, 116),
			Ink = Color3.fromRGB(34, 30, 28),
		},
	},
	mythic_eastern = {
		OutlineMode = "subtle_rim",
		OutlineColor = Color3.fromRGB(124, 232, 196),
		OutlineTransparency = 0.56,
		FillColor = Color3.fromRGB(224, 255, 242),
		FillTransparency = 0.96,
		WeatherKind = "petals",
		Palette = {
			Primary = Color3.fromRGB(194, 42, 38),
			Secondary = Color3.fromRGB(48, 204, 156),
			Accent = Color3.fromRGB(238, 194, 82),
			Surface = Color3.fromRGB(218, 214, 202),
			Ink = Color3.fromRGB(26, 36, 38),
		},
	},
	desert_nomad = {
		OutlineMode = "warm_rim",
		OutlineColor = Color3.fromRGB(255, 214, 142),
		OutlineTransparency = 0.62,
		FillColor = Color3.fromRGB(255, 232, 186),
		FillTransparency = 0.96,
		WeatherKind = "dust",
		Palette = {
			Primary = Color3.fromRGB(212, 146, 78),
			Secondary = Color3.fromRGB(174, 52, 48),
			Accent = Color3.fromRGB(246, 188, 62),
			Surface = Color3.fromRGB(204, 174, 132),
			Ink = Color3.fromRGB(58, 38, 26),
		},
	},
})

function StyleKit.GetConfig(styleName: string): StyleConfig
	return (StyleKit.Styles :: { [string]: StyleConfig })[styleName] or StyleKit.Styles.dark_fantasy
end

-- Apply a calibrated Highlight outline/rim to a hero Model or character (never exceeds studio limits).
function StyleKit.ApplyOutline(target: Instance, styleName: string): Highlight?
	local cfg = StyleKit.GetConfig(styleName)
	local existing = target:FindFirstChild("ForgeStyleHighlight")
	if cfg.OutlineMode == "none" then
		if existing then
			existing:Destroy()
		end
		return nil
	end

	local hl = if existing and existing:IsA("Highlight") then existing else Instance.new("Highlight")
	hl.Name = "ForgeStyleHighlight"
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.OutlineColor = cfg.OutlineColor
	hl.OutlineTransparency = cfg.OutlineTransparency
	hl.FillColor = cfg.FillColor
	hl.FillTransparency = cfg.FillTransparency
	hl.Adornee = target
	hl.Parent = target
	return hl
end

-- Crisp 2-frame anime/action impact hit-flash on a damaged character or boss model.
function StyleKit.FlashHit(target: Instance, duration: number?, color: Color3?)
	local dur = duration or 0.14
	local hl = Instance.new("Highlight")
	hl.Name = "ForgeHitFlash"
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.FillColor = color or Color3.fromRGB(255, 250, 236)
	hl.FillTransparency = 0.15
	hl.OutlineColor = Color3.fromRGB(255, 255, 255)
	hl.OutlineTransparency = 0.0
	hl.Adornee = target
	hl.Parent = target

	TweenService:Create(hl, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		FillTransparency = 1,
		OutlineTransparency = 1,
	}):Play()
	task.delay(dur + 0.05, function()
		if hl.Parent then
			hl:Destroy()
		end
	end)
end

-- Spawn lightweight style-matched drifting atmosphere (petals, embers, fireflies, spores, rain sparks).
function StyleKit.SpawnAmbientWeather(anchorPart: BasePart, styleName: string, textureId: string?): ParticleEmitter
	local cfg = StyleKit.GetConfig(styleName)
	local em = Instance.new("ParticleEmitter")
	em.Name = "ForgeAmbientWeather"
	em.Rate = 8
	em.Lifetime = NumberRange.new(3.5, 6.5)
	em.SpreadAngle = Vector2.new(180, 35)

	if textureId and textureId ~= "" then
		local ok = pcall(function()
			(em :: any).TextureContent = Content.fromUri(textureId)
		end)
		if not ok then
			em.Texture = textureId
		end
		em.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		em.FlipbookMode = Enum.ParticleFlipbookMode.Loop
		em.FlipbookFramerate = NumberRange.new(10, 14)
		em.FlipbookStartRandom = true
	end

	if cfg.WeatherKind == "petals" then
		em.Color = ColorSequence.new(Color3.fromRGB(255, 232, 242), Color3.fromRGB(255, 148, 192))
		em.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0.25) })
		em.Speed = NumberRange.new(1.5, 3.2)
		em.Acceleration = Vector3.new(2.2, -1.8, 0.8)
		em.LightEmission = 0.25
	elseif cfg.WeatherKind == "embers" then
		em.Color = ColorSequence.new(Color3.fromRGB(255, 224, 152), Color3.fromRGB(255, 96, 24))
		em.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.18), NumberSequenceKeypoint.new(1, 0.04) })
		em.Speed = NumberRange.new(1.2, 2.8)
		em.Acceleration = Vector3.new(0.8, 1.4, -0.5)
		em.LightEmission = 1
	elseif cfg.WeatherKind == "rain_sparks" then
		em.Orientation = Enum.ParticleOrientation.VelocityParallel
		em.Squash = NumberSequence.new(-0.8)
		em.Color = ColorSequence.new(Color3.fromRGB(168, 232, 255), Color3.fromRGB(218, 92, 224))
		em.Size = NumberSequence.new(0.14)
		em.Rate = 28
		em.Lifetime = NumberRange.new(0.7, 1.2)
		em.Speed = NumberRange.new(26, 36)
		em.Acceleration = Vector3.new(2, -32, 0)
		em.LightEmission = 0.85
	elseif cfg.WeatherKind == "fireflies" then
		em.Color = ColorSequence.new(Color3.fromRGB(255, 246, 182), Color3.fromRGB(186, 255, 118))
		em.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.06), NumberSequenceKeypoint.new(0.5, 0.24), NumberSequenceKeypoint.new(1, 0.04) })
		em.Speed = NumberRange.new(0.6, 1.6)
		em.Acceleration = Vector3.new(0, 0.35, 0)
		em.LightEmission = 1
	elseif cfg.WeatherKind == "spores" then
		em.Color = ColorSequence.new(Color3.fromRGB(178, 188, 134), Color3.fromRGB(112, 124, 88))
		em.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.14), NumberSequenceKeypoint.new(1, 0.06) })
		em.Speed = NumberRange.new(0.4, 1.1)
		em.Acceleration = Vector3.new(0.2, 0.2, 0.1)
		em.LightEmission = 0.2
	else
		em.Color = ColorSequence.new(cfg.Palette.Accent, cfg.Palette.Primary)
		em.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.16), NumberSequenceKeypoint.new(1, 0.05) })
		em.Speed = NumberRange.new(0.8, 1.8)
		em.LightEmission = 0.55
	end

	em.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.15),
		NumberSequenceKeypoint.new(0.8, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	em.Parent = anchorPart
	return em
end

return StyleKit
