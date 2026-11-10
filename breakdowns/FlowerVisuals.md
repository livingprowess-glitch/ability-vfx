# FlowerVisuals

**What the player sees.** A pink petal-themed kit of three moves: a ground dust kick followed by a 20-35 stud forward petal blast, a double body-flash and hop followed by a wide wave of five petal comets that fly 40-75 studs, and a slash that plants a spinning violet beam-and-trail cage at a target point for a server-chosen duration.

**Category.** Projectile / slash / persistent AoE zone (three entries in one module).

**Size.** Script 196 lines. 487 instances: 277 ParticleEmitters, 13 mesh layers, 13 beams, 10 trails, 5 sounds, 1 highlight, 1 point light (inert), 6 body movers.

**Arguments.** `Fire(_, { character, string, speed, position, duration })`. The first parameter is ignored. `speed` divides every animation-sync wait, so the effect stays locked to an animation played at a different rate. `position` (a CFrame) and `duration` are used only by `Trap`. There is no distance cull; only the shakes are range-limited.

Palette: hot pink #ff58d8 / #ff40ff / #f673ff for everything magical, neutral grey #5e5e5e to #bababa for air and dust, violet #9d2eff for the trap trails.

---

## Timeline

`s` = the `speed` argument. Times in seconds from `Fire`.

### Entry `Petal Dance`

| t | what fires | values |
|---|---|---|
| 0 | `FlowerStartup` cloned to the root part CFrame | destroyed at 5 s |
| 0 | 16 ground emitters under `startup` (2.5 studs below root, i.e. floor level) burst | counts 1-17, default 5 if no attribute, per-emitter delay honoured |
| 0 | 3 mesh rings | 0.65 / 0.65 / 1.0 s, Cubic Out |
| 0.633 / s | Gate: continues only if the character's `Status` folder still holds `MoveActive` | cancelled moves show the wind-up but no blast |
| 0.633 / s | `FlowerDance` cloned to the root CFrame: `petal` box (10 emitters) + `Throw` (3 attachment groups, about 46 emitters) | destroyed 7 s later |
| 0.633 / s | 5 mesh layers | 0.6 / 0.6 / 0.6 / 0.7 / 0.9 s, Cubic Out |
| 0.633 / s | Sound `fire1` | id 3518168170, pitch 2.25, volume 0.8 |
| 0.640 / s | Sound `Start` | id 6159732610, pitch 1.8, volume 1.5 |
| about 0.63/s + 2.2 | Last smoke (life 2.23 s) gone | |

Length: 0.63 s wind-up, about 0.9 s of readable blast, 2.2 s of residue. Cleanup at 0.63/s + 7 s.

### Entry `Blossom Wave`

| t | what fires | values |
|---|---|---|
| 0 - 0.6 | Highlight on the character pulses twice | pink (1, 0.667, 1); each pulse 0.15 s to fully opaque fill and outline, 0.15 s back to invisible. Not scaled by `s` |
| 3.6 | Highlight destroyed | |
| 0.4 / s | Gate on `MoveActive` | |
| 0.4 / s | `Dust` part placed on the ground under the character (ray 25 studs down, ignoring characters and effect debris; falls back to torso height minus 0.4) | 14 grey ring/crescent emitters, 46 particles, sizes 10-24 studs, lives 0.08-1.1 s |
| 0.4 / s | Sound `hopdodge` | id 6959654349, volume 3.5 |
| 0.4 / s | Shake 1 | duration 0.25, intensity 40, only within 30 studs |
| 0.867 / s | Shake 2 | duration 0.3, intensity 55, range 30 |
| 0.867 / s | `VFX` part at root * (0, 0, -3): about 100 emitters across 6 attachments spaced 2 to 11 studs ahead | destroyed 8.5 s later |
| 0.867 / s | 5 comet parts spawned at random X ±10, Y -6..+8 around that point, each pushed forward at 80-150 studs/s | 4 trails + 7 streaming emitters each |
| +0.5 | Comets stop dead; their emitters, trails and lights are disabled | travel 40-75 studs |
| +0.5 .. +3.2 | Trails (0.6-1.1 s) and shards (up to 2.7 s) fade | |
| +8.5 | Parts destroyed | |

Length: 0.87/s wind-up, 0.5 s of travel, about 2.7 s of decay.

### Entry `Trap`

| t | what fires | values |
|---|---|---|
| 0 | `SwipeDown` cloned to the root CFrame: `slash` (about 45 emitters) + `arc` ground box (4 emitters, 126 particles) | destroyed at 5 s |
| 0 | Sound `BigFlick` | id 9114462930, pitch 2, volume 1 |
| 0 | 3 slash-plane meshes (a 4th is malformed) | 0.65 / 0.7 / 0.75 s |
| 0.6 / s | `Trap` model pivoted to `position`; its loop sound starts | id 104670405954997, pitch 1.35, volume 0.45, looped |
| 0.6 / s onward | Cage runs: 13 beams, 6 orbiting trails, about 30 emitters streaming at 3-60 particles/s | parts spin at 8 and 14 rad/s |
| 0.6 / s + duration | Every emitter, beam and trail disabled; sounds stopped | beams vanish in one frame; particles and trails finish their lifetimes (up to 2.5 s) |
| 0.6 / s + duration + 5 | Model destroyed | |

---

## Camera, screen and lighting

| effect | when | numbers | why |
|---|---|---|---|
| Highlight double pulse | Blossom Wave, t = 0 | 2 x (0.15 s in + 0.15 s out), fill and outline both to 0 transparency, colour (1, 0.667, 1) | two beats in 0.6 s read as a charge "ding-ding" and cover the first 0.4 s before any geometry exists. Going to fully opaque turns the character into a flat pink silhouette for 1-2 frames, which is a per-character impact frame |
| Shake 1 | Blossom Wave, hop | 0.25 s, intensity 40, 30 stud range | the hop/launch. Smaller than the release so the pair escalates |
| Shake 2 | Blossom Wave, release (+0.467 / s) | 0.3 s, intensity 55, 30 stud range | 1.4x stronger and 20% longer than the first. Range-gated, so spectators further than 30 studs get none |
| PointLight in `VFX` | never | Range 0, Brightness 5, #ff8cfa | authored but its range is never raised, so it lights nothing. Dead instance |

Both shake intensities are well above the helper's default of 15. The exact unit is not in the extract (see Gaps); the dispatcher's simpler shake treats intensity as hundredths of a stud of camera offset, which would make these 0.40 and 0.55 studs `(inferred)`.

Petal Dance and Trap have no camera or screen effect. No FOV, blur or colour correction anywhere in the module.

---

## Mesh VFX

All use the two-part Start -> End tween (size + CFrame, fade to transparency 1), Neon material, greys #a2a2a2-#f8f8f8. Offsets are relative to the root part: Y up, negative Z forward.

### FlowerStartup (wind-up, at the feet)

| layer | mesh | Start -> End size | position / rotation | dur, easing | transp. | why |
|---|---|---|---|---|---|---|
| spinz | 4681227436 (swirl) | 4.0 x 1.1 x 3.8 -> 13.3 x 4.0 x 13.1 | Y -2.0 -> -0.8; yaw -90 -> 135 deg (225 deg of spin) | 0.65 s Cubic Out | 0.8 -> 1 | rises 1.15 studs while spinning: air being drawn up around the legs |
| spinx | 1851169338 (flat ring) | 1.9 x 0.19 x 1.9 -> 15.7 x 0.66 x 15.7 | Y -2.1 -> -2.5 (stays on the floor) | 0.65 s Cubic Out | 0.7 -> 1 | 8.2x ground ring: the footprint of the move |
| spin0 | 7430299023 (ring) | 4.7 x 1.9 x 4.7 -> 15.6 x 1.6 x 15.6 | Y -1.2 -> -1.5, yaw flips 180 deg | 1.0 s Cubic Out | 0.8 -> 1 | the slow copy; outlasts the other two by 0.35 s so the wind-up never goes empty before the 0.633 s release |

All three end at 13-16 studs across and never exceed 30% opacity: a wind-up must not compete with the release.

### FlowerDance (release, down the lane)

| layer | mesh / texture | Start -> End size | travel (Z) | dur | transp. | why |
|---|---|---|---|---|---|---|
| Mesh2 | SpecialMesh 8501563708 + decal 73599635411123 (HDR x1.39) | 2.0 x 1.6 x 1.6 -> 21.1 x 5.8 x 5.9 | -8.9 -> -23.7 (14.8 studs forward) | 0.6 s | 0 -> 1 | the only layer that starts fully opaque and moves forward: it is the projectile read. 10.8x longer, 3.7x wider |
| ehe1 | 4681227436 | 0.44 x 2.4 x 0.44 -> 10.2 x 35.0 x 11.6 | -25.3 -> -21.5 | 0.6 s | 0.5 -> 1 | a needle that inflates into a 35 stud tube lying along the lane: the full reach, shown at once |
| Mesh4 | 7183193418 | 1.5 x 2.9 x 1.8 -> 9.7 x 28.9 x 11.7 | -13.9 -> -18.9, rolls 90 deg | 0.9 s | 0.45 -> 1 | second tube, 0.3 s longer, rolling: keeps the lane alive after the first fades |
| ez5 | 7472102456 (ring, standing upright facing the lane, pitched 15 deg) | 2.7 x 0.3 x 2.7 -> 19.3 x 0.7 x 19.3 | -28.5 -> -8.7 (19.9 studs backward) | 0.6 s | 0.35 -> 1 | a ring that grows 7x while rushing back toward the caster |
| EmitMesh | 1851169338 (ring, tilted 50 deg) | 2.6 x 1.25 x 2.6 -> 18.9 x 0.7 x 18.9 | -36.2 -> -4.9 (31.3 studs backward) | 0.7 s | 0.45 -> 1 | same idea from the far end of the lane |

Two rings travel backward 20-31 studs while the opaque core travels forward 15. Rings that start small at the far end and arrive large at the caster look like shock fronts seen in perspective, and the opposing motion makes the 0.6 s blast feel faster than any single layer moves.

### SwipeDown (Trap cast)

Three discs share one centre (1.3 studs above root, 0.5 ahead) and differ only in rotation:

| layer | mesh | Start -> End size | rotation change | dur, easing | transp. |
|---|---|---|---|---|---|
| 5 | 7211026250 | 3.3 x 1.5 x 3.3 -> 22.6 x 4.1 x 22.1 | pitch -30 -> +15 deg, yaw flips 180 | 0.65 s Cubic Out | 0.7 -> 1 |
| 7 | 93715862823147 | 1.5 x 1.4 x 1.5 -> 21.8 x 2.3 x 21.9 | pitch +30 -> -85 deg (115 deg) | 0.7 s Quint Out | 0.85 -> 1 |
| 6 | 5922911838, colour #888888 | 5.6 x 2.3 x 5.6 -> 21.7 x 4.3 x 21.7 | about 105 deg pitch plus yaw | 0.75 s Cubic Out | 0.8 -> 1 |

All three are standing on edge (rolled 90 deg), so each is a vertical disc in the swing plane. Sweeping their pitch by 45-115 deg while they grow 4-14x draws the downward arc of the arm as three overlapping fans. Durations 0.65 / 0.7 / 0.75 s stagger the fade by 0.05 s per layer.

A fourth model, `Wind` (mesh 7430299023, 4.7 -> 20.9 studs, 1.05 s), has its end pose named `2` instead of `End`, so the mesh helper cannot find its target `(inferred to fail or be skipped)`.

`Trap` has no mesh layers; it is beams, trails and particles.

---

## Particle stack

"Perp" = VelocityPerpendicular, "Par" = VelocityParallel. Counts are `EmitCount`.

### Ground kick (FlowerStartup `startup`, 16 emitters; and Blossom Wave `Dust`, 14 emitters)

| role | textures (flipbook) | count | lifetime (s) | speed / drag | size (studs) | transparency | LE / Br / Z | why |
|---|---|---|---|---|---|---|---|---|
| Faint grey rings | 70839003017395, 74406026456360, 126755071876766, 86909596823538, 95143770508905, 10176632695, 94660750010418, 85563186076856, 111453160791180 | 1-3 each | 0.07 - 0.87 | 0 - 0.7 | 0 -> 8-21 | start 0.37-0.83, never below | LE 1 on most, colour #5e5e5e-#e9e9e9, Z 0.5-1 | 6-9 different ring textures at 5-60% opacity each sum to one soft, varied ground ring. Short lives (most under 0.35 s) keep it a pop |
| Crescents | 18903726795 (4x4), 15011468690 (4x4), 99188828191044 | 4-7 | 0.08 - 0.3 | 0 - 1 | 0 -> 10 / 16 / 24 | opaque to 36%, out by 100% | LE 1, Br 0.1, Z 1 | linear 0 -> 24 growth in 0.08-0.25 s: the fastest element, marks the instant of the hop |
| Dust puffs | 13464599286 (4x4), 16871608254 (4x4), 14945509165 (4x4), 74149687949243 (4x4) | 3-17 | 0.19 - 1.7 | 18-73, drag 6-13 | 0.3 -> 3.5; 0 -> 3-5 | | colour #7c7c7c-#b9b7ba, LE 0.1-1 | small (3-5 stud) grey puffs with high drag stop within about 3 studs: scuffed ground |

Everything in the wind-up is grey. Pink is withheld until the release, so the colour change itself marks the hit.

### Release blast (Blossom Wave `VFX`, about 100 emitters; Petal Dance `Throw` reuses three of its groups at 0.63x scale)

| role | textures (flipbook) | count | lifetime | speed / drag | size | LE / Br / Z | why |
|---|---|---|---|---|---|---|---|
| Star flash (impact frame) | 14376801605 | 1 + 1 | 0.056 | 0 | 26.2 -> 9 (30%) -> 0 | LE 1, pink, Squash +1 on one and -1 on the other | two copies squashed on opposite axes form a 4-point cross that collapses in 0.056 s (3 frames) |
| Wide flash | 15446757636 | 2 | 0.06 - 0.13 | 0, Par | 33.5 -> 18 (20%) -> 0 | LE 1, Br 5; one copy has ZOffset 36.9 | starts at full size and only shrinks: no ramp-up, so frame 1 is the brightest. The ZOffset 36.9 copy is pushed in front of all other layers |
| Core discs | 17576286921 (4x4) | 1 + 1 | 0.4 and 0.2 | 7 | constant 17.3 and 11.5 | Br 25, Z 2.4 | constant-size flipbooks: the animation is in the sheet, not the curve |
| Speed needles | 17627858096 (4x4), 17093828340, 13516631074, 15008391648 | 1-3 each, about 14 emitters | 0.08 - 0.26 | 50-1260, drag 98-304, Par | 0 -> 8-16 at 16% -> 0 | each texture exists as a black copy (Br 0) and a pink copy (LE 1 or LE -5, Br 15-25), Z 2 | speed 1000+ with drag 200+ means the particle covers its whole 4-6 stud path in the first 2 frames then freezes while Squash 0 -> 3 stretches it 4x. Black twin under pink twin gives a dark core line inside the glow |
| Shock rings | 12444217105, 18356099314, 9641756324, 14944284850, 11037291253, 12318427204, 10859315454 | 1-4 each | 0.2 - 1.9 | 0 - 524 (drag 15-30) | 0 -> 15-26 | LE 1, Br 0-2 | the fast ones (speed up to 524, drag 30, life 0.25) are rings shot down the lane that stall after about 12 studs |
| Grey wind sheets | 123866157846687, 15811890822, 82976800193138, 104218984555791, 107952360237462, 138007004868818, 13938113399 | 2-6 each | 0.2 - 3.0 | 9-16, spread 7 | 0 or 7 -> 17-32 | LE 0.4-1, Br 0.05-2, colour #bababa -> #252525 | narrow 7 deg spread at 9-16 studs/s: big translucent discs drifting down the lane for up to 3 s. The only long-lived large layer |
| Crescent blades | 14915920641 (4 variants), 16781387184 | 2-7 | 0.5 - 1.4 | -18..88, drag 2.8, locked | 0 -> 15-29 | LE 1, Br 2 / 15 / 50 | the same crescent at three brightness tiers; the Br 50 copy (3 particles) is the white-hot edge, the Br 2 copies are the body. RotSpeed 900-1400 deg/s on one set |
| Petal flipbooks | 12797637625 (4x4), 13802408466 (4x4), 604055608, 10794722258 | 12 each, 16 emitters | 0.06 - 1.4 | 6-98, drag 2 | 0 -> 0.6-1.3 -> slightly smaller | LE 0.3 or -0.25, Br 5, Z 1.5 | about 190 small petals. Half are VelocityParallel with Squash -0.75 -> +0.94 in the first 4% (a stretch-pop on birth), half are billboard discs. Two LE values (0.3 and -0.25) give light and dark petals in one cloud |
| Shards / glitter | 17729113135 | 100 | 0.6 - 2.7 | 21-82, drag 3, spread 40 | 1.6 (±1.6) -> 0 | LE 0.6, Br 3 | the one high-count emitter. Linear shrink to 0 over up to 2.7 s is the lingering sparkle |
| Stars and specs | 14565299450, 8187306179, 10954163697, 6763679282, 12077561720 | 10-26 each | 0.13 - 1.0 | 24-199, drag 10-17, gravity -15 to -19 on stars | 0.4-0.9 (stars), 0 -> 3-9 -> 0 (streaks) | Br 10, Z 3.5-7 | high Z offsets (3.5 to 7) force the tiny bright bits in front of the big sheets so they are never hidden |
| Sparks | 15526320791, 11349678373 | 5-15 | 0.09 - 0.28 | 56-712, drag 5-29, Par, Squash 2-3 | 4-5.7 -> 0 | LE -1 Br 15, or LE 1 Br 5 | |
| Front smoke | 129209312158817, 125085407527682 (4x4) | 7 + 7 | 2.23 | 28-113, drag 4, gravity -6 | 0 -> 9-12.6 | colour #959595-#b3b3b3, Br 2 | grey residue; outlives everything pink except shards |
| Rocks | 129208717139526 | 8 | 0.54 | 36-181, drag 3.9, gravity -159 | 0 -> 0.8 -> 0 | #969696, transparency 0.2 | |

Layout: the attachments sit at 2, 3.2, 5, 6 and 11 studs ahead of the spawn point, so the burst has depth along the lane instead of being one flat card.

### Comets (Blossom Wave `Trail` part, 5 copies, streaming for 0.5 s)

| emitter | texture | rate (/s) | lifetime | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| shards | 17729113135 | 250 | 0.6 - 2.7 | 0, drag 3, disc | 0.24 -> 0 | about 125 per comet: glitter dropped in place along the path |
| Debree | 15423959208 (4x4) | 102 | 0.9 - 1.3 | 6-37, drag 15 | 2.2 constant | Br 10 |
| petal | 13802408466 (4x4) | 100 | 0.2 - 0.84 | 4-33, drag 2, backwards | 0 -> 0.64 | |
| DarkSmoke1 / Smoke2 | 15072761142 (4x4), 11663275362 (4x4) | 25 / 15 | 0.2 - 1.4 | 0-3 | 0 -> 4.6-6.3 | LE 1, Z 5 and -1 |
| Glow | 135150056074860 | (burst 5) | 0.15 | 0, locked | 14.6 constant | Br 10, Z 5.25, transparency 1 -> 0.91 -> 1: a 9% opacity head glow |
| late sparks | 18255957108 (8x8), 11649480479 (2x2) | 12 / 18.5 | 3 / 0.5 | 0-27 | 4.5 / 0.35 | |

Zero-speed particles from a part moving at 80-150 studs/s paint a 40-75 stud line of glitter that then decays in place.

### Trap cast slash (`SwipeDown.slash` and `arc`)

| role | textures | count | lifetime | size | LE / Br | notes |
|---|---|---|---|---|---|---|
| Slash flipbooks | 111372328934818 (4x4), 12697203738 (4x4), 16121920335 (4x4) | 1-5 | 0.128 - 0.153 | 0 or 6.5 -> 10.6-11.6 | Br 15-21, pink, Z 0.1 | |
| White tops | 17202494311 (4x4), 9181472195 (4x4), 16216750064, 13780268621, 16734954586 | 1-3 | 0.02 - 0.3 | 4-5 -> 10-13; 0 -> 19; 0 -> 36 | Br 2.5-5, Z -0.02 to +0.1 | the 0 -> 36 stud sheet at 0.11-0.26 s is the flash |
| Grey shocks | 99188828191044, 126755071876766, 86909596823538, 140362134524123 (black), 70839003017395, 17409991165, 17440856011 | 1-2 | 0.04 - 0.36 | 0 -> 8-16 | one LE -1, one pure black | 40-110 ms rings; black and subtractive copies add a dark rim |
| Ground petals (`arc`, a 16.8 x 0.86 x 19.1 box at floor level) | flower 16879659749 (4x4) x2, specs 10558378459, smoke 16867368702 (8x8) | 35 + 35 + 26 + 30 | 0.73 - 2.65 | flowers 0 -> 0.5-0.9 -> 0; smoke 7.7 | LE 1, Br 1.6-5, locked | 126 particles spread over a 17 x 19 stud floor patch: flowers bloom and close (size 0 -> peak at 50% -> 0) |
| Blade parts (`out` x3, 12-13 studs long, 4-8 studs ahead) | 15866433884 (4x4), 17257674193, 13802408466 (4x4) | fractional 2.5-5 | 0.05 - 1.2 | under 1 stud | Br 25-50 | sparks emitted from three blade-shaped volumes so they outline the slash |

### Trap cage (streaming while active; nothing is burst-emitted)

| role | textures | rate (/s) | lifetime | size | notes |
|---|---|---|---|---|---|
| Petals | 15866433884 (4x4), 13802408466 (4x4) | 60 + 60 | 0.74 - 1.48 | 0 -> 1.0-1.7 -> 0 | disc emission, speed 0-108, drag 12 |
| Lingering streaks | 604055608 (2x2) | 9 + 9 | 0.2 - 2.5 | under 1 | locked |
| Big rings / crescents | 135535427438365, 15642850379 (4x4), 99188828191044, 89987616093488 (4x4), 14152783729 (4x4), 1084996536, 71941075803889 | 8.7 - 49 | 0.08 - 0.49 | 0-4 -> 17-28 | RotSpeed 370-1830 deg/s; with lives under 0.2 s and 30-49/s there are always 4-8 on screen, which reads as a continuous spinning blur |
| Ground waves | 13521391318 (4x4), 16940439225 (4x4), 13800461961 (4x4), 10196107097 (4x4), 10859315454, 120493156524890, 13440561704 | 2.9 - 8.7 | 0.25 - 1.5 | 0 -> 10-33 | 3.65 studs below centre (floor). One uses LightEmission 2 |
| Wind and smoke | 125422171811940, 113502772093702, 17662509953 | 7.5 - 15 | 0.17 - 1.5 | 0 -> 13-16; smoke 2.7 -> 6.4 | smoke colour #a79a8b, LightInfluence 0.65, gravity -13 |

---

## Beams and trails

**Comet ribbons** (Blossom Wave). Each comet is an invisible 7.8 stud ball with attachments 1.98 studs below and 3.70 above centre (5.7 stud ribbon). Four trails share that pair, all #ff58d8, FaceCamera:

| texture | lifetime | Brightness / LE | width | texture length | job |
|---|---|---|---|---|---|
| 8047694722 | 1.10 s | 2 / 1 | 1 -> 0 | 55, static | long soft tail |
| 8047697188 | 0.96 s | 2 / 1 | 1 -> 0 | 17, static | second pattern at a different scale |
| 125075188090964 | 0.60 s | 6 / 1 | constant 4x (22.7 studs) | 0.5 | wide glow halo around the ribbon |
| 71757009749415 | 0.86 s | 5 / 0.3 | 1 -> 0 | default | the solid core; opaque from 20% to about 50% |

At 80-150 studs/s a 1.1 s lifetime would give a 90-165 stud tail, but the comet stops at 0.5 s, so the tail is the whole 40-75 stud path and then shortens from the back.

**Trap orbit trails.** Six trails on a part spinning at 14 rad/s (2.2 rev/s). Each ribbon is 7.56 studs tall at radius 7.5-10 studs, heights -2.5 / 0 / +2.5. Tex 71757009749415, #9d2eff, Brightness 29.5, lifetime 0.25 s, WidthScale 0 -> 0.15 -> 0 (so 1.1 studs wide at the middle, pointed at both ends). 0.25 s x 14 rad/s = 3.5 rad, so each trail draws a 200 degree arc; six of them overlap into a closed ring of streaks.

**Trap beams.** 13 beams on a part spinning at 8 rad/s (1.27 rev/s), all LightEmission 1, colour black -> white -> black along the length (additive black is invisible, so the gradient fades both ends without a transparency curve), transparency floor 0.75:

| group | count | geometry | texture, scroll | why |
|---|---|---|---|---|
| Rising ribbons | 4 (90 deg apart) | from centre to 17 studs up and 7 out, CurveSize ±8, width 20 -> 10, 50 segments | 119874656073545, speed 2.15 | curved walls leaning outward |
| Outer ribbons | 4 | to 15 up and 20 out, CurveSize ±12, width 20, 100 segments, ZOffset 1 | same texture, length 45 wrap | larger, static-texture shell |
| Pillar | 1 | vertical, 27.9 studs, width 50 -> 40, ZOffset 3 | 80581895176084, speed -1.075 | the column of light. Negative scroll moves it opposite to the ribbons |
| Low arcs | 2 + 2 | chords of 21.9 and 32.9 studs bowed by CurveSize ±13.8 / ±20.7, width 10 | 70818276561887, speed 1.08-1.2 | each pair forms a closed oval on the ground: the zone boundary |

Three spin rates (8, 8, 14 rad/s) on three parts mean beams, burst source and trails never line up the same way twice.

## Sound

| entry | id | pitch | volume | when | why |
|---|---|---|---|---|---|
| Petal Dance | 3518168170 | 2.25 | 0.8 | release | pitched up 2.25x: shortens to under half length and brightens to suit a light element |
| Petal Dance | 6159732610 | 1.8 | 1.5 | release + 0.007 / s | second layer one frame late so the transients do not sum into a click |
| Blossom Wave | 6959654349 | 1 | 3.5 | hop (0.4 / s), parented to the dust part | the loudest sound in the module, on the wind-up rather than the release. The release itself has no sound here |
| Trap | 9114462930 | 2 | 1 | cast | |
| Trap | 104670405954997 | 1.35 | 0.45 | looped for `duration` | quiet bed (0.45) so a long-lived zone does not fatigue; stopped, not faded, at the end |

All one-shots are parented to an effect part, so they are positional.

## Scripting technique

1. **Speed-normalised sync.** Every wait tied to the animation is `seconds / speed` (0.633, 0.4, 0.467, 0.6). Purely cosmetic timings (highlight pulse, 0.5 s comet flight) are not scaled.
2. **Cancel gate.** After each wind-up wait, the script checks a marker (`MoveActive` under the character's `Status` folder) before spawning the release. A stunned or cancelled caster shows the wind-up only.
3. **Ground snap.** A 25 stud downward ray from the root, excluding the characters folder and the effects folder, places the dust on the actual floor. The code also samples the floor's colour (terrain material colour, or part colour) but never applies it.
4. **Physics-driven projectiles, visual only.** Each comet is an unanchored invisible part pushed by a velocity mover with unlimited force, so no per-frame code runs. After 0.5 s the velocity is zeroed and every emitter, trail and light under it is switched off; the part lingers 8 more seconds so particles and trails die naturally.
5. **Persistent zone by enable/disable.** The trap's emitters are authored enabled with real `Rate` values; the script just parents the model, starts the loop sound, and after `duration` disables emitters, beams and trails and stops sounds. Lifetime = duration + 5 s.
6. **Self-spinning rigs.** Trap parts carry an angular velocity constraint (8 or 14 rad/s about Y) and a zero-velocity mover to hold position, so rotation is free.
7. **Two emit paths.** Petal Dance's startup uses its own loop (delay then emit, default count 5); everything else uses the shared helper.

Fresh generic versions:

```lua
local Debris = game:GetService("Debris")

-- Wind-up -> gated release, kept in sync with an animation played at `speed`.
local function playGatedRelease(character: Model, speed: number, windupSeconds: number, release: () -> ())
	task.wait(windupSeconds / speed)
	local status = character:FindFirstChild("Status")
	if status and status:FindFirstChild("MoveActive") then
		release()
	end
end

-- Visual-only comet: fly straight, stop, shut down emitters, let residue fade.
local function launchComet(template: BasePart, origin: CFrame, speed: number, flightTime: number, lingerTime: number)
	local comet = template:Clone()
	comet.Anchored = false
	comet.CanCollide = false
	comet.CanQuery = false
	comet.CFrame = origin
	comet.Parent = workspace

	local attachment = Instance.new("Attachment")
	attachment.Parent = comet
	local mover = Instance.new("LinearVelocity")
	mover.Attachment0 = attachment
	mover.MaxForce = math.huge
	mover.VectorVelocity = origin.LookVector * speed
	mover.Parent = comet

	task.delay(flightTime, function()
		comet.Anchored = true
		for _, item in comet:GetDescendants() do
			if item:IsA("ParticleEmitter") or item:IsA("Trail") or item:IsA("Light") then
				item.Enabled = false
			end
		end
	end)
	Debris:AddItem(comet, flightTime + lingerTime)
end

-- Persistent zone: run for `duration`, then wind down without popping.
local function runZone(zoneTemplate: Model, where: CFrame, duration: number)
	local TweenService = game:GetService("TweenService")
	local zone = zoneTemplate:Clone()
	zone:PivotTo(where)
	zone.Parent = workspace

	task.delay(duration, function()
		for _, item in zone:GetDescendants() do
			if item:IsA("ParticleEmitter") or item:IsA("Trail") then
				item.Enabled = false
			elseif item:IsA("Beam") then
				-- fade instead of switching off
				local fade = Instance.new("NumberValue")
				fade.Value = 0
				local base = item.Transparency
				fade.Changed:Connect(function(alpha)
					local keys = {}
					for _, key in base.Keypoints do
						table.insert(keys, NumberSequenceKeypoint.new(key.Time, key.Value + (1 - key.Value) * alpha))
					end
					item.Transparency = NumberSequence.new(keys)
				end)
				TweenService:Create(fade, TweenInfo.new(0.3), { Value = 1 }):Play()
			elseif item:IsA("Sound") then
				TweenService:Create(item, TweenInfo.new(0.3), { Volume = 0 }):Play()
			end
		end
	end)
	Debris:AddItem(zone, duration + 5)
end
```

## Why it works / what to steal

1. **Grey wind-up, coloured release.** All wind-up layers (rings, dust, meshes at 70-85% transparency) are neutral grey; the theme colour appears only at the hit. The hue change marks the impact as much as the flash does.
2. **Escalate paired beats.** Shake 40 for 0.25 s on the hop, then 55 for 0.3 s on the release, 0.467 s apart. The second is about 1.4x the first.
3. **Gate the release on a "still casting" marker** after every wind-up wait, and divide sync waits by the animation speed.
4. **Opposed mesh travel down a lane.** One opaque core moving forward 15 studs plus two rings moving backward 20-31 studs while growing 7x, all in 0.6-0.7 s.
5. **Show the full reach at once.** A needle that inflates into a 35 stud tube in 0.6 s tells the target exactly where the hitbox is.
6. **Black + colour twins for speed lines.** Same texture, one pure black (Brightness 0), one bright (Brightness 15-25), identical motion. Gives a dark core and reads on any background.
7. **Speed 1000 / drag 200 needles.** Extreme speed with extreme drag places a particle 4-6 studs out in 2 frames, then Squash 0 -> 3 stretches it. Lifetime 0.08-0.26 s.
8. **Impact frame from two squashed copies.** One flash texture at Squash +1 and -1, size 26 -> 0 in 0.056 s, makes a collapsing cross.
9. **Brightness tiers on one sprite.** Crescent at Brightness 2, 15 and 50 (counts 4-7, 4, 3): body, glow, white-hot edge.
10. **Depth along the lane.** Split a blast across attachments at 2, 3, 5, 6 and 11 studs ahead.
11. **Front-load tiny bright bits with ZOffset 3.5-7** so sparks and stars are never hidden by the 20-30 stud sheets.
12. **One high-count emitter only.** 100 shards (or 250/s on comets); every other layer is 1-35.
13. **Comets leave zero-speed glitter.** The part moves, the particles do not, so the path is drawn and then decays in place for up to 2.7 s.
14. **Four stacked trails per ribbon:** two patterns, one solid core, one 4x-wide glow at half the lifetime.
15. **Zones: three rotation rates and counter-scrolling textures** (8, 8, 14 rad/s; beam scroll +2.15, +1.1, -1.08) so the loop never visibly repeats. Short-lived fast-spinning sprites at 30-50/s fake continuous motion.
16. **Fade beam ends with a black-white-black colour gradient under LightEmission 1** instead of a transparency curve.
17. **Layer two one-shot sounds 7 ms apart**, pitched 1.8-2.25x, for light elements.

## Flaws / anti-patterns

- The trap's entry burst (11 emitters under the `Start` attachment, counts 2-9, Rate 0) is never emitted, because the trap model is never passed to the emit helper. The zone just appears. The `EmitDelay` 0.2 / `EmitDuration` 2 attributes on its streaming emitters are likewise unused.
- Trap beams are switched off in a single frame when the duration ends, while particles and trails fade. Visible pop. The script tries to fade point lights that do not exist.
- The `VFX` point light has Range 0 and is never animated: the one light in the module does nothing.
- Floor colour is sampled and thrown away; dust is always grey, including on grass, sand or snow.
- The downward raycast is done twice with identical arguments.
- The highlight tweens to transparency 0 rather than the template's authored 0.65 / 0.5, so those values are ignored; it is destroyed 3 s after it became invisible.
- No distance culling: about 100 emitters, 5 physics parts and 20 trails spawn for every client regardless of range.
- Unanchored physics parts for visuals can be nudged by other forces and cost physics ownership; a tween or per-frame CFrame is deterministic.
- `Wind` mesh model in `SwipeDown` has its end part misnamed, so one authored layer is lost.
- Fractional emit counts (1.5, 2.5, 2.7, 3.5, 3.75, 16.667) from editor scaling.
- `SwipeDown` has no PrimaryPart, unlike the other burst models.
- Blossom Wave's release has no sound of its own; the only audio is on the hop 0.467 s earlier.
- `Fire` yields; `position` must be a CFrame and `duration` non-nil for `Trap` or the call errors after the cast effect has already played.

## Gaps

- The shake helper's implementation of intensity (units, falloff with distance, decay curve) was not located in the extract; the 0.40 / 0.55 stud figure is inferred from the dispatcher's simpler shake.
- `SwipeDown` and `Trap` stored model pivots are not in the dump; offsets are given relative to their `Root` parts.
- Whether the trap parts are anchored is not in the dump (defaults omitted); the presence of angular-velocity constraints implies they are not.
- Behaviour of the mesh helper when the `End` sibling is missing is inferred.
- The server side that sets `MoveActive`, `position` and `duration` is outside the extract.
