--!strict
-- CollectionService + ProximityPrompt interactable binder snapped to Forge Socket_Interact attachments.

local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

export type InteractHandler = (player: Player, target: Instance) -> ()

local InteractKit = {}

local TAG = "ForgeInteractable"
local handlers: { [string]: InteractHandler } = {}
local cooldowns: { [string]: number } = {}
local started = false

local function findPromptParent(target: Instance): Instance?
	local socket = target:FindFirstChild("Socket_Interact", true)
	if socket and socket:IsA("Attachment") then
		return socket
	end
	if target:IsA("BasePart") then
		return target
	end
	if target:IsA("Model") then
		return target.PrimaryPart or target:FindFirstChildWhichIsA("BasePart", true)
	end
	return nil
end

local function bindInstance(target: Instance)
	local host = findPromptParent(target)
	if not host then
		return
	end
	local existing = host:FindFirstChild("ForgePrompt")
	local prompt: ProximityPrompt
	if existing and existing:IsA("ProximityPrompt") then
		prompt = existing
	else
		prompt = Instance.new("ProximityPrompt")
		prompt.Name = "ForgePrompt"
		prompt.ActionText = (target:GetAttribute("ForgeActionText") :: string?) or "Interact"
		prompt.ObjectText = (target:GetAttribute("ForgeObjectText") :: string?) or target.Name
		prompt.MaxActivationDistance = (target:GetAttribute("ForgeRange") :: number?) or 10
		prompt.HoldDuration = (target:GetAttribute("ForgeHold") :: number?) or 0.15
		prompt.RequiresLineOfSight = false
		prompt.Parent = host
	end

	prompt.Triggered:Connect(function(player: Player)
		local character = player.Character
		local root = if character then character:FindFirstChild("HumanoidRootPart") else nil
		if not root or not root:IsA("BasePart") then
			return
		end

		local targetPos = if host:IsA("Attachment")
			then host.WorldPosition
			elseif host:IsA("BasePart") then host.Position
			else root.Position
		if (root.Position - targetPos).Magnitude > (prompt.MaxActivationDistance + 4) then
			return
		end

		local cd = (target:GetAttribute("ForgeCooldown") :: number?) or 0.8
		local key = `{player.UserId}:{target:GetDebugId()}`
		local now = os.clock()
		if (cooldowns[key] or 0) > now then
			return
		end
		cooldowns[key] = now + cd

		local kind = (target:GetAttribute("ForgeKind") :: string?) or "default"
		local fn = handlers[kind] or handlers.default
		if fn then
			fn(player, target)
		end
	end)
end

function InteractKit.RegisterHandler(kind: string, handler: InteractHandler)
	handlers[kind] = handler
end

function InteractKit.StartServer()
	if started or not RunService:IsServer() then
		return
	end
	started = true
	for _, inst in CollectionService:GetTagged(TAG) do
		bindInstance(inst)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(bindInstance)
end

return InteractKit
