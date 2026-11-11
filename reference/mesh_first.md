# Mesh-first ability VFX (the house style)

**Read this before designing any hit, slam, charge, pillar, burst or dash.** It overrides the particle-led habits
of the measured reference game for hero abilities.

Sources: the `vfx-artist` skill (github.com/livingprowess-glitch/vfx-artist): 11 studied modern effects
(StarStruck, MeshFlipSUCCESS, Startup, ShapeAndValue2, ShapeAndValuePractice, Water, Dash, arrow, spin, Up_Down,
Wind_Smoke_OS), its principles C18-C28 and its Crimson Eclipse showcase. Per-layer numbers for every one of those
mesh layers are in `vfx_artist_mesh_layers.md`. The measured game behind the rest of this skill is the contrast
case (see "Two styles" below).

---

## 1. Two styles, and which one to build

| | Measured reference game (`mesh_vfx.md`) | House style (vfx-artist) |
|---|---|---|
| Mesh layers per effect group | median 4 (3 meshes, 3 durations) | **12-16 per hero hit** (StarStruck ~16 per stroke, Crimson Eclipse 14) |
| What carries the read | particle stacks; meshes add a ring or two | **meshes carry shape, silhouette, direction, push-pull and residue**; particles carry the impact frame, hue sparkle, sparks, smoke |
| Time structure | lifetimes ladder | **three mesh bands: hot 0.1-0.2 s, body 0.3-0.7 s, residue 1-2 s** |

**Build the house style.** A hero ability (any hit you would put on a skill bar, any slam, charge, pillar or
ultimate) is designed mesh stack first. Particles are added afterwards as accents to that stack. A design whose
main shape is a particle card has failed this rule.

Exceptions the references themselves make:
- **Projectile bodies** are trails plus a head flare, not a mesh (arrow: "a mesh arrow would be a 1-frame blur
  anyway"). Meshes still own the muzzle, the charge and the impact.
- **Crisp blades and crescents at size** are curved beams or meshes without stretched decals; never a small decal
  stretched over a long mesh (it pixelates).
- Two of the 11 references (Up_Down, Wind_Smoke_OS) use no meshes: hand-drawn particle rings and smoke studies.
  That is a deliberate look, not the default.

## 2. Budget per weight class

| Class | Mesh layers | Bands used | Particle roles (accents) |
|---|---|---|---|
| Light hit / M1 | 4-6 | hot + body | flash, sparks + twin |
| Heavy hit | 8-12 | hot + body + short residue | flash, star, sparks + twin, smoke |
| AoE slam / burst | 12-16 | all three, push-pull | flash, star, sparks + twin, lit dust + twin, grains, debris |
| Charge / wind-up | 4-8, pulsed | body, re-emitted at Rate 5-10 | inward streaks + twin, specs |
| Pillar / beam column | 4-8 | hold then snap | streaks, strobes |
| Ultimate | 16-25 (two stacks) | all three, twice | everything above |

Count dark twins: a black copy of a layer is a layer.

## 3. The mesh layer

A layer is one mesh animated from a start pose to an end pose (position, rotation, per-axis size, transparency)
over its duration. Two ways to draw it:

**A. Neon volume** (MeshPart or Part + SpecialMesh, Material Neon, `Color` grey/white/black): the shape itself
is visible. Use for envelopes, swirls, hot crowns, needles, black masses.

**B. Decal on mesh**: an invisible Part (Transparency stays 1) + `SpecialMesh` (FileMesh) + one or more `Decal`s.
Only the decal fades. The decal gives texture detail (broken edges, streaks, spikes); the mesh gives the 3D shape and
perspective. Use for every textured ring, dome, column and tube.
- **HDR glow:** `Decal.Color3` above 1 blooms without Neon white-out. Seen values: 1.18-39.2. Bright-but-textured
  around 2; hard bloom at 6-22; a **single channel overbright** for saturated glow, e.g. `(0.35, 0.47, 10)` blue,
  `(1.96, 0, 39.2)` violet, `(6, 0.5, 1.1)` crimson.
- **Black twin for free:** the same mesh and decal with `Color3 = (0,0,0)`. One ring texture gives white-hot,
  tinted, HDR and black layers just by `Color3` (arrow).
- **Faces:** put the decal on `Top` for flat rings and on `Top` + `Bottom` so it reads from above and below; on all
  side faces for volumes.
- **Negative `SpecialMesh.Scale`** on all axes turns the mesh inside out, so the decal draws on the inner wall: a
  tube or ring seen from inside, or across from the far side.
- **Animate `SpecialMesh.Scale`** (not `Part.Size`) so an axis can reach 0. `SpecialMesh.Offset` can be tweened too.
- **Two decals at different `ZIndex`** on one mesh layer two hue temperatures (hot core, cool rim).
- **Never stretch a small decal over a long or thin mesh.** Decal-on-mesh is for volumes where the texture sits
  near its native scale.

**C. Mesh flipbook:** decal-on-mesh where the decal's `Texture` steps through 16 frame ids across the layer's whole
life (orb 16 frames over 1.3 s; water cone 16 over 0.5-0.6 s). A 3D flipbook: the mesh is the shape, the frames are
the surface motion. Frame sets: `catalog/` decal flipbooks and the `decal_flipbooks` list in vfx-artist.

Native size matters: a SpecialMesh's `Scale` multiplies the mesh's native size. Size a layer in studs with
`Scale = wantedStuds / nativeSize`. `catalog/meshes.tsv` has `native_size` for 180 of 220 meshes (`pick.py mesh`
prints it).

## 4. How a layer moves (the rules that make meshes read)

1. **Translucent volume.** Peak opacity 2-30 %: start transparency 0.7-0.97 (decals 0.8 -> 1). Only layers that live
   at most 0.1-0.2 s may start near solid (0-0.3). Black decal twins start more opaque (0.4 or 0).
2. **Anti-correlated, non-uniform scale is the motion.** One axis x0.02-0.4 while another grows x1.5-9:
   ring -> needle, needle -> ring, column -> disc, lens -> dome, torus -> tube. **Kill a layer by thinning an
   axis to 0 as well as fading it** (no pop). Uniform scale is the outdated bubble.
3. **Shape eases out and finishes early:** at least 75 % of the change in the first 20-40 % of the life (Cubic, Quart
   or Quint Out). Hot layers fade linearly while their shape eases; residue fades outCubic.
4. **Every expansion rotates:** 40-195 degrees start -> end yaw; 135-195 degrees inside 0.15-0.2 s reads as motion
   blur. Spin decays (5 -> 0.3, 135 -> 63 deg/s), never constant on hot layers. **Random initial yaw (0-360) on
   every copy.** Plain clean rings may skip rotation; anything with streaks or breaks rotates.
5. **Push-pull:** about half the layers travel forward or expand while the other half implode or travel back
   (StarStruck 8 forward / 7 back). A shrinking flash runs together with an exploding ring.
6. **Ground rings drop as they expand** (end below start: 1-2 studs small, 9-40 studs for big slams). **Rising
   bands start under the floor** and twist about 165 degrees as they grow.
7. **Pulse, don't tween once:** re-emit a ring template at Rate 5-10 for 0.3-1.4 s with random yaw, and give
   copies a random duration (NumberRange) so they never fade in lockstep.
8. **Stack shells at staggered durations and spin rates:** fast burst / mid swirl / slow ghost
   (0.33 / 0.62 / 1.5 s at spin 9 / 15 / 3).
9. **Nest two copies** offset in depth or at x0.75 for a stepped silhouette (warm inside, cool outside).
10. **Speed is world-anchored stamps:** dash rings emitted at Rate 5 and left in place; their spacing shows the
    velocity (60 studs/s -> one ring every 12 studs).
11. **Throw directional shells along the action line**, lengthening while pinching (muzzle cone x5.5 long, x2.6
    thin, 21 studs forward in 0.2 s). A ring expanding in place reads as an explosion instead.
12. **Hold-then-snap for pillars and beams:** scale holds, then collapses on a strong ease-in
    (Quint In, or bezier .95,.05,.795,.035). An ease-out pillar looks weak.
13. **Stretch primitives x5-x7 on one axis** to invent shapes: a torus stretched Y x5 is a tube of crescent
    streaks; a flat cone popped tall is erupting ground spikes.
14. **Use broken geometry:** torn ribbons, wavy and tilted rings, twisted columns, crumpled shells. A perfect
    closed sphere, ring or cylinder only appears for 1-3 frames or under a broken decal.

## 5. Colour and value on meshes

- Meshes carry **shape, not hue.** Bodies are grey Neon `#A3A2A5` / `#A2A2A2`, white only as a sheen at 0.9+
  transparency, black Neon or black decals for mass and twins.
- Hue comes from HDR decals, particles, beams and lights. **Saturated Neon only on 0.1-0.2 s hot meshes** (at most
  two per hit). A glowing coloured shell uses a **mid-value** colour (`#2268A5`, not `#2F66FF`): bright hue + Neon
  + low transparency blows out.
- Every bright layer gets a dark twin (black decal, black Neon, Brightness 0), offset slightly in time (0.02 s),
  rotation (30-40 degrees) or size (x1.1) so it shows as an edge.

## 6. The three bands (what goes in each)

| Band | Life | Start transparency | Typical layers | Job |
|---|---|---|---|---|
| **Hot** | 0.05-0.2 s | 0-0.3 (only band allowed near solid) | spike crown pop (drops, flattens 6x10 -> 30x3), needle lengthening 4 -> 36 while thinning to 0.1, black shell pancaking, saturated drill/cone, 1-frame air dome | the silhouette of the impact frame |
| **Body** | 0.3-0.7 s | 0.5-0.8 (decals 0.6-0.8) | HDR decal rings and domes + black twins, grey Neon torn swirls rising and twisting 120-165 degrees, slam ring dropping and flattening + a pulse copy 0.1 s later, lens -> dome, rend column (torus Y x5) | mass, direction, push-pull |
| **Residue** | 1-2 s | 0.9-0.96 | white sheen ring at 0.93, grey swirl ghost, slow decal swirl | afterimage while smoke settles |

## 7. Recipes (exact numbers from the references)

| Recipe | Mesh (native size) | Start -> end | Motion | Time, ease | Transparency |
|---|---|---|---|---|---|
| Sonic ring (needle -> disc) | short band wall 95063569401865 (50 x 5.87 x 50) | 3.8 x 7.5 x 3.8 -> 28 x 0.8 x 28 | along the strike axis | 0.2 s, Cubic Out | 0.7 -> 1, grey Neon |
| Back needle | same mesh | 2.9 x 37 x 2.9 -> 22 x 1.1 x 22 | travels backward | 0.2 s | 0.7 -> 1 |
| Slam ring | wavy ring 7430299023 | 8 x 4 x 8 -> 38 x 1 x 38 | drops 3.1 studs, yaw 0 -> 140 | 0.55 s, Cubic Out | 0.8 -> 1, grey Neon |
| Slam ring pulse | same | 6 x 3 x 6 -> 30 x 0.8 x 30 | +0.1 s, yaw 60 -> 170 | 0.5 s | 0.86 -> 1 |
| Torn swirl drop ring | 129778117978668 | 61 x 20 x 63 -> 93 x 0.9 x 96 | drops 9.5, rot 142, Rate 5 for 0.3 s, random yaw | 1 s | 0.9 -> 1 |
| Spike crown pop (hot) | 102470267627424 | 6 x 10 x 6 -> 30 x 3 x 30 | drops 5, yaw 110 | 0.14 s | 0.2 -> 1, saturated Neon |
| Hot needle | tall cylinder 137685697016553 (200 x 575 x 200) | 1.5 x 4 x 1.5 -> 0.1 x 36 x 0.1 | rises 16, yaw 60 | 0.18 s | 0.3 -> 1, saturated |
| Black shell | crumpled shell 71849885439764 | 10 x 8 x 10 -> 36 x 2.5 x 36 | yaw -95 | 0.2 s | 0.35 -> 1, black Neon |
| Rend column | torus 7722530552 + crescent decal 108886089477305, HDR (6, 0.5, 1.1) | 8 x 5 x 8 -> 11 x 26 x 11 | rises 6, yaw 100 | 0.45 s | decal 0.55 -> 1 |
| Ground spike ring | flat cone 7423457269 (7.59 x 2.2 x 7.59) + thin ring decal 18280512172 | 12 x 1.2 x 12 -> 15 x 8 x 15 | yaw 40 | 0.3 s | decal 0.5 -> 1 |
| Shock dome + black twin | dome 8501563708 (37.79 x 50 x 50, height is X: rotate 0,0,90) + spiky decal 14277319792 | 1 x 10 x 10 -> 9 x 30 x 30 | yaw 120 (twin -50, +0.02 s, x1.1) | 0.32 s / 0.38 s | 0.6 / 0.7 -> 1 |
| Lens -> dome | dome 8501563708 + swirl blades decal 15249897265, HDR 10 | lens (Y 0.1) -> dome (Y 0.33-0.5) | drops 3.3-10 | 0.2 s | decal 0.8 -> 1 |
| Charge band (rising) | torn swirl 4681227436 | 7 x 3 x 7 -> 5 x 11 x 5 | rises from -2 to +2.5, yaw 165, **Quad In** | 0.6 s | 0.82 -> 1, grey |
| Counter band | 113322248153294 | 9 x 2 x 9 -> 6 x 9 x 6 | +0.12 s, yaw -140, Quad In | 0.5 s | 0.88 -> 1 |
| Implode hoop | vertical hoop 18434669670 (thin on X: size (thin, d, d)) | 1.2 x 26 x 26 -> 0.3 x 34 x 1 | ring -> needle, yaw 90, Quad In | 0.25 s | 0.8 -> 1 |
| Sheen ring (residue) | 129778117978668 | 14 x 7 x 14 -> 48 x 0.6 x 48 | drops 3.8, yaw -150 | 1.2 s, Quart | 0.93 -> 1, white |
| Swirl ghost (residue) | 6351288405 | 20 x 3 x 20 -> 40 x 1.5 x 40 | rises 1, yaw 120 | 1.6 s, Quint | 0.9 -> 1, grey |
| Muzzle shell | dome 8501563708 + decal on Top | (.21, .31, .32) -> (1.15, .12, .12) scale | 21 forward / 12 up along the shot | 0.2 s | decal 0.8 -> 1 |
| Shock column hold-snap | cylinder 137685697016553 / twisted 106381405601872, 16-frame decal flipbook | scale (0.13, 0.2, 0.13) -> (0, 0.1, 0) | holds, then snaps | 1 s, bezier .95,.05,.795,.035 | decal |
| Dash stamp | vertical hoop 18434669670 | diameter x1.92, thickness 1.18 -> 0.001 | flung 13.5 back, left in world at Rate 5 | 0.3 s | 0.8 -> 1 |

A full hero hit is several of these at once, e.g. Crimson Eclipse's impact frame: spike crown + hot needle + black
shell (hot); slam ring + pulse, rend column, spike ring, shock dome + black dome (body); sheen ring + swirl ghost
(residue); plus charge bands and an implode hoop before it.

## 8. Mesh library by role

Pick with `python tools/pick.py mesh <words> --family <family>` and read the sheet. Native sizes and axes:

| Role | Meshes (native size; thin axis) |
|---|---|
| Thin flat rings | 7472102456 flat thin ring; 7430299023 wavy (Y thin); 7722530552 torus (1.95 x 0.26 x 1.95); 750305703 wire hoop |
| Vertical hoops | 18434669670 (0.27 x 2 x 2, X thin); 8089863097 (0.05 x 2.45 x 2.45, X thin) |
| Short band walls / open bands | 95063569401865 (50 x 5.87 x 50); 12070899434 (2.41 x 0.38 x 2.41) |
| Torn swirls / wind ribbons | 4681227436; 113322248153294; 6351288405; 74181482131152 (mass, 49 x 42 x 50); 113793875136271; 129778117978668; 7211026250; 76812637992657 |
| Cones / funnels / vases | 103992871225921; 125349505454888 (15.1 x 10 x 15.1); 117825344749393; 7423457269 flat cone (7.59 x 2.2 x 7.59) |
| Domes / hemispheres / lens | 8501563708 (37.79 x 50 x 50, height on X); 122638957149603 (200 x 100 x 200); 136867373491158 bowl; 9729834399 lens (50 x 8.84 x 50) |
| Spheres | 137603874842453 (200); 81705790953891 faceted (10.6); 127337314726509 egg dome |
| Columns / twisted | 137685697016553 (200 x 575 x 200); 106381405601872 (314 x 872 x 314); 119075613348711 crumpled wrap |
| Spikes / crowns | 102470267627424 spike crown; 4316118084 wide crown (50 x 23 x 50); 14656986703 side spike burst (height on X); 5139788115 rock spikes |
| Shells / debris | 71849885439764 crumpled shell (3.4 x 3 x 3.2); 117547468732069 ground tiles |

Decals for meshes (all graded in `catalog/textures.tsv`, role `mesh texture` / `decal image`): spike bursts 9581481497,
9572542664, 14277319792, 9622368924; swirl/vortex rings 88983666349740, 84938636872942, 10423614733, 14261953171,
15249897265; crescent-fragment rings 15190416756, 108886089477305; soft ring 74266965397559; thin ring 18280512172;
flower burst 14101024770; vertical streaks 13530571563; lightning-flame blobs and arc clusters (the `decal_lightning_*`
set) for electric shells.

## 9. Runtime contract for mesh layers

Template: a Model per layer holding `Start` and `End` (identical meshes, posed in place, both stored at
Transparency 1). Attributes on the Model:

| Attribute | Meaning | Default |
|---|---|---|
| `Duration` (number or NumberRange) | shape time; a range is rolled per copy | 0.5 |
| `EmitDelay` | seconds after the effect fires | 0 |
| `Easing` | shape easing "Style,Direction" | `Cubic,Out` |
| `FadeEasing` | transparency easing | `Linear,Out` for hot (Duration <= 0.2), else `Cubic,Out` |
| `StartTransparency` / `EndTransparency` | applied to the decals if the Start part has any, else to the part | 0.8 / 1 |
| `RandomYaw` | random 0-360 degrees about the layer's own Y on each copy | true |
| `Rate`, `EmitDuration` | re-emit copies at this rate for this long (pulsing) | none |
| `Hold`, `Snap` | keep the end pose this long, then collapse the thin axes to 0 on Quint In over `Snap` | 0 / 0.12 |
| `Flipbook` | space-separated decal frame ids, stepped across the whole life | none |

The runtime clones `Start`, applies a random yaw, tweens `Size`/`CFrame` (MeshPart) or `SpecialMesh.Scale` +
`CFrame` (decal-on-mesh) toward `End`, fades decals (or the part) on the fade easing, optionally pulses, holds,
snaps and steps flipbook frames, then destroys the clone. Original reference implementation:

```lua
--!strict
-- MeshLayers.luau: plays Start/End mesh layers (Neon volume or decal-on-mesh) the house way.
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local MeshLayers = {}
local rng = Random.new()

local function attr(i: Instance, name: string, default: any): any
	local v = i:GetAttribute(name)
	if v == nil then return default end
	return v
end

local function easing(text: string): (Enum.EasingStyle, Enum.EasingDirection)
	local s, d = string.match(text, "^(%a+),(%a+)$")
	local ok1, style = pcall(function() return (Enum.EasingStyle :: any)[s] end)
	local ok2, dir = pcall(function() return (Enum.EasingDirection :: any)[d] end)
	return (ok1 and style) or Enum.EasingStyle.Cubic, (ok2 and dir) or Enum.EasingDirection.Out
end

local function duration(layer: Instance): number
	local d = attr(layer, "Duration", 0.5)
	if typeof(d) == "NumberRange" then return rng:NextNumber(d.Min, d.Max) end
	return d
end

local function decalsOf(part: BasePart): { Decal }
	local list = {}
	for _, c in part:GetChildren() do
		if c:IsA("Decal") then table.insert(list, c) end
	end
	return list
end

local function playOnce(layer: Model, parent: Instance)
	local s = layer:FindFirstChild("Start") :: BasePart
	local e = layer:FindFirstChild("End") :: BasePart
	if not (s and e) then return end
	local time = duration(layer)
	local shapeStyle, shapeDir = easing(attr(layer, "Easing", "Cubic,Out"))
	local fadeStyle, fadeDir = easing(attr(layer, "FadeEasing", if time <= 0.2 then "Linear,Out" else "Cubic,Out"))
	local yaw = if attr(layer, "RandomYaw", true) then CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0) else CFrame.identity

	local part = s:Clone()
	part.CFrame = s.CFrame * yaw
	local goalCF = e.CFrame * yaw
	local decals = decalsOf(part)
	local t0, t1 = attr(layer, "StartTransparency", 0.8), attr(layer, "EndTransparency", 1)
	for _, d in decals do d.Transparency = t0 end
	if #decals == 0 then part.Transparency = t0 end
	part.Parent = parent

	local shape = TweenInfo.new(time, shapeStyle, shapeDir)
	local fade = TweenInfo.new(time, fadeStyle, fadeDir)
	local mesh = part:FindFirstChildOfClass("SpecialMesh")
	local endMesh = e:FindFirstChildOfClass("SpecialMesh")
	TweenService:Create(part, shape, if mesh then { CFrame = goalCF } else { CFrame = goalCF, Size = e.Size }):Play()
	if mesh and endMesh then
		TweenService:Create(mesh, shape, { Scale = endMesh.Scale, Offset = endMesh.Offset }):Play()
	end
	for _, d in decals do TweenService:Create(d, fade, { Transparency = t1 }):Play() end
	if #decals == 0 then TweenService:Create(part, fade, { Transparency = t1 }):Play() end

	local frames = string.split(attr(layer, "Flipbook", ""), " ")
	if #decals > 0 and #frames > 1 then
		local started = os.clock()
		local conn
		conn = RunService.RenderStepped:Connect(function()
			local k = math.clamp((os.clock() - started) / time, 0, 0.999)
			local id = frames[math.floor(k * #frames) + 1]
			for _, d in decals do d.Texture = "rbxassetid://" .. id end
			if not part.Parent or k >= 0.999 then conn:Disconnect() end
		end)
	end

	local hold, snap = attr(layer, "Hold", 0), attr(layer, "Snap", 0.12)
	task.delay(time + hold, function()
		if not part.Parent then return end
		if hold > 0 then -- collapse to a line: thin axes to 0 on a strong ease-in
			local info = TweenInfo.new(snap, Enum.EasingStyle.Quint, Enum.EasingDirection.In)
			if mesh then
				TweenService:Create(mesh, info, { Scale = mesh.Scale * Vector3.new(0, 1, 0) }):Play()
			else
				TweenService:Create(part, info, { Size = part.Size * Vector3.new(0.01, 1, 0.01) }):Play()
			end
			task.delay(snap, part.Destroy, part)
		else
			part:Destroy()
		end
	end)
end

-- Plays one layer: once, or pulsed at Rate for EmitDuration (each copy with its own yaw and duration).
function MeshLayers.play(layer: Model, parent: Instance)
	task.delay(attr(layer, "EmitDelay", 0), function()
		if not layer.Parent then return end
		local rate, window = attr(layer, "Rate", 0), attr(layer, "EmitDuration", 0)
		if rate > 0 and window > 0 then
			for i = 0, math.floor(rate * window) - 1 do
				task.delay(i / rate, function()
					if layer.Parent then playOnce(layer, parent) end
				end)
			end
		else
			playOnce(layer, parent)
		end
	end)
end

return MeshLayers
```

Authoring helper for code-built templates: give each layer `{mesh, decal?, glow?, from = {cf, size}, to = {cf, size},
time, delay, t0, ease}`; build `Start` and `End` as a Part + SpecialMesh (`Scale = size / native`) with the decal on
`Top` (flat) or all faces (volume), or as a MeshPart (`Size = size`) for Neon volumes. Keep templates at
Transparency 1.

## 10. Checklist for a mesh-led effect
- [ ] The mesh stack was designed first, as a band table (hot / body / residue), before any emitter.
- [ ] Layer count meets the budget for the weight class (section 2), dark twins included.
- [ ] At least three different meshes; at least one decal-on-mesh layer; at least one Neon volume.
- [ ] Every layer scales non-uniformly and moves; every streaked or broken layer rotates 40-195 degrees with a random
      start yaw; ground rings drop, rising bands start under the floor.
- [ ] Only 0.1-0.2 s layers start near solid; everything else starts at 0.7-0.97 (decals 0.6-0.8).
- [ ] Hue lives in HDR decals and particles; meshes are grey, white sheen or black.
- [ ] Particles only add the impact frame, sparks, smoke, debris and strobes. Remove every particle and the
      effect's shape and direction should still read.
