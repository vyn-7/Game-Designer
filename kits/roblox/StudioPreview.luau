--!strict
-- Game-Forge local Roblox Studio GLB preview runtime (Edit & Play Client).
-- Builds EditableMesh + EditableImage + SurfaceAppearance instances directly in
-- Studio so unpublished or cloud places can inspect geometry, PBR response,
-- sockets, scale, and rigid animations without uploading temporary cloud assets.

local AssetService = game:GetService("AssetService")
local RunService = game:GetService("RunService")

export type MaterialPayload = {
	name: string,
	width: number,
	height: number,
	pixelated: boolean,
	is_emissive: boolean?,
	metallic: number?,
	solid_rgb: { number }?,
	color_rgb_b64: string,
	normal_rgb_b64: string,
	metal_l_b64: string,
	rough_l_b64: string,
	emissive_l_b64: string,
	metal_size: { number },
	rough_size: { number },
	emissive_size: { number },
}

export type PrimitivePayload = {
	material: number,
	vertex_count: number,
	index_count: number,
	idx_u32: boolean,
	has_colors: boolean,
	center: { number },
	pos_b64: string,
	nrm_b64: string,
	uv_b64: string,
	col_b64: string,
	idx_b64: string,
}

export type NodePayload = {
	id: number,
	name: string,
	parent: number?,
	translation: { number },
	rotation: { number },
	scale: { number },
	is_socket: boolean,
	primitives: { PrimitivePayload },
}

export type AnimChannelPayload = {
	node: number,
	path: string,
	times: { number },
	values: { { number } },
}

export type PreviewPayload = {
	model_name: string,
	asset_name: string,
	asset_sha256: string,
	studs_per_meter: number,
	ground_offset_y: number,
	duration: number,
	pose_time: number?,
	origin_offset: { number }?,
	camera_m: number,
	camera_shots: { { label: string, position: { number }, look_at: { number } } },
	materials: { MaterialPayload },
	nodes: { NodePayload },
	animations: { AnimChannelPayload },
}

local StudioPreview = {}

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
		local trip = bit32.bor(
			bit32.lshift(c0, 18),
			bit32.lshift(c1, 12),
			bit32.lshift(c2, 6),
			c3
		)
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

local function makeEditableImageRgb(w: number, h: number, b64: string, warnings: { string }): EditableImage?
	if b64 == "" or w <= 0 or h <= 0 then
		return nil
	end
	local ok, imgOrErr = pcall(function()
		local src = decodeBase64(b64)
		local count = w * h
		local rgba = buffer.create(count * 4)
		for p = 0, count - 1 do
			local si = p * 3
			local di = p * 4
			buffer.writeu8(rgba, di, buffer.readu8(src, si))
			buffer.writeu8(rgba, di + 1, buffer.readu8(src, si + 1))
			buffer.writeu8(rgba, di + 2, buffer.readu8(src, si + 2))
			buffer.writeu8(rgba, di + 3, 255)
		end
		local img = AssetService:CreateEditableImage({ Size = Vector2.new(w, h) })
		img:WritePixelsBuffer(Vector2.zero, Vector2.new(w, h), rgba)
		return img
	end)
	if ok and imgOrErr then
		return imgOrErr :: EditableImage
	end
	table.insert(warnings, `EditableImage unavailable: {tostring(imgOrErr)}`)
	return nil
end

local function makeEditableImageGray(w: number, h: number, b64: string, warnings: { string }): EditableImage?
	if b64 == "" or w <= 0 or h <= 0 then
		return nil
	end
	local ok, imgOrErr = pcall(function()
		local src = decodeBase64(b64)
		local count = w * h
		local rgba = buffer.create(count * 4)
		for p = 0, count - 1 do
			local v = buffer.readu8(src, p)
			local di = p * 4
			buffer.writeu8(rgba, di, v)
			buffer.writeu8(rgba, di + 1, v)
			buffer.writeu8(rgba, di + 2, v)
			buffer.writeu8(rgba, di + 3, 255)
		end
		local img = AssetService:CreateEditableImage({ Size = Vector2.new(w, h) })
		img:WritePixelsBuffer(Vector2.zero, Vector2.new(w, h), rgba)
		return img
	end)
	if ok and imgOrErr then
		return imgOrErr :: EditableImage
	end
	table.insert(warnings, `EditableImage unavailable: {tostring(imgOrErr)}`)
	return nil
end

local function buildSurfaceAppearance(mat: MaterialPayload, warnings: { string }): SurfaceAppearance?
	if mat.color_rgb_b64 == "" or mat.width <= 0 or mat.height <= 0 then
		return nil
	end
	local colorImg = makeEditableImageRgb(mat.width, mat.height, mat.color_rgb_b64, warnings)
	if not colorImg then
		return nil
	end
	local normalImg = makeEditableImageRgb(mat.width, mat.height, mat.normal_rgb_b64, warnings)
	local metalImg = makeEditableImageGray(mat.metal_size[1], mat.metal_size[2], mat.metal_l_b64, warnings)
	local roughImg = makeEditableImageGray(mat.rough_size[1], mat.rough_size[2], mat.rough_l_b64, warnings)
	local emissiveImg = makeEditableImageGray(mat.emissive_size[1], mat.emissive_size[2], mat.emissive_l_b64, warnings)

	local baseOpts: { [string]: any } = { ColorMap = Content.fromObject(colorImg) }
	if normalImg then
		baseOpts.NormalMap = Content.fromObject(normalImg)
	end
	if metalImg then
		baseOpts.MetalnessMap = Content.fromObject(metalImg)
	end
	if roughImg then
		baseOpts.RoughnessMap = Content.fromObject(roughImg)
	end

	local fullOpts = table.clone(baseOpts)
	if emissiveImg then
		fullOpts.EmissiveMask = Content.fromObject(emissiveImg)
	end

	local ok, sa = pcall(function()
		return (AssetService :: any):CreateSurfaceAppearanceAsync(fullOpts)
	end)
	if not ok or not sa then
		ok, sa = pcall(function()
			return (AssetService :: any):CreateSurfaceAppearanceAsync(baseOpts)
		end)
	end
	if ok and sa then
		if mat.pixelated then
			pcall(function()
				(sa :: any).ResampleMode = Enum.ResamplerMode.Pixelated
			end)
		end
		return sa :: SurfaceAppearance
	end
	table.insert(warnings, `CreateSurfaceAppearanceAsync failed: {tostring(sa)}`)
	return nil
end

local function makeCFrameFromTRS(t: { number }, q: { number }): CFrame
	return CFrame.new(t[1], t[2], t[3], q[1], q[2], q[3], q[4])
end

local function sampleVec3(times: { number }, values: { { number } }, t: number): { number }
	local n = #times
	if n == 0 then
		return { 0, 0, 0 }
	end
	if t <= times[1] or n == 1 then
		return values[1]
	end
	if t >= times[n] then
		return values[n]
	end
	for i = 1, n - 1 do
		local t0, t1 = times[i], times[i + 1]
		if t >= t0 and t <= t1 then
			local alpha = if t1 > t0 then (t - t0) / (t1 - t0) else 0
			local a, b = values[i], values[i + 1]
			return {
				a[1] + (b[1] - a[1]) * alpha,
				a[2] + (b[2] - a[2]) * alpha,
				a[3] + (b[3] - a[3]) * alpha,
			}
		end
	end
	return values[n]
end

local function sampleQuat(times: { number }, values: { { number } }, t: number): { number }
	local n = #times
	if n == 0 then
		return { 0, 0, 0, 1 }
	end
	if t <= times[1] or n == 1 then
		return values[1]
	end
	if t >= times[n] then
		return values[n]
	end
	for i = 1, n - 1 do
		local t0, t1 = times[i], times[i + 1]
		if t >= t0 and t <= t1 then
			local alpha = if t1 > t0 then (t - t0) / (t1 - t0) else 0
			local a, b = values[i], values[i + 1]
			local dot = a[1] * b[1] + a[2] * b[2] + a[3] * b[3] + a[4] * b[4]
			local s = if dot < 0 then -1 else 1
			local x = a[1] + (b[1] * s - a[1]) * alpha
			local y = a[2] + (b[2] * s - a[2]) * alpha
			local z = a[3] + (b[3] * s - a[3]) * alpha
			local w = a[4] + (b[4] * s - a[4]) * alpha
			local mag = math.sqrt(x * x + y * y + z * z + w * w)
			if mag > 1e-6 then
				return { x / mag, y / mag, z / mag, w / mag }
			end
			return { 0, 0, 0, 1 }
		end
	end
	return values[n]
end

local function chooseDefaultOrigin(groundY: number, groundOffsetY: number): Vector3
	local spawnLoc = workspace:FindFirstChildOfClass("SpawnLocation")
	if spawnLoc and (Vector3.new(spawnLoc.Position.X, 0, spawnLoc.Position.Z)).Magnitude < 14 then
		return Vector3.new(0, groundY + groundOffsetY, -24)
	end
	return Vector3.new(0, groundY + groundOffsetY, 0)
end

function StudioPreview.Spawn(payload: PreviewPayload, originPosition: Vector3?): { [string]: any }
	local existing = workspace:FindFirstChild(payload.model_name)
	if existing then
		existing:Destroy()
	end

	local warnings: { string } = {}
	local baseplate = workspace:FindFirstChild("Baseplate")
	local groundY = if baseplate and baseplate:IsA("BasePart")
		then baseplate.Position.Y + baseplate.Size.Y * 0.5
		else 0
	local baseOrigin = if originPosition
		then originPosition
		else chooseDefaultOrigin(groundY, payload.ground_offset_y)
	local origin = if payload.origin_offset
		then baseOrigin + Vector3.new(payload.origin_offset[1], payload.origin_offset[2], payload.origin_offset[3])
		else baseOrigin
	local rootCFrame = CFrame.new(origin)

	local model = Instance.new("Model")
	model.Name = payload.model_name
	model:SetAttribute("GameForgeAsset", payload.asset_name)
	model:SetAttribute("GameForgeSha256", payload.asset_sha256)

	local surfaceTemplates: { [number]: SurfaceAppearance? } = {}
	local materialsBound = 0
	for idx, mat in payload.materials do
		local sa = buildSurfaceAppearance(mat, warnings)
		surfaceTemplates[idx] = sa
		if sa then
			materialsBound += 1
		end
	end

	local nodeById: { [number]: NodePayload } = {}
	local nodeLocalT: { [number]: { number } } = {}
	local nodeLocalQ: { [number]: { number } } = {}
	local nodeParts: { [number]: { MeshPart } } = {}
	local socketsCreated: { string } = {}
	local totalTriangles = 0
	local meshPartCount = 0

	for _, node in payload.nodes do
		nodeById[node.id] = node
		nodeLocalT[node.id] = { node.translation[1], node.translation[2], node.translation[3] }
		nodeLocalQ[node.id] = { node.rotation[1], node.rotation[2], node.rotation[3], node.rotation[4] }
		nodeParts[node.id] = {}
	end

	local function applyPose(sampleTime: number)
		for _, ch in payload.animations do
			if ch.path == "translation" then
				nodeLocalT[ch.node] = sampleVec3(ch.times, ch.values, sampleTime)
			elseif ch.path == "rotation" then
				nodeLocalQ[ch.node] = sampleQuat(ch.times, ch.values, sampleTime)
			end
		end
	end

	if payload.pose_time ~= nil and #payload.animations > 0 then
		applyPose(payload.pose_time)
	end

	local function computeWorldCFrame(nodeId: number, cache: { [number]: CFrame }): CFrame
		local cached = cache[nodeId]
		if cached then
			return cached
		end
		local node = nodeById[nodeId]
		local localCf = makeCFrameFromTRS(nodeLocalT[nodeId], nodeLocalQ[nodeId])
		local parentId = node.parent
		local worldCf = if parentId ~= nil
			then computeWorldCFrame(parentId, cache) * localCf
			else rootCFrame * localCf
		cache[nodeId] = worldCf
		return worldCf
	end

	local restCache: { [number]: CFrame } = {}
	local anchorPart: BasePart? = nil

	for _, node in payload.nodes do
		local worldCf = computeWorldCFrame(node.id, restCache)
		for primIdx, prim in node.primitives do
			local okEm, emOrErr = pcall(function()
				return AssetService:CreateEditableMesh()
			end)
			if not okEm or not emOrErr then
				table.insert(warnings, `EditableMesh budget reached on {node.name}: {tostring(emOrErr)}`)
				continue
			end
			local em = emOrErr :: EditableMesh
			local posBuf = decodeBase64(prim.pos_b64)
			local nrmBuf = decodeBase64(prim.nrm_b64)
			local uvBuf = decodeBase64(prim.uv_b64)
			local colBuf = if prim.has_colors then decodeBase64(prim.col_b64) else nil
			local idxBuf = decodeBase64(prim.idx_b64)

			local vIds = table.create(prim.vertex_count)
			local nIds = table.create(prim.vertex_count)
			local uvIds = table.create(prim.vertex_count)
			local cIds = if colBuf then table.create(prim.vertex_count) else nil

			for vi = 0, prim.vertex_count - 1 do
				local po = vi * 12
				local px = buffer.readf32(posBuf, po)
				local py = buffer.readf32(posBuf, po + 4)
				local pz = buffer.readf32(posBuf, po + 8)
				vIds[vi + 1] = em:AddVertex(Vector3.new(px, py, pz))

				local no = vi * 3
				local nx = buffer.readi8(nrmBuf, no) / 127
				local ny = buffer.readi8(nrmBuf, no + 1) / 127
				local nz = buffer.readi8(nrmBuf, no + 2) / 127
				local nv = Vector3.new(nx, ny, nz)
				nIds[vi + 1] = em:AddNormal(if nv.Magnitude > 1e-4 then nv.Unit else Vector3.yAxis)

				local uo = vi * 8
				local u = buffer.readf32(uvBuf, uo)
				local v = buffer.readf32(uvBuf, uo + 4)
				uvIds[vi + 1] = em:AddUV(Vector2.new(u, v))

				if colBuf and cIds then
					local co = vi * 3
					local r = buffer.readu8(colBuf, co) / 255
					local g = buffer.readu8(colBuf, co + 1) / 255
					local b = buffer.readu8(colBuf, co + 2) / 255
					cIds[vi + 1] = em:AddColor(Color3.new(r, g, b), 1)
				end
			end

			local stride = if prim.idx_u32 then 4 else 2
			local triCount = math.floor(prim.index_count / 3)
			for ti = 0, triCount - 1 do
				local bo = ti * 3 * stride
				local i0 = (if prim.idx_u32 then buffer.readu32(idxBuf, bo) else buffer.readu16(idxBuf, bo)) + 1
				local i1 = (if prim.idx_u32 then buffer.readu32(idxBuf, bo + stride) else buffer.readu16(idxBuf, bo + stride)) + 1
				local i2 = (if prim.idx_u32 then buffer.readu32(idxBuf, bo + stride * 2) else buffer.readu16(idxBuf, bo + stride * 2)) + 1
				local fid = em:AddTriangle(vIds[i0], vIds[i1], vIds[i2])
				em:SetFaceNormals(fid, { nIds[i0], nIds[i1], nIds[i2] })
				em:SetFaceUVs(fid, { uvIds[i0], uvIds[i1], uvIds[i2] })
				if cIds then
					em:SetFaceColors(fid, { cIds[i0], cIds[i1], cIds[i2] })
				end
			end
			totalTriangles += triCount

			-- Freeze into a FixedSize EditableMesh before CreateMeshPartAsync so Play Client
			-- memory budgets stay ~10x smaller and multi-part bosses/chests never hit the 7-mesh cap.
			local meshContent = Content.fromObject(em)
			local okFixed, fixedOrErr = pcall(function()
				return (AssetService :: any):CreateEditableMeshAsync(meshContent, { FixedSize = true })
			end)
			if okFixed and fixedOrErr then
				em:Destroy()
				meshContent = Content.fromObject(fixedOrErr :: EditableMesh)
			end

			local part = AssetService:CreateMeshPartAsync(meshContent)
			part.Name = if #node.primitives > 1 then `{node.name}_{primIdx}` else node.name
			part.Anchored = true
			part.CanCollide = true
			-- CreateMeshPartAsync preserves EditableMesh local vertex coordinates relative to part.CFrame
			part.CFrame = worldCf

			local matDef = payload.materials[prim.material + 1]
			local saTemplate = surfaceTemplates[prim.material + 1]
			if saTemplate then
				saTemplate:Clone().Parent = part
			elseif matDef then
				if matDef.solid_rgb then
					part.Color = Color3.fromRGB(matDef.solid_rgb[1], matDef.solid_rgb[2], matDef.solid_rgb[3])
				end
				if matDef.is_emissive then
					part.Material = Enum.Material.Neon
				elseif (matDef.metallic or 0) > 0.55 then
					part.Material = Enum.Material.Metal
				end
			end
			part.Parent = model
			table.insert(nodeParts[node.id], part)
			meshPartCount += 1
			if not anchorPart then
				anchorPart = part
			end
		end
	end

	if anchorPart then
		model.PrimaryPart = anchorPart
		for _, node in payload.nodes do
			if node.is_socket then
				local att = Instance.new("Attachment")
				att.Name = node.name
				local worldCf = computeWorldCFrame(node.id, restCache)
				att.CFrame = anchorPart.CFrame:ToObjectSpace(worldCf)
				att.Parent = anchorPart
				table.insert(socketsCreated, node.name)
			end
		end
	end

	model.Parent = workspace

	if RunService:IsRunning() and #payload.animations > 0 and payload.duration > 0 then
		local elapsed = payload.pose_time or 0
		local conn: RBXScriptConnection? = nil
		conn = RunService.RenderStepped:Connect(function(dt: number)
			if not model.Parent then
				if conn then
					conn:Disconnect()
				end
				return
			end
			elapsed = (elapsed + dt) % payload.duration
			applyPose(elapsed)
			local frameCache: { [number]: CFrame } = {}
			for nodeId, parts in nodeParts do
				if #parts > 0 then
					local worldCf = computeWorldCFrame(nodeId, frameCache)
					for _, part in parts do
						part.CFrame = worldCf
					end
				end
			end
		end)
	end

	local bbCf, bbSize = model:GetBoundingBox()
	local worldMinY = bbCf.Position.Y - bbSize.Y * 0.5
	local cameraShots: { { label: string, position: { number }, look_at: { number } } } = {}
	for _, shot in payload.camera_shots do
		table.insert(cameraShots, {
			label = shot.label,
			position = {
				shot.position[1] + origin.X,
				shot.position[2] + origin.Y,
				shot.position[3] + origin.Z,
			},
			look_at = {
				shot.look_at[1] + origin.X,
				shot.look_at[2] + origin.Y,
				shot.look_at[3] + origin.Z,
			},
		})
	end

	return {
		ok = true,
		model_name = model.Name,
		asset_name = payload.asset_name,
		asset_sha256 = payload.asset_sha256,
		mesh_parts = meshPartCount,
		total_triangles = totalTriangles,
		materials_bound = materialsBound,
		animated_channels = #payload.animations,
		pose_time = payload.pose_time or 0,
		sockets = socketsCreated,
		origin = { origin.X, origin.Y, origin.Z },
		bounds_size_studs = { bbSize.X, bbSize.Y, bbSize.Z },
		ground_clearance_studs = worldMinY - groundY,
		warnings = warnings,
		camera_shots = cameraShots,
	}
end

return StudioPreview
