-- MeshLayers: plays Start/End mesh layers on the Forge mesh model studied in vfx-artist.
-- One RenderStepped loop steps every live layer. Attributes on the layer Model:
--   EffectDuration (number or NumberRange), EmitDelay, Rate + EmitDuration (re-emit copies)
--   CFrameEase / SizeEase / ScaleEase     "Style,Direction" (defaults Cubic,Out / Quad,Out / Cubic,Out)
--   TransparencyKeys "t:v,t:v,..."        e.g. "0:0.7,1:1" or a fade-in "0:1,0.2:0.82,1:1"
--   TransparencyEase                      easing between keys (default Linear,Out if duration <= 0.2, else Cubic,Out)
--   RotSpeedStart / RotSpeedEnd (rad/s), RotSpeedEase, RotAxis ("X","Y","Z", default Y)
--   MaxInitRot (Vector3, degrees)         random initial rotation on each axis, applied to both poses
--   SpreadAngle (Vector2, degrees)        random tilt of the whole layer about the template origin
--   Hold / Sink                           keep the end pose Hold seconds, then sink Sink studs while fading out
--   Flipbook "id id id ..."              decal frames stepped across the life (FlipTime overrides)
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
		keys = { { 0, 0.8 }, { 1, 1 } }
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

local function step(dt)
	local now = os.clock()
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
	local tilt = CFrame.Angles(math.rad(rng:NextNumber(-spread.X, spread.X)), 0, math.rad(rng:NextNumber(-spread.Y, spread.Y)))
	-- tilt about the template origin so the whole trajectory leans, not just the part
	local function place(cf)
		return origin * tilt * origin:ToObjectSpace(cf) * init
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
	local L = {
		part = part, mesh = mesh, decals = decals,
		cf0 = place(s.CFrame), cf1 = place(e.CFrame),
		size0 = s.Size, size1 = e.Size,
		scale0 = mesh and mesh.Scale or Vector3.one, scale1 = endMesh and endMesh.Scale or Vector3.one,
		offset0 = mesh and mesh.Offset or Vector3.zero, offset1 = endMesh and endMesh.Offset or Vector3.zero,
		duration = math.max(duration, 0.01), born = os.clock(),
		cfEase = easing(attr(layer, "CFrameEase", nil), "Cubic,Out"),
		sizeEase = easing(attr(layer, "SizeEase", nil), "Quad,Out"),
		scaleEase = easing(attr(layer, "ScaleEase", nil), "Cubic,Out"),
		fadeEase = easing(attr(layer, "TransparencyEase", nil), duration <= 0.2 and "Linear,Out" or "Cubic,Out"),
		keys = parseKeys(attr(layer, "TransparencyKeys", "0:0.8,1:1")),
		rot0 = attr(layer, "RotSpeedStart", 0), rot1 = attr(layer, "RotSpeedEnd", attr(layer, "RotSpeedStart", 0)),
		rotEase = easing(attr(layer, "RotSpeedEase", nil), "Cubic,Out"),
		axis = AXES[attr(layer, "RotAxis", "Y")] or Vector3.yAxis, angle = 0,
		hold = attr(layer, "Hold", 0), sink = attr(layer, "Sink", 0),
		frames = frames, flipTime = attr(layer, "FlipTime", duration), frame = 0,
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
function MeshLayers.play(layer, parent, origin)
	local function run()
		if not layer.Parent then
			return
		end
		local rate = attr(layer, "Rate", 0)
		local window = attr(layer, "EmitDuration", 0)
		if rate > 0 and window > 0 then
			local n = math.max(1, math.floor(rate * window))
			for i = 0, n - 1 do
				task.delay(i / rate, function()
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
		task.delay(delay, run)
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
