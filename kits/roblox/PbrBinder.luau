--!strict
-- Binds generated PBR texture maps onto Roblox MeshParts (SurfaceAppearance)
-- and registers reusable MaterialVariants in MaterialService for Parts.

local MaterialService = game:GetService("MaterialService")

export type PbrTextureIds = {
	ColorMap: string,
	NormalMap: string,
	RoughnessMap: string,
	MetalnessMap: string,
	AlphaMode: Enum.AlphaMode?,
	Pixelated: boolean?,
}

local PbrBinder = {}

local function setTextureProp(target: Instance, contentProp: string, legacyProp: string, assetId: string)
	if assetId == "" then
		return
	end
	local ok = pcall(function()
		(target :: any)[contentProp] = Content.fromUri(assetId)
	end)
	if not ok then
		(target :: any)[legacyProp] = assetId
	end
end

function PbrBinder.ApplySurfaceAppearance(meshPart: MeshPart, maps: PbrTextureIds): SurfaceAppearance
	local existing = meshPart:FindFirstChildOfClass("SurfaceAppearance")
	if existing then
		existing:Destroy()
	end
	local sa = Instance.new("SurfaceAppearance")
	sa.Name = "ForgeSurfaceAppearance"
	sa.AlphaMode = maps.AlphaMode or Enum.AlphaMode.Overlay
	setTextureProp(sa, "ColorMapContent", "ColorMap", maps.ColorMap)
	setTextureProp(sa, "NormalMapContent", "NormalMap", maps.NormalMap)
	setTextureProp(sa, "RoughnessMapContent", "RoughnessMap", maps.RoughnessMap)
	setTextureProp(sa, "MetalnessMapContent", "MetalnessMap", maps.MetalnessMap)
	if maps.Pixelated then
		pcall(function()
			(sa :: any).ResampleMode = Enum.ResamplerMode.Pixelated
		end)
	end
	sa.Parent = meshPart
	return sa
end

function PbrBinder.RegisterMaterialVariant(
	variantName: string,
	baseMaterial: Enum.Material,
	maps: PbrTextureIds,
	studsPerTile: number?
): MaterialVariant
	local existing = MaterialService:FindFirstChild(variantName)
	if existing and existing:IsA("MaterialVariant") then
		existing:Destroy()
	end
	local mv = Instance.new("MaterialVariant")
	mv.Name = variantName
	mv.BaseMaterial = baseMaterial
	mv.StudsPerTile = studsPerTile or 8
	setTextureProp(mv, "ColorMapContent", "ColorMap", maps.ColorMap)
	setTextureProp(mv, "NormalMapContent", "NormalMap", maps.NormalMap)
	setTextureProp(mv, "RoughnessMapContent", "RoughnessMap", maps.RoughnessMap)
	setTextureProp(mv, "MetalnessMapContent", "MetalnessMap", maps.MetalnessMap)
	mv.Parent = MaterialService
	return mv
end

function PbrBinder.ApplyVariantToModel(model: Instance, variantName: string, baseMaterial: Enum.Material)
	for _, desc in model:GetDescendants() do
		if desc:IsA("BasePart") then
			desc.Material = baseMaterial
			desc.MaterialVariant = variantName
		end
	end
end

return PbrBinder
