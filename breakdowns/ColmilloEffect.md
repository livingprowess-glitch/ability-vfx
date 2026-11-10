# ColmilloEffect

Largest script in the system (4,532 lines) but only ~250 lines of real logic: the rest is machine-exported mesh
tween boilerplate, repeated once per mesh layer. 443 instances: 290 emitters, 32 mesh layers, 22 beams, 1 trail,
1 highlight. No sounds, no lights, no post-effects of its own (audio is played elsewhere, see Gaps).

## 1. What the player sees

A caster-anchored multi-phase sword cutscene: a 1-second storm of curved slash arcs fills a 20-stud zone 26 studs in
front of the caster while the caster flurries 13 arcs around their own body; everything then freezes in slow motion
for 1.4 s while a single blade arc crawls forward, snaps through, and the zone detonates in one large burst with a
contrast flash. Category: **slash + cutscene (multi-hit AoE with time-stop hold)**.

## 2. Timeline

All times are seconds from `Fire`. The whole thing is a flat list of `task.delay` blocks at fixed offsets (not a
chain of waits), each of which first re-checks that the caster still carries the ability's "active" status tag and
otherwise destroys every template (interrupt safety).

| t | What fires | Values |
|---|---|---|
| 0 | Range gate | Skip everything if caster is > 450 studs from the local character (or camera if no character). |
| 0 | Template prep | Clone the template folder (never parented itself), recolour it with the caster's energy colour (`SetVFXColor`), compute an HDR variant = colour x 2 for decals. Clone the `Spinning` hand part twice, weld to left and right arm (weld offset 1.195 studs down the arm = at the hand), recolour. |
| 0.55 | World lock | Pivot the still-unparented folder to the caster's root CFrame, then parent three sub-models to `workspace.Debris`: speed-line model (life 5 s), storm model (4 s), finisher model (4 s). Everything is locked to where the caster stood at 0.55 and never follows afterwards. |
| 0.783 | **Phase 1: storm starts** | All storm emitters `Enabled = true` (66 emitters, rate 6-300). 13 beam arcs, one every 0.075 s (0.975 s total), each at the zone centre with a random 3-axis orientation, life 0.2 s, spun 179 degrees about its Y over 0.2 s Linear. 6 ground ring sets every 0.15 s (random yaw, on the ground plane). 6 sphere pulses every 0.15 s (random orientation, zone centre). |
| 0.8 | Shake 1 | `ScreenShakeDT` Intensity 40, Duration 0.9 s, only if local character within 80 studs. Ends at 1.7, i.e. on the freeze. |
| 0.8-1.4 | Caster flurry A | 7 beam arcs every 0.1 s at the caster: root CFrame x Angles(-75 deg, random -65..10 deg, 0), spun +179 deg about Z in 0.2 s. Each also emits a crescent particle burst (7 emitters) and fires a 4-layer mesh ring set (0.5-1.0 s). |
| 0.9-1.4 | Caster flurry B | 6 beam arcs every 0.1 s, mirrored: Angles(-85 deg, random 5..45 deg, -115 deg), spun -179 deg. Same particle burst and mesh set. Interleaves with flurry A, so the caster throws an arc every 0.05-0.1 s from alternating sides. |
| 1.733 | **Phase 2: freeze** | Storm emitters: `TimeScale = 0.025` and `Enabled = false` (live particles keep hanging at 1/40 speed, nothing new spawns). 3 beam arcs appear and rotate 179 deg over 2.5 s (72 deg/s instead of 895 deg/s). One ground ring set and one sphere run a 3-stage track: 0.1 s pop, 1.4 s slow creep, 0.5 s release. |
| 2.133 | Caster cut starts | Ring set at caster root (0.5-1.0 s). Speed-line beams Brightness 0 -> 3 over 0.2 s and their 17 emitters enabled. Blade arc part (4 beams + trail + 12 emitters) placed 5.8 studs behind the caster, moved to 4 studs behind in 0.1 s; its emitters enabled, then `TimeScale = 0.02` after 0.2 s. |
| 2.15 | Foot burst | 70-emitter launch burst at the caster's feet, parented for 3 s, one `Emit(EmitCount)` each. |
| 2.233 | Slow-motion | Blade trail enabled. Speed-line beams `TextureSpeed` -5.6 -> -0.6 over 0.2 s; speed-line emitters `TimeScale = 0.02`. Blade arc starts a 2.7 s Linear tween toward a point 10.9 studs in front of the caster (14.9 studs of travel = 5.5 studs/s crawl). |
| 2.5-3.1 | Hand charge | Hand emitters on (8 per hand). 5 small ring sets per hand every 0.15 s, 0.3 s each, random yaw. |
| 3.033 | Snap | Blade emitters back to `TimeScale = 1`, trail lifetime set to 0.1 s, crawl tween cancelled and the remaining ~10.5 studs covered in 0.1 s. Speed-line beams `TextureSpeed` -> -5.6 and Brightness -> 0 over 0.5 s Quart Out; their emitters off. |
| 3.083 | Blade fade | Blade emitters off 0.05 s later; beam widths -> 0 in 0.1 s; beam transparency faded in 26 steps of 0.008 s (0.2 s). |
| 3.133 | Freeze release | Third stage of the frozen ring set and sphere starts (0.3-0.5 s Exponential Out). The 3 slow arcs collapse (width -> 0 in 0.1 s, 16-step fade). |
| 3.15 | Unfreeze | Storm emitters `TimeScale = 1` (hanging particles finish their last few ms and vanish), hand emitters off. |
| 3.167 | Finisher line | One 21-stud streak flash at the zone centre (1 particle, life 0.5 s, shrinks to 0 by 7% of life... a 35 ms impact line). |
| 3.417 | **Phase 3: detonation** | Shake Intensity 75 for 0.25 s + `ContrastFlash`. 95 finisher emitters emit. 10-layer mesh set at the zone, 0.45-1.4 s. |
| 4.55 | Cleanup | Storm and finisher models destroyed (0.55 + 4). |
| 5.0-5.55 | Cleanup | Template folder (5.0), speed-line model (5.55) destroyed. Each emitted mesh destroys itself 0.9 s after its last tween stage ends. |

Total: 0.78 s of pure wind-up (animation only), 0.95 s storm, 1.42 s hold, detonation at 3.42 s, tail to ~4.8 s.
The offsets 0.783, 1.733, 2.133, 3.167 are multiples of 1/60 s: they were read off animation keyframes at 60 fps
(47, 104, 128, 190 frames), which is why they are not round numbers (inferred).

## 3. Camera, screen and lighting

| t | Effect | Numbers | Why |
|---|---|---|---|
| 0.8 | Shake | Intensity 40, 0.9 s, 80-stud gate | A long medium shake spanning exactly the storm. It is a rumble, not a hit: lower intensity, long duration. It ends at the freeze, so the stillness of the hold reads by contrast. |
| 1.733-3.15 | No camera effect | - | The hold is sold by slow motion in the particles, not by the camera. Stillness after 0.9 s of rumble is the effect. |
| 3.417 | Shake | Intensity 75, 0.25 s | Nearly 2x the intensity, under 1/3 the duration: the single impact frame. Short so that it does not smear the read of the burst. |
| 3.417 | Contrast flash | default parameters | One-frame value spike on the detonation, the only screen-colour event in 3.4 s, so it is unmistakably "the hit". |

There are no PointLights. Brightness comes from emitter `Brightness` 15-55 with negative `LightEmission` on the
coloured cores (see section 5), which keeps saturated colour instead of washing to white.

The detonation shake has a bug: its distance condition tests the truthiness of a magnitude (always true), so every
client inside the 450-stud outer gate gets the 75-intensity shake. The storm shake uses the correct 80-stud gate.

## 4. Mesh VFX

Every mesh layer is driven by an exported data table, one row per stage: target `Size`, target `Transparency`,
`Delay`, `Lifetime`, easing, an `Offset` CFrame and a `Rotation` CFrame (applied as `start * Offset * Rotation`),
target `Color`, and for decal-carrying parts a `ScalePercentage` (SpecialMesh scale = Size x that). Stages overlap
by 0.1 s: the next stage starts `Lifetime - 0.1` after the previous one, which hides the velocity discontinuity
between two eased tweens. The mesh is destroyed 0.9 s after the final stage ends.

Mesh ids by role (shapes inferred from proportions and use):

| Mesh id | Role | Notes |
|---|---|---|
| 4681227436 | wide short ring / crown | Used twice per ground set at two sizes and yaws 90 deg apart so the two never line up. |
| 5922911630 | flatter ring | Third ring of the ground set. |
| 5787412714 | swirl ring, caster sets | Start 8.4 x 2.5 x 8.9, grey #7d7d7d, start transparency 0.55-0.9. |
| 15686256212 | double-sided ring | Start 5 x 2.6 x 5. |
| 79093649282943 | tall double-sided swirl | Start 7 x 7.9 x 7; the only layer that grows more in height than width. |
| 8418190596 (SpecialMesh) + decal tex 7555875456 | textured swirl shell | Part is invisible; the decal carries the look. Decal colour is HDR. |
| 8501563708 (SpecialMesh) + decal tex 17433811584 / 10269759573 / 125292877384397 | decal carrier for flat slash/ring textures | Scaled non-uniformly, see below. |
| 18739246604 (SpecialMesh) + decal tex 132618291249051 | vertical pillar decal | Finisher only. |
| 3454554153 | flat double-sided disc | Finisher ground discs, coloured. |
| 4729380505 | sphere, Glass material, with a Highlight child | Pulse sphere, see flaw note. |

All MeshParts are Neon, colour grey #a3a2a5 / #afafaf / #979599 (white-ish so that a later recolour reads as tint),
start transparency 0.2 (zone rings) to 0.9 (caster swirl).

### 4a. Zone ground ring set (storm, x6, every 0.15 s)

| Layer | Start size | End size | Offset | Rotation | Time, easing | Transparency |
|---|---|---|---|---|---|---|
| a (ring) | 9.9 x 4.8 x 9.9 | 50 x 12.4 x 50 | +1.05 up | 179.5 deg yaw | 0.5 s Exponential Out | 0.2 -> 1 |
| b (ring, pre-yawed 90) | 19.6 x 10 x 19.6 | 50 x 10.1 x 50 | +2.85 up | 179 deg yaw | 0.5 s Exponential Out | 0.2 -> 1 |
| c (flat ring) | 10 x 3.6 x 10 | 50 x 9.2 x 50 | +2.61 up | -178.5 deg yaw (counter) | 0.5 s Exponential Out | 0.2 -> 1 |
| d (decal slash plane) | scale 0.12 x 0.18 x 0.18 | scale 0.27 x 0.9 x 0.9 | +0.79 on local X | -37 deg roll, 180 flip | 0.5 s Exponential Out | decal -> 1, colour -> HDR caster colour |

Why these numbers:
- **Size**: 5x radial growth (10 -> 50) but only 1-2.6x in height. The ring must end wider than the 20-stud storm
  zone (50 studs = 2.5x the zone) so its edge passes through and beyond the action; keeping height low makes it read
  as a ground shockwave, not a dome.
- **Rotation**: each ring turns about half a revolution while it expands, and ring c turns the opposite way.
  A uniformly scaled ring looks like a zooming texture; a half turn makes the mesh's ribs sweep sideways, which reads
  as swirling wind. Counter-rotation of one layer breaks the "single rigid object" look.
- **Position**: the three rings lift 1-2.9 studs as they grow, to different heights, so the stack fans out
  vertically instead of z-fighting in one plane.
- **Easing**: Exponential Out puts ~90% of the growth in the first 30% of the time (0.15 s), then the ring coasts
  while fading. Fast-then-coast is the house shockwave curve.
- **Cadence**: a new set every 0.15 s with 0.5 s life means 3-4 sets are alive at once, each at a random yaw, so the
  ground never shows a repeated pattern.

### 4b. Sphere pulse (storm, x6, every 0.15 s)

17 -> 29 studs in 0.3 s **Bounce Out**, then 29 -> 0.1 in 0.3 s Exponential Out starting at 0.2 s. Bounce gives two
or three visible rebounds at full size (a "throb") before the collapse; total 0.5 s. The sphere is the only layer
that contracts, which gives the zone an inhale between outward rings.

### 4c. Caster swirl set (flurries x13, at caster root for the cut x1)

| Layer | Start size | End size (flurry / cut) | Offset | Time, easing |
|---|---|---|---|---|
| a swirl ring | 8.4 x 2.5 x 8.9 | 14.1 x 3.7 x 14 / 16.1 x 7.2 x 18 | (-2.4, +1.8, +0.1) | 0.5 s Exponential Out |
| b ring | 5 x 2.6 x 5 | 24.9 x 7.9 x 24.8 / 28.9 x 7.7 x 28.8 | (-1.0, +0.8, -2.2) | 0.6 s Exponential Out |
| c tall swirl | 7 x 7.9 x 7 | 20.2 x 5.3 x 20.9 / 24.2 x 6.5 x 22.9 | (-1.9, -0.5, -1.2) | 0.5 s Exponential Out |
| d decal shell | scale 3 x 6 x 3 | scale 3.4 x 5 x 3.5 / 5 x 10 x 5.1 | (-1.0, +0.2, -0.6) | 1.0 s Exponential Out |

Each layer drifts 1-3 studs in a different direction and yaws 168-180 deg, with small tilts (-6.9 deg pitch, 5.3 deg
roll on layer a). Different lifetimes (0.5 / 0.6 / 0.5 / 1.0) make the stack peel apart: the textured shell outlives
the hard rings by 0.4-0.5 s and becomes the residue. The set is oriented from the beam arc's CFrame rotated 90 deg
about X, so the rings lie in the plane of the slash. The single "cut" version is 15-20% larger and starts more
opaque (0.4-0.55 instead of 0.6-0.9) because it plays alone during the hold and must carry the frame by itself.

### 4d. Freeze ring set (one, 3-stage)

| Stage | Size (ring a) | Transparency | Time, easing | Purpose |
|---|---|---|---|---|
| 1 | -> 40 x 12.4 x 40 | -> 0.85 | 0.1 s Linear | Pop to near-full size instantly. |
| 2 | -> 60 x 12.4 x 60 | -> 0.9 | 1.4 s Linear, starts at 0.1 | 14 studs/s creep: the "frozen" ring is still alive, barely. |
| 3 | -> 75 x 12.4 x 75 | -> 1 | 0.5 s Exponential Out, starts at 1.4 | Release, synchronised with the detonation. |

The decal layer does the same with 8 -> 10 -> 11 stud scale and transparency 0.2 -> 0.9 -> 1; the sphere does
27 -> 35 (1.35 s) -> 0.1 (0.3 s). A slow Linear middle stage between two fast stages is the mesh equivalent of the
particle `TimeScale` trick: it makes "time is nearly stopped" legible on geometry.

### 4e. Hand ring set (x5 per hand, every 0.15 s)

Five layers start 1-2 studs wide and reach 13-14 x 4.6-6.3 x 13-14 in 0.3 s Exponential Out, no positional offset,
yaw 168-180 deg, random yaw per spawn. 7-14x growth in 0.3 s at the hand: a charge tell that is larger than the
character (14 studs) so it is visible from the default camera distance.

### 4f. Detonation set (one, 10 layers)

| Layer | End size | Offset | Rotation | Time, easing | Notes |
|---|---|---|---|---|---|
| a ring | 55 x 12 x 55 (from 2) | +2 | 175 deg yaw | 1.4 s Exponential Out | 27x growth |
| b ring | 57 x 12 x 57 (from 3.9 x 2) | +3.7 | 175 deg yaw | 1.2 s | |
| c flat ring | 44.6 x 9 x 43.3 (from 2 x 0.7) | +3.1 | 72 deg yaw | 1.2 s | different twist amount |
| d disc | 51 x 2 x 51 (from 1) | +0.95 | 79 deg yaw | 0.45 s **Quart Out** | colour -> caster colour; starts HDR-opaque |
| e disc | 59 x 2 x 59 (from 1.6) | -2.5 | 79 deg yaw | 0.45 s Quart Out | colour -> white |
| f, g decal planes | scale 0.31 x 0.7 x 0.7 and 0.47 x 1.05 x 1.05 (from 0.04 x 0.1) | +1.43 local X | -49 deg / +85 deg roll | 1.2 s | two crossed slash decals |
| h pillar decal | scale 0.06 x 0.024 x 0.06 (from 0.001 x 0.008) | -3.3 | none | 1.0 s | vertical flash, widens 60x, 3x taller |
| j decal plane | scale 0.4 x 1.4 x 1.4 | +0.54 local X | 60 deg roll | 1.0 s | |
| k decal plane | scale 0.22 x 1.2 x 1.2 | -3.17 local X | none | 0.7 s | HDR caster colour |

Two timing groups: thin flat discs finish in 0.45 s (the fast leading edge of the blast, Quart Out so they are
slightly less front-loaded than the rings) while the tall rings take 1.2-1.4 s (the body that lingers). One disc
moves up 0.95, the other down 2.5, so they separate into two sheets. Ring twist is 175 deg for the big rings but only
72-79 deg for the flat layers: different angular speeds again prevent a rigid look.

## 5. Particle stack

Colours below are the template blue (#2b36ff); at run time everything is recoloured to the caster's colour.
Emitters carrying a `BlackGradient` attribute become colour -> half-dark at 0.8 -> black at 1.0 over particle life.

### Storm zone (66 emitters; all switched on as continuous emitters for 0.95 s)

| Role | Count | Texture (flipbook) | Rate | Lifetime | Speed / Drag | Size | Transparency | LE / Brightness | Orientation, ZOffset | Why |
|---|---|---|---|---|---|---|---|---|---|---|
| Dark core flipbooks | 5 | 13712001094, 14721383428, 13830994797 (4x4, 32 fps one-shot) | 25 | 0.15 | 0.1 / 0 | constant 15, or 6.6 -> 25.7 | 0 | 0 / 25 | VelocityPerpendicular, +1, RotSpeed -30 | The dark, colour-to-black centre gives value contrast so the bright arcs read against any background. |
| Slash arcs | 8 | 12817881196, 16695093349, 17546147624, 89721091901462, 17087191375, 13603608421 (4x4 / 8x8) | default-25 | 0.1-0.2 (one 0.23-0.4) | 0.05-0.09 / 0 | 2 -> 20 or 0 -> 12.5 @5% -> 10.5 | 0 -> 1 | -1 to -20 / 15-35 | VelocityPerpendicular with 180-360 spread, RotSpeed +-400..1000, LockedToPart, +1..+2 | Near-zero speed with 360 spread means "random 3D orientation in place". Negative LightEmission with Brightness 15-35 gives a solid, saturated HDR slash rather than an additive white one. |
| Thin cuts | 6 | 17640372797 (4x4), 17273384113 | default | 0.05-0.1 | 0.05 / 0 | 0 -> 8.5 @20% -> 0 | 0 -> 1 | -25..-35 / 15-25 | VelocityParallel, Squash -1.5 or 0.56 -> 0.26 | 50-100 ms needles; Squash stretches them into lines. They are the high-frequency layer. |
| Wind sheets | 10 | 16790494145, 15011468690, 18320813604, 10859315454, 18320826973, 18320801208, 17611701905 | default | 0.1-0.5 | 0.01-0.08 / 6.5-10 | 0 -> 28 or 8.5 -> 21 | 1 -> 0.93 -> 1 | 1 / 1 | VelocityPerpendicular, +1.2..+4.3 | Peak opacity only 6-7%: five near-identical emitters with five different textures stack into a soft volume without any one sprite being recognisable. |
| Core glow | 2 | 448862775 | default | 0.05 | 0.07 | 8.4 -> 21 | 0 -> 1 | 0 or -1 / 5-30 | FacingCamera, ZOffset -2 | 50 ms flicker pushed behind the arcs (negative ZOffset) so it back-lights them. |
| Sparks | 4 | 10213978205 | default | 0.1-0.4 | 25-130 / 5-10, gravity -6..-15 | 0.4-2.5 -> 0 | 0 | -15 / 25 (two at Brightness 0 = black sparks) | two FacingCamera with RotSpeed +-400, two VelocityParallel | Paired bright and black sparks of the same motion: black ones read on bright backgrounds, bright ones on dark. |
| Triangle shards | 1 | 15251643948 (4x4) | default | 0.5-1.0 | 30-102 / 8 | 0.57 -> 0 | 0 | -5 / 15 | Disc shape, RotSpeed +-300 | The only 1 s lifetime in the storm: residue that outlives each arc. |
| Radial streaks | 1 | 16009847884 | default | 0.1-0.34 | 222-266 / 55 | 0 -> 3.9 @20% -> 0 | 0 | -1 / 25 | FacingCameraWorldUp, Squash -3 -> 3, ZOffset 5 | Speed 240 with drag 55 travels ~4 studs and stops: an instant star-burst. |
| Ground rings | 13 | 15825676974, 11623264026, 15269685466, 8048608283, 16431771159, 17052235477, 17506220428, 15726457027, 17085222506, 9413803108, 12936922345 | default-8 | 0.1-2.3 | ~0 (one 11) | 0 -> 25-49 | mostly 1 -> 0 -> 1, several capped at 0.78-0.94 | 1 / 0.08-8, dark ring -4 / 25 | VelocityPerpendicular on a ground-level attachment | Flat rings on the ground plane, 25-49 studs across a 29-stud floor part: they deliberately overshoot the zone. |
| Ground disc sprays | 4 | 12893271073 (4x4), 12937491569 (2x2), 18333908081 | 30-200 | 0.05-0.3 | 51 or 282 / 0-88 | 5.9-18 | 0 | -2..-6 / 10-25 | DiscSurface shape | Rate 200 at life 0.1 keeps ~20 alive: a constant flicker across the floor. |
| Dust and smoke | 9 | 15603834836, 15569522522 (8x8), 15602659755, 15154476954, 15021706755, 12041052304, 9796475445, 16721564562, 10172925991 | 45-300 or default | 0.3-2.0 | 23-194 / 3-9 | 0 -> 5-84 | peak 0.67-0.93 | 1 / 0.03-0.4 | FacingCamera smoke, VelocityPerpendicular wind discs with RotSpeed 100-655 | Brightness 0.03-0.4 on additive smoke keeps 300 particles/s from blowing out. Wind discs up to 84 studs set the outer silhouette. |

### Caster arc burst (7 emitters, fired 13 times)

One crescent flipbook (17087191375, 4x4, size 10, life 0.25, RotSpeed -255, LE -2, Brightness 8), two black
crescents under it (14453713254, 6 -> 13.6, RotSpeed -1255, colour black, Brightness 12), a second coloured arc
(9181472195, size 12, life 0.15, RotSpeed -360) and four wind discs (15602659755, 15021706755, 15154476954,
15556129057; 10-23 studs, Brightness 0.01-0.07, RotSpeed 120-888). All zero speed, `EmissionDirection = Bottom`,
VelocityPerpendicular: the sprite lies in the part's plane and the arc motion comes entirely from `RotSpeed`.
Black under colour again supplies the dark edge.

### Speed lines between caster and zone (17 emitters, on from 2.133 to 3.033)

Stretched streaks (8415143764, 1315202524, 9544366974, 15540697602, 15702859837, 11762072190, 95346267583774) with
Disc shape, VelocityParallel, speed 55-255, life 0.1-0.5, `Squash` ramping to +3 (lengthens along travel), in four
colours: near-black (#080808, #0d0d0d, #121212), white, caster colour, and one red accent (#ff2407, left out of the
recolour only if tagged; otherwise recoloured). Plus 5 perpendicular wind rings at speed 50-155 (15833134916,
15825676974, 12385813444, 11820076505, 15825614984). They are switched to `TimeScale = 0.02` 0.1 s after starting:
the lines appear, then hang in the air.

### Foot burst (70 emitters, one-shot at 2.15)

Impact flipbooks `hitFast`/`hit` (13778611432 and 16125610617, 4x4, life 0.05-0.3, 2-3 -> 10-15 studs, 1 -> 0 -> 1),
flares (11644211384, 16892252495, 10598374841, 11639137897, 16892305780; life 0.05-0.3, Squash 0.25-0.5), wind
(15833134916, 11820076505, 15602659755; `TimeScale` 0.7-0.87 baked in), ground shock (15314730915, 16599202420),
sparks with gravity -20..-41 (9563725311, 15431912045, 8030760338), dust (15603834836, 14475659881, 14945509165 with
life up to 4.4 s at Brightness 0.01-0.1). It is a complete small impact effect reused as a launch puff.

### Blade arc emitters (12, continuous then slowed)

Flipbook shock (15348256154, speed 26-86, VelocityParallel, LE -15), burst (14855970112, Brightness 75), flare,
hit flipbooks (13778611432 at LE -1 / -4, Brightness 25-35), line (15311758625, speed 35.8, Brightness 55). After
0.2 s they drop to `TimeScale = 0.02`, so the first 0.2 s of particles stay frozen around the blade for the crawl.

### Hand aura (8 per hand, continuous 2.5-3.15)

Spinning dark cores (13830994797, 14721383428; size 5-6, life 0.25, RotSpeed -777/-787), crescent (17085222506,
RotSpeed 999, LE -4, Brightness 45), three shock rings (16716936410, 16725766613 8x8, 17388365888; RotSpeed 999,
Brightness 5-55), grey swirl (9701650174, RotSpeed 1666, baked `TimeScale` 0.7), radial streaks (16009847884,
speed 200, drag 55). RotSpeed near 1000 deg/s on 5-9 stud sprites is what makes the hands "spin".

### Detonation (95 emitters, one-shot at 3.417)

Same recipe as the storm scaled 1.25-1.7x, all layers at once: glows 10.5 -> 26; arcs 2.5 -> 25; wind 0 -> 35;
crescents 0 -> 31; impact flipbooks 16 -> 81 and 15 -> 73 (`hitFast`, life 0.3-0.4); a 96-stud "roar" ring
(8048608283, life 0.1, 5 particles); a 144-stud camera-facing flash (16431771159, life 0.11-0.14, 1 particle);
rings 36-58 studs, several with life 1-2 s at transparency 0.72-0.93 as residue; sparks at 181-319 studs/s with drag
12 (travel ~20 studs) and gravity -7..-19; 25 line streaks at 12-319 studs/s; 20 "exploding" needles at 116-319;
triangle shards; smoke flipbook (11515493609, 8x8, speed 65-121, Brightness 0.02). Largest sprite is 7x the zone
size, shortest life 0.05 s, longest 2 s: one frame of white-out, then 0.3-0.6 s of structure, then 1-2 s of faint
rings.

## 6. Beams, trail, sound, scripting

### Beam arc (the main slash read)

Each slash is an invisible part with two attachments 22.8 studs apart and four stacked Beams between them, all with
`CurveSize0 = -17.56`, `CurveSize1 = +17.56` (a strong S/arc bend, ~77% of the chord), 40 segments,
`TextureSpeed = 0`:

| Layer | Width | Texture | Brightness / LE | Transparency along length | ZOffset |
|---|---|---|---|---|---|
| Middle | 2.75 | 85826647132789 | 9 / 1 | 0 | -0.003 |
| Background 1 | 4.95 | 85826647132789 | 5 / 0 | 1 -> 0 at 7% | -0.004 |
| Background 2 (disabled) | 6.05 | 85826647132789 | 5 / 0 | 1 until 12%, 0 from 15% | -0.005 |
| Tail | 2.75 -> 3.85 | 136957442943690 | 5 / 0 | 1 until 18%, 0 at 38-80%, 1 at end | -0.006 |

Why: one additive hot core, wider non-additive colour layers behind it stepped back by 0.001 studs each so the sort
order is deterministic, and staggered transparency starts (0%, 7%, 12%, 18%) so the arc's leading end tapers to a
point instead of ending in a square cut. The colour sequence runs caster colour -> black over the last 2% of the
length, giving a dark tip. The arc has no texture scroll: its motion is the part itself rotating 179 degrees in
0.2 s (895 deg/s), which sweeps the curved beam through a half-disc. In the freeze the same part rotates 179 degrees
in 2.5 s.

### Speed-line beams

Six beams, width 15, 90 segments, texture 16892453445 (length 0.875), `CurveSize -3 / +7`, colour dark grey #343434
with LightEmission 1, transparency 1 -> 0.41 at 73% -> 1, laid along the 30-stud lane from caster to zone. They
start at Brightness 0 and are tweened to 3: Brightness, not Transparency, is the fade control (one number instead of
rebuilding a NumberSequence). `TextureSpeed` -5.6 -> -0.6 -> -5.6 is the slow-motion control for a beam.

### Trail

One Trail on the blade arc: Brightness 15, texture 77616649590028, `WidthScale` 1 -> 0, `MinLength` 0, enabled
0.1 s after the blade appears (so the initial 0.1 s placement move does not draw a streak) and its `Lifetime` cut
to 0.1 s at the snap so the 105 studs/s finish leaves a ~10 stud tail rather than a full-length smear.

### Sound

None in this module. See Gaps.

### Scripting techniques

1. **Pivot once, clone many.** The template folder is cloned but never parented. At 0.55 it is pivoted to the
   caster; from then on every sub-part cloned out of it already has the right world CFrame. No per-clone offset maths.
2. **Flat schedule with a guard.** Eleven `task.delay` blocks at absolute offsets, each starting with "is the
   ability still active on the caster, else destroy all templates". An interrupted cast stops spawning within one
   block. Absolute offsets cannot drift the way chained waits do.
3. **Time-stop by `TimeScale`.** `TimeScale = 0.02-0.025` plus `Enabled = false` freezes live particles for the hold;
   restoring 1 lets them finish. The beams get the same treatment through `TextureSpeed`, the meshes through a slow
   Linear middle stage, the travelling blade through a long tween that is cancelled and replaced by a 0.1 s one.
4. **Data-driven mesh tracks** exported from an authoring plugin (each mesh also carries the track as a JSON
   attribute). Good idea, bad delivery: the player code is duplicated inline 32 times (~85 lines each) instead of one
   function.
5. **Random orientation by passing degrees as radians.** `CFrame.Angles` is fed `math.random(-360, 360)` directly.
   The result is still a uniformly random-looking rotation, so it works, but it is an accident.
6. **Manual beam fade.** Beam transparency is faded by rebuilding the NumberSequence each step, pushing every
   keypoint toward 1 (16 or 26 steps of 6.7-8 ms).

Fresh generic versions of the reusable parts:

```lua
--!strict
local TweenService = game:GetService("TweenService")

export type MeshStage = {
	size: Vector3,
	transparency: number,
	lifetime: number,
	delay: number?,
	style: Enum.EasingStyle,
	offset: CFrame?, -- applied in the mesh's own space
	spin: CFrame?, -- extra rotation reached by the end of the stage
	color: Color3?,
}

-- Plays a list of stages on one mesh. Stages overlap by `blend` seconds so easing seams do not show.
local function playMeshTrack(mesh: BasePart, stages: { MeshStage }, blend: number)
	task.spawn(function()
		for _, stage in stages do
			if not mesh.Parent then
				return
			end
			if stage.delay and stage.delay > 0 then
				task.wait(stage.delay)
			end
			local goal: { [string]: any } = {
				Size = stage.size,
				Transparency = stage.transparency,
				CFrame = mesh.CFrame * (stage.offset or CFrame.identity) * (stage.spin or CFrame.identity),
			}
			if stage.color then
				goal.Color = stage.color
			end
			TweenService:Create(mesh, TweenInfo.new(stage.lifetime, stage.style, Enum.EasingDirection.Out), goal):Play()
			task.wait(math.max(stage.lifetime - blend, 0))
		end
		task.wait(blend + 0.5)
		mesh:Destroy()
	end)
end

-- Hold live particles almost still, then release them.
local function setParticleTime(root: Instance, timeScale: number, keepEmitting: boolean)
	for _, item in root:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.TimeScale = timeScale
			item.Enabled = keepEmitting
		end
	end
end

-- A curved beam part swept through an arc: the rotation IS the slash motion.
local function sweepArc(arcTemplate: BasePart, at: CFrame, axis: Vector3, degrees: number, seconds: number)
	local arc = arcTemplate:Clone()
	arc.CFrame = at
	arc.Parent = workspace
	local goal = at * CFrame.fromAxisAngle(axis, math.rad(degrees))
	TweenService:Create(arc, TweenInfo.new(seconds, Enum.EasingStyle.Linear), { CFrame = goal }):Play()
	task.delay(seconds, arc.Destroy, arc)
end
```

Note that a single CFrame tween takes the shortest path, so keep one sweep under 180 degrees (the source uses 179).

## 7. Why it works, what to steal, flaws

Why it works:
- **Three densities.** Storm = many small short events (13 arcs at 13 Hz, rings at 6.7 Hz, 66 continuous emitters).
  Hold = almost nothing moving. Detonation = everything at once. The contrast between phases carries the ability; no
  single layer is remarkable.
- **The hold is engineered on every layer type**: particles (TimeScale), beams (TextureSpeed), meshes (Linear creep
  stage), movers (2.7 s tween cancelled at 0.8 s), camera (no shake). One consistent idea applied five ways.
- **Camera effects bracket the phases**: 0.9 s rumble for the storm, silence for the hold, 0.25 s spike + flash for
  the hit.
- **Overshoot the hit zone.** Zone 20 studs; rings end at 50-75; largest sprites 96-144. The outer silhouette is
  2.5-7x the damage area.
- **Dark with bright.** Every bright coloured layer has a black or colour-to-black partner (dark flipbook cores,
  black crescents, black sparks, dark beam tips).

Flaws:
1. The two hand parts welded to the arms are never destroyed: only their emitters are disabled at 3.15. Each cast
   leaves two parts with 8 emitters and a weld on the character. On interrupt they are not cleaned either.
2. One caster-side particle burst (7 emitters, at 2.133) is emitted on the unparented template, so it never renders.
3. Detonation shake ignores distance (truthiness bug). 75 intensity at 400 studs is wrong.
4. 4,300 lines of duplicated mesh player. One function plus 32 data rows would be ~200 lines.
5. `SetVFXColor` does not touch the Highlight on the pulse sphere, and the sphere's part transparency is set to
   values above 1 (5, 10, 15). Whether that layer renders at all could not be verified from the extract.
6. Effect is world-locked at 0.55; if the server moves the caster afterwards (knockback, root motion) the hand and
   caster-side layers follow but the zone, lane and blade do not.
7. No per-effect quality scaling: about 450 emitter activations and 100+ mesh tweens for one cast.

### Rules

1. Schedule phases with absolute `task.delay` offsets taken from animation keyframes (frames / 60), and guard every
   block with an "ability still active" check that destroys templates on failure.
2. Give a multi-hit ability three densities: busy, still, single big hit. Make the still phase at least as long as
   the busy phase (here 1.42 s vs 0.95 s).
3. To freeze: emitters `TimeScale` 0.02-0.025 with `Enabled = false`; beams `TextureSpeed` to ~10% of normal; meshes
   on a Linear stage 10-15x longer than their pop stage; movers on a tween 25-30x slower than their finish speed.
4. Build a slash from a curved multi-layer beam (CurveSize about 75% of chord, 3-4 widths at 1x / 1.8x / 2.2x,
   ZOffset steps of 0.001, staggered transparency starts) and animate it by rotating its part just under 180 degrees
   in 0.2 s.
5. Expanding rings: 5x radial growth for repeating rings, 25x+ for the finisher; Exponential Out; 0.3-0.5 s for
   repeating, 1.2-1.4 s for finisher body with 0.45 s Quart Out thin discs leading; rotate each ring 70-180 degrees
   during the growth and counter-rotate one of them; lift each to a different height.
6. Stagger lifetimes inside a mesh set (0.5 / 0.6 / 0.5 / 1.0) so layers separate.
7. Size the outer layers 2.5x the hit zone or more.
8. Pair every saturated bright layer with a black twin; use negative LightEmission with Brightness 15-35 for solid
   coloured cores and LightEmission 1 with Brightness <= 1 for wind and smoke.
9. Shake long-and-medium for a barrage (40 for 0.9 s), short-and-hard for the hit (75 for 0.25 s), and gate both by
   distance (80 studs here).
10. Fade beams with `Brightness` or width tweens before reaching for per-step transparency sequences.

### Anti-patterns seen

- Inline-exported tween code per mesh instead of one track player.
- Parts welded to the character with no cleanup path.
- Emitting on instances that are not in the DataModel's rendered tree.
- Distance checks written as `if magnitude then`.
- Degrees passed where radians are expected.

## Gaps

- No Sound instances or `PlaySound` calls in this module; the audio for this ability is fired elsewhere (not in
  group A's extract).
- Mesh shapes are inferred from sizes and usage; no mesh geometry in the extract.
- The Glass sphere with Highlight and part transparency > 1: actual rendered look unknown.
- Default parameters of `ContrastFlash` and the units of `ScreenShakeDT` intensity live in the dispatcher (another
  session's scope).
