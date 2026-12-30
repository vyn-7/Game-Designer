--!strict
-- Game-Forge Smooth Terrain Biome Builder (official Roblox Terrain API).
-- Works both in Roblox Studio Edit mode (via GameForgePlugin) and on server Play.
-- Biomes: SakuraShrineIsland, AlpineForestTrail, DesertOasisCanyon, MedievalLakesideDock

local TerrainRig = {}

export type BiomeName =
	"SakuraShrineIsland"
	| "AlpineForestTrail"
	| "DesertOasisCanyon"
	| "MedievalLakesideDock"

TerrainRig.BIOMES = {
	"SakuraShrineIsland",
	"AlpineForestTrail",
	"DesertOasisCanyon",
	"MedievalLakesideDock",
}

local function fillHill(
	terrain: Terrain,
	x: number,
	y: number,
	z: number,
	radius: number,
	material: Enum.Material
)
	terrain:FillBall(Vector3.new(x, y, z), radius, material)
end

local function carveWater(
	terrain: Terrain,
	x: number,
	y: number,
	z: number,
	size: Vector3
)
	terrain:FillBlock(CFrame.new(x, y + size.Y * 0.65, z), Vector3.new(size.X, size.Y * 1.3, size.Z), Enum.Material.Air)
	terrain:FillBlock(CFrame.new(x, y, z), size, Enum.Material.Water)
end

function TerrainRig.Clear(): ()
	workspace.Terrain:Clear()
end

function TerrainRig.Apply(biomeName: string): boolean
	local terrain = workspace.Terrain
	terrain:Clear()

	if biomeName == "SakuraShrineIsland" then
		-- Base emerald island meadow + central flat shrine courtyard plateau
		terrain:FillBlock(CFrame.new(0, -8, 0), Vector3.new(260, 16, 260), Enum.Material.Grass)
		terrain:FillBlock(CFrame.new(0, -1, 0), Vector3.new(64, 4, 64), Enum.Material.LeafyGrass)
		-- Gentle rolling garden hills framing the background
		fillHill(terrain, -72, 2, -62, 34, Enum.Material.Grass)
		fillHill(terrain, 68, 4, -58, 38, Enum.Material.LeafyGrass)
		fillHill(terrain, 0, 6, -92, 42, Enum.Material.Grass)
		fillHill(terrain, -84, 0, 38, 28, Enum.Material.Grass)
		fillHill(terrain, 82, 1, 44, 30, Enum.Material.LeafyGrass)
		-- Tranquil lotus pond + stepping stone path leading into the shrine
		carveWater(terrain, -28, -3, 24, Vector3.new(34, 6, 26))
		terrain:FillBlock(CFrame.new(0, 0.2, 26), Vector3.new(10, 1.4, 58), Enum.Material.Cobblestone)
		return true
	end

	if biomeName == "AlpineForestTrail" then
		-- Mountain pine valley floor + snow-capped alpine ridges
		terrain:FillBlock(CFrame.new(0, -8, 0), Vector3.new(280, 16, 280), Enum.Material.LeafyGrass)
		fillHill(terrain, -78, 12, -74, 46, Enum.Material.Rock)
		fillHill(terrain, -78, 30, -74, 28, Enum.Material.Snow)
		fillHill(terrain, 76, 14, -70, 50, Enum.Material.Rock)
		fillHill(terrain, 76, 34, -70, 30, Enum.Material.Snow)
		fillHill(terrain, 0, 16, -104, 52, Enum.Material.Rock)
		fillHill(terrain, 0, 38, -104, 32, Enum.Material.Snow)
		-- Winding dirt forest trail + crisp mountain creek
		terrain:FillBlock(CFrame.new(0, 0.1, 12), Vector3.new(12, 1.2, 96), Enum.Material.Ground)
		carveWater(terrain, 38, -3, 18, Vector3.new(18, 6, 110))
		return true
	end

	if biomeName == "DesertOasisCanyon" then
		-- Sweeping warm golden desert dunes + Navajo red sandstone mesas + recessed turquoise oasis spring
		terrain:FillBlock(CFrame.new(0, -8, 0), Vector3.new(300, 16, 300), Enum.Material.Sand)
		fillHill(terrain, -68, 2, -48, 36, Enum.Material.Sand)
		fillHill(terrain, 72, 3, -52, 40, Enum.Material.Sand)
		fillHill(terrain, -90, 14, -84, 38, Enum.Material.Sandstone)
		fillHill(terrain, 88, 16, -82, 42, Enum.Material.Sandstone)
		fillHill(terrain, 0, 12, -108, 44, Enum.Material.Sandstone)
		-- Sunken turquoise desert oasis pool surrounded by grassy bank
		terrain:FillCylinder(CFrame.new(0, -1, 14), 4, 28, Enum.Material.Grass)
		carveWater(terrain, 0, -3.5, 14, Vector3.new(36, 7, 36))
		return true
	end

	if biomeName == "MedievalLakesideDock" then
		-- Elevated lakeside grass bluff sloping cleanly into a deep cove for wooden dock piers
		terrain:FillBlock(CFrame.new(0, -8, -42), Vector3.new(260, 16, 160), Enum.Material.Grass)
		terrain:FillBlock(CFrame.new(0, -9, 14), Vector3.new(260, 12, 34), Enum.Material.Sand)
		carveWater(terrain, 0, -5, 68, Vector3.new(260, 12, 120))
		fillHill(terrain, -76, 6, -54, 36, Enum.Material.Rock)
		fillHill(terrain, 78, 5, -48, 34, Enum.Material.Grass)
		terrain:FillBlock(CFrame.new(0, 0.2, -16), Vector3.new(12, 1.4, 52), Enum.Material.Cobblestone)
		return true
	end

	warn(`[TerrainRig] Unknown biome '{biomeName}', defaulting to SakuraShrineIsland`)
	return TerrainRig.Apply("SakuraShrineIsland")
end

return TerrainRig
