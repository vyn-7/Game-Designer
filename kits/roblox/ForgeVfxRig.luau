--!strict
-- Game-Forge Realistic 3D Volumetric Torch, Brazier & Lantern Fire VFX Rig.
-- Uses 3-plane crossed VERTICAL world-space SurfaceGui flame cards (0 / 60 / 120 deg) carrying
-- 1 shared HD EditableImage (`fire_loop_4x4` seamless 16-frame multi-tongue curling flame sheet)
-- stepped asynchronously at 20 FPS — NEVER uses BillboardGui so flames stay strictly vertical even
-- from a top-down / bird's-eye camera and NEVER tilt flat onto the floor!
-- Layered with rising ParticleEmitter flame wisps, hot drifting sparks, dark wood smoke,
-- and organic math.noise firelight flicker. StreamingEnabled-safe via DescendantAdded!

local AssetService = game:GetService("AssetService")
local RunService = game:GetService("RunService")

local ForgeVfxRig = {}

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

export type FireSheet = {
	content: Content?,
	cols: number,
	rows: number,
	cell: number,
}

local cachedSheet: FireSheet? = nil

function ForgeVfxRig.LoadFireSheet(texturesModule: ModuleScript): FireSheet
	if cachedSheet then
		return cachedSheet
	end
	local getBundle = require(texturesModule) :: () -> any
	local data = getBundle()
	local entry = data and data.fire_loop_4x4
	local sheet: FireSheet = { content = nil, cols = 4, rows = 4, cell = 40 }
	if entry and entry.w and entry.h and entry.rgba_b64 then
		sheet.cols = entry.cols or 4
		sheet.rows = entry.rows or 4
		sheet.cell = entry.cell or math.floor(entry.w / sheet.cols)
		local ok, content = pcall(function()
			local rgba = decodeBase64(entry.rgba_b64)
			local img = AssetService:CreateEditableImage({ Size = Vector2.new(entry.w, entry.h) })
			img:WritePixelsBuffer(Vector2.zero, Vector2.new(entry.w, entry.h), rgba)
			return Content.fromObject(img)
		end)
		if ok and content then
			sheet.content = content
		end
	end
	cachedSheet = sheet
	return sheet
end

local function clearExistingFire(parent: Instance)
	for _, child in ipairs(parent:GetChildren()) do
		if child:IsA("ParticleEmitter")
			or child:IsA("Beam")
			or child:IsA("BillboardGui")
			or child.Name == "ForgeVolumetricFlameRig"
			or child.Name == "ForgeVolumetricFlameGui"
			or child.Name == "ForgeVolumetricFlameGui2"
			or child.Name == "FlameBotAtt"
			or child.Name == "FlameTopAtt"
		then
			child:Destroy()
		end
	end
end

export type FireStyle = "torch" | "brazier" | "lantern"

local animatedSprites: { { img: ImageLabel, phase: number, fps: number, cols: number, rows: number, cell: number } } = {}
local flickerLights: { { light: PointLight, baseB: number, baseR: number, seed: number } } = {}
local registeredLights: { [PointLight]: boolean } = {}
local loopConn: RBXScriptConnection? = nil

local function ensureAnimLoop()
	if loopConn or not RunService:IsClient() then
		return
	end
	local elapsed = 0.0
	loopConn = RunService.RenderStepped:Connect(function(dt: number)
		elapsed += dt
		-- Step every animated 16-frame curling volumetric flame spritesheet cleanly!
		for i = #animatedSprites, 1, -1 do
			local sp = animatedSprites[i]
			if not sp.img.Parent then
				table.remove(animatedSprites, i)
			else
				local total = sp.cols * sp.rows
				local idx = math.floor((elapsed * sp.fps + sp.phase) % total)
				local col = idx % sp.cols
				local row = math.floor(idx / sp.cols)
				sp.img.ImageRectOffset = Vector2.new(col * sp.cell, row * sp.cell)
			end
		end
		-- Organic math.noise firelight breathing across all torches & braziers
		for i = #flickerLights, 1, -1 do
			local item = flickerLights[i]
			if not item.light.Parent then
				registeredLights[item.light] = nil
				table.remove(flickerLights, i)
			else
				local n1 = math.noise(elapsed * 4.6, item.seed, 0.3)
				local n2 = math.noise(elapsed * 12.2, item.seed + 7.1, 1.7)
				local factor = 1 + n1 * 0.24 + n2 * 0.11
				item.light.Brightness = item.baseB * math.clamp(factor, 0.70, 1.30)
				item.light.Range = item.baseR * (0.94 + factor * 0.06)
			end
		end
	end)
end

function ForgeVfxRig.AttachVolumetricFire(parent: Instance, texturesModule: ModuleScript, style: FireStyle?)
	local kind: FireStyle = style or "torch"
	local sheet = ForgeVfxRig.LoadFireSheet(texturesModule)
	clearExistingFire(parent)

	local scale = if kind == "brazier" then 1.85 elseif kind == "lantern" then 0.38 else 1.05

	-- LAYER 1: True 3D Crossed-Plane VERTICAL SurfaceGui Volumetric Flame (0 / 60 / 120 deg star)!
	-- Strictly vertical in world space -> NEVER tilts or lies flat when viewed from a bird's-eye/top-down angle!
	if sheet.content and parent:IsA("BasePart") then
		local rigFolder = Instance.new("Folder")
		rigFolder.Name = "ForgeVolumetricFlameRig"
		rigFolder.Parent = parent

		local cardW = 2.05 * scale
		local cardH = 2.75 * scale
		local yOff = 1.05 * scale
		local angles = if kind == "lantern" then { 0, 90 } else { 0, 60, 120 }
		local baseFps = if kind == "brazier" then 17 elseif kind == "lantern" then 14 else 20
		local isDynamic = (not parent.Anchored) or (parent.Name == "BossLanternLightAnchor")

		for idxFin, deg in ipairs(angles) do
			local card = Instance.new("Part")
			card.Name = "FlameCard_" .. tostring(idxFin)
			card.Size = Vector3.new(cardW * (if idxFin == 2 then 0.92 else 1.0), cardH * (if idxFin == 3 then 0.90 else 1.0), 0.05)
			card.Transparency = 1
			card.CanCollide = false
			card.CanTouch = false
			card.CanQuery = false
			card.CastShadow = false
			card.Massless = true
			card.Material = Enum.Material.SmoothPlastic
			-- Always orient strictly upright around World Y so fire NEVER leans sideways or lies flat!
			local uprightCf = CFrame.new(parent.Position + Vector3.new(0, yOff, 0)) * CFrame.Angles(0, math.rad(deg), 0)
			card.CFrame = uprightCf
			card.Anchored = not isDynamic
			card.Parent = rigFolder

			if isDynamic then
				local weld = Instance.new("WeldConstraint")
				weld.Part0 = parent
				weld.Part1 = card
				weld.Parent = card
			end

			local finPhase = math.random() * 16 + (idxFin - 1) * 5.3
			local finFps = baseFps * (0.94 + (idxFin - 1) * 0.11)

			for _, face in ipairs({ Enum.NormalId.Front, Enum.NormalId.Back }) do
				local sg = Instance.new("SurfaceGui")
				sg.Name = "FlameFace_" .. face.Name
				sg.Face = face
				sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
				sg.PixelsPerStud = 36
				sg.LightInfluence = 0
				sg.Brightness = 2.05
				sg.AlwaysOnTop = false
				sg.ClipsDescendants = true
				sg.Parent = card

				local img = Instance.new("ImageLabel")
				img.Name = "FlameSprite"
				img.Size = UDim2.fromScale(1, 1)
				img.BackgroundTransparency = 1
				img.ImageTransparency = 0.04
				img.ImageContent = sheet.content
				img.ImageRectSize = Vector2.new(sheet.cell, sheet.cell)
				local startFrame = math.floor(finPhase) % (sheet.cols * sheet.rows)
				img.ImageRectOffset = Vector2.new(
					(startFrame % sheet.cols) * sheet.cell,
					math.floor(startFrame / sheet.cols) * sheet.cell
				)
				img.Parent = sg

				table.insert(animatedSprites, {
					img = img,
					phase = finPhase,
					fps = finFps,
					cols = sheet.cols,
					rows = sheet.rows,
					cell = sheet.cell,
				})
			end
		end
	end

	-- LAYER 2: Rising Soft Flame Wisps peeling upward from the animated flame crown
	local wisps = Instance.new("ParticleEmitter")
	wisps.Name = "FlameWisps"
	wisps.Texture = "rbxasset://textures/particles/fire_main.dds"
	wisps.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0.0, Color3.fromRGB(255, 204, 102)),
		ColorSequenceKeypoint.new(0.45, Color3.fromRGB(235, 92, 18)),
		ColorSequenceKeypoint.new(1.0, Color3.fromRGB(112, 18, 8)),
	})
	wisps.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0.0, 0.35 * scale),
		NumberSequenceKeypoint.new(0.4, 0.72 * scale),
		NumberSequenceKeypoint.new(1.0, 0.06 * scale),
	})
	wisps.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0.0, 0.55),
		NumberSequenceKeypoint.new(0.3, 0.32),
		NumberSequenceKeypoint.new(0.75, 0.65),
		NumberSequenceKeypoint.new(1.0, 1.0),
	})
	wisps.Squash = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0.45) })
	wisps.Lifetime = NumberRange.new(0.45, 0.85)
	wisps.Rate = if kind == "brazier" then 18 elseif kind == "lantern" then 6 else 12
	wisps.Speed = NumberRange.new(1.6 * scale, 2.8 * scale)
	wisps.SpreadAngle = Vector2.new(if kind == "brazier" then 18 else 11, if kind == "brazier" then 18 else 11)
	wisps.Acceleration = Vector3.new(0, 2.8 * scale, 0)
	wisps.Drag = 1.5
	wisps.RotSpeed = NumberRange.new(-35, 35)
	wisps.LightEmission = 0.88
	wisps.LightInfluence = 0
	wisps.Parent = parent

	-- LAYER 3: Tiny Erratic Glowing Embers curling upward into the crypt shadows
	local sparks = Instance.new("ParticleEmitter")
	sparks.Name = "EmberSparks"
	sparks.Texture = "rbxasset://textures/particles/smoke_main.dds"
	sparks.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0.0, Color3.fromRGB(255, 242, 178)),
		ColorSequenceKeypoint.new(0.5, Color3.fromRGB(255, 138, 34)),
		ColorSequenceKeypoint.new(1.0, Color3.fromRGB(168, 34, 12)),
	})
	sparks.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0.0, 0.08 * scale),
		NumberSequenceKeypoint.new(0.5, 0.05 * scale),
		NumberSequenceKeypoint.new(1.0, 0.0),
	})
	sparks.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0.0, 0.05),
		NumberSequenceKeypoint.new(0.7, 0.25),
		NumberSequenceKeypoint.new(1.0, 1.0),
	})
	sparks.Lifetime = NumberRange.new(1.1, 2.3)
	sparks.Rate = if kind == "brazier" then 12 elseif kind == "lantern" then 3 else 7
	sparks.Speed = NumberRange.new(2.2 * scale, 4.6 * scale)
	sparks.SpreadAngle = Vector2.new(36, 36)
	sparks.Acceleration = Vector3.new(0, 1.8, 0)
	sparks.Drag = 1.9
	sparks.LightEmission = 1.0
	sparks.LightInfluence = 0
	sparks.Parent = parent

	-- LAYER 4: Subtle Billowing Dark Wood/Oil Smoke rising toward the vaulted ceiling
	if kind ~= "lantern" then
		local smoke = Instance.new("ParticleEmitter")
		smoke.Name = "RisingSmoke"
		smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
		smoke.Color = ColorSequence.new(Color3.fromRGB(46, 42, 50), Color3.fromRGB(22, 22, 28))
		smoke.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 0.55 * scale),
			NumberSequenceKeypoint.new(0.5, 1.45 * scale),
			NumberSequenceKeypoint.new(1.0, 2.45 * scale),
		})
		smoke.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 1.0),
			NumberSequenceKeypoint.new(0.25, 0.76),
			NumberSequenceKeypoint.new(0.72, 0.88),
			NumberSequenceKeypoint.new(1.0, 1.0),
		})
		smoke.Lifetime = NumberRange.new(2.0, 3.5)
		smoke.Rate = if kind == "brazier" then 7 else 4
		smoke.Speed = NumberRange.new(1.9 * scale, 3.2 * scale)
		smoke.SpreadAngle = Vector2.new(16, 16)
		smoke.Acceleration = Vector3.new(0, 2.4, 0)
		smoke.RotSpeed = NumberRange.new(-32, 32)
		smoke.LightEmission = 0
		smoke.LightInfluence = 0.85
		smoke.ZOffset = -0.35
		smoke.Parent = parent
	end

	-- Register any child PointLight marked for organic firelight flicker
	for _, c in ipairs(parent:GetChildren()) do
		if c:IsA("PointLight") and c:GetAttribute("ForgeFireFlicker") == true and not registeredLights[c] then
			registeredLights[c] = true
			table.insert(flickerLights, {
				light = c,
				baseB = c.Brightness,
				baseR = c.Range,
				seed = math.random() * 100,
			})
		end
	end
	ensureAnimLoop()
end

function ForgeVfxRig.HydrateWorld(root: Instance, texturesModule: ModuleScript): RBXScriptConnection
	local function check(inst: Instance)
		local fk = inst:GetAttribute("ForgeFireKind")
		if typeof(fk) == "string" then
			ForgeVfxRig.AttachVolumetricFire(inst, texturesModule, fk :: any)
		elseif inst:IsA("PointLight") and inst:GetAttribute("ForgeFireFlicker") == true and not registeredLights[inst] then
			registeredLights[inst] = true
			table.insert(flickerLights, {
				light = inst,
				baseB = inst.Brightness,
				baseR = inst.Range,
				seed = math.random() * 100,
			})
			ensureAnimLoop()
		end
	end
	for _, desc in ipairs(root:GetDescendants()) do
		check(desc)
	end
	return root.DescendantAdded:Connect(check)
end

function ForgeVfxRig.StartFlickerLoop(root: Instance): RBXScriptConnection
	for _, desc in ipairs(root:GetDescendants()) do
		if desc:IsA("PointLight") and desc:GetAttribute("ForgeFireFlicker") == true and not registeredLights[desc] then
			registeredLights[desc] = true
			table.insert(flickerLights, {
				light = desc,
				baseB = desc.Brightness,
				baseR = desc.Range,
				seed = math.random() * 100,
			})
		end
	end
	ensureAnimLoop()
	return root.DescendantAdded:Connect(function(desc)
		if desc:IsA("PointLight") and desc:GetAttribute("ForgeFireFlicker") == true and not registeredLights[desc] then
			registeredLights[desc] = true
			table.insert(flickerLights, {
				light = desc,
				baseB = desc.Brightness,
				baseR = desc.Range,
				seed = math.random() * 100,
			})
		end
	end)
end

return ForgeVfxRig
