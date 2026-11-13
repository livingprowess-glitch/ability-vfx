"""Mesh flipbook examples: the user's reference water meshes, each wearing its 16-frame flipbook as SurfaceAppearances
(AlphaMode Transparency cuts the frame's empty alpha out of the mesh), stepped by runtime/MeshLayers.lua."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(os.path.dirname(HERE))
SK = "C:/Users/osaya/.claude/skills/ability-vfx/runtime/"
frames = json.load(open(os.path.join(HERE, "frames.json")))
ml = open(SK + "MeshLayers.lua", encoding="utf-8").read().rstrip("\n")
emit = open(SK + "Emit.lua", encoding="utf-8").read().rstrip("\n")
water = ",".join(frames["water"])

module = r'''-- Mesh flipbook examples (press F): three of the user's reference water meshes side by side, each re-emitted the
-- way the Water kit does it (random Y, spin, 16 frames over a 0.55 s life), 2.5 s long.
local Emit = require(script.Parent.Emit)
local T = script.Parent.Templates
local Examples = {}
local STATIONS = { { "Cone", -16 }, { "Twist", 0 }, { "Sheet", 16 } }
function Examples.Play(character)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	local l = root.CFrame.LookVector
	local look = Vector3.new(l.X, 0, l.Z).Unit
	local frame = CFrame.lookAt(root.Position, root.Position + look)
	for _, s in ipairs(STATIONS) do
		local at = frame * CFrame.new(s[2], 0, -18)
		for i = 0, 9 do
			task.delay(i * 0.25, function()
				local b = T[s[1]]:Clone()
				b:PivotTo(at)
				b.Parent = Emit.Debris
				Emit.all(b)
				Emit.destroyAfter(b, 1.5)
			end)
		end
	end
end
return Examples
'''

build = r'''local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")
local AssetService = game:GetService("AssetService")
local MESHLAYERS_SOURCE = [==[
''' + ml + r'''
]==]
local EMIT_SOURCE = [==[
''' + emit + r'''
]==]
local MODULE_SOURCE = [==[
''' + module + r'''
]==]
local TEST_SOURCE = [==[
local UIS = game:GetService("UserInputService")
local Ex = require(game:GetService("ReplicatedStorage"):WaitForChild("FlipbookExamples"):WaitForChild("Examples"))
print("[Flipbook examples] press F")
UIS.InputBegan:Connect(function(input, processed)
	if processed or input.KeyCode ~= Enum.KeyCode.F then return end
	local c = game:GetService("Players").LocalPlayer.Character
	if c then Ex.Play(c) end
end)
]==]
local WATER = string.split("''' + water + r'''", ",")

local old = ReplicatedStorage:FindFirstChild("FlipbookExamples") if old then old:Destroy() end
local oldT = StarterPlayer.StarterPlayerScripts:FindFirstChild("FlipbookExamplesTest") if oldT then oldT:Destroy() end
local root = Instance.new("Folder") root.Name = "FlipbookExamples"
for name, src in pairs({ MeshLayers = MESHLAYERS_SOURCE, Emit = EMIT_SOURCE, Examples = MODULE_SOURCE }) do
	local ms = Instance.new("ModuleScript") ms.Name = name ms.Source = src ms.Parent = root
end
local T = Instance.new("Folder") T.Name = "Templates" T.Parent = root

-- one glowing flipbook mesh layer (the [MF]/[W] DecalMesh way): invisible Part + SpecialMesh (FileMesh) + ONE decal
-- face carrying the frame. The decal's empty alpha is see-through (the shape is cut out of the mesh) and its Color3
-- takes HDR values (SurfaceAppearance.Color clamps at 1, tested 2026-11-13), so the mesh glows like the other VFX.
-- Flipbook = the 16 frame ids stepped across the life; DecalColorKeys = HDR hot -> cool ramp (never one flat colour).
local function flipLayer(name, meshId, ramp, s)
	local base = AssetService:CreateMeshPartAsync("rbxassetid://" .. meshId)
	local native = base.MeshSize
	local m = Instance.new("Model") m.Name = name
	local rootPart = Instance.new("Part") rootPart.Name = "Root" rootPart.Anchored = true rootPart.CanCollide = false
	rootPart.CanQuery = false rootPart.CanTouch = false rootPart.Transparency = 1 rootPart.Size = Vector3.one * 0.2
	rootPart.Parent = m m.PrimaryPart = rootPart
	local layer = Instance.new("Model") layer.Name = name .. "Layer"
	for _, which in ipairs({ "Start", "End" }) do
		local p = Instance.new("Part")
		p.Name = which
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Transparency = 1
		local sc = which == "Start" and s.scale0 or s.scale1
		p.Size = Vector3.new(native.X * sc.X, native.Y * sc.Y, native.Z * sc.Z)
		p.CFrame = which == "Start" and s.cf0 or s.cf1
		local sm = Instance.new("SpecialMesh") sm.MeshType = Enum.MeshType.FileMesh
		sm.MeshId = "rbxassetid://" .. meshId sm.Scale = sc sm.Parent = p
		local d = Instance.new("Decal") d.Face = Enum.NormalId.Top d.Texture = "rbxassetid://" .. WATER[1]
		d.Transparency = 1 d.Parent = p
		p.Parent = layer
	end
	layer:SetAttribute("MeshLayer", true)
	layer:SetAttribute("EffectDuration", NumberRange.new(0.5, 0.6)) -- [W] ater: 0.5-0.6 s
	layer:SetAttribute("TransparencyKeys", "0:1,0.12:0,1:0.97") -- [W] ater: 1 -> 0 -> 0.97
	layer:SetAttribute("MaxInitRot", Vector3.new(0, 360, 0)) -- [W] ater: RotY random
	layer:SetAttribute("RotSpeedStart", 5) -- [W] ater: up to 287 deg/s = 5 rad/s
	layer:SetAttribute("RotSpeedEnd", 1.5)
	layer:SetAttribute("Flipbook", table.concat(WATER, " "))
	layer:SetAttribute("DecalColorKeys", ramp)
	layer.Parent = m
	m.Parent = T
	return native
end
local out = {}
-- [W] VFX1 ater2: cone 117825344749393, #2C76FF, XZ scale 0.15-0.23 -> 0.3-0.65 (here 0.2 -> 0.5; Y kept proportional)
local n1 = flipLayer("Cone", 117825344749393, "0:2,4,10;0.3:0.35,0.47,10;1:0.17,0.46,1", { scale0 = Vector3.new(0.2, 0.2, 0.2),
	scale1 = Vector3.new(0.5, 0.5, 0.5), cf0 = CFrame.new(0, 1, 0), cf1 = CFrame.new(0, 3, 0) })
-- [W] VFX1 ater3: twist 128408217404396, #2A6AC4, same scale band
local n2 = flipLayer("Twist", 128408217404396, "0:1.5,3,8;0.35:0.33,0.42,7;1:0.16,0.42,0.77", { scale0 = Vector3.new(0.15, 0.15, 0.15),
	scale1 = Vector3.new(0.35, 0.35, 0.35), cf0 = CFrame.new(0, 4, 0), cf1 = CFrame.new(0, 7, 0) })
-- [W] VFX2 ater: mesh 119075613348711, #2C76FF
local n3 = flipLayer("Sheet", 119075613348711, "0:2,4,10;0.3:0.35,0.47,10;1:0.17,0.46,1", { scale0 = Vector3.new(0.2, 0.2, 0.2),
	scale1 = Vector3.new(0.5, 0.5, 0.5), cf0 = CFrame.new(0, 1, 0), cf1 = CFrame.new(0, 3, 0) })
root.Parent = ReplicatedStorage
local test = Instance.new("LocalScript") test.Name = "FlipbookExamplesTest" test.Source = TEST_SOURCE
test.Parent = StarterPlayer.StarterPlayerScripts
return string.format("[Flipbook examples] built: cone native %s, twist native %s, sheet native %s. Play, press F.",
	tostring(n1), tostring(n2), tostring(n3))
'''
open(os.path.join(W, "flipbook_examples_build.lua"), "w", encoding="utf-8", newline="\n").write(build)
print("ok")
