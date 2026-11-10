# DragonLightning

## 1. What the player sees

A red-orange lightning bolt drops from a dark cloud 192 studs up and hits a ground point: a 200-stud column of
flipbook bolts and jagged beam arcs, a blue-white-to-red contact burst, ground cracks, grey dust and a ring of rocks.
Everything visible happens in the first 0.3 s; smoke and scorch linger for up to 4 s.

Category: **slam/AoE strike (single-frame impact, world-placed, no caster dependency)**.

Script size: 40 lines. Asset: one Model (`Dragon_LightningBolt`) with two invisible parts and about 150 emitters, no
meshes, no lights, no pre-built beams. All of the look is in the particle stack; the script only places and fires it.

## 2. Timeline

Args: `p.Position` (world Vector3 of the strike, ground level), `p.ClientEffects` (dispatcher, used to fire sub-effects).

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Clone model, pivot to `Position` with identity rotation, parent to `workspace.Debris` | scheduled destroy at 5 s |
| 0.00 | Sound | id 18650085493 (thunder strike), volume 1, RollOffMinDistance 100, played at the position |
| 0.00 | `EmitParticles(model)` | ~145 emitters with no delay; one-frame burst |
| 0.00 | Camera shake | Duration 0.3, Intensity 25, Range 250 studs (only if the local character is within range) |
| 0.00 | Generic `ElectricArc` | 7 beam segments from 200 studs above to the ground, see section 6 |
| 0.00 | Generic `CraterRocks` | Size 2.5, Distance 15, 2 rings, centred on the strike |
| 0.05 | 3 delayed spark emitters (`specs1/2/3`) | EmitDelay 0.05: 16 + 16 + 10 particles |
| 0.00-0.10 | EmitDuration windows | fire tongues 0.1 s, cloud flash 0.1 s |
| 0.00-0.15 | EmitDuration windows | flipbook lightning sheet `Li`, ground glow 0.15 s |
| 0.00-0.20 | Inner-core streaks (`Inner` part, 6 emitters) | Enabled for 0.2 s, lifetimes 0.02-0.07 s: a strobing core |
| 0.00-1.20 | Cloud-level ring/glow (2 emitters) | Enabled 1.2 s |
| 0.00-2.00 | Cloud glow pulse (lifetime 0.07 s, size 0 -> 185) | Enabled 2 s: the cloud keeps flickering after the bolt is gone |
| 0.5-1.0 | Beam arcs finish shrinking | width 5 -> 0, Quad Out, random 0.5-1.0 s |
| ~4.0 | Last scorch decal particle fades | lifetime 4 s |
| 5.00 | Model destroyed | |

Total authored length: about 0.3 s of readable action, 2 s of sky flicker, 4 s of residue, 5 s cleanup.

There is **no anticipation in this module**. No telegraph, no charge. The warning has to come from whatever calls it
(a ground marker, or the lazer/roar animation); as a standalone it is a pure impact.

## 3. Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Shake | Intensity 25 -> shaker magnitude 1.25 (intensity x 0.05), roughness 9, fade-in 0.02 s, held 0.3 s then fade-out; position influence 0.55 studs per axis, rotation influence 0.18 | Medium hit. 0.3 s matches the visible bolt life (0.3-0.5 s) so the camera stops moving when the bolt is gone. |
| Range gate | 250 studs | Bolt is 200 studs tall and visible from far away; range is set a bit larger than the bolt height so anyone who can read it also feels it (inferred). |
| Blur / flash / colour correction | none | A repeated strike (boss rains several) would strobe the screen if each one flashed (inferred). The lazer module, which fires once, does use blur. |
| Lights | none | No PointLight anywhere. Brightness is faked with emitters at Brightness 50-160 and LightEmission 1. Cheap, and it does not pop in/out with the light-count limit. |

## 4. Mesh VFX

None. The only mesh-like content is generated at runtime by the generic `CraterRocks` helper (2 concentric rings of
ground-coloured rock props, base size 2.5, first ring radius about 0.6 x 15 = 9 studs, second ring about 2x that,
rising from 5 studs under the surface and tilted outwards, despawn default 3 s). Covered in its own breakdown.

The absence is itself a data point: a 0.3 s effect does not need mesh layers. Mesh tweens need at least ~0.15 s to
be read; here every layer is alive for 0.05-0.3 s.

## 5. Particle stack

Root part `Outer` is 22.6 x 0.8 x 21.2 studs, fully transparent, sitting on the ground. Attachments stack vertically
on it: y=0 (ground), y=3 (contact glow), y=53 (mid-column), y=101 (bolt centre), y=192 (cloud). Second part `Inner`
(7.25 x 0.8 x 6.7) carries only the core streaks. Colour family: red-orange `#ff4e18 -> #ff3737` on nearly everything,
with a blue accent `#5378ff` / `#3d6aff` only at the first 0-45 % of the contact burst.

### 5a. The bolt column (y = 101, 53, and tall quads)

| Emitter | Tex / flipbook | Count | Life | Size | Squash | Brightness / LE | Why |
|---|---|---|---|---|---|---|---|
| lightnning x4 | 11861802341, 13591270664, 13771290435, 17005532550, all 4x4 OneShot at 32 fps | 1 each | 0.3-0.5 | 36, 41, 50, 75 constant | -2.25, -1.12, +2.25, +1 | 3-5 / 1; one copy is blue `#5784ff` | Four different bolt flipbooks at the bolt midpoint, each stretched vertically with Squash so a ~50-stud quad covers a 200-stud column. Four textures = four silhouettes overlapping, so the bolt never looks like a single sprite. |
| Lightning Strike | 112181266057456, 4x4 at 60 fps | 1 | 0.4 | 44 | 1.1 -> 3.3 | 15 / 1, FacingCameraWorldUp, ZOffset -0.5 | Main upright bolt. Squash grows over life, so it elongates as it plays: reads as the bolt driving down. |
| elec4 (y=53) | 124027613616091, 4x4 Random | 1 | 0-0.2 | 257 constant | 0.2 +-0.4 | 100 / 1 | One giant 257-stud sheet for a flash-frame of branching. Brightness 100 with a lifetime that can be near 0: an impact frame made of one particle. |
| Lightning x2 (ground, tilted) | 98123739622251 / 107290544126158, 4x4 | 1 each | 0.07-0.19 | 82 / 61 | -0.3..-1.1 | 90 / LE -3 | Negative LightEmission with high brightness: dark-edged bolts that hold contrast against a bright sky. Speed up to 2624 with drag 31 throws them outward in 2 frames. |
| speclighting x2 | 126278446906335, 2x2 Random 30 fps | 2-3 | 0.01-0.05 | 41-47 | flips -0.5..1.5 | 50 / 1 | Sub-frame white-hot flicker at the base. |
| scrape | 131197606107666 | 3 | 0.05 | 35, with the size curve dropping to 0 three times | oscillates -2.2..+1.3 | 160 / 1 | Size and squash keyframed to stutter: one particle looks like several frames of jagged flicker. |

### 5b. Contact flash and glow (y = 0 to 3)

| Emitter | Tex | Count | Life | Size | Notes | Why |
|---|---|---|---|---|---|---|
| Flash1 / Flash2 | 12015608187 / 11934418999 | 1 each | 0.1 / 0.19 | 0 -> 71 -> 28 and 0 -> 54 -> 18 (peak at 10 % of life) | Brightness 11-12, ZOffset 6 | Pops to full size in 0.01-0.02 s then shrinks: the impact frame. ZOffset 6 puts it in front of everything. |
| Glow1 | 9515524899 (soft glow) | 1 | 0.56 | 105 -> 109 | transparency 1 -> 0 at 10 % -> 0.5 at 20 % -> 1 | Wide bloom that outlives the flash by 0.4 s so the brightness decays instead of cutting. |
| Glow (y=3) | 16879789169 | 1, enabled 0.15 s | 0.07 | 0 -> 131, exponential | VelocityPerpendicular, ZOffset 5 | Flat ground disc that expands in 4 frames: fake light pool on the floor. |
| Rays | 12015608405 | 5 | 0.09-0.18 | 14 -> 57 | Squash 0.25, flat on ground | Star rays radiating on the floor. |
| glow x2 (flat + upright) | 16879789169 | 1 each | 0.32 | 124 constant | transparency 0.75 -> 1; one flat, one upright with Squash -1.4 | A cross of two soft quads gives volume from any camera angle. |
| flare | 15501874945 | 1 | 0.4 | 34 -> 132 pulsing | LockedToPart | Lens flare that pulses twice. |

### 5c. Contact burst with blue-to-red gradient (`Charge` attachment)

About 20 emitters, all with Color `#5378ff` at 0 -> `#fa3e07` at 0.45 -> `#ff3c00` at 1, Drag 5, flat
(VelocityPerpendicular), Speed 1-17, size 0 -> 30-77 with an ease-out curve, transparency held at 0 until 50 % of
life then to 1. Lifetimes are staggered: 0.05-0.1, 0.1-0.23, 0.25-0.54, 0.43-1.07, 0.85-1.43.

Why: the blue first half is the hottest point of the strike (blue reads hotter than red), and it is the only cool
colour in the effect, so the eye goes to the contact point. Staggered lifetimes with one shared curve give a burst
that peels away in layers instead of one ring fading uniformly. Two `Star` emitters (tex 114679718942295, size
0 -> 13 -> 0 -> 16 -> 0, ZOffset 4, pure blue) blink twice inside 0.13-0.4 s.

### 5d. Sparks

| Emitter | Tex | Count | Life | Speed / drag / accel | Size | Why |
|---|---|---|---|---|---|---|
| Sparks | 15287960804 | 4 | 0-1.5 | 213-378 / 7 / -105 | 10.6 -> 0 by 33 % | Long streaks, VelocityParallel, Brightness 15. |
| Spark x2 | 129831763599539 / 108441872075772 | 8 + 2 | 0.2-0.4 | 202-353 / 7 / -147..-294 | 21.7 -> 0 | Fast radial streaks; heavy gravity bends them inside 0.3 s. |
| Spark3 | 124478322824231 | 15 | 0.2-0.4 | 234-468 / 7 / -211 | 0 -> 7.4 -> 0 | Fine needles in a 90 degree cone upward. |
| specs1/2 (delay 0.05) | 82960878212619 / 17288020718 | 16 + 16 | 0.3-2.0 | 47-474 / 6-12 / upward +28..57 | 3-4 -> 0 | Small embers that float **up** (positive Y accel) after the hit: heat rising. Delayed 0.05 s so they appear out of the flash, not under it. |
| Spec / Spec26 | 134851363436362 / 16879806460 | 8 + 5 + 11 | 0.3-2.0 | 3-224 / 1-4 / -54..-125 | 2.6-6 -> 0 | Falling embers; these give the 1-2 s tail. |

Rule visible here: speed 200-470 with drag 6-7 means a spark covers most of its distance in the first 0.1 s and then
hangs. High speed + high drag = "explodes then floats".

### 5e. Smoke, dust and shockwaves

| Emitter | Tex / flipbook | Count | Life | Speed / drag | Size | Colour / light | Why |
|---|---|---|---|---|---|---|---|
| Rise Smoke1 | 14945509165, 4x4 OneShot | 12 | 0.25-1 | 41-306 / 16, accel -128 | 0 -> 28, ease-out | grey `#7d7d7d`, LE 0.35 | Vertical dust column kicked up by the hit; drag 16 stops it in ~0.1 s. |
| Smoke x5 + wet + gsmoke1 | 8527116276, 92314732309853, 92784624481198, 83953562979175, 14842097696 (8x8), 78972929888306 | 1-9 each, ~29 total | 0.5-3.5 | 30-163 / 1.9-5.3, accel -11..-66 | 0 -> 12-30 | `#5b5b5b`, LE 0.3, LightInfluence 0.5, attribute `UseCastColor` | Radial ground dust on an attachment rotated 90 degrees so "Front" is up. Attribute marks it for tinting by the caster/ground colour. |
| shock / shockwave / Impact559 | 8048608283, 8904012224, 15333806932 | 4 / 3 / 6 | 0.35-1.33 | ~0 | 0 -> 101, 0 -> 77, 0 -> 51 | grey, flat | Grey dust rings, 50-100 studs across. Three textures and three lifetimes so the ring edge is ragged. |
| Shocks | 96507975999098 | 3 | 0.1-0.2 | 0 | 0 -> 142 | grey, LE 1 | Fast thin shock ring: 142 studs in ~0.2 s. Largest element; sells the scale. |
| wave1 / wave2Cresc / A / iMpshock | 123132013842454, 136438779875887, 77071479586699, 70663947736813, 88712490831441 | 1-3 each | 0.1-0.3 | 0 | 0 -> 41-85 | red-orange, LE 1 | Coloured rings under the grey ones. |
| Wind x3 | 73884539912486, 78640699743223, 97686541749281 | 2-3 each | 0.25-1.25 | 0 | 13 -> 63-89 | pale, transparency 0.74-0.89 start | Barely visible air rings. They add motion without adding brightness. |
| Space Smoke 1 | 92739826225814, 4x4 | 2 | 1.1 | 4-85 / 2 | 0 -> 37 | colour ramps `#ffe1d1 -> #f84f2f -> #6c1707 -> #120402` | Fire that cools to black: the only emitter that changes hue through life, used as the hot-smoke bridge between flash and grey dust. |

### 5f. Ground residue

| Emitter | Tex | Count | Life | Size | Look | Why |
|---|---|---|---|---|---|---|
| outsidecrack / cracksmall | 94469326409661 / 127729105580512 | 1 each | 0.5 / 1.5 | 44 / 30 constant | flat, Speed 0.01, LE -1 or black, transparency 0.26-0.5 -> 1 | Particle used as a decal: Speed 0.01 downward + VelocityPerpendicular lays the quad on the ground with random yaw. |
| Cracks x4 | 79992075256136, 93199376039040, 74887324199266 | 1 each | 0.5, 1, 4, 4 | 0 -> 61-74 | Brightness 0 (unlit dark) and one LE -1 | Scorch that stays 4 s after a 0.3 s strike. The mark is what tells a late-looking player where it hit. |
| Rock | 133048383842937, 2x2 | 8 | 0.26-0.77 | peak 2.3 | LE -1, attrs `GroundColor`, `Material_Blacklist=Water` | Small debris chips tinted by the floor colour, suppressed over water. |
| Fire x4 | 123465402549596 / 13261053113, 4x4 | 1-3 | 0.23-0.76 | 0 -> 22-47 | attrs `Ground_Only`, `Use_Ground_Color` | Ground-hugging flame tongues that only play on solid ground. |

### 5g. Cloud (y = 192)

4 `cloud` emitters (tex 92657622289676, 77425847538830, 94067556599145), 1-7 particles, lifetime 0.5-2 s, size
15-102 studs, dark grey `#313131`-`#787878`, Brightness 0, transparency in-out (1 -> ~0 at 13 % -> 1). Plus an orange
glow pulse (lifetime 0.07 s, 0 -> 185 studs) kept enabled for 2 s.

Why: a bolt with no source looks like a sprite pasted in the air. A dark cloud at the top end, unlit (Brightness 0)
so it reads as silhouette, gives the bolt an origin, and the 2 s of glow pulses up there keep the sky alive while
the ground residue fades.

## 6. Beams, sound, scripting

**Beams (runtime, generic ElectricArc helper).** Called with Amount 6, Life 10, CurveSize 1, Range 60, Thickness 5,
start = strike point + 200 studs up, target = strike point, colour `#ff8a8a` (pale red). The helper builds
Amount + 1 = 7 chained Beam segments between attachments spaced evenly along the line, each joint offset by a random
+-6 studs per axis (Range / 10). Each beam: width 5 at both ends, Brightness 5, LightEmission 0, no texture (solid
ribbon), 6 segments, curve 1. Life is random 0.5-1.0 s (Life/2..Life, divided by 10): joints drift with a Quad Out
tween while width tweens 5 -> 0, attachments destroyed at 2x life.

Why both particles and beams: the flipbook quads face the camera and give detail but are flat; the beam chain is a
real 3D polyline with parallax, 200 studs long, and it lingers 0.5-1 s as a thinning after-image. The pale colour
(`#ff8a8a`, lighter than the `#ff4e18` particles) makes the beam the hot core inside the saturated glow.

**Sound.** One sample, volume 1, min rolloff distance 100 studs (full volume inside 100 studs: a big-world event),
fired on the same frame as the visuals. No pitch randomisation here; if several strikes land in a row they will
sound identical (flaw).

**Scripting technique.** Fire-and-forget: clone, pivot, parent, schedule destroy, emit, then call three generic
sub-effects through the dispatcher. No connections, no yields, nothing to clean up besides the timed destroy.

```lua
--!strict
-- One-shot world strike: place a prebuilt particle model and fan out to shared sub-effects.
local Debris = game:GetService("Debris")

type StrikeArgs = { position: Vector3, effects: { fire: (name: string, args: { [string]: any }) -> () } }

local function strike(template: Model, args: StrikeArgs, emitAll: (Instance) -> (), shakeAt: (Vector3, number, number, number) -> ())
	local fx = template:Clone()
	fx:PivotTo(CFrame.new(args.position))
	fx.Parent = workspace:FindFirstChild("Debris") or workspace
	Debris:AddItem(fx, 5) -- longest particle lifetime (4 s) plus margin

	local ground = fx:GetPivot()
	emitAll(fx)
	shakeAt(ground.Position, 0.3, 25, 250) -- duration, intensity, audible range

	args.effects.fire("ElectricArc", {
		startCFrame = ground * CFrame.new(0, 200, 0),
		targetCFrame = ground,
		segments = 6, jitter = 6, width = 5, life = 1,
	})
	args.effects.fire("CraterRocks", { position = ground.Position, size = 2.5, radius = 15, rings = 2 })
end
```

## 7. Why it works / what to steal

1. **Build height with stacked attachments, not one emitter.** Ground (0), contact (3), mid (53), centre (101), cloud
   (192). Each level has its own job, and the bolt reads as 200 studs tall from any distance.
2. **Stretch quads with Squash instead of making huge square particles.** A 36-75 stud particle with Squash +-1..2.25
   covers a tall narrow column without a 200-stud-wide overdraw rectangle.
3. **Layer 4-6 different bolt flipbooks at once, 1 particle each.** Variation comes from different textures, not from
   count. Typical count for hero layers here is 1-3.
4. **Impact frame recipe:** one particle, lifetime 0.05-0.2 s, Brightness 50-160, LightEmission 1, ZOffset 4-6, size
   40-260 studs. Add one flash whose size curve peaks at 10 % of life and shrinks after.
5. **Give the brightest moment a cool accent.** Blue at 0-45 % of the contact burst's colour ramp, red after.
6. **Spark formula:** speed 200-470, drag 6-7, gravity -100 to -300, lifetime 0.2-0.4 s for the burst; add a second
   set with speed under 230, drag 1-4, lifetime up to 2 s for the tail; add a third set with **upward** acceleration
   and EmitDelay 0.05 s for rising embers.
7. **Residue outlives the hit by 10x.** 0.3 s strike, 1.5-4 s cracks/scorch, 1-3.5 s smoke. Flat decal particles:
   Speed 0.01, VelocityPerpendicular, random rotation, constant size, transparency fade only.
8. **Dark elements for contrast:** Brightness 0 cracks, LightEmission -1 to -3 bolts, unlit cloud. An all-additive
   effect washes out on bright maps; the negative-emission layers keep an outline.
9. **Environment awareness through attributes** (`GroundColor`, `Use_Ground_Color`, `Ground_Only`,
   `Material_Blacklist=Water`, `UseCastColor`): debris and ground fire are tinted or suppressed by what was hit.
10. **Shake length = visible action length** (0.3 s for a 0.3 s bolt), range a little larger than the effect's size.
11. **Keep a 3D element under the billboards** (the jittered beam chain) so the effect has parallax and an after-image.
12. **Give the bolt a source** (cloud + flicker at the top) and keep that source alive ~2 s.

### Flaws / anti-patterns

- No telegraph inside the module; depends entirely on the caller for fairness.
- No pitch/volume variation on the sound; repeated strikes are identical.
- ~150 emitters for one strike. Many are near-duplicates (six `extraimpact`, six `Gparticles`, four `Fire`) that could
  be merged; if the boss rains 10 bolts this is 1,500 emitter emits in a frame.
- Leftover naming from other effects (`Kokuuritouch`, `hakiColor`, an emitter with EmitCount 0, an empty
  attachment) shows the model was assembled by copy-paste; harmless but makes maintenance harder.
- The strike is always world-upright (identity rotation); on a slope the flat rings and cracks clip into the hill.
  A surface-normal align would fix it.
- No light and no screen flash: correct for spam, but a single big strike at night will not light nearby walls.

## Gaps

- The dispatcher-side handling of attributes `UseCastColor`, `GroundColor`, `Use_Ground_Color`, `Ground_Only`,
  `Material_Blacklist`, `ChangeColor`, `EmitType` was not traced here; behaviour is described from the names (inferred).
- Rate values for emitters that use `EmitDuration` are engine default or not present in the compact dump, so the
  particle count during enabled windows is not quantified.
- `CraterRocks` tween timings were only read as far as placement; see its own breakdown.
