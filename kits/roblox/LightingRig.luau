--!strict
-- Studio-calibrated Roblox Lighting, Atmosphere, and Post-Processing Rig.
-- Uses modern Lighting.LightingStyle (with safe pcall fallback) and Atmosphere
-- instead of legacy FogStart/FogEnd or flat default daylight.

local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

export type MoodPreset = {
	LightingStyle: string, -- "Realistic" | "Soft"
	ClockTime: number,
	GeographicLatitude: number,
	Brightness: number,
	ExposureCompensation: number,
	Ambient: Color3,
	OutdoorAmbient: Color3,
	ColorShiftTop: Color3,
	ColorShiftBottom: Color3,
	EnvironmentDiffuseScale: number,
	EnvironmentSpecularScale: number,
	GlobalShadows: boolean,
	Atmosphere: {
		Density: number,
		Offset: number,
		Color: Color3,
		Decay: Color3,
		Glare: number,
		Haze: number,
		StartDistance: number?,
	},
	Bloom: { Intensity: number, Size: number, Threshold: number },
	ColorCorrection: { Brightness: number, Contrast: number, Saturation: number, TintColor: Color3 },
	SunRays: { Intensity: number, Spread: number },
	DepthOfField: { Enabled: boolean, FocusDistance: number, InFocusRadius: number, FarIntensity: number, NearIntensity: number },
}

local LightingRig = {}

LightingRig.Presets = table.freeze({
	TwilightShrine = {
		LightingStyle = "Soft",
		ClockTime = 17.9,
		GeographicLatitude = 34,
		Brightness = 2.4,
		ExposureCompensation = 0.08,
		Ambient = Color3.fromRGB(48, 42, 72),
		OutdoorAmbient = Color3.fromRGB(82, 70, 114),
		ColorShiftTop = Color3.fromRGB(255, 198, 152),
		ColorShiftBottom = Color3.fromRGB(44, 38, 68),
		EnvironmentDiffuseScale = 0.72,
		EnvironmentSpecularScale = 0.85,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.34,
			Offset = 0.22,
			Color = Color3.fromRGB(168, 134, 184),
			Decay = Color3.fromRGB(72, 54, 96),
			Glare = 0.28,
			Haze = 1.6,
			StartDistance = 24,
		},
		Bloom = { Intensity = 0.42, Size = 22, Threshold = 1.15 },
		ColorCorrection = { Brightness = 0.02, Contrast = 0.14, Saturation = 0.12, TintColor = Color3.fromRGB(255, 244, 238) },
		SunRays = { Intensity = 0.09, Spread = 0.58 },
		DepthOfField = { Enabled = false, FocusDistance = 42, InFocusRadius = 35, FarIntensity = 0.12, NearIntensity = 0 },
	},
	DuskCoast = {
		LightingStyle = "Realistic",
		ClockTime = 17.55,
		GeographicLatitude = 48,
		Brightness = 2.8,
		ExposureCompensation = 0.05,
		Ambient = Color3.fromRGB(54, 62, 76),
		OutdoorAmbient = Color3.fromRGB(98, 108, 126),
		ColorShiftTop = Color3.fromRGB(255, 188, 134),
		ColorShiftBottom = Color3.fromRGB(48, 56, 70),
		EnvironmentDiffuseScale = 0.85,
		EnvironmentSpecularScale = 1.0,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.38,
			Offset = 0.18,
			Color = Color3.fromRGB(198, 166, 154),
			Decay = Color3.fromRGB(96, 82, 92),
			Glare = 0.35,
			Haze = 2.2,
			StartDistance = 18,
		},
		Bloom = { Intensity = 0.30, Size = 18, Threshold = 1.25 },
		ColorCorrection = { Brightness = 0.0, Contrast = 0.12, Saturation = -0.04, TintColor = Color3.fromRGB(255, 246, 236) },
		SunRays = { Intensity = 0.12, Spread = 0.65 },
		DepthOfField = { Enabled = true, FocusDistance = 28, InFocusRadius = 34, FarIntensity = 0.14, NearIntensity = 0 },
	},
	BlueHourRain = {
		LightingStyle = "Realistic",
		ClockTime = 18.6,
		GeographicLatitude = 52,
		Brightness = 1.65,
		ExposureCompensation = 0.12,
		Ambient = Color3.fromRGB(36, 46, 66),
		OutdoorAmbient = Color3.fromRGB(58, 76, 104),
		ColorShiftTop = Color3.fromRGB(132, 168, 224),
		ColorShiftBottom = Color3.fromRGB(28, 34, 48),
		EnvironmentDiffuseScale = 0.65,
		EnvironmentSpecularScale = 1.0,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.44,
			Offset = 0.12,
			Color = Color3.fromRGB(92, 118, 154),
			Decay = Color3.fromRGB(38, 48, 68),
			Glare = 0.10,
			Haze = 2.8,
			StartDistance = 16,
		},
		Bloom = { Intensity = 0.48, Size = 24, Threshold = 1.05 },
		ColorCorrection = { Brightness = -0.02, Contrast = 0.16, Saturation = -0.06, TintColor = Color3.fromRGB(232, 242, 255) },
		SunRays = { Intensity = 0.02, Spread = 0.4 },
		DepthOfField = { Enabled = false, FocusDistance = 25, InFocusRadius = 25, FarIntensity = 0.1, NearIntensity = 0 },
	},
	NeonDistrict = {
		LightingStyle = "Realistic",
		ClockTime = 21.5,
		GeographicLatitude = 35,
		Brightness = 0.9,
		ExposureCompensation = 0.15,
		Ambient = Color3.fromRGB(26, 30, 52),
		OutdoorAmbient = Color3.fromRGB(40, 44, 72),
		ColorShiftTop = Color3.fromRGB(92, 128, 210),
		ColorShiftBottom = Color3.fromRGB(42, 24, 56),
		EnvironmentDiffuseScale = 0.45,
		EnvironmentSpecularScale = 1.0,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.40,
			Offset = 0.10,
			Color = Color3.fromRGB(64, 72, 120),
			Decay = Color3.fromRGB(26, 22, 46),
			Glare = 0.0,
			Haze = 2.4,
			StartDistance = 20,
		},
		Bloom = { Intensity = 0.65, Size = 26, Threshold = 0.95 },
		ColorCorrection = { Brightness = 0.0, Contrast = 0.18, Saturation = 0.10, TintColor = Color3.fromRGB(240, 242, 255) },
		SunRays = { Intensity = 0.0, Spread = 0.3 },
		DepthOfField = { Enabled = false, FocusDistance = 30, InFocusRadius = 30, FarIntensity = 0.1, NearIntensity = 0 },
	},
	HorrorInterior = {
		LightingStyle = "Realistic",
		ClockTime = 23.2,
		GeographicLatitude = 45,
		Brightness = 0.35,
		ExposureCompensation = -0.15,
		Ambient = Color3.fromRGB(16, 19, 26),
		OutdoorAmbient = Color3.fromRGB(22, 26, 34),
		ColorShiftTop = Color3.fromRGB(68, 82, 102),
		ColorShiftBottom = Color3.fromRGB(12, 14, 18),
		EnvironmentDiffuseScale = 0.25,
		EnvironmentSpecularScale = 0.75,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.52,
			Offset = 0.08,
			Color = Color3.fromRGB(42, 48, 56),
			Decay = Color3.fromRGB(18, 20, 24),
			Glare = 0.0,
			Haze = 3.2,
			StartDistance = 12,
		},
		Bloom = { Intensity = 0.28, Size = 16, Threshold = 1.2 },
		ColorCorrection = { Brightness = -0.04, Contrast = 0.22, Saturation = -0.22, TintColor = Color3.fromRGB(228, 236, 242) },
		SunRays = { Intensity = 0.0, Spread = 0.2 },
		DepthOfField = { Enabled = false, FocusDistance = 16, InFocusRadius = 18, FarIntensity = 0.15, NearIntensity = 0 },
	},
	SunlitStylized = {
		LightingStyle = "Soft",
		ClockTime = 14.5,
		GeographicLatitude = 28,
		Brightness = 3.0,
		ExposureCompensation = 0.0,
		Ambient = Color3.fromRGB(82, 94, 118),
		OutdoorAmbient = Color3.fromRGB(126, 142, 166),
		ColorShiftTop = Color3.fromRGB(255, 246, 224),
		ColorShiftBottom = Color3.fromRGB(96, 118, 148),
		EnvironmentDiffuseScale = 0.9,
		EnvironmentSpecularScale = 0.75,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.24,
			Offset = 0.30,
			Color = Color3.fromRGB(196, 222, 248),
			Decay = Color3.fromRGB(118, 144, 178),
			Glare = 0.18,
			Haze = 1.1,
			StartDistance = 40,
		},
		Bloom = { Intensity = 0.26, Size = 20, Threshold = 1.35 },
		ColorCorrection = { Brightness = 0.02, Contrast = 0.08, Saturation = 0.10, TintColor = Color3.fromRGB(255, 252, 246) },
		SunRays = { Intensity = 0.08, Spread = 0.55 },
		DepthOfField = { Enabled = false, FocusDistance = 50, InFocusRadius = 50, FarIntensity = 0.08, NearIntensity = 0 },
	},
	TacticalOvercast = {
		LightingStyle = "Realistic",
		ClockTime = 11.4,
		GeographicLatitude = 54,
		Brightness = 2.0,
		ExposureCompensation = -0.05,
		Ambient = Color3.fromRGB(72, 78, 86),
		OutdoorAmbient = Color3.fromRGB(114, 122, 132),
		ColorShiftTop = Color3.fromRGB(198, 208, 218),
		ColorShiftBottom = Color3.fromRGB(58, 62, 68),
		EnvironmentDiffuseScale = 0.80,
		EnvironmentSpecularScale = 0.92,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.36,
			Offset = 0.15,
			Color = Color3.fromRGB(168, 176, 184),
			Decay = Color3.fromRGB(96, 102, 110),
			Glare = 0.04,
			Haze = 2.4,
			StartDistance = 24,
		},
		Bloom = { Intensity = 0.20, Size = 16, Threshold = 1.35 },
		ColorCorrection = { Brightness = -0.01, Contrast = 0.14, Saturation = -0.14, TintColor = Color3.fromRGB(242, 246, 250) },
		SunRays = { Intensity = 0.02, Spread = 0.35 },
		DepthOfField = { Enabled = false, FocusDistance = 35, InFocusRadius = 40, FarIntensity = 0.08, NearIntensity = 0 },
	},
	AnimeDaylight = {
		LightingStyle = "Soft",
		ClockTime = 15.2,
		GeographicLatitude = 24,
		Brightness = 3.25,
		ExposureCompensation = 0.04,
		Ambient = Color3.fromRGB(76, 92, 132),
		OutdoorAmbient = Color3.fromRGB(118, 146, 194),
		ColorShiftTop = Color3.fromRGB(255, 244, 216),
		ColorShiftBottom = Color3.fromRGB(84, 108, 162),
		EnvironmentDiffuseScale = 0.82,
		EnvironmentSpecularScale = 0.65,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.22,
			Offset = 0.34,
			Color = Color3.fromRGB(174, 214, 255),
			Decay = Color3.fromRGB(98, 138, 212),
			Glare = 0.22,
			Haze = 1.0,
			StartDistance = 44,
		},
		Bloom = { Intensity = 0.44, Size = 22, Threshold = 1.12 },
		ColorCorrection = { Brightness = 0.03, Contrast = 0.16, Saturation = 0.18, TintColor = Color3.fromRGB(255, 250, 246) },
		SunRays = { Intensity = 0.11, Spread = 0.62 },
		DepthOfField = { Enabled = false, FocusDistance = 46, InFocusRadius = 45, FarIntensity = 0.08, NearIntensity = 0 },
	},
	CrimsonEclipse = {
		LightingStyle = "Realistic",
		ClockTime = 18.2,
		GeographicLatitude = 30,
		Brightness = 1.85,
		ExposureCompensation = 0.06,
		Ambient = Color3.fromRGB(56, 26, 46),
		OutdoorAmbient = Color3.fromRGB(88, 38, 62),
		ColorShiftTop = Color3.fromRGB(255, 102, 86),
		ColorShiftBottom = Color3.fromRGB(44, 18, 42),
		EnvironmentDiffuseScale = 0.62,
		EnvironmentSpecularScale = 0.95,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.42,
			Offset = 0.14,
			Color = Color3.fromRGB(184, 72, 88),
			Decay = Color3.fromRGB(72, 24, 52),
			Glare = 0.40,
			Haze = 2.4,
			StartDistance = 20,
		},
		Bloom = { Intensity = 0.62, Size = 26, Threshold = 0.98 },
		ColorCorrection = { Brightness = 0.0, Contrast = 0.20, Saturation = 0.14, TintColor = Color3.fromRGB(255, 232, 232) },
		SunRays = { Intensity = 0.16, Spread = 0.72 },
		DepthOfField = { Enabled = false, FocusDistance = 36, InFocusRadius = 32, FarIntensity = 0.12, NearIntensity = 0 },
	},
	GothicMoonlight = {
		LightingStyle = "Realistic",
		ClockTime = 1.2,
		GeographicLatitude = 50,
		Brightness = 1.15,
		ExposureCompensation = 0.04,
		Ambient = Color3.fromRGB(28, 36, 56),
		OutdoorAmbient = Color3.fromRGB(46, 60, 92),
		ColorShiftTop = Color3.fromRGB(152, 184, 238),
		ColorShiftBottom = Color3.fromRGB(22, 26, 42),
		EnvironmentDiffuseScale = 0.50,
		EnvironmentSpecularScale = 0.92,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.48,
			Offset = 0.10,
			Color = Color3.fromRGB(82, 104, 142),
			Decay = Color3.fromRGB(30, 38, 60),
			Glare = 0.12,
			Haze = 3.0,
			StartDistance = 14,
		},
		Bloom = { Intensity = 0.36, Size = 22, Threshold = 1.10 },
		ColorCorrection = { Brightness = -0.02, Contrast = 0.18, Saturation = -0.10, TintColor = Color3.fromRGB(228, 238, 255) },
		SunRays = { Intensity = 0.05, Spread = 0.48 },
		DepthOfField = { Enabled = false, FocusDistance = 28, InFocusRadius = 26, FarIntensity = 0.14, NearIntensity = 0 },
	},
	GoldenMeadow = {
		LightingStyle = "Soft",
		ClockTime = 16.9,
		GeographicLatitude = 32,
		Brightness = 2.95,
		ExposureCompensation = 0.06,
		Ambient = Color3.fromRGB(98, 92, 108),
		OutdoorAmbient = Color3.fromRGB(156, 138, 128),
		ColorShiftTop = Color3.fromRGB(255, 214, 142),
		ColorShiftBottom = Color3.fromRGB(108, 114, 142),
		EnvironmentDiffuseScale = 0.92,
		EnvironmentSpecularScale = 0.78,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.28,
			Offset = 0.26,
			Color = Color3.fromRGB(246, 212, 174),
			Decay = Color3.fromRGB(148, 124, 136),
			Glare = 0.32,
			Haze = 1.5,
			StartDistance = 32,
		},
		Bloom = { Intensity = 0.34, Size = 22, Threshold = 1.22 },
		ColorCorrection = { Brightness = 0.03, Contrast = 0.10, Saturation = 0.14, TintColor = Color3.fromRGB(255, 248, 236) },
		SunRays = { Intensity = 0.14, Spread = 0.68 },
		DepthOfField = { Enabled = false, FocusDistance = 42, InFocusRadius = 40, FarIntensity = 0.10, NearIntensity = 0 },
	},
	ArcadeCrisp = {
		LightingStyle = "Soft",
		ClockTime = 13.6,
		GeographicLatitude = 22,
		Brightness = 3.1,
		ExposureCompensation = 0.02,
		Ambient = Color3.fromRGB(96, 108, 132),
		OutdoorAmbient = Color3.fromRGB(142, 158, 184),
		ColorShiftTop = Color3.fromRGB(255, 250, 236),
		ColorShiftBottom = Color3.fromRGB(108, 132, 168),
		EnvironmentDiffuseScale = 0.95,
		EnvironmentSpecularScale = 0.70,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.18,
			Offset = 0.38,
			Color = Color3.fromRGB(192, 226, 255),
			Decay = Color3.fromRGB(122, 164, 214),
			Glare = 0.10,
			Haze = 0.8,
			StartDistance = 54,
		},
		Bloom = { Intensity = 0.24, Size = 18, Threshold = 1.32 },
		ColorCorrection = { Brightness = 0.02, Contrast = 0.10, Saturation = 0.16, TintColor = Color3.fromRGB(255, 254, 250) },
		SunRays = { Intensity = 0.05, Spread = 0.45 },
		DepthOfField = { Enabled = false, FocusDistance = 55, InFocusRadius = 55, FarIntensity = 0.06, NearIntensity = 0 },
	},
	BackroomsFluorescent = {
		LightingStyle = "Realistic",
		ClockTime = 0.0,
		GeographicLatitude = 45,
		Brightness = 0.65,
		ExposureCompensation = -0.04,
		Ambient = Color3.fromRGB(92, 88, 62),
		OutdoorAmbient = Color3.fromRGB(78, 76, 54),
		ColorShiftTop = Color3.fromRGB(224, 214, 156),
		ColorShiftBottom = Color3.fromRGB(64, 60, 42),
		EnvironmentDiffuseScale = 0.38,
		EnvironmentSpecularScale = 0.55,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.56,
			Offset = 0.06,
			Color = Color3.fromRGB(122, 118, 86),
			Decay = Color3.fromRGB(62, 60, 42),
			Glare = 0.0,
			Haze = 3.4,
			StartDistance = 10,
		},
		Bloom = { Intensity = 0.34, Size = 20, Threshold = 1.05 },
		ColorCorrection = { Brightness = -0.02, Contrast = 0.16, Saturation = -0.18, TintColor = Color3.fromRGB(246, 244, 218) },
		SunRays = { Intensity = 0.0, Spread = 0.2 },
		DepthOfField = { Enabled = false, FocusDistance = 18, InFocusRadius = 20, FarIntensity = 0.12, NearIntensity = 0 },
	},
	OrbitalStation = {
		LightingStyle = "Realistic",
		ClockTime = 11.2,
		GeographicLatitude = 18,
		Brightness = 2.1,
		ExposureCompensation = 0.05,
		Ambient = Color3.fromRGB(34, 42, 58),
		OutdoorAmbient = Color3.fromRGB(58, 72, 98),
		ColorShiftTop = Color3.fromRGB(204, 226, 255),
		ColorShiftBottom = Color3.fromRGB(24, 30, 44),
		EnvironmentDiffuseScale = 0.62,
		EnvironmentSpecularScale = 1.0,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.24,
			Offset = 0.15,
			Color = Color3.fromRGB(118, 152, 206),
			Decay = Color3.fromRGB(28, 38, 62),
			Glare = 0.14,
			Haze = 1.2,
			StartDistance = 26,
		},
		Bloom = { Intensity = 0.54, Size = 24, Threshold = 1.02 },
		ColorCorrection = { Brightness = 0.0, Contrast = 0.18, Saturation = 0.04, TintColor = Color3.fromRGB(238, 246, 255) },
		SunRays = { Intensity = 0.06, Spread = 0.45 },
		DepthOfField = { Enabled = false, FocusDistance = 32, InFocusRadius = 32, FarIntensity = 0.1, NearIntensity = 0 },
	},
	ComicDaylight = {
		LightingStyle = "Soft",
		ClockTime = 13.8,
		GeographicLatitude = 26,
		Brightness = 3.2,
		ExposureCompensation = 0.08,
		Ambient = Color3.fromRGB(88, 94, 122),
		OutdoorAmbient = Color3.fromRGB(128, 146, 178),
		ColorShiftTop = Color3.fromRGB(255, 246, 212),
		ColorShiftBottom = Color3.fromRGB(76, 86, 124),
		EnvironmentDiffuseScale = 0.85,
		EnvironmentSpecularScale = 0.65,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.20,
			Offset = 0.30,
			Color = Color3.fromRGB(168, 214, 255),
			Decay = Color3.fromRGB(108, 154, 222),
			Glare = 0.15,
			Haze = 0.8,
			StartDistance = 42,
		},
		Bloom = { Intensity = 0.32, Size = 18, Threshold = 1.18 },
		ColorCorrection = { Brightness = 0.03, Contrast = 0.16, Saturation = 0.24, TintColor = Color3.fromRGB(255, 252, 244) },
		SunRays = { Intensity = 0.08, Spread = 0.50 },
		DepthOfField = { Enabled = false, FocusDistance = 40, InFocusRadius = 40, FarIntensity = 0.08, NearIntensity = 0 },
	},
	KingdomSunlit = {
		LightingStyle = "Realistic",
		ClockTime = 15.6,
		GeographicLatitude = 40,
		Brightness = 3.0,
		ExposureCompensation = 0.04,
		Ambient = Color3.fromRGB(68, 72, 86),
		OutdoorAmbient = Color3.fromRGB(116, 124, 142),
		ColorShiftTop = Color3.fromRGB(255, 226, 178),
		ColorShiftBottom = Color3.fromRGB(58, 66, 84),
		EnvironmentDiffuseScale = 0.88,
		EnvironmentSpecularScale = 0.92,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.28,
			Offset = 0.24,
			Color = Color3.fromRGB(196, 214, 238),
			Decay = Color3.fromRGB(108, 124, 152),
			Glare = 0.26,
			Haze = 1.4,
			StartDistance = 30,
		},
		Bloom = { Intensity = 0.34, Size = 20, Threshold = 1.22 },
		ColorCorrection = { Brightness = 0.02, Contrast = 0.12, Saturation = 0.08, TintColor = Color3.fromRGB(255, 248, 236) },
		SunRays = { Intensity = 0.14, Spread = 0.62 },
		DepthOfField = { Enabled = true, FocusDistance = 36, InFocusRadius = 38, FarIntensity = 0.10, NearIntensity = 0 },
	},
	JadeMist = {
		LightingStyle = "Soft",
		ClockTime = 7.4,
		GeographicLatitude = 30,
		Brightness = 2.2,
		ExposureCompensation = 0.10,
		Ambient = Color3.fromRGB(48, 74, 72),
		OutdoorAmbient = Color3.fromRGB(84, 118, 114),
		ColorShiftTop = Color3.fromRGB(218, 250, 236),
		ColorShiftBottom = Color3.fromRGB(38, 62, 62),
		EnvironmentDiffuseScale = 0.78,
		EnvironmentSpecularScale = 0.82,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.38,
			Offset = 0.20,
			Color = Color3.fromRGB(148, 206, 192),
			Decay = Color3.fromRGB(64, 108, 102),
			Glare = 0.22,
			Haze = 2.4,
			StartDistance = 20,
		},
		Bloom = { Intensity = 0.44, Size = 22, Threshold = 1.10 },
		ColorCorrection = { Brightness = 0.02, Contrast = 0.12, Saturation = 0.08, TintColor = Color3.fromRGB(238, 255, 248) },
		SunRays = { Intensity = 0.12, Spread = 0.68 },
		DepthOfField = { Enabled = true, FocusDistance = 32, InFocusRadius = 34, FarIntensity = 0.14, NearIntensity = 0 },
	},
	DesertMirage = {
		LightingStyle = "Realistic",
		ClockTime = 16.4,
		GeographicLatitude = 22,
		Brightness = 3.4,
		ExposureCompensation = -0.04,
		Ambient = Color3.fromRGB(92, 74, 54),
		OutdoorAmbient = Color3.fromRGB(148, 118, 86),
		ColorShiftTop = Color3.fromRGB(255, 214, 148),
		ColorShiftBottom = Color3.fromRGB(92, 62, 42),
		EnvironmentDiffuseScale = 0.86,
		EnvironmentSpecularScale = 0.88,
		GlobalShadows = true,
		Atmosphere = {
			Density = 0.36,
			Offset = 0.16,
			Color = Color3.fromRGB(232, 192, 138),
			Decay = Color3.fromRGB(154, 102, 58),
			Glare = 0.42,
			Haze = 2.6,
			StartDistance = 22,
		},
		Bloom = { Intensity = 0.38, Size = 22, Threshold = 1.18 },
		ColorCorrection = { Brightness = 0.0, Contrast = 0.14, Saturation = 0.10, TintColor = Color3.fromRGB(255, 242, 222) },
		SunRays = { Intensity = 0.16, Spread = 0.72 },
		DepthOfField = { Enabled = true, FocusDistance = 34, InFocusRadius = 36, FarIntensity = 0.12, NearIntensity = 0 },
	},
})

local function ensureChild<T>(parent: Instance, className: string, name: string): T
	local existing = parent:FindFirstChild(name)
	if existing and existing:IsA(className) then
		return existing :: any
	end
	local inst = Instance.new(className)
	inst.Name = name
	inst.Parent = parent
	return inst :: any
end

local function applyLightingStyle(styleName: string)
	-- Prefer 2026 Lighting.LightingStyle; fall back safely on older builds
	local ok = pcall(function()
		local styleEnum = (Enum :: any).LightingStyle
		if styleEnum and styleEnum[styleName] then
			(Lighting :: any).LightingStyle = styleEnum[styleName]
		end
	end)
	if not ok then
		pcall(function()
			(Lighting :: any).Technology = if styleName == "Realistic" then Enum.Technology.Future else Enum.Technology.ShadowMap
		end)
	end
end

function LightingRig.Apply(presetName: string): MoodPreset
	local preset = (LightingRig.Presets :: { [string]: MoodPreset })[presetName]
	assert(preset ~= nil, `Unknown LightingRig preset: {presetName}`)

	applyLightingStyle(preset.LightingStyle)
	Lighting.ClockTime = preset.ClockTime
	Lighting.GeographicLatitude = preset.GeographicLatitude
	Lighting.Brightness = preset.Brightness
	Lighting.ExposureCompensation = preset.ExposureCompensation
	Lighting.Ambient = preset.Ambient
	Lighting.OutdoorAmbient = preset.OutdoorAmbient
	Lighting.ColorShift_Top = preset.ColorShiftTop
	Lighting.ColorShift_Bottom = preset.ColorShiftBottom
	Lighting.EnvironmentDiffuseScale = preset.EnvironmentDiffuseScale
	Lighting.EnvironmentSpecularScale = preset.EnvironmentSpecularScale
	Lighting.GlobalShadows = preset.GlobalShadows

	local atmo = ensureChild(Lighting, "Atmosphere", "ForgeAtmosphere") :: Atmosphere
	atmo.Density = preset.Atmosphere.Density
	atmo.Offset = preset.Atmosphere.Offset
	atmo.Color = preset.Atmosphere.Color
	atmo.Decay = preset.Atmosphere.Decay
	atmo.Glare = preset.Atmosphere.Glare
	atmo.Haze = preset.Atmosphere.Haze
	if preset.Atmosphere.StartDistance ~= nil then
		pcall(function()
			(atmo :: any).StartDistance = preset.Atmosphere.StartDistance
		end)
	end

	local bloom = ensureChild(Lighting, "BloomEffect", "ForgeBloom") :: BloomEffect
	bloom.Intensity = preset.Bloom.Intensity
	bloom.Size = preset.Bloom.Size
	bloom.Threshold = preset.Bloom.Threshold

	local cc = ensureChild(Lighting, "ColorCorrectionEffect", "ForgeColorCorrection") :: ColorCorrectionEffect
	cc.Brightness = preset.ColorCorrection.Brightness
	cc.Contrast = preset.ColorCorrection.Contrast
	cc.Saturation = preset.ColorCorrection.Saturation
	cc.TintColor = preset.ColorCorrection.TintColor

	local rays = ensureChild(Lighting, "SunRaysEffect", "ForgeSunRays") :: SunRaysEffect
	rays.Intensity = preset.SunRays.Intensity
	rays.Spread = preset.SunRays.Spread

	local dof = ensureChild(Lighting, "DepthOfFieldEffect", "ForgeDepthOfField") :: DepthOfFieldEffect
	dof.Enabled = preset.DepthOfField.Enabled
	dof.FocusDistance = preset.DepthOfField.FocusDistance
	dof.InFocusRadius = preset.DepthOfField.InFocusRadius
	dof.FarIntensity = preset.DepthOfField.FarIntensity
	dof.NearIntensity = preset.DepthOfField.NearIntensity

	return preset
end

function LightingRig.Transition(presetName: string, duration: number)
	local preset = (LightingRig.Presets :: { [string]: MoodPreset })[presetName]
	assert(preset ~= nil, `Unknown LightingRig preset: {presetName}`)
	local info = TweenInfo.new(math.max(0.05, duration), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	applyLightingStyle(preset.LightingStyle)
	TweenService:Create(Lighting, info, {
		ClockTime = preset.ClockTime,
		Brightness = preset.Brightness,
		ExposureCompensation = preset.ExposureCompensation,
		Ambient = preset.Ambient,
		OutdoorAmbient = preset.OutdoorAmbient,
		EnvironmentDiffuseScale = preset.EnvironmentDiffuseScale,
		EnvironmentSpecularScale = preset.EnvironmentSpecularScale,
	}):Play()

	local atmo = ensureChild(Lighting, "Atmosphere", "ForgeAtmosphere") :: Atmosphere
	TweenService:Create(atmo, info, {
		Density = preset.Atmosphere.Density,
		Offset = preset.Atmosphere.Offset,
		Color = preset.Atmosphere.Color,
		Decay = preset.Atmosphere.Decay,
		Haze = preset.Atmosphere.Haze,
	}):Play()
end

return LightingRig
