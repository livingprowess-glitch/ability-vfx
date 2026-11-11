# vfx (lowercase, study_2): particle-first breakdown

Source: `_study/study_2.json` (185 instances: 57 ParticleEmitter, 4 Beam, 38 MeshPart + 6 Part/SpecialMesh mesh layers in 22 Models, 4 Decal, 2 SurfaceAppearance, 1 Highlight, 1 LocalScript). Paths drop the `Workspace.study.` prefix.
Palette: white/grey wind with an orange hit core and a red/black kill layer.

Reading notes:
- `Size_Start/End/Envelope`, `Squash_*`, `Transparency_Start/End`, `TimeScale_*` attributes are the emit plugin's curve generators, which is why many curves have 11, 12, 19 or 20 keys. The few 2 to 5 key curves are hand-keyed.
- `EmitCount` is the burst. `EmitDuration > 0` keeps the emitter on at `Rate` for that long. `EmitDelay` delays the burst.
- Flipbook `OneShot` plays all 16 cells once over the particle's life. Effective fps = 16 / (Lifetime / TimeScale). All flipbook emitters here have TimeScale 1.
- Positions are relative to the root pivot. The hit centre is x -157.566, z -232.945. Impact and floor content sit at y -3, the floor anchor at y -6, the KILL burst at y 0 (3 studs higher, torso height).
- Defaults shared by all 57 emitters (left out of the tables): Shape Box/Volume/Outward, ShapePartial 1, FlipbookStartRandom false, WindAffectsDrag false, Enabled false (emit-only). Only the SpinModel pair (#33, #34) uses LockedToPart true and VelocityInheritance 1.

---

## 1. Structure and timeline

### 1.1 Hierarchy

| Beat | Root | Pos (y) | Children | Emitters | Mesh layers / beams |
|---|---|---|---|---|---|
| Charge | `vfx.charge` | -0.737 | MeshPartMesh only | 0 | 1 band-wall ring model, rate 6 for 0.8 s |
| Impact (hit) | `vfx.impact` | -3 | `Line` (2), `Windy` (3 + `Windy2` 8), `floor` (`smoke` empty, `misc` 3, + 5 winds/gradient), `impact` (3), `Meshes` (8 models), `BeamWind` (4 beams) | 24 | 8 mesh models, 4 beams |
| Floor (ground wind) | `vfx.floor` | -6 (children -3) | `wind` (9), `Particles.SpinModel.Part` (2), `wind2` (7, delay 0.8), `mesh` (4 models), `mesh2` (4 models, delay 0.8) | 18 | 8 mesh models |
| Kill | `vfx.KILL` | -3 | `Impact` (11, at y 0), `Mesh` (3 models), `copy of other floors cause im lazy asf` (4, at y -6) | 15 | 3 mesh models |
| Highlight | `vfx.highlight` (LocalScript) | - | `Red` Highlight | 0 | - |

Totals per beat (bursts + rate x duration): impact ~41 particles, floor ~112, kill ~51. The KILL "copy..." folder reuses four impact-floor emitters unchanged (#53 equals `floor.wind.Shockwave` #24; #54 to #56 equal `impact.floor.winds` #14 to #16).

### 1.2 The LocalScript (`vfx.highlight`)

```lua
local character = game.Workspace.MonsterFinisher.MistedGary
local highlight = character.Parent.vfx.highlight.Red:Clone()
highlight.Parent = character
shared.vfx.emit(highlight)
task.delay(1.8, function() highlight:Destroy() end)
```

It is a test harness for the kill beat: it clones `highlight.Red` onto a dummy (`MonsterFinisher.MistedGary`), hands it to the same `shared.vfx.emit` runtime that plays the emitters and mesh models, and destroys it after 1.8 s. The Highlight itself: FillColor `#320000` (very dark red), FillTransparency 1, OutlineTransparency 1, OutlineColor white, DepthMode Occluded. With both transparencies at 1 and no attributes, the visible fade is whatever `shared.vfx.emit` does for a Highlight by default (not in the dump). The useful numbers: a near-black red fill, no outline, and 1.8 s, which covers the floor beat (0.8 s sustain + about 1 s linger).

### 1.3 Timeline (each beat relative to its own trigger)

Beat order is inferred (charge, hit, ground, kill). Only intra-beat timing is in the data.

| t (s) | Charge | Impact | Floor | Kill |
|---|---|---|---|---|
| 0.00 | ring 3 to 12 studs falls 5.5 studs, 0.3 s; repeats at rate 6 | white line + black shadow line (0.10/0.14 s); 3 impact frames 0.1 s; white spike mesh 0.1 s; orange spike 0.2 s; torn fan 0.1 s | shock swirl mesh 0.2 s; ring meshes start at rate 7; ground particles start | 15 impact frames (5 tex x 3) 0.1 s; blood, black smoke, dark specks; circle mesh 0.3 s; 4 ribbon winds |
| 0.10 | | flash over; halos (T 0.9) and gradients expanding | | flash over |
| 0.20 | | orange spike collapsed to a line | rings at 0.15 s each, ~6 total | |
| 0.30 to 0.65 | | hemisphere wind meshes (0.65 s), 4-beam pinwheel (0.6 s) | winds, swirl meshes (0.25 to 0.67 s) on repeat | circle gone (0.3 s) |
| 0.80 | charge ends | | sustain ends; **release pulse**: wind2 + mesh2 fire once, all longer | ribbons 0.8 to 1.5 s |
| 1.0 to 2.7 | | gradients/halos linger to 1.5 to 2 s | release particles linger to 2.7 s | specks/smoke to 1.7 s; highlight destroyed at 1.8 s |

---

## 2. Particle roles

### 2.1 Role map

| Role | Emitters (#) | What it does |
|---|---|---|
| Hit line | 0, 1 | one stretched streak per hit, white over a black twin |
| Hit flash frames | 21-23, 42-46 | 0.1 s overbright LE 0 burst sprites, 8 or 20 studs, random rotation |
| Ground haze halos | 2-4 | 2 to 12 stud flat rings/discs at 10% opacity, 1 to 2 s |
| Wind swirl flipbooks (black + white twins) | 5, 6, 14, 15, 26, 27, 36, 37, 54, 55 | same 4x4 brush sheet as LE 0 Br 0 (black) and LE 1 Br 1 (white), 8% opacity |
| Smoke-ring flipbook (lit) | 7, 16, 28, 38, 56 | the one LightInfluence 1 layer, Z 1 |
| Wind arcs (slow) | 8, 17, 29 | twin-arc ring, LE 1, LI 0.55, TimeScale 0.6, spins -284 deg/s |
| Shockwave sprite | 9, 24, 53 | hand-keyed hold-then-drop ring, LE 1 Br 0.3, Z 1 |
| Glow gradients | 10-13, 25, 32, 35, 41 | 1.5 to 20 stud expanding ring glows, Br 0.1, white-to-black or red-to-black over life |
| Circle wind flipbooks (red + black) | 30, 31, 39, 40 | ring flipbook 1 to 13 studs, red Br 0.2 vs black Br 0 |
| Debris/specks | 18-20 | gravity specks, a green spark, smoke clumps (impact floor misc) |
| Swirl embers | 33, 34 | particles on a spinning 12x2x12 part, LockedToPart, LE -5 / -1 |
| Kill gore | 47-52 | blood flipbook, black smoke, LE -5 red specks |

### 2.2 Every emitter

LE/Br/LI = LightEmission / Brightness / LightInfluence. Emit: `n` burst, `+rR×Ds` rate R for D seconds, `@Ds` delay. Curve ids (S size, T transparency, Q squash) resolve in 2.3.

| # | path | tex | emit | life | LE/Br/LI | colour | size | transp | squash | speed | spread | drag | acc | rot / rotspd | orient | dir | Z | flipbook | other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | impact.Line.Images/Lines | 13842555919 | n1 | 0.1 | 0/15/0 | #FFFFFF | S1 | T1 | Q1 | 100 | 0,0 | 0 | 0 | 90 / 0 | VelParallel | Left | 0 | - | |
| 1 | impact.Line.Images/Lines | 13842555919 | n1 | 0.14 | 0/15/0 | #000000 | S1 | T1 | Q1 | 150 | 0,0 | 0 | 0 | 90 / 0 | VelParallel | Left | -0.1 | - | |
| 2 | impact.Windy.14 | 12386396405 | n2 | 1–2 | 0/1/0 | #FFFFFF | S2 | T2 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / -10–10 | VelPerpendicular | Top | 0 | - | |
| 3 | impact.Windy.136 | 12403112662 | n2 | 1–2 | 0/1/0 | #FFFFFF | S3 | T2 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / -10–10 | VelPerpendicular | Top | 0 | - | |
| 4 | impact.Windy.68 | 12402897209 | n2 | 1–2 | 0/1/0 | #FFFFFF | S3 | T2 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / -10–10 | VelPerpendicular | Top | 0 | - | |
| 5 | impact.Windy.Windy2.winds | 109440284900004 | n1 | 0.505–1.92 | 0/0/0 | #848484 | S4 | T3 | - | -5–5 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Back | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 6 | impact.Windy.Windy2.winds | 109440284900004 | n1 | 0.505–1.92 | 1/1/0 | #848484 | S4 | T3 | - | -5–5 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Back | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 7 | impact.Windy.Windy2.winds | 88867995909352 | n2 | 0.377 | 0/1/1 | #FFFFFF | S5 | T4 | - | -5–5 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Back | 1 | 4x4 OneShot (42.4 fps) | |
| 8 | impact.Windy.Windy2.winds | 10859315454 | n2 | 0.505–1.516 ts0.6 | 1/1/0.55 | #373737 | S6 | T5 | - | -5–5 | 10,10 | 0 | 0 | -360–360 / -284.451 | VelPerpendicular | Back | 0 | - | |
| 9 | impact.Windy.Windy2.Shockwave | 17613747219 | n2 | 0.201–0.356 | 1/0.3/0 | #FFFFFF | S7 | T6 | - | -3.75–15 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Back | 1 | - | |
| 10 | impact.Windy.Windy2.gradient | 15855894460 | n1 | 0.945–1.512 ts0.9 | 1/0.1/0 | 0#FFFFFF → 1#000000 | S8 | T7 | - | -3.75–15 | 10,10 | 0 | 0 | -360–360 / -15.869–15.869 | VelPerpendicular | Back | 0 | - | |
| 11 | impact.Windy.Windy2.gradient | 102929865519087 | n1 | 0.945–1.512 ts0.9 | 1/0.1/0 | 0#FFFFFF → 1#000000 | S8 | T7 | - | -3.75–15 | 10,10 | 0 | 0 | -360–360 / -15.869–15.869 | VelPerpendicular | Back | 0 | - | |
| 12 | impact.Windy.Windy2.gradient | 114199959187614 | n1 | 1.068–1.708 | 0.5/0/0 | #FFFFFF | S9 | T8 | - | -3.75–15 | 10,10 | 0 | 0 | -360–360 / -42.557–42.557 | Face | Back | 0 | - | |
| 13 | impact.floor.gradient | 102929865519087 | n1 | 0.945–1.512 ts0.9 | 1/0.1/0 | 0#FFFFFF → 1#000000 | S8 | T7 | - | 0.002 | 10,10 | 0 | 0 | -360–360 / -15.869–15.869 | VelPerpendicular | Top | 0 | - | |
| 14 | impact.floor.winds | 109440284900004 | n1 | 0.505–1.92 | 0/0/0 | #848484 | S4 | T3 | - | 0.002 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 15 | impact.floor.winds | 109440284900004 | n1 | 0.505–1.92 | 1/1/0 | #848484 | S4 | T3 | - | 0.002 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 16 | impact.floor.winds | 88867995909352 | n2 | 0.377 | 0/1/1 | #FFFFFF | S5 | T4 | - | 0.002 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 1 | 4x4 OneShot (42.4 fps) | |
| 17 | impact.floor.winds | 10859315454 | n2 | 0.505–1.516 ts0.6 | 1/1/0.55 | #373737 | S6 | T5 | - | 0.002 | 10,10 | 0 | 0 | -360–360 / -284.451 | VelPerpendicular | Top | 0 | - | |
| 18 | impact.floor.misc.2 | 12386363554 | n4 | 1 | 0/1/0 | 0#FFFFFF → 1#2C2C2C | S10 | T9 | - | 20 | 25,180 | 5 | 0,-10,0 | 0 / 0 | Face | Front | 0 | - | |
| 19 | impact.floor.misc.Images/spark_clean | 9841260273 | n3 | 1 | 0/1/0 | #25790B | S11 | T10 | - | 20–40 | 90,90 | 5 | 0,-15,0 | -360–360 / 0 | VelParallel | Top | 0 | - | |
| 20 | impact.floor.misc.Images/15616290204 | 73504988630200 | n4 | 1 | 0/1/0 | 0#FFFFFF → 1#2C2C2C | S10 | T11 | - | 20–40 | 25,180 | 5 | 0 | -360–360 / 0 | Face | Front | 0 | 4x4 OneShot (16.0 fps) | |
| 21 | impact.impact.Imag####### | 10357935135 | n1 | 0.1 | 0/2/0 | #FFFFFF | S12 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | - | |
| 22 | impact.impact.Images/133 | 16892305780 | n1 | 0.1 | 0/15/0 | #FFFFFF | S12 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | - | |
| 23 | impact.impact.Images/133_orange | 16892305780 | n2 | 0.1 | 0/15/0 | #FF6E26 | S12 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | -0.1 | - | |
| 24 | floor.wind.Shockwave | 17613747219 | n2 +r5×0.8s | 0.201–0.356 | 1/0.3/0 | #FFFFFF | S7 | T6 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 1 | - | |
| 25 | floor.wind.gradient | 102929865519087 | n1 +r7.015×0.8s | 0.945–1.512 ts0.9 | 1/0.1/0 | 0#FFFFFF → 1#000000 | S8 | T7 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -15.869–15.869 | VelPerpendicular | Top | 0 | - | |
| 26 | floor.wind.winds | 109440284900004 | n1 +r3.959×0.8s | 0.505–1.92 | 0/0/0 | #848484 | S4 | T3 | - | 0.001 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 27 | floor.wind.winds | 109440284900004 | n1 +r3.959×0.8s | 0.505–1.92 | 1/1/0 | #848484 | S4 | T3 | - | 0.001 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 28 | floor.wind.winds | 88867995909352 | n2 +r3.959×0.8s | 0.377 | 0/1/1 | #FFFFFF | S5 | T4 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 1 | 4x4 OneShot (42.4 fps) | |
| 29 | floor.wind.winds | 10859315454 | n2 +r3.959×0.8s | 0.505–1.516 ts0.6 | 1/1/0.55 | #373737 | S6 | T5 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -284.451 | VelPerpendicular | Top | 0 | - | |
| 30 | floor.wind.Images/circle_wind | 119182118486427 | n4 +r6.21×0.8s | 1.068–1.708 | 0.1/0.2/0 | #FF0000 | S13 | T8 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -42.557–42.557 | VelPerpendicular | Top | 0 | 4x4 OneShot (9.4–15.0 fps) | |
| 31 | floor.wind.Images/circle_wind_blc | 119182118486427 | n4 +r6.21×0.8s | 1.2–1.9 | 0.1/0/0 | #FF0000 | S13 | T8 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -42.557–42.557 | VelPerpendicular | Top | 0 | 4x4 OneShot (8.4–13.3 fps) | |
| 32 | floor.wind.gradient | 102929865519087 | n1 +r7.015×0.8s | 0.945–1.512 ts0.9 | 0.1/0.1/0 | 0#FF0000 → 0.599#080000 → 1#000000 | S8 | T7 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -15.869–15.869 | VelPerpendicular | Top | 0 | - | |
| 33 | floor.Particles.SpinModel.Part.7 | 12386382494 | n5 +r20×0.8s | 0.8–1.5 | -5/0.5/0 | #FF0000 | S14 | T12 | - | 6.325 | 20,180 | 2 | 0,0.127,0 | -360–360 / -100–100 | Face | Front | 0 | - | lock,VI1 |
| 34 | floor.Particles.SpinModel.Part.Images/B3 | 16310675101 | n5 +r20×0.8s | 0.8–1.5 | -1/1/0 | #FF0000 | S14 | T12 | - | 6.325 | 20,180 | 2 | 0,0.127,0 | -360–360 / -100–100 | Face | Front | 0 | - | lock,VI1 |
| 35 | floor.wind2.gradient | 102929865519087 | n1 @0.8s | 1.745–2.312 ts0.9 | 1/0.1/0 | 0#FFFFFF → 1#000000 | S8 | T7 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -15.869–15.869 | VelPerpendicular | Top | 0 | - | |
| 36 | floor.wind2.winds | 109440284900004 | n1 @0.8s | 1.305–2.72 | 0/0/0 | #848484 | S4 | T3 | - | 0.001 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (5.9–12.3 fps) | |
| 37 | floor.wind2.winds | 109440284900004 | n1 @0.8s | 1.305–2.72 | 1/1/0 | #848484 | S4 | T3 | - | 0.001 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (5.9–12.3 fps) | |
| 38 | floor.wind2.winds | 88867995909352 | n2 @0.8s | 1.177 | 0/1/1 | #FFFFFF | S5 | T4 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 1 | 4x4 OneShot (13.6 fps) | |
| 39 | floor.wind2.Images/circle_wind | 119182118486427 | n4 @0.8s | 1.868–2.508 | 0.1/0.2/0 | #FF0000 | S13 | T8 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -42.557–42.557 | VelPerpendicular | Top | 0 | 4x4 OneShot (6.4–8.6 fps) | |
| 40 | floor.wind2.Images/circle_wind_blc | 119182118486427 | n4 @0.8s | 2–2.7 | 0.1/0/0 | #FF0000 | S13 | T8 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -42.557–42.557 | VelPerpendicular | Top | 0 | 4x4 OneShot (5.9–8.0 fps) | |
| 41 | floor.wind2.gradient | 102929865519087 | n1 @0.8s | 1.745–2.312 ts0.9 | 0.1/0.1/0 | 0#FF0000 → 0.599#080000 → 1#000000 | S8 | T7 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / -15.869–15.869 | VelPerpendicular | Top | 0 | - | |
| 42 | KILL.Impact.Images/133 | 16892305780 | n3 | 0.1 | 0/1/0 | #FF0000 | S15 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | -0.1 | - | |
| 43 | KILL.Impact.31 | 12402865750 | n3 | 0.1 | 0/0.5/0 | #FF0000 | S15 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | -0.2 | - | |
| 44 | KILL.Impact.Images/MAYBETOOTHICCKER | 128906417541888 | n3 | 0.1 | 0/25/0 | #FF2121 | S15 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0.1 | - | |
| 45 | KILL.Impact.Images/bluntHit | 12937922388 | n3 | 0.1 | 0/0.5/0 | #FF0000 | S15 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | -0.2 | - | |
| 46 | KILL.Impact.Images/c7ea56ce7b78120de304c416b616b74c | 121160499202931 | n3 | 0.1 | 0/25/0 | #FF2121 | S16 | T1 | - | 0.001 | 360,-360 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0.1 | - | |
| 47 | KILL.Impact.Images/new_blood_1_sheet | 120305267842656 | n5 | 0.5 | 0/1/0 | #FF2121 | S17 | T13 | - | 30–50 | 180,180 | 10 | 0 | -306–360 / 0 | VelParallel | Top | -0.1 | 4x4 OneShot (32.0 fps) | |
| 48 | KILL.Impact.Fire1 | 291880914 | n5 | 0.9–1.4 | 0/0/0 | #FF2121 | S17 | T14 | - | 50–70 | 180,180 | 10 | 0 | -306–360 / 0 | VelParallel | Top | -0.1 | - | |
| 49 | KILL.Impact.Images/22 (2) | 16172858603 | n5 | 1–1.2 | 0/0/0 | #FF2121 | S17 | T14 | - | 50–70 | 25,180 | 10 | 0 | -306–360 / 0 | VelParallel | Front | -0.1 | 4x4 OneShot (13.3–16.0 fps) | |
| 50 | KILL.Impact.Images/20 (1) | 16879806460 | n5 | 0.7–1.4 | -5/15/0 | #FF2121 | S18 | T1 | - | 5–40 | 180,180 | 2 | 0 | -306–360 / 0 | VelParallel | Top | -0.1 | - | |
| 51 | KILL.Impact.Images/LeafSpec4x4 | 17000888013 | n5 | 0.7–1.4 | -5/15/0 | #FF2121 | S18 | T1 | - | 5–40 | 180,180 | 2 | 0 | -306–360 / 0 | VelParallel | Top | -0.1 | 4x4 OneShot (11.4–22.9 fps) | |
| 52 | KILL.Impact.Images/LeafSpecV2.4x4 | 96793444669610 | n5 | 1.2–1.7 | -5/15/0 | #FF2121 | S18 | T1 | - | 5–40 | 180,180 | 2 | 0 | -306–360 / 0 | VelParallel | Top | -0.1 | 4x4 OneShot (9.4–13.3 fps) | |
| 53 | KILL.copy….Shockwave | 17613747219 | n2 | 0.201–0.356 | 1/0.3/0 | #FFFFFF | S7 | T6 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 1 | - | |
| 54 | KILL.copy….winds | 109440284900004 | n1 | 0.505–1.92 | 0/0/0 | #848484 | S4 | T3 | - | 0.001 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 55 | KILL.copy….winds | 109440284900004 | n1 | 0.505–1.92 | 1/1/0 | #848484 | S4 | T3 | - | 0.001 | 10,10 | 1.98 | 0 | -360–360 / 0 | VelPerpendicular | Top | 0 | 4x4 OneShot (8.3–31.7 fps) | |
| 56 | KILL.copy….winds | 88867995909352 | n2 | 0.377 | 0/1/1 | #FFFFFF | S5 | T4 | - | 0.001 | 10,10 | 0 | 0 | -360–360 / 0 | VelPerpendicular | Top | 1 | 4x4 OneShot (42.4 fps) | |

### 2.3 Curve catalog (every key; t:value±envelope)

- **S1** (19 keys; #0,1): `0:6 0.076:4.724 0.116:4.103 0.157:3.505 0.201:2.94 0.248:2.419 0.298:1.952 0.35:1.545 0.405:1.199 0.462:0.911 0.52:0.675 0.579:0.486 0.638:0.336 0.698:0.22 0.758:0.134 0.819:0.071 0.879:0.03 0.939:0.007 1:0`
- **T1** (2 keys; #0,1,21,22,23,42,43,44,45,46,50,51,52): `0:0 1:0`
- **Q1** (19 keys; #0,1): `0:0 0.076:1.063 0.116:1.581 0.157:2.08 0.201:2.55 0.248:2.984 0.298:3.373 0.35:3.712 0.405:4.001 0.462:4.241 0.52:4.437 0.579:4.595 0.638:4.72 0.698:4.816 0.758:4.889 0.819:4.941 0.879:4.975 0.939:4.994 1:5`
- **S2** (19 keys; #2): `0:7±2 0.076:8.063±2 0.116:8.581±2 0.157:9.08±2 0.201:9.55±2 0.248:9.984±2 0.298:10.373±2 0.35:10.712±2 0.405:11.001±2 0.462:11.241±2 0.52:11.437±2 0.579:11.595±2 0.638:11.72±2 0.698:11.816±2 0.758:11.889±2 0.819:11.941±2 0.879:11.975±2 0.939:11.994±2 1:12±2`
- **T2** (9 keys; #2,3,4): `0:0.9 0.116:0.932 0.201:0.951 0.298:0.967 0.405:0.98 0.52:0.989 0.638:0.994 0.819:0.999 1:1`
- **S3** (19 keys; #3,4): `0:2±2 0.076:3.276±2 0.116:3.897±2 0.157:4.495±2 0.201:5.06±2 0.248:5.581±2 0.298:6.048±2 0.35:6.455±2 0.405:6.801±2 0.462:7.089±2 0.52:7.325±2 0.579:7.514±2 0.638:7.664±2 0.698:7.78±2 0.758:7.866±2 0.819:7.929±2 0.879:7.97±2 0.939:7.993±2 1:8±2`
- **S4** (11 keys; #5,6,14,15,26,27,36,37,54,55): `0:0±3.481 0.1:5.091±3.481 0.2:6.891±3.481 0.3:8.153±3.481 0.4:9.141±3.481 0.5:9.955±3.481 0.6:10.651±3.481 0.7:11.259±3.481 0.8:11.802±3.481 0.9:12.299±3.481 1:12.763±3.481`
- **T3** (3 keys; #5,6,14,15,26,27,36,37,54,55): `0:1 0.03:0.918 1:1`
- **S5** (11 keys; #7,16,28,38,56): `0:0±2.353 0.1:3.412±2.353 0.2:5.829±2.353 0.3:7.684±2.353 0.4:9.229±2.353 0.5:10.598±2.353 0.6:11.862±2.353 0.7:13.062±2.353 0.8:14.221±2.353 0.9:15.354±2.353 1:16.471±2.353`
- **T4** (2 keys; #7,16,28,38,56): `0:0.806±0.081 1:1`
- **S6** (11 keys; #8,17,29): `0:0±4.689 0.1:5.148±4.689 0.2:6.977±4.689 0.3:8.053±4.689 0.4:8.776±4.689 0.5:9.304±4.689 0.6:9.717±4.689 0.7:10.061±4.689 0.8:10.366±4.689 0.9:10.655±4.689 1:10.941±4.689`
- **T5** (5 keys; #8,17,29): `0:1 0.069:0 0.248:0.425 0.565:0.819 1:1`
- **S7** (4 keys; #9,24,53): `0:0.62±0.62 0.167:4.961±2.921 0.679:9.391±3.023 1:10.985±3.189`
- **T6** (5 keys; #9,24,53): `0:0 0.128:0 0.185:0.693±0.199 0.648:0.926±0.074 1:1`
- **S8** (12 keys; #10,11,13,25,32,35,41): `0:1.502 0.1:10.734 0.2:15.503 0.3:17.793 0.4:18.932 0.5:19.512 0.6:19.805 0.7:19.944 0.8:20.002 0.9:20.02 1:20.022 1:20.022`
- **T7** (11 keys; #10,11,13,25,32,35,41): `0:0.4 0.1:0.698 0.2:0.852 0.3:0.927 0.4:0.964 0.5:0.983 0.6:0.993 0.7:0.997 0.8:0.999 0.9:1 1:1`
- **S9** (12 keys; #12): `0:1.029 0.1:7.358 0.2:10.628 0.3:12.198 0.4:12.979 0.5:13.377 0.6:13.577 0.7:13.673 0.8:13.713 0.9:13.725 1:13.726 1:13.726`
- **T8** (11 keys; #12,30,31,39,40): `0:0.1 0.1:0.549 0.2:0.78 0.3:0.892 0.4:0.947 0.5:0.975 0.6:0.989 0.7:0.996 0.8:0.999 0.9:1 1:1`
- **S10** (2 keys; #18,20): `0:5 1:5`
- **T9** (19 keys; #18): `0:0.5 0.06:0.508 0.118:0.521 0.176:0.541 0.23:0.569 0.281:0.606 0.325:0.651 0.366:0.701 0.444:0.804 0.488:0.85 0.536:0.89 0.589:0.923 0.645:0.948 0.702:0.966 0.761:0.98 0.82:0.99 0.88:0.996 0.94:0.999 1:1`
- **S11** (2 keys; #19): `0:1 1:1`
- **T10** (20 keys; #19): `0:0 0.06:0.016 0.118:0.042 0.176:0.082 0.23:0.138 0.281:0.212 0.325:0.302 0.366:0.402 0.404:0.506 0.444:0.608 0.488:0.701 0.536:0.78 0.589:0.845 0.645:0.895 0.702:0.933 0.761:0.96 0.82:0.979 0.88:0.991 0.94:0.998 1:1`
- **T11** (16 keys; #20): `0:0.75 0.057:0.759 0.113:0.772 0.165:0.788 0.214:0.807 0.259:0.829 0.385:0.901 0.43:0.923 0.48:0.942 0.533:0.957 0.588:0.97 0.645:0.979 0.703:0.987 0.821:0.996 0.881:0.998 1:1`
- **S12** (19 keys; #21,22,23): `0:8 0.076:6.299 0.116:5.471 0.157:4.673 0.201:3.92 0.248:3.225 0.298:2.603 0.35:2.06 0.405:1.598 0.462:1.214 0.52:0.9 0.579:0.648 0.638:0.448 0.698:0.294 0.758:0.178 0.819:0.095 0.879:0.04 0.939:0.01 1:0`
- **S13** (20 keys; #30,31,39,40): `0:1±3 0.018:2.63±3 0.042:4.197±3 0.073:5.668±3 0.112:7.004±3 0.157:8.176±3 0.208:9.172±3 0.262:9.998±3 0.32:10.673±3 0.379:11.22±3 0.44:11.66±3 0.501:12.012±3 0.563:12.292±3 0.625:12.511±3 0.687:12.68±3 0.75:12.806±3 0.812:12.897±3 0.875:12.956±3 0.937:12.99±3 1:13±3`
- **S14** (19 keys; #33,34): `0:1.265±0.632 0.073:0.988±0.632 0.112:0.855±0.632 0.153:0.728±0.632 0.197:0.609±0.609 0.245:0.5±0.5 0.295:0.403±0.403 0.348:0.319±0.319 0.403:0.248±0.248 0.46:0.189±0.189 0.519:0.14±0.14 0.578:0.101±0.101 0.637:0.07±0.07 0.697:0.046±0.046 0.758:0.028±0.028 0.818:0.015±0.015 0.879:0.006±0.006 0.939:0.002±0.002 1:0`
- **T12** (18 keys; #33,34): `0:0 0.126:0.01 0.253:0.024 0.316:0.035 0.379:0.047 0.442:0.062 0.505:0.081 0.567:0.105 0.629:0.135 0.69:0.174 0.749:0.224 0.805:0.29 0.856:0.374 0.899:0.479 0.933:0.599 0.96:0.729 0.981:0.863 1:1`
- **S15** (19 keys; #42,43,44,45): `0:20 0.076:15.747 0.116:13.676 0.157:11.682 0.201:9.799 0.248:8.064 0.298:6.507 0.35:5.15 0.405:3.996 0.462:3.036 0.52:2.251 0.579:1.619 0.638:1.121 0.698:0.735 0.758:0.445 0.819:0.238 0.879:0.1 0.939:0.024 1:0`
- **S16** (19 keys; #46): `0:10 0.059:9.785 0.117:9.495 0.174:9.116 0.229:8.63 0.282:8.025 0.332:7.294 0.378:6.45 0.421:5.523 0.505:3.605 0.549:2.72 0.598:1.951 0.651:1.326 0.706:0.848 0.764:0.499 0.822:0.259 0.881:0.107 0.941:0.025 1:0`
- **S17** (2 keys; #47,48,49): `0:4±2 1:4±2`
- **T13** (19 keys; #47): `0:0 0.076:0.213 0.116:0.316 0.157:0.416 0.201:0.51 0.248:0.597 0.298:0.675 0.35:0.742 0.405:0.8 0.462:0.848 0.52:0.887 0.579:0.919 0.638:0.944 0.698:0.963 0.758:0.978 0.819:0.988 0.879:0.995 0.939:0.999 1:1`
- **T14** (11 keys; #48,49): `0:0.9 0.017:0.914 0.041:0.927 0.073:0.939 0.112:0.95 0.158:0.959 0.264:0.974 0.381:0.985 0.564:0.994 0.75:0.998 1:1`
- **S18** (19 keys; #50,51,52): `0:4±2 0.076:3.149±2 0.116:2.735±2 0.157:2.336±2 0.201:1.96±1.96 0.248:1.613±1.613 0.298:1.301±1.301 0.35:1.03±1.03 0.405:0.799±0.799 0.462:0.607±0.607 0.52:0.45±0.45 0.579:0.324±0.324 0.638:0.224±0.224 0.698:0.147±0.147 0.758:0.089±0.089 0.819:0.048±0.048 0.879:0.02±0.02 0.939:0.005±0.005 1:0`

### 2.4 Flipbook effective fps (all Grid4x4 OneShot, TimeScale 1)

| Texture | Emitters | Lifetime | Effective fps | Drawn cells | Note |
|---|---|---|---|---|---|
| 109440284900004 wind swirl brush | 5, 6, 14, 15, 26, 27, 54, 55 | 0.505-1.92 | 8.3-31.7 | 16 (last row tiny) | lifetime spread x3.8 makes one sheet play at 4 speeds |
| same | 36, 37 (wind2 release) | 1.305-2.72 | 5.9-12.3 | 16 | release = same sheet, +0.8 s life, half the fps |
| 88867995909352 smoke ring puff | 7, 16, 28, 56 | 0.377 | 42.4 | ~9 of 16 | art is gone after ~0.21 s: a 0.2 s puff |
| same | 38 (wind2) | 1.177 | 13.6 | ~9 | visible ~0.66 s |
| 119182118486427 faint circle rings | 30 / 31 (blc) | 1.068-1.708 / 1.2-1.9 | 9.4-15.0 / 8.4-13.3 | 12 | black twin plays slower and lasts longer |
| same | 39 / 40 (wind2) | 1.868-2.508 / 2.0-2.7 | 6.4-8.6 / 5.9-8.0 | 12 | |
| 73504988630200 smoke clumps | 20 | 1 | 16 | 13 | |
| 120305267842656 red blood | 47 | 0.5 | 32 | 16 | fast splat |
| 16172858603 soft smoke blobs | 49 | 1-1.2 | 13.3-16 | 15 | |
| 17000888013 ring bits | 51 | 0.7-1.4 | 11.4-22.9 | 16 | |
| 96793444669610 tiny flecks | 52 | 1.2-1.7 | 9.4-13.3 | 16 | |

24 of 57 emitters (42%) are flipbooks. FlipbookFramerate values (0.5, 11.711, 1) are ignored in OneShot.

---

## 3. Texture verdicts

Grades from aggregates.md where catalogued; the rest judged from the thumbnails.

| Texture | Grade | Look | Used as | Verdict |
|---|---|---|---|---|
| 13842555919 | B | cluster of soft vertical streaks, 1:2 sheet | hit line (#0, #1) | Right for a squashed streak: the blur sells speed. Keep. |
| 12386396405 | - | soft radial rays round an empty centre | halo #2, 7 to 12 studs at 10% | Good haze; rays read as air pressure. |
| 12403112662 | B | thin ring, bright arc on one side | halo #3 | Good: the one-sided highlight + random rotation gives motion. |
| 12402897209 | C | soft disc with inner rays | halo #4 | Weak alone; works only at 10% under the ring. |
| 109440284900004 | A | 4x4 white wind swirl brush, fades by row | 10 emitters | Best sheet in the effect. Used as black and white twins. |
| 88867995909352 | C | 4x4 smoke ring puff, only top ~9 cells drawn | 5 emitters | Low grade but used well: 0.377 s life hides the empty cells, LI 1 makes it solid. |
| 10859315454 | B | thin twin-arc ring with dark gaps | wind arcs #8 | Good for spinning arcs at -284 deg/s. |
| 17613747219 | - | soft glowing ring with ray fringe | shockwave #9 | Clean ring; hand-keyed curve does the work. |
| 15855894460 | B | four blurred angular glints | gradient #10 | Odd choice for a "gradient" but at Br 0.1 it only adds sparkle to the ring glow. |
| 102929865519087 | - | ring glow with ray fringe, darker centre | 7 gradients | Workhorse ring glow. |
| 114199959187614 | - | solid soft disc with darker rim | gradient #12 (FacingCamera) | A flat disc; at LE 0.5 Br 0 it is a dark disc, a backing shadow. |
| 12386363554 | - | scattered dots on one sheet | specks #18 | Cheap multi-speck card: one particle = 20 dots. |
| 9841260273 | - | soft horizontal lens streak, 2:1 | spark #19 | Fine as a VelocityParallel spark. |
| 73504988630200 | - | 4x4 smoke clumps | #20 | Good small debris smoke. |
| 10357935135 | A | chunky radial burst, dark centre | flash #21 | Strong impact frame. Same art as the mesh decal 9572542664. |
| 16892305780 | A | spiky star burst | flash #22, #23, #42 | Sharp, readable; the white + orange pairing is the hit core. |
| 119182118486427 | - | 4x4 faint thin rings, 12 cells | circle wind #30, 31, 39, 40 | Very faint; only readable because 4 to 8 overlap. |
| 12386382494 | - | single soft dot placed off-centre at the bottom | ember #33 | Clever: off-centre art + random rotation + RotSpeed ±100 makes the dot orbit. |
| 16310675101 | - | sparse thin vertical lines | ember #34 | Rain-like slivers; LE -1 keeps them dark. |
| 12402865750 | - | soft radial burst | kill flash #43 | Filler under brighter frames. |
| 128906417541888 | - | small hot star | kill flash #44, Br 25 | Hot core. |
| 12937922388 | B | blurred four-way shard burst | kill flash #45 | Filler. |
| 121160499202931 | - | soft star glow | kill flash #46, Br 25 | Bloom core; own S-curve. |
| 120305267842656 | - | 4x4 red blood splat | #47 | Pre-coloured red; tinted #FF2121 to keep it saturated. |
| 291880914 | - | old billowy cloud | black smoke #48 | Legacy texture, but at Br 0 and 10% opacity the age does not show. |
| 16172858603 | B | 4x4 soft smoke blobs | black smoke #49 | Good. |
| 16879806460 | C | one tiny speck in a corner | dark speck #50 | Off-centre speck + rotation = scattered specks from one card. |
| 17000888013 | C | 4x4 faint ring bits | #51 | Weak but invisible-ish by design. |
| 96793444669610 | D | 4x4 sparse flecks | #52 | Weakest texture; survives because it is one of three speck layers. |
| 85772363699785 | - | white torn wind ribbon | beams | Strong. |
| 9572542664 | - | chunky radial burst (same as 10357935135) | decal on hemisphere mesh | Ties the mesh to the particle flash. |

Pattern: no texture is asked to carry the effect alone. C/D sheets appear only at 8 to 10% opacity or as one of three overlapping layers. A-grade sheets carry the reads (wind brush, star burst).

---

## 4. Curves craft

Transparency curves: 2 keys on 18 emitters, 3 to 5 keys on 16, 9 to 20 keys on 23. Size curves: 2 keys on 6, 4 keys on 3, 11 to 20 keys on 48. The long curves are plugin-generated eases. The ones that matter are where the artist hand-keyed or paired curves.

**Stretch-collapse streak (#0, #1).** Size and squash are mirrored eases over 0.1 s, so the streak gets longer and thinner at the same time:
`S1 0:6 0.248:2.419 0.52:0.675 1:0` with `Q1 0:0 0.248:2.984 0.52:4.437 1:5`.
At 25% of life the sprite is at 40% size but already 60% stretched. The builder's line habit (a continuous sprite stream) is replaced by one particle at speed 100 with VelocityParallel.

**Hand-keyed shockwave (#9, #24, #53).** Four size keys and five transparency keys, every key with an envelope:
`S7 0:0.62±0.62 0.167:4.961±2.921 0.679:9.391±3.023 1:10.985±3.189`
`T6 0:0 0.128:0 0.185:0.693±0.199 0.648:0.926±0.074 1:1`
Fully opaque for the first 12.8%, then a cliff to about 0.7 in 5.7% of life, then a slow tail. The envelope on the cliff (±0.199) means each of the 2 particles drops differently. This is the best curve in the effect: hold, snap, tail.

**Fade-in pop (#8 wind arcs).** `T5 0:1 0.069:0 0.248:0.425 0.565:0.819 1:1`: invisible to opaque in 6.9% of life, then a gentle 3-key fade. With TimeScale 0.6, real life is 0.84 to 2.53 s.

**Explosive expand (gradients).** `S8 0:1.502 0.1:10.734 0.2:15.503 0.3:17.793 ... 1:20.022`: 53% of final size at t 0.1, 89% at t 0.3. Paired with `T7 0:0.4 0.1:0.698 0.2:0.852 ... 1:1`, so the glow is brightest while smallest and nearly gone once full size. Size and fade share the same ease.

**Ease-in holds (embers, specks).** `T12 0:0 0.253:0.024 0.505:0.081 0.749:0.224 0.899:0.479 1:1`: stays above 75% opacity until 75% of life, then drops. `T9 0:0.5 0.23:0.569 0.444:0.804 0.702:0.966 1:1` and `T10 0:0 0.23:0.138 0.404:0.506 0.645:0.895 1:1` (an S-curve) are the same idea for debris.

**Envelope that shrinks with the value.** `S14 0:1.265±0.632 ... 0.245:0.5±0.5 ... 1:0` and `S18 0:4±2 ... 0.201:1.96±1.96 ... 1:0`: once the value is below the envelope, the envelope equals the value, so size never goes negative while the start keeps ±50% variety.

**Barely-there opacity.** `T2 0:0.9 ... 1:1` (halos), `T3 0:1 0.03:0.918 1:1` (wind brush), `T14 0:0.9 ... 1:1` (black smoke). Peak opacity 8 to 10%. The flipbook or the size curve does the motion; transparency only caps it.

**Size envelopes as variety.** S4 ±3.481 on a 12.8 max (27%), S6 ±4.689 on 10.9 (43%), S13 ±3 on 13 (23%). Count is low (1 to 4) so the envelope is what stops twins looking identical.

Versus the builder's 2 to 3 key curves: here the hand-keyed curves have 4 to 5 keys with envelopes on every key, and the generated eases have 11 to 20 keys, smooth enough that no key reads as a kink.

---

## 5. Colour, value and light

**LightEmission is mixed, not 1 everywhere.** LE 0 on 29 emitters, 1 on 16, 0.1 on 6, -5 on 4, 0.5 on 1, -1 on 1.
- LE 0 + Br 15 to 25: the hit frames and line (#0, #22, #23, #44, #46). Alpha-blended but overbright, so they read solid and bloom without washing to white the way additive does.
- LE 1 + Br 0.1 to 0.3: gradients and shockwave. Additive but dim, a tint of light rather than a blob.
- LE 0 + Br 0: pure black silhouettes (wind brush twins #5/#14/#26/#36/#54, black smoke #48/#49, `circle_wind_blc`, gradient #12). Brightness 0 kills the colour, so the sprite is a black alpha shape.
- LE -5 / -1 + Br 15: red specks and embers (#33, #50 to #52). Negative emission pushes them darker and denser than alpha blend, so red specks stay dark red over bright glows.

**Light/dark twins.** The same texture and curves appear twice with opposite value: winds #5 (LE 0, Br 0, #848484) under #6 (LE 1, Br 1); `circle_wind` (red, Br 0.2) with `circle_wind_blc` (Br 0, lives 1.2-1.9 vs 1.068-1.708, so the black outlives the red); gradient white-to-black LE 1 vs red-to-black LE 0.1. Every glow layer has a dark partner, so the effect never flattens to white.

**Colour over life goes to black, not to transparent-white.** Gradients: `0 #FFFFFF → 1 #000000` and `0 #FF0000 → 0.599 #080000 → 1 #000000`. Debris: `#FFFFFF → #2C2C2C`. The red is gone by 60% of life.

**Palette.** Wind: white, #848484, #373737, black. Hit core: white flash + orange (#FF6E26 particle, #FF742F mesh, #FF6011 SurfaceAppearance). Floor and kill: #FF0000 / #FF2121 red, #320000 highlight fill. One stray: `impact.floor.misc.Images/spark_clean` (#19) is #25790B dark green, probably a leftover.

**LightInfluence.** 0 on 49 emitters. 1 on the smoke-ring flipbook (#7 and its 4 copies) and 0.55 on the wind arcs (#8 and 2 copies). The smoke ring is the only layer meant to look physical, so it takes scene light.

**Mesh value.** All glowing meshes are Neon, mostly white #F8F8F8 or #FFFFFF, held at 0.8 to 0.97 transparency. The hemisphere wind decal uses HDR colour 2.176. Orange comes from the mesh colour (Impact2) or a SurfaceAppearance tint with no ColorMap (Impact3).

---

## 6. Meshes and blending

### 6.1 Mesh layers (Start → End over EffectDuration; transparency = Part_Transparency_Start → End)

| Path | Mesh | Start size → End size | Dur (s) | Transp | Rotation / spin | Emission |
|---|---|---|---|---|---|---|
| charge.MeshPartMesh | 95063569401865 band wall | 3x2x3 @y+5.26 → 12x1x12 @y-0.24 | 0.3 | 0.95→1 | - | n1 + rate 6 x 0.8 s, SyncPosition |
| impact.Meshes.Impact | 5671930987 spike fan, white | 13x10.4x10.4 → 19.5x0.13x0.13 | 0.1 | default | - | n1 |
| impact.Meshes.Impact2 | 5671930987 spike fan, #FF742F | 10x8x8 → 15x0.1x0.1 | 0.2 | default | - | n1 |
| impact.Meshes.Impact3 | 76812637992657 torn fan, SA #FF6011 | 19.6x9.3x18.5 → 0.38x19x0.36 | 0.1 | default | (-15,-180,90) → (90,90,0) | n1 |
| impact.Meshes.Circle | 95063569401865 band wall | 2x4x2 → 10x0.75x10, slides 4.25 studs | 0.5 | 0.95→1 | - | n1 |
| impact.Meshes.Circle2 | same | 3x1x3 → 7x0.5x7 | 0.75 | 0.95→1 | - | n1 |
| impact.Meshes.Wind / Wind2 | 8501563708 hemisphere + decal 9572542664 (HDR 2.176) | scale 0.5,0.1,0.1 → 0.4,0.2,0.2 | 0.65 / 1.0 | decal 0.95→1 | init rot 90, spin 1 → 0.2 | n1 |
| impact.Meshes.Ground.wind | 1726537151 broken ragged ring | 10x1x10 → 15x2x15 | 1.0 | 0.97→1 | random Y 0-360, spin 0.5 → 0.1 | n1, SpreadAngle 5 |
| floor.mesh.Attachment.shock | 6351288405 chunky swirl | 5.7x3.7x6.3 → 24.7x15.2x27.3 | 0.2 | 0.85→1 | Y 180 → 15 | n1 + rate 6 x 0.1 s |
| floor.mesh.shockwave | 7472102456 thin ring band | 1x4x1 → 20x3x20 | 0.15 | 0.85→1 | - | n1 + rate 7 x 0.8 s (~6 rings) |
| floor.mesh.windy3 | 7430299023 flat wisp ring | 5x7x5 → 23x5x23 | 0.25 | 0.9→1 | Y 60 → 0, random Y | n1 + rate 6 x 0.8 s |
| floor.mesh.windy | 91911089858866 | 17x6x17 → 10x11x10 (narrows, grows tall) | 0.5 | 0.94→1 | Y -35 → 90 | n1 + rate 5 x 0.8 s |
| floor.mesh.windy2 | 4681227436 torn ribbons | 3x3x3 → 20x7x20 | 0.67 | 0.8→1 | Y -75 → 80, random | n1 + rate 5 x 0.8 s |
| floor.mesh2.* (release @0.8) | same four | same sizes | 0.2 / 0.4 / 0.6 / 0.75 | same | same | n1 once |
| KILL.Mesh.Attachment.circle | 95063569401865 band wall | 4x2x4 @y+3.19 → 14x1x14 @y-0.81 | 0.3 | 0.95→1 | - | n1 |
| KILL.Mesh.wind.wind / wind2 | 4681227436 torn ribbons | 6x2x6 Plastic white → 18x7.5x18 Neon #A5A5A5 | 0.8-1.2 / 1.2-1.5 | 0.85→1 | random 0-360, spin 2 → 0.1 | n2 each, RotAroundOrigin |
| impact.BeamWind (4 beams) | tex 85772363699785 | width 5 → 20, CurveSize 4.124 / -5.498 | 0.6 | 1 → 0.601 @0.152 → 0.939 @0.443 → 1, scale 1→2 | rolls -90, 180, +90, 0 | LE 1, 100 segments, TextureLength 59.4, speed 2 |

### 6.2 How particles and meshes share the work

- **Meshes are fast, particles linger.** Ground rings: `floor.mesh.shockwave` reaches 20 studs in 0.15 s and `windy3` 23 studs in 0.25 s. The co-located particles `floor.wind.gradient` (1.5 → 20 studs) and `circle_wind` (1 → 13±3) take 0.95 to 1.9 s. Meshes give the snap, particles give the afterglow at about the same final radius (13 to 20 studs).
- **Same final radius, staggered speed.** Floor beat finals: shockwave mesh 20, windy3 23, windy2 20, gradient 20, circle_wind 13±3, winds brush 12.8±3.5, smoke ring 16.5±2.4. Everything lands within 12 to 23 studs, so layers read as one blast.
- **The hit core is the same idea in both media.** Particle flash 133 white Br 15 (n1) + 133_orange (n2, Z -0.1), 0.1 s, 8 → 0 studs. Mesh: white spike fan 0.1 s + orange spike fan 0.2 s, both collapsing to a line. White first and on top, orange behind and twice as long.
- **The decal on the hemisphere mesh (9572542664) is the same burst art as particle #21 (10357935135).** The mesh gives that burst volume and spin (1 → 0.2), the particle gives the flat flash.
- **Opacity budget.** Wind/ring meshes start at 0.8 to 0.97 transparency. Particle haze sits at 0.9 to 0.92. Only the 0.1 to 0.2 s hit meshes and hit frames are opaque. Nothing slow is ever opaque.
- **ZOffset.** Meshes have none. Particles use only -0.2 to +1: Z +1 on the shockwave sprite and the smoke ring so they sit over the coplanar ground meshes; Z +0.1 hot cores over Z -0.1/-0.2 tinted frames; the black streak at Z -0.1 under the white.
- **Co-location.** Everything shares x -157.566, z -232.945. Offsets are deliberate: the line emitters sit 2 studs off (x -155.566), the band-wall rings start 4 to 5.5 studs above and drop (charge, KILL circle), the kill flash is 3 studs above the ground layers.
- **Beams.** The four BeamWind beams are identical copies rolled 90 degrees apart around the hit: a pinwheel of four wind slashes, not several beams stacked into one shape.
- **Release pulse.** `floor.wind2` and `floor.mesh2` replay the floor at EmitDelay 0.8 as a single larger pulse: particle lifetimes are exactly +0.8 s (gradient 0.945-1.512 → 1.745-2.312, winds 0.505-1.92 → 1.305-2.72), mesh durations +0.05 to +0.15 s.
- **Spinning carrier.** `floor.Particles.SpinModel` spins a 12x2x12 part 90 degrees over 1 s. The two ember emitters on it are LockedToPart with VelocityInheritance 1 and emit over the whole box volume (rate 20 for 0.8 s + 5), so the embers ride the spin.

---

## 7. Rules (numeric, from this effect)

1. **Give every glow a black twin.** Same texture, curves and count at LE 0 / Br 0 beside the LE 1 / Br 1 copy (`impact.Windy.Windy2.winds` #5/#6, repeated in floor, wind2 and KILL). For rings, let the black copy live about 0.15 s longer (`floor.wind.Images/circle_wind_blc` 1.2-1.9 vs `circle_wind` 1.068-1.708).
2. **One particle per hit line, not a stream.** `impact.Line.Images/Lines`: n1, speed 100, life 0.1, VelocityParallel, Rotation 90, Size 6→0 ease-out mirrored by Squash 0→5 ease-out, LE 0, Br 15.
3. **Shadow the line.** Second copy colour #000000, ZOffset -0.1, speed 150 (x1.5), life 0.14 (x1.4) (`impact.Line` #1).
4. **Hit frames: 0.1 s, opaque, overbright, not additive.** Size 8→0 (impact) or 20→0 (kill), transparency constant 0, LE 0, Br 15 to 25 on the core, Br 0.5 to 1 on tinted backers (`impact.impact.Images/133`, `KILL.Impact.*`).
5. **Order the flash with ZOffset +0.1 / -0.1 / -0.2.** Hottest white core in front, tinted red/orange copies behind (`KILL.Impact.Images/MAYBETOOTHICCKER` Z 0.1 Br 25; `Images/133` Z -0.1; `31` and `bluntHit` Z -0.2 Br 0.5).
6. **Lay sprites flat with speed 0.001.** VelocityPerpendicular + EmissionDirection Top + Speed 0.001 turns a particle into a ground decal with random Rotation -360..360 (43 of 57 emitters are VelocityPerpendicular).
7. **Haze at 8 to 10% peak opacity.** Big halos 2→8 and 7→12 studs at T 0.9→1 (`impact.Windy.14/136/68`), wind brush at T 1 → 0.918 @0.03 → 1. Stack 3 to 4 of these instead of one 50% layer.
8. **Expanding glows: 50% of final size by t 0.1, fade from 0.4.** `S8` 1.5 → 10.7 @0.1 → 20, with T 0.4 → 0.7 @0.1 → 1 (`floor.wind.gradient`). Size and fade use the same ease.
9. **Hand-key the shockwave: hold, cliff, tail.** T 0 until 0.128, 0.693±0.199 at 0.185, 0.926 at 0.648, 1 at 1; size 0.62 → 4.96 @0.167 → 10.99 (`floor.wind.Shockwave`, LE 1, Br 0.3, Z 1, life 0.201-0.356).
10. **Spread lifetime x3 to x4 on flipbooks.** One 4x4 sheet at life 0.505-1.92 plays at 8 to 32 fps across particles (`*.winds` 109440284900004). Keep flipbook fps between 6 and 42; 32 for a blood splat (0.5 s), 42 for a 0.2 s smoke puff.
11. **Short life hides empty cells.** A sheet with ~9 drawn cells of 16 at life 0.377 gives a 0.21 s puff (`winds` 88867995909352).
12. **Meshes snap, particles linger, same radius.** Ring meshes reach 20 to 23 studs in 0.15 to 0.25 s (`floor.mesh.shockwave`, `windy3`); particles reach 13 to 20 studs over 0.95 to 1.9 s (`floor.wind.gradient`, `circle_wind`).
13. **Wind and ring meshes start at 0.8 to 0.97 transparency.** Only hit meshes of 0.1 to 0.2 s are opaque (`impact.Meshes.Impact` 0.1 s white, `Impact2` 0.2 s orange).
14. **Collapse hit spikes to a line.** Spike fan 13x10.4x10.4 → 19.5x0.13x0.13 in 0.1 s; orange copy at 0.77x size and 2x duration behind it (`impact.Meshes.Impact`, `Impact2`).
15. **Release pulse = +0.8 s life.** Sustain the ground for 0.8 s at rate 4 to 7, then fire one pulse at EmitDelay 0.8 with particle lifetimes +0.8 s and mesh durations +0.05 to +0.15 s (`floor.wind2`, `floor.mesh2`).
16. **Charge rings fall and widen.** Band wall 3 → 12 studs while dropping 5.5 studs in 0.3 s, rate 6 over 0.8 s, T 0.95 → 1 (`charge.MeshPartMesh`). The kill circle does the same: 4 → 14 studs, down 4 studs in 0.3 s (`KILL.Mesh.Attachment.circle`).
17. **Use LE as a value dial, not a switch.** Here: LE 0 x29, 1 x16, 0.1 x6, -5 x4, 0.5, -1. Additive layers stay at Br 0.1 to 0.3; overbright only on LE 0 flashes.
18. **Dark specks: LE -5, Br 15, colour #FF2121, T constant 0, size 4±2 → 0, speed 5-40, drag 2, life 0.7-1.7** (`KILL.Impact.Images/20 (1)`, `LeafSpec4x4`, `LeafSpecV2.4x4`).
19. **Black smoke: Br 0, T 0.9 → 1, speed 50-70, drag 10, life 0.9-1.4** (`KILL.Impact.Fire1`, `Images/22 (2)`).
20. **Colour over life ends black.** `0 #FF0000 → 0.599 #080000 → 1 #000000` (`floor.wind.gradient` red copy); white glows go `#FFFFFF → #000000`; debris `#FFFFFF → #2C2C2C`.
21. **LightInfluence 1 only on the physical layer.** The smoke ring (`*.winds` 88867995909352, Z 1) takes scene light; wind arcs 0.55; the other 49 emitters 0.
22. **Envelope 23 to 43% of the max size, shrinking with the value.** S4 ±3.481 on 12.8; S6 ±4.689 on 10.9; S14/S18 set envelope = value below the envelope so size never goes negative (`floor.Particles.SpinModel.Part.7`, `KILL.Impact.Images/20 (1)`).
23. **Off-centre art + rotation = orbit/scatter from one card.** A dot at the bottom edge (12386382494) with Rotation ±360 and RotSpeed ±100 on a spinning LockedToPart box (`floor.Particles.SpinModel`, rate 20 x 0.8 s + n5).
24. **Arrange beams radially.** Four identical wind beams rolled 0/90/180/270 degrees around the hit, width 5 → 20, peak opacity 0.4 at 15% of length, 0.6 s (`impact.BeamWind`).
25. **Share art between mesh and particle.** The hemisphere decal 9572542664 is the same burst as particle `impact.impact.Imag#######` (10357935135); orange #FF742F mesh matches #FF6E26 particles.

### Contrast with the builder's habits

| Builder habit | This effect |
|---|---|
| Static single-image sprites | 24 of 57 emitters are 4x4 OneShot flipbooks at 6 to 42 fps |
| LightEmission 1 everywhere | 29 emitters LE 0, 16 LE 1, the rest 0.1, 0.5, -1, -5; black twins at Br 0 |
| 2 to 3 key curves | hand-keyed 4 to 5 key curves with envelopes on every key; generated eases of 11 to 20 keys |
| Continuous sprite streams for lines | one squashed streak per hit plus a black shadow copy |
| Many beams stacked for one shape | 4 beams total, rolled 90 degrees apart to make a pinwheel; meshes do the shapes |
