# Runtime: how an effect request becomes pixels

Source studied: one client dispatcher module (3,246 lines), one shared helper library, an embedded emitter
library, and 217 effect modules. Numbers below are measured from that extract. `(inferred)` marks reasons the
code does not prove.

Contents: 1 Request path · 2 Module contract · 3 Culling · 4 Parenting and cleanup · 5 Attribute-driven emit
schema · 6 Sound · 7 Threading and yields · 8 Animation sync · 9 Reference implementation · 10 Rules · Gaps

---

## 1. Request path

There is exactly one client module that owns all effects. It builds a single lookup table `name -> function`
from three sources, then listens on four inputs.

**Lookup table**

| Source | Count | How it is registered |
|---|---|---|
| Functions written inline in the dispatcher | ~95 | Legacy and tiny generic effects (wind ring, shockwave, FOV change, screen flash, character fade, cutscene) |
| One ModuleScript per effect in an `EffectModules` folder | 217 | At load, loop over the folder's children: `table[child.Name] = require(child).Fire` |
| Aliases added at the end | 2 | `Fire` (the request handler itself) and `FireFX` |

The folder loop means **adding an effect is adding a ModuleScript**; nothing else is edited. The module's name is
the effect's network identifier. Every module is required eagerly at startup, so a syntax error in one effect
breaks the whole dispatcher: keep modules free of top-level yields and top-level side effects beyond caching
services (several shipped modules create a `RaycastParams` at the top that they never use; harmless but noise).

**Inputs**

| Input | Payload shape | Used for |
|---|---|---|
| One shared RemoteEvent ("FX") | A table with a `Type` string, **or an array of such tables** | Server tells clients to play something. The array form batches several effects in one packet. |
| One RemoteEvent per effect name (a list supplied by the network layer) | Positional arguments | Hot effects. The handler calls `Fire({ClientEffects = dispatcher}, ...args)` |
| A local BindableEvent | Same as the shared remote | Other client scripts (input, combat prediction) play an effect locally without a round trip |
| A direct `require(dispatcher).Fire(request)` | Same | Effect modules chaining into other effects |
| A separate "EmitParticles" RemoteEvent | An Instance | Server says "emit this existing object"; the client runs the emit helper on it |

`HandleRequest(req)`:
1. If `req[1]` is a table, treat `req` as an array and dispatch each element whose `Type` is known.
2. Otherwise dispatch `req` itself if `req.Type` is known. Unknown types are **silently ignored** on this path
   (a client that has not received a new module yet does not error).
3. `FireFX(type, params, ...)` asserts the type exists, defaults `params` to `{}`, **injects
   `params.ClientEffects = dispatcher`**, increments a per-type counter, and calls the function.

The injected back-reference is the important design choice: a module never `require`s the dispatcher (which
would be a circular require during the startup loop). It calls `params.ClientEffects.Fire{...}` or
`params.ClientEffects.SomeEffect{...}` instead. 45 of the 217 modules chain this way (116 chained fires).

The per-type counter feeds a debug command that prints the six most-fired effect types. Keep that: it is the
cheapest way to find the effect that is being spammed.

**Server side of the helper.** The shared emit helper is callable from both sides. On the server it does not
emit; it waits one deferred frame, works out a position (attachment world position or model pivot) and fires the
"EmitParticles" remote **only to clients within 400 studs**, or to everyone if the object has no position. The
shared screenshake helper does the same thing with a hitbox query: server-side it finds player characters within
`Range` of the point and fires only those clients. So range filtering happens once on the server (who gets the
packet) and again on the client (see §3).

---

## 2. Module contract

```
return { Fire = function(params, ...) end }
```

Measured over the 215 modules with a recognisable `Fire`:

| Signature | Modules | Meaning |
|---|---|---|
| `Fire(ctx, payload)` | 133 | Fired through a per-effect remote. `ctx` only carries `ClientEffects`; the real data is `payload` (often positional: a character, then an options table). |
| `Fire(params)` | 78 | Fired through the shared remote or chained. `params` is the request table itself: `Type`, the data, and `ClientEffects`. |
| `Fire(ctx, a, b)` | 3 | Per-effect remote with two positional payloads. |

Both shapes are in production, so a generic utility must not assume one. Utilities that are chained from other
modules (`Tween`, shake, flashes) all use the single-table form; that is the form to standardise on.

**What params contain.** Field names actually read from the first argument, by number of modules:
`Character` 15, `model` 12, `Position` 11, `Object` 8, `Amount` 7, `CFrame` 7, `Color` 5, `Duration` 5,
`Size` 4, `dur` 4, `speedMulti` 4, `Target` 3. So a request is: *who* (a character model), *where* (a
`CFrame` or `Position`), *how big / how many*, *what colour*, *how long*. Nothing else crosses the network: no
particle counts, no tween curves. All tuning lives in the template instances under the module. That keeps
packets tiny and lets an artist retune an effect without touching the script.

Casing is inconsistent in the source (`Character`/`character`/`model`, `Duration`/`dur`). Pick one.

**Return value.** Almost always nil. Two useful exceptions: the shake utility returns a function that ends a
continuous shake early, and the sprint/character-clone effects return the instance they created so the caller
can attach to it. Returning a canceller is the right pattern for anything with `Continuous = true`.

**Templates.** Each module keeps its emitters, meshes, beams and sounds as children of its own ModuleScript and
clones from `script.X`. Shared templates (blood, crater prop, deflect sparks, UI sounds) live in one shared
assets folder. 102 modules play sounds stored under themselves; 26 use the shared sound folder.

---

## 3. Distance and quality culling

There is one cull function, `CanPlayEffect(position, options)`:

- Measures from the **camera position** (or the local character's pivot if `UseCharacterPosition` is set) to the
  effect position.
- Returns false if the distance exceeds `options.Range`, **default 300 studs**.
- If the local player has no character it returns true (so effects still play while spectating or respawning).

Measured use:

| Where | Range (studs) |
|---|---|
| Default | 300 |
| Small hit sparks, clash sparks | 175-200 |
| Character fade ghost | 150 |
| Idle bob of pickups (per frame work) | 85 |
| Per-frame wobble tween on a portal | 70 |
| Lightning explosion | 250 |
| Rising debris, large boss set pieces | 500-1000 |
| "Only if you are in it" effect | 20, measured from the character |

Only 19 of 217 modules call it directly, and 19 more do an inline camera-distance check. The rest rely on the
server having range-filtered the packet (§1). The pattern to copy: **cull radius scales with the effect's
footprint**, roughly 10-20x the effect's largest dimension, and anything that costs per-frame work gets a much
tighter radius (70-85) than a one-shot burst.

The camera shake has its own distance gate (a `Range` around a `Position`, default 35 studs when routed through
the shared helper; see `camera_screen_lighting.md`). Shake is binary inside the radius in the main path: there
is no falloff. The embedded emitter library's shake does linear falloff `1 - dist/Falloff` (default 30 studs),
which is the better behaviour.

There is **no graphics-quality tiering** in the effect modules: no reads of the user's quality level, no reduced
emit counts. The only quality switches are user settings unrelated to VFX (shadows, cloth physics). Screen
effects are suppressed in one state: while the player has a "viewing a menu scene" tag, shake and cutscenes
return early.

---

## 4. Where clones go and how they die

**Parenting**

| Parent | Modules | Use |
|---|---|---|
| `workspace.Debris` (a dedicated folder) | 161 | Everything world-space: cloned parts, meshes, attachments' host parts |
| `workspace.Terrain` | 12 | Bare `Attachment`s positioned by `WorldPosition`/`WorldCFrame` (Terrain is the only always-present BasePart at the origin); sound anchors |
| The character (root part, limb) | 8 directly, more via welds | Auras, limb trails, highlights |
| `Lighting` | 18 | Post effects (blur, colour correction, bloom) |
| `workspace.CurrentCamera` | few | Screen-space particle holder, lightning bolt parts, one bloom |

Why a dedicated folder: every raycast in the system (ground colour sampling, crater placement, blood landing,
spark bounce) builds its `RaycastParams` to **exclude the debris folder and the characters folder**. One folder
means one exclusion entry; effects never hit each other or occlude a ground probe. It also gives a single place
to wipe.

To follow a moving character the modules do not parent parts into the character. They put an anchored-false,
massless, non-colliding, transparent part in the debris folder and **weld** it to the root part (`Weld.Part0 =
root`, `C0` = offset). Parenting stays out of the character so character-wide loops (fade, highlight,
invisibility) do not touch VFX, and cleanup is one `Destroy`.

**Cleanup**

One helper: `AddItemToDebris(instance, seconds)` = `task.delay(seconds, destroy)`. It replaces the engine's
Debris service (which is throttled and capped). 176 of 217 modules call it, 608 calls in total.

Measured lifetimes (581 literal values): min 0.1 s, **median 3 s**, max 30 s. Most common: 3 s (164), 4 s (93),
5 s (83), 2 s (34), 1 s (31), 0.5 s (21), 10 s (19).

The rule the values follow: **lifetime = last emit time + longest particle lifetime + margin**. A burst whose
slowest smoke lives 1.5-2 s gets 3 s. A part destroyed while its particles are alive deletes them mid-air, so
the lifetime is deliberately generous; an idle transparent part costs nothing.

Stopping a looping effect uses a two-step fade rather than a destroy (seen in sprint, dash and aura code):
1. Set `Enabled = false` on every ParticleEmitter, Beam, Trail and PointLight (a helper, `SetVFXVisible(root,
   false)`, does exactly this).
2. Schedule destroy for the longest lifetime later (2 s is typical).
Emitters that were never enabled (burst-only) are destroyed immediately because they have nothing to fade.

Post-effects are cleaned the same way with a lifetime slightly longer than their tween: a 0.1 s in / 0.1 s out
flash is destroyed at 0.25 s; a 0.03 + 0.06 s blur at 1 s.

Other cleanup patterns worth copying:
- A positional sound's temporary attachment destroys itself when its sound child is removed.
- Per-frame connections are stored in a local and disconnected both on natural end and by a `task.delay`
  safety timer (blood droplet: disconnect at 3 s whatever happens).
- A cutscene restores `CameraType`, camera CFrame and `FieldOfView = 70` in one `endCutscene` closure that is
  the only exit path.

Anti-pattern seen: a few functions build a tween and never call `:Play()` (a fog tween and a
"fade to target transparency" helper), so they silently do nothing. Always play what you create.

---

## 5. The attribute-driven emit schema

Tuning data is stored as **attributes on the template instances**, not in code. Two consumers read them.

- **Simple emitter** (the shared `EmitParticles` helper): honours `EmitCount`, `EmitDelay`, `EmitDuration` and
  two escape hatches. Used by 147 of 217 modules (340 calls). This is the default path.
- **Embedded emitter library** (an authoring plugin's runtime, selected by passing `{ForgeEmit = true}` to the
  same helper): honours the full schema including time-scale ramps, animated beams, animated meshes, tagged
  camera shakes and property tweens. Used by 14 modules (the newest ones).

A third consumer, the `MeshEmitModule` utility, reads a small legacy subset for Start/End mesh pairs (see
`utilities.md`).

Attribute census over the whole extract (60,895 instances):

| Attribute | Instances | On |
|---|---|---|
| `EmitCount` | 17,186 | ParticleEmitter 16,829; mesh Model 314 |
| `EmitDelay` | 15,132 | ParticleEmitter 13,990; Beam 503; Model 374 |
| `EmitDuration` | 11,432 | ParticleEmitter 11,018; Beam 285 |
| `TimeScale_Start/End/Duration` | ~8,630 | ParticleEmitter |
| `BaseEmitCount` / `BaseRate` | 863 / 694 | ParticleEmitter |
| `EmitType` | 350 | ParticleEmitter |
| `FX_ValueMultiplier` | 269 | ParticleEmitter 257, Beam 10, Trail 2 |
| `UseGroundColor` (+ `Use_Ground_Color`) | 191 (+100) | ParticleEmitter |
| `Dust` / `UseCastColor` | 179 / 175 | ParticleEmitter |
| Beam `Width0/1_Start/End`, `Transparency_Scale_*`, `Speed_*`, `EffectDuration` | 408 | Beam |
| Mesh-emit `Part_*`, `Mesh_*`, `Decal_*` | 314-468 | Model holding `Start` and `End` parts |

### 5.1 ParticleEmitter attributes

All templates ship with `Enabled = false`; nothing emits until the script says so.

| Attribute | Type, measured values | Simple emitter | Library emitter |
|---|---|---|---|
| `EmitCount` | number. Median 2, p90 10, max 275; 680 emitters have 0. Fractions are common (0.5, 1.5, 2.5, 17.5). | `emitter:Emit(count)`. An explicit count argument overrides it for a single-emitter call. | Same, default 1. |
| `EmitDelay` | seconds. **94% are 0**; non-zero up to 2.5 s. | If present, wraps that emitter's emit in `task.delay(EmitDelay)`. Each emitter is delayed independently, so one call fires a whole staggered sequence. | Yields the emitter's own thread for the delay. |
| `EmitDuration` | seconds. 87% are 0; p90 0.25; a few 100 (effectively "stay on"). | After the burst, if > 0: set `Enabled = true`, then `task.delay(EmitDuration)` set `Enabled = false`. Skipped when `IgnoreEmitDuration` is set. | Same, but enabling happens before the burst. |
| `IgnoreEmitDuration` | bool | Skips the enable window (used when a charge effect controls `Enabled` itself). | - |
| `TimeScale_Start`, `TimeScale_End` | number. Median 1; p10 0.65; 104 are 0. Only **4 of 8,630** differ between start and end. | Not read. | If equal: `emitter.TimeScale = value`. If different: ramps `TimeScale` from start to end over `TimeScale_Duration` along `TimeScale_Curve`. |
| `TimeScale_Duration` | seconds, median 0.1 | Not read. | Ramp length. |
| `TimeScale_Curve` | serialised 2-D bezier path | Not read. | Easing of the ramp (default: a fast-out curve close to cubic-out). |

What the fractional `EmitCount` means: `Emit` takes the integer part, so 0.5 emits nothing and 2.5 emits 2. In
the data, fractional counts appear on effects that were scaled by an authoring tool (a "half-size" variant of an
effect multiplies every count). Treat a fractional count as a probability if you want to preserve the average:
`floor(n) + (random < frac and 1 or 0)`. The shipped code does not do this, so sub-1 emitters are dead
`(a defect, not a technique)`.

Why the burst-then-window design (`EmitCount` plus `EmitDuration`): the burst gives the **first frame** its full
shape (an impact needs its silhouette on frame one), and the window keeps a `Rate`-driven tail alive for a fixed
time without a second script call. Burst-only for hits (0 s window), 0.1-0.25 s windows for swings and charges,
1-3 s for beams and lingering smoke.

Why `TimeScale` is authored at 0.65-1.0 and not ramped: the emitter's own `TimeScale` property slows the whole
particle simulation, which lets one template be retimed (a heavier variant plays at 0.75) without rescaling
`Lifetime`, `Speed`, `Acceleration` and `Drag` individually. The ramp exists (start at 1, end near 0 = particles
that explode and then hang in the air) but is almost unused in this data.

### 5.2 Attributes present in the data that no extracted client script reads

These are on thousands of instances but have **no reader** in the extracted scripts. They are written by the
authoring tools (or read by code outside the extract). What can be said from the data:

| Attribute | Values | Likely meaning |
|---|---|---|
| `BaseEmitCount` (863) | median 3.4, p90 10.8, max 74 | The unscaled emit count before a size/count multiplier was applied; lets a tool rescale again from the original `(inferred)`. |
| `BaseRate` (694) | median 16.7, p90 50, max 810 | Same for `Rate`. One module does read it to restore a rate after temporarily zeroing it. |
| `EmitType` (350) | always the string "attribute" | Authoring-tool flag: "emit using the count attribute" as opposed to a rate toggle `(inferred)`. |
| `UseGroundColor` / `Use_Ground_Color` / `GroundColor` (~300) | true | Marks debris/dust emitters whose colour should be replaced with the colour of the surface under the effect. |
| `GrassColor` (60) | a brown Color3 | Substitute colour when the ground material is grass (dirt is kicked up, not green). |
| `Ground_Only` (60) | true | Emit only when a ground raycast hits. |
| `MaterialIgnore` / `Material_Blacklist` (49+) | "Glass", "Water" | Surface materials for which the emitter is skipped. |
| `Dust` (179) | true | Marks the dust layer so code can treat it separately. The readers that exist match on the *name* "Dust": one module skips attachments named `Dust` when recolouring, and the dispatcher branches on a `"Dust"` type string. |
| `UseCastColor` (175) | true | Emitter takes the caster's personal energy colour. |
| `DisableEffectReenable` (81) | true | Do not re-enable this emitter when a suppressed effect is restored `(inferred)`. |

The ground-colour behaviour itself is implemented in code elsewhere and is worth copying. The rock and debris
utilities raycast down, then take `Terrain:GetMaterialColor(material)` for terrain or `part.Color` for parts, and
copy `Material` and `MaterialVariant` too. Neon ground is special-cased to dark grey concrete so debris does not
glow. A new runtime should implement the attributes directly: see §9.

### 5.3 Recolouring attributes (read by `SetVFXColor(root, color)`)

One helper recolours every descendant of an effect to a caster colour. Per emitter/beam/trail, first match wins:

| Attribute or tag | Result |
|---|---|
| Tag `DontColor` | Left untouched (white cores, smoke, sparks that must stay neutral) |
| `FX_ValueMultiplier = m` | Colour = caster hue and saturation, **value multiplied by m** (measured 0.22-1.0, p10 0.55). Darker layers of the same hue. |
| `Light` | Colour lerped 50% to white |
| `Dark` | Colour lerped 50% to black |
| `BlackGradient` (89 instances) | Three-key gradient: colour at 0, half-black at 0.8, black at 1 |
| none | Flat caster colour |

BaseParts and PointLights get the flat colour; Decals get `Color3`. This is how one effect serves every player
colour and still has value contrast: the artist tags layers as light/dark/multiplied instead of hard-coding
three colours. Used by 6 modules directly; 15 more use a variant-colouring helper built on the same idea.

### 5.4 Beam attributes (library emitter only)

The beam is **cloned**, the clone is parented to `workspace.Terrain`, and all animation runs on the clone, so
the template is never mutated and overlapping casts do not fight.

| Attribute | Measured | Behaviour |
|---|---|---|
| `EmitDelay` | 94% zero, max 1.15 s | Wait, then `Enabled = true`. |
| `EffectDuration` (NumberRange) | 1.0 (177), 2.5 (64), 2.0 (28), 0.3 (14) | Total animation length; a random value in the range. Falls back to legacy `Duration`. |
| `Width0_Start` / `Width0_End` | start median 14.3, end median 5; 108 end at 0 | Lerp `Width0` over the duration along `Width0_Curve`. |
| `Width1_Start` / `Width1_End` | same pattern | Lerp `Width1` along `Width1_Curve`. |
| `Transparency_Scale_Start` / `_End` | start 1, end 1-2 | Scales the **whole transparency sequence**: scale 1 = as authored, 2 = fully transparent, 0 = fully opaque. Formula per keypoint: `t + (s > 1 and (1 - t) or -t) * |s - 1|`. Animated along `Transparency_Scale_Curve`. |
| `Speed_Start` / `Speed_End`, `Speed_Duration`, `Speed_Curve` | start up to 11, end 0.7-1 | A time-scale for the effect: multiplies `TextureSpeed` and the rate at which the other curves advance. Start high, end at 1 = the beam snaps on and then settles. |
| `Width0`, `Width1`, `StartWidth0`, `StartWidth1`, `Duration`, `EndTransparencyScale` | legacy | Older names for the same things; used as defaults. |

The typical authored beam: wide at birth, narrows to a third or to zero, and fades by scaling transparency to 2,
all over 1 s. A beam that only fades reads as "switched off"; a beam that narrows while fading reads as energy
draining `(inferred)`.

### 5.5 Mesh-emit Model attributes

A "mesh effect" is a Model containing two parts named `Start` and `End` (same mesh, different size, CFrame,
transparency, decal colour). Emitting it clones `Start` and animates the clone to `End`.

| Attribute | Measured | Behaviour |
|---|---|---|
| `EmitCount` | 1 (max 4) | Number of clones per emit. With `SpreadAngle`/`MinInitRot`/`MaxInitRot` each clone gets a different random rotation. |
| `EmitDelay` | 95% zero, max 0.6 s | Wait before starting. |
| `Duration` / `EffectDuration` | Model `Duration` median **0.5 s**, p10 0.1, p90 1.1, max 7; `EffectDuration` modes 1.0, 0.6, 0.2, 0.1, 0.4, 0.25 | Animation length. |
| `Part_TweenParams` ("Style,Direction") | Cubic,Out 78%; Sine,Out 9%; Quint,Out 5%; Quad,Out 4% | Easing for size + CFrame (legacy utility). |
| `Mesh_TweenParams` | Sine,Out 73%; Cubic,Out 13%; Quint,Out 7% | Easing for a `SpecialMesh.Scale`. |
| `Decal_TweenParams` | Cubic,Out 77%; Quad,Out 14% | Easing for decal transparency and colour. |
| `StartTransparency`, `Mesh_StartTransparency` | median 0.7-0.8; range -5 to 50 | Part transparency at birth. Values above 1 or below 0 are deliberate (see below). |
| `Decal_StartTransparency` / `Decal_EndTransparency` | start 0 (72%), up to 0.99; end 1 | Decal fade. |
| `Part_Transparency_Start` / `_End`, `Part_Transparency_Curve` | start median 1, range -3 to 55; end 1 | Library names for the same thing, with a bezier curve. |
| `Part_Size_Curve`, `Part_CFrame_Curve`, `Mesh_Scale_Curve` | bezier | Per-channel easing in the library. |
| `Part_RotSpeed_Start` / `_End` (NumberRange, degrees per second) | 81% zero; others 5-12 | Continuous spin about the mesh's own axis, with random sign from `MinInitRot`. |
| `MinInitRot` / `MaxInitRot` (Vector3 degrees) | mostly zero | Random initial orientation per emit. |
| `SpreadAngle` (Vector3 degrees) | mostly zero | Random cone offset per emit. |
| `RotAroundOrigin` | false (312 of 314) | Whether the spin is applied before or after the Start-to-End offset (orbit vs spin in place). |
| `SyncPosition` | false (356 of 364) | If true the mesh follows its host attachment/part every frame; if false it stays where it was born. |
| `Speed_Start` / `Speed_End` | 1 (range 0-1.5) | Time-scale ramp for the whole animation. |
| `Flipbook`, `FlipbookFadeOffset` | 113 models | Child decals named with frame numbers are played as a flipbook across the duration. |
| `Enabled` + `Rate` + tag "ConstantVFX" | Rate median 5 per second | Looping mode: emits `EmitCount` clones every `1/Rate` s while enabled. |
| `_EasyMeshEmitData` | JSON | Authoring-tool state. Not read at runtime. |

Out-of-range transparency: a start transparency of 4, 9, 50 or 55 with an end of 1 means the part is fully
invisible for most of the tween and then is still invisible at the end, so the *part* never shows; only its
decal (or, for Glass, its refraction) does. A negative start (-2, -3) holds the part fully opaque for the first
part of the tween before it starts to fade: with an ease-out curve the fade would otherwise begin on frame one.
This is a cheap way to get "hold, then fade" out of a single tween. Read `utilities.md` (distortion bubble) for
the Glass case.

Why Cubic,Out for the part and Sine,Out for the mesh scale: size and position should travel most of the way in
the first third (the shockwave reads as fast), while the secondary scale eases more gently so the two motions do
not land on the same frame `(inferred)`. 98% of all mesh tweens ease **Out**; only a handful ease In (implosions).

### 5.6 Other things the library emitter does by class

| Instance | Trigger | Behaviour |
|---|---|---|
| `Trail` | any | `Enabled = true` (12 trails carry `EmitDuration` 1-2.6 s for the caller to turn off). |
| `RayValue` tagged "CameraShake" | attributes `Amplitude` 2.5, `Frequency` 0.2, `FadeInTime` 0.3, `FadeOutTime` 2, `SustainTime` 1, `Falloff` 30, `PositionInfluence` (1,1,1), `RotationInfluence` (0.2,0.2,0.2) (defaults) | A camera shake authored *inside* the effect, with linear distance falloff from its host part. |
| `RayValue` (untagged) named after a property | `_START_VALUE`, `_END_VALUE`, `Duration` (0.2 s in 11 of 15), `Easing_Curve`, `ResetOnFinish` | Tweens the parent's property of that name. Used for PointLight brightness/range and similar. |
| `Model` with `SpinRotation`, `Scale_Start`, `Scale_End` | - | Spins and scales the whole model for `SpinDuration` (0.5 s default). |
| `Part` with attribute `Enabled` | - | Screen-locked part: resized each frame to fill the view at `PartDistance` (1.5 studs) in front of the camera. |
| Models tagged "BezierParticle", parts under "Rings"/"Debris"/"Lines" with a tagged attachment | - | Projectile-on-a-curve and procedural shockwave rings, debris and ground cracks. |

It also preloads textures: any effect root tagged "LoadVFXTextures" has every particle texture and mesh decal
assigned to a pooled hidden Decal, so the first emit does not pop in untextured. And it pools 100 parts for mesh
emits instead of cloning and destroying each time.

### 5.7 Automatic mesh firing from the particle helper

If the object passed to the simple emitter is a Model with a child folder named `MeshEffects_AutoFire`, every
child Model of that folder that has a `Start` part is fired through `MeshEmitModule` in one batched request
before the particles emit. A separate helper, `EmitMeshes(root)`, does the same for *every* descendant part
named `Start` whose parent is a Model (used by 4 modules). So an artist drops mesh pairs into a named folder and
they fire with the particles; the script needs no extra line.

---

## 6. Sound playback

One helper: `PlaySound(template, where, options)`.

- **Always clones** the template Sound and plays the clone. The template is never played directly, so the same
  sound can overlap itself and each instance can be repitched.
- `where` is an Instance (clone is parented to it, giving 3-D rolloff from that part or attachment) or a
  `Vector3` (a temporary attachment is created on Terrain at that point and destroyed when the sound is removed).
  Parenting to `workspace` gives a non-positional sound (used for cutscene audio).
- `options` is either a number (playback speed) or a table: `Speed` (absolute), `SpeedMultiplier` (relative to
  the template), `Volume`, `Looped`, `RollOffMinDistance`, `Name`, `SoundType = "Music"` (routes to the music
  group), `Attributes` (copied on), `InvisPersist` (a tag another system reads).
- Every clone is assigned to one master SoundGroup so the master volume setting applies.
- Non-looped clones destroy themselves on `Ended`. Looped ones are returned for the caller to stop.

Conventions measured across the modules (312 calls in 122 modules):

- **Pitch jitter** on repeated hits: `SpeedMultiplier` or speed drawn from 0.9-1.1 (also seen 0.95-1.1). Two
  identical samples within 200 ms sound like a machine gun; ±10% hides it.
- **Variant picking** by name suffix: three or so samples named `Hit1..Hit3`, chosen with a random integer.
- Sound is played on the **same line group as the burst it belongs to**, parented to the same part, so audio
  and visual share position and timing.
- Sounds are fired at the start of the effect, not delayed to match distance; rolloff handles distance.
- One screen effect ramps a sound's volume 0.5 → 1.6 over 0.6 s and back to 0 over 0.6 s to match a white-out.
- Sounds carry a `Subtitle` attribute in 36 cases (voice lines).

---

## 7. Threading and yield patterns

`Fire` is called synchronously by the dispatcher inside the remote's handler thread. Each remote event runs its
handler in its own thread, so a module **may yield** in `Fire` without blocking other effects; but when a batch
array is dispatched, the effects in the array run **in order in one thread**, so a yielding effect delays the
ones after it in the same batch. Utilities meant to be batched (shake, flashes, tween) therefore never yield at
top level; they spawn.

Measured across the 217 modules:

| Primitive | Modules | Calls | Used for |
|---|---|---|---|
| `task.wait(t)` | 141 | 760 | Sequencing phases inside one effect ("wind-up, then burst") |
| `task.delay(t, fn)` | 118 | 282 | Fire-and-forget follow-ups: turn off emitters, start fade, second hit |
| `task.spawn(fn)` | 37 | 255 | Parallel tracks (several limbs, several projectiles), per-item loops |
| `coroutine.wrap` | 21 | 33 | Older modules; same purpose as `task.spawn` |
| `Heartbeat` connection | 32 | 36 | Custom motion: projectiles, bouncing sparks, value-driven lerps |
| `RenderStepped` connection | 22 | 24 | Anything glued to the camera or to a moving part that must not lag a frame |
| TweenService `:Create` | 74 | 438 | Property animation |

Literal wait values: median 0.5 s; most common 0.5 (108), 1.0 (50), 0.1 (29), 0.15 (21). Literal delays: median
0.6 s; 0.5 (23), 0.35 (14), 0.25 and 1.0 (12 each).

Patterns:

1. **Linear script with waits** for the spine of the effect; `task.delay` for side branches that must not hold
   the spine up. A typical module: clone and place, emit, `task.wait(0.15)`, second emit and shake,
   `task.delay(0.35, disableEmitters)`, schedule destroy.
2. **Per-emitter delay lives in data** (`EmitDelay`), so a 12-layer staggered burst is one `EmitParticles` call
   and zero waits in code.
3. **Tween a NumberValue, read it on Heartbeat** when the thing animated is not a property (a Model pivot, a
   shake magnitude). The crater utility lerps each rock's pivot from 5 studs underground to its rest pose over
   0.2 s Quad Out this way.
4. **`RenderStepped` vs `Heartbeat`**: camera-relative holders, screen-space parts and "follow this part"
   distortion spheres use `RenderStepped` (or a bound render step at a priority after the camera) so they are
   positioned after the camera moves and before the frame draws. Physics-like motion uses `Heartbeat`.
5. **Guard after every yield.** The better modules re-check `obj and obj.Parent` after a wait; the target may
   have been destroyed. The older ones do not and can throw.
6. **Frame-rate independence.** Custom motion multiplies by `dt`. The one legacy shake that does not (a
   `for` loop of `task.wait(0.03)` steps writing random camera offsets) is the example of what to avoid: its
   duration is counted in iterations and its amplitude does not decay.

---

## 8. Staying in sync with the animation

**The effect modules do not listen to animation events.** Across all 217 modules there are zero
`KeyframeReached` and zero `GetMarkerReachedSignal` connections, and only 5 modules touch an AnimationTrack at
all (cutscene rigs and summoned creatures that play their own animation).

Sync is achieved by *who calls Fire, and when*:

1. The gameplay layer (weapon and skill definitions, outside the effect folder) owns the animation and its
   timing. It fires the effect at the moment of the wind-up, the swing or the hit. The extract shows weapon
   heavy-attack definitions calling the shared shake helper directly at their hit point.
2. A multi-phase ability is split into **several effect modules**, one per beat, each fired at its own moment
   (names ending in `_Part2`, `Hit`, `Start`, `End`, `Activate`). The effect code never has to know the
   animation length.
3. Inside one module, offsets from the fire moment are **hard-coded literals** tuned against the animation
   (`task.wait(0.15)`, `task.delay(0.35, ...)`), plus per-emitter `EmitDelay`.
4. Where animation speed can change, a multiplier is passed in (`speedMulti`, `SpeedMultiplier`, `Speed`: 4-6
   modules) and the module divides its waits and durations by it. The frame-driven cutscene player advances
   `dt * 60 * Speed` frames per render step for the same reason.
5. Effects that must stay on a moving limb are welded or attached to it rather than re-timed; the animation
   carries them.

Why this split is right: the server (or predicting client) is the only place that knows whether the hit
actually connected, so impact effects are fired by hit confirmation rather than by a keyframe that also plays on
a whiff. Anticipation effects are fired at ability start. The cost is that literals drift if the animation is
retimed, so keep each literal next to a comment naming the animation frame it matches.

Latency note: a server-fired effect arrives one network hop after the server decided the hit. The local
BindableEvent input exists so the attacker's own client can play its swing effects immediately and let only the
confirmation (hit sparks, shake) come from the server.

---

## 9. Reference implementation (original, generic)

A dispatcher with the same contract, and an emitter that honours the schema, including the attributes the
studied runtime leaves unread.

```lua
--!strict
-- EffectRuntime.luau (client)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MODULES = script:WaitForChild("EffectModules")
local FX_REMOTE = ReplicatedStorage:WaitForChild("FX") :: RemoteEvent
local FX_LOCAL = ReplicatedStorage:WaitForChild("FXLocal") :: BindableEvent

export type Request = { Type: string, [string]: any }
export type Effect = (params: Request) -> any

local Runtime = {}
local effects: { [string]: Effect } = {}
local fireCounts: { [string]: number } = {}

local debrisFolder = workspace:FindFirstChild("Debris") or Instance.new("Folder")
debrisFolder.Name = "Debris"
debrisFolder.Parent = workspace
Runtime.Debris = debrisFolder

-- Lifetime-based cleanup. Cheaper and more exact than the Debris service.
function Runtime.destroyAfter(instance: Instance, seconds: number)
	task.delay(seconds, function()
		instance:Destroy()
	end)
end

-- One cull rule for everything. Measure from the camera, not the character.
function Runtime.inRange(position: Vector3, range: number?): boolean
	local camera = workspace.CurrentCamera
	if not camera then
		return true
	end
	return (camera.CFrame.Position - position).Magnitude <= (range or 300)
end

function Runtime.fire(effectType: string, params: Request?): any
	local effect = effects[effectType]
	if not effect then
		return nil -- unknown types are ignored so old clients survive new content
	end
	local request: Request = params or { Type = effectType }
	request.Runtime = Runtime -- back-reference instead of a circular require
	fireCounts[effectType] = (fireCounts[effectType] or 0) + 1
	return effect(request)
end

-- Accepts one request or an array of requests. Each runs in its own thread so
-- a yielding effect cannot delay the rest of a batch.
function Runtime.handle(payload: Request | { Request })
	local list = if (payload :: any)[1] ~= nil then payload :: { Request } else { payload :: Request }
	for _, request in list do
		task.spawn(Runtime.fire, request.Type, request)
	end
end

function Runtime.topFired(n: number): { { name: string, count: number } }
	local rows = {}
	for name, count in fireCounts do
		table.insert(rows, { name = name, count = count })
	end
	table.sort(rows, function(a, b)
		return a.count > b.count
	end)
	return table.move(rows, 1, math.min(n, #rows), 1, {})
end

for _, module in MODULES:GetChildren() do
	if module:IsA("ModuleScript") then
		local ok, result = pcall(require, module)
		if ok and type(result) == "table" and type(result.Fire) == "function" then
			effects[module.Name] = result.Fire
		else
			warn(`effect module {module.Name} failed to load: {result}`)
		end
	end
end

FX_REMOTE.OnClientEvent:Connect(Runtime.handle)
FX_LOCAL.Event:Connect(Runtime.handle)

return Runtime
```

Differences from the studied dispatcher, on purpose: `pcall` around each `require` (one broken module no longer
kills every effect), and each batch entry gets its own thread.

```lua
--!strict
-- Emit.luau: attribute-driven emission
local TweenService = game:GetService("TweenService")

local Emit = {}
local rng = Random.new()

export type Context = {
	groundColor: Color3?, -- sampled under the effect
	groundMaterial: Enum.Material?,
	castColor: Color3?, -- caster's personal colour
	countScale: number?, -- quality scale, 1 = full
}

local function attr<T>(instance: Instance, name: string, default: T): T
	local value = instance:GetAttribute(name)
	return if value == nil then default else value :: any
end

-- Keeps the average of fractional counts instead of truncating them to zero.
local function resolveCount(count: number, scale: number): number
	local scaled = count * scale
	local whole = math.floor(scaled)
	if rng:NextNumber() < scaled - whole then
		whole += 1
	end
	return whole
end

local function tintByValue(color: Color3, multiplier: number): Color3
	local h, s, v = color:ToHSV()
	return Color3.fromHSV(h, s, math.clamp(v * multiplier, 0, 1))
end

local function applyColour(emitter: ParticleEmitter, context: Context)
	if emitter:HasTag("DontColor") then
		return
	end
	local useGround = attr(emitter, "UseGroundColor", false) == true
	if useGround and context.groundColor then
		local colour = context.groundColor
		if context.groundMaterial == Enum.Material.Grass or context.groundMaterial == Enum.Material.LeafyGrass then
			colour = attr(emitter, "GrassColor", colour) -- kick up dirt, not turf
		end
		emitter.Color = ColorSequence.new(colour)
	elseif attr(emitter, "UseCastColor", false) and context.castColor then
		local multiplier = attr(emitter, "FX_ValueMultiplier", 1)
		emitter.Color = ColorSequence.new(tintByValue(context.castColor, multiplier))
	end
end

local function blockedByMaterial(emitter: ParticleEmitter, context: Context): boolean
	if attr(emitter, "Ground_Only", false) and context.groundMaterial == nil then
		return true
	end
	local ignore = attr(emitter, "MaterialIgnore", "")
	return context.groundMaterial ~= nil and ignore ~= "" and context.groundMaterial.Name == ignore
end

local function emitOne(emitter: ParticleEmitter, context: Context)
	if blockedByMaterial(emitter, context) then
		return
	end
	applyColour(emitter, context)

	local delay = attr(emitter, "EmitDelay", 0)
	local count = attr(emitter, "EmitCount", 1)
	local window = attr(emitter, "EmitDuration", 0)
	local scaleStart = attr(emitter, "TimeScale_Start", emitter.TimeScale)
	local scaleEnd = attr(emitter, "TimeScale_End", scaleStart)
	local scaleTime = attr(emitter, "TimeScale_Duration", 0.1)

	local function run()
		if not emitter.Parent then
			return -- the effect was cleaned up during the delay
		end
		emitter.TimeScale = scaleStart
		if scaleStart ~= scaleEnd then
			TweenService:Create(
				emitter,
				TweenInfo.new(scaleTime, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out),
				{ TimeScale = scaleEnd }
			):Play()
		end
		emitter:Emit(resolveCount(count, context.countScale or 1))
		if window > 0 and not attr(emitter, "IgnoreEmitDuration", false) then
			emitter.Enabled = true
			task.delay(window, function()
				emitter.Enabled = false
			end)
		end
	end

	if delay > 0 then
		task.delay(delay, run)
	else
		run()
	end
end

local function emitBeam(beam: Beam)
	local duration = attr(beam, "EffectDuration", NumberRange.new(1)) :: NumberRange
	local length = rng:NextNumber(duration.Min, duration.Max)
	local width0Start = attr(beam, "Width0_Start", beam.Width0)
	local width1Start = attr(beam, "Width1_Start", beam.Width1)
	local fadeEnd = attr(beam, "Transparency_Scale_End", 1)
	local authored = beam.Transparency

	task.delay(attr(beam, "EmitDelay", 0), function()
		if not beam.Parent then
			return
		end
		beam.Width0, beam.Width1 = width0Start, width1Start
		beam.Enabled = true
		TweenService:Create(beam, TweenInfo.new(length, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out), {
			Width0 = attr(beam, "Width0_End", width0Start),
			Width1 = attr(beam, "Width1_End", width1Start),
		}):Play()

		-- Scale the authored transparency sequence toward fully transparent.
		local driver = Instance.new("NumberValue")
		driver.Value = attr(beam, "Transparency_Scale_Start", 1)
		local connection = driver.Changed:Connect(function(scale)
			local points = {}
			for _, key in authored.Keypoints do
				local shifted = if scale > 1
					then key.Value + (1 - key.Value) * (scale - 1)
					else key.Value * scale
				table.insert(points, NumberSequenceKeypoint.new(key.Time, math.clamp(shifted, 0, 1)))
			end
			beam.Transparency = NumberSequence.new(points)
		end)
		local tween = TweenService:Create(driver, TweenInfo.new(length), { Value = fadeEnd })
		tween.Completed:Once(function()
			connection:Disconnect()
			driver:Destroy()
			beam.Enabled = false
		end)
		tween:Play()
	end)
end

-- Emits everything under `root`. Work on a clone of the template, never the template.
function Emit.all(root: Instance, context: Context?)
	local resolved: Context = context or {}
	local targets = root:GetDescendants()
	table.insert(targets, root)
	for _, item in targets do
		if item:IsA("ParticleEmitter") then
			emitOne(item, resolved)
		elseif item:IsA("Beam") and item:GetAttribute("EffectDuration") ~= nil then
			emitBeam(item)
		elseif item:IsA("Trail") then
			item.Enabled = true
		end
	end
end

-- Longest time anything under root can still be visible; use it for cleanup.
function Emit.lifetime(root: Instance): number
	local longest = 0
	for _, item in root:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			local scale = math.max(attr(item, "TimeScale_End", item.TimeScale), 0.05)
			local total = attr(item, "EmitDelay", 0) + attr(item, "EmitDuration", 0) + item.Lifetime.Max / scale
			longest = math.max(longest, total)
		end
	end
	return longest
end

-- Stop looping layers and let live particles finish.
function Emit.stop(root: Instance, grace: number?)
	for _, item in root:GetDescendants() do
		if item:IsA("ParticleEmitter") or item:IsA("Beam") or item:IsA("Trail") or item:IsA("Light") then
			(item :: any).Enabled = false
		end
	end
	task.delay(grace or Emit.lifetime(root), function()
		root:Destroy()
	end)
end

return Emit
```

A module built on both:

```lua
--!strict
local Emit = require(script.Parent.Parent.Emit)

local GROUND = RaycastParams.new()
GROUND.FilterType = Enum.RaycastFilterType.Exclude

return {
	Fire = function(params)
		local runtime = params.Runtime
		local origin: CFrame = params.CFrame
		if not runtime.inRange(origin.Position, 300) then
			return
		end
		GROUND.FilterDescendantsInstances = { runtime.Debris, workspace:FindFirstChild("Living") }
		local hit = workspace:Raycast(origin.Position, Vector3.new(0, -8, 0), GROUND)

		local burst = script.Burst:Clone()
		burst.CFrame = origin
		burst.Parent = runtime.Debris

		Emit.all(burst, {
			castColor = params.Color,
			groundMaterial = hit and hit.Material,
			groundColor = hit and (if hit.Instance:IsA("Terrain")
				then workspace.Terrain:GetMaterialColor(hit.Material)
				else (hit.Instance :: BasePart).Color),
		})
		runtime.destroyAfter(burst, Emit.lifetime(burst) + 0.5)
	end,
}
```

---

## 10. Rules

1. One dispatcher, one table of `name -> Fire`. An effect is a ModuleScript in a folder; registering it is
   automatic. Never edit the dispatcher to add an effect.
2. Give modules a back-reference to the runtime in `params`; never `require` the dispatcher from a module.
3. Requests carry only who, where, how big, what colour, how long. All tuning lives in template attributes.
4. Accept an array of requests so the server can batch a hit's sparks, shake and flash into one packet.
5. Cull at the top of `Fire` with the camera distance. Default 300 studs; 150-200 for small sparks; 70-85 for
   anything that costs per-frame work; 500+ only for set pieces. Range-filter on the server too.
6. Clone templates; never emit from or mutate a template (beams and post-effects included).
7. Parent world-space clones to one debris folder that every raycast excludes. Use Terrain only for bare
   attachments. Follow characters with a welded proxy part, not by parenting into the character.
8. Every clone gets a destroy time when it is created: last emit + longest particle lifetime + margin. 3 s is
   the common answer for a burst; compute it when unsure.
9. End looping effects by disabling emitters, beams, trails and lights, then destroying after the longest
   lifetime. Never destroy a live emitter's parent to stop it.
10. Templates ship with `Enabled = false`. Emission is `Emit(EmitCount)` plus an optional `EmitDuration` window.
11. Put stagger in `EmitDelay` on the emitters, not in `task.wait` calls. One emit call per phase.
12. Fractional `EmitCount` must be resolved probabilistically or rounded up; truncation silently kills layers.
13. Use `TimeScale` to retime a whole emitter; do not hand-scale lifetime, speed and drag.
14. Tag layers for recolouring (`DontColor`, value multiplier, light, dark, black gradient) so one effect works
    in every caster colour with value contrast intact.
15. Ground-coloured debris: raycast excluding debris and characters, take terrain material colour or part
    colour, special-case neon and grass.
16. Clone every sound; jitter pitch 0.9-1.1 on anything that can repeat within a second; destroy on `Ended`.
17. Utilities that may be batched must not yield at top level. Spawn inside.
18. Camera-attached things update on `RenderStepped` (after the camera); motion uses `Heartbeat` with `dt`.
19. Re-check `instance.Parent` after every yield.
20. Effects are fired by the gameplay layer at the right beat (start, swing, confirmed hit). Split a multi-beat
    ability into several modules rather than one module with a long chain of waits. Pass a speed multiplier if
    the animation speed can vary and divide every literal by it.
21. Always restore global state (camera type, FOV, lighting values) through a single exit closure.

**Anti-patterns seen in the older code**

- Effects written inline in the dispatcher (95 of them): the file is 3,246 lines and every edit risks all effects.
  Newer effects are all separate modules.
- A fixed-step shake loop (`task.wait(0.03)` per step, random offsets, no decay, duration counted in steps).
  Replaced by a decaying noise shake.
- `coroutine.wrap` and deprecated `wait()`/`.Velocity` in old modules; newer ones use `task.*` and
  `AssemblyLinearVelocity`.
- Tweens created but never played; unused `RaycastParams`, `Random.new()` and service lookups copied into every
  module from a template file.
- Fractional emit counts left to truncate.
- Mixed parameter casing and two `Fire` signatures.
- Hard-coded `FieldOfView = 70` on restore instead of the value captured before the effect.
- Distance checks duplicated inline in 19 modules instead of calling the one cull function.

---

## Gaps

- The server-side sender (`ClientEffectsManager`, the network layer's `GetFXEvents`/`FireAllClientsInRange`) is
  not in the extract. Which effects use a dedicated remote, and any server-side rate limiting, are unknown.
- The gameplay layer that fires effects (skill definitions and their animation timing) is mostly outside the
  extract, so the claim that effects are fired at hit confirmation rests on the weapon heavy-attack definitions
  that are present plus the absence of animation listeners in the effect modules.
- No reader was found for `BaseEmitCount`, `EmitType`, `UseGroundColor`, `UseCastColor`, `Ground_Only`,
  `GrassColor`, `MaterialIgnore`, `DisableEffectReenable`. Their meanings in §5.2 are inferred from names and
  values. They may be consumed by server code or by an authoring plugin.
- The bezier curve attributes (`*_Curve`) are binary blobs; their shapes were not decoded beyond the default.
- The camera-shaker class used by the shake utility and the UI module used by cutscenes are not in the extract.
- No graphics-quality scaling exists in the source, so the `countScale` hook in §9 is a recommendation, not
  something observed.
