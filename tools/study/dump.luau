-- Dump one child of workspace.study (index __IDX__) as JSON: every effect-relevant instance with its properties.
local HttpService = game:GetService("HttpService")
local root = workspace.study:GetChildren()[__IDX__]

local function hex(c)
	return string.format("%02X%02X%02X", math.clamp(math.floor(c.R * 255 + 0.5), 0, 255),
		math.clamp(math.floor(c.G * 255 + 0.5), 0, 255), math.clamp(math.floor(c.B * 255 + 0.5), 0, 255))
end
local function r3(x)
	if x ~= x or x == math.huge or x == -math.huge then
		return tostring(x)
	end
	return math.floor(x * 1000 + 0.5) / 1000
end
local function val(v)
	local t = typeof(v)
	if t == "number" then
		return r3(v)
	elseif t == "boolean" then
		return v
	elseif t == "string" then
		return (string.gsub(v, "[^%w%p%s]", "?"))
	elseif t == "EnumItem" then
		return v.Name
	elseif t == "Color3" then
		if v.R > 1 or v.G > 1 or v.B > 1 then
			return { "HDR", r3(v.R), r3(v.G), r3(v.B) }
		end
		return "#" .. hex(v)
	elseif t == "Vector3" then
		return { r3(v.X), r3(v.Y), r3(v.Z) }
	elseif t == "Vector2" then
		return { r3(v.X), r3(v.Y) }
	elseif t == "NumberRange" then
		return { r3(v.Min), r3(v.Max) }
	elseif t == "NumberSequence" then
		local o = {}
		for _, k in ipairs(v.Keypoints) do
			table.insert(o, { r3(k.Time), r3(k.Value), r3(k.Envelope) })
		end
		return o
	elseif t == "ColorSequence" then
		local o = {}
		for _, k in ipairs(v.Keypoints) do
			table.insert(o, { r3(k.Time), "#" .. hex(k.Value) })
		end
		return o
	elseif t == "CFrame" then
		local rx, ry, rz = v:ToOrientation()
		return { pos = { r3(v.X), r3(v.Y), r3(v.Z) }, rot = { r3(math.deg(rx)), r3(math.deg(ry)), r3(math.deg(rz)) } }
	elseif t == "Instance" then
		return v:GetFullName()
	elseif t == "NumberSequenceKeypoint" or t == "UDim2" then
		return tostring(v)
	end
	return tostring(v)
end

local PROPS = {
	ParticleEmitter = { "Enabled", "Texture", "Color", "Transparency", "Size", "Squash", "Lifetime", "Rate", "Speed",
		"SpreadAngle", "Rotation", "RotSpeed", "Acceleration", "Drag", "LightEmission", "LightInfluence", "Brightness",
		"ZOffset", "Orientation", "EmissionDirection", "Shape", "ShapeInOut", "ShapeStyle", "ShapePartial",
		"LockedToPart", "VelocityInheritance", "TimeScale", "FlipbookLayout", "FlipbookMode", "FlipbookFramerate",
		"FlipbookStartRandom", "FlipbookIncompatible", "WindAffectsDrag" },
	Beam = { "Enabled", "Texture", "TextureMode", "TextureLength", "TextureSpeed", "Color", "Transparency", "Width0",
		"Width1", "CurveSize0", "CurveSize1", "Segments", "FaceCamera", "LightEmission", "LightInfluence",
		"Brightness", "ZOffset", "Attachment0", "Attachment1" },
	Trail = { "Enabled", "Texture", "TextureMode", "TextureLength", "Color", "Transparency", "WidthScale", "Lifetime",
		"MinLength", "MaxLength", "FaceCamera", "LightEmission", "LightInfluence", "Brightness", "Attachment0",
		"Attachment1" },
	MeshPart = { "MeshId", "TextureID", "Size", "MeshSize", "Color", "Material", "Transparency", "CFrame",
		"DoubleSided", "CastShadow", "Reflectance" },
	Part = { "Size", "Shape", "Color", "Material", "Transparency", "CFrame", "CastShadow" },
	SpecialMesh = { "MeshType", "MeshId", "TextureId", "Scale", "Offset", "VertexColor" },
	Decal = { "Texture", "Face", "Color3", "Transparency", "ZIndex" },
	Attachment = { "CFrame" },
	PointLight = { "Brightness", "Range", "Color", "Shadows", "Enabled" },
	Highlight = { "FillColor", "OutlineColor", "FillTransparency", "OutlineTransparency", "DepthMode", "Enabled" },
	SurfaceAppearance = { "ColorMap", "AlphaMode", "Color" },
	Model = {},
	Folder = {},
}

local out = { name = root.Name, class = root.ClassName, items = {} }
local pivot = root:IsA("PVInstance") and root:GetPivot() or CFrame.identity
for _, d in ipairs(root:GetDescendants()) do
	local list = PROPS[d.ClassName]
	if list or d:IsA("LuaSourceContainer") then
		local item = { path = d:GetFullName():gsub("^Workspace%.study%.", ""), class = d.ClassName, p = {} }
		if list then
			for _, name in ipairs(list) do
				local ok, v = pcall(function()
					return d[name]
				end)
				if ok and v ~= nil then
					if name == "CFrame" and typeof(v) == "CFrame" then
						v = pivot:ToObjectSpace(v)
					end
					item.p[name] = val(v)
				end
			end
		end
		if d:IsA("LuaSourceContainer") then
			local ok, src = pcall(function()
				return d.Source
			end)
			item.source = ok and src or nil
		end
		local attrs = d:GetAttributes()
		if next(attrs) then
			item.a = {}
			for k, v in pairs(attrs) do
				if not string.find(k, "_Curve$") then item.a[k] = val(v) end
			end
		end
		item.path = (string.gsub(item.path, "[^%w%p%s]", "?"))
		if item.source then
			item.source = (string.gsub(item.source, "[^%w%p%s]", "?"))
		end
		if not pcall(function() return HttpService:JSONEncode(item) end) then
			item.a = nil
			item.badAttrs = true
		end
		if pcall(function() return HttpService:JSONEncode(item) end) then
			table.insert(out.items, item)
		else
			table.insert(out.items, { path = "UNENCODABLE", class = item.class })
		end
	end
end
_G.__studyDump = HttpService:JSONEncode(out)
return tostring(#_G.__studyDump)
