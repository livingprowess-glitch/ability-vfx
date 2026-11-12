-- Emit: fires a template clone. Particle emitters by attribute (EmitCount, EmitDelay, EmitDuration),
-- mesh layers through MeshLayers. Everything goes to workspace.VFXDebris.
-- VFXLab switches (read live): workspace.VFXTimeScale slows emitters (TimeScale), delays and windows;
-- workspace.VFXIsolate ("a|b", "!c") emits only matching emitters / mesh layers (MeshLayers.allowed).
local MeshLayers = require(script.Parent.MeshLayers)

local Emit = {}
local rng = Random.new()

local debris = workspace:FindFirstChild("VFXDebris")
if not debris then
	debris = Instance.new("Folder")
	debris.Name = "VFXDebris"
	debris.Parent = workspace
end
Emit.Debris = debris

local function attr(instance, name, default)
	local value = instance:GetAttribute(name)
	if value == nil then
		return default
	end
	return value
end

local function emitOne(emitter)
	if not MeshLayers.allowed(emitter) then
		return
	end
	local scale = MeshLayers.timeScale()
	if scale ~= 1 then
		emitter.TimeScale = emitter.TimeScale * scale
	end
	local delay = attr(emitter, "EmitDelay", 0)
	local count = attr(emitter, "EmitCount", 1)
	local window = attr(emitter, "EmitDuration", 0)
	local function run()
		if not emitter.Parent then
			return
		end
		local n = math.floor(count)
		if rng:NextNumber() < count - n then
			n = n + 1
		end
		if n > 0 then
			emitter:Emit(n)
		end
		if window > 0 then
			emitter.Enabled = true
			MeshLayers.labDelay(window, function()
				emitter.Enabled = false
			end)
		end
	end
	if delay > 0 then
		MeshLayers.labDelay(delay, run)
	else
		run()
	end
end

-- model: a pivoted template clone with a PrimaryPart (its CFrame is the origin for spread tilts)
function Emit.all(model)
	local origin = model:GetPivot()
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("ParticleEmitter") then
			emitOne(item)
		elseif item:IsA("Model") and item:GetAttribute("MeshLayer") then
			MeshLayers.play(item, debris, origin)
		end
	end
end

function Emit.lifetime(root)
	local longest = 0
	for _, item in ipairs(root:GetDescendants()) do
		if item:IsA("ParticleEmitter") then
			longest = math.max(longest, attr(item, "EmitDelay", 0) + attr(item, "EmitDuration", 0)
				+ item.Lifetime.Max / math.max(item.TimeScale, 0.05))
		elseif item:IsA("Model") and item:GetAttribute("MeshLayer") then
			longest = math.max(longest, MeshLayers.lifetime(item))
		end
	end
	return longest / MeshLayers.timeScale()
end

function Emit.destroyAfter(instance, seconds)
	task.delay(seconds, function()
		instance:Destroy()
	end)
end

return Emit
