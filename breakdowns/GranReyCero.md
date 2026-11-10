# GranReyCero

Source: `EffectModules.GranReyCero` (790 script lines, 902 instances, 485 ParticleEmitters, 91 mesh parts, ~80 beams,
3 sounds, 4 post-effect templates). One module, eight sub-effects selected by a string argument. Blue (default
`#5a8eff`-ish) energy ultimate that is recoloured at runtime from a colour argument.

## 1. What the player sees

The caster plants a sword (small ground stab), pulses with a coloured outline, then charges: an inverted black sphere
around them flickers violently in size while lightning arcs jump around it, rocks lift off the ground and hover, and
wind rings spin up from the feet. On release a black orb with a coloured rim swells, collapses to nothing, and a
400+ stud pillar with a 300 to 770 stud wide ground blast erupts, with bloom, blur, a black sky and a forced
thunderstorm; a separate forward "Beam" branch does a 100 to 190 stud horizontal blast.

Category: **cutscene-scale AoE / beam ultimate** with charge (aura), screen effect and environment sub-effects.

Scale reference: the charge is 5 to 30 studs, the forward blast 100 to 190 studs long, the detonation 300 to 770
studs wide and 450 studs tall. Everything below should be read with those three scale tiers in mind.

## 2. Sub-effects, arguments and timelines

`Fire(p)` receives `p.string` (the branch) plus branch-specific fields. The caller is not in the extract, so the
spacing *between* branches is unknown (see Gaps). Times below are from the start of each branch.

| Branch | Args used | Length |
|---|---|---|
| `PlantSword` | `character` | ~1.5 s visible, 4 s cleanup |
| `Highlight` | `character`, `color` | 2.0 s (designed 2.2 s) |
| `InvertedSphereBounce` | `sphere`, `aura`, `ballModel`, `rootPart`, `color` | ~2 s charge, rocks live 9 s |
| `GrowIn` | `part` | 0.35 s |
| `CoreDetonation` | `CFrame`, `color` | 4.35 s visible, 10 s cleanup |
| `ScreenFlash` | `color` | 0.26 s, 0.5 s cleanup |
| `SkyCover` | none | 7.5 s clouds, 26 s weather |
| `Beam` | `character`, `color` | ~1.6 s visible, 3 s cleanup |

### PlantSword

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `FloorStab`, pivot to HumanoidRootPart CFrame, parent to the debris folder | lifetime 4 s |
| 0 | Emit all 80 emitters via the shared emit helper | 76 at delay 0, 3 at 0.08, 1 at 0.04, 1 at 0.03 |
| 0 | Fire 6 mesh Start/End tweens | durations 0.2, 0.5, 0.5, 0.8, 0.8, 0.8 s |
| 0 | Dispatcher `GroundRocks` effect at the stab point + 2 studs up | rock size (1.5, 1.8, 1.5), ring distance 5, shrink on despawn, despawn 3 s |
| 4 | Clone destroyed | |

### Highlight

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `Highlight` onto the character, fully transparent, colour = `p.color` for fill and outline | lifetime 2 s |
| 0 to 2.2 | 4 pulses: fade in 0.2 s (default Quad Out) to fill 0.2 / outline 0, hold 0.15 s, fade out 0.2 s | 0.55 s per pulse |

### InvertedSphereBounce (the charge)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Every Beam under `p.aura`: enable, tween Brightness to 5 and TextureSpeed to 2.9 | 1 s, Quint Out |
| 0 to ~0.7 | 8 hover rocks spawned one at a time | gap 0.05 to 0.12 s each |
| 0 to 2 | Rocks rise then bob (per-frame) | rise completes in 0.25 s, bob amplitude 0.25 studs, 5 rad/s |
| 0 to 2 | `ChargeMeshes` (3 spinning wind rings) re-pivoted to the root and re-fired | every 0.1 s, ~20 volleys, mesh durations 0.15 / 0.45 / 0.45 s |
| 0 to ~1.7 | `p.ballModel` scaled up by +0.024 per step, 100 steps at wait 0.01 | total +2.4 scale; frame limited, ~1.67 s at 60 fps |
| 0 to ~1.8 | 15 flicker cycles on `p.sphere` (see section 6) | each cycle: 1 lightning arc, grow 0.025 to 0.08 s, 40% chance extra jolt 0.01 to 0.025 s + arc at +0.05 s, return 0.025 to 0.08 s |
| ~1.8 | Sphere shrinks to zero | 0.08 to 0.2 s, random easing |
| 1 | Aura beams tween back to Brightness 0, TextureSpeed 1 | 1 s, Quint Out |
| 2 | Rocks unanchored and made collidable (they drop) | |
| 4 | `ChargeMeshes` clone destroyed | |
| 7 (per rock) | Rock emitters disabled, rock size to 0 | 0.6 s, Quad InOut |
| 9 (per rock) | Rock destroyed | |

### CoreDetonation (the main event)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `StartCore` at `p.CFrame` lowered 1.1 studs; recolour | 22 stud rim sphere + 18 stud black sphere, 7 always-on streak emitters, 40 stud glow column |
| 0 | Clone `BeamBurst` at the core root; recolour; scale 0.01 to 1 in 60 linear steps at wait 0.0125 | nominal 0.75 s, ~1.0 s at 60 fps |
| 0 | `BeamBurst` rim and black shells set invisible; one shockwave mesh fired | 0.12 s, start transparency -3 |
| 0 | Sounds `hit` and `hitM1` | volume 10; local copies if listener within 150 studs, else positional clones on the burst root |
| 0.25 | `StartCore` spheres tween to the big shell size, colour and position | 0.5 s, Bounce Out; 18 to 54 x 115 studs (black), 22 to 58 x 123 (rim) |
| 0.25 to 3.15 | Shockwave mesh re-fired 30 times | every 0.1 s, each 0.12 s long |
| 0.75 | `StartCore` destroyed; `BeamBurst` shells shown and shrunk to zero | 0.3 s, Quint Out |
| 0.75 | Clone `Raise` 3 studs below the burst root; emit every emitter with EmitCount > 0 | 274 burst emitters, all delay 0; lifetime 8 s |
| 0.75 | Clone `EndingExplo`; fire 16 mesh tweens | durations 0.11 to 1.24 s; lifetime 8 s |
| 0.75 | Bloom (listener within 125 studs): threshold 3 to 1.35, intensity 0 to 1, size 0 to template | 0.5 s Quint Out |
| 1.0 | Shells hidden; the 8 cage-beam parts destroyed; `Raise` continuous emitters (80) and beams (40) enabled | pillar runs 3 s |
| 1.0 | Blur (within 125 studs) 0 to 10 | 1 s Quint Out |
| 2.0 | Blur 10 to 0 | 2.25 s Quint Out; instance removed at 4.25 |
| 2.645 | Sound `hitM2` | same near/far rule |
| 2.75 | Bloom fades to intensity 0, size 0, threshold 3 | 4 s Quint Out, but the instance is destroyed at 3.75 (see flaws) |
| 4.0 | Collapse: emitters off, beam widths to 0, parts to size 0 and transparent, lights to 0 | 0.35 s Quint Out, on all three models |
| 4.0 | `Raise` bursts emitted again and `EndingExplo` meshes fired again | a second, final pop while the pillar closes |
| 8.75 / 10 | `Raise`, `EndingExplo` / `BeamBurst` destroyed | |

### ScreenFlash

| t (s) | What fires | Values |
|---|---|---|
| 0 | Bloom clone (intensity 0, size 0, threshold 3) and ColorCorrection clone (tint white) into Lighting | lifetime 0.5 s |
| 0 to 0.12 | Bloom to intensity 1, threshold 0.1, template size; tint to `p.color` (template tint `#418aff`) | 0.12 s Quint Out |
| 0.12 to 0.26 | Both back to neutral | 0.14 s Quint Out |

### SkyCover

| t (s) | What fires | Values |
|---|---|---|
| 0 | Find or create the Terrain `Clouds`; remember Cover, Density, Colour; tween to Cover 0.8, Density 1, black | 1 s Quint Out |
| 1 | If no marker value exists: set the place weather attribute to `Thunderstorm` | marker prevents stacking |
| 5.5 | Clouds back to saved values (or to Cover 0 / Density 0 / white, then destroyed at 7.5) | 2 s Quint Out |
| 10.5 | Weather attribute to `Raining` | after 9.5 s of storm |
| 26 | Weather attribute restored to what it was; marker removed | after 15.5 s of rain |

### Beam (forward blast)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `BlastEffects` at the character root lowered 4 studs; BaseParts tagged `Color` take `p.color` | lifetime 3 s |
| 0 | 15 mesh tweens | durations 0.2, 0.3, 0.4, 0.5, 0.55, 0.55, 0.65, 0.75, 1, 1, 1, 1, 1.25, 1.25, 1.25 s |
| 0 to 0.8 | Side beams (left/right): Brightness to 0.1, TextureSpeed to 11 | 0.8 s Quint Out |
| 0 to 0.5 | Long sheet beams folder `1`: Brightness to 0.25, TextureSpeed to 4; folder `2`: 0.12 and 2.5 | 0.5 s Sine Out |
| 0.5 / 0.8 | Sheet beams / side beams back to Brightness 0, TextureSpeed 1 | 0.5 s Sine / 0.8 s Quint |

`GrowIn` is a one-liner: remember a part's size and transparency, set size 0 and transparency 1, tween back over
0.35 s (default Quad Out). It is used to pop the charge sphere in without a hard appear.

## 3. Camera, screen and lighting

There is **no camera shake and no FOV change** in this module. For an effect this large that is unusual; any shake
must come from the caller (not in the extract). The screen work is all post-processing and sky.

| Effect | Numbers | When and why |
|---|---|---|
| Impact flash (`ScreenFlash`) | Bloom intensity 0 to 1, threshold 3 to 0.1, 0.12 s in / 0.14 s out; ColorCorrection tint white to ability colour and back | 0.26 s total is 15 frames: long enough to register as a colour frame, short enough not to hide the next beat. Threshold 3 is "off" (nothing in the scene is that bright), 0.1 is "everything blooms", so tweening threshold is what makes the whole frame bloom rather than only neon parts. |
| Detonation bloom | Threshold 3 to 1.35, intensity 0 to 1 in 0.5 s Quint; held; fade starts 2 s later | Threshold 1.35 means only the neon and high-Brightness emitters bloom. It keeps the scene readable for 3 s of pillar instead of whiting out, unlike the flash (inferred). |
| Detonation blur | Size 0 to 10 in 1 s, then to 0 in 2.25 s, both Quint Out | Starts 0.25 s *after* the burst so the impact frame itself is sharp; the blur then sells heat and distance while the pillar holds. Out is 2.25x longer than in, so focus returns gently (camera comfort). |
| Distance gate | Bloom and blur only if the local character is within 125 studs; sounds switch at 150 studs | Post effects are global to the viewer, so a distant spectator would otherwise get a blurred screen from something they can barely see. |
| Sky | Clouds Cover 0.8, Density 1, black in 1 s; restored after 5.5 s over 2 s | Darkening the sky lowers the background value so the emissive blue reads brighter without raising particle brightness further (value contrast). 1 s in is slow enough to look like weather, not a cut. |
| Weather | 9.5 s thunderstorm, then 15.5 s rain, then restore | Aftermath that outlasts the ability by ~20 s: the world keeps reacting, which is what makes it feel like an ultimate. |
| Character highlight | Fill transparency 0.2, outline 0; 4 pulses of 0.2 in / 0.15 hold / 0.2 out | A 0.55 s rhythm is a telegraph: other players see the caster flash 4 times before the charge. Fill at 0.2 nearly hides the avatar, so it reads at any distance. |
| Mesh highlight | Black fill at 0.75 transparency on one forward wind mesh | Darkens a neon mesh's silhouette so a light-on-light layer gets an edge. |
| PointLight | One only: range 20, brightness 3, `#2773ff`, on the floor of `Raise`; tweened to 0 in the collapse | Negligible next to a 300 stud blast. Lighting here is done with bloom, not lights. |

Unused templates sit in the same folder (a `Sky` with six faces, a `BlurEffect` size 12): leftovers from an earlier
version that swapped the skybox.

## 4. Mesh VFX

All meshes are Neon, start invisible in the template, and are driven by the shared Start/End tween helper: clone
Start, set its transparency to the model's `StartTransparency`, tween Size + CFrame + Transparency to End (transparency
always ends at 1). Unless listed, easing is Cubic Out. Offsets are relative to each model's Root part; the dump
rounds large coordinates to whole studs, so offsets are accurate to about +-0.5 stud.

Common mesh ids: 4681227436 and 5423346840 (spiral wind cones), 5922911496 / 5922651859 / 5922911630 / 5946435396
(wind tubes and swirls), 5774635802 / 132076825196721 / 1726537151 / 750305703 (flat shock rings and discs),
12771419678 (thick ring), 5704434847 and 5787412714 (wave shells), 5926607506 (elongated shock cone), 10691561431
(sphere), 4316118084 (spiked ring), 7430299023 (dome ring), 94345505910150 and 133837435927928 (ground burst
shapes), 8501563708 / 17700114556 / 120381169720201 / 79301798897773 (SpecialMesh carriers for decal textures).

### ChargeMeshes (fired every 0.1 s for 2 s, 1 stud below the root)

| Layer | Mesh | Size start to end | Yaw start to end | Dur | Start transp. |
|---|---|---|---|---|---|
| `1` | 4681227436, white | (0.96, 2.89, 0.96) to (24.4, 10.9, 24.4) | 82.5 to -145 deg | 0.15 s | 0.8 |
| `2` | 5423346840, `#f8f8f8` | (2.56, 5.1, 2.38) to (31.2, 8.9, 30.6) | 30.5 to -144 deg, tilt +-7 deg | 0.45 s | 0.8 |
| `3` | 4681227436, double sided | (3.8, 3.95, 3.9) to (31.5, 5.7, 30.2) | -155 to 30 deg | 0.45 s | 0.8 |

Why: width grows 12 to 25x while height grows only 1.5 to 4x, so each ring starts as a thin column at the feet and
flattens into a wide low dish: energy being pushed outward along the ground. Each tween also carries 130 to 175
degrees of yaw, which is where the spin comes from (the helper has no rotation speed; the spin is baked into the
Start/End pose difference). Start transparency 0.8 keeps 60 overlapping neon shells from saturating to white.
Re-firing a 0.45 s mesh every 0.1 s keeps 4 to 5 copies alive at once, which reads as a continuous vortex built
from one-shot assets.

### FloorStab (PlantSword, 6 meshes, 1 to 13 studs)

| Layer | Mesh | Size start to end | Motion | Dur / ease | Start transp. |
|---|---|---|---|---|---|
| `5` | 7211026250, `#9e9c9c` | (1.95, 0.9, 1.9) to (13.2, 3.3, 12.9) | rises 1 stud, ~165 deg yaw | 0.5 s | 0.85 |
| `Shock` | 132076825196721 | (0.87, 0.19, 0.87) to (11.8, 0.18, 11.8) | drops 1.5 studs to the floor | 0.5 s Quint | 0.9 |
| `ShockNew` | 1726537151, double sided | (2.8, 0.43, 2.8) to (10.5, 0, 10.5) | drops 0.9, 38 deg yaw | 0.8 s Quint | 0.97 |
| `ShockR` | carrier 8501563708 + decal 9572542664 grey | part (0.43, 0.5, 0.5) to (0.82, 3.2, 3.2) | drops 1.2, 75 deg yaw | 0.8 s | 0.9 |
| `Smth` | carrier 17700114556 (negative scale) + decal 18560112342 | (0.16, 0.6, 0.16) to (0.76, 0.28, 0.76) | sinks 0.3 | 0.2 s, mesh Quad | 0.5 |
| `Wind` | 5922911496 | (8.9, 4.0, 9.6) to (1.4, 3.8, 1.5) | **shrinks** and rises 2.9 studs, ~75 deg yaw | 0.8 s | 0.88 |

Why: grey, 0.85 to 0.97 start transparency and 10 to 13 stud end sizes make this a dust-level accent, not an
energy effect: the sword plant must not compete with the detonation later. Rings that start 1 to 1.5 studs *above*
the floor and tween down to it give a "slap onto the ground" read. The one mesh that goes inward and up (`Wind`)
is the suction after the puff; one contracting layer among five expanding ones is enough to stop the burst looking
like a plain scale-up.

### BlastEffects (Beam branch, 15 meshes). Forward = caster look direction; model is 4 studs below the root.

| Layer | Mesh / colour | Size start to end | Forward offset start to end | Dur | Start transp. |
|---|---|---|---|---|---|
| `Ring` | 12771419678 `#4089ff` | (6.6, 19.6, 6.6) to 65 cube | 10 to 89 | 0.2 s | 0 |
| `Ring2` | same mesh, white | (24, 32, 24) to (121, 5, 121) | 9 to 105 | 0.3 s | 0.5 |
| `Shock` | 5774635802 `#4089ff` | (3.4, 0.12, 3.4) to (93, 3.4, 93) | fixed at 17 | 0.4 s | 0.25 |
| `Shock2` | 5926607506 `#417dff` | (28, 8.5, 8.5) to (192, 59, 59) | 21 to 103 | 0.55 s | 0 |
| `Wind2` | 5946435396 grey | (15, 12, 15) to (113, 87, 113) | 14 to 51 | 0.55 s | 0.7 |
| `Wave` | 5704434847 `#4781ff` | (15, 6, 15) to (126, 52, 126) | 14.5 to 103 | 0.65 s | 0.2 |
| `blyablyablya` | carrier 8501563708 + decal 9572542664 (HDR white) | part (6.3, 4.5, 4.5) to (6.8, 22, 22) | 17 to 155, pitch 29 to -24 deg | 0.75 s | 0.75 |
| `Circle` | 750305703 `#d1d1d1` | (35, 12, 35) to (116, 9, 116) | -4 to 52 | 0.5 s Quint | 0.8 |
| `Wind` (black highlight) | 5922651859 | (13, 5, 5) to (151, 59, 59) | 19.5 to 103 | 1.0 s | 0.6 |
| `Wave2` | 5423346840 white | (4.3, 0.24, 4.3) to (82, 111, 82) | 25 to 56, 65 deg roll | 1.0 s | 0.7 |
| `Model` | 5787412714 white | (12, 28, 12) to (57, 121, 53) | 11 to 105, 150 deg roll | 1.0 s | 0.8 |
| `Wind` | 4681227436 double sided | (36, 27, 36) to (106, 27, 106) | -3 to 64 | 1.0 s Quint | 0.8 |
| `Wind` x2 | 5922911496 `#f8f8f8` | (119, 72, 128) to (54, 181, 58) and (106, 63, 113) to (48, 130, 51) | 24 to 129 and 4.5 to 120 | 1.25 s | 0.9 |
| `ShockNew` | 1726537151 double sided | (45, 7, 45) to (172, 0, 172) | 17 to 94, 2 studs low | 1.25 s Quint | 0.9 |

All ring/disc meshes are rotated 90 degrees about Z so their flat face points down the firing line.

Why, layer by layer:
- **Duration ladder 0.2 to 1.25 s.** The two fastest layers (0.2, 0.3 s) are the coloured, opaque ones and travel
  80 to 95 studs: about 400 studs/s, which is the "shot". The slowest layers are white, 0.8 to 0.9 transparent and
  cover the same distance in 1 to 1.25 s: the air the shot displaced. Fast-opaque-coloured over slow-faint-white
  is the whole recipe for a blast that has both a hit and a wake.
- **Opacity tracks colour.** Blue layers start at 0 to 0.25 transparency, white/grey ones at 0.5 to 0.9. The eye
  takes the hue from the opaque layers and the volume from the faint ones, so the blast reads as blue even though
  two thirds of the meshes are white.
- **One stationary layer** (`Shock`, fixed 17 studs ahead, 3.4 to 93 studs wide in 0.4 s) marks the muzzle. Without
  a ring that stays put, a travelling blast has no origin point.
- **Two tubes that narrow** (119 to 54 wide) while tripling in length converge on the far end, pulling the eye to
  where the damage is; every other layer flares outward.
- **Two layers start behind the caster** (-3 and -4 studs): back-blast that frames the character.
- **Roll baked into poses** (65 and 150 degrees) gives rifling to shells that are otherwise symmetric.
- **Start sizes are already large** (15 to 120 studs). Nothing starts at zero, so frame one is already a big
  shape: an impact frame, not a grow-in.

### StartCore and BeamBurst (the orb)

- Orb: sphere mesh 10691561431 twice. Inner: 18 studs, black, Neon, double sided. Outer: 22 studs, ability colour,
  Neon. This is the inverted-hull outline trick: a black core with a coloured shell 22% larger reads as a black
  ball with a glowing rim from every angle, and black Neon is the darkest thing the engine can draw, so it punches a
  hole in a scene that is otherwise all additive glow. Both sit 2 studs above the root.
- At 0.25 s the pair tweens over 0.5 s with **Bounce** easing to (54.5, 115, 54.5) black and (58.3, 123, 58.3) rim,
  i.e. the sphere becomes a 2:1 tall capsule and the rim shrinks from 22% to 7% oversize. Bounce makes the swell
  stutter three times before settling, which reads as unstable pressure rather than a smooth inflate.
- At 0.75 s the big shells shrink to zero in 0.3 s Quint Out (90% of the shrink happens in the first 0.1 s): the
  implosion frame that the explosion meshes fire into.
- Shockwave: mesh 5774635802 `#658cff`, (36, 10.5, 36) to (256, 74, 256), from 20.6 to 10.8 studs below the root,
  0.12 s, fired 31 times at 0.1 s spacing. **Start transparency is -3**: the tween runs -3 to 1, so the mesh is
  fully opaque until the eased value crosses 0 (about the first 0.045 s of 0.12 s) and only then fades. A negative
  start transparency is the way to get "hold opaque, then cut" out of a single linear property tween.
- Because the whole model is being scaled from 0.01 to 1 while these fire, the first ~8 shockwaves are small and each
  one is bigger than the last: a free crescendo.

### EndingExplo (16 meshes, fired at 0.75 s and again at 4.0 s). Up offset is relative to the burst root.

| Layer | Mesh / colour | Size start to end | Up offset start to end | Dur | Start transp. |
|---|---|---|---|---|---|
| `IceShi` | 4316118084 `#508dff` | (34, 318, 34) to (432, 18, 432) | +144 to -6 | **0.11 s** | **-2** |
| `M3` | 750305703 `#cacbd1` | (174, 78, 174) to (348, 0.01, 348) | +32 to -6 | 0.22 s | 0.9 |
| `M8` | 750305703 `#acacac` | (18, 443, 18) to (72, 443, 72) | +137 fixed | 0.22 s | 0.95 |
| `M6` | carrier 120381169720201 + decal 16892231149 | part (50, 39, 144) to (79, 24, 227) | +228 to +115 | 0.27 s | 0.5 |
| `M7` | 7430299023 `#619eff` | (36, 9.5, 36) to (355, 95, 355) | +79 fixed | 0.38 s | 0.7 |
| dome | carrier 79301798897773 + 3 back-face decals (125106721159374, 86209946558702, 123821778505623) | part (286, 129, 286) to (762, 161, 762) | +59 to +14 | 0.42 s | 0.2 |
| swirl | carrier 120381169720201 + decal 13877773941 | part (21, 21, 59) to (82, 30, 235) | +210 to +144 | 0.42 s | 0 |
| ground burst | 133837435927928 | (121, 8.6, 111) to (710, 139, 649) | +6 to +45 | 0.42 s | 0.75 |
| `Circle` | 132076825196721 | (92, 31, 92) to (310, 6, 310) | +1 to -11 | 0.49 s Quint | 0.93 |
| `M5` | 94345505910150 white | (104, 21, 98) to (304, 79, 284) | -3 to +106 | 0.55 s | 0.85 |
| swirl | 5922911630 | (313, 73, 313) to (586, 258, 586) | +46 to +139, 45 deg yaw | 0.58 s | 0.75 |
| `Windx` | 4681227436 `#75a5ff` | (18, 22, 18) to (385, 160, 351) | +71 to +47, 155 deg yaw | 0.77 s | 0.6 |
| `WInddd` | 4681227436 double sided | (98, 90, 98) to (482, 81, 482) | +26 to 0, 67 deg yaw | 0.77 s Sine | 0.95 |
| flat ring | 750305703 | (194, 232, 194) to (772, 5.7, 772) | +101 to -12 | 0.84 s | 0.95 |
| `Wind` | 5423346840 | (40, 13, 40) to (388, 129, 388) | -3 to +50, 75 deg yaw | 1.09 s | 0.97 |
| `Smth` | carrier 17700114556 (negative scale) + decal 18560112342 (HDR) | part (10, 29, 10) to (63, 17, 63) | +12 to -140 | 1.24 s | 0.5 |

Why:
- **The impact frame is a mesh.** `IceShi` goes from a 318 stud tall, 34 wide spike to a 432 wide, 18 tall disc in
  0.11 s (7 frames) while held opaque by the -2 start transparency. A vertical line snapping into a horizontal one
  is the strongest two-frame shape change available, and it is what tells the eye "it hit the ground".
- **Tall-to-flat is the recurring gesture.** Six layers start 78 to 318 studs tall and end 0 to 18 tall while
  doubling or quadrupling in width and dropping 12 to 150 studs. Energy visibly comes down the pillar and spreads
  along the floor. Two layers do the opposite (rise 100+ studs while growing) to carry the mushroom upward.
- **Duration ladder again**: 0.11, 0.22, 0.22, 0.27, 0.38, 0.42 x3, 0.49, 0.55, 0.58, 0.77 x2, 0.84, 1.09, 1.24 s.
  No two beats land together after the first quarter second, so the explosion has a continuous decay instead of
  a single pop.
- **Transparency by size.** The 700+ stud layers start at 0.95 to 0.97; only the 0.11 s flash and the decal dome
  are near opaque. A 772 stud neon disc at 0.5 transparency would white out every screen in range.
- **Decal carriers** (SpecialMesh with negative scale so the inside faces show, decals on the back face) are how
  textured, soft-edged shapes are mixed with hard neon meshes: the helper tweens the decal transparency separately
  and leaves the part itself invisible.

## 5. Particle stack

485 emitters: 7 in the core, 80 in the floor stab, 354 in `Raise` (274 burst + 80 continuous), 40 in the rock kit,
4 unused blood emitters. Every emitter and beam except those tagged `DontColor` is flattened at runtime to one colour
(the ability colour with HSV value clamped to at most 0.7), so the authored colours below are defaults.

Sizes scale with the tier: stab 2 to 16 studs, pillar 20 to 780 studs (one flash sprite peaks at 2,687). Burst
emitters in `Raise` share Drag 4.44 with speeds of 200 to 2,400 studs/s: launch fast, stop within 0.3 s, hang.

### Core streaks (StartCore, 25 stud emitter part, always on for 0.75 s)

| Emitter | Texture | Rate | Life | Speed | Size | Look |
|---|---|---|---|---|---|---|
| `StripesUp3` | 110607187566325 | 55 | 0.05 | 1014 | 0, 33.7 at 20%, 0 | black, FacingCameraWorldUp, ZOffset 11 |
| `StripesUp2` | 8599882518 | 150 | 0.05 | 924 to 1427 | 0, 30.7, 0 | `#156eff`, LightEmission 1, ZOffset 10 |
| `StripesUp` | 100273122167227 | 55 | 0.05 | 636 | 0, 21, 0 | black |
| `StripesUp2` / `StripesUp` | 133929241470396 / 110607187566325 | 50 / 150 | 0.07 | 260 / 378 | 0, 5.8 to 8.4, 0 | VelocityParallel, Squash up to 3 |
| `Pressure` | 12270584922 | 150 | 0.05 | -126 to 126 | 14 to 11 | black, 0.58 transparent |
| `Stars` | 93609296613706 | 60 | 0.07 to 0.1 | 0 | 0, 17.6 at 32%, 0 | `#175dff`, Brightness 5, disc shape |

Why: lifetimes of 3 to 4 frames at 600 to 1,400 studs/s make vertical speed lines that never persist long enough to
be seen as sprites: they read as flicker. Half are black and half are additive blue at similar rates, so the
column strobes dark/bright instead of just glowing; that contrast is what makes a charging core look violent.
ZOffset 10 pulls them in front of the neon orb.

### Floor stab (80 emitters, grey, almost all EmitCount 1)

| Role | Count | Texture examples | Emit | Life | Speed / drag | Size | Notes |
|---|---|---|---|---|---|---|---|
| Ground shock rings | ~30 | 134323380005873, 123667589944968, 106217475479092, 114681073274543 | 1 each | 0.08 to 0.79 | 0.1 to 9, drag 6 to 8 | 0 to 4.7 up to 15.6 | VelocityPerpendicular flipbooks; pairs of LightEmission 1 and LightEmission -0.5 to -3 on the same texture |
| Ground wind swirls | ~20 | 131121980015337, 72044701323550, 74174863626781, 130169879143278, 10859315454 | 1 to 4 | 0.08 to 1.26 | ~0.1 to 6 | 0 to 2.4 up to 10.8 | RotSpeed up to +-637 deg/s and 513 to 1591 deg/s; four copies delayed 0.08 s at 60% size |
| Radial smoke puffs | ~18 | 129636738423942, 103672747859271, 84248727325765, 10077113527 | 1 to 5 | 0.13 to 1.27 | 14 to 109, drag 6 to 27 | 0 to 2.5 up to 4.7 | flagged to take the ground colour; acceleration -3 to -59 |
| Crescents | 2 | 17388366135 | 3 | 0.3 to 0.8 | 3 to 28, drag 7 | 0 to 7.2 / 9.9 | RotSpeed 322 |
| Debris | 6 | 137408050749149, 84134303851807, 117426125902934, 16439012305, 15702022878 (grass) | 5 to 7 | 0.2 to 1.5 | 7 to 137, drag 2 to 11 | 0.17 to 2.3 | gravity -5 to -83; rock emitter flagged for ground colour |
| Hot specks | 1 | 16879797476 | 8 | 0.35 to 1.2 | 30 to 78, drag 10 | 3.6 to 0 | `#ff522f`, Brightness 10: the only warm element |
| Core flash | 3 | 96806560443322, 91958284756655, 123667589944968 | 1 | 0.08 to 0.16 | ~0 | 0 to 5 up to 22 | Brightness 15, one delayed 0.04 s |

Why: thirty rings at EmitCount 1 instead of one emitter at EmitCount 30 gives thirty different textures,
lifetimes (0.08 to 0.79 s) and sizes, so the ring stack never looks like copies. The negative-LightEmission twins
draw a dark ring under the bright one: an outline that keeps the shock visible on bright floors. Ground-colour
flags on smoke and rock make the same asset work on grass, sand or stone.

### Raise burst layer (274 emitters, emitted at 0.75 s and again at 4.0 s)

| Role | Examples (texture) | EmitCount | Life | Speed | Size (studs) | Look |
|---|---|---|---|---|---|---|
| Impact flash | 12848555566, 14501897518, 15556583761, 10556525755 | 1 to 7 | 0.03 to 0.2 | 0 to 800 | 340 to 2,687 shrinking to 0 or to 107; or 0 to 782 | Brightness 30 to 50, ZOffset 1 to 15, locked to part |
| Hit sprites | 113824402329464, 118135245754177, 17613731084, 122899434035258 | 1 to 4 | 0.05 to 0.6 | 0 or 500 to 2,250 | 100 to 490 | Brightness 5 to 25, ZOffset 4 to 8 |
| Ground rings / wind | 134323380005873, 94277320864505, 72558801694475, 80361514138397, 90176417275683 | 1 to 3 each | 0.1 to 4.8 | ~0 to 54 | 0 or 70 to 135 growing to 200 to 426 | VelocityPerpendicular, transparency starts 0.6 to 0.98 |
| Radial streaks ("Specs", "RoughAura", shards) | 13386858482, 13751934467, 15687178002 | 10 to 20 | 0.04 to 0.66 | 600 to 3,900 | 0, 18 to 80, 0 | VelocityParallel, Squash 1.4 to -2.2, drag 4.4 to 16 |
| Fire / energy body | 13712000835, 11841348746, 16867490141 | 9 to 11 | 0.3 to 3.2 | 136 to 800 | 0 to 77 up to 192 | LightEmission 0.8 to 1, acceleration +6 to +39 (rises) |
| Smoke | 76719524962789, 11799607237, 17789739351, 15606928075, 72939281433366 | 4 to 30 | 0.15 to 2.75 | 240 to 2,240 | 15 to 50 growing to 110 to 366 | LightEmission 0 to 0.25, transparency from 0.75 to 0.94 |
| Embers / specks | 13712002093, 10213978205, 8511527728 | 12 to 24 | 0.6 to 4.5 | 147 to 1,937 | 4 to 67 to 0 | Brightness 10, ZOffset 5, acceleration +217 on one set |
| Glows | 13348146849, 77024587778878, 15878619597 | 1 to 5 | 0.34 to 1.6 | 0 | 0 to 190 up to 253 | Brightness 3.5 to 55 |
| Gradient ring | 122878297110914 | 1 | 0.26 to 0.57 | 0 | 0 to 292 | colour ramp white, `#539bff`, `#064fc8`, dark grey |

Why: the flash sprites live 2 to 12 frames and are the largest things in the effect (up to 2,687 studs, larger than
any mesh): they are the full-screen white frame for anyone nearby, done in world space so it falls off with
distance instead of being a UI flash. Streaks at 1,000 to 3,900 studs/s with 0.04 to 0.2 s lifetimes travel 100 to
400 studs: they outline the blast radius in the first three frames. Long-life layers (wind 2 to 4.8 s, embers up to
4.5 s) cover the 3 s the pillar holds, so one burst spans the whole event.

### Raise continuous layer (80 emitters, enabled 1.0 to 4.0 s)

Rates 3 to 155 per second (median about 15). Typical members: floor flashes at 0.06 s life and 130 to 218 stud size
(seven textures, Brightness 16 to 24, some LightEmission -1), 0.05 to 0.08 s rings 350 to 392 studs wide with a pale
blue to navy to dark red colour ramp, a crack flipbook (100666372324288, Brightness 36), 0.02 to 0.03 s
sparks at 2,500 to 3,600 studs/s along the pillar axis, rising specks, mist and "electric" flipbooks.

Why: sub-0.1 s lifetimes at 4 to 40 per second produce a strobe, not a cloud: the pillar flickers at a few hertz
for its whole hold. Mixing negative LightEmission sprites into the flicker keeps dark frames in the strobe.

### Rock kit (40 emitters + 2 trails per hover rock, all continuous)

Small sprites (0.05 to 2.5 studs) at rates 3 to 112 per second: mist 14919880888, sparks 10213978205, tiny lightning
flipbooks (15507657570 at rate 100, 14623318860 at rate 112), a black flash (14631796553, LightEmission -6, RotSpeed
2000), ground-burn decal sprite, speed lines with LightEmission -10 and Brightness 50. Two FaceCamera trails
(95020642815822 at Brightness 15 and 76766323981660), lifetimes 1.22 and 1.53 s, width 0.4 tapering to 0, mark the
rise and the fall.

## 6. Beams, trails, sound and scripting technique

### Beams

| Where | Count | Texture | Geometry | Driven by |
|---|---|---|---|---|
| Core column | 2 | 114820271432757, 101998835198848 | 40 studs vertical, width 40 to 70, FaceCamera, Brightness 2 and 3, TextureSpeed 7 and 5 | always on |
| Core equator | 2 | 100431709055551 | two 20 stud half-arcs (curve +-14), width 15, Brightness 5, TextureSpeed 11 | always on |
| Burst cage | 24 | 100431709055551, 114820271432757 | 8 parts at 45 degree steps, 3 stacked beams each (dark navy, darker navy, additive blue), from 57 studs above to 11 below and 30 out, curve -63, width 25 | scaled with the model, destroyed at 1.0 s |
| Sky flares | 8 | 118544890847568 (Brightness 15, 555 segments), 70818276561887 | ~310 studs long, width 27 to 606 and 28 to 371, curve +-28 / +-33 | on from spawn, width tweened to 0 at 4.0 s |
| Pillar | 40 | 15501858951 (Brightness 555), 14397023185, 13331248095, 110097283034409, 13715265777 (black), 17526220042, 16771141372, 100794490798479, 12993885584 (black), 14400024007 | 4 flat sheets in a ~58 stud square, each 446 studs tall and 67 to 84 wide, 10 layers per sheet with TextureSpeed from -7.2 to +10.8 and ZOffset -1 to 1 | enabled 1.0 s, width to 0 at 4.0 s |
| Blast side fans | 2 | 100431709055551 | 30 studs, width 5.8 to 88, parts yawed 10 degrees out and rolled 35 | Brightness 0 to 0.1, TextureSpeed 1 to 11, 0.8 s Quint each way |
| Blast sheets | 4 | 18625594027, 16154240736 | ~210 studs along the blast, curves 50 and 63, width 28 to 140 and 3 to 218, 40 segments | Brightness 0 to 0.25 / 0.12, TextureSpeed 1 to 4 / 2.5, 0.5 s Sine each way |

Points worth copying:
- **Beams are faded with Brightness and TextureSpeed, not Transparency.** With LightEmission 1 a beam at Brightness
  0 is invisible, so one number fades it, and ramping TextureSpeed 1 to 11 at the same time makes the texture
  accelerate as it brightens. The transparency sequence stays free to shape the beam along its length.
- **A pillar that is not FaceCamera needs several sheets.** Four sheets on a square read as a volume from any
  direction, including from below. Ten texture layers per sheet scrolling in both directions hide the flatness.
- **Stack dark and additive beams on the same attachments** (cage: two navy/black layers under one additive layer;
  pillar: two black layers among eight bright ones) so the beam has internal contrast against a bright sky.
- **Width1 much larger than Width0** (27 to 606, 3 to 218) turns a beam into a fan or flare without any mesh.

### Sound

| Sound | Id | When | Settings |
|---|---|---|---|
| `hit` | 88889533644529 | detonation t = 0 | volume 10, max distance 200 |
| `hitM1` | 127524955463122 | t = 0, layered with `hit` | same |
| `hitM2` | 90791884757854 | t = 2.645 | same |

No pitch randomisation. Two layers at t = 0 (a transient and a body, inferred from the naming) and a third timed to
2.645 s, which is a hand-matched offset to the tail of the first clip. Listeners within 150 studs play the template
sounds directly so they are not attenuated or panned; farther listeners get clones parented to the burst root so
the sound is positional. The charge, stab and blast branches play no sound here; the caller must own those.

### Technique: random-eased flicker (the charge sphere)

The sphere does 15 cycles. Each cycle picks a target diameter of 5.25 to 8 studs x 0.95 to 1.45 x a growth factor
that multiplies by 1.025 per cycle (capped at 1.75, reaching 1.45 by cycle 15), so targets run from about 5 to 17
studs and trend upward. Each tween takes 0.025 to 0.08 s with an easing style drawn at random from Back, Elastic,
Bounce, Quad and Exponential and a random direction, then the sphere returns to its original size the same way. 40%
of cycles insert an extra 0.01 to 0.025 s jolt to 70 to 120% of the target. Tweens are awaited, so the loop is
self-timed at roughly 0.1 to 0.13 s per cycle.

Why it works: random style and direction on 2 to 5 frame tweens means overshoot, snap and stall are all in the mix
and no two pulses share a silhouette curve; the 2.5% compounding growth gives the randomness a direction, so it
escalates.

```luau
local TweenService = game:GetService("TweenService")
local rng = Random.new()

local STYLES = { Enum.EasingStyle.Back, Enum.EasingStyle.Elastic, Enum.EasingStyle.Bounce,
	Enum.EasingStyle.Quad, Enum.EasingStyle.Exponential }
local DIRECTIONS = { Enum.EasingDirection.In, Enum.EasingDirection.Out, Enum.EasingDirection.InOut }

local function snapSize(part: BasePart, size: Vector3, seconds: number)
	local info = TweenInfo.new(seconds, STYLES[rng:NextInteger(1, #STYLES)], DIRECTIONS[rng:NextInteger(1, #DIRECTIONS)])
	local tween = TweenService:Create(part, info, { Size = size })
	tween:Play()
	tween.Completed:Wait()
end

local function unstablePulse(part: BasePart, cycles: number, onPulse: (() -> ())?)
	local rest = part.Size
	local growth = 1
	for _ = 1, cycles do
		growth = math.min(growth * 1.025, 1.75)
		local d = rng:NextNumber(5.25, 8) * rng:NextNumber(0.95, 1.45) * growth
		if onPulse then onPulse() end -- e.g. spawn one lightning arc
		snapSize(part, Vector3.one * d, rng:NextNumber(0.025, 0.08))
		if rng:NextNumber() < 0.4 then
			snapSize(part, Vector3.one * d * rng:NextNumber(0.7, 1.2), rng:NextNumber(0.01, 0.025))
		end
		snapSize(part, rest, rng:NextNumber(0.025, 0.08))
	end
	snapSize(part, Vector3.zero, rng:NextNumber(0.08, 0.2))
end
```

### Technique: lightning arcs around a volume

One arc per cycle (plus one 0.05 s later on jolt cycles), built with the shared procedural bolt class between two
temporary attachments parented to Terrain. Two modes:
- 70%: **hugging arcs**. Both endpoints use a direction perpendicular to a random vector (a tangent), at 1.4 to 2.4
  x the sphere's mean size from the centre; curve handles +-12, radius 1 to 6.
- 30%: **stray arcs**. Fully random directions at 0.6 to 5.5 x the size; curve handles +-28, radius 2 to 10.

Per-bolt randoms: 30 to 55 segments, thickness 0.22 to 0.5, animation speed 8 to 16, frequency 1.2 to 2.5, pulse
length 0.55 to 1.3, pulse speed 10 to 18, fade length 0.18 to 0.3. Each bolt is destroyed after 0.18 to 0.35 s and
its attachments after 0.4 s. Colour = ability colour (fallback RGB 90, 142, 255).

Why: the 70/30 split keeps most arcs near the surface (defining the sphere) while a minority reach 5x farther
(showing that it is leaking). Lifetimes under 0.35 s with one new arc per ~0.1 s means 2 to 4 arcs are visible at
once.

### Technique: hover rocks sampled from the floor

Eight parts are created over ~0.7 s. For each: raycast 12 studs down from the root (characters and the debris folder
excluded); if it hits, make an anchored non-colliding cube with each side 0.35 to 1 stud, copy the hit Material,
take the colour from the hit part or from the terrain material colour, copy the first Decal/Texture found on the hit
instance, give it a random rotation, and place it within +-8 studs on X and Z, 1 stud below the root. A hover height
of 0.4 to 2.7 studs is stored per rock. The rock kit (40 emitters, 2 trails) is cloned in and recoloured.

One RenderStepped connection moves all rocks: height = root height + hover height x clamp(4t, 0, 1) + 0.25 x
sin(5 x time + index). After 2 s the connection drops, rocks are unanchored and made collidable so physics drops
them. At 7 s emitters stop and the rock shrinks to nothing over 0.6 s; destroyed at 9 s.

Why: rocks built from the floor's own material and colour look torn out of the ground on any map with no authored
assets. The index-offset sine keeps eight rocks out of phase. Handing them to physics for the fall is free secondary
motion that ends the charge.

```luau
local RunService = game:GetService("RunService")
local rng = Random.new()

local function sampleGround(origin: Vector3, params: RaycastParams): (Enum.Material, Color3)?
	local hit = workspace:Raycast(origin, Vector3.new(0, -12, 0), params)
	if not hit then return nil end
	local color = if hit.Instance:IsA("Terrain")
		then workspace.Terrain:GetMaterialColor(hit.Material)
		else (hit.Instance :: BasePart).Color
	return hit.Material, color
end

local function hoverRocks(root: BasePart, count: number, holdSeconds: number, params: RaycastParams, parent: Instance)
	local rocks: { [BasePart]: number } = {}
	task.spawn(function()
		for i = 1, count do
			local material, color = sampleGround(root.Position, params)
			if material then
				local rock = Instance.new("Part")
				rock.Anchored, rock.CanCollide = true, false
				rock.Size = Vector3.new(rng:NextNumber(0.35, 1), rng:NextNumber(0.35, 1), rng:NextNumber(0.35, 1))
				rock.Material, rock.Color = material, color
				rock.CFrame = CFrame.new(root.Position + Vector3.new(rng:NextNumber(-8, 8), -1, rng:NextNumber(-8, 8)))
					* CFrame.Angles(rng:NextNumber(0, 6.28), rng:NextNumber(0, 6.28), rng:NextNumber(0, 6.28))
				rock.Parent = parent
				rocks[rock] = rng:NextNumber(0.4, 2.7)
				task.delay(9, rock.Destroy, rock)
			end
			task.wait(rng:NextNumber(0.05, 0.12))
		end
	end)

	local started = os.clock()
	local conn: RBXScriptConnection
	conn = RunService.RenderStepped:Connect(function()
		local t = os.clock() - started
		if t > holdSeconds then
			conn:Disconnect()
			for rock in rocks do
				rock.Anchored, rock.CanCollide = false, true -- let physics drop them
			end
			return
		end
		local rise = math.clamp(t * 4, 0, 1)
		local phase = 0
		for rock, height in rocks do
			phase += 1
			local p = rock.Position
			local y = root.Position.Y + height * rise + math.sin(os.clock() * 5 + phase) * 0.25
			rock.CFrame = CFrame.new(p.X, y, p.Z) * rock.CFrame.Rotation
		end
	end)
end
```

### Technique: runtime recolour with a value clamp

Every clone is passed through one function: convert the ability colour to HSV, clamp V to at most 0.7, and assign a
flat ColorSequence to every ParticleEmitter, Beam and Trail not tagged `DontColor`. Separately, BaseParts tagged
`Color` (the neon meshes that should take the hue) get the unclamped colour. Why the clamp: with LightEmission 1 and
Brightness 5 to 50, a full-value colour clips to white; capping V keeps the hue through the bloom (inferred). Why
tags: black layers, grey smoke and ground-coloured debris must keep their own colour, and tags let the artist decide
that in Studio without touching code.

### Technique: staged build in ReplicatedStorage, grow by ScaleTo

The burst model is cloned into ReplicatedStorage, recoloured, has its target scale read, is set to scale 0.01, and
only then parented to the workspace, so it never renders at full size for a frame. Growth is 60 linear `ScaleTo`
steps. Scaling the Model scales parts, attachments, beam widths and particle sizes together, so 24 cage beams,
8 flares and the shock mesh all grow in sync with one call. The charge ball uses the same idea additively (+0.024
per step).

### Technique: three-phase model (burst, sustain, collapse)

One model (`Raise`) carries both phases, split by attribute: emitters with `EmitCount > 0` are bursts, emitters with
`EmitCount = 0` and all beams are the sustain layer. The script emits the bursts, waits 0.25 s, enables the sustain
layer, waits 3 s, then runs a generic collapse over every descendant (0.35 s Quint Out: emitters off, beam widths to
0, part size to 0 and transparency to 1, light brightness and range to 0) and re-emits the bursts as the closing
pop.

```luau
local TweenService = game:GetService("TweenService")
local COLLAPSE = TweenInfo.new(0.35, Enum.EasingStyle.Quint)

local function isBurst(e: ParticleEmitter): boolean
	return ((e:GetAttribute("EmitCount") :: number?) or 0) > 0
end

local function emitBursts(model: Instance)
	for _, d in model:GetDescendants() do
		if d:IsA("ParticleEmitter") and isBurst(d) then
			d:Emit(d:GetAttribute("EmitCount"))
		end
	end
end

local function setSustain(model: Instance, on: boolean)
	for _, d in model:GetDescendants() do
		if (d:IsA("ParticleEmitter") and not isBurst(d)) or d:IsA("Beam") then
			d.Enabled = on
		end
	end
end

local function collapse(model: Instance)
	for _, d in model:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d.Enabled = false
		elseif d:IsA("Beam") then
			TweenService:Create(d, COLLAPSE, { Width0 = 0, Width1 = 0 }):Play()
		elseif d:IsA("BasePart") then
			TweenService:Create(d, COLLAPSE, { Size = Vector3.zero, Transparency = 1 }):Play()
		elseif d:IsA("Light") then
			TweenService:Create(d, COLLAPSE, { Brightness = 0, Range = 0 }):Play()
		end
	end
end
```

### Technique: distance-gated post effects with a tweened bloom threshold

```luau
local function flashBloom(origin: Vector3, maxDistance: number)
	local character = game.Players.LocalPlayer.Character
	local root = character and character.PrimaryPart
	if not root or (root.Position - origin).Magnitude > maxDistance then return end

	local bloom = Instance.new("BloomEffect")
	bloom.Intensity, bloom.Size, bloom.Threshold = 0, 0, 3 -- threshold 3 = effectively off
	bloom.Parent = game.Lighting
	TweenService:Create(bloom, TweenInfo.new(0.12, Enum.EasingStyle.Quint),
		{ Intensity = 1, Size = 24, Threshold = 0.1 }):Play()
	task.delay(0.12, function()
		local out = TweenService:Create(bloom, TweenInfo.new(0.14, Enum.EasingStyle.Quint),
			{ Intensity = 0, Size = 0, Threshold = 3 })
		out:Play()
		out.Completed:Once(function() bloom:Destroy() end)
	end)
end
```

### Following and anchoring

- Charge rings: the model is re-pivoted to the root every 0.1 s and each fired mesh is an independent clone, so rings
  spawn at the caster's current position but do not follow after spawning (correct for a ground vortex).
- Rocks: track the root's Y every frame but keep their own X/Z.
- Stab, blast, detonation: placed once from a CFrame and left in world space. The blast is offset 4 studs down so its
  axis sits near the ground plane and the rings half-bury, which hides their lower halves and makes them look
  larger.
- Trails: only on the rock kit; none on the meshes.

## 7. Why it works, what to steal

1. **Build an ultimate as separately triggered beats**: plant (1.5 s), telegraph pulses (2 s), charge (2 s), orb
   (0.75 s), blast (3 s hold), aftermath (20+ s of weather). Each is its own branch so animation events or the
   server can time them.
2. **Three scale tiers, one per act**: 10 studs, 100 studs, 500 studs. Each act is 5 to 10x the previous one, so
   escalation is felt even without camera work.
3. **Black is a layer.** Black neon core with a coloured rim 7 to 22% larger; black streak emitters at the same
   rate as the bright ones; black beams inside bright stacks; negative LightEmission twins of bright rings. Additive
   effects need a dark element to have edges.
4. **Fast, opaque, coloured layers carry the hit; slow, faint, white layers carry the volume.** Durations ladder
   from 0.11 to 1.25 s with start transparency rising from 0 (or negative) to 0.97 as size and duration grow.
5. **Use negative start transparency** (-2, -3) on 0.11 to 0.12 s meshes to hold them opaque for the first third of
   the tween: a mesh impact frame.
6. **Change aspect ratio, not just scale.** Column to dish (charge), spike to disc (impact), sphere to capsule
   (orb), wide tube to narrow long tube (blast wake). Every mesh has a different Start and End proportion.
7. **Bake spin into Start/End yaw** (130 to 175 degrees over 0.15 to 0.45 s) and re-fire short mesh tweens every
   0.1 s to get a continuous vortex from one-shot assets.
8. **Implode before exploding**: shells shrink to zero in 0.3 s Quint (most of it in 0.1 s) exactly as the burst
   fires. In the small stab the same idea is one contracting mesh among five expanding ones.
9. **Many emitters at EmitCount 1 to 3 beat one emitter at EmitCount 30** for rings, wind and flash sprites: each
   gets its own texture, lifetime and size. Keep high counts (10 to 30) for streaks, smoke and embers.
10. **Burst emitters: speed 200 to 2,400 with drag 4.4 to 16.** Covers the radius in 3 frames, then hangs.
11. **Sustain by strobing**: 0.03 to 0.1 s lifetimes at 4 to 40 per second, mixed bright and dark, for a pillar
    that flickers rather than glows.
12. **Fade beams with Brightness and ramp TextureSpeed with it** (1 to 4 or 11). Quint for hard beams (0.8 s each
    way), Sine for soft sheets (0.5 s each way).
13. **Recolour at runtime with tags and a value cap of 0.7**, so one asset serves every colour variant without
    clipping to white.
14. **Gate global screen effects by distance** (125 studs for bloom and blur, 150 for 2D sound) and tween bloom
    *threshold* (3 as off, 1.35 for neon-only, 0.1 for whole frame).
15. **Delay blur until after the impact frame** (0.25 s) and make the release 2x longer than the attack.
16. **Sample the floor** for material, colour and decal when spawning debris, and give falling debris to physics.
17. **Randomise easing style and direction** on 2 to 5 frame tweens for "unstable energy", with a small compounding
    growth so the noise escalates.
18. **Give the world an aftermath** that outlives the VFX (clouds 7.5 s, weather 26 s) and guard it with a marker
    so overlapping casts do not stack or restore the wrong state.

### Flaws and anti-patterns seen here

- **No camera shake or FOV kick anywhere** for the largest effect in the group. If the caller does not add it, the
  detonation lacks a physical hit. A new build should add shake at the 0.75 s burst and at the 4.0 s collapse.
- **Post-effect lifetimes do not match their tweens.** The detonation bloom is scheduled for removal at 3 s but
  starts a 4 s fade at 2 s, so it is destroyed about a quarter of the way through the fade (Quint Out hides most of
  the pop). The highlight is removed at 2 s but its four pulses need 2.2 s, cutting the last fade. Derive the
  cleanup time from the tween chain.
- **Frame-limited loops.** `task.wait(0.0125)` and `task.wait(0.01)` cannot run faster than the frame rate, so the
  "0.75 s" orb growth takes about 1.0 s at 60 fps and longer at 30 fps, and lands after the 0.75 s beat it was meant
  to hit; the big shells are revealed while the model is still at ~75% scale. Drive scale from elapsed time on
  RenderStepped or tween a NumberValue.
- **Shrink target uses the template size, not the live size**, while the model is mid-scale: a visible size pop at
  the hand-off between the small core and the big shells.
- **320 continuous emitters for 8 pebbles** (40 per rock, rates up to 112 per second, for up to 7 s). This is the
  worst cost/readability ratio in the module; 4 to 6 emitters per rock would look the same at this size.
- **Recolour flattens authored gradients.** The flat ColorSequence replaces multi-stop ramps (white to blue to navy
  rings) unless the artist remembered the tag. Multiplying or hue-shifting the existing sequence would keep them.
- **A second recolour loop runs on the wrong model** (the explosion mesh model is cloned, but the tag pass is
  repeated on the pillar model), so tagged explosion meshes keep their template blue regardless of the colour
  argument.
- **End colour is not tweened by the mesh helper**: one explosion mesh has a white Start and an orange End colour,
  and the orange never appears.
- **A fresh RaycastParams per rock** inside the loop, although an identical one exists at module scope.
- **Weather is written to a replicated attribute from the client** with fixed waits; if the effect is interrupted
  the restore still runs on a timer, and a second cast inside 26 s skips its own storm silently.
- **Sounds: volume 10, no pitch variation, no sound at all for the charge or the forward blast** in this module.
- **Beams with 555 segments** (eight of them, 300+ studs long, width up to 606): far beyond what the curve needs;
  40 to 50 as used on the pillar is enough.
- **Leftovers shipped in the module**: blood emitters, puddle and drop meshes, an unused sky and blur, old
  tool attributes (`EasingStyle`, `Lifetime`, `Repeat`, curve blobs) that the current helper ignores. They make it
  hard to tell which values are live.
- Old-versus-new signs inside one module: models carrying only `Duration` + `Part_TweenParams` +
  `StartTransparency` are current; models that also carry `EasingStyle`, `Lifetime`, `Repeat`, `RotationX/Y/Z`,
  `Movement` or `_EasyMeshEmitData` were authored with an earlier plugin and converted. Only the first three
  attributes are read.

## Gaps

- **Caller not in the extract.** No extracted script references this module by name, so the order and spacing of the
  eight branches, the animation they sync to, and the objects passed in (`sphere`, `aura`, `ballModel`, the charge
  ball's own particles) are unknown. Any shake, FOV or hit-stop for this ability would live there.
- **Bloom template name.** The script reads a child called `Bloom` in the lighting folder; the dump lists that
  instance as `BloomEffect`. If the dump name is right, `ScreenFlash` and the nearby-listener half of the
  detonation (everything from the bloom onward: cage removal, sustain layer, blur, collapse) would error for players
  within 125 studs. Not verifiable without Studio; the timeline above describes the intended behaviour.
- **CollectionService tags** (`Color`, `DontColor`) are not in the instance dump, so which emitters keep their
  authored colour and which meshes take the ability colour cannot be listed.
- **Bloom template Size** is not in the dump (engine default 24 assumed).
- **Sound playback location.** The near-listener path plays template sounds that live under the module in
  ReplicatedStorage; whether those are audible there could not be confirmed offline. Sound lengths are unknown.
- The dispatcher's `GroundRocks` effect and the procedural bolt class were not read in full; only the arguments and
  properties this module sets are documented.
- Only about 150 of the 354 `Raise` emitters were read line by line; the role table is built from those plus
  whole-set statistics (emit counts, delays, rates, colours).
