#!/usr/bin/env python
"""Rebuild a study effect from its dump (tools/study/dump.luau JSON) inside whatever place is open, so the user's
references can be recorded, measured and matched in any place (they live in another place's Workspace.study).

  restore.py DUMP.json [--at X,Z] [--studio ID]   -> Workspace.study_ref.<name>, every dumped property + attribute

What it restores: ParticleEmitter, Beam, Trail, MeshPart (via AssetService), Part, SpecialMesh, Decal, Attachment,
PointLight, Highlight, SurfaceAppearance, Model, Folder; attributes (Forge EmitCount/EmitDelay/Start-End keys).
Emitters are left disabled (the lab plays them by EmitCount/EmitDelay); scripts are not restored.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import studio  # noqa: E402

LUA = r'''
local HttpService = game:GetService("HttpService")
local AssetService = game:GetService("AssetService")
local data = HttpService:JSONDecode(_G.__restoreBuf)
_G.__restoreBuf = nil
local TARGET = __TARGET__ -- world position the effect is moved to (x, floor, z)

local holder = workspace:FindFirstChild("study_ref")
if not holder then
	holder = Instance.new("Folder")
	holder.Name = "study_ref"
	holder.Parent = workspace
end
local old = holder:FindFirstChild(data.name)
if old then old:Destroy() end

local function cf(v)
	return CFrame.new(v.pos[1], v.pos[2], v.pos[3]) * CFrame.fromOrientation(math.rad(v.rot[1]), math.rad(v.rot[2]), math.rad(v.rot[3]))
end
local function color(s)
	return Color3.fromRGB(tonumber(s:sub(2, 3), 16), tonumber(s:sub(4, 5), 16), tonumber(s:sub(6, 7), 16))
end
local RANGE = { Lifetime = true, Speed = true, Rotation = true, RotSpeed = true, FlipbookFramerate = true }
local function conv(name, v, className)
	local t = type(v)
	if t == "string" then
		if v:match("^#%x%x%x%x%x%x$") then return color(v) end
		if v == "inf" or v == "-inf" or v == "nan" then return nil end
		return v
	elseif t ~= "table" then
		return v
	end
	if v.pos then return cf(v) end
	if v[1] == "HDR" then return Color3.new(v[2], v[3], v[4]) end
	if type(v[1]) == "table" then
		if type(v[1][2]) == "string" then
			local k = {}
			for _, p in ipairs(v) do table.insert(k, ColorSequenceKeypoint.new(p[1], color(p[2]))) end
			return ColorSequence.new(k)
		end
		local k = {}
		for _, p in ipairs(v) do table.insert(k, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0)) end
		return NumberSequence.new(k)
	end
	if #v == 2 then
		if (RANGE[name] and className == "ParticleEmitter") or className == "attr" then
			return NumberRange.new(math.min(v[1], v[2]), math.max(v[1], v[2]))
		end
		return Vector2.new(v[1], v[2])
	end
	if #v == 3 then return Vector3.new(v[1], v[2], v[3]) end
	return nil
end

-- the root: Part/Model roots keep their children's CFrames relative to the root pivot; Folder roots stored world
-- CFrames, which are shifted so their centre lands on TARGET
local rootIsPart = data.class == "Part" or data.class == "Model"
local root
if data.class == "Part" then
	root = Instance.new("Part")
	root.Anchored, root.CanCollide, root.CanQuery, root.CanTouch = true, false, false, false
	root.Transparency, root.Size = 1, Vector3.one
	root.CFrame = CFrame.new(TARGET)
else
	root = Instance.new(data.class == "Model" and "Model" or "Folder")
end
root.Name = data.name
local shift = Vector3.zero
if not rootIsPart then
	local sum, n = Vector3.zero, 0
	for _, it in ipairs(data.items) do
		if (it.class == "Part" or it.class == "MeshPart") and it.p.CFrame then
			sum += Vector3.new(it.p.CFrame.pos[1], it.p.CFrame.pos[2], it.p.CFrame.pos[3])
			n += 1
		end
	end
	local c = n > 0 and sum / n or Vector3.zero
	shift = TARGET - c
end
local function place(v)
	local c = cf(v)
	if rootIsPart then return CFrame.new(TARGET) * c end
	return c + shift
end

local byPath = { [data.name] = root }
local pending, made, skipped = {}, 0, 0
local meshCache = {}
for _, it in ipairs(data.items) do
	if it.class ~= "LocalScript" and it.class ~= "Script" and it.class ~= "ModuleScript" then
		local seg = string.split(it.path, ".")
		local parent, name
		for i = #seg - 1, 1, -1 do
			local pre = table.concat(seg, ".", 1, i)
			if byPath[pre] then
				parent, name = byPath[pre], table.concat(seg, ".", i + 1)
				break
			end
		end
		if not parent then
			parent, name = root, table.concat(seg, ".", 2)
		end
		local inst
		if it.class == "MeshPart" then
			local id = it.p.MeshId
			local ok, mp = pcall(function()
				if not meshCache[id] then meshCache[id] = AssetService:CreateMeshPartAsync(id) end
				return meshCache[id]:Clone()
			end)
			inst = ok and mp or Instance.new("Part")
		else
			local ok, x = pcall(Instance.new, it.class)
			inst = ok and x or Instance.new("Folder")
		end
		inst.Name = name
		for k, v in pairs(it.p) do
			if k ~= "MeshId" and k ~= "MeshSize" and k ~= "Attachment0" and k ~= "Attachment1" then
				local val
				if k == "CFrame" and inst:IsA("BasePart") then
					val = place(v)
				else
					val = conv(k, v, it.class)
				end
				if val ~= nil then
					local ok = pcall(function() inst[k] = val end)
					if not ok then skipped += 1 end
				end
			elseif k == "Attachment0" or k == "Attachment1" then
				table.insert(pending, { inst, k, (v:gsub("^Workspace%.study%.", "")) })
			end
		end
		if it.a then
			for k, v in pairs(it.a) do
				local val = conv(k, v, "attr")
				if val ~= nil then pcall(function() inst:SetAttribute(k, val) end) end
			end
		end
		if inst:IsA("BasePart") then
			inst.Anchored, inst.CanCollide, inst.CanQuery, inst.CanTouch = true, false, false, false
		end
		if inst:IsA("ParticleEmitter") then
			inst:SetAttribute("WasEnabled", inst.Enabled)
			inst.Enabled = false
		end
		inst.Parent = parent
		byPath[it.path] = inst
		made += 1
	end
end
for _, p in ipairs(pending) do
	local target = byPath[p[3]]
	if target then pcall(function() p[1][p[2]] = target end) end
end
-- emitters whose real parent was a class the dump did not capture (a union, a wedge, a rig part) sit under a
-- Model or Folder, where they cannot render: give each a stand-in part at the centre of its nearest model's parts
local standins = 0
for _, d in ipairs(root:GetDescendants()) do
	if (d:IsA("ParticleEmitter") or d:IsA("Attachment")) and not (d.Parent:IsA("BasePart") or d.Parent:IsA("Attachment")) then
		local host = d.Parent
		local sum, n = Vector3.zero, 0
		local scope = host
		while scope and scope ~= holder and n == 0 do
			for _, q in ipairs(scope:GetDescendants()) do
				if q:IsA("BasePart") then sum += q.Position; n += 1 end
			end
			scope = scope.Parent
		end
		local p = Instance.new("Part")
		p.Name = d.Name .. "_host"
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.Transparency, p.Size = 1, Vector3.one * 0.5
		p.CFrame = CFrame.new(n > 0 and sum / n or TARGET)
		p.Parent = host
		d.Parent = p
		standins += 1
	end
end
-- Part roots: attachment offsets can put the particles under the floor; lift the root so the particles' centre
-- sits at character-root height (attachments follow the root; mesh templates are played at the particles anyway)
if data.class == "Part" then
	local sum, n = 0, 0
	for _, d in ipairs(root:GetDescendants()) do
		if d:IsA("ParticleEmitter") and d.Parent:IsA("Attachment") then
			sum += d.Parent.WorldPosition.Y
			n += 1
		end
	end
	if n > 0 then
		root.CFrame = root.CFrame + Vector3.new(0, TARGET.Y - sum / n, 0)
	end
end
root.Parent = holder
local kids = {}
for _, c in ipairs(root:GetChildren()) do table.insert(kids, c.Name) end
return string.format("restored Workspace.study_ref.%s: %d instances (%d properties refused, %d stand-in hosts); children: %s",
	data.name, made, skipped, standins, table.concat(kids, ", "))
'''


def restore(dump, at=(400.0, 0.0), sid=None):
    c = studio.Client(180)
    sid = studio.pick_studio(c, sid)

    def lua(code):
        return c.call("execute_luau", {"code": code, "datamodel_type": "Edit", "studio_id": sid})
    raw = open(dump, encoding="utf-8").read()
    json.loads(raw)
    assert "]==]" not in raw
    floor = lua(f'local r = workspace:Raycast(Vector3.new({at[0]}, 500, {at[1]}), Vector3.new(0, -1000, 0)) '
                f'return r and tostring(r.Position.Y) or "0"')
    try:
        fy = float(str(floor).strip().split()[-1])
    except ValueError:
        fy = 0.0
    lua('_G.__restoreBuf = ""')
    step = 60000
    for i in range(0, len(raw), step):
        lua("_G.__restoreBuf = _G.__restoreBuf .. [==[" + raw[i:i + step] + "]==]")
    # effects sit ~3 studs above the floor in the study place (character root height)
    return lua(LUA.replace("__TARGET__", f"Vector3.new({at[0]}, {fy + 3}, {at[1]})"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump", nargs="+")
    ap.add_argument("--at", default="400,0", help="X,Z of the first dump; further dumps go 150 studs apart on Z")
    ap.add_argument("--studio")
    o = ap.parse_args()
    x, z = (float(v) for v in o.at.split(","))
    for k, d in enumerate(o.dump):
        print(restore(d, (x, z + 150 * k), o.studio))


if __name__ == "__main__":
    main()
