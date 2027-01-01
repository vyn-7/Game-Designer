--!strict
-- Game-Forge Procedural R15/R6 Combat Cast & Target Hit-Reaction Animator (`ForgeCombatAnimator`).
-- Drives zero-upload Motor6D and AnimationConstraint choreography on standard Roblox avatars (R15 or R6)
-- and spawns/animates stylized articulated Combat Target Dummies so combat VFX sequences ALWAYS
-- feature genuine casting poses, anticipation crouches, release lunges, and target hit-reactions.

local RunService = game:GetService("RunService")

local ForgeCombatAnimator = {}

export type PoseKeyframe = {
	t: number,
	easing: string?,
	rootPos: { number }?, -- {x, y, z} studs local offset
	rootRot: { number }?, -- {pitchDeg, yawDeg, rollDeg}
	torso: { number }?,   -- upper torso bend/twist
	head: { number }?,
	armR: { number }?,
	forearmR: { number }?,
	armL: { number }?,
	forearmL: { number }?,
	legR: { number }?,
	shinR: { number }?,
	legL: { number }?,
	shinL: { number }?,
}

export type JointHandle = Motor6D | AnimationConstraint

export type RigJoints = {
	isR15: boolean,
	root: JointHandle?,
	waist: JointHandle?,
	neck: JointHandle?,
	armR: JointHandle?,
	forearmR: JointHandle?,
	armL: JointHandle?,
	forearmL: JointHandle?,
	legR: JointHandle?,
	shinR: JointHandle?,
	legL: JointHandle?,
	shinL: JointHandle?,
	ankleR: JointHandle?,
	ankleL: JointHandle?,
	original: { [JointHandle]: CFrame },
	kinematic: { [AnimationConstraint]: boolean },
}

local function ease(kind: string?, t: number): number
	local u = math.clamp(t, 0, 1)
	if kind == "OutExpo" then
		return if u >= 1 then 1 else 1 - math.pow(2, -10 * u)
	elseif kind == "OutQuint" then
		return 1 - math.pow(1 - u, 5)
	elseif kind == "OutCubic" then
		return 1 - math.pow(1 - u, 3)
	elseif kind == "InExpo" then
		return if u <= 0 then 0 else math.pow(2, 10 * (u - 1))
	elseif kind == "InQuad" then
		return u * u
	elseif kind == "InOutQuad" then
		return if u < 0.5 then 2 * u * u else 1 - math.pow(-2 * u + 2, 2) / 2
	elseif kind == "OutBack" then
		local c1 = 1.70158
		local c3 = c1 + 1
		return 1 + c3 * math.pow(u - 1, 3) + c1 * math.pow(u - 1, 2)
	end
	return u
end

local function v3(arr: { number }?): Vector3
	if type(arr) == "table" and #arr >= 3 then
		return Vector3.new(tonumber(arr[1]) or 0, tonumber(arr[2]) or 0, tonumber(arr[3]) or 0)
	end
	return Vector3.zero
end

local function degAngles(v: Vector3): CFrame
	if v.Magnitude < 1e-4 then
		return CFrame.identity
	end
	return CFrame.Angles(math.rad(v.X), math.rad(v.Y), math.rad(v.Z))
end

function ForgeCombatAnimator.DiscoverJoints(rig: Model): RigJoints
	local byName: { [string]: JointHandle } = {}
	for _, desc in rig:GetDescendants() do
		if desc:IsA("AnimationConstraint") or desc:IsA("Motor6D") then
			if desc:FindFirstAncestorOfClass("Model") == rig and not desc:FindFirstAncestorOfClass("Accessory") then
				if not byName[desc.Name] or desc:IsA("AnimationConstraint") then
					byName[desc.Name] = desc
				end
			end
		end
	end
	local isR15 = byName["Waist"] ~= nil or byName["RightShoulder"] ~= nil
	if isR15 then
		return {
			isR15 = true,
			root = byName["Root"] or byName["RootJoint"],
			ankleR = byName["RightAnkle"],
			ankleL = byName["LeftAnkle"],
			waist = byName["Waist"],
			neck = byName["Neck"],
			armR = byName["RightShoulder"],
			forearmR = byName["RightElbow"],
			armL = byName["LeftShoulder"],
			forearmL = byName["LeftElbow"],
			legR = byName["RightHip"],
			shinR = byName["RightKnee"],
			legL = byName["LeftHip"],
			shinL = byName["LeftKnee"],
			original = {},
			kinematic = {},
		}
	end
	-- R6 fallback joint mapping
	return {
		isR15 = false,
		root = byName["RootJoint"],
		waist = nil,
		neck = byName["Neck"],
		armR = byName["Right Shoulder"],
		forearmR = nil,
		armL = byName["Left Shoulder"],
		forearmL = nil,
		legR = byName["Right Hip"],
		shinR = nil,
		legL = byName["Left Hip"],
		shinL = nil,
		original = {},
		kinematic = {},
	}
end

-- Sample a sorted keyframe pose array at timestamp `t` with smooth per-segment easing
local function samplePose(keyframes: { PoseKeyframe }, t: number): { [string]: Vector3 }
	local zero = {
		rootPos = Vector3.zero,
		rootRot = Vector3.zero,
		torso = Vector3.zero,
		head = Vector3.zero,
		armR = Vector3.zero,
		forearmR = Vector3.zero,
		armL = Vector3.zero,
		forearmL = Vector3.zero,
		legR = Vector3.zero,
		shinR = Vector3.zero,
		legL = Vector3.zero,
		shinL = Vector3.zero,
	}
	local n = #keyframes
	if n == 0 then
		return zero
	end
	local kA = keyframes[1]
	local kB = keyframes[n]
	if t <= (tonumber(kA.t) or 0) then
		kB = kA
	elseif t >= (tonumber(kB.t) or 0) then
		kA = kB
	else
		for i = 1, n - 1 do
			local a = keyframes[i]
			local b = keyframes[i + 1]
			if t >= (tonumber(a.t) or 0) and t <= (tonumber(b.t) or 0) then
				kA = a
				kB = b
				break
			end
		end
	end
	local tA = tonumber(kA.t) or 0
	local tB = tonumber(kB.t) or tA
	local alpha = if tB > tA + 1e-4 then ease(kB.easing or "InOutQuad", (t - tA) / (tB - tA)) else 1.0

	local fields = { "rootPos", "rootRot", "torso", "head", "armR", "forearmR", "armL", "forearmL", "legR", "shinR", "legL", "shinL" }
	local out: { [string]: Vector3 } = {}
	for _, f in ipairs(fields) do
		local aVal = v3((kA :: any)[f])
		local bVal = v3((kB :: any)[f])
		out[f] = aVal:Lerp(bVal, alpha)
	end
	return out
end

function ForgeCombatAnimator.ApplyPose(joints: RigJoints, pose: { [string]: Vector3 }, blendWeight: number)
	local w = math.clamp(blendWeight, 0, 1)
	-- Author angles in the parent part's axes. R6 shoulders and hips have
	-- mirrored bind frames, so the same world-facing reach needs different local deltas.
	local function setDelta(joint: JointHandle?, delta: CFrame)
		if not joint or not joint.Parent then return end
		local basis: CFrame
		if joint:IsA("AnimationConstraint") then
			local attachment = joint.Attachment0
			if not attachment then return end
			basis = attachment.CFrame.Rotation
			if joints.kinematic[joint] == nil then
				joints.kinematic[joint] = joint.IsKinematic
			end
			joint.IsKinematic = true
		else
			basis = joint.C0.Rotation
		end
		local rest = joints.original[joint] or joint.Transform
		joints.original[joint] = rest
		joint.Transform = rest:Lerp(basis:Inverse() * delta * basis, w)
	end

	local function bounded(v: Vector3, pitch: number, yaw: number, roll: number): Vector3
		return Vector3.new(math.clamp(v.X, -pitch, pitch), math.clamp(v.Y, -yaw, yaw), math.clamp(v.Z, -roll, roll))
	end
	local torso = bounded(pose.torso, 35, 40, 25)
	local rotation = pose.rootRot
	local offset = pose.rootPos
	if not joints.isR15 then
		rotation += torso * 0.55
		-- Rigid legs cannot fold under a deep crouch.
		offset = Vector3.new(offset.X, math.max(offset.Y, -0.16), offset.Z)
	end
	setDelta(joints.root, CFrame.new(offset) * degAngles(rotation))
	setDelta(joints.waist, degAngles(torso))
	setDelta(joints.neck, degAngles(bounded(pose.head, 45, 65, 35)))

	local function side(suffix: string, arm: JointHandle?, elbow: JointHandle?, hip: JointHandle?, knee: JointHandle?, ankle: JointHandle?)
		local reach = pose["arm" .. suffix]
		-- Older timelines used negative elbow angles. Keep their bend magnitude.
		local bend = math.min(math.abs(pose["forearm" .. suffix].X), 135)
		local thigh = pose["leg" .. suffix]
		local flex = math.clamp(pose["shin" .. suffix].X, -135, 0)
		if not joints.isR15 then
			-- Approximate the direction to the hand and foot with one rigid segment.
			reach += Vector3.xAxis * (bend * 0.42)
			thigh += Vector3.xAxis * (flex * 0.45)
		end
		reach = Vector3.new(math.clamp(reach.X, -65, 175), math.clamp(reach.Y, -80, 80), math.clamp(reach.Z, -105, 105))
		thigh = Vector3.new(math.clamp(thigh.X, -45, 115), math.clamp(thigh.Y, -45, 45), math.clamp(thigh.Z, -50, 50))
		setDelta(arm, degAngles(reach))
		setDelta(elbow, CFrame.Angles(math.rad(bend), 0, 0))
		setDelta(hip, degAngles(thigh))
		setDelta(knee, CFrame.Angles(math.rad(flex), 0, 0))
		local pitch = math.clamp(-(rotation.X + thigh.X + flex), -35, 40)
		setDelta(ankle, CFrame.Angles(math.rad(pitch), 0, 0))
	end
	side("R", joints.armR, joints.forearmR, joints.legR, joints.shinR, joints.ankleR)
	side("L", joints.armL, joints.forearmL, joints.legL, joints.shinL, joints.ankleL)
end

function ForgeCombatAnimator.RestoreRestPose(joints: RigJoints)
	for joint, transform in joints.original do
		if joint.Parent then joint.Transform = transform end
	end
	for joint, value in joints.kinematic do
		if joint.Parent then joint.IsKinematic = value end
	end
end

-- Locate live world-space hand position for homing projectile launch origins!
function ForgeCombatAnimator.GetHandPosition(rig: Model?, hand: string?, fallbackPos: Vector3): Vector3
	if not rig then
		return fallbackPos
	end
	if hand == "both" then
		local left = ForgeCombatAnimator.GetHandPosition(rig, "left", fallbackPos)
		return left:Lerp(ForgeCombatAnimator.GetHandPosition(rig, "right", fallbackPos), 0.5)
	end
	local isLeft = hand == "left" or hand == "L"
	local names: { string } = if isLeft
		then { "LeftHand", "LeftLowerArm", "Left Arm" }
		else { "RightHand", "RightLowerArm", "Right Arm" }
	for _, n in ipairs(names) do
		local part = rig:FindFirstChild(n)
		if part and part:IsA("BasePart") then
			local grip = part:FindFirstChild(if isLeft then "LeftGripAttachment" else "RightGripAttachment")
			if grip and grip:IsA("Attachment") then return grip.WorldPosition end
			if n == "LeftHand" or n == "RightHand" then return part.Position end
			return part.CFrame:PointToWorldSpace(Vector3.new(0, -part.Size.Y * 0.45, 0))
		end
	end
	local hrp = rig:FindFirstChild("HumanoidRootPart")
	if hrp and hrp:IsA("BasePart") then
		return hrp.Position + Vector3.new(0, 1.2, 0)
	end
	return fallbackPos
end

-- Run a declarative keyframe timeline on a rig, applying poses once per simulation step.
export type AnimHandle = {
	Stop: () -> (),
	SetTime: (t: number) -> (),
}

function ForgeCombatAnimator.BindTimeline(
	rig: Model,
	keyframes: { PoseKeyframe },
	duration: number,
	faceTargetPos: Vector3?
): AnimHandle
	local joints = ForgeCombatAnimator.DiscoverJoints(rig)
	local sorted = table.clone(keyframes)
	table.sort(sorted, function(a, b)
		return (tonumber(a.t) or 0) < (tonumber(b.t) or 0)
	end)

	local hrp = rig:FindFirstChild("HumanoidRootPart")
	local hum = rig:FindFirstChildOfClass("Humanoid")
	local prevAutoRotate = if hum then hum.AutoRotate else true
	if hum then hum.AutoRotate = false end

	-- Face the target cleanly at sequence start
	if faceTargetPos and hrp and hrp:IsA("BasePart") then
		local p = hrp.Position
		local flatTarget = Vector3.new(faceTargetPos.X, p.Y, faceTargetPos.Z)
		if (flatTarget - p).Magnitude > 0.5 then
			hrp.CFrame = CFrame.lookAt(p, flatTarget)
		end
	end

	local curTime = 0.0
	local active = true
	local connStep: RBXScriptConnection? = nil

	local function applyNow()
		if not active or not rig.Parent then
			return
		end
		local fadeIn = math.clamp(curTime / 0.12, 0, 1)
		local fadeOut = math.clamp((duration - curTime) / 0.28, 0, 1)
		local w = math.min(fadeIn, fadeOut)
		local pose = samplePose(sorted, curTime)
		ForgeCombatAnimator.ApplyPose(joints, pose, w)
	end

	-- Override the Animator after its evaluation and before the physics solve.
	connStep = RunService.PreSimulation:Connect(applyNow)

	local function stop()
		if not active then
			return
		end
		active = false
		if connStep then
			connStep:Disconnect()
			connStep = nil
		end
		ForgeCombatAnimator.RestoreRestPose(joints)
		if hum and hum.Parent then
			hum.AutoRotate = prevAutoRotate
		end
	end

	return {
		Stop = stop,
		SetTime = function(t: number)
			curTime = t
		end,
	}
end

-- Play an immediate animated hit-reaction + hit-flash + knockback on a Target Mob!
local activeReactions: { [Model]: () -> () } = {}

function ForgeCombatAnimator.PlayHitReaction(
	targetRig: Model,
	kind: string,
	fromPos: Vector3?
)
	if not targetRig or not targetRig.Parent then
		return
	end
	if activeReactions[targetRig] then
		activeReactions[targetRig]()
	end

	local joints = ForgeCombatAnimator.DiscoverJoints(targetRig)
	local hrp = targetRig:FindFirstChild("HumanoidRootPart")
	local baseCf = if hrp and hrp:IsA("BasePart") then hrp.CFrame else nil
	local pushDir = Vector3.new(0, 0, -1)
	if baseCf and fromPos then
		local delta = Vector3.new(baseCf.Position.X - fromPos.X, 0, baseCf.Position.Z - fromPos.Z)
		if delta.Magnitude > 0.1 then
			pushDir = delta.Unit
		end
	end

	-- Crisp anime white/prism hit-flash Highlight on target mob
	local prevHl = targetRig:FindFirstChild("ForgeVfxHitFlash")
	if prevHl then
		prevHl:Destroy()
	end
	local hl = Instance.new("Highlight")
	hl.Name = "ForgeVfxHitFlash"
	hl.FillColor = if kind == "launch" then Color3.fromRGB(255, 255, 255) else Color3.fromRGB(235, 244, 255)
	hl.OutlineColor = if kind == "launch" then Color3.fromRGB(48, 224, 255) else Color3.fromRGB(255, 255, 255)
	hl.FillTransparency = 0.08
	hl.OutlineTransparency = 0.0
	hl.Parent = targetRig

	local keyframes: { PoseKeyframe }
	local dur: number
	local pushDist: number
	local liftHeight: number

	if kind == "launch" then
		-- Heavy final Chromatic Opus blast recoil + airborne slide + dramatic recovery!
		dur = 1.95
		pushDist = 11.5
		liftHeight = 4.2
		keyframes = {
			{ t = 0.00, rootPos = { 0, 0.2, 0.6 }, rootRot = { -28, 0, 0 }, torso = { -32, 12, 0 }, head = { -38, 0, 0 }, armR = { 125, -24, 48 }, forearmR = { 35, 0, 0 }, armL = { 120, 24, -48 }, forearmL = { 35, 0, 0 }, legR = { 38, 0, 12 }, shinR = { -45, 0, 0 }, legL = { 28, 0, -12 }, shinL = { -38, 0, 0 } },
			{ t = 0.22, easing = "OutExpo", rootPos = { 0, 1.4, 1.8 }, rootRot = { -58, 14, -10 }, torso = { -26, 10, 0 }, head = { -44, 0, 0 }, armR = { 148, -32, 62 }, forearmR = { 24, 0, 0 }, armL = { 142, 28, -58 }, forearmL = { 24, 0, 0 }, legR = { 54, 0, 16 }, shinR = { -68, 0, 0 }, legL = { 44, 0, -14 }, shinL = { -58, 0, 0 } },
			{ t = 0.72, easing = "InOutQuad", rootPos = { 0, -1.2, 0.8 }, rootRot = { -22, 8, -4 }, torso = { 28, -6, 0 }, head = { 16, 0, 0 }, armR = { 58, -14, 24 }, forearmR = { 48, 0, 0 }, armL = { 52, 14, -22 }, forearmL = { 48, 0, 0 }, legR = { 62, 0, 8 }, shinR = { -96, 0, 0 }, legL = { -22, 0, -8 }, shinL = { -48, 0, 0 } },
			{ t = 1.45, easing = "OutCubic", rootPos = { 0, -0.5, 0.2 }, rootRot = { 6, 0, 0 }, torso = { 12, 0, 0 }, head = { -8, 0, 0 }, armR = { 18, 0, 10 }, forearmR = { 24, 0, 0 }, armL = { 16, 0, -10 }, forearmL = { 24, 0, 0 }, legR = { 18, 0, 4 }, shinR = { -26, 0, 0 }, legL = { -10, 0, -4 }, shinL = { -16, 0, 0 } },
			{ t = 1.95, easing = "OutCubic" },
		}
	elseif kind == "stagger_right" then
		dur = 0.42
		pushDist = 1.6
		liftHeight = 0.35
		keyframes = {
			{ t = 0.00, rootPos = { 0.2, -0.1, 0.4 }, rootRot = { -14, -22, -10 }, torso = { -18, -24, -8 }, head = { -24, -18, 0 }, armR = { 85, -18, 42 }, forearmR = { 42, 0, 0 }, armL = { 64, 14, -28 }, forearmL = { 52, 0, 0 }, legR = { -14, 0, 8 }, legL = { 18, 0, -6 } },
			{ t = 0.14, easing = "OutExpo", rootPos = { 0.4, -0.18, 0.7 }, rootRot = { -18, -26, -12 }, torso = { -20, -28, -10 }, head = { -28, -20, 0 }, armR = { 96, -24, 52 }, forearmR = { 38, 0, 0 }, armL = { 72, 18, -32 }, forearmL = { 44, 0, 0 }, legR = { -18, 0, 10 }, legL = { 22, 0, -8 } },
			{ t = 0.42, easing = "OutCubic" },
		}
	else
		-- Crisp left/overhead stagger flinch on homing blast hits 1 & 2!
		dur = 0.42
		pushDist = 1.5
		liftHeight = 0.3
		keyframes = {
			{ t = 0.00, rootPos = { -0.2, -0.15, 0.4 }, rootRot = { -16, 20, 10 }, torso = { -20, 22, 8 }, head = { -28, 16, 0 }, armR = { 70, -16, 32 }, forearmR = { 48, 0, 0 }, armL = { 92, 22, -46 }, forearmL = { 36, 0, 0 }, legR = { 18, 0, 6 }, legL = { -14, 0, -8 } },
			{ t = 0.14, easing = "OutExpo", rootPos = { -0.35, -0.22, 0.7 }, rootRot = { -22, 26, 12 }, torso = { -22, 26, 10 }, head = { -32, 18, 0 }, armR = { 78, -20, 38 }, forearmR = { 42, 0, 0 }, armL = { 104, 28, -56 }, forearmL = { 32, 0, 0 }, legR = { 24, 0, 8 }, legL = { -18, 0, -10 } },
			{ t = 0.42, easing = "OutCubic" },
		}
	end

	local elapsed = 0.0
	local running = true
	local conn: RBXScriptConnection? = nil

	local function finish()
		if not running then
			return
		end
		running = false
		if activeReactions[targetRig] == finish then
			activeReactions[targetRig] = nil
		end
		if conn then
			conn:Disconnect()
			conn = nil
		end
		if hl.Parent then
			hl:Destroy()
		end
		-- Gently restore target dummy to anchor home CFrame if it's an anchored VFX dummy
		local homeCf = targetRig:GetAttribute("ForgeHomeCFrame")
		if typeof(homeCf) == "CFrame" and hrp and hrp:IsA("BasePart") and hrp.Anchored then
			hrp.CFrame = homeCf :: CFrame
		end
		ForgeCombatAnimator.RestoreRestPose(joints)
	end
	activeReactions[targetRig] = finish

	local originAnchorCf: CFrame? = nil
	if hrp and hrp:IsA("BasePart") and hrp.Anchored then
		local home = targetRig:GetAttribute("ForgeHomeCFrame")
		if typeof(home) == "CFrame" then
			originAnchorCf = home :: CFrame
		else
			originAnchorCf = hrp.CFrame
			targetRig:SetAttribute("ForgeHomeCFrame", hrp.CFrame)
		end
	end

	conn = RunService.PreSimulation:Connect(function(dt: number)
		if not running or not targetRig.Parent then
			finish()
			return
		end
		elapsed += math.min(dt, 0.05)
		if elapsed >= dur then
			finish()
			return
		end
		local u = elapsed / dur
		-- Flash highlight decays fast for crisp anime impact feel
		local flashU = math.clamp(elapsed / (if kind == "launch" then 0.34 else 0.16), 0, 1)
		hl.FillTransparency = 0.08 + 0.92 * flashU
		hl.OutlineTransparency = flashU

		-- Physical knockback arc + smooth slide-back recovery for anchored VFX Combat Dummies
		if originAnchorCf and hrp and hrp:IsA("BasePart") then
			local pushEnv: number
			if u < 0.32 then
				pushEnv = ease("OutExpo", u / 0.32)
			elseif u < 0.65 then
				pushEnv = 1.0
			else
				pushEnv = 1.0 - ease("InOutQuad", (u - 0.65) / 0.35)
			end
			local arcY = math.sin(math.clamp(u / 0.45, 0, 1) * math.pi) * liftHeight
			local shakeX = if elapsed < 0.14 then (math.random() - 0.5) * 0.42 else 0
			local worldOff = pushDir * (pushDist * pushEnv) + Vector3.new(shakeX, arcY, 0)
			hrp.CFrame = CFrame.new(originAnchorCf.Position + worldOff) * (originAnchorCf - originAnchorCf.Position)
		end

		local pose = samplePose(keyframes, elapsed)
		ForgeCombatAnimator.ApplyPose(joints, pose, 1.0)
	end)
end

-- Spawn a clean, stylized, articulated R15 Combat Target Mob/Dummy ready for live homing blasts & hit-reactions!
function ForgeCombatAnimator.SpawnCombatDummy(name: string, standCf: CFrame, parent: Instance): Model
	local existing = parent:FindFirstChild(name)
	if existing then
		existing:Destroy()
	end

	local model = Instance.new("Model")
	model.Name = name

	local darkArmor = Color3.fromRGB(28, 31, 40)
	local clothMid = Color3.fromRGB(54, 58, 70)
	local silverTrim = Color3.fromRGB(196, 204, 222)
	local skinTone = Color3.fromRGB(224, 228, 236)

	local function makePart(pName: string, sz: Vector3, col: Color3, mat: Enum.Material, tr: number?): Part
		local p = Instance.new("Part")
		p.Name = pName
		p.Size = sz
		p.Color = col
		p.Material = mat
		p.Transparency = tr or 0
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.CanCollide = false
		p.Anchored = false
		p.CastShadow = true
		p.Parent = model
		return p
	end

	local function weldDeco(parentPart: BasePart, dName: string, sz: Vector3, offset: CFrame, col: Color3, mat: Enum.Material)
		local d = makePart(dName, sz, col, mat, 0)
		d.Massless = true
		d.CastShadow = false
		d.CFrame = parentPart.CFrame * offset
		local w = Instance.new("WeldConstraint")
		w.Part0 = parentPart
		w.Part1 = d
		w.Parent = d
	end

	local function join(jName: string, p0: BasePart, p1: BasePart, c0: CFrame, c1: CFrame): Motor6D
		local m = Instance.new("Motor6D")
		m.Name = jName
		m.Part0 = p0
		m.Part1 = p1
		m.C0 = c0
		m.C1 = c1
		m.Parent = p1
		return m
	end

	-- Properly proportioned R15 combat mannequin (stands grounded at standCf.Position.Y)
	local hrp = makePart("HumanoidRootPart", Vector3.new(2.0, 2.0, 1.0), darkArmor, Enum.Material.SmoothPlastic, 1)
	hrp.Anchored = true
	hrp.CFrame = standCf * CFrame.new(0, 3.0, 0)
	model.PrimaryPart = hrp
	model:SetAttribute("ForgeHomeCFrame", hrp.CFrame)

	local lowerTorso = makePart("LowerTorso", Vector3.new(1.9, 0.72, 1.02), darkArmor, Enum.Material.Metal)
	local upperTorso = makePart("UpperTorso", Vector3.new(2.1, 1.48, 1.12), clothMid, Enum.Material.Fabric)
	local head = makePart("Head", Vector3.new(1.25, 1.25, 1.25), skinTone, Enum.Material.SmoothPlastic)
	local headMesh = Instance.new("SpecialMesh")
	headMesh.MeshType = Enum.MeshType.Head
	headMesh.Scale = Vector3.new(1.15, 1.15, 1.15)
	headMesh.Parent = head

	-- Stylized visor & collar trim so target silhouette reads unmistakably from 30+ studs!
	weldDeco(head, "VisorBand", Vector3.new(1.30, 0.24, 1.28), CFrame.new(0, 0.08, -0.04), Color3.fromRGB(16, 18, 24), Enum.Material.Metal)
	weldDeco(head, "VisorGlow", Vector3.new(0.86, 0.11, 0.12), CFrame.new(0, 0.08, -0.66), Color3.fromRGB(230, 244, 255), Enum.Material.Neon)
	weldDeco(upperTorso, "ChestPlate", Vector3.new(2.16, 0.92, 1.20), CFrame.new(0, 0.20, 0), darkArmor, Enum.Material.Metal)
	weldDeco(upperTorso, "ChestEmblem", Vector3.new(0.42, 0.42, 0.12), CFrame.new(0, 0.22, -0.60) * CFrame.Angles(0, 0, math.rad(45)), silverTrim, Enum.Material.Neon)
	weldDeco(upperTorso, "PauldronR", Vector3.new(0.75, 0.42, 1.18), CFrame.new(1.18, 0.56, 0) * CFrame.Angles(0, 0, math.rad(-14)), darkArmor, Enum.Material.Metal)
	weldDeco(upperTorso, "PauldronL", Vector3.new(0.75, 0.42, 1.18), CFrame.new(-1.18, 0.56, 0) * CFrame.Angles(0, 0, math.rad(14)), darkArmor, Enum.Material.Metal)
	weldDeco(lowerTorso, "BeltTrim", Vector3.new(2.02, 0.22, 1.12), CFrame.new(0, 0.24, 0), silverTrim, Enum.Material.Metal)

	local rUpperArm = makePart("RightUpperArm", Vector3.new(0.78, 1.18, 0.78), darkArmor, Enum.Material.Metal)
	local rLowerArm = makePart("RightLowerArm", Vector3.new(0.70, 1.08, 0.70), clothMid, Enum.Material.Fabric)
	local rHand = makePart("RightHand", Vector3.new(0.62, 0.36, 0.62), silverTrim, Enum.Material.Metal)

	local lUpperArm = makePart("LeftUpperArm", Vector3.new(0.78, 1.18, 0.78), darkArmor, Enum.Material.Metal)
	local lLowerArm = makePart("LeftLowerArm", Vector3.new(0.70, 1.08, 0.70), clothMid, Enum.Material.Fabric)
	local lHand = makePart("LeftHand", Vector3.new(0.62, 0.36, 0.62), silverTrim, Enum.Material.Metal)

	local rUpperLeg = makePart("RightUpperLeg", Vector3.new(0.86, 1.24, 0.86), clothMid, Enum.Material.Fabric)
	local rLowerLeg = makePart("RightLowerLeg", Vector3.new(0.78, 1.18, 0.78), darkArmor, Enum.Material.Metal)
	local rFoot = makePart("RightFoot", Vector3.new(0.82, 0.36, 1.05), darkArmor, Enum.Material.Metal)

	local lUpperLeg = makePart("LeftUpperLeg", Vector3.new(0.86, 1.24, 0.86), clothMid, Enum.Material.Fabric)
	local lLowerLeg = makePart("LeftLowerLeg", Vector3.new(0.78, 1.18, 0.78), darkArmor, Enum.Material.Metal)
	local lFoot = makePart("LeftFoot", Vector3.new(0.82, 0.36, 1.05), darkArmor, Enum.Material.Metal)

	-- Assemble exact R15 Motor6D hierarchy
	join("Root", hrp, lowerTorso, CFrame.new(0, -0.35, 0), CFrame.new(0, 0, 0))
	join("Waist", lowerTorso, upperTorso, CFrame.new(0, 0.36, 0), CFrame.new(0, -0.74, 0))
	join("Neck", upperTorso, head, CFrame.new(0, 0.78, 0), CFrame.new(0, -0.62, 0))

	join("RightShoulder", upperTorso, rUpperArm, CFrame.new(1.42, 0.56, 0), CFrame.new(0, 0.45, 0))
	join("RightElbow", rUpperArm, rLowerArm, CFrame.new(0, -0.56, 0), CFrame.new(0, 0.48, 0))
	join("RightWrist", rLowerArm, rHand, CFrame.new(0, -0.54, 0), CFrame.new(0, 0.16, 0))

	join("LeftShoulder", upperTorso, lUpperArm, CFrame.new(-1.42, 0.56, 0), CFrame.new(0, 0.45, 0))
	join("LeftElbow", lUpperArm, lLowerArm, CFrame.new(0, -0.56, 0), CFrame.new(0, 0.48, 0))
	join("LeftWrist", lLowerArm, lHand, CFrame.new(0, -0.54, 0), CFrame.new(0, 0.16, 0))

	join("RightHip", lowerTorso, rUpperLeg, CFrame.new(0.50, -0.34, 0), CFrame.new(0, 0.56, 0))
	join("RightKnee", rUpperLeg, rLowerLeg, CFrame.new(0, -0.60, 0), CFrame.new(0, 0.56, 0))
	join("RightAnkle", rLowerLeg, rFoot, CFrame.new(0, -0.58, 0), CFrame.new(0, 0.18, 0.10))

	join("LeftHip", lowerTorso, lUpperLeg, CFrame.new(-0.50, -0.34, 0), CFrame.new(0, 0.56, 0))
	join("LeftKnee", lUpperLeg, lLowerLeg, CFrame.new(0, -0.60, 0), CFrame.new(0, 0.56, 0))
	join("LeftAnkle", lLowerLeg, lFoot, CFrame.new(0, -0.58, 0), CFrame.new(0, 0.18, 0.10))

	local hum = Instance.new("Humanoid")
	hum.RigType = Enum.HumanoidRigType.R15
	hum.MaxHealth = 1000
	hum.Health = 1000
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.Parent = model

	model.Parent = parent
	return model
end

return ForgeCombatAnimator
