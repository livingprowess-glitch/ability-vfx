# MHA M1s (fist light combo, HIT1-HIT4): breakdown

Source: `workspace.MHA.M1s` (dump `_study/mha/m1s.json`, 1,337 items). Paths below drop the `M1s.` prefix; emitter paths
in the tables drop `HITn.DashWinds.`. "Real" lifetime = Lifetime / TimeScale. Every emitter carries a
`FlipbookIncompatible` string in the dump (textures were not loaded when it ran); ignore it. Everything marked
*inferred* is reasoned from layout, not read from a script (no script or KeyframeMarker is in the folder).

Headline: a light hit here is **one rigid world-space package fired in a single beat** (EmitDelay 0 on all 161 emitters
and 48 mesh models), almost **monochrome** (white / grey / black only), where **white value comes from HDR decals on
meshes (Color3 x39)** and the particles mostly supply **black ink, faint grey air and a few white specks**. Timing is
staggered by lifetime tiers and per-layer TimeScale, not by delays.

---

## 1. Structure and timing

### 1.1 Folder layout (identical skeleton in all four hits)

| Node | Class | What it is |
|---|---|---|
| `HITn` | Model | one hit package; `HITn.Primary Part` (4x1x2, invisible) is its pivot |
| `HITn.DashWinds` | Model | the particle rig: attachments + a few emitters directly inside, plus `Emitted`, `speedlines`, (`winds` on HIT2) |
| `DashWinds.MainParticles` (+ `.Attachment`, `.GroundDust`, `.Holder`, `.Holder.Imp`, `.Holder.Attachment`) | Attachments | **impact package**, 18 emitters, HIT1 and HIT4 only |
| `DashWinds.MainAttachment` (+ `.main`, 2x `.Smoke`, `.Angle`, `.smoke`) | Attachments | core hit cluster, side smoke, back-flash; in every hit |
| `DashWinds.Attachment` | Attachment | Wave + Rings, at (0.25, 0.29, -3.29) |
| `DashWinds.Lines/BlackLines/Shadow x2` | Emitters on DashWinds itself | ink streaks |
| `DashWinds.speedlines` | Part 5x5x3.26, look = +X | 5 speed-line emitters, emitting along -X (Back) |
| `DashWinds.Emitted` | Model of 3 mesh layers | the "lunge" layers spanning the body: Mesh_10, Jump2, JumpUp |
| `HITn.MeshStrike` | Model of 9 mesh layers | the strike-point layers |
| `HIT2.DashWinds.winds` | Part 5.3 x 0.001 x 5.23 | ground-kick plate (HIT2 only), 9 emitters |

Attachment offsets (local): `MainParticles` (0.01, -0.14, 0.24) rot Z -180; `GroundDust` rot (0, -90, -89.6);
`Holder.Imp` (0, 0, 0.55) rot X 90; `MainAttachment` (0, -0.10, -1) rot Z -180; `.main` (0, 0.10, 0);
`.Smoke` (-8.86, -0.40, -3.05) rot (0, 12.9, 40) and mirrored (8.42, 0.14, -3.30) rot (0, -12.9, -40);
`.Angle` (0.22, 0.17, 0.11) rot (-0.4, 180, 180); `.smoke` (-0.01, **-2.51**, 0.27).
Attachments sit under a Model (and some under other attachments), which renders nothing in Roblox: the runtime must
re-parent them. *Inferred* parent is the HumanoidRootPart: `.smoke` at y -2.51 lands 0.5 stud above the floor of a
3-stud-high R6 root, `MainAttachment` 1 stud in front, and `DashWinds.Attachment` 3.3 studs in front, which is exactly
where the MeshStrike centre sits relative to the `Fist` rig (next paragraph).

### 1.2 Where the hit sits (against the `Fist` R6 rig)

`Fist.HumanoidRootPart` (995.69, 3.01, 754.00), yaw 91 deg, faces **-X**. The MeshStrike centre (`MeshStrike.Mesh_10.End`,
992.63, 1.79, 754.57) is **3.06 studs in front, 1.22 below the root (hip height, 1.8 above the floor), 0.56 to the
rig's left**. All mesh Start/End parts and the speedlines Part are world-placed along that -X strike axis:

| Layer group | X span relative to strike centre (+ = toward / behind the caster) |
|---|---|
| `Emitted.Jump2` | starts +6.3 (3.3 studs *behind* the root) -> ends -3.4 (6.4 in front): crosses the body |
| `Emitted.JumpUp` | starts -2.3 -> ends +3.6 (behind the root): backwash |
| `Emitted.Mesh_10` | -2.3 -> +0.5 |
| `MeshStrike.*` | -1.8 .. +2.8, all within 2.8 studs of the centre |
| `speedlines` Part | +0.95, emitters fire forward (-X) |

`HITn.Primary Part` sits at (+6.93, +3.25, -2.50) from the strike centre. **HIT3 is HIT1 moved rigidly by its
Primary Part**: Primary rot Z 0 -> **-42.2 deg** and pos (999.56, 5.04, 752.07) -> (1000.16, 1.47, 751.46); every
part matches `P3 * P1^-1 * part` to 0.001 stud. The strike axis therefore rises 42 deg (`Emitted.Jump2` now climbs 6.0 studs
over its 9.7-stud travel: an uppercut line) and the centre lifts 1.93 studs. *Inferred*: the game pivots each HIT model to the caster at fire time.

### 1.3 What fires per hit

| Hit | Emitters | Particles (sum of EmitCount) | Mesh models | Difference from HIT1 |
|---|---|---|---|---|
| HIT1 | 44 | 71.5 | 12 (3 Emitted + 9 MeshStrike) | base |
| HIT2 | 41 | 100.5 | 12, same CFrames and sizes | `MainParticles` (18 emitters) removed, `winds` (9 emitters, 47 particles) added |
| HIT3 | 32 | 53.5 | 12, rotated -42.2 deg about the Primary Part | `MainParticles` removed, nothing added |
| HIT4 | 44 | 71.5 | 12 | HIT1 with every Size key, envelope, Speed, Acceleration, mesh Size and Scale **x1.1587**; positions, lifetimes, counts, transparency, colour, brightness unchanged |

Delays: **EmitDelay 0 and EmitDuration 0 on every emitter**; mesh models EmitDelay 0 (Emitted ones EmitDuration 0.05 at
Rate 15, MeshStrike EmitDuration 0 at Rate 4.8-5, all EmitCount 1). Emitters also carry `TimeScale_Start/End/Duration`
attributes equal to their TimeScale property (constant; duration 0.031-0.142), `BaseEmitCount/BaseRate` on Wind2
(a count-scaling tool was run: 4.05 -> 2) and **fractional EmitCount 0.5** on the three `okamiswhitestuffwind`
(*inferred*: a 50 % chance or a global multiplier).

### 1.4 Animations and contact (inferred where noted)

| Animation | Length s | Keys | Notes |
|---|---|---|---|
| `fist m1 1` | 1.417 | 82 | baked 60 fps; frame gaps at 0.483 (0.034), 0.683 (0.05), 1.217 (0.033) |
| `fist m1 2` | 0.683 | 41 | one gap at 0.483 |
| `fist m1 3` | 1.417 | 82 | same gap pattern as m1 1 (likely the mirrored/second swing of the same shape) |
| `fist m1 4` | 0.678 | 41 | none |
| `FistLights1to4` | 3.012 | 164 | Loop false; named keys Light1 0, Light2 0.778, Light3 1.556, Light4 2.334 |

`FistLights1to4` is the chained combo: four **0.678 s** swings each followed by a **0.1 s** keyframe gap (0.678,
1.456, 2.234), so the **combo cadence is 0.778 s**. m1 2 and m1 4 are single swings of the same 0.68 s; m1 1 / m1 3
are two 0.683-s halves (swing + recovery or a double move, *inferred*). Poses were not dumped, so the contact frame
cannot be measured; the VFX have no internal delay, so the script fires the whole HIT model at contact (*inferred*
typical contact 0.15-0.25 s into a 0.68 s light swing). Everything readable is over by 0.4 s, and every layer still
alive at the next hit (0.778 s) is at or below ~20 % opacity (section 5), so consecutive hits never stack opaque.

---

## 2. Particle roles

### 2.1 HIT1 (also HIT4 at x1.159 size/speed; HIT2/HIT3 = rows 13-40 only)

Size/transparency lists give every key; "(t/10)" means keys at t = 0, 0.1 ... 1. Duplicate emitters are folded
("x2" = two identical copies, the two `.Smoke` attachments are mirror images).

| # | Emitter | Texture (id, look) | Flipbook | n | Life s | Size keys | Transparency keys | Colour / LE / Br / LI | Motion | Orient / Rot / RotSpeed | Squash | Z | Lock / TS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MainParticles.Attachment.ParticleEmitter | 16924719592 ground wind-ripple skid 4x4 | 4x4 OneShot ≈15-163 fps | 2 | 0.098-1.08 | 0:9.428 0.333:9.428 0.667:9.428 1:9.428 | 0:1 0.175:0.913 1:1 ±0.033 | #FFFFFF LE0 Br1 | spd 0.008 drag 0 spr 25,25 Front | VPerp r0 rs0 | - | 0 | - |
| 2 | MainParticles.GroundDust.Wind | 87128959035627 crescent ring breaking up, 4x4 (8 frames used) | 4x4 OneShot ≈16 fps | 1 | 0.995 | 0 2.815 4.511 5.531 6.182 6.628 6.956 7.215 7.432 7.625 7.804 (t/10) ±1.98 | 0:0 0.108:0 0.19:0.137 0.255:0.596 0.379:0.831 0.662:0.978 1:1 | #1F1F1F LE1 Br2 | spd 3.131-8.189 drag 14.416 spr 15,15 Top | VPerp r-360-360 rs-25.324-25.324 | - | 1 | - |
| 3 | MainParticles.GroundDust.ParticleEmitter | 100350775095893 dust-splash crown 4x4 | 4x4 OneShot ≈43-53 fps | 1 | 0.301-0.368 | 0:1.577 1:1.577 | 0:1 0.198:0.459 1:1 | #FFFFFF LE1 Br0.05 | spd 21.206 drag 13.125 spr 0,180 Left | VPerp r0 rs0 | 0:-0.5 1:-0.5 | 0 | L  |
| 4 | MainParticles.GroundDust.ParticleEmitter | 128859179370323 blurry sparse radial shards | - | 1 | 0.135-0.282 (0.169-0.352 real) | 0 2.064 3.442 4.412 5.109 5.609 5.961 6.2 6.35 6.43 6.454 (t/10) ±1.501 | 0:0.906 0.658:0.967 1:1 | #FFFFFF LE1 Br1 | spd 0.002 drag 0 spr 35,35 Top | VPerp r-360-360 rs-46.797-46.797 | - | 0 | TS0.8 |
| 5 | MainParticles.GroundDust.ParticleEmitter | 122122787872645 thin crescent slivers shrinking 4x4 (10 used) | 4x4 OneShot ≈30-60 fps | 1 | 0.268-0.535 | 0 1.379 2.218 2.731 3.051 3.258 3.4 3.507 3.6 3.69 3.784 (t/10) ±0.587 | 0:0 1:0 | #FFFFFF LE1 Br0.1 | spd 0.471-2.356 drag 5.625 spr 10,10 Top | VPerp r-360-360 rs0 | - | 0 | - |
| 6 | MainParticles.Holder.Imp.Full Shockwave | 10529371971 bold fibrous ring, hot spots (A) | - | 1 | 0.055 (0.157 real) | 0 0.849 1.312 1.712 2.079 2.424 2.755 3.074 3.383 3.686 3.982 (t/10) ±0.604 | 0:1 0.06:0.57 0.304:0.891 0.426:0.952 1:1 | #7E7E7E LE1 Br35 | spd 0.839 drag 16.019 spr 5,5 Top | VPerp r-360-360 rs0 | - | 1 | TS0.35 |
| 7 | MainParticles.Holder.Imp.Shockwave_13_centered | 117280660128652 clean glassy circle outline | - | 1 | 0.082 (0.149 real) | 0:0 0.181:1.726 1:5.696 | 0:1 0.093:0.832 0.189:0.484 0.251:0.64 0.361:0.789 0.483:0.907 0.602:0.944 1:1 | #FFFFFF LE0.5 Br0 | spd 15.722 drag 18.308 spr 25,25 Top | VPerp r0-50 rs0 | - | 0 | TS0.55 |
| 8 | MainParticles.Holder.Wind (2) | 119754361449831 thin top arc wisp | - | 3 | 0.251-1.104 | 0 0.871 1.658 2.38 3.039 3.636 4.171 4.642 5.044 5.374 5.626 (t/10) ±0.383 | 0:1 0.022:0.6 0.069:0.837 1:1 ±0.075 | #FFFFFF LE1 Br1 | spd 0.309 drag 1 spr 5,5 Front | VPerp r0-360 rs-382.551--127.517 | - | 0 | - |
| 9 | MainParticles.Holder.Attachment.Crescents | 82060642272888 single crescent arc | - | 2 | 0.954-1.932 | 0 0.715 1.191 1.567 1.899 2.217 2.539 2.881 3.257 3.679 4.162 (t/10) ±0.782 | 0 0.26 0.413 0.539 0.644 0.734 0.81 0.874 0.926 0.968 1 (t/10) | #CBCBCB→#000000 LE1 Br0.2 | spd 0.912-10.263 drag 4 spr 17,17 Back | VPerp r-360-360 rs24.706-69.337 | - | 0 | - |
| 10 | MainParticles.Holder.Attachment.2 | 8512404223 fuzzy broken ring (C) | - | 2 | 0.087-0.251 (0.092-0.264 real) | 0 1.56 2.382 2.985 3.472 3.888 4.256 4.593 4.913 5.229 5.557 (t/10) | 0:0 0.137:0.069 0.241:0.306 0.309:0.6 0.407:0.769 0.522:0.85 1:1 ±0.037 | #FFFFFF LE1 Br1 | spd 0.006 drag 0 spr 360,360 Top | VPerp r-360-360 rs-11.634-11.634 | - | 1.193 | TS0.95 |
| 11 | MainParticles.Holder.Attachment.BlackImpacto | 74764595506045 huge fibrous ring (A) | - | 1 | 0.678-0.753 (0.798-0.886 real) | 0 1.859 2.503 2.949 3.294 3.576 3.815 4.023 4.209 4.381 4.547 (t/10) ±0.544 | 0:0 0.068:0.287 0.227:0.669 0.399:0.86 1:1 ±0.1 | #000000 LE0 Br0 LI0.1 | spd 0.011 drag 3.425 spr 5,5 Front | VPerp r-360-360 rs0 | - | 0 | TS0.85 |
| 12 | MainParticles.Holder.Attachment.Crescents | 134995055182525 thin broken ring, dark-edged | - | 2 | 0.954-3.764 | 0 1.055 1.712 2.212 2.627 2.994 3.332 3.652 3.965 4.277 4.591 (t/10) ±1.308 | 0 0.26 0.413 0.539 0.644 0.734 0.81 0.874 0.926 0.968 1 (t/10) | #CBCBCB→#000000 LE1 Br0.2 | spd 1.288-6.798 drag 4 spr 13,13 Back | VPerp r-360-360 rs105.999-199.245 | - | 0 | - |
| 13 | Lines | 7216849703 small soft 4-point star (C) | - | 1 | 0.094-0.125 (0.171-0.227 real) | 0:0 0.111:0.657 0.23:0.808 0.456:0.48 0.635:0.202 1:0 ±0.023 | 0:0 1:0 | #000000 LE0 Br0 | spd 32.208-64.416 drag 15 spr 0,0 Front | VPar r0 rs0 | 0:-0.3 0.257:-2.838 1:-8.027 ±5.565 | 0.4 | TS0.55 |
| 14 | BlackLines | 5699911427 vertical streak curtain | - | 3 | 0.125-0.376 | 0:0.581 1:0.15 ±0.148 | 0:0 1:1 | #000000 LE0 Br1 | spd 6.442-16.104 drag 15 spr -1,-1 Front | VPar r-90 rs0 | 0:0.6 1:3.207 ±1.985 | 0.6 | - |
| 15 | MainAttachment.main.Color | 10213978205 off-centre lumpy speck (C) | - | 2 | 0.279-0.94 | 0:0.173 0.503:0.186 1:0 ±0.057 | 0:0 1:0 | #FFFFFF LE0.8 Br5 | spd 36.179-72.358 drag 18.02 spr 360,360 Left | Cam r-360-360 rs-574.475-574.475 | - | 5 | - |
| 16 | MainAttachment.main.okamiswhitestuffwind | 96805822157121 thin twin-arc wind ring | - | 0.5 | 0.376-0.696 | 0.917 2.652 3.619 4.247 4.675 4.969 5.168 5.3 5.385 5.445 5.505 (t/10) ±0.539 | 0 0.021 0.085 0.193 0.338 0.505 0.671 0.813 0.918 0.98 1 (t/10) | #FFFFFF LE0.5 Br1 | spd -1.097-4.844 drag 2.25 spr 35,35 Back | VPerp r-360-360 rs-95.638-95.638 | - | 0 | - |
| 17 | MainAttachment.main.ExtraSpinDetails | 98810796648814 hairline ring + haze | - | 1 | 0.168 | 0 0.438 1.352 2.328 3.084 3.622 3.995 4.246 4.404 4.489 4.515 (t/10) | 1 0.152 0.336 0.515 0.667 0.784 0.871 0.932 0.972 0.993 1 (t/10) | #8C8C8C LE-2.5 Br0 | spd 0.005 drag 0 spr 0,0 Left | Cam r-360-360 rs1341.86 | - | 3 | L  |
| 18 | MainAttachment.main.Color | 10213978205 off-centre lumpy speck (C) | - | 2 | 0.279-0.94 | 0:0.414 0.503:0.605 1:0 ±0.302 | 0:0 1:0 | #FFFFFF LE0.8 Br5 | spd 17.366-52.098 drag 9.01 spr 360,360 Front | VPar r90 rs-35.905-35.905 | 0:1 1:1 | 5 | - |
| 19 | MainAttachment.main.1 | 12738486019 thin twin arcs, dark-edged | - | 1 | 1.256-1.968 | 0:0 0.082:4.11 0.2:6.4 0.4:7.617 0.6:8.414 0.8:9.064 1:9.649 ±0.943 | 0.8 0.86 0.909 0.946 0.971 0.986 0.994 0.998 0.999 1 1 (t/10) | #999999 LE0.75 Br5 LI0.25 | spd 0 drag 0 spr 360,360 Top | VPerp r-360-360 rs50.953-76.429 | - | 0 | - |
| 20 | MainAttachment.main.BlackImpacto | 74764595506045 huge fibrous ring (A) | - | 1 | 0.068-0.163 (0.08-0.192 real) | 0:0.185 0.131:1.559 0.457:3.577 1:5.603 ±0.574 | 0:0 0.068:0.287 0.232:0.719 0.391:0.9 1:1 ±0.027 | #000000 LE0 Br1 | spd 0.032 drag 9.239 spr 0,0 Left | Cam r-360-360 rs0 | - | 0 | TS0.85 |
| 21 | MainAttachment.main.okamiswhitestuffwind | 138330501124805 tapered twin arcs (A) | - | 0.5 | 0.414-2.483 | 0 2.358 3.158 3.684 4.065 4.351 4.567 4.728 4.843 4.914 4.941 (t/10) ±0.806 | 0:0.891 0.331:0.831 0.583:1.186 1:1.224 | #FFFFFF LE0.5 Br1 | spd 0.681-2.043 drag 3.827 spr 10,10 Front | VPerp r-360-360 rs-146.483--54.931 | - | 2 | - |
| 22 | MainAttachment.main.okamiswhitestuffwind | 96805822157121 thin twin-arc wind ring | - | 0.5 | 0.376-0.696 | 0.642 1.856 2.533 2.972 3.272 3.477 3.617 3.709 3.769 3.81 3.853 (t/10) ±0.539 | 0 0.021 0.085 0.193 0.338 0.505 0.671 0.813 0.918 0.98 1 (t/10) | #FFFFFF LE0.5 Br1 | spd -0.768-3.39 drag 2.25 spr 35,35 Back | VPerp r-360-360 rs-95.638-95.638 | - | 0 | - |
| 23 | MainAttachment.Smoke.Smoke | 17515545038 smoke sheet 4x4 (no thumb) | 4x4 OneShot ≈64 fps | 2 ×2 | 0.251 | 0 3.557 5.406 6.298 6.742 6.969 7.083 7.138 7.161 7.167 7.168 (t/10) | 0:0.856 1:1 | #626262 LE0.35 Br1 | spd 0.571 drag 15.373 spr 0,0 Right Disc/Volume | VPerp r0 rs0 | 0:0 1:-1.602 | 0 | - |
| 24 | MainAttachment.Smoke.Smoke | 13853560784 solid dust-splash flicks 4x4 | 4x4 OneShot ≈13-26 fps | 1 ×2 | 0.627-1.255 | 0 2.963 4.503 5.246 5.616 5.805 5.9 5.946 5.964 5.97 5.971 (t/10) | 0:0.856 1:1 | #626262 LE0.35 Br1 | spd 0.476 drag 15.373 spr 0,0 Left Disc/Volume | VPerp r0 rs0 | 0:0 1:-1.602 | 0 | - |
| 25 | MainAttachment.Smoke.Smoke | 17515545038 smoke sheet 4x4 (no thumb) | 4x4 OneShot ≈13-26 fps | 1 ×2 | 0.627-1.255 | 0 3.557 5.406 6.298 6.742 6.969 7.083 7.138 7.161 7.167 7.168 (t/10) | 0:0.856 1:1 | #626262 LE0.35 Br1 | spd 0.571 drag 15.373 spr 0,0 Right Disc/Volume | VPerp r0 rs0 | 0:0 1:-1.602 | 0 | - |
| 26 | MainAttachment.Smoke.Smoke | 13853560784 solid dust-splash flicks 4x4 | 4x4 OneShot ≈64 fps | 2 ×2 | 0.251 | 0 2.963 4.503 5.246 5.616 5.805 5.9 5.946 5.964 5.97 5.971 (t/10) | 0:0.856 1:1 | #626262 LE0.35 Br1 | spd 0.476 drag 15.373 spr 0,0 Left Disc/Volume | VPerp r0 rs0 | 0:0 1:-1.602 | 0 | - |
| 27 | MainAttachment.Angle.Shock1 | 18717051505 faint ring outlines 4x4 (C) | 4x4 OneShot ≈15 fps | 2 | 1.052 | 0 2.067 3.312 4.077 4.552 4.849 5.038 5.161 5.249 5.32 5.388 (t/10) | 0:0 0.043:0.356 0.114:0.625 0.241:0.819 0.395:0.9 1:1 | #000000 LE0 Br5 | spd 0.043 drag 0 spr 15,15 Back | VPerp r-360-360 rs0 | - | 1.373 | - |
| 28 | MainAttachment.smoke.BackFlash | 129562322213239 jagged fang/flame bursts 4x4 | 4x4 OneShot ≈39 fps | 1 | 0.411 | 0 3.442 4.066 4.4 4.606 4.741 4.83 4.887 4.923 4.941 4.947 (t/10) | 0:0 0.704:1.065 1:1.2 | #5E5C67 LE1 Br1 | spd 32.117 drag 6.11 spr 0,0 Front Disc/Volume | VPar r-90 rs0 | 0:0 1:0.354 | 2 | - |
| 29 | MainAttachment.smoke.Wind2 | 15602640682 soft swirl wisps (C) | - | 2 | 0.688-3.764 | 0 2.801 4.775 6.098 6.944 7.461 7.761 7.924 8.007 8.051 8.082 (t/10) ±0.808 | 0:1 0.095:0.659 0.199:0.784 0.297:0.903 0.404:0.943 0.607:0.981 1:1 | #5E5C67 LE1 Br0.6 | spd 0.275 drag 2 spr 360,360 Front Disc/Volume | VPerp r-360-360 rs16.322-65.289 | - | 0 | L  |
| 30 | MainAttachment.smoke.keep | 118973615874787 fine debris speckle | - | 5 | 0.627-1.255 | 0 0.611 0.899 1.072 1.184 1.259 1.31 1.347 1.378 1.41 1.455 (t/10) ±0.135 | 0:0 0.546:0.469 0.838:0.919 1:1 ±0.111 | #5E5C67 LE0.2 Br0.265 LI0.3 | spd 8.453-12.883 drag 5.184 acc -3.423y spr 0,360 Back | Cam r-360-360 rs-25.631-25.631 | 0:0 1:0 ±0.263 | 1 | - |
| 31 | MainAttachment.smoke.BackFlash | 15347951850 jagged wind chips 4x4 | 4x4 Loop 15.095 fps | 1 | 1.232 | 0 4.819 5.693 6.16 6.448 6.637 6.761 6.842 6.892 6.918 6.926 (t/10) | 0:0 0.704:1.065 1:1.2 | #5E5C67 LE1 Br0.1 | spd 16.059 drag 6.11 spr 0,0 Front Disc/Volume | VPar r-90 rs0 | 0:0 1:0.466 | 2 | - |
| 32 | Attachment.Wave | 10878727624 inked brush top arc | - | 2 | 0.063-0.627 | 0:0 0.224:1.191 1:2.427 ±0.706 | 0:0.506 1:1 | #414141 LE1 Br1 LI0.85 | spd 0.153-1.53 drag 5 spr 30,30 Front | VPerp r-360-360 rs478.189-1195.47 | - | 0 | - |
| 33 | Attachment.Rings | 11037291253 thin ring on black bg | - | 2 | 0.125-0.627 | 0:0 0.082:1.291 0.231:2.733 0.491:4.024 1:5.293 ±0.415 | 0:0 0.047:0.219 0.142:0.488 0.326:0.775 0.565:0.931 1:1 | #6B6B6B LE1 Br1 LI0.4 | spd -8.052--0.032 drag 0 spr 19,19 Front | VPerp r-360-360 rs59.774-239.094 | - | 0 | - |
| 34 | Shadow | 12262387727 frayed horizontal brush smear | - | 2 | 0.063-0.251 (0.074-0.295 real) | 0:0 0.05:3.845 0.257:3.401 0.268:0 0.327:0 0.457:3.416 0.763:3.073 1:0 ±0.703 | 0:0 1:0.586 ±0.414 | #000000 LE0.85 Br1 | spd 0.322-17.714 drag 15 spr 0,0 Front | VPar r0 rs0 | 0:1.137 0.304:-0.029 1:-1.913 ±1.067 | -1 | TS0.85 |
| 35 | Shadow | 12262387727 frayed horizontal brush smear | - | 2 | 0.063-0.251 (0.074-0.295 real) | 0:0 0.05:3.845 0.257:3.401 0.268:0 0.327:0 0.457:3.416 0.763:3.073 1:0 ±0.703 | 0:0 1:0.586 ±0.414 | #000000 LE0.85 Br1 | spd 0.322-17.714 drag 15 spr 0,0 Front | VPar r180 rs0 | 0:1.137 0.304:-0.029 1:-1.913 ±1.067 | -1 | TS0.85 |
| 36 | speedlines.Black | 105505134853195 zig-zag shard bolts 2x2 | 2x2 Loop 0 fps rand | 1 | 0.014-0.041 | 0:0.808 1:0.808 | 0:0.85 1:0.85 | #000000 LE0 Br5 | spd 26.942 drag 0 spr 0,0 Front | VPar r0 rs0 | 0 -0.074 -0.211 -0.412 -0.659 -0.911 -1.127 -1.291 -1.403 -1.47 -1.5 (t/10) | 0 | - |
| 37 | speedlines.Black | 14648623863 soft vertical streak | - | 2 | 0.021-0.051 | 0:1.674 1:0.251 ±0.613 | 0:1 0.081:0.925 0.187:0.35 0.673:0.481 1:1 ±0.188 | #000000 LE0.4 Br15 | spd 42.905-85.81 drag 100.136 spr 0,0 Back | VPar r90 rs0 | 0:-3 0.066:-3 0.117:-0.812 0.202:-0.315 1:1.918 ±0.59 | 1 | - |
| 38 | speedlines.flipdash | 14459573612 tiny streak flicks 4x4 | 4x4 OneShot ≈314-762 fps | 2 | 0.021-0.051 | 0.565 0.56 0.546 0.521 0.485 0.437 0.377 0.302 0.212 0.106 0 (t/10) | 0:0 1:0 | #000000 LE0 Br0 | spd 53.631-107.263 drag 121.593 spr 0,0 Back | VPar r90 rs0 | 0:3 1:3 | 1 | - |
| 39 | speedlines.black | 12972434720 vertical streak cluster | - | 3 | 0.016-0.047 | 0:0 0.093:0.809 0.177:3.159 1:0 | 0:1 0.184:0.469 0.572:0.837 0.801:0.456 1:1 | #000000 LE-2 Br1 | spd 0.005 drag 142.383 spr 0,0 Back | VPerp r90 rs0 | 0 0.003 0.015 0.037 0.075 0.136 0.239 0.443 0.784 0.943 1 (t/10) | 4 | - |
| 40 | speedlines.WOW | 18700621136 faint streak fragments 4x4 | 4x4 OneShot ≈123-320 fps | 2 | 0.005-0.013 (0.05-0.13 real) | 0:2.408 1:1.318 ±0.287 | 0:0.8 1:0.8 | #000000 LE-3 Br15 | spd 171.62-343.241 drag 400.543 spr 0,0 Back | VPar r90 rs0 | 0:-3 0.066:-3 0.117:-0.812 0.202:-0.315 1:3 | 4 | TS0.1 |

Roles and why they work for a light hit (row numbers):

- **1 ground skid ghost** (MainParticles.Attachment): 9.4-stud ripple sheet, constant size, never above 12 %
  opacity, flipbook carries all motion. Grounds the punch without a single opaque pixel.
- **2-5 ground dust** (GroundDust, rotated to lie on the floor): a 7.8-stud breaking ring at `#1F1F1F` Br 2 additive
  (barely there, gone by 0.38 of life), a fan of dust-crown flicks thrown sideways (Speed 21, Drag 13, spread 0/180,
  squash -0.5, LockedToPart), blurred shard rays (TS 0.8) and 3.8-stud crescent slivers. All LE 1 at Br 0.05-2:
  the floor gets disturbed, nothing competes with the strike.
- **6-7 impact rings at the fist** (Holder.Imp): the only hot additive layer, `Full Shockwave` A-grade fibrous ring
  `#7E7E7E` **Br 35** for 0.157 s real (TimeScale 0.35 stretches a 0.055 s life), pops from T 1 to 0.57 at 6 % and is
  91 % gone by 30 %; under it a glassy circle at **Br 0 / LE 0.5** = a half-dark outline that grows 0 -> 5.7 with Speed
  15.7 / Drag 18 (pushed out then frozen). Bright ring + dark ring born together.
- **8 Wind (2)**: 3 thin top-arc wisps spinning -128..-383 deg/s, peak 40 % opacity for 2-7 % of life then fading:
  the swing's air trail.
- **9, 12 Crescents**: 2 + 2 crescent / broken rings thrown backwards (Speed 1-10, Drag 4), spinning 25-199 deg/s,
  living up to 3.8 s but **LE 1 at Br 0.2 and colour `#CBCBCB -> #000000`**, so they fade by colour long before the
  transparency curve ends: residue that never reads as a layer.
- **10 "2"**: fuzzy broken ring, opaque for 14 % then fading, Z 1.19 in front: the soft white shock right at the fist.
- **11 BlackImpacto (Holder)**: the ink twin of row 6, A-grade huge fibrous ring in **pure black LE 0**, 0.8-0.9 s
  real, 29 % transparent by 0.06 s and 67 % by 0.2 s: a black halo that outlives the white flash.
- **13 Lines**: one black 4-point star fired at 32-64 studs/s with Drag 15, squash -0.3 -> -2.8 -> -8 (it flattens into
  a thin bar across its travel), opaque throughout, dies by size in 0.17-0.23 s: a crisp ink slit.
- **14 BlackLines**: 3 black streak-curtain sprites, VelocityParallel, squash 0.6 -> 3.2: ink speed streaks.
- **15, 18 Color**: 4 white **off-centre specks** at LE 0.8 **Br 5**, Z 5 (in front of everything), 36-72 studs/s, Drag
  9-18, RotSpeed +-574 on a FacingCamera sprite so the speck orbits/tumbles; a diamond size curve 0.17 -> 0.19 -> 0.
  The only white particle value in the hit: four sparks.
- **16, 21, 22 okamiswhitestuffwind**: thin twin-arc and tapered-arc wind rings, 3.9-5.5 studs, at LE 0.5; rows 16/22
  start opaque and fade on an 11-key ease, row 21 never above 17 % (T 0.89 -> 0.83 -> >1). Each fires 0.5 times.
- **17 ExtraSpinDetails**: a hairline ring at **LE -2.5, Br 0** (deep black) spinning **1,342 deg/s**, expanding to
  4.5 in 0.168 s, LockedToPart, Z 3: a whip-fast dark scribble over the core.
- **19 "1"**: one 9.6-stud twin-arc ring, `#999999` Br 5 LE 0.75, starting at **80 % transparency** and fading to 100 %:
  a big, faint, slow (51-76 deg/s) echo ring, 1.3-2 s.
- **20 BlackImpacto (main)**: ink ring 0.19 -> 5.6 in 0.08-0.19 s: the immediate black punch-ring under the specks.
- **23-26 Smoke**: 8 emitters (2 mirrored attachments x 4): solid dust-splash flicks and a smoke sheet, 6-7 studs,
  **14 % max opacity** (T 0.856 -> 1), grey `#626262` LE 0.35, Drag 15.4 so they do not travel, squash 0 -> -1.6
  (they flatten and widen as they die), OneShot 64 fps on 0.251 s and 13-26 fps on 0.63-1.26 s.
- **27 Shock1**: 2 black faint-ring-outline flipbooks, 5.4 studs, opaque only at birth (36 % gone at 0.045 s): a dark
  ripple behind the impact.
- **28, 31 BackFlash**: jagged fang and wind-chip flipbooks thrown forward at 16-32 studs/s (VelocityParallel, Rot -90),
  grey-violet `#5E5C67` LE 1 at Br 1 / 0.1, transparency 0 -> 1.065 at 70 %: the chips that tear off the fist.
- **29 Wind2**: 2 soft wisps 8 studs, peak 34 %, LockedToPart, spinning 16-65 deg/s, up to 3.8 s: the after-swirl.
- **30 keep**: 5 fine debris speckles thrown back at 8-13 studs/s, gravity -3.4, LI 0.3, Br 0.27: dirt.
- **32 Wave**: 2 inked brush arcs `#414141` spinning **478-1,195 deg/s**, 2.4 studs, start 50 %: a whirl at the
  strike point. **33 Rings**: 2 thin rings on a black background (the black vanishes additively), **negative speed
  -8..0** so they converge toward the strike point while growing to 5.3.
- **34-35 Shadow**: two black brush smears mirrored (Rotation 0 / 180), LE 0.85 (a light darkness dial), with a
  **double-pulse size curve**: 3.85 at 5 %, cut to 0 at 27-33 %, back to 3.4 at 46 %, 0 at 100 %. One emitter makes a
  strobe of two smears. Squash 1.14 -> 0 -> -1.9.
- **36-40 speedlines**: all black. 2x2 zig-zag bolt variants (random frame, 0 fps) living 0.014-0.041 s; soft streaks
  at Br 15 LE 0.4, Speed 43-86 with **Drag 100**; streak flicks at 314-762 fps, Speed 54-107, Drag 122; a streak
  cluster at **LE -2**, Z 4; `WOW` streak fragments at **LE -3 Br 15**, Speed 172-343, **Drag 401**, TimeScale **0.1**
  (0.05-0.13 s real). Rows 37/40 squash -3 (0-7 %) -> -0.8 -> +1.9/+3: born wide, snap long. Every line is a
  single particle that shoots and stops dead.

### 2.2 HIT2 `winds` (replaces MainParticles)

Plate `HIT2.DashWinds.winds`, normal (up) = +X, i.e. facing back toward the caster; stored 5.4 studs below the strike
centre (*inferred* re-placed at the feet at runtime). Emitters with EmissionDirection Top spray backwards.

| # | Emitter | Texture (id, look) | Flipbook | n | Life s | Size keys | Transparency keys | Colour / LE / Br / LI | Motion | Orient / Rot / RotSpeed | Squash | Z | Lock / TS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 41 | .SpecDash | 133032976369428 tiny round dot | - | 15 | 0.22-1.25 | 0:0.248 1:0 ±0.081 | 0:0 1:0 | #FFFFFF LE0.65 Br1 | spd 0.458-14.144 drag 6.7 spr 35,35 Top Box/Surface | Cam r-360-360 rs0 | - | 3 | - |
| 42 | .Dust | 80627516996563 faint dust curls 4x4 | 4x4 Loop 4 fps | 15 | 0.4-0.6 | 0:0.118 1:1.298 ±0.141 | 0:1 0.199:0.287 0.467:0.544 1:1 ±0.287 | #5E5E5E LE1 Br0.1 | spd 3.772-13.201 drag 8 acc -0.189y spr 0,50 Top VI 2 | Cam r-360-360 rs-20-20 | - | 1 | - |
| 43 | .linesmokedash | 131050322930897 bright streak curtain | - | 6 | 0.25-0.75 | 0:0 0.175:0.318 1:0.324 ±0.106 | 0:0.918 1:1 ±0.038 | #FFFFFF LE0 Br1.43 | spd 2.119-9.535 drag 6 spr 0,0 Top Disc/Surface | VPar r270 rs0 | 0:1 1:1 | 0 | - |
| 44 | .Attachment.1 | 131481307924616 broken ring fragments | - | 1 | 0.3-0.7 | 0:0 0.153:1.562 0.459:2.624 1:3.689 ±1.656 | 0:1 0.147:0.844 1:1 | #FFFFFF LE0 Br1 LI1 | spd 0 drag 0 spr 20,20 Back | VPerp r-180-180 rs-40-40 | - | 0 | - |
| 45 | .Attachment.1 | 73563407879565 horn-crescent ring frames 4x4 | 4x4 OneShot ≈23-53 fps | 1 | 0.3-0.7 | 0:0 0.153:1.037 0.459:1.742 1:2.449 ±1.099 | 0:1 0.161:0.931 1:1 | #FFFFFF LE0.7 Br1 | spd 0 drag 0 spr 20,20 Back | VPerp r-180-180 rs-40-40 | - | 0 | - |
| 46 | .Attachment.okamiswhitestuffwind | 77300868538014 tapered crescent pair | - | 1 | 0.253-1.521 | 0 1.024 1.371 1.599 1.765 1.889 1.983 2.053 2.102 2.134 2.145 (t/10) ±0.596 | 0:0.41 0.119:0.426 0.209:0.588 0.3:0.772 0.4:0.846 0.5:0.9 0.6:0.939 0.7:0.967 0.8:0.986 0.9:0.997 1:1 | #FFFFFF LE0.4 Br0.5 LI0.4 | spd 0.595-2.976 drag 4.982 spr 15,15 Front | VPerp r-360-360 rs129.731-259.462 | - | 0 | - |
| 47 | .linesmokedash | 131050322930897 bright streak curtain | - | 6 | 0.25-0.75 | 0:0 0.175:0.318 1:0.324 ±0.106 | 0:0.918 1:1 ±0.038 | #FFFFFF LE0 Br0 | spd 2.119-9.535 drag 6 spr 0,0 Top Disc/Surface | VPar r270 rs0 | 0:1 1:1 | 0 | - |
| 48 | .Attachment.AnimeShock.Wind | 135987954899051 shaded spike fan | - | 1 ×2 | 0.32 | 0 1.678 2.634 3.076 3.329 3.495 3.612 3.698 3.764 3.815 3.855 (t/10) ±0.257 | 0:1 0.081:0.574 1:1 ±0.075 | #707070 LE0.4 Br3 | spd 0.005 drag 12.443 spr 0,0 Left Disc/Volume | VPerp r-5 rs0 | 0:-0.25 1:-0.707 | 0 | L  |

- **41 SpecDash**: 15 tiny dots (0.25) from the plate surface, 0.5-14 studs/s, Drag 6.7, LE 0.65, opaque, shrinking to
  0: kicked grit, Z 3.
- **42 Dust**: 15 faint dust-curl sprites, peak opacity 71 % (T 0.287 at 20 %) but additive at LE 1 Br 0.1, so
  very faint, **VelocityInheritance 2** (they inherit twice the plate's motion), slight gravity.
- **43, 47 linesmokedash**: 6 + 6 streak curtains standing up (VelocityParallel, Rot 270, squash 1), one at Br 1.43 and
  its twin at **Br 0** (black), both at 8 % max opacity: light/dark pair of the same dust streak.
- **44-46**: broken ring fragments (LE 0, LI 1), horn-crescent flipbook (LE 0.7) and tapered crescent pair (LE 0.4,
  spinning 130-260 deg/s), all starting at 15-59 % opacity: the step's air ring.
- **48 AnimeShock.Wind x2**: shaded spike fans at +-4 studs to each side (mirrored attachments), `#707070` Br 3 LE 0.4,
  LockedToPart, squash -0.25 -> -0.71, 0.32 s, peak 43 %: two side splashes of the stamp.

---

## 3. Mesh layers (HIT1; HIT2 identical; HIT3 rotated; HIT4 sizes x1.159)

Conventions: Forge/MeshEmit attributes (`EffectDuration`, `Part_/Mesh_/Decal_*`), plus legacy EasyMeshEmit fields on
the dome layers (`EasingStyle Circular Out`, `TransparencyEasingStyle Sine`, `RotationY/Z`, `Offset`, `Lifetime`;
*inferred* the Forge fields drive the runtime). **Part_RotSpeed is 0 everywhere**: rotation comes only from the
Start -> End CFrame difference. Mesh native size of half-sphere 8501563708 = 37.79 x 50 x 50 (catalog); visual size =
native x Scale. Torn-ribbon 4681227436 and claw-ribbon 7183193418 are MeshParts (Size = visual).

| Model | Mesh | Decal (face, Color3) | Dur s | Visual size Start -> End | Travel | Turn | Transparency | Ease / extras |
|---|---|---|---|---|---|---|---|---|
| `Emitted.Mesh_10` | 4681227436 torn wind-ribbon swirl, Neon white | - | 0.9 | 3.11x1.12x3.11 -> 8.78x3.17x8.77 (x2.8) | 2.8 back | 120 deg about its spin axis | part 0.95 -> 1 | Part Cubic Out; EmitDuration 0.05 |
| `Emitted.Jump2` | 8501563708 half-sphere | 111308197408263 spiky starburst ring, Top, HDR 39.2 | 0.3 | 15.2x10.2x9.8 -> 4.5x0x0 (collapses to a line) | **9.7 forward**, through the body | 90 deg roll | part 1; decal 0.5 -> 1 | Circular Out, transparency Sine In |
| `Emitted.JumpUp` | 8501563708 | same decal, HDR 39.2 | 0.4 | 4.7x0x0 -> 16.2x10.8x10.5 | 5.9 back | 90 deg | decal 0.5 -> 1 | Circular Out / Sine In |
| `MeshStrike.JumpUp` | 8501563708 | same, HDR 39.2 | 0.3 | 2.9x0x0 -> 9.9x6.6x6.4 | 2.1 back | 90 deg | decal 0.5 -> 1 | Circular Out / Sine In |
| `MeshStrike.Jump2` | 8501563708 | same, HDR 39.2 | 0.2 | 9.3x6.2x6.0 -> 2.7x0x0 | 3.4 forward | 90 deg | decal 0.5 -> 1 | Circular Out / Sine In |
| `MeshStrike.SwirlyDihh` | 7183193418 rising claw ribbons, Neon white | - | **0.1** | 2.2x1.4x2.2 -> 2.2x4.8x2.2 (stretches x3.4 in Y) | 1.7 forward | 150 deg | mesh 0.4 -> 1 (part attr 0.85) | Circular Out, Sine Out |
| `MeshStrike.Model` (1st) | 71480905683012 teardrop dome, Scale 1.254/1.422/1.254 both ends | 10529371971 fibrous ring (A), Front, #FFFFFF, ZIndex 0 | 0.35 | constant | 1.3 back | **167 deg flip** | decal -> 1 (start not set, *inferred* 0) | default ease |
| `MeshStrike.Model` (2nd) | 78290351959107 cone, **negative Scale** -0.098/-0.153 -> -0.196/-0.307 (x2) | 119827538140482 spiky flame curtain, Left, **HDR 10.0** | 0.3 | x2.0 | 1.2 forward | **178 deg flip** | decal 0.6 -> 1 | default |
| `MeshStrike.Mesh6` (1st) | 8501563708 | 91166737800498 soft radial ray burst, Top, **HDR 39.2 -> #FFFFFF** | 0.531 | 6.1x1.9x1.8 -> 1.6x4.1x3.9 (flat disc folds into a deep cup) | 1.05 forward | 119 deg | decal **0 -> 1**, part 1 | Part/Decal Cubic Out, Mesh Sine Out; **MaxInitRot (360,0,0)** random roll |
| `MeshStrike.Mesh_10` (1st) | 4681227436 | - | 0.9 | 3.21 -> 9.07 wide (x2.8) | 1.0 back | 120 deg | 0.95 -> 1 | Cubic Out |
| `MeshStrike.Mesh6` (2nd) | 8501563708 | same rays, HDR 39.2 both ends | 0.2 | 1.1x2.4x2.5 -> 5.2x1.9x1.8 (cup opens into a disc) | 1.2 forward | 0 | decal 0 -> 1 | as above |
| `MeshStrike.Mesh_10` (2nd) | 4681227436 | - | 0.9 | 1.90 -> 5.36 (0.59 x the 1st) | 1.0 back | 120 deg | 0.95 -> 1 | concentric twin, same CFrames |

How the meshes blend:
- **Push / pull dome pairs.** Each dome pair is one collapsing forward (Jump2: wide -> line, 0.2-0.3 s) and one
  expanding backward (JumpUp: line -> wide, 0.3-0.4 s), at the same t = 0. The big pair spans the body (15-16 studs,
  travels 6-10), the small pair sits on the fist (9-10 studs, travels 2-3.5). The spiky-ring decal at x39 HDR and 50 %
  transparency gives a blazing white crown with mostly empty alpha, so even 16-stud domes do not cover anything.
- **Ray cup.** Mesh6 1st is the hot core: a radial-ray decal at T 0 and HDR 39 that **cools to plain white (x1) while it
  fades** over 0.53 s, its disc folding into a cup; the 2nd Mesh6 does the opposite fold in 0.2 s, so the core
  "breathes" once. Random roll per hit (MaxInitRot 360) varies it between combo hits.
- **Flipping shells.** Teardrop (fibrous-ring decal, white x1) and inverted cone (spiky curtain decal, HDR 10, 40 %
  start) each flip 167-178 deg in 0.3-0.35 s: a white shell turning inside-out at the fist. The negative scale renders
  the cone's back faces (inside-out silhouette).
- **Ghost swirl.** Two Neon torn-ribbon swirls at 95 % transparency, concentric 1 : 0.59, grow x2.8 and turn 120 deg
  over 0.9 s: an almost invisible wind envelope that outlasts everything opaque.
- **Claw flick.** SwirlyDihh is a 0.1-s Neon claw-ribbon stretch (Y x3.4, 150 deg): one frame-ish streak of shape.

Particles against meshes:
- Co-location: `DashWinds.Attachment` (Wave, Rings) at 3.3 studs ahead = the MeshStrike centre; `MainAttachment.main`
  core cluster 1 stud ahead (on the fist's travel, *inferred*); `speedlines` Part 0.95 stud behind the strike centre
  firing forward through it; ground layers at the feet.
- Size ratios: particle rings end at 4.0-5.7 (Full Shockwave 4.0, glassy circle 5.7, BlackImpacto 4.5-5.6, Rings 5.3,
  Shock1 5.4) against the outer swirl's 9.07: **0.44-0.63 x**; the 9.6 "1" echo ring matches the swirl (1.06 x) at 80 %+
  transparency. Domes (9.3-16.2) are 2-3x the particle rings.
- Timing: everything at t = 0. Particle ink and flashes are 0.05-0.23 s, domes 0.2-0.4 s, swirls 0.9 s, faint particle
  air 1-3.8 s: the meshes own the 0.1-0.4 s middle, particles own the first frames and the tail.
- ZOffset ladder (particles only): Shadow -1 < most layers 0 < Lines 0.4 < BlackLines 0.6 < Wind / speedlines / keep 1
  < "2" ring 1.19 < Shock1 1.37 < okami 2 / BackFlash 2 < ExtraSpinDetails 3 / SpecDash 3 < black streak cluster and
  WOW 4 < white specks **5**. White sparks sit on top of everything; the dark smear behind.
- Value: whites at x39 HDR on the meshes, x35 on one 0.157-s particle ring, Br 5 on 4 specks; everything else is grey
  (Br 0.05-3) or black.

---

## 4. Combo escalation HIT1 -> HIT4

| | HIT1 | HIT2 | HIT3 | HIT4 |
|---|---|---|---|---|
| Emitters / particles | 44 / 71.5 | 41 / 100.5 | 32 / 53.5 | 44 / 71.5 |
| Impact package (MainParticles: ground skid, ground dust, Br 35 ring, black ring, crescents) | yes | no | no | yes, x1.159 |
| Ground kick (`winds`: 15 specs, 15 dust, 12 streaks, 2 side splashes, 3 rings) | no | **yes** | no | no |
| Mesh layers | 12 | 12 identical | 12, **strike axis rolled -42.2 deg, centre +1.93 up** | 12, sizes **x1.159** |
| Largest dome | 16.2 | 16.2 | 16.2 (tilted) | **18.8** |
| Outer swirl end | 9.07 | 9.07 | 9.07 | **10.51** |
| Ground-dust ring | 7.80 | - | - | **9.04** |
| Speed lines (WOW) speed | 172-343 | same | same | **199-398** |
| Lifetimes, counts, colour, Br, transparency | base | same | same | same |

Reading: **heavy - light - light - heavier**. The opener and finisher carry the impact package; HIT2 trades it for a
ground kick (more particles, all faint: a stepping lunge), HIT3 strips to the core and changes the angle (rising
diagonal), HIT4 is HIT1 scaled by 1.159 in space and speed only. No extra layers, no added brightness, no longer
lifetimes on the finisher: escalation is direction + ground contact + 16 % scale (*inferred*: the rest of the
finisher's weight comes from animation, knockback and camera, which are not in this folder).

---

## 5. Coverage (what could hide the effect, and for how long)

Largest layers per hit, with opacity over time (HIT1/HIT4; HIT2/3 lack rows 1-12 of the particle table):

| Layer | Size | Opaque window | Why it does not bury the rest |
|---|---|---|---|
| `Emitted.JumpUp` / `Jump2` domes | 15-16 studs | decal 0.5 -> 1 with Sine In over 0.3-0.4 s | starburst-ring texture is mostly empty alpha; Jump2 collapses to a line by 0.3 s |
| `MeshStrike.Mesh6` ray cup | 6 studs | decal 0 at t 0, Cubic Out -> 1 by 0.53 s | small (2x the fist), radial rays leave gaps, brightness cools x39 -> x1 |
| Teardrop / cone shells | ~7 / 5 studs | 0 (*inferred*) / 0.6 -> 1 in 0.3-0.35 s | they flip 170 deg, thin textures (ring, flame curtain) |
| Torn swirls | 9.1 / 5.4 | never above 5 % | Neon at 0.95 |
| `MainParticles.Attachment` ripple | 9.4 | never above 12 % | - |
| `main.1` echo ring | 9.6 | never above 20 % | - |
| Smoke x8 | 6-7.2 | never above 14 % | - |
| `GroundDust.Wind` ring | 7.8 | opaque to 11 % of 1 s (0.11 s), 60 % gone at 0.25 s | `#1F1F1F` LE 1 Br 2: additive near-black is almost invisible |
| BlackImpacto (main / holder) | 5.6 / 4.5 | opaque for 0.01-0.06 s real, 70 % gone by 0.23 of life | thin ring with hollow centre |
| Shock1 black outlines | 5.4 | 0 -> 36 % gone by 0.045 s | faint C-grade outlines |
| Shadow smears | 3.4-3.8 | LE 0.85 = light darkening, cut to 0 between 27-33 % of life | strobing, mirrored |

Nothing larger than 6 studs is more than 50 % opaque after the first ~0.06 s, and all opaque black is hollow
(rings, lines, smears). Against the 0.778 s cadence, every layer alive at the next hit is faint: torn swirls 5 %,
echo ring <= 20 %, Crescents Br 0.2 fading by colour, Wind2 < 6 % after 0.6 of life, smoke <= 14 %, holder BlackImpacto
86 % gone after 0.4 of its 0.85 s. Readability comes from **value separation** (x39 white meshes, black ink, grey air
in three distinct brightness bands) rather than from transparency alone.

---

## 6. Texture verdicts

| Texture | Grade | Used as | Verdict |
|---|---|---|---|
| 111308197408263 spiky starburst ring (decal) | - | 4 dome decals, HDR 39 | the key white shape: jagged crown with empty centre, carries all hit value on the domes |
| 91166737800498 soft radial ray burst (decal) | - | Mesh6 cup, HDR 39 -> 1 | soft-edged rays read as a hot core without a hard disc |
| 119827538140482 spiky flame curtain strip (decal) | - | inverted cone, HDR 10 | wraps a cone into a spiky shell; works because it starts at 60 % |
| 10529371971 bold fibrous ring | A | teardrop decal + Full Shockwave particle | strong silhouette in both media; the only Br 35 particle |
| 74764595506045 huge fibrous ring | A | BlackImpacto x2 (black) | proves a white A-ring works as black ink |
| 138330501124805 tapered twin arcs | A | okami (faint) | elegant arcs, kept at <= 17 % |
| 16924719592 ground ripple skid 4x4 | B | ground ghost | great at 9 % opacity, flipbook animates the skid |
| 87128959035627 crescent ring break-up 4x4 | - | ground ring | half the frames empty, but transparency is gone by then (OK at 16 fps on 1 s) |
| 100350775095893 dust crown 4x4 | - | sideways dust flicks | anime dust splash, squashed -0.5 |
| 13853560784 dust-splash flicks 4x4 / 17515545038 smoke 4x4 | - / no thumb | side smoke | solid cel shapes only at 14 % opacity |
| 129562322213239 fang bursts 4x4, 15347951850 wind chips 4x4 | - / B | BackFlash | jagged cel chips, thrown with VelocityParallel |
| 122122787872645 crescent slivers 4x4 | - | ground slivers | thin, fast, fine |
| 128859179370323 blurry shards | B | ground ray burst at 9 % | soft, only as haze |
| 117280660128652 glassy circle | - | half-dark outline ring | clean outline; used at Br 0 it becomes a dark ring |
| 8512404223 fuzzy broken ring | C | "2" soft shock | weak art, rescued by 0.09-0.26 s life and LE 1 |
| 134995055182525 / 82060642272888 broken ring, crescent | - | Crescents | thin arcs, faded by colour |
| 119754361449831 top arc wisp | - | Wind (2) | spinning arc = swing air |
| 96805822157121 / 12738486019 twin-arc rings | - / B | okami, echo ring | classic wind rings, kept faint |
| 98810796648814 hairline ring | B | ExtraSpinDetails | perfect for a 1,342 deg/s dark scribble |
| 7216849703 soft 4-point star | C | Lines | low-res, but squashed to -8 it is just a black bar |
| 5699911427 streak curtain | B | BlackLines | ink streaks |
| 10213978205 off-centre speck | C | white sparks | the off-centre placement + spin makes tumbling arcs; quality does not matter at 0.2 studs |
| 18717051505 ring outlines 4x4 | C | Shock1 black | only visible for 0.05 s |
| 15602640682 soft wisps | C | Wind2 at <= 34 % | shapeless, acceptable only because faint |
| 118973615874787 debris speckle | - | keep | fine dirt |
| 10878727624 inked brush arc | B | Wave | toon arc spinning 478-1,195 deg/s |
| 11037291253 thin ring on black | B | Rings | black background disappears at LE 1 |
| 12262387727 brush smear | B | Shadow | frayed ink smear, strobed |
| 105505134853195 zig-zag bolts 2x2 | - | speedlines | random-frame manga bolts |
| 14648623863, 12972434720, 18700621136, 14459573612 streaks | B / - | speedlines | soft-to-sharp streak family, all black |
| HIT2: 133032976369428 dot, 80627516996563 dust curls 4x4, 131050322930897 streak curtain, 131481307924616 ring bits, 73563407879565 horn crescents 4x4, 77300868538014 crescent pair, 135987954899051 spike fan (B) | | ground kick | small, faint, mostly LE 0.4-1 |

Pattern: hard-edged, hand-drawn, white-on-alpha shapes (anime crowns, fibrous rings, brush arcs, zig-zag bolts); the
weak C-grade textures only appear tiny, black, sub-0.2 s or under 35 % opacity.

---

## 7. Rules for M1 / light-hit swings

Tags: **[C]** confirms particles_stier.md, **[X]** contradicts or overrides it, **[N]** new.

1. **One rigid package per hit, re-posed by a pivot.** Build meshes and the speedline Part in world space around one
   strike centre 3.0-3.3 studs ahead of the root at hip height; vary hits by pivoting the whole model (HIT3 = HIT1 rolled
   -42.2 deg, +1.93 up). Never place a layer independently. (`HIT3.Primary Part`, `MeshStrike.*`) [N, extends 8.6]
2. **Fire everything at t = 0, stagger by lifetime tiers**: ink/flash 0.05-0.23 s, domes and shells 0.1-0.4 s, swirl
   0.9 s, faint air 1-3.8 s. (all EmitDelay 0) [X 8.4 "particle body +0.1 s"; C 8.8 tiers]
3. **White value lives on mesh decals**: decal Color3 HDR 39.2 on dome/ray decals, HDR 10 on the cone, starting at
   transparency 0-0.6. Particles stay grey/black except 4 white specks (Br 5) and one 0.157 s ring (Br 35).
   (`MeshStrike.Jump2.Start.Decal`, `Mesh6.Start.Decal`) [N, house style]
4. **Push/pull dome pairs**: half-sphere 8501563708, one wide -> line moving 3.4-9.7 forward in 0.2-0.3 s, one line ->
   wide moving 2.1-5.9 back in 0.3-0.4 s, Circular Out, decal 0.5 -> 1 Sine In; a 15-16-stud pair across the body and a
   9-10-stud pair on the fist. (`Emitted.Jump2/JumpUp`, `MeshStrike.Jump2/JumpUp`) [N; X 8.5 which puts a gap between inhale and exhale]
5. **A cooling core**: ray-burst decal on a half-sphere, HDR 39.2 -> 1.0 and T 0 -> 1 over 0.53 s Cubic Out, disc 6.1
   -> cup 1.6 wide; a 0.2-s twin folds the other way; random roll MaxInitRot 360. (`MeshStrike.Mesh6`) [N]
6. **Spin from Start/End CFrames, not RotSpeed**: turns of 90-178 deg per layer over 0.1-0.9 s, flips of 167-178 deg on
   0.3-0.35 s shells. (`MeshStrike.Model` x2, Part_RotSpeed 0 everywhere) [N]
7. **Ghost envelope**: Neon torn-ribbon swirl at transparency 0.95 -> 1, two concentric (1 : 0.59), x2.8 growth and 120
   deg over 0.9 s, Cubic Out. (`MeshStrike.Mesh_10`) [C 8.2]
8. **Particle rings at 0.44-0.63 x the outer mesh** (4.0-5.7 vs 9.07); one faint echo ring at ~1x (9.6, T 0.8 -> 1).
   (`Holder.Imp.*`, `main.1`) [C 8.1, slightly smaller]
9. **Every white ring is born with a black one**: Full Shockwave Br 35 + glassy circle at Br 0 LE 0.5 + BlackImpacto
   black LE 0 (0.8-0.9 s real, outlives the white x5). 14 of 44 emitters are black or Br 0. [C 1.4]
10. **Negative LightEmission deepens black**: LE -2 / -2.5 / -3 on black or Br 0 layers that live <= 0.17 s
    (`speedlines.black`, `ExtraSpinDetails`, `speedlines.WOW`). [X 1.3, which reserves negative LE for hot saturated shapes; extends the darkness dial of 1.4 past 0]
11. **LE 1 only at Br <= 2 or on dark colours** (`#1F1F1F`, `#414141`, `#5E5C67`, `#6B6B6B`, `#CBCBCB` at Br 0.2): 13 of the 14 LE-1
    emitters are faint; the single exception is the 0.157-s Full Shockwave (`#7E7E7E` Br 35). [C 1.2]
12. **Additive residue fades by colour**: Crescents `#CBCBCB -> #000000` at LE 1 Br 0.2, living up to 3.8 s, so they
    vanish long before the transparency curve ends. (`Holder.Attachment.Crescents`) [C 1.5]
13. **Stretch tiny lifetimes with TimeScale**: 0.055 s at TS 0.35 -> 0.157 s; 0.005-0.013 s at TS 0.1 -> 0.05-0.13 s;
    Lines at 0.55; dark rings at 0.85. (`Holder.Imp`, `speedlines.WOW`, `Lines`) [C 4.6, extends range to 0.1]
14. **Speed lines are single black shots that stop dead**: Speed 27-343, Drag 100-401, life 0.014-0.13 s real,
    VelocityParallel, squash -3 for the first 7 % then +1.9/+3; fired from a 5 x 5 x 3.3 Box Part on the strike axis.
    (`DashWinds.speedlines.*`) [C 5.1, but black-only and shorter]
15. **Ink slits by squash**: a star sprite fired at 32-64 studs/s, Drag 15, squash -0.3 -> -2.8 -> -8, opaque, shrinks
    0.81 -> 0. (`DashWinds.Lines`) [C 4.4]
16. **Sparks tumble from an off-centre speck**: FacingCamera, RotSpeed +-574, Speed 17-72, Drag 9-18, size diamond
    0.17-0.6 -> 0, Br 5 LE 0.8, Z 5 on top. (`main.Color`) [C 4.5, 7.3]
17. **Strobe inside one size curve**: 3.85 at 5 %, 0 at 27-33 %, 3.42 at 46 %, 0 at 100 %, mirrored pair Rotation 0/180,
    TimeScale 0.85. (`DashWinds.Shadow`) [N]
18. **Air is big and faint**: echo ring 9.6 at <= 20 %, Wind2 8.1 at <= 34 %, ground ripple 9.4 at <= 12 %, smoke 6-7 at
    <= 14 %, wind rings starting at 0.8-0.89. [C 7.1]
19. **Dense eased size curves (11 keys, half size by t 0.1-0.2), sparse transparency (2-7 keys)**; 2-key size only on
    flipbooks or lines. Median 11 size keys vs the study's 6. [C 4.1 for size; transparency sparser than study]
20. **Flipbooks for matter, statics for rings**: 18/44 flipbooks (smoke 13-64 fps, dust 43-53, chips 39, streak flicks
    300-760); every ring/arc is static and moves by random rotation, spin 25-1,342 deg/s or growth. [C 3.1 / 4.5; 41 % vs 51 %]
21. **Smoke here is stylised dust, not lit matter**: `#626262`, LE 0.35, LI 0, 14 % max, Drag 15, squash 0 -> -1.6.
    (`MainAttachment.Smoke.*`) [X 7.2, which wants LI 0.5-1 and 17-80 % start opacity]
22. **Converging rings**: negative Speed -8..0 so rings travel into the strike point while growing to 5.3, spin 60-239.
    (`DashWinds.Attachment.Rings`) [N]
23. **Escalate by angle, ground contact and scale, not by stacking**: opener/finisher carry the 18-emitter impact
    package, HIT2 swaps it for a 9-emitter ground kick, HIT3 drops it and tilts 42 deg, HIT4 = HIT1 x1.159 in size and
    speed with identical timing and value. [N]
24. **Cadence-safe tails**: with a 0.778 s combo cadence, nothing above ~20 % opacity survives 0.78 s. [C 8b]
25. **Monochrome first**: zero hue in all 161 emitters and 48 meshes (black, greys, `#5E5C67` violet-grey, white); the
    character's colour can be layered on later without fighting the ink/white structure. [C 1.6, one family]
