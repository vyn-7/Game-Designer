--!strict
-- Outcome-neutral, toggleable client camera feel: damped rotational trauma,
-- counter-directional hit kick, and crisp FOV punch bound to RenderStep.

local RunService = game:GetService("RunService")

local CameraFeel = {}

local BIND_NAME = "ForgeCameraFeel"
local enabled = true
local bound = false
local trauma = 0
local kickOffset = Vector3.zero
local kickVelocity = Vector3.zero
local fovBoost = 0
local baseFov: number? = nil
local elapsed = 0

function CameraFeel.SetEnabled(isEnabled: boolean)
	enabled = isEnabled
	if not isEnabled then
		trauma = 0
		kickOffset = Vector3.zero
		kickVelocity = Vector3.zero
		fovBoost = 0
	end
end

function CameraFeel.Kick(worldDirection: Vector3, strength: number?, traumaAdd: number?, fovPulse: number?)
	if not enabled then
		return
	end
	local dir = if worldDirection.Magnitude > 1e-4 then worldDirection.Unit else Vector3.new(0, 0, 1)
	local cam = workspace.CurrentCamera
	local localDir = if cam then cam.CFrame:VectorToObjectSpace(dir) else dir
	local mag = strength or 0.45
	-- Counter-directional kick in camera-local space (brief, small, snaps back cleanly)
	kickVelocity -= localDir * (mag * 18)
	trauma = math.clamp(trauma + (traumaAdd or 0.25), 0, 1)
	fovBoost = math.clamp(fovBoost + (fovPulse or 2.5), -6, 10)
end

function CameraFeel.Start()
	if bound then
		return
	end
	bound = true
	RunService:BindToRenderStep(BIND_NAME, Enum.RenderPriority.Camera.Value + 5, function(dt: number)
		local cam = workspace.CurrentCamera
		if not cam or not enabled then
			return
		end
		if baseFov == nil then
			baseFov = cam.FieldOfView
		end
		local step = math.min(dt, 0.05)
		elapsed += step

		-- Critically damped spring return for kick offset
		local stiffness = 220
		local damping = 26
		local accel = -kickOffset * stiffness - kickVelocity * damping
		kickVelocity += accel * step
		kickOffset += kickVelocity * step

		-- Exponential decay for trauma and FOV pulse
		trauma = math.max(0, trauma - step * 2.4)
		fovBoost *= math.exp(-step * 14)

		local shake = trauma * trauma
		local rx = math.noise(elapsed * 26, 1.3) * 0.032 * shake
		local ry = math.noise(elapsed * 26, 7.9) * 0.032 * shake
		local rz = math.noise(elapsed * 26, 15.1) * 0.045 * shake

		if shake > 1e-4 or kickOffset.Magnitude > 1e-4 then
			cam.CFrame = cam.CFrame * CFrame.new(kickOffset) * CFrame.Angles(rx, ry, rz)
		end
		if baseFov then
			cam.FieldOfView = baseFov + fovBoost
		end
	end)
end

function CameraFeel.Stop()
	if not bound then
		return
	end
	bound = false
	RunService:UnbindFromRenderStep(BIND_NAME)
	local cam = workspace.CurrentCamera
	if cam and baseFov then
		cam.FieldOfView = baseFov
	end
	baseFov = nil
end

return CameraFeel
