-- MeshLayers: plays Start/End mesh layers on the Forge mesh model studied in vfx-artist.
-- One RenderStepped loop steps every live layer. Attributes on the layer Model:
--   EffectDuration (number or NumberRange), EmitDelay, Rate + EmitDuration (re-emit copies)
--   CFrameEase / SizeEase / ScaleEase     "Style,Direction" (defaults Cubic,Out / Cubic,Out on Neon layers,
--                                         Quad,Out on decal layers / Cubic,Out); ScaleEase only matters with a SpecialMesh
--   TransparencyKeys "t:v,t:v,..."        e.g. "0:0.7,1:1" or a fade-in "0:1,0.2:0.82,1:1"
--   TransparencyEase                      easing between keys (default Linear,Out if duration <= 0.2, else Cubic,Out)
--   RotSpeedStart / RotSpeedEnd (rad/s), RotSpeedEase, RotAxis ("X","Y","Z", default Y)
--   MaxInitRot (Vector3, degrees)         random initial rotation on each axis, applied to both poses
--   SpreadAngle (Vector2, degrees)        random tilt of the whole layer about the template origin, on the two
--                                         axes perpendicular to the mesh axis (RotAxis)
--   TransparencyKeys default "0:0,1:1"    (a missing start is 0, fully visible); unknown attributes are warned once
--   Hold / Sink                           keep the end pose Hold seconds, then sink Sink studs while fading out
--   Flipbook "id id id ..."              decal frames stepped across the life (FlipTime overrides)
--   Start > Folder "SAFrames" > SurfaceAppearance "1".."N"   textured-mesh flipbook: each frame is a SurfaceAppearance
--                                        (ColorMap = frame, AlphaMode Transparency, Color = tint); the runtime parents
--                                        the current frame to the mesh. FlipTime overrides the life; FlipLoop loops.
--                                        (SurfaceAppearance.Color clamps at 1: no glow. For a glowing flipbook mesh use
--                                        decals: Flipbook + an HDR DecalColorKeys ramp.)
--   DecalColorKeys "t:r,g,b;t:r,g,b"     decal Color3 over the life, values above 1 = HDR glow (hot -> cool)
-- Decals: if the Start part has Decals, they carry the transparency and the part stays invisible.
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local MeshLayers = {}
local rng = Random.new()
local live = {}
local connection = nil

local function attr(i, name, default)
	local v = i:GetAttribute(name)
	if v == nil then
		return default
	end
	-- a NumberRange where a number is expected (authored Forge ranges): one random value per spawn
	if typeof(v) == "NumberRange" and type(default) == "number" then
		return Random.new():NextNumber(v.Min, v.Max)
	end
	return v
end

local function easing(text, default)
	text = text or default
	local s, d = string.match(text, "^(%a+),(%a+)$")
	local style, direction = Enum.EasingStyle.Cubic, Enum.EasingDirection.Out
	if s then
		pcall(function()
			style = Enum.EasingStyle[s]
		end)
	end
	if d then
		pcall(function()
			direction = Enum.EasingDirection[d]
		end)
	end
	return { style, direction }
end

local function ease(e, a)
	return TweenService:GetValue(a, e[1], e[2])
end

local function parseKeys(text)
	local keys = {}
	for t, v in string.gmatch(text, "([%d%.%-]+):([%d%.%-]+)") do
		table.insert(keys, { tonumber(t), tonumber(v) })
	end
	if #keys == 0 then
		keys = { { 0, 0 }, { 1, 1 } }
	end
	return keys
end

local function sampleKeys(keys, e, a)
	for i = 1, #keys - 1 do
		local k0, k1 = keys[i], keys[i + 1]
		if a <= k1[1] then
			local span = math.max(k1[1] - k0[1], 1e-4)
			local u = ease(e, math.clamp((a - k0[1]) / span, 0, 1))
			return k0[2] + (k1[2] - k0[2]) * u
		end
	end
	return keys[#keys][2]
end

local AXES = { X = Vector3.xAxis, Y = Vector3.yAxis, Z = Vector3.zAxis }

-- lab clock: advances at workspace.VFXTimeScale (VFXLab slow motion; 1 when unset)
local clock = 0
local function timeScale()
	return workspace:GetAttribute("VFXTimeScale") or 1
end
local function labDelay(seconds, fn)
	task.delay(seconds / timeScale(), fn)
end

local sampleColor
local function step(dt)
	dt = dt * timeScale()
	clock = clock + dt
	local now = clock
	for i = #live, 1, -1 do
		local L = live[i]
		local age = now - L.born
		local a = math.clamp(age / L.duration, 0, 1)
		if not L.part.Parent then
			table.remove(live, i)
		elseif L.holding then
			-- end pose reached: wait, then sink and fade
			if age >= L.duration + L.hold and not L.sinking then
				L.sinking = true
				local info = TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
				TweenService:Create(L.part, info, { CFrame = L.part.CFrame - L.part.CFrame.UpVector * L.sink }):Play()
				if #L.decals > 0 then
					for _, d in ipairs(L.decals) do
						TweenService:Create(d, info, { Transparency = 1 }):Play()
					end
				else
					TweenService:Create(L.part, info, { Transparency = 1 }):Play()
				end
				task.delay(0.6, function()
					L.part:Destroy()
				end)
				table.remove(live, i)
			end
		else
			local speed = L.rot0 + (L.rot1 - L.rot0) * ease(L.rotEase, a)
			L.angle = L.angle + speed * dt
			local cf = L.cf0:Lerp(L.cf1, ease(L.cfEase, a)) * CFrame.fromAxisAngle(L.axis, L.angle)
			L.part.CFrame = cf
			if L.mesh then
				local sa = ease(L.scaleEase, a)
				L.mesh.Scale = L.scale0:Lerp(L.scale1, sa)
				L.mesh.Offset = L.offset0:Lerp(L.offset1, sa)
			end
			L.part.Size = L.size0:Lerp(L.size1, ease(L.sizeEase, a))
			local t = sampleKeys(L.keys, L.fadeEase, a)
			if #L.decals > 0 then
				for _, d in ipairs(L.decals) do
					d.Transparency = t
				end
			else
				L.part.Transparency = t
			end
			if L.colorKeys then
				-- HDR colour over life (decal Color3 accepts > 1; SurfaceAppearance.Color clamps at 1): hot -> cool
				local c = sampleColor(L.colorKeys, a)
				for _, d in ipairs(L.decals) do
					d.Color3 = c
				end
			end
			if L.frames then
				local n = #L.frames
				local f = math.min(math.floor(math.clamp(age / L.flipTime, 0, 0.9999) * n) + 1, n)
				if f ~= L.frame then
					L.frame = f
					for _, d in ipairs(L.decals) do
						d.Texture = "rbxassetid://" .. L.frames[f]
					end
				end
			end
			if L.saFrames then
				-- SurfaceAppearance flipbook: ColorMap cannot be set by game scripts, so each frame is its own
				-- SurfaceAppearance (AlphaMode Transparency cuts the texture's empty alpha out of the mesh); the
				-- current one is parented to the mesh, the others wait in the SAFrames folder
				local n = #L.saFrames
				local f = L.saLoop and (math.floor(age / L.flipTime * n) % n + 1)
					or math.min(math.floor(math.clamp(age / L.flipTime, 0, 0.9999) * n) + 1, n)
				if f ~= L.saFrame then
					if L.saFrame then
						L.saFrames[L.saFrame].Parent = L.saFolder
					end
					L.saFrame = f
					L.saFrames[f].Parent = L.part
				end
			end
			if a >= 1 then
				if L.hold > 0 then
					L.holding = true
				else
					L.part:Destroy()
					table.remove(live, i)
				end
			end
		end
	end
	if #live == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

-- "t:r,g,b;t:r,g,b" -> sorted keys; values may exceed 1 (HDR)
local function parseColorKeys(text)
	if not text or text == "" then
		return nil
	end
	local keys = {}
	for item in string.gmatch(text, "[^;]+") do
		local t, r, g, b = string.match(item, "^%s*([%d%.]+)%s*:%s*([%d%.]+)%s*,%s*([%d%.]+)%s*,%s*([%d%.]+)")
		if t then
			table.insert(keys, { tonumber(t), Color3.new(tonumber(r), tonumber(g), tonumber(b)) })
		end
	end
	table.sort(keys, function(x, y)
		return x[1] < y[1]
	end)
	return #keys > 0 and keys or nil
end
function sampleColor(keys, a)
	if a <= keys[1][1] then
		return keys[1][2]
	end
	for i = 2, #keys do
		if a <= keys[i][1] then
			local k0, k1 = keys[i - 1], keys[i]
			local u = (a - k0[1]) / math.max(k1[1] - k0[1], 1e-6)
			local c0, c1 = k0[2], k1[2]
			return Color3.new(c0.R + (c1.R - c0.R) * u, c0.G + (c1.G - c0.G) * u, c0.B + (c1.B - c0.B) * u)
		end
	end
	return keys[#keys][2]
end

local function randomRotation(maxInit)
	return CFrame.Angles(math.rad(rng:NextNumber(0, maxInit.X)), math.rad(rng:NextNumber(0, maxInit.Y)),
		math.rad(rng:NextNumber(0, maxInit.Z)))
end

local function spawnOne(layer, parent, origin)
	local s = layer:FindFirstChild("Start")
	local e = layer:FindFirstChild("End")
	if not (s and e) then
		return
	end
	local duration = attr(layer, "EffectDuration", 0.5)
	if typeof(duration) == "NumberRange" then
		duration = rng:NextNumber(duration.Min, duration.Max)
	end
	local init = randomRotation(attr(layer, "MaxInitRot", Vector3.zero))
	local spread = attr(layer, "SpreadAngle", Vector2.zero)
	-- tilt about the template origin so the whole trajectory leans, not just the part. The two tilt axes are
	-- perpendicular to the layer's own mesh axis (RotAxis, default Y; X for the 8501563708 band), so a layer aimed
	-- along any direction leans sideways and up/down instead of rolling about itself.
	local along = s.CFrame:VectorToWorldSpace(AXES[attr(layer, "RotAxis", "Y")] or Vector3.yAxis)
	local side = along:Cross(Vector3.zAxis)
	if side.Magnitude < 1e-3 then
		side = along:Cross(Vector3.xAxis)
	end
	side = side.Unit
	local other = side:Cross(along).Unit
	local tilt = CFrame.fromAxisAngle(side, math.rad(rng:NextNumber(-spread.X, spread.X)))
		* CFrame.fromAxisAngle(other, math.rad(rng:NextNumber(-spread.Y, spread.Y)))
	local pivot = CFrame.new(origin.Position)
	local function place(cf)
		return pivot * tilt * pivot:Inverse() * cf * init
	end
	local part = s:Clone()
	local mesh = part:FindFirstChildOfClass("SpecialMesh")
	local endMesh = e:FindFirstChildOfClass("SpecialMesh")
	local decals = {}
	for _, c in ipairs(part:GetChildren()) do
		if c:IsA("Decal") then
			table.insert(decals, c)
		end
	end
	local frames = nil
	local flip = attr(layer, "Flipbook", "")
	if flip ~= "" and #decals > 0 then
		frames = string.split(flip, " ")
	end
	-- SurfaceAppearance flipbook frames (Start part > Folder "SAFrames" > SurfaceAppearance "1".."N")
	local saFolder = part:FindFirstChild("SAFrames")
	local saFrames = nil
	if saFolder then
		saFrames = saFolder:GetChildren()
		table.sort(saFrames, function(a, b)
			return (tonumber(a.Name) or 0) < (tonumber(b.Name) or 0)
		end)
		for _, sa in ipairs(part:GetChildren()) do
			if sa:IsA("SurfaceAppearance") then
				sa.Parent = saFolder -- only the stepped frame is ever on the mesh
			end
		end
		if #saFrames == 0 then
			saFrames = nil
		end
	end
	local L = {
		part = part, mesh = mesh, decals = decals,
		cf0 = place(s.CFrame), cf1 = place(e.CFrame),
		size0 = s.Size, size1 = e.Size,
		scale0 = mesh and mesh.Scale or Vector3.one, scale1 = endMesh and endMesh.Scale or Vector3.one,
		offset0 = mesh and mesh.Offset or Vector3.zero, offset1 = endMesh and endMesh.Offset or Vector3.zero,
		duration = math.max(duration, 0.01), born = clock,
		cfEase = easing(attr(layer, "CFrameEase", nil), "Cubic,Out"),
		-- Part.Size is the shape on a Neon layer (outCubic, [SS]); on a decal layer it is only the footprint, which
		-- eases gentler than the mesh scale ([Ar] bezier(0,0,.58,1))
		sizeEase = easing(attr(layer, "SizeEase", nil), mesh and "Quad,Out" or "Cubic,Out"),
		scaleEase = easing(attr(layer, "ScaleEase", nil), "Cubic,Out"),
		fadeEase = easing(attr(layer, "TransparencyEase", nil), duration <= 0.2 and "Linear,Out" or "Cubic,Out"),
		-- a missing start transparency means 0, fully visible (mesh_first 2)
		keys = parseKeys(attr(layer, "TransparencyKeys", "0:0,1:1")),
		rot0 = attr(layer, "RotSpeedStart", 0), rot1 = attr(layer, "RotSpeedEnd", attr(layer, "RotSpeedStart", 0)),
		rotEase = easing(attr(layer, "RotSpeedEase", nil), "Cubic,Out"),
		axis = AXES[attr(layer, "RotAxis", "Y")] or Vector3.yAxis, angle = 0,
		hold = attr(layer, "Hold", 0), sink = attr(layer, "Sink", 0),
		frames = frames, flipTime = attr(layer, "FlipTime", duration), frame = 0,
		saFrames = saFrames, saFolder = saFolder, saFrame = nil, saLoop = attr(layer, "FlipLoop", false),
		colorKeys = (#decals > 0) and parseColorKeys(attr(layer, "DecalColorKeys", "")) or nil,
	}
	part.CFrame = L.cf0
	local t0 = L.keys[1][2]
	if #decals > 0 then
		for _, d in ipairs(decals) do
			d.Transparency = t0
		end
	else
		part.Transparency = t0
	end
	part.Parent = parent
	table.insert(live, L)
	if not connection then
		connection = RunService.RenderStepped:Connect(step)
	end
end

-- origin: the template root's world CFrame (spread tilts about it).
-- warn once per layer about attributes this runtime does not read (they would silently do nothing)
local KNOWN = {
	MeshLayer = true, EffectDuration = true, EmitDelay = true, Rate = true, EmitDuration = true, CFrameEase = true,
	SizeEase = true, ScaleEase = true, TransparencyKeys = true, TransparencyEase = true, RotSpeedStart = true,
	RotSpeedEnd = true, RotSpeedEase = true, RotAxis = true, MaxInitRot = true, SpreadAngle = true, Hold = true,
	VFXLabQuiet = true,
	Sink = true, Flipbook = true, FlipTime = true, FlipLoop = true, DecalColorKeys = true,
}
local warned = setmetatable({}, { __mode = "k" }) -- keyed by layer instance
local function checkAttributes(layer)
	if warned[layer] or layer:GetAttribute("VFXLabQuiet") then
		return
	end
	warned[layer] = true
	for name in pairs(layer:GetAttributes()) do
		if not KNOWN[name] then
			warn(string.format("[MeshLayers] %s: attribute %s is not read by this runtime", layer:GetFullName(), name))
		end
	end
end

-- VFXLab isolate: workspace.VFXIsolate = "a|b" plays only layers whose full name contains a or b; "!a" excludes
local function allowed(instance)
	local pattern = workspace:GetAttribute("VFXIsolate")
	if not pattern or pattern == "" then
		return true
	end
	local name = instance:GetFullName()
	local any, hit = false, false
	for p in string.gmatch(pattern, "[^|]+") do
		if string.sub(p, 1, 1) == "!" then
			if string.find(name, string.sub(p, 2), 1, true) then
				return false
			end
		else
			any = true
			if string.find(name, p, 1, true) then
				hit = true
			end
		end
	end
	return hit or not any
end
MeshLayers.allowed = allowed
MeshLayers.labDelay = labDelay
MeshLayers.timeScale = timeScale

function MeshLayers.play(layer, parent, origin)
	if not allowed(layer) then
		return
	end
	checkAttributes(layer)
	local function run()
		if not layer.Parent then
			return
		end
		local rate = attr(layer, "Rate", 0)
		local window = attr(layer, "EmitDuration", 0)
		if rate > 0 and window > 0 then
			-- one copy at t = 0 and every 1/rate inside the window (6/s for 0.45 s = 3 copies, not 2)
			local n = math.max(1, math.ceil(rate * window - 1e-6))
			for i = 0, n - 1 do
				labDelay(i / rate, function()
					if layer.Parent then
						spawnOne(layer, parent, origin)
					end
				end)
			end
		else
			spawnOne(layer, parent, origin)
		end
	end
	local delay = attr(layer, "EmitDelay", 0)
	if delay > 0 then
		labDelay(delay, run)
	else
		run()
	end
end

function MeshLayers.lifetime(layer)
	local d = attr(layer, "EffectDuration", 0.5)
	if typeof(d) == "NumberRange" then
		d = d.Max
	end
	local hold = attr(layer, "Hold", 0)
	if hold > 0 then
		hold = hold + 0.6
	end
	return attr(layer, "EmitDelay", 0) + attr(layer, "EmitDuration", 0) + d + hold
end

return MeshLayers
