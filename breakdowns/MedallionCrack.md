# MedallionCrack

117 script lines, 327 instances: 6 sounds, 5 rigs (`Start`, `Kick`, `Break`, `Punch`, `HeavyWindupFlash`),
13 mesh layers (28 Start/End mesh parts counting both kick and punch sets), about 290 emitters. A scripted
**grab-and-beat-down sequence**: 4.6 s of beats on a fixed timeline, with three different emit paths in one module.
The best reference in this batch for the curve-driven mesh emitter (`ForgeEmit`) on sphere-decal shock layers.

## 1. What the player sees
A grab with a pulsing orange-grey pressure aura for two seconds and four thud sounds, a wind-up whoosh, two
kicks that each blow a 20-25 stud spinning shock sphere through the pair, a blue glass-shatter burst and blue
screen flash as a medallion cracks, a red-white glint on the striker's right arm, then a punch that fires two
concentric neon rings, three stretched decal spears and a 30-stud shock sphere with heavy ground smoke.
**Category:** grab / cinematic combo (multi-beat hit sequence).

Params: `{ Character, Target }`, both character models. Every rig is pivoted on **Target's** root and faces its
look vector. Sounds and shakes are placed on **Character's** Torso, the crack burst sits 2.5 studs in front of
Target at chest height, and the wind-up glint is parented to Target's right arm. Reading: Target is the body
doing the beating and Character is the one whose medallion cracks (inferred; the animation is not in the
extract). Directions below are in rig space: -Z = Target's forward, toward Character.

## 2. Timeline
No speed parameter; every wait is a hard literal.

| t (s) | Fires | Values |
|---|---|---|
| 0 | `Start` rig at Target root, `ForgeEmit` path | 41 emitters, burst 1-3 each, then streaming 2 s (rate 4-4.5/s; smoke branch 1-5/s for 1.25 s). Destroyed at 5 |
| 0 | Sound `Squeeze` snd 2698157893 | pitch 0.9, vol 1.2, at Target position |
| 0.45 / 0.9 / 1.35 / 1.8 | Shared `GrappleHit1..4` sounds | one per beat, at Target position (spawned loop, 0.45 s apart) |
| 2.26 | Sound `Woosh` snd 3932507990 | pitch 1.1, vol 1, RollOffMaxDistance 200 |
| 2.967 | `Kick` rig #1 (Forge) | 7 mesh layers (0.15-0.83 s) + 50 emitters. Destroyed 3 s later |
| 2.967 | Shake at Character torso | 0.25 s, intensity 40, range 50 |
| 3.45 | `Kick` rig #2 (same template) | second kick, 0.483 s later (29 frames) |
| 3.45 | Sounds `GlassBreak` snd 89862940297323 (pitch 1.5, **vol 10**) + `MedallionCrack` snd 8595976174 (vol 3) | both at Character torso |
| 3.45 | Shake | 0.25 s, 40, range 50 |
| 3.533 | `Break` rig, plain `EmitParticles` | 25 blue emitters (glass); destroyed 3 s later |
| 3.533 | Shake | **0.4 s, intensity 100, range 100** (the peak of the sequence) |
| 3.533 | ScreenFlash + ContrastFlash | only if camera within 100 studs of Character (see 3) |
| 3.9 | `HeavyWindupFlash` on Target's `Right Arm` | 2 emitters, destroyed at 5.9; sound `Charge` snd 933420012 pitch 1.2 vol 0.525 on Target root |
| 4.567 | `Punch` rig (Forge) | 7 mesh layers (0.16-0.99 s) + about 75 emitters; destroyed at 7.567 |
| 4.567 | Sound `Explosion` snd 3802270141 at Character torso; shake | 0.4 s, 60, range 75 |
| ~7.1 | last punch smoke gone | smoke lifetimes up to 2.5 s |

Gaps between beats: 2.26 (grab hold) -> 0.707 (whoosh to kick) -> 0.483 (kick to kick) -> 0.083 (kick 2 to
crack, 5 frames) -> 0.367 (crack to wind-up) -> 0.667 (wind-up to punch). The rhythm accelerates into the crack,
then pauses for a readable wind-up before the finisher. Core action 4.57 s, tail to ~7.1 s.

## 3. Camera, screen and lighting
Shake helper: `ScreenshakeAtPoint` fires only for players within Range of the point; intensity x 0.05 = shaker
magnitude, roughness 9.

| t | Shake (dur / intensity / range) | Why |
|---|---|---|
| 2.967 | 0.25 / 40 / 50 | first kick: medium, short |
| 3.45 | 0.25 / 40 / 50 | identical second kick so the pair reads as a double tap |
| 3.533 | 0.4 / 100 / 100 | the crack is the story beat: 2.5x the kick intensity and twice the range |
| 4.567 | 0.4 / 60 / 75 | the finisher punch sits between the kicks and the crack: the crack, not the punch, is the climax |

- **ScreenFlash** colour (0, 85, 255), target transparency 0.5, fade in 0.15 s, hold 0.05 s, fade out 0.15 s
  (0.35 s total), plus `ContrastFlash` (ColorCorrection pop: brightness +0.1, contrast +2, saturation -1 for
  ~0.25 s). Both are gated to a camera within 100 studs of Character. Blue matches the glass burst, so the flash
  reads as light from the breaking medallion rather than a generic white hit (inferred).
- No lights, FOV, blur or highlight.

## 4. Mesh VFX
Both mesh sets are fired by `ForgeEmit` (the curve-driven emitter plugin), not by the in-house `MeshEmitModule`.
What that changes:
- Duration is `@EffectDuration` (a NumberRange). `@Duration` is only its fallback, so the `0.073` on
  `CircleMeshes` and the `1.321` on one punch layer are not what plays.
- Size, CFrame, transparency and spin follow per-channel bezier curves stored as binary attributes
  (`Part_Size_Curve`, `Part_CFrame_Curve`, `Mesh_Scale_Curve`, `Part_Transparency_Curve`, `Part_RotSpeed_Curve`).
  The plugin's default curve is cubic-bezier (0.215, 0.61, 0.355, 1), i.e. Cubic Out. The custom curves could not be
  decoded from the extract (see Gaps).
- The `@Part_TweenParams` / `@Mesh_TweenParams` / `@Decal_TweenParams` values present on some layers (Quint Out,
  Sine Out, Quad Out, Cubic Out) are `MeshEmitModule` attributes and are **ignored** on this path.
- The part is placed at Start's CFrame and lerped toward End in Start's local space; Start to End travel below is
  real motion. `@MinInitRot`/`@MaxInitRot` give a random initial rotation (degrees); `@Part_RotSpeed_Start/End`
  is a spin rate (radians/s) applied only on axes whose initial rotation is non-zero.
- Decal transparency runs from the Start decal's `@Transparency_Start` to `@Transparency_End` (all 1).

Mesh 8501563708 is a sphere-like file mesh used as a decal carrier: the visible thing is the decal texture
wrapped on it, with HDR colour x100 to x3.5 million (decal Color3 above 1 makes the texture glow).

### 4a. Kick rig (fired twice)

| Layer | Mesh / texture | Dur (s) | Start: pos (x, y, z), size | End: pos, size | Rotation | Transparency | Read |
|---|---|---|---|---|---|---|---|
| `CircleMeshes` | mesh 7472640445 (ring), white Neon MeshPart, double-sided | 0.73 | (0.1, 0.05, **-5.2**), 0.92 x 4.0 x 0.92 | (0.7, 0.14, **+1.4**), 14.5 x 0.67 x 14.5 | pitch 88.6 -> 89.2: ring plane faces along Z | part 0.875 -> 1 | a tall thin tube that collapses into a 14.5-stud flat ring while sliding 6.6 studs back along the kick line |
| `Wind2` | mesh 8501563708 + **flipbook decal** (HDR x3.38) | 0.15 | (2.2, 0.05, **+10.6**), 4.1 x 0.05 x 0.09 (mesh 1.03 x 0.05 x 0.04) | (0.9, -0.2, **-4.8**), 0.93 x 0.2 x 0.41 (mesh 0.23 x 0.2 x 0.21) | yaw -86.6 (long axis on Z), random roll 0-360 | part hidden, decal 0 -> 1 | a 4-stud needle streaks 15.4 studs in 0.15 s (103 studs/s) and shrinks to a blob as it arrives: the kick's air trail |
| `imp` | 8501563708 + flare tex 17230437889 (x100) | 0.2 | (0, 0, -7.4), 12.8 x 14.6 x 14.1 | (0.5, 0.1, -0.9), 25.2 x 25.6 x 24.4 | yaw -85 -> pitch -38; random 0-720 roll; spin 12 -> 1 rad/s | decal 0.85 -> 1 | flare sphere doubling in size in 0.2 s: the contact flash |
| `wind` | 8501563708 + tex 12318427672 smoky shockwave (x100) | 0.83 | (0.4, 0.2, -0.2), 18.3 x 19.0 x 17.8 | (0.1, 0.2, -3.9), 22.1 x 14.6 x 14.1 | pitch -38 -> 0; spin 14.4 -> 1.2 rad/s | 0.79 -> 1 | long smoky shell |
| `wind2` | same texture | 0.37 | (0.6, 0.15, +1.0), 22.9 x 23.8 x 22.3 | (0.2, 0.1, -3.6), 27.6 x 18.2 x 17.6 | pitch -38 -> 0, no spin | 0.79 -> 1 | mid-length shell |
| `wind3` | tex 13463779259 impact (x100) | 0.17 | (0.5, 0.2, 0.2), 19.8 x 20.6 x 19.2 | (0.1, 0.16, -3.8), 23.8 x 15.7 x 15.2 | pitch -38 -> 0; spin 14.4 -> 1.2 | **0.35** -> 1 | the brightest, shortest shell (the hit frame) |
| `wind7` | tex 12318427672, **black** decal | 0.5 | (-0.2, 0.04, +2.9), 21.0 x 21.8 x 20.4 | (-0.55, 0, -1.25), 25.3 x 16.7 x 16.1 | pitch -38 -> 0; spin | **0** -> 1 | an opaque black shell under the white ones: value contrast so the white shells read on bright skies |

Why these numbers:
- **Position.** Four shells start around the rig centre (z -0.2 to +2.9) and end 1.3-3.9 studs ahead. They move
  *through* Character's body in the kick direction, so the pressure visibly passes through the victim.
- **Size per axis.** All shells grow on X (+20-25%) and shrink on Y/Z (-25-30%): a sphere squashed into a lens
  that faces the kick, the way a pressure front flattens (inferred). Uniform growth would read as an explosion.
- **Rotation.** Pitch -38 -> 0 tips each shell upright as it travels, a small twist that keeps the decal pattern
  sliding across the surface. The 14 rad/s (~800 deg/s) spin that decays to 1.2 rad/s keeps the texture moving
  fast at contact and settles it as it fades.
- **Duration ladder.** 0.15 / 0.17 / 0.2 / 0.37 / 0.5 / 0.73 / 0.83 s: seven layers end at seven different
  times, so the kick decays in steps instead of all at once. The two shortest (needle and flash) carry the impact;
  the 0.8 s smoky shell carries the aftermath.
- **Transparency.** Start values 0.35 (impact) / 0.79 (smoky) / 0.85 (flare) / 0 (black) set the value order:
  black base, one bright core, two faint veils.

### 4b. Punch rig

| Layer | Mesh / texture | Dur (s) | Start: pos, size | End: pos, size | Rotation | Transparency | Read |
|---|---|---|---|---|---|---|---|
| `Circle` A | mesh 750305703 (ring), white Neon MeshPart | 0.99 | (0, 0.8, -7.75), 1.3 x 1.2 x 1.3 | (0, 0.8, -2.5), 14.2 x 0.34 x 14.2 | fixed (40.4, -90, -90): ring tilted 40 deg | part 0.9 -> 1 | small ring expanding 11x while moving 5.2 studs |
| `Circle` B | same | 0.99 | (0, 0.8, -1.5), 1.3 x 4.7 x 1.3 | (0, 0.8, +4.7), 25.3 x 0.6 x 25.3 | same | 0.9 -> 1 | second ring 6 studs further along, 20x growth: two concentric rings marching along the punch line |
| `Model` 1 | 8501563708 + tex 99385499297931 (x3529) | 0.57 | (0, 0.66, +4.45), 1.7 x 3.2 x 3.2, mesh 0.115 uniform | (0, 0.67, -4.84), 10.6 x 6.0 x 6.0, mesh 0.71 x 0.21 x 0.21 | fixed (76, -90, 0) | decal 0.8 -> 1 | a dot that shoots 9.3 studs and stretches 6x along its axis: a spear of force |
| `Model` 2 | tex 9572542664 (x3529) | 0.35 | (-0.5, 0.1, -1.2), 5.0 x 0.8 x 0.8, mesh 0.79 x 0.1 x 0.1 | (-0.65, 0.05, -3.4), 1.1 x 5.4 x 5.4, mesh 0.17 x 0.65 x 0.65 | (-57, 95, 178) -> (14, -86.5, 1): ~70 deg pitch plus a 180 deg roll | 0.8 -> 1 | a needle that flips into a fat disc: the knuckle flash |
| `Model` 3 | tex 9622368924, Top face (x3.5M) | 0.57 | (-0.6, 0.9, -6.0), 11.9 x 1.6 x 1.6, mesh 0.4 x 0.08 x 0.08 | (-0.6, 0.9, -0.8), 3.4 x 11.4 x 11.4, mesh 0.11 x 0.57 x 0.57 | fixed (14, 90, -180) | 0.7 -> 1 | a 12-stud spear that collapses into an 11-stud disc while sliding 5.2 studs |
| `Wind1` | mesh 4681227436 (wind tube), Neon, double-sided | 0.94 | (0.15, 0.7, -8.7), 7.2 x 22.7 x 7.2 | (-0.6, 0.9, +3.9), 22.6 x 6.5 x 22.6 | (-14, -90, -90) -> (14, 90, 90): flips end over end | mesh 0.89, part 0.97 -> 1 | a 22-stud tube that sweeps 12.6 studs and opens into a 22-stud wind disc: the follow-through wash |
| `wind5` | 8501563708 + tex 13276318464 impact (x100) | 0.16 | (0.6, 0.7, -0.3), 30.1 x 31.2 x 29.2 | (0.6, 0.7, -7.1), 36.2 x 23.9 x 23.1 | pitch 14 -> 52; random 0-720 roll | 0.4 -> 1 | the biggest object in the module, on screen for 10 frames: the impact frame |

Why:
- **Long-to-flat inversion** is the house trick for every punch layer: start long on one axis and thin on the
  others, end short on that axis and wide on the others (Model 2, Model 3, Wind1, Circle A/B). In 0.35-0.99 s the
  shape turns from a line (motion) into a disc (impact) without a second object.
- **Two rings 6 studs apart** with 11x and 20x growth give depth along the punch axis; the far one is bigger, so
  perspective reads as the blast travelling.
- **One huge short layer** (30-36 studs, 0.16 s) is the punch's impact frame; everything else is smaller and
  longer. Same pattern as the kick (`imp`, 0.2 s).
- HDR multipliers of 3,500 to 3.5 million are an authoring habit (the decal saturates to white); anything above
  ~5 looks the same.

## 5. Particle stack
About 290 emitters; all `EmitDelay` 0. Sampled every distinct role in each rig (all 41 Start, all 50 Kick, all 25
Break, ~45 of 75 Punch).

### 5a. Start rig (grab aura, Forge path with EmitDuration)
On the Forge path `EmitDuration` enables the emitter for that many seconds after the burst, so these become a
2 s pulse at 4-4.5/s, covering the four 0.45 s thuds.

| Role | Textures | Burst | Life | Size | Colour / light | Why |
|---|---|---|---|---|---|---|
| Pressure rings | 123667589944968, 103517272574292 (4x4), 134323380005873, 134331135780741, 80216495702435, 115448351999376 | 1-3 | 0.04-1.05 | 0 -> 3.6-7.75 | grey #4a4a4a-#7e7e7e, two **orange #ff5f2f**, LE 0-1, Brightness 0-43 | hand-sized (under 8 studs) so the grab is tight; random spin +-52-75 deg/s |
| Wind wisps | 139946503438976, 119303887930651 (4x4), 127670412975280, 108159585520170 | 1 | 0.06-0.75 | 0 -> 2.8-4.9 | grey, LE 0.8-1 | |
| Impacts | 108020794210441 (2x2), 116287218899961 (2x2), 16892268625, 16278603934 (4x4) | 1-4 | 0.04-0.39 | 1.5 -> 4.6-6 | orange #ff6c23 / #ff5f2f, Brightness 9-15 | orange heat on each squeeze pulse |
| Ground smoke (3.4 below, 1.3 ahead) | 105224678084304, 78267260240530, 111198654916397 (4x4), 78812417752389, 129479417003210, 97642476138458, 71503848625809 | 1-2 | 0.2-2.8 | 3.5-14 | grey #616161-#d4d4d4, LE -0.5 to 0.2, some Brightness 25-55 at LE 0.08 | streams 1.25 s; speeds up to 67 with drag 3-7, so puffs shoot out and stall |

### 5b. Kick rig (twice)

| Role | Textures | Count | Life | Size | Notes |
|---|---|---|---|---|---|
| Crescents | 18914193507, 17717027574, 95201740689377 | 1-4 | 0.03-1.6 | 0.5 -> 7.3-11 | transparency 0.85-0.93; RotSpeed 200-700, one at 674-5395 deg/s for 0.03-0.13 s (a smeared spin flash) |
| Spike star | 81798012443418 | 1 | 0.06 | 8.9 -> 0 | speed up to 340, Squash -2.8, velocity-parallel: a 4-frame forward spike |
| Impact sprites | 12713735498, 18350947061 (2x2), 129168684324286, 119469865097672, 139301047238085 (4x4) | 1 | 0.035-1.0 | 1.4 -> 9-16 | Impact6 drag 36 = sprite stops dead in place |
| Dark wave | 125733158394662 | 1 | 0.35-0.6 | 0 -> 17 | LE -1, Brightness 0: a dark ring behind the white ones |
| Ground puff (`Floor3`) | 140424072665073 (x4 emitters), 118589952908686, 10529371971, 14005262616, 74174863626781, 13911306541, 10365553480 | 1-4 each | 0.08-1.6 | 3.4-12.3 | smoke speed 28-48, drag 4-5, gravity -5 to -13; rings 10.7-12.3 studs |
| Pressure rings | same 6 ring textures as 5a, now white, 5.9-12.5 studs | 1-4 | 0.04-1.0 | | the grab aura scaled up 1.6x on contact |
| Burst / dusty impacts | 16278603934 (4x4), 108020794210441, 116287218899961 | 1-4 | 0.08-0.34 | 6.7-9.7 | `Dusty Impact` at LE -1 / Brightness 9: dark dusty pop |

### 5c. Break rig (medallion crack, 2.5 studs in front of Target, chest height)
Everything blue (#1958fe to #6998ff) and small (1.2-6.7 studs, two layers to 12-18): an object-sized burst, not a
body-sized one.

| Role | Textures | Count | Life | Size | Why |
|---|---|---|---|---|---|
| Crack decal sprites | 94057358812878, 96768078986783 | 2 + 2 | 0.137 | 0 -> 2.8 | Brightness 15, ZOffset 3: the crack drawn in front of the body |
| Glass shards | 83244742836459 (2x2), 123650427370302 (4x4), 98762333116575 (8x8) | 13 + 13 + 13 | 0.32-0.91 | peak 0.23-0.44, end 0 | speed 4-33, gravity -6 to -12, spin +-490: 39 tiny tumbling flakes |
| Rays | 136655763414544, 73360904138545 | 7 + 3 | 0.22-0.56 | 0 -> 6.7-11.9 -> 0 | Squash -2.5 -> 28: rays that stretch into needles as they die |
| Core glows | 11503727043, 85435722664150 (4x4), 134557993252093 (4x4), 85814758142614 (4x4), 120642051941385 (4x4) | 1-4 | 0.1-0.89 | 3-6.65 | LE -2 with Brightness 15-55 = saturated dark blue that does not wash out |
| Summoning ring | 124073863770655, 5755091589, 10762715160 (8x8), 73666309925862, 116306222762882, 15446757636, 73506891738239, 15347951850, 101256209538318 | 1-5 | 0.06-2.2 | 1.2 -> 17.9 | flash sprites 0.06-0.13 s at Brightness 43-77; one dark wisp (#1e1e1e) 1.1-2.2 s as the residue |

### 5d. HeavyWindupFlash (Target right arm)
Flare tex 11037564525, 3 particles, life 0.92 s, size 4.3 -> 0, colour white -> red #ff0c2c, Brightness 12,
LockedToPart; plus star tex 7216848832, 3.2 -> 0 over 0.43 s, spinning 333-389 deg/s. Shrinking glints that follow
the fist: the classic anime "telegraph" flash 0.67 s before the hit.

### 5e. Punch rig

| Role | Textures | Count | Life | Size | Notes |
|---|---|---|---|---|---|
| Core flashes | 100321885944106 (4x4), 99184148772370 (4x4), 83574205548902 (4x4), 75417230387731 | 1-5 | 0.04-0.3 | 2.6 -> 16.6; one 7.7 -> 30.6 | `impacto3` speed 275, Squash -0.9 -> 1.8: forward darts |
| Shockwave set | 100084549022864, 115342853537654, 72398861428273, 110269508727133 (4x4), 115609424139449, 125446463783524, 132802214729058, 129194290613004 | 1-2 | 0.34-3.0 | 10-20 | two are **black** (#000000, LE 0) at 15-18 studs: value contrast again |
| Big wind (`BigWind`) | 134884555599758, 102133554299530, 87502307350831, 119035166260918, 16877947889, 94127130628036 | 1-2 | 0.09-1.6 | 7.4-11.9 | one at RotSpeed 2600-5100 for 0.1-0.2 s |
| Waves and shocks | 83840274526878, 99893018273288, 81348561347595, 11820076505, 134323380005873, 123667589944968, 114681073274543 | 1-4 | 0.1-1.0 | 5.7-32.7 | speeds 2-56 outward |
| Needle lines | 138412190990658, 76511400738241 | 1 | 0.03-0.05 | 3.2 -> 16.5; 1.6 -> 8.3 | speed 404-808, drag 52, Squash +0.3 -> -2.7: 2-3 frame streaks |
| Speed lines | 126301869400828 | 1 + 1 | 0.08-0.84 | 3.25 -> 0 | one white Brightness 14, one black: paired light/dark lines |
| Side flash | 130316879750562, 134323380005873, 123667589944968, 76067629611984, 75626826621495 | 1 | 0.2-1.5 | 8-21 | colour #5f5f5f -> black over life |
| Ground smoke | 129479417003210, 105224678084304, 78757677359825 (4x4), 84296947750332, 140112533856157, 78812417752389 | 1-2 | 0.2-2.5 | 5.9-10 | speed 5-78, drag 4, gravity -4 to -11 |

## 6. Beams, trails, sound, scripting
No beams or trails.

**Sound**: 6 module sounds plus 4 shared grapple hits. The glass break is played at volume 10 and pitch 1.5 (bright,
loud, short) together with a dedicated crack sample at volume 3: the crack is the loudest beat, matching the
strongest shake. The charge sample is pitched up 1.2 for the wind-up, the whoosh up 1.1.

**Scripting**:
- One `Fire` that yields 4.6 s with `task.wait` literals; a spawned loop plays the four thuds in parallel.
- Three emit paths in one file: `ForgeEmit` for the rigs authored with curve attributes (Start, Kick, Punch),
  plain `EmitParticles` for the Break rig and the arm flash.
- Rigs are cloned once per beat and destroyed by timer (3-5 s). The Kick rig is cloned twice rather than re-emitted.
- No validity checks after the first frame: if either model is removed during the 4.6 s, later beats index
  a missing `HumanoidRootPart`/`Torso`/`Right Arm` and error.

A cleaner way to run a beat list that survives the characters leaving:

```lua
--!strict
type Beat = { at: number, run: () -> () }

-- Runs beats at absolute times; stops as soon as any required instance leaves the DataModel.
local function runBeats(beats: { Beat }, required: { Instance })
	table.sort(beats, function(a, b) return a.at < b.at end)
	task.spawn(function()
		local elapsed = 0
		for _, beat in beats do
			task.wait(beat.at - elapsed)
			elapsed = beat.at
			for _, inst in required do
				if not inst:IsDescendantOf(game) then
					return
				end
			end
			beat.run()
		end
	end)
end

-- runBeats({
-- 	{ at = 0, run = startGrab },
-- 	{ at = 2.967, run = kick }, { at = 3.45, run = kick },
-- 	{ at = 3.533, run = crack }, { at = 3.9, run = windUp }, { at = 4.567, run = punch },
-- }, { attackerRoot, victimTorso })
```

## 7. Why it works, flaws, rules
Works:
- **A rhythm, not a list.** Beats get closer (0.71, 0.48, 0.08 s) into the climax and then open up (0.37, 0.67 s) for
  a telegraphed finisher. The 0.083 s crack after kick 2 makes the medallion break look caused by that kick.
- **Shake hierarchy carries the story**: 40, 40, 100, 60. The narrative beat (crack) outranks the finisher.
- **Colour story**: orange accents on the grab and kicks, a blue-only burst plus blue screen flash for the crack,
  neutral grey for the punch. The one blue moment is the one that matters.
- **Every shock layer has a black twin** (black decal shell `wind7`, black shockwave sprites, LE -1 dark waves)
  so the white additive layers stay readable on bright backgrounds.
- **Mesh motion through the body**: shells start at the centre and end past the victim, giving direction to what
  would otherwise be a sphere.

Flaws:
- `@Duration`/`@*_TweenParams` values on the Forge layers are dead data and mislead anyone tuning them.
- No speed parameter, no `CanPlayEffect` distance gate on the rigs, no existence checks across 4.6 s of yields.
- Volume 10 on one sound is far outside the module's other values (0.5-3) and will clip in a mix.
- HDR decal colour of x3.5 million is noise; it behaves the same as x5.

Rules:
1. Sequence a combo as absolute beat times; shorten the gaps toward the key beat (0.7 -> 0.5 -> 0.08 s) and leave
   0.35-0.7 s before a telegraphed finisher.
2. Rank shakes by story importance, not by attack order; give the key beat 2-2.5x the others and double its range.
3. Pair the key beat with a 0.35 s tinted screen flash (to 0.5 transparency) in the effect's colour plus a contrast
   flash, gated to 100 studs.
4. For a kick or punch shell, use 4-5 sphere-decal layers of 18-25 studs with durations spread 0.15-0.85 s;
   grow X ~20%, shrink Y/Z ~25%, travel 3-4 studs through the target, pitch them -38 -> 0, spin 14 -> 1 rad/s.
5. Add one opaque black shell or black shockwave sprite under the white ones.
6. Give each impact one huge (25-36 stud) layer that lives only 0.15-0.2 s.
7. Convert motion into impact by inverting axes: long-thin Start, short-wide End.
8. Telegraph a finisher with a 0.9 s shrinking flare on the striking limb, white -> the attack colour.

Anti-patterns seen: dead `TweenParams` on curve-driven layers; unchecked yields across seconds; a 10x volume outlier.

## Gaps
- Forge curve attributes (`*_Curve`, decal `FlipbookTextures`) are stored as binary and could not be decoded, so
  the exact easing of the Forge mesh layers and the `Wind2` flipbook frame ids are unknown; the plugin default
  (Cubic Out) is assumed where noted.
- The animation is not in the extract, so which character stands where (and therefore the true direction of the
  mesh motion relative to the strike) is inferred from attachment offsets and parenting.
- Shared sounds `GrappleHit1-4` ids were not looked up.
