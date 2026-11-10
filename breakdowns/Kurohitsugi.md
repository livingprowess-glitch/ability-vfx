# Kurohitsugi

**What the player sees.** The caster charges for about 1.9 s inside a violet glitch aura while four dark orbs arc out to the corners of a 30 x 30 stud square around a target point; a black box 60 studs tall then builds itself upward over about 2.7 s out of 280 growing glass panels, wrapped in scrolling textures, stepped rotation, lightning and glitch cards. At 4.58 s the whole box is deleted in one frame and replaced by seven flying glass chunks, a 214-emitter burst, four mesh shockwaves, a contrast flash, the strongest shake of the ability and three rings of ground rocks.

**Category.** Slam/AoE with a cutscene-length build-up (a "construct then shatter" set piece). It uses no camera takeover, so it is a world-space cinematic, not a true cutscene.

**Size.** 535 script lines, 710 instances: 467 ParticleEmitters (341 are used at runtime, 126 sit in unused leftovers), 12 MeshParts, 4 SpecialMesh parts, 4 Beams, 3 Trails, 4 Highlights, 1 Sound, 0 lights.

**Entry points.** One: `Fire{Character, CFrame, ClientEffects}`. `Character` is the caster (effects start at its root part), `CFrame` is the box centre on the ground (its orientation sets the box yaw), `ClientEffects` is the dispatcher, passed in so the module can fire shared effects (`ScreenShakeDT`, `PartRaise`, `ContrastFlash`, `GroundRocks`). There is no `Type`/state argument, no cancel path and no distance cull in the module itself. The single call yields its way through four phases, so the timeline below is given per phase.

## Timeline

All times are seconds from `Fire`. "EP" means the shared emit helper was called on a clone (every emitter fires its `EmitCount` after its `EmitDelay`; in this module 418 of 436 authored delays are 0, so bursts are effectively simultaneous).

### Phase 1: caster charge (0 to 1.9 s; aura persists to 4.58 s)

| t | What fires | Values |
|---|---|---|
| 0 | Orbiting trail part around caster | 1-stud invisible part with a Trail; per frame it is placed at caster root, yaw advancing 720 deg/s, 4 studs out, height `sin(10 t) * 3` studs (period 0.63 s). Trail lifetime 0.4 s, so about 290 deg of arc is visible at once |
| 0 | Charge sound | snd 70784769721784, volume 1, RollOffMinDistance 75, played at caster position |
| 0 | `EmitStart` burst (EP) | 40 emitters, 140 particles total, placed 0.45 studs above the root. Debris 5 s |
| 0 | `ChargeTorsoVFX` | 6 always-enabled emitters + 1 attachment reparented onto the caster root part (follow the character). Rates 2 to 67 per s. Destroyed at 4.58 |
| 0 | `PartRaise` #1 (shared effect) | Duration 4 s, spread +-7 studs, cube size 2, rise 15 studs (x0.7 to 1.3), part life 3.5 s (x0.9 to 1.1), 2 parts per tick, 3 ticks/s = about 24 ground-coloured cubes. At 4.0 s survivors are unanchored, made collidable and fade over 1 s |
| 0 to 3.8 | Neon mini cubes | 20 cubes, one every 0.2 s; size 0.3 to 1.5; spawn within +-7 studs X/Z and 0 to 2 studs below the root; rise 5 to 10 studs with +-3 lateral drift over 0.1 to 0.55 s (default Quad Out); then shrink to 0 over 0.25 s; destroyed 1 s after arrival |
| 0.03 | Bubble mesh | mesh 10691561431, Glass, 4.14 x 5.24 x 5.04 -> 16.65 x 18.53 x 16.36 over 0.39 s Sine Out, transparency 4 -> 1. See Flaws: it never becomes visible |
| 0.03 | `kilienable` aura | Model pivoted to root + 0.75 studs, every emitter/beam/trail switched to `Enabled = true` (rate-driven, not burst). 37 emitters, 4 beams. Static: it is placed once and does not follow. Destroyed at 4.58 |
| 0.5 | wait ends | 0.5 s of pure charge before anything leaves the caster |

### Phase 2: four orbs mark the corners (0.5 to 1.9 s)

| t | What fires | Values |
|---|---|---|
| 0.50, 0.65, 0.95, 1.10 | Orb launch (one per corner) | Corners at (+-15, 0, +-15) in the target frame. 0.15 s between orbs, an extra 0.15 s between the two pairs. 1-stud neon ball (#111111) with Highlight outline and a 0.1 s trail; size tweens 1 -> 4 studs over 0.25 s Sine InOut |
| +0.21 each (0.71, 0.86, 1.16, 1.31) | Orb lands | Bezier parameter advances 4.75 per second, so flight is 0.2105 s regardless of distance. On arrival: size 4 -> 2 over 0.25 s Sine InOut, `orbhit` burst (9 emitters, 21 particles, debris 5 s), shake Duration 0.15, Intensity 8, Range 200 measured from the box centre |
| 1.40 | loop ends | |
| 1.70 | `upz` burst (EP) at box centre | 6 emitters, 1 particle each: a vertical jet (speeds 144 to 356 studs/s). Debris 4 s |
| 1.90 | wait ends | 0.5 s gap after the last orb lands at 1.31: a 0.59 s beat of stillness before the build |

### Phase 3: the box builds (1.9 to 4.58 s)

| t | What fires | Values |
|---|---|---|
| 1.90 | `fadeout` burst #1 (EP) | 8 emitters, 41 particles, emitter part 22.1 x 41.4 x 7.0 centred 20.7 studs above ground: rising pixel cubes (acceleration +595 studs/s^2). Debris 3 s |
| 1.90 | ColorCorrection | New effect in Lighting, Contrast 0 -> 0.3 over 2 s (default Quad Out). Brightness stays 0 |
| 1.90 | Long shake | Duration 3.4, Intensity 22, Range 400 (ends 5.3 s, so it overlaps the break) |
| 1.90 | Two helix trails | Two 2.5-stud invisible parts with trails (lifetime 0.4 s); orbit box centre at radius 24, +-720 deg/s (opposite directions), climbing 60 studs/s. Trails disabled at 2.90 (after one second = top of box, two full turns) |
| 1.90 | Inner core | Neon mesh (#9f82ff) 29 x 1 x 29 -> 29 x 84 x 29, centre +30, 1.4 s Sine InOut |
| 1.90 | Outer shell | Black alpha-textured mesh 33 x 1 x 33 -> 33 x 63 x 33, centre +30, 2.0 s Sine InOut |
| 1.90 to 4.58 | 24 Hz stepper | Every 1/24 s: shell yaw +90 deg, core yaw -90 deg, the core's 4 side textures scroll V by 100 studs/s. Every 0.1 s: one lightning bolt (see Scripting) |
| 1.90 | Orbs leave | Each of the 4 orbs: Position +60 studs and Transparency -> 1 over 2 s Quad Out |
| 1.90 | `WallFX` | 4 emitter planes (0 x 0 x 31 -> 0 x 60 x 31, 19 studs from centre, rising 30) + top plate 0.5 x 32 x 32 rising 64 + inner volume 30 x 0 x 30 -> 30 x 60 x 30; all 2 s default Quad Out. 27 always-on emitters ride these parts |
| 1.90 | `PartRaise` #2 | Duration 2.6 s, spread +-40.5, cube size 4, rise 40, life 4 s, 2 per tick, 2 ticks/s = about 20 cubes. Released at 4.5 s |
| 1.90, 2.14, 2.38, 2.62, 2.86, 3.10, 3.34 | Panel layer (7 layers, y = 0, 10 ... 60) | Each layer: 3 neon mini cubes (size 3 to 4, 18 to 25 studs out) and a coroutine that spawns 40 glass panels, one every 0.03 s (1.2 s per layer). Panel: 0.2 to 0.45 studs square x 1 thick -> (2 to 9) x (4 to 15) x 1 over 0.3 to 0.6 s Quad Out. 280 panels total; the last appears at 4.51 s |
| 2.15 | `formeffect` burst (EP) | Model scaled 1.5, pivot 4 studs below ground at centre. 44 emitters, 87 particles: ground shock, wind rings up to 131 studs, smoke, rocks. Debris 4 s |
| 2.90 | Helix trails off | |
| 3.58 | layer loop ends | |
| 3.90 | Contrast peaks | ColorCorrection reaches Contrast 0.3 |
| 4.58 | wait(1) ends | 0.07 s after the last panel spawns |

### Phase 4: shatter (4.58 s onward)

| t | What fires | Values |
|---|---|---|
| 4.58 | `Destruction` chunks | 7 glass mesh chunks (#352030) scaled to 0.5 (5 to 12 studs), centred 30 studs up, collision group Intangible, velocity +-30 studs/s per axis, spin +-12 rad/s per axis. Debris 4 s |
| 4.58 | Break shake | Duration 0.35, Intensity 75, Range 500 |
| 4.58 | `ContrastFlash` | 0.1 s in, reverses from 0.05 s, effect destroyed at 0.25 s (numbers in next section) |
| 4.58 | Hard cut | Same frame: charge emitters, aura, orbit trail, helix trails, WallFX, shell, core, all 280 panels and their Highlight model destroyed; both Heartbeat connections disconnected |
| 4.58 | `Kurobreak` | Model at centre +30. 4 mesh layers (0.35 / 0.44 / 0.56 / 2.3 s), 214 emitters = about 920 particles, 6 of them delayed 0.025 s, 6 delayed 0.05 s, 1 delayed 0.18 s. 10 neon mini cubes (size 3 to 4) scattered +-30 studs and flung +-15. Debris 4 s |
| 4.68 | `GroundRocks` x3 | Rings 1, 2, 3 on consecutive frames: rock size (2, 0.42, 2) x ring index, ring radius about 8 / 16 / 24 studs (0.6 x Distance of 13.3 / 26.7 / 40), 8 spokes x 2 rocks each. Rocks fade after 5 s over 1 s |
| 4.88 | ColorCorrection out | Contrast -> 0, tint -> white over 1 s; effect destroyed at 5.88 |
| 4.98 | `fadeout` burst #2 | Same 41 rising cubes as at 1.90 |
| 5.08 | Chunks fade | Transparency -> 1 over 0.6 to 1.0 s per chunk |
| 5.30 | Long shake ends | |
| 8.58 | Chunks and Kurobreak destroyed | |
| 10.7 | Ground rocks gone | |

**Total length:** 4.58 s to the hit frame, about 6.9 s of visible activity (the longest mesh layer ends at 6.88), 8.58 s to the module's own last cleanup, 10.7 s including ground rocks.

**Beat structure:** 0.5 s charge, 0.8 s orbs, 0.6 s pause, 2.7 s build, 1 frame cut, about 2.3 s decay. Build-up is 4.58 s and impact decay is half that: the ability is 2/3 anticipation.

## Camera, screen and lighting

The shared shake converts `Intensity` to shaker magnitude by x0.05, with roughness 9, fade-in 0.02 s, position influence 0.55 studs per unit and rotation influence 0.18 deg per unit on every axis. `Range` is a camera-distance gate.

| When | Effect | Numbers | Why |
|---|---|---|---|
| 0.71, 0.86, 1.16, 1.31 | Orb landing shake | Intensity 8 (magnitude 0.4), 0.15 s, range 200 | Four small ticks in a rhythm (0.15, 0.30, 0.15 s gaps) tell the viewer "four corners are set" without sound cues. Position passed is the box centre, not the orb, so all four feel equal |
| 1.90 to 5.30 | Build rumble | Intensity 22 (magnitude 1.1), 3.4 s, range 400 | A sustained medium shake sells the mass of a 60-stud structure rising. It is 2.75x the orb tick and 0.29x the break, so there are three clearly separated shake tiers |
| 1.90 to 3.90 | Contrast ramp | ColorCorrection Contrast 0 -> 0.3 over 2 s | Darkens darks and brightens neon gradually so the box reads blacker and the violet core hotter as it grows; slow enough (0.15 per second) that the player does not notice a switch (inferred) |
| 4.58 | Break shake | Intensity 75 (magnitude 3.75), 0.35 s, range 500 | 3.4x the rumble, one tenth the duration: a spike. Range grows 200 -> 400 -> 500 with importance, so distant players only feel the hit |
| 4.58 | Contrast flash | New ColorCorrection: Brightness 0.1, Contrast 2, Saturation -1, tint (163,163,163) over 0.1 s; reverse tween starts at 0.05 s; destroyed at 0.25 s | A desaturated high-contrast frame at the exact moment 290 instances vanish hides the pop and acts as the impact frame. It peaks at about half strength because the reverse starts mid-tween, which keeps it to roughly 3 frames near peak |
| 4.88 to 5.88 | Contrast release | Contrast 0.3 -> 0 over 1 s, starts 0.3 s after the hit | The grade is held through the impact and released during the decay, so the hit itself keeps the boosted contrast |
| Whole build | Highlight outlines | Outline colour (219,162,255), outline transparency 0.5, fill transparency 1, DepthMode Occluded; one Highlight on the model that holds all 280 panels, one per orb, one per mini cube (outline 0) | A single Highlight on the parent model outlines the union of the panels: the black box gets a lilac rim so its silhouette survives against dark maps. One Highlight for 280 parts is also the cheap way to do it |

No FOV change, no blur, no camera CFrame control, no PointLights. Light is implied only by Neon material, emitter Brightness and the contrast grade. For a 60-stud structure the lack of a real light is noticeable on nearby geometry (see Flaws).

## Mesh VFX

### Built by script (phase 3)

| Layer | Mesh / look | Start -> end | Motion | Why |
|---|---|---|---|---|
| Inner core | mesh 117014412246977, Neon #9f82ff, double-sided; 4 side Textures tex 104671022258114 (black pattern, 96 x 200 studs per tile) + 5 black gradient decals tex 16756014301 at 0.7 transparency | 29 x 1 x 29 -> 29 x 84 x 29, centre +30 | 1.4 s Sine InOut; yaw -90 deg every 1/24 s; side textures scroll 100 studs/s | The light source of the box. It rises faster (1.4 s) and taller (84 vs 63) than the shell so violet light leaks out of the top and through panel gaps first. Black scrolling pattern over neon gives moving light without particles. Bottom ends 12 studs underground, so only 72 studs show |
| Outer shell | mesh 85376455649217 with SurfaceAppearance: ColorMap tex 104671022258114, alpha mode Transparency, colour black | 33 x 1 x 33 -> 33 x 63 x 33, centre +30 | 2.0 s Sine InOut; yaw +90 deg every 1/24 s | A see-through black lattice 2 studs outside the core on each side. Counter-rotating it against the core in 90 deg steps makes the pattern jump every frame at 24 fps, a stop-motion flicker that reads as unstable energy |
| Glass panels | Block part, Glass #352030, 1 stud thick | 0.2 to 0.45 square -> (2 to 9) x (4 to 15) | 0.3 to 0.6 s Quad Out each; 40 per layer at 0.03 s spacing; 7 layers at 0.24 s spacing | The actual box surface is a mosaic that grows from pinpoints. Panels sit 15.5 studs from centre (inside the 16.5-stud shell, outside the 14.5-stud core). Lateral position is clamped so no panel crosses a corner (limits: half-width - 15 to 15.7 - half-width); vertical position is clamped to 0..60. Layers overlap 5x in time (1.2 s per layer, 0.24 s between) so the box closes bottom-up as a wave |
| Orbs | Ball, Neon #111111, Highlight outline | 1 -> 4 studs in flight, 4 -> 2 on landing, then +60 studs and fade over 2 s Quad Out | | Dark core plus lilac outline reads on both bright and dark backgrounds. They stay as corner markers until the box starts, then lift off with it, so the corners appear to pull the box up |
| Mini cubes | Block, Neon #9f82ff, Highlight outline | given size -> 0 over 0.25 s after travel | random start orientation, +0..360 deg per axis during travel | Cheap "voxel" debris in the box's own shape language (cubes), used in all three phases at sizes 0.3 to 1.5, 3 to 4, 3 to 4 |
| Bubble | mesh 10691561431, Glass | 4.1 x 5.2 x 5.0 -> 16.6 x 18.5 x 16.4, 0.39 s Sine Out | | Intended as a 4x expanding pressure dome on the caster at 0.03 s. Invisible in practice |

### Fired through the mesh-emit helper at the shatter (`Kurobreak.MeshEffects`)

Positions are relative to the ground at the box centre (the model pivot is 30 studs up). Every layer fades to transparency 1 by the end of its duration.

| Layer | Mesh / texture / material | Start (size, height, rotation) | End | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|---|
| Column to disc | mesh 84070513778170, Neon, #a3a2a5 | 3.56 x 14.02 x 3.56, centre 11.6 up | 72.53 x 0.74 x 72.53, 2.3 below ground | 0.35 s Quad Out | 0 -> 1 | A thin 14-stud pillar collapses into a 72-stud floor disc: width x20.4, height x0.05. It sinks 14 studs while spreading, so energy appears to slam down and run outward along the ground. 72 studs is 2.4x the box width, which sets the perceived blast radius |
| Small spin ring | SpecialMesh 8501563708 on an invisible part; Decal tex 9572542664, overdriven white | part 7.93 x 1.89 x 1.89, mesh scale (1.25, 0.23, 0.23), 12 up, rot (0, -137, 90) | part 2.51 x 12.63 x 12.63, scale (0.40, 1.52, 1.52), 2.6 up, rot (0, 0, 90) | 0.44 s Sine Out | part stays 1; decal 0 -> 1 | The 90 deg roll stands the mesh's long axis vertical so the ring lies flat. Diameter x6.7, thickness x0.32, yaw sweeps 137 deg: a tight ring that unwinds and thins as it widens, the core twist of the blast |
| Slow wind | Same mesh 8501563708; Decal tex 18766556311 on the Top face | part 22.1 x 10.0 x 10.0, scale (0.97, 0.33, 0.32), 11.8 up, rot (0, 175, 90) | part 12.5 x 40.0 x 40.0, scale (0.55, 1.33, 1.29), 3.7 up, rot (0, -95, 90) | 2.3 s Quad Out (mesh scale Quint Out) | decal 0 -> 1 | Diameter x4, 90 deg of yaw over 2.3 s. This is the residue layer: it is 5 to 6 times longer than the others, so after the flash is gone something is still turning and fading where the box stood |
| Force sphere | mesh 5697933202, ForceField material, #f8f8f8 | 26.73 cube, centre 14.3 up | 80.50 x 65.48 x 80.50, 3.6 up | 0.56 s Cubic Out | 0 -> 1 | A pressure shell: x3 wide, x2.45 tall. ForceField material only draws its scrolling rim pattern, so it adds an outline of the blast volume without covering the particles inside |

Read across the four: durations 0.35, 0.44, 0.56, 2.3 s. Three staggered fast layers (ground disc, twist, volume) all finish inside 0.56 s, and one slow layer carries the tail. Every layer starts 11 to 14 studs above ground and ends within 4 studs of it: the blast is authored to fall and spread, matching a box that collapses.

## Particle stack

Counts: used emitters and total particles per template are `ChargeTorsoVFX` 6 (continuous), `EmitStart` 40 / 140, `kilienable` 37 (continuous), `orbhit` 9 / 21 (x4), `upz` 6 / 6, `fadeout` 8 / 41 (x2), `formeffect` 44 / 87, `WallFX` 27 (continuous), `Kurobreak` 214 / about 918.

Palette: violet #5939ff to #9538ff for energy, near-black #000000 to #1e1735 for the void, grey #7e7e7e to #cfd3d2 for wind and smoke. Most violet layers come in pairs: one LightEmission +1 (additive glow) and one LightEmission -1 to -6 with Brightness 15 to 155 (a subtractive, dark-edged copy). The pair is what makes "black energy" readable: the negative-emission copy darkens the background behind the bright one.

### Charge aura on the caster (continuous, 0 to 4.58 s)

| Role | Emitter | Texture, flipbook | Rate / count | Lifetime | Speed, drag | Size | Colour, LE, Brightness, ZOffset | Why |
|---|---|---|---|---|---|---|---|---|
| Arcs (pair) | `Lightnign3` x2 | tex 11812165090, 4x4, 20 to 60 fps | 40/s | 0.05 to 0.1 | 0.002, drag 8, locked | 2.0 -> 3.9 (+-1.3) | #7a4eff, LE 1, Brightness 3 and 90, Z 1 | Same emitter twice at Brightness 3 and 90: a soft halo and a hot core from one texture. 3 to 6 frame lifetime = flicker |
| Big bolt | `Lightning` | tex 82167287860983, 4x4 one-shot | 15/s | 0.091 | 0.07 | 7.8, squash -0.5 | #9170ff, Brightness 6 | One 8-stud bolt every 0.067 s, random spin, velocity-perpendicular so it lies around the body |
| Afterimage card | `afterimegys` | tex 117674257773472 | 67/s | 0.073 | 0 | 3.8, squash curve 3 -> -1.3 -> 0.1 -> 3 | Brightness 21, Z 3 | A card that is stretched then crushed within 4 frames: a glitch tear over the torso |
| Under-glow | `Glow` | tex 12160798454 | default 20/s | 0.3 | 9.2, locked | 0 -> 5.5 | #1e1735, Brightness 2, Z 2 | Dark violet bloom rising from the feet attachment 1.5 studs below the root |
| Rising ring | `Aura` | tex 13874342455, 8x8 one-shot 20.8 fps | 2/s | 1.0 | 2.7, drag 3 | 3.1 | #764cff, LE 1, Z 2 | One 64-frame flipbook every 0.5 s = the slow element among flicker layers |

`kilienable` adds, around the caster: 3 radial black line emitters (tex 123331711329790 / 4704486269 / 10111094276, Disc shape, lifetime 0.05 to 0.1, LE -0.5, rates 15 to 35/s) for inward speed lines; a Disc wind (tex 14342590765, 150/s, size 0.8 -> 3.4, transparency floor 0.99, so a barely visible shimmer); 8 glitch cards (tex 98230357792436, 107716282452847, 122277741751845; sizes 0.75 to 2; lifetimes 0.025 to 0.4; Brightness 5 to 75; ZOffset 1 to 7); two ground ring emitters (tex 9796475445 / 10290008645, RotSpeed -400 to -700 deg/s, LE -2.5 and -3.5, sizes 3.6 -> 11.8); black upward smoke (tex 136179554545266, 4x4, 3/s, size 0 -> 7.7, colour black, Brightness 0); and locked shards (tex 17569189242, 8x8, acceleration +6). ZOffset is used as a draw-order ladder: black cards -2, rings 1, colour glitch 3 to 5, arcs 7.

### Charge-start burst (`EmitStart`, t = 0)

| Role | Emitters | Key numbers | Why |
|---|---|---|---|
| Core flash | `glow` tex 18280456372: 1 particle, 24.9 studs, life 0.05 s, Brightness 11, Z 4; second copy 14.9 studs, life 0.8 to 1 s | 3-frame flash then a 1 s afterglow at 60% size | The same texture at two lifetimes gives flash + linger without a second asset |
| Radial spikes | `Particle_2` tex 12893271073 4x4: 15 particles, speed 36, life 0.1, size 0 -> 13.8, LE -5, Disc surface shape; `9` tex 100548021732464: 9 particles, speed 65 to 131, life 0.01 to 0.2; `Spike` tex 89759956682006: 3, speed 52 to 66, drag 15, LE -5 | Velocity-parallel streaks that die inside 0.2 s | Outward snap that marks frame 0 of the charge |
| Shock rings | 3 `Shock` (tex 120678672944827 life 0.8 size 15.5; tex 17785823287 3 particles life 0.1 to 0.15 size 13.6; tex 9659008631 life 0.075 size 11.2) | Velocity-perpendicular, flat on the ground attachment 2.3 studs below root | Three rings at three lifetimes (0.075 / 0.15 / 0.8) = a fast edge and a slow fill |
| Wind | 3 `Wind` (6 particles tex 91961707130193, LE -5, colour sequence violet -> black; 3 particles tex 103734654072840; 2 particles tex 77022836712431 life 0.8 to 1.8) | sizes 9 to 15 | Negative-emission wind is the "dark" swirl |
| Smoke | `Smoke` tex 101885835391776: 12 particles, speed 23 to 33, drag 5, life 0.25 to 1.5, size 0.8 -> 7.2, grey sequence | | Grounding dust, only layer with LightInfluence 0.9 so it takes scene light |
| Ground cracks | 2 `crack` (tex 18298694879 grey, tex 18114256368 violet), life 2 s, size to 6.6 and 4.2, ZOffset 0.03 / 0.05; `glow` 11.6 studs life 2 s | on an attachment 3.43 studs below root (floor) | 2 s decals-as-particles: the floor stays cracked for the whole charge. ZOffset 0.03 to 0.05 stops z-fighting with the floor |
| Dark fire | 3 `fire` + `LN` (13 particles, speed 28 to 39, drag 8) + `Wave`, colour sequence #9642fe -> #924bfe -> #1b0d38 -> black, LE -0.6 to -2 | life 0.25 to 1.0 | Flames that end black instead of fading: the signature look |

### Orb landing (`orbhit`, x4)

9 emitters, 1 to 3 particles each, all violet #8f57ff / #7f43ff, lifetimes 0.066 to 0.52 s, sizes 8 to 25 studs, textures 70574682513107, 79011503859879, 138949781338061 (4x4), 15642850379 (4x4, 59 to 79 fps), 135535427438365, 95444149177305, 115277291970389, 18143597709. Three use LE 1 and one uses LE -3 with the same texture as a bright one (tex 15642850379). A 21-particle, half-second accent sized about 6x the orb.

### Vertical jet (`upz`, t = 1.7)

6 emitters x 1 particle on an attachment rolled -90 deg so "Left" emission points up. `Main1/2/3` (tex 13143918039, 9704915560, 12097850159): speed 144 to 190, drag 1.5 to 3, life 0.15 to 0.35, size 0 -> 5.4 to 10 -> 0, squash -1.5/-3 -> +2/+3, colour sequence black -> black -> #625dff -> #7446ff. `Remain1` (tex 16339378408, 4x4): speed 72 to 288, drag 11, life 0.4 to 0.6. `Glow` tex 9515524899: 22.7 studs, speed 216 to 356, drag 11. Six single particles make a pillar roughly 40 to 60 studs tall for a third of a second: it previews where the box will be, 0.2 s before it rises.

### Rising pixels (`fadeout`, t = 1.9 and 4.98)

8 emitters from a 22 x 41 x 7 volume: tex 7481951153 cubes (size peak 0.32, life 1.2 to 2.2, acceleration +595, drag 6, black and #1e00ff) and 5 glitch cards (tex 7481951153, 12592824523, 11237466740, 98230357792436, 107716282452847; 7 each, size up to 1.8 to 3.6, life 0.25 to 1.05, squash curves crossing zero). Acceleration +595 against drag 6 to 10 gives a terminal rise of about 60 to 100 studs/s: pixels are sucked upward. Used once as the box starts and again 0.4 s after it breaks, so the dissolve motif bookends the build.

### Box-rise ground blast (`formeffect`, t = 2.15, scaled 1.5; values below are authored, multiply sizes by 1.5)

| Role | Emitters | Numbers | Why |
|---|---|---|---|
| Shock rings | 4 `shockwave` (tex 134250707463922 2x2, 123667589944968, 134323380005873), 2 more (tex 134323380005873, 114681073274543) | 1 to 2 particles, life 0.125 to 0.87, size 0 -> 28 to 87 | Rings 42 to 131 studs after scaling: wider than the 33-stud box, so the footprint is announced before the walls arrive |
| Spinning wind | 4 `Wind` (tex 7153311499, 11455007755), 4 `wind` (tex 86412025622401, 128779539270950, 72044701323550, 131121980015337), 2 `spwind` tex 85531164199719 | size 0 -> 73 to 87; RotSpeed 250 to 1200 deg/s on the fast ones, 35 to 155 on the slow; life 0.1 to 1.4 | Two speed classes of rotation on the same ground plane: fast streaks (0.1 to 0.5 s) and slow sheets (0.65 to 1.4 s) |
| Smoke | 5 `Smoke` (tex 129636738423942, 103672747859271, 140112533856157) | 2 each, speed 84 to 129, drag 2, life 0.2 to 1.87, size 0 -> 28 | Radial 360 deg spread from a flat attachment; drag 2 lets it travel about 40 to 60 studs |
| Fast back-smoke | 3 `smokeBack` (tex 75405474592819, 109202189790588, 79034116104407) | speed 45 to 611, drag 7.7 to 12.4, life 0.06 to 0.65, Disc shape | Very high speed with high drag = a puff that jumps out 30 to 50 studs in 3 frames and stops |
| Rocks | 3 `rock` tex 104441171017200 | 3 to 5 each, speed 17 to 1454, acceleration -420 to -840, life 0.3 to 1.4, size peak 1.2 to 2.5 | Gravity 2 to 4x world gravity makes debris fall fast enough to read as heavy at this scale |
| Ground texture | `Ground Tex` tex 15347923770 4x4, `atlas`, `Impacto` tex 15351058401 | size 0 -> 95, 30, 82; life 0.81, 0.35, 0.1 | Flat scorch + a 0.1 s impact ring |
| Tall smoke | 3 `smoke` (tex 102567538643487, 84251750889260, 91230378159183) | size 0 -> 60 to 80, life 0.4 to 0.44, transparency floor 0.64 to 0.84 | Huge faint cards: fog volume without overdraw cost of many particles |

### Wall surface noise (`WallFX`, continuous 1.9 to 4.58)

Each of the 4 wall planes carries 5 always-on emitters; the top plate carries 3; the inner volume 4. Because emitters spawn across the part's faces and the parts are tweened from 0 to 60 studs tall, the emission area grows with the box at no script cost.

| Emitter | Texture (4x4) | Rate | Lifetime | Size | Brightness | Notes |
|---|---|---|---|---|---|---|
| `Glitch` | tex 84050246974666 / 124800156725761 / 102854528962908 | 350/s | 0.07 to 0.117 | 6.1 +-6.1 | 35 | about 33 alive per wall; squash +-1 random; ZOffset 10 |
| `Glitch3` / `GlitchA` | tex 122182976797975 / 84236869358620 / 138654884037362 / 76529334391528 | 55/s each | 0.07 to 0.117 | 3.7 +-3.7 | 10 and 75 | bright/dim pair again; drag 264 kills the 1.8 studs/s drift instantly |
| `IFsV` | tex 76529334391528 / 107528629454601 / 84050246974666 / 108654469227348 | 25/s | 0.05 to 0.15 | 7.3 +-4.9 | 0 | Brightness 0 = pure black cards: holes in the glow |
| `IFs` | same family | 15/s | 0.025 to 0.075 | 14.7 +-9.8 | 55 | Speed 1187 to 2968 with drag 264 and spread 720: particles teleport 5 to 10 studs in a random direction on frame 1, then freeze. A scatter trick that needs no shape setup |
| Inner `Glitch` x2 | tex 12237413962, one violet Brightness 25, one black Brightness 50, LE -1 | 7/s | 0.2 to 0.25 | 43.3 | | 43-stud cards inside the box, ZOffset 15, locked |
| Inner `Blue` | tex 16706505393 8x8 | 3/s | 0.2 | 0 -> 24.5 | 5 | Disc shape, camera-facing world-up |

Design note: at ZOffset 10 to 15 the glitch cards draw in front of the panels even though they are emitted on planes 19 studs out (panels are at 15.5). Sustained particle count on the walls is roughly 4 x (33 + 5 + 5 + 2.5 + 0.75) = about 185, tiny lifetimes keep it bounded while looking dense.

### Shatter (`Kurobreak`, t = 4.58): 214 emitters, about 920 particles

| Group (attachment, height) | Emitters / particles | Representative layers | Why |
|---|---|---|---|
| Box-face planes x4 (`kurowipbreak`, 30.7 x 63.1 parts on each face) | 28 / 262 | `rcarck` tex 107716282452847: 25, speed 72 to 176, gravity -154, life 0.4 to 0.5. `ice1` tex 131310346942031 2x2: 17 per face, life 0.53 to 1.48, size 1 -> 0, Brightness 30, ZOffset 16. `Specs3` tex 16349972603: 11, size 10 -> 20. `glass` tex 13413826512 8x8: 6 per face, life 0.09 to 2.2. `glitch` x2 tex 98230357792436: 4 each, speed 150 to 185, LE 0.25 and -3. `Shocks` 2x2, size 0 -> 30.5, LE -1, Brightness 22. `Mist` 4x4, size to 12.7. `glow` tex 6673021984, 34 studs | Shards are emitted from the whole face area of each wall, so the debris field has the shape of the box it replaces. 7 physical chunks alone would look sparse; 4 x 23 small shards + 4 x 17 glints fill the volume |
| Centre impact stack (attachment rolled -90 deg, at box centre; 14 of the 85 emitters / 214 particles that sit under the six unnamed `Attachment` nodes, the rest are the ground wind sets below) | 14 / about 30 | 6 unnamed flashes with `EmitDelay` 0.025 to 0.05 s (tex 13068337172, 16880058174 4x4, 7160024951, 17388365063, 17388368201, 1084970835), life 0.075 to 0.35, size 40 to 61; 8 `Impact###` (tex 13911306541, 12937922388, 463049245, 12363834464, 9841259834, 14005262616, 15502029648, 13877773941), life 0.05 to 0.46, size 37 to 116 | The only authored delays in the burst. Frame 0: hard cut + flash. Frames 2 to 3 (0.025 to 0.05 s): the big 40 to 61-stud stars. A 2 to 3 frame gap between the cut and the largest flashes makes two hits out of one |
| Core (`a6`, `Flare`) | 12 / 38 | `Flare` tex 1075864321 49.9 studs life 0.5 ZOffset 5; `Glow` tex 11503727043 31 -> 77 -> 0 in 0.1 s, Brightness 10, ZOffset 7; `Hit` tex 15080854393 4x4, 45.7 studs, LE -1, Brightness 55; `Dots1` tex 8511527728 speed 211 to 274; streaks tex 10213978205 speed 146 to 652, drag 8 to 14 | The 77-stud, 0.1 s glow at ZOffset 7 is the white-out; the LE -1 hit card under it gives the dark rim |
| Ground ring set (`AtlasTextures`, 0.8 below ground) | 25 / 81 | `Blue` tex 14939399803 at 95 to 120 studs, one LE -2.5 Brightness 0, one LE -1 Brightness 125; `IMPACTFAST` 143 studs for 0.033 s (black) and 96 studs for 0.062 s (violet, Brightness 45); `crescents` tex 12900945158 4x4 99 to 125 studs, speed 121 to 306, drag 10; `WindVFX` tex 17613711860 85 to 107 studs; `Glow1/2/3` 74 to 115 studs | A 143-stud black ring for 2 frames under a 96-stud violet ring for 4 frames: a black-then-colour impact frame done with particles. Largest elements are 4.3x the box width |
| Wind sheets (`basicwindstuf`, `Dash`, unnamed ground attachments with nested `FX`, about 2.5 below ground) | about 97 / about 270 | `Wind` tex 72558801694475 size 1 -> 149, life 0.5 to 1; `Smoke` tex 139257608802602 x4 (9 + 9 + 14 + 4 particles, speed 113 to 445, drag 5.4 to 8.5); `Spike` tex 123666961721550: 15, speed 167 to 260, acceleration +445; crescents tex 12713735498, 17409991165, 10859315454 at 25 to 95 studs with transparency floors 0.7 to 0.95; `wingitg` tex 11455217219 life 1 to 2.75 s, black, size 46 to 93 | Many faint sheets (floor transparency 0.7 to 0.95) stacked instead of a few opaque ones: density without a solid white blob. The 2 to 2.75 s black wind is the particle counterpart of the 2.3 s mesh |
| Debris (`raycastdust`, ground) | 4 / 73 | `A` tex 15702022878 8x8: 32, speed 97 to 779, drag 5.9, acceleration +170, colour flickers violet/black; `rocks_groundcolor` tex 117426125902934 2x2: 24, speed 104 to 519, gravity -201; 2 `Extra` dust (12 + 5), size to 25 to 29 | Name suggests the rock emitter is meant to be tinted from a ground raycast; this module never does that, so rocks stay #f7f7f7 |
| Mist and specks (`Bro`) | 6 / 19 | `SmokeMist` tex 93951184469109 8x8, size 0 -> 48, Brightness 10; `Hit` speed 682 to 1363 drag 10.5; `explosion4` tex 13917045341 4x4, 78 studs | |
| Sparks (`Sparks`, `clash`, `glow rings`) | about 18 / 124 | `shimmer` tex 12486978769: 24, life 0.2 to 3.5, colour #ff4d17, Brightness 150; `shimmer` tex 12398274584 Brightness 1500; `spark` tex 94202090294356: 13 | Orange-red, left from the kit this burst was assembled from. Off-palette (see Flaws) |

Burst property ranges across the module (one-shot emitters): EmitCount 1 to 4 for cards and rings (median 2), 6 to 32 for specks/debris; lifetime 0.03 to 0.2 s for flashes, 0.2 to 0.6 for rings and wind, 0.5 to 2.75 for smoke/residue; ZOffset -2 (black backing) to 15 (glitch on top); LightEmission -6 to 1; Brightness 0 to 155 common, 255 to 1500 on a few accents.

## Beams and trails

| Item | Numbers | Why |
|---|---|---|
| Orbit trail (caster) and helix trails (box) | Trail tex none (plain), Brightness 15, colour #4735b1, FaceCamera, lifetime 0.4 s, TextureLength 22 / 55, WidthScale curve with 18 keys that drops to 0 four times along the length (peaks 0.46, 0.54, 0.53, 0.29, 0.13, 0.16, 0.57) | The width curve hitting zero breaks one ribbon into 5 dashes of different lengths, so a single trail reads as several streaks chasing each other. Attachments 1.02 studs apart (caster) and 2.55 (box) |
| Orb trail | Same trail, lifetime 0.1 s | At a 0.21 s flight, 0.1 s of trail covers about half the arc: a comet, not a line |
| Aura ring beams (`kilienable.Circular`) | 4 Beams forming a circle of radius 1.79 studs through 4 attachments, CurveSize +-2.609 (= 1.46 x radius, close to the 1.33 x radius needed for a true circle from quarter arcs, so slightly bulged), 25 segments, width 6.14, tex 17121172366, TextureLength 0.1, TextureSpeed -4, colour #3b3dbe -> #1c1132, Brightness 3, transparency 1 -> 0 at 17% -> 0 at 76% -> 1 | Four quarter-arc beams are the standard way to get a textured ring that scrolls around its circumference. The ring is tilted -87 deg so it lies flat at 1.6 studs below the model centre (waist to knee height) |
| Lightning | Procedural bolts (shared lightning module), not Beam instances in the module | See Scripting |

## Sound

One sound for the whole 4.6 s build: snd 70784769721784 at volume 1, RollOffMinDistance 75, started at t = 0 at the caster's position (a fixed world point, it does not follow). No pitch variation. There is no separate sound for orb landings, box rise or the shatter in this module; the shatter is silent unless the charge sound contains it or the server/ability script plays one (not in the extract). The 75-stud min distance is 5x the usual close-range value, matching a 30-stud-wide effect seen from far away.

## Scripting technique

**Arguments and anchoring.** Caster-attached layers are parented to the root part (they follow). Everything else is cloned into the debris folder and positioned once from the `CFrame` argument, so the box stays put if the target moves. The module yields for 4.58 s in the caller's thread, which is why sub-effects that also yield (`PartRaise`) are launched in their own coroutines.

**Bezier orb with fixed flight time.** Start = caster position, end = corner. The control point is built in a frame that looks from start to end: +-28 studs sideways (random), 10 to 16 studs up, 40% of the distance forward. A Heartbeat connection advances `t` by `dt * 4.75` and disconnects itself at 1. The lateral range (+-28) is larger than the travel distance for near corners, so each orb swings wide on a different side: four launches never look alike. Fixed time (not fixed speed) keeps the corner rhythm exact whatever the distance.

```lua
local RunService = game:GetService("RunService")

local function quadBezier(t: number, a: Vector3, b: Vector3, c: Vector3): Vector3
	local ab = a:Lerp(b, t)
	return ab:Lerp(b:Lerp(c, t), t)
end

local function launchArc(projectile: BasePart, from: Vector3, to: Vector3, flightTime: number, onArrive: () -> ())
	local rng = Random.new()
	local frame = CFrame.lookAt(from, to)
	local distance = (to - from).Magnitude
	local control = (frame * CFrame.new(rng:NextNumber(-28, 28), rng:NextNumber(10, 16), -distance * 0.4)).Position

	local alpha = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt)
		alpha = math.min(alpha + dt / flightTime, 1)
		projectile.Position = quadBezier(alpha, from, control, to)
		if alpha >= 1 then
			connection:Disconnect()
			onArrive()
		end
	end)
end
```

**Orbit and helix from accumulators.** Two numbers are integrated per frame: an angle (720 deg/s) and a phase (10 rad/s). The caster trail is `root * yaw(angle) * offset(0, sin(phase) * 3, -4)`. The box trails reuse the same angle with sign +1 / -1 and a height that grows 60 studs/s at radius 24. One Heartbeat connection drives all three.

**Fixed-rate stepper inside Heartbeat.** The build animation accumulates `dt` and only acts when 1/24 s has passed: 90 deg yaw steps and texture scroll. A second accumulator fires lightning every 0.1 s. Running the look at 24 fps on purpose gives the stop-motion flicker and makes the effect identical on 60 and 240 fps clients.

```lua
local STEP = 1 / 24
local accumulated = 0

local connection = RunService.Heartbeat:Connect(function(dt)
	accumulated += dt
	if accumulated < STEP then
		return
	end
	shell.CFrame *= CFrame.Angles(0, math.rad(90), 0)
	core.CFrame *= CFrame.Angles(0, math.rad(-90), 0)
	for _, texture in sideTextures do
		texture.OffsetStudsV += accumulated * 100
	end
	accumulated = 0
end)
```

**Texture scroll on a stretching part.** The core carries `Texture` objects (tiled in studs: 96 x 200), not Decals, so when the part is tweened from 1 to 84 studs tall the pattern does not stretch; more of it is revealed. Scrolling `OffsetStudsV` then moves it at a known 100 studs/s.

**Lightning.** Every 0.1 s: pick one of the 4 vertical edges (x = +-15, z = +-15), a height from -30 to +30 around the origin (so half the bolts start below ground and are hidden), and a second point within +-10 studs on each axis. Two temporary attachments, a 40-segment bolt, thickness 0.5 to 2, curve handles +-10, pulse speed 15, animation speed 20, lifetime 0.2 to 0.5 s. A coin flip picks bright (188,155,255 -> 163,101,255) or dark (48,34,52 -> 97,69,106), so about half the bolts are dark arcs. About 27 bolts over the build, 2 to 5 alive at once.

**Mosaic wall fill with clamping.** For each layer height, 40 panels: choose a face by `random 0..4 * 90 deg`, choose a lateral offset in +-21 and clamp it so the panel's half-width stays inside the face, choose a vertical offset in +-4 around the layer and clamp to the box's 0..60 range, place at depth 15.5, then tween size from a pinpoint to the final size.

```lua
local function spawnPanel(center: CFrame, layerY: number, halfExtent: number, boxHeight: number, parent: Instance)
	local rng = Random.new()
	local finalSize = Vector3.new(rng:NextNumber(2, 9), rng:NextNumber(4, 15), 1)
	local face = CFrame.Angles(0, math.rad(rng:NextInteger(0, 3) * 90), 0)

	local x = math.clamp(rng:NextNumber(-halfExtent, halfExtent), finalSize.X / 2 - halfExtent, halfExtent - finalSize.X / 2)
	local y = math.clamp(layerY + rng:NextNumber(-4, 4), finalSize.Y / 2, boxHeight - finalSize.Y / 2)

	local panel = panelTemplate:Clone()
	panel.Size = Vector3.new(0.3, 0.3, 1)
	panel.CFrame = center * face * CFrame.new(x, y, -(halfExtent + 0.5))
	panel.Parent = parent
	TweenService:Create(panel, TweenInfo.new(rng:NextNumber(0.3, 0.6)), { Size = finalSize }):Play()
	return panel
end
```

**Swap-on-impact.** The whole construct (about 290 parts, 70 continuous emitters, 3 trails) is destroyed in the same frame that the pre-fractured chunk model, the burst model, the shake and the contrast flash start. Nothing fades. The chunks are a 7-piece authored fracture of the same volume, scaled 0.5 and given random linear (+-30) and angular (+-12 rad/s) velocity, in a non-colliding group, fading 0.5 s later over 0.6 to 1 s.

**Emitters riding tweened parts.** Wall emitters are left enabled on invisible parts whose size is tweened; emission area follows the growing wall automatically.

**Cleanup.** Three tables (attached-to-caster, construct parts, models) plus a connection list are emptied at the hit. One-shot clones get a timed destroy at spawn (3, 4 or 5 s). No pooling: 280 panels and about 34 mini cubes are created and destroyed per cast.

**Culling.** None in this module. Only the shared effects it calls gate by distance (shake ranges 200 / 400 / 500, PartRaise 500 from camera, GroundRocks default 300).

## Why it works / what to steal

1. Spend two thirds of a big ability on anticipation: 4.58 s of build for about 2.3 s of payoff. Split the build into beats that each have their own motion type: aura (stationary flicker), orbs (arcs), pause (0.59 s of nothing new), rise (vertical growth).
2. Mark the area before filling it. Four orbs land on the corners 0.6 to 1.2 s before the box exists, and a 0.35 s vertical jet fires at the centre 0.2 s before the rise. Targets can read the footprint (30 x 30) while they can still react.
3. Use three shake tiers with a clear ratio: 8 / 22 / 75 intensity for 0.15 / 3.4 / 0.35 s, with range growing 200 / 400 / 500. The sustained tier should be about a third of the peak.
4. Build a large solid from layers at different radii: emissive core (14.5 studs half-width), opaque mosaic (15.5), alpha lattice shell (16.5), particle noise planes (19, drawn forward with ZOffset 10 to 15), one Highlight outline on the parent model. Each layer is simple; depth comes from the 1 to 2 stud gaps.
5. Let the light core outrun the shell (1.4 s vs 2.0 s, 84 vs 63 studs) so glow escapes through gaps while the surface is still closing.
6. Step rotation and scroll at 24 Hz with 90 deg jumps for a glitch look; it is frame-rate independent and costs one accumulator.
7. Pair every bright additive layer with a negative-LightEmission copy (LE -1 to -6, Brightness 15 to 155) of the same texture, and put pure black cards (Brightness 0) between them. That is how a "black" element stays visible: it darkens what is behind it.
8. Duplicate an emitter at two Brightness values (3 and 90, 10 and 75) instead of authoring a glow texture.
9. Break one trail into dashes with a WidthScale curve that returns to zero several times.
10. Hide a mass deletion behind an impact frame: destroy the construct, start a 0.1 s desaturated contrast flash, the peak shake and the replacement debris in one frame. Delay the largest flash cards by 0.025 to 0.05 s to get a double hit.
11. At the hit, give mesh layers staggered durations (0.35, 0.44, 0.56 s) plus one layer about 5x longer (2.3 s) as residue; make them all start high and end at the ground so the blast falls and spreads.
12. Emit shatter particles from parts shaped like the object's faces so the debris field inherits the object's shape; back them with only 7 physics chunks.
13. Scale emitter gravity with effect size: -150 to -840 studs/s^2 for rocks in a 60-stud effect, and +445 to +595 for things meant to be sucked upward.
14. For a "teleporting static" scatter, give particles speed 1200 to 3000 with drag about 260 and 720 deg spread: they jump once and freeze.
15. Keep the caster-attached charge alive through the whole build (0 to 4.58 s) so the viewer keeps linking the distant box to the person casting it.

## Flaws / anti-patterns

1. The bubble dome is dead weight: its transparency tweens from 4 to 1, so it is never below 1, and the Highlight created on it is disabled. Start at about 0.5 if the dome is wanted.
2. The 21 layer mini cubes are given a target offset from a random call with misplaced arguments, so they move at most 3 studs on X instead of rising 10 to 20; they sit still, then shrink.
3. Face choice uses 5 values (0 to 4) times 90 deg, so one face gets 40% of the panels and the others 20% each. Use 0 to 3.
4. No cancel or interruption handling: the function indexes the root part once and runs 4.58 s regardless. If the caster dies or is stunned at 1 s the box still builds and breaks; if the character is removed mid-charge the orbit update errors every frame until the connection is disconnected at the end.
5. No distance cull and no quality tiers for the heaviest effect in its group: 280 parts + about 34 tweened cubes + about 185 sustained wall particles + a 920-particle burst, for every client in the server.
6. `kilienable` is placed once and does not follow, while `ChargeTorsoVFX` does; if the caster moves during the cast the aura splits in two.
7. The sound is anchored to the start position and there is no impact sound in the module; timing of any hit sound depends on something outside it.
8. The 3.4 s rumble (ends 5.3 s) overlaps the 0.35 s break shake instead of stopping before it, which softens the contrast between tiers.
9. Half of the lightning start heights are below ground (range -30 to +30 around a ground-level origin).
10. Orange-red sparks (#ff4d17, #ff3815, Brightness 150 to 1500) and a red streak in `formeffect` remain from reused kits and break the violet/black palette. `rocks_groundcolor` is never tinted to the ground.
11. 126 emitters and several parts are unused leftovers shipped in the module (`formeffect+__old` 103 emitters, `Box_Startup` 12, `Wall` 5, `InnerPart2`), 27% of all emitters. The `__old` model is clearly the source that `Kurobreak` was rebuilt from (same attachment names).
12. No PointLight anywhere; a 60-stud neon structure casts no light on the floor or on characters.
13. Emitter names are not maintained (random GUID names, joke names, `ParticleEmitter` x many), which makes the 214-emitter burst hard to tune.

## Gaps

- The ability's server side and animation are not in the extract: hitbox timing relative to 4.58 s, whether the target is held inside the box, and any sounds played outside this module are unknown.
- The charge sound's length and content are unknown (only its id), so it is not known whether it includes the shatter.
- The shared lightning module's defaults were not read; only the values this module sets are reported.
- `Anchored` is not shown for the `Destruction` chunks in the dump; they are assumed unanchored because the script sets velocities on them.
- Roughly 56% of the 214 `Kurobreak` emitters were read line by line; the rest were summarised from per-group counts and maxima.
