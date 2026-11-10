# Shared utilities

The reusable effect modules every ability leans on. Each section: what it does, parameters and defaults, the
template it clones, how abilities call it (measured over 217 effect modules), why it is built that way, and a
fresh generic implementation. Camera, screen and lighting utilities (shake, blur, flashes, highlight, screen
particles, cutscene) have their numbers in `camera_screen_lighting.md`; this file covers their mechanics briefly
and the world-space utilities in depth. `(inferred)` marks reasons the code does not prove.

Contents: 1 Usage census · 2 DistortionBubble · 3 DistortionBubbleTrack · 4 MeshEmitModule · 5 Tween ·
6 EmitParticles / EmitMeshes · 7 Ground debris (PartBits, GroundRocks, CraterRocks, PartRaise) ·
8 PhysicsSparks · 9 Lightning (LightningBolt, LightningExplosion, ElectricArc) · 10 Blood ·
11 Screen utilities in brief · 12 Small helpers · 13 Rules · Gaps

---

## 1. Usage census

Calls found inside the 217 effect modules (the server and gameplay layer can also fire any of these by name;
those callers are outside the extract).

| Utility | Modules calling | Calls | Note |
|---|---|---|---|
| `AddItemToDebris` | 176 | 608 | Timed destroy |
| `EmitParticles` (shared helper) | 147 | 340 | Attribute-driven emit |
| `PlaySound` | 122 | 312 | Cloned, positional |
| Shake at a point | 88 | 141 | Wrapper that range-filters then fires `ScreenShakeDT` |
| `Tween` (by request) | 71 | 225 | Generic property tween |
| Mesh Start/End pairs | 66 modules own 549 pairs | - | 28 modules use the auto-fire folder, 4 call `EmitMeshes`, 3 fire `MeshEmitModule` by request |
| `ContrastFlash` | 29 | 33 | Impact frame |
| `ScreenFlash` | 16 | 17 | Coloured full-screen frame |
| Lightning bolt class | 17 | ~70 bolts | Procedural neon bolt |
| `SetVFXColor` / variant colouring | 6 / 15 | 15 / 39 | Recolour to caster |
| `GroundRocks` | 10 | 12 | Ring of ground slabs |
| `PartBits` | 10 | 12 | Flying ground chunks |
| `ScreenShakeDT` directly | 9 | 16 | When no world position applies |
| `ScreenParticles` | 6 | 7 | Particles on the lens |
| `Blood` | 5 | 5 | Physical droplets |
| `PhysicsSparks` | 3 | 3 | Bouncing sparks |
| `HighlightFlash` | 2 | 2 | Hit flash on a character |
| `CraterRocks`, `PartRaise`, `ElectricArc`, `LightningExplosion` | 1 each | 1-2 | Heavy set-piece tools |
| `DistortionBubble`, `DistortionBubbleTrack`, `QuickBlur`, `BlackWhiteFilter`, `ScreenEdgeFlash`, `FadeParts`, `BloodHit`, `Cutscene` | 0 | 0 | Only fired from outside the effect folder (combat and status code) |

Reading: the workhorses are emit, sound, timed destroy, shake and tween. Everything else is seasoning used by
5-15% of abilities. A new ability should reach for the top five by default and justify the rest.

---

## 2. DistortionBubble (glass refraction pulse)

### What it is

A sphere that bends the scene behind it, shrinking to nothing: the "air warps around the impact" pulse. It adds
no colour and no light. It is pure refraction, so it reads on any background and never clashes with the
ability's palette.

### The trick

Roblox's **Glass** material refracts what is behind it. The refraction is driven by the surface normals and is
independent of how visible the glass surface itself is. So:

1. Take a sphere mesh whose **faces point inward** (an inverted sphere; the template is named for this). The
   camera looks through the near side, which is back-facing and culled, and sees the *inside* of the far side.
   The whole disc of the sphere then refracts as one lens rather than showing a front highlight and rim.
2. Set `Material = Glass`.
3. Set **`Transparency` above 1**. The property accepts values outside 0-1. In the templates it is 2, 4, 10, 15
   and, on mesh-emit models, start values of 9, 50 and 55. A glass part at transparency 1 or more draws no
   surface tint or specular at all, yet the refraction pass still runs. Values above 1 are used so that a tween
   toward 1 keeps the surface invisible for its entire length (see "the fade" below). `(inferred from the data:
   every distortion part in the extract is Glass with transparency >= 1 and none has a visible colour)`
4. Parent a **Highlight** to the part with `FillTransparency = 1` and `OutlineTransparency = 1` (or
   `Enabled = false`). All six distortion parts in the extract carry one, including the one a script builds at
   runtime, so it is deliberate. A Highlight moves its adornee into the engine's highlight pass, which changes
   how the glass composites with transparent content (particles, other transparent parts) behind it `(inferred;
   the code only shows that the invisible Highlight is always added)`. Keep it: it is one instance and removing
   it is the only untested variable.

### Templates measured

| Template | Mesh | Size (studs) | Colour | Transparency | Used by |
|---|---|---|---|---|---|
| Pulse sphere | mesh 15288629614 (inverted sphere) | 20.5 x 19.4 x 20.4 authored; overwritten by the caller | white | 2 | `DistortionBubble` |
| Tracking sphere | mesh 10691561431 (sphere) | 9.3 authored; script sets 16.5 | mid grey | 4 | `DistortionBubbleTrack`, a kick ability, a sealing-box ultimate |
| Lens sphere on a slash | mesh 4729380505 | 17 | white | 15 | A fang/slash ability (animated by a baked track) |
| Mesh-emit "Glass" model | mesh 14425625600 | 0.002 → 36.8 | near white | part transparency 55 → 1 | A rock-barrage ability, two places |
| Mesh-emit sphere | mesh 12205636999, double-sided | 0.1 → End | white | 1 | A flash ability |

Colour is white or light grey in every case. Glass tints refraction slightly by its colour; white keeps the
scene's own colours.

### `DistortionBubble.Fire{CFrame, Size, Duration}`

| Parameter | Default | Meaning |
|---|---|---|
| `CFrame` | required | Centre |
| `Size` | required (Vector3) | Starting size. No default: a missing size errors. |
| `Duration` | required | Seconds to shrink to zero |

Behaviour: clone the pulse sphere, set CFrame and Size, parent to the debris folder, tween `Size` to
`(0,0,0)` over `Duration` with the default easing (**Quad Out**), destroy after a fixed **2 s**.

It **starts large and collapses**. That is the opposite of a shockwave ring. A collapsing lens pulls the
background inward, which reads as air being sucked into the point of impact, and its strongest frame is frame
one, exactly when the hit lands. Quad Out means most of the collapse happens early (half the size is gone by
~29% of the duration), so the distortion is a snap with a soft tail.

The fixed 2 s destroy means `Duration` must stay under 2 s; a zero-size part is invisible anyway, so the slack
costs nothing.

### Sizes and durations seen

No effect module fires `DistortionBubble` by name (it is fired by code outside the extract), so its call-site
distribution is unknown. The equivalent hand-rolled bubbles give the working range:

| Use | Start size | End size | Duration | Easing | Transparency |
|---|---|---|---|---|---|
| Tracking pulse on a moving object | 16.5 | 0 | 0.5 s, repeated every 0.35 s | Quad Out | 4 |
| Sealing-box ultimate, at the slam | 4.1 x 5.2 x 5.0 | 16.6 x 18.5 x 16.4 (**grows**) | 0.39 s | Sine Out | 4 → 1 |
| Rock barrage merge (mesh-emit) | 0.002 | 36.8 (**grows**) | 0.6 s tween inside a 2 s effect | Cubic Out | 55 → 1 |
| Kick wind-up, welded to the leg | authored 0.002, scaled x0.2 | - | - | - | 4 |

So both directions are used:

- **Collapse (big → 0)**: impact, absorb, implosion, "reality snaps back". Strongest on frame one.
- **Expand (small → big, fading)**: shockwave leaving the point. The front must fade as it grows or it ends as a
  hard-edged lens hanging in the air; these fade by tweening transparency toward 1.

Sizing rule that fits all cases: the bubble's diameter is **1.5-2.5x the visible core of the effect it sits
on** (a 16-18 stud bubble on a 6-8 stud impact, a 37 stud one on a boss-scale merge). Smaller than the core and
the particles hide it; much larger and the whole screen swims.

Duration rule: **0.35-0.6 s**. Under 0.2 s the eye does not register refraction; over 1 s it stops reading as
an impact and starts reading as heat haze (which is a valid use: a continuous aura).

### The fade

Glass has no "refraction strength" property. Two levers exist:

- **Size.** A smaller lens bends less of the screen. Shrinking to zero is a complete fade-out with no property
  other than `Size`. This is why the pulse utility animates size only.
- **Transparency toward 1.** In the expanding variants the part's transparency is tweened from a value far above
  1 (4, 9, 55) down to exactly 1. Refraction weakens as transparency approaches 1 from above `(inferred from the
  authored values: every expanding bubble ends at exactly 1 and starts well above it, and the start value varies
  by an order of magnitude between effects, which only makes sense if it changes the look)`. With an ease-out
  tween, a start of 55 spends most of the duration far from 1, so the distortion stays strong and drops away
  only in the last moments; a start of 4 fades more evenly.

### When abilities use it

In the extract: one kick, one sealing ultimate, one boss rock attack, one flash attack, one slash, plus the two
generic utilities. That is 5 of 217 abilities. It is reserved for **the single heaviest beat of a heavy
ability**. Reasons to keep it rare: refraction is a full-screen-space pass, large glass spheres are expensive on
low-end devices, and distortion on every hit stops reading as special.

### Limits

- Glass does not refract other glass, and treats some transparent content inconsistently; test with the
  particles that will sit behind it.
- At low graphics quality levels glass refraction is disabled by the engine and the part draws nothing. That is
  a graceful failure (nothing visible), provided transparency is >= 1. A glass bubble at transparency 0.5 would
  show as a grey ball on low settings.
- Keep `CanCollide`, `CanQuery`, `CanTouch` off and `CastShadow` off; anchor it or weld it.

### Re-implementation

```lua
--!strict
local TweenService = game:GetService("TweenService")

export type BubbleParams = {
	CFrame: CFrame,
	StartSize: number, -- diameter in studs
	EndSize: number?, -- default 0 (collapse)
	Duration: number?, -- default 0.45
	Strength: number?, -- start transparency above 1; default 4
	Parent: Instance?,
}

local SPHERE_MESH = "rbxassetid://0" -- your inverted (inward-facing) sphere mesh

local function makeLens(): MeshPart
	local lens = Instance.new("MeshPart")
	lens.Name = "DistortionLens"
	lens.Material = Enum.Material.Glass
	lens.Color = Color3.new(1, 1, 1)
	lens.Anchored = true
	lens.CanCollide = false
	lens.CanQuery = false
	lens.CanTouch = false
	lens.CastShadow = false
	local pass = Instance.new("Highlight") -- invisible; kept to match the proven setup
	pass.FillTransparency = 1
	pass.OutlineTransparency = 1
	pass.Parent = lens
	return lens
end

-- In production, clone a prebuilt MeshPart template: MeshId cannot be assigned at runtime.
local template: MeshPart = script:FindFirstChild("Lens") :: MeshPart or makeLens()

local Distortion = {}

function Distortion.pulse(params: BubbleParams): MeshPart
	local duration = params.Duration or 0.45
	local endSize = params.EndSize or 0
	local expanding = endSize > params.StartSize

	local lens = template:Clone()
	lens.CFrame = params.CFrame
	lens.Size = Vector3.one * params.StartSize
	lens.Transparency = params.Strength or 4
	lens.Parent = params.Parent or workspace:FindFirstChild("Debris") or workspace

	local goal: { [string]: any } = { Size = Vector3.one * endSize }
	if expanding then
		goal.Transparency = 1 -- an expanding lens must fade or it ends as a hard-edged ball
	end
	local style = if expanding then Enum.EasingStyle.Cubic else Enum.EasingStyle.Quad
	local tween = TweenService:Create(lens, TweenInfo.new(duration, style, Enum.EasingDirection.Out), goal)
	tween.Completed:Once(function()
		lens:Destroy()
	end)
	tween:Play()
	return lens
end

return Distortion
```

---

## 3. DistortionBubbleTrack (distortion wake on a moving object)

### What it does

Leaves a pulsing refraction bubble on a moving object (a projectile, a thrown body, a dashing character) for as
long as the object exists.

`Fire{Object}` loops while `Object` and its parent exist:

1. Clone the tracking sphere (mesh 10691561431, Glass, grey, transparency 4, invisible Highlight child).
2. Anchor it, no collision, size **16.5 studs**, parent to the debris folder.
3. Connect `RenderStepped`: each frame copy `Object.CFrame` to the bubble. Disconnect when the bubble is gone.
4. Tween its size to zero over **0.5 s** (Quad Out); destroy at 0.5 s.
5. Wait **0.35 s**, repeat.

### Why these numbers

- **0.5 s life, 0.35 s period** gives a 0.15 s overlap: there is always at least one bubble alive and for 30% of
  the time two (one nearly gone, one fresh at full size). The distortion never fully drops out, but it visibly
  *pulses* at about 2.9 Hz instead of sitting as a constant lens. A constant lens reads as a glass ball; a pulse
  reads as pressure waves coming off the object.
- **Follow by CFrame on RenderStepped, not by weld.** The bubble is anchored and re-posed after the camera and
  the object have moved, so it never trails a frame behind a fast projectile. A weld would also work for
  physically simulated objects but would add mass and assembly churn; the anchored follower is free and can
  outlive the object by its remaining tween.
- **16.5 studs** on projectiles and bodies of roughly 4-6 studs: about 3x the object. Larger than the pulse rule
  in §2 because the object is moving and the bubble must still enclose it after a frame of travel.
- **Collapsing each time** keeps the strongest distortion at the object's current position; older, weaker
  bubbles are still centred on the object too (they follow it), so there is no trail left behind. If a trail is
  wanted, do not follow: spawn stationary collapsing bubbles along the path.

### Caveats in the source

- The loop yields inside `Fire` for the object's whole life. It must be fired in its own thread.
- There is no distance cull. Add one: at 300 studs a 16-stud lens covers a few pixels.
- It is not stoppable except by destroying the object.

### Re-implementation

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

export type TrackParams = {
	Target: BasePart,
	Size: number?, -- default 3x the target's largest dimension
	Life: number?, -- default 0.5
	Period: number?, -- default 0.35 (must be < Life for continuous cover)
	Range: number?, -- camera cull, default 250
}

local Wake = {}

-- Returns a function that stops the wake early.
function Wake.start(template: MeshPart, params: TrackParams): () -> ()
	local target = params.Target
	local life = params.Life or 0.5
	local period = params.Period or 0.35
	local size = params.Size or math.max(target.Size.X, target.Size.Y, target.Size.Z) * 3
	local range = params.Range or 250
	local running = true

	task.spawn(function()
		while running and target.Parent do
			local camera = workspace.CurrentCamera
			if camera and (camera.CFrame.Position - target.Position).Magnitude <= range then
				local lens = template:Clone()
				lens.Anchored = true
				lens.Size = Vector3.one * size
				lens.CFrame = target.CFrame
				lens.Parent = workspace:FindFirstChild("Debris") or workspace

				local follow = RunService.RenderStepped:Connect(function()
					if target.Parent then
						lens.CFrame = target.CFrame
					end
				end)
				local tween = TweenService:Create(lens, TweenInfo.new(life), { Size = Vector3.zero })
				tween.Completed:Once(function()
					follow:Disconnect()
					lens:Destroy()
				end)
				tween:Play()
			end
			task.wait(period)
		end
	end)

	return function()
		running = false
	end
end

return Wake
```

---

## 4. MeshEmitModule (Start → End mesh animation)

### The idea

Mesh VFX (rings, domes, slashes, cones, spikes, wind spirals) are authored as a **Model with two children named
`Start` and `End`**: the same mesh in its first pose and its last pose. The artist poses both in Studio and sees
exactly where the effect begins and finishes. "Emitting" the model clones `Start` and animates the clone to
`End`'s size, CFrame, mesh scale and decal state while fading it out. No numbers live in code.

This is the mesh equivalent of `ParticleEmitter:Emit`. 66 of 217 modules own 549 such pairs.

### Measured pair statistics (456 pairs with both sizes)

| Quantity | Min | Median | Max |
|---|---|---|---|
| Start largest dimension (studs) | 0.0015 | **6.6** | 443 |
| End largest dimension (studs) | 0.17 | **18.4** | 710 |
| Growth ratio End / Start | 0.07 | **2.7x** | 24,508x |
| Duration (s) | 0.07 | **0.5** | 7 (p10 0.1, p90 1.1) |

- 394 pairs grow, **62 shrink** (14%: implosions, gather-in rings, closing slashes).
- Only 2 start below 0.1 studs. Meshes almost never grow from a point: they are **born at about a third of
  their final size**, already readable on frame one, and expand the remaining 2.7x. Growing from zero wastes the
  first frames on a shape too small to see and makes the motion look like a balloon inflating; starting at a
  visible size makes it look like a wave already in motion.
- The huge ratios are the Glass distortion spheres (0.002 → 37), which are invisible anyway and so can start at
  nothing.

### What `Fire{Model = startPart}` does

`Model` is the **Start part itself** (the name is historical). Steps:

1. If the Start part or its parent is gone, return.
2. Wait up to 0.4 s for a sibling named `End`. If missing, warn and return.
3. Clone Start. Set the clone's transparency:
   - MeshPart: the model's `StartTransparency` (or `Mesh_StartTransparency`) attribute, default 0.
   - A plain part that carries a Decal: transparency 1 (the part is only a carrier for the decal).
4. Parent the clone to the debris folder.
5. Read `Duration` from the model, **default 0.1 s**.
6. Tween the clone to End's `Size` and `CFrame` using `Part_TweenParams` (default **Cubic Out**). If the part
   has no Decal, the same tween also takes `Transparency` to 1. If it has a Decal the part stays as it is and the
   decal fades instead.
7. If both Start and End have a `SpecialMesh`, tween `Scale` to End's scale using `Mesh_TweenParams` (default
   **Sine Out**).
8. If both have a `Decal`: set the clone's decal transparency to `Decal_StartTransparency` (default 0) and
   tween its `Transparency` and `Color3` to End's values using `Decal_TweenParams` (default Cubic Out).
9. Destroy the clone after `Duration`.

`*_TweenParams` is a string `"Style,Direction"` (for example `"Quint,Out"`). Each half is parsed and looked up
in the enum inside a `pcall`; a bad or missing half falls back to the default for that half.

Attribute values in use: see `runtime.md` §5.5. Summary: part easing Cubic Out 78%, mesh-scale easing Sine Out
73%, decal easing Cubic Out 77%; start transparency median 0.7-0.8.

### Why it is built this way

- **Two posed parts instead of numbers.** Rotation, offset and non-uniform scale are whatever the artist
  placed. A slash that should sweep 40 degrees and stretch along one axis is authored by rotating and stretching
  `End`. This is the answer to "why this rotation, why this size": they are chosen by eye in the viewport, and
  the format preserves the choice exactly.
- **Ease Out everywhere.** The mesh covers most of its travel in the first third of the duration, then drifts.
  Fast first frames carry the force; the slow tail gives the eye time to read the final silhouette while it
  fades. Ease In is used only for the shrinking pairs (things being pulled in accelerate toward the centre).
- **Start transparency around 0.7-0.8, not 0.** These meshes are large, usually Neon or textured, and overlap
  the particles. Opaque they would hide the particle core and read as solid geometry; at 0.7 they read as a
  flash of air or light that the particles sit inside.
- **Different easing for size and mesh scale** so the two motions do not land together `(inferred)`.
- **Fade and motion share one duration**, so the mesh is always gone exactly when it reaches its end pose. No
  mesh ever sits finished and visible, which is the usual tell of amateur mesh VFX.
- **Decal-carrier parts.** A flat or curved part at transparency 1 with a Decal lets a texture (a hand-painted
  slash, a ring with a soft edge) be used on a mesh, with colour animated through `Color3`. The part never
  shows; only the decal fades.
- **Default 0.1 s.** If the artist sets nothing, the mesh is an impact flash, the most common use. Longer
  effects must be explicit.

### How abilities trigger it

| Route | Modules | What the script writes |
|---|---|---|
| Auto-fire folder | 28 | Nothing. A folder named `MeshEffects_AutoFire` inside the effect model; the particle emit helper finds it and fires every child model with a `Start`. |
| `EmitMeshes(root)` helper | 4 | One call; fires every descendant part named `Start` whose parent is a Model, in one batched request. |
| Direct request | 3 | `{Type = "MeshEmitModule", Model = someModel.Start}` |
| Embedded emitter library | 14 | Full schema: bezier curves per channel, spin, random initial rotation, flipbook decals, follow-the-host, looping at a `Rate`, nested emits (`EmitOnFinish` children fire when the mesh finishes). |

97 modules `require` the mesh module at the top without using the result: boilerplate copied from a template
file. It is harmless but shows the preferred route is the data-driven one.

Timing: mesh pairs fire **with the particle burst of the same beat** (that is what the auto-fire folder
guarantees). Stagger, when wanted, is `EmitDelay` on the model (5% of models, up to 0.6 s), typically a second,
larger ring 0.05-0.15 s after the first.

### Limits of the simple version (fixed by the library version)

- The clone does not follow a moving host; it is anchored where it was born. Fine for impacts, wrong for an aura
  on a running character. The library adds `SyncPosition`.
- One clone per call; no `EmitCount`, no random rotation, so repeated hits look identical. The library adds
  `MinInitRot`/`MaxInitRot`/`SpreadAngle`. In the simple path, randomise by rotating the *host model* about the
  effect's axis before firing.
- A clone is created and destroyed per emit. The library pools 100 parts.
- Transparency always ends at 1 for non-decal meshes; `End.Transparency` is ignored.

### Re-implementation

```lua
--!strict
local TweenService = game:GetService("TweenService")

local MeshEmit = {}
local rng = Random.new()

local function tweenInfo(model: Instance, channel: string, duration: number, fallback: Enum.EasingStyle): TweenInfo
	local style, direction = fallback, Enum.EasingDirection.Out
	local spec = model:GetAttribute(channel .. "_TweenParams")
	if typeof(spec) == "string" then
		local styleName, directionName = spec:match("(%a+),(%a+)")
		local okStyle, parsedStyle = pcall(function()
			return (Enum.EasingStyle :: any)[styleName]
		end)
		local okDirection, parsedDirection = pcall(function()
			return (Enum.EasingDirection :: any)[directionName]
		end)
		style = if okStyle and parsedStyle then parsedStyle else style
		direction = if okDirection and parsedDirection then parsedDirection else direction
	end
	return TweenInfo.new(duration, style, direction)
end

export type EmitOptions = {
	Parent: Instance?,
	Follow: (BasePart | Attachment)?, -- keep the mesh relative to a moving host
	RandomRoll: boolean?, -- random spin about the Start part's own Y axis
	Scale: number?,
}

-- `model` holds two BaseParts named Start and End.
function MeshEmit.emit(model: Instance, options: EmitOptions?)
	local start = model:FindFirstChild("Start")
	local finish = model:FindFirstChild("End")
	if not (start and finish and start:IsA("BasePart") and finish:IsA("BasePart")) then
		warn(`mesh pair incomplete: {model:GetFullName()}`)
		return
	end
	local opts: EmitOptions = options or {}
	local duration = (model:GetAttribute("Duration") :: number?) or 0.1
	local delay = (model:GetAttribute("EmitDelay") :: number?) or 0
	local scale = opts.Scale or 1

	local function run()
		local clone = start:Clone()
		local decal = clone:FindFirstChildOfClass("Decal")
		local endDecal = finish:FindFirstChildOfClass("Decal")
		local roll = if opts.RandomRoll then CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0) else CFrame.identity

		clone.Anchored = true
		clone.CanCollide = false
		clone.CanQuery = false
		clone.CanTouch = false
		clone.CastShadow = false
		clone.Size = start.Size * scale
		clone.CFrame = start.CFrame * roll
		clone.Transparency = if decal then 1 else ((model:GetAttribute("StartTransparency") :: number?) or 0)
		clone.Parent = opts.Parent or workspace:FindFirstChild("Debris") or workspace

		local goal: { [string]: any } = {
			Size = finish.Size * scale,
			CFrame = finish.CFrame * roll,
		}
		if not decal then
			goal.Transparency = 1 -- motion and fade share one duration
		end
		TweenService:Create(clone, tweenInfo(model, "Part", duration, Enum.EasingStyle.Cubic), goal):Play()

		local mesh = clone:FindFirstChildOfClass("SpecialMesh")
		local endMesh = finish:FindFirstChildOfClass("SpecialMesh")
		if mesh and endMesh then
			TweenService:Create(mesh, tweenInfo(model, "Mesh", duration, Enum.EasingStyle.Sine), {
				Scale = endMesh.Scale * scale,
			}):Play()
		end
		if decal and endDecal then
			decal.Transparency = (model:GetAttribute("Decal_StartTransparency") :: number?) or 0
			TweenService:Create(decal, tweenInfo(model, "Decal", duration, Enum.EasingStyle.Cubic), {
				Transparency = endDecal.Transparency,
				Color3 = endDecal.Color3,
			}):Play()
		end
		task.delay(duration, clone.Destroy, clone)
	end

	if delay > 0 then
		task.delay(delay, run)
	else
		run()
	end
end

-- Fires every mesh pair under `root`. Call it next to the particle emit for the same beat.
function MeshEmit.emitAll(root: Instance, options: EmitOptions?)
	for _, item in root:GetDescendants() do
		if item.Name == "Start" and item:IsA("BasePart") and item.Parent then
			MeshEmit.emit(item.Parent, options)
		end
	end
end

return MeshEmit
```

Note: `Start` and `End` are stored at their authored world positions. Before emitting, the calling module pivots
the *whole effect model* (which contains the pairs) to the cast CFrame; the pairs move with it and their
relative poses are preserved.

---

## 5. Tween (generic property tween by request)

`Fire{Object | Objects, Properties, Duration, EasingStyle?, EasingDirection?, TweenInfo?}`

Two code paths:

| Field | Engine | Step | Default easing |
|---|---|---|---|
| `Object` (single) | A third-party tween library with extra easing curves | Heartbeat | **Sine InOut** |
| `Objects` (array) | TweenService | - | **Quad Out** |

`TweenInfo` may be passed as an array `{duration, style, direction}`. The single-object tween destroys itself on
completion. Different defaults per path is an accident of history; pick one.

Measured (225 calls in 71 modules):

- Duration: min 0.1, **median 0.35**, max 2.5 s. Modes: 0.35 (31), 0.3 (27), 0.5 (25), 0.25 (21), 1.0 (14).
- Easing is left at the default in 93% of calls.
- Properties tweened: `Brightness` 61, `Transparency` 54, `Range` 47, `FillTransparency` 28,
  `OutlineTransparency` 25, `Width0`/`Width1` 19 each, `Scale` 17, `Size` 14, `CFrame` 13, `Volume` 10,
  `TextureSpeed` 9.

So the dominant use is **fading things out**: lights (brightness and range to 0), highlights (fill to 1), beams
(widths to 0), parts (transparency to 1), sounds (volume to 0). The request form exists so a fade can be put in
a batch next to the shake and flash, and so server code can ask for a tween by name.

Why a fade-out is 0.25-0.5 s: shorter than a particle's life so the light is gone before the smoke; longer than
a frame or two so it does not pop.

```lua
--!strict
local TweenService = game:GetService("TweenService")

export type TweenRequest = {
	Target: Instance | { Instance },
	Goal: { [string]: any },
	Duration: number?,
	Style: Enum.EasingStyle?,
	Direction: Enum.EasingDirection?,
	DestroyAfter: boolean?, -- common: fade then delete
}

return {
	Fire = function(request: TweenRequest)
		local info = TweenInfo.new(
			request.Duration or 0.35,
			request.Style or Enum.EasingStyle.Quad,
			request.Direction or Enum.EasingDirection.Out
		)
		local targets = if typeof(request.Target) == "table" then request.Target else { request.Target }
		for _, target in targets do
			if target.Parent then
				TweenService:Create(target, info, request.Goal):Play()
				if request.DestroyAfter then
					task.delay(info.Time, target.Destroy, target)
				end
			end
		end
	end,
}
```

Related: `TweenTransparencies(list, duration)` takes `{instance, value}` pairs; BaseParts get a transparency
tween, Beams and PointLights get `Enabled = value` (they cannot fade through one property). `FadeParts{Model,
Duration}` collects every visible BasePart, Texture and Decal of a character and tweens them to 1 (default
0.25 s). `FadeToTargetTransparency` reads a `TransparencyTarget` attribute per part and builds the tweens but
never plays them, so it does nothing: a bug, do not copy.

---

## 6. EmitParticles and EmitMeshes

`EmitParticles.Fire{Target}` is a four-line request wrapper: if `Target` still exists, run the shared emit
helper on it. It lets the server say "burst this existing object" by name. The helper itself, its attribute
schema and a re-implementation are in `runtime.md` §5 and §9.

`EmitMeshes(root)` is in §4.

Convention at call sites: an effect model is organised into named sub-parts or attachments, one per beat
(`Init`, `Start`, `Hit`, `End`, `Smoke`, `p4`), and the script calls `EmitParticles` on one sub-part per beat.
The emitters under a beat carry their own `EmitDelay` for stagger inside the beat.

---

## 7. Ground debris

All four raycast the ground with the debris folder and the characters folder excluded, and take colour and
material from what they hit: `Terrain:GetMaterialColor(material)` for terrain, `part.Color` for parts. Debris
that matches the ground sells the hit as having broken *this* floor; grey rocks on grass look pasted on.

### PartBits: chunks thrown from the ground

`Fire{CFrame, Amount?, Size?, Speed?, RaycastRange?, EffectType?}`

| Parameter | Default | Seen at call sites |
|---|---|---|
| `Amount` | 6 | 2-5 |
| `Size` (cube edge, studs) | 0.4 | 1-4.4 |
| `Speed` multiplier | 1 | 3-7 |
| `RaycastRange` (studs down) | 5 | 12 |
| `EffectType` | none | "Flame" or "Magma": clones fire particles or a trail onto each chunk |

Behaviour: cull at 300 studs; raycast down; if no ground, do nothing. For each chunk: a cube of `Size` x
0.9-1.1, ground colour and material, random orientation, collidable but in a collision group that passes through
characters, launched along a direction within ±50 degrees of the CFrame's look vector at 25-55 studs/s x
`Speed`. After **1 s** it fades over ~3 s (2.7-3.3) and is destroyed; attached emitters are disabled at the
start of the fade.

Why: real physics gives each chunk a different bounce for free, which particles cannot do. The count is kept
small (6) because physical parts are expensive; particles supply the dust. Call sites raise size and speed and
lower the count for heavy hits: **fewer, bigger, faster** chunks read as heavier than many small ones.

### GroundRocks: ring of tilted slabs

`Fire{Position, Amount?, Size?, Distance?, DespawnTime?, shrink?}`

| Parameter | Default | Seen |
|---|---|---|
| `Amount` (slabs around the ring) | 8 | 3 |
| `Size` (Vector3) | (2,2,2) | (2.5,1.5,2.5) x3, (2.5,2.5,2.5) x2, 0.4-3 |
| `Distance` (ring diameter-ish) | 6 | 2-20, median 9.25 |
| `DespawnTime` | 5 s | - |

Behaviour: cull at 300. Start at a random angle; step `360/Amount` degrees. At each step place **two** rocks
(an outer flat one and an inner steep one) at radius `(Distance/2 + Distance/10) x 0.7-1.15`, found by
raycasting 20 studs down from 10 studs up. Each rock faces the centre and is tilted: the outer by -0.25 to 0.5
rad of pitch, the inner by -1.0 to -0.3 rad (leaning hard away from the blast). Each rock is two parts: a body
(sunk 0.5 stud, dark grey concrete unless the ground is concrete, wood or neon) and a thin **cap** 1.01x wider
and 25% as tall that carries the ground's colour and material. So the slab looks like a piece of the floor
tipped up, with a different material underneath. Sizes vary x1-1.5. After `DespawnTime` both fade over 1 s (Quad
InOut), optionally shrinking to 0.01 over 0.6 s.

Why the cap: the eye reads the top face. Matching only the top and using generic rock below works on any floor,
including textured or patterned ones, at two parts per slab.

Why they appear instantly (no rise tween): they are placed on the impact frame under the dust burst, which
covers the pop.

### CraterRocks: concentric rings that rise

`Fire{Position, Amount?, Size?, Distance?, CraterAmount?, DespawnTime?}`. Defaults: 7 rocks, size 1.257,
distance 6, 1 ring, 3 s. The one caller uses size 2.5, distance 15, 2 rings.

For ring `i` of `CraterAmount`: rock count rises with ring index (`ceil(min(i/n x 1.3, 1) x Amount)`), radius
grows by `1 + 0.96 x (i-1)`, rock scale by `1 + 0.32 x (i-1)`, and tilt flattens (`1.05 / scale` rad). Each rock
is a prebuilt prop model, scaled x0.85-1.15, stretched 0.95-1.33 on one axis, recoloured to the ground (neon
becomes dark grey concrete; top-face Textures on the ground part are copied onto the rock), and it **rises from
5 studs below** to its rest pose over 0.2 s Quad Out while emitting a ground-coloured smoke puff. After
`DespawnTime` it fades over 1 s.

Why the rise: a crater is the ground being displaced over a few frames; 0.2 s of upward motion sells weight.
Outer rings being larger and flatter mimics a real crater lip.

### PartRaise: floating rubble during a charge

`Fire{CFrame, Duration, Rate?, LoopAmount?, Spread?, PartSize?, RaisePosition, PartDuration?}`. Defaults: 10
spawns per second x 3 parts, spread ±40 studs, cube 0.3, part life 3 s. One caller (2-4 studs, rate 2-3, rise
15-40 studs).

Culls at 500 studs. While `Duration` runs, spawns ground-coloured anchored cubes at random points and tweens
each upward by `RaisePosition x 0.7-1.3` while shrinking to zero, spinning and fading over its life. When the
charge ends every live cube is unanchored and dropped, fading over 1 s.

Why: rubble lifting off the floor is the stock signal for "power is gathering". Dropping it at release marks the
moment the charge ends.

### Generic ground sampler

```lua
--!strict
export type Ground = { position: Vector3, normal: Vector3, color: Color3, material: Enum.Material, part: BasePart }

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local function sampleGround(from: Vector3, depth: number, exclude: { Instance }): Ground?
	params.FilterDescendantsInstances = exclude
	local hit = workspace:Raycast(from, Vector3.new(0, -depth, 0), params)
	if not hit or (hit.Instance :: BasePart).Transparency >= 0.5 then
		return nil -- do not sample invisible floors or barriers
	end
	local part = hit.Instance :: BasePart
	local color = if part:IsA("Terrain") then workspace.Terrain:GetMaterialColor(hit.Material) else part.Color
	local material = hit.Material
	if material == Enum.Material.Neon then -- glowing rubble looks wrong
		color, material = Color3.fromRGB(99, 95, 98), Enum.Material.Concrete
	end
	return { position = hit.Position, normal = hit.Normal, color = color, material = material, part = part }
end

return sampleGround
```

---

## 8. PhysicsSparks

`Fire{CFrame | Position, Amount?, Color?}`. Default 7 sparks. 3 callers.

Template: an invisible 0.44-stud ball with two attachments 0.5 stud apart and a **Trail** between them: tex
16892374733 (spark streak), brightness 45, light emission 1, lifetime 0.13 s, width scale 0.6, face camera,
transparency 0 → 1, colour red-orange (overridable).

Each spark is simulated by hand on Heartbeat (no physics engine): start within ±1.5 studs of the origin, heading
horizontally away from it at 17.5-35 studs/s, with a vertical speed that starts between -30 (up) and +10 and
gains 90 studs/s² downward; horizontal speed decays 11.7 studs/s². Each step raycasts along the motion: on a hit
the spark **bounces** (speed x0.7, vertical speed set to launch it upward, heading jittered ±35 degrees), up to
5 bounces. Life cap 5 s; destroyed 0.5 s after ending.

Why hand-simulated: a part with a Trail moved by CFrame is far cheaper than a physics assembly, and bounce count
and damping are controlled exactly. Why a Trail on an invisible part: the trail *is* the spark, a streak whose
length follows speed, so it stretches when fast and shortens as it slows. A particle cannot bounce off geometry.

Use: metal-on-metal clashes and grinding hits where sparks should scatter across the floor. 7 sparks is enough;
it is an accent on top of a particle burst.

---

## 9. Lightning

### LightningBolt (procedural bolt between two attachments)

A public-style lightning-beam class. `Fire{Attachment0, Attachment1, PartCount?, Properties, Sparks?}` creates
a bolt of `PartCount` (default 40 from the request, 30 from the class) neon cylinder segments along a cubic
bezier between the attachments, then copies `Properties` onto the bolt. One global Heartbeat loop animates all
live bolts with Perlin noise. 17 modules create bolts directly from the class; the heaviest users are a sealing
ultimate (25 bolts), two boss effects (11 each) and a ground slam.

Bolt properties and class defaults:

| Property | Default | Meaning |
|---|---|---|
| `Thickness` | 1 | Segment thickness in studs |
| `MinRadius` / `MaxRadius` | 0 / 2.4 | How far segments stray from the curve. The offset is multiplied by an envelope that pins both ends. |
| `Frequency` | 1 | Zig-zags along the length |
| `AnimationSpeed` | 7 | How fast the noise scrolls (0 = a frozen shape) |
| `MinThicknessMultiplier` / `Max` | 0.2 / 1 | Per-segment thickness noise |
| `PulseSpeed` | 2 | How fast the visible pulse travels from end 0 to end 1 (lengths per second) |
| `PulseLength` | 1,000,000 | Length of the visible pulse in bolt lengths. Huge = the whole bolt stays lit. |
| `FadeLength` | 0.2 | Softness of the pulse's ends |
| `ContractFrom` | 0.5 | Brightness below which segments shrink in length instead of only fading |
| `Color` | white | Color3 or a ColorSequence scrolled along the bolt at `ColorOffsetSpeed` 3 |
| `CurveSize0` / `CurveSize1` | 0 / 0 | Bezier handle lengths along each attachment's axis |

The bolt destroys itself when the pulse has passed: lifetime = `(PulseLength + 1) / PulseSpeed` seconds. So a
**strike** is a short pulse moving fast (for example length 0.8, speed 5: about 0.36 s) and a **tether** is the
default near-infinite pulse, destroyed by the caller.

Why segments and not a Beam: each segment can have its own thickness, offset and brightness, and the shape
re-randomises every frame. A textured Beam looks like a scrolling picture of lightning; this looks like
electricity. Cost: 30-40 parts updated per frame per bolt, so bolts are short-lived and few.

### LightningExplosion

`Fire{Position, Size?, NumBolts?, Color?, BoltColor?, UpVector?}`. Culls at 250 studs. Defaults: size 1, 14
bolts.

Builds a burst: three emitters at the centre (a bright spot, a glare sized `30 x size`, plasma sized
`18 x size` at speed `100 x size`; `size` is clamped to 0-1) enabled for **0.2 s**, plus `NumBolts` bolts that
leave the centre within a cone of 65-80 degrees from the up vector (nearly horizontal: they splay outward along
the ground) to points 28-56 x size studs away. Each bolt: 10 segments, thickness 1, frozen shape, pulse length
0.8 at speed 5, fade 0.4, frequency 2, radius up to `4 x size`, with spark branches. The far ends keep moving
outward for the 0.7 s life. The centre emitters' colour is the bolt colour desaturated to 50%.

Why near-horizontal: bolts that hug the ground read as a discharge spreading across the floor and stay inside
the camera frame; vertical bolts leave the top of the screen.

### ElectricArc

`Fire{StartCF, TargetCF, Amount, Color, Life, CurveSize?, Range, Thickness?}`. One caller (6 segments, life 10,
range 60, thickness 5).

A chain of `Amount + 1` **Beams** between attachments spaced along the line and jittered by ±`Range/10` studs.
Each beam: untextured, brightness 5, light emission 0, width `Thickness` (default 0.35), curve size 1. Over a
random life of `Life/20` to `Life/10` seconds the joints drift (Quad Out) and the widths tween to 0.

Cheaper than a bolt (one Beam per segment, no per-frame script) but static in shape: it only thins. Use for
quick arcs between two points where a full bolt is overkill.

---

## 10. Blood

### Blood (physical droplets that leave splats)

`Fire{Position | PartPosition, Direction?, Amount?, Color?, Material?, SpeedMultiplier?}`. Amount defaults to a
random 3-5; callers pass 2-4, and a dismemberment fires it 7 times.

Each droplet is a small unanchored part with a Trail, launched either along `Direction` plus ±0.5 jitter at 5-30
studs/s, or, with no direction, upward at 20-26 with ±45 sideways. A Heartbeat raycast looks ahead by
`velocity x dt x 10`; on the first hit the droplet is hidden and a **splat** part (1.8-3 studs, flat, aligned
to the surface normal, sunk 0.15) is placed and its emitters fired, but only if the droplet travelled more than
1.5 studs (no splat directly under the wound). Droplet and connection are cleaned at 3 s; the splat at 3.6 s.

`Color` and `Material` exist so the same module serves other fluids (ink, energy, sap).

Why real projectiles: blood that lands on the wall behind the target, on the correct surface with the correct
orientation, ties the hit to the environment. The look-ahead of 10 frames places the splat before the droplet
visibly tunnels.

### BloodHit (spray burst)

`Fire(ctx, {Position, Big?})`. Clones a prebuilt attachment (a normal or a heavy variant), gives its slash
streak a random roll, places it at the position on Terrain, emits, destroys at 3 s. Cheap: no physics. This is
the every-hit version; `Blood` is for finishers and heavy hits.

---

## 11. Screen utilities in brief

Numbers and usage are in `camera_screen_lighting.md`.

| Utility | Mechanics |
|---|---|
| `ScreenShakeDT` | One persistent camera-shaker object bound at camera render priority; each request starts a shake instance with magnitude `Intensity x 0.05`, roughness 9, fade-in 0.02 s, position influence 0.55 and rotation influence 0.18 per axis, then fades it out after `Duration`. Optional `Position` + `Range` gate, `FinalIntensity` ramp, `Continuous` (returns a stop function), `Blur` (0 → 10 → 0 over 0.15 + 0.15 s). |
| Shake at a point (shared helper) | Server or client: finds players within `Range` (default 35) of a point and fires `ScreenShakeDT` (defaults 0.25 s, intensity 15) plus an optional `ContrastFlash` to them only. |
| `QuickBlur` | BlurEffect 0 → 10 in 0.03 s, → 0 in 0.06 s, destroyed at 1 s. |
| `ContrastFlash` | ColorCorrection to brightness 0.1, contrast 2, saturation -1, tint grey 163 in 0.1 s; reversed from 0.05 s; destroyed at 0.25 s. |
| `ScreenFlash` (dispatcher function) | Full-screen frame of a colour: fade to `TargetTransparency`, hold, fade out. |
| `FlashEffect` | Long white-out: blur 10, bloom intensity 50 / size 56 / threshold 0.3 and exposure +2.2 over 0.6-0.7 s, hold `dur`, release over 1.2 s, with a rising tone. Guarded so two cannot stack. |
| `BlackWhiteFilter` | ColorCorrection to contrast 0.7, saturation -1.01 over `dur` (default 0.25), hold, back over `dur`. |
| `ScreenEdgeFlash` | HUD vignette image to transparency 0.8 in 0.2 s plus a faint desaturate; replaces any previous one. |
| `HighlightFlash` | Highlight on a character, fill transparency 0.5 → 1 over 0.35 s, no outline, occluded depth mode, destroyed at 0.5 s. |
| `ScreenParticles` | Clones emitters onto a camera-locked holder part, emitting inward from the screen edges; start/stop by id or timed. |
| `Cutscene` | Scriptable camera driven by per-frame CFrame and FOV values relative to a base part, at 60 frames per second x speed, with optional tint filter and letterbox UI. |
| `HapticEffect` | Plays a controller haptic of a named type; destroyed on end. (The settings check is inverted in the source: it plays only when haptics are disabled. Do not copy that.) |
| `DamageNumbers` | Billboard on the target; merges with an existing one by summing damage; random ±1 stud offset; holds 0.5 s then fades and sinks 0.7 studs over 0.5 s. |
| `DestructibleHitEffect` | Highlight fill 0.65 → 1 over 0.35 s on the prop, a material-specific hit sound at pitch 0.9-1.1, and a 13-emitter burst. |

---

## 12. Small helpers worth having

| Helper | Does |
|---|---|
| `AddItemToDebris(inst, t)` | `task.delay(t, destroy)` |
| `SetVFXVisible(root, bool)` | Sets `Enabled` on every emitter, light, beam and trail under root |
| `SetVFXColor(root, color)` | Recolours by layer tags (see `runtime.md` §5.3) |
| `FadeBeam(beam, target, time)` | Lerps a beam's transparency from its first keypoint to `target` |
| `MultiplyParticleSize / Speed(emitter, k)` | Scales a size sequence or speed range; 11 modules use it to scale one effect by a power value |
| `CreateWeldPart(part, cframe)` | An anchored proxy at `cframe` welded to `part`: pins a moving part in place |
| `LightFlash{Object, InTime, InProperties, WaitTime, OutTime, OutProperties}` | Tween a light in, hold, tween out; culled by the light's position |
| `Shockwave{CFrame, Size?, dur?, endCFrame?}` | Legacy ring mesh: grows x2.5 wide and x1.65 tall while fading, linear, 0.475 s, culled at 400 studs |
| `Slash{CFrame, Size?}` | Legacy slash mesh: scales in over 0.1 s, starts fading at 0.065 s |
| `Lines`, `Sparks`, `CircleEffect`, `WindEffect` | Legacy single-mesh accents (speed lines 0.125-0.625 s Cubic; 6 spark slivers 0.15 s; neon ring; wind decal ring 0.35 s) |

The legacy single-mesh functions are superseded by Start/End pairs: they hard-code what the pair format lets an
artist pose.

---

## 13. Rules

1. Default kit for any ability: attribute-driven emit, cloned positional sound, timed destroy, shake at a
   point, fade-out tween. Add other utilities only for a reason.
2. Author mesh VFX as Start/End pairs. Never hard-code a mesh's end size, rotation or offset in script.
3. Start a mesh at roughly a third of its final size (median growth 2.7x), not at zero. Shrink for implosions.
4. Mesh motion and fade share one duration and ease Out. Median 0.5 s; 0.1 s for impact flashes; over 1 s only
   for ultimates and lingering domes.
5. Start large overlapping meshes at transparency 0.7-0.8 so they do not hide the particle core.
6. Put mesh pairs in an auto-fire folder so they trigger with the particle burst of the same beat. Stagger a
   second ring with `EmitDelay` 0.05-0.15 s.
7. Randomise roll about the effect axis on repeated hits so no two look identical.
8. Distortion: white Glass, inverted sphere, transparency above 1, invisible Highlight child, no collision, no
   shadow. Diameter 1.5-2.5x the effect core (3x on a moving object). Duration 0.35-0.6 s.
9. Collapse the bubble (size → 0, Quad Out) for impacts; expand it and tween transparency down to 1 for
   shockwaves. Never leave an expanding bubble un-faded.
10. A tracking distortion pulses: life 0.5 s, period 0.35 s, followed on RenderStepped, with a cull and a stop
    handle.
11. Use distortion on at most the single heaviest beat of a heavy ability (about 2% of abilities use it).
12. Ground debris takes colour and material from a raycast that excludes effects and characters. Neon becomes
    dark concrete. Skip invisible floors.
13. Heavier hit = fewer, larger, faster chunks. Keep physical parts to 2-8 per effect; let particles carry dust.
14. Slabs appear on the impact frame under the dust; crater props rise 0.2 s Quad Out. Debris lingers 3-5 s and
    fades over 1 s.
15. Physical parts go in a collision group that ignores characters, with `CanTouch` and `CanQuery` off.
16. Lightning: segment bolts for strikes (pulse length under 1, speed 5, about 0.35 s) and tethers; beam chains
    for cheap arcs. Splay explosion bolts near the horizontal.
17. Every-hit blood is a particle burst with random roll; physical droplets with surface-aligned splats are for
    heavy hits and finishers.
18. Fade lights, highlights, beams and sounds with a 0.25-0.5 s tween before destroying them.
19. Any utility that loops or yields must run in its own thread and return a stop function.
20. Clone templates; cull by camera distance at the top; schedule the destroy when you create the clone.

**Anti-patterns seen**

- Requiring the mesh module in 97 files that never call it (template boilerplate).
- A fade helper that builds tweens and never plays them.
- A haptics helper whose setting check is inverted.
- Two default easings in one tween utility depending on whether one object or a list is passed.
- A tracking loop with no cull and no way to stop it.
- Legacy single-purpose mesh functions with hard-coded growth factors, next to the pair format that replaced
  them.
- `math.random(a, b)` with non-integer bounds and CFrame angle constructors fed degrees in the arc utility
  (works by accident; the jitter is not what was intended).
- A crater rise gated on `tick() - 0 >= 0.1` (always true): dead code left from a removed delay.

---

## Gaps

- `DistortionBubble` and `DistortionBubbleTrack` are never fired from inside the effect folder, so their real
  call-site sizes and durations are unknown. The ranges in §2 come from the five abilities that hand-roll the
  same technique.
- Why the invisible Highlight is attached to every glass distortion part, and exactly how transparency above 1
  changes glass refraction, could not be verified without running the engine. Both are marked inferred; the
  recipe reproduces the shipped setup exactly.
- The inverted-sphere mesh geometry (15288629614) could not be inspected; "inverted" is taken from the template
  name. Mesh 10691561431 may be a normal sphere.
- The camera-shaker class behind `ScreenShakeDT` is not in the extract; its parameter meanings are those of the
  well-known public shaker with the same call signature.
- Bolt property values at the 17 direct call sites were not tabulated (the decompiled assignments are not
  reliably attributable to a bolt variable).
- `Blood_experimental`, `AudioVisualizer` and `BasicDestructible` were not analysed in depth; none is used by
  ability modules.
- The embedded emitter library's bezier-projectile and procedural shockwave (ring, debris, line) emitters were
  only identified, not studied.
