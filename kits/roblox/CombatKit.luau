--!strict
-- Server-authoritative combat validation, cooldowns, raycast verification & knockback kit.
-- Clients only request attacks; the server validates range, cooldown, NaN/Inf, and line of sight.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

export type WeaponSpec = {
	Id: string,
	Damage: number,
	Range: number,
	Cooldown: number,
	Knockback: number,
	Palette: string?,
}

local CombatKit = {}

local REMOTE_NAME = "ForgeCombatEvent"
local weapons: { [string]: WeaponSpec } = {
	default_melee = { Id = "default_melee", Damage = 24, Range = 12, Cooldown = 0.42, Knockback = 36, Palette = "fire" },
	default_rifle = { Id = "default_rifle", Damage = 18, Range = 180, Cooldown = 0.14, Knockback = 14, Palette = "cyber" },
}
local lastSwingByUser: { [number]: number } = {}
local started = false

local function isFiniteVector(v: any): boolean
	if typeof(v) ~= "Vector3" then
		return false
	end
	local vec = v :: Vector3
	return vec.X == vec.X and vec.Y == vec.Y and vec.Z == vec.Z
		and math.abs(vec.X) < 1e6 and math.abs(vec.Y) < 1e6 and math.abs(vec.Z) < 1e6
end

function CombatKit.RegisterWeapon(spec: WeaponSpec)
	weapons[spec.Id] = spec
end

function CombatKit.GetOrCreateRemote(): RemoteEvent
	local existing = ReplicatedStorage:FindFirstChild(REMOTE_NAME)
	if existing and existing:IsA("RemoteEvent") then
		return existing
	end
	local ev = Instance.new("RemoteEvent")
	ev.Name = REMOTE_NAME
	ev.Parent = ReplicatedStorage
	return ev
end

function CombatKit.StartServer()
	if started or not RunService:IsServer() then
		return
	end
	started = true
	local remote = CombatKit.GetOrCreateRemote()

	Players.PlayerRemoving:Connect(function(player: Player)
		lastSwingByUser[player.UserId] = nil
	end)

	remote.OnServerEvent:Connect(function(player: Player, weaponId: any, aimPoint: any)
		if typeof(weaponId) ~= "string" or not isFiniteVector(aimPoint) then
			return
		end
		local spec = weapons[weaponId]
		if not spec then
			return
		end

		local now = os.clock()
		local prev = lastSwingByUser[player.UserId] or 0
		if now - prev < spec.Cooldown * 0.90 then
			return
		end
		lastSwingByUser[player.UserId] = now

		local character = player.Character
		if not character then
			return
		end
		local root = character:FindFirstChild("HumanoidRootPart")
		local hum = character:FindFirstChildOfClass("Humanoid")
		if not root or not root:IsA("BasePart") or not hum or hum.Health <= 0 then
			return
		end

		local origin = root.Position + Vector3.new(0, 1.5, 0)
		local delta = (aimPoint :: Vector3) - origin
		if delta.Magnitude < 1e-3 then
			return
		end
		local direction = delta.Unit * spec.Range

		local rayParams = RaycastParams.new()
		rayParams.FilterType = Enum.RaycastFilterType.Exclude
		rayParams.FilterDescendantsInstances = { character }

		local hit = workspace:Raycast(origin, direction, rayParams)
		if not hit then
			remote:FireAllClients("Miss", player.UserId, spec.Id, origin + direction)
			return
		end

		local hitModel = hit.Instance:FindFirstAncestorOfClass("Model")
		local targetHum = if hitModel then hitModel:FindFirstChildOfClass("Humanoid") else nil
		if targetHum and targetHum.Health > 0 then
			targetHum:TakeDamage(spec.Damage)
			local targetRoot = if hitModel then hitModel:FindFirstChild("HumanoidRootPart") else nil
			if targetRoot and targetRoot:IsA("BasePart") and spec.Knockback > 0 then
				local push = (delta.Unit + Vector3.new(0, 0.25, 0)).Unit * (spec.Knockback * targetRoot.AssemblyMass)
				targetRoot:ApplyImpulse(push)
			end
			remote:FireAllClients("Hit", player.UserId, spec.Id, hit.Position, hit.Normal, spec.Palette or "fire")
		else
			remote:FireAllClients("WorldHit", player.UserId, spec.Id, hit.Position, hit.Normal, spec.Palette or "fire")
		end
	end)
end

function CombatKit.RequestAttack(weaponId: string, aimPoint: Vector3)
	if not RunService:IsClient() then
		return
	end
	local remote = ReplicatedStorage:WaitForChild(REMOTE_NAME) :: RemoteEvent
	remote:FireServer(weaponId, aimPoint)
end

return CombatKit
