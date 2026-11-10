# StarLariat

**What the player sees.** The caster glows gold, launches off the ground in a gold star-burst with spinning wind rings, glows blue in the air, then comes down 7 studs in front of the take-off line with a 50-65 stud blue shockwave, ground cracks, smoke and rocks; 0.4 s after landing a second, larger star flare detonates and two sets of spiralling beam cones open upward.
**Category.** Slam/AoE (leap + landing), two-beat.
**Size.** Script 211 lines. 357 instances: 252 ParticleEmitters, 16 MeshParts + 2 Parts with SpecialMesh+Decal (9 mesh layers), 8 Beams, 2 Highlights, 1 Sound, 0 trails, 0 lights.

Arguments: the shared context (to reach the dispatcher), `Character`, `Speed` (animation speed multiplier). No distance cull at module level (the shake helper culls by range itself).

## Timeline

`s` = Speed. The second half of the animation plays 1.75x faster, so later waits are divided by `1.75 * s`.

| t (s from Fire) | What fires | Values |
|---|---|---|
| 0 | `FanCheer` Highlight cloned onto the character, fill and outline start at 1 | tween to fill 0.45 / outline 0 in 0.35 s (Sine InOut); gold (255, 227, 115); DepthMode Occluded |
| 0.5 | FanCheer fade-out tween | 0.3 s back to 1; the instance is destroyed at 0.6, so the fade is cut after 0.1 s |
| 0.65/s | gate: `MoveActive` tag present | else stop |
| 0.65/s | **Take-off.** Caster's own client only: screen particles "Stars" for 0.35 s + ContrastFlash | |
| 0.65/s | `LariatJumpModel` cloned to `workspace.Debris`, pivoted to root CFrame; 4 mesh layers fired; `leap` part emits 46 emitters (all EmitDelay 0) | meshes 0.45-0.8 s; particles 0.05-1.34 s; model destroyed +3 s |
| 0.65/s | Screenshake at root | 0.5 s, intensity 60, range 60 studs |
| 1.079/s (+0.75/1.75) | `StarCheer` Highlight | blue (107, 164, 255), fill 0.492, outline 0.077; same 0.35 in / 0.5 hold / 0.3 out / destroyed at 0.6 |
| 1.364/s (+0.5/1.75) | **Landing.** Caster's client: Stars 0.35 s + ContrastFlash | no gate re-check here |
| 1.364/s | `LariatSlamModel` cloned, pivoted to root CFrame; sound `Impact` at the model root position; 5 mesh layers; `starpow` part emits ~200 emitters | meshes 0.8-1.3 s; destroyed +3 s |
| 1.364/s | Screenshake at root (the root position captured now) | 0.25 s, intensity 45, range 40 |
| 1.364/s + 0.0097/s | `LariatBeam` cloned and pivoted to root; the 4 `LBeams` beams enabled | each: Brightness -> 15 and TextureSpeed -> 9 over 0.65 s Quint; flat transparency 0.4 -> 1 over 0.5 s; disabled at +0.65 |
| + 0.0091/s more | the 4 `ABeams` beams, same treatment | |
| 1.364/s + 0.4 (authored EmitDelay) | **Second pulse:** 26 flare/shock emitters, 2 ray emitters, 16 coloured shockwave emitters, 2 smoke emitters | sizes up to 55-64 studs, lifetimes 0.1-1.45 s |
| 1.364/s + 0.5 (authored EmitDelay) | `stars` x2: 15 blue + 6 gold star sprites | speed 54-181, life 0.45-1.05 |
| 1.364/s + 3 | Slam model and beam model destroyed (crack decals authored for 5.74 s are cut here) | |

Total about 4.4 s at speed 1; the action is 0.65 to 2.3 s.

Why these times: 0.65, 0.75, 0.5, 0.017 and 0.016 are animation keyframe gaps; dividing by speed (and by 1.75 for the accelerated second half) keeps both beats on the foot-leaves-ground and landing frames. The 0.4 s authored delay on the flare group is not speed-scaled: it is a fixed "detonation after impact" beat. 0.4 s is long enough for the first shock rings (0.1-0.3 s lifetimes) to clear so the second pulse lands on a clean frame.

## Camera, screen and lighting

| When | Effect | Numbers | Why |
|---|---|---|---|
| 0 | Gold highlight on caster | fill 0.45, outline 0, in 0.35 s | Wind-up tell: opponents see a gold glow 0.65 s before take-off. Gold is the "fan" colour and matches the take-off burst (#ffc343) |
| 0.65/s | Shake | 0.5 s, 60, range 60 | Strongest shake of the move is on the *launch*, selling leg power; range 60 because the caster is about to travel |
| 0.65/s and 1.364/s | ContrastFlash (caster only) | ColorCorrection: 0.1 s tween to Brightness 0.1, Contrast 2, Saturation -1, tint (163,163,163); after 0.05 s tweened back over 0.1 s; removed at 0.25 s | A 3-frame black-and-white punch-in = impact frame. Only for the caster so bystanders are not flashed by every nearby fighter |
| 0.65/s and 1.364/s | Screen particles "Stars" (caster only) | 0.35 s | Camera-space stars; reinforces the star theme without world clutter |
| 1.079/s | Blue highlight | fill 0.49, outline 0.08 | Colour switch gold -> blue announces the second beat and matches the landing palette (#2575ff, #3064c5) |
| 1.364/s | Shake | 0.25 s, 45, range 40 | Shorter and weaker than launch because the 0.4 s delayed flare needs a still camera to read (inferred) |

No lights, no FOV change, no blur.

## Mesh VFX

All layers are untextured Neon MeshParts in white/light grey with a high start transparency fading to 1, tweened Start -> End by MeshEmitModule. Offsets are relative to the caster root at the moment of firing (forward = -Z, ground is about y -3).

### Take-off (`LariatJumpModel`), centred under the caster

| Layer | Mesh id | Colour | Start size -> End size | Start y -> End y | Yaw | Dur | Easing | Transp |
|---|---|---|---|---|---|---|---|---|
| wind3 | 4681227436 (swirl ring) | #f8f8f8 | (5.58, 1.54, 5.41) -> (18.71, 5.58, 18.33) | -1.77 -> -0.15 | -105 -> +120 (225 deg) | 0.45 | Cubic Out | 0.8 -> 1 |
| spin3 | 4681227436 | #acacac | (6.30, 1.74, 6.10) -> (19.71, 6.29, 19.71) | -1.66 -> -0.23 | -135 -> +90 (225 deg) | 0.55 | Cubic Out | 0.85 -> 1 |
| wind | 7430299023, double-sided, flipped 180 on Z | #a2a2a2 | (5.39, 2.16, 5.39) -> (17.93, 1.88, 17.93) | -1.38 -> -1.63 | -90 -> +90 (180 deg) | 0.75 | Cubic Out | 0.9 -> 1 |
| SlashWind3 | 5423346840 (wide ring) | #a7a7a7 | (15.48, 1.65, 14.87) -> (2.77, 4.94, 2.67) | -1.80 -> +1.57 | -5 -> 180 (185 deg) | 0.8 | Quad Out | 0.7 -> 1 |

Why:
- **Two copies of the same swirl mesh, 30 degrees apart, 0.45 s and 0.55 s, #f8f8f8 and #acacac.** Different phase, duration and value break the symmetry of a single mesh so the ring looks like turbulent air instead of one spinning object.
- **3.3x radial growth (5.5 -> 18-20 studs) with height tripling (1.5 -> 6) and a 1.5 stud rise.** The ring both spreads and lifts: a ground blast that follows the caster upward.
- **225 degrees in 0.45-0.55 s, Cubic Out.** About 70% of the turn happens in the first 0.15 s: a whip, then drift.
- **SlashWind3 is the inverse layer:** a 15-stud flat ring collapses to a 2.8-stud column 4.9 tall while rising 3.4 studs. This is the air being pulled up behind the jumper; it gives the take-off a vertical line. It is the most opaque layer (0.7) because it ends small.

### Landing (`LariatSlamModel`), centred 7 studs in front of the root

| Layer | Mesh id | Colour | Start size -> End size | Start y -> End y | Rotation | Dur | Easing | Transp |
|---|---|---|---|---|---|---|---|---|
| SlashWind6 (wide low shock) | 6351288405, double-sided, flipped | #fcfaff | (17.20, 6.45, 17.20) -> (65.46, 15.96, 65.22) | +1.09 -> +1.18 | yaw 175 -> 0 | 1.3 | Quad Out | 0.96 -> 1 |
| SlashWind2 (swirl) | 4681227436, double-sided | #ffffff | (9.62, 10.58, 9.62) -> (52.92, 14.43, 52.92) | +0.39 -> -1.20 | yaw 175 -> 0 | 1.3 | Quad Out | 0.92 -> 1 |
| SlashWind4 (rising bowl) | 6351288657, double-sided, flipped | #f8f8f8 | (9.37, 5.27, 9.76) -> (37.95, 27.72, 37.90) | +4.67 -> +7.74 | yaw -5 -> 175 | 1.0 | Quad Out | 0.93 -> 1 |
| SlashWind3 (collapsing column) | 5423346840 | #a3a2a5 | (62.92, 6.71, 60.41) -> (9.11, 11.42, 8.76) | +1.14 -> +8.02 | yaw 175 -> 0 | 0.8 | Quad Out | 0.89 -> 1 |
| SlashWind5 (textured ring) | Part + SpecialMesh 8501563708; Decal tex 18766556311 on Top face, colour white at HDR x3.92 | part #a3a2a5 | part (16.77, 7.60, 7.61) -> (14.19, 40.04, 40.09); mesh scale (0.733, 0.253, 0.244) -> (0.621, 1.332, 1.288) | +4.66 -> +0.26 | lies on its side (Z 90), spins 270 deg about vertical | 1.3 | Part Quad Out, Mesh Quint Out, Decal Quad Out | 0.2 -> 1 |

Why:
- **Position: 7 studs forward of the root, not on it.** The lariat arm and the victim are in front of the caster; centring the shock there keeps the caster's silhouette outside the densest overlap.
- **Size ladder 38 / 53 / 65 studs.** Three end diameters so the rings never coincide; the widest is the faintest (0.96).
- **Height tiers.** One layer hugs the ground (y -1.2), one sits at waist height (y +1.2), one rises to +7.7 and grows to 27.7 tall. The landing fills a dome, not just a disc.
- **Counter-motion.** SlashWind5 *descends* 4.4 studs while SlashWind4 and SlashWind3 *rise* 3-7 studs: down-then-up reads as slam then rebound.
- **Collapsing column again (63 -> 9 studs wide, rising 6.9).** The same "implode upward" device as take-off, 4x larger: it prefigures the beam cones that open at the same spot.
- **Quad Out 0.8-1.3 s** (gentler and 2x longer than the take-off's Cubic Out 0.45-0.8): a heavy impact needs a longer settle than a launch.
- **Decal at HDR x3.92** is the only mesh layer allowed to be bright; one detailed, bright ring over four haze layers.

## Particle stack

### Take-off burst (`leap` part on the ground under the caster, 46 emitters, all at 0.65/s)

| Role | Count | Textures | EmitCount | Life (s) | Speed / Drag | Size (studs) | Transparency | Colour | LE / Brightness | Z | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold core flash ("3", Center3) | 4 | 18143597709 (4x4), 70574682513107, 79011503859879 (4x4), 16030531648 (4x4) | 2-3 | 0.05-0.19 | 0 | 5.4-11.9, slight growth | 0 -> 1 or 0 | #ffc343 | 1 / 10-25 | -1 to 0 | VelocityPerpendicular, LockedToPart, Squash noise +-1.3 |
| Gold flipbook swirls ("4") | 8 | 15642850379, 75499158209761, 138949781338061, 95444149177305 (all 4x4), 135535427438365, 115277291970389 | 1-3 | 0.14-0.46 | 0-12 | 0 -> 11.3-18.5 | 1 -> 0.11 at 10% -> 1, or 0.64-0.84 -> 1 | #ffc343 | 1 / 2-15 | -0.5 to 1 | RotSpeed -65 to -326, TimeScale 0.7 |
| Gold shock disc + dots | 2 | 14355738489 (4x4), 8511527728 | 6 / 25 | 0.2 / 0.2-0.27 | 0 / 59-104, drag 13.4 | 0 -> 26.9 / 1.5 -> 0 | 0 | #ffc343 | 0.5 / 15 | 5 / -1 | the 25 dots are the only fast sparks |
| Grey wind and shock rings | 20 | 17433812238, 15602659755, 124692159307028, 92949373282527, 74406026456360, 87860081484419, 70395408679231, 95752524558827, 111453160791180, 95143770508905, 94660750010418, 85563186076856, 110552790604831, 105473414882660, 18786056829, 98068304051362, 110902722360768, 115661242557765, 91248024453794, 114459010571697 | 1-6 | 0.05-1.34 | 0-1.4 | 0 -> 12-28 | start 0.35-0.87, end 1 | white / #747474 / #939393 / one black | 0-1 / 0.05-0.3 | 0-1 | VelocityPerpendicular; the shockwaveN set sits on an attachment rotated -90 on X, 0.75 above the part |
| Smoke | 3 | 91230378159183, 74149687949243 (4x4), 17077942641 | 2 | 0.07-0.73 | 0-114, drag 22 | 0 -> 16-26 | 0.84-1 | white / #b3b3b3 | 0 | 0 | very faint |

Why: the take-off is the only gold moment. Twelve gold emitters at Brightness 10-25 over ~25 near-invisible grey rings: a saturated core that reads "star" with a wide desaturated skirt that reads "air". All sizes are tuned to end between 12 and 28 studs, the same band as the mesh rings (18-20), so particles and meshes fuse.

### Landing (`starpow`, 13.99 x 1 x 14.21 part on the ground 7 studs ahead, ~200 emitters)

The landing reuses the take-off `hit` group at 2.11x size (shock disc 56.9, dots speed 125-219), recoloured blue #437fff for the core while the flipbook swirls stay gold #ffc343. Gold-inside-blue is the visual link between the two beats.

| Role | Emitters | Textures (sample) | EmitCount | Delay | Life (s) | Speed / Drag / Acc | Size (studs) | Transparency | Colour | LE / Brightness | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Impact frame sprites | ImpactShine, ImpactSpark, Impact, PunchImpact, impacto, "15" x2, QS1, C1 | 72663269358847, 77199206279972, 127828697061298, 82623418759453, 11762072190, 18172046748, 10365551141 | 1-5 | 0 | 0.02-0.12 | ~0 (the "15" pair: 1242 studs/s for 0.02-0.03 s) | 16-39 | 0 or below 0 (-0.01, -0.2: forced opaque) | white / #2555ff / #3967ff | 1 (impacto -0.25) / 0.1-45 | 1-4 |
| Blue core disc set (`pow.Impact` x2) | Glow, Shock, extra, Shard, Wind | 15556583761, 15603784204, 15603804067, 15134750202, 14355738489, 14046537645, 15347950119, 14271209798, 15008355158, 14833584451, 15602640682, 15056130357, 15602659755, 15556040181, 15008670938 | 2-7 | 0 | 0.03-0.41 (Wind up to 1.19) | 0-42; Shard 122-529 with drag 3-75 | 0 -> 12-43 | 0 -> 1 through 0.85-0.96 at 43-57% | #2575ff and white | 1 / 2-60 (two Shock layers LE -0.1 and -0.3, Brightness 0 = dark ring) | 0-4 |
| Flickering impact streaks | 4 | 15343221274 (4x4) | 1 | 0 | 0.09-0.24 | 210 with drag 22, or 0 | 7-14.6 | 0 | #3064c5 and white | 0 / 55 | 1-2 |
| Giant faint rings | Impact245/580 x4, SW1, SW2, Spec19, the 20 unnamed `A` rings | 10176632695, 12402901395, 18172055789, 18150009889 (4x4), 16879789169, 18781673034, 18781804767, 127940423551603, 18527700887, 8048608283 | 1-2 | 0 | 0.04-1.89 | ~0 | 0 -> 20-94 (Impact245/580 reach 94 studs) | 0.47-0.9 -> 0.99 | white / #626262 / #1e1e1e | 0-1 | 0 |
| Ground decals | floor2, crack1, crack, floor1 | 99911247720869, 17137667240 (4x4), 99197004872210, 138241506642100 | 1 | 0 | 2.39 / 5.74 | 0 | constant 20.4-20.6 | 0 -> 1 (11 keys); floor2 0.56 -> 1 | black / white | 0.6-0.8 / 0 | 0 |
| Ground wind (Attachment4) | 8x, 8, ground, ground2, Wind2, circle, rotating, wave, Lines, Glow, DarkSmoke1 | 8642185170, 10859315454, 9660494013, 18140149348, 16026345008, 9572518235, 9572238730, 9556807995, 867619398, 15072761142 | 1-21 | 0 | 0.3-1.2 | 0-9 (DarkSmoke1 74-93) | 0 -> 15-48 | 0.7-0.98 | white / greys | 0-1 | -2 to 0.1 |
| Smoke plumes | Attachment2 Smoke/Smoke2, `Smoke` attachment (3 above ground, 7 emitters), stomp4/5, smokkk*, smoke2*, new smoke*, RoughSmoke, msmoke 2 | 116535655897049, 116686317011720 (4x4), 125085407527682, 131667932715858, 13464599286, 13455668887, 13336761812, 96092264894202, 83337784980211, 106361267446501 (8x8), 16867447521, 138231890129613, 117501948203370, 7216851093 | 4-23 | 0 | 0.17-5.9 (typ. 0.5-2.5) | 12-229, drag 3-12, Acc y -5 to -250 (and +159 on the two rising plumes) | 0 or 5 -> 5-17 | 0.3-1 -> 1 | #5d5d5d, #7d7d7d -> #414141, #353535, white | 0-1, mostly 0.3-0.6 | -0.5 to 3 |
| Rocks | Rocks | 12283794847 (2x2) | 55 | 0 | 0.35-1.72 | 25-75, drag 3.5, Acc y -28 | 0 -> 0.3 -> 0 | 0 | #434343 | 0 / 1.5 | 1 |
| Blue smoke/space dust (direct children) | Shocks x2, Smoke, Space Smoke 1, sadasda | 72835570049188 (2x2), 136568996602345, 92739826225814, 85509538173824 | 7-15 | 0 | 0.5-3 | 0.2-189, drag 2-8, Acc y +6 to +10 | 0 -> 4.5-19 | 0 -> 1 | 5-key ramps: #c8d0ff -> #3d74e1 -> #112959 -> #081329 -> #050b15; sadasda gold #fff7c3 -> #e1ab39 -> dark | 0.5 / 15-22 | -1 to 2 |
| **Second pulse (EmitDelay 0.4)** flares | FLARE x4, Flare16New x2, Flare170New, outter, Rainbow x2, Thing | 14827671171, 108270101876122, 12105193694, 90155137627841, 17496393760 | 1-3 | 0.4 | 0.1-0.3 (four layers 1.0-1.45) | 0-1; Thing 99 with drag 32 | 0 -> 37-64 | 0 -> 1 | #becbff -> #3478e0 -> #0f2951 -> #061120 -> #03080e | 1 / 5-55 | 0.5-3 (Thing 17.9) |
| Second pulse shock sprites | Shocks x12, sadasda x3 | 96507975999098, 106384825026670, 136926348489476, 94372556195062, 128717402708509, 139517706091511, 132288777435815 | 1-5 | 0.4 | 0.1-0.9 | ~0.2 | 0 -> 32-64 | 0 -> 1 | same ramp | +1 on the long ones; -0.5 and -1 with Brightness 23-25 on the 0.1-0.2 s ones | 0 |
| Second pulse rings | Rays, Wave (3.7 up), shockwave1-6 (1.65 up), shockwave1-9 (2.34 up), smoke1/2 | 17110934285, 11646725448, 13280251453, 15694384576, 105620597187485, 9841260857, 15056677063, 18949767472, 91485173614603, 106324357388744, 128859179370323, 76134858400570, 84248727325765, 121870028648303 | 1-5 | 0.4 | 0.04-1.13 | 0 (smoke 15-192) | 0 -> 22-69 | 0.4-0.89 -> 1 | #ffc870 (rays), #3778ff, white | 0.2-1 / 0.1-12 | 0-2 |
| Stars | stars x2 | 80930725267920 | 15 blue (#3167ca) + 6 gold (#cf9a39) | 0.5 | 0.45-1.05 | 54-181, drag 10 | 0 -> 5.17 at 47% -> 0 | 0 | | 1 / 5 | 1.44 |

Why the landing stack works:
- **Three time bands.** 0.02-0.12 s opaque impact sprites (some with transparency below 0 so they are fully solid for 1-3 frames), 0.1-1.3 s rings and wind, 0.5-5.9 s smoke/cracks/rocks. Each band has a different job: frame, shape, weight.
- **Negative LightEmission.** Several short shock sprites use LightEmission -0.25 to -1 with Brightness 23-25. That renders a dark, high-contrast shape for 0.1-0.2 s inside the bright flare, which is what makes the blue read as "impact frame" rather than glow.
- **Colour ramps to near black.** The blue layers end at #03080e, so with LightEmission 1 they self-fade to nothing and with 0.5 they turn to dark smoke: one emitter gives glow first and soot second.
- **Smoke physics.** Speeds 40-230 with drag 5-12 give a burst that stops in 0.1-0.2 s, then gravity of 5-25 studs/s^2 sinks it slowly. Rocks get less drag (3.5) and more gravity (28) so they arc.
- **Ground-aware emitters.** Two smoke emitters carry `UseGroundColor` (one also `GroundOnly`) so the shared helper tints them to the floor material.
- **Counts.** The 55-rock burst and 20-25 spark/smoke bursts are the only counts above 20; every ring is 1-9.

## Beams/trails

No trails. `LariatBeam` holds two parts of 4 beams each; in both, four holder attachments sit 2.7-4.0 studs off-axis at 0/90/180/270 degrees, each with a `front` and `back` attachment 25-36 studs apart, so the four beams form a 4-bladed spiral funnel.

| Set | Texture | Width0 -> Width1 | CurveSize | Segments | TextureLength / Speed | Colour | Authored transparency | Initial state |
|---|---|---|---|---|---|---|---|---|
| LBeams (inner, fires first) | 70818276561887 | 4.09 -> 53.57 | +4.71 / -4.71 | 100 | 0.4 / default 1 | white, LightEmission 1 | 1 at 0, 0.42 at 40%, 0.85 at 56%, ~1 from 65% | enabled in template but Brightness 0 |
| ABeams (outer, +0.009 s) | 118544890847568 | 4.54 -> 101.61 | +4.68 / -4.68 | 555 | 0.4 / 9 | #4281ff | 0 until 46%, 0.43 at 55%, 0.96 at 79%, 1 | disabled, Brightness 15 |

Runtime: each beam gets Brightness -> 15 and TextureSpeed -> 9 over 0.65 s (Quint), and a flat transparency driven from 0.4 to 1 over 0.5 s (a per-frame NumberValue -> `NumberSequence.new(value)`), then is disabled at 0.65 s.

Why: beams give a continuous volumetric cone (4.5 wide at the root, 54 and 102 at the far end) that particles cannot. Opposed CurveSize (+4.7 / -4.7) bends each ribbon into an S so four of them read as a twist. TextureLength 0.4 with speed 9 makes streaks race outward. Starting at transparency 0.4 rather than 0 avoids a solid white cone at the first frame.

## Sound

`Impact` id 115081216021648, volume 0.85, played once at 1.364/s at the slam model's root position (world point, so it does not follow the caster). No sound at take-off in this module; no pitch tricks.

## Scripting technique

- **Model-per-beat.** Each beat is one Model in `Effects` with an invisible 0.1-stud `Root` PrimaryPart at the caster-root position. Clone -> parent to `workspace.Debris` -> `PivotTo(root CFrame)` -> loop children: Models fire as mesh layers, BaseParts other than the PrimaryPart emit. All relative offsets (7 studs forward, 2.5 down) are authored by where things sit relative to `Root`.
- **World-locked.** Beats are not welded; they stay where the caster was at that frame while the caster keeps moving.
- **Status highlight as a telegraph.** Clone a template Highlight, set both transparencies to 1, tween to the template's values, tween back, destroy.
- **Local-only screen feedback.** ContrastFlash and screen stars only when the caster is the local player; world shake for anyone inside the range.
- **Beam fade.** Authored gradient replaced at runtime by a flat tweened value.

Fresh generic beat player:

```lua
type BeatOptions = { lifetime: number? }

-- Plays one authored "beat" model: child Models are mesh layers (Start/End pair),
-- child BaseParts are particle carriers. `fireMeshLayer` and `emitAll` are your own helpers.
local function playBeat(template: Model, at: CFrame, fireMeshLayer: (Model) -> (), emitAll: (Instance) -> (), options: BeatOptions?)
	local beat = template:Clone()
	beat:PivotTo(at)
	beat.Parent = workspace.Debris

	for _, child in beat:GetChildren() do
		if child:IsA("Model") then
			fireMeshLayer(child)
		elseif child:IsA("BasePart") and child ~= beat.PrimaryPart then
			task.spawn(emitAll, child) -- emitters may carry their own delays
		end
	end

	task.delay(if options and options.lifetime then options.lifetime else 3, beat.Destroy, beat)
	return beat
end

-- Telegraph glow: fade a highlight in, hold, fade out, then remove it.
local TweenService = game:GetService("TweenService")
local function pulseHighlight(template: Highlight, character: Model, fadeIn: number, hold: number, fadeOut: number)
	local glow = template:Clone()
	glow.FillTransparency, glow.OutlineTransparency = 1, 1
	glow.Parent = character
	TweenService:Create(glow, TweenInfo.new(fadeIn, Enum.EasingStyle.Sine), {
		FillTransparency = template.FillTransparency,
		OutlineTransparency = template.OutlineTransparency,
	}):Play()
	task.delay(fadeIn + hold, function()
		local out = TweenService:Create(glow, TweenInfo.new(fadeOut), { FillTransparency = 1, OutlineTransparency = 1 })
		out.Completed:Once(function() glow:Destroy() end)
		out:Play()
	end)
end
```

## Why it works / what to steal

1. Two beats, two colours: gold take-off, blue landing, with a character highlight in the next beat's colour 0.3-0.65 s before each.
2. Carry a little of beat one's colour into beat two (gold swirls inside the blue slam, 6 gold stars among 15 blue).
3. Reuse the same emitter group at 2.1x size for the bigger beat instead of authoring a new one.
4. Add a delayed "detonation" pulse 0.4 s after impact, authored as EmitDelay on emitters inside the same model, with sizes 1.2-1.5x the first pulse (55-64 vs 35-45 studs).
5. Give every impact three lifetime bands: 0.02-0.12 s opaque frame sprites, 0.1-1.3 s rings, 0.5 s+ smoke/cracks/rocks.
6. Mesh layers: 4-5 per beat, end diameters on a ladder (38/53/65), heights on tiers (ground, waist, +8), one layer that collapses inward and rises, start transparency 0.7-0.96.
7. Rotate swirl meshes 175-225 degrees during the tween; use Cubic Out 0.45-0.8 s for a launch and Quad Out 0.8-1.3 s for a heavy landing.
8. Offset the landing centre toward the victim (7 studs forward) rather than under the caster.
9. Shake: 60 for 0.5 s at launch, 45 for 0.25 s at landing, range 40-60. Flash only on the acting player's client.
10. Use dark sprites (LightEmission below 0, Brightness 20+) for 0.1-0.2 s inside a bright flare to create contrast.
11. Beams for volumetric cones: Width0 4-5, Width1 50-100, opposed CurveSize +-4.7, TextureSpeed 9, four around an axis.

## Flaws / anti-patterns

- Both highlights are destroyed at 0.6 s while their 0.3 s fade-out starts at 0.5 s, so they pop off at two-thirds opacity. Destroy on tween completion instead.
- Highlight timings are not divided by `Speed`, the beats are; at high speed the glow lags the move.
- `MoveActive` is checked only once (before take-off). A caster interrupted in the air still gets the landing, beams and shake.
- The landing shake uses a root reference captured at Fire; fine, but there is no nil check on the character after the long waits.
- Crack/floor emitters are authored for 5.74 s but the model is destroyed at 3 s: cracks vanish abruptly with ~48% life left. Either lengthen the debris time to 6 s or shorten the lifetime.
- ABeams use Segments 555 on four beams 100 studs wide; 100 (as on LBeams) is visually equivalent and far cheaper.
- The authored beam transparency gradients are thrown away by the flat runtime fade, so the soft root/tip falloff is lost and the cone has a hard far edge.
- ~250 emitters in one move, about 200 of them in a single frame at landing, with no distance cull or quality scaling.
- An unused `TargetEffect` emitter sits loose in the Effects folder; several emitters have fractional EmitCounts (1.5, 2.02, 3.38).

## Gaps

- Mesh and texture images were not viewable; shapes are inferred from names, sizes and motion.
- The contents of the "Stars" screen-particle preset (in the ScreenParticles module) were not studied here.
- Exact world orientation of the beam cones after pivoting (the model's PrimaryPart is the rotated `ABeams` part, not `Root`) could not be confirmed without rendering; "opens upward/forward from the landing point" is inferred from template offsets.
