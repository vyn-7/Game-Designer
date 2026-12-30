--!strict
-- Safe DataStoreService persistence starter using UpdateAsync, exponential backoff retries,
-- BindToClose flushing, schema merging, and leaderstats synchronization.

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

export type PlayerProfile = {
	Gold: number,
	Level: number,
	XP: number,
	Version: number,
}

local DataKit = {}

local STORE_NAME = "GameForgePlayerProfiles_v1"
local DEFAULT_PROFILE: PlayerProfile = table.freeze({
	Gold = 100,
	Level = 1,
	XP = 0,
	Version = 1,
})

local profiles: { [number]: PlayerProfile } = {}
local started = false

local function cloneDefaults(): PlayerProfile
	return {
		Gold = DEFAULT_PROFILE.Gold,
		Level = DEFAULT_PROFILE.Level,
		XP = DEFAULT_PROFILE.XP,
		Version = DEFAULT_PROFILE.Version,
	}
end

local function sanitizeNumber(val: any, fallback: number, minVal: number): number
	if typeof(val) ~= "number" or val ~= val or math.abs(val) == math.huge then
		return fallback
	end
	return math.max(minVal, math.floor(val))
end

local function reconcile(raw: any): PlayerProfile
	local out = cloneDefaults()
	if typeof(raw) == "table" then
		out.Gold = sanitizeNumber(raw.Gold, out.Gold, 0)
		out.Level = sanitizeNumber(raw.Level, out.Level, 1)
		out.XP = sanitizeNumber(raw.XP, out.XP, 0)
	end
	return out
end

local function retryAsync<T>(attempts: number, fn: () -> T): (boolean, T?)
	local waitSec = 0.6
	for attempt = 1, attempts do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		if attempt < attempts then
			task.wait(waitSec)
			waitSec *= 2
		end
	end
	return false, nil
end

local function syncLeaderstats(player: Player, profile: PlayerProfile)
	local folder = player:FindFirstChild("leaderstats")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "leaderstats"
		folder.Parent = player
	end

	local function setInt(name: string, value: number)
		local existing = folder:FindFirstChild(name)
		if existing and existing:IsA("IntValue") then
			existing.Value = value
			return
		end
		local iv = Instance.new("IntValue")
		iv.Name = name
		iv.Value = value
		iv.Parent = folder
	end

	setInt("Gold", profile.Gold)
	setInt("Level", profile.Level)
end

local function loadPlayer(player: Player)
	local key = `Player_{player.UserId}`
	local storeOk, store = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	end)

	local profile = cloneDefaults()
	if storeOk and store then
		local ok, raw = retryAsync(3, function()
			return store:GetAsync(key)
		end)
		if ok then
			profile = reconcile(raw)
		end
	end

	if not player.Parent then
		return
	end
	profiles[player.UserId] = profile
	syncLeaderstats(player, profile)
end

local function saveUserId(userId: number)
	local profile = profiles[userId]
	if not profile then
		return
	end
	local storeOk, store = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	end)
	if not storeOk or not store then
		return
	end
	local key = `Player_{userId}`
	local snapshot = reconcile(profile)
	retryAsync(3, function()
		return store:UpdateAsync(key, function(oldData: any)
			local merged = reconcile(oldData)
			merged.Gold = snapshot.Gold
			merged.Level = math.max(merged.Level, snapshot.Level)
			merged.XP = snapshot.XP
			return merged
		end)
	end)
end

function DataKit.GetProfile(player: Player): PlayerProfile?
	return profiles[player.UserId]
end

function DataKit.AddGold(player: Player, amount: number): boolean
	if typeof(amount) ~= "number" or amount ~= amount or math.abs(amount) == math.huge then
		return false
	end
	local profile = profiles[player.UserId]
	if not profile then
		return false
	end
	local nextGold = profile.Gold + math.floor(amount)
	if nextGold < 0 then
		return false
	end
	profile.Gold = nextGold
	syncLeaderstats(player, profile)
	return true
end

function DataKit.AddXP(player: Player, amount: number)
	if typeof(amount) ~= "number" or amount <= 0 or amount ~= amount or amount == math.huge then
		return
	end
	local profile = profiles[player.UserId]
	if not profile then
		return
	end
	profile.XP += math.floor(amount)
	while profile.XP >= profile.Level * 100 do
		profile.XP -= profile.Level * 100
		profile.Level += 1
	end
	syncLeaderstats(player, profile)
end

function DataKit.StartServer()
	if started or not RunService:IsServer() then
		return
	end
	started = true

	Players.PlayerAdded:Connect(function(player: Player)
		task.spawn(loadPlayer, player)
	end)
	for _, player in Players:GetPlayers() do
		task.spawn(loadPlayer, player)
	end

	Players.PlayerRemoving:Connect(function(player: Player)
		saveUserId(player.UserId)
		profiles[player.UserId] = nil
	end)

	game:BindToClose(function()
		if RunService:IsStudio() then
			return
		end
		for userId in profiles do
			saveUserId(userId)
		end
	end)
end

return DataKit
