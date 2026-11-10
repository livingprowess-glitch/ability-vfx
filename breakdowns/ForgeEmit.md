# ForgeEmit - attribute-driven client emit runtime

Not an ability. ForgeEmit is the runtime half of an attribute-driven VFX authoring tool: artists build effects
from ordinary instances (emitters, beams, Start/End mesh models, tagged parts and values), configure every
timing and curve through **attributes**, and one call, `emit(root)`, plays the whole tree. This file documents
its API, every attribute and tag it reads, how it differs from the plain emit helper, and the scripting
techniques worth reusing. Structure is adapted: there is no timeline or particle stack of its own.

Size: 589-line entry module plus 23 child modules (5,347 lines total, of which 1,225 are a bundled Promise
library). Instances: 26 (all ModuleScripts and folders, no art).

Used by: 14 effect modules pass `{ ForgeEmit = true }` to the shared emit helper (29 call sites), among them
360Slash, 360Lightning, ArmDetach, DefaultBladeSnap, HeiligVerbegun, Schlagen, UpwardsKick, Tenran, FalseCutter
and BaseFinisher.

## 1. Where it sits

- The shared emit helper requires ForgeEmit at load and calls its `init()` once (client and server).
- `Shared.EmitParticles(target, { ForgeEmit = true })` on the client calls `ForgeEmit.emit(target)` instead of
  the plain walker. On the server the call is replicated to clients the same way as a plain emit; the server
  never plays effects.
- After `init` the runtime is also published as `shared.vfx`, which the handlers use to emit nested content
  (children of a mesh clone, a debris part, a bezier particle).

## 2. API

| Function | Behaviour |
|---|---|
| `init()` | Idempotent. Server or Studio plugin: registers collision groups (retries up to 5 times with growing waits): `ForgeDebris` (does not collide with itself), `ForgeMouseIgnore` (does not collide with `StudioSelectable`). Client: builds a pooled part cache (100 invisible anchored parts in a protected folder `DO_NOT_REMOVE_ForgeSharedPartCache` under the debris folder), a texture-preload cache (300 Decals on a hidden part `DO_NOT_REMOVE_ForgeTextureCache`), initialises the camera shake, bezier and shockwave handlers with the part pool, and starts watching two CollectionService tags (`LoadVFXTextures`, `ConstantVFX`). |
| `deinit()` | Runs every cleanup in the global scope, unbinds the camera shake and handlers, clears `shared.vfx`. |
| `emit([scale: number], ...roots)` | Plays every root and its descendants. Optional first number scales mesh sizes and beam widths. Returns `{ Finished = Promise }` that resolves when every spawned piece has finished. Errors if `init` has not run. |

## 3. What `emit` does with each instance

`emit` walks the given roots recursively. Each instance is started in its own Promise (so a long `EmitDelay` in
one branch never blocks another) and gets a **scope**: a list of instances, connections, threads and functions
that is cleaned up when that piece finishes. The walk does not descend into bezier models, mesh-VFX models or
shockwave parts (they manage their own children).

| Instance | Handler | Attributes read (default) |
|---|---|---|
| ParticleEmitter | particle | `EmitDelay` (0), `EmitCount` (1), `EmitDuration` (0), `TimeScale_Start`/`TimeScale_End` (current TimeScale), `TimeScale_Duration` (0.1), `TimeScale_Curve` |
| Beam | beam | `Width0_Start`, `Width0_End`, `Width1_Start`, `Width1_End` (authored widths; legacy `StartWidth0/1`, `Width0/1` also read), `EffectDuration` (NumberRange, random pick; falls back to `Duration`, 1), `EmitDelay`, `Transparency_Scale_Start` (1) / `_End` (`EndTransparencyScale`, 1) / `_Curve`, `Speed_Start`/`Speed_End` (1) / `Speed_Duration` (0.1) / `Speed_Curve`, `Width0_Curve`, `Width1_Curve` |
| Trail | (inline) | none: just `Enabled = true` |
| Model with `Start` and `End` BaseParts | mesh | see section 4 |
| Instance tagged `BezierParticle` (with a Part child) | bezier | see section 5 |
| Model (any other) | spin | `SpinRotation` (Vector3 deg/s), `Scale_Start`/`Scale_End` (1), `Scale_Curve`, `SpinDuration` (0.5), `SpinSpeed_Start` (0) / `_End` (1) / `_Duration` (0.1) / `_Curve`, `EmitDelay`, `SyncPosition` |
| RayValue tagged `CameraShake` | camera_shake | see section 6 |
| RayValue (untagged) | tween_property | tweens the property of the RayValue's parent named like the RayValue: `_START_VALUE` (else current value), `_END_VALUE` (required, same type), `Duration` (NumberRange, 1), `EmitDelay`, `Easing_Curve` (linear), `ResetOnFinish` (true), `Speed_*` |
| BasePart with `Enabled` attribute (not a shockwave) | screen | glues the part in front of the camera every frame: `PartDistance` (1.5 studs), `PartScale` (1,1,1), `OffsetPosition`, `OffsetRotation` (deg). The part is sized to exactly fill the view at that distance from the camera FOV and aspect ratio, so a textured part becomes a full-screen overlay; restored on cleanup. Its children are then emitted. |
| Part with an Attachment tagged `Shockwave`, parent folder named `Rings`, `Lines` or `Debris` | shockwave_ring / _line / _debris | see section 7 |

Particles detail: if the emitter is not in the workspace (a template in ReplicatedStorage), the handler clones
the emitter's ancestor chain (parts/attachments) into Terrain, emits there, and reference-counts that clone so
siblings share it. The emitter is held until `Lifetime.Max` (scaled by TimeScale) passes, then the clone is
destroyed. So **you can emit a template in place without cloning it yourself**, which the plain helper cannot do.

Beams detail: the beam is cloned into Terrain, enabled after `EmitDelay`, and its widths, transparency scale
and texture speed are animated over a random duration from `EffectDuration`. Transparency scale > 1 pushes every
key toward 1, < 1 toward 0, so one number fades a whole authored transparency curve.

## 4. Mesh VFX (Start/End models)

Compared with the legacy mesh emitter (Duration, StartTransparency, three `*_TweenParams` strings), this one is a
full particle-like mesh system:

| Attribute | Default | Meaning |
|---|---|---|
| `Duration` / `EffectDuration` | 1 / NumberRange(Duration) | random life per emit |
| `EmitDelay`, `EmitCount` | 0, 1 | delay; number of simultaneous copies |
| `EmitDuration`, `Rate`, `Enabled` + tag `ConstantVFX` | 0, 5 | when the model is tagged ConstantVFX, emitting turns `Enabled` on for EmitDuration and copies are spawned at `Rate` per second |
| `Part_Transparency_Start` / `_End` / `_Curve` | `Mesh_Start/EndTransparency` (1 if the Start part has a decal, else 0) | part fade |
| `Decal_StartTransparency` / `Decal_EndTransparency` | 0 / 1 | decal fade; per decal `Transparency_Start/End/Curve` override |
| decal `Color_Curve` | | decal Color3 is lerped Start -> End **in Oklab space** (perceptually even, no muddy midpoint) |
| `Part_CFrame_Curve` | ease-out | Start -> End relative CFrame |
| `Part_Size_Curve`, `Mesh_Scale_Curve` | ease-out | Start -> End Size and SpecialMesh scale (both multiplied by the emit scale) |
| `MinInitRot` / `MaxInitRot` | 0 | random initial rotation per axis (deg) |
| `Part_RotSpeed_Start` / `_End` / `_Curve` (NumberRange) | 0 | spin speed during the life |
| `RotAroundOrigin` | false | spin around the spawn origin rather than the part |
| `SpreadAngle` | 0 | random tilt (deg) on X and Y |
| `SyncPosition` | false | follow the parent attachment/part every frame instead of staying at spawn |
| `Speed_Start` / `_End` / `_Duration` / `_Curve` | 1 | playback rate ramp (slow-motion in, normal out, or the reverse) |
| `Flipbook`, `FlipbookFadeOffset` | false, 0 | cycle through child decals (sorted by the number in their names) as frames; or a decal with children decals is serialised to a frame list and played over `Flipbook_Change_Duration` with `Flipbook_Change_Curve` (linear) |
| child `EmitOnFinish` | | its children are emitted when the mesh finishes (chaining) |

Mesh clones of plain Parts come from the shared part pool; MeshParts are cloned. Any children of the Start part
(emitters, attachments) are emitted on the clone through `shared.vfx.emit`, so a mesh can carry its own sparks.

The legacy attributes `StartTransparency`/`EndTransparency` are migrated on first use to `Mesh_`/`Decal_`
prefixed names.

## 5. Bezier particles (tag `BezierParticle`)

A model with a Part template and attachments defining a bezier path. Each emit clones the part and moves it
along the path. Attributes: `EmitCount`, `EmitDelay`, `EmitDuration`, `ShapePartial` (1), `MirrorPaths` (true,
with `MirrorRotation` 0,0,180), `FacePath`, `MatchEndDirection`, `ArcSpace` (constant speed by arc length
instead of by curve parameter), `MinInitRot`/`MaxInitRot`, `SpreadAngle`, `SyncPosition`, `Easing_Curve`,
`RotSpeed_Curve`, `Speed_*`, `DestroyDelay`, and a projectile mode: `ProjectileEnabled`, `ProjectileSpeed` (30),
`ProjectileLifetime` (1), `HitboxEnabled` with `HitboxCollisionGroup`, `HitboxFilterTag`, `HitboxFilterType`,
`HitboxIgnoreCanCollide`: with a hitbox, the particle stops when `GetPartsInPart` finds anything. Children of the
part are emitted on each clone (trails and sparks ride the curve).

## 6. Camera shake (RayValue tagged `CameraShake`)

Perlin-noise shake (three `math.noise` channels) with an envelope: `Amplitude` (2.5), `Frequency` (0.2),
`FadeInTime` (0.3), `SustainTime` (1), `FadeOutTime` (2), `PositionInfluence` (1,1,1), `RotationInfluence`
(0.2 each), `EmitDuration` (> 0 = sustained until then), `EmitDelay`, `Speed_*`. **Distance falloff**: the
offset is multiplied by `1 - clamp(distance / Falloff, 0, 1)` with `Falloff` 30 studs, measured from the
RayValue's ancestor attachment or part to the camera. All active shakes are summed and applied at render
priority Last + 1, after every camera script, and the camera is restored on Heartbeat so the shake never
accumulates.

Contrast with the game's usual shake (`Intensity * 0.05` magnitude, fixed roughness 9, a hard range check that
is either full strength or nothing): ForgeEmit's shake fades smoothly with distance and has authorable envelope.

## 7. Shockwave rings, lines and debris (environment-aware)

A Part whose child Attachment is tagged `Shockwave`, inside a folder named `Rings`, `Lines` or `Debris`. The part
is the template rock; the attachment holds the ray settings: `RayDirection` (0, -50, 0), `RayCollisionGroup`,
`FilterTag` + `FilterType` (Exclude also excludes Terrain), `IgnoreWater` (true), `IgnoreCanCollide`.

- **Ring**: `Segments` (7) rocks on a circle of `Radius` (5). For each, a ray is cast down from the ring point;
  where it hits, a pooled part takes **the hit part's Color, Material and Transparency**, is oriented to the hit
  normal, tangent to the ring, and pitched by `atan(sizeY / sizeZ)` so it leans outward like a kicked-up slab.
  Size random between `MinSize` (2,1,2) and `MaxSize` (3,2,3); grows from `SizeScaleStart` x size over
  `Size_Start_Duration` (0.5); after a random `Lifetime` (2-3 s) shrinks to `SizeScaleEnd` x size and moves from
  `Offset_Start` through `BaseOffset` to `Offset_End` (so rocks rise out of the ground then sink back), with an
  optional `Transparency_Start/End` fade.
- **Line**: the same along a `Direction` (0,0,-1) for `Length` (50) studs at `Rate_Start`/`Rate_End` (30) per
  second over `Duration` (1) or a `FixedAmount`, with `Path_Curve`, `Scale_Start/End` and the same size/offset
  envelope: a ground crack that travels.
- **Debris**: physics chunks. Optionally samples `InheritanceMaxResults` (5) nearby visible parts within
  `InheritanceRadius` (5) to copy their look; each chunk is unanchored, put in `ForgeDebris` (does not collide
  with other debris, so piles do not jitter), launched with an impulse toward a random direction between
  `MinDirection` and `MaxDirection` reaching `LinearMagnitude` (15-25) in `Airtime` (0.5 s), plus an angular
  impulse (`AngularMagnitude` 5-15), then shrinks and fades after `Lifetime` (2-3 s).

## 8. Constant VFX and texture preload

- Tag `ConstantVFX` + attribute `Enabled = true` on a mesh-VFX model or bezier model: while it is in the
  workspace (or under a parent tagged `AllowEmitting`), it spawns copies at `Rate` per second (5) scaled by
  `SpeedOverride`, on RenderStepped. Toggling the attribute starts and stops it. This is a "mesh emitter" with a
  rate, which Roblox does not have natively.
- Tag `LoadVFXTextures` on any effect root: every emitter texture and mesh decal texture in it (including
  flipbook frames) is assigned to a Decal from a 300-slot pool on a hidden part, so the textures stay in memory
  and a first-time emit does not flash blank frames while loading. Freed when the tag is removed.

## 9. How it differs from the plain emit path

| Point | Plain `EmitParticles` | ForgeEmit |
|---|---|---|
| Where it runs | client; the server call replicates within 400 studs | client only; errors if not initialised |
| Emitter burst | `Emit(EmitCount)` now or after `task.delay(EmitDelay)`; EmitDuration stream | same, plus TimeScale ramps with bezier curves and automatic lifetime tracking |
| Templates outside workspace | must be cloned and parented by the caller | ancestry cloned to Terrain automatically and cleaned up |
| Beams | not handled | width, transparency-scale and speed animation with random duration |
| Meshes | only `MeshEffects_AutoFire` children, through the legacy mesh emitter (Duration, StartTransparency, TweenParams) | any Start/End model anywhere in the tree with the full attribute set (random duration, init rotation, spin, spread, follow, Oklab colour, flipbooks, chaining, emit rate) |
| Camera shake, screen overlays, property tweens, spinning models, ground rocks, physics debris, bezier projectiles | separate script calls | all authorable as instances in the effect tree |
| Completion | fire and forget | `Finished` Promise for the whole tree |
| Cleanup | per caller (debris timers) | per-piece scopes, pooled parts, protected cache folders |
| Pacing | TweenService | RenderStepped / BindToRenderStep timers whose dt is multiplied by a live speed (slow-mo and pause support) |
| Failure | an error stops the walk | each handler wrapped with a logged error naming the instance's full path |

Practical consequence seen in this batch: assets authored with ForgeEmit attributes (`EffectDuration`,
`Part_Transparency_*`, `MinInitRot`, `Width0_Start`, `TimeScale_*`) but played through the plain path silently
lose those settings (FlashStrike's mesh layers run at the legacy 0.1 s; Sokatsui's beams' attributes are
ignored). **Whatever tool authored the attributes must be the one that plays them.**

## 10. Scripting techniques worth stealing

1. **Attribute getter that writes its default back.** `getAttribute(inst, name, default)` returns the attribute
   if it exists with the same type as the default, else writes the default onto the instance. After one play in
   Studio, every tunable is visible in the Properties panel. (A fourth flag disables the write-back for derived
   values.)
2. **Curves as attributes.** Easing curves are serialized 2D bezier paths stored as string attributes; the
   default is an ease-out (control handles at 0.215, -0.61 and -0.645, 0), and a linear one exists. Every
   animated value takes `X_Start`, `X_End`, `X_Curve`, `X_Duration`.
3. **Speed-scaled timers.** All animation runs through one timer where each step returns `dt * speed`; a
   separate tween ramps `speed` between `Speed_Start` and `Speed_End`. Slow-motion, freeze and resume are free.
4. **Scopes.** Each emitted piece owns a list; cleanup destroys instances, disconnects connections, cancels
   threads, runs functions and recurses into nested lists. Nothing relies on Debris timers.
5. **Pooled parts with batched moves.** The pool hands out a proxy whose `CFrame` writes are queued and flushed
   once per frame with `workspace:BulkMoveTo` (deferred); other property writes go straight through. Freed
   parts are reset (transparent, anchored, no collision, zero velocity, children cleared). The pool refills and
   trims itself every 15 s.
6. **Render-priority depth.** Nested emits bind at `Camera + 1 + depth`, so a child effect that follows its
   parent always updates after it in the same frame (no one-frame lag).
7. **Per-instance locks** stop the same spinning model or tweened property from being driven twice by
   overlapping emits.
8. **Environment-aware ground effects** via downward rays that copy hit colour and material.

Fresh generic snippet: an attribute getter with defaults, and a speed-scaled curve tween bound to render.

```lua
--!strict
local RunService = game:GetService("RunService")

local function attr<T>(inst: Instance, name: string, default: T, writeBack: boolean?): T
	local value = inst:GetAttribute(name)
	if value ~= nil and typeof(value) == typeof(default) then
		return value :: any
	end
	if writeBack ~= false then
		inst:SetAttribute(name, default :: any)
	end
	return default
end

type Scope = { any }

local function cleanup(scope: Scope)
	for _, item in scope do
		local kind = typeof(item)
		if kind == "Instance" then
			item:Destroy()
		elseif kind == "RBXScriptConnection" then
			item:Disconnect()
		elseif kind == "thread" then
			if coroutine.status(item) ~= "dead" then
				task.cancel(item)
			end
		elseif kind == "function" then
			task.spawn(item)
		elseif kind == "table" then
			cleanup(item)
		end
	end
	table.clear(scope)
end

-- Runs onStep(alpha) over `duration`, with time scaled by getSpeed() every frame. Yields until done.
local function speedTween(duration: number, ease: (number) -> number, getSpeed: () -> number,
	onStep: (number) -> (), scope: Scope)
	local elapsed = 0
	local done = Instance.new("BindableEvent")
	table.insert(scope, done)
	local conn = RunService.RenderStepped:Connect(function(dt)
		elapsed = math.min(elapsed + dt * getSpeed(), duration)
		onStep(ease(if duration > 0 then elapsed / duration else 1))
		if elapsed >= duration then
			done:Fire()
		end
	end)
	table.insert(scope, conn)
	done.Event:Wait()
	conn:Disconnect()
end

local function easeOutCubic(t: number): number
	return 1 - (1 - t) ^ 3
end

-- Example: fade a part with authorable attributes and a slow-motion ramp.
local function fadePart(part: BasePart)
	local scope: Scope = {}
	local startT = attr(part, "Transparency_Start", 0)
	local endT = attr(part, "Transparency_End", 1)
	local duration = attr(part, "Duration", 0.5)
	local speed = attr(part, "Speed_Start", 1)
	speedTween(duration, easeOutCubic, function() return speed end, function(a)
		part.Transparency = startT + (endT - startT) * a
	end, scope)
	cleanup(scope)
end
```

## 11. Flaws

- Requiring the shared emit helper anywhere initialises ForgeEmit (two cache folders, tag watchers, a render
  binding) even in games that never use it.
- `emit` errors instead of initialising lazily.
- `getAttribute` writes defaults onto shared templates at runtime, so templates in ReplicatedStorage accumulate
  attributes on every client (harmless but noisy; it is meant for Studio).
- The camera-shake handler leaks a global variable for its speed tween.
- Bundling a full 1,225-line Promise library for `all`/`await` is heavy for what it does.
- Function name typo (`getRanomId`) shows the decompiled source is not linted; harmless.

## 12. Rules

1. Play an asset with the same runtime whose attributes it was authored with; check by looking for
   `EffectDuration`, `*_Start/_End/_Curve` attributes.
2. Make every tunable an attribute with a sane default that the runtime writes back, so artists can see it.
3. Drive all effect animation from one speed-scaled clock; never mix TweenService and manual timers in one
   effect if you want slow-motion.
4. Give each emitted piece a cleanup scope; free pooled parts back instead of destroying.
5. Batch CFrame writes of many parts with BulkMoveTo once per frame.
6. Ground debris and rings must raycast and copy the hit Color and Material; put debris in a collision group
   that ignores itself.
7. Fade camera shake by distance (linear to zero at about 30 studs) instead of a hard range cut.
8. Preload effect textures (decals on a hidden part) for effects that must look right on first play.
9. Return a completion signal (`Finished`) from an emit so callers can chain without hard-coded waits.

## 13. Anti-patterns seen (in callers)

- Assets with ForgeEmit attributes fired through the plain helper (attributes ignored, durations collapse to
  legacy defaults).
- Hand-scripted beam reveals in modules whose beams already carry `Width0_Start/End` and `EffectDuration`.

## Gaps

- The bezier handler's full path maths (`getBezierPoints`, arc-length table) and the line handler were skimmed,
  not traced line by line; their attribute lists above are complete, their exact motion is summarised.
- No ForgeEmit-driven effect is in this batch, so typical attribute values used by artists are not quantified
  here; see the breakdowns of 360Slash, Schlagen, HeiligVerbegun and DefaultBladeSnap for real values.
- The authoring plugin itself is not in the extract.
