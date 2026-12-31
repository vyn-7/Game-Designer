--!strict
-- Game-Forge Procedural Articulated Mob & Boss Animator (`ForgeMobAnimator`).
-- Drives true hierarchical joint rotations across exported articulated GLB limbs
-- (`Part_Torso`, `Part_Head`, `Part_LegL`, `Part_LegR`, `Part_ArmR_Scythe`, `Part_ArmL_Lantern`)
-- with smooth Idle breathing, Stalk/Patrol/Hunt alternating stride, live player Head-Look tracking,
-- lantern peer-lift, and a full 3-phase telegraphed Overhead Scythe Cleave Attack!

local ForgeMobAnimator = {}

export type LimbRecord = {
	part: BasePart,
	restJointPos: Vector3,  -- Joint pivot position in model-local space (studs)
	meshOffset: CFrame,     -- Offset from joint pivot to MeshPart center CFrame
}

export type RigHandle = {
	model: Model,
	torso: LimbRecord?,
	head: LimbRecord?,
	legL: LimbRecord?,
	legR: LimbRecord?,
	armR: LimbRecord?,
	armL: LimbRecord?,
	lanternLightAnchor: BasePart?,
	heartLightAnchor: BasePart?,
	weaponTrail: Trail?,
	phase: number,
	attackTimer: number,
	attackDuration: number,
	attackStyle: number, -- 1 = Wide Diagonal Reaper Cleave, 2 = Overhead Execution Chop
	lastAttackId: number,
	curLean: number,
	curHeadYaw: number,
	curHeadPitch: number,
	Step: (self: RigHandle, dt: number, rootCf: CFrame, mode: string, moveSpeed: number, targetWorldPos: Vector3?, attackSeq: number) -> (),
}

local function findLimbPart(model: Model, prefix: string): BasePart?
	for _, desc in ipairs(model:GetDescendants()) do
		if desc:IsA("BasePart") and (desc.Name == prefix or string.sub(desc.Name, 1, #prefix) == prefix) then
			return desc
		end
	end
	return nil
end

function ForgeMobAnimator.Bind(model: Model, jointPivotsStuds: { [string]: Vector3 }, baseOrigin: Vector3): RigHandle
	-- Extract each articulated limb's exact mesh-center offset from its anatomical joint pivot!
	-- Because StudioPreview builds each limb MeshPart at its rest world position (baseOrigin + localPos),
	-- `meshOffset = CFrame.new(baseOrigin + jointPivot):ToObjectSpace(part.CFrame)` locks rotation strictly
	-- around the true anatomical joint (neck, shoulder, hip, pelvis)!
	local function makeRec(prefix: string, pivotKey: string): LimbRecord?
		local p = findLimbPart(model, prefix)
		if not p then
			return nil
		end
		local jp = jointPivotsStuds[pivotKey] or Vector3.zero
		local jointRestCf = CFrame.new(baseOrigin + jp)
		return {
			part = p,
			restJointPos = jp,
			meshOffset = jointRestCf:ToObjectSpace(p.CFrame),
		}
	end

	local rig: RigHandle = {
		model = model,
		torso = makeRec("Part_Torso", "Torso"),
		head = makeRec("Part_Head", "Head"),
		legL = makeRec("Part_LegL", "LegL"),
		legR = makeRec("Part_LegR", "LegR"),
		armR = makeRec("Part_ArmR", "ArmR"),
		armL = makeRec("Part_ArmL", "ArmL"),
		lanternLightAnchor = nil,
		heartLightAnchor = nil,
		weaponTrail = nil,
		phase = 0,
		attackTimer = 0,
		attackDuration = 1.25,
		attackStyle = 1,
		lastAttackId = 0,
		curLean = 0,
		curHeadYaw = 0,
		curHeadPitch = 0,
		Step = function() end,
	}

	-- Attach a sleek razor-thin glowing ember slash Trail right along the outer curved War-Scythe blade edge
	-- (only enabled during the active strike arc so every swing cuts a crisp Elden-Ring style blade smear!)
	if rig.armR then
		local aHeel = Instance.new("Attachment")
		aHeel.Name = "ScytheBladeHeel"
		aHeel.Position = Vector3.new(4.35, 2.85, 3.35)
		aHeel.Parent = rig.armR.part

		local aTip = Instance.new("Attachment")
		aTip.Name = "ScytheBladeTip"
		aTip.Position = Vector3.new(5.28, 2.08, 4.70)
		aTip.Parent = rig.armR.part

		local trail = Instance.new("Trail")
		trail.Name = "ScytheSlashTrail"
		trail.Attachment0 = aHeel
		trail.Attachment1 = aTip
		trail.Lifetime = 0.16
		trail.MinLength = 0.05
		trail.FaceCamera = false
		trail.LightEmission = 0.72
		trail.LightInfluence = 0
		trail.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0.0, Color3.fromRGB(255, 224, 152)),
			ColorSequenceKeypoint.new(0.40, Color3.fromRGB(218, 68, 22)),
			ColorSequenceKeypoint.new(1.0, Color3.fromRGB(78, 12, 16)),
		})
		trail.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 0.28),
			NumberSequenceKeypoint.new(0.40, 0.58),
			NumberSequenceKeypoint.new(1.0, 1.0),
		})
		trail.Enabled = false
		trail.Parent = rig.armR.part
		rig.weaponTrail = trail
	end

	local function lerp(a: number, b: number, t: number): number
		return a + (b - a) * t
	end

	local function smooth(t: number): number
		local c = math.clamp(t, 0, 1)
		return c * c * (3 - 2 * c)
	end

	function rig:Step(dt: number, rootCf: CFrame, mode: string, moveSpeed: number, targetWorldPos: Vector3?, attackSeq: number)
		local clampedDt = math.min(dt, 0.08)
		local isHunting = (mode == "HUNT")
		local isStalking = (mode == "STALK")

		-- Trigger alternating 2-Attack Scythe Combo whenever server increments AttackSeq!
		-- Odd AttackSeq -> Attack 1: Wide Diagonal Reaper Cleave (sweeps curved blade right across player chest!)
		-- Even AttackSeq -> Attack 2: High Overhead Execution Chop (raises blade 11 studs overhead -> slams down!)
		if attackSeq > self.lastAttackId then
			self.lastAttackId = attackSeq
			self.attackStyle = if (attackSeq % 2) == 1 then 1 else 2
			self.attackTimer = self.attackDuration
		end
		if self.attackTimer > 0 then
			self.attackTimer = math.max(0, self.attackTimer - clampedDt)
		end

		-- Advance gait stride phase smoothly proportional to ground speed
		local strideFreq = if moveSpeed > 0.5 then (2.6 + moveSpeed * 0.42) else 1.6
		self.phase += clampedDt * strideFreq
		local walkBlend = math.clamp(moveSpeed / 7.5, 0, 1)
		local s = math.sin(self.phase)
		local c = math.cos(self.phase)
		local breath = math.sin(self.phase * 0.65)

		-- Root floor frame: Blender front (+Z in glTF) flips 180 deg around Y to match Roblox LookVector (-Z)
		-- Root part sits at Y = 4.75 above floor; baseFloorCf puts Y = 0 right on the crypt floor!
		local baseFloorCf = rootCf * CFrame.new(0, -4.75, 0) * CFrame.Angles(0, math.pi, 0)

		-- 1. TORSO & SCYTHE KINEMATICS (3D blade-tip verified in glTF/Roblox coordinate space!)
		local targetLean = if isHunting then math.rad(10) elseif isStalking then math.rad(6) else math.rad(3)
		self.curLean += (targetLean - self.curLean) * math.min(1, clampedDt * 6)

		local attackTorsoYaw = 0.0
		local attackTorsoPitch = 0.0
		local attackArmX = 0.0
		local attackArmY = 0.0
		local attackArmZ = 0.0
		local attackArmLCounter = 0.0
		local trailActive = false

		if self.attackTimer > 0 then
			local u = 1.0 - (self.attackTimer / self.attackDuration) -- 0..1 across attack
			if self.attackStyle == 1 then
				-- ATTACK 1: WIDE DIAGONAL REAPER CLEAVE
				-- Verified blade tip arc: (8.1,4.3,-2.5) -> (6.8,4.5,+5.0) -> (0.0,2.0,+7.5) -> (-4.4,3.6,+5.6)!
				if u < 0.36 then
					local e = smooth(u / 0.36)
					attackTorsoYaw = math.rad(36) * e
					attackTorsoPitch = math.rad(-10) * e
					attackArmX = math.rad(-14) * e
					attackArmY = math.rad(24) * e
					attackArmZ = math.rad(-46) * e
					attackArmLCounter = math.rad(-10) * e
				elseif u < 0.46 then
					local e = (u - 0.36) / 0.10
					attackTorsoYaw = math.rad(lerp(36, 4, e))
					attackTorsoPitch = math.rad(lerp(-10, 8, e))
					attackArmX = math.rad(lerp(-14, 32, e))
					attackArmY = math.rad(lerp(24, -4, e))
					attackArmZ = math.rad(lerp(-46, -4, e))
					attackArmLCounter = math.rad(lerp(-10, 12, e))
					trailActive = true
				elseif u < 0.56 then
					local e = 1 - (1 - (u - 0.46) / 0.10) ^ 2
					attackTorsoYaw = math.rad(lerp(4, -28, e))
					attackTorsoPitch = math.rad(lerp(8, 18, e))
					attackArmX = math.rad(lerp(32, 52, e))
					attackArmY = math.rad(lerp(-4, -24, e))
					attackArmZ = math.rad(lerp(-4, 28, e))
					attackArmLCounter = math.rad(lerp(12, 22, e))
					trailActive = true
				elseif u < 0.66 then
					local e = smooth((u - 0.56) / 0.10)
					attackTorsoYaw = math.rad(lerp(-28, -42, e))
					attackTorsoPitch = math.rad(lerp(18, 15, e))
					attackArmX = math.rad(lerp(52, 48, e))
					attackArmY = math.rad(lerp(-24, -32, e))
					attackArmZ = math.rad(lerp(28, 40, e))
					attackArmLCounter = math.rad(lerp(22, 18, e))
					trailActive = true
				else
					local e = smooth((u - 0.66) / 0.34)
					attackTorsoYaw = math.rad(lerp(-42, 0, e))
					attackTorsoPitch = math.rad(lerp(15, 0, e))
					attackArmX = math.rad(lerp(48, 0, e))
					attackArmY = math.rad(lerp(-32, 0, e))
					attackArmZ = math.rad(lerp(40, 0, e))
					attackArmLCounter = math.rad(lerp(18, 0, e))
				end
			else
				-- ATTACK 2: HIGH OVERHEAD REAPER EXECUTION CHOP
				-- Verified blade tip arc: towering (6.7, 11.2, -2.0) -> crashing (4.6, 6.6, +7.3) -> slam (1.7, 0.9, +6.6)!
				if u < 0.38 then
					local e = smooth(u / 0.38)
					attackTorsoYaw = math.rad(16) * e
					attackTorsoPitch = math.rad(-14) * e
					attackArmX = math.rad(-36) * e
					attackArmY = math.rad(8) * e
					attackArmZ = math.rad(14) * e
					attackArmLCounter = math.rad(-14) * e
				elseif u < 0.50 then
					local e = (u - 0.38) / 0.12
					attackTorsoYaw = math.rad(lerp(16, -4, e))
					attackTorsoPitch = math.rad(lerp(-14, 10, e))
					attackArmX = math.rad(lerp(-36, 24, e))
					attackArmY = math.rad(lerp(8, -6, e))
					attackArmZ = math.rad(lerp(14, 20, e))
					attackArmLCounter = math.rad(lerp(-14, 8, e))
					trailActive = true
				elseif u < 0.62 then
					local e = 1 - (1 - (u - 0.50) / 0.12) ^ 2
					attackTorsoYaw = math.rad(lerp(-4, -18, e))
					attackTorsoPitch = math.rad(lerp(10, 20, e))
					attackArmX = math.rad(lerp(24, 62, e))
					attackArmY = math.rad(lerp(-6, -16, e))
					attackArmZ = math.rad(lerp(20, 24, e))
					attackArmLCounter = math.rad(lerp(8, 16, e))
					trailActive = true
				else
					local e = smooth((u - 0.62) / 0.38)
					attackTorsoYaw = math.rad(lerp(-18, 0, e))
					attackTorsoPitch = math.rad(lerp(20, 0, e))
					attackArmX = math.rad(lerp(62, 0, e))
					attackArmY = math.rad(lerp(-16, 0, e))
					attackArmZ = math.rad(lerp(24, 0, e))
					attackArmLCounter = math.rad(lerp(16, 0, e))
				end
			end
		end

		if self.weaponTrail then
			self.weaponTrail.Enabled = trailActive
		end

		local bobY = math.abs(s) * 0.22 * walkBlend + breath * 0.06
		local hipRoll = s * math.rad(3.5) * walkBlend
		local hipYaw = c * math.rad(5.5) * walkBlend + attackTorsoYaw
		local torsoPitch = self.curLean + breath * math.rad(1.6) + attackTorsoPitch

		local torsoPivot = if self.torso then self.torso.restJointPos else Vector3.new(0, 3.85, 0)
		local torsoJointCf = baseFloorCf
			* CFrame.new(torsoPivot + Vector3.new(0, bobY, 0))
			* CFrame.Angles(torsoPitch, hipYaw, hipRoll)

		if self.torso then
			self.torso.part.CFrame = torsoJointCf * self.torso.meshOffset
		end

		-- Helper to position a child limb relative to Torso's live animated joint frame!
		local function placeChild(rec: LimbRecord?, localRot: CFrame): CFrame?
			if not rec then
				return nil
			end
			local relOffset = rec.restJointPos - torsoPivot
			local jointCf = torsoJointCf * CFrame.new(relOffset) * localRot
			rec.part.CFrame = jointCf * rec.meshOffset
			return jointCf
		end

		-- 2. HEAD / SKULL TRACKING (Turns neck organically to stare straight at the player!)
		local goalYaw, goalPitch = math.sin(self.phase * 0.45) * math.rad(10), breath * math.rad(3)
		if targetWorldPos then
			local rel = torsoJointCf:PointToObjectSpace(targetWorldPos)
			local yaw = math.atan2(rel.X, math.max(0.5, rel.Z))
			local distXZ = math.sqrt(rel.X * rel.X + rel.Z * rel.Z)
			local pitch = math.atan2(-(rel.Y - 2.2), math.max(1.5, distXZ))
			goalYaw = math.clamp(yaw, math.rad(-42), math.rad(42))
			goalPitch = math.clamp(pitch, math.rad(-20), math.rad(22))
		end
		self.curHeadYaw += (goalYaw - self.curHeadYaw) * math.min(1, clampedDt * 5.5)
		self.curHeadPitch += (goalPitch - self.curHeadPitch) * math.min(1, clampedDt * 5.5)
		placeChild(self.head, CFrame.Angles(self.curHeadPitch, self.curHeadYaw, math.sin(self.phase * 0.7) * math.rad(4)))

		-- 3. ALTERNATING STALKING LEGS (Hips swing cleanly beneath pelvis during Patrol & Hunt!)
		local legAmp = (if isHunting then math.rad(28) else math.rad(19)) * walkBlend
		local legLPivot = if self.legL then self.legL.restJointPos else Vector3.new(-0.7, 3.7, 0)
		local legRPivot = if self.legR then self.legR.restJointPos else Vector3.new(0.7, 3.7, 0)
		if self.legL then
			local cfL = baseFloorCf * CFrame.new(legLPivot + Vector3.new(0, bobY * 0.5, 0)) * CFrame.Angles(s * legAmp, 0, 0)
			self.legL.part.CFrame = cfL * self.legL.meshOffset
		end
		if self.legR then
			local cfR = baseFloorCf * CFrame.new(legRPivot + Vector3.new(0, bobY * 0.5, 0)) * CFrame.Angles(-s * legAmp, 0, 0)
			self.legR.part.CFrame = cfR * self.legR.meshOffset
		end

		-- 4. RIGHT ARM + GRIPPED WAR-SCYTHE (Blade-verified Wide Cleave & Overhead Execution Chop!)
		local armRWalkPitch = if self.attackTimer > 0 then 0 else (-s * math.rad(12) * walkBlend + breath * math.rad(2.2))
		local armRRoll = if self.attackTimer > 0 then 0 else (math.rad(3) + math.sin(self.phase * 0.5) * math.rad(2))
		placeChild(
			self.armR,
			CFrame.Angles(armRWalkPitch + attackArmX, attackArmY, armRRoll + attackArmZ)
		)

		-- 5. LEFT ARM + GRIPPED SOUL LANTERN (Raises lantern to peer forward, counter-balances during slashes!)
		local lanternLift = if isStalking then math.rad(-18) elseif isHunting then math.rad(-12) else math.rad(-5)
		local armLWalkPitch = s * math.rad(10) * walkBlend + lanternLift + breath * math.rad(2.5)
		local armLRoll = math.sin(self.phase * 1.1) * math.rad(4.0) + attackArmLCounter
		local armLCf = placeChild(self.armL, CFrame.Angles(armLWalkPitch, -attackArmLCounter * 0.6, armLRoll))

		-- Sync dynamic lantern flame light & chest soul-core light to their live articulated limbs!
		-- Keep lanternLightAnchor upright in world space so crossed-plane lantern fire never tips sideways!
		if self.lanternLightAnchor and armLCf then
			local lanternWorldPos = (armLCf * CFrame.new(-0.85, -3.05, 2.05)).Position
			self.lanternLightAnchor.CFrame = CFrame.new(lanternWorldPos)
		end
		if self.heartLightAnchor then
			self.heartLightAnchor.CFrame = torsoJointCf * CFrame.new(0, 1.55, 0.55)
		end
	end

	return rig
end

return ForgeMobAnimator
