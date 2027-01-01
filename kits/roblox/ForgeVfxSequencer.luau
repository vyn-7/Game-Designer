--!strict
-- Game-Forge Cinematic Timeline VFX Sequencer (`ForgeVfxSequencer`).
-- Moon-Animator-grade declarative multi-track Roblox Studio VFX engine (Client-side 60 FPS):
--   1. Custom 3D Sculpted `EditableMesh` VFX prototypes (<= 6 FixedSize templates cloned cleanly!)
--   2. Parametric 3D Ink + Chromatic Prism Whip `Trail` arcs (parabolic slash, sky vortex, diagonal lash, orbit!)
--   3. 3D World-Space `SurfaceGui` Shockwave Discs, Vertical Prism Curtains & Impact Flares (ZERO BillboardGui tilt!)
--   4. Multi-Layer Choreographed `ParticleEmitter` Bursts (ground smoke shockwave ring, prism sparks, suction lines)
--   5. Real Gravity-Arc Spinning 3D Debris Shards (obsidian & iridescent prism shards with floor bounce!)
--   6. Anime Impact Frames (`ColorCorrectionEffect`), Screen-Edge Chromatic Aberration Overlay, Bloom & FOV/Camera Shake!
--   7. 100% Guaranteed Restoration & Cleanup on finish or cancellation.

local AssetService = game:GetService("AssetService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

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

export type AtlasCache = {
	content: Content?,
	rects: { [string]: { number } },
}

local cachedProtos: { [string]: MeshPart } = {}
local cachedProtosBaseSize: { [string]: Vector3 } = {}
local cachedAtlases: { [ModuleScript]: AtlasCache } = {}

function ForgeVfxSequencer.LoadMeshPack(meshPackModule: ModuleScript): { [string]: MeshPart }
	if next(cachedProtos) ~= nil then
		return cachedProtos
	end
	local loader = require(meshPackModule) :: () -> any
	local pack = loader()
	local meshes = pack and pack.meshes
	if type(meshes) ~= "table" then
		return cachedProtos
	end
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
			cachedProtos[key] = part
			cachedProtosBaseSize[key] = part.Size
		end
	end
	return cachedProtos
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
		end
	end
	cachedAtlases[atlasModule] = cache
	return cache
end

local function makePrismColorSeq(palette: string?): ColorSequence
	if palette == "crimson" then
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
			ColorSequenceKeypoint.new(0.6, Color3.fromRGB(215, 222, 235)),
			ColorSequenceKeypoint.new(1.0, Color3.fromRGB(95, 102, 118)),
		})
	end
	-- Signature Chromatic Opus iridescent prism spectrum!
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

export type SequenceHandle = {
	Cancel: () -> (),
	IsRunning: () -> boolean,
}

function ForgeVfxSequencer.Play(
	originCf: CFrame,
	spec: { [string]: any },
	meshPackModule: ModuleScript?,
	atlasModule: ModuleScript?
): SequenceHandle
	local protos = if meshPackModule then ForgeVfxSequencer.LoadMeshPack(meshPackModule) else cachedProtos
	local atlas: AtlasCache? = if atlasModule then ForgeVfxSequencer.LoadAtlas(atlasModule) else nil

	local rootFolder = Instance.new("Folder")
	rootFolder.Name = "ForgeVfxSeq_" .. tostring(spec.name or "Opus")
	rootFolder.Parent = workspace

	local duration = tonumber(spec.duration) or 4.2
	local elapsed = 0.0
	local running = true

	-- Camera & Lighting state tracking (guaranteed restoration on finish/cancel!)
	local cam = workspace.CurrentCamera
	local baseFov = if cam then cam.FieldOfView else 70
	local activeFovOffset = 0.0
	local tempCC: ColorCorrectionEffect? = nil
	local tempBloom: BloomEffect? = nil
	local caGui: ScreenGui? = nil
	local caImg: ImageLabel? = nil

	-- Create screen-edge Chromatic Aberration overlay (hidden until impactFrames trigger!)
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

	-- Track containers for all 6 active effect layers
	type ActiveMesh = {
		part: BasePart,
		baseSize: Vector3,
		cfg: { [string]: any },
		spawned: boolean,
		done: boolean,
	}
	local activeMeshes: { ActiveMesh } = {}
	for _, mcfg in ipairs(spec.meshes or {}) do
		local proto = protos[mcfg.mesh]
		if proto then
			local clone = proto:Clone()
			clone.Name = "VfxMesh_" .. tostring(mcfg.id or mcfg.mesh)
			clone.Material = toMaterial(mcfg.material)
			clone.Color = toColor3(mcfg.color0, Color3.fromRGB(255, 255, 255))
			clone.Transparency = 1
			clone.CFrame = originCf * CFrame.new(toVec3(mcfg.offset0, Vector3.zero))
			local bsz = cachedProtosBaseSize[mcfg.mesh] or clone.Size
			clone.Parent = rootFolder
			table.insert(activeMeshes, {
				part = clone,
				baseSize = bsz,
				cfg = mcfg,
				spawned = false,
				done = false,
			})
		else
			-- Graceful fallback for void_sphere when mesh pack uses 6 core meshes
			local fb = Instance.new("Part")
			fb.Name = "VfxMesh_" .. tostring(mcfg.id or "Sphere")
			fb.Shape = Enum.PartType.Ball
			fb.Anchored = true
			fb.CanCollide = false
			fb.CanTouch = false
			fb.CanQuery = false
			fb.CastShadow = false
			fb.Material = toMaterial(mcfg.material)
			fb.Color = toColor3(mcfg.color0, Color3.fromRGB(4, 4, 8))
			fb.Transparency = 1
			fb.Size = Vector3.new(2, 2, 2)
			fb.CFrame = originCf * CFrame.new(toVec3(mcfg.offset0, Vector3.zero))
			fb.Parent = rootFolder
			table.insert(activeMeshes, {
				part = fb,
				baseSize = Vector3.new(2, 2, 2),
				cfg = mcfg,
				spawned = false,
				done = false,
			})
		end
	end

	-- 2. Parametric 3D Ink & Chromatic Whip Trail tracks
	type ActiveWhip = {
		node: Part,
		trails: { Trail },
		cfg: { [string]: any },
		started: boolean,
		done: boolean,
	}
	local activeWhips: { ActiveWhip } = {}
	for _, wcfg in ipairs(spec.whips or {}) do
		local node = Instance.new("Part")
		node.Name = "VfxWhip_" .. tostring(wcfg.id or "Arc")
		node.Size = Vector3.new(0.2, 0.2, 0.2)
		node.Transparency = 1
		node.Anchored = true
		node.CanCollide = false
		node.CanQuery = false
		node.CastShadow = false
		node.CFrame = originCf
		node.Parent = rootFolder

		local width = tonumber(wcfg.width) or 1.4
		local a0 = Instance.new("Attachment")
		a0.Position = Vector3.new(0, width * 0.5, 0)
		a0.Parent = node
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.new(0, -width * 0.5, 0)
		a1.Parent = node

		local trails: { Trail } = {}
		-- Outer luminous/chromatic ribbon trail
		local tOuter = Instance.new("Trail")
		tOuter.Attachment0 = a0
		tOuter.Attachment1 = a1
		tOuter.Lifetime = tonumber(wcfg.trailLifetime) or 0.36
		tOuter.MinLength = 0.08
		tOuter.FaceCamera = true
		tOuter.LightEmission = if wcfg.inkOnly then 0 else 0.92
		tOuter.LightInfluence = 0
		tOuter.Color = if wcfg.inkOnly
			then ColorSequence.new(Color3.fromRGB(6, 6, 10))
			else makePrismColorSeq(wcfg.palette)
		tOuter.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 0.04),
			NumberSequenceKeypoint.new(0.55, 0.32),
			NumberSequenceKeypoint.new(1.0, 1.0),
		})
		tOuter.WidthScale = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 1.0),
			NumberSequenceKeypoint.new(0.6, 0.72),
			NumberSequenceKeypoint.new(1.0, 0.05),
		})
		tOuter.Enabled = false
		tOuter.Parent = node
		table.insert(trails, tOuter)

		-- Inner stark pitch-black void ink core (creates iconic Chromatic Opus black-and-white contrast!)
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
			tInk.Lifetime = (tonumber(wcfg.trailLifetime) or 0.36) * 0.88
			tInk.MinLength = 0.08
			tInk.FaceCamera = true
			tInk.LightEmission = 0
			tInk.LightInfluence = 0
			tInk.Color = ColorSequence.new(Color3.fromRGB(5, 5, 8))
			tInk.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.05),
				NumberSequenceKeypoint.new(0.7, 0.25),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			tInk.Enabled = false
			tInk.Parent = node
			table.insert(trails, tInk)
		end

		table.insert(activeWhips, {
			node = node,
			trails = trails,
			cfg = wcfg,
			started = false,
			done = false,
		})
	end

	-- 3. 3D World-Space SurfaceGui Cards (Ground Ripple Discs, Vertical Prism Curtains, Starburst Cross Flares — ZERO BillboardGui!)
	type ActiveSurface = {
		parts: { Part },
		imgs: { ImageLabel },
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
			local kind = tostring(scfg.kind or "ground_disc")
			local parts: { Part } = {}
			local imgs: { ImageLabel } = {}
			local angles: { number } = if kind == "ground_disc"
				then { 0 }
				elseif kind == "prism_curtain" then { 0, 45, 90, 135 }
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
				card.CFrame = originCf * CFrame.Angles(0, math.rad(deg), 0)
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
					sg.Brightness = tonumber(scfg.brightness) or 2.4
					sg.ClipsDescendants = true
					sg.Parent = card

					local il = Instance.new("ImageLabel")
					il.Size = UDim2.fromScale(1, 1)
					il.BackgroundTransparency = 1
					il.ImageContent = atlas.content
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
				cfg = scfg,
				done = false,
			})
		end
	end

	-- 4. Timed ParticleEmitter Bursts (ground smoke shockwave ring, rising dark mist, prism sparks, suction lines)
	type PendingBurst = {
		cfg: { [string]: any },
		fired: boolean,
	}
	local pendingBursts: { PendingBurst } = {}
	for _, bcfg in ipairs(spec.bursts or {}) do
		table.insert(pendingBursts, { cfg = bcfg, fired = false })
	end

	local function fireBurst(bcfg: { [string]: any })
		local kind = tostring(bcfg.kind or "smoke_ring")
		local anchor = Instance.new("Part")
		anchor.Name = "VfxBurst_" .. kind
		anchor.Transparency = 1
		anchor.Anchored = true
		anchor.CanCollide = false
		anchor.CanQuery = false
		anchor.CastShadow = false
		anchor.Size = toVec3(bcfg.emitterSize, Vector3.new(2, 0.5, 2))
		anchor.CFrame = originCf * CFrame.new(toVec3(bcfg.offset, Vector3.new(0, 0.8, 0)))
		anchor.Parent = rootFolder

		local pe = Instance.new("ParticleEmitter")
		pe.Enabled = false
		if kind == "smoke_ring" then
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0.0, Color3.fromRGB(244, 246, 252)),
				ColorSequenceKeypoint.new(0.35, Color3.fromRGB(178, 184, 198)),
				ColorSequenceKeypoint.new(1.0, Color3.fromRGB(76, 80, 94)),
			})
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 4.8),
				NumberSequenceKeypoint.new(0.32, 13.5),
				NumberSequenceKeypoint.new(1.0, 21.0),
			})
			pe.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.42),
				NumberSequenceKeypoint.new(0.22, 0.28),
				NumberSequenceKeypoint.new(0.68, 0.64),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			pe.Lifetime = NumberRange.new(1.3, 2.4)
			pe.Speed = NumberRange.new(18, 42)
			pe.SpreadAngle = Vector2.new(88, 88)
			pe.EmissionDirection = Enum.NormalId.Top
			pe.Acceleration = Vector3.new(0, 2.4, 0)
			pe.Drag = 2.4
			pe.RotSpeed = NumberRange.new(-40, 40)
			pe.LightEmission = 0.22
			pe.LightInfluence = 0.24
		elseif kind == "smoke_plume" then
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new(Color3.fromRGB(214, 218, 232), Color3.fromRGB(68, 72, 86))
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 5.5),
				NumberSequenceKeypoint.new(0.45, 14.5),
				NumberSequenceKeypoint.new(1.0, 22.0),
			})
			pe.Transparency = makeAlphaFade(0.38, 0.18)
			pe.Lifetime = NumberRange.new(1.9, 3.2)
			pe.Speed = NumberRange.new(5, 15)
			pe.SpreadAngle = Vector2.new(60, 60)
			pe.Acceleration = Vector3.new(0, 4.2, 0)
			pe.Drag = 1.4
			pe.RotSpeed = NumberRange.new(-26, 26)
			pe.LightEmission = 0.18
			pe.LightInfluence = 0.26
		elseif kind == "prism_sparks" then
			pe.Texture = "rbxasset://textures/particles/fire_main.dds"
			pe.Color = makePrismColorSeq(bcfg.palette)
			pe.Orientation = Enum.ParticleOrientation.VelocityParallel
			pe.Squash = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 1.8),
				NumberSequenceKeypoint.new(1.0, 0.2),
			})
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.55),
				NumberSequenceKeypoint.new(0.4, 0.32),
				NumberSequenceKeypoint.new(1.0, 0.0),
			})
			pe.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 0.0),
				NumberSequenceKeypoint.new(0.7, 0.25),
				NumberSequenceKeypoint.new(1.0, 1.0),
			})
			pe.Lifetime = NumberRange.new(0.45, 1.05)
			pe.Speed = NumberRange.new(28, 64)
			pe.SpreadAngle = Vector2.new(78, 78)
			pe.Acceleration = Vector3.new(0, -24, 0)
			pe.Drag = 1.6
			pe.LightEmission = 1.0
			pe.LightInfluence = 0
		else
			-- Void dark ink burst sparks
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new(Color3.fromRGB(6, 6, 10))
			pe.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0.0, 1.8),
				NumberSequenceKeypoint.new(0.5, 3.6),
				NumberSequenceKeypoint.new(1.0, 0.2),
			})
			pe.Transparency = makeAlphaFade(0.18, 0.15)
			pe.Lifetime = NumberRange.new(0.35, 0.75)
			pe.Speed = NumberRange.new(12, 26)
			pe.SpreadAngle = Vector2.new(85, 85)
			pe.Drag = 2.4
			pe.LightEmission = 0
			pe.LightInfluence = 0
		end
		pe.Parent = anchor
		pe:Emit(tonumber(bcfg.count) or 28)
	end

	-- 5. Spinning 3D Physics Debris Shards (obsidian + iridescent emerald/cyan/magenta/white!)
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
		Color3.fromRGB(10, 12, 16),
		Color3.fromRGB(14, 16, 22),
		Color3.fromRGB(255, 255, 255),
		Color3.fromRGB(42, 226, 128), -- Signature iridescent emerald shards in Chromatic Opus!
		Color3.fromRGB(36, 198, 255),
		Color3.fromRGB(255, 58, 138),
		Color3.fromRGB(255, 212, 68),
	}

	local function spawnShardGroup(sg: ShardGroup)
		sg.spawned = true
		local count = tonumber(sg.cfg.count) or 14
		local proto = protos["vfx_prism_shard"]
		local floorY = originCf.Position.Y + 0.35
		for i = 1, count do
			local ang = (i / count) * math.pi * 2 + (math.random() - 0.5) * 0.45
			local hSpd = 12 + math.random() * 26
			local vSpd = 22 + math.random() * 34
			local part: BasePart
			if proto then
				part = proto:Clone()
				local sc = 0.7 + math.random() * 1.15
				part.Size = (cachedProtosBaseSize["vfx_prism_shard"] or proto.Size) * Vector3.new(sc, sc * 1.4, sc)
			else
				local p = Instance.new("Part")
				p.Size = Vector3.new(0.45, 1.4, 0.35)
				p.Anchored = true
				p.CanCollide = false
				p.CastShadow = false
				part = p
			end
			local col = SHARD_PALETTE[((i - 1) % #SHARD_PALETTE) + 1]
			part.Color = col
			part.Material = if col.R + col.G + col.B < 0.3 then Enum.Material.SmoothPlastic else Enum.Material.Neon
			part.Transparency = 0
			local startPos = originCf.Position + Vector3.new(math.cos(ang) * 1.8, 1.2 + math.random() * 2.5, math.sin(ang) * 1.8)
			part.CFrame = CFrame.new(startPos)
			part.Parent = rootFolder
			table.insert(sg.items, {
				part = part,
				pos = startPos,
				vel = Vector3.new(math.cos(ang) * hSpd, vSpd, math.sin(ang) * hSpd),
				rot = Vector3.new(math.random() * 6, math.random() * 6, math.random() * 6),
				spin = Vector3.new((math.random() - 0.5) * 14, (math.random() - 0.5) * 14, (math.random() - 0.5) * 14),
				age = 0,
				life = 1.05 + math.random() * 0.75,
			})
		end
		sg.cfg._floorY = floorY
	end

	-- 6. Dynamic Impact PointLights
	type ActiveLight = {
		anchor: Part,
		light: PointLight,
		cfg: { [string]: any },
	}
	local activeLights: { ActiveLight } = {}
	for _, lcfg in ipairs(spec.lights or {}) do
		local a = Instance.new("Part")
		a.Transparency = 1
		a.Anchored = true
		a.CanCollide = false
		a.CanQuery = false
		a.Size = Vector3.new(0.2, 0.2, 0.2)
		a.CFrame = originCf * CFrame.new(toVec3(lcfg.offset, Vector3.new(0, 6, 0)))
		a.Parent = rootFolder
		local pl = Instance.new("PointLight")
		pl.Color = toColor3(lcfg.color, Color3.fromRGB(255, 255, 255))
		pl.Brightness = 0
		pl.Range = tonumber(lcfg.range) or 52
		pl.Shadows = false
		pl.Parent = a
		table.insert(activeLights, { anchor = a, light = pl, cfg = lcfg })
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

	local function sampleWhipPos(wcfg: { [string]: any }, u: number): Vector3
		local kind = tostring(wcfg.path or "arc_over")
		local r = tonumber(wcfg.radius) or 16
		local h = tonumber(wcfg.height) or 22
		local phase = math.rad(tonumber(wcfg.yawDeg) or 0)
		local loc: Vector3
		if kind == "sky_vortex" then
			-- Descending helical energy corkscrew from sky down onto origin!
			local ang = u * math.pi * 5.0 + phase
			local rad = r * (1.0 - 0.72 * u) + math.sin(u * math.pi * 3.0) * 1.4
			loc = Vector3.new(math.cos(ang) * rad, h * (1.0 - u), math.sin(ang) * rad)
		elseif kind == "diagonal_lash" then
			-- Whipping S-curve ink-and-prism lash cutting across the arena!
			local x = (u - 0.5) * r * 2.4
			local y = 2.0 + math.sin(u * math.pi) * h * 0.65 + math.sin(u * math.pi * 3.0) * 1.8
			local z = math.sin(u * math.pi * 2.0) * r * 0.55
			loc = CFrame.Angles(0, phase, 0):VectorToWorldSpace(Vector3.new(x, y, z))
		elseif kind == "orbit_ring" then
			local ang = u * math.pi * 1.75 + phase
			local rad = r * (0.45 + 0.65 * ease("OutExpo", u))
			loc = Vector3.new(math.cos(ang) * rad, h * (0.3 + 0.4 * math.sin(u * math.pi)), math.sin(ang) * rad)
		else
			-- "arc_over": Parabolic sweeping slash arc overhead!
			local ang = -math.pi * 0.5 + u * math.pi
			local x = math.sin(ang) * r
			local y = math.max(0.6, math.cos(ang) * h)
			local z = (u - 0.5) * r * 0.55
			loc = CFrame.Angles(0, phase, 0):VectorToWorldSpace(Vector3.new(x, y, z))
		end
		return (originCf * CFrame.new(loc)).Position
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
				item.part.CFrame = originCf
					* CFrame.new(posOff)
					* CFrame.Angles(math.rad(rCur.X), math.rad(rCur.Y), math.rad(rCur.Z))
				local c0 = toColor3(cfg.color0, Color3.fromRGB(255, 255, 255))
				local c1 = toColor3(cfg.color1, c0)
				item.part.Color = c0:Lerp(c1, rawU)

				-- Crisp fade-in / hold / fade-out transparency envelope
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
				local pCur = sampleWhipPos(cfg, u)
				local pNext = sampleWhipPos(cfg, math.min(1, u + 0.03))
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

		-- 3. Update 3D SurfaceGui Shockwaves, Vertical Prism Curtains & Impact Flares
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
					elseif kind == "prism_curtain" then { 0, 45, 90, 135 }
					else { 0, 60, 120 }
				for idx, card in ipairs(sf.parts) do
					local baseAng = math.rad(angles[idx] or 0)
					if kind == "ground_disc" then
						card.Size = Vector3.new(math.max(0.2, sz.X), 0.05, math.max(0.2, sz.Z))
						card.CFrame = originCf * CFrame.new(off) * CFrame.Angles(0, spinY, 0)
					else
						-- Strictly vertical around World Y (NEVER tilts flat from bird's-eye view!)
						card.Size = Vector3.new(math.max(0.2, sz.X), math.max(0.2, sz.Y), 0.05)
						card.CFrame = CFrame.new((originCf * CFrame.new(off)).Position) * CFrame.Angles(0, baseAng + spinY, 0)
					end
				end

				local tr0 = tonumber(cfg.trans0) or 0.04
				local fadeIn = 0.08
				local hold = tonumber(cfg.holdFrac) or 0.35
				local alphaTr: number
				if rawU < fadeIn then
					alphaTr = 1 - (1 - tr0) * (rawU / fadeIn)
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
				fireBurst(pb.cfg)
			end
		end

		-- 5. Step 3D Gravity-Arc Spinning Prism Debris Shards
		for _, sg in ipairs(shardGroups) do
			local t0 = tonumber(sg.cfg.startTime) or 0
			if not sg.spawned and elapsed >= t0 then
				spawnShardGroup(sg)
			end
			if sg.spawned then
				local floorY = tonumber(sg.cfg._floorY) or 0.35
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
		local shakeAmp = 0.0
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
				tempBloom.Size = 28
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
				local sx = math.noise(elapsed * 42, 1.1, 0.3) * shakeAmp
				local sy = math.noise(elapsed * 42, 4.7, 2.9) * shakeAmp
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
