# fire_slash breakdown (Workspace.study.fire_slash)

Source: `_study/study_5.json` (414 items: 311 ParticleEmitter, 38 Decal, 18 Part, 10 MeshPart, 6 SpecialMesh, 14 Attachment, 10 Model, 6 Folder, 1 PointLight; **0 Beams, 0 Trails, 0 scripts**), contact sheets `sheets/fire_slash_tex_1..4.png`, `sheets/fire_slash_mesh.png`.

Path shorthands used everywhere below:

- `W/` = `fire_slash.VFX.windup` (attachments `winds`, `smokgun`)
- `C/` = `fire_slash.VFX charge` (Part 6x6x6; attachments `floor`, `floor.floor part`, `floor.floor part.ground `, `floor.smok`, `wind`, `glow`, `specs`; child Part `Part`)
- `S/` = `fire_slash.slash.Part` (attachments `impact`, `slash`, `slash.winds`, `ground slash`, `ground slash.spec`; Parts `ground slash.smoke`, `slash parts.Part` x6)
- `M/` = `fire_slash.mesh` (Forge Start/End mesh models)
- `#n` = nth emitter of that name inside the same parent (dump order).
- Root pivot R = world (294.7, 2.5, 246.875) (= `fire_slash.VFX` and `S/` Part CFrame). Part/MeshPart CFrames in the dump are world; offsets below are `pos - R`.
- "eff fps" = frames / real lifetime for OneShot flipbooks (OneShot ignores FlipbookFramerate; real lifetime = Lifetime / TimeScale).
- Emit column: `nK` = EmitCount; `dl` = EmitDelay; `dur/rate` = EmitDuration + Rate (Forge: emitter runs for dur at Rate, so roughly rate x dur extra particles).
- Curve presets (`SZ-x`, `TR-x`) are quoted with all keys in section 4.

All 311 emitters are `Enabled=false` and driven by Emit attributes; numbers marked `±` are NumberSequence envelopes.

---

## 1. Structure

### 1.1 Organisation

| Beat | Particle container | Mesh container | Emitters | Mesh layers |
|---|---|---|---|---|
| A. Windup | `W/winds` (16), `W/smokgun` (11), both at ground level, rel (0,-2.95,+1.35/+1.65) | `M/windup.RunGrad`, `M/windup.Wind Decal` | 27 | 2 |
| B. Charge | `C/` root (15), `C/floor` (39), `C/floor.floor part` (6), `C/floor.floor part.ground ` (7), `C/floor.smok` (9), `C/wind` (8), `C/Part` (4), `C/glow` (4), `C/specs` (2); `C/PointLightCharge` | `M/charge.mesh.shockwave fire`, `.black tornado`, `.Mesh2`, `.grouped swirl.Start mesh`, `.grouped swirl.Swirl mesh` | 94 | 5 |
| C. Slash | `S/impact` (25), `S/slash` (13), `S/slash.winds` (3), `S/ground slash` (11), `S/ground slash.smoke` (11), `S/ground slash.spec` (27), `S/slash parts.Part` x5 (100) | `M/slash.Model` | 190 | 1 |

The three folders have no scripts and no inter-beat delay attributes; the runtime fires each beat as a unit (names give the order windup -> charge -> slash). Timings below are relative to each beat's own t=0.

Placement (rel to R):
- Charge Part `C/` sits at (0,0,+1.23); `C/floor` attachment at y -2.95 (ground), `C/floor.floor part` is a 10x0.01x10 flat Part at y -2.97 (a ground-plane Box spawner), `C/Part` is a 20x0.05x20 flat Part at y -2.785 (Disc/Surface spawner), `C/wind` at y -1.35, `C/specs` at y -2.675.
- `S/impact` attachment at z -2.05 (in front of caster); `S/slash` attachment rot (-1.7, 9.85, **14.85**) at (0.78,0.14,0); `S/ground slash` at (3.68,-2.945,-1.74) rot Y15; `S/ground slash.smoke` is a 1x0.05x10 strip Part on the ground rot Y15 (a line spawner for the ground scar); `S/ground slash.spec` rot Y20.
- `S/slash parts`: Part#1 (1x1x1, at R+(0.75,0.2,0), no emitters) plus five 1.5x10x1.5 / 1.5x8.025x1.5 segment Parts at (0,0,-10.48), (-2.13,7.93,-7.16), (-2.92,10.90,-0.38), (1.87,-6.97,-8.16), (2.55,-9.52,-1.61). They lie on a ~10.5-stud circle in a vertical plane tilted 15 deg about Z (x = -tan15 * y) — the same 15 deg as the `S/slash` attachment — covering the front half of a vertical full-circle slash from top (P4) through front (P2) to bottom (P6). Each segment holds 20 one-shot fire emitters; the segment's Box volume turns each emitter into a 10-stud line spawner.

### 1.2 Timeline (seconds, per beat)

**A. Windup** (all EmitDelay 0)
| t | event | source |
|---|---|---|
| 0.00 | 16 ground wind/ring bursts (n1-n8 each, life 0.3-1.3, sizes 0->14) | `W/winds.*` |
| 0.00 | ground smoke kick: billow/dust bursts sideways (dir Right/Left/Front/Back, speed 10-100, drag 2-10) | `W/smokgun.*` |
| 0.00-1.00 | dome mesh with HDR ring decal grows 2.6 -> 15.2 studs on the ground, decal 0.8->1 | `M/windup.RunGrad` (EffectDuration 1) |
| 0.00-0.80 | dome mesh with swirl decal grows 2.5 -> 20 studs, yaws -139 deg, Cubic/Sine Out | `M/windup.Wind Decal` (Duration 0.795) |
| ~1.5 | last smoke (`W/smokgun.Images/12302665387_2` life 0.92-1.54) gone | |

**B. Charge**
| t | event | source |
|---|---|---|
| 0.00 | glow stack: 3 soft glows + rainbow ring, life 0.5-1.6 | `C/glow.*` |
| 0.00 | 4 black "wipe" rings at t0 (Impact6122 x2, Impact131, Flame Circle Pop) | `C/floor.Impact6122#3/#4`, `C/floor.Impact131#2`, `C/floor.Flame Circle Pop` |
| 0.00-0.30 | core flicker: Star103/Fire33 (rate 30), flashstep x2 (rate 50/15), 0052 (rate 45, life 0.003 = 1-frame flash), Star121 sparks (rate 46) | `C/Star103`, `C/flashstep#1/#2`, `C/Images/0052`, `C/Star121`, `C/Fire33`, `C/Basic Flame Wisp#4` |
| 0.00-0.35 | fire licks off the 10x10 floor plane (rate 15-35) | `C/floor.floor part.*` |
| 0.00-0.40 | 3 neon shockwave rings (rate 8, each 0.25-0.35 s); 2 neon swirl meshes (rate 5, each 1 s); floor spinning crescents (`double sided`, `Glowy spec`), inner glow rings | `M/charge.mesh.shockwave fire`, `M/charge.mesh.grouped swirl.*`, `C/floor.double sided#1/#2`, `C/floor.Glowy spec`, `C/floor.Images/innerglowring#1/#2` |
| 0.00-0.50 | repeating floor pops: ~13 ring/impact flipbooks at rate 4-45, life 0.07-0.23 (a strobe of 4-20 rings per emitter) | `C/floor.*` (dur 0.5) |
| 0.00-0.50 | wind/water ring swirls rising, life 0.3-2 | `C/wind.*` |
| 0.00-0.50 | core sparks/line specs/flame wisps (Sphere shape, speed 15-60) | `C/OffCentered Spec 1`, `C/Line Spec 27`, `C/Abstract Fire Shrinking 4x4`, `C/Basic Flame Wisp#1-3`, `C/Blurred DS Fire`, `C/ParticleEmitter`, `C/Spike` |
| 0.00-0.94 | ground smoke ring (rate 3-13) | `C/floor.smok.*` |
| 0.00-1.30 | fire disc on 20x20 plane (rate 4-9) | `C/Part.*` |
| 0.00-1.5/2.0 | faint white tornado mesh twisting 131 deg | `M/charge.mesh.black tornado` |
| 0.00-2.50 | 3 bowl meshes with 16-decal fire-crack flipbook, random yaw, grow 4->28 | `M/charge.mesh.Mesh2` |
| 0.20 | ground scorch decals land (life 2-5 s) | `C/floor.floor part.ground .*` (dl 0.2) |
| 0.35-0.40 | second set of black wipe layers (after the strobe) | `C/floor.Impact6122#1/#2`, `.Smaller version impact` (dl 0.35), `.Impact131#1`, `.Billowing`, `.Glowing patchy flare` (dl 0.4) |
| ~5.2 | last scorch decal (`fade`, `Unfinished fade` life 5) gone | |
| (runtime) | PointLight #FF6629 Brightness 15 Range 10, Enabled=false (toggled by code) | `C/PointLightCharge` |

**C. Slash**
| t | event | source |
|---|---|---|
| 0.00-0.10 | impact frame: 1-frame pops (life 0.04-0.1) of star/shard/halftone/streak flipbooks at Br 5-25 + black lens/ring layers | `S/impact.*` |
| 0.00-0.35 | slash crescents (life 0.09-0.35, TimeScale 0.4 on one = 0.3 s real), VelocityPerpendicular with fixed Rotation + RotSpeed 300-600 | `S/slash.*` |
| 0.00-~1.45 | 100 one-shot fire flipbooks along the 5 arc segments (life 0.21-1.45) | `S/slash parts.Part.*` |
| 0.04-0.19 | delayed Circular Smack (life 0.15, 8->25 studs) — second hit pulse | `S/impact.Circular Smack#1` (dl 0.04) |
| 0.00-2.0 | sparks (n4-n25) fly out, hold opaque to 72% life | `S/slash.OffCentered*`, `S/impact.OffCentered Spec 1`, `S/ground slash.spec.*` |
| 0.00-2.0 | slash wind ghost crescents (LockedToPart, rot speed -170..-90) | `S/slash.winds.*` |
| 0.00-1.4 | faint white wrap mesh 19 -> 39.7 studs, re-oriented | `M/slash.Model` |
| 0.00-1.6/2.0 | ground scar sprites (hold opaque to 39% life) | `S/ground slash.slash/slash2/Beam Slash 1/Unfinished fade` |
| 0.00-2.6 | ground smoke along the scar strip | `S/ground slash.smoke.*` |
| 0.00-4/7 | long scorch: `crack` 4 s, `fade`/`wave` 7 s | `S/ground slash.crack/fade/wave` |

---

## 2. Particle roles

Abbreviations in tables: LE/Br/LI = LightEmission/Brightness/LightInfluence; spd = Speed; dr = Drag; acc = Acceleration; spr = SpreadAngle; dir = EmissionDirection; sh = Shape (Box/Volume/Outward unless noted); or = Orientation (FC FacingCamera, FCWU FacingCameraWorldUp, VPerp VelocityPerpendicular, VPar VelocityParallel); rot = Rotation; rs = RotSpeed; Z = ZOffset; L = LockedToPart; Sq = Squash; TS = TimeScale; VI = VelocityInheritance. Rows omit spd 0.001/dr 0/acc 0/spr 0/rs 0 when those are the values ("static").

### 2.1 Windup ground wind rings — `W/winds` (16)
All VPerp (flat on the ground, attachment at ground level), static (spd 0.001-0.003), LI mostly 1, LE mostly **0**, rot ±360.

| path | tex / look | flip, eff fps | emit | life | Size | Transp | Color | LE/Br/LI | motion / rot | Z |
|---|---|---|---|---|---|---|---|---|---|---|
| W/winds.OneSided Wind | 18356309922 faint ring, tufts on one side | - | n4 | 0.45-1.3 | 0:3±3 1:11±3 | TR-wind6: 0:0.694 0.131:0.775 0.25:0.819 0.339:0.85 0.414:0.875 1:1 | #FFF | 0/1/1 | spr12 | 0 |
| W/winds.Transparenct Blast 2 | 15846427306 near-invisible soft blast | - | n4 | 0.3-0.5 | 0:3±3 1:11±3 | TR-wind6 | #FFF | 0/1/1 | spr12 | 0 |
| W/winds.Wind Crescent 2 | 10316078099 two thin crescent arcs | - | n3 | 0.45-1.2 | 0:4±4 1:10±4 | 0:0.7±0.088 0.262:0.837±0.087 0.369:0.919±0.063 1:1 | #FFF | 0/1/1 | spd1-5 dr2 spr18 rs±40 | 0 |
| W/winds.Wind50 | 95524323490226 single bright crescent | - | n2 | 0.45-1.2 | 0:1±4 1:7±4 | 0:0.887±0.088 0.369:0.919±0.063 1:1 | #FFF | 0/1/1 | spr25 rs±40 | 0 |
| W/winds.Swirling InOut | 111209754502342 swirl rings in/out | 4x4, 12-36 | n4 | 0.45-1.3 | 0:3±3 1:11±3 | TR-wind6 | #FFF | 0/1/1 | spr12 | -0.01 |
| W/winds.Whole swirl | 17612139917 wind ring swirl | 4x4, 20-40 | n1 | 0.4-0.8 | 0:0±3 1:11±3 | 0:1 0.19:0.881 1:1 | #FFF | 0/1/1 | - | 0 |
| W/winds.Impact117 | 15333808121 radial fibre ring | - | n2 | 0.4-0.8 | 0:1±3 1:12±3 | 0:0.894±0.063 1:1 | #FFF | 1/1/1 | spr12 | 0 |
| W/winds.Impact131#1 | 13877773941 soft spiked aura | - | n6 | 0.45-1.3 | 0:4±4 1:11±4 | 0:1 0.116:0.913 1:1 | #FFF | 0/1/1 | spr17 | 0 |
| W/winds.Impact145 | 18765326355 brushed ring | - | n2 | 0.4-0.8 | 0:3±3 1:14±3 | 0:0.938±0.019 1:1 | #FFF | 1/1/1 | spr12 | 0 |
| W/winds.Impact131#2 | 13877773941 | - | n1 | 0.45-1.3 | 0:5 1:14 | 0:0.75 1:1 | **#7F7F7F** | 0/1/1 | - | 0 |
| W/winds.Impact158 | 14005262616 soft bubble disc | - | n1 | 0.45-1.3 | 0:5 1:12 | 0:0.769 0.2:0.844 1:1 | **#4F4F4F** | 0/1/1 | - | 0 |
| W/winds.tiny impact | 8048608283 small radial streaks | - | n6 | 0.5-1 (TS 0.9) | 0:0 0.066:3.29±1.74 0.264:5.59±1.72 1:9.59±1.68 | 0:0 0.124:0.4±0.037 0.31:0.731±0.033 0.463:0.881±0.027 1:1 | #585858 | 1/1/0.4 | spd0.034 dr2 spr15 | 0 |
| W/winds.winds | 11037291253 thin glowing ring w/ bright arc (black bg) | - | n6 | 0.35-1 | SZ-sm 3->11 ±3 (17 keys) | 0:0 0.116:0.381 0.306:0.688 0.532:0.856 0.686:0.925 1:1 | #4B4B4B | 1/1/0.2 | spr15 rs±20 | **1** |
| W/winds.swirl wind | 10859315454 thin twin arcs | - | n8 | 0.5-1 | 0:0.086±0.169 0.055:2.68±1.92 0.201:5.47±2.1 1:13.1±3.67 | 0:0.329 0.166:0.596±0.031 0.544:0.876±0.012 1:1 | #707070 | 1/**2**/0.55 | spd1-3 spr11 rs 20..100 | 0.5 |
| W/winds.water | 17006200673 bold swirl ring | 4x4, 13-32 | n3 | 0.5-1.2 | 0:0±3.31 0.333:6.06 0.667:8.89 1:10.8 (±3.31) | 0:0.837 1:0.925 | #FFF | 0.5/0.3/0 | spr28 rot±180 | 0 |
| W/winds.crescent wind | 73476400279473 crescent wind flipbook | 4x4, 21 (TS0.75) | n3 | 1 | SZ-out18 3->12 ±5 | 0:1 0.158:0.925 1:1 | #FFF | 0.3/1/0 | spr25 rot±180 rs±59.4 | 0 |

Why it works: 16 layers of white rings but every one starts at transparency 0.69-1.0 (ghosted) and colours are white or grey (#4B-#7F), so together they read as a pale pressure wave on the floor, not a light flash. Sizes all go from small (0-5) to ~11-14 with ±3-4 envelopes so 40+ rings never share a radius. Only 4 of 16 use LE 1 and those are dimmed by colour (#4B4B4B, #585858, #707070) or very high transparency (0.894-0.938). Spin is on the wind arcs only (rs ±20-100), never on the radial impact rings (rs 0) — radial textures don't show rotation, arcs do.

### 2.2 Windup smoke kick — `W/smokgun` (11)
All FC/FCWU, fast-out-with-heavy-drag. LE 0-0.6, low Br on grey smoke.

| path | tex / look | flip, fps | emit | life | Size | Transp | Color | LE/Br/LI | motion | or / rot | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| W/smokgun.Billowing360 | 15415212938 detailed billow 4x4 | 27-64 | n4 | 0.25-0.6 | 0:4±1 1:2±1 (shrinks) | 0:1 0.106:0.631 1:1 | 0:#939393 0.486:#5B5B5B 1:#939393 | 0/1/1 | spd10-30 dr2 spr(0,180) dir Right | FC rot±360 rs±100 | 0 |
| W/smokgun.Billowingsquashed | 15415212938 | 21-40 | n4 | 0.4-0.75 | 0:5±1 1:3±1 | 0:1 0.124:0.956 0.264:0.75±0.111 0.676:0.819±0.051 1:1 | same grey | 0/0.83/0 | spd15-40 dr3.5 | FC rot0 | 0 |
| W/smokgun.Basic 2x2 | 14050533905 soft puffs 2x2 | 5-10 | n7 | 0.4-0.75 | 0:2±1 1:5±1 | TR-smokeEnv | same grey | 0.3/0.83/0 | spd15-40 dr3 acc(0,-5,0) | FC rot±360 | 0 |
| W/smokgun.Bright Smoke Wisp Fading 4x4 | 120188644844118 sparse bright wisps | 23-53 | n2 | 0.3-0.7 | 0:2±1 1:10±1 | TR-smokeEnv | same grey | 0.6/1/0 | spd1-100 dr10 acc(0,15,0) | FC | 0 |
| W/smokgun.smoke impact | 14538969234 spiky smoke ring | - | n3 | 0.7-1.2 | SZ-sm 6->13 ±4 | 0:0.712±0.1 0.281:0.863±0.056 0.477:0.906±0.044 1:1 | #FFF | 0/0.75/0 | static | **VPerp** rot 0..360 | 0 |
| W/smokgun.black smoke | 116535655897049 dense soft grey | - | n5 | 0.15-0.75 (TS0.7) | 0:3±3 1:8±3 | 0:0.931 1:0.938 | #434343 | 0.3/0.5/0 | spd15-70 dr4.5 dir Front sh InAndOut | FC rot±25 rs±15 | 2 |
| W/smokgun.smok | 116535655897049 | - | n5 | 0.35-0.6 (TS0.7) | ease-out 0:0±1.7 0.1:2.4 0.2:3.58 0.3:4.13 0.4:4.41 0.5:4.55 ... 1:4.67 | 0:0.781 0.063:0.875 0.12:0.925 1:1 | 0:#7D7D7D 1:#414141 | 0.3/1/0.85 | spd19-73 dr6 dir Left | FC rot±25 rs±13.5 | 0.1 |
| W/smokgun.dust | 131667932715858 fine grain scatter | - | n10 | 0.56-1.33 | ease-out 2.22->5.56 (12 keys) | 0:0.294 0.057:0.563 0.13:0.756 0.2:0.85 0.26:0.906 1:1 | #444444 | 0.3/**5**/0 | spd19-80 dr2.7 spr360 Sq 0->-0.015 | FCWU rot±15 rs±4.5 | 1 |
| W/smokgun.fast | 15415212938 | 23-40 (TS0.85) | n4 | 0.4-0.7 | 0:2±3 1:12±3 | 0:0 0.095:0.533 0.197:0.741 0.323:0.843 0.497:0.924 0.696:0.97 0.896:1 1:1 | #FFF | 0/0.4/0 | spd20-80 dr7 spr360 dir Back | FC rot±360 | 3 |
| W/smokgun.big | 8527116276 large fluffy puff | - | n2 | 0.35-0.75 | SZ-sm 3->12 ±3 | 0:0.381 0.107:0.65 0.205:0.788 0.308:0.869 0.414:0.913 0.499:0.919 0.599:0.939 0.696:0.955 0.798:0.972 0.897:0.98 1:1 | #616161 | 0/**15**/0.75 | spd20-80 dr10 acc(0,-5,0) | FC | 2 |
| W/smokgun.Images/12302665387_2 | 8527116276 | - | n3 | 0.92-1.54 | 0:0 0.089:3.23 0.222:5.89 0.374:7.85 0.536:9.7 0.76:11.1 1:12.2 (±0.41) | 0:0.175 0.059:0.612 0.111:0.8 0.168:0.9 0.229:0.956 1:1 | #616161 | 0/15/0.75 | spd0.65-65 dr5 acc(0,-10.5,0) | FCWU | 2 |

Why it works: speed 10-100 with Drag 2-10 gives a hard kick then a stall (smoke "punches" sideways out of the stance and hangs). Smoke is coloured mid-grey with a darker middle in the ColorSequence (#939393 -> #5B5B5B -> #939393), so each puff darkens through mid-life. `big` uses Brightness 15 with colour #616161 and LightInfluence 0.75: lit by the scene, so it is grey in shadow and bright under the fire light, not self-lit. Smoke transparency curves start at 0.17-0.38 and are >0.85 by 20-30% life (fast first fade, long faint tail).

### 2.3 Charge core flicker and sparks — `C/` root (15)
| path | tex / look | flip, fps | emit | life | Size | Transp | Color | LE/Br/LI | motion | or / rot | Z / Sq |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C/Star103 | 13948669435 4-point star w/ chromatic edge | - | n1 dur0.3 rate30 | 0.04-0.05 | 0:0.5±1.5 1:1±1.5 | TR-opaque | #FF5623 | 0/15/0 | static | FC rot±360 | 2 |
| C/flashstep#1 | 11762072190 vertical streaky smear | - | n5 dur0.3 rate50 | **0.03** | 0:3±2 1:3±2 | 0:0 0.648:0.279 1:1 | **#000000** | **-3**/0/0 | spd0.224 dr15 dir Bottom | VPar rot-90 rs±2 | 3 / Sq 0:3 1:0.9 |
| C/flashstep#2 | 11762072190 | - | n5 dur0.3 rate15 | 0.03 | 0:3±2 1:3±2 | same | #FF4E22 | 0/5/0 | same | VPar rot-90 | 3 / Sq 3->0.9 |
| C/Images/0052 | 14221498728 clean 4-point star | - | n1 dur0.3 rate45 | **0.003-0.004** | 0:3 1:3 | TR-opaque | #FF4719 | 0/15/0 | spd1.25 | FC | 0 / Sq 0±3 |
| C/Star121 | 8905832887 small 4-point star | - | n3 dur0.3 rate46 | 0.06-0.09 | 0:0.4±1.5 1:0.4±1.5 | TR-opaque | #FF4D21 | 0/10/0 | spd50-100 spr360 | FC rot±360 | 2 |
| C/Fire33 | 16860226897 fire burst 4x4 | 320-400 | n1 dur0.3 rate30 | 0.04-0.05 | 0:0.5±1.5 1:1±1.5 | TR-opaque | #FF5623 | 0/15/0 | static | FC | 0 |
| C/OffCentered Spec 1 | 15419184068 off-centre dot | - | n5 dur0.5 rate45 | 0.08-0.2 | 0:1±1.5 1:3±1.5 | TR-opaque | 0:#FF7D26 1:#FF3F1D | 0/15/0 | spd1-15 spr360 | FC rot±360 rs±400 | 2 |
| C/Line Spec 27 | 11724383572 soft vertical line (black bg) | - | n5 dur0.5 rate25 | 0.09-0.4 | 0.3 const | TR-ease15 | 0:#FF7D26 1:#FF3F1D | **1**/15/0 | spd20-60 dr2 sh Sphere | VPar rot90 | 0.5 / Sq 1 |
| C/Abstract Fire Shrinking 4x4 | 112211056852497 fire clumps shrinking | 40-178 | n3 dur0.5 rate15 | 0.09-0.4 | 0.3 const | TR-ease15 | **#000000** | 0/15/0 | spd20-60 dr2 Sphere | FC rot90 | 0 |
| C/Basic Flame Wisp#1 | 16504098653 flame wisp 4x4 | 40-178 | n3 dur0.5 rate10 | 0.09-0.4 | 0.3 const | TR-ease15 | **#000000** | 0/15/0 | spd20-60 dr2 Sphere | FC rot90 | 0 |
| C/Basic Flame Wisp#2 | 16504098653 | 40-178 | n3 dur0.5 rate15 | 0.09-0.4 | 0.5±0.3 | TR-ease15 | #FF612C | 0/15/0 | spd15-40 dr2 Sphere | VPar rot90 | 0.3 |
| C/Blurred DS Fire | 13745021655 shaded lava blobs | 40-178 | n3 dur0.5 rate15 | 0.09-0.4 | 0.5±0.3 | TR-ease15 | #FF612C | 0/15/0 | spd15-40 dr2 Sphere | VPar rot90 | 0.3 |
| C/Basic Flame Wisp#3 | 16504098653 | - (life 0.003) | n1 dur0.3 rate45 | 0.003-0.004 | 3 const | TR-opaque | #FF4719 | 0/15/0 | spd1.25 | FC | 0 / Sq 0±3 |
| C/ParticleEmitter | 13869207552 clean 4-point star | - | n1 dur0.5 rate50 | 0.05-0.1 | 0:0 0.098:13.3±2.81 0.172:6.42±2.62 0.318:2.11±1.62 0.429:0.687±0.687 1:0 | TR-opaque | #FF4C15 | 0/15/0 | sh **Cylinder** spr360 | FC | 0 / Sq 0±2.66 -> 0±3 |
| C/Spike | 124474405570737 radial spike burst 4x4 | 80-200 (TS0.5) | n3 dur0.5 rate12 | 0.08-0.2 | SZ-lin10 3->8 ±2 | 0:1 0.256:0 0.579:0 1:1 | #FF3F19 | **-7**/**40**/0 | dr7.2 | FCWU | 0.5 / Sq 0±1 |

Why it works: the "charging" read is a strobe, not a glow. Most of these live 0.003-0.1 s and are emitted at rate 30-50 for 0.3-0.5 s, so every frame shows a different star/flame silhouette at a random size and Squash (`Sq 0±3` gives each flash its own aspect ratio). They are **fully opaque** (TR 0:0 1:0) because at 1-6 frames of life a fade would never be seen. Dark twins exist for the bright ones: black `flashstep#1` (LE -3) under orange `flashstep#2`, black `Abstract Fire Shrinking`/`Basic Flame Wisp#1` under orange `Basic Flame Wisp#2`/`Blurred DS Fire` (same speed, same TR curve), so the flicker has black and orange fragments interleaved.

### 2.4 Charge floor bright rings (strobe) — `C/floor` (17 of 39)
All VPerp on the ground attachment, static, LI 0. Size preset SZ-out17 (expo-out, 97% of growth by t=0.4).

| path | tex / look | flip, fps | emit | life | Size | Transp | Color | LE/Br | rot / Z |
|---|---|---|---|---|---|---|---|---|---|
| C/floor.Circular Smack#1 | 18140248952 square-to-ring pop | 80 | n1 dur0.5 rate8 | 0.2 | SZ-out17 5->12 | TR-opaque | #FF5521 | 0/6 | ±360 / 0.2 |
| C/floor.Cartoony Shards Impact | 131725470525741 cartoon shard burst | 178-229 | n2 dur0.5 rate12 | 0.07-0.09 | SZ-out17 5->12 ±3 | TR-opaque | #FF5521 | 0/6 | / 0.4 |
| C/floor.Circle Radial Fading | 95508558639642 disc->thin ring (black bg) | 160 | n1 dur0.5 rate4 | 0.1 | SZ-out18 1->14 ±3 | TR-opaque | #FF5521 | 1/3 | / 0 |
| C/floor.Full short impact | 115475105765006 starburst | 160 | n1 dur0.5 rate4 | 0.1 | SZ-out18 1->14 ±3 | TR-opaque | #FF5521 | 1/3 | / 0.1 |
| C/floor.Fixed circle impact | 134557993252093 circle w/ slash marks | 80-107 | n1 dur0.5 rate4 | 0.15-0.2 | SZ-out18 1->13 ±2 | 0:0 0.497:0 0.649:0.55±0.45 1:1 | #FF4F23 | 1/4 | / -0.001 |
| C/floor.Downwards Impact | 129378836572027 downward impact splats | 178-229 | n5 dur0.5 **rate45** | 0.07-0.09 | SZ-out17 5->12 ±3 | TR-opaque | **0:#000000 1:#FF5521** | 0/10 | / 0.1 |
| C/floor.Impact1 | 16879949189 radial spark burst | 178-229 | n5 dur0.5 rate25 | 0.07-0.09 | SZ-out17 5->12 ±3 | TR-opaque | 0:#FF3C15 0.349:#FF3613 0.682:#090201 1:#000000 | 0/25 | / 0.1 |
| C/floor.Circ | 17555831692 thick ring -> thin | 80 | n1 dur0.5 rate7.5 | 0.2 | 0:0±5 ... 1:15±5 (18 keys, near-linear) | TR-opaque | #71290C | 0/20 | / 0 |
| C/floor.Images/2355 | 13189666095 ring fragments | 80 | n1 dur0.5 rate7.5 | 0.2 | 0:10±5 1:15±5 | TR-opaque | #FF5E1E | **-1**/15 | / 0.1 |
| C/floor.Circle10 | 16877901430 brushed circle | 160 | n1 dur0.5 rate5 | 0.1 | SZ-out18 1->14 ±3 | TR-opaque | #FF5521 | 0/3 | / 1 |
| C/floor.Circle2 | 16877839414 thin ring | 160 | n1 dur0.5 rate8 | 0.1 | SZ-out18 5->18 ±3 | TR-opaque | #FF5521 | 0/3 | / 1 |
| C/floor.Circular Smack#2 | 18140248952 | 160-229 | n2 dur0.5 rate8 | 0.07-0.1 | SZ-out17 1->5 **±15** | TR-opaque | #FF5521 | 0/6 | spr12 / 0.2 |
| C/floor.Circular Smack#3 | 18140248952 | 80 | n1 dur0.5 rate8 | 0.2 | SZ-out18 5->18 | TR-opaque | #FF5521 | 0/15 | / -0.001 |
| C/floor.impactcircle | 13756937454 ring of radial fibres | - | n5 dur0.5 rate20 | 0.1-0.2 | 0:0±5 1:15±5 | 0:0 0.112:0.037±0.037 0.238:0.275±0.075 0.369:0.825±0.106 0.572:0.941±0.059 1:1 | #FF4810 | 0/15 | spr15 / 0 |
| C/floor.Glowy spec | 17826438728 glowy crescent slivers | 27-53 | n5 dur0.4 rate5 | 0.3-0.6 | 0:5±5 1:15±5 | TR-opaque | #FF4A1D | **-1**/15 | rot0 **rs700** dr7.6 dir Bottom / 0 |
| C/floor.double sided#1 | 17085222506 thin crescent slivers | 107 | n2 dur0.4 rate4 | 0.15 | 0:0±4 ... 1:12±4 (19 keys) | TR-dbl | #FF5015 | **-2**/15 | **rs-1000** dr15 / 0.1 |
| C/floor.double sided#2 | 17085222506 | 32-46 | n4 dur0.4 rate4 | 0.35-0.5 | 0:5±5 1:16±5 | TR-dbl | #FF6B26 | -2/10 | rs-500 dir Bottom / 0.1 |

Why it works: 17 different ring/burst flipbooks fire 4-45 times per second for 0.5 s, each living 0.07-0.2 s and playing 16 frames in that time (80-229 fps), so the floor shows a new ring shape, radius (±3-15 envelopes) and rotation (±360) every frame. With LE 0-1 and Brightness 3-25 on saturated orange (#FF5521 family) the rings stay orange instead of blowing out. Spin is used only on crescent textures (`Glowy spec` rs 700, `double sided` rs -500/-1000) where it reads as a vortex; the radial rings get only a random static rotation.

### 2.5 Charge floor dark layers — `C/floor` (17 of 39, colour #000000 or "68"/FinalWindTest black)
All VPerp, static, colour **#000000**.

| path | tex | flip, fps | emit | life | Size | Transp | LE/Br/LI | Z |
|---|---|---|---|---|---|---|---|---|
| C/floor.68 | 12402897209 disc w/ soft inner rays | - | n1 dur0.5 rate7 | 0.15-0.2 | SZ-out18 3->14 ±2 | 0:0 0.294:0.131 1:1 | 0.2/1/1 | 0 |
| C/floor.Glass Impact | 76161015334698 sparse glass bits | 80-107 | n1 dur0.5 rate7 | 0.15-0.2 | SZ-out18 3->15 ±2 | 0:0 0.294:0.131 1:1 | 0.2/1/1 | 1 |
| C/floor.Filled hollow impact | 71119868215891 filled->hollow ring | 80-107 | n1 dur0.5 rate7 | 0.15-0.2 | SZ-out18 3->16 ±2 | TR-delayed: 0:1 0.092:1 0.102:0.894 0.304:0.462 1:1 | 0.2/1/1 | 0 |
| C/floor.Flower Shockwave | 79338909305152 flower-shaped shock 4x4 | 80-107 | n1 dur0.5 rate7 | 0.15-0.2 | SZ-out18 3->14 ±2 | 0:0.444 1:1 | 0.9/1/1 | 0 |
| C/floor.Images/FinalWindTest | 14850595833 wind brush ring | - | n1 dur0.5 rate7.5 | 0.23 | 0:5.88 1:14.7 | 0:0 1:1 | 0/20/0 | 0.1 |
| C/floor.Impact6122#1 | 115257157082446 small burst 4x4 | 23 | n2 **dl0.35** | 0.7 | SZ-out18 3->15 ±2 | 0:0.262 1:1 | 0.6/1/1 | 0 |
| C/floor.Impact6122#2 | same | 13-20 | n2 dl0.35 | 0.8-1.2 | SZ-out17 1->6 ±5 | 0:0.262 1:1 | 0.5/12/0 | 0 |
| C/floor.Smaller version impact | 120127136579962 radial impact | 8 | n1 dl0.35 | 2 | SZ-out18 3->15 ±2 | 0:0.262 1:1 | 0.6/1/1 | 0 |
| C/floor.Impact131#1 | 13877773941 spiked aura | - | n4 dl0.4 | 0.7-1.1 | SZ-out17 3->10 ±4 | 0:0.262 1:1 | 0.6/1/1 | 0 |
| C/floor.Billowing | 15415212938 billow | 15-23 | n1 dl0.4 | 0.7-1.1 | SZ-out18 3->12 | 0:0.262 1:1 | 0.7/1/1 | 0 |
| C/floor.Glowing patchy flare | 73009616231200 patchy flare ring | 15-23 | n1 dl0.4 | 0.7-1.1 | SZ-out18 3->12 | 0:0.262 1:1 | 0.7/1/1 | 0 |
| C/floor.Impact6122#3 / #4 | as #1 / #2 | | n2 (t0) | | | | | |
| C/floor.Impact131#2 | as #1 | | n4 (t0) | | | | | |
| C/floor.Flame Circle Pop | 109920824813240 flame ring pop | 23 | n2 | 0.7 | SZ-out18 3->15 ±2 | 0:0.262 1:1 | 0.6/1/1 | 0 |
| C/floor.Images/innerglowring#1 | 13580366694 inner-glow ring | - | n1 dur0.4 rate5 | 0.5 | SZ-lin10 1->18 | 0:0.306 1:1 | 0/1/0 | 0.1 |
| C/floor.Images/innerglowring#2 | 13580366694 | - | n1 dur0.4 rate5 | 0.5 | SZ-lin10 1->14 | 0:0.306 1:1 | 0.4/1/0 (FC) | 0.1 |

Why it works: half of the floor emitters are black copies of ring textures, so the charge floor reads as orange fire rings cut by expanding dark rings — contrast instead of more light. LE 0.2-0.9 on black makes the dark layer only partly opaque (the additive share of black adds nothing), so a black ring at LE 0.6 darkens about 40% as much as at LE 0: a tunable "shadow strength" knob. Delayed sets (dl 0.35/0.4) land as the 0.5 s strobe ends, so the floor darkens and smokes out after the bright part. Starting transparency 0.262 then a linear fade over 0.7-2 s makes them the long tail (the bright rings are all gone after 0.7 s).

### 2.6 Charge floor glow, licks, embers — `C/floor` remainder + `C/floor.floor part` + `C/Part`
| path | tex / look | flip, fps | emit | life | Size | Transp | Color | LE/Br | motion | or | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C/floor.Glow particle | 6673021984 soft glow blob | - | n1 | 0.4 | SZ-out18 1->14 ±3 | 0:0 0.413:0.113 0.621:0.306 0.779:0.512 0.905:0.712 1:1 | #FF5521 | 0/3 | static | VPerp | 0 |
| C/floor.ParticleEmitter#1 | 15072761142 faint smoke tufts | 32 | n1 dur0.5 rate20 | 0.5 | 0:2±2 ... 1:4±2 (17 keys) | 0:0.944 0.269:0.563±0.2 0.718:0.356±0.188 1:1 (fade-**in**) | #FF3B0A | 0/2 | spd10-30 dr1.3 acc(0,2,0) spr360 dir Front | FC **L** | 0 |
| C/floor.ParticleEmitter#2 | 16867342570 bright flame splats | 21-40 | n1 dur0.5 rate20 | 0.4-0.76 | 0:2±1 ... 1:3±1 | 0:0.721±0.056 1:1 | #FF320E | 0/1 | spd10-40 dr1.5 acc(0,4.4,0) | FC **L** | 0 |
| C/floor.Images/-_fire_00000 | 118323587821210 8x8 fire | 75-320 | n5 dur0.5 rate18 | 0.2-0.85 | 0:2 1:1 | TR-opaque | 0:#FF6721 1:#FF3B14 | 0/15 | spd15-80 dr6 acc(0,60,0) spr70 | VPar rot90 | -1 |
| C/floor.floor part.Images/-_fire_00000 | same | 64-116 | n5 dur0.35 rate35 | 0.55-1 | 0:2 1:1 | TR-opaque | same | 0/15 | same | VPar rot90 | -1 |
| C/floor.floor part.Images/171443688123846323 | 17334135713 tiny soft speck | - | n6 dur0.35 rate25 | 0.2-0.6 | 2.5±1 const | 0:0 0.783:0 1:1 | #FF6D2A | **-3**/15 | spd15-40 dr3 acc(0,50,0) spr90 | FC rs±400 | 0 |
| C/floor.floor part.Fire45 | 16860419961 fire 4x4 | 13-46 | n6 dur0.35 rate35 | 0.35-1.2 | 0:1.5±1 1:0.5±1 | TR-hold3 | #DA411B | **-1**/15 | spd20-70 dr3 acc(0,80,0) spr(0,180) dir Right | VPar | 0 |
| C/floor.floor part.Blurred DS Fire | 13745021655 | 19-64 | n2 dur0.35 rate20 | 0.25-0.85 | 0:1.5±1 1:0.5±1 | TR-hold3 | #DA411B | -1/15 | same | FC rot±360 | 0 |
| C/floor.floor part.Basic Flame Wisp | 16504098653 | 13-46 | n3 dur0.35 rate15 | 0.35-1.2 | 0:1.5±1 1:0.5±1 | TR-hold3 | #DA411B | -1/15 | spr(40,180) | VPar | 0 |
| C/floor.floor part.Images/138209242993782_g | 74091341996632 flame splats 4x4 | 27-80 | n1 dur0.35 rate35 | 0.2-0.6 | 0:1.5±1 1:0.5±1 | TR-opaque | #FF491C | -3/15 | spd45-80 dr3 acc(0,70,0) spr45 | FC rs±400 | 0 |
| C/Part.Fire124 | 109839180247874 fire 4x4 | 21-46 | n3 dur1.3 rate9 | 0.35-0.75 | SZ-out17 1->2 ±2 | 0:0 0.601:0 0.773:0.544±0.456 1:1 | 0:#FF6721 1:#FF3B14 | 0/15 | dr6 spr70 sh **Disc/Surface** | FC | -1 |
| C/Part.Fire36 | 16860267787 fire 4x4 | 21-40 | n1 dur1.3 rate5 | 0.4-0.75 | SZ-out17 1->3 ±2 | 0:0 0.791:0 0.864:0.494±0.494 1:1 | 0:#FF4F1A 1:#FF4208 | 0.6/5 | spd1-3 Disc/Surface | FCWU | 1 |
| C/Part.Fire53 | 16860479669 fire 8x8 | 64 | n1 dur1.3 rate4 | 1 | SZ-out17 2->4 ±3 | 0:0 0.834:0 1:1 | #FF661A | 0.4/5 | spd1-8 Disc/Surface | FC | 1 |
| C/Part.Fire8 | 16845391847 fire 4x4 | 21-40 | n1 dur1.3 rate8 | 0.4-0.75 | 0:1±2 1:2±2 | 0:0 0.834:0 1:1 | 0:#FF4F1A 1:#FF4208 | 0.6/5 | spd1-3 spr45 Disc/Surface | VPar rot-90 | 1 |

Why it works: fire is flipbook fire (16 or 64 frames), opaque until 60-83% of life, then dies with a randomised fade (`±0.456`/`±0.494` envelope on the fade key), so each lick vanishes at a different moment. Vertical acceleration 50-80 with drag 3-6 gives flames that leap and hang. Embers/licks use negative LE (-1/-3) with Br 15: dense saturated orange that stays orange over bright floor rings.

### 2.7 Charge glow stack — `C/glow` (4)
| path | tex / look | emit | life | Size | Transp | Color | LE/Br | or / rs | Z |
|---|---|---|---|---|---|---|---|---|---|
| C/glow.Glow particle | 6673021984 soft small glow | n1 | 1.3 | SZ-glow 3->18 | TR-glow | #FF672B | 0/15 | FC | -0.5 |
| C/glow.Images/glowywater | 16924846577 glowy water blobs 4x4 (18-27 fps) | n1 | 0.6-0.9 | SZ-glow 5->22 | TR-glow | #FF672B | 0/15 | FC | -1 |
| C/glow.Images/15501971863_2 | 83444000118004 rainbow (chromatic) soft ring | n1 | 1.6 | SZ-glow 5->15 | 0:0.737 1:1 | #FFF | 0/1 | FC rs45 | -0.9 |
| C/glow.Images/HalftoneCircleFade (1) | 100891384330215 halftone dot disc | n1 | 0.5 | SZ-glow 3->18 | TR-glow | #FF672B | 1/15 | FC | 0 |

Why it works: the glow is LE **0** at Br 15 (an opaque-blended bright orange), pushed behind everything with ZOffset -0.5 to -1. Glow = 1 emitted particle growing 3->22 over 0.5-1.6 s with a near-linear fade, so it never pulses. The halftone texture gives the glow a printed/comic edge instead of a smooth gaussian; the faint rainbow ring (0.737 start) adds a lens-like fringe.

### 2.8 Ground scorch decals — `C/floor.floor part.ground ` (7) and `S/ground slash` (7)
All VPerp flat sprites on the ground, static, long life, colour mostly **#000000**.

| path | tex / look | flip, fps | emit | life | Size | Transp | Color | LE/Br | Sq | rot |
|---|---|---|---|---|---|---|---|---|---|---|
| C/...ground .crack | 99911247720869 lightning-crack star | - | n1 dl0.2 | 2 | 10.3 const | 0:0.563 0.72:0.712 1:1 | #000 | 0.4/1 | - | 0 |
| C/...ground .fade | 17137667240 burnt splat erode 4x4 | **3.2** | n1 dl0.2 | 5 | 10.4 | TR-sqrt | #000 | 0.5/0 | - | ±360 |
| C/...ground .slow fade | 99197004872210 grunge wave splat | - | n1 dl0.2 | 4 | 10.4 | TR-sqrt | #000 | 0.45/0 | - | ±360 |
| C/...ground .Ground35 | 133348460606413 ground debris splats 4x4 | 4 | n1 dl0.2 | 4 | 13.3 | 0:0.619 0.1:0.415 0.2:0.563 ... (TR-sqrt from 0.1) | #000 | 0.3/0 | - | ±360 |
| C/...ground .Unfinished fade | 13452273491 burnt splat erode 4x4 | 3.2 | n1 dl0.2 | 5 | 10.6 | 0:0 0.733:0.55 1:1 | #000 | 0.65/1 | - | 0 |
| C/...ground .Images/Crack2 | 11155929795 radial crack disc | - | n1 dl0.2 | 4 | 20 | 0:1 0.043:0.794 0.085:0.837 0.218:0.913 1:1 | #000 | 0/0.3 | - | ±360 |
| C/...ground .Images/crackFlipbook | 112473829465298 8x8 crack growth | 15 | n1 dl0.2 | 4.25 | 20 | 0:0.356 1:1 | #000 | 0/2 | - | ±360 |
| S/ground slash.slash | 12991508490 black-edged slash scar | - | n1 | 2 | 6.04 | TR-ground | #000 | 0.3/1/LI1 | 1 | 0 |
| S/ground slash.slash2 | 13821091893 white torn slash | - | n1 | 1.6 | 3 | TR-ground | #FF4925 | 0/5 | **2.3** | 0 |
| S/ground slash.Beam Slash 1 | 132896267631926 torn slash w/ black rim | - | n1 | 1.6 | 1.5 | TR-ground | #FF3911 | **3**/5 | **3** | 0 |
| S/ground slash.Unfinished fade | 13452273491 | 8 | n1 | 2 | 7.55 | TR-ground | #000 | 0.3/1/LI1 | 1 | 0 |
| S/ground slash.fade | 17137667240 | **2.3** | n1 | **7** | 6.04 | TR-sqrt | #FFF | 0.65/**0** | 2 | 0 |
| S/ground slash.wave | 99197004872210 | - | n1 | 7 | 6.04 | TR-sqrt | #FFF | 0.8/0 | 2 | 0 |
| S/ground slash.crack | 99911247720869 | - | n1 | 4 | 6.04 | 0:0.563 0.72:0.712 1:1 | #000 | 0.9/1 | 2 | 0 |

Why it works: the ground mark is a stack of 5-7 black textures at slightly different sizes (6-20) and lifetimes (1.6-7 s), so it erodes in stages instead of one fade. Brightness 0 (`fade`, `wave`) zeroes the colour regardless of #FFF: a scorch made from the texture alpha only. Flipbooks at 2.3-4 fps over 4-7 s are "erosion" animations (the burn mark eats away), not motion. The orange core of the ground slash (`slash2` Sq 2.3, `Beam Slash 1` Sq 3, LE 3) is long and thin via Squash on a sprite that is otherwise square, held opaque to 39% life (TR-ground).

### 2.9 Charge and windup smoke — `C/floor.smok` (9)
| path | tex | flip, fps | emit | life | Size | Transp | Color | LE/Br | motion | Z |
|---|---|---|---|---|---|---|---|---|---|---|
| C/floor.smok.darksmoke#1 | 116535655897049 | - | n8 dur0.94 rate13.4 | 0.6-1.48 (TS0.7) | ease-out 3->5 (20 keys) | 0:0.769 1:1 | #434343 | 0.3/0.5 | spd15-52 dr2.23 spr(0,180) InAndOut, rot±25 rs±10 | 2 |
| C/floor.smok.Billowing#1 | 15415212938 | 11-26 | n5 dur0.94 rate13.4 | 0.6-1.48 (TS0.7) | ease-in shrink 6->3 ±2 | 0:0.769 1:0.938 | #434343 | 0.3/0.85 | same | 2 |
| C/floor.smok.Billowing#2 | 15415212938 | 11-26 | n5 dur0.94 rate2.98 | same | 6->3 ±2 | 0:1 0.143:0.75 1:1 | 0:#C2C2C2 0.484:#8B8B8B 1:#C2C2C2 | 0/0.76 | same, rot 0 | 0 |
| C/floor.smok.darksmoke#2 | 116535655897049 | - | n4 dur0.94 rate5.96 | same | 3->5 | 0:0.869 1:1 | **#63180E** (dark red) | 0.1/0.2 | same | 2 |
| C/floor.smok.fast | 15415212938 | 17-30 | n4 dur0.94 rate5.2 | 0.54-0.94 (TS0.85) | 0:2±3 1:12±3 | 0:0 0.095:0.533 ... 1:1 | #FFF | 0/0.4 | spd15-60 dr3 spr360 dir Back | 3 |
| C/floor.smok.big | 8527116276 | - | n2 dur0.94 rate5.2 | 0.47-1.01 | SZ-sm 3->12 ±3 | as W big | #616161 | 0/15/LI0.75 | dr2.23 acc(0,-2.77,0) | 2 |
| C/floor.smok.Basic 2x2 | 14050533905 | 4-7 | n7 dur0.94 rate0 | 0.54-1.01 | 0:2±1 1:5±1 | TR-smokeEnv | grey 3-key | 0.3/0.83 | spd11-30 dr2.23 | 0 |
| C/floor.smok.Images/12302665387_2 | 8527116276 | - | n3 dur0.94 rate8.9 | 1.24-2.06 | as W version | as W | #616161 | 0/15/0.75 | dr3.73 acc(0,-5.8,0) | 2 (FCWU) |
| C/floor.smok.Grey Smoke 6 | 80330286700273 grey 4x4 | 9-30 | n7 dur0.94 rate5.96 | 0.54-1.75 | ease-in 4->10 ±2 (18 keys) | 0:0.844±0.075 0.611:0.844±0.075 0.811:0.938±0.056 1:1 | #939393 | 0.3/0.83 | spd22-52 dr1.49 | 0 |

Why it works: the smoke is an outward ring (dir Front, spread (0,180) = flat disc of directions, InAndOut) launched at 15-60 studs/s and stopped by drag 2-3, giving a ground-hugging shockwave of smoke, not a column. One of the four smoke layers is dark red (#63180E, Br 0.2) so the smoke near the fire is tinted. ZOffset 2-3 on dark/fast smoke puts it in front of the floor rings.

### 2.10 Charge wind — `C/wind` (8)
All VPerp at y -1.35, static (except `impact` spd ±12).

| path | tex / look | flip, fps | emit | life | Size | Transp | Color | LE/Br | rot/rs |
|---|---|---|---|---|---|---|---|---|---|
| C/wind.Images/glowyflipbook2 | 17511047347 glowy swirl ring flipbook | 16-53 | n2 dur0.5 rate20 | 0.3-1 | SZ-glow 1->15 ±5 | 0:0.569 0.318:0.844 1:1 | #FFF | 0/1/LI1 | spr36 rs±300 |
| C/wind.17 | 18356099314 radial-streak ring | - | n2 dur0.5 rate6.9 | 1.8-2 | 0:0 0.1:13.4 0.2:20.3 0.3:23.6 0.4:25.2 0.5:26.0 0.6:26.5 0.7:26.7 ... 1:26.8 | 0:0 0.002:0.102 0.009:0.203 0.023:0.303 0.044:0.4 0.074:0.493 0.114:0.578 0.163:0.653 0.222:0.715 0.286:0.765 0.354:0.803 0.425:0.832 0.496:0.855 0.569:0.873 0.787:0.921 0.859:0.941 0.93:0.967 1:1 | #B4B4B4 | 1/**0.1** | rs12.5 Inward |
| C/wind.Impact289 | 73649245182561 broken ring loops 4x4 | 8-20 | n2 dur0.5 rate4 | 0.8-2 | 0:0 0.098:10.1 0.27:19.2 0.5:23.9 0.74:26.2 1:26.9 | 0:0.579 0.095:0.746 0.197:0.863 0.333:0.929 0.697:0.975 1:1 | #FFF | 0.7/0.3 | dr7 dir Bottom rs±300 |
| C/wind.impact | 131070767868542 impact arc fragments 4x4 | 8-32 | n5 dur0.5 rate10 | 0.5-2 | 0:0 0.1:12.5 0.2:18.4 0.3:21.1 0.4:22.4 0.5:23.1 0.6:23.5 0.7:23.7 ... 1:23.8 (±4.32) | 0:0.349 ... 1:1 (18 keys, ease-in) | #FFF | 1/**0.01** | spd±12 dr2 rs±25 |
| C/wind.water crescent | 73476400279473 | 11-27 (TS0.75) | n4 dur0.5 rate9 | 0.6-1.5 | SZ-out17 8->27 ±4 | 0:0.919 1:1 | #C6C6C6 | 1/1 | rot±180 rs±60 |
| C/wind.waterpool | 17006200673 | 23-32 | n3 dur0.5 rate8 | 0.5-0.7 | ease-out 5->25 ±3 (20 keys) | 0:1 0.046:1 0.097:0.788 0.168:0.863 0.244:0.9 1:1 | #FFF | 0.5/0.3 | rot±180 |
| C/wind.swirls | 10859315454 twin arcs | - | n8 dur0.5 rate9 | 0.8-1.5 | 0:6±3 1:28±3 | 0:0.329 0.166:0.596±0.031 0.544:0.876±0.012 1:1 | #707070 | 1/2/LI0.55 | rs 20..100 |
| C/wind.OneSided Wind | 18356309922 | - | n2 dur0.5 rate4 | 1-2 | as Impact289 | as Impact289 | #FFF | 0.7/0.3 | rs±60 |

Why it works: the wind is huge (up to 27 studs vs the 12-18 floor rings) and nearly invisible: Brightness 0.01-0.3, or start transparency 0.57-0.92. Size curves are steep expo-out (`17`: half its final size at 10% life), so the wind "snaps" outward then drifts.

### 2.11 Slash impact flash — `S/impact` (12 bright of 25)
FC unless noted, static, LI 0. Life 0.04-0.15: 2-9 frames at 60 fps.

| path | tex / look | flip, fps | emit | life | Size | Transp | Color | LE/Br | or / Z |
|---|---|---|---|---|---|---|---|---|---|
| S/impact.Simple Glowing Star InOut4x4 | 137532295078891 4-point star grid | 229-400 | n1 | 0.04-0.07 | SZ-shrink 10->1 | TR-flash: 0:0 0.817:0 1:1 | 0:#000000 0.261:#100502 0.536:#C03D1C 0.744:#C2411C 1:#FF6C0A | 0/25 | FC / **4** |
| S/impact.Circular Smack#1 | 18140248952 | 107 | n1 **dl0.04** | 0.15 | SZ-lin10 8->25 | TR-opaque | #FF5921 | 0/25 | FC / 0 |
| S/impact.Cartoony Shards Impact | 131725470525741 | 160 | n1 | 0.1 | SZ-lin10 15->0 | TR-flash | black->orange (as star) | 0/25 | FC / 3 |
| S/impact.Full short impact | 115475105765006 starburst | 229-400 | n1 | 0.04-0.07 | SZ-shrink 10->1 | TR-flash | #8A3310 | 0/15 | FC / 0.3 |
| S/impact.Circular Smack#2 | 18140248952 | 200-320 | n2 | 0.05-0.08 | SZ-E 9.71->11.7 ±4.19 | TR-opaque | #FF3E17 | **1**/15 | VPerp spr±360 / 0 |
| S/impact.Circular Smack#3 | 18140248952 | 200-320 | n1 | 0.05-0.08 | SZ-E 10->12.6 | TR-opaque | #FF3E17 | 1/15 | FC / 0 |
| S/impact.Dusty Impact | 10198439352 small shard sparkles | 178-229 | n2 | 0.07-0.09 | 0:5 1:15 | TR-opaque | #FF6A20 | 1/5 | VPerp / 0.5 |
| S/impact.Impact40 | 16892332741 jagged solid splat | - | **n7** | 0.07-0.09 | 0:9.32 0.096:9.32 0.194:9.25 0.26:8.37 0.315:7.0 0.402:5.3 0.502:3.06 0.598:1.29 0.701:0.612 0.801:0.272 0.897:0.136 1:0 | TR-opaque | 0:#FF6325 1:#FF3122 | 0/5 | VPerp spr200 dir Back / 1 |
| S/impact.Images/innerglowring#2 | 13580366694 | - | n2 | 0.07-0.1 | 0:3.85 1:11.5 | 0:0.731 1:1 | #FF6427 | 0/15 | VPerp / -1 |
| S/impact.Unique Halftone | 90298116431338 halftone dot disc | - | n1 | **0.05** | 9 const | TR-opaque | #FF4B1E | 0/15 | FC / 0 |
| S/impact.Blurred DS Fire | 13745021655 | 229-400 | n1 | 0.04-0.07 | 0:5 ... 1:1 (10 keys shrink) | TR-flash | #FF5125 | 0/25 | FC / 0 |
| S/impact.Aurora Light Lens | 106376203950677 faint blue-ish lens haze | - | n1 | 0.5 | SZ-E 15.9->20.9 | 0:0.306 1:1 | #FFF | 0/1/LI1 | FC / 0 |

Why it works: the hit frame is 7+ different silhouettes (star, shards, starburst, square-ring, splat x7, halftone disc) all opaque and all gone in 2-6 frames, with LE 0 and Brightness 15-25 so the orange is dense and readable instead of an additive white blob. The star and shards use a colour ramp that starts **black** and turns orange as they shrink (0:#000000 -> 1:#FF6C0A): the first frame is a dark silhouette, then the orange. The one delayed ring (`Circular Smack#1`, dl 0.04, 8->25 studs) is the second pulse after the hit.

### 2.12 Slash impact dark layers — `S/impact` (7 of 25)
| path | tex | flip, fps | emit | life | Size | Transp | Color | LE/Br | Z |
|---|---|---|---|---|---|---|---|---|---|
| S/impact.Impact6122#1 | 115257157082446 | 32-46 | n2 | 0.35-0.5 | SZ-in 3->15 ±4 | 0:0.444 1:1 | #000 | 0.4/25 | 0 |
| S/impact.Impact6122#2 | same | 27-40 | n2 | 0.4-0.6 | 0:5.67±5.67 1:11.3±5.67 | 0:0.7 1:1 | #000 | 0/1 | **-1** |
| S/impact.Faint Smoke Lens Flare | 129722235279428 faint smoke lens | - | n1 | 0.05-0.08 | 0:10 1:25 | TR-opaque | #000 | 0/15 | 0 |
| S/impact.Images/innerglowring#1 | 13580366694 | - | n1 | 0.1 | SZ-E 6.91->11.5 | 0:0.306 1:1 | #000 | 0.4/1 | 0.1 |
| S/impact.Impact117 | 15333808121 radial fibre ring | - | n1 | 0.35-0.5 | SZ-lin10 1->13 | 0:0.444 1:1 | #000 | 0.6/25 | 0 |
| S/impact.Impact18 | 16892240388 radial spike burst | - | n1 | 0.1 | SZ-E 6.91->11.5 | 0:0.306 1:1 | #000 | 0.4/1 | -0.1 |
| S/impact.Impact216 | 15846281508 soft radial fibre burst | - | n2 | 0.4-0.6 | SZ-lin10 1->15 ±3 | 0:0.1 0.57:0.225 0.727:0.35 0.813:0.425 0.888:0.556 0.954:0.769 1:1 | #000 | 0.6/25 | 0 |

Why it works: the impact has as many dark layers as bright layers at different sizes (1->15, 3->15, 6.9->11.5, 10->25). The black radial burst `Impact216` holds 0.1-0.225 transparency for 57% of 0.4-0.6 s, so a dark star shape sits behind the orange pops and outlasts them: the hit reads as orange fire inside a dark shockwave.

### 2.13 Impact and slash sparks — `S/impact` (3), `S/slash` (5), `S/ground slash.spec` (sparks subset)
| path | tex / look | emit | life | Size | Transp | Color | LE/Br | motion | or / rs |
|---|---|---|---|---|---|---|---|---|---|
| S/impact.Diamond Spec 2 | 106607960731042 diamond specs 4x4 (27-64 fps) | n4 | 0.25-0.6 | 2 const | 0:0 0.734:0 0.817:0.538±0.462 1:1 | #DF4A1D | 0/15 | spd30-80 dr3 spr±360 | FCWU rot±400 rs400 |
| S/impact.Star138 | 13903581452 4-point star | n2 | 0.2-0.35 | 0:0 0.205:4.83±4.83 1:0 | 0:0 0.663:0 0.796:0.575±0.425 1:1 | 0:#DFA828 0.4:#DF471C 1:#DF2615 | 0/5 | spd15-100 dr7 spr(155,-155) | FC / Sq 0:-0.013±0.309 1:-0.245±0.206 |
| S/impact.OffCentered Spec 1 | 15419184068 | **n15** | 0.3-1 | 2 const | as Diamond | 0:#DF4A1D 1:#FF361C | 0/15 | spd10-40 dr3 | FCWU rs±400 |
| S/slash.OffCentered Spec 13 | 14007518610 small blob | n4 | 0.45-1 | 1.5±1 | TR-hold2: 0:0 0.716:0 1:1 | #FF4A26 | 0/9 | spd15-40 dr1 spr(45,60) dir Front InAndOut | VPar rs±400 |
| S/slash.OffCentered Spec 1#1 | 15419184068 | n11 | 0.8-2 | 3±1 | TR-hold2 | **#000000** | 0/15 | spd1-20 spr±360 | VPar rs±200 |
| S/slash.OffCentered Spec 1#2 | | n7 | 0.45-1.5 | 3±1 | TR-hold2 | #FF4A26 | 0/9 | spd1-40 dr1 spr(45,20) Front | VPar |
| S/slash.OffCentered Spec 1#3 | | **n25** | 0.35-1.7 | 2±1.5 | TR-hold2 | #FF4A26 | 0/15 | spd1-20 spr±360 | VPar rs±200 |
| S/slash.OffCentered Spec 1#4 | | n7 | 0.45-1.5 | 2±1 | TR-hold2 | #FF4A26 | 0/9 | dir **Back** | VPar |
| S/ground slash.spec.OffCentered x4, Spec 13 | identical copies of the S/slash five (same n/life/colour incl. one #000000 n11) | | | | | | | | |
| S/ground slash.spec.Fading Line Spec#1/#2 | 16433757077 line spec 4x4 (20-64 fps) | n7 each | 0.25-0.8 | 1 | TR-hold2 | #FF4A26 | 0/9 | spd15-60 dr2 spr20 Front / Back | VPar rot90 |
| S/ground slash.spec.Line Spec 28#1/#2 | 11724373770 soft line (black bg) | n3 each | 0.25-0.8 / 0.25-1 | 1 | TR-hold2 | #FF4A26 | **1**/9 | spd40-50 dr2 spr(35,50) Back, Outward / Inward | VPar rot90 Sq1 |
| S/ground slash.spec.Star11#1/#2 | 17062452034 4-point star | n3 each | 0.25-0.8 | 1 | TR-hold2 | 0:#000000 0.363:#FF6F1C 1:#FF4A26 | 0/8 | spd40-50 spr(35,50) Back / Front | FC rot90 |
| S/ground slash.spec.Basic Flame Wisp | 16504098653 (13-46 fps) | n2 | 0.35-1.2 | 0:1.5±1 1:0.5±1 | TR-hold3 | #DA411B | **-1**/15 | spd20-70 dr6 acc(0,25,-60) | VPar |
| S/ground slash.spec.Fire44 | 16860407735 (19-64 fps) | n3 | 0.25-0.85 | 0:1.5±1 1:0.5±1 | TR-hold3 | #DA411B | -1/15 | spd1-90 dr2 acc(0,30,-30) | VPar rot90 |

Why it works: sparks are sprites of constant size (Size 0:x 1:x) that stay fully opaque until 72-82% of life and then cut out with a random fade (`0.817:0.538±0.462`) — a spark does not dim gradually, it burns out. Drag 1-7 makes them decelerate. VelocityParallel + spin ±200-400 on a small off-centre dot makes it tumble like an ember. 11 of the 61 slash sparks are **black** (`S/slash.OffCentered Spec 1#1`, and its copy in `.spec`): dark specks mixed with orange ones. Directional sets are mirrored (Front/Back, Outward/Inward) so the spray is symmetric about the slash plane.

### 2.14 Slash crescents — `S/slash` (8 of 13) and `S/slash.winds` (3)
All VPerp (sprite faces along the slash attachment's Top/Left/Right axis), near-zero speed, fixed Rotation (no random) + constant RotSpeed, LI 0.

| path | tex / look | flip, eff fps | emit | life (real) | Size | Transp | Color | LE/Br | dir / rot / rs | Z / L |
|---|---|---|---|---|---|---|---|---|---|---|
| S/slash.Chromatic Slash | 13805841956 brush crescent that wipes and dissolves | 4x4, 64 | n1 | 0.25 | 0:8.58 0.1:10.3 0.2:10.5 0.3:10.6 0.4:10.7 0.5:10.7 ... 1:10.7 | TR-opaque | #FF2D1E | 0/12 | Left / 155 / **-300** | 0.5 |
| S/slash.crecnet | 83415822432501 clean thin crescent | - | n1 | 0.091 | 0:7.56 0.1:9.06 0.2:9.27 0.3:9.36 0.4:9.41 0.5:9.43 ... 1:9.45 | TR-opaque | #FF2C1D | 0/15 | Right / -100 / 0 | 0.5 |
| S/slash.Blurry slash#1 | 13780268621 blurry crescents 4x4 | 93 | n1 | 0.172 | 13 const | TR-opaque | **#000000** | 0.5/**0** | Left / 175 / **-400** | 0.5 |
| S/slash.Blurry Slash | 123522575031715 thin blurry slash 4x4 | 53 (TS 0.4: 0.3 s) | n2 | 0.12 (0.3) | 12.1 const | TR-opaque | #FC4C21 | **-1**/23 | Left spr3 / 95 / **500** | 0.5 |
| S/slash.glowy blur | 15124481454 glowy blur slivers 4x4 | 80 | n1 | 0.2 | 15 const | 0:1 0.132:0 0.342:0.075 1:1 | 0:#FF4B1E 1:#9D1004 | -0.3/25 | Right spd0.58 dr9.2 / -75 / 500 | 0.5 |
| S/slash.Blurry slash#2 | 13780281187 blurry slash w/ cyan edge 4x4 | 46 | n2 | 0.35 | 10.7 const | 0:0 0.32:0.181 0.606:0.375 0.704:0.594 0.782:0.844 0.824:0.919 1:1 | **#000000** | 0.6/10 | Left / 140 / -100 | 0 |
| S/slash.360 Slash | 76655342066208 360 slash fragments 4x4 | 80-160 | n1 | 0.1-0.2 | 7.43 const | TR-opaque | #992511 | 0/25 | Right spr5 / 75 / 0 | 0 / **L** |
| S/slash.crsacsac | 130587676771801 bold open crescent | - | n1 | 0.15 | SZ-lin10 1->15 | TR-opaque | #FF3318 | **-5**/10 | Right spr5 / 55 / **600** | 0 / L |
| S/slash.winds.360 Slash#1 | 79454007816524 thin crescent pair | - | n3 | 0.35-2 | SZ-lin10 7->17 ±5 | 0:0.794 1:1 | #757575 | 1/1 | Left spr25 / 75 / -170..-90 | 0 / L |
| S/slash.winds.360 Slash#2 | 10859315454 twin arcs | - | n2 | 0.75-2 | SZ-lin10 5->18 ±5 | 0:0.5 1:1 | #757575 | 1/1 | Left spr35 / 75 / -170..-90 | 0 / L |
| S/slash.winds.360 Slash#3 | 109474863702604 thin ring arc | - | n2 | 0.35-2 | SZ-lin10 5->18 ±5 | 0:0.5 1:1 | #757575 | 1/1 | Left spr15 / 75 / -170..-90 | 0 / L |

Why it works (this is the opposite of "stack many beams for one shape"): the whole slash arc is **8 single sprites** of crescent flipbooks, each emitted once (n1-n2) with a hand-set Rotation (55-175 deg) so the gap of each crescent lines up with the swing, and a RotSpeed of 300-600 deg/s so over 0.1-0.35 s each crescent sweeps 30-180 deg through the swing direction. The flipbook does the wipe/dissolve internally (16 frames at 46-93 fps). Two of the eight are **black** (`Blurry slash#1` Br 0, `Blurry slash#2`) so the orange crescents sit on a dark smear. Sizes are constant or snap to final size within 10% of life (`0:8.58 0.1:10.3`): a slash appears at full length, it does not grow. Afterimage crescents (`S/slash.winds`) are grey #757575 LE 1 (faint additive), locked to the part, slower spin (-90..-170), living up to 2 s.

### 2.15 Fire along the arc — `S/slash parts.Part` (100 = 5 segments x 20)
Every emitter is n1, EmitDelay 0, LI 0, FC or VPar, VelocityInheritance 1 on the Disc emitters. Emission direction Top on the upper three segments, Bottom on the lower two; Acceleration per segment (0, ±13.9..27.9, ±4.6..32.5) chosen so flames curl back toward the ring and drift along +Z/-Z (trailing the swing). Part Box volume (1.5x10x1.5) makes each emitter a 10-stud line spawner.

Two recipe families (identical across all five segments, accel varies):

| family / names | tex / look | flip, eff fps | life | Size | Transp | Color | LE/Br | motion | or / Sq | Z |
|---|---|---|---|---|---|---|---|---|---|---|
| **Disc burst** `1`, `6` | 84849028410631 white flame splotches 4x4 | 22-77 / 11-39 | 0.21-0.73 / 0.42-1.45 | `1`: 0:0 0.1:2±1 1:0; `6`: 0:0 0.1:1±0.5 1:0 | TR-hold | TR-fireDie (red->dark red->black) | 0/10, 0/25 | spd24-43 dr6.75 sh **Disc** VI1 | VPar rot-90 / `1` Sq 0:0 0.1:0.25±0.25 1:0, `6` Sq -0.5 | 3 |
| `2` | 107420715710066 faint smoke-lens haze | - | 0.21-0.52 | 0:0 0.1:2.5±1.25 1:0 | TR-hold | TR-fireDie | **1**/1 | spd19-39 Disc spr20 | FC | 3 |
| `3` | 125570183631896 white cloud blob | - | 0.73-1.45 (TS0.75) | 0:0 0.1:0.35±0.175 1:0 | TR-hold | TR-fireDie | 0/25 | Disc rs 347..694 | VPar | 3 |
| `Candle Flame` (x9) | 92411870095278 candle flames 4x4 | 11-39 | 0.42-1.45 | 0:0 0.1:1±0.5 1:0 | TR-hold | TR-fireDie | 0/25 | Disc spr15 | VPar / Sq -0.5 | 3 |
| `Clean Flame Blast` (x5) | 11843575561 clean flame blast 4x4 | 11-39 | 0.42-1.45 | 1 const | TR-hold | TR-fireDie | 0/25 | Disc spr15 | VPar / Sq -0.5 | 3 |
| `Dark Stylized Flame` (x5) | 135363316118060 dark-outlined flame 4x4 | 11-39 | 0.42-1.45 | 1 const | TR-hold | TR-fireDie | 0/25 | Disc spr15 | FC rot90 / Sq -0.5 | 3 |
| `spike` (x5) | 124474405570737 radial spike burst 4x4 | 31-77 | 0.21-0.52 | **0:8.19±1.81 0.031:4.54±1.95 0.125:2.5±1 1:0** | TR-hold | TR-fireDie | 0/25 | Disc | VPar rot-90 / Sq 0:0 0.1:0.25±0.25 1:0 | 3 |
| `Fir` x2, `Fire46`, `Fire50` (P2 only) | 125933365360022 / 90941340189047 spiky flame tongues (Custom), 16860424478 / 16860461660 fire 4x4 | Custom / 26-51 | 0.31-0.62 | 0:0 0.1:2±1 0.418:0.875±0.875 1:0 | TR-opaque | 0:#FF592F 0.758:#FF3E25 1:#FF0F0F | **-1**/**40** | spd39-58 Disc | VPar rot-90 rs2.9 / Sq 0:0.188 1:1.09 | 1 |
| **Box puff** `Fire Dispersing` (x9), `Inverted outline flame` (x5), `Fire11` (x9), `Fire124` (x10), `smoke` (x5) | 123447873199405 / 82348940757310 / 16845756972 / 109839180247874 / 125606840536264 fire/smoke curls 4x4 | 26-51 (0.31-0.62), 15-34 (0.47-1.04) | 0.31-1.04 | SZ-firegrow 0:0 0.214:0.929 1:1.64 | TR-hold | TR-fireHot: 0:#FF7433 0.259:#FF6B27 0.489:#FF4625 1:#FF2B2B | 0/15 (smoke 0/10) | spd24-68 dr4.82 sh Box spr20 | FC rot±360 / Sq 0.4 | 1 |
| `Fire21` (x5) | 16847138652 soft flame curls 4x4 | 15-34 | 0.47-1.04 | SZ-firegrow | TR-hold | **0:#000000 0.202:#000000** 0.489:#FF4625 1:#FF2B2B | 0/15 | Box | FC / Sq 0.4 | 1 |
| `fire` (x5) | 122954463046434 fire 4x4 | 26-51 | 0.31-0.62 | 0:0 0.346:0.765 1:1 | TR-hold | 0:#FFE139 0.259:#FF6B27 0.489:#FF4625 1:#FF2B2B | 0/10 | Box | FC | 1 |
| `great flame` (x5) | 135866425386690 great flame 4x4 | 26-51 | 0.31-0.62 | SZ-firegrow | TR-hold | yellow-start as `fire` | **-1**/10 | Box | FC | 1 |

TR-fireDie colour = 0:#FF3C15 0.359:#FF3C2A 0.615:#661111 1:#000000.

Why it works (the opposite of "continuous sprite streams for lines"): the arc of fire is not a stream; it is **100 single-particle bursts** at t=0 from five line-shaped volumes. Every one is a different 16-frame flame flipbook (17 distinct fire textures), so the arc has no repeated silhouette. Two populations overlap: (a) Disc bursts that pop to full size in 10% of life and shrink to 0 (`0:0 0.1:2 1:0`) with colours that cool red -> dark red -> black, ZOffset 3 (in front); (b) Box puffs that grow 0 -> 0.93 in 21% then keep growing to 1.64 with hot yellow/orange -> red, ZOffset 1 (behind). The `spike` sprite starts at 8.19 studs and halves within 3% of life (0.006-0.016 s): a one-frame flare at the arc. All hold opaque until 77% life then fade with a ±0.481 random envelope. VelocityInheritance 1 lets the bursts carry the swing velocity if the runtime moves the parts.

### 2.16 Ground slash fire, smoke, debris — `S/ground slash` (4 fire), `.smoke` (11), `.spec` (debris/flash/dark/wind 15)
| path | tex | flip, fps | emit | life | Size | Transp | Color | LE/Br | motion | or | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S/ground slash.Images/-_fire_00000 | 118323587821210 8x8 fire | 75-173 | n1 | 0.37-0.85 | 0:2 1:1 | TR-opaque | #FF6721->#FF3B14 | 0/15 | spd15-55 dr6 acc(0,60,0) spr70 | VPar rot90 | -1 |
| S/ground slash.Blurred DS Fire | 13745021655 | 19-64 | n3 | 0.25-0.85 | 1.5±1 -> 0.5±1 | TR-hold3 | #DA411B | -1/15 | spd20-70 dr4 acc(0,80,0) InAndOut | FC | 0 |
| S/ground slash.Basic Flame Wisp#1/#2 | 16504098653 | 13-46 | n3 / n1 | 0.35-1.2 | same | TR-hold3 | #DA411B | -1/15 | spd20-70 dr6 acc(0,80,0) Outward / Inward | VPar | 0 |
| S/ground slash.smoke.2x2 Smoke Grey#1 | 13975873083 grey 2x2 | 3-8 | n6 | 0.52-1.3 (TS0.9) | ease-out 3.19->5 (19 keys) | **0:0 0.6:0** 0.723:0.569±0.119 0.791:0.825±0.175 0.841:0.894±0.106 1:1 | 0:#989898 0.488:#686868 1:#989898 | 0.6/0.4 | spd11.6-30.8 dr1.54 spr(5,25) Front | FC | 0 |
| S/ground slash.smoke.2x2 Smoke Grey#2 | same | 2-6 | n5 | 0.65-1.69 | same | same | same | 0.6/0.4 | spd3.85-7.7 spr360 | FC | 0 |
| S/ground slash.smoke.3D Round Smoke | 11355845008 shaded round smoke 8x8 | 41-98 | n9 | 0.65-1.56 | ease-out 2.59->5 | 0:0.512 1:1 | #A2A2A2 | 0.4/1 | spd19-38 dr2.31 spr(0,20) InAndOut | FC rot±500 | 0 |
| S/ground slash.smoke.Black Smoke 3 | 15222191191 sparse black smoke 8x8 | 52-141 (TS0.9) | n5 | 0.46-1.23 | ease-out 4->7 | 0:0.5 0.841:0.894±0.106 1:1 | 0:#FFF 0.507:#C3C3C3 1:#FFF | 0.4/0.35 | spd19-31 dr1.54 spr(0,10) | VPerp | 0 |
| S/ground slash.smoke.Stylized Smoke67 | 95791849628501 stylized smoke 4x4 | 9.5-15 | n5 | 1.04-1.69 | 0:0 0.192:5.65 0.358:9.66 0.667:10.9 1:9.84 | 0:0.906 1:1 | #FFF | 0/1 | spd22.6 dr2.31 spr360 Right | FC rot±500 | 0 |
| S/ground slash.smoke.Basic 2x2#1/#2 | 14050533905 | 4-8 | n7 each | 0.52-0.97 | 2±1 -> 5±1 | TR-smokeEnv | grey 3-key | 0.3/0.83 | spd11.6-30.8 dr2.31 acc(0,0,-59.3) Right / Left | FC | 0 |
| S/ground slash.smoke.Billowing360 | 15415212938 | 9.5-31 | n12 | 0.52-1.69 | 4±1 -> 2±1 | 0:1 0.106:0.631 1:1 | grey 3-key | 0/1/LI1 | spd7.7-23 dr1.54 spr(0,45) | FC rs±77 | 0 |
| S/ground slash.smoke.Images/12302665387_2 | 8527116276 | - | n5 | 1.3-2.6 | as W | 0:0 0.059:0.425±0.119 0.125:0.612±0.1 0.188:0.688±0.087 0.278:0.8±0.075 0.362:0.887±0.056 1:1 | #616161 | 0/15/LI0.75 | spd7.7-46 dr2.31 acc(0,-6.2,0) | FCWU | 2 |
| S/ground slash.smoke.SaketSmoke | 113398526623218 tiny smoke flecks | - | n6 | 0.5-2 | 0:1 1:3 | TR-opaque | #757575 | 0/2 | spd15-50 dr3 acc(0,-20,0) spr±360 | FC / Sq 0:0 1:0±1 | 0 |
| S/ground slash.smoke.Spike | 124474405570737 | 80-200 (TS0.5) | n3 | 0.08-0.2 | SZ-lin10 3->8 ±2 | 0:1 0.256:0 0.579:0 1:1 | #FF3F19 | **-7**/**40** | dr7.2 | VPar / Sq 0±1 | 1 |
| S/ground slash.spec.Leaf Particle | 915916073 maple leaf | - | n2 | 0.7-2 | 0.3±0.5 | 0:0 1:1 | #317A24 | 0/1 | spd15-70 dr3 acc(0,-10,-25) spr75 | VPar rot-120 | 0 |
| S/ground slash.spec.Roblox Rock | 136581833933602 rock chunks 4x4 | 6-16 | n5 | 1-2.5 | 0.6±0.3 | 0:0 0.717:0 0.841:0.55±0.45 1:1 | #FFF | 0/1 | spd40-80 dr1 acc(0,-15,0) spr35 | FC **L** | -1 |
| S/ground slash.spec.Spinning Leaf | 75233580499093 green spinning leaf 4x4 | 8-53 | n4 | 0.3-2 | 0.8±0.5 | 0:0 1:1 | #B4B4B4 | 0/1 | spd15-60 dr2 acc(0,25,-45) | VPar rot-120 | 1 |
| S/ground slash.spec.68 | 12402897209 | - | n1 | 0.7 | SZ-lin10 2.59->7.76 | 0:0.75 1:1 | #FFF | 0/1/LI1 | static | FC | 1 |
| S/ground slash.spec.Circular Smack#1/#2 | 18140248952 | 20-64 | n1 each | 0.25-0.8 | SZ-lin10 2->8 / 2.59->10.3 | TR-hold2 | #FF3F18 | 0.6/9 | static | VPerp / FC rot90 | 0 |
| S/ground slash.spec.Simple Glowing Star InOut4x4 | 137532295078891 | 229-400 | n1 | 0.04-0.07 | SZ-lin10 6.47->1.29 | TR-flash | #FF511C | 0/8 | static | FC | 4 |
| S/ground slash.spec.Impact6122 / Impact216 | dark copies of S/impact | | n2 / n2 | 0.4-0.6 / 1 | 2.59->10.3 ±6.47 / 1.29->10.3 ±3.88 | 0:0.7 1:1 / Impact216 curve | #000 | 0/1, 0/25 | static | FC | -1 / 0 |
| S/ground slash.spec.Unique Halftone | 90298116431338 | - | n1 | 0.05 | SZ-lin10 5.17->0 | TR-opaque | #FF4B1E | 0/15 | static | FC | 0 |
| S/ground slash.spec.Impact40 | 16892332741 | - | n7 | 0.1 | SZ-lin10 5.17->0 | TR-opaque | #FF6325->#FF3122 | 0/5 | spr200 Back | VPerp | 1 |
| S/ground slash.spec.WindRein / Wind#1 / Wind#2 | ground copies of S/impact wind (sizes ~55%) | | | | 1.1->12.1 / 3.12->9.37 / 0->11.5 | as S/impact | | | | VPerp L | |

### 2.17 Impact wind rings (locked) — `S/impact` (3)
| path | tex | emit | life | Size | Transp | Color | LE/Br | rs | L |
|---|---|---|---|---|---|---|---|---|---|
| S/impact.Wind#1 | 82976800193138 single soft crescent | n2 | 0.57-1.23 | 0:5.55 0.1:8.44 0.2:10.5 0.3:12.0 0.4:13.2 0.5:14.1 0.6:14.8 0.7:15.4 0.8:15.9 0.9:16.3 1:16.7 (±2.22) | TR-windIn | #3B3B3B | 1/**0.15** | 189.6 | L |
| S/impact.WindRein | 129665732377465 brushed ring | n1 | 0.3-1.7 | linear 1.95->21.5 (12 keys) | 0:0 0.1:0.16 0.2:0.311 0.3:0.452 0.4:0.582 0.5:0.7 0.6:0.802 0.7:0.888 0.8:0.952 0.9:0.99 1:1 | #FFF | 1/**0.01** | ±11.8 | L |
| S/impact.Wind#2 | 104218984555791 soft broken ring | n2 | 0.33-0.82 | 0:0±1.36 0.1:4.73 0.2:8.66 0.3:11.7 0.4:14.0 0.5:15.8 0.6:17.1 0.7:18.2 0.8:19.1 0.9:19.8 1:20.4 | TR-windIn | 0:#505050 1:#000000 | 1/0.15 | 18..67 | L |

Why it works: additive (LE 1) but with Brightness 0.01-0.15 and dark colours, so they are a barely-visible distortion ring; LockedToPart keeps them centred on the impact while they spin. TR-windIn (0:1 0.046:0) is a 1-frame fade-in so the ring does not appear at full strength at size 0.

---

## 3. Texture verdicts (140 particle textures; no beam/trail textures exist)

Format: id — look (sheet) — role (paths) — verdict. "W" = weak.

**Windup wind / rings**
1. 18356309922 — faint ring with tufts on one side — ground wind (`W/winds.OneSided Wind`, `C/wind.OneSided Wind`) — asymmetric alpha so rotation is visible; W-ish: very low contrast, only works stacked.
2. 15846427306 — almost empty soft blast — `W/winds.Transparenct Blast 2` — **W**: barely any alpha (sheet shows nothing); at start 0.694 it contributes ~nothing.
3. 10316078099 — two thin crescent strokes — `W/winds.Wind Crescent 2` — thin bright edges with soft falloff read as speed arcs.
4. 95524323490226 — one clean bright crescent — `W/winds.Wind50` — single arc gives directional swipe.
5. 111209754502342 — 4x4 swirl ring in/out — `W/winds.Swirling InOut` — animated ring that forms and breaks; 16 frames.
6. 17612139917 — 4x4 whole-swirl rings — `W/winds.Whole swirl` — built-in forming/dissolving ring.
7. 15333808121 — bright ring of radial fibres — `W/winds.Impact117`, `S/impact.Impact117` (black) — fibrous edge hides sprite circle; works as both light and dark ring.
8. 13877773941 — soft spiked aura ring — `W/winds.Impact131`, `C/floor.Impact131` (black) — soft value range, spiky silhouette.
9. 18765326355 — brushed bright ring — `W/winds.Impact145` — strong bright arc; used at 0.938 so subtle.
10. 14005262616 — soft bubble disc with bright rim — `W/winds.Impact158` (#4F4F4F) — shock bubble; grey tint keeps it from flashing.
11. 8048608283 — tiny radial streak ring — `W/winds.tiny impact` — small streaks give dust-kick texture.
12. 11037291253 — thin glowing ring on black bg — `W/winds.winds` — black background is fine with LE 1 (additive black = nothing); bright arc segments.
13. 10859315454 — twin thin arcs — `W/winds.swirl wind`, `C/wind.swirls`, `S/slash.winds.360 Slash#2` — cleanest wind arc; spin-friendly.
14. 17006200673 — 4x4 bold swirl ring — `W/winds.water`, `C/wind.waterpool` — bold brush ring; slowed to 0.396 fps nominal but OneShot.
15. 73476400279473 — 4x4 crescent wind — `W/winds.crescent wind`, `C/wind.water crescent` — animated crescents.

**Smoke**
16. 15415212938 — 4x4 detailed billow (grade A) — billows in `W/smokgun`, `C/floor.smok`, `C/floor.Billowing` (black) — internal shading gives volume; the most reused smoke (8).
17. 14050533905 — 2x2 soft puffs — `Basic 2x2` x4 — only 4 frames; fine at 4-10 fps.
18. 120188644844118 — sparse bright wisps 4x4 — `W/smokgun.Bright Smoke Wisp` — wispy edge adds breakup.
19. 14538969234 — spiky smoke ring — `W/smokgun.smoke impact` — ring-shaped dust burst on the ground.
20. 116535655897049 — dense soft grey blob — `black smoke`, `smok`, `darksmoke` — soft value body; tinted dark.
21. 131667932715858 — fine grain scatter — `W/smokgun.dust` — grain texture; Br 5 to lift it; weak alone (grade C) but adds grit.
22. 8527116276 — large fluffy puff (grade A) — `big`, `Images/12302665387_2` — lit smoke (LI 0.75).
61. 13975873083 — 2x2 grey smoke — `S/ground slash.smoke.2x2 Smoke Grey` — 4 frames only; at 3-8 fps it pops. W-ish.
62. 11355845008 — 8x8 shaded round smoke — `3D Round Smoke` — 64 frames, 3D shading.
63. 15222191191 — 8x8 sparse black smoke — `Black Smoke 3` — 64 frames of wispy smoke.
64. 95791849628501 — 4x4 stylized smoke clumps — `Stylized Smoke67` — cel-shaded clumps match stylized fire.
65. 113398526623218 — tiny smoke flecks — `SaketSmoke` — debris-like specks; sheet shows almost nothing (W at distance).
122. 80330286700273 — 4x4 grey smoke with dark centres — `C/floor.smok.Grey Smoke 6`.

**Impact / flash**
23. 137532295078891 — 4x4 4-point glowing stars in/out — `Simple Glowing Star InOut4x4` — crisp star; at 0.04-0.07 s only frames 1-4 show.
24. 18140248952 — 4x4 square-to-ring pop — `Circular Smack` x8 — hard-edged white with internal ring frames; reads as anime impact.
25. 115257157082446 — 4x4 small impact burst — `Impact6122` x7, all black — used only as a dark layer.
26. 131725470525741 — 4x4 cartoony shards burst — `Cartoony Shards Impact` — jagged white shards; strong silhouette.
27. 115475105765006 — 4x4 full short starburst — `Full short impact`.
28. 106376203950677 — faint coloured lens haze — `S/impact.Aurora Light Lens` — W: near-invisible on the sheet; ambient only.
29. 10198439352 — 4x4 small shard sparkles — `Dusty Impact`.
30. 129722235279428 — faint smoky lens flare — `Faint Smoke Lens Flare` (black) — soft dark puff for 3-5 frames.
31. 16892332741 — solid jagged splat — `Impact40` x2 (n7) — fully white blob, no gradient: designed for hard toon pops.
32. 13580366694 — inner-glow ring (soft inner edge) — `Images/innerglowring` x4 (3 black) — reads as shock bubble.
33. 106607960731042 — 4x4 small diamond specs — `Diamond Spec 2`.
34. 13903581452 — clean 4-point star — `Star138`.
35. 15419184068 — single off-centre dot (in corner of texture) — `OffCentered Spec 1` x10 — off-centre pivot means spin orbits the dot: tumble/arc motion for free.
36. 16892240388 — sharp radial spike burst — `Impact18` (black).
37. 15846281508 — soft radial fibre burst — `Impact216` x2 (black).
38. 90298116431338 — halftone dot disc — `Unique Halftone` x2 — comic texture for a 3-frame flash.
39. 82976800193138 — single soft crescent — `Wind#1`.
40. 129665732377465 — brushed ring — `WindRein`.
41. 104218984555791 — soft broken ring — `Wind#2`.
42. 13745021655 — 4x4 shaded lava/fire blobs — `Blurred DS Fire` x4.
50. 14007518610 — off-centre small blob — `OffCentered Spec 13`.

**Slash**
43. 13805841956 — 4x4 brush crescent that wipes and dissolves (dark-grey smeared body) — `S/slash.Chromatic Slash` — internal value variation gives brush texture; dissolve frames 12-16 do the fade, so TR stays 0.
44. 83415822432501 — clean thin crescent — `S/slash.crecnet` — sharp leading line.
45. 13780268621 — 4x4 blurry crescents — `Blurry slash#1` (black).
46. 123522575031715 — 4x4 thin blurry slash — `Blurry Slash` (LE -1).
47. 15124481454 — 4x4 glowy blur slivers — `glowy blur`.
48. 13780281187 — 4x4 blurry crescent with cyan inner edge — `Blurry slash#2` (black, so the cyan is lost; the shape is used).
49. 76655342066208 — 4x4 360-slash fragments — `S/slash.360 Slash`.
51. 79454007816524 — thin crescent pair — `S/slash.winds.360 Slash#1`.
52. 109474863702604 — thin ring arc — `S/slash.winds.360 Slash#3`.
53. 130587676771801 — bold open crescent with thick brush end — `crsacsac` (LE -5).
54. 12991508490 — slash scar with black outline — `S/ground slash.slash`.
55. 13821091893 — white torn slash blob — `slash2`.
56. 132896267631926 — torn slash with black rim — `Beam Slash 1` — two-tone texture (white core, black rim) gives outline without a second layer.

**Ground**
57. 13452273491 — 4x4 burnt splat eroding — `Unfinished fade` x2.
58. 17137667240 — 4x4 burnt splat eroding — `fade` x2.
59. 99197004872210 — grunge wave splat — `wave`, `slow fade`.
60. 99911247720869 — lightning-crack star — `crack` x2.
105. 133348460606413 — 4x4 ground debris splats — `Ground35`.
106. 11155929795 — radial crack disc — `Images/Crack2`.
107. 112473829465298 — 8x8 crack growth — `Images/crackFlipbook` — 64-frame crack spreading at 15 fps.

**Fire (arc, floor, embers)**
66. 124474405570737 — 4x4 radial spike burst — `Spike`, `spike` x7 — sharp; used for 1-frame flares (LE -7 Br 40 on two).
74. 16504098653 — 4x4 flame wisp — `Basic Flame Wisp` x7.
75. 16860407735 — 4x4 fire — `Fire44`.
76. 118323587821210 — 8x8 fire — `Images/-_fire_00000` x3 — 64 frames.
77. 84849028410631 — 4x4 white flame splotches — slash parts `1`, `6` x10 — solid white shapes; colour ramp does all the colour.
78. 107420715710066 — faint smoke lens — slash parts `2` x5 — W: near-empty texture, LE 1 Br 1.
79. 125570183631896 — single soft cloud blob (not a flipbook) — `3` x5 — W: static, but tiny (0.35) and spinning 347-694 deg/s, reads as an ember.
80. 92411870095278 — 4x4 candle flames — `Candle Flame` x9.
81. 82348940757310 — 4x4 inverted-outline flames (dark centre) — `Inverted outline flame` x5 — outline texture: built-in dark core.
82. 11843575561 — 4x4 clean flame blast — `Clean Flame Blast` x5.
83. 135363316118060 — 4x4 dark stylized flame — `Dark Stylized Flame` x5 — dark-toned flame frames.
84. 123447873199405 — 4x4 fire dispersing — `Fire Dispersing` x9.
85. 16845756972 — 4x4 fire — `Fire11` x9.
86. 109839180247874 — 4x4 fire — `Fire124` x10.
87. 16847138652 — 4x4 soft flame curls — `Fire21` x5.
88. 122954463046434 — 4x4 fire — `fire` x5.
89. 135866425386690 — 4x4 great flame — `great flame` x5.
90. 125606840536264 — 4x4 smoke/fire wisps — `smoke` x5.
91. 125933365360022 — Custom spiky flame tongues (7 frames) — `Fir`.
92. 90941340189047 — Custom spiky flame outlines — `Fir`.
93. 16860424478 / 94. 16860461660 — 4x4 fire (Fire46/50).
108. 17334135713 — tiny soft speck — floor embers (LE -3).
109. 16860419961 — 4x4 fire — `Fire45`.
110. 74091341996632 — 4x4 flame splats — `Images/138209242993782_g`.
131. 16860226897 — 4x4 fire — `C/Fire33` (4 frames visible).
133. 112211056852497 — 4x4 abstract fire shrinking — black core flicker.
134. 16860267787 / 135. 16860479669 (8x8) / 136. 16845391847 — fire on charge disc.

**Floor rings (charge)**
95. 95508558639642 — 4x4 filled disc -> thin ring, black bg — `Circle Radial Fading` — LE 1 makes the black bg vanish.
96. 134557993252093 — 4x4 circle with slash marks — `Fixed circle impact`.
97. 76161015334698 — 4x4 sparse glass bits — `Glass Impact` (black) — W: sparse; dark speckle only.
98. 129378836572027 — 4x4 downward impact splats — `Downwards Impact`.
99. 71119868215891 — 4x4 filled-then-hollow ring — `Filled hollow impact` (black).
100. 79338909305152 — 4x4 flower shockwave (petal ring) — `Flower Shockwave` (black, LE 0.9 = faint).
101. 16879949189 — 4x4 radial sparks — `Impact1`.
102. 17555831692 — 4x4 thick ring thinning — `Circ`.
103. 14850595833 — wind brush ring haze — `FinalWindTest` (black).
104. 13189666095 — 4x4 ring fragments — `Images/2355`.
111. 16877901430 / 112. 16877839414 — 4x4 brushed / thin rings — `Circle10`, `Circle2`.
113. 120127136579962 — 4x4 radial impact — `Smaller version impact` (black, 2 s).
114. 6673021984 — soft small glow — `Glow particle` x3.
115. 73009616231200 — 4x4 patchy flare ring — `Glowing patchy flare` (black).
116. 17826438728 — 4x4 glowy crescent slivers — `Glowy spec`.
117. 17085222506 — 4x4 thin crescent slivers — `double sided` x2 (grade C on its own, works at rs -1000).
118. 109920824813240 — 4x4 flame circle pop — `Flame Circle Pop` (black).
119. 15072761142 — 4x4 faint smoke tufts — floor `ParticleEmitter#1`.
120. 16867342570 — 4x4 bright flame splats — floor `ParticleEmitter#2`.
121. 13756937454 — ring of radial fibres — `impactcircle`.
123. 17511047347 — 4x4 glowy swirl — `C/wind.Images/glowyflipbook2`.
124. 18356099314 — radial-streak ring — `C/wind.17`.
125. 73649245182561 — 4x4 broken ring loops — `C/wind.Impact289`.
126. 131070767868542 — 4x4 impact arc fragments — `C/wind.impact`.

**Charge core**
127. 13948669435 — 4-point star with chromatic (blue/orange) fringe — `C/Star103`.
128. 11762072190 — vertical streak smear — `C/flashstep` x2.
129. 14221498728 — clean bright 4-point star — `C/Images/0052`.
130. 8905832887 — small 4-point star — `C/Star121`.
132. 11724383572 — soft vertical line on black — `C/Line Spec 27` (LE 1 hides bg).
137. 13869207552 — clean 4-point star — `C/ParticleEmitter`.
138. 16924846577 — 4x4 glowy water blobs — `C/glow.Images/glowywater`.
139. 83444000118004 — rainbow soft ring — `C/glow.Images/15501971863_2`.
140. 100891384330215 — halftone circle fade — `C/glow.HalftoneCircleFade`.

**Debris / sparks**
67. 915916073 — maple leaf silhouette — `Leaf Particle` (green #317A24) — **W**: an old flat leaf decal; at 0.3±0.5 studs it is hardly visible.
68. 136581833933602 — 4x4 rock chunks — `Roblox Rock` x2.
69. 75233580499093 — 4x4 green spinning leaf — `Spinning Leaf` x2 — 16-frame rotation.
70. 16433757077 — 4x4 line specs — `Fading Line Spec` x2.
71. 12402897209 — disc with soft inner rays (grade C) — `68` x2.
72. 11724373770 — soft vertical line on black — `Line Spec 28` x2.
73. 17062452034 — clean 4-point star — `Star11` x2.

Weak list summary: 15846427306, 106376203950677, 107420715710066, 113398526623218, 76161015334698 are near-empty textures that contribute little; 915916073 is a low-detail leaf; 13975873083/14050533905 2x2 smokes are only 4 frames (they pop when lifetimes exceed ~0.5 s).

---

## 4. Curves craft

### 4.1 Patterns (counts across 311 emitters)
- Size keys: 113 emitters use 2 keys, 82 use 3, and **~110 use 10-19 keys** (eased curves baked by the plugin: 17-key, 18-key, 10-key presets). Transparency: 122 use 4 keys, 87 use 2, 43 use 3; 9 use 11 keys.
- **44 emitters are fully opaque** for their whole life (`T 0:0 1:0`) — all with life <= 0.23 s (flashes, rings, crescents).
- Hold-then-cut is the default for anything with life > 0.2 s: opaque until 0.6-0.83 of life, then a fade whose middle key has an envelope of ±0.42-0.49 (random per particle).
- Squash used on 104 of 311 emitters.
- RotSpeed non-zero on 65; never on radial rings (they get only random Rotation ±360).
- 48 emitters use VelocityInheritance 1 (all slash-arc Disc bursts).

### 4.2 Curve presets (quoted in full)
- **SZ-out17** (charge floor, e.g. `C/floor.Circular Smack#1`): `0:5 0.039:6.42 0.082:7.82 0.106:8.52 0.133:9.2 0.167:9.86 0.208:10.5 0.261:11.0 0.325:11.4 0.396:11.6 0.47:11.8 0.545:11.9 0.621:11.9 0.697:12.0 0.772:12.0 0.848:12.0 1:12` — expo-out: 50% of growth by t=0.1, 92% by t=0.33.
- **SZ-out18** (e.g. `C/floor.Circle Radial Fading`): `0:1 0.039:3.63 0.082:6.24 0.106:7.54 0.133:8.8 0.167:10.0 0.208:11.2 0.261:12.1 0.325:12.9 0.396:13.3 0.47:13.6 0.545:13.8 0.621:13.9 0.697:14.0 0.772:14.0 0.848:14.0 0.924:14 1:14` (±3).
- **SZ-lin10** (e.g. `S/slash.crsacsac`): `0:1 0.15:3.41 0.252:4.99 0.406:7.3 0.51:8.8 0.616:10.3 0.67:11.0 0.778:12.4 0.888:13.7 1:15` — near-linear growth.
- **SZ-in** (`S/impact.Impact6122#1`): `0:3 0.065:3.25 0.128:3.55 0.191:3.9 0.253:4.32 0.312:4.79 0.37:5.33 0.426:5.93 0.479:6.58 0.53:7.28 0.579:8.03 0.626:8.81 0.671:9.62 0.801:12.1 0.846:12.9 0.894:13.7 0.945:14.4 1:15` (±4) — ease-in: a dark ring that accelerates outward.
- **SZ-shrink** (`S/impact.Simple Glowing Star InOut4x4`): `0:10 0.065:9.81 0.128:9.59 0.191:9.32 0.253:9.01 0.312:8.65 0.37:8.25 0.426:7.8 0.479:7.31 0.53:6.79 0.579:6.23 0.626:5.64 0.671:5.03 0.801:3.17 0.846:2.56 0.894:1.99 0.945:1.46 1:1`.
- **SZ-E** (`S/impact.Aurora Light Lens`): `0:15.9 0.076:17.0 0.115:17.5 0.155:18.1 0.197:18.6 0.243:19.1 0.291:19.5 0.343:19.9 0.398:20.1 0.456:20.4 0.515:20.6 0.575:20.7 0.635:20.8 0.696:20.8 0.756:20.9 ... 1:20.9`.
- **SZ-sm** (`W/smokgun.big`): `0:3 0.137:4.76 0.23:5.91 0.278:6.47 0.327:7.01 0.377:7.54 0.428:8.05 0.481:8.55 0.534:9.02 0.589:9.48 0.644:9.91 0.701:10.3 0.759:10.7 0.818:11.1 0.878:11.4 0.938:11.7 1:12`.
- **SZ-glow** (`C/glow.Glow particle`): `0:3 0.057:3.65 0.112:4.39 0.164:5.18 0.216:6.02 0.266:6.89 0.462:10.4 0.511:11.3 0.562:12.2 0.613:13.0 0.665:13.8 0.718:14.6 0.772:15.4 0.828:16.1 0.884:16.8 0.941:17.4 1:18`.
- **SZ-firegrow** (slash-arc Box puffs): `0:0 0.214:0.929 1:1.64`.
- **TR-hold** (slash arc, 100 emitters): `0:0 0.774:0 0.867:0.519±0.481 1:1`.
- **TR-hold2** (sparks): `0:0 0.716:0 1:1`. **TR-hold3** (flame wisps): `0:0 0.668:0 0.829:0.544±0.456 1:1`.
- **TR-flash**: `0:0 0.817:0 1:1`. **TR-opaque**: `0:0 1:0`.
- **TR-ground**: `0:0 0.392:0 0.546:0.125 0.666:0.275 0.745:0.431 0.876:0.706 0.941:0.837 1:1`.
- **TR-sqrt** (scorch): `0:0 0.1:0.415 0.2:0.563 0.3:0.666 0.4:0.746 0.5:0.811 0.6:0.864 0.7:0.909 0.8:0.946 0.9:0.977 1:1`.
- **TR-glow**: `0:0 0.057:0.044 0.112:0.093 0.164:0.146 0.216:0.201 0.266:0.259 0.511:0.555 0.613:0.668 0.665:0.723 0.718:0.775 0.772:0.825 0.828:0.873 0.884:0.918 0.941:0.96 1:1`.
- **TR-windIn**: `0:1 0.046:0 0.128:0.275 0.275:0.606 0.49:0.794 0.712:0.919 1:1`.
- **TR-dbl**: `0:1 0.087:0.226 0.274:0 0.882:0.226 1:1` (fade-in, peak at 27%, fade-out).
- **TR-delayed**: `0:1 0.092:1 0.102:0.894 0.304:0.462 1:1` (invisible for the first 9% of life — a built-in sub-frame delay).
- **TR-smokeEnv**: `0:0.637±0.181 0.343:0.644±0.125 0.611:0.844±0.075 0.811:0.938±0.056 1:1`.
- **TR-ease15** (charge core): `0:0 0.139:0.017 0.208:0.029 0.276:0.045 0.344:0.066 0.411:0.093 0.475:0.129 0.537:0.173 0.594:0.227 0.648:0.289 0.696:0.358 0.741:0.431 0.783:0.508 0.822:0.587 0.896:0.75 1:1` (ease-in fade).
- No transparency value <0 or >1 appears in this effect.

### 4.3 Six exemplary curves
1. **Spike smear** — `S/slash parts.Part.spike` Size `0:8.19±1.81 0.031:4.54±1.95 0.125:2.5±1 1:0`. Starts at max, halves in 3% of life (one frame at 60 fps), then shrinks to 0. A one-frame flare at birth followed by a small dying spark: impact and ember from one emitter.
2. **Pop-and-die burst** — `S/slash parts.Part.1` Size `0:0 0.1:2±1 1:0` + Squash `0:0 0.1:0.25±0.25 1:0` + Transparency TR-hold + Colour `0:#FF3C15 0.359:#FF3C2A 0.615:#661111 1:#000000`. Grows to full in 10%, then shrinks while turning black and staying opaque until 77%: the flame burns out into soot instead of fading.
3. **Star flare** — `C/ParticleEmitter` Size `0:0 0.098:13.3±2.81 0.172:6.42±2.62 0.318:2.11±1.62 0.429:0.687±0.687 1:0`, life 0.05-0.1, Squash `0±2.66 -> 0±3`. Peak at 10%, half-size by 17%, gone by 43%: a sharp attack and an exponential decay in 3-6 frames, with random aspect.
4. **Hold-then-random-cut** — `S/slash parts.Part.*` Transparency `0:0 0.774:0 0.867:0.519±0.481 1:1`. At 0.867 the value ranges 0.038-1.0 per particle, so each flame fades out at a different moment.
5. **Delayed ring** — `C/floor.Filled hollow impact` Transparency `0:1 0.092:1 0.102:0.894 0.304:0.462 1:1` with SZ-out18 3->16. Invisible for the first 9% (while it is small), then appears at mid size, peaks at 30%: the dark ring starts already expanded.
6. **Slash snap** — `S/slash.Chromatic Slash` Size `0:8.58 0.1:10.3 0.2:10.5 0.3:10.6 0.4:10.7 ... 1:10.7`, Transparency `0:0 1:0`, rot 155, rs -300. 85% of the length on frame 1, final size by 20%; no transparency fade because the flipbook's last frames dissolve the crescent.

### 4.4 Squash, rotation
- Squash on long ground slashes: `S/ground slash.slash2` Sq 2.3, `Beam Slash 1` Sq 3, `fade`/`wave`/`crack` Sq 2 — a square texture stretched along the scar.
- Squash for streaks: `C/flashstep` Sq `0:3 1:0.9` (starts 3x stretched then relaxes) at life 0.03 s.
- Random squash: `C/Images/0052` and `C/Basic Flame Wisp#3` Sq `0±3`, `S/ground slash.smoke.Spike` Sq `0±1`, `S/impact.Star138` Sq `0:-0.013±0.309 1:-0.245±0.206` — each flash has a different aspect.
- Fire aspect: Box puffs Sq 0.4 (taller), Disc flames Sq -0.5 (wider), `Fir` Sq `0:0.188 1:1.09` (grows taller as it dies).
- Rotation: crescents get a **fixed** Rotation (55, 75, 95, 140, 155, 175, -75, -100 in `S/slash.*`) plus a fixed RotSpeed (-400..600); radial textures get random rot ±360 and rs 0; embers/specks get random rs ±200-400; crescent floor slivers rs -500..-1000; wind arcs rs ±20-100.

---

## 5. Colour / value and light

- **LightEmission distribution** (311): 0 x190, 1 x33, -1 x20, 0.6 x16, 0.3 x14, 0.4 x8, 0.5 x6, 0.7 x4, 0.2 x3, -3 x3, -2 x2, -7 x2, 0.65/0.9 x2, -5/-0.3/3/0.8/0.45/0.1 x1. **61% are LE 0** — the opposite of "additive LE 1 everywhere". LE 1 is used for faint wind/rings (Br 0.01-2), black-bg textures (`W/winds.winds`, `C/floor.Circle Radial Fading`, `C/Line Spec 27`, `Line Spec 28`) where additive hides the background, and a few floor pops at Br 3-4.
- **Brightness**: 15 x90, 25 x45, 10 x25, 40 x6 on LE 0 orange. High Br with LE 0 gives an HDR-bright but alpha-blended (opaque, saturated) orange that blooms without washing to white.
- **Negative LE** (28 emitters): -1 on flames/embers and crescent slivers (`C/floor.floor part.Fire45`, `S/ground slash.Basic Flame Wisp`, `S/slash.Blurry Slash`, `C/floor.Glowy spec`, `C/floor.Images/2355`, `great flame`, `Fir`), -2 on `C/floor.double sided`, -3 on `C/flashstep#1` (black) and floor specks, -5 on `S/slash.crsacsac`, -7 on `Spike` (with Br 40). Always paired with Br 10-40 and LI 0. In practice these stay dense and saturated where they overlap additive layers (the convention in this study set: negative LE = "keep this colour solid over bright stuff").
- **Dark layers**: 43 emitters are pure #000000 (plus 2 with black-start ramps, plus `#63180E`, `#3B3B3B`, `#4B4B4B`). They mirror the bright set in every beat: floor black rings (`C/floor` 17), impact black layers (`S/impact` 7), black slash crescents (`S/slash.Blurry slash#1/#2`), black sparks (`S/slash.OffCentered Spec 1#1` n11), black core flicker (`C/flashstep#1`, `C/Abstract Fire Shrinking 4x4`, `C/Basic Flame Wisp#1`), all black ground decals (`C/floor.floor part.ground *`). LE on black (0.2-0.9) sets how strongly they darken.
- **Colour ramps that end black**: slash-arc Disc family `#FF3C15 -> #661111 (0.615) -> #000000`, `C/floor.Impact1` `#FF3C15 -> #090201 (0.682) -> #000000`; ramps that **start** black: `S/impact.Simple Glowing Star` / `Cartoony Shards` `#000000 -> #100502 -> #C03D1C -> #FF6C0A`, `S/slash parts.Fire21` black to 0.202, `C/floor.Downwards Impact` black -> orange, `S/ground slash.spec.Star11` black to 0.363.
- **Hue**: one narrow band, #FF2B2B (red) to #FFE139 (yellow), centre #FF4A26-#FF5521. Yellow only appears at t=0 of the `fire`/`great flame`/`smoke` ramps; red at the end (`#FF2B2B`, `#9D1004` in `glowy blur`, `#992511` in `360 Slash`, `#71290C` in `Circ`). Greys for smoke (#434343-#C2C2C2), one dark-red smoke (`C/floor.smok.darksmoke#2` #63180E), and two off-palette accents: green leaves (`S/ground slash.spec.Leaf Particle` #317A24, `Spinning Leaf` texture is green) and the rainbow ring (`C/glow.Images/15501971863_2`).
- **LightInfluence**: 0 on 271 emitters (fire/flash self-lit); 1 on 30 (windup rings, black floor rings, `S/ground slash.slash`, `Unfinished fade`); 0.75 on lit smoke `big`/`12302665387_2` so smoke takes scene light.
- **Real light**: one PointLight `C/PointLightCharge` #FF6629 Br 15 Range 10, disabled in the asset (runtime toggles it during charge).
- **Meshes are faint**: mesh Part transparency starts at 0.6-0.96 (`M/charge.mesh.shockwave fire` 0.6, `grouped swirl` 0.8/0.83, `black tornado` 0.91, `M/slash.Model` 0.96); decals start 0.8. Particles carry the value; meshes add structure.

---

## 6. Meshes and blending

| layer | mesh | material / colour / decal | Start -> End (size, offset rel R, rot) | timing / motion attrs | particles placed against it |
|---|---|---|---|---|---|
| `M/windup.RunGrad` | 8501563708 dome (SpecialMesh) | Part transp 1; Decal Top 13348146849 (soft donut ring) Color3 **HDR 3.922**, Transparency_Start 0.8 -> 1 | 0.39x2.64x2.58 scale (0.017,0.088,0.083) at (0,-1.81,1.12) rot (0,180,89.8) -> 4.08x15.19x15.15 scale (0.178,0.505,0.487) at (0,-3.34,1.12) rot (0.2,-90,90) | EffectDuration 1, n1 | Centre matches `W/winds` (0,-2.95,1.35). Grows to 15 studs while the ring sprites grow 3->11..14: the decal ring is the outermost edge, particles fill inside. |
| `M/windup.Wind Decal` | 8501563708 | Decal Top 18863726865 (white swirl spiral), 0.8 -> 1 | 5.75x2.52x2.53 at (0.05,1.03,1.5) rot (-0.3,90,90) -> 4.98x20.05x20.01 at (0.07,-2.64,1.5) rot (0.2,-48.9,90.2) | Duration 0.795, Part Cubic Out, Decal Cubic Out, Mesh Sine Out | Drops 3.7 studs from chest to floor while widening 2.5 -> 20 and yawing ~139 deg: a swirl that lands on the wind rings. |
| `M/charge.mesh.shockwave fire` | 750305703 thin ring | **Neon** #F85119, Part transp 0.6 -> 1 | 2x3.875x2 at (0.07,-2.74,0.88) -> 37.4x1.875x37.95 at (0.07,-1.41,0.88); MeshEmitter keys: Size (0.001,0.999,0.001) held to 0.15 s, then 24.1x2.82x23.4 at 0.333 s | Rate 8 for EmitDuration 0.4 (~3 rings), EffectDuration 0.25-0.35 | 37-studs neon ring vs floor ring sprites 12-18 studs: mesh ring is ~2x the sprite rings and sits 1.3 studs above the floor sprites, so rings never z-fight. |
| `M/charge.mesh.black tornado` | 4681227436 wrap swirl | Neon #FFFFFF, transp 0.91 -> 1 | 14.2x5.45x14.06 rot Y-25 at y-0.89 -> 40.1x12.96x38.8 rot Y-156.7 at y+0.49 | EffectDuration 1.5-2, Speed_End 0.7 over 0.133, SpreadAngle (0,90,0) | Faint white spiral 14 -> 40 studs; covers the same footprint as `C/wind` (up to 27-28 studs) and slightly beyond. |
| `M/charge.mesh.Mesh2` | 136867373491158 bowl | Part transp 1; **16 Decals (Front) = flipbook frames** 1..16 of fire-crack burst textures; Start Color3 #313131 -> End #FFFFFF; main Decal Transparency_End 1 | 4.2x2.72x6.84 scale (0.796,0.322,0.808) at y-3.22 -> 17.4x17.87x28.09 scale (3.3,2.11,3.32) at y+0.83 rot Y-90 | EmitCount 3, MinInitRot Y -360..MaxInitRot 360, SpreadAngle (0,180,0), EffectDuration 2.5 | Three randomly yawed bowls of animated fire-cracks, starting at the floor (y-3.22 ~ floor attachment) and rising 4 studs; decals tint dark (#313131) to white as they open. Same floor point as `C/floor` rings. |
| `M/charge.mesh.grouped swirl.Start mesh` | 15686256196 swirl ribbons | Neon #FF5420, 0.83 -> 1 | 4.46 cube at y-2.58 rot Y90 -> 14.09x16x14.09 at y+4.55 | Rate 5 for 0.4 s, EffectDuration 1, MaxInitRot Y360, Part_RotSpeed 7 -> 1 | Rises 7 studs from the floor while the floor fire (`C/floor.floor part.*`, acc +50..80) also rises: mesh = spiral, particles = tongues. |
| `M/charge.mesh.grouped swirl.Swirl mesh` | 15686256212 swirl ribbons | Neon #FF5420, 0.8 -> 1 | 3.4x5.1x3.4 at (0,-2.57,1.59) -> 10.75x12.98x10.75 at y+1.34 | Rate 5 for 0.4 s, EffectDuration 1, RotSpeed 5 -> 1 | Inner swirl (smaller, slower) inside the outer one: two spin speeds (7 and 5 decaying to 1). |
| `M/slash.Model` | 4681227436 wrap swirl | Neon #F8F8F8, **0.96** -> 1 | 18.99x3.13x18.99 rot (74.9,90,0) at (-1.12,1.48,-0.42) -> 39.27x9.06x39.75 rot (-39.9,-167,70.2) at (0.45,1.02,-0.38) | EffectDuration 1.4, Speed_End 0.7 over 0.1 s | A 19 -> 39-stud ghost wrap centred on the 21-stud slash-arc circle; at 0.96 transparency it is a white sheen across the fire arc. |

Blending relationships:
- **Co-location**: every mesh centre is within 1.6 studs of its beat's particle attachment (windup meshes at (0,*,1.12-1.5) vs `W/winds` (0,-2.95,1.35); charge meshes at (0.07,*,0.88) vs `C/` (0,*,1.23); `M/slash.Model` at (-1.1..0.4, 1-1.5, -0.4) vs `S/` root).
- **Size ratios**: mesh end sizes are 1.5-3x the particle sizes they surround: windup decal ring 15-20 vs particle rings 11-14; charge neon ring 37.4 vs floor sprites 12-18; tornado 40 vs wind sprites 26-28; slash wrap 39.7 vs the 21-stud fire arc. Meshes are the outer silhouette; particles fill and texture the inside.
- **Value relationship**: meshes start 0.6-0.96 transparent (Neon or HDR decal), particles are LE 0 / Br 15-25 opaque orange. Meshes never compete with the particle core; they add a faint coloured motion layer.
- **Timing offsets**: mesh layers start at beat t=0 and live 0.25-2.5 s; particle flashes finish in 0.05-0.2 s. So the meshes carry the after-motion (spin decay 7->1, Speed 1->0.7) after the particle hit is gone. Ground scorch particles (dl 0.2, life 2-5) outlast all charge meshes.
- **Hiding edges / texture on top**: mesh edges of the neon ring and swirls are hidden by the floor ring strobe (17 bright + 17 black ring sprites at the same centre, 1->18 studs), and the bowl decals sit under the floor fire licks. The ring-to-ring ordering uses ZOffset on sprites only: glow -1..-0.5 (back), black rings 0, bright floor rings 0.1-1, smoke 2-3, star flashes 2-4 (front).
- **ZOffset ordering in the slash**: `S/impact.Simple Glowing Star` Z 4, `Cartoony Shards` Z 3, sparks Z 3, slash-arc Disc bursts Z 3, Box puffs Z 1, slash crescents Z 0.5, black `Impact6122#2` and `innerglowring#2` Z -1, ground fire Z -1. Bright shapes in front, dark discs behind.

---

## 7. Rules this effect teaches

Contrast with the builder's beginner habits:
- Static single-image sprites -> here 204 of 311 emitters are flipbooks (189 4x4, 7 8x8, 6 2x2, 2 Custom); 140 distinct textures.
- Additive LE 1 everywhere -> here LE 0 on 190 (61%), LE 1 on 33 (11%), negative LE on 28.
- 2-3 key curves -> here ~110 emitters have 10-19-key eased size curves and transparency curves use holds, random-envelope cut keys and fade-ins.
- Continuous sprite streams for lines -> here the fire line is 100 n1 bursts from 5 line-shaped Box volumes; no emitter runs continuously except short 0.3-1.3 s rate windows.
- Stacking beams for one shape -> 0 beams; the slash is 8 single crescent flipbooks with fixed Rotation + RotSpeed.

Rules:
1. **Draw lines with burst volumes, not streams.** Put n1 emitters in elongated invisible Parts (1.5x10x1.5) along the shape and emit once; 20 emitters x 5 segments = 100 unique flames at t=0. (`S/slash parts.Part.*`)
2. **Default to LE 0 + Brightness 10-25 for the hot core.** 190 of 311 emitters are LE 0; impact pops are LE 0 Br 15-25. Reserve LE 1 for faint wind (Br 0.01-2) and black-background textures. (`S/impact.*`, `W/winds.winds`, `C/floor.Circle Radial Fading`)
3. **Every bright layer gets a black twin.** Same texture family, colour #000000, LE 0.2-0.6, same or larger size, Z behind (0 to -1), longer life (0.35-2 s vs 0.05-0.2). 43 black emitters across all beats. (`C/floor.Impact6122*`, `S/impact.Impact216`, `S/slash.Blurry slash#1`, `C/flashstep#1`)
4. **Use LE on black as a darkness dial.** Black at LE 0 = full darkening, LE 0.6 ~ 40% darkening, LE 0.9 nearly invisible. (`C/floor.68` LE 0.2, `C/floor.Impact6122#1` 0.6, `C/floor.Flower Shockwave` 0.9)
5. **Flash frames are 1-6 frames long and fully opaque.** Life 0.003-0.1 s with `T 0:0 1:0`; don't fade what nobody can see. 44 emitters. (`C/Images/0052` life 0.003, `S/impact.Unique Halftone` 0.05, `S/impact.Impact40` 0.07-0.09)
6. **Strobe the charge.** Emit 1-5 per burst at rate 25-50 for 0.3-0.5 s with life 0.04-0.2 s and Size/Squash envelopes (±1.5-15, Sq 0±3) so each frame shows a new silhouette. (`C/Star103` rate 30, `C/flashstep` rate 50, `C/floor.Downwards Impact` rate 45, `C/floor.Circular Smack#2` ±15)
7. **Hold opaque, then cut with a random envelope.** Fire/sparks: `0:0 0.716-0.834:0 (0.817-0.867):~0.53±0.46 1:1`. (`S/slash parts.*` TR-hold, `S/impact.Diamond Spec 2`, `C/Part.Fire124`)
8. **Burst particles pop to full size in <=10% of life.** `0:0 0.1:2±1 1:0` (fire), `0:8.58 0.1:10.3` (slash), `0:0 0.098:13.3` (star). (`S/slash parts.Part.1`, `S/slash.Chromatic Slash`, `C/ParticleEmitter`)
9. **Shockwave rings use expo-out size**: 50% of growth by t=0.1, >90% by t=0.33 (SZ-out17/18), and live 0.1-0.2 s so the flipbook plays at 80-160 fps. (`C/floor.*`)
10. **OneShot flipbook speed = 16 / life.** Hits: 80-400 fps (life 0.04-0.2); fire: 15-50 fps (0.3-1.0 s); ground erosion: 2-15 fps (4-7 s). Pick lifetime by the fps you want. (`S/impact.Simple Glowing Star` 229-400, `S/slash parts.Fire124` 15-34, `S/ground slash.fade` 2.3)
11. **Slash = few crescent flipbooks with fixed Rotation and a RotSpeed sweep.** 8 sprites, n1-n2, VPerp, Rotation 55-175 set per sprite, RotSpeed 300-600, life 0.09-0.35, constant size 7.4-15; two of them black. (`S/slash.*`)
12. **Cool fire to black in the colour ramp, not just transparency.** `#FF3C15 -> #661111 at 0.615 -> #000000` while still opaque until 0.774. (`S/slash parts.Part.1/2/3/6/spike/Candle Flame`)
13. **Start hit shapes black, end orange** for a dark first frame: `0:#000000 0.261:#100502 0.536:#C03D1C 1:#FF6C0A` on a shrinking star. (`S/impact.Simple Glowing Star InOut4x4`, `S/impact.Cartoony Shards Impact`)
14. **Negative LE (-1 to -7) + Br 15-40 for embers, licks and smears** that must stay saturated on top of additive layers. (`C/floor.floor part.Fire45` -1/15, `S/slash.crsacsac` -5/10, `S/ground slash.smoke.Spike` -7/40)
15. **Sparks: constant size, drag 1-7, VelocityParallel, spin ±200-400, n7-25, ~18% black.** (`S/slash.OffCentered Spec 1#1-#4`, `S/ground slash.spec.*`)
16. **Off-centre textures + RotSpeed = free arc motion.** A dot placed off-centre (`15419184068`) tumbles in a circle when spun (rs ±200-400). (`S/impact.OffCentered Spec 1`, `C/OffCentered Spec 1`)
17. **Spin only what has a direction.** Radial rings: rot ±360, rs 0. Crescents/arcs: rs 20-1000. (`C/floor.Circle2` rs 0 vs `C/floor.double sided` rs -1000, `C/wind.swirls` rs 20-100)
18. **Smoke: fast-out, high drag, grey with a darker middle.** Speed 15-80, drag 2-10, colour `#939393 -> #5B5B5B -> #939393`, start transparency 0.17-0.64, >0.85 by 20-30% life; one layer tinted dark red (#63180E). (`W/smokgun.*`, `C/floor.smok.*`)
19. **Ground marks: stack 5-7 black decal sprites with staggered lives 1.6-7 s** and Brightness 0 or LE 0.3-0.9, slow 2-15 fps erosion flipbooks, Squash 2-3 for long scars. (`C/floor.floor part.ground *`, `S/ground slash.*`)
20. **Wind is huge and almost invisible.** 15-28 studs, Brightness 0.01-0.3 or start transparency 0.57-0.92, expo-out size (half size by 10% life), LockedToPart for impact rings. (`C/wind.17`, `S/impact.WindRein`, `S/impact.Wind#1`)
21. **Glow = one LE 0 Br 15 sprite behind everything** (ZOffset -0.5..-1), 3->18-22 growth, near-linear fade over 0.5-1.6 s, plus a halftone or rainbow-fringe variant for texture. (`C/glow.*`)
22. **Meshes are faint outer silhouettes 1.5-3x the particle size**, transparency 0.6-0.96, Neon or HDR decal, living 0.25-2.5 s with decaying spin (RotSpeed 7->1, 5->1) after the particle hit is gone. (`M/charge.mesh.*`, `M/slash.Model`, `M/windup.*`)
23. **Mesh flipbook via decals**: 16 Decals on one mesh (frames 1..16), dark tint start #313131 -> #FFFFFF, EmitCount 3 with random yaw ±360. (`M/charge.mesh.Mesh2`)
24. **ZOffset layering**: glow -1..-0.5 < dark discs -1..0 < slash 0.5 < box puffs 1 < disc bursts, sparks 3 < hit stars 3-4; smoke 2-3 in front of floor rings. (`S/impact.*`, `S/slash parts.*`, `C/glow.*`, `C/floor.smok.*`)
25. **Use TimeScale 0.4-0.9 to slow single layers** (crescent, spikes, smoke) instead of changing all lifetimes: `S/slash.Blurry Slash` TS 0.4 (0.12 -> 0.3 s real), `Spike` TS 0.5, smoke TS 0.7-0.9. (`S/slash.Blurry Slash`, `C/Spike`, `C/floor.smok.darksmoke#1`)
