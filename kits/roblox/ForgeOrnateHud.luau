--!strict
-- Game-Forge ForgeGUI Ornate Dark-Fantasy / Soulsborne HUD Engine.
-- Zero rounded SaaS boxes or generic Gotham text: renders hand-crafted EditableImage gothic bezels,
-- a diegetic hammered-brass Lantern Crest Medallion whose inner flame dims with oil fuel,
-- tapered iron-and-brass stat bars with smooth drain-trail lag, top-center Elden Ring / Bloodborne
-- serif area & boss presence banners with gold filigree dividers, and compact chiseled stone quick-slots.

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local ForgeOrnateHud = {}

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

export type AtlasArt = {
	content: Content?,
	rects: { [string]: { x: number, y: number, w: number, h: number } },
}

local function loadArt(artData: any): AtlasArt
	local out: AtlasArt = { content = nil, rects = artData.rects or {} }
	local atlas = artData.atlas
	if atlas and atlas.w and atlas.h and atlas.rgba_b64 then
		local ok, content = pcall(function()
			local rgba = decodeBase64(atlas.rgba_b64)
			local img = AssetService:CreateEditableImage({ Size = Vector2.new(atlas.w, atlas.h) })
			img:WritePixelsBuffer(Vector2.zero, Vector2.new(atlas.w, atlas.h), rgba)
			return Content.fromObject(img)
		end)
		if ok and content then
			out.content = content
		end
	end
	return out
end

local function applySprite(imgLabel: ImageLabel, art: AtlasArt, key: string)
	local r = art.rects[key]
	if art.content and r then
		imgLabel.ImageContent = art.content
		imgLabel.ImageRectOffset = Vector2.new(r.x, r.y)
		imgLabel.ImageRectSize = Vector2.new(r.w, r.h)
	end
end

local function fireRemote(remoteName: string, payload: any)
	local folder = ReplicatedStorage:FindFirstChild("GameForgeRemotes")
	if not folder then
		return
	end
	local remote = folder:FindFirstChild(remoteName)
	if remote and remote:IsA("RemoteEvent") then
		remote:FireServer(payload)
	end
end

export type MountedOrnateHud = {
	ScreenGui: ScreenGui,
	SetState: (state: { [string]: any }) -> (),
	Destroy: () -> (),
}

function ForgeOrnateHud.Create(parent: Instance?, artModule: ModuleScript): MountedOrnateHud
	local connections: { RBXScriptConnection } = {}
	local getBundle = require(artModule) :: () -> any
	local art = loadArt(getBundle())

	local gui = Instance.new("ScreenGui")
	gui.Name = "CryptForgeOrnateHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.IgnoreGuiInset = true
	if parent then
		gui.Parent = parent
	end

	-- ==========================================================================
	-- 1. FEATHERED CRIMSON HORROR THREAT VIGNETTE (Zero hard seams!)
	-- ==========================================================================
	local vignetteEdges: { Frame } = {}
	local edgeSpecs = {
		{ name = "VigTop", size = UDim2.new(1, 0, 0, 110), pos = UDim2.new(0, 0, 0, 0), rot = 90 },
		{ name = "VigBot", size = UDim2.new(1, 0, 0, 110), pos = UDim2.new(0, 0, 1, -110), rot = 270 },
		{ name = "VigLeft", size = UDim2.new(0, 120, 1, 0), pos = UDim2.new(0, 0, 0, 0), rot = 0 },
		{ name = "VigRight", size = UDim2.new(0, 120, 1, 0), pos = UDim2.new(1, -120, 0, 0), rot = 180 },
	}
	for _, es in ipairs(edgeSpecs) do
		local vf = Instance.new("Frame")
		vf.Name = es.name
		vf.Size = es.size
		vf.Position = es.pos
		vf.BackgroundColor3 = Color3.fromRGB(132, 16, 22)
		vf.BackgroundTransparency = 1
		vf.BorderSizePixel = 0
		vf.ZIndex = 1
		vf.Active = false
		vf.Parent = gui
		local vg = Instance.new("UIGradient")
		vg.Rotation = es.rot
		vg.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.35),
			NumberSequenceKeypoint.new(0.42, 0.78),
			NumberSequenceKeypoint.new(0.80, 0.96),
			NumberSequenceKeypoint.new(1, 1),
		})
		vg.Parent = vf
		table.insert(vignetteEdges, vf)
	end

	-- ==========================================================================
	-- 2. TOP-CENTER SOULSBORNE AREA / ENCOUNTER BANNER (Box-free serif + gold filigree!)
	-- ==========================================================================
	local topCluster = Instance.new("Frame")
	topCluster.Name = "SoulsborneHeader"
	topCluster.AnchorPoint = Vector2.new(0.5, 0)
	topCluster.Position = UDim2.new(0.5, 0, 0, 22)
	topCluster.Size = UDim2.new(0, 380, 0, 74)
	topCluster.BackgroundTransparency = 1
	topCluster.ZIndex = 3
	topCluster.Parent = gui
	local topScale = Instance.new("UIScale")
	topScale.Parent = topCluster

	local topTitle = Instance.new("TextLabel")
	topTitle.Name = "LocationTitle"
	topTitle.Size = UDim2.new(1, 0, 0, 34)
	topTitle.Position = UDim2.new(0, 0, 0, 0)
	topTitle.BackgroundTransparency = 1
	topTitle.Font = Enum.Font.GrenzeGotisch
	topTitle.Text = "The Sunken Ossuary"
	topTitle.TextColor3 = Color3.fromRGB(240, 228, 198)
	topTitle.TextSize = 30
	topTitle.TextXAlignment = Enum.TextXAlignment.Center
	topTitle.Parent = topCluster
	local titleStroke = Instance.new("UIStroke")
	titleStroke.Color = Color3.fromRGB(8, 6, 10)
	titleStroke.Thickness = 2.0
	titleStroke.Transparency = 0.12
	titleStroke.Parent = topTitle

	local filigree = Instance.new("ImageLabel")
	filigree.Name = "FiligreeRule"
	filigree.AnchorPoint = Vector2.new(0.5, 0)
	filigree.Position = UDim2.new(0.5, 0, 0, 32)
	filigree.Size = UDim2.new(0, 290, 0, 22)
	filigree.BackgroundTransparency = 1
	filigree.ScaleType = Enum.ScaleType.Fit
	applySprite(filigree, art, "filigree_divider")
	filigree.Parent = topCluster

	local topSub = Instance.new("TextLabel")
	topSub.Name = "EncounterEpithet"
	topSub.Size = UDim2.new(1, 0, 0, 22)
	topSub.Position = UDim2.new(0, 0, 0, 52)
	topSub.BackgroundTransparency = 1
	topSub.Font = Enum.Font.Antique
	topSub.Text = "Keep your flame — the Revenant walks"
	topSub.TextColor3 = Color3.fromRGB(220, 198, 152)
	topSub.TextSize = 17
	topSub.TextXAlignment = Enum.TextXAlignment.Center
	topSub.Parent = topCluster
	local subStroke = Instance.new("UIStroke")
	subStroke.Color = Color3.fromRGB(8, 6, 10)
	subStroke.Thickness = 1.4
	subStroke.Transparency = 0.15
	subStroke.Parent = topSub

	-- ==========================================================================
	-- 3. BOTTOM-LEFT BOX-FREE ORNATE VITALITY CLUSTER (Medallion + 2 Lancet Bars!)
	-- ==========================================================================
	local vitalCluster = Instance.new("Frame")
	vitalCluster.Name = "VitalityCluster"
	vitalCluster.AnchorPoint = Vector2.new(0, 1)
	vitalCluster.Position = UDim2.new(0, 22, 1, -20)
	vitalCluster.Size = UDim2.new(0, 376, 0, 96)
	vitalCluster.BackgroundTransparency = 1
	vitalCluster.ZIndex = 4
	vitalCluster.Parent = gui
	local vitalScale = Instance.new("UIScale")
	vitalScale.Parent = vitalCluster

	-- Diegetic 8-Point Forged Brass Lantern Crest Medallion
	local medallion = Instance.new("ImageLabel")
	medallion.Name = "LanternMedallion"
	medallion.AnchorPoint = Vector2.new(0, 0.5)
	medallion.Position = UDim2.new(0, 0, 0.5, 0)
	medallion.Size = UDim2.new(0, 88, 0, 88)
	medallion.BackgroundTransparency = 1
	medallion.ZIndex = 6
	applySprite(medallion, art, "lantern_medallion")
	medallion.Parent = vitalCluster

	local liveFlame = Instance.new("ImageLabel")
	liveFlame.Name = "DiegeticFlame"
	liveFlame.AnchorPoint = Vector2.new(0.5, 0.5)
	liveFlame.Position = UDim2.new(0.5, 0, 0.51, 0)
	liveFlame.Size = UDim2.new(0, 34, 0, 34)
	liveFlame.BackgroundTransparency = 1
	liveFlame.ZIndex = 7
	applySprite(liveFlame, art, "lantern_flame_icon")
	liveFlame.Parent = medallion

	local function makeOrnateBar(
		name: string,
		caption: string,
		yOffset: number,
		barWidth: number,
		fillColorA: Color3,
		fillColorB: Color3,
		initialRatio: number
	): (Frame, Frame, TextLabel)
		local wrap = Instance.new("Frame")
		wrap.Name = name
		wrap.Position = UDim2.new(0, 74, 0, yOffset)
		wrap.Size = UDim2.new(0, barWidth, 0, 44)
		wrap.BackgroundTransparency = 1
		wrap.ZIndex = 4
		wrap.Parent = vitalCluster

		-- Quiet engraved Antique caption above left end of bar
		local lbl = Instance.new("TextLabel")
		lbl.Name = "Caption"
		lbl.Position = UDim2.new(0, 26, 0, -2)
		lbl.Size = UDim2.new(0, 140, 0, 16)
		lbl.BackgroundTransparency = 1
		lbl.Font = Enum.Font.Antique
		lbl.Text = caption
		lbl.TextColor3 = Color3.fromRGB(236, 222, 192)
		lbl.TextSize = 17
		lbl.TextXAlignment = Enum.TextXAlignment.Left
		lbl.ZIndex = 6
		lbl.Parent = wrap
		local ls = Instance.new("UIStroke")
		ls.Color = Color3.fromRGB(8, 6, 10)
		ls.Thickness = 1.6
		ls.Transparency = 0.08
		ls.Parent = lbl

		-- Tabular right-aligned numeric readout
		local valLbl = Instance.new("TextLabel")
		valLbl.Name = "ValueText"
		valLbl.AnchorPoint = Vector2.new(1, 0)
		valLbl.Position = UDim2.new(1, -24, 0, -2)
		valLbl.Size = UDim2.new(0, 96, 0, 18)
		valLbl.BackgroundTransparency = 1
		valLbl.Font = Enum.Font.Antique
		valLbl.Text = tostring(math.round(initialRatio * 100))
		valLbl.TextColor3 = Color3.fromRGB(248, 236, 206)
		valLbl.TextSize = 17
		valLbl.TextXAlignment = Enum.TextXAlignment.Right
		valLbl.ZIndex = 6
		valLbl.Parent = wrap
		local vs = Instance.new("UIStroke")
		vs.Color = Color3.fromRGB(8, 6, 10)
		vs.Thickness = 1.4
		vs.Transparency = 0.1
		vs.Parent = valLbl

		-- Recessed dark obsidian channel aligned cleanly behind the transparent bezel cutout
		local barY = 12
		local barH = 34
		local trough = Instance.new("Frame")
		trough.Name = "Trough"
		trough.Position = UDim2.new(0, 22, 0, barY + 9)
		trough.Size = UDim2.new(1, -44, 0, barH - 18)
		trough.BackgroundColor3 = Color3.fromRGB(14, 12, 18)
		trough.BackgroundTransparency = 0.12
		trough.BorderSizePixel = 0
		trough.ClipsDescendants = true
		trough.ZIndex = 4
		trough.Parent = wrap

		-- Trailing Soulsborne lag bar (soft ivory-gold echo when resource drains!)
		local trail = Instance.new("Frame")
		trail.Name = "DrainTrail"
		trail.Size = UDim2.fromScale(initialRatio, 1)
		trail.BackgroundColor3 = Color3.fromRGB(242, 212, 152)
		trail.BackgroundTransparency = 0.35
		trail.BorderSizePixel = 0
		trail.ZIndex = 4
		trail.Parent = trough

		-- Luminous animated stat fill bar
		local fill = Instance.new("Frame")
		fill.Name = "Fill"
		fill.Size = UDim2.fromScale(initialRatio, 1)
		fill.BackgroundColor3 = fillColorA
		fill.BorderSizePixel = 0
		fill.ZIndex = 5
		fill.Parent = trough
		local fg = Instance.new("UIGradient")
		fg.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, fillColorB),
			ColorSequenceKeypoint.new(0.45, fillColorA),
			ColorSequenceKeypoint.new(1, fillColorA:Lerp(Color3.new(0, 0, 0), 0.32)),
		})
		fg.Rotation = 90
		fg.Parent = fill

		-- Crisp blazing leading-edge ember spark
		local tip = Instance.new("Frame")
		tip.Name = "LeadSpark"
		tip.AnchorPoint = Vector2.new(1, 0.5)
		tip.Position = UDim2.fromScale(1, 0.5)
		tip.Size = UDim2.new(0, 3, 1, 0)
		tip.BackgroundColor3 = Color3.fromRGB(255, 246, 212)
		tip.BackgroundTransparency = 0.15
		tip.BorderSizePixel = 0
		tip.ZIndex = 6
		tip.Parent = fill

		-- Hand-painted Forged Iron & Tarnished Brass Ornate Frame overlaid directly on top!
		local bezel = Instance.new("ImageLabel")
		bezel.Name = "OrnateBezel"
		bezel.Position = UDim2.new(0, 0, 0, barY)
		bezel.Size = UDim2.new(1, 0, 0, barH)
		bezel.BackgroundTransparency = 1
		bezel.ScaleType = Enum.ScaleType.Stretch
		bezel.ZIndex = 7
		applySprite(bezel, art, "ornate_bar_frame")
		bezel.Parent = wrap

		return fill, trail, valLbl
	end

	local staminaFill, staminaTrail, staminaVal = makeOrnateBar(
		"StaminaBar",
		"Stamina",
		4,
		292,
		Color3.fromRGB(196, 44, 42),
		Color3.fromRGB(246, 114, 86),
		1.0
	)
	local lanternFill, lanternTrail, lanternVal = makeOrnateBar(
		"LanternBar",
		"Lantern Oil",
		48,
		252,
		Color3.fromRGB(218, 152, 48),
		Color3.fromRGB(255, 232, 146),
		0.94
	)

	-- ==========================================================================
	-- 4. BOTTOM-RIGHT COMPACT CHISELED STONE QUICK-SLOTS (Zero web buttons!)
	-- ==========================================================================
	local slotsCluster = Instance.new("Frame")
	slotsCluster.Name = "ActionTablets"
	slotsCluster.AnchorPoint = Vector2.new(1, 1)
	slotsCluster.Position = UDim2.new(1, -22, 1, -20)
	slotsCluster.Size = UDim2.new(0, 148, 0, 74)
	slotsCluster.BackgroundTransparency = 1
	slotsCluster.ZIndex = 4
	slotsCluster.Parent = gui
	local slotsScale = Instance.new("UIScale")
	slotsScale.Parent = slotsCluster

	local function makeQuickTablet(
		name: string,
		xPos: number,
		iconKey: string,
		keyLabel: string,
		remoteName: string
	): (TextButton, Frame)
		local btn = Instance.new("TextButton")
		btn.Name = name
		btn.Position = UDim2.new(0, xPos, 0, 4)
		btn.Size = UDim2.new(0, 66, 0, 66)
		btn.BackgroundTransparency = 1
		btn.Text = ""
		btn.AutoButtonColor = false
		btn.Selectable = true
		btn.ZIndex = 5
		btn.Parent = slotsCluster

		local sc = Instance.new("UISizeConstraint")
		sc.MinSize = Vector2.new(48, 48)
		sc.Parent = btn

		local frameImg = Instance.new("ImageLabel")
		frameImg.Name = "TabletBg"
		frameImg.Size = UDim2.fromScale(1, 1)
		frameImg.BackgroundTransparency = 1
		frameImg.ZIndex = 5
		applySprite(frameImg, art, "action_tablet")
		frameImg.Parent = btn

		local activeGlow = Instance.new("Frame")
		activeGlow.Name = "ActiveHalo"
		activeGlow.AnchorPoint = Vector2.new(0.5, 0.5)
		activeGlow.Position = UDim2.fromScale(0.5, 0.5)
		activeGlow.Size = UDim2.new(0, 44, 0, 44)
		activeGlow.BackgroundColor3 = Color3.fromRGB(238, 168, 62)
		activeGlow.BackgroundTransparency = 0.88
		activeGlow.BorderSizePixel = 0
		activeGlow.ZIndex = 6
		activeGlow.Parent = btn
		local gc = Instance.new("UICorner")
		gc.CornerRadius = UDim.new(1, 0)
		gc.Parent = activeGlow

		local icon = Instance.new("ImageLabel")
		icon.Name = "Emblem"
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.new(0.5, 0, 0.46, 0)
		icon.Size = UDim2.new(0, 34, 0, 34)
		icon.BackgroundTransparency = 1
		icon.ScaleType = Enum.ScaleType.Fit
		icon.ZIndex = 7
		applySprite(icon, art, iconKey)
		icon.Parent = btn

		-- Tiny etched bronze keycap tag at bottom edge
		local cap = Instance.new("TextLabel")
		cap.Name = "KeyTag"
		cap.AnchorPoint = Vector2.new(0.5, 1)
		cap.Position = UDim2.new(0.5, 0, 1, 2)
		cap.Size = UDim2.new(0, math.max(24, #keyLabel * 7 + 10), 0, 16)
		cap.BackgroundColor3 = Color3.fromRGB(18, 16, 24)
		cap.BackgroundTransparency = 0.08
		cap.Font = Enum.Font.Antique
		cap.Text = keyLabel
		cap.TextColor3 = Color3.fromRGB(236, 204, 134)
		cap.TextSize = 11
		cap.ZIndex = 8
		cap.Parent = btn
		local cs = Instance.new("UIStroke")
		cs.Color = Color3.fromRGB(168, 130, 68)
		cs.Thickness = 1.1
		cs.Parent = cap

		local quickTween = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		table.insert(connections, btn.MouseEnter:Connect(function()
			TweenService:Create(icon, quickTween, { Size = UDim2.new(0, 38, 0, 38) }):Play()
		end))
		table.insert(connections, btn.MouseLeave:Connect(function()
			TweenService:Create(icon, quickTween, { Size = UDim2.new(0, 34, 0, 34) }):Play()
		end))
		table.insert(connections, btn.Activated:Connect(function()
			fireRemote(remoteName, nil)
		end))
		return btn, activeGlow
	end

	local _, sprintGlow = makeQuickTablet("SprintTablet", 0, "icon_stride", "SHIFT", "ToggleSprint")
	local _, lanternGlow = makeQuickTablet("LanternTablet", 78, "icon_lantern", "F", "ToggleLantern")

	-- Responsive scaling for compact Studio panes & mobile screens
	local function updateScale()
		local sx, sy = gui.AbsoluteSize.X, gui.AbsoluteSize.Y
		if sx <= 0 or sy <= 0 then
			return
		end
		local s = math.clamp(math.min(sx / 1050, sy / 520), 0.56, 1.0)
		vitalScale.Scale = s
		slotsScale.Scale = s
		topScale.Scale = math.clamp(s * 1.05, 0.58, 1.0)
	end
	table.insert(connections, gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(updateScale))
	updateScale()

	local trailTweenInfo = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local lastStamina = 1.0
	local lastLantern = 0.94

	local function applyState(state: { [string]: any })
		if typeof(state.StaminaRatio) == "number" then
			local r = math.clamp(state.StaminaRatio, 0, 1)
			staminaFill.Size = UDim2.fromScale(r, 1)
			staminaVal.Text = tostring(math.round(r * 100))
			if math.abs(r - lastStamina) > 0.008 then
				lastStamina = r
				TweenService:Create(staminaTrail, trailTweenInfo, { Size = UDim2.fromScale(r, 1) }):Play()
			end
		end

		if typeof(state.LanternRatio) == "number" then
			local r = math.clamp(state.LanternRatio, 0, 1)
			local isOn = state.LanternOn ~= false and r > 0.005
			lanternFill.Size = UDim2.fromScale(r, 1)
			lanternVal.Text = if isOn then string.format("%d%%", math.round(r * 100)) else "Extinguished"
			if math.abs(r - lastLantern) > 0.008 then
				lastLantern = r
				TweenService:Create(lanternTrail, trailTweenInfo, { Size = UDim2.fromScale(r, 1) }):Play()
			end
			-- Diegetic flame inside the Lantern Medallion responds live to oil level & toggle state!
			local flameSz = if isOn then math.round(22 + 16 * r) else 14
			liveFlame.Size = UDim2.new(0, flameSz, 0, flameSz)
			liveFlame.ImageTransparency = if isOn then (1 - r) * 0.35 else 0.88
			lanternGlow.BackgroundTransparency = if isOn then 0.66 else 0.96
		end

		if typeof(state.Sprinting) == "boolean" then
			sprintGlow.BackgroundTransparency = if state.Sprinting then 0.58 else 0.95
		end

		if typeof(state.ThreatIntensity) == "number" then
			local v = math.clamp(state.ThreatIntensity, 0, 1)
			local targetTrans = 1 - (v * 0.52)
			for _, vf in ipairs(vignetteEdges) do
				vf.BackgroundTransparency = targetTrans
			end
		end

		if typeof(state.AreaTitle) == "string" then
			topTitle.Text = state.AreaTitle
		end
		if typeof(state.AreaSubtitle) == "string" then
			topSub.Text = state.AreaSubtitle
		end
		if typeof(state.BossAlert) == "boolean" then
			topTitle.TextColor3 = if state.BossAlert then Color3.fromRGB(246, 178, 154) else Color3.fromRGB(240, 228, 198)
			topSub.TextColor3 = if state.BossAlert then Color3.fromRGB(224, 118, 96) else Color3.fromRGB(204, 182, 138)
		end
	end

	local function destroy()
		for _, c in ipairs(connections) do
			if c.Connected then
				c:Disconnect()
			end
		end
		table.clear(connections)
		if gui.Parent then
			gui:Destroy()
		end
	end

	return {
		ScreenGui = gui,
		SetState = applyState,
		Destroy = destroy,
	}
end

return ForgeOrnateHud
