# idfk: breakdown (study_6, workspace.study.idfk)

All paths below are relative to `idfk.` (so `Slam.Misc.Attachment.Black1` means `workspace.study.idfk.Slam.Misc.Attachment.Black1`).
"J" means the `Jump` beat, "S" means `Slam`, "X" means `Slash`. When a J and an S emitter have the same name, their property values are identical (12 such pairs, checked by property-for-property comparison); I cite them as `J|S.Impact.ig`.
Counts: 70 ParticleEmitters, 22 Beams, 8 Start/End mesh layers in Jump and 14 in Slam (10 MeshPart pairs + 4 decal-cone MeshFlippys), 1 Highlight, 1 LocalScript.
Values are the real Roblox properties (`p`). Plugin attributes such as `Size_Start` and `Transparency_Start` are curve-generator metadata. They sometimes disagree with the property: for example, `J.Impact.ig` has the attribute `Transparency_Start=1` but its real Transparency is `0:0 1:0`. I always quote the property.

---

## 1. Structure

### 1.1 Organisation

| Folder / part | Pivot (rel. root) | What it is |
|---|---|---|
| `Guts2` | HRP at (0, 23.75, 4.94) | Moon-Animator R6 dummy with a sword `Guts2.Right Arm.Handle` (mesh 15362559913) and `Guts2.Highlight` (FillColor #FF5640, Fill/OutlineTransparency 1, DepthMode AlwaysOnTop). The highlight is parked invisible and is presumably tweened in as a red body flash. |
| `Jump` (Part 0.5^3, transparent) | (0, 20.75, 4.94), at foot level under the HRP | Take-off burst: `Impact` (flash), `Impact.Down` (vertical streaks), `Smoke` + `Smoke.Other` (smoke pack), `Meshses` (5 mesh layers + 2 wind meshes) |
| `Slash` (Part) | (0, 23.75, 4.94), at HRP height | Air slash: `Attachment` (rot Z 90): 8 crescent flipbooks; `Attachment.wind`: 4 wind rings; `BeamSlash`: 2 beams; `Ground` (0,-3,-12): 7 ground-scar emitters 12 studs ahead |
| `Slam` (Part) | (0, 20.75, -1.56), foot level, 6.5 studs ahead of Jump | Landing: everything J has plus `Smoke.Ground` (4 ground rings), `Misc` (rocks, specks, dark/red bursts, glow), `MeshFlippys` (4 decal-flipbook cones), `Beams` (ground slashes, debris arcs, wind vortex), 2 extra meshes |
| `VFX.1` | n/a | Moon Animator 2 save: `VFX.1.Rig` (7 joint tracks) and `VFX.1.MarkerTrack` with markers at frames **6, 53, 55** |
| `VFX.Yo` (LocalScript) | n/a | Its only content is the comment `-- dis the moon 2 save -- put in ServerStorage -> MoonAnimator2Saves`. There is no runtime code. Emission is driven by the Forge/VFX plugin attributes (`EmitCount`, `EmitDelay`, `EffectDuration`, ...) when the markers fire. |

Every emitter has `Enabled=false` and fires once by `EmitCount`. All 70 particle `EmitDelay` values are 0 and every `EmitDuration` is 0. There are **no continuous Rate streams**. Inside a beat, all sequencing comes from (a) mesh-layer `EmitDelay` (0 / 0.075 / 0.1 / 0.15 / 0.2 s), (b) different Lifetimes, and (c) holds in transparency curves.

### 1.2 Beat timing (markers)
At Moon Animator's 60 fps, the markers fall at frame 6 = **0.10 s**, 53 = **0.883 s** and 55 = **0.917 s** (`VFX.1.MarkerTrack.6/.53/.55`). The markers only carry frame numbers, so which beat each one fires is my inference from the pivots. Jump sits at the feet at the start position, so it plausibly goes at 0.10 s. Slash sits at HRP height and its ground scar lands 12 studs ahead (`Slash.Ground` pos (0,-3,-12)), so it plausibly goes at 0.883 s. Slam sits at the landing spot 6.5 studs ahead, so it plausibly goes at 0.917 s. On that reading, the slash and the slam are **2 frames (33 ms) apart**: the slash reads first and the ground explodes immediately after.

### 1.3 Timeline per beat (s, relative to its marker; TimeScale applied)

**Jump (t0 ≈ 0.10 s)**
| t | Event | Path |
|---|---|---|
| 0.00-0.05 | 5-layer flash: 4 collapsing stars + 1 expanding ring (3 render frames) | `Jump.Impact.ig/14/31/HIT EFFECTS 2/Images/133` |
| 0.00-0.10 | 2 vertical crown streaks squash 0→5; Circle16 to 0.20 | `Jump.Impact.Down.*`, `Jump.Impact.Down.wite.Images/Circle16` |
| 0.00-0.10 | Spike mesh wide→tall pillar (inhale), orange crown wide→tall (stays opaque) | `Jump.Meshses.Impact.2_Back`, `.3_Back` |
| 0.00-0.35 / 0.40 | Black spiky crown (upside down) and black ring expanding | `Jump.Meshses.Shockwave.2.sharp`, `.Shockwave.1.shockwave` |
| 0.10-0.50 | White ring, same mesh, 0.1 s later | `Jump.Meshses.Shockwave.1_wite.shockwave` |
| 0.15-0.30 | Spike pillar → wide burst (exhale) | `Jump.Meshses.Impact.2.MeshPartMesh` |
| 0.00-0.6/1.0 | 2 swirl wind meshes, random yaw, spin decay | `Jump.Meshses.Wind.windig` |
| 0.20-2.20 | Ring-with-wisps wind mesh to 60 studs | `Jump.Meshses.Wind.windig2` |
| 0.00-2.0 | 4×15 white puff burst, then the grey smoke pack (0.3-1.9 s lifetimes) | `Jump.Smoke.*`, `Jump.Smoke.Other.*` |

**Slash (t0 ≈ 0.883 s)**
| t | Event | Path |
|---|---|---|
| 0.00-0.15 | Bright + black beam slash, 33 studs tall, width 40→0 | `Slash.BeamSlash.1.Beam Slash 1/2` |
| 0.00-0.15…0.40 | 8 crescent flipbooks rotating 280-700°/s | `Slash.Attachment.*` |
| 0.00-0.20 | Ground scar: black crack, red glow line, red burst | `Slash.Ground.Attachment.*` |
| 0.20-1.50 | Dark ground crack lingers | `Slash.Ground.Attachment.Dark Ground Crack` |
| 0.00-1.0 | 4 wind rings expanding to 25-28 studs | `Slash.Attachment.wind.*` |

**Slam (t0 ≈ 0.917 s)**: the same flash, streak and smoke as Jump, plus:
| t | Event | Path |
|---|---|---|
| 0.00-0.40 | Orange spiral-spike mesh 9×30 → 35×25, spin 2→0.1 | `Slam.Meshses.Impact.1` |
| 0.075-0.225 | Orange crown 5×25 → 35×15 | `Slam.Meshses.Impact.3` |
| 0.00-0.30 | 3 red ground-slash beam pairs (width 31→0) | `Slam.Beams.SlashesIg.*` |
| 0.00-0.43…0.57 | Dark clump bursts (TimeScale 0.7), red bursts, embers | `Slam.Misc.Attachment.*` |
| 0.00-0.60 | Red veil glow, size 45→60, Z +5 (Lifetime 0.3 / TimeScale 0.5) | `Slam.Misc.Attachment.Glow` |
| 0.00-0.8 | Debris and leaf beams, width 4→32, spin 90° | `Slam.Beams.Bem1` |
| 0.00-1.0/1.2 | 4+4 radial wind-vortex beams, width 10→120, spin -180° | `Slam.Beams.windbeam`, `Slam.Beams.Wind2` |
| 0.00-1.2 | 4 decal-flipbook cones (HDR 10 white / HDR orange) | `Slam.MeshFlippys.1-4` |
| 0.00-1.2 | Flat ground rings 20-30 ±15 studs | `Slam.Smoke.Ground.*` |
| 0.00-2.0 | Rocks (gravity -30), specks (1.2-1.7 s), embers | `Slam.Misc.Rocks.*`, `Slam.Misc.Specs.*` |

---

## 2. Particle roles

Notation: `life` = Lifetime (s); `n` = EmitCount; `fps` = effective flipbook frames per second. For OneShot this is frames ÷ (Lifetime ÷ TimeScale), because OneShot ignores FlipbookFramerate. For Loop it is the framerate. `Spd/Drag/Acc/Spread/Dir`: Shape is Box/Volume/Outward unless noted. `Orient`: VPerp = VelocityPerpendicular, VPar = VelocityParallel, FC = FacingCamera, FCWU = FacingCameraWorldUp. `±` = envelope. Curves marked "18k S-ease" are the plugin's 18-key ease-in-out (key times 0, .057, .108, .154, .282, .327, .374, .425, .477, .532, .588, .646, .704, .762, .822, .881, .94, 1). For a curve from A to B, the value at those times is A + (B−A)·{0, .04, .108, .194, .476, .594, .703, .788, .865, .918, .956, .981, .997(..)…, 1}.

### 2.1 Core flash: collapsing star stack (J and S identical)
| Path | Tex (looks like) | Flip | life | n | Size | Transp | Colour / LE / Br / LI | Motion | Orient / Rot / Z |
|---|---|---|---|---|---|---|---|---|---|
| `J|S.Impact.ig` | 12402852980: soft white radial starburst with dark centre | None | 0.05 | 2 | 15→1, 18k S-ease | 0 const | #FFFFFF / 0 / 5 / 0 | spd 0.001 | VPerp, Rot ±360, Z 0 |
| `J|S.Impact.31` | 12402865750: blurrier, sparser starburst | None | 0.05 | 2 | 25→1, 18k | 0 | #FFFFFF / 0 / 5 / 0 | 0.001 | VPerp, ±360, Z 0 |
| `J|S.Impact.HIT EFFECTS 2` | 10198439352: 4x4 small sparkle shards | 4x4 OneShot: 16 frames/0.05 s = 320 fps, so about 3 frames are seen at 60 Hz | 0.05 | 2 | **40**→1, 18k | 0 | #FF8418 / 0 / **25** / 0 | 0.001 | VPerp, ±360 |
| `J|S.Impact.Images/133` | 16892305780: sharp spiky star | None | 0.05 | **4** | 25→1, 18k | 0 | #FF4E13 / 0 / 25 / 0 | 0.001 | VPerp, ±360 |
| `J|S.Impact.14` | 12386396405: faint soft radial burst ring | None | 0.05 | 2 | **20→30** (grows), 18k | **0.8→1**, 14 keys | #FFFFFF / 0 / 5 / 0 | 0.001 | VPerp, ±360 |

Why it works. At 60 Hz a 0.05 s particle shows **3 frames**: about t=0 (size 40), t≈0.33 (about 19) and t≈0.67 (about 3). The flash **implodes** in 3 frames while the faint ring `Impact.14` expands 20→30. The opposite motion of core and ring is what makes it read as a hit rather than a static blob. The stack has 13 sprites with random Rotation ±360, so the star silhouette never repeats between hits. The colour comes from **LE 0 + Brightness 25**, not from additive blending. Orange FF8418/FF4E13 stays saturated against the white Br 5 stars instead of summing to white.

### 2.2 Vertical crown streaks (J and S identical)
| Path | Tex | Flip | life | n | Size | Squash | Transp | Colour/LE/Br | Orient / Z |
|---|---|---|---|---|---|---|---|---|---|
| `J|S.Impact.Down.Images/49437777c39a9550006b21fb11f51781` | 89314095553227: white splash-crown shards | 2x2 OneShot, 4/0.1 s = 40 fps (all 4 frames seen) | 0.1 | 4 | 15→1 18k | **0→5** 18k | 0 | #FF4E13 / 0 / 25 | FCWU, rot 0, Z 0 |
| `J|S.Impact.Down.Images/Add21 (1)` | 8214516794: white shard fan **on black bg** | None | 0.1 | 4 | 15→1 | 0→5 | 0 | #FF4E13 / **1** / 25 | FCWU, Z 0.1 |
| `J|S.Impact.Down.wite.Images/Circle16` | 11037297979: radial petal burst **on black bg** | None | 0.2 | 4 | 15→1 | 0→5 | 0 | #FFFFFF / 1 / 25 | FCWU, Z **-0.5** |

The emitters sit on `Impact.Down` (y +12.5) and `Impact.Down.wite` (-10.5 under it). With spread 0, FCWU and squash growing to 5, each sprite becomes a thin upright spike that shrinks into a needle. They overlap the spike-pillar meshes `Meshses.Impact.2` and `2_Back`, which are 60 studs tall at y +9.9. LE 1 is used only on the two textures authored on black. The orange version sits in front (Z 0.1) and the white one behind (Z -0.5), so the hot white reads as a halo behind the orange.

### 2.3 White puff burst (J and S identical)
| Path | Tex | Flip / fps | life | n | Size | Transp | Col/LE/Br | Spd/Drag | Spread/Dir | Orient |
|---|---|---|---|---|---|---|---|---|---|---|
| `J|S.Smoke.FLAME PARTICLE` | 14641036736: 4x4 small white puff clumps | 4x4 OneShot, 11-27 fps | 0.6-1.4 | 15 | 5→15 ±5, 18k | 0.7→1, 16k | #FFF / 0 / 1 | 50-70 / 5 | [25, 280] Front | FC |
| `J|S.Smoke.Flamethrower particle flipbook` | 11509655546: 8x8 tiny flame puffs | 8x8 OneShot, 46-107 fps | 0.6-1.4 | 15 | 5→15 ±5 | 0.7→1 | #FFF / 0 / 1 | 20-70 / 5 | [25, 280] | FC |
| `J|S.Smoke.Images/IMG_3488` | 93976403557449: big cloud on black bg | None | 0.6-1.4 | 15 | 5 ±5 const | 0.8→1, 14k | #FFF / **1** / 1 | 12-120 / 5 | [25, 280] | VPerp, squash 0→1 ±0.5 |
| `J|S.Smoke.Images/Smoke01` | 107546478946602: soft grey cloud | None | **1.4-2** | 15 | 5 ±5 const | 0.7→1 | #FFF / 0 / 1 | 20-120 / 5 | [25, 280] | VPerp |

These are flame flipbooks repurposed as **white** smoke: the authored puff turbulence animates while LE 0 and Br 1 keep them matte. SpreadAngle (25, 280) aimed Front gives a wide, flat fan, which is a ground-hugging dust skirt. The start transparency is 0.7-0.8, so 60 sprites never white out the frame. Drag 5 with speeds up to 120 gives a fast outward kick, then the puffs hang.

### 2.4 Grey smoke pack (J only, `Jump.Smoke.Other`; all colour #9D9D9D→#646464, darkening with age)
| Path (tex) | Flip / fps | life | n | Size | Transp | LE / Br / LI | Spd / Drag | Orient / RotSpd / Z / Locked |
|---|---|---|---|---|---|---|---|---|
| `.smoke1` (92256100738715 soft blob) | None | 0.60-0.91 | 2 | 0→7.0 ±1, 12k ease-out | 0→1, 11k ease-in | 0.15 / 1 / **0.75** | **64-192 / 8.2** | FC, Z **-2** |
| `.SmokeGround2` (129439214802271 4x4 white cartoon puffs) | 4x4 OneShot 32 fps | 0.5 | 2 | 0→5.5 12k | **1→0.522 (t .23)→0.852 (.602)→1** | **-1** / 4.85 / 0 | 9-73 / 3.2 | FC, rot ±10/s, **Locked** |
| `.SmokeGround` (99243995635638 dense soft cloud) | None | 0.4 | 2 | 0→5.5 | 1→0.587 (.188)→0.852→1 | 0 / 1 / **1** | 2-101 / 2.4 | FC, Locked |
| `.Rocks` #1 (81575182597575 2x2 grey rocks) | 2x2 PingPong 1-3 fps, **StartRandom**, which acts as a variant picker | 0.3-0.6 | 2 | 1.57→0.4 ±0.54 | 0 | -0.2 / 3 / 0 | **152 / 1.9** | FC, Z **2** |
| `.Rocks` #2 (same tex) | 2x2 OneShot@0 StartRandom | 0.3-0.6 | 2 | 0.4 ±0.4, pop to 0.545 ±0.64 at t .016 | 0 | 0 / 5 / 0.5 | 152 / 1.9 | FC, Z 0.3, #64766B |
| `.Smoke` (116535655897049 dense soft grey) | None | 0.4-0.7 | 2 | 0→5.3 ±2.1 | 0→0.549 ±.087 (.1)→0.831→0.913→1 | 0.4 / 1 / 0 | 27-55 / 0 | FC, rot ±15, Z -0.5 |
| `.Smoke` (109916114854926 faint wisp) | None | 0.79-1.89 | 2 | 0→9.5, slow-in | **1→0 (t .044)→0.229 (.508)→0.876 (.746)→1** | 0.3 / **0** / 1 | 12-45 / 3.8 | FCWU, rot ±3.2/s |
| `.Smoke` (125085407527682 4x4 detailed puffs) | 4x4 OneShot, TS 0.7, so life 0.86-1.43 s, 11-19 fps | 0.6-1 | 2 | 0→7.5 ±0.5 | 0.492→0.693→0.892→0.968→1 (envelopes .03-.09) | **-0.3** / 0 / 1 | 18-82 / 4.2 | FC, Z **1.25** |
| `.SmokeWind` (118726955290846 diagonal smoke streak) | None | 0.4 | 2 | 0→16.9 | 1→0.841 (.059)→1 | **-0.5** / 4 / 0 | 27-92 / 2.5 | **VPar** (streaks along velocity) |
| `.goatedngl` ×2 (104565188420017 fluffy swirl puff) | None | 0.47-1.58 / 0.63-1.1 | 2 | 0→5.2 ±1.3 / 0→6.1 ±1.2 | 1→0.57→0.457 (.114)→1 / 1→0.731 (.129)→1 | 0 / 2 / 1 | 19-92 / 2.2-5 | FCWU/FC, TS **0.7/0.6** |

All pack emitters use SpreadAngle (0, 180) aimed Right: a flat 180° half-disc fan. Why it works: there are **10 different smoke textures at n=2 each**, rather than one texture at n=20. Lifetimes are staggered 0.3→1.9 s, so the smoke thins out in steps instead of all at once. Transparency starts at 1 and pops in within the first 4-23% of life, so nothing appears at full opacity on frame 0. Sizes start at 0 with ease-out growth. The "pop" in `.Smoke` (1→0 by t=0.044) makes it read instantly. **LightInfluence 1 on 5 emitters** lets scene light shade the smoke, and the grey-darkening gradient plus Br 0 / negative LE keeps it from glowing.

### 2.5 Ground rings (S only, `Slam.Smoke.Ground`, all dir Bottom + VPerp, which lays them flat on the ground)
| Path | Tex | life | n | Size | Transp | LE/Br | Spread | Z |
|---|---|---|---|---|---|---|---|---|
| `.14` | 12386396405 soft radial burst | 0.6-1.2 | 4 | 0→25 **±10**, 20 keys, overshoot 25.124 at t .873 then 25 | 0.5→1 18k | 0 / 1 | 25 | 0.1 |
| `.Images/Circle16` | 11037297979 petal burst, black bg | 0.4-0.8 | 2 | 0→20 **±15** | 0.75→1 | 1 / 1 | 10 | 0.1 |
| `.Images/GroundWind` | 13131393513 thin broken ring | 1.2 | 2 | 0→30 ±15 | 0.75→1 | 1 / 1 | 10 | 0.1 |
| `.Hit effect` | 6967022163 spiky radial burst | 1.2 | 2 | 0→30 ±15 | 0.75→1 | 1 / 1 | 10 | 0.1 |

Fast-out growth reaches 50% of final size at about t=0.06-0.1 and 90% at about 0.43. A huge envelope (±15 on a mean of 30) means each of the 2 particles gets a different radius, so two rings ride at different sizes. Opacity starts at 0.5-0.75, which makes these texture over the meshes rather than compete with them.

### 2.6 Dark / hot clump bursts (S only, `Slam.Misc.Attachment` at y -0.406; all Locked, rot -90, VPar, spread 180 dir Top)
| Path | Tex | Flip / fps | life (TS) | n | Size | Squash | Col / LE / Br | Spd / Drag / Acc | Z |
|---|---|---|---|---|---|---|---|---|---|
| `.Black1` | 11858203067 4x4 clumpy burst fading to wisps | 4x4 OneShot, 37 fps | 0.3 (0.7 → 0.43 s) | 15 | 0→2 **±4**, 18k | **-0.5→1 linear, 11 keys** | **#000 / 0 / 0** | 25-150 / 8 | **-0.6** |
| `.Black2` | 16860471393 4x4 fire-clump burst | 28 fps | 0.4 (0.57 s) | 15 | 0→2 ±4 | 0.5 const | #000 / 0 / 0 | 25-150 / 8 | -0.6 |
| `.Black3` | 16860466525 4x4 smaller clumps | 28-56 fps | 0.2-0.4 (TS .7) | **1** | 0→5 ±2 | -0.5→1 | #000 / 0 / 0 | 25-120 / 10 | -0.6 |
| `.Red` | 16860471393 (same as Black2) | 53-80 fps | 0.2-0.3 | 15 | 0→5 ±2 | 0.5 | #FE2010 / 0 / **15** | 25-120 / 6 | **-2.5** |
| `.red` | 16845151306 4x4 small fire flecks | 40-80 fps | 0.2-0.4 | 15 | 5→6 (±2 attr) | 0.5 | #FE2508 / **1** / 3 | 5-120 / 10 / +15 up | **+1** |

Why it works. These are the dark layers. 31 black sprites from the same family of fire-clump flipbooks are **sandwiched** between red copies in Z order: `.Red` at Z -2.5 sits behind, `.Black*` at -0.6, then `.RedSpec` at +0.6 and `.red` at +1. The result reads as charred fire with a red rim, a value structure that additive-only fire cannot produce. VelocityParallel plus squash running from -0.5 (wide) to +1 (tall) means each clump starts as a flat splat and stretches along its flight line as drag 8 slows it. TimeScale 0.7 slows only the black layers, so the dark lingers about 40% longer than the red.

### 2.7 Glow veil (S only)
| Path | Tex | life | n | Size | Transp | Col/LE/Br | Z | Other |
|---|---|---|---|---|---|---|---|---|
| `Slam.Misc.Attachment.Glow` | 6679618752 soft round glow | 0.3 at **TS 0.5**, so 0.6 s | 1 | **45→60** 18k | 0.8→1 14k | #FE1500 / **0** / **50** | **+5** | spd 0, FC, Locked |

A single, huge, low-opacity, alpha-blended red disc is pushed 5 studs toward the camera. It works as a screen-space red grade over the whole slam rather than as a light. With LE 0 it tints instead of blowing out to white.

### 2.8 Embers / specks / debris (S only)
| Path | Tex | life | n | Size | Transp | Col/LE/Br | Spd / Drag / Acc / Spread | Orient / Rot |
|---|---|---|---|---|---|---|---|---|
| `Slam.Misc.Attachment.RedSpec` | 77024587778878 soft glow blob | 0.5-1 | 15 | 0.5→0 ±0.25 | 0 | #FE2306 / 0 / 15 | 20-180 / 10 / **+15 (rises)** / 125 | VPar, rotspd ±50, Z 0.6, Locked |
| `Slam.Misc.Specs.2` | 12386363554 sparse tiny specks | **1.2-1.7** | 15 | 0→10 ±5 (20k ease-out) | **0→0.054 (t .238)→0.395 (.493)→0.917 (.764)→1**, 19k ease-in | #FFF / 0 / 0.5 | 5-80 / 0 / -20 / 90 | VPar |
| `Slam.Misc.Specs.Images/Debrisflock` | 18450596124 tiny dot flock | 0.4-0.7 | 15 | 0→5 ±5 | 0 hold to .061 → ease-in to 1 | #FF5E1E / 0 / 25 | 10-120 / 5 / -5 / 90 | VPar, **squash 0→-1 ±0.5** |
| `Slam.Misc.Specs.Images/20 (1)` | 16879806460 single tiny speck | 1-2 | 15 | 2 ±1 → 0, 18k | 0 | #FFF / 0 / 15 | 30-100 / 5 / 0 / 180 | VPar, rot ±360, rotspd ±20 |
| `Slam.Misc.Rocks.particles rock` | 626588936 cartoon beige rock | 0.5-0.9 | 10 | 2 ±1 → 0 | 0 | #FFF / 0 / **0.5** | 55-145 / 5 / **-30** / [35,180] Front | FC, rot ±360 |
| `Slam.Misc.Rocks.Images/rockflip2` | 11353163220 2x2 grey rocks | 0.7-1.2 (2x2 OneShot 3.3-5.7 fps tumble) | 15 | 1 ±1 → 0 | 0 | #FFF / 0 / 0.5 | same | FC |

Why it works. Debris is **dimmed** with Br 0.5 and gets real gravity of -30, while embers **rise** at +15 with Br 15, so the two layers separate by both value and motion direction. The specks hold near-opaque for 25-50% of a 1.2-1.7 s life, so they read as lingering motes after everything else has gone.

### 2.9 Slash crescents (X only, `Slash.Attachment` rot Z 90; all VPerp, speed ≈0, n 1-2, the plane fixed by EmissionDirection)
| Path | Tex | 4x4 OneShot fps | life | Size | Transp | Colour | LE / Br | Rotation / RotSpeed (sweep) | Z |
|---|---|---|---|---|---|---|---|---|---|
| `.Chromatic Shaded Slash` | 95185012543861 crescent with chromatic dark/blue edge | 80 | 0.2 | 15 const | 0→1 | **#000000** | 0.55 / 10 | -75 / 0 | 0 |
| `.Glowing Blurred Slash` | 87333577017587 soft blurred crescents | 80 | 0.2 | 16.5 | 0 const | **#FF3908 → #070100 (t .381) → #000** | 0 / 15 | -70 / 0 | 0 |
| `.Shaded Slash 17` | 74423014151204 thin shaded crescents | 80 | 0.2 | 15 | 0→1 | #FF520E → #190801 (.254) → #000 | 0 / **30** | 0 / **-360** (72°) | 0 |
| `.Spec` (n 2) | 17826438728 faint thin arcs | 64 | 0.25 | 11.7→23.4 (11k ease-out) | 0 | #FF6122 → #190801 (.661) → #000 | **-1** / 25 | ±360 / **+700** (175°), drag 7.6 | 0 |
| `.s6` | 15637447149 bold white crescents | 40 | 0.4 | 15 | **0.744→1** | #FF4C10 → #340803 (.178) → #000 | 0 / 15 | -5 / -280 (112°) | -0.2 |
| `.s5` | 15637447149 | 40 | 0.4 | 15 | 0→1 | #2D11FF | 0.6 / **0** | 0 / -280 | -0.2 |
| `.s4` | 15637447149 | 107 | 0.15 | 15 | **0 hold to .698 → 1** | #FF4C10 → #340803 → #000 | **-1** / 15 | 15 / **-700** (105°) | 0 |
| `.s3` (n 2) | 17085222506 thin crescent slivers | 53 | 0.3 | 13.1 | **1→0.226 (.087)→0 (.274)→0.226 (.882)→1** | #FF561D | **-2** / 15 | ±360 / -500 (150°), drag 15 | 0.1 |

Why it works. The crescent **shape and its sweep are animated twice**. The 4x4 flipbook draws the arc opening and dissolving at 40-107 fps, and RotSpeed of 280-700°/s turns the whole sprite 72-175° during its life, so the slash travels. The colour gradients run from hot orange to near-black (#190801/#340803) inside 18-66% of life, so every crescent **burns out to a dark ink trail** instead of fading to transparent. One fully black crescent (`Chromatic`) and one Br-0 crescent (`s5`, which renders dark) act as shadows. The layers are offset in initial rotation (-75, -70, -5, 0, 15) so the edges fan instead of coinciding. Transparency holds (`s4` opaque for 70% of life, `s3` fades in and out) make the layers peak at different moments within 0.15-0.4 s.

### 2.10 Wind rings (X only, `Slash.Attachment.wind`)
| Path | Tex | Flip/fps | life | n | Size | Transp | LE / Br | RotSpd | Spd |
|---|---|---|---|---|---|---|---|---|---|
| `.n3` #1 | 18527700887 thin ring of twin arcs | None | 0.6-1 | 3 | **0→5.2 (.085)→13.4 (.273)→20.5 (.617)→25.2** (5 keys) | 0→1, 11k | 0.85 / **0** | 200 | 1.5-7.5 |
| `.n3` #2 | same | None | 0.4-0.6 | 2 | 0→28.1, same shape | same | 1 / 0.435 | 500 | 1.5-7.5 |
| `.ParticleEmitter` | 109440284900004 4x4 swirl brush ring | 38-51 fps (TS .95) | 0.3-0.4 | 1 | 0→10.4 (.098)→19.9 (.27)→24.7 (.5)→27.0 (.74)→27.8 | **0.697→0.861→…→1** | 0.2 / 1.1 | 100-500 | 0.15 |
| `.Impact289` | 73649245182561 4x4 swirl ring | 27-32 fps | 0.5-0.6 | 1 | same 6-key curve | 0.579→0.746→0.863→0.929→0.975→1 | 0.7 / 0.3 | 360 | 0.15 / drag 7 |

All four are VPerp and dir Top/Bottom, which locks them to the slash plane. Brightness is kept at 0-1.1 and the start transparency at 0-0.7, so wind is the **quietest** layer in the effect. Every ring spins at 100-500°/s.

### 2.11 Ground scar (X only, `Slash.Ground.Attachment`, rot Z -90, 12 studs ahead on the floor; all n 1, VPerp)
| Path | Tex | Flip | life | Size | Squash | Transp | Col / LE / Br | Z |
|---|---|---|---|---|---|---|---|---|
| `.Dark Ground Crack` | 13784241004 dark crack blotches (Custom) | Custom OneShot; about 16 frames over 1.5 s ≈ 10.7 fps | **1.5** | 8→10 | 2 | 0→1 | **#000** / 0 / 1 | **0.01** |
| `.Glass Shatter` | 123537613064060 radial glass cracks | None | 0.2 | 7.5 | 2 | 0→1 | #000 / 0 / 1 | 0.1 |
| `.Finished fade` | 13781849388 dandelion burst (Custom) | **Custom Loop @16**: only about 3 frames in 0.2 s | 0.2 | 0→1.78 (.09)→3.75 (.255)→4.5 | **1→2.03 (.045)→2.59 (.12)→3** | **0 hold to .193 → .369 → .663 → .894 (.354) → 1** | #FF3511 → #000 (.435) / 0 / 10 | 0.1 |
| `.Ground18` | 112043969867945 radial streak ring | None | 0.2 | 5.16→6.19 (.1)→7.5 | **0.262→1.05 (.073)→3** | 0→1 | #FF2C19 / **-1** / 20 | 0.1 |
| `.Tewak` | 125314922601956 faint thin cracks | None | 0.4 | 0→1.78 (.1)→3.47 (.369)→4.78 | 1 | 0→1 | #FF3C1A → #000 / 0 / **50** | 1 |
| `.Slash` (82576941307593) | jagged black slash line | None | 0.2 | 10.2 | **-0.65** (wide, flat) | 0→1 | #000 / 0.6 / 5 | 2 |
| `.Slash` (17511015942) | soft vertical glow streak on black bg | None | 0.2 | 6.4 | 1 | 0→1 | #FF3815 / **10** / 10 | **3** |

Why it works. The scar is built **dark under light**. The black crack (Z 0.01) and the black glass (0.1) sit lowest, the hot red bursts (0.1-1) above them, then the black jagged line (2), and the additive red streak on top (3) gives a glowing core inside a dark cut. The hot layers die in 0.2-0.4 s and the black crack stays 1.5 s. Squash ramps (0.26→3 and 1→3) stretch the bursts along the cut direction in the first 7-12% of life.

---

## 3. Texture verdicts (particles, beams, decal)

| Tex | Used by | What it is / why it works | Flag |
|---|---|---|---|
| 12402852980 | `J|S.Impact.ig` | Soft radial starburst with a dark core. Reads as a ring of energy at 15 studs within 3 frames. | |
| 12386396405 | `J|S.Impact.14`, `Slam.Smoke.Ground.14` | Very faint soft radial burst. Used at 0.5-0.8 transparency as a wide bed under the hard stars and as a ground ring. | weak alone; works only as an underlay |
| 12402865750 | `J|S.Impact.31` | Blurry starburst. Its soft spikes fill gaps between the sharp stars. | |
| 10198439352 | `J|S.Impact.HIT EFFECTS 2` | 4x4 sparkle shards. At 320 fps only about 3 random frames show, which in practice acts as shard noise. | the flipbook is wasted at 0.05 s; it works as variation |
| 16892305780 | `J|S.Impact.Images/133` | Sharp spiky star (catalog grade A). Its crisp silhouette is the hit's "shape". | |
| 89314095553227 | `J|S.Impact.Down.Images/4943…` | 2x2 splash crowns. All 4 frames play at 40 fps and become streaks under squash 5. | |
| 8214516794 | `J|S.Impact.Down.Images/Add21 (1)` | Shard fan on black. Needs LE 1 to key out the black, and has it. | |
| 11037297979 | `J|S.Impact.Down.wite.Images/Circle16`, `Slam.Smoke.Ground.Images/Circle16` | Radial petal burst on black (grade B). LE 1 everywhere. | |
| 14641036736 | `J|S.Smoke.FLAME PARTICLE` | 4x4 small puff clumps, used white as dust. Shaded clumps keep volume at LE 0. | |
| 11509655546 | `J|S.Smoke.Flamethrower particle flipbook` | 8x8 tiny flame puffs. 64 frames give smooth turbulence at life 0.6-1.4 (46-107 fps). | above 60 fps on short lives; frames skip |
| 93976403557449 | `J|S.Smoke.Images/IMG_3488` | Big photo-ish cloud on black, LE 1. | style mismatch: photographic among cel-shaded puffs, though it is hidden at 0.8 transparency |
| 107546478946602 | `J|S.Smoke.Images/Smoke01` | Soft cloud, long life of 1.4-2 s, the final haze. | |
| 92256100738715 | `Jump.Smoke.Other.smoke1` | Soft blob. Z -2 puts it behind as the base. | |
| 129439214802271 | `Jump.Smoke.Other.SmokeGround2` | 4x4 cartoon white puffs. The flipbook gives stylised billow at 32 fps. | |
| 99243995635638 | `Jump.Smoke.Other.SmokeGround` | Dense soft cloud, locked, lit with LI 1. | |
| 81575182597575 | `Jump.Smoke.Other.Rocks` ×2 | 2x2 grey rock chips. StartRandom picks the variant. | |
| 116535655897049 | `Jump.Smoke.Other.Smoke` | Dense soft grey (grade B). | |
| 109916114854926 | `Jump.Smoke.Other.Smoke` | Nearly blank wisp on the sheet, with Br 0 and LI 1. | weak: contributes only a faint lit haze |
| 125085407527682 | `Jump.Smoke.Other.Smoke` | 4x4 detailed puffs (grade A). Gives the best smoke motion here. | |
| 118726955290846 | `Jump.Smoke.Other.SmokeWind` | Diagonal smoke streak (C). VPar aligns the streak with velocity, so it reads as motion. | |
| 104565188420017 | `Jump.Smoke.Other.goatedngl` ×2 | Fluffy swirl puff (A), lit with LI 1. | |
| 13131393513 | `Slam.Smoke.Ground.Images/GroundWind` | Thin broken ring. Good as a flat floor ring. | |
| 6967022163 | `Slam.Smoke.Ground.Hit effect` | Spiky radial ring. | |
| 626588936 | `Slam.Misc.Rocks.particles rock` | Cartoon beige rock (C). Br 0.5 mutes it. | style clash with the grey rockflip; weak |
| 11353163220 | `Slam.Misc.Rocks.Images/rockflip2` | 2x2 grey rocks, the tumble flipbook. | |
| 12386363554 | `Slam.Misc.Specs.2` | Sparse tiny specks. Size up to 15 makes them readable. | faint |
| 18450596124 | `Slam.Misc.Specs.Images/Debrisflock` | A flock of tiny dots, rescued by Br 25. | nearly invisible on the sheet |
| 16879806460 | `Slam.Misc.Specs.Images/20 (1)` | A single tiny corner speck (C). | very weak texture; relies on count (15) |
| 11858203067 | `Slam.Misc.Attachment.Black1` | 4x4 clumpy burst dissolving to wisps (A). Its internal shading survives black tint at Br 0 as a silhouette. | |
| 16860471393 | `.Black2`, `.Red` | 4x4 fire-clump burst. The same art in black and red is what makes the sandwich read. | |
| 16860466525 | `.Black3` | 4x4 smaller clumps. | |
| 16845151306 | `.red` | 4x4 small fire flecks, LE 1, Br 3. | |
| 77024587778878 | `.RedSpec` | Soft glow blob, an ember. | |
| 6679618752 | `.Glow` | Soft round glow (B), the veil. | |
| 95185012543861 | `Slash.Attachment.Chromatic Shaded Slash` | Crescent with chromatic blue-dark edge. Tinted black, it becomes a shadow arc. | |
| 87333577017587 | `.Glowing Blurred Slash` | Soft blurred crescent, the hot smear. | |
| 74423014151204 | `.Shaded Slash 17` | Thin shaded crescent, Br 30, the bright edge. | |
| 17826438728 | `.Spec` | Faint thin arcs (C). Only a supporting glint. | weak; carried by Br 25 and LE -1 |
| 15637447149 | `.s4/.s5/.s6` | Bold white crescents with a long tail. Three uses at different colours and timings. | |
| 17085222506 | `.s3` | Thin crescent slivers (C). Provides fine lines. | weak alone |
| 18527700887 | `Slash.Attachment.wind.n3` ×2 | Thin ring of twin arcs (B). | |
| 109440284900004 | `.wind.ParticleEmitter` | 4x4 white swirl brush ring (A). | |
| 73649245182561 | `.wind.Impact289` | 4x4 swirl ring. | |
| 125314922601956 | `Slash.Ground.Attachment.Tewak` | Faint thin cracks. Br 50 makes them glow red. | faint |
| 82576941307593 | `.Slash` | Jagged black slash line, the cut. | |
| 17511015942 | `.Slash` | Vertical glow streak on black, LE 10. | |
| 13781849388 | `.Finished fade` | Dandelion burst (B). | Loop@16 over 0.2 s shows only about 3 of 16 frames; underused |
| 123537613064060 | `.Glass Shatter` | Radial glass cracks. | |
| 112043969867945 | `.Ground18` | Radial streak ring. | |
| 13784241004 | `.Dark Ground Crack` | Custom flipbook of dark cracks. Plays out in 1.5 s, a dissolving scar. | |
| 85772363699785 | Beam `Slam.Beams.Wind2.*.Beam` | White wavy streak, the wind arm. | |
| 137097904100100 | Beam `Slam.Beams.windbeam.Part.Beams.Beam` | White S-curved smoke swirl, the vortex arm. | |
| 129799098294780 | Beam `Slam.Beams.SlashesIg.*.Beam` | IMPACT_SLASH: a wide ragged slash shape. | |
| 132896267631926 | Beam `…SlashesIg.*.Beam2` | Solid white jagged blade, the hot core. | |
| 123148225595054 | Beam `Slam.Beams.Bem1.Part.Folder.fog debris 1` | Sparse fog debris dots. | faint |
| 94151281482069 | Beam `…pixelated spinning leaf` | Scattered pixel specks. | faint |
| 12991508490 | Beam `Slash.BeamSlash.1.Beam Slash 1` | Ink-edged slash with a dark outline (B). | |
| 13821091893 | Beam `…Beam Slash 2` | Solid white blade, tinted black at Br 0. | |
| 128598236397646 | Decal flipbook frame 0 on `Slam.MeshFlippys.1-4.DecalMesh.Start.Decal` | White crescent swirl-cloud. The 16/16/15/10-frame flipbooks are inferred from the `FlipbookTextures` blob lengths 128/128/120/80 at 8 bytes per id. | |

---

## 4. Curves craft

**Key counts.** Size keys: 18 keys ×30, 20 ×6, 11-12 ×11, 3-6 ×8, and 2 ×15. Transparency keys: 2 ×37 and 11-20 ×21. The multi-key curves are plugin-generated eases (they carry `TimeScale_Duration=0.1`, `Size_Start` and `Size_End` attributes, e.g. `J|S.Impact.ig`). The craft is in *where* the effect uses 2 keys and where it uses 18.

- **Flashes use 18-key S-eases even at life 0.05 s** (`J|S.Impact.*`). The ease guarantees the 3 visible frames sit at about 100%, about 48% and about 7% of start size, a decisive collapse.
- **Rings and smoke grow with ease-out and pop in from transparency 1** (`Jump.Smoke.Other.*`, `Slam.Smoke.Ground.*`). Size reaches 50% by t≈0.1 and transparency falls from 1 to its minimum by t=0.03-0.23.
- **Slash flipbooks use 2-key size and linear transparency** (`Slash.Attachment.*`). The flipbook and RotSpeed already animate them, and constant size keeps the crescent radius locked to the beam slash.
- **Holds.** `s4` stays opaque to t 0.698. `Finished fade` stays opaque to 0.193, then reaches 0.894 by 0.354. `Debrisflock` stays at 0 to 0.061. `Specs.2` is ≤0.054 until 0.238. A hold makes a short particle read at full value, then die fast.
- **Fade-in / fade-out arches.** `s3` runs 1→0.226→0→0.226→1. `Beam Slash 2` runs 1→0.814→0.361→0→0.344→1 along its length. `Jump.Smoke.Other.Smoke` (1099…) runs 1→0 at t 0.044, a pop.
- **Envelopes are used for size variance, not flicker.** Examples: ±10/±15 on ground rings, ±4 on 0→2 for the black clumps (which effectively randomises 0-6 per particle), ±5 on specks, and ±0.5 on squash (`J|S.Smoke.Images/IMG_3488`, `Debrisflock`). Transparency envelopes are small (±0.03-0.09, `Jump.Smoke.Other.Smoke` 1255…). No flicker keys anywhere.
- **Overshoot.** `Slam.Smoke.Ground.14` reaches 25.124 at t 0.873 and settles to 25, a back-ease settle.
- **Squash** (24/70 emitters):
  - 0→5 vertical streaks: `Impact.Down.*`.
  - -0.5→+1 linear: splat-to-stretch along velocity (`Black1/3`).
  - Constant 0.5: `Black2/Red/red`.
  - Constant 2 and -0.65: aspect-correcting a ground texture (`Glass Shatter`, `Dark Ground Crack`, `.Slash`).
  - Fast-start ramps: 0.262→1.05→3 within 7% of life (`Ground18`) and 1→2.03→2.59→3 (`Finished fade`).
  - 0→-1 ±0.5: debris that flattens and widens (`Debrisflock`).
- **Rotation.** RotSpeed is non-zero on 17 emitters. Slashes run 280-700°/s, wind rings 100-500°/s, smoke ±3-16°/s (a barely perceptible drift), rocks/specks ±20°/s, and embers ±50°/s. Initial Rotation is ±360 on all stars and smoke and fixed offsets on crescents (-75, -70, -5, 15).
- **TimeScale** below 1 on 8 emitters: 0.5 (`Glow`), 0.6-0.7 (`goatedngl`, `Smoke` 1255…, `Black1-3`) and 0.95 (`wind.ParticleEmitter`). It slows specific layers without editing their curves.

Exemplary curves (exact):
1. `Slam.Impact.HIT EFFECTS 2` Size: `0:40 0.057:38.457 0.108:35.805 0.154:32.454 0.282:21.433 0.327:18.008 0.374:14.867 0.425:12.063 0.477:9.618 0.532:7.533 0.588:5.793 0.646:4.374 0.704:3.246 0.762:2.378 0.822:1.745 0.881:1.318 0.94:1.077 1:1`. This is the implosion flash, at life 0.05.
2. `Slam.Misc.Attachment.Black1` Squash: `0:-0.5 0.1:-0.35 0.2:-0.2 0.3:-0.05 0.4:0.1 0.5:0.25 0.6:0.4 0.7:0.55 0.8:0.7 0.9:0.85 1:1`, with Size `0:0±4 … 1:2±4`. A flat splat becomes a velocity-stretched streak.
3. `Slash.Attachment.s3` Transparency: `0:1 0.087:0.226 0.274:0 0.882:0.226 1:1`. An arch with an opaque plateau from 0.274 to 0.882.
4. `Slash.Ground.Attachment.Finished fade` Transparency: `0:0 0.193:0 0.224:0.369 0.274:0.663 0.354:0.894 1:1`, Squash `0:1 0.045:2.025 0.12:2.587 1:3`, Colour `0:#FF3511 0.435:#000000 1:#000000`. Hold, cliff, then burn to black.
5. `Slam.Misc.Specs.2` Transparency: `0:0 0.06:0.002 0.12:0.01 0.18:0.027 0.238:0.054 0.296:0.093 0.351:0.147 0.403:0.216 0.45:0.3 0.493:0.395 0.572:0.599 0.614:0.698 0.659:0.786 0.709:0.861 0.764:0.917 0.821:0.957 0.88:0.983 0.94:0.996 1:1`. An ease-in fade, so the specks stay readable for half their life.
6. `Jump.Smoke.Other.Smoke` (109916114854926) Transparency: `0:1 0.044:0 0.508:0.229 0.746:0.876 1:1`, Size `0:0 0.1:0.207 0.2:0.929 0.3:2.176 0.4:3.652 0.5:5.048 0.6:6.257 0.7:7.281 0.8:8.149 0.9:8.889 1:9.524`. A one-frame pop-in, then the puff blooms late (slow-in size).

---

## 5. Colour / value and light

- **LightEmission.**
  - LE 0 on 41/70 emitters, LE 1 on 11, negative on 9 (-2, -1 ×4, -0.5, -0.3, -0.2), fractional (0.15-0.85) on 8, and one LE 10 (`Slash.Ground.Attachment.Slash` 17511015942).
  - LE 1 appears where the texture has a **black background** (`Add21`, `Circle16` ×3, `IMG_3488`, the 17511015942 streak) or on low-Br wind/ground rings (`n3`, `GroundWind`, `Hit effect`, `.red`).
  - The beginner habit of LE 1 everywhere is inverted: glow comes from **Brightness 15-50 at LE 0** on 15 emitters, e.g. `J|S.Impact.HIT EFFECTS 2` Br 25, `Slam.Misc.Attachment.Glow` Br 50 and `Slash.Ground.Attachment.Tewak` Br 50.
- **Negative LE** sits only on hot, high-Br layers that must keep a hard silhouette: `Slash.Attachment.s3` (-2, Br 15), `.s4` and `.Spec` (-1, Br 15/25), `Slash.Ground.Attachment.Ground18` (-1, Br 20). It also appears on smoke that must not glow: `Jump.Smoke.Other.SmokeGround2` (-1), `.SmokeWind` (-0.5), `.Smoke` 1255… (-0.3) and `.Rocks` (-0.2). Negative LE pushes the blend past normal alpha. On bright layers it keeps colour saturated with a crisp edge instead of washing to white. On smoke it adds weight.
- **Dark layers.**
  - 14/70 emitters have #000000 in their Colour. Seven are solid black: `Slam.Misc.Attachment.Black1-3` (Br 0), `Slash.Attachment.Chromatic Shaded Slash`, and `Slash.Ground.Attachment.Slash`, `.Glass Shatter` and `.Dark Ground Crack`.
  - The other seven burn **to** black: `Slash.Attachment.Glowing Blurred Slash`, `.Shaded Slash 17`, `.Spec`, `.s4`, `.s6`, and `Slash.Ground.Attachment.Tewak` and `.Finished fade`.
  - Beam `Slash.BeamSlash.1.Beam Slash 2` is black at Br 0. Two mesh layers are black neon: `Meshses.Shockwave.1.shockwave` and `Shockwave.2.sharp`.
- **LightInfluence.** 0 on 63 emitters. It is 1 / 0.75 / 0.5 only on smoke, rocks and dust (`Jump.Smoke.Other.smoke1/.SmokeGround/.Smoke ×2/.goatedngl ×2/.Rocks #2`). Matter is lit by the scene, energy is not.
- **Hue.** One family, red-orange: #FF8418, #FF4E13, #FF3908, #FF2713, #FE1500, #FE2010 and #FF5E1E (about 0-25° hue). Neutrals are white (core stars Br 5, puffs) and grey (#9D9D9D→#646464 smoke, #707070 rocks). The only off-family hue is `Slash.Attachment.s5` #2D11FF. It has Brightness 0, so it renders as a dark arc rather than blue.
- **Value budget.** The bright layers are short: 0.05-0.4 s (flash, slashes, ground hot lines). Mid-value layers (rings, wind) run 0.3-1.2 s. Darks and greys run longest: the crack 1.5 s, smoke 2 s, specks 1.7 s. The effect ends dark and grey, never on a glow.
- **Value for wind.** Wind rings run Br 0-1.1 (`Slash.Attachment.wind.*`) and wind beams Br 0.1 (`Slam.Beams.windbeam`, `Wind2`), so wind shapes the air without competing with the flash.

---

## 6. Meshes and blending

All mesh layers are Neon, CastShadow false, and parked at Transparency 1. The plugin tweens Start→End over `EffectDuration`, with transparency running `Part_Transparency_Start→End`. Position deltas below are End minus Start in the template parts.

| Layer (path) | Mesh | Colour | Size Start → End | Δpos | Delay / Dur | Transp | Spin / init rot |
|---|---|---|---|---|---|---|---|
| `J|S.Meshses.Impact.2_Back.MeshPartMesh` (attach y 9.93) | 77635809559893 spiky crown burst | #FFF | **35×25×35 → 5×60×5** | +10 up | 0 / **0.1** | 0→1 | none |
| `J|S.Meshses.Impact.2.MeshPartMesh` (y 9.93) | same | #FFF | **5×60×5 → 25×25×25** | -10 down | **0.15** / 0.15 | 0→1 | none |
| `J|S.Meshses.Impact.3_Back.MeshPartMesh` (y 4.69) | 108844912031049 spiky crown | #FF8419 | 35×15×35 → 5×40×5 | +9 up | 0 / 0.1 | **0→0 (opaque)** | none |
| `Slam.Meshses.Impact.3.MeshPartMesh` (y 9.93) | same | #FF8419 | 5×25×5 → 35×15×35 | -10 | **0.075** / 0.15 | 0→1 | none |
| `Slam.Meshses.Impact.1.MeshPartMesh` (y 12.67) | 114769055194730 thin spiral spike | #FF7707 | 9.2×30×9.9 → 35×25×35 | -10.5 | 0 / 0.4 | 0→1 | RotSpeed 2→0.1, init Y ±90, RotAroundOrigin |
| `J|S.Meshses.Shockwave.1.shockwave` (y 1.5) | 750305703 thin ring | **#000** | 9×21.3×9 → 45×2.25×45 | 0 | 0 / 0.4 | 0.95→1 | none |
| `J|S.Meshses.Shockwave.1_wite.shockwave` (y 1.5) | same | #FFF | same | 0 | **0.1** / 0.4 | 0.95→1 | none |
| `J|S.Meshses.Shockwave.2.sharp` (y 2, rot 180/180) | 5774635802 spiky crown ring | **#000** | 3.45×13.8×3.45 → 65×9.8×65 | -3 | 0 / 0.35 | 0.7→1 | none |
| `J|S.Meshses.Wind.windig` | 4681227436 swirl wind | #FFF | 12×6×12 → 50×20×50 | 0 | 0 / 0.6-1.0, n 2 | 0.85→1 | RotSpeed 2→0.1, init Y ±360 |
| `J|S.Meshses.Wind.windig2` | 5922911630 ring with wisps | #FFF | 5×1×5 → 60×10×60 | 0 | **0.2** / 2.0 | 0.85→1 | 1→0.1, ±360 |
| `Slam.MeshFlippys.1.DecalMesh` (y 3.5, flipped) | SpecialMesh 16006576221 cone + Decal flipbook (16 fr) | HDR (10,10,10) | scale 0.02 → 0.2×0.1×0.2 | 0 | 0 / 0.6-1.2, n 3 | decal 0.8→1 | 2→0.1, ±360 |
| `Slam.MeshFlippys.2.DecalMesh` (y 6.5) | same (16 fr) | #FFF (non-HDR) | 0.1×0.05×0.1 → 0.15×0.05×0.15 | 0 | 0 / 0.9-1.1, n 3 | 0.8→1 | 0.1 const |
| `Slam.MeshFlippys.3.DecalMesh` (y 9.5) | same (15 fr) | **HDR (10.02, 0.49, 0.098) orange** | 0.05 → 0.15×0.01×0.15 | -9 | 0 / 0.4-0.6 | **0→1** | 1→0 |
| `Slam.MeshFlippys.4.DecalMesh` (y 3.5) | same (10 fr, SyncDuration) | HDR (10,10,10) | 0.068×0.034 → 0.2×0.05×0.2 | 0 | 0 / 0.5-1.2, n 2 | 0.8→1 | 1→0.1, spread 5 |

**How the particles sit against the meshes**

1. **Inhale → exhale with a gap.** `Impact.2_Back` contracts from a 35-wide crown to a 60-tall needle (0-0.1 s). There is then a 0.05 s gap before `Impact.2` expands the needle back to a 25-wide crown (0.15-0.3 s). The particle flash `J|S.Impact.*` (0-0.05 s) and the crown streaks `Impact.Down.*` (0-0.1/0.2 s, squash to 5) fill exactly the inhale window. The streaks are thin vertical spikes, the 2D echo of the needle mesh, placed at y +12.5 against a mesh pivot at +9.9.
2. **The flash hides mesh spawn.** On frame 0 the meshes are at their widest: 35-wide `2_Back` and `3_Back`, 9-wide shockwaves. On the same frame the particle stack is 40 (`HIT EFFECTS 2`), 25 (`31`, `133`) and 20-30 (`14`) studs, so the mesh pop-in edges sit inside a Br 25 star. By the time the flash is gone (0.05 s), the meshes are mid-tween.
3. **Dark ring before white ring.** The black shockwave ring and black spiky crown start at 0. The white copy of the same ring mesh starts 0.1 s later (`Shockwave.1_wite`, EmitDelay 0.1). Particles copy this dark-then-light ordering in Z: dark clumps at -0.6, red at -2.5 and +1.
4. **Size ratios.** The particle ground rings end at 20-30 (±15) studs, inside the 45-stud shockwave ring and the 60-65-stud wind/crown meshes. Particles texture the *inside* of the mesh silhouette, while the meshes own the outer edge. The glow veil at 45-60 studs matches the outer mesh extent and covers all of it with a red grade.
5. **Texture on top of meshes.** The meshes are untextured neon (`TextureID ""`). Grain comes from particles started at 0.5-0.85 transparency (ground rings, puffs) and from the decal flipbooks on cones (`MeshFlippys`), whose animated swirl gives the mesh layer internal motion. HDR 10 decals are the only "super-white" in the effect.
6. **Spin language shared.** Mesh RotSpeed 2→0.1 (`windig`, `Impact.1`, `MeshFlippys.1`) is a fast-to-slow decaying spin. Particles mirror it with fast RotSpeed on short-lived slashes and slow ±3-16°/s on long smoke.
7. **Beams as 2-layer shapes.** Each beam shape uses at most 2 beams:
   - `Slam.Beams.SlashesIg.N` = `Beam` (Br 15, width W) + `Beam2` (Br 50, width ≈0.25 W, Z 0.3), sharing the same attachments and curve (CurveSize ±17-31).
   - `Slash.BeamSlash.1` = bright `Beam Slash 1` (Br 15, LE 0.5, Z 0.1) + black `Beam Slash 2` (Br 0, Z 0), both with Width0 40→0 / Width1 5→0 over 0.15 s and TextureSpeed 10.
   - `Slam.Beams.windbeam` and `Wind2` are 4 beams each, rotated 0/90/180/-90 (`…Wind.Beam1` attachments). They form a radial vortex of 4 distinct arms (Width0 10.4 → Width1 62.4-120 flaring outward, curve 16/-20, Segments 150, Br 0.1), and the model spins -180° (`SpinRotation`) over 1 s.
8. **ZOffset ordering.**
   - Ground: 0.01 crack < 0.1 rings/bursts < 1 Tewak < 2 black cut < 3 red streak.
   - Air: Red -2.5 < smoke1 -2 < black -0.6 < white Circle16 -0.5 < slashes 0 / -0.2 < Add21 0.1 < smoke 1.25 < Rocks 2 < Glow 5.
   - The convention: dark or matte layers go under, hot cores go on top, and a single tint veil goes in front of everything.
9. **Value relationship.** The mesh colours #FF8419 / #FF7707 match the particle oranges #FF8418 / #FF4E13 almost exactly (`J|S.Meshses.Impact.3_Back` vs `J|S.Impact.HIT EFFECTS 2`), so the mesh and sprite read as one material. White meshes are kept at transparency 0.85 (`windig`) or used only for 0.1-0.15 s (`Impact.2`).

---

## 7. Rules this effect teaches

1. **Flash = 3-frame implosion.** Use Lifetime 0.05 and EmitCount 2-4 on 4-5 differently shaped star textures, with Size shrinking from 15-40 to 1 on an S-ease. Add one faint ring at transparency 0.8 that *grows* 20→30. (`J|S.Impact.ig/31/133/HIT EFFECTS 2/14`)
2. **Get glow from Brightness, not LightEmission.** Use LE 0 with Br 15-50 for hot colour layers. Reserve LE 1 for textures painted on black, or for faint wind at Br ≤1. 41/70 emitters are LE 0. (`J|S.Impact.HIT EFFECTS 2` Br 25, `Slam.Misc.Attachment.Glow` Br 50, `J|S.Impact.Down.Images/Add21 (1)` LE 1)
3. **Burn slashes to black.** Give crescent flipbooks a colour gradient from hot orange to #190801/#340803 by t 0.18-0.66, then to #000000. Add one solid-black crescent and one Br-0 crescent as shadow layers. (`Slash.Attachment.Shaded Slash 17`, `.s6`, `.Chromatic Shaded Slash`, `.s5`)
4. **Animate crescents twice.** Use a 4x4 OneShot flipbook played at 40-107 fps (Lifetime 0.15-0.4) plus RotSpeed 280-700°/s, a 70-175° sweep. Hold size constant (2 keys) so the radius matches the beam slash. (`Slash.Attachment.s4` -700°/s, life 0.15; `.Spec` +700, life 0.25)
5. **Use negative LightEmission (-1 to -2) on bright, thin shapes** that must keep a hard, saturated edge at Br 15-25. (`Slash.Attachment.s3` LE -2, `.s4` -1, `Slash.Ground.Attachment.Ground18` -1 / Br 20)
6. **Sandwich dark clumps between red copies.** Fire 31 black fire-clump sprites (Br 0, Z -0.6) with the same texture in red at Br 15 behind them (Z -2.5) and LE-1 red flecks in front (Z +1). Give the blacks TimeScale 0.7 so they outlive the red. (`Slam.Misc.Attachment.Black1-3`, `.Red`, `.red`)
7. **Make bursts splat, then stretch.** Combine VelocityParallel, Squash running -0.5→+1 linearly, Speed 25-150 and Drag 8-10. (`Slam.Misc.Attachment.Black1`, `.Black3`)
8. **Make smoke a pack of 10 textures at n=2, not one texture at n=20.** Stagger Lifetimes from 0.3 to 1.9 s, start Transparency at 1 and pop it in by t 0.04-0.23, start Size at 0, and grey it from #9D9D9D to #646464. (`Jump.Smoke.Other.*`)
9. **Light matter, not energy.** Set LightInfluence 0.5-1 only on smoke, dust and rocks, and 0 on everything that glows (63/70 emitters). (`Jump.Smoke.Other.smoke1` 0.75, `.goatedngl` 1, `.Rocks` 0.5)
10. **Repurpose flame flipbooks as white dust.** Use 15 per sheet at LE 0, Br 1, starting transparency 0.7, Spread (25, 280), Speed 20-70 and Drag 5. That gives a flat animated skirt. (`J|S.Smoke.FLAME PARTICLE`, `.Flamethrower particle flipbook`)
11. **Lay ground rings flat with large envelopes.** Use VelocityPerpendicular aimed Bottom, Size 0→20-30 with **±10-15 envelope**, starting transparency 0.5-0.75, a back-ease that overshoots by 0.5%, and Z 0.1. (`Slam.Smoke.Ground.14`, `.GroundWind`, `.Hit effect`)
12. **Separate debris and embers by motion and value.** Rocks get Br 0.5 and Acceleration -30. Embers get Br 15 and Acceleration +15. Specks hold under 0.06 transparency for the first 24% of a 1.2-1.7 s life. (`Slam.Misc.Rocks.particles rock`, `Slam.Misc.Attachment.RedSpec`, `Slam.Misc.Specs.2`)
13. **Use one huge low-opacity tint veil.** Size 45→60, Transparency 0.8→1, LE 0, Br 50, ZOffset +5, Lifetime 0.3 at TimeScale 0.5. (`Slam.Misc.Attachment.Glow`)
14. **Build ground scars dark under light.** Put the black crack at Z 0.01 (life 1.5 s), black glass and red bursts at 0.1, the black jagged cut at Z 2 (squash -0.65), and the red LE-10 streak at Z 3. Kill the hot layers by 0.2-0.4 s and let the black linger. (`Slash.Ground.Attachment.*`)
15. **Use squash ramps that happen early.** Reach most of the stretch in the first 5-12% of life: 0.262→1.05 by t 0.073, or 1→2.03 by t 0.045. (`Slash.Ground.Attachment.Ground18`, `.Finished fade`)
16. **Use transparency holds for short hot sprites.** Stay opaque to 0.19-0.70 of life, then cliff to 0.9 within 0.16. (`Slash.Attachment.s4`, `Slash.Ground.Attachment.Finished fade`)
17. **Make vertical streaks from sprites.** Use FacingCameraWorldUp, Squash 0→5 and Size 15→1 over 0.1-0.2 s, co-located with a 60-tall needle mesh. (`J|S.Impact.Down.*` with `J|S.Meshses.Impact.2_Back`)
18. **Run meshes as inhale → gap → exhale.** Do wide→needle in 0.1 s, wait 0.05 s, then needle→wide in 0.15 s. Hide the mesh spawn under a flash at least as wide as the mesh's frame-0 size: 25-40 vs 35. (`J|S.Meshses.Impact.2_Back`, `.Impact.2`, `J|S.Impact.*`)
19. **Fire dark before light on the same mesh.** Use a black ring at 0, then a white ring 0.1 s later, both at transparency 0.95→1, from 9 to 45 studs. (`J|S.Meshses.Shockwave.1.shockwave`, `.1_wite`)
20. **Build each beam shape from at most 2 beams.** Pair a wide textured body (Br 15) with a narrow hot core at ≈1/4 width (Br 50, Z +0.3), or a bright beam (Z 0.1) with a black twin (Z 0). Make radial shapes from 4 separate arms at 90°, not stacked copies. (`Slam.Beams.SlashesIg.1.Beam/Beam2`, `Slash.BeamSlash.1.Beam Slash 1/2`, `Slam.Beams.windbeam`)
21. **Fire everything in bursts. Use no Rate streams.** All 70 emitters are Enabled=false with EmitCount 1-15 and EmitDelay 0. Lines come from beams or single rotating flipbooks, never from continuous sprite trails. (all emitters; `Slash.BeamSlash`)
22. **Keep wind at Brightness 0-1.1 and starting transparency 0-0.7 with spin 100-500°/s.** Wind beams get Br 0.1 with an 18-key transparency fade along the length. (`Slash.Attachment.wind.*`, `Slam.Beams.windbeam.Part.Beams.Beam`)
23. **Match mesh and particle colours to the hex**, e.g. #FF8419 on the mesh with #FF8418 on the sprite. Use HDR (10, 0.49, 0.098) on decals for the only over-white orange. (`J|S.Meshses.Impact.3_Back`, `J|S.Impact.HIT EFFECTS 2`, `Slam.MeshFlippys.3`)

**Where this effect does the opposite of the graded-beginner habits**
- *Static single sprites* → 30/70 emitters are flipbooks (21 at 4x4, 5 at 2x2, 2 at 8x8, 2 Custom), 17 spin and 24 squash.
- *LE 1 everywhere* → 11/70 are LE 1, 41 are LE 0 and 9 are negative.
- *2-3 key curves* → 36 emitters use 18-20 key eases with holds and pops. 2-key curves are kept only where a flipbook or spin already animates the sprite.
- *Continuous sprite streams for lines* → there are zero streams; lines are beams or rotating crescent flipbooks.
- *Many stacked beams for one shape* → at most 2 per shape, and each of the pair has a different role (body/core or light/dark).

**Weak spots, so they are not copied**
- `Slash.Ground.Attachment.Finished fade` uses Loop@16 at 0.2 s and shows only about 3 of its 16 frames.
- `Slash.Attachment.s5` sets #2D11FF at Br 0, so the hue is lost.
- `Slash.Attachment.wind.n3` #1 has Br 0 with LE 0.85, so it is nearly invisible.
- `Slam.Misc.Rocks.particles rock` uses a cartoon beige rock that clashes with the grey rock flipbook.
- `J|S.Smoke.Images/IMG_3488` is a photographic cloud among cel puffs.
- `Slash.Ground.Attachment.Slash` has LE 10, which is out of range.
