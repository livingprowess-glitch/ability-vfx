# ArmadilloFX

One module drives three attacks of a large electric boss creature (skinned mesh with a tail bone), selected by a
string: a tail swing, a spinning roll charge, and a roar-then-roll opener.

## 1. What the player sees

The creature pulses yellow (highlight flicker with electric bursts and wind rings) at an accelerating rhythm while
winding up, lightning arcs crackle around it, and each attack ends in a ground explosion with rocks, smoke,
yellow lightning sprites and procedural bolts. Category: **boss telegraph + slam/AoE** (tail slam, roll charge),
with an **aura/transform-style telegraph** layer.

Fire receives one table: `{ string = mode, model = creature, ClientEffects = dispatcher }`. The whole call is
skipped when the camera is more than 150 studs from the creature (distance culling).

## 2. Timelines

### Shared building block: "flicker" (one telegraph pulse)

| t | What | Values |
|---|---|---|
| 0.00 | Highlight on the whole model | starts fully transparent, tween 0.2 s to the template fill/outline (fill RGB 170, 155, 45; outline RGB 187, 189, 53; occluded depth mode) |
| 0.00 | Flash sound | snd 9116278356, PlaybackSpeed 2, Volume 0.25 |
| 0.00 | `floorstart` burst at the model pivot | ~21 emitters, electricity + glow (section 5); destroyed +3 s |
| 0.00 | `back` burst 8 studs behind the pivot | 5 wind rings (section 5); destroyed +3 s |
| 0.00 | `RollMesh` | 3 mesh layers 0.1 / 0.19 / 0.2 s (section 4); destroyed +4 s |
| 0.35 | Highlight tween out | 0.2 s to fully transparent (done at 0.55) |
| 0.75 | Highlight destroyed | |

Pulse = 0.2 in, 0.15 hold, 0.2 out. The outline never becomes a steady state, so it reads as a flash.

### Mode "Attack" (tail swing), total 1.58 s to impact, cleanup at 5.58 s

| t | What | Values |
|---|---|---|
| 0.00 | Tail emitter part attached | invisible 4 x 2.95 x 2.49 part, spawned 10 studs behind / 1 below the root, then bound to bone `Tail3` with a RigidConstraint so it rides the tail tip. Destroyed +4 s |
| 0.00 | Swing sound | snd 83641875445958, speed 1.1, volume 1.1, on the tail part |
| 0.00 -> 1.517 | Tail streams | continuous lightning emitters (Rate 12) + 6 yellow trails, 8 studs wide |
| 0.0, 0.4, 0.8, 1.2 | Procedural lightning bolt near the tail | one per 0.4 s, each lives 0.18-0.35 s |
| 1.517 | Tail emitters, lights and trails disabled | 67 ms before impact so the ribbon tail closes onto the hit |
| 1.584 | Ground check | ray from 2 studs above the root, 12 studs down; nothing below = no impact effects |
| 1.584 | **Impact** 6 studs in front of the root, 2.4 below | `ExplosionModel`: 8 mesh layers + ~95 emitters, explosion snd 91191741418347; destroyed +4 s |
| 1.584 | Debris | dispatcher part-bits at the impact + ground rocks ring: rock size (2.5, 1.5, 2.5), radius 9.25, shrink-out |
| 1.584 | Shake | Duration 0.35, Intensity 50, Range 35 |
| 1.584 | 4 procedural bolts around the impact | each 0.18-0.35 s |

### Mode "RollStart" (spin up, roll, crash)

Flicker times are authored as animation timestamps {0.617, 1.15, 1.517, 1.783, 2.1, 3.15}; the module is fired
at the first one, so in module time:

| t | What | Values |
|---|---|---|
| 0.00 | Spin loop + startup sounds | spin snd 4510530385 (looped, speed 2, volume 5), cut at 2.45 s; startup snd 4612386679 (speed 2) |
| 0, 0.533, 0.9, 1.166, 1.483, 2.533 | Flicker pulses | gaps 0.53 -> 0.37 -> 0.27 -> 0.32 -> 1.05 s: the rhythm accelerates as the spin builds, then one last pulse at the crash |
| 0.466 | `ParticlesModel1` burst, welded to the root | 15 shockwave/ring emitters, sizes up to 20 studs (launch pop) |
| 0.55 | `ParticlesModel2` welded, emitters **enabled for 1.2 s** | speed lines, dust, rocks, a scrolling beam, 3 trails (the rolling body) |
| 1.05 | `BeamsModel` welded; 10 swirl beams enabled | Brightness 0 -> 1 and TextureSpeed -> 3 over 0.7 s (Quint) |
| 1.75 | Beams fade | Brightness -> 0, TextureSpeed -> 1 over 0.8 s (Quint); roll emitters off |
| 2.55 | Ground check, then **crash** 9 studs ahead, 2.4 below | `ExplosionModel` particles only (the 8 mesh layers are *not* fired in this branch), explosion sound, part-bits, rocks, shake 0.35 / 50 / 35, 4 bolts |
| 6.55 | Last model destroyed | every clone has a 4 s lifetime |

### Mode "RoarRollStart"

Timestamps {1.6, 2.383, 2.75, 3.0} -> flickers at module t = 0, 0.783, 1.15, 1.4. Spin loop cut at 1.483 s. At
1.8 s: ground check, ground-hit snd 131132920569449, part-bits 2.4 below the root, rocks ring, shake 0.35 / 50 /
35 and one bolt (a stomp, no explosion model).

Note: as extracted, after either roll branch finishes its flicker loop the code continues into the tail-swing
sequence (see Gaps).

## 3. Camera, screen and lighting

- **Shake**: one value everywhere: 0.35 s, Intensity 50 (shaker magnitude 2.5, roughness 9, fade-in 0.02 s),
  Range **35**. Shorter range than a player move (50 in this batch) although the effect is far bigger: only
  players inside the danger zone feel it, so shake doubles as a "you are in range" cue (inferred).
- **Highlight**: yellow-olive fill, occluded depth mode (hidden behind walls). 0.55 s pulse per telegraph beat.
  A whole-silhouette flash is the cheapest readable telegraph on a large skinned mesh: no per-limb emitters, and
  it scales with the model.
- **No screen flash, FOV, blur or colour correction**, and no PointLights in the impact. The boss's effects stay
  in the world; nothing takes over the screen (comfort during a long fight, inferred).

## 4. Mesh VFX

Each layer is `Model{Start, End}`: Start's clone tweens to End's size/CFrame, fading out. Decal layers keep the
part invisible and fade the decal instead.

### RollMesh (every flicker), offsets along the creature's facing

| Layer | Asset | Start -> End size | Start -> End position | Dur / ease | Start alpha | Read |
|---|---|---|---|---|---|---|
| Streak A | decal tex 10847090006 (HDR x3.92) on mesh 8501563708 | (9.82, 0.36, 0.36) -> (2.75, 2.34, 2.34) | 5.5 ahead -> 2.6 behind, pitched 56 deg | 0.19 s, part Sine Out, decal Cubic Out | decal 0.88 | needle that collapses into a blob while passing over the body |
| Streak B (`f`) | same | (2.29, 1.95, 1.95) -> (8.18, 0.30, 0.30) | 1.2 behind -> 5.5 ahead, pitched 34 deg the other way | 0.1 s, part Exponential Out, mesh Circular Out | decal 0.88 | the inverse: blob stretched into a needle; the pair crosses like an X |
| Ring | mesh 84070513778170, Neon | (1.22, 3.71, 1.22) -> (16.3, 0.001, 16.3) | 8.7 ahead -> 4.4 ahead, facing the creature | 0.2 s Cubic Out | 0 | tube squashed into a 16 stud wafer: pulse ring in front of the face |

Why: both streaks are at 0.88 start transparency (barely there) while the ring starts opaque. The ring is the
read; the crossing streaks only add 6-12 frames of motion noise so six pulses do not look identical.

### ExplosionModel (tail-slam impact only), relative to the impact pivot (template axes, see Gaps)

| Layer | Asset | Start -> End size | Motion | Dur / ease | Start alpha | Read |
|---|---|---|---|---|---|---|
| Strike streak | decal tex 99385499297931 (white, extreme HDR) | (2.56, 4.83, 4.83) -> (3.67, 8.95, 8.95) | falls 10.4 studs and travels 10.1, on a 45.7 deg line | 0.175 s Sine Out | decal 0 | the tail's path drawn in 10 frames |
| Beam-to-ball | decal tex 138641485155341 (HDR x3.92) | (107.7, 7.9, 7.9) -> (61.5, 57.2, 57.3) | drops 7.6 studs | 0.13 s Sine Out | decal 0 | very long thin flash that swells into a sphere: the impact frame |
| ImpactMesh2 | mesh 89036317027705, decal tex 92607871685254 (HDR x7.84) | mesh scale (0.027, 0.161, 0.027) -> (0.121, 0.271, 0.121) (negative = flipped) | rotates 90 deg, ~0.7 stud drift | 0.35 s Cubic Out | decal 0 | spike crown opening 4.5x radially |
| Shock1 | mesh 84070513778170, Neon grey #bcbcbc | (3.44, 1.85, 3.44) -> (16.29, 0.22, 16.29) | rises 4.1, tilted 45 deg | 0.25 s Cubic Out | 0 | shock ring perpendicular to the strike line, not flat on the ground |
| Wind | mesh 4681227436, Neon, double-sided | (6.43, 6.61, 6.22) -> (12.99, 1.36, 13.1) | rises 4.1, rotates ~100 deg | 0.23 s Sine Out | 0.8 | twisting wind shell |
| ehe9 | mesh 5697933202, **ForceField** material | 8.89 cube -> (26.8, 21.8, 26.8) | sinks 3.6 | 0.31 s Cubic Out | 0.9 | 27 stud shimmer dome: the blast radius |
| SlashWind5 | decal tex 18766556311 on mesh 8501563708 | (9.09, 4.12, 4.12) -> (5.13, 16.4, 16.4) | sinks 5, large rotation | **1.4 s** Quad Out, mesh Quint Out | decal 0 | slow swirl that outlives the flash |
| WindShock | mesh 4920625565, Neon, double-sided | (7.56, 2.1, 7.35) -> (33.2, 2.84, 32.3) | yaw 90 -> 40 deg | **1.3 s** Cubic Out | 0.96 | 33 stud ground wind ring, almost invisible |

Why:
- **The strike path is drawn**: one streak follows the 45 degree line the tail travelled, and the main ring is
  tilted to sit square to that line. The explosion keeps the direction of the hit instead of being a generic
  radial burst.
- **Sizes state the hitbox**: dome 27 studs, wind ring 33 studs, rocks ring radius 9.25. The big faint layers
  (0.9-0.96 start transparency) show reach; the small opaque ones show the hit point.
- **Same duration bands as player moves**: 0.13-0.35 s for six layers, 1.3-1.4 s for two lingering ones.
- ForceField material on the dome gives a moving shimmer with no texture work.

## 5. Particle stack

Electric colour is yellow #f4ff26 (tail #ecff3e, telegraph amber #ffb638-#ffef41). Smoke is neutral grey
#8c8c8c, rocks #7d7c6e, sparks orange-red #ff3f19 / #ff522f. Warm sparks against grey smoke with pure yellow on
top gives three value/hue bands.

### Telegraph burst (`floorstart`, per flicker)

| Role | Emitters | Values |
|---|---|---|
| Core flash | 133545011641932 | 1 particle, life 0.09, size 13.3 -> 0, Brightness 40, ZOffset 4 |
| Ring pop | 7216856402 | 3, life 0.12, size 0 -> 11.4, LE 0.8 |
| Electric sprites | 14197130288 (8x8), 16210396279 (4x4), 18354210091 / 18325481719 / 18380205557 (8x8) | count 1-7, life 0.05-0.5, size 2.5-10.9, Brightness 10-33, locked to part |
| Sparks | 10213978205 | 13, life 0.38-1.28, Speed 16-49, Drag 5.8, size 0.5-0.7 -> 0, spread 720 |
| Soft glow | 12189101933, 14045123768, 126971804362236 | life 0.25-0.5, size 5.3 / 0 -> 14.8 / 9.9 -> 26.3 |
| Delayed crackle | 124027613616091, 243098098 | EmitDelay 0.05, EmitDuration 0.1 (burst of 4 + stream), life 0.03, size steps 0 -> 14.4 at mid-life, Brightness 24 |
| Flicker bolt | 129758832606407 | EmitDuration 0.2 at Rate 15, life 0.12 |

Behind burst (`back`): five wind rings (tex 17516408829, 17516414086, 17516429679, 17516436381), 1 each, Speed
16-47 forward with Drag 3-8, life 0.1-0.8, size 0 -> 8-21. Placed 8 studs behind so the creature appears to be
kicking air backward on every pulse.

### Tail stream (`TailWeld`, 1.5 s)

Lightning sprites: Rate 12 each, life 0.05-0.35, size 1.9-12.4 (one shrinking 12.4 -> 0 with Speed 40-243 and
Drag 42 as a spark fan), Brightness 7-33. Six trails between attachments 8 studs apart, all yellow, FaceCamera:

| Trail texture | Lifetime | Transparency | Note |
|---|---|---|---|
| 13185030451 / 13185028746 | 0.351 | 0.38-0.53 -> 1 | wind streak pair |
| 1858602290 | 0.13 | 0 -> 1 | short opaque root: the bright leading edge |
| 137103034157196 | 0.413 | 0.71 -> 1 | faint detail, width 0.88 -> 0 |
| 114190856259163 | 0.273 | 0 | solid, width 1 -> 0 |
| (no texture) | 0.2 | 0 | Brightness 55, width 10% -> 0: a thin white-hot core line |

### Roll (`ParticlesModel1` burst, `ParticlesModel2` 1.2 s stream)

- Launch pop: 15 perpendicular rings, EmitCount 1-6, life 0.18-0.5 (two up to 1.96), size 0 -> 8-20 studs,
  Brightness 6-10, mostly Speed ~0.
- Rolling body: black speed lines (LightEmission -0.5 to -10, life 0.02-0.1, Speed 10-129, Squash up to 3),
  crescents (tex 12775379815, life 0.64-0.8, Speed 0.8-28), swirl cards, repeating flipbook cards (tex
  15370174971, life 0.2-0.4, Speed 22), dust (tex 8933596269 / 75405474592819, life 0.5-2, gravity -24) and
  rock clumps (tex 7250560778). Three faint trails (transparency 0.87-0.93) between attachments **50 studs
  apart** plus one scrolling camera-facing beam 18 -> 12.6 wide (tex 80581895176084, black-white-black colour,
  transparency 0.75 at centre) give a wide motion smear.
- Dust/rock emitters carry a `UseCastColor` attribute (intended to take the ground colour); this script never
  reads it.

### Impact (`ExplosionModel`, ~95 emitters, one burst)

| Role | Count | Values | Example textures |
|---|---|---|---|
| Impact-frame flashes | 6 | life 0.05-0.11, size 0 -> 19-36 studs, Brightness 15-25 | 10039693328, 17524077902 |
| Flat colour fill | 2 | life 0.1-0.25, constant size 33, Brightness 25, locked | 132148639666417 |
| Lightning sprites | 10 | life 0.01-0.45, size 4.4-19.3 constant, Brightness 8-90, 4x4/2x2 flipbooks | 107290544126158, 98123739622251, 126278446906335, 101864038723314 |
| Inward vortex | 4 | **negative Speed** -14 to -80, Drag 19-24, RotSpeed +-3400-4260, life 0.11-0.38, size 0 -> 8-16; two black (LE -2.5), two yellow (Brightness 100) | 12396278345 |
| Shock rings / wind | ~25 | Speed 0-3, life 0.2-1.4, size 0 -> 13-26, perpendicular, RotSpeed up to 1200 | 134250707463922 (2x2), 11455007755, 14569425079, 17517094534 |
| Ground decals | 4 | perpendicular to ground, life 0.5-1.5, size 7-12.5 constant or 0 -> 24, crack colour blue-to-black | 86873380106705, 17253302216, 12118180335, 15347923770 |
| Sparks | ~60 particles | EmitCount 15-24, Speed 21-97, Drag 4.3, life 0.3-1.7, size 0.5-3.5 -> 0, spread 150-720 | 10213978205, 14316341188, 16879797476 |
| Rocks / debris | ~25 particles | Speed 7-305, gravity -88 to -176, life 0.3-1.4, size ~0.3-0.5; debris cards size 3.5 -> 7-10, gravity -18 to -31 | 104441171017200, 7231210720, 16833457316 |
| Smoke | ~70 particles | EmitCount 2-15, Speed 5-72, Drag 2-16, gravity -2.5 to -52, life 0.25-2 (one 2-5), size 0 -> 4-7.4, LE 0-0.3 | 129636738423942, 103672747859271, 78274161156458, 123034973268944 |
| Late debris | 1 | EmitDelay 0.25, 3 particles, Speed 70 | 97799418876454 |

Why: the inward vortex (negative speed, spinning ~10 revolutions/s) lasts 0.1-0.4 s and pulls the eye to the
centre on the frames before the outward rings dominate: a one-frame implosion before the explosion. Smoke gets
real gravity (-17 to -52) so it slumps like dust, while rocks get -88 to -176 so they snap back down fast and
read as heavy.

## 6. Beams, sound, scripting

- **Swirl beams** (`BeamsModel`, 10 beams, tex 88684701430657 / 124194315658297 / 91263778481062 /
  84346431943185): curved (CurveSize 6-14), 15-30 segments, widths 2-12.8, authored at Brightness 0. The script
  fades Brightness 0 -> 1 and raises TextureSpeed to 3 over 0.7 s, then reverses over 0.8 s. Fading by
  Brightness (with LightEmission 1) and speeding the scroll gives a spin-up/spin-down with no transparency
  sequences to rebuild.
- **Sound**: looped spin at 2x pitch and volume 5, hard-cut by a timed destroy (2.45 s or 1.483 s); per-pulse
  flash tick at volume 0.25 (quiet because it repeats 4-6 times); one explosion or ground-hit sound at impact.
- **Procedural lightning**: endpoints are two throwaway attachments (0.4 s) placed around a part. 70% of bolts
  are "tight": both ends on directions perpendicular to a random vector, 1.4-2.4x the part's average size away,
  curve +-12; 30% are "wild": 0.6-5.5x away, curve +-28. Bolt: 30-55 segments, thickness 0.22-0.5, colour
  (255, 255, 127), pulse speed 10-18, pulse length 0.55-1.3, fade length 0.18-0.3, destroyed after 0.18-0.35 s.
  One every 0.4 s on the tail, four at once at an impact.
- **Bone follow**: the tail emitter is a part joined to a skinned-mesh bone by a RigidConstraint (attachment on
  the part, bone as the second attachment).
- **Follow vs lock**: roll effects are welded to the root (they travel with the creature); impact effects are
  placed once in the world from the root CFrame at the moment of the hit.
- **Ground gate**: impact visuals only if a 12 stud down-ray finds ground (excludes characters and debris).
- **Timestamp table**: telegraph beats are stored as animation times and the loop waits the differences.

```luau
local Debris = game:GetService("Debris")

-- Telegraph beats authored as animation timestamps.
local function playBeats(beatTimes: { number }, onBeat: (index: number) -> ())
	for index, beatTime in beatTimes do
		onBeat(index)
		local nextTime = beatTimes[index + 1]
		if nextTime then
			task.wait(nextTime - beatTime)
		end
	end
end

-- Make an emitter part ride a skinned-mesh bone.
local function attachToBone(emitterPart: BasePart, bone: Bone, lifetime: number)
	local constraint = Instance.new("RigidConstraint")
	constraint.Attachment0 = emitterPart:FindFirstChildOfClass("Attachment")
	constraint.Attachment1 = bone
	constraint.Parent = emitterPart
	Debris:AddItem(emitterPart, lifetime)
end

-- Fade a beam in and out by brightness and scroll speed.
local TweenService = game:GetService("TweenService")
local function pulseBeam(beam: Beam, riseTime: number, fallTime: number)
	beam.Enabled = true
	local quint = Enum.EasingStyle.Quint
	TweenService:Create(beam, TweenInfo.new(riseTime, quint), { Brightness = 1, TextureSpeed = 3 }):Play()
	task.delay(riseTime, function()
		TweenService:Create(beam, TweenInfo.new(fallTime, quint), { Brightness = 0, TextureSpeed = 1 }):Play()
	end)
end

-- Only show ground impact visuals when there is ground.
local function findGround(origin: Vector3, ignore: { Instance }): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	return workspace:Raycast(origin + Vector3.new(0, 2, 0), Vector3.new(0, -12, 0), params)
end
```

## 7. Why it works / what to steal

- **Accelerating telegraph**: gaps 0.53, 0.37, 0.27 s. Players read "it is about to go" from rhythm alone.
- **One pulse = highlight + burst + back-wind + 3 meshes + tick sound**, reused 4-6 times. Cheap and consistent.
- **Direction-preserving impact**: streak along the strike line, ring square to it.
- **Hitbox-sized faint layers** (27 and 33 studs at 0.9+ transparency) with small opaque core layers.
- **Implosion frame** via negative-speed spinning cards.
- **Distance cull at 150 studs** for the whole module; shake at 35.

Flaws:
- `EmitDelay` attributes on three impact mesh layers (0.1, 0.25, 0.35 s) are ignored because the mesh helper is
  called directly: an authored three-beat impact plays as one frame.
- The roll crash fires the explosion's particles but not its mesh layers; the tail slam fires both.
- The roll branches fall through into the tail sequence (as extracted).
- `UseCastColor` dust is never tinted to the ground; the impact rocks and smoke are fixed grey on any terrain.
- Three identical RaycastParams are rebuilt inline; the module-level one is unused.
- Looping sound is stopped by destroying it (hard cut, no fade).
- The 50-stud-wide trails and a 108 stud decal layer are extreme sizes that only work on a boss this large.

### Rules
1. Telegraph with a whole-model highlight pulse: 0.2 in, 0.15 hold, 0.2 out.
2. Space telegraph pulses with shrinking gaps (about 30% shorter each time).
3. Store beat times as animation timestamps and wait the differences.
4. Stop limb/tail streams ~0.07 s before the impact frame.
5. Draw the strike path: one streak along it, the main ring perpendicular to it.
6. Give the impact one layer at hitbox size with start transparency 0.9 or higher.
7. Use 2-4 negative-speed, high-RotSpeed cards (life 0.1-0.4 s) for an implosion frame.
8. Smoke gravity -17 to -52, rock gravity -88 to -176.
9. Fade beams with Brightness and TextureSpeed, not by toggling Enabled.
10. Cull the whole effect by camera distance (150 studs for a boss).
11. Skip ground effects when a short down-ray finds nothing.
12. Weld travelling effects to the root; place impacts once in world space.

### Anti-patterns
- Authoring per-layer delays that the firing code does not honour.
- Two code paths for the same explosion with different layer sets.
- Missing early return between mutually exclusive modes.
- Ground-colour attributes with no sampling code.

## Gaps
- As decompiled, the two roll modes continue into the tail-swing block after their flicker loop. This may be a
  lost early return in the decompilation; the intended behaviour cannot be confirmed from the extract.
- The explosion template's pivot part is yawed 90 degrees, so mapping the mesh offsets to the creature's
  forward/right axes is not certain; motions in section 4 are given in the template's own axes.
- The dispatcher's part-bits effect and the ground-rocks module were not studied in detail here (only the
  parameters passed: rock size 2.5 x 1.5 x 2.5, ring radius 9.25, shrink on).
- The Highlight template's fill/outline transparency are engine defaults (not listed in the dump).
- The lightning bolt class is a separate shared module; property meanings are taken from their names.
