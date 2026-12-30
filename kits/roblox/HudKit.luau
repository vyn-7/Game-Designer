--!strict
-- Style-matched 9-slice Roblox HUD & Inventory UI kit wired to Game-Forge UI packs and 3D icons.

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

export type UiAssetIds = {
	panel_9slice: string?,
	button_9slice: string?,
	slot_frame: string?,
	bar_frame: string?,
	bar_fill_health: string?,
	bar_fill_energy: string?,
	crosshair: string?,
	minimap_ring: string?,
}

export type SlotItem = {
	id: string,
	label: string?,
	icon: string?,
	count: number?,
}

export type HudConfig = {
	AccentColor: Color3?,
	BackgroundColor: Color3?,
	ShowCrosshair: boolean?,
	SlotCount: number?,
	Assets: UiAssetIds?,
}

export type HudController = {
	Gui: ScreenGui,
	SetHealth: (self: HudController, current: number, maximum: number) -> (),
	SetEnergy: (self: HudController, current: number, maximum: number) -> (),
	SetCrosshairVisible: (self: HudController, visible: boolean) -> (),
	PulseHitmarker: (self: HudController) -> (),
	SetSlots: (self: HudController, items: { SlotItem }) -> (),
	ShowBanner: (self: HudController, title: string, subtitle: string?, duration: number?) -> (),
	Destroy: (self: HudController) -> (),
}

local HudKit = {}

local function applySlice(img: ImageLabel, assetId: string?, sliceRect: Rect)
	if assetId and assetId ~= "" then
		img.Image = assetId
		img.ScaleType = Enum.ScaleType.Slice
		img.SliceCenter = sliceRect
		img.BackgroundTransparency = 1
	end
end

function HudKit.CreateHud(config: HudConfig?): HudController
	local cfg = config or {}
	local accent = cfg.AccentColor or Color3.fromRGB(88, 180, 255)
	local panelBg = cfg.BackgroundColor or Color3.fromRGB(18, 22, 34)
	local assets: UiAssetIds = cfg.Assets or {}
	local slotCount = math.clamp(cfg.SlotCount or 5, 1, 8)

	local localPlayer = Players.LocalPlayer
	local playerGui = localPlayer:WaitForChild("PlayerGui")

	local old = playerGui:FindFirstChild("ForgeHUD")
	if old then
		old:Destroy()
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "ForgeHUD"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

	-- Bottom-left Health & Energy Meter Stack
	local meterBox = Instance.new("Frame")
	meterBox.Name = "VitalsPanel"
	meterBox.AnchorPoint = Vector2.new(0, 1)
	meterBox.Position = UDim2.new(0, 22, 1, -22)
	meterBox.Size = UDim2.new(0, 286, 0, 82)
	meterBox.BackgroundColor3 = panelBg
	meterBox.BackgroundTransparency = 0.22
	meterBox.BorderSizePixel = 0

	local meterCorner = Instance.new("UICorner")
	meterCorner.CornerRadius = UDim.new(0, 8)
	meterCorner.Parent = meterBox

	local meterStroke = Instance.new("UIStroke")
	meterStroke.Color = accent
	meterStroke.Thickness = 1.5
	meterStroke.Transparency = 0.35
	meterStroke.Parent = meterBox

	local function buildBar(name: string, yOff: number, fillCol: Color3, fillImg: string?): (Frame, TextLabel)
		local track = Instance.new("ImageLabel")
		track.Name = `{name}Track`
		track.Position = UDim2.new(0, 12, 0, yOff)
		track.Size = UDim2.new(1, -24, 0, 24)
		track.BackgroundColor3 = Color3.fromRGB(10, 13, 20)
		track.BorderSizePixel = 0
		applySlice(track, assets.bar_frame, Rect.new(18, 12, 366, 52))

		local fill = Instance.new("Frame")
		fill.Name = "Fill"
		fill.Position = UDim2.new(0, 3, 0, 3)
		fill.Size = UDim2.new(1, -6, 1, -6)
		fill.BackgroundColor3 = fillCol
		fill.BorderSizePixel = 0
		if fillImg and fillImg ~= "" then
			local tex = Instance.new("ImageLabel")
			tex.Size = UDim2.fromScale(1, 1)
			tex.BackgroundTransparency = 1
			tex.Image = fillImg
			tex.ScaleType = Enum.ScaleType.Stretch
			tex.Parent = fill
		end
		fill.Parent = track

		local label = Instance.new("TextLabel")
		label.Name = "Value"
		label.Size = UDim2.fromScale(1, 1)
		label.BackgroundTransparency = 1
		label.Font = Enum.Font.GothamBold
		label.TextSize = 13
		label.TextColor3 = Color3.fromRGB(244, 248, 255)
		label.Text = `{name} 100/100`
		label.ZIndex = 3
		label.Parent = track

		track.Parent = meterBox
		return fill, label
	end

	local hpFill, hpText = buildBar("HP", 12, Color3.fromRGB(224, 68, 76), assets.bar_fill_health)
	local enFill, enText = buildBar("EN", 44, accent, assets.bar_fill_energy)
	meterBox.Parent = gui

	-- Bottom-center Inventory / Hotbar Slots
	local hotbar = Instance.new("Frame")
	hotbar.Name = "Hotbar"
	hotbar.AnchorPoint = Vector2.new(0.5, 1)
	hotbar.Position = UDim2.new(0.5, 0, 1, -22)
	hotbar.Size = UDim2.new(0, slotCount * 68 + 8, 0, 68)
	hotbar.BackgroundTransparency = 1

	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Padding = UDim.new(0, 8)
	layout.Parent = hotbar

	local slotFrames: { { icon: ImageLabel, count: TextLabel, name: TextLabel } } = {}
	for i = 1, slotCount do
		local frame = Instance.new("ImageLabel")
		frame.Name = `Slot_{i}`
		frame.Size = UDim2.new(0, 60, 0, 60)
		frame.BackgroundColor3 = panelBg
		frame.BackgroundTransparency = 0.2
		frame.BorderSizePixel = 0
		applySlice(frame, assets.slot_frame, Rect.new(16, 16, 112, 112))

		local stroke = Instance.new("UIStroke")
		stroke.Color = accent
		stroke.Thickness = 1.5
		stroke.Transparency = 0.45
		stroke.Parent = frame

		local icon = Instance.new("ImageLabel")
		icon.Name = "Icon"
		icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(0.5, 0.5)
		icon.Size = UDim2.fromScale(0.80, 0.80)
		icon.BackgroundTransparency = 1
		icon.ScaleType = Enum.ScaleType.Fit
		icon.Parent = frame

		local countLbl = Instance.new("TextLabel")
		countLbl.Name = "Count"
		countLbl.AnchorPoint = Vector2.new(1, 1)
		countLbl.Position = UDim2.new(1, -4, 1, -2)
		countLbl.Size = UDim2.new(0, 28, 0, 16)
		countLbl.BackgroundTransparency = 1
		countLbl.Font = Enum.Font.GothamBold
		countLbl.TextSize = 12
		countLbl.TextXAlignment = Enum.TextXAlignment.Right
		countLbl.TextColor3 = Color3.fromRGB(255, 240, 200)
		countLbl.Text = ""
		countLbl.Parent = frame

		local keyLbl = Instance.new("TextLabel")
		keyLbl.Name = "Key"
		keyLbl.Position = UDim2.new(0, 4, 0, 2)
		keyLbl.Size = UDim2.new(0, 18, 0, 14)
		keyLbl.BackgroundTransparency = 1
		keyLbl.Font = Enum.Font.GothamMedium
		keyLbl.TextSize = 11
		keyLbl.TextXAlignment = Enum.TextXAlignment.Left
		keyLbl.TextColor3 = Color3.fromRGB(175, 190, 215)
		keyLbl.Text = tostring(i)
		keyLbl.Parent = frame

		frame.Parent = hotbar
		table.insert(slotFrames, { icon = icon, count = countLbl, name = keyLbl })
	end
	hotbar.Parent = gui

	-- Center Crosshair + Hitmarker
	local crosshair = Instance.new("ImageLabel")
	crosshair.Name = "Crosshair"
	crosshair.AnchorPoint = Vector2.new(0.5, 0.5)
	crosshair.Position = UDim2.fromScale(0.5, 0.5)
	crosshair.Size = UDim2.new(0, 34, 0, 34)
	crosshair.BackgroundTransparency = 1
	crosshair.Visible = cfg.ShowCrosshair == true
	if assets.crosshair and assets.crosshair ~= "" then
		crosshair.Image = assets.crosshair
	else
		local dot = Instance.new("Frame")
		dot.AnchorPoint = Vector2.new(0.5, 0.5)
		dot.Position = UDim2.fromScale(0.5, 0.5)
		dot.Size = UDim2.new(0, 6, 0, 6)
		dot.BackgroundColor3 = accent
		dot.BorderSizePixel = 0
		dot.Parent = crosshair
	end
	crosshair.Parent = gui

	-- Top Objective / Notification Banner
	local banner = Instance.new("ImageLabel")
	banner.Name = "Banner"
	banner.AnchorPoint = Vector2.new(0.5, 0)
	banner.Position = UDim2.new(0.5, 0, 0, 22)
	banner.Size = UDim2.new(0, 380, 0, 60)
	banner.BackgroundColor3 = panelBg
	banner.BackgroundTransparency = 0.16
	banner.BorderSizePixel = 0
	banner.Visible = false
	applySlice(banner, assets.panel_9slice, Rect.new(28, 28, 228, 228))

	local bTitle = Instance.new("TextLabel")
	bTitle.Size = UDim2.new(1, -20, 0, 26)
	bTitle.Position = UDim2.new(0, 10, 0, 8)
	bTitle.BackgroundTransparency = 1
	bTitle.Font = Enum.Font.GothamBold
	bTitle.TextSize = 18
	bTitle.TextColor3 = Color3.fromRGB(246, 250, 255)
	bTitle.Parent = banner

	local bSub = Instance.new("TextLabel")
	bSub.Size = UDim2.new(1, -20, 0, 18)
	bSub.Position = UDim2.new(0, 10, 0, 34)
	bSub.BackgroundTransparency = 1
	bSub.Font = Enum.Font.Gotham
	bSub.TextSize = 13
	bSub.TextColor3 = Color3.fromRGB(185, 200, 225)
	bSub.Parent = banner

	banner.Parent = gui
	gui.Parent = playerGui

	local bannerToken = 0

	local controller: HudController = {
		Gui = gui,
		SetHealth = function(_self: HudController, current: number, maximum: number)
			local denom = math.max(1, maximum)
			local frac = math.clamp(current / denom, 0, 1)
			hpText.Text = `HP {math.round(current)}/{math.round(denom)}`
			TweenService:Create(hpFill, TweenInfo.new(0.14, Enum.EasingStyle.Quad), {
				Size = UDim2.new(frac, -math.round(6 * frac), 1, -6),
			}):Play()
		end,
		SetEnergy = function(_self: HudController, current: number, maximum: number)
			local denom = math.max(1, maximum)
			local frac = math.clamp(current / denom, 0, 1)
			enText.Text = `EN {math.round(current)}/{math.round(denom)}`
			TweenService:Create(enFill, TweenInfo.new(0.14, Enum.EasingStyle.Quad), {
				Size = UDim2.new(frac, -math.round(6 * frac), 1, -6),
			}):Play()
		end,
		SetCrosshairVisible = function(_self: HudController, visible: boolean)
			crosshair.Visible = visible
		end,
		PulseHitmarker = function(_self: HudController)
			crosshair.Size = UDim2.new(0, 44, 0, 44)
			TweenService:Create(crosshair, TweenInfo.new(0.14, Enum.EasingStyle.Back), {
				Size = UDim2.new(0, 34, 0, 34),
			}):Play()
		end,
		SetSlots = function(_self: HudController, items: { SlotItem })
			for i, slot in slotFrames do
				local item = items[i]
				if item then
					slot.icon.Image = item.icon or ""
					slot.count.Text = if item.count and item.count > 1 then tostring(item.count) else ""
				else
					slot.icon.Image = ""
					slot.count.Text = ""
				end
			end
		end,
		ShowBanner = function(_self: HudController, title: string, subtitle: string?, duration: number?)
			bannerToken += 1
			local myToken = bannerToken
			bTitle.Text = title
			bSub.Text = subtitle or ""
			banner.Visible = true
			task.delay(duration or 3.0, function()
				if bannerToken == myToken and banner.Parent then
					banner.Visible = false
				end
			end)
		end,
		Destroy = function(_self: HudController)
			gui:Destroy()
		end,
	}

	return controller
end

return HudKit
