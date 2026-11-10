# Mesh VFX: cloned, tweened geometry

"Mesh VFX" here means a MeshPart, or a Part carrying a SpecialMesh (usually with a Decal on it), that is cloned at
cast time and animated by changing Size / SpecialMesh.Scale, CFrame, Transparency and decal colour, then destroyed.
It is not emitted as a particle. Meshes give what particles cannot: a real 3D silhouette that reads from every
camera angle (rings, domes, tubes, swirls), exact control over where the edge of the effect is, and perspective.

All numbers come from the scripts in `_study/tmp/mesh/` (`layers.py`, `stats.py`, `meshes.py`, `catalog.py`,
`examples.py`) run over the extracted instance data. Sample: **549 Start/End mesh layers in 64 effect modules, 125
effect groups, 182 unique mesh ids** (1,245 mesh instances in total; 1,073 of them are the Start or End part of a
layer). Companion table: `catalog/mesh_usage.tsv`.

---

## 1. The drive systems

Five ways of driving a mesh exist in the studied system. Two are data-driven and cover almost everything.

| # | System | Where the data lives | Layers / uses | Status |
|---|--------|----------------------|---------------|--------|
| A | Start/End tween module | Model with `Start` + `End` parts and a few attributes | 549 layers can run on it; 101 modules reference it | Workhorse |
| B | Curve emitter (render-stepped) | Same Model, extra `Part_*`/`Mesh_*`/`Decal_*` curve attributes | 313 layers carry its attributes; 29 call sites opt in | Newer, richer |
| C | Baked keyframe tables in code | Lua tables: Size, Offset, Rotation, Lifetime, easing per key | 1 module, 168 tweens | Exported, unmaintainable |
| D | Hand tweens in module scripts | TweenService calls written per effect | 116 modules use TweenService; 43 tween `Size` | For persistent/bespoke meshes |
| E | Dead per-part attributes | `CFrame`, `Roation`, `Size`, `Transparency`, `Duration`, `TimeBeforeReset`, `EmitDelay` on MeshParts | 184 MeshParts | Unused leftovers |

### 1A. Start/End tween module (the workhorse)

**Explorer layout**

```
MeshEffects_AutoFire (Model)          <- container; this exact name makes the shared emit helper fire it
  Shock (Model)                       <- one mesh layer; attributes live here
    Start (MeshPart | Part+SpecialMesh+Decal)   <- how the layer looks at t = 0
    End   (same class, same children)           <- how it looks at t = Duration
  Wind (Model) ...
```

The two parts are the whole animation: the artist poses the first and last frame in the viewport and the runtime
interpolates. That is why the system is good: size, rotation and travel are authored visually, in place, against
the character and the ground, not typed as numbers.

Authored state at rest: every MeshPart layer in the sample is stored with `Transparency = 1` (271 of 271) and 272
of 283 decals are stored with `Transparency = 1`. The templates are invisible in storage and the runtime writes the
visible start value. Why: a template that is accidentally parented into the world, or a clone seen one frame before
its tween starts, never flashes on screen.

**Attributes on the layer Model**

| Attribute | Type | Default in code | Meaning |
|-----------|------|-----------------|---------|
| `Duration` | number | 0.1 | Tween length in seconds, also the lifetime of the clone |
| `StartTransparency` (or `Mesh_StartTransparency`) | number | 0 | Transparency written to a MeshPart clone at spawn |
| `Decal_StartTransparency` | number | 0 | Transparency written to the clone's decal at spawn |
| `Part_TweenParams` | "Style,Direction" | Cubic, Out | Easing for Size + CFrame (+ part Transparency) |
| `Mesh_TweenParams` | "Style,Direction" | Sine, Out | Easing for SpecialMesh.Scale |
| `Decal_TweenParams` | "Style,Direction" | Cubic, Out | Easing for decal Transparency + Color3 |
| `EmitDelay`, `SyncPosition` | number, bool | - | **Not read by this module.** Present because the same Models are also consumed by system B. A caller that wants a delay must wait itself (4 modules do) |

An unknown style or direction name silently falls back to the default, so a typo does not error.

**What the runtime does** (one call per layer, given the `Start` part)

1. Finds the sibling named `End` (waits up to 0.4 s; warns and gives up if missing).
2. Clones `Start`. If the clone is a MeshPart its Transparency becomes the start value. If it is a Part with a Decal
   its Transparency is forced to 1, because the Part is only a carrier and the decal is what is seen.
3. Parents the clone to a debris folder in Workspace.
4. Tweens the clone to `End.Size` and `End.CFrame`. A layer without a decal also tweens `Transparency` to 1 on the
   same tween. So for MeshParts the fade and the growth share one easing curve.
5. If both parts have a SpecialMesh, tweens `Scale` to the End mesh's scale (own easing).
6. If both have a Decal, writes the decal start transparency, then tweens decal `Transparency` and `Color3` to the
   End decal's values (own easing).
7. Destroys the clone after `Duration`.

Consequences a builder must know:

- **CFrame is tweened as a whole**, so rotation takes the shortest arc. A Start/End pair can never show more than
  180 degrees of turn. 41 layers sit at exactly 180 and 39 at about 175: artists push to the limit, and 175 is the
  safe way to say "half a turn in this direction" (at exactly 180 the direction is ambiguous).
- The mesh is spawned at the **authored world CFrame of the template**. The caller moves the container Model to the
  cast position first (pivot the whole effect model, then fire).
- The fade end is fixed at 1 for MeshParts. Only decals can end partly visible (11 of 283 end at 0).
- Out-of-range transparency is allowed and used on purpose (see 2.6).

**How it is fired**

- Explicitly: a module builds a list of `{Type = "MeshEmitModule", Model = <Start part>}` entries and passes it to
  the client effect dispatcher, or requires the module and calls it directly.
- By a helper that walks a container and fires every part named `Start` whose parent is a Model.
- Automatically: the shared particle-emit helper, when given a Model, looks for a child named
  `MeshEffects_AutoFire` and fires every layer in it before emitting the particles. 218 of 549 layers live in a
  container with that name. This is the lowest-friction path: drop meshes next to the emitters and one emit call
  plays both in the same frame.

**Fresh generic implementation**

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function tweenInfoFrom(layer: Model, prefix: string, duration: number, fallback: Enum.EasingStyle): TweenInfo
	local raw = layer:GetAttribute(prefix .. "_TweenParams")
	local style, direction = fallback, Enum.EasingDirection.Out
	if typeof(raw) == "string" then
		local s, d = raw:match("(%a+),(%a+)")
		local okS, vS = pcall(function() return (Enum.EasingStyle :: any)[s] end)
		local okD, vD = pcall(function() return (Enum.EasingDirection :: any)[d] end)
		if okS and vS then style = vS end
		if okD and vD then direction = vD end
	end
	return TweenInfo.new(duration, style, direction)
end

local function playMeshLayer(layer: Model, parent: Instance)
	local startPart = layer:FindFirstChild("Start") :: BasePart?
	local endPart = layer:FindFirstChild("End") :: BasePart?
	if not startPart or not endPart then return end

	local duration = tonumber(layer:GetAttribute("Duration")) or 0.1
	local clone = startPart:Clone()
	local decal = clone:FindFirstChildOfClass("Decal")
	local endDecal = endPart:FindFirstChildOfClass("Decal")

	local goal: { [string]: any } = { Size = endPart.Size, CFrame = endPart.CFrame }
	if decal then
		clone.Transparency = 1 -- carrier only; the decal is the visible surface
	else
		clone.Transparency = tonumber(layer:GetAttribute("StartTransparency")) or 0
		goal.Transparency = 1
	end
	clone.Anchored, clone.CanCollide, clone.CanQuery, clone.CanTouch, clone.CastShadow = true, false, false, false, false
	clone.Parent = parent
	TweenService:Create(clone, tweenInfoFrom(layer, "Part", duration, Enum.EasingStyle.Cubic), goal):Play()

	local mesh = clone:FindFirstChildOfClass("SpecialMesh")
	local endMesh = endPart:FindFirstChildOfClass("SpecialMesh")
	if mesh and endMesh then
		TweenService:Create(mesh, tweenInfoFrom(layer, "Mesh", duration, Enum.EasingStyle.Sine), { Scale = endMesh.Scale }):Play()
	end
	if decal and endDecal then
		decal.Transparency = tonumber(layer:GetAttribute("Decal_StartTransparency")) or 0
		TweenService:Create(decal, tweenInfoFrom(layer, "Decal", duration, Enum.EasingStyle.Cubic),
			{ Transparency = endDecal.Transparency, Color3 = endDecal.Color3 }):Play()
	end
	task.delay(duration, clone.Destroy, clone)
end
```

Improvements over the studied module worth keeping: honour `EmitDelay` inside the player (`task.delay`) so every
caller gets it for free, and set the collision/shadow flags on the clone instead of trusting the template.

### 1B. Curve emitter (render-stepped, the newer system)

A general VFX emitter library that treats any Model with `Start` and `End` BaseParts as a "mesh effect". It reads
the same two parts but drives every property on its own cubic-bezier curve each render step instead of using
TweenService. It is selected by passing a flag to the shared emit call (29 call sites) and it recurses through a
whole effect tree: emitters, beams, trails, mesh layers, spinning models, camera shakes.

**Attributes it reads on the layer Model**

| Attribute | Default | Meaning |
|-----------|---------|---------|
| `Duration` | 1 | Fallback for `EffectDuration` |
| `EffectDuration` | NumberRange(Duration, Duration) | Lifetime; a random value in the range is rolled per emit. Only 7 of 313 layers use a real range |
| `EmitDelay` | 0 | Wait before the layer starts |
| `EmitCount` | 1 | Copies spawned per emit (311 of 314 use 1) |
| `SpreadAngle` | (0,0,0) | Random +-x, +-y degrees of aim applied at the origin per copy |
| `MinInitRot` / `MaxInitRot` | (0,0,0) | Random starting orientation per axis, degrees |
| `Part_RotSpeed_Start` / `_End` | 0..0 | Continuous spin, **radians per second**, lerped over the life on `Part_RotSpeed_Curve` |
| `RotAroundOrigin` | false | false: spin about the mesh's own centre. true: the Start-to-End offset is swung around the origin (orbit) |
| `Part_Transparency_Start` / `_End` | Mesh transparency values | Part transparency over life on `Part_Transparency_Curve` |
| `Mesh_StartTransparency` / `Mesh_EndTransparency` | 1 if Start has a decal, else 0 (both) | Legacy aliases feeding the two above. Note the default is *no fade* |
| `Decal_StartTransparency` / `Decal_EndTransparency` | 0 / 1 | Decal fade; per-decal `Transparency_Start/End/Curve` attributes override |
| `Part_CFrame_Curve`, `Part_Size_Curve`, `Mesh_Scale_Curve` | ease-out bezier | Progress curve for travel, part size, SpecialMesh scale |
| `Speed_Start` / `Speed_End` (+ `Speed_Curve`, `Speed_Duration`) | 1 / 1 | Time scale of the whole layer (slow-motion ramp). 2 of 314 use it |
| `SyncPosition` | false | true: re-read the origin every frame so the mesh follows a moving attachment/part. 8 layers |
| `Flipbook`, `FlipbookFadeOffset` | false, 0 | Treat the Start part's decals as animation frames shown in name order |
| `Enabled` + `Rate` (with a collection tag) | - | Looping mode: re-emit `Rate` times per second while enabled (default 5). 49 layers carry a Rate, median 5, range 1.9-13.3 |

**What it does differently from system A**

- **Origin, then offset.** The origin is the nearest ancestor Attachment's world CFrame, otherwise the Start part's
  CFrame. The motion is the *relative* CFrame from Start to End, lerped from identity. So the same layer can be
  re-aimed (spread), re-rolled (init rotation) and attached to a moving limb without re-authoring.
- **Rotation is no longer capped at 180 degrees.** A random start angle plus a decaying spin speed replaces the
  fixed Start-to-End turn. Typical authored pair: 6-14 rad/s at birth falling to 0-2.4 rad/s at death
  (344-800 deg/s down to 0-140 deg/s). 60 of 313 layers spin this way. The spin sign and axis come from which
  component of the rolled initial rotation is non-zero, so a layer spins only about an axis that has a non-zero
  `MinInitRot`/`MaxInitRot`. In the studied code the rotation is multiplied in twice per frame, so the visible
  speed is double the attribute. Treat the attribute as "tune by eye".
- **Random start angle.** Most common ranges: 0..720 on one axis (43 layers), 360 fixed offset (18), -360..360 (6).
  0..720 is not more random than 0..360; it is the range the tool wrote. Use 0..360.
- **Independent curves per property**, so size can finish early while the fade runs late.
- **Pooled parts.** Plain Parts come from a pool of 100 pre-made anchored, non-colliding parts and are returned on
  finish; MeshParts are cloned (a MeshPart's mesh id cannot be changed at runtime, so it cannot be pooled
  generically). Decal textures are pre-loaded into a hidden cache part so the first play does not pop in late.
- **Children ride along.** Anything inside the Start part (emitters, beams) is emitted from the moving mesh, and a
  child folder named `EmitOnFinish` is emitted when the layer ends (a burst at the end of a travelling mesh).
- Decal colour is blended in a perceptual colour space (Oklab), which keeps a hue shift from dipping through grey.

**Curve format.** Each `*_Curve` attribute is a packed string of 32-bit floats: a list of 2D points
(anchor, out-handle, in-handle, anchor, ...) describing a cubic bezier path whose x is normalised time and whose
y falls from 1 to 0; progress is `1 - y`. The default is the path (0,0) (0.215,0.61) (0.355,1) (1,1), which is the
standard ease-out-cubic bezier. 305 of 313 `Part_CFrame_Curve`, 270 of 271 `Part_Size_Curve` and 124 of 127
`Part_Transparency_Curve` values are that default. So in practice **system B also animates everything on
ease-out-cubic**, and custom curves are rare (about 3%).

**Fresh generic implementation** (single layer, no pooling, standard easing instead of packed curves)

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local rng = Random.new()

export type MeshEmitConfig = {
	duration: number,
	delay: number?,
	initRotMin: Vector3?, initRotMax: Vector3?,   -- degrees
	spinStart: number?, spinEnd: number?,          -- degrees per second about spinAxis
	spinAxis: Vector3?,                            -- local axis, default Y
	transparencyStart: number?, transparencyEnd: number?,
	follow: (() -> CFrame)?,                       -- return the live origin to follow a moving anchor
	easing: Enum.EasingStyle?,
}

local function ease(alpha: number, style: Enum.EasingStyle): number
	return TweenService:GetValue(alpha, style, Enum.EasingDirection.Out)
end

local function emitMeshLayer(layer: Model, parent: Instance, cfg: MeshEmitConfig)
	local startPart = layer:FindFirstChild("Start") :: BasePart
	local endPart = layer:FindFirstChild("End") :: BasePart
	local style = cfg.easing or Enum.EasingStyle.Cubic
	local origin = startPart.CFrame
	local offset = startPart.CFrame:ToObjectSpace(endPart.CFrame) -- relative motion, reusable anywhere
	local axis = cfg.spinAxis or Vector3.yAxis
	local lo, hi = cfg.initRotMin or Vector3.zero, cfg.initRotMax or Vector3.zero
	local spin = CFrame.fromOrientation(
		math.rad(rng:NextNumber(lo.X, hi.X)), math.rad(rng:NextNumber(lo.Y, hi.Y)), math.rad(rng:NextNumber(lo.Z, hi.Z)))
	local t0, t1 = cfg.transparencyStart or 0, cfg.transparencyEnd or 1

	task.delay(cfg.delay or 0, function()
		local part = startPart:Clone()
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
		part.Parent = parent
		local elapsed = 0
		local conn: RBXScriptConnection
		conn = RunService.RenderStepped:Connect(function(dt)
			elapsed = math.min(elapsed + dt, cfg.duration)
			local a = ease(elapsed / cfg.duration, style)
			local speed = (cfg.spinStart or 0) + ((cfg.spinEnd or 0) - (cfg.spinStart or 0)) * a
			spin *= CFrame.fromAxisAngle(axis, math.rad(speed) * dt)
			local base = if cfg.follow then cfg.follow() else origin
			part.CFrame = base * CFrame.identity:Lerp(offset, a) * spin
			part.Size = startPart.Size:Lerp(endPart.Size, a)
			part.Transparency = math.clamp(t0 + (t1 - t0) * a, 0, 1)
			if elapsed >= cfg.duration then
				conn:Disconnect()
				part:Destroy()
			end
		end)
	end)
end
```

Which to use: **A** for one-shot impact layers with at most a half turn (cheap, engine-interpolated, no per-frame
Lua). **B** when the layer must spin more than 180 degrees, follow a moving limb, vary per cast, loop while a state
is active, or carry particles along its path.

### 1C. Baked keyframe tables in code

One large module stores each mesh's animation as a Lua list of keys, each with `Size`, `Transparency`,
`ScalePercentage`, `Delay`, `Lifetime`, `EasingStyle`, `EasingDirection`, `Offset` (CFrame), `Rotation` (CFrame) and
`Color`. Keys play in order: wait `Delay`, start a tween of `Lifetime` seconds to
`current CFrame * Offset * Rotation`, the new Size, Color and Transparency, then wait `Lifetime - 0.1` before the
next key. For a Part+SpecialMesh+Decal the three tweens are split (part CFrame, mesh scale = `Size * ScalePercentage`,
decal fade). Typical key: 0.5 s, Exponential Out, 50 x 12.4 x 50 studs.

Two things worth taking: **multi-key animation** (grow, hold, collapse), which the Start/End systems cannot express
in one layer, and the **0.1 s overlap** between keys, which cancels the previous tween slightly early so the
motion never rests at a key. What not to take: 168 near-identical inline tween calls with numbers buried in code.
If a mesh needs more than two poses, add `Mid` parts to the Model and chain the same player.

### 1D. Hand tweens in module scripts

Used for meshes that are not fire-and-forget: a beam body that grows along its axis while charged, a dome that
stays up for a state, a shockwave whose radius comes from gameplay data, a mesh welded to a weapon. 116 modules
call TweenService and 43 tween `Size`. The most common hand durations are 0.5 s (37 calls), 0.2 s (23), 0.3 s (13),
1 s (12), 0.35 s (11), 0.15 s (10), nearly always with the default Quad Out easing because no style was passed.
One beam module shows the useful pattern: read the growth time from an attribute on the mesh, divide by a speed
multiplier supplied by the caller, and run the fade 1.425 times longer than the growth so the body is still
dissolving after it has reached full length.

### 1E. Dead per-part attributes

184 MeshParts carry number attributes `CFrame`, `Roation` (sic), `Size`, `Transparency`, `Duration`,
`TimeBeforeReset`, `EmitDelay`. Every one is 0 on 183 of them and no script reads any of these names. They are
residue from an earlier authoring plugin; the parts themselves are driven by system A through their parent Model.
Likewise `_EasyMeshEmitData` (347 Models) is that tool's saved panel state as a JSON string, and attribute sets
such as `StartCFrame`/`EndCFrame`/`Lifetime`/`Movement`/`RotationX..Z`/`EasingStyle` (44-54 Models) are never read.
Do not copy them and do not treat them as a third data format. The large `CFrameValue` (16.6k) and `NumberValue`
(8.7k) populations are baked camera cutscene frames (`Frames` and `FOV` folders), not mesh keyframes.

---

## 2. Measured numbers

### 2.1 Construction

| Build | Layers | Share | Material |
|-------|--------|-------|----------|
| MeshPart, no texture | 271 | 49% | Neon 263, ForceField 4, Glass 3, Plastic 1 |
| Part + SpecialMesh + 1 Decal | 249 | 45% | Plastic 247 of the 278 Part layers (carrier is invisible) |
| Part + SpecialMesh + 2-4 Decals | 12 | 2% | stacked textures on one shell |
| Plain Part / SpecialMesh without decal | 17 | 3% | Neon |

Two visual languages, mixed in 72 of 104 multi-layer groups:

- **Neon MeshPart** = a solid glowing volume. Colour is grey or white on 252 of 271 (tinted on 19). The glow comes
  from Neon plus bloom, and the *transparency* sets how hot it reads, not the colour.
- **Decal on a SpecialMesh shell** = a painted texture wrapped on geometry. The Part is transparent; only the decal
  shows. This is how a streaky wind texture, a slash smear or a shock texture gets 3D curvature.
  One shell mesh, 8501563708, is used 330 times in 63 modules with 100+ different textures: it is a radially
  symmetric shell whose axis is local X (X stays near 1.0x while Y and Z grow together; 79 of 86 turning layers
  turn about X).

SpecialMesh facts: 262 of 264 are FileMesh. `VertexColor` is white on 257 and (2,2,2) on 7, so tint is not done
there. A mesh TextureId is set on 1 layer; the texture comes from the Decal. Part size and mesh scale change by the
same ratio on 208 of 264 layers (the tool scales both); the visible geometry follows `Scale`, the Part size only
matters for culling bounds. Median part-size to scale ratio is 22.9.

### 2.2 Duration (seconds)

| Set | n | min | q1 | median | q3 | max |
|-----|---|-----|----|--------|----|-----|
| All layers (`Duration`) | 467 | 0.07 | 0.24 | 0.50 | 0.80 | 7.0 |
| MeshPart layers | 254 | 0.07 | 0.30 | 0.60 | 0.80 | 7.0 |
| Decal-shell layers | 210 | 0.07 | 0.20 | 0.40 | 0.64 | 2.5 |
| Curve system `EffectDuration` | 313 | 0.06 | 0.30 | 0.60 | 1.00 | 2.37 |

Most common values: 0.1 (42), 0.6 (28), 1.0 (26), 0.5 (24), 0.8 (21), 0.4 (20), 0.3 (19), 0.7 (18), 0.2 (18).
Textured shells are about a third shorter than neon volumes: a texture has detail, so it reads fast and looks
static if it lingers; a soft neon volume has no detail and needs time for its growth to be seen.

On 98 of 313 dual-attribute layers `Duration` and `EffectDuration` disagree. Which one plays depends on which
runtime the caller picks, so keep them equal.

### 2.3 Size change, Start to End (ratio = End / Start, of the visible geometry)

| Set | X | Y | Z | largest-axis ratio | smallest-axis ratio |
|-----|---|---|---|--------------------|---------------------|
| All (median) | 2.97 | 2.07 | 3.87 | 4.40 (q1 2.51, q3 7.53) | 1.00 (q1 0.37, q3 2.26) |
| MeshPart (median) | 4.00 | 2.18 | 4.40 | 4.99 (q1 3.33, q3 10.07) | 1.40 |
| Decal shell (median) | 1.20 | 2.18 | 3.59 | 3.99 (q1 1.50, q3 6.67) | 0.84 |

- **Uniform scaling is the exception: 93 of 549 (17%).** 83% scale non-uniformly.
- **254 layers (46%) shrink on at least one axis while growing on another.** This squash is the signature move: a
  ring that widens 4.7x while its height collapses to 0.12x, a tube that shortens to 0.57x while its radius
  grows 5x.
- Only 15 layers shrink on every axis (implosion / gather) and 36 do not change size at all (pure spin + fade).
- Absolute size: largest Start dimension median 6.7 studs (q1 3.3, q3 14.9); largest End dimension median 17.9
  (q1 8.9, q3 28.8). A character is about 5 studs tall, so a typical layer starts body-sized and ends 3-4 bodies
  wide.

### 2.4 Rotation, Start to End

| Bucket | Layers |
|--------|--------|
| No rotation (< 1 degree) | 190 (35%) |
| 1-30 | 24 |
| 30-89 | 76 |
| 90 | 33 |
| 91-179 | 191 (35%) |
| 180 | 35 |

Median over all layers 70.7 degrees; among turning layers the common values are 175-180 (80), 90 (34), 135 (22),
120 (21). Turn axis: local Y on 201, X on 102, Z on 17, mixed on 27. The turn axis is the axis that points at
world-up in 220 of 303 measurable cases: meshes spin like a top about their own symmetry axis, they do not tumble.
Implied angular speed (turn / duration): q1 119, median 193, q3 303 degrees per second.

### 2.5 Travel, Start to End

Median travel 3.7 studs (q1 1.1, q3 8.3); 41 layers do not move. Direction in world space: horizontal 188, down 174,
up 114, none 41, diagonal 32. Travel relative to the mesh's own largest Start dimension: median 0.48, so a typical
layer drifts about half its own size while it grows. Speed: median 9 studs/s (q1 2.9, q3 31.8). Positions are
stored in the pose the artist built, so "down" includes layers authored on a tilted or inverted effect; within
upright ground effects the split is real: rings sink, swirls rise.

### 2.6 Transparency

Start value written at spawn (`StartTransparency`): 0 on 271 layers (mostly decal shells, where it is ignored),
then 0.8 (52), 0.9 (33), 1.0 (33), 0.7 (19), 0.85 (17), 0.5 (17), 0.6 (11). **For neon MeshParts the normal start
is 0.7-0.9, not 0.** A fully opaque neon mesh is a white blob that hides the character and the particles behind
it; at 0.8 it is a veil of light that stacks with the layers under it.

Decal start: 0 on 147, then 0.8 (10), 0.7 (7); end 1 on 272 of 283.

**Out-of-range starts are deliberate.** 11 layers start a decal at -1 or -2 and several parts start at -1, -3 or
-5. Transparency is clamped when drawn but the tween runs on the raw number, so a decal tweened from -2 to 1 stays
fully opaque for the first two thirds of the eased progress and then fades. That is a "hold, then fade" curve from
a single linear tween. With Cubic Out the visible fade happens in the tail, giving a crisp flash that does not
linger. A start above 1 (seen: 50, 55) does the opposite: invisible for almost the whole life, which is a bug or a
disabled layer.

### 2.7 Easing

| Channel | Explicit values (count) | Default when absent |
|---------|-------------------------|---------------------|
| Part size + CFrame | Cubic Out 356, Sine Out 43, Quint Out 25, Quad Out 20, Exponential Out 7, Sine In 7 | Cubic Out |
| Mesh scale | Sine Out 172, Cubic Out 29, Quint Out 17, Quad Out 8 | Sine Out |
| Decal fade + colour | Cubic Out 180, Quad Out 31, Sine Out 13 | Cubic Out |

**Out easing on 98%+.** The mesh does most of its growth in the first third of its life and then coasts. Only 7
layers use an In curve: five are the same 1.35 s ring growing 57x (a late trailing wave that starts slowly and
accelerates away after the fast layers are gone) and two do not scale at all. Quint or Exponential Out is chosen for the
hardest hits: the mesh is nearly full-size by the second frame.

### 2.8 Colour

- Neon MeshParts: grey/white 252, tinted 19. Tinted ones carry the element colour on the first, fastest ring only.
- Decals: 168 of 283 (59%) use an HDR Color3 (a channel above 1). Max channel median 2.35, q3 10; values of 100,
  3,529 and above appear. Anything over about 3 already saturates; the huge numbers just pin the decal at pure
  saturated colour and maximum bloom regardless of lighting. Use 2-10.
- Decal colour changes between Start and End on only 21 of 282 pairs. Fade, do not recolour. When it does change it
  is dark to saturated (black to deep red on a slash), which makes the texture appear to ignite.

### 2.9 Layering and stagger

- Layers per effect group: median 4 (q1 2, q3 5, max 16). Most common counts: 5 (23 groups), 4 (22), 1 (21), 3 (19).
- Unique meshes per multi-layer group: median 3. Layers are different shapes, not copies.
- Distinct durations per multi-layer group: median 3. Longest / shortest duration inside a group: median 2.3x
  (q1 1.65, q3 6.75).
- `EmitDelay` is used in only 11 of 125 groups (values 0.03-0.6 s, most often 0.09-0.1).

**Stagger comes from different durations, not different start times.** Every layer starts on the hit frame and
they peel away one after another: a 0.1 s flash ring, a 0.25 s shock, a 0.5 s swirl, a 1.0 s lingering wind. The
impact frame is maximally dense and the tail thins out by itself.

### 2.10 Pairing with particles

- Only 1 of 549 layers has emitters inside its Start part. Meshes and particles are siblings: the mesh container
  sits beside the Part/Attachment that holds the emitters, and one emit call fires both.
- The particle burst and the mesh layers therefore share frame 0. Typical pairing seen in the dumps: particle flash
  lifetime 0.1-0.14 s matches the fastest mesh ring (0.1-0.15 s); smoke/wind particles of 0.4-1.0 s match the
  longest swirl mesh.
- Colour roles are split: meshes are white/grey structure, particles and the HDR decals carry the hue. A coloured
  neon mesh is usually the single innermost ring.

---

## 3. Mesh families

Families are assigned per mesh id from instance names, falling back to proportions (`catalog.py`; the column
`family_guess` in the TSV). The meshes cannot be viewed in the extract, so the shape words are inferences from names
and aspect ratios.

| Family | Layers | Wide-axes ratio (median) | Thin-axis ratio (median) | Turn (median) | Travel (median) | Duration (median) | Build |
|--------|--------|--------------------------|--------------------------|---------------|-----------------|-------------------|-------|
| Decal shell | 185 | 2.4x | 4.3x (radius; axis length ~1x) | 38 deg, 36% static | 4.0 studs, down/horizontal | 0.35 s | Part+SM+Decal, HDR decal |
| Wind swirl | 179 | 3.4x | 3.2x | 135 deg, 8% static | 1.9 studs, up 65 / down 58 | 0.70 s | Neon MeshPart 76%, start 0.7-0.9 |
| Ring / shockwave | 100 | 4.2x | often collapses (0.04-0.2x) | 0 deg, 73% static | 6.3 studs, horizontal | 0.40 s | Neon MeshPart 84% |
| Cylinder / pillar | 13 | 5.6x | 1.0x | 19 deg | 3.8 studs, up | 0.70 s | Neon MeshPart, start 0.9 |
| Sphere / dome | 8 | 3.0x | 2.5x (slightly squashed) | 0 deg | 2.9 studs, down | 0.49 s | ForceField or Glass |
| Crescent / slash | 8 | 1.0x | 1.0x | 89 deg | 0 | 0.37 s | Part+SM+2-4 Decals |
| Unclassified volumes | 56 | 3.9x | 1.9x | 60 deg | 5.1 studs | 0.65 s | Neon MeshPart |

Spikes/shards and ground crack/puddle meshes exist in the catalog (17 and 5 mesh ids) but are not Start/End
layers: they are placed and hand-tweened or physically thrown (see Gaps).

### 3.1 Ring / shockwave

- **Size.** Radius grows 4-5x (q1 2.2, q3 8.3; big blasts 15-20x); the axis that gives the ring its height
  collapses to 0.04-0.2x in the classic case. Why: a ring that keeps its height reads as a growing wall; a ring
  that flattens as it spreads reads as energy spending itself across the ground. The collapse also makes the mesh
  thinner exactly when it is largest, so it stops covering the scene.
- **Rotation.** None on 73%. A featureless ring looks identical when turned, so rotation buys nothing. Tilt it
  instead: the ring's axis is aligned to the hit direction (flat on the ground for a slam, upright facing the
  camera for a punch).
- **Position.** Travels 6 studs horizontally (median) along its own axis for directed hits, i.e. the ring is pushed
  down the punch line while it opens. Ground rings drift down 1-4 studs so the lower rim sinks into the floor: the
  eye sees a flat disc on the ground and the pop-in/out of the rim is hidden below the surface.
- **Time.** 0.2-0.4 s typical, the shortest family apart from flashes. It is the first read of an impact and must
  be gone before the follow-through.
- **Material / transparency.** Neon, start 0 for the first hard ring, 0.5-0.9 for echo rings. Cubic Out; Quint Out
  for the hardest hits; Sine In only for one slow (1.35 s) trailing ring that accelerates outward.

### 3.2 Wind swirl / spiral

- **Size.** Near-uniform horizontal growth 3-5x; height 0.9-3x. Two variants: *opening* (wide axes 3.3x, height
  0.87x: a low skirt of air thrown outward) and *rising funnel* (wide axes 0.2-0.5x, height 2.5-3x: the swirl
  tightens and climbs, used for launches and upward kicks).
- **Rotation.** The defining property: median 135 degrees, 92% rotate, about the vertical symmetry axis. Why: the
  mesh has visible streaks; turning them is what makes it read as moving air instead of a static sculpture, and it
  hides that the mesh is the same in every cast. 135-175 degrees in 0.5-0.8 s is 190-300 deg/s. Stack two swirls
  turning the same way at different speeds (for example 135 degrees in 0.45 s over 180 in 0.75 s) and the pair
  never visually locks. Counter-rotating one layer is used when the effect should look turbulent, not directed.
- **Position.** Small: 1.9 studs median. Rising swirls go up 1-4 studs (lift); skirts drop 0.2-2 studs so their
  base stays in the ground.
- **Time.** 0.45-1.0 s, the longest family. It is the tail of the effect.
- **Material / transparency.** Neon grey-white, start 0.7-0.9. Never 0: it is a secondary layer.

### 3.3 Decal shell (textured tube / cone / disc)

- **Size.** Along its axis roughly unchanged or shrinking (0.5-1.0x); radius 3.8-7x. A long thin tube that becomes
  a short wide ring is a trumpet flare: it reads as a burst leaving a point and opening. Reverse it (radius 0.2x,
  length 4-9x) and it is a streak of speed lines converging on a target.
- **Rotation.** 36% static, otherwise a roll about its own axis (79 of 86). With the curve system: random start
  roll 0-360 plus a spin of 6-14 rad/s decaying to 0-2. Why: the texture is painted streaks; rolling it animates
  the streaks around the axis and the random start means two casts never show the same streak in the same place.
- **Position.** Pushed 4 studs along its axis (median), away from the hit.
- **Time.** 0.1-0.35 s for shock textures, up to 1-2.3 s for big lingering wind textures.
- **Material.** Plastic carrier at transparency 1; decal HDR 2-10; decal start 0, or negative for hold-then-fade.

### 3.4 Sphere / dome

- **Size.** 3x on the wide axes, 2.45x in height: the dome ends 20% flatter than it started. A perfectly uniform
  sphere looks like a balloon; a slight squash makes it sit on the ground like a pressure dome.
- **Rotation.** None (a sphere shows no rotation). **Position.** Sinks 2-10 studs while growing, so more than half
  of it ends below the floor: what is left visible is a dome, and its equator (the widest, most obvious edge) is
  hidden.
- **Material.** ForceField (animated fresnel rim, transparent centre) or Glass (refraction). Neon would be a solid
  white ball. Start 0 or 0.9, 0.3-0.6 s.

### 3.5 Cylinder / pillar / beam body

- **Size.** Radius 5-13x with length 1x for a blast column that swells; or length only for a beam that extends.
  Start radius is tiny (under 1 stud) so the first frames are a thin line: the eye reads "a line appeared, then it
  became a pillar".
- **Rotation.** 20-150 degrees about its length. **Position.** Up 1-2.5 studs. **Time** 0.5-0.8 s, start 0.85-0.9.

### 3.6 Crescent / slash

- **Size.** Unchanged (1.0x). The slash shape is the read; scaling it would smear the blade line.
- **Rotation.** 41-131 degrees (median 89) about the axis normal to the blade plane, i.e. the crescent sweeps along
  the swing arc. This is the motion. **Position.** None: it stays where the blade passed.
- **Time.** 0.3-0.45 s. **Build.** 2-4 stacked decals on one shell (dark core, coloured body, bright edge), some
  shifting from black to deep red.

### 3.7 Spikes, shards, ground cracks

Not Start/End layers in this system. Rock and ice meshes are positioned by script, moved by hand tweens or physics, and use
real materials, not Neon. Ground decals and puddle meshes are placed flat and faded. Their motion was not measured
here (see Gaps); use the rocks/debris reference for numbers.

---

## 4. Worked examples

Numbers are Start to End. "t0" is the start transparency; every layer ends at 1 unless stated.

**1. Upward launch, start-up group (5 layers).** A kick that throws the target up.
- Ground ring, neon grey: 18.0 x 1.4 x 18.1 to 3.9 x 4.4 x 3.9 (0.22x wide, 3.1x tall), rises 8.7 studs, 0.35 s.
  A wide flat disc that contracts and climbs: the ground's energy is gathered and sent up the kick line. It is the
  only layer that shrinks, which is why it reads as the cause.
- Swirl skirt: 3.3 x 2.0 x 3.3 to 16.7 x 3.6 x 16.7 (5.1x wide), 178 degrees about vertical, rises 0.4, t0 0.85.
- Flash spin: 4.2 x 4.7 x 4.1 to 16.3 x 0.7 x 15.8 (3.8x wide, 0.15x tall), 180 degrees, sinks 2.3, 0.36 s, t0 0.95.
  Nearly invisible on purpose: it only brightens the area for a third of a second.
- Textured wave shell, HDR white x2.6: radius 1.84x, height 0.57x, 106 degrees, sinks 5.9, 0.2 s.
- Rising funnel: 11.2 x 3.4 x 8.4 to 3.8 x 8.7 x 2.8 (0.34x wide, 2.5x tall), 106 degrees, rises 4.2, 1.3 s, t0 0.86.
  The longest layer points where the target went. Durations 0.2 / 0.35 / 0.36 / 1.3: three fast layers sell the
  hit, one slow layer holds the direction.

**2. Heavy beam, muzzle blast (15 layers, the largest group).** Durations fan out 0.2, 0.3, 0.4, 0.5, 0.55, 0.55,
0.65, 0.75, 1.0, 1.0, 1.0, 1.0, 1.25, 1.25, 1.25 s.
- First ring, tinted blue (#4089ff), opaque: 6.5 x 19.6 x 6.5 to 65 x 65 x 65 (9.9x), pushed 78.7 studs down the
  beam axis in 0.2 s (390 studs/s). The only saturated, opaque mesh, and the fastest: it is the impact frame.
- Second ring, white, t0 0.5: 24 x 32 x 24 to 121 x 5 x 121 (5x wide, 0.16x thick), pushed 95.9 studs, 0.3 s.
- Shock disc: 3.4 to 93.5 studs (27x uniform), no travel, 0.4 s, t0 0.25. It stays at the muzzle to mark the origin.
- Late layers, t0 0.8-0.9, Quint Out, 1.0-1.25 s: 45 x 7 x 45 to 172 x 0 x 172 (3.8x, height to zero), pushed 77
  studs; two wind tubes that *narrow* to 0.45x while lengthening 2-2.5x and travelling 105-115 studs with a 75
  degree roll. Narrowing tubes following the beam read as air being dragged along behind it.
- Why 15: the effect covers 100+ studs; each ring marks a distance along the path so the eye can judge the scale.

**3. Charge-up swirl (3 layers).** Before the same beam.
- 1.0 x 2.9 x 1.0 to 24.4 x 10.9 x 24.4 (25x wide, 3.8x tall), 132 degrees, rises 1.0, 0.15 s, t0 0.8.
- Two larger swirls: 12x and 8x wide, 175 degrees each, 0.45 s, t0 0.8.
- A 25x growth in 0.15 s from a 1-stud seed is an explosion outward from the hand; the two slower half-turn layers
  keep the air moving for another 0.3 s. All start at 0.8 because the charge glow particle must stay readable.

**4. Spinning slash, 360 degrees (curve system, 4 layers).**
- Two textured shells, HDR x10: radius 3.8x in 1.3 s, and length 0.47x in 1.0 s; random start roll 0-720 about X,
  spin 6-8 rad/s decaying to 0-2.
- Two neon volumes: 3.8 x 1.7 x 3.1 to 18.0 x 2.4 x 17.4 (4.8x / 1.4x / 5.6x), 0.6 s, and a funnel 9.6 x 3.7 x 9.7
  to 4.8 x 9.6 x 4.8 (0.5x / 2.6x), 0.8 s; random start yaw, spin 6-7 rad/s to 2; t0 0.9.
- Why the curve system: the attack is a full turn. A Start/End CFrame tween cannot exceed 180 degrees, so
  continuous decaying spin is the only way to show several revolutions that slow as the swing ends.

**5. Rising punch, hit group (11 layers) with real delays.**
- t = 0: shock ring 2.3 x 1.3 x 2.3 to 11 x 0.1 x 11 (4.7x, 0.12x), sinks 3.9, 0.25 s, opaque. ForceField dome
  5.8 to 17.4 x 14.1 x 17.4, sinks 2.3, 0.31 s, t0 0.9.
- t = 0.05: neon spike 5.2 x 4.8 x 5.1 to 0.8 x 9.6 x 0.8 (0.16x wide, 2x tall), rises 7.9, 0.22 s.
- t = 0.09 / 0.10: two HDR blue shells, 0.4 s and 0.175 s, one rising 10.7 studs.
- t = 0.25: swirl 4.4 x 4.5 x 4.2 to 8.8 x 0.9 x 8.9, 109 degrees, 0.23 s, placed 14.5 studs up.
- t = 0.35: shell 43.7 x 3.2 x 3.2 to 24.9 x 23.2 x 23.2 (length 0.57x, radius 7.3x), 0.13 s, 10 studs up.
- The delays climb with height: 0 at the fist, 0.25 s at 14 studs, 0.35 s at the top. The meshes trace the fist's
  path upward at about 40 studs/s. This is the one situation where `EmitDelay` beats duration stagger: when the
  effect must travel through space in sequence.

**6. Ground break (4 layers).**
- Shock ring: 3.6 x 14.0 x 3.6 to 72.5 x 0.7 x 72.5 (20x wide, 0.05x tall), sinks 13.9, 0.35 s, Quad Out, opaque.
  It starts as a 14-stud column and ends as a 72-stud floor disc: a pillar slammed flat.
- ForceField dome: 26.7 to 80.5 x 65.5 x 80.5 (3x / 2.45x), sinks 10.7, 0.56 s.
- HDR blue shell: length 0.32x, radius 6.7x, 137 degree roll, sinks 9.4, 0.44 s, Sine Out.
- Wind shell: length 0.56x, radius 4x, 90 degree roll, 2.3 s, Quad Out. Five times longer than the rest: the dust
  settling.
- Everything sinks 8-14 studs. The group is authored high and driven into the ground so every layer finishes with
  its widest edge at or below floor level.

**7. Jump take-off swirl stack (4 layers, all white neon).**
- 5.6 x 1.5 x 5.4 to 18.7 x 5.6 x 18.3 (3.4x), 135 degrees, 0.45 s, t0 0.8.
- 6.3 x 1.7 x 6.1 to 19.7 x 6.3 x 19.7 (3.1x), 135 degrees, 0.55 s, t0 0.85, darker grey.
- 5.4 x 2.2 x 5.4 to 17.9 x 1.9 x 17.9 (3.3x, 0.87x), 180 degrees, 0.75 s, t0 0.9.
- Funnel 15.5 x 1.7 x 14.9 to 2.8 x 4.9 x 2.7 (0.18x / 3x), 175 degrees, rises 3.4, 0.8 s, t0 0.7, Quad Out.
- Same origin (within 0.1 stud), three near-identical skirts. Longer layer = more transparent (0.8, 0.85, 0.9) and
  more turn. The fade order is built into the start values, so the stack thins smoothly. The single contracting
  funnel is the most opaque (0.7) because it is the directional read.

**8. Fire-punch muzzle (10 layers).**
- HDR red shell: length 0.08x, radius 6.05x, pushed 11 studs, 0.1 s, decal start -2. Second copy: 13 studs, 0.2 s.
  The -2 start keeps the shock texture at full strength for most of its 0.1 s and then cuts it. A 0.1 s layer that
  faded linearly would be half-gone on the only frames it exists.
- Red neon ring (#ff4949): 3.1 x 3.8 x 3.1 to 15.7 x 0.2 x 15.7 (5x, 0.05x), pushed 7.3 studs, 0.25 s, Quint Out.
- Grey ring: 2x wide, 0.04x thick, 4.7 studs, 0.3 s, t0 0.9.
- Volume: 4.8x / 10.3x / 5.6x over 0.82 s with random yaw and spin 8.5 to 2.4 rad/s, travelling 17.5 studs.
- Push distance scales with speed: 13 studs in 0.2 s, 7.3 in 0.25 s, 4.7 in 0.3 s. Faster layers go further, so
  the rings spread out along the punch line instead of stacking.

**9. Slash arc (5 layers, all scale 1.0x).**
- Crescent shell with 3 stacked decals: 131 degrees about the blade-plane normal, 0.3 s.
- Two flat textured shells (one white, one grey #878787): 118 degrees, 0.4 s.
- Dark slash, 4 decals from black to deep red (#b40000): 89 degrees, mesh thickness 1.22x, 0.4 s.
- Small sparkle shell: 98 degrees, 0.5 s.
- Nothing grows or moves. The whole animation is rotation along the swing plus fade, 0.3-0.5 s. A slash is a
  record of where the blade was; growing it would move the cut.

**10. Gun burst (4 layers, forward cone).**
- Shell: scale 0.41 x 0.12 x 0.12 to 1.90 x 0.33 x 0.37 (4.6x long, 2.8x wide), pushed 24 studs forward, 0.25 s.
- Shell: 6.6x long, 3.5x wide, 22 studs, 0.3 s. Both with HDR white x1.4-2.2 textures.
- Neon swirl 1.9 x 13.2 x 1.8 to 18.4 x 49.8 x 18.5 (9.9x / 3.8x), 18 studs, 0.4 s.
- Neon swirl 10.3 x 6.6 x 10.3 to 20.5 x 73.7 x 20.8 (2x wide, 11x long), 17.6 studs, 0.28 s.
- Here length grows more than width, the opposite of an impact: a projectile effect stretches along its travel
  axis, an impact spreads across it.

**11. Kick sweep with looping textured wind (curve system, 7 layers).**
- Five copies of the same shell at slightly different sizes (0.21 to 0.27 scale): length 1.2x, radius 0.77x, 38
  degrees, lifetimes 0.17 / 0.37 / 0.50 / 0.83 s, random roll 0-720, spin 14.4 rad/s decaying to 1.2, HDR x100
  white plus one black copy.
- Flash ring: 0.9 x 4.0 x 0.9 to 14.5 x 0.7 x 14.5 (15.8x, 0.17x), 0.07 s.
- The black copy under the white ones gives the wind a dark edge so it reads against bright sky as well as dark
  floor. Same mesh five times is acceptable here only because each copy has a different random roll and life.

**12. Finisher burst (10 layers), duration ladder.**
- 0.12 s: ring 5.7 to 14.6-15.3 (2.6-2.9x), sinks 6.5, t0 0.8; small swirl decal 144 degrees; wind shell.
- 0.25 s: swirl 1.5 x 2.9 x 1.8 to 9.9 x 19.9 x 12.0 (6.6x uniform), 90 degrees, t0 0.8; HDR blue shell radius
  5.7x, decal start 0.95 (a faint afterglow only).
- 0.4 s: pillar 0.8 x 2.0 x 0.8 to 10.7 x 16.4 x 10.7 (12.7x / 8x), 148 degrees, rises 1.9, t0 0.85; red shell
  sinking 10 studs.
- Ladder 0.12 / 0.25 / 0.4 is close to doubling. Each rung is a different shape (ring, swirl, pillar), so the
  effect changes silhouette as it ages: flat, then round, then tall.

**13. Charged beam body (hand tween).** Three coincident MeshParts of one mesh, 25.4 x 25.4 x 98.7: a ForceField
shell in saturated red, a Neon red core at transparency 0.45, and a white Neon inner. Growth time is read from an
attribute and divided by the caller's speed factor; the fade runs 1.425x that time and stops at 0.5 instead of 1
when a flag says the beam should persist. Three materials on one silhouette give a rim, a body and a hot centre
without any texture.

---

## 5. Rules

1. **Author two poses, not numbers.** Build each layer as a Model with `Start` and `End` parts posed in place
   against a rig and the floor. Put the timing on the Model as attributes.
2. **Store templates invisible** (part and decal Transparency 1) and write the start value at spawn.
3. **Scale non-uniformly.** Pick the axis the energy travels across and grow it 3-5x (2.5x at least, 10-20x for big
   blasts); hold or collapse the other. Uniform growth is for domes and flash discs only.
4. **Collapse the thin axis of rings to 0.05-0.2x** so they are thinnest when largest.
5. **Start small relative to the body, end 3-4 bodies wide**: start 3-15 studs, end 9-29 studs for a normal ability.
6. **Ease Out, Cubic by default.** Quint/Exponential Out for the hardest hits. In-easing only for a slow trailing
   wave that should accelerate away (7 of 549 layers).
7. **Durations: 0.1-0.25 s flash layers, 0.3-0.6 s body layers, 0.7-1.3 s tail layers.** Give every layer in a
   group a different duration, roughly doubling up the ladder, with the longest 2-3x the shortest at minimum.
8. **Start all layers on the hit frame.** Use `EmitDelay` only when the effect must progress through space
   (0.05-0.35 s steps that follow the motion).
9. **Rotate anything with streaks, never plain rings.** Swirls: 90-180 degrees about their symmetry axis over the
   life (120-300 deg/s). Use 175, not 180, to fix the direction. Need more than half a turn: use continuous spin
   that decays to under a quarter of its start speed.
10. **Randomise the start roll** (0-360) of textured and streaked meshes when the runtime allows it.
11. **Neon volumes start at 0.7-0.9 transparency.** Only the single first ring may be opaque. The longer a layer
    lives, the more transparent it starts.
12. **Keep meshes white or grey; put the hue in HDR decals (2-10x) and particles.** At most one tinted neon ring.
13. **Fade, do not recolour.** If the colour changes, go dark to saturated.
14. **Use a negative start transparency (-1 to -3) for hold-then-fade** on layers under 0.25 s.
15. **Move every layer.** Half its own size is typical. Rings and domes sink 1-4 studs into the ground (more for
    big slams); swirls and pillars rise 1-4 studs; directed layers are pushed along the attack line, faster layers
    further.
16. **Sink domes past their equator** and squash them about 20% in height.
17. **Slashes do not scale or travel**: rotate 40-130 degrees along the swing and fade in 0.3-0.5 s.
18. **Mix shapes: 3-5 layers, at least 3 different meshes**, at least one textured shell and one neon volume.
19. **Mesh layers and particle bursts fire in the same call**; match the fastest ring to the particle flash
    (0.1-0.15 s) and the longest swirl to the smoke (0.5-1 s).
20. **Clones are anchored, non-colliding, non-queryable, shadowless, parented to a debris folder and destroyed at
    the end of their duration.** Pool plain Parts if the effect loops.
21. **Keep one source of truth for time.** If a Model carries both `Duration` and `EffectDuration`, keep them equal.

### Anti-patterns seen

- **Dead attributes left on parts** (`Roation`, `TimeBeforeReset`, `_EasyMeshEmitData`, unread `StartCFrame` sets):
  184 MeshParts and 347 Models carry data nothing reads. They mislead whoever opens the asset next.
- **Two timings on one layer**: 98 layers where the tween runtime and the curve runtime would play different
  lengths.
- **Attributes one runtime ignores**: `EmitDelay` and `SyncPosition` are set on Models that are fired through the
  tween module, which reads neither; the authored delay silently does nothing.
- **Absurd HDR values** (100, 3,529, 3.5 million) where 3-10 gives the same picture.
- **Start transparency above 1** (50, 55): the layer is invisible for nearly its whole life.
- **Zero-size Start parts** (ratios in the tens of thousands): the first frame is degenerate and the growth curve
  is all spent before the mesh is visible. Start at 5-30% of the end size.
- **Keyframes baked into code** as 168 copied tween calls.
- **Opaque uniform sphere in Neon**: reads as a white ball. Old/legacy assets do this; newer ones use ForceField
  or Glass with a squash.
- **Rotation rolled as 0-720** where 0-360 is the same distribution.
- **Hand tweens with no easing style** (dozens of `TweenInfo.new(0.5)`): they default to Quad Out by accident, not
  by choice.

---

## Gaps

- **Mesh shapes are inferred.** The extract has ids, sizes and names but no geometry; family labels come from
  instance names and proportions. 42 of 182 ids could not be labelled. The lead session's thumbnails should
  confirm or correct `family_guess`.
- **Unique id count.** The brief said 565; the data under the client effect root has 182 distinct MeshId values
  (including 2 built-in SpecialMesh types), later corrected by the lead to 180.
- **Custom bezier curves are unreadable.** The packed float strings were damaged by text encoding in the extract
  (bytes above 127 replaced). The default curve was recovered from code; the ~3% custom curves were not.
- **Rotation is measured as shortest arc.** For tween-driven layers that is what plays. For curve-driven layers the
  true turn depends on random start angle and spin speed, and the studied runtime applies the spin twice.
- **Ground reference.** Stored positions are arbitrary world coordinates. "Sinks / rises" is the Start-to-End
  delta and the offset inside the group, not a measured height above the floor at cast time.
- **Which runtime actually plays each dual-attribute layer** was resolved per module (does its script pass the
  curve flag), not per call site.
- **Spikes, shards, rocks, ground cracks** are script-placed and physics-driven here; they were counted in the
  catalog but their motion was not measured in this study.
- **Per-call delays in scripts** (a `task.wait` before firing a mesh container) were not extracted, so cross-group
  timing against the animation is not covered here.
- **Mesh-to-particle colour matching** is described from sampled groups, not measured across all 125.
