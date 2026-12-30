--!strict
-- Spatial 3D & 2D game audio kit wired to Game-Forge procedural SFX & ambience packs.

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

export type SoundRegistry = {
	weapon_fire: string?,
	melee_slash: string?,
	impact_hit: string?,
	explosion_heavy: string?,
	magic_cast: string?,
	footstep_01: string?,
	footstep_02: string?,
	jump_whoosh: string?,
	ui_hover: string?,
	ui_click: string?,
	loot_pickup: string?,
	level_up: string?,
	ambience_loop: string?,
	[string]: string?,
}

local AudioKit = {}

local registry: SoundRegistry = {}
local activeAmbience: Sound? = nil
local rng = Random.new()

local function getOrCreateGroup(name: string): SoundGroup
	local existing = SoundService:FindFirstChild(name)
	if existing and existing:IsA("SoundGroup") then
		return existing
	end
	local group = Instance.new("SoundGroup")
	group.Name = name
	group.Volume = 1
	group.Parent = SoundService
	return group
end

function AudioKit.Configure(ids: SoundRegistry)
	for key, assetId in ids do
		if typeof(assetId) == "string" and assetId ~= "" then
			registry[key] = assetId
		end
	end
end

function AudioKit.SetGroupVolume(groupName: string, volume: number)
	local group = getOrCreateGroup(groupName)
	group.Volume = math.clamp(volume, 0, 2)
end

function AudioKit.Play2D(soundName: string, volume: number?, pitchJitter: number?): Sound?
	local assetId = registry[soundName]
	if not assetId or assetId == "" then
		return nil
	end
	local jitter = pitchJitter or 0.04
	local sound = Instance.new("Sound")
	sound.Name = `Forge2D_{soundName}`
	sound.SoundId = assetId
	sound.Volume = math.clamp(volume or 0.72, 0, 2)
	sound.PlaybackSpeed = 1 + rng:NextNumber(-jitter, jitter)
	sound.SoundGroup = getOrCreateGroup("ForgeUI")
	sound.Parent = SoundService
	sound:Play()
	sound.Ended:Once(function()
		sound:Destroy()
	end)
	return sound
end

function AudioKit.PlayOn(
	soundName: string,
	target: Instance,
	volume: number?,
	pitchJitter: number?,
	rollOffMax: number?
): Sound?
	local assetId = registry[soundName]
	if not assetId or assetId == "" then
		return nil
	end
	local jitter = pitchJitter or 0.06
	local sound = Instance.new("Sound")
	sound.Name = `Forge3D_{soundName}`
	sound.SoundId = assetId
	sound.Volume = math.clamp(volume or 0.80, 0, 2)
	sound.PlaybackSpeed = 1 + rng:NextNumber(-jitter, jitter)
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 8
	sound.RollOffMaxDistance = rollOffMax or 90
	sound.SoundGroup = getOrCreateGroup("ForgeSFX")
	sound.Parent = target
	sound:Play()
	sound.Ended:Once(function()
		sound:Destroy()
	end)
	return sound
end

function AudioKit.PlayAt(
	soundName: string,
	worldPosition: Vector3,
	volume: number?,
	pitchJitter: number?,
	rollOffMax: number?
): Sound?
	local assetId = registry[soundName]
	if not assetId or assetId == "" then
		return nil
	end
	local anchor = Instance.new("Attachment")
	anchor.Name = `ForgeAudioPos_{soundName}`
	anchor.WorldPosition = worldPosition
	anchor.Parent = workspace.Terrain

	local sound = AudioKit.PlayOn(soundName, anchor, volume, pitchJitter, rollOffMax)
	if sound then
		sound.Ended:Once(function()
			anchor:Destroy()
		end)
	else
		anchor:Destroy()
	end
	return sound
end

function AudioKit.StartAmbience(soundName: string?, targetVolume: number?, fadeSeconds: number?)
	local key = soundName or "ambience_loop"
	local assetId = registry[key]
	if not assetId or assetId == "" then
		return
	end
	AudioKit.StopAmbience(fadeSeconds or 0.6)
	local sound = Instance.new("Sound")
	sound.Name = `ForgeAmbience_{key}`
	sound.SoundId = assetId
	sound.Looped = true
	sound.Volume = 0
	sound.SoundGroup = getOrCreateGroup("ForgeAmbience")
	sound.Parent = SoundService
	sound:Play()
	activeAmbience = sound

	local goal = math.clamp(targetVolume or 0.35, 0, 1.5)
	TweenService:Create(sound, TweenInfo.new(fadeSeconds or 1.0, Enum.EasingStyle.Sine), { Volume = goal }):Play()
end

function AudioKit.StopAmbience(fadeSeconds: number?)
	local current = activeAmbience
	if not current then
		return
	end
	activeAmbience = nil
	local dur = fadeSeconds or 0.6
	local tween = TweenService:Create(current, TweenInfo.new(dur, Enum.EasingStyle.Sine), { Volume = 0 })
	tween:Play()
	tween.Completed:Once(function()
		current:Stop()
		current:Destroy()
	end)
end

return AudioKit
