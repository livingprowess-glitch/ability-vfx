-- VFXLab harness (LocalScript, installed into StarterPlayerScripts by `lab.py install`).
-- Driven from outside through a client-side BindableFunction: ReplicatedStorage.VFXLabCall:Invoke(cmd, ...).
-- It owns the camera (a scripted camera locked every frame, so tools that reset the camera type cannot move it),
-- flashes a magenta sync marker on every fire, and sets the lab attributes the runtimes read:
--   workspace.VFXTimeScale (slow motion), workspace.VFXIsolate (only emit layers whose full name matches).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local call = Instance.new("BindableFunction")
call.Name = "VFXLabCall"
call.Parent = ReplicatedStorage

-- sync markers: two magenta squares, bottom-left and top-right (below the top bar) of the viewport, shown for
-- ~15 frames when an effect fires. The first frame showing them is t = 0; their bounding box locates the viewport.
local gui = Instance.new("ScreenGui")
gui.Name = "VFXLab"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 10000
gui.Parent = player:WaitForChild("PlayerGui")
local marks = {}
for _, pos in ipairs({ UDim2.new(0, 8, 1, -40), UDim2.new(1, -40, 0, 60) }) do
	local mark = Instance.new("Frame")
	mark.Size = UDim2.fromOffset(32, 32)
	mark.Position = pos
	mark.BackgroundColor3 = Color3.fromRGB(255, 0, 255)
	mark.BorderSizePixel = 0
	mark.Visible = false
	mark.Parent = gui
	table.insert(marks, mark)
end
local function flash()
	for _, m in ipairs(marks) do
		m.Visible = true
	end
	task.delay(0.25, function()
		for _, m in ipairs(marks) do
			m.Visible = false
		end
	end)
end

local camCF = nil
RunService:BindToRenderStep("VFXLabCamera", Enum.RenderPriority.Camera.Value, function()
	if camCF then
		local cam = workspace.CurrentCamera
		cam.CameraType = Enum.CameraType.Scriptable
		cam.CFrame = camCF
	end
end)

local function root()
	local c = player.Character
	return c and c:FindFirstChild("HumanoidRootPart")
end

local function resolve(path)
	local x = game
	for part in string.gmatch(path, "[^%.]+") do
		x = x:FindFirstChild(part) or x:WaitForChild(part, 5)
		if not x then
			error("VFXLab: no " .. path)
		end
	end
	return x
end

-- the anchor: what camera presets frame and what `info` measures depth to. The character by default; a study
-- effect (any instance path) for reference recordings, so references and builds are framed the same way.
local anchorCF = nil
-- where the particles of a subtree spawn: Forge plays mesh templates at the emit point, so this is the effect's
-- real centre even when its mesh templates are stored somewhere else (the Part-rooted study kits)
local function emitterCentre(inst)
	local sum, n = Vector3.zero, 0
	for _, d in ipairs(inst:GetDescendants()) do
		if d:IsA("ParticleEmitter") then
			local p = d.Parent
			if p:IsA("Attachment") then
				sum += p.WorldPosition
				n += 1
			elseif p:IsA("BasePart") then
				sum += p.Position
				n += 1
			end
		end
	end
	return n > 0 and sum / n or nil
end
local function centreOf(inst)
	local ec = emitterCentre(inst)
	if ec then
		return CFrame.new(ec)
	end
	if inst:IsA("PVInstance") and not inst:IsA("Folder") then
		local ok, p = pcall(function()
			return inst:GetPivot()
		end)
		if ok then
			-- a Part/Model pivot can sit far from the visible effect: prefer the centre of its parts and attachments
			local sum, n = Vector3.zero, 0
			for _, d in ipairs(inst:GetDescendants()) do
				if d:IsA("BasePart") then
					sum += d.Position
					n += 1
				elseif d:IsA("Attachment") then
					sum += d.WorldPosition
					n += 1
				end
			end
			return n > 0 and CFrame.new(sum / n) * p.Rotation or p
		end
	end
	local sum, n = Vector3.zero, 0
	for _, d in ipairs(inst:GetDescendants()) do
		if d:IsA("BasePart") then
			sum += d.Position
			n += 1
		elseif d:IsA("Attachment") then
			sum += d.WorldPosition
			n += 1
		end
	end
	return CFrame.new(n > 0 and sum / n or Vector3.zero)
end
local function anchor()
	if anchorCF then
		return anchorCF
	end
	local r = root()
	return r and r.CFrame
end

-- camera presets around the anchor's CURRENT pose (frozen when set, so the shot does not drift)
local function preset(name, dist, focus)
	local base = anchor()
	if not base then
		return "no character"
	end
	if math.abs(base.LookVector.Y) > 0.95 then
		base = CFrame.new(base.Position)
	end
	if anchorCF then
		focus = focus or 0 -- an effect anchor is the effect's centre already
	end
	local look = Vector3.new(base.LookVector.X, 0, base.LookVector.Z).Unit
	local right = look:Cross(Vector3.yAxis)
	local center = base.Position + look * (focus or 6) + Vector3.new(0, 1.5, 0)
	dist = dist or 18
	local eye
	if name == "behind" then -- the player's view: over the shoulder, behind and above
		eye = base.Position - look * dist * 0.75 + right * 2.5 + Vector3.new(0, dist * 0.32, 0)
	elseif name == "side" then
		eye = center + right * dist + Vector3.new(0, dist * 0.2, 0)
	elseif name == "front" then
		eye = center + look * dist + Vector3.new(0, dist * 0.2, 0)
	elseif name == "top" then
		eye = center + Vector3.new(0, dist * 1.4, 0) - look * 0.01
	elseif name == "wide" then
		eye = base.Position - look * dist * 1.5 + right * dist * 0.6 + Vector3.new(0, dist * 0.6, 0)
	else
		return "unknown preset " .. tostring(name)
	end
	camCF = CFrame.lookAt(eye, center)
	return "camera " .. name
end

local handlers = {}
function handlers.camera(name, dist, focus)
	if name == "off" then
		camCF = nil
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
		return "camera off"
	end
	return preset(name, dist, focus)
end
local homeCF = nil
function handlers.anchor(path)
	local r = root()
	if path == nil or path == "" then
		anchorCF = nil
		if homeCF and r then
			r.CFrame = homeCF
			r.Anchored = false
		end
		homeCF = nil
		return "anchor character"
	end
	anchorCF = centreOf(resolve(path))
	-- streaming only loads parts near the character: park the character beside the reference, out of shot
	-- (60 studs off, below the floor line of every preset), until the anchor is reset
	if r then
		homeCF = homeCF or r.CFrame
		r.Anchored = true
		r.CFrame = CFrame.new(anchorCF.Position + Vector3.new(0, -40, 60))
		pcall(function()
			player:RequestStreamAroundAsync(anchorCF.Position, 5)
		end)
	end
	return "anchor " .. path
end
-- what the recorder needs to turn pixels into studs: field of view, viewport size, camera and anchor positions
function handlers.info()
	local cam = workspace.CurrentCamera
	local a = anchor()
	local r = root()
	local function v(x)
		return x and { x.X, x.Y, x.Z } or nil
	end
	return game:GetService("HttpService"):JSONEncode({
		fov = cam.FieldOfView,
		vw = cam.ViewportSize.X,
		vh = cam.ViewportSize.Y,
		cam = v(cam.CFrame.Position),
		anchor = v(a and a.Position),
		character = v(r and r.Position),
		characterHeight = (player.Character and player.Character:GetExtentsSize().Y) or 5,
	})
end
-- texture audition: one emitter per (texture, size) in a row in front of the character, each emitting a few
-- particles with the given look, so a texture is seen moving at the size it will be used before it is chosen.
-- spec = JSON { ids = {..}, sizes = {..}, life = s, count = n, color = "#hex", le = 0, brightness = 1,
--               layout = "None"|"Grid4"|"Grid8", fps = n, like = "path to an emitter to copy" }
function handlers.audition(json)
	local spec = game:GetService("HttpService"):JSONDecode(json)
	local r = root()
	if not r then
		return "no character"
	end
	local debris = workspace:FindFirstChild("VFXDebris") or Instance.new("Folder")
	debris.Name = "VFXDebris"
	debris.Parent = workspace
	local look = Vector3.new(r.CFrame.LookVector.X, 0, r.CFrame.LookVector.Z).Unit
	local right = look:Cross(Vector3.yAxis)
	local like = spec.like and spec.like ~= "" and resolve(spec.like) or nil
	local nIds, nSizes = #spec.ids, #spec.sizes
	local maxSize = 0
	for _, s in ipairs(spec.sizes) do
		maxSize = math.max(maxSize, s)
	end
	local gap = maxSize * 1.3
	local holder = Instance.new("Folder")
	holder.Name = "Audition"
	holder.Parent = debris
	flash()
	for i, id in ipairs(spec.ids) do
		for j, size in ipairs(spec.sizes) do
			local p = Instance.new("Part")
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.Transparency, p.Size = 1, Vector3.one * 0.2
			local x = (j - (nSizes + 1) / 2) * gap
			local y = (i - (nIds + 1) / 2) * -gap
			p.CFrame = CFrame.new(r.Position + look * (maxSize * 2) + right * x + Vector3.new(0, maxSize * 0.8 + y, 0))
			p.Parent = holder
			local e
			if like then
				e = like:Clone()
				local ks = {}
				local peak = 0
				for _, k in ipairs(e.Size.Keypoints) do
					peak = math.max(peak, k.Value)
				end
				for _, k in ipairs(e.Size.Keypoints) do
					table.insert(ks, NumberSequenceKeypoint.new(k.Time, peak > 0 and k.Value / peak * size or size, k.Envelope))
				end
				e.Size = NumberSequence.new(ks)
			else
				e = Instance.new("ParticleEmitter")
				e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.6), NumberSequenceKeypoint.new(1, size) })
				e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.6, 0.2),
					NumberSequenceKeypoint.new(1, 1) })
				e.Lifetime = NumberRange.new(spec.life or 0.6)
				e.Speed = NumberRange.new(0)
				e.Rotation = NumberRange.new(0, 360)
				e.RotSpeed = NumberRange.new(-60, 60)
				e.LightEmission = spec.le or 0
				e.LightInfluence = 0
				e.Brightness = spec.brightness or 1
				if spec.color then
					local h = spec.color
					e.Color = ColorSequence.new(Color3.fromRGB(tonumber(h:sub(2, 3), 16), tonumber(h:sub(4, 5), 16),
						tonumber(h:sub(6, 7), 16)))
				end
				if spec.layout and spec.layout ~= "None" then
					e.FlipbookLayout = Enum.ParticleFlipbookLayout[spec.layout]
					e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
				end
			end
			e.Texture = "rbxassetid://" .. tostring(id)
			e.Enabled = false
			e.Parent = p
			task.delay((j - 1) * 0.02, function()
				e:Emit(spec.count or 2)
			end)
		end
	end
	task.delay(6, function()
		holder:Destroy()
	end)
	return "auditioning " .. nIds .. " textures x " .. nSizes .. " sizes"
end
function handlers.lookat(eye, target) -- explicit camera: two Vector3s
	camCF = CFrame.lookAt(eye, target)
	return "camera lookat"
end
function handlers.slowmo(factor)
	workspace:SetAttribute("VFXTimeScale", factor ~= 1 and factor or nil)
	return "timescale " .. tostring(factor)
end
function handlers.isolate(pattern)
	workspace:SetAttribute("VFXIsolate", (pattern ~= nil and pattern ~= "") and pattern or nil)
	return "isolate " .. tostring(pattern)
end
function handlers.clear()
	local d = workspace:FindFirstChild("VFXDebris")
	if d then
		d:ClearAllChildren()
	end
	return "cleared"
end
function handlers.face(yawDegrees) -- turn the character to a fixed world yaw so shots repeat exactly
	local r = root()
	if r then
		r.CFrame = CFrame.new(r.Position) * CFrame.Angles(0, math.rad(yawDegrees), 0)
	end
	return "faced"
end
function handlers.fire(modulePath, fnName)
	local m = require(resolve(modulePath))
	flash()
	task.spawn(m[fnName or "Play"], player.Character)
	return "fired " .. modulePath
end
-- play any authored effect subtree (e.g. a study effect) once, in place: emitters by EmitCount/EmitDelay and
-- Start/End mesh models through MeshLayers with Forge attribute names translated.
-- taste variants: one controlled change to an authored effect, so an A/B pick says which way the viewer's taste
-- leans on one dimension. spec (JSON): scale, speed, bright, sat (factors, 1 = authored), and booleans
-- noDark (drop dark layers), noMeshes, noResidue (drop long, unlit smoke), restraint (drop the weaker half of the
-- particle layers). Returns how many instances the change touched (0 = the variant equals the original).
local function colourValue(cs)
	local v = 0
	for _, k in ipairs(cs.Keypoints) do
		v = math.max(v, k.Value.R, k.Value.G, k.Value.B)
	end
	return v
end
local function peakSize(e)
	local p = 0
	for _, k in ipairs(e.Size.Keypoints) do
		p = math.max(p, k.Value)
	end
	return p
end
local function isMeshLayer(d)
	return d:IsA("Model") and d:FindFirstChild("Start") and d:FindFirstChild("End")
end
local function applyVariant(copy, spec)
	local touched = 0
	local k = spec.scale or 1
	local s = spec.speed or 1
	local b = spec.bright or 1
	local sat = spec.sat or 1
	local emitters, meshes = {}, {}
	for _, d in ipairs(copy:GetDescendants()) do
		if d:IsA("ParticleEmitter") then
			table.insert(emitters, d)
		elseif isMeshLayer(d) then
			table.insert(meshes, d)
		end
	end
	local function drop(inst)
		inst:Destroy()
		touched += 1
	end
	if spec.noMeshes then
		for _, m in ipairs(meshes) do
			drop(m)
		end
		meshes = {}
	end
	local kept = {}
	for _, e in ipairs(emitters) do
		local dark = e.Brightness <= 0.05 or colourValue(e.Color) < 0.22 or e.LightEmission < -0.5
		local life = e.Lifetime.Max
		local residue = life > 0.8 and e.LightEmission < 0.5 and not dark
		if (spec.noDark and dark) or (spec.noResidue and residue) then
			drop(e)
		else
			table.insert(kept, e)
		end
	end
	if spec.restraint then
		-- weaker half: smallest (count x peak size x opacity) contribution
		table.sort(kept, function(a, c)
			local function score(e)
				local op = 1 - (e.Transparency.Keypoints[1].Value + e.Transparency.Keypoints[#e.Transparency.Keypoints].Value) / 2
				return (e:GetAttribute("EmitCount") or 1) * peakSize(e) * math.max(op, 0.05)
			end
			return score(a) < score(c)
		end)
		local n = math.floor(#kept / 2)
		for i = 1, n do
			drop(kept[i])
		end
		local rest = {}
		for i = n + 1, #kept do
			table.insert(rest, kept[i])
		end
		kept = rest
	end
	for _, e in ipairs(kept) do
		if k ~= 1 then
			local ks = {}
			for _, p in ipairs(e.Size.Keypoints) do
				table.insert(ks, NumberSequenceKeypoint.new(p.Time, p.Value * k, p.Envelope * k))
			end
			e.Size = NumberSequence.new(ks)
			e.Speed = NumberRange.new(e.Speed.Min * k, e.Speed.Max * k)
			e.Acceleration *= k
			if e.Parent:IsA("Attachment") then
				e.Parent.Position *= k
			end
			touched += 1
		end
		if s ~= 1 then
			e.TimeScale = e.TimeScale * s
			e:SetAttribute("EmitDelay", (e:GetAttribute("EmitDelay") or 0) / s)
			touched += 1
		end
		if b ~= 1 then
			e.Brightness = e.Brightness * b
			touched += 1
		end
		if sat ~= 1 then
			local ks = {}
			for _, p in ipairs(e.Color.Keypoints) do
				local c = p.Value
				local l = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
				local function f(x)
					return math.clamp(l + (x - l) * sat, 0, 1)
				end
				table.insert(ks, ColorSequenceKeypoint.new(p.Time, Color3.new(f(c.R), f(c.G), f(c.B))))
			end
			e.Color = ColorSequence.new(ks)
			touched += 1
		end
	end
	for _, m in ipairs(meshes) do
		local pivot = m:GetPivot()
		if k ~= 1 then
			for _, part in ipairs({ m.Start, m.End }) do
				local rel = pivot:ToObjectSpace(part.CFrame)
				part.Size *= k
				part.CFrame = pivot * (rel - rel.Position + rel.Position * k)
				local sm = part:FindFirstChildOfClass("SpecialMesh")
				if sm then
					sm.Scale *= k
				end
			end
			touched += 1
		end
		if s ~= 1 then
			local dur = m:GetAttribute("EffectDuration")
			if typeof(dur) == "NumberRange" then
				m:SetAttribute("EffectDuration", NumberRange.new(dur.Min / s, dur.Max / s))
			elseif type(dur) == "number" then
				m:SetAttribute("EffectDuration", dur / s)
			else
				m:SetAttribute("EffectDuration", 0.5 / s)
			end
			m:SetAttribute("EmitDelay", (m:GetAttribute("EmitDelay") or 0) / s)
			touched += 1
		end
		if b ~= 1 or sat ~= 1 then
			for _, dec in ipairs(m:GetDescendants()) do
				if dec:IsA("Decal") then
					local c = dec.Color3
					local l = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
					local function f(x)
						return math.max(0, (l + (x - l) * sat) * b)
					end
					dec.Color3 = Color3.new(f(c.R), f(c.G), f(c.B))
					touched += 1
				end
			end
		end
	end
	return touched
end

function handlers.playStudy(path, runtimePath, variantJson)
	local src = resolve(path)
	local MeshLayers = require(resolve((runtimePath ~= nil and runtimePath ~= "") and runtimePath
		or "ReplicatedStorage.VFXLabRuntime.MeshLayers"))
	local debris = workspace:FindFirstChild("VFXDebris") or Instance.new("Folder")
	debris.Name = "VFXDebris"
	debris.Parent = workspace
	local copy = src:Clone()
	copy.Parent = debris
	local centre = emitterCentre(copy)
	local touched = nil
	if variantJson and variantJson ~= "" then
		touched = applyVariant(copy, game:GetService("HttpService"):JSONDecode(variantJson))
	end
	flash()
	for _, d in ipairs(copy:GetDescendants()) do
		if d:IsA("ParticleEmitter") then
			local n = d:GetAttribute("EmitCount") or 1
			local delay = d:GetAttribute("EmitDelay") or 0
			task.delay(delay, function()
				if d.Parent then
					d:Emit(math.max(1, math.floor(n)))
				end
			end)
		elseif d:IsA("Model") and d:FindFirstChild("Start") and d:FindFirstChild("End") then
			local t0 = d:GetAttribute("Part_Transparency_Start") or d:GetAttribute("Decal_Transparency_Start") or 0
			local t1 = d:GetAttribute("Part_Transparency_End") or d:GetAttribute("Decal_Transparency_End") or 1
			d:SetAttribute("TransparencyKeys", string.format("0:%g,1:%g", t0, t1))
			if d:GetAttribute("Part_RotSpeed_Start") then
				local function num(v)
					if typeof(v) == "NumberRange" then
						return v.Min + math.random() * (v.Max - v.Min)
					end
					return v
				end
				-- Forge spins in degrees per second, MeshLayers in radians per second
				local r0 = num(d:GetAttribute("Part_RotSpeed_Start"))
				local r1 = num(d:GetAttribute("Part_RotSpeed_End")) or r0
				d:SetAttribute("RotSpeedStart", math.rad(r0))
				d:SetAttribute("RotSpeedEnd", math.rad(r1))
			end
			d:SetAttribute("VFXLabQuiet", true)
			-- a template stored away from its particles plays where the particles spawn (Forge plays templates at
			-- the emit point)
			if centre and (d:GetPivot().Position - centre).Magnitude > 15 then
				d:PivotTo(CFrame.new(centre) * d:GetPivot().Rotation)
			end
			MeshLayers.play(d, debris, d:GetPivot())
		end
	end
	task.delay(6, function()
		copy:Destroy()
	end)
	return "played " .. path .. (touched and (" touched=" .. touched) or "")
end

call.OnInvoke = function(cmd, ...)
	local h = handlers[cmd]
	if not h then
		return "unknown command " .. tostring(cmd)
	end
	local ok, res = pcall(h, ...)
	return ok and res or ("error: " .. tostring(res))
end
print("[VFXLab] ready")
