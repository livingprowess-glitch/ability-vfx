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

-- camera presets around the character's CURRENT pose (frozen when set, so the shot does not drift)
local function preset(name, dist, focus)
	local r = root()
	if not r then
		return "no character"
	end
	local base = r.CFrame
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
function handlers.playStudy(path, runtimePath)
	local src = resolve(path)
	local MeshLayers = require(resolve(runtimePath or "ReplicatedStorage.VFXLabRuntime.MeshLayers"))
	local debris = workspace:FindFirstChild("VFXDebris") or Instance.new("Folder")
	debris.Name = "VFXDebris"
	debris.Parent = workspace
	local copy = src:Clone()
	copy.Parent = debris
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
				d:SetAttribute("RotSpeedStart", d:GetAttribute("Part_RotSpeed_Start"))
				d:SetAttribute("RotSpeedEnd", d:GetAttribute("Part_RotSpeed_End") or d:GetAttribute("Part_RotSpeed_Start"))
			end
			d:SetAttribute("VFXLabQuiet", true)
			MeshLayers.play(d, debris, d:GetPivot())
		end
	end
	task.delay(6, function()
		copy:Destroy()
	end)
	return "played " .. path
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
