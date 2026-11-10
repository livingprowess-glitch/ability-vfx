# WhiteWalker_RockBarrage

## 1. What the player sees

An icy whirlwind bursts from the caster's feet and 18 frost-outlined boulders fade in and orbit them at a 24-stud
radius for about 2 s, then the ring lifts 15 studs, collapses into one clump overhead with two escalating
shockwaves. On a server signal the clump fires the boulders one every 0.1 s at the targets; each one that hits
terrain bursts into dust with its own small shake.

Category: **summon/charge-up into multi-projectile barrage** (aura + orbiting mesh props + projectiles + impacts).
This is a long multi-stage module driven by one Heartbeat loop.

## 2. Timeline

Args: `p.Character` (caster) and, read late, `p.TargetCFrames_Folder` (a folder of object values whose `Value` is a
target instance; its pivot is sampled at launch). The whole effect is skipped if the camera is more than 1000 studs
from the caster. The orbit centre is captured once (caster pivot + 8 studs up) and never follows the caster.

| t (s) | What fires | Values |
|---|---|---|
| 0 | 18 rocks cloned in one frame, all at the orbit centre | uniform scale 0.25-1.2, mesh Transparency 1 -> 0 over 0.75 s (default Quad Out), highlight hidden |
| 0 | `WhirlwindRockMoveVFX` at the root part's CFrame | particles (33 emitters, one burst) + 10 mesh layers; destroyed at 10 |
| 0 | `WhirlwindRockIdleVFX` clone parked in the debris folder | re-fired below; destroyed at 10 |
| 0 | Sounds: wind loop, startup, startup 2 | all at the root position |
| 0 .. 1.0 | Orbit radius grows linearly 0 -> 24 studs (x0.9-1.1 per rock) | 1 s, no easing |
| 0 .. end | Heartbeat: spin the trail part 360 deg/s; each rock orbits at 0.5-1.5 rev/s | orbit plane tilted up to +-19 deg on two axes, centre jittered +-2.5 studs per rock |
| 0.2, 0.4 .. 2.2 | Idle mesh layers re-fired every 0.2 s at caster pivot + 6, random yaw | 4 meshes per tick, 11 ticks, each lives 0.45-0.6 s (about 3 generations overlap) |
| 0.35 | `RockSwirlParticles` placed 2.7 studs below the root (ground) | 7 emitters that are simply enabled in the template, Rate 1-45/s |
| 0.75 .. 1.5 | Rock highlights fade in to fill 0.8 / outline 0.5 | 0.75 s tween |
| 1.5 | Emitters and trails on the whirlwind model disabled | in practice: the 6 orbiting trails |
| 2.0 | Ground swirl emitters disabled | 1.65 s after they started |
| 2.25 | **Stage 2**: idle meshes stop; wind loop volume -> 0 over 1 s | |
| 2.25 | Orbit centre tweens +15 studs up over 0.75 s (Quad Out); radius scale 1 -> 0.15 over 0.5 s (Cubic In) | radius 24 -> 3.6 studs; each rock's orbit frame also tumbles at up to +-50 deg/s on X and Z |
| 2.25 | Rock emitters/trails off; rock highlights fade to 1 over a random 0.4-1 s | |
| 2.52 | `CombineRockFX_Pre` at the raised centre + `RockImpact1` + shake | Duration 0.25, Intensity 30, Range 90 |
| 3.05 | Radius scale 0.15 -> 0 in 0.1 s (Cubic In); `CombineRockFX_Mesh` + `CombineRockFX` + `RockImpact2` + shake | Duration 0.25, Intensity 50, Range 90 |
| 3.40 | Start polling every frame for the caster status `Signal_RocksReady` | server decides when the volley starts |
| T0 (>= 3.40) | Volley: one rock per 0.1 s gets a target; `RockShootVFX` 20 studs along its path + shoot sound | 18 rocks = 1.7 s; targets are cycled round-robin; fallback target is 50 ahead / 5 below the root |
| T0 + flight | Rock moves 300 studs/s; per-frame raycast along the step; on hit: rock destroyed, `WormArcFX` + impact sound + shake | Duration 0.25, Intensity 20, Range 60; impact model destroyed after 3 s, muzzle after 1.5 s |
| T0 + 1.8 + 3 | Heartbeat disconnected | |

Total: 3.4 s of fixed choreography, a server-controlled hold, a 1.8 s volley and up to 3 s of flight.

Why these beats: 0.75 s fade-in + 1 s radius growth means the ring is fully formed at 1.0 s and the player gets
1.25 s of readable "armed" state before it moves. The collapse is a two-hit accent (2.52 and 3.05, 0.53 s apart):
the first hit is the rocks crunching together, the second is the clump locking. The shake goes 30 then 50, so the
second beat is the peak. Per-rock impacts are only 20 at a shorter range (60), because 18 of them arrive within
2 s and would otherwise stack into a constant rattle.

## 3. Camera, screen and lighting

| Moment | Shake (Duration / Intensity / Range) | Shaker magnitude (x0.05) | Why |
|---|---|---|---|
| 2.52 pre-combine | 0.25 / 30 / 90 | 1.5 | first accent; long range because the event is 23 studs in the air and visible from afar |
| 3.05 combine | 0.25 / 50 / 90 | 2.5 | peak of the wind-up, the biggest single beat |
| each rock impact | 0.25 / 20 / 60 | 1.0 | repeated up to 18 times, so kept below the wind-up and local |

All use the shared shaker defaults: roughness 9, fade-in 0.02 s, position influence 0.55, rotation influence 0.18.
Shake is only applied to a player whose character is inside Range of the point.

No lights, blur, colour correction or FOV change. Screen-space emphasis comes from:

- **Per-rock Highlight** (occluded depth mode): fill (174, 255, 250) at 0.8 transparency, outline (126, 203, 255)
  at 0.5. Faded in from 1 between 0.75 and 1.5 s, faded out over 0.4-1 s at stage 2. Why: grey slate rocks on grey
  terrain have no silhouette; a pale cyan rim marks them as magic and ties them to the ice palette. Fading it in
  after the mesh (not with it) gives a two-step "rock appears, then gets charged" read. Random fade-out times stop
  18 outlines blinking off on the same frame. 18 Highlights is over half the engine's ~31 visible limit, a real
  cost if two casters overlap (see flaws).
- **A glass bubble mesh** with a default Highlight inside it at 0 and at 3.05 (section 4).

## 4. Mesh VFX

All layers use the Start/End mesh tween helper (clone Start, tween Size + CFrame + Transparency to End, Cubic Out
unless noted). Offsets are relative to the model's ground burst part, which sits at the caster's root.

### 4a. Burst at t=0 (`WhirlwindRockMoveVFX.MeshEffects`)

| Layer | Mesh / decal | Material, colour | Start size -> end size | Offset Y start -> end | Rotation | Dur (s) | Transp. |
|---|---|---|---|---|---|---|---|
| `AnotherWind` | 7430299023 (flat wind ring) | Neon #a2a2a2, double sided | 22.4 x 10.6 x 22.4 -> 74.4 x 8.6 x 74.4 | +0.6 -> -0.4 | yaw 180 deg | 0.45 | 0.7 -> 1 |
| `TBottom` | 7472102456 (ground ring) | Neon #f8f8f8 | 6.6 x 0.7 x 6.6 -> 37.9 x 3.0 x 37.9 | -3.3 -> -2.2 | none | 1.0 | 0.8 -> 1 |
| `Wind` | 5922911496 (funnel) | Neon #4995f8 | 23.7 x 14.3 x 25.5 -> 10.7 x 29.1 x 11.5 | -3.4 -> +9.7 | yaw 75 deg | 1.2 | 0.93 -> 1 |
| `a` | 4933939180 (swirl cylinder) | Neon #ababab | 17.8 x 3.1 x 18.0 -> 32 x 36.2 x 32 | -2.2 -> +4.3 | yaw -100 deg | 1.8 | 0.7 -> 1 |
| `ShootMesh` | 4681227436 (wind dome) | Neon white | 7.2 x 4.3 x 7.2 -> 36.2 x 12.2 x 36.2 | -2.4 -> -1.6 | yaw 180 deg | 0.1 | 0 -> 1 |
| `Model` (pillar) | 7167100055 | Neon #0989cf | 1.2 wide x 35.2 tall -> 28 wide x 6.1 tall | +1.0 -> -6.1 | none | 0.1 | 0 -> 1 |
| `Glass` | 14425625600 (sphere) + Highlight | Glass #f8f8f8 | 0 -> 36.8 cube | -6 | none | 0.6 | 0 -> 1 |
| `Mesh1` | card 8501563708, decal 16892258895 (HDR x6.1) | decal only | 36.8 tall x 3.6 wide -> 7.7 tall x 40 wide | +12.5 -> -7.4 | none | 0.3 | decal 0 -> 1 |
| `Mesh2` | card 8501563708, decal 18863726865 | decal only | 15.2 tall x 3.5 wide -> 18.5 tall x 39 wide | +3.5 -> -0.2 | yaw 126 deg | 0.6 (decal Quad Out) | decal 0 -> 1 |
| `Mesh3` | card 8501563708, decal 16892258895 (HDR x6.1) | decal only | 22.4 tall x 2.2 wide -> 18.4 tall x 16.4 wide | +10.4 -> +7 | none | 0.1 | decal 0 -> 1 |

Why each choice:

- **Durations are staggered 0.1 / 0.3 / 0.45 / 0.6 / 1.0 / 1.2 / 1.8 s from one trigger.** Fast layers (white
  dome, blue pillar, thin card) are the impact frame; mid layers are the shockwave; slow layers (funnel, swirl
  cylinder) are the lingering wind that bridges into the orbit phase. One emit call, seven different lengths, no
  script timing.
- **Tall-thin to short-wide (pillar, `Mesh1`)**: a 35-stud column that flattens into a 28-40 stud disc in
  0.1-0.3 s while dropping 7-20 studs reads as energy slamming down into the ground and spreading. This is the
  "strike" that justifies rocks coming out of the floor.
- **Wide-low to narrow-tall (`Wind`)**: the opposite motion, 25 wide x 14 tall becoming 11 wide x 29 tall and
  rising 13 studs over 1.2 s, is a funnel tightening upward: the tornado that lifts the rocks. It starts at 0.93
  transparency, so it is only a tint.
- **Yaw 75-180 deg during the tween**: the wind textures are radial, so rotation is the only thing that makes them
  look like moving air. Cubic Out puts most of the spin in the first third.
- **Flat rings sit 2-3 studs below the root** (floor level for a standing character) so they hug the ground.
- **Glass sphere 0 -> 36.8 with Glass material**: a refraction bubble that distorts what is behind it for 0.6 s.
  Centred 6 studs under the root so only a ~12-stud dome shows above ground.
- **Start transparency 0.7-0.93 on the big neon meshes** (they reach 32-74 studs): large additive shapes must
  start mostly transparent or they blank the screen; only the 0.1 s layers start opaque.

### 4b. Looping idle (`WhirlwindRockIdleVFX.MeshEffects`, re-fired every 0.2 s at pivot + 6, random yaw)

| Layer | Mesh / decal | Start -> end | Rotation | Dur | Transp. |
|---|---|---|---|---|---|
| `Spin` | SpecialMesh 136867373491158, decal 107138475066304, negative mesh scale | scale (2.2, 5.3, 2.2) -> (7.8, 2.9, 7.8), drops 4.9 studs | yaw 176 deg | 0.5 | decal 0.7 -> 1 |
| `gig` | SpecialMesh 104200487677378, decal 99376117551803, negative scale | scale (2.1, 3.5, 2.1) -> (9.9, 2.5, 10), drops 2.2 | yaw 150 deg | 0.45 | decal 0.5 -> 1 |
| `wind3` x2 | 4681227436 (wind dome), Neon -> SmoothPlastic white | 21.3 x 5.9 x 20.6 -> 71.4 x 21.3 x 69.9, rises 6.2 | yaw 180 / 100 deg | 0.6 | 0.8 -> 1 |

Why: a sustained wind made from one-shot tweens. Period 0.2 s against lifetimes of 0.45-0.6 s gives 2-3 overlapping
copies at different phases; the random yaw per tick hides the repetition. It is cheaper to author than a looping
animated mesh and stops cleanly by just not firing again. The 70-stud end size is deliberately wider than the
24-stud orbit so the rocks appear to be inside the storm. Negative SpecialMesh scale turns the mesh inside out so
the decal is visible from the caster's side (inferred).

### 4c. Combine implosion at 3.05 (`CombineRockFX_Mesh`, 23 studs above the caster)

| Layer | Start -> end | Rotation | Dur | Transp. |
|---|---|---|---|---|
| `AnotherWind` x2 (7430299023) | 107 x 12.4 x 107 -> 7.5 x 3.6 x 7.5 | tilted 48.5 and 38 deg off horizontal, yaw 180 deg | 0.25 | 0.88 -> 1 |
| `Glass` (14425625600) | 0 -> 36.8 | none | 0.6 | 0 -> 1 |

Why: the only **shrinking** meshes in the module. Two 107-stud rings on crossed tilted planes collapsing to 7.5
studs in 0.25 s pull the eye to the point where the rocks have just merged, then the glass bubble expands out of
it. Inward first, outward second is the standard "gather then release" pair, and the tilt makes the rings read as
3D orbits instead of ground rings (the event is in the air, there is no ground to hug).

### 4d. The rock prop

MeshPart 5644846238, Slate, #635f62, 9.5 x 4.7 x 10.2 at scale 1, scaled 0.25-1.2 (2.4 to 12 studs long). Two
trails between attachments ~8 studs apart: dust (tex 5699911427, grey, lifetime 0.14) and magic (tex
102053557868379, #6bd8da, LightEmission 1, lifetime 0.1, WidthScale 0.5). Continuous emitters on the rock (see 5).
Why a 5x size range: mixed sizes make 18 copies of one mesh look like a rubble field. Why trails this short
(0.1-0.14 s): at orbit speed (24 studs x 2 pi x 0.5-1.5 rev/s = 75-226 studs/s) that is an 8-30 stud streak, long
enough to draw the orbit path without closing into a full ring.

## 5. Particle stack

Counts are `EmitCount` for burst emitters; "rate" means the emitter is left enabled.

### t=0 ground burst (`Startice`, 25 emitters, attachment 3.4 studs below root)

| Role | Examples (tex) | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| Core flash | `wave` 9556807995 | 6 | 0.02-0.12 | 0 -> 25.5 | Brightness 55, LightEmission -5, white -> blue -> near-black ramp, flat on ground |
| Rings | `Ring` 122878297110914, `Shock` 96081124815628, `Wave` 107010242593227, `Water` 92158603048457 | 1-2 each | 0.1-0.6 | 0 -> 23-37 | VelocityPerpendicular, RotSpeed 150-350 on the ring |
| Wind swirls | `Wind` x7 (72558801694475, 73797719822860, 15811890822, 104218984555791, 71539114081580, 82704478244812), `w` | 1-6 each | 0.2-1.6 | 0 -> 12-51 | flat, Brightness 0.02-2 (mostly faint), RotSpeed up to 850 |
| Spikes | `Spike` 123666961721550 (4x4) | 15 | 0.05-0.29 | 5.2 -> 9.9 -> 0 | Speed 57-88, upward accel +151, VelocityParallel |
| Smoke | `Smoke` x6 (76719524962789, 70406282944999, 125085407527682, 11799607237, ...) | 4-14 each | 0.3-1.5 | 0 -> 10-34 | Speed 65-266, Drag 4-13, grey, LightEmission 0-0.6 |
| Glow | `Glow` x2 77024587778878 | 1 each | 0.25 | 0 -> 35.8 | #3982ba; one flat, one camera-facing at ZOffset 5 |

### t=0 ice debris (`ice vfx`, 14.8 x 10.2 x 18.7 box volume)

| Emitter | Tex | Count | Lifetime | Motion | Size | Brightness |
|---|---|---|---|---|---|---|
| `glass` x3 | 13413826512 (8x8), 118548986523217 (4x4), 72150928997316 (2x2) | 24 / 4 / 4 | 0.09-2.2 | Speed 74, Drag 5, gravity -12.7 | 0 -> 3.2 -> 0 | 10 / 4.3 / 4.3 |
| `ice1` | 131310346942031 (2x2) | 17 | 0.5-1.5 | Speed 11-52, gravity -18 | 1.0 -> 0 | 30, ZOffset 16 |
| `Mist` | 14919880888 (4x4) | 8 | 0.3-1.6 | Speed 40-74, Drag 7.6 | -> 12.7 | 2.5 |
| `IceSmoke` x2 | 90803204678658, 134776069006661 | 2-3 | 0.2-3 | slow | 0 -> 10-12 | 1, transparency floor 0.8 |
| `Shocks` | 72835570049188 | 3 | 0.5-1.9 | Drag 4, rises | 0 -> 14.9 | 22, pale blue -> navy -> black |

Why: grey wind/smoke carries the volume and the blue ice shards (Brightness 10-30, under 3 studs) carry the colour.
Keeping the big layers desaturated and putting saturation only in small bright bits stops a 50-stud burst from
flooding the screen blue.

### 0.35-2.0 ground swirl (`RockSwirlParticles`, enabled emitters)

Four flat wind swirls (tex 122927321344110, 81079160869213, 10859315454, 75382608200794; size 0 -> 17-24;
lifetime 0.23-0.43; Brightness 0.1-1) plus three grey smoke puffs (tex 80666333023927; Speed 31-93, Drag 6-7;
size 0 -> 6-10; lifetime 0.23-1). Rates 1-45/s. Why delayed 0.35 s: it starts as the t=0 burst smoke (lifetime
~0.4-1 s) is thinning, so the ground never looks empty between the burst and the orbit.

### On every rock while orbiting (enabled emitters, off at 2.25)

| Emitter | Tex | Rate | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `spin` x2 | 104318801858875, 137197494017394 | 14 | 0.23-0.55 | 0 -> 16 | flat cyan swirls (#a5dbff), RotSpeed 60-350, transparency 0.6 |
| `3` | 15123700665 (4x4) | 24 | 0.25-0.3 | 0 -> 13.2 | cyan flare, Brightness 7, locked to the rock |
| `5aura` / `5aura1` | 11841348746 (4x4) / 13712000835 (8x8) | 8 / 68 | 0.17-0.5 | ~4 | rises (accel +63 / +121), Drag 12-34: frost steam |
| `sparkles` | 1084976679 | 2.6 | 0.2-0.5 | 1.8 -> 3.5 | white glints |
| `dust`, `dust1`, `dust2`, `Dust`, `Dust2`, `RockGroup` | 7216851093, 74649264204408, 112122334524895, 75405474592819, 8933596269, 74891854021598 | 0.8-3.4 | 0.5-2.2 | 2-15 | grey, falling (gravity -35 to -63), transparency 0.44-0.85 |

Why: cyan swirl + rising steam says "held by cold magic", falling grey dust says "real heavy rock". Two opposing
vertical motions on one prop. Rates are low (most under 4/s) because there are 18 props; only the cheap 0.2 s
steam runs at 68/s.

### 2.52 pre-combine (`CombineRockFX_Pre`, 19 emitters)

Impact-frame kit, almost all lifetimes 0.02-0.3 s: `Flash` x2 (tex 9710916533 and 10556525755, 3 each, lifetime
0.02-0.09, size to 29 / from 17, #2d73ff at **Brightness 70**), `IMPACTFAST` x2 (tex 10039693328 black at 0.06 s
to size 42.6; tex 17524077902 white at 0.11 s to 22.7), four `Vortex4` (tex 12396278345, RotSpeed +-3312 deg/s,
**negative speed** -15 to -93 with Drag 18, black and white pairs with LightEmission -2.5 / -2), three stacked
`Blue` discs (tex 14939399803, ZOffset 5.6-6.5, one with LightEmission -2.5, one Brightness 100), spinning
`Flat3d`/`Z` cards (RotSpeed 2800-4500), and three grey smoke emitters (4-9 each, Speed 13-92, gravity -60 to -169).
Why: negative speed pulls the vortex sprites **inward**, matching the rocks converging. Black + white copies of
the same sprite (negative LightEmission darkens, positive adds) give a one-frame inverted contrast pop that reads
on any background. Spin of 3000+ deg/s on a 0.14 s sprite is a blur, used as a speed cue.

### 3.05 combine (`CombineRockFX`, 53 emitters)

| Role | Examples (tex) | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| Flash cards | `a` 16065948385, `slash` 106601009593513, `slasheee` 17085222506, `stripes` 18465146997 | 1 each | 0.04-0.2 | 15-30 | Brightness 14-25; `stripes` is black with Squash 2.3 |
| Wind rings | `winds` x8, `circle` x2, `Wave33`, `cres*`, `shock*` (17409991165, 10859315454, 10149702982, 88867995909352, 14902601560, 12713735498 ...) | 1-2 each | 0.1-0.7 | 0 -> 18-43 | flat, RotSpeed -840..1555 |
| Big shock | `Shocks` 96507975999098 / 79649076173613 | 1-3 | 0.1-0.2 | 0 -> 37-56 | Brightness 3-15 |
| Blue energy | `SwipeFull` 14292477429 (8x8), `Blue` x2, `Imps` 109175026889715, `specs` 110170832236629 | 1-8 | 0.2-2 | 2-7 | #3582ff-#439eff, Brightness 4-25; `SwipeFull` also stays enabled 0.3 s |
| Embers | `Sparks1` 134531274, `Specs` 15996217352 | 10 / 15 | 0.2-1 | 0.3-0.4 | red-orange, Brightness 10 / 185 |
| Smoke | `Rise Smoke1` 14945509165, `Smoke` x6 | 1-12 | 0.25-2 | 0 -> 4-11 | grey, gravity -9 to -80 |

Why warm embers in an ice move: rock grinding on rock. A dozen sub-0.5-stud orange sparks are the only warm
pixels in the effect and mark the collision point by complementary contrast against the blue.

### Launch puff (`RockShootVFX`, 6 emitters, 20 studs ahead of each rock on its path)

Flat grey/white rings and wind sprites, 1-4 each, size 0 -> 4-19, lifetime 0.25-1.6, facing along the shot.
Why 20 studs ahead: at 300 studs/s the rock passes through it 0.07 s later, so the rock appears to punch a ring.

### Impact (`WormArcFX`, ~55 emitters, reused from another ability)

Brown/grey earth kit: ground discs, dust (tex 100489303589150, 10077113527), rock chips (tex 105144298416020,
74525657508213, gravity -88 to -104), orange sparks (`spec2` 16879797476), wind rings to 37 studs. Most
`EmitCount` attributes are fractional (0.25-0.75); only about 12 emitters have a count of 1 or more.

## 6. Beams/trails, sound, scripting technique

### Trails

Six vertical trails on an invisible part spun at 360 deg/s by the Heartbeat loop: attachment pairs 21.6 studs
apart vertically, at radii 21.5-28.6 studs and three heights (-7, 0, +7). Tex 109727716842018, #2c5ebd,
Brightness 15, LightEmission 0.5, lifetime 0.26, WidthScale 0 -> 0.06 -> 0 (max ~1.3 studs wide), FaceCamera.
At radius 28.6 the tip moves 180 studs/s, so each trail is a ~47-stud (94 deg) arc. Off at 1.5 s.
Why: six thin bright arcs just outside the rock ring draw the vortex wall during the 0-1 s period when the rocks
are still fading in and spreading. They stop at 1.5 s because by then the rocks' own trails draw the orbit.

### Sound

| Sound | Id | Pitch | When | Trick |
|---|---|---|---|---|
| Wind loop | 9116432109 | 1 | 0 | looped; volume tweened to 0 over 1 s at 2.25 |
| Startup | 126941244422484 | 0.7 | 0 | pitched down for weight |
| Startup 2 | 134787800528297 | 1 + pitch-shift effect (octave down) | 0 | layered under the first |
| Rock impact 1 | 9118613444 | 0.9 | 2.52 | first accent |
| Rock impact 2 | 1741599172 | 1 | 3.05 | second, louder asset for the peak |
| Shoot | 120163649146855 | 1.5 | per rock, every 0.1 s | pitched up so 18 rapid plays stay short and distinct |
| Projectile impact | 17561578786 | 2 | per hit | pitched up for the same reason |

All have RollOffMinDistance 50 (full volume inside 50 studs, matching the scale of the effect). Rule visible here:
single heavy beats are pitched down (0.7-0.9), rapid repeated sounds are pitched up (1.5-2).

### Scripting technique

- **One Heartbeat loop owns all motion.** A table of per-rock records (lifetime, spin speed, orbit tilt, radius,
  jitter offset, optional target) is advanced each frame. Tweened value objects (a CFrame for the centre, a number
  for the radius scale) are read by the loop, so TweenService supplies easing while the loop supplies the orbit.
- **Orbit as a CFrame product**: centre x jitter x yaw(time x speed) x fixed tilt x translate(0, 0, -radius).
  Stage 2 inserts an extra slowly growing X/Z rotation before the yaw, which tumbles each orbit plane so the
  collapse does not look like a flat disc shrinking.
- **Stage switch by setting a field**: giving a record a target flips it from "orbit" to "fly" inside the same
  loop. Flight is a fixed 300 studs/s step with a raycast of that step's length each frame (no tunnelling).
- **Server sync by status poll**: the client waits for a named status object on the caster before launching, so
  the volley matches the server's damage timing regardless of client frame rate.
- **Looping wind from one-shot mesh tweens** re-fired on an accumulator (every 0.2 s) with random yaw.

```lua
-- Orbiting props whose centre and radius are driven by tweens, advanced by one loop.
type Orbiter = { model: Model, age: number, revPerSec: number, tilt: CFrame, radius: number, jitter: CFrame }

local function startOrbit(orbiters: { Orbiter }, centre: CFrameValue, radiusScale: NumberValue)
	return game:GetService("RunService").Heartbeat:Connect(function(dt)
		for _, o in orbiters do
			o.age += dt
			local yaw = CFrame.Angles(0, math.rad(o.age * 360 * o.revPerSec % 360), 0)
			local grow = math.min(1, o.age) -- spread out over the first second
			o.model:PivotTo(centre.Value * o.jitter * yaw * o.tilt
				* CFrame.new(0, 0, -o.radius * grow * radiusScale.Value))
		end
	end)
end

-- Collapse: ease the two driver values; the loop picks them up automatically.
local TweenService = game:GetService("TweenService")
local function collapse(centre: CFrameValue, radiusScale: NumberValue, lift: number)
	TweenService:Create(centre, TweenInfo.new(0.75), { Value = centre.Value * CFrame.new(0, lift, 0) }):Play()
	TweenService:Create(radiusScale, TweenInfo.new(0.5, Enum.EasingStyle.Cubic, Enum.EasingDirection.In),
		{ Value = 0.15 }):Play()
end
```

## 7. Why it works / what to steal

1. **Stage a summon in four beats**: burst (0), sustain (0.2-2.25), gather with a double accent (2.52, 3.05),
   release (server-timed). Give the sustain at least 1 s after everything is fully visible.
2. **Escalate shake with the beats**: 30 -> 50 for the wind-up, 20 for each repeated impact; repeated hits get
   lower intensity and shorter range (60 vs 90) than single ones.
3. **Stagger mesh durations from one trigger** (0.1 / 0.3 / 0.45 / 0.6 / 1.0 / 1.2 / 1.8 s) so a single emit call
   produces impact frame, shockwave and lingering wind.
4. **Shape change tells direction**: tall-thin to short-wide = slam down; wide-low to narrow-tall = suction up;
   huge to small = implosion. Pick the tween that matches the story of the moment.
5. **Always rotate radial wind meshes** 75-180 deg over the tween, Cubic Out.
6. **Large neon meshes start at 0.7-0.93 transparency**; only sub-0.15 s layers start opaque.
7. **Loop wind by re-firing one-shots** every 0.2 s with random yaw and lifetimes 2-3x the period.
8. **Randomise props**: scale 0.25-1.2, orbit speed 0.5-1.5 rev/s, radius +-10 %, plane tilt +-19 deg, centre
   jitter +-2.5 studs. Eighteen copies of one mesh then read as a natural swarm.
9. **Fade the mesh in, then the outline** (0-0.75 s, then 0.75-1.5 s) for a two-step materialise.
10. **Gather with inward motion**: negative-speed particles and shrinking rings on the beat before the outward
    burst.
11. **Grey volume, saturated small bits**: big smoke/wind layers desaturated, colour only in sub-3-stud shards at
    Brightness 10-30, plus a few complementary warm sparks at the collision.
12. **Pitch single heavy sounds down (0.7-0.9) and rapid repeats up (1.5-2).**
13. **Drive eased motion through value objects read by a frame loop** instead of tweening 18 models.

### Flaws / anti-patterns

- **Leaks**: the looping wind sound is faded to volume 0 but never stopped or destroyed; the ground swirl part is
  disabled at 2.0 s but never destroyed; a rock whose ray never hits anything (shot into the sky) is never
  destroyed and freezes in place when the loop disconnects 3 s after the last launch.
- **Unbounded wait**: the per-frame poll for the server status has no timeout or caster-death check. If the status
  never arrives the thread, the Heartbeat connection and 18 rocks live forever.
- **Nothing follows the caster** after t=0 (centre, whirlwind and ground swirl are world-fixed) while the idle
  meshes do follow. If the caster is moved, the layers separate.
- **18 Highlights at once** (plus 2 in the glass bubbles) is most of the engine's visible-highlight budget.
- **All 18 rocks spawn in one frame** together with a 33-emitter burst and 10 mesh tweens.
- **Fractional emit counts** on the reused impact model (0.25-0.75) look like a scaled-down copy of a bigger
  effect; layers below 1 probably emit nothing, so ~40 of its ~55 emitters are dead weight cloned 18 times.
- **Flight direction is centre-to-target, not rock-to-target**, so rocks offset from the centre fly parallel and
  miss by their offset (up to 2.5 studs); harmless here, wrong for a precise projectile.
- Radius growth is linear (no easing) while everything else eases; an ease-out would settle the ring more softly.
- Decompiled structure shows state shared through upvalue booleans (`stage 2`, `idle running`); a small state
  enum would be clearer.

## Gaps

- The two effect models have no PrimaryPart, so their true pivot is unknown; vertical offsets in section 4 are
  measured from the ground-burst part and are accurate to about +-1 stud.
- How the engine treats `Emit` with a fractional count was not verified (assumed truncated to an integer).
- The mesh layers `Glass`, `Model` and `ShootMesh` carry a newer attribute scheme (size/transparency curves,
  rotation speed, `Enabled=false` on one). The mesh helper was not re-read here to confirm which of those
  attributes it honours; durations and start transparency above use the attributes the helper is known to read.
- `Signal_RocksReady` timing and the contents of the target folder are set by server code outside the extract.
- Pitch-shift effect on the second startup sound is stored as Octave -1 in the dump, outside the engine's
  documented 0.5-2 range; the audible result was not verified.
