# ParasiteFX

**What the player sees.** A large boss creature telegraphs each attack with a 0.65 s tint pulse and limb trails, then 1.6-1.8 s later a 30-65 stud grey wind/slash burst fires at its body in sync with the swing. Its grab variant pulls 7 purple streaks into one point along curved paths, bursts violet poison there, and 1.27 s later fires a 20-30 stud forward throw blast.

**Category.** Slash / slam-AoE with a grab sub-sequence (boss move set, six entry strings in one module).

**Size.** Script 240 lines. 556 instances: 308 ParticleEmitter instances (about 190 real, about 118 are zero-count data holders left by a beam-animation plugin), 18 mesh layers, 8 beams, 1 trail, 2 highlights. No sounds, no lights.

**Arguments.** `Fire({ string = <entry name>, model = <boss model>, customOffset = <CFrame?> })`. Everything is positioned from `model.PrimaryPart` (orbs) or a child of it named `RootPart` (burst models). Culled when the camera is more than 250 studs from the boss (default elsewhere is 300; the tighter value saves the 60-100 particle bursts for players who can actually read them).

All colours on the wind/slash emitters are neutral grey (#5f5f5f to #cecece). Several carry a `hakiColor=true` attribute, a hook for recolouring by another system; this script does not recolour anything.

---

## Timeline

`Fire` yields with `task.wait` in its body, so the dispatcher must call it in its own thread.

### Entry `TentacleSweep` (double sweep)

| t (s) | what fires | values |
|---|---|---|
| 0 | Highlight cloned onto boss, fully transparent | red fill and outline (1, 0.169, 0.169) |
| 0 - 0.2 | Highlight fades in | fill and outline transparency 1 -> 0.25, 0.2 s, default tween (Quad Out) |
| 0 | Every Trail named `RedTrail` in the boss enabled | stays on 3.8 s |
| 0.35 - 0.65 | Highlight fades out | -> 1 over 0.3 s |
| 0.85 | Highlight destroyed | |
| 1.767 | Sweep burst 1: `TentacleSweepModel` cloned, pivoted to boss root, 3 mesh layers + 15 emitters | meshes 0.42 / 0.8 / 0.9 s; particles 0.1 - 1.5 s |
| 3.033 | Sweep burst 2 (identical clone, +1.266 s) | same |
| 3.8 | RedTrail trails disabled | |
| 4.767 / 6.033 | Burst clones destroyed | 3 s after each spawn |

Visible length about 4.5 s; last cleanup at 6.03 s.

### Entry `Sweep` (single sweep)

| t (s) | what fires | values |
|---|---|---|
| 0 | `Highlight2` (white) cloned, fade 0.2 s in, hold to 0.35, 0.3 s out, destroyed 0.85 | targets are read from the red template, so it reaches 0.25, not its own authored 0.8 |
| 0 | Trails named `RightTrail` / `LeftTrail` enabled | 2.8 s |
| 1.6 | `SweepModel` burst: 2 mesh rings + 16 emitters | meshes 0.95 s Exponential Out |
| 2.8 | Trails off | |
| 4.6 | Clone destroyed | |

### Entry `GrabStart`
Red highlight pulse (same 0.2 / 0.35 / 0.3 / 0.85 timings) plus `RightTrail` / `LeftTrail` on for 2.8 s. Nothing else; it is the tell only.

### Entry `PoisonOrbs`

| t (s) | what fires | values |
|---|---|---|
| 0, 0.015, ... 0.09 | 7 trail orbs spawned one per 0.015 s | start = root * random offset X ±15, Y ±15, Z ±5 studs |
| +0 - +0.35 each | Orb flies a cubic bezier to `root * customOffset` | 0.35 s, default Quad Out |
| +0.5 each | Orb destroyed | 0.15 s after arrival so the 0.163 s trail finishes |

Total 0.59 s.

### Entry `GrabPoison`

| t (s) | what fires | values |
|---|---|---|
| 0 - 0.44 | The 7 orbs above converge | |
| 0.05 | `PoisonModel` burst at boss root (particles only, about 80 emitters) | 5 shockwave emitters carry EmitDelay 0.134, so the ring lands at t = 0.184 |
| 1.266 | `ThrowModel` burst: 5 mesh layers + about 75 emitters | meshes 0.15 - 1.3 s |
| 4.05 / 5.27 | Clones destroyed (4 s each) | |

Note the poison burst fires at 0.05 s while the orbs need 0.35-0.44 s to arrive: the burst reads as the cause of the streaks being sucked in, not as their result.

### Entry `ZombieTentacleExtend`

| t (s) | what fires | values |
|---|---|---|
| 0 | `ExtendModel` at `PrimaryPart` CFrame: 9 mesh layers + 12 emitters | meshes 0.1 - 1.1 s |
| 0 - 0.15 | Two streak emitters run as a stream (EmitDuration 0.15) | Rate 7.25/s, so about 1 extra particle each after the burst of 2 |
| 0.2 | Second `Wave` ring (EmitDelay 0.2) | |
| 4 | Clone destroyed | |

---

## Camera, screen and lighting

None of shake, FOV, blur, colour correction or point lights. The only screen-level cue is the **Highlight tell**:

| property | value | why |
|---|---|---|
| Colour | red (1, 0.169, 0.169) for the heavy sweep and the grab; white for the light sweep | colour codes the threat level before any geometry moves |
| Fill / outline target | 0.25 / 0.25 | strong enough to read through the boss's own textures, still shows the model |
| In / hold / out | 0.2 s / 0.15 s / 0.3 s, destroyed at 0.85 s | fast attack, slower release: reads as a flash, not a state change |
| Lead time before the hit | 1.6 s (Sweep), 1.767 s (TentacleSweep) | boss wind-up; the pulse is over 1 s before impact, so it marks "an attack has started", and the limb trails carry the rest of the anticipation |

Because the boss is 30+ studs tall, a highlight on the whole model is a cheaper and more readable tell than a camera effect that only nearby players would get.

---

## Mesh VFX

All layers use the two-part Start -> End convention (tween Size + CFrame, fade to transparency 1 over `Duration`). Offsets below are relative to the model's root part (X right, Y up, Z along the root's look axis as authored).

### TentacleSweepModel (fired twice)

| layer | mesh / texture | material, colour | Start size -> End size | motion | dur, easing | transp. | why |
|---|---|---|---|---|---|---|---|
| Wind (decal dome) | SpecialMesh 7722530552 + decal 108886089477305, decal colour #9b9b9b | part invisible, decal carries the look | 14.9 x 0.005 x 14.9 (flat disc, mesh scale Y 0.016) -> 45 x 46.5 x 45 (mesh scale 35, 139.6, 35) | 4.8 studs above root, sinks 3.4 studs while yawing 175 deg | 0.9 s, part Cubic Out, mesh Sine Out | 0.1 -> 1 | a paper-thin disc that inflates into a 45 stud dome: the swept volume. Y grows 9000x so the first frames are a flat ring and the height arrives late |
| Wind (neon swirl) | MeshPart 4681227436 | Neon #f8f8f8, double sided | 18.5 x 16.7 x 18.5 -> 50.1 x 14.9 x 50.1 | yaw 42 -> -94 deg (136 deg of spin), drifts 3 studs sideways | 0.8 s Quint Out | 0.85 -> 1 | starts at 85% transparent: a faint outer air shell that sells scale without covering the slash sprites |
| Glass | MeshPart 5638740836 | Neon #9d9d9d, Reflectance 1 | 0.002 x 0.002 x 11.2 (a needle) -> 65.9 x 63.4 x 6.8 (a flat pane) | starts 7.5 studs above root, drops 5.5, rolls about 180 deg | 0.42 s Cubic Out | 0.9 -> 1 | the fastest and largest layer: a 66 stud glint that is gone in under half a second, acting as the impact frame of the sweep |

### SweepModel

| layer | mesh | material | Start -> End | motion | dur, easing | transp. | why |
|---|---|---|---|---|---|---|---|
| Wind1 / Wind2 (mirrored pair) | MeshPart 7430299023 | Neon #a2a2a2, double sided | 16.0 x 3.3 x 16.0 -> 29.0 x 6.2 x 29.0 | one 3.9 studs left, one 3.9 right of root, 2.2 up; each spins about 130 deg on its axis and tilts 15 deg | 0.95 s Exponential Out | 0.9 -> 1 | one ring per arm. Exponential Out puts nearly all of the 1.8x growth in the first 0.15 s, then the ring just hangs and fades |

### ThrowModel (root part faces the throw; negative Z is forward)

| layer | mesh / texture | Start -> End size | motion | dur, easing | transp. | why |
|---|---|---|---|---|---|---|
| Blitz | SpecialMesh 15992361409 + decal 15900785401 (#fafafa), Neon | 26.0 x 27.3 x 26.0 -> 22.3 x 49.8 x 22.3 (mesh Y scale 0.67 -> 1.23) | 3 studs ahead -> 22.5 studs ahead, flips 180 deg | 1.124 s Cubic Out | decal 0.99 -> 1 | a tube that stretches 1.8x along the throw while travelling 19.5 studs: the path of the thrown body. At 0.99 start it is almost subliminal; it only adds motion |
| Impact | SpecialMesh 8501563708 + decal 8133065785 (HDR x1.57) | 14.7 x 7.7 x 7.7 -> 18.5 x 17.2 x 17.2 | 9 studs behind the pivot -> 7 ahead (16.6 studs of travel) | 0.15 s Cubic Out | decal 0.8 -> 1 | 0.15 s is the impact frame: a cone that punches through the release point |
| Wind (decal) | SpecialMesh 70748882767267 + decal 86131384216074 (HDR x10) | 12.7 x 8.6 x 17.2 -> 35.8 x 8.6 x 17.2 | 2.5 behind -> 26 studs ahead | 0.9 s Cubic Out | decal 0.9 -> 1 | X only grows 2.8x: a wind sleeve lengthening down the lane |
| Wind (neon) | MeshPart 110109841010559, Neon | 0.8 x 32.2 x 0.8 (a rod) -> 28.2 x 1.4 x 28.6 (a disc) | 19 studs ahead -> 8 behind (moves backwards) | 1.3 s Quint Out | 0.8 -> 1 | rod-to-disc inversion travelling against the throw gives a recoil ring at the thrower |
| Wind1 | MeshPart 4681227436, Neon #f8f8f8 | 13.8 x 43.5 x 13.8 -> 43.4 x 12.6 x 43.4 | 12 ahead -> 12 behind | 0.6 s Cubic Out | 0.55 -> 1 | same inversion, shorter and more opaque: the main back-blast |

Two layers move forward and two move backward. That opposition is what makes the throw read as a release with recoil rather than a one-way puff.

### ExtendModel (tentacle punch; negative Z forward, 9 layers)

| layer | mesh / texture | Start -> End size | travel | dur, easing | transp. |
|---|---|---|---|---|---|
| Impact | 8501563708 + decal 17736066486 (HDR x3.9) | mesh scale (0.30, 0.08, 0.08) -> (0.17, 0.42, 0.42) | 2 studs | 0.1 s | decal 0 -> 1 |
| Shockwave | MeshPart 14656986640, Neon white | 10.9 x 0.43 x 0.43 -> 2.8 x 10.1 x 10.1 | 9.7 studs forward, 1.75 down | 0.15 s Cubic Out | 0.6 -> 1 |
| RingMesh | MeshPart 7472640445, Neon | 0.7 x 2.6 x 0.7 -> 17.7 x 0.35 x 17.7 | 6 studs forward | 0.2 s Cubic Out | 0.8 -> 1 |
| Model (cone) | 8501563708 + decal 9622368924 | 8.9 x 1.7 x 1.7 -> 4.2 x 5.2 x 5.2 | 7.1 studs forward, pitches 31 deg | 0.23 s Sine Out | 0.15 -> 1 |
| Model (swirl) | MeshPart 4681227436, Neon #f5f5f5 | 1.9 x 4.1 x 1.8 -> 14.9 x 5.7 x 14.4 | in place, pitches 57 deg | 0.34 s Sine Out | 0.8 -> 1 |
| yo4 | 79805169658691 + decal 72971395373637 (HDR x27) | 4.4 x 0.96 x 0.96 -> 1.9 x 6.1 x 6.1 | 1.8 studs | 0.4 s Quint Out | 0.8 -> 1 |
| Wave | 15093843406 + decal 140362134524123 (#7d7d7d) | mesh scale 0.455 -> (13.7, 4.5, 4.5) | 3.9 studs back toward the body | 0.5 s Cubic Out | decal 0.4 -> 1 |
| Swirls | 71508918655028 + decal 89931356173315 (HDR x2.35) | mesh scale (0.5, 1.5, 0.5) -> (2.0, 1.25, 2.0) | 8.7 studs forward, rolls about 80 deg | 0.5 s Cubic Out | decal 0 -> 1 |
| Wind4 | 70748882767267 + decal 86131384216074 | 7.2 x 2.4 x 4.9 -> 18.3 x 8.0 x 16.1 | 12.8 studs forward | 1.1 s Cubic Out | decal 0.7 -> 1 |

The durations form a ladder: 0.1, 0.15, 0.2, 0.23, 0.34, 0.4, 0.5, 0.5, 1.1 s. The three shortest are the hit (long-thin shapes that flip to short-wide: length collapses to 26-56% while the cross-section grows 5-24x, which is squash on impact). The middle ones are the expanding rings. The 1.1 s sleeve is the lingering air. No two layers end on the same frame, so the effect decays smoothly instead of popping off.

`PoisonModel` has no mesh layers; it is particles only.

---

## Particle stack

Emit counts are the authored `EmitCount`; everything is a one-shot burst unless noted. "Perp" = VelocityPerpendicular (flat disc facing along travel), "Par" = VelocityParallel (streak along travel).

### Sweep bursts (TentacleSweepModel 15 emitters, SweepModel 16 emitters)

| role | texture (flipbook) | count | lifetime (s) | speed / drag | size curve (studs) | transparency | LE / Brightness / Z | notes and why |
|---|---|---|---|---|---|---|---|---|
| Slash flipbook (core) | 17062568784 (4x4), 83117634761921, 111372328934818 (4x4), 17069522501 (4x4) | 1-3 | 0.066 - 0.124 | 0.001 - 0.5 | constant 24-26 (boss) / 0 -> 11-14 (light sweep) | 0 for 70% then out | Br 4-5, Z +0.005 to +0.1 | one-shot flipbook played across a 0.1 s life is the swing itself. RotSpeed -555 to 1255 deg/s adds a quarter-turn of smear |
| Flat spin disc | 14973797453 (2x2) | 2 | 0.088 - 0.158 | 36, drag 15.8 | 0 -> 33 | 0.25 -> 1 | LE 1, Br 5 | RotSpeed -3500 to -4500 deg/s: about one full turn in its life, a rotational blur |
| Fast wind arcs | 74932696372681 | 2 + 2 | 0.1 - 0.15 | 9, drag 4.5 | 0 -> 52 and 0 -> 66 | 0 by 6%, out from 29% | one copy LE 1 Br 2, one copy LE 0 Br 0 | the same emitter duplicated additive and non-additive: the additive copy glows on dark ground, the plain copy keeps a silhouette on bright ground |
| Lingering wind sheets | 82976800193138, 104218984555791, 15811890822, 103734654072840 | 2-5 | 0.2 - 0.97 | 0 - 18, drag 0-5 | 0 or 19 -> 35-70 | peak opacity 0.4-1.0 near 5-10%, long tail | LE 1, Br 0.1-0.3, colour #232323-#bababa | low brightness and dark tint under LE 1 gives thin smoke-like air that outlives the slash by 0.5-0.9 s |
| Centre swirls (attachment `C`) | 110685543677898, 113702537309163, 16398621184, 129954277972139 | 2-3 | 0.25 - 1.0 | about 0, LockedToPart | 0 -> 40-52 (boss) / 0 -> 15-20 (light) | peak opacity 0.35-0.65 at 10% | LE 0.5-1, Br 0-2, Z +0.001/+0.002 | locked, near-zero speed, slow RotSpeed 22-45 deg/s: a vortex pinned to the swing centre. The tiny Z offsets only fix draw order between coplanar sheets |
| Shock rings (light sweep) | 134331135780741, 134323380005873 | 1-2 | 0.15 - 0.56 | 0.18 | 0 -> 19-26 | peak opacity 0.3-0.43 | Z +0.2 | |
| Flash tops (light sweep) | 17202494311 (4x4), 16216750064 | 1-3 | 0.01 - 0.15 | about 0 | 6 -> 15, 0 -> 23, 0 -> 44 | mostly opaque, one at 0.68-0.73 | Br 2.5-5, Z -0.02 to +0.01 | 10-150 ms white sheets: the hit flash built from particles instead of a light |

Typical burst: 15-16 emitters, 35-40 particles total, sizes 15-70 studs. Very few, very large sprites is the right budget for a boss-scale slash.

### PoisonModel (about 80 emitters, violet #792bff / #4e13ff / #7323ff family)

| role | texture (flipbook) | count | lifetime | speed / drag / accel | size | LE / Br / Z | why |
|---|---|---|---|---|---|---|---|
| Core flash | 12374646972 | 1 | 0.056 - 0.11 | 0 | 0 -> 20.9 at 16% -> 0 at 41% | LE -5, Br 25, Z 2 | negative LightEmission with high Brightness makes a saturated dark-edged pop that survives bright skies, unlike an additive white flash |
| Glow | 1075864321 | 1 + 1 | 0.113 and 0.339 | 0, locked | 0 -> 12.5 | LE 1, Br 15 and Br 5 | two glows, one a third the length of the other: sharp peak plus soft falloff |
| Shock rings | 13280251453, 15694384576, 105620597187485, 9841260857, 15056677063 | 1 each (3 for the last) | 0.5 - 1.3 | 0 | 0 -> 14 / 16 / 19 / 26 / 24 | LE 0.45-1, Br 2-5, EmitDelay 0.134 | five different ring textures at five sizes, delayed 0.134 s so the ring follows the flash |
| Colour-change rings | same four textures | 1 each | 0.21 - 0.48 | 0 | 0 -> 13-24 | same | undelayed twin set at a different height (+0.5 studs): the immediate ring |
| Converging energy | 14261754295 (8x8) | 9 | 0.27 - 0.79 | 19-58, drag 7.4, shape Inward | 0 -> 4 | Br 25, colour violet -> black | particles that move inward match the orb streaks arriving |
| Violet steam | 136176930424941 (4x4) | 6 + 6 | 0.32 - 1.07 | 10-50, drag 4.2, Par | 0 -> 8.3 | one copy Br 0.05, one LE 0.7 | additive plus plain pair again |
| Grey smoke (residue) | 99600387348429, 133639430328137, 82804901664521, 140112533856157 | 3-4 each, 9 emitters | 0.34 - 1.8 (smoke), 2.6 - 9.1 (billowing) | 5-73, drag 4-8, gravity -1.5 to -20.5 | 0 -> 7-18 | colour #9f9d9b, LE -0.113, LightInfluence 0.1, Br 1.98 | neutral, slightly subtractive smoke is the only non-violet layer, so the purple reads as energy sitting in ordinary dust. Different gravity per emitter (-1.5, -5.6, -7.3, -14.6, -20.5) stops the puffs falling as one sheet |
| Droplets / sparks | 91766540973417, 12473103355, 122738812313761, 126265669533624 (2x2) | 6-17 | 0.2 - 1.6 | 7-115, drag 3-7, gravity +30 to -72 | 0.4 - 1.3 | LE -1, Br 10-15, Z 0.23-5.2 | small high-brightness dots with upward acceleration (+30) float as spores; the ones with -44 to -72 fall as liquid |
| Ink / splat sprites | 126463197571813 (4x4), 13190040322 (8x8), 98086205667576 (4x4), 18226847779 (8x8) | 1-12 | 0.07 - 2.25 | 1-54, drag 4.7-14 | 0 -> 4-12 | Br 0.1-30, colour #ab14ff -> #1b063c | colour darkening over life (bright violet to near-black) makes the liquid look like it is cooling/soaking in |
| Blood (separate part 7 studs up) | 14712560199 (4x4), 14703705841 (4x4), 11891936366 | 2-16, 5 emitters | 0.2 - 0.9 | 0-64, gravity -14.7 to -27 | 0 -> 6-9 | colour #5a0000, LE -0.5, Br 1.5, Z 1-2 | dark red, subtractive, placed at the victim's height: the grab wound, kept visually separate from the violet |
| Streak slashes | 107606733777686, 119637388841475, 14005903992 (4x4), 97311090156669 | 1-4 | 0.07 - 0.3 | 0 - 54, Par, Squash up to 3 | 0 -> 11-29 -> 0 | Br 0-15 | Squash 0 -> 3 on a VelocityParallel sprite stretches it up to 4x along travel in 0.13 s: a needle flash |

Nine emitters in this model have fractional `EmitCount` (0.667, 1.333, 2.178), the residue of scaling an effect in an editor. `Emit` takes an integer, so 0.667 very likely emits nothing `(inferred)`; treat those layers as dead.

### ThrowModel (about 75 real emitters, all neutral grey/white)

| role | textures | count | lifetime | speed / drag | size | LE / Br | why |
|---|---|---|---|---|---|---|---|
| Ground shock rings (attachment pitched -90 deg, i.e. lying flat) | 86370624313770, 89987616093488 (4x4), 128859179370323, 91485173614603, 76897475584765, 72005348531038, 93600836393704, 106324357388744 (4x4), 94194803146901 | 1-4 each, 11 emitters | 0.35 - 1.3 | 0 (two at 10-80, drag 6) | 0 -> 9 / 12 / 15 / 16 / 19 / 26 / 29 / 34 | LE 1, Br 0.45-5; start transparency 0.89-0.97 | eleven rings that never get more than 4-11% opaque each. Stacked they sum to one soft ring with internal variation instead of one hard texture |
| Impact streaks | 122933990848465, 96512240009803, 97905058601812 | 1 each | 0.05 / 0.2 / 1.0 | 0, Par, Squash to 2.9 | 0 -> 20-24 -> 0 | Br 5 white, Br 0 black, Br 0.21 grey | white 0.05 s, black 0.2 s, grey 1.0 s: a three-step value ladder (flash, shadow, residue) from one shape |
| Throw cone (attachment yawed 180 deg) | 95143770508905, 123866188007888, 81946696697181 (4x4), 120721445045887, 105372547148688, 85235671465127, 104922764134050 (4x4), 110354358700963 | 2-11 each, 13 emitters | 0.19 - 1.6 | 0.2 - 60, drag 2.3-3.1, spread 35 | 0 -> 11-25 | mostly LE 0, colour #999999 | "fast" and "slow" copies of the same texture (life 0.19-0.29 vs 0.72-1.08, size 17 vs 25) give a sharp leading edge and a trailing ghost |
| White impact pops | 110121077668891, 117030977127874, 12911962998 | 1-2 | 0.087 - 0.095 | about 0 | spiky curve 0 -> 9 -> 3 -> 19-20 -> 2, or 0 -> 33 | Br 25 and Br 6 | under 0.1 s, Br 25: the impact frame |
| Forward wind tunnel | 14269343655, 15602659755, 15021706755, 15073760333 | 3-5 | 0.2 - 1.66 | 30-160, drag 4-8, Disc shape, locked | 0 -> 20-24 (rings), 0 -> 6.5 (streaks) | LE 0.2-1, Br 0.5-3 | rings emitted from a disc at 40-160 studs/s with drag 8 shoot out then stall: an air cannon |
| Needle flashes | 15619928378 (4x4), 15008391648, 135767287933837 | 1-3 | 0.038 - 0.165 | 52-384, Par, Squash -3 to +1.8 | 0 -> 15-17 -> 0 | LE 0.3-1, Br 2-3 | speed lines, one to three frames long |
| Lens flares | 15860138158, 15883550458 | 6 and 3 | 0.1 - 0.3 | 0-10, locked | 0 -> 19 -> 0 | LE 1, Br 15, Z about 1 | radial glints at the release point, 2.8 studs ahead |
| Ground dust and rocks (attachment 3.7 studs down, 3.6 ahead, pitched 5 deg) | smoke 74240793633603, 93980367457133 (4x4), 76719524962789; rocks 103410386927214 (2x2) | 12, 11; rocks 20 | smoke 0.9 - 3.2; rocks 0.8 - 1.6 | smoke 9-189, drag 2-6.5; rocks 27-354, drag 8.5, gravity -144 | smoke 5 -> 7.5 and 8.6 -> 12.9; rocks 0.36 -> 0 | LightInfluence 0.75-0.9, Br 0.7-3 | the only lit (LightInfluence near 1) layers: debris takes the map's lighting so it belongs to the ground, while the energy layers ignore lighting. Rock gravity -144 with TimeScale 0.5 gives heavy, short arcs |

### ExtendModel (12 emitters)

| role | textures | count | lifetime | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| Black speed lines | 18465146997, 18116056206 | 2, then stream for 0.15 s | 0.057 - 0.085 | 241, drag 9-14, spread 2, Par, Squash to 4.3 | 5.9 -> 2.2 | colour black, Br 5, Z 2. Black lines over the white meshes are the value contrast that makes the punch read |
| Hit rings (2.9 studs ahead) | 115342853537654, 110269508727133 (4x4), 115609424139449, 125446463783524, 100084549022864, 129194290613004, 132802214729058, 72398861428273 | 1-2 each | 0.34 - 3.0 | 0 - 16, drag 5-6 | 1-4 -> 14-20; one shrinks 10 -> 3.7 | two rings are pure black (Br 0), five are white/grey. One ring shrinking while the rest grow gives an implosion accent |
| Travelling waves | 101697937379717 | 1, and 1 at EmitDelay 0.2 | 1.0 | 51.5 and 69.5, drag 8, locked | 0 -> 13 and 0 -> 10 | the delayed, faster, smaller copy chases the first: an echo for 2 particles |

---

## Beams and trails

**Orb trail** (the only script-driven one): a 0.99 stud invisible cube with two attachments 2.3 studs above and below centre (4.6 stud ribbon). Trail tex 78101871006451, FaceCamera, Lifetime 0.163 s, Brightness 0.5, colour #5b1faf at the head to #c5aaff at the tail, transparency 0 throughout, WidthScale 0 -> 0.19 (4%) -> 0.61 (21%) -> 0.29 (38%) -> 0.17 (52%) -> 0. The width curve, not transparency, shapes the streak: a teardrop that peaks 21% behind the head at 2.8 studs wide. At 0.35 s for a 15-20 stud path the orb moves about 50 studs/s, so a 0.163 s lifetime leaves an 8 stud tail.

**Limb trails**: `RedTrail`, `RightTrail`, `LeftTrail` live inside the boss model, not in this module. The script only toggles `Enabled` for 3.8 s or 2.8 s (the whole swing including recovery).

**ThrowModel beams**: 8 Beam instances (curve 5 / -2, 25 segments, width 0 -> 10, tex 105056145295155, 85647077653207, 130675085265285). All have Color black with LightEmission 1, which renders as nothing, and 6 of 8 are disabled. They are driven by an external beam-animation plugin format (folders of zero-count "emitters" holding curves) that neither this script nor the shared emit helper plays. Dead content.

## Sound

None in this module. The boss's swing and hit sounds must come from the animation or another effect call.

## Scripting technique

**1. One module, many entry strings.** A single `Fire` branches on a name. Each branch is the same three moves: tell (highlight + trails), wait for the animation's contact frame, then clone a prebuilt burst model, pivot it to the boss root, fire meshes and particles, schedule destruction. Waits are hard-coded to the animation (1.6, 1.767, +1.266, 1.216 s).

**2. Burst model pattern.** Each burst is a Model whose PrimaryPart is an invisible `Root` part placed where the character root would be. `PivotTo(rootCFrame)` therefore drops every mesh and attachment into the authored relative pose in one call. Lifetime is fixed (3-4 s), sized to the longest particle rather than computed.

**3. Bezier convergence streaks.** A NumberValue is tweened 0 -> 1; on each change the part is placed on a cubic bezier and aimed at the point slightly further along (t + 0.001) so the trail ribbon stays perpendicular to travel. Control points sit at 25% and 75% of the straight line and are pushed sideways by ±3 and ±6 studs (same sign), which bows every path into a one-sided arc. Seven orbs, one per 0.015 s.

**4. World-locked.** Nothing follows the boss after spawn. Acceptable because the boss is rooted during these moves.

Fresh generic version of the convergence streak, driven per frame instead of through a value object:

```lua
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")

local function cubicBezier(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local u = 1 - t
	return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3
end

local function easeOutQuad(t: number): number
	return 1 - (1 - t) * (1 - t)
end

-- Sends `count` trail parts from random points around `origin` into `target`.
local function convergeStreaks(streakTemplate: BasePart, origin: CFrame, target: Vector3, count: number)
	local rng = Random.new()
	for index = 1, count do
		task.delay((index - 1) * 0.015, function()
			local start = (origin * CFrame.new(
				rng:NextNumber(-15, 15), rng:NextNumber(-15, 15), rng:NextNumber(-5, 5))).Position
			local side = origin.RightVector * (if rng:NextInteger(0, 1) == 0 then -3 else 3)
			local control1 = start:Lerp(target, 0.25) + side
			local control2 = start:Lerp(target, 0.75) + side * 2

			local streak = streakTemplate:Clone()
			streak.Anchored = true
			streak.CFrame = CFrame.new(start)
			streak.Parent = workspace

			local travelTime, elapsed = 0.35, 0
			local connection
			connection = RunService.Heartbeat:Connect(function(dt)
				elapsed = math.min(elapsed + dt, travelTime)
				local t = easeOutQuad(elapsed / travelTime)
				local here = cubicBezier(start, control1, control2, target, t)
				local ahead = cubicBezier(start, control1, control2, target, math.min(t + 0.01, 1))
				if (ahead - here).Magnitude > 1e-3 then
					streak.CFrame = CFrame.lookAt(here, ahead)
				end
				if elapsed >= travelTime then
					connection:Disconnect()
				end
			end)
			Debris:AddItem(streak, travelTime + 0.15) -- let the trail finish
		end)
	end
end
```

Fresh generic version of the telegraph pulse:

```lua
local TweenService = game:GetService("TweenService")

local function telegraphPulse(model: Model, template: Highlight)
	local pulse = template:Clone()
	local fill, outline = template.FillTransparency, template.OutlineTransparency
	pulse.FillTransparency, pulse.OutlineTransparency = 1, 1
	pulse.Parent = model

	TweenService:Create(pulse, TweenInfo.new(0.2), {
		FillTransparency = fill, OutlineTransparency = outline,
	}):Play()
	task.delay(0.35, function()
		local fade = TweenService:Create(pulse, TweenInfo.new(0.3), {
			FillTransparency = 1, OutlineTransparency = 1,
		})
		fade.Completed:Once(function() pulse:Destroy() end)
		fade:Play()
	end)
end
```

## Why it works / what to steal

1. **Tell, gap, hit.** 0.65 s highlight pulse, then 1 s of nothing but limb trails, then the burst. The tell marks the start; it does not count down. Colour the tell by threat (red heavy, white light).
2. **Scale the sprite, not the count.** Boss-scale bursts are 35-40 particles at 15-70 studs, not hundreds of small ones. Each slash layer emits 1-5.
3. **Duration ladder for meshes.** Give every mesh layer a different duration (0.1, 0.15, 0.2, 0.23, 0.34, 0.4, 0.5, 1.1 s). Shortest = impact frame, longest = lingering air.
4. **Shape inversion.** Start long-thin, end short-wide (or rod -> disc). Length collapses to 26-56% while cross-section grows 5-24x in 0.1-0.4 s. This is squash and stretch for meshes.
5. **Opposed motion.** In a directional blast send at least one layer backwards (0.6 s, 24 studs) against the forward layers for recoil.
6. **Start transparency sets the layer's job.** 0-0.15 = the hit shape, 0.4-0.6 = body, 0.8-0.99 = atmosphere. Most wind meshes here start at 0.8-0.9.
7. **Additive + plain twins.** Duplicate a key emitter with LightEmission 1 and with LightEmission 0 / Brightness 0 so it reads on both dark and bright backgrounds.
8. **Value ladder on one shape.** White 0.05 s, black 0.2 s, grey 1.0 s of the same streak sprite gives flash, shadow, residue.
9. **Stack many faint rings.** 9-11 ring emitters at 4-11% peak opacity each, different textures and sizes (9 to 34 studs), beat one opaque ring.
10. **Only debris takes scene lighting.** Energy/wind: LightInfluence 0. Dust and rocks: LightInfluence 0.75-0.9, with heavy gravity (-144) on rocks.
11. **Effect before cause.** Fire the poison burst at 0.05 s while the inward streaks are still travelling (0.35-0.44 s), and add inward-moving particles, so the burst appears to pull them in.
12. **Trail shape via WidthScale.** Keep trail transparency at 0 and sculpt a teardrop with the width curve; lifetime 0.16 s at about 50 studs/s gives an 8 stud tail.
13. **Neutral grey palette for physical force**, saturated hue (violet) reserved for the one "magic" beat, dark red for the wound. Three palettes, never mixed in one layer.

## Flaws / anti-patterns

- The highlight block is copy-pasted three times; the white variant reads its target values from the red template, so its authored 0.8 transparency is never used.
- Fixed waits (1.767, 1.266, 1.216, 1.6 s) with no speed argument and no check that the boss still exists or is still attacking: if the boss dies or is staggered during the wait, the burst still fires, or the script errors on a missing PrimaryPart.
- `model.PrimaryPart.RootPart` for bursts but `model.PrimaryPart` for orbs and the extend burst: two different anchors in one module.
- `ExtendModel` has no PrimaryPart, so it is pivoted by its bounding pivot rather than an authored root.
- Bezier side offsets are added on the world X axis, not the boss's right vector, so the arcs change shape with boss facing.
- The orb mover waits one frame inside a Changed handler, so it is always a frame late, and it creates a value object and a connection per orb. A per-frame loop is simpler.
- Bursts are world-locked for 3-4 s; fine for a rooted boss, wrong for anything that moves.
- About 118 zero-count placeholder emitters and 8 invisible beams ship inside ThrowModel and are cloned on every throw (roughly 21% of the module's instances for no visual).
- Fractional emit counts (0.667, 1.333) left by editor scaling silently drop layers.
- No sound, shake or light: the module depends on other calls for all non-visual feedback, so it cannot be reused alone.
- Culling is checked once at t = 0; a player who walks into range during the 1.6 s wait gets no burst.

## Gaps

- The boss model itself (its `RedTrail` / `RightTrail` / `LeftTrail` trails and the `RootPart` child) is not in the extract, so trail look and the exact burst anchor are unknown.
- `ExtendModel`'s stored pivot is not in the dump; offsets for that model are given relative to its `Root` part and assume the pivot sits there.
- Whether the root's authored 180 deg yaw in the sweep/poison models means the bursts sit in front of or behind the anchor depends on the anchor part's own orientation, which is not in the extract. Offsets are given as authored.
- Integer conversion of fractional `EmitCount` values is inferred, not verified.
