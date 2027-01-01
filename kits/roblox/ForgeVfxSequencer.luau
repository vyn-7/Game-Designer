--!strict
-- Game-Forge Cinematic Combat Timeline VFX Sequencer (`ForgeVfxSequencer`).
-- Moon-Animator-grade declarative 10-track Roblox Studio VFX engine (Client-side 60 FPS):
--   1. Custom 3D Sculpted `EditableMesh` VFX prototypes (<= 6 FixedSize templates cloned cleanly!)
--   2. Parametric 3D Ink + Chromatic Prism Whip `Trail` arcs (parabolic slash, sky vortex, caster->target laser, orbit!)
--   3. 3D World-Space `SurfaceGui` Shockwave Discs, Vertical Prism Curtains, Starburst Light-Rays & Matte Void Abyss (ZERO BillboardGui tilt!)
--   4. Multi-Layer Volumetric `ParticleEmitter` Bursts (rolling floor shockwave smoke, shadowed dark smoke, void abyss clouds, prism glints, sparks)
--   5. Real Gravity-Arc Spinning 3D Debris Shards (dark emerald/jade, obsidian & white slivers with floor bounce!)
--   6. Dynamic Impact PointLights
--   7. Anime Impact Frames (`ColorCorrectionEffect`), Screen-Edge Chromatic Aberration Overlay, Bloom & FOV/Camera Shake!
--   8. Procedural R15/R6 `casterAnimation` limb choreography via `ForgeCombatAnimator` (zero cloud uploads!)
--   9. Curved Cubic-Bézier & Loop-the-Loop Target-Tracking `homingBlasts` with braided ink/prism trails & swirling dome micro-detonations!
--  10. Synced `targetReactions` (stagger flinches, hit-flash Highlights, final detonation knockback launch & recovery!)

local AssetService = game:GetService("AssetService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local combatAnimMod = script.Parent and script.Parent:FindFirstChild("ForgeCombatAnimator")
local ForgeCombatAnimator: any = if combatAnimMod and combatAnimMod:IsA("ModuleScript")
	then require(combatAnimMod)
	else nil

local ForgeVfxSequencer = {}

local B64_LOOKUP: { [number]: number } = {}
do
	local alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
	for i = 1, #alphabet do
		B64_LOOKUP[string.byte(alphabet, i)] = i - 1
	end
end

local function decodeBase64(encoded: string): buffer
	local len = #encoded
	if len == 0 then
		return buffer.create(0)
	end
	local pad = 0
	if string.byte(encoded, len) == 61 then
		pad += 1
		if len >= 2 and string.byte(encoded, len - 1) == 61 then
			pad += 1
		end
	end
	local outLen = math.floor(len * 3 / 4) - pad
	local out = buffer.create(outLen)
	local outPos = 0
	local i = 1
	while i <= len do
		local c0 = B64_LOOKUP[string.byte(encoded, i)] or 0
		local c1 = B64_LOOKUP[string.byte(encoded, i + 1)] or 0
		local c2 = B64_LOOKUP[string.byte(encoded, i + 2)] or 0
		local c3 = B64_LOOKUP[string.byte(encoded, i + 3)] or 0
		local trip = bit32.bor(bit32.lshift(c0, 18), bit32.lshift(c1, 12), bit32.lshift(c2, 6), c3)
		if outPos < outLen then
			buffer.writeu8(out, outPos, bit32.band(bit32.rshift(trip, 16), 255))
			outPos += 1
		end
		if outPos < outLen then
			buffer.writeu8(out, outPos, bit32.band(bit32.rshift(trip, 8), 255))
			outPos += 1
		end
		if outPos < outLen then
			buffer.writeu8(out, outPos, bit32.band(trip, 255))
			outPos += 1
		end
		i += 4
	end
	return out
end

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

local function toVec3(v: any, fallback: Vector3): Vector3
	if typeof(v) == "Vector3" then
		return v
	elseif type(v) == "table" and #v >= 3 then
		return Vector3.new(tonumber(v[1]) or 0, tonumber(v[2]) or 0, tonumber(v[3]) or 0)
	end
	return fallback
end

local function toColor3(v: any, fallback: Color3): Color3
	if typeof(v) == "Color3" then
		return v
	elseif type(v) == "table" and #v >= 3 then
		return Color3.fromRGB(tonumber(v[1]) or 255, tonumber(v[2]) or 255, tonumber(v[3]) or 255)
	end
	return fallback
end

local function toMaterial(name: string?): Enum.Material
	if name == "SmoothPlastic" then
		return Enum.Material.SmoothPlastic
	elseif name == "ForceField" then
		return Enum.Material.ForceField
	elseif name == "Glass" then
		return Enum.Material.Glass
	end
	return Enum.Material.Neon
end

local function cubicBezier(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, u: number): Vector3
	local t = math.clamp(u, 0, 1)
	local it = 1 - t
	return p0 * (it * it * it)
		+ p1 * (3 * it * it * t)
		+ p2 * (3 * it * t * t)
		+ p3 * (t * t * t)
end

export type AtlasCache = {
	content: Content?,
	rects: { [string]: { number } },
}

local cachedProtos: { [string]: MeshPart } = {}
local cachedPack: ModuleScript? = nil
local cachedAtlases: { [ModuleScript]: AtlasCache } = {}

function ForgeVfxSequencer.LoadMeshPack(meshPackModule: ModuleScript): { [string]: MeshPart }
	if cachedPack == meshPackModule then
		return cachedProtos
	end
	local prototypes: { [string]: MeshPart } = {}
	local loader = require(meshPackModule) :: () -> any
	local pack = loader()
	local meshes = pack and pack.meshes
	assert(type(meshes) == "table", "Invalid VFX mesh pack")
	for key, m in pairs(meshes) do
		local ok, part = pcall(function()
			local em = AssetService:CreateEditableMesh()
			local posBuf = decodeBase64(m.pos_b64)
			local nrmBuf = decodeBase64(m.nrm_b64)
			local uvBuf = decodeBase64(m.uv_b64)
			local idxBuf = decodeBase64(m.idx_b64)
			local vc = tonumber(m.vertex_count) or 0
			local ic = tonumber(m.index_count) or 0

			local vIds = table.create(vc)
			local nIds = table.create(vc)
			local uvIds = table.create(vc)
			for vi = 0, vc - 1 do
				local po = vi * 12
				vIds[vi + 1] = em:AddVertex(Vector3.new(
					buffer.readf32(posBuf, po),
					buffer.readf32(posBuf, po + 4),
					buffer.readf32(posBuf, po + 8)
				))
				local no = vi * 3
				local nv = Vector3.new(
					buffer.readi8(nrmBuf, no) / 127,
					buffer.readi8(nrmBuf, no + 1) / 127,
					buffer.readi8(nrmBuf, no + 2) / 127
				)
				nIds[vi + 1] = em:AddNormal(if nv.Magnitude > 1e-4 then nv.Unit else Vector3.yAxis)
				local uo = vi * 8
				uvIds[vi + 1] = em:AddUV(Vector2.new(buffer.readf32(uvBuf, uo), buffer.readf32(uvBuf, uo + 4)))
			end

			local triCount = math.floor(ic / 3)
			for ti = 0, triCount - 1 do
				local bo = ti * 6
				local i0 = buffer.readu16(idxBuf, bo) + 1
				local i1 = buffer.readu16(idxBuf, bo + 2) + 1
				local i2 = buffer.readu16(idxBuf, bo + 4) + 1
				local fid = em:AddTriangle(vIds[i0], vIds[i1], vIds[i2])
				em:SetFaceNormals(fid, { nIds[i0], nIds[i1], nIds[i2] })
				em:SetFaceUVs(fid, { uvIds[i0], uvIds[i1], uvIds[i2] })
			end

			local content = Content.fromObject(em)
			local okFixed, fixed = pcall(function()
				return (AssetService :: any):CreateEditableMeshAsync(content, { FixedSize = true })
			end)
			if okFixed and fixed then
				em:Destroy()
				content = Content.fromObject(fixed :: EditableMesh)
			end
			local mp = AssetService:CreateMeshPartAsync(content)
			mp.Name = "Proto_" .. tostring(key)
			mp.Anchored = true
			mp.CanCollide = false
			mp.CanTouch = false
			mp.CanQuery = false
			mp.CastShadow = false
			mp.DoubleSided = true
			return mp
		end)
		if ok and part then
			prototypes[key] = part
		else
			warn("VFX mesh unavailable", key, part)
		end
	end
	cachedPack = meshPackModule
	cachedProtos = prototypes
	return prototypes
end

function ForgeVfxSequencer.LoadAtlas(atlasModule: ModuleScript): AtlasCache
	if cachedAtlases[atlasModule] then
		return cachedAtlases[atlasModule]
	end
	local loader = require(atlasModule) :: () -> any
	local data = loader()
	local cache: AtlasCache = { content = nil, rects = (data and data.rects) or {} }
	if data and data.w and data.h and data.rgba_b64 then
		local ok, content = pcall(function()
			local rgba = decodeBase64(data.rgba_b64)
			local img = AssetService:CreateEditableImage({ Size = Vector2.new(data.w, data.h) })
			img:WritePixelsBuffer(Vector2.zero, Vector2.new(data.w, data.h), rgba)
			return Content.fromObject(img)
		end)
		if ok and content then
			cache.content = content
			cachedAtlases[atlasModule] = cache
		else
			warn("VFX atlas unavailable", content)
		end
	end
	return cache
end

local function makePrismColorSeq(palette: string?): ColorSequence
	if palette == "gold" then
		return ColorSequence.new({
			ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 249, 203)),
			ColorSequenceKeypoint.new(0.45, Color3.fromRGB(255, 182, 42)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(135, 46, 8)),
		})
	elseif palette == "crimson" then
		return ColorSequence.new({
			ColorSequenceKeypoint.new(0.0, Color3.fromRGB(255, 240, 220)),
			ColorSequenceKeypoint.new(0.4, Color3.fromRGB(255, 42, 68)),
			ColorSequenceKeypoint.new(1.0, Color3.fromRGB(82, 8, 18)),
		})
	elseif palette == "void" then
		return ColorSequence.new({
			ColorSequenceKeypoint.new(0.0, Color3.fromRGB(245, 225, 255)),
			ColorSequenceKeypoint.new(0.45, Color3.fromRGB(148, 38, 255)),
			ColorSequenceKeypoint.new(1.0, Color3.fromRGB(24, 8, 48)),
		})
	elseif palette == "mono_white" then
		return ColorSequence.new({
			ColorSequenceKeypoint.new(0.0, Color3.fromRGB(255, 255, 255)),
			ColorSequenceKeypoint.new(0.55, Color3.fromRGB(224, 230, 242)),
			ColorSequenceKeypoint.new(1.0, Color3.fromRGB(108, 114, 128)),
		})
	end
	return ColorSequence.new({
		ColorSequenceKeypoint.new(0.00, Color3.fromRGB(255, 255, 255)),
		ColorSequenceKeypoint.new(0.18, Color3.fromRGB(255, 52, 118)),
		ColorSequenceKeypoint.new(0.38, Color3.fromRGB(255, 214, 62)),
		ColorSequenceKeypoint.new(0.58, Color3.fromRGB(48, 246, 152)),
		ColorSequenceKeypoint.new(0.78, Color3.fromRGB(42, 206, 255)),
		ColorSequenceKeypoint.new(1.00, Color3.fromRGB(162, 76, 255)),
	})
end

local function makeAlphaFade(peak: number, peakPos: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0.0, 1.0),
		NumberSequenceKeypoint.new(math.clamp(peakPos, 0.05, 0.4), peak),
		NumberSequenceKeypoint.new(0.75, math.min(1.0, peak + 0.35)),
		NumberSequenceKeypoint.new(1.0, 1.0),
	})
end

local function getRigGroundPos(rig: Model?): Vector3?
	if not rig then
		return nil
	end
	local hrp = rig:FindFirstChild("HumanoidRootPart")
	if hrp and hrp:IsA("BasePart") then
		return Vector3.new(hrp.Position.X, math.max(0, hrp.Position.Y - 3.0), hrp.Position.Z)
	end
	return nil
end

local function getRigChestPos(rig: Model?, fallback: Vector3): Vector3
	if not rig then
		return fallback
	end
	local torso = rig:FindFirstChild("UpperTorso") or rig:FindFirstChild("Torso") or rig:FindFirstChild("HumanoidRootPart")
	if torso and torso:IsA("BasePart") then
		return torso.Position
	end
	return fallback
end

export type SequenceHandle = {
	Cancel: () -> (),
	IsRunning: () -> boolean,
}

function ForgeVfxSequencer.Play(
	originCf: CFrame,
	spec: { [string]: any },
	meshPackModule: ModuleScript?,
	atlasModule: ModuleScript?,
	casterRig: Model?,
	targetRig: Model?
): SequenceHandle
	local protos = if meshPackModule then ForgeVfxSequencer.LoadMeshPack(meshPackModule) else cachedProtos
	local atlas: AtlasCache? = if atlasModule then ForgeVfxSequencer.LoadAtlas(atlasModule) else nil

	-- Resolve live Target & Caster ground CFrames aligned along their combat axis!
	local targetGroundPos = getRigGroundPos(targetRig) or originCf.Position
	local casterGroundPos = getRigGroundPos(casterRig) or (originCf * CFrame.new(0, 0, 22)).Position
	local flatAxis = Vector3.new(targetGroundPos.X - casterGroundPos.X, 0, targetGroundPos.Z - casterGroundPos.Z)
	local fwdDir = if flatAxis.Magnitude > 0.5 then flatAxis.Unit else originCf.LookVector
	local targetCf = CFrame.lookAt(targetGroundPos, targetGroundPos + fwdDir)
	local casterCf = CFrame.lookAt(casterGroundPos, casterGroundPos + fwdDir)
	local midpointCf = CFrame.lookAt(casterGroundPos:Lerp(targetGroundPos, 0.5), targetGroundPos)

	local function resolveAnchor(anchorName: any): CFrame
		if anchorName == "caster" then
			return casterCf
		elseif anchorName == "midpoint" then
			return midpointCf
		end
		return targetCf
	end

	local rootFolder = Instance.new("Folder")
	rootFolder.Name = "ForgeVfxSeq_" .. tostring(spec.name or "Opus")
	rootFolder.Parent = workspace

	local duration = tonumber(spec.duration) or 6.2
	local elapsed = 0.0
	local running = true

	-- Bind procedural R15/R6 caster animation track if provided!
	local casterAnimHandle: any = nil
	if ForgeCombatAnimator and casterRig and type(spec.casterAnimation) == "table" and #spec.casterAnimation > 0 then
		casterAnimHandle = ForgeCombatAnimator.BindTimeline(casterRig, spec.casterAnimation, duration, targetGroundPos)
	end

	-- Camera & Lighting state tracking (guaranteed restoration on finish/cancel!)
	local cam = workspace.CurrentCamera
	local baseFov = if cam then cam.FieldOfView else 70
	local activeFovOffset = 0.0
	local tempCC: ColorCorrectionEffect? = nil
	local tempBloom: BloomEffect? = nil
	local caGui: ScreenGui? = nil
	local caImg: ImageLabel? = nil

	local lp = Players.LocalPlayer
	local pgui = lp and lp:FindFirstChildOfClass("PlayerGui")
	if pgui and atlas and atlas.content and atlas.rects.ca_vignette then
		local r = atlas.rects.ca_vignette
		local sg = Instance.new("ScreenGui")
		sg.Name = "ForgeVfxCAOverlay"
		sg.IgnoreGuiInset = true
		sg.ResetOnSpawn = false
		sg.DisplayOrder = 40
		sg.Parent = pgui
		local il = Instance.new("ImageLabel")
		il.Name = "ChromaticEdges"
		il.Size = UDim2.fromScale(1, 1)
		il.BackgroundTransparency = 1
		il.ImageContent = atlas.content
		il.ImageRectOffset = Vector2.new(r[1], r[2])
		il.ImageRectSize = Vector2.new(r[3], r[4])
		il.ImageTransparency = 1
		il.Parent = sg
		caGui = sg
		caImg = il
	end

	-- 1. Custom 3D Sculpted VFX Mesh Tracks
	type ActiveMesh = {
		part: BasePart,
		baseSize: Vector3,
		anchorCf: CFrame,
		cfg: { [string]: any },
		done: boolean,
	}
	local activeMeshes: { ActiveMesh } = {}
	for _, mcfg in ipairs(spec.meshes or {}) do
		local acf = resolveAnchor(mcfg.anchor)
		local proto = protos[mcfg.mesh]
		if proto then
			local clone = proto:Clone()
			clone.Name = "VfxMesh_" .. tostring(mcfg.id or mcfg.mesh)
			clone.Material = toMaterial(mcfg.material)
			clone.Color = toColor3(mcfg.color0, Color3.fromRGB(255, 255, 255))
			clone.Transparency = 1
			clone.CFrame = acf * CFrame.new(toVec3(mcfg.offset0, Vector3.zero))
			local bsz = clone.Size
			clone.Parent = rootFolder
			table.insert(activeMeshes, {
				part = clone,
				baseSize = bsz,
				anchorCf = acf,
				cfg = mcfg,
				done = false,
			})
		end
	end

	-- 2. Parametric 3D Ink & Chromatic Whip Trail tracks
	type ActiveWhip = {
		node: Part,
		trails: { Trail },
		anchorCf: CFrame,
		cfg: { [string]: any },
		started: boolean,
		done: boolean,
	}
	local activeWhips: { ActiveWhip } = {}
	for _, wcfg in ipairs(spec.whips or {}) do
		local acf = resolveAnchor(wcfg.anchor)
		local node = Instance.new("Part")
		node.Name = "VfxWhip_" .. tostring(wcfg.id or "Arc")
		node.Size = Vector3.new(0.2, 0.2, 0.2)
		node.Transparency = 1
		node.Anchored = true
		node.CanCollide = false
		node.CanQuery = false
		node.CastShadow = false
		node.CFrame = acf
		node.Parent = rootFolder

		local width = tonumber(wcfg.width) or 1.4
		local a0 = Instance.new("Attachment")
		a0.Position = Vector3.new(0, width * 0.5, 0)
		a0.Parent = node
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.new(0, -width * 0.5, 0)
		a1.Parent = node

		local trails: { Trail } = {}
		local tOuter = Instance.new("Trail")
		tOuter.Attachment0 = a0
		tOuter.Attachment1 = a1
		tOuter.Lifetime = tonumber(wcfg.trailLifetime) or 0.42
		tOuter.MinLength = 0.08
		tOuter.FaceCamera = true
		tOuter.LightEmission = if wcfg.inkOnly then 0 else 0.94
		tOuter.LightInfluence = 0
		tOuter.Color = if wcfg.inkOnly
			then ColorSequence.new(Color3.fromRGB(5, 5, 8))
			else makePrismColorSeq(wcfg.palette)
		tOuter.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 0.02),
			NumberSequenceKeypoint.new(0.55, 0.28),
			NumberSequenceKeypoint.new(1.0, 1.0),
		})
		tOuter.WidthScale = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 1.0),
			NumberSequenceKeypoint.new(0.62, 0.72),
			NumberSequenceKeypoint.new(1.0, 0.04),
		})
		tOuter.Enabled = false
		tOuter.Parent = node
		table.insert(trails, tOuter)

		if not wcfg.noInkCore then
			local b0 = Instance.new("Attachment")
			b0.Position = Vector3.new(0, width * 0.24, 0)
			b0.Parent = node
			local b1 = Instance.new("Attachment")
			b1.Position = Vector3.new(0, -width * 0.24, 0)
			b1.Parent = node
			local tInk = Instance.new("Trail")
			tInk.Attachment0 = b0
			tInk.Attachment1 = b1
			tInk.Lifetime = (tonumber(wcfg.trailLifetime) or 0.42) * 0.88
			tInk.MinLength = 0.08
			tInk.FaceCamera = true
			tInk.LightEmission = 0
			tInk.LightInfluence = 0
			tInk.Color = ColorSequence.new(Color3.fromRGB(4, 4, 7))
			tInk.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.04),
				NumberSequenceKeypoint.new(0.7, 0.22),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			tInk.Enabled = false
			tInk.Parent = node
			table.insert(trails, tInk)
		end

		table.insert(activeWhips, {
			node = node,
			trails = trails,
			anchorCf = acf,
			cfg = wcfg,
			started = false,
			done = false,
		})
	end

	-- 3. 3D World-Space SurfaceGui Cards (Ground Ripples, Prism Curtains, Starburst Rays & Matte Void Abyss!)
	type ActiveSurface = {
		parts: { Part },
		imgs: { ImageLabel },
		anchorCf: CFrame,
		cfg: { [string]: any },
		done: boolean,
	}
	local activeSurfaces: { ActiveSurface } = {}
	if atlas and atlas.content then
		for _, scfg in ipairs(spec.surfaces or {}) do
			local texKey = tostring(scfg.texture or "shockwave_ring")
			local rect = atlas.rects[texKey]
			if not rect then
				continue
			end
			local acf = resolveAnchor(scfg.anchor)
			local kind = tostring(scfg.kind or "ground_disc")
			local parts: { Part } = {}
			local imgs: { ImageLabel } = {}
			local angles: { number } = if kind == "ground_disc"
				then { 0 }
				elseif kind == "prism_curtain" or kind == "void_abyss" then { 0, 45, 90, 135 }
				else { 0, 60, 120 }

			for _, deg in ipairs(angles) do
				local card = Instance.new("Part")
				card.Name = "VfxSurface_" .. tostring(scfg.id or kind)
				card.Transparency = 1
				card.Anchored = true
				card.CanCollide = false
				card.CanTouch = false
				card.CanQuery = false
				card.CastShadow = false
				card.Size = Vector3.new(1, 0.05, 1)
				card.CFrame = acf * CFrame.Angles(0, math.rad(deg), 0)
				card.Parent = rootFolder

				local faces = if kind == "ground_disc"
					then { Enum.NormalId.Top }
					else { Enum.NormalId.Front, Enum.NormalId.Back }
				for _, face in ipairs(faces) do
					local sg = Instance.new("SurfaceGui")
					sg.Face = face
					sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
					sg.PixelsPerStud = 24
					sg.LightInfluence = 0
					sg.Brightness = if kind == "void_abyss" then 1.0 else (tonumber(scfg.brightness) or 2.4)
					sg.ClipsDescendants = true
					sg.Parent = card

					local il = Instance.new("ImageLabel")
					il.Size = UDim2.fromScale(1, 1)
					il.BackgroundTransparency = 1
					il.ImageContent = atlas.content
					if scfg.tint then
						il.ImageColor3 = toColor3(scfg.tint, Color3.fromRGB(255, 255, 255))
					end
					il.ImageRectOffset = Vector2.new(rect[1], rect[2])
					il.ImageRectSize = Vector2.new(rect[3], rect[4])
					il.ImageTransparency = 1
					il.Parent = sg
					table.insert(imgs, il)
				end
				table.insert(parts, card)
			end
			table.insert(activeSurfaces, {
				parts = parts,
				imgs = imgs,
				anchorCf = acf,
				cfg = scfg,
				done = false,
			})
		end
	end

	-- 4. Multi-Layer Volumetric ParticleEmitter Bursts
	type PendingBurst = {
		cfg: { [string]: any },
		fired: boolean,
	}
	local pendingBursts: { PendingBurst } = {}
	for _, bcfg in ipairs(spec.bursts or {}) do
		table.insert(pendingBursts, { cfg = bcfg, fired = false })
	end

	local function fireBurst(bcfg: { [string]: any }, overrideCf: CFrame?)
		local kind = tostring(bcfg.kind or "smoke_ring")
		local acf = overrideCf or resolveAnchor(bcfg.anchor)
		local anchor = Instance.new("Part")
		anchor.Name = "VfxBurst_" .. kind
		anchor.Transparency = 1
		anchor.Anchored = true
		anchor.CanCollide = false
		anchor.CanQuery = false
		anchor.CastShadow = false
		anchor.Size = toVec3(bcfg.emitterSize, Vector3.new(2, 0.5, 2))
		anchor.CFrame = acf * CFrame.new(toVec3(bcfg.offset, Vector3.new(0, 0.8, 0)))
		anchor.Parent = rootFolder

		local pe = Instance.new("ParticleEmitter")
		pe.Enabled = false
		if kind == "smoke_ring" or kind == "smoke_shockwave_floor" then
			-- Massive wide sweeping silver-white shockwave airblast cloud skimming over the floor!
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0.0, Color3.fromRGB(246, 248, 255)),
				ColorSequenceKeypoint.new(0.32, Color3.fromRGB(192, 198, 212)),
				ColorSequenceKeypoint.new(0.75, Color3.fromRGB(98, 104, 118)),
				ColorSequenceKeypoint.new(1.0, Color3.fromRGB(48, 52, 64)),
			})
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 6.8),
				NumberSequenceKeypoint.new(0.28, 18.5),
				NumberSequenceKeypoint.new(1.0, 29.0),
			})
			pe.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.34),
				NumberSequenceKeypoint.new(0.22, 0.22),
				NumberSequenceKeypoint.new(0.68, 0.56),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			pe.Lifetime = NumberRange.new(1.8, 3.0)
			pe.Speed = NumberRange.new(28, 66)
			pe.SpreadAngle = Vector2.new(88, 88)
			pe.EmissionDirection = Enum.NormalId.Top
			pe.Acceleration = Vector3.new(0, 1.6, 0)
			pe.Drag = 2.1
			pe.RotSpeed = NumberRange.new(-42, 42)
			pe.LightEmission = 0.24
			pe.LightInfluence = 0.22
		elseif kind == "smoke_dark_underbelly" then
			-- Shadowed dark-charcoal volumetric outer billowing smoke giving REAL 3D depth behind the bright core!
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0.0, Color3.fromRGB(52, 56, 68)),
				ColorSequenceKeypoint.new(0.5, Color3.fromRGB(24, 26, 34)),
				ColorSequenceKeypoint.new(1.0, Color3.fromRGB(10, 11, 16)),
			})
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 7.2),
				NumberSequenceKeypoint.new(0.4, 17.5),
				NumberSequenceKeypoint.new(1.0, 27.0),
			})
			pe.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.50),
				NumberSequenceKeypoint.new(0.25, 0.26),
				NumberSequenceKeypoint.new(0.72, 0.62),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			pe.Lifetime = NumberRange.new(1.9, 3.3)
			pe.Speed = NumberRange.new(14, 38)
			pe.SpreadAngle = Vector2.new(84, 84)
			pe.EmissionDirection = Enum.NormalId.Top
			pe.Acceleration = Vector3.new(0, 2.8, 0)
			pe.Drag = 1.9
			pe.RotSpeed = NumberRange.new(-28, 28)
			pe.LightEmission = 0.0
			pe.LightInfluence = 0.15
		elseif kind == "smoke_core_flash" then
			-- Bright lit misty core illuminating the center explosion heart (matches frame_04 & thumb_maxres!)
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0.0, Color3.fromRGB(255, 255, 255)),
				ColorSequenceKeypoint.new(0.5, Color3.fromRGB(224, 232, 248)),
				ColorSequenceKeypoint.new(1.0, Color3.fromRGB(142, 150, 168)),
			})
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 6.2),
				NumberSequenceKeypoint.new(0.35, 13.5),
				NumberSequenceKeypoint.new(1.0, 20.0),
			})
			pe.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.26),
				NumberSequenceKeypoint.new(0.28, 0.30),
				NumberSequenceKeypoint.new(0.7, 0.68),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			pe.Lifetime = NumberRange.new(0.85, 1.65)
			pe.Speed = NumberRange.new(8, 24)
			pe.SpreadAngle = Vector2.new(75, 75)
			pe.Acceleration = Vector3.new(0, 5.5, 0)
			pe.Drag = 2.0
			pe.RotSpeed = NumberRange.new(-35, 35)
			pe.LightEmission = 0.48
			pe.LightInfluence = 0.1
		elseif kind == "smoke_plume" or kind == "smoke_lingering_plume" then
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new(Color3.fromRGB(205, 212, 226), Color3.fromRGB(58, 62, 76))
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 6.5),
				NumberSequenceKeypoint.new(0.45, 16.0),
				NumberSequenceKeypoint.new(1.0, 26.0),
			})
			pe.Transparency = makeAlphaFade(0.34, 0.16)
			pe.Lifetime = NumberRange.new(2.2, 3.6)
			pe.Speed = NumberRange.new(6, 18)
			pe.SpreadAngle = Vector2.new(74, 74)
			pe.Acceleration = Vector3.new(0, 3.8, 0)
			pe.Drag = 1.3
			pe.RotSpeed = NumberRange.new(-22, 22)
			pe.LightEmission = 0.16
			pe.LightInfluence = 0.22
		elseif kind == "void_abyss_cloud" then
			-- Velvety matte pitch-black abyssal nebula cloud (ZERO specular reflection, matches frame_08.png!)
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new(Color3.fromRGB(0, 0, 2))
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 4.5),
				NumberSequenceKeypoint.new(0.35, 10.5),
				NumberSequenceKeypoint.new(0.82, 8.8),
				NumberSequenceKeypoint.new(1.0, 1.2),
			})
			pe.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.72),
				NumberSequenceKeypoint.new(0.22, 0.04),
				NumberSequenceKeypoint.new(0.75, 0.06),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			pe.Lifetime = NumberRange.new(0.55, 0.92)
			pe.Speed = NumberRange.new(1.5, 5.5)
			pe.SpreadAngle = Vector2.new(180, 180)
			pe.Drag = 3.2
			pe.RotSpeed = NumberRange.new(-48, 48)
			pe.LightEmission = 0
			pe.LightInfluence = 0
		elseif kind == "prism_floor_glints" then
			-- Subtle prismatic floor motes drifting around the kneeling caster during Void Abyss (frame_08.png!)
			pe.Texture = "rbxasset://textures/particles/fire_main.dds"
			pe.Color = makePrismColorSeq(bcfg.palette)
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.0),
				NumberSequenceKeypoint.new(0.35, 0.85),
				NumberSequenceKeypoint.new(1.0, 0.0),
			})
			pe.Transparency = makeAlphaFade(0.18, 0.3)
			pe.Lifetime = NumberRange.new(0.65, 1.25)
			pe.Speed = NumberRange.new(1.5, 5.5)
			pe.SpreadAngle = Vector2.new(85, 85)
			pe.Acceleration = Vector3.new(0, 2.2, 0)
			pe.Drag = 1.8
			pe.LightEmission = 1.0
			pe.LightInfluence = 0
		elseif kind == "prism_sparks" then
			pe.Texture = "rbxasset://textures/particles/fire_main.dds"
			pe.Color = makePrismColorSeq(bcfg.palette)
			pe.Orientation = Enum.ParticleOrientation.VelocityParallel
			pe.Squash = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 2.2),
				NumberSequenceKeypoint.new(1.0, 0.2),
			})
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.52),
				NumberSequenceKeypoint.new(0.4, 0.28),
				NumberSequenceKeypoint.new(1.0, 0.0),
			})
			pe.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.0),
				NumberSequenceKeypoint.new(0.7, 0.25),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			pe.Lifetime = NumberRange.new(0.45, 1.15)
			pe.Speed = NumberRange.new(30, 68)
			pe.SpreadAngle = Vector2.new(78, 78)
			pe.Acceleration = Vector3.new(0, -24, 0)
			pe.Drag = 1.5
			pe.LightEmission = 1.0
			pe.LightInfluence = 0
		else
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new(Color3.fromRGB(4, 4, 8))
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 2.0),
				NumberSequenceKeypoint.new(0.5, 4.4),
				NumberSequenceKeypoint.new(1.0, 0.2),
			})
			pe.Transparency = makeAlphaFade(0.14, 0.15)
			pe.Lifetime = NumberRange.new(0.35, 0.78)
			pe.Speed = NumberRange.new(12, 28)
			pe.SpreadAngle = Vector2.new(85, 85)
			pe.Drag = 2.4
			pe.LightEmission = 0
			pe.LightInfluence = 0
		end
		pe.Parent = anchor
		pe:Emit(tonumber(bcfg.count) or 32)
	end

	-- 5. Spinning 3D Physics Debris Shards (signature dark emerald-jade + obsidian + razor white slivers!)
	type ShardGroup = {
		cfg: { [string]: any },
		spawned: boolean,
		items: { { part: BasePart, pos: Vector3, vel: Vector3, rot: Vector3, spin: Vector3, age: number, life: number } },
	}
	local shardGroups: { ShardGroup } = {}
	for _, dcfg in ipairs(spec.shards or {}) do
		table.insert(shardGroups, { cfg = dcfg, spawned = false, items = {} })
	end

	local SHARD_PALETTE = {
		Color3.fromRGB(10, 12, 16),   -- Obsidian shard
		Color3.fromRGB(22, 136, 62),  -- Signature dark emerald leaf/crystal shard (thumb_maxres.jpg & frame_09!)
		Color3.fromRGB(12, 14, 18),   -- Obsidian shard
		Color3.fromRGB(34, 178, 84),  -- Deep jade crystal shard
		Color3.fromRGB(246, 250, 255), -- Sharp white sliver
		Color3.fromRGB(18, 112, 54),  -- Forest emerald shard
	}

	local function spawnShardGroup(sg: ShardGroup)
		sg.spawned = true
		local count = tonumber(sg.cfg.count) or 22
		local proto = protos["vfx_prism_shard"]
		local acf = resolveAnchor(sg.cfg.anchor)
		local floorY = acf.Position.Y + 0.32
		for i = 1, count do
			local ang = (i / count) * math.pi * 2 + (math.random() - 0.5) * 0.45
			local hSpd = 14 + math.random() * 28
			local vSpd = 20 + math.random() * 34
			local part: BasePart
			if proto then
				part = proto:Clone()
				local sc = 0.65 + math.random() * 1.15
				part.Size = proto.Size * Vector3.new(sc, sc * 1.5, sc * 0.7)
			else
				local p = Instance.new("Part")
				p.Size = Vector3.new(0.42, 1.35, 0.25)
				p.Anchored = true
				p.CanCollide = false
				p.CastShadow = false
				part = p
			end
			local col = SHARD_PALETTE[((i - 1) % #SHARD_PALETTE) + 1]
			part.Color = col
			part.Material = if col.R > 0.85 then Enum.Material.Neon else Enum.Material.SmoothPlastic
			part.Transparency = 0
			local startPos = acf.Position + Vector3.new(math.cos(ang) * 2.2, 1.4 + math.random() * 3.0, math.sin(ang) * 2.2)
			part.CFrame = CFrame.new(startPos)
			part.Parent = rootFolder
			table.insert(sg.items, {
				part = part,
				pos = startPos,
				vel = Vector3.new(math.cos(ang) * hSpd, vSpd, math.sin(ang) * hSpd),
				rot = Vector3.new(math.random() * 6, math.random() * 6, math.random() * 6),
				spin = Vector3.new((math.random() - 0.5) * 16, (math.random() - 0.5) * 16, (math.random() - 0.5) * 16),
				age = 0,
				life = 1.25 + math.random() * 0.85,
			})
		end
		sg.cfg._floorY = floorY
	end

	-- Pre-resolve frames once. Older packs only supply puff and erode rectangles.
	local groundLayers: { [string]: boolean } = {}
	local smokeFrames: { { number } } = {}
	if atlas then
		for i = 0, 7 do
			local frame = atlas.rects["anime_smoke_" .. i]
			if not frame then
				break
			end
			table.insert(smokeFrames, frame)
		end
	end
	type AnimePuffItem = {
		parts: { Part },
		imgs: { ImageLabel },
		origin: Vector3,
		dir: Vector3,
		r0: number,
		r1: number,
		y0: number,
		y1: number,
		peakScale: number,
		baseYaw: number,
		spinY: number,
		age: number,
		life: number,
		delay: number,
		baseTrans: number,
		isHorizontal: boolean,
		hasGroundLayer: boolean,
	}
	type AnimeSmokeGroup = {
		cfg: { [string]: any },
		spawned: boolean,
		items: { AnimePuffItem },
	}
	local animeSmokeGroups: { AnimeSmokeGroup } = {}
	for _, acfg in ipairs(spec.animeSmoke or {}) do
		if acfg.kind == "ground_plume_flat" then
			groundLayers[acfg.anchor or "target"] = true
		end
		table.insert(animeSmokeGroups, { cfg = acfg, spawned = false, items = {} })
	end

	local function getAnimeSmokeColors(palette: string?): { Color3 }
		if palette == "crimson" then
			return {
				Color3.fromRGB(255, 224, 214),
				Color3.fromRGB(168, 56, 72),
				Color3.fromRGB(64, 24, 36),
				Color3.fromRGB(218, 214, 224),
			}
		elseif palette == "void" then
			return {
				Color3.fromRGB(242, 226, 255),
				Color3.fromRGB(152, 92, 232),
				Color3.fromRGB(58, 34, 108),
				Color3.fromRGB(210, 196, 242),
			}
		elseif palette == "gold" then
			return {
				Color3.fromRGB(255, 248, 224),
				Color3.fromRGB(212, 184, 132),
				Color3.fromRGB(92, 76, 56),
				Color3.fromRGB(238, 228, 206),
			}
		end
		-- Iconic crisp 3-tone painterly anime smoke (bright sunlit silver-white crest + cool mid-slate + dark shadowed slate!)
		return {
			Color3.fromRGB(246, 248, 255),
			Color3.fromRGB(178, 186, 204),
			Color3.fromRGB(84, 92, 112),
			Color3.fromRGB(224, 230, 244),
		}
	end

	local function spawnAnimeSmokeBurst(
		itemsOut: { AnimePuffItem },
		acf: CFrame,
		kind: string,
		count: number,
		r0: number,
		r1: number,
		scalePeak: number,
		lifeSec: number,
		palette: string?,
		anchor: string?
	)
		local puffRect = atlas and atlas.rects and atlas.rects.anime_smoke_puff
		if not (atlas and atlas.content and puffRect) then
			return
		end
		local colors = getAnimeSmokeColors(palette)
		local isBurst = (kind == "billow_burst" or kind == "impact_puff")
		local isFlat = (kind == "ground_plume_flat")

		for i = 1, count do
			local ang = ((i - 1) / math.max(1, count)) * math.pi * 2 + (math.random() - 0.5) * (math.pi / math.max(4, count))
			local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
			local tier = (i - 1) % 3
			-- Keep the dust neutral, with only reflected color from the attack.
			local col = Color3.fromRGB(214, 211, 208):Lerp(colors[((i - 1) % #colors) + 1], 0.32)

			local tilt = math.random(-32, 32)
			local parts: { Part } = {}
			local imgs: { ImageLabel } = {}
			do
				local card = Instance.new("Part")
				card.Name = "AnimeSmokeCel"
				card.Transparency = 1
				card.Anchored = true
				card.CanCollide = false
				card.CanQuery = false
				card.CastShadow = false
				card.Size = Vector3.new(0.2, 0.2, 0.05)
				card.CFrame = acf
				card.Parent = rootFolder
				local faces = if isFlat then { Enum.NormalId.Top } else { Enum.NormalId.Front }
				for _, face in ipairs(faces) do
					local sg = Instance.new("SurfaceGui")
					sg.Face = face
					sg.LightInfluence = 0
					sg.Brightness = 1
					sg.ClipsDescendants = true
					sg.Parent = card
					local il = Instance.new("ImageLabel")
					il.Size = UDim2.fromScale(1, 1)
					il.BackgroundTransparency = 1
					il.ImageContent = atlas.content
					il.ImageColor3 = col
					il.Rotation = tilt
					il.ImageRectOffset = Vector2.new(puffRect[1], puffRect[2])
					il.ImageRectSize = Vector2.new(puffRect[3], puffRect[4])
					il.ImageTransparency = 1
					il.Parent = sg
					table.insert(imgs, il)
				end
				table.insert(parts, card)
			end

			local lr0 = if isBurst then r0 * (0.25 + math.random() * 0.65) else r0 * (0.70 + tier * 0.20)
			local lr1 = if isBurst then r1 * (0.65 + math.random() * 0.45) else r1 * (0.80 + tier * 0.14 + math.random() * 0.14)
			local peak = scalePeak * (0.72 + math.random() * 0.46)
			local ly0 = if isFlat then 0.12 + i * 0.01 else peak * 0.12
			local ly1 = if isFlat then ly0 + 0.16 else peak * (if isBurst then 0.52 + math.random() * 0.32 else 0.32 + tier * 0.06)

			table.insert(itemsOut, {
				parts = parts,
				imgs = imgs,
				origin = acf.Position,
				dir = dir,
				r0 = lr0,
				r1 = lr1,
				y0 = ly0,
				y1 = ly1,
				peakScale = peak,
				baseYaw = ang + math.pi * 0.5,
				spinY = (math.random() - 0.5) * 0.7,
				age = 0,
				life = lifeSec * (0.82 + math.random() * 0.36),
				delay = (tier * 0.025) + math.random() * 0.05,
				baseTrans = if isFlat then 0.61 else 0.24 + tier * 0.08,
				hasGroundLayer = kind == "ground_ring" and groundLayers[anchor or "target"] == true,
				isHorizontal = isFlat,
			})
		end
	end

	-- 6. Dynamic Impact PointLights
	type ActiveLight = {
		anchor: Part,
		light: PointLight,
		cfg: { [string]: any },
	}
	local activeLights: { ActiveLight } = {}
	for _, lcfg in ipairs(spec.lights or {}) do
		local acf = resolveAnchor(lcfg.anchor)
		local a = Instance.new("Part")
		a.Transparency = 1
		a.Anchored = true
		a.CanCollide = false
		a.CanQuery = false
		a.Size = Vector3.new(0.2, 0.2, 0.2)
		a.CFrame = acf * CFrame.new(toVec3(lcfg.offset, Vector3.new(0, 6, 0)))
		a.Parent = rootFolder
		local pl = Instance.new("PointLight")
		pl.Color = toColor3(lcfg.color, Color3.fromRGB(255, 255, 255))
		pl.Brightness = 0
		pl.Range = tonumber(lcfg.range) or 56
		pl.Shadows = false
		pl.Parent = a
		table.insert(activeLights, { anchor = a, light = pl, cfg = lcfg })
	end

	-- 9. Curved Target-Tracking Detailed Homing Blasts + On-Impact Swirling Shockwave Micro-Detonations!
	type MicroImpact = {
		age: number,
		dur: number,
		pos: Vector3,
		radius: number,
		dome: BasePart?,
		domeBase: Vector3,
		ring: BasePart?,
		ringBase: Vector3,
		slash: BasePart?,
		slashBase: Vector3,
		light: PointLight?,
	}
	local activeMicroImpacts: { MicroImpact } = {}
	local homingShakePulse = 0.0

	local function spawnHomingImpact(hitPos: Vector3, radius: number, palette: string?)
		local hitGround = Vector3.new(hitPos.X, targetGroundPos.Y, hitPos.Z)
		local hitCf = CFrame.new(hitPos)
		local dome: BasePart? = nil
		local domeBase = Vector3.new(2, 2, 2)
		if protos["vfx_shock_dome"] then
			local cl = protos["vfx_shock_dome"]:Clone()
			cl.Name = "HomingHitDome"
			cl.Material = Enum.Material.Neon
			cl.Color = makePrismColorSeq(palette).Keypoints[2].Value
			cl.Transparency = 0.9
			cl.CFrame = CFrame.new(hitGround + Vector3.new(0, 0.2, 0))
			cl.Parent = rootFolder
			dome = cl
			domeBase = cl.Size
		end
		local ring: BasePart? = nil
		local ringBase = Vector3.new(2, 2, 2)
		if protos["vfx_halo_ring"] then
			local cl = protos["vfx_halo_ring"]:Clone()
			cl.Name = "HomingHitRing"
			cl.Material = Enum.Material.Neon
			cl.Color = Color3.fromRGB(255, 255, 255)
			cl.Transparency = 0.05
			cl.CFrame = hitCf * CFrame.Angles(math.rad(math.random(-28, 28)), math.rad(math.random(0, 180)), math.rad(math.random(-24, 24)))
			cl.Parent = rootFolder
			ring = cl
			ringBase = cl.Size
		end
		local slash: BasePart? = nil
		local slashBase = Vector3.new(2, 2, 2)
		if protos["vfx_slash_crescent"] then
			local cl = protos["vfx_slash_crescent"]:Clone()
			cl.Name = "HomingHitInkSlash"
			cl.Material = Enum.Material.SmoothPlastic
			cl.Color = Color3.fromRGB(6, 7, 11)
			cl.Transparency = 0.08
			cl.CFrame = hitCf * CFrame.Angles(math.rad(math.random(-35, 35)), math.rad(math.random(0, 180)), 0)
			cl.Parent = rootFolder
			slash = cl
			slashBase = cl.Size
		end

		local lPart = Instance.new("Part")
		lPart.Transparency = 1; lPart.Anchored = true; lPart.CanCollide = false; lPart.CanQuery = false
		lPart.Size = Vector3.new(0.2, 0.2, 0.2)
		lPart.CFrame = hitCf
		lPart.Parent = rootFolder
		local pl = Instance.new("PointLight")
		pl.Color = Color3.fromRGB(245, 250, 255)
		pl.Brightness = 5.5
		pl.Range = radius * 4.5
		pl.Shadows = false
		pl.Parent = lPart

		-- Layered impact burst right on the Target Mob: CRISP PAINTERLY ANIME SMOKE BILLOWS + sparks (NO blurry fog & NO plastic balls!)
		fireBurst({ kind = "prism_sparks", count = 32, offset = { 0, 0, 0 }, emitterSize = { 1.5, 1.5, 1.5 }, palette = palette or "chromatic_opus" }, hitCf)
		local impactSmokeGroup: AnimeSmokeGroup = { cfg = { startTime = 0 }, spawned = true, items = {} }
		spawnAnimeSmokeBurst(impactSmokeGroup.items, CFrame.new(hitGround), "impact_puff", 8, 0.9, radius * 0.95, 5.2, 0.68, palette)
		table.insert(animeSmokeGroups, impactSmokeGroup)

		homingShakePulse = math.max(homingShakePulse, 0.42)
		table.insert(activeMicroImpacts, {
			age = 0,
			dur = 0.52,
			pos = hitGround,
			radius = radius,
			dome = dome,
			domeBase = domeBase,
			ring = ring,
			ringBase = ringBase,
			slash = slash,
			slashBase = slashBase,
			light = pl,
		})
	end

	type ActiveHoming = {
		cfg: { [string]: any },
		head: Part,
		orbitNode: Part,
		halo: BasePart?,
		trails: { Trail },
		emitters: { ParticleEmitter },
		startPos: Vector3,
		launched: boolean,
		impacted: boolean,
	}
	local activeHomings: { ActiveHoming } = {}
	for _, hcfg in ipairs(spec.homingBlasts or {}) do
		local head = Instance.new("Part")
		head.Name = "VfxHoming_" .. tostring(hcfg.id or "Blast")
		head.Shape = Enum.PartType.Ball
		local cs = tonumber(hcfg.coreScale) or 1.15
		head.Size = Vector3.new(cs, cs, cs)
		head.Material = Enum.Material.Neon
		head.Color = Color3.fromRGB(255, 255, 255)
		head.Transparency = 1
		head.Anchored = true
		head.CanCollide = false
		head.CanQuery = false
		head.CastShadow = false
		head.CFrame = casterCf * CFrame.new(0, 3.6, 0)
		head.Parent = rootFolder

		-- Braided satellite orbit node spiraling around the bolt!
		local orbitNode = Instance.new("Part")
		orbitNode.Name = "HomingOrbit"
		orbitNode.Size = Vector3.new(0.2, 0.2, 0.2)
		orbitNode.Transparency = 1
		orbitNode.Anchored = true
		orbitNode.CanCollide = false
		orbitNode.CanQuery = false
		orbitNode.CastShadow = false
		orbitNode.CFrame = head.CFrame
		orbitNode.Parent = rootFolder

		local tw = tonumber(hcfg.trailWidth) or 1.5
		local trails: { Trail } = {}
		local function addTrail(parentPart: Part, halfW: number, colSeq: ColorSequence, lightEm: number, life: number)
			local a0 = Instance.new("Attachment"); a0.Position = Vector3.new(0, halfW, 0); a0.Parent = parentPart
			local a1 = Instance.new("Attachment"); a1.Position = Vector3.new(0, -halfW, 0); a1.Parent = parentPart
			local tr = Instance.new("Trail")
			tr.Attachment0 = a0
			tr.Attachment1 = a1
			tr.Lifetime = life
			tr.MinLength = 0.06
			tr.FaceCamera = true
			tr.LightEmission = lightEm
			tr.LightInfluence = 0
			tr.Color = colSeq
			tr.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.02),
				NumberSequenceKeypoint.new(0.55, 0.28),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			tr.WidthScale = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 1.0),
				NumberSequenceKeypoint.new(0.55, 0.62),
				NumberSequenceKeypoint.new(1.0, 0.04),
			})
			tr.Enabled = false
			tr.Parent = parentPart
			table.insert(trails, tr)
		end

		-- Triple braided trail: outer white/prism glow + crisp pitch-black ink stroke + spiraling energy filament!
		addTrail(head, tw * 0.56, makePrismColorSeq(hcfg.palette or "chromatic_opus"), 0.95, 0.42)
		addTrail(head, tw * 0.26, ColorSequence.new(Color3.fromRGB(4, 4, 8)), 0.0, 0.36)
		addTrail(orbitNode, tw * 0.22, makePrismColorSeq("mono_white"), 0.95, 0.32)

		-- Sparks follow the ink trail. Smoke starts on contact.
		local emitters: { ParticleEmitter } = {}
		local peSpark = Instance.new("ParticleEmitter")
		peSpark.Texture = "rbxasset://textures/particles/fire_main.dds"
		peSpark.Color = makePrismColorSeq(hcfg.palette or "chromatic_opus")
		peSpark.Orientation = Enum.ParticleOrientation.VelocityParallel
		peSpark.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.38), NumberSequenceKeypoint.new(1, 0) })
		peSpark.Lifetime = NumberRange.new(0.18, 0.36)
		peSpark.Speed = NumberRange.new(4, 12)
		peSpark.SpreadAngle = Vector2.new(180, 180)
		peSpark.Rate = 52
		peSpark.LightEmission = 1.0
		peSpark.Enabled = false
		peSpark.Parent = head
		table.insert(emitters, peSpark)

		-- Spinning mini halo ring around projectile core for sleek silhouette!
		local halo: BasePart? = nil
		if protos["vfx_halo_ring"] then
			local cl = protos["vfx_halo_ring"]:Clone()
			cl.Name = "HomingMiniHalo"
			cl.Material = Enum.Material.Neon
			cl.Color = Color3.fromRGB(255, 255, 255)
			cl.Size = cl.Size * Vector3.new(1.8, 3.0, 1.8)
			cl.Transparency = 1
			cl.Parent = rootFolder
			halo = cl
		end

		table.insert(activeHomings, {
			cfg = hcfg,
			head = head,
			orbitNode = orbitNode,
			halo = halo,
			trails = trails,
			emitters = emitters,
			startPos = casterGroundPos + Vector3.new(0, 3.6, 0),
			launched = false,
			impacted = false,
		})
	end

	-- 10. Explicit Timed Target Hit-Reactions (e.g. final Chromatic Opus detonation launch!)
	type PendingReaction = {
		cfg: { [string]: any },
		fired: boolean,
	}
	local pendingReactions: { PendingReaction } = {}
	for _, rcfg in ipairs(spec.targetReactions or {}) do
		table.insert(pendingReactions, { cfg = rcfg, fired = false })
	end

	local impactFrames = spec.impactFrames or {}
	local conn: RBXScriptConnection? = nil

	local function cleanup()
		if not running then
			return
		end
		running = false
		if conn then
			conn:Disconnect()
			conn = nil
		end
		if casterAnimHandle and casterAnimHandle.Stop then
			casterAnimHandle.Stop()
			casterAnimHandle = nil
		end
		if cam and activeFovOffset ~= 0 then
			cam.FieldOfView = baseFov
			activeFovOffset = 0
		end
		if tempCC then
			tempCC:Destroy()
			tempCC = nil
		end
		if tempBloom then
			tempBloom:Destroy()
			tempBloom = nil
		end
		if caGui then
			caGui:Destroy()
			caGui = nil
		end
		if rootFolder.Parent then
			rootFolder:Destroy()
		end
	end

	local function sampleHomingPos(h: ActiveHoming, u: number): Vector3
		local tPos = getRigChestPos(targetRig, targetGroundPos + Vector3.new(0, 3.2, 0))
		local sPos = h.startPos
		local delta = tPos - sPos
		local dist = math.max(6, delta.Magnitude)
		local fwd = if delta.Magnitude > 0.1 then delta.Unit else fwdDir
		local right = fwd:Cross(Vector3.yAxis)
		if right.Magnitude < 0.01 then
			right = Vector3.xAxis
		else
			right = right.Unit
		end

		local style = tostring(h.cfg.curveStyle or "high_arc")
		local arcH = tonumber(h.cfg.arcHeight) or 14.0
		local lat = tonumber(h.cfg.lateralCurve) or 8.0

		if style == "loop_left" or style == "loop_right" then
			-- Signature Plebarae frame_11 aerial loop-the-loop corkscrew homing trajectory!
			local side = if style == "loop_left" then -1 else 1
			local cp1 = sPos + fwd * (dist * 0.25) + right * (side * lat) + Vector3.new(0, arcH * 0.65, 0)
			local cp2 = sPos + fwd * (dist * 0.68) + right * (side * lat * 0.55) + Vector3.new(0, arcH * 0.52, 0)
			local baseP = cubicBezier(sPos, cp1, cp2, tPos, u)
			-- Smooth 360-degree vertical-lateral loop envelope peaking around u = 0.42!
			local loopEnv = math.sin(math.clamp((u - 0.10) / 0.62, 0, 1) * math.pi)
			local loopAng = u * math.pi * 2.2
			local loopR = 4.2 * loopEnv * loopEnv
			return baseP + right * (side * math.cos(loopAng) * loopR) + Vector3.new(0, math.sin(loopAng) * loopR, 0)
		elseif style == "ground_right" or style == "ground_left" then
			-- Low ground-skimming wide curve hugging the checkerboard floor before hooking into the target!
			local side = if style == "ground_left" then -1 else 1
			local cp1 = sPos + fwd * (dist * 0.22) + right * (side * lat) + Vector3.new(0, -1.6, 0)
			local cp2 = sPos + fwd * (dist * 0.78) + right * (side * lat * 0.92) + Vector3.new(0, -1.2, 0)
			local p = cubicBezier(sPos, cp1, cp2, tPos, u)
			return Vector3.new(p.X, math.max(targetGroundPos.Y + 0.85, p.Y), p.Z)
		else
			-- "high_arc": Iconic high soaring overhead ink-and-white parabolic arc (frame_02.png!)
			local cp1 = sPos + fwd * (dist * 0.28) + right * (lat * 0.35) + Vector3.new(0, arcH, 0)
			local cp2 = sPos + fwd * (dist * 0.78) + right * (lat * 0.25) + Vector3.new(0, arcH * 0.92, 0)
			return cubicBezier(sPos, cp1, cp2, tPos, u)
		end
	end

	local function sampleWhipPos(acf: CFrame, wcfg: { [string]: any }, u: number): Vector3
		local kind = tostring(wcfg.path or "arc_over")
		local r = tonumber(wcfg.radius) or 16
		local h = tonumber(wcfg.height) or 22
		local phase = math.rad(tonumber(wcfg.yawDeg) or 0)

		if kind == "caster_to_target" then
			-- Vivid foreground rainbow floor streak ripping from Caster straight into the explosion (frame_09 & frame_12!)
			local lat = tonumber(wcfg.lateralOffset) or -4.5
			local yOff = tonumber(wcfg.height) or 1.4
			local sPos = (casterCf * CFrame.new(lat * 0.6, yOff, -1.5)).Position
			local ePos = (targetCf * CFrame.new(lat * 0.25, yOff * 1.1, 2.0)).Position
			local mid = sPos:Lerp(ePos, u)
			local wave = math.sin(u * math.pi * 2.5) * 1.6
			return mid + casterCf.RightVector * wave + Vector3.new(0, math.sin(u * math.pi) * 0.8, 0)
		end

		local loc: Vector3
		if kind == "sky_vortex" then
			-- Descending jagged helical black-and-white tornado spiraling straight down from the sky onto the kneeling caster (frame_07!)
			local ang = u * math.pi * 6.5 + phase
			local rad = r * (1.0 - 0.78 * u) + math.sin(u * math.pi * 4.0) * 1.1
			loc = Vector3.new(math.cos(ang) * rad, 1.2 + h * (1.0 - u), math.sin(ang) * rad)
		elseif kind == "diagonal_lash" then
			local x = (u - 0.5) * r * 2.5
			local y = 1.6 + math.sin(u * math.pi) * h * 0.62 + math.sin(u * math.pi * 3.0) * 1.6
			local z = math.sin(u * math.pi * 2.0) * r * 0.52
			loc = CFrame.Angles(0, phase, 0):VectorToWorldSpace(Vector3.new(x, y, z))
		elseif kind == "orbit_ring" then
			local ang = u * math.pi * 2.1 + phase
			local rad = r * (0.42 + 0.68 * ease("OutExpo", u))
			loc = Vector3.new(math.cos(ang) * rad, h * (0.28 + 0.44 * math.sin(u * math.pi)), math.sin(ang) * rad)
		elseif kind == "ground_sweep" then
			-- Sweeping low curved rainbow/ink energy ribbon skimming right above the ground smoke (frame_04!)
			local ang = -math.pi * 0.65 + u * math.pi * 1.45 + phase
			local rad = r * (0.55 + 0.55 * ease("OutCubic", u))
			loc = Vector3.new(math.cos(ang) * rad, 1.1 + math.sin(u * math.pi * 3.0) * 0.85, math.sin(ang) * rad)
		else
			local ang = -math.pi * 0.5 + u * math.pi
			local x = math.sin(ang) * r
			local y = math.max(0.6, math.cos(ang) * h)
			local z = (u - 0.5) * r * 0.55
			loc = CFrame.Angles(0, phase, 0):VectorToWorldSpace(Vector3.new(x, y, z))
		end
		return (acf * CFrame.new(loc)).Position
	end

	conn = RunService.RenderStepped:Connect(function(dt: number)
		if not running then
			return
		end
		local stepDt = math.min(dt, 0.05)
		elapsed += stepDt

		if elapsed >= duration then
			cleanup()
			return
		end

		if casterAnimHandle then
			casterAnimHandle.SetTime(elapsed)
		end

		-- 9. Step Curved Target-Tracking Homing Blasts & Swirling Micro-Detonations!
		for _, h in ipairs(activeHomings) do
			local t0 = tonumber(h.cfg.launchTime) or 0
			local fDur = math.max(0.12, tonumber(h.cfg.flightDuration) or 0.52)
			if elapsed >= t0 and not h.impacted then
				if not h.launched then
					h.launched = true
					local fallbackHand = (casterCf * CFrame.new(0, 3.6, -1.2)).Position
					h.startPos = if ForgeCombatAnimator
						then ForgeCombatAnimator.GetHandPosition(casterRig, h.cfg.hand, fallbackHand)
						else fallbackHand
					h.head.CFrame = CFrame.new(h.startPos)
					h.head.Transparency = 0
					if h.halo then
						h.halo.Transparency = 0.08
					end
					for _, tr in ipairs(h.trails) do
						tr.Enabled = true
					end
					for _, pe in ipairs(h.emitters) do
						pe.Enabled = true
					end
				end
				local rawU = (elapsed - t0) / fDur
				if rawU >= 1.0 then
					h.impacted = true
					local hitPos = getRigChestPos(targetRig, targetGroundPos + Vector3.new(0, 3.2, 0))
					h.head.CFrame = CFrame.new(hitPos)
					h.head.Transparency = 1
					if h.halo then
						h.halo.Transparency = 1
					end
					for _, tr in ipairs(h.trails) do
						tr.Enabled = false
					end
					for _, pe in ipairs(h.emitters) do
						pe.Enabled = false
					end
					spawnHomingImpact(hitPos, tonumber(h.cfg.impactRadius) or 6.5, h.cfg.palette)
					if ForgeCombatAnimator and targetRig then
						ForgeCombatAnimator.PlayHitReaction(targetRig, tostring(h.cfg.hitReaction or "stagger_left"), h.startPos)
					end
				else
					-- Smooth accelerating homing curve (crisp launch -> snapping dive into target!)
					local u = ease("InOutQuad", rawU)
					local pCur = sampleHomingPos(h, u)
					local pNext = sampleHomingPos(h, math.min(1, u + 0.03))
					local cf = if (pNext - pCur).Magnitude > 0.01 then CFrame.lookAt(pCur, pNext) else CFrame.new(pCur)
					h.head.CFrame = cf
					local orbAng = elapsed * 28.0
					local crackle = math.noise(elapsed * 32.0, 2.7, 0.5) * 0.55
					h.orbitNode.CFrame = cf * CFrame.new(math.cos(orbAng) * (0.95 + crackle), math.sin(orbAng) * (0.95 - crackle), 0)
					if h.halo then
						h.halo.CFrame = cf * CFrame.Angles(math.pi * 0.5, elapsed * 14, 0)
					end
				end
			end
		end

		-- Step active homing impact swirling domes & rings
		for _, mi in ipairs(activeMicroImpacts) do
			if mi.age < mi.dur then
				mi.age += stepDt
				local u = math.clamp(mi.age / mi.dur, 0, 1)
				local eu = ease("OutExpo", u)
				if mi.dome then
					local sc = 0.65 + (mi.radius * 0.62) * eu
					mi.dome.Size = Vector3.new(mi.domeBase.X * sc, mi.domeBase.Y * sc * 0.55, mi.domeBase.Z * sc)
					mi.dome.CFrame = CFrame.new(mi.pos + Vector3.new(0, 0.15, 0)) * CFrame.Angles(0, elapsed * 8.5, 0)
					mi.dome.Transparency = 0.9 + 0.1 * ease("OutCubic", u)
				end
				if mi.ring then
					local sc = 0.8 + (mi.radius * 0.95) * eu
					mi.ring.Size = Vector3.new(mi.ringBase.X * sc, mi.ringBase.Y * 2.8, mi.ringBase.Z * sc)
					mi.ring.Transparency = 0.05 + 0.95 * ease("InQuad", u)
				end
				if mi.slash then
					local sc = 1.0 + (mi.radius * 0.88) * eu
					mi.slash.Size = Vector3.new(mi.slashBase.X * sc, mi.slashBase.Y * 1.4, mi.slashBase.Z * sc)
					mi.slash.CFrame = mi.slash.CFrame * CFrame.Angles(0, stepDt * 7.5, 0)
					mi.slash.Transparency = 0.10 + 0.90 * ease("InQuad", u)
				end
				if mi.light then
					mi.light.Brightness = 5.5 * (1 - eu)
				end
			end
		end

		-- 10. Trigger Explicit Timed Target Reactions
		for _, pr in ipairs(pendingReactions) do
			if not pr.fired and elapsed >= (tonumber(pr.cfg.startTime) or 0) then
				pr.fired = true
				if ForgeCombatAnimator and targetRig then
					ForgeCombatAnimator.PlayHitReaction(targetRig, tostring(pr.cfg.kind or "launch"), casterGroundPos)
				end
			end
		end

		-- 1. Update 3D Sculpted VFX Mesh Tracks
		for _, item in ipairs(activeMeshes) do
			local cfg = item.cfg
			local t0 = tonumber(cfg.startTime) or 0
			local dur = math.max(0.02, tonumber(cfg.duration) or 0.6)
			if elapsed < t0 then
				item.part.Transparency = 1
			elseif elapsed <= t0 + dur then
				local rawU = (elapsed - t0) / dur
				local eu = ease(cfg.easing or "OutExpo", rawU)
				local s0 = toVec3(cfg.scale0, Vector3.new(1, 1, 1))
				local s1 = toVec3(cfg.scale1, Vector3.new(12, 12, 12))
				local sc = s0:Lerp(s1, eu)
				item.part.Size = Vector3.new(
					math.max(0.06, item.baseSize.X * sc.X),
					math.max(0.06, item.baseSize.Y * sc.Y),
					math.max(0.06, item.baseSize.Z * sc.Z)
				)
				local o0 = toVec3(cfg.offset0, Vector3.zero)
				local o1 = toVec3(cfg.offset1, o0)
				local posOff = o0:Lerp(o1, eu)
				local r0 = toVec3(cfg.rotDeg0, Vector3.zero)
				local r1 = toVec3(cfg.rotDeg1, r0)
				local spin = toVec3(cfg.spinDegPerSec, Vector3.zero) * (elapsed - t0)
				local rCur = r0:Lerp(r1, eu) + spin
				item.part.CFrame = item.anchorCf
					* CFrame.new(posOff)
					* CFrame.Angles(math.rad(rCur.X), math.rad(rCur.Y), math.rad(rCur.Z))
				local c0 = toColor3(cfg.color0, Color3.fromRGB(255, 255, 255))
				local c1 = toColor3(cfg.color1, c0)
				item.part.Color = c0:Lerp(c1, rawU)

				local tr0 = tonumber(cfg.trans0) or 0.0
				local tr1 = tonumber(cfg.trans1) or 1.0
				local fadeInFrac = tonumber(cfg.fadeInFrac) or 0.08
				local holdFrac = tonumber(cfg.holdFrac) or 0.42
				if rawU < fadeInFrac then
					item.part.Transparency = 1 - (1 - tr0) * (rawU / math.max(0.01, fadeInFrac))
				elseif rawU < holdFrac then
					item.part.Transparency = tr0
				else
					local fu = (rawU - holdFrac) / math.max(0.01, 1 - holdFrac)
					item.part.Transparency = tr0 + (tr1 - tr0) * ease("InQuad", fu)
				end
			elseif not item.done then
				item.done = true
				item.part.Transparency = 1
			end
		end

		-- 2. Update Parametric 3D Ink & Prism Whip Trails
		for _, w in ipairs(activeWhips) do
			local cfg = w.cfg
			local t0 = tonumber(cfg.startTime) or 0
			local dur = math.max(0.05, tonumber(cfg.duration) or 0.45)
			if elapsed >= t0 and elapsed <= t0 + dur then
				local u = (elapsed - t0) / dur
				local pCur = sampleWhipPos(w.anchorCf, cfg, u)
				local pNext = sampleWhipPos(w.anchorCf, cfg, math.min(1, u + 0.03))
				if (pNext - pCur).Magnitude > 0.01 then
					w.node.CFrame = CFrame.lookAt(pCur, pNext)
				else
					w.node.CFrame = CFrame.new(pCur)
				end
				if not w.started then
					w.started = true
					for _, tr in ipairs(w.trails) do
						tr.Enabled = true
					end
				end
			elseif w.started and not w.done then
				w.done = true
				for _, tr in ipairs(w.trails) do
					tr.Enabled = false
				end
			end
		end

		-- 3. Update 3D SurfaceGui Shockwaves, Prism Curtains, Starburst Rays & Matte Void Abyss
		for _, sf in ipairs(activeSurfaces) do
			local cfg = sf.cfg
			local t0 = tonumber(cfg.startTime) or 0
			local dur = math.max(0.04, tonumber(cfg.duration) or 0.7)
			if elapsed < t0 or elapsed > t0 + dur then
				if not sf.done and elapsed > t0 + dur then
					sf.done = true
					for _, il in ipairs(sf.imgs) do
						il.ImageTransparency = 1
					end
				end
			else
				local rawU = (elapsed - t0) / dur
				local eu = ease(cfg.easing or "OutExpo", rawU)
				local kind = tostring(cfg.kind or "ground_disc")
				local sz0 = toVec3(cfg.size0, Vector3.new(2, 2, 2))
				local sz1 = toVec3(cfg.size1, Vector3.new(34, 34, 34))
				local sz = sz0:Lerp(sz1, eu)
				local off = toVec3(cfg.offset, Vector3.new(0, 0.2, 0))
				local spinY = math.rad((tonumber(cfg.spinDegPerSec) or 0) * (elapsed - t0))

				local angles: { number } = if kind == "ground_disc"
					then { 0 }
					elseif kind == "prism_curtain" or kind == "void_abyss" then { 0, 45, 90, 135 }
					else { 0, 60, 120 }
				for idx, card in ipairs(sf.parts) do
					local baseAng = math.rad(angles[idx] or 0)
					if kind == "ground_disc" then
						card.Size = Vector3.new(math.max(0.2, sz.X), 0.05, math.max(0.2, sz.Z))
						card.CFrame = sf.anchorCf * CFrame.new(off) * CFrame.Angles(0, spinY, 0)
					else
						card.Size = Vector3.new(math.max(0.2, sz.X), math.max(0.2, sz.Y), 0.05)
						card.CFrame = CFrame.new((sf.anchorCf * CFrame.new(off)).Position) * CFrame.Angles(0, baseAng + spinY, 0)
					end
				end

				local tr0 = tonumber(cfg.trans0) or 0.04
				local fadeIn = tonumber(cfg.fadeInFrac) or 0.08
				local hold = tonumber(cfg.holdFrac) or 0.35
				local alphaTr: number
				if rawU < fadeIn then
					alphaTr = 1 - (1 - tr0) * (rawU / math.max(0.01, fadeIn))
				elseif rawU < hold then
					alphaTr = tr0
				else
					alphaTr = tr0 + (1 - tr0) * ease("InQuad", (rawU - hold) / math.max(0.01, 1 - hold))
				end
				for _, il in ipairs(sf.imgs) do
					il.ImageTransparency = math.clamp(alphaTr, 0, 1)
				end
			end
		end

		-- 4. Trigger Timed ParticleEmitter Bursts
		for _, pb in ipairs(pendingBursts) do
			if not pb.fired and elapsed >= (tonumber(pb.cfg.startTime) or 0) then
				pb.fired = true
				fireBurst(pb.cfg, nil)
			end
		end

		-- 5. Step 3D Gravity-Arc Spinning Debris Shards
		for _, sg in ipairs(shardGroups) do
			local t0 = tonumber(sg.cfg.startTime) or 0
			if not sg.spawned and elapsed >= t0 then
				spawnShardGroup(sg)
			end
			if sg.spawned then
				local floorY = tonumber(sg.cfg._floorY) or 0.32
				for _, sh in ipairs(sg.items) do
					sh.age += stepDt
					if sh.age >= sh.life then
						sh.part.Transparency = 1
					else
						sh.vel += Vector3.new(0, -64 * stepDt, 0)
						sh.pos += sh.vel * stepDt
						if sh.pos.Y < floorY then
							sh.pos = Vector3.new(sh.pos.X, floorY, sh.pos.Z)
							sh.vel = Vector3.new(sh.vel.X * 0.55, math.abs(sh.vel.Y) * 0.32, sh.vel.Z * 0.55)
						end
						sh.rot += sh.spin * stepDt
						sh.part.CFrame = CFrame.new(sh.pos) * CFrame.Angles(sh.rot.X, sh.rot.Y, sh.rot.Z)
						local fu = sh.age / sh.life
						sh.part.Transparency = if fu > 0.65 then (fu - 0.65) / 0.35 else 0
					end
				end
			end
		end

		-- The dust front travels first, then rolls upward and disperses in place.
		local puffRect = atlas and atlas.rects and atlas.rects.anime_smoke_puff
		local erodeRect = atlas and atlas.rects and atlas.rects.anime_smoke_erode
		-- Crossfade edge-on cards into the ground layer as the camera looks down.
		local overhead = if cam then math.clamp((-cam.CFrame.LookVector.Y - 0.48) / 0.46, 0, 1) else 0
		-- Preserve a sightline to the moving target through foreground billows.
		local eye = if cam then cam.CFrame.Position else Vector3.zero
		local sight = getRigChestPos(targetRig, targetGroundPos + Vector3.yAxis * 3) - eye
		local distance = sight.Magnitude
		local forward = if distance > 0 then sight / distance else Vector3.zero
		for _, ag in ipairs(animeSmokeGroups) do
			local t0 = tonumber(ag.cfg.startTime) or 0
			if not ag.spawned and elapsed >= t0 then
				ag.spawned = true
				local acf = resolveAnchor(ag.cfg.anchor)
				spawnAnimeSmokeBurst(
					ag.items,
					acf,
					tostring(ag.cfg.kind or "ground_ring"),
					tonumber(ag.cfg.count) or 16,
					tonumber(ag.cfg.r0) or 2.5,
					tonumber(ag.cfg.r1) or 18.0,
					tonumber(ag.cfg.scale) or 7.5,
					tonumber(ag.cfg.duration) or 1.65,
					ag.cfg.palette,
					ag.cfg.anchor
				)
			end
			if ag.spawned then
				for _, pf in ipairs(ag.items) do
					pf.age += stepDt
					local localAge = pf.age - pf.delay
					if localAge < 0 then
						continue
					end
					local u = localAge / math.max(0.05, pf.life)
					if u >= 1.0 then
						for _, il in ipairs(pf.imgs) do
							il.ImageTransparency = 1
						end
					else
						local moveU = 0.76 * ease("OutExpo", u) + 0.24 * u
						local rCur = pf.r0 + (pf.r1 - pf.r0) * moveU
						local yCur = pf.y0 + (pf.y1 - pf.y0) * (0.44 * moveU + 0.56 * u)
						local scMult = 0.2 + 0.73 * ease("OutExpo", u) + 0.40 * u
						local pos = pf.origin + pf.dir * rCur + Vector3.new(0, yCur, 0)
						pf.baseYaw += pf.spinY * stepDt
						local s = math.max(0.4, pf.peakScale * scMult)
						local camPos = if cam then cam.CFrame.Position else (pos + Vector3.new(0, 0, 20))
						for _, card in ipairs(pf.parts) do
							if pf.isHorizontal then
								card.Size = Vector3.new(s * 1.45, 0.05, s * 1.15)
								card.CFrame = CFrame.new(pos) * CFrame.Angles(0, pf.baseYaw, 0)
							else
								-- Cylindrical World-Y billboard: strictly vertical (NEVER tilts flat from bird's-eye!) with ZERO X-cross seams!
								card.Size = Vector3.new(s * 1.32, s * 0.78, 0.05)
								local flatLook = Vector3.new(camPos.X, pos.Y, camPos.Z)
								if (flatLook - pos).Magnitude > 0.2 then
									card.CFrame = CFrame.lookAt(pos, flatLook)
								else
									card.CFrame = CFrame.new(pos) * CFrame.Angles(0, pf.baseYaw, 0)
								end
							end
						end
						local frame = smokeFrames[1 + math.floor(u * #smokeFrames)]
						local useRect = frame or (if u >= 0.44 and erodeRect then erodeRect else puffRect)
						local opacity = 1 - pf.baseTrans
						if pf.isHorizontal then
							opacity += pf.baseTrans * overhead * 0.58
						elseif pf.hasGroundLayer then
							opacity *= 1 - overhead
						end
						local along = (pos - eye):Dot(forward)
						if cam and along > 0 and along < distance then
							local clearance = (pos - eye - forward * along).Magnitude
							opacity *= math.clamp(clearance / (s * 0.65), 0.18, 1)
						end
						local fadeIn = math.min(u / 0.10, 1)
						local fadeOut = ease("InOutQuad", (u - 0.42) / 0.58)
						local tr = 1 - opacity * fadeIn * (1 - fadeOut)
						for _, il in ipairs(pf.imgs) do
							if useRect then
								il.ImageRectOffset = Vector2.new(useRect[1], useRect[2])
								il.ImageRectSize = Vector2.new(useRect[3], useRect[4])
							end
							il.ImageTransparency = math.clamp(tr, 0, 1)
						end
					end
				end
			end
		end

		-- 6. Step Dynamic Impact PointLights
		for _, al in ipairs(activeLights) do
			local t0 = tonumber(al.cfg.startTime) or 0
			local dur = math.max(0.05, tonumber(al.cfg.duration) or 0.5)
			if elapsed >= t0 and elapsed <= t0 + dur then
				local u = (elapsed - t0) / dur
				local peakB = tonumber(al.cfg.brightness) or 5.0
				al.light.Brightness = peakB * (1 - ease("OutExpo", u))
			else
				al.light.Brightness = 0
			end
		end

		-- 7. Step Anime Impact Frames, Chromatic Aberration Edge Overlay, Bloom, FOV & Camera Shake!
		local fovDelta = 0.0
		local shakeAmp = homingShakePulse
		homingShakePulse = math.max(0, homingShakePulse - stepDt * 3.2)
		local caAlpha = 0.0
		local ccActive = false
		local ccContrast, ccBright, ccSat = 0.0, 0.0, 0.0
		local bloomBoost = 0.0

		for _, imp in ipairs(impactFrames) do
			local t0 = tonumber(imp.startTime) or 0
			local dur = math.max(0.02, tonumber(imp.duration) or 0.14)
			if elapsed >= t0 and elapsed <= t0 + dur then
				local u = (elapsed - t0) / dur
				local env = 1 - ease("OutCubic", u)
				local pulse = math.sin(u * math.pi)
				fovDelta += (tonumber(imp.fovDelta) or 0) * (if imp.fovSmooth then pulse else env)
				shakeAmp = math.max(shakeAmp, (tonumber(imp.shake) or 0) * env)
				caAlpha = math.max(caAlpha, (tonumber(imp.caIntensity) or 0) * env)
				if imp.contrast or imp.brightness or imp.saturation then
					ccActive = true
					ccContrast = (tonumber(imp.contrast) or 0) * env
					ccBright = (tonumber(imp.brightness) or 0) * env
					ccSat = (tonumber(imp.saturation) or 0) * env
				end
				if imp.bloom then
					bloomBoost = math.max(bloomBoost, (tonumber(imp.bloom) or 0) * env)
				end
			end
		end

		if caImg then
			caImg.ImageTransparency = math.clamp(1 - caAlpha, 0, 1)
		end
		if ccActive then
			if not tempCC then
				tempCC = Instance.new("ColorCorrectionEffect")
				tempCC.Name = "ForgeVfxImpactCC"
				tempCC.Parent = Lighting
			end
			tempCC.Contrast = ccContrast
			tempCC.Brightness = ccBright
			tempCC.Saturation = ccSat
		elseif tempCC then
			tempCC:Destroy()
			tempCC = nil
		end
		if bloomBoost > 0.02 then
			if not tempBloom then
				tempBloom = Instance.new("BloomEffect")
				tempBloom.Name = "ForgeVfxImpactBloom"
				tempBloom.Threshold = 0.72
				tempBloom.Size = 30
				tempBloom.Parent = Lighting
			end
			tempBloom.Intensity = bloomBoost
		elseif tempBloom then
			tempBloom:Destroy()
			tempBloom = nil
		end

		if cam then
			if math.abs(fovDelta) > 0.01 or activeFovOffset ~= 0 then
				cam.FieldOfView = math.clamp(baseFov + fovDelta, 48, 96)
				activeFovOffset = fovDelta
			end
			if shakeAmp > 0.02 then
				local sx = math.noise(elapsed * 44, 1.1, 0.3) * shakeAmp
				local sy = math.noise(elapsed * 44, 4.7, 2.9) * shakeAmp
				cam.CFrame = cam.CFrame * CFrame.new(sx, sy, 0)
			end
		end
	end)

	return {
		Cancel = cleanup,
		IsRunning = function()
			return running
		end,
	}
end

return ForgeVfxSequencer
