# 360Lightning

Charged spinning weapon slash. Despite the name, the palette is orange/amber (`#ff6d33`, `#ff9a54`, `#fb7d12`),
not blue. 166 emitters, 9 mesh layers, 8 beams, 1 scripted bolt object, 5 sounds (4 used).

## 1. What the player sees

The caster kicks up a dust ring, the blade crackles with small bolts for two seconds, the torso gathers swirling
wind, then a full-circle slash detonates around them: a curved three-quarter beam arc, flipbook crescents, a rising
mesh vortex, ground lightning and sparks, followed by seconds of drifting smoke. Category: **slash (360 AoE) with a
charge-up**.

## 2. Timeline

`Fire(ctx, {Character: Model, Speed: number})`. All waits are divided by `Speed` (animation speed). Times below
are for Speed = 1.

| t (s) | what fires | values |
|---|---|---|
| 0 | Listener on the character's `Status` folder: if the `MoveActive` child disappears, the move is flagged cancelled | checked at 0.667 and 0.933 |
| 0 | `Floor` model cloned, pivoted to root CFrame, parented to `workspace.Debris`, emitted through the mesh/beam runtime | 4 mesh layers + 15 emitters; destroyed at t = 4 |
| 0 | Screen shake at root | Duration 0.25, Intensity 15, Range 25 |
| 0 | Sound `Startup` on root | snd 4612386679, PlaybackSpeed 2.1 |
| 0.667 | Cancel check (abort silently if cancelled) | |
| 0.667 | `BladeFx` part parented to the character, welded to the weapon's `Blade` part (first child named Blade, else first descendant BasePart named Blade) | 6 emitters stream for 2.0 s (EmitCount 0, EmitDuration 2); destroyed at 3.667 |
| 0.667 | Sound `StartSound` on root | snd 4752675165 |
| 0.933 | Cancel check; listener disconnected | |
| 0.933 | `Spin` attachment parented to `Torso`, burst | Swirls 15, Swirls3 10, WindFlip 6; destroyed at 3.933 |
| 0.933 | Sound `sledgehammer_swing` on root | snd 6776044661, PlaybackSpeed 1.5 |
| 1.317 | `SlashModel` cloned, pivoted to the root CFrame at this moment, parented to `workspace.Debris`, emitted | 5 mesh layers, 8 beams, 151 emitters; destroyed at 6.317 |
| 1.317 | Sound `Slash` at the model position | snd 140542535001018, Volume 0.75 |
| 1.317 | Screen shake at the model position | Duration 0.4, Intensity 65, Range 55 |
| 1.317 + 0.08 | `PREFLARE` / `FLARE2` core flares | EmitDelay 0.08 |
| 1.317 + 0.2 | Whole `Floor/Smoke` set (14 emitters) | EmitDelay 0.2 |
| 1.317 + 0.24 / 0.3 | Ground lightning flickers `L3` / `L3Linger`: burst, then 1.0 s stream | EmitDelay 0.24 / 0.3, EmitDuration 1 |
| ~1.8 | Beams finished (0.46 / 0.76 / 0.95 s width tweens) | |
| ~2.7 | Last mesh layer finished (1.4 s) | |
| 6.317 | SlashModel destroyed | smoke lifetimes up to 6.25 s are cut slightly |

Step gaps: 0.667, 0.266, 0.384 s. Total 6.3 s; active part 1.3 s charge + about 0.5 s of slash + 1 s of ground
flicker + smoke tail.

The sound named `Lightning` (snd 3787180659) exists in the module but is never played.

## 3. Camera, screen and lighting

| moment | shake | why |
|---|---|---|
| t = 0 (stomp/charge start) | Intensity 15, 0.25 s, Range 25 | a tap: tells nearby players a charge started without disturbing aim. Range 25 keeps it local |
| t = 1.317 (slash) | Intensity 65, 0.4 s, Range 55 | about 4.3 x stronger and 1.6 x longer than the opener; range covers the 30 stud visual radius plus margin |

The helper turns Intensity into a shaker magnitude of `Intensity * 0.05` (0.75 and 3.25 here), roughness 9, fade-in
0.02 s, positional influence 0.55 and rotational 0.18 per axis; fade-out begins after Duration. It plays only when the
local character is within Range.

No flash, FOV change, blur, colour correction or PointLight. A `Highlight` exists inside the scripted bolt part
(fill `#ffba4f` transparency 1, outline `#ffb573` transparency 0.95): effectively invisible.

## 4. Mesh VFX

All mesh layers are `Model {Start, End}` pairs run by the curve-based mesh runtime: a pooled part copies `Start`,
then Size, CFrame offset (Start -> End, relative), Transparency and decal transparency are interpolated over
`EffectDuration` with the default curve (cubic-bezier 0.215, 0.61, 0.355, 1 = ease-out cubic). `MinInitRot/MaxInitRot`
pick a random starting orientation; `Part_RotSpeed_Start -> End` is a spin in radians per second that only acts on
axes whose initial rotation is non-zero. Note: in this runtime the rotation term is multiplied in twice, so on-screen
spin is double the authored value.

Heights are relative to the model root (root = HumanoidRootPart, floor is about -3).

### Floor model (t = 0, the charge-up kick)

| layer | mesh / texture | material, colour | size start -> end | height start -> end | rotation | dur | transparency |
|---|---|---|---|---|---|---|---|
| Wind | mesh 7430299023 (ring/cylinder) | Neon `#f8f8f8`, double sided | 2.24 x 0.67 x 2.24 -> 9.59 x 1.98 x 9.59 | -2.83 -> -0.82 | yaw 180 -> 36 (144 degree twist) | 0.8 | 0.9 -> 1 |
| meshModel | mesh 121387125059545 | Neon white, double sided | 3.17 x 1.44 x 2.63 -> 15.26 x 2.02 x 14.71 | -2.19 -> -1.70 | random yaw 0-720, spin 7 -> 2 rad/s | 0.6 | 0.9 -> 1 |
| Kick | mesh 8501563708 with decal tex 9572542664 (colour white x100 HDR) | part invisible, decal only | 1.63 x 0.61 x 0.61 -> 0.17 x 3.19 x 3.19 | +0.57 -> -2.35 | fixed (0, 90, 90): long axis vertical | 1.0 | decal 0.9 -> 1 |
| DecalMesh | mesh 8501563708 with decal tex 12318427672 (white x10 HDR) | decal only | 3.26 x 2.08 x 2.08 -> 3.75 x 10.51 x 10.52 | -1.35 -> -1.74 | random 0-720 about its long axis, spin 6 -> 0 rad/s | 1.3 | decal 0.7 -> 1 |

Why:
- Position: everything starts at foot level (-2.2 to -2.8) because the read is "air pushed out from a stomp".
- Size: 4-5 x growth in XZ with almost no Y growth = a flat ring expanding along the ground (9.6 and 15.3 stud
  finals: two radii so the ring looks layered).
- Rotation: the 144 degree twist and the 7 -> 2 rad/s spin make the ring swirl and slow down as it expands; the
  random 0-720 start hides the repeating mesh seam between casts.
- `Kick` is the opposite motion: a thin 1.6 stud vertical streak drops 2.9 studs and squashes into a 3.2 stud disc,
  i.e. something slamming down.
- Transparency: every layer starts 70-90% transparent. These meshes are wisps that add motion; the particles carry
  the brightness.

### SlashModel (t = 1.317)

| layer | mesh / texture | size start -> end | height start -> end | rotation | dur | transparency |
|---|---|---|---|---|---|---|
| ehe5 (vortex) | mesh 78165263765331, Neon `#fafafa` | 2.61 x 1.84 x 2.58 -> 30.96 x 14.90 x 32.48 | -2.96 -> +5.97 | yaw -66 -> +75 (141 degree twist) | 1.0 | 0.8 -> 1 |
| Wind (sphere swirl) | mesh 7722530552, decal tex 108886089477305 | 14.38 x 14.03 x 14.38 -> 21.38 x 6.94 x 21.38 (mesh scale Y 42 -> 21) | -1.62 -> -0.67 | yaw 90 -> -85 (175 degree twist) | 0.6 | decal 0.4 -> 1 |
| Wind (crescent) | mesh 70748882767267, decal tex 86131384216074 (white x10 HDR) | 6.28 x 4.25 x 8.49 -> 20.20 x 16.94 x 31.01 | -1.32 -> -1.76 | yaw 97 -> -80 (177 degree sweep), lying on its side (roll 90) | 1.4 | decal 0.7 -> 1 |
| DecalMesh (bolt) | mesh 8501563708, flipbook decal (texture list in an attribute), colour `#ffffc5` x3.7 HDR | 1.18 x 0.29 x 0.59 -> 2.30 x 0.57 x 1.15 | -6.71 -> +7.56 | fixed, upright | 0.3 | decal -5 -> 1 |

Why:
- `ehe5`: the hero mesh. 12 x growth to a 31 x 32 stud footprint while rising 9 studs = a vortex that opens outward
  and upward from the feet. It is what makes the slash read as 360 degrees from any camera angle. Start 0.8
  transparency keeps a 31 stud neon mesh from whiting out the screen.
- The two `Wind` layers sweep about 175 degrees of yaw during their life, the same direction as the blade. That
  rotation is the "slash" motion; without it they would be static rings. The first also halves its height
  (14 -> 6.9) so it flattens into the slash plane.
- `DecalMesh`: 14.3 studs of upward travel in 0.3 s (about 48 studs/s) with a start transparency of -5. Interpolating
  -5 -> 1 keeps the value below 0 (fully opaque) for most of the curve, so it stays solid and snaps out at the very
  end. A cheap way to get "hold then cut" from one linear lerp.
- Durations are staggered 0.3 / 0.6 / 1.0 / 1.4 s so layers peel away one at a time instead of all vanishing on
  one frame.

## 5. Particle stack

### 5a. Charge-up floor ring (`Floor/floor/Floor3`, t = 0, 15 emitters, all small: 3-8 studs)

| role | names | tex | N | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|---|
| flat rings | Full Shockwave x2, Impact283 x2, Impact158, Hollow Circular Impact, Wind Details | 10529371971, 13911306541, 14005262616, 10365553480, 15556415618 | 1-2 | 0.1-0.8 | 0 | 0 -> 5.8-8.1 | VelocityPerpendicular; each ring has a Brightness 0 copy and an additive (LE 1, Br 0.2) copy |
| dust puffs | GoatedSmokes x4, smokeeesnotblacked, smoke 17 x2 | 129479417003210, 140424072665073, 118589952908686, 85059017229425, 13388193136 | 1-4 | 0.07-1.57 | 20-43 / 4.2-5.1 | 0 -> 3.3-3.9 | grey `#878787`, LightInfluence 0.85-0.9 so they take scene lighting; one carries ground-colour attributes |
| pebbles | rock | 104441171017200 | 3 | 0.6-1.0 | 13-50 / 5, gravity -50 | peak 0.34 | ZOffset 4 |

Why: an 8 stud ring with 3 stud dust is deliberately modest. It is the anticipation beat; keeping it under a quarter
of the final 30 stud radius leaves room for contrast.

### 5b. Blade crackle (`BladeFx`, t = 0.667, streams 2 s)

Welded 4.05 x 0.33 x 0.16 part along the blade; all `LockedToPart`, colour `#f59f42`, EmitCount 0 with
EmitDuration 2 (pure Rate stream).

| name | tex | rate | life | size | notes |
|---|---|---|---|---|---|
| Bolts | 6741905134 | 20 | 0.1 | 1.25 -> 0.97 | Br 25, LE 1 |
| Lightning | 136243634075612 (2x2) | 15 | 0.01 | 1.59 | single-frame flicker |
| Lightning1 | 129498941530590 (4x4) | 50 | 0.1 | 0.72 | Disc shape, VelocityParallel |
| Lightning1 / Lightning2 | 84069067458195, 111003044704406 (2x2) | 3 / 9 | 0.08-0.14 | 0 -> 2.4 / 1.76 | transparency 0 -> 1 -> 0 (blink) |
| ToonLightning | 75023279402257 (2x2) | 3.6 | 0.05-0.25 | 1.15 | |

Why: lifetimes of 0.01-0.14 s at rates 3-50 produce electric flicker (each sprite is on screen for 1-8 frames) and
Speed 0 + LockedToPart pins it to the moving blade. Two seconds covers the remaining 0.65 s of charge, the slash and
the follow-through.

### 5c. Torso gather (`Spin`, t = 0.933)

| name | tex | N | life | size | notes |
|---|---|---|---|---|---|
| Swirls | 13920654791 | 15 | 0.1-1.5 | 0 -> 5.5 | RotSpeed 360, Drag 14, Br 0.5, grey, LockedToPart |
| Swirls3 | 98347785625414 | 10 | 0.1-0.8 | 0 -> 5.0 | RotSpeed 1000-3000 deg/s |
| WindFlip | 15710960745 (4x4) | 6 | 0.25-0.75 | 4.9 | transparency 0.5 flat |
| Absorb | 71503848625809 | 0 | | | authored but EmitCount 0: never shows |

Why: fast-rotating flat grey swirls locked to the torso show the body winding up 0.38 s before release; they are
grey and dim (Br 0.25-0.5) so the orange release owns the brightest value.

### 5d. Slash release (`SlashModel/Slash`, 85 emitters)

Core flash (life 0.01-0.26 s, N 1-3):

| name | tex | life | size | notes |
|---|---|---|---|---|
| PREFLARE x2 / DARKFLARE | 14827671171 | 0.09 / 0.26 | 30 -> 0, 12.6 -> 0, 25 -> 0 | shrink-to-nothing flares; one delayed 0.08 s |
| FLARE2 | 17552528801 | 0.01 (TimeScale 0.3) | 0 -> 23.5 | ZOffset 5, delayed 0.08 s |
| Glowcircles / BLACKED glow cricles | 16877947889 | 0.07 | 0 -> 15.7 / 61.4 | RotSpeed 4693 / 2768; the second has LE -2.5 (subtractive dark ring, 4 x larger) |
| lightninggguu HAS DURATION | 131591580008225 (4x4) | 0.13-0.33 | 23.8 | Brightness 455: the single brightest sprite |
| coloredstuf | 18562662708 (4x4) | 0.01 | 0 -> 25 | |
| Glow1 | 9515524899 | 0.75 | 19 -> 20 | Br 8, orange underglow, ZOffset -0.3 |
| Imaginary x2 | 122619665539388 | 0.1 | 10.7 | N 15 each, LE -1 |

Slash crescents (flipbook 4x4 one-shot, flat, Speed 0, fixed Rotation per sprite):

| names | tex | life | size | notes |
|---|---|---|---|---|
| SlashMain, Drawn Slash 2, Wind1 | 125392484648382, 93307908514793, 89721091901462, 18542137316 | 0.05-0.09 at TimeScale 0.4-0.75 | 0 -> 12.6-20.8 | RotSpeed -185 to -317 |
| Slash1 / Slash2 x2 / Slash (`hakiColor`) | 103594373434984, 121147336281248, 110870389091469, 97705087114032 | 0.18-0.3 | 10.3-12.4 constant | Br 5-55, LE -5 to 0.2, colour orange -> grey -> black over life |
| Slash31 x2, slash1, slash3, Slash13 x2 | 91842381194398, 125599432138211, 17069521113 | 0.24-0.9 | 3.3-4.3 -> 10-21 | growing after-images at 0.35-0.93 transparency |
| Newpart x4, Top, 2, Slashes2, SlashImpact | 97793708029625, 73169172315561, 106601009593513, 16734954586, 94470262052028, 15070831876, 13350500478 | 0.01-0.12 | 8-15 | RotSpeed up to 2416 |
| cres x4, cres s, crescents, crecents2, Flat3d | 18914193507, 17717027574, 12900945158, 118793145730926, 103161208163139 | 0.02-1.2 | 1 -> 12-22 | RotSpeed 50-5395 |
| Lines | 112219745385780 | 0.15-0.2 | 12.5 -> 0, Squash -0.4 -> 5 | ZOffset 5.7, N 4 |

Fixed Rotation values (-135, -95, -45, 15, 45, 130, 140, 180, 260...) are spread around the circle: each flipbook
is one arc segment, and distributing the angles assembles the full 360 degree ring from 90-120 degree arc textures.
Negative LightEmission (-1 to -5) with Brightness 5-55 makes the dark part of the colour ramp punch through as
black edges: toon-style inked crescents rather than soft glow.

Wind and shock (grey/white, life 0.1-1.2 s):

| names | tex | N | size | transparency |
|---|---|---|---|---|
| wind x5, shock, impact x3, shockwave (`1/wind`) | 91761640267650, 15269685466, 85563186076856, 77084003646182, 104939638360239, 136154393022264, 131996156980068, 114255303152582, 96984696399691 | 1-2 | 0 -> 15-37 | wind 0.58-0.88 minimum; impacts opaque at 17% |
| w x4 | 77084003646182, 108294410021582, 75087846062290, 128766877523695 | 4 each | 0 -> 10-18 | RotSpeed 275-547 |
| winds x5 (`MidWinds`) | 11820076505, 111472749069032, 137946489850319, 114899101898514 | 1-2 | 0 -> 15-35 | dark copy `#3c3c3c` Br 0 + additive copy |
| Wave, air1, airspikes | 101256209538318, 93033686703960, 14355738489 | 1-3 | to 27-52 | 0.8-0.95 transparency: barely visible large sheets |

Sparks:

| name | tex | N | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| 4 (two attachments on the arc: AttachmentA and AttachmentB) | 126273618998746 | 55 + 55 | 0.5-2 | 11-77 / 2 | peak 0.77 | Br 35, `#ff5f0f`, spread 28, slight lift +2.4 |
| specs2 | 13712002093 | 20 | 0.66-2.2 | 0.5-106 / 10 | 6 -> 0 | lift +27 |
| GUH | 81857545525438 | 8 | 0.86-1.73 | 42-90 / 7.9 | peak 0.56 | Br 20 |
| Specs / Wind / 3 (`Center`) | 96909513796684, 17690982360, 17689616030 | 8 / 15 / 1 | 0.5-3 | 18-53 / 3-5 | 2.5, 5.7, 0 -> 32 | `Wind` carries ground-colour attrs |
| lightning stingy x2 | 74922098496115 (4x4) | 5 + 5 | 0.02-0.9 | 41-426 / 22-48 | 3.8 | VelocityParallel, Squash -1.9: thin bolts shot outward |

### 5e. Ground lightning (`SlashModel/Lightning`, 37 emitters on a 20.9 x 0.5 x 21.4 plate at floor level)

| role | names | tex | N | life | size | notes |
|---|---|---|---|---|---|---|
| flicker bolts | lightninggggggg x6 | 88133398484854, 72546408102744, 125237082526171, 104916447817812, 135459737256870, 98881066212653, 15923930072 | 1 each | 0.02-0.36 | 0 -> 8-15 | Br 15-45, Disc shape, some with speed up to 626 |
| lingering bolts | L3 x2, L3Linger x2 | 74554761946562, 131591580008225 | 4 / 2 burst, then Rate 5-20 for 1.0 s | 0.00-0.04 | 7.3 | EmitDelay 0.24 / 0.3; ground-colour attrs, `MaterialIgnore = Glass` |
| vertical arcs | elec1, elec2, linesup, sparklignzero, L | 124027613616091, 243098098, 130219946415057, 78382803621985, 131614547186203 | 1-5 | 0.03-0.76 | 13-27 | elec1/2 show only in the second half of a 0.03 s life (size 0 until 50%) |
| sparks | Specs x4, dots, good asf spec, aura3 | 122124840771903, 10213978205, 112529870454942, 71686657301420, 93168616983154 | 3-6 | 0.3-1.1 | 0.7-6 | lift +16 to +36 |
| burst | magicburst x2, Impact, ParticleEmitter, CircleWhite, wind | 11846336638, 11827618350, 118219584270551, 98946301050185, 127904786960802, 16924719592 | 1-4 | 0.1-3.25 | to 22-42 | |
| debris | Rocks1, Dust, TestSmoke, SmokeB, Saket1/2 | 93417197705502 (8x8), 120842767801956, 119678082003688, 90612660187546, 113398526623218 | 7 / 25 / 1 / 2 / 2+2 | 0.5-2.7 | rocks peak 0.15, dust 0.55 -> 4.4 | gravity -19 to -104, LE -1 (unlit dark) |

Why: single-frame lifetimes (0.00-0.04 s) emitted over a 1 s stream give stuttering after-shocks on the ground
after the slash is over: the "electric" identity lives in this second-long flicker, not in the main flash.

### 5f. Smoke tail (`SlashModel/Floor/Smoke`, 14 emitters, all EmitDelay 0.2)

| role | tex | N | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| Smoke x6 | 105224678084304, 129479417003210, 111198654916397 | 3-5 each (22) | 1.25-6.25 | 15-31 / 1.1-1.6, sink -1.9 to -5.7 | 0 -> 11.9-15.6 | grey `#8c8c8c`-`#bebebe`, LE -0.1 to 0.4, LightInfluence 0.7-0.8 |
| wind x6, shockwave x2 | 71503848625809, 102750580429031, 83262499682019, 131121980015337, 97642476138458 | 1-4 | 0.3-2.4 | about 1-4 | 0 -> 15-33 | flat grey rings |

Why delayed 0.2 s: smoke that appears on the impact frame hides the slash; holding it back 0.2 s lets the bright
shapes read first, then the smoke fills in as they fade.

## 6. Beams, trails and the scripted bolt

Eight beams on part `SlashBeam`, built from three attachments around the caster: `4` (-10.7, 0, 5.0) -> `2`
(-1.6, 0, -11.2) -> `0` (12.5, 0, 0.9), each segment bowed with CurveSize 13.02. Together they trace roughly three
quarters of a circle of radius 11-12 studs. Each segment carries the same four layers:

| layer | tex | colour, brightness | width tail -> mid -> head (start of tween) | tween to 0 over | texture speed |
|---|---|---|---|---|---|
| 1 (streak A) | 112497174183585 | `#ffb554` -> black along length, Br 5, FaceCamera | 0 -> 14.25 -> 21.37 | 0.46 s | -10.8 / -17.2, TextureLength 0.5 |
| 1 (streak B) | 88863580471257 | `#ffa654` -> black, Br 5, FaceCamera | 0 -> 14.25 -> 21.37 | 0.76 s | -6.5 / -10.4 |
| Beam (body) | 134128848990004 | `#ff6d33`, Br 25, 100 segments | 0 -> 23.75 -> 35.62 | 0.76 s | -4.3 / -5.2 |
| Wind | 136453419592251 | grey, LE 1, transparency 0.76-0.8 | 0 -> 83 -> 154 | 0.95 s | -5.2, TextureLength 0.25 |

The first segment is fully opaque along its length; the second fades to transparent at its head (0 -> 0 at 50% ->
1 at the end) and its colour runs to black, so the arc has a thin tail, a fat middle and a dissolving leading edge.
The runtime enables each beam, tweens Width0/Width1 from the `_Start` to the `_End` attribute (ease-out cubic) over
`EffectDuration`, then removes the clone. Width collapse instead of a transparency fade makes the arc thin out like
a real trail.

Scripted bolt `LightningM1`: an attachment 3.2 studs above the ground plate with two control points 19 studs apart
and attributes for a procedural bolt (7 segments, jaggedness 10, width 5.58 -> 0.55, duration 0.06-0.1 s, dissipate
0.13 s, colour `#ffae7d`). See Gaps: the runtime in the extract has no code that reads those bolt attributes.

No trails.

## 7. Sound

| t | sound | id | pitch / volume | where |
|---|---|---|---|---|
| 0 | Startup | 4612386679 | speed 2.1 | on root (follows) |
| 0.667 | StartSound | 4752675165 | default | on root |
| 0.933 | sledgehammer_swing | 6776044661 | speed 1.5 | on root |
| 1.317 | Slash | 140542535001018 | volume 0.75 | at the slash position (world) |

Pitching stock sounds up (2.1 x, 1.5 x) shortens them to fit the 0.27-0.67 s gaps and makes them sharper. One
sound per beat: charge, blade ignite, swing, impact.

## 8. Scripting technique

- **Follow vs lock**: charge pieces follow the caster (BladeFx welded to the blade, Spin parented to Torso with
  LockedToPart emitters, sounds on the root). The release is placed once at the root CFrame and left in
  `workspace.Debris`, so the slash stays where it was thrown even if the caster moves on.
- **Cancel safety**: a `ChildRemoved` listener on the status folder clears a flag when the move's active marker is
  gone; each later stage checks the flag before spawning. The charge visuals already spawned are left to expire.
- **Speed scaling**: only the waits are divided by Speed; effect durations are not scaled.
- **Weapon lookup**: finds the weapon model on the character, takes the part named `Blade` (direct child, else any
  descendant), creates a Weld from blade to the effect part with a fixed offset plus a 90 degree yaw so the 4 stud
  effect part lies along the blade.
- **Two emit paths**: Floor and SlashModel go through the curve runtime (meshes, beams, bolts, per-emitter delays);
  BladeFx and Spin use the plain emit helper (EmitCount + EmitDelay + EmitDuration).
- No raycast or ground-colour sampling is done by this script (ground-colour attributes on several emitters are not
  driven here).

Generic cancellable staged effect:

```lua
--!strict
type Stage = { at: number, run: () -> () }

-- Runs stages at (time / speed); stops quietly if `marker` leaves `statusFolder`.
local function runStages(statusFolder: Instance, markerName: string, speed: number, stages: { Stage })
	local active = true
	local conn: RBXScriptConnection
	conn = statusFolder.ChildRemoved:Connect(function()
		if not statusFolder:FindFirstChild(markerName) then
			active = false
			conn:Disconnect()
		end
	end)

	local elapsed = 0
	for _, stage in stages do
		task.wait((stage.at - elapsed) / speed)
		elapsed = stage.at
		if not active then
			break
		end
		stage.run()
	end
	conn:Disconnect()
end

-- Attach an effect part along a weapon blade so its emitters follow the swing.
local function weldToBlade(effect: BasePart, blade: BasePart, offset: CFrame): Weld
	local weld = Instance.new("Weld")
	weld.Part0 = blade
	weld.Part1 = effect
	weld.C0 = offset
	weld.Parent = effect
	return weld
end
```

Beam arc that thins out (the width-collapse idea):

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function flashBeam(beam: Beam, startW0: number, startW1: number, seconds: number)
	beam.Width0, beam.Width1 = startW0, startW1
	beam.Enabled = true
	local tween = TweenService:Create(
		beam,
		TweenInfo.new(seconds, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out),
		{ Width0 = 0, Width1 = 0 }
	)
	tween.Completed:Once(function()
		beam.Enabled = false
	end)
	tween:Play()
end
```

## 9. Why it works / what to steal

- Four beats with rising scale: 8 stud dust ring (t 0) -> 1-2 stud blade sparks (0.67) -> 5 stud torso swirls
  (0.93) -> 30 stud release (1.32). Shake follows the same ramp (15 -> 65).
- Value plan: charge layers are grey and dim (Brightness 0.02-0.5); orange at Brightness 5-455 is reserved for the
  release, so the release is the first saturated bright thing on screen.
- The 360 read is built three ways at once: curved beams (plan view), rotating wind meshes (motion), a rising vortex
  mesh (side view). Any camera angle gets at least one.
- Staggered endings: beams 0.46/0.76/0.95 s, meshes 0.3/0.6/1.0/1.4 s, ground flicker 1.3 s, smoke 6 s.
- Smoke delayed 0.2 s so it never covers the impact frame.

Flaws:
- The nil check on the character happens after the character was already indexed, so a missing character errors
  instead of returning.
- Charge visuals are not cleaned up on cancel (blade sparks keep streaming up to 2 s).
- One sound, one emitter (`Absorb`) and several zero-count emitters are dead content; ground-colour attributes unused.
- Smoke lifetime (6.25 s + 0.2 s delay) exceeds the 5 s cleanup.
- Name says lightning, palette is fire-orange with no recolour call: likely a recoloured copy of another element.

## 10. Rules

1. Charge-up layers: small (under 1/4 of the release radius), grey, Brightness under 1. Save colour for the release.
2. Scale shake with the beat: opener about 15 for 0.25 s at 25 studs; release about 65 for 0.4 s at 55 studs.
3. Divide every stage wait by the animation speed; do not scale effect lifetimes.
4. Parent charge effects to the body or weapon (welds, LockedToPart); spawn the release once in world space.
5. Check a cancel flag before every stage after the first.
6. Build full rings from arc flipbooks by giving each emitter a different fixed Rotation, Speed 0, flat orientation.
7. Slash beams: 2 curved segments, 4 stacked layers (two streaks, body, wide faint wind), widths tween to 0 in
   0.45-0.95 s; fade only the leading end.
8. Hero mesh: start near 0.8 transparency, grow 10 x or more, rise, and twist 140-180 degrees over 0.6-1.4 s.
9. Use a negative start transparency on a lerp to hold a layer opaque and cut it late.
10. Delay smoke 0.2 s after the impact frame.
11. Electric feel = lifetimes of 0.01-0.14 s at steady rates, not long glowing sprites.

Anti-patterns seen:
- Validating an object after using it.
- Lifetimes longer than the cleanup timer.
- Leaving zero-count emitters, unused sounds and unused attributes in a shipped template.
- No cleanup of follow-effects when the move is cancelled.

## Gaps

- CollectionService tags are not in the extract, so it cannot be confirmed that `LightningM1` is tagged for the
  path/projectile runtime, and that runtime does not read its bolt attributes (Segments, Jaggedness, Width_Start).
  Whether a procedural bolt actually renders is unknown.
- The `DecalMesh` flipbook texture list is stored as a binary attribute and could not be decoded.
- Curve attributes are binary; all inspected ones were byte-identical to the runtime default (ease-out cubic), but
  two emitter-level transparency curves differ and were not decoded.
- Mesh and texture appearance is inferred from names, sizes and motion.
