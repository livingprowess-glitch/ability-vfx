-- VFXLab lint: check a templates folder against the ability-vfx rules before anything runs.
-- Run in Edit: lab.py lint ReplicatedStorage.BarrageVFX.Templates   (__PATH__ is replaced)
-- Rules: particles_stier.md (LE, flipbooks, curves, streams), PROTOCOL.md hard bans (coverage), mesh_first.md (Neon).
local root = game
for part in string.gmatch("__PATH__", "[^%.]+") do
	root = root:FindFirstChild(part)
	if not root then
		return "lint: no __PATH__"
	end
end

local FILL = __FILL__ -- texture id -> mean alpha of the image (catalog/texture_fill.tsv)
local USED = __USED__ -- texture id -> median peak size the games use it at (catalog/textures.tsv size_peak_med)
local AUD = __AUD__ -- texture id -> { {size, ok}, ... } from catalog/auditions.tsv (lab.py audition + verdict)
local function texId(t)
	return tonumber(string.match(tostring(t), "(%d%d%d%d%d+)"))
end
local issues, stats = {}, { emitters = 0, le0 = 0, le1 = 0, neg = 0, flip = 0, sizeKeys = {}, layers = 0 }
local function add(sev, inst, msg)
	table.insert(issues, string.format("[%s] %s: %s", sev, inst:GetFullName():gsub("^.-Templates%.", ""), msg))
end
local FRAMES = { Grid2x2 = 4, Grid4x4 = 16, Grid8x8 = 64 }

local function sat(c)
	local mx, mn = math.max(c.R, c.G, c.B), math.min(c.R, c.G, c.B)
	return mx > 0 and (mx - mn) / mx or 0
end

for _, d in ipairs(root:GetDescendants()) do
	if d:IsA("ParticleEmitter") then
		stats.emitters += 1
		local le, br = d.LightEmission, d.Brightness
		if le <= 0.05 and le >= -0.05 then
			stats.le0 += 1
		elseif le >= 0.95 then
			stats.le1 += 1
		elseif le < 0 then
			stats.neg += 1
		end
		local col = d.Color.Keypoints[1].Value
		local flip = FRAMES[d.FlipbookLayout.Name]
		if flip then
			stats.flip += 1
		end
		local sk = #d.Size.Keypoints
		table.insert(stats.sizeKeys, sk)
		local life = d.Lifetime.Max / math.max(d.TimeScale, 0.05)
		local peak, minT = 0, 1
		for _, k in ipairs(d.Size.Keypoints) do
			peak = math.max(peak, k.Value + k.Envelope)
		end
		for _, k in ipairs(d.Transparency.Keypoints) do
			minT = math.min(minT, k.Value)
		end
		-- additive energy: LE 1 only for faint air (Br <= 2) or dark layers
		-- calibrated on the 967 study emitters: Br > 10 flags 0.7 % of them
		if le >= 0.95 and br > 10 and sat(col) > 0.25 then
			add("WARN", d, string.format("additive energy: LE %.2g Br %.3g on a saturated colour (study: LE 0 + Brightness)", le, br))
		end
		-- flipbook timing
		if flip and d.FlipbookMode == Enum.ParticleFlipbookMode.OneShot then
			local fps = flip / math.max(d.Lifetime.Max, 0.001)
			if flip == 64 and d.Lifetime.Max < 0.5 then
				add("WARN", d, string.format("8x8 sheet on %.2fs life: %d fps, most frames never drawn", d.Lifetime.Max, fps))
			end
		end
		if flip and d.FlipbookMode == Enum.ParticleFlipbookMode.Loop and d.FlipbookFramerate.Max * d.Lifetime.Max < flip * 0.4 then
			add("INFO", d, "Loop flipbook shows under 40 % of its frames before dying")
		end
		-- curves: static 2-key sprite that neither spins nor animates
		if not flip and sk <= 2 and d.RotSpeed.Max == 0 and d.RotSpeed.Min == 0 and d.Size.Keypoints[1].Value == d.Size.Keypoints[sk].Value then
			add("INFO", d, "static sprite: constant 2-key size, no spin, no flipbook")
		end
		-- streams
		local window = d:GetAttribute("EmitDuration") or 0
		if d.Enabled or (window > 0.8 and d.Rate * window > 20) then
			add("WARN", d, string.format("stream: Rate %g for %.2fs (study: bursts, or 0.3-0.5 s strobe windows)", d.Rate, d.Enabled and math.huge or window))
		end
		-- lingering smoke: the user removed long unlit smoke in 5 of 6 blind A/B picks (reference/taste/takeaways.md)
		local maxV = 0
		for _, k in ipairs(d.Color.Keypoints) do
			maxV = math.max(maxV, k.Value.R, k.Value.G, k.Value.B)
		end
		if d.Lifetime.Max > 0.8 and d.LightEmission < 0.5 and d.Brightness > 0.05 and maxV >= 0.22 then
			add("WARN", d, string.format("lingering smoke: %.1fs life, unlit (LE %.1f): the user cut this in 5/6 A/B picks; shorten below 0.8s or light and colour it", d.Lifetime.Max, d.LightEmission))
		end
		-- coverage: big + opaque + long
		-- stretch: a texture scaled far past the size the games use it at reads blurry and cheap (Ink Brawler review)
		local used = USED[texId(d.Texture)]
		if used and used > 0 and peak > used * 2 and peak > 3 then
			add("WARN", d, string.format("texture stretched: peak %.1f studs vs %.1f where the games use it (x%.1f): only soft or clean shapes survive this, justify it", peak, used, peak / used))
		end
		-- seen moving at this size? Either the study games use it within 0.5-2x of this size, or an audition at a
		-- size within 0.5-2x said ok. A "bad" audition near this size blocks it.
		local id = texId(d.Texture)
		if id and peak > 1 then
			local seen = used and used > 0 and peak >= used * 0.5 and peak <= used * 2
			local verdictNear = nil
			for _, a in ipairs(AUD[id] or {}) do
				if peak >= a[1] * 0.5 and peak <= a[1] * 2 then
					verdictNear = verdictNear == "bad" and "bad" or a[2]
				end
			end
			if verdictNear == "bad" then
				add("BLOCK", d, string.format("texture %d auditioned BAD near %.1f studs: replace it", id, peak))
			elseif not seen and verdictNear ~= "ok" then
				add("WARN", d, string.format("texture %d never seen moving at %.1f studs (study use %s): lab.py audition %d --size %.1f", id, peak, used and string.format("%.1f", used) or "none", id, peak))
			end
		end
		-- coverage weighted by how much of the texture is actually filled (a 20-stud thin ring covers little);
		-- calibrated on the study: fill > 0.3 flags 0.4 % of the 967 S-tier emitters
		local fill = FILL[texId(d.Texture)]
		if peak >= 15 and minT < 0.5 and life > 0.15 and col ~= Color3.new(0, 0, 0) then
			if fill == nil then
				add("INFO", d, string.format("coverage unknown (texture not measured): %.0f studs opaque for %.2fs", peak, life))
			elseif fill > 0.3 then
				add("WARN", d, string.format("coverage: %.0f studs, texture fill %.2f, opaque to %.0f%%, alive %.2fs (opaque+large+filled should die within ~0.1 s)", peak, fill, (1 - minT) * 100, life))
			end
		end
		if peak >= 15 and minT < 0.5 and life > 0.15 and col == Color3.new(0, 0, 0) then
			add("INFO", d, string.format("big opaque black %.0f studs for %.2fs: must be hollow (ring/line) and behind the bright layer", peak, life))
		end
	elseif d:IsA("Model") and d:GetAttribute("MeshLayer") then
		stats.layers += 1
		local s, e = d:FindFirstChild("Start"), d:FindFirstChild("End")
		if s and e then
			local dur = d:GetAttribute("EffectDuration") or 0.5
			if typeof(dur) == "NumberRange" then
				dur = dur.Max
			end
			local keys = d:GetAttribute("TransparencyKeys") or "0:0,1:1"
			local first = tonumber(string.match(keys, "^[%d%.]+:([%d%.%-]+)")) or 0
			local second = tonumber(string.match(keys, "^[%d%.]+:[%d%.%-]+,[%d%.]+:([%d%.%-]+)")) or first
			local opaque = math.min(first, second)
			local mesh = s:FindFirstChildOfClass("SpecialMesh")
			local size = s.Size
			if mesh then
				local m = s:FindFirstChildOfClass("SpecialMesh")
				size = Vector3.new(math.abs(size.X), math.abs(size.Y), math.abs(size.Z))
			end
			local big = math.max(size.X, size.Y, size.Z, e.Size.X, e.Size.Y, e.Size.Z)
			local fillM = 1 -- a Neon mesh is solid
			local decal = s:FindFirstChildOfClass("Decal")
			if decal then
				fillM = FILL[texId(decal.Texture)] or 0.5
			end
			if opaque < 0.5 and big >= 12 and dur > 0.2 and fillM > 0.3 then
				add("WARN", d, string.format("coverage: mesh %.0f studs, opaque to %.0f%%, %.2fs (hot solids last <= 0.2 s; big bodies start 0.5-0.97)", big, (1 - opaque) * 100, dur))
			end
			local rate = d:GetAttribute("Rate") or 0
			if rate > 0 and opaque < 0.5 and big >= 8 and fillM > 0.3 then
				add("WARN", d, string.format("re-emitted opaque mesh: %.1f copies alive", rate * dur))
			end
			if not mesh and s:IsA("BasePart") and s.Material == Enum.Material.Neon and sat(s.Color) > 0.3 and dur > 0.2 then
				add("WARN", d, string.format("saturated Neon on a %.2fs layer (mesh_first: saturated Neon only on <= 0.2 s hot layers)", dur))
			end
		end
	end
end

table.sort(stats.sizeKeys)
local med = stats.sizeKeys[math.max(1, math.floor(#stats.sizeKeys / 2))] or 0
local n = math.max(stats.emitters, 1)
local head = string.format(
	"%d emitters, %d mesh layers | LE0 %d%% (study 64%%), LE1 %d%% (study 13%%), negative %d%% | flipbooks %d%% (study 51%%) | median size keys %d (study 6, eased 11-20)",
	stats.emitters, stats.layers, stats.le0 * 100 // n, stats.le1 * 100 // n, stats.neg * 100 // n, stats.flip * 100 // n, med)
local warns = 0
for _, l in ipairs(issues) do
	if string.find(l, "^%[WARN") then
		warns += 1
	end
end
return head .. "\n" .. warns .. " warnings, " .. (#issues - warns) .. " notes\n" .. table.concat(issues, "\n")
