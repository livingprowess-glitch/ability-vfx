# VFX (study_1): particle-first breakdown

Source: `_study/study_1.json` (503 instances: 151 ParticleEmitter, 30 Beam, 12 Trail, 40 mesh-layer Models, 12 Highlight, 1 PointLight, no scripts).
Palette: blue to violet energy on neutral grey smoke. All paths below drop the `Workspace.study.` prefix.

Notes on reading the data:
- Every emitter carries `FlipbookIncompatible = "Particle texture must be 1024 by 1024..."`, including non-flipbook ones. This is a dump artifact (textures not loaded at dump time), not a defect.
- `EmitCount / EmitDelay / EmitDuration` are emitter attributes for the Forge/VFX plugin. `Size_Start / Size_End / Size_Envelope`, `Squash_Start/End` and `TimeScale_*` attributes are plugin curve generators, which is why many curves have 11, 18 or 20 keys.
- Flipbook `OneShot` plays every frame once over the particle's lifetime, so FlipbookFramerate is ignored. Effective fps = frames / lifetime. `TimeScale < 1` stretches real-time lifetime by 1/TimeScale.
- Forward is -Z. The root pivot is at z=253. Ground is 3 studs below the root (y -6 vs -3).

---

## 1. Structure

### 1.1 Hierarchy

`VFX` is a Part. Its five child Attachments are five independently triggered beats. There are no scripts, so the ability code fires each beat (EmitCount/Delay convention) and positions it.

| Beat | Root | Position | Sub-attachments | Emitters | Meshes / beams |
|---|---|---|---|---|---|
| Start (cast / stomp) | `VFX.Start` | z 253, ground y -6 | `Smoke` (12), `Misc` (8), `Mesh` | 20 | Shockwave dome x5, SpinWind x2, WindFlipForward x5 (decal flipbook) |
| Dash | `VFX.Dash` | z 253; dust at `Dash.Dash.DashDust.DustRaycast` (y -6.24, runtime ground raycast by name) | `Wind` (9), `Dash.Dash` (5), `DashDust` (3), `DustRaycast` (8), `Mesh`, `BeamWind`, `BeamWindSpin` | 25 | 12 mesh models, 16 beams, 10 Highlights |
| Slash | `VFX.Slash` | `Impact` at the centre; `Hit` at z 243 (10 studs ahead); `Meshig.Impact` at z 245.3 | `Impact` (8), `Slash.Slash` (8), `Hit` (4), `Hit.Impact` (6), `Hit.Wind` (7), `Smoke` (12), `Meshig`, `Trails`, `Slash.Inner/Outer` beams | 45 | 14 beams, 12 trails on a spin rig, 6 mesh models |
| Projectile | `VFX.Projectile` (attr `Enabled=false`, so moved at runtime) | z 253 | `Slash` (6, all `LockedToPart`) and `Mesh` | 6 | Impact cones x2, 4 decal-flipbook plates, ColorWind x2, SpinWind |
| Explosion | `VFX.Explosion` | z 213 (40 studs ahead; mesh parts are at local z -40) | `Starry`, `Impact.1` (5), `Impact.2` (8), `Misc.Wind/Smoke` (17), `Misc.Misc` (22 + Glow), `Mesh`, `PointLight` | 55 | Windy, Shockwave x5, Circle, Wind, Wind2 |

Inferred ability order from names and positions: Start (feet) → Dash (forward) → Slash (hit 8–10 studs ahead) → Projectile (slash wave travels) → Explosion (lands 40 studs out).

### 1.2 Per-beat timelines (seconds after the beat fires; real time includes TimeScale)

**Start** (`VFX.Start`, every EmitDelay is 0)
- 0.00: ground flats `Start.Misc.*` fire. Lives: `Impact16`/`impacto3` 0.07–0.09, `atlasyt`/`Impact289` 0.10, `Circular Smack` 0.07–0.35, `startimpact2` 0.2–0.35, `fading circle` 0.5–0.7.
- 0.00: smoke burst `Start.Smoke.rizzsmoke` / `smokeskib` (12 emitters). Fast debris puff `13464599286` lives 0.167–0.444 (TimeScale 0.8, so 0.21–0.56 real). Heavy puffs live 0.958–1.534 at TimeScale 0.7, which is **1.37–2.19 s real**.
- 0.00: mesh layers `Start.Mesh.Shockwave.RunGrad` (5 domes, 1.0 s), `Start.Mesh.SpinWind.Model` (2 swirls, 0.8 s), `Start.Mesh.Wind.WindFlipForward` (5 bowls, 1.0 s, decal flipbook `Flipbook_Change_Duration=1`).
- Total ≈ 2.2 s. The read is front-loaded: the flash is over by 0.35 s, and smoke and mesh carry 0.35–2.2 s.

**Dash** (`VFX.Dash`)
- 0.00: `Dash.Wind.*` (9 emitters: shockwave ring, gradients, winds; lives 0.2–1.9; `LingerShock` 1.75–2.92). `Dash.Dash.*` energy wisps (0.2–0.4). `DashDust` speedlines (0.06–0.07). `DustRaycast` ground dust (0.4–1.9).
- Mesh flashes in `Dash.Mesh.Impcts` are staggered: `Main.Model` (crown, 0.125 s, EmitDuration 0.2) and `Main.Model` (splash 0.155 s) at 0.00. `Bright.Bright`/`Bright3` at 0.00 (0.187 s). `FastWind2` at **0.05** (0.05 s). `Bright2` at 0.05. `FastWind`, `Line.Impact` #2, `Bright.Model` at **0.10** (0.035 / 0.125 s). `Main.Model` (bowl crown) at **0.12**. `Wind.Wind` at **0.20** (0.771 s).
- 0.00–1.00: `Dash.BeamWind.1-4` (4 curved beams × 2 textures) and `Dash.BeamWindSpin.SpinModel` (4 × 2 beams spinning 180° about Z over 1 s).
- Total ≈ 2.9 s (LingerShock tail). The hit window is 0–0.25 s.

**Slash** (`VFX.Slash`)
- 0.00: centre burst `Slash.Impact.*` (lives 0.05–0.23). Smoke `Slash.Smoke.*` (same 12 emitters as Start.Smoke, up to 2.2 s real). `Slash.Hit.Wind.*` (0.2–1.9 s). Meshes `Meshig.Impact.mmmm2` (0.1 s), `Meshig.Circle` (0.5 s), `Shockwave` (1 s), `SpinWind` (0.8 s), `WindFlipForward` (1 s). Trail spin rig `Slash.Trails.SpinModel` (SpinDuration 1).
- **0.10**: slash sprites `Slash.Slash.Slash.*` (life 0.2). Beams `Slash.Slash.Inner/Outer.*` (EffectDuration 0.4, so 0.1–0.5). Target-side hit `Slash.Hit.*` and `Slash.Hit.Impact.*` (0.05–0.7). Mesh `Meshig.Impact.mmmm` (0.1 s).
- The 0.1 s gap is a two-beat hit: centre pop and smoke first, then the blade arc lands with the target-side flash.

**Projectile** (`VFX.Projectile`)
- 0.00: `Projectile.Slash.*` crescent flipbooks, LockedToPart (life 0.25; one ghost copy at 0.5). `Mesh.Impact.mmmm2` (0.1 s). `Flipbooks.1` (0.1 s), `Flipbooks.2/3/7 (spec)` (0.5 s). `ColorWind`/`ColorWind2` (0.2 s). `SpinWind` (0.8 s).
- 0.10: `Mesh.Impact.mmmm` (0.1 s).

**Explosion** (`VFX.Explosion`)
- 0.00: `Impact.1.*` and `Impact.2.*` (lives 0.05–0.2). Meshes `Circle.Model` (0.15 s), `Wind2.Model` (0.25 s), `Wind.Model` (0.5 s), `Shockwave.RunGrad` (5 domes, 1 s). `PointLight` (#7E63FF, Range 25, Brightness 0 stored, so it is driven at runtime).
- 0.05: `Starry.ParticleEmitter` (EmitCount 20 over EmitDuration 0.1, life 0.05–0.1).
- **0.10**: the whole `Misc` tree (22 emitters). `main` 0.37, `impactig` 0.34, `Glow` 0.7, `soft` 0.6–1.4, `Specs` 0.6–1.8, `Smoke` 0.8–2.0, `LingerShock` 1.75–2.92. Mesh `Windy` (0.4–0.8, delay 0.1).
- Total ≈ 3.0 s. Sharp shapes live 0–0.2 s, the energy body 0.1–0.47 s, smoke and specs to 2 s, the linger ring to 3 s.

---

## 2. Particle roles

Abbreviations: LE = LightEmission, Br = Brightness, LI = LightInfluence, Z = ZOffset, VPerp/VPar = VelocityPerpendicular/Parallel, FC = FacingCamera, FCWU = FacingCameraWorldUp. Size and Transparency are `time:value(±envelope)`. Unless stated, Speed is near zero (0.001–0.04), Drag 0, LockedToPart false and LI 0.

### 2.1 Ground flats / impact frames (Start)

All `VFX.Start.Misc.*`: VPerp, EmissionDirection Top, SpreadAngle 0, speed 0.001. They lie flat on the ground and never move. Colour #4769FF→#7E63FF, LE 0, EmitDuration 0.1.

| Path | Tex | Flip / eff. fps | Count / Rate | Life | Size | Transp | Br | Z |
|---|---|---|---|---|---|---|---|---|
| `Start.Misc.atlasyt` | 15855894460 (4 blurred angular glints) | none | 1 / 7 | 0.1 | 20 keys 5.01→11.69 ease-out (±2.5) | 0:0.462 1:1 | 15 | 0 |
| `Start.Misc.fading circle` | 15825676974 (4x4 thin ring breaking into arcs) | 4x4 OneShot, 23–32 fps | 1 / 2 | 0.5–0.7 | 3.34→10.02 ease-out (±3.34) | 0:0.462 1:1 | 25 | 0 |
| `Start.Misc.impacto3` | 128717402708509 (4x4 star pop → spiky ring) | 4x4 OneShot, 178–229 fps (~5 render frames) | 1 / 4 | 0.07–0.09 | 5.01→9.19 | 0:0 1:0 | 12 | 0.1 |
| `Start.Misc.startimpact2` | 14091984485 (4x4 small spike burst) | 4x4, 46–80 fps | 1 / 4 | 0.2–0.35 | 5.01→9.19 | 0:0 1:0 | 12 | 0.1 |
| `Start.Misc.Impact289` | 73649245182561 (4x4 thick ring → thin ring) | 4x4, 160 fps | 1 / 7 | 0.1 | 5.01→14.2 | 0:0.462 1:1 | 15 | 0 |
| `Start.Misc.Impact16` | 16892233716 (radial soft spike ring) | none | 1 / 4 | 0.07–0.09 | 0:3.34 1:10.02 (2 keys) | 0:0 1:0 | 1, **LE 1** | 0.1 |
| `Start.Misc.Circular Smack` (×2) | 18140248952 (4x4 square pop → ring) | 4x4, 46–107 / 107–229 fps | 1 / 7 and 1 / 10 | 0.15–0.35 / 0.07–0.15 | 8.32→13.52 / 8.32→15.6 (±4.16) | 0:0 1:0 | 7 | 0 / 0.3 |

Why it works:
- Seven different impact frames stack in the same 0.1 s, but no two share a lifetime band (0.07, 0.1, 0.15–0.35, 0.2–0.35, 0.5–0.7). The ground mark keeps changing shape for 0.7 s instead of one sprite scaling up.
- Only one of seven is LE 1. The rest are LE 0 at Br 7–25, so the blue stays saturated instead of washing to white.
- Flipbook sprites keep transparency 0 for their whole life and let the frames dissolve themselves.

### 2.2 Core flash / star bursts (Slash, Hit, Explosion)

These attachments share one template: SpreadAngle [-360,360] (velocity in any direction), speed 0.02–0.04, VPerp. The flat sprites end up at random 3D angles, which gives a volumetric spiky burst from flat textures. Colour #4769FF→#7E63FF unless noted, Rate 12.587 (unused).

| Path | Tex | Flip | Count | Life | Size | Transp | LE / Br | Squash | Z |
|---|---|---|---|---|---|---|---|---|---|
| `Slash.Impact.Images/spritesheet-36dd (1)` | 89956780005603 (4x4 star pop → ring of shards) | 4x4, 70–139 fps | 2 | 0.115–0.23 | 0:0 .094:2.25 .14:3.94 .2:6.29 .254:8.35 .329:9.85 .39:11.35 .516:12 1:12 (±1.49) | 0:0 1:1 | 0 / 5, colour #4769FF flat | – | 0 |
| `Slash.Impact.Star15` | 17062452486 (4-point star) | none | 2 | 0.063 | same 9-key ramp to 12.84, hold from .516 | 0:0 1:0 | **-1** / 8 | 0.4 const | 0.5 |
| `Slash.Impact.Untitled_Artwork_34` | 124535207786292 (lens glint, tiny core + flare) | none | 2 | 0.063 | ramp to 15.78 | 0:0 1:0 | **1** / 8 | – | 0.5 |
| `Slash.Impact.BeamDouble sided flare` (a) | 10938996384 (vertical lens streak) | none | 3 | 0.077–0.154 | ramp to 16.42 | 0:0.5±0.5 1:1 | **-0.5** / 8 | -0.5 const | 0 |
| `Slash.Impact.BeamDouble sided flare` (b) | 10938996384 | none | 3 | 0.077–0.154 | ramp to 22.33 | 0:0.819±0.181 1:1 | 0 / **0** (black) | -0.5 | 0 |
| `Slash.Impact.68` | 12402897209 (soft glow ring) | none | 2 | 0.1 | 19 keys 2→5 (±4) | 0:0 1:1 | 0 / **0** (black ring), white | – | 0 |
| `Slash.Impact.Images/HitFX2` | 8133065785 (soft spiky ring) | none | 2 | 0.05–0.063 | 19 keys 2→15 (±3) | 0:0 1:1 | 0 / **0** (black) | – | 0 |
| `Slash.Hit.Impact.Images/spritesheet-36dd (1)` | 89956780005603 | 4x4 | 2 | 0.115–0.23 | ramp to 15.6 (±1.94) | 0:0 1:1 | 0 / 15 | – | 0 |
| `Slash.Hit.Impact.Untitled_Artwork_34` | 124535207786292 | none | 2 | 0.063 | ramp to 20.52 | 0:0 1:0 | 1 / 8 | – | 0.5 |
| `Slash.Hit.Impact.Images/133` | 16892305780 (sharp spiky star) | none | 2 | 0.063 | ramp to 21.69 | 0:0 1:0 | **-1** / 8 | 0.4 | 0.5 |
| `Slash.Hit.Impact.Images/HitFX2` | 8133065785 | none | 2 | 0.05–0.063 | 19 keys 2.6→32.5 (±6.5) | 0:0 1:1 | 0 / **0** (black) | – | 0 |
| `Explosion.Impact.1.*` | the same five textures as Hit.Impact | – | ShardVariant 10+10, Artwork 4, 133 ×3, HitFX2 ×2 | same | same | same | same | same | same |
| `Explosion.Impact.2.Impact450` | 11037781450 (soft 8-spike star) | none | 2 | 0.07 | 12 keys 0→25 ease-out | 0:0 1:0 | 0 / 1, #3B8AE9→#5C33E9 | – | 0 |
| `Explosion.Impact.2.Impact16` | 16892233716 | none | 2 | 0.07 | 0→20 | 0:0 1:0 | 0 / 1 | – | 2 |
| `Explosion.Impact.2.Impact13` | 16892226410 (sharp star with hole) | none | 1 | 0.07 | 0→15, **VPar** | 0:0 1:0 | 0 / 1 | – | 2.5 |
| `Explosion.Impact.2.Flares9` | 137638481942283 (4-point chromatic lens star) | none | 2 | 0.07 | 0→20, VPar | 0:0 1:0 | 0 / 15 | – | 2.8 |
| `Explosion.Impact.2.Flare3` (×2) | 17268259842 (soft star flare) | none | 2+2 | 0.07 | **linear shrink** 15→0 / 25→0 | 0:0 1:0 | 1/11 and 0/11 | 0 .149:-0.443 .275:0.738 1:1.623 | 3 |
| `Explosion.Impact.2.Images/2 (6)` | 86098327684215 (halftone dot disc) | none | 1 | 0.2 | 18 keys 10→15 | 18 keys 0→1 ease-in | 1 / 0.1 | – | -1 |
| `Explosion.Starry.ParticleEmitter` | 13869207552 (thin 4-point star) | none | 20 over 0.1 s, delay 0.05 | 0.05–0.1 | 0:0 .098:13.28(±2.8) .172:6.42 .318:2.11 .429:0.69 1:0 | 0:0 1:0 | 0 / 15, FC, speed 750, Drag 40, Cylinder | – | 0 |

Why it works:
- **Lives of 0.05–0.07 s are 3–4 rendered frames.** The flash reads as an impact frame, not as an animation.
- **Every bright star has a black twin.** The `HitFX2` Br 0 ring (2→32.5 in 0.06 s) and the `68` Br 0 ring sit under the LE −1/0/1 stars, carving contrast into any background (Slash.Impact, Hit.Impact, Explosion.Impact.1).
- **The ZOffset ladder in Explosion.Impact.2** (−1, 0, 2, 2.5, 2.8, 3) keeps the flares (Z 3) on top of the soft stars (Z 0–2) and the halftone disc (Z −1) underneath.
- The size ramp `0 → full by 0.516 then hold` with transparency `0:0 1:0` means the sprite reaches full size in half its life, then is cut while still opaque. That is a hard cut, not a fade.

### 2.3 Speed shards / streaks

| Path | Tex | Flip | Count | Life | Speed | Size | Squash | Orient | Br / Z |
|---|---|---|---|---|---|---|---|---|---|
| `Slash.Impact.ShardVariant1` | 14052683457 (2x2 jagged lightning shards) | 2x2 OneShot, 63 fps (one frame per render frame) | 2 | 0.063 | 155 | 0→8.52 (9 keys, hold .516) | 0:0.5 1:-0.75 | VPar | 5 / 0 |
| `Slash.Hit.Impact.ShardVariant1` (×2) | same | 2x2 | 5 + 5 | 0.063 | 201.7 | 0→11.07 | 0.5→-0.75 | VPar | 5 / 0 and **1 / -0.5** (dim copy behind) |
| `Explosion.Impact.1.ShardVariant1` (×2) | same | 2x2 | 10 + 10 | 0.063 | 201.7 | 0→11.07 | 0.5→-0.75 | VPar | 5 / 0 and 1 / -0.5 |
| `Slash.Hit.Beam Slash 1` | 132896267631926 (white spiky diamond shard) | none | 2 | 0.1 | 33.9, Drag 5, dir Left | 18 keys 11.25→0.75 | 18 keys **2→5** | VPar, Rotation 90 | 25, #6333FF→#2773FF / 1 |
| `Slash.Hit.Images/IMPACT_SLASH_00000` | 129799098294780 (white spiky blade sliver) | none | 2 | 0.1 | same | same | same | same | same |
| `Dash.Dash.DashDust.MainSpeedline` | 92756777074741 (vertical torn speed-line cluster) | none | 2 | 0.06 | 0 | 11 keys 6.1→0 | 0:-0.488 1:3 | VPar, rot 90 | 15, #4769FF / -1 |
| `Dash.Dash.DashDust.SpeedlineContrast` | 92756777074741 | none | 2 | 0.07 | 0 | 6.1→0 | same | same | 15, #7E63FF / -1 |
| `Dash.Dash.DashDust.Shard` | 18236638593 (torn horizontal wave shard) | none | 2 | 0.06 | 0.001, Drag 15.8 | 0 .203:3.61 1:0 | -0.488→3 | VPar, rot -90 | 15, **#000000**, LE 0.65 / -1 |

Why it works:
- Shards travel 155–201 studs/s for 0.063 s, about 10–13 studs, which matches the 12-stud core flash. They read as a burst of sparks, not floating sprites.
- **Squash animates opposite to size.** ShardVariant squash goes 0.5→−0.75 while size grows, so shards go from fat to needle. `Beam Slash 1` shrinks 11.25→0.75 while squash rises 2→5, so the slash line thins to a hairline as it flies.
- A Br 1 copy at Z −0.5 sits behind each Br 5 shard group: free depth and outline.

### 2.4 Slash crescents (flat flipbooks) and slash beams/trails

Particles (`VFX.Slash.Slash.Slash.*`: EmitDelay 0.1, life 0.2, VPerp with dir **Bottom**, so they lie flat. Colour #4769FF→#7E63FF, size constant with no curve):

| Path | Tex | Flip / fps | Size | Rotation | Transp | LE / Br | Z |
|---|---|---|---|---|---|---|---|
| `…Slash.Texture` (a) | 109873341088705 (4x4 thin crescent sweep) | 4x4, 80 fps | 9.24 | -60 | 0:0 1:0 | 0 / 1 | 0 |
| `…Slash.Texture` (b) | 109873341088705 | 4x4 | 10.56 | -60 | 0:0 1:0 | 0 / 8 | 0.5 |
| `…Slash.Images/14` | 10365549704 (soft-edged half-moon arc) | none | 11.616 | 180 | 0:0 1:1 | 0.5 / 1 | 0.5 |
| `…Slash.Texture` (c) | 71676569644693 (4x4 thick crescent sweep) | 4x4 | 10.56 | 0 | 0:0 1:0 | 0 / 8 | 0.5 |
| `…Slash.Images/texture` | 13550807043 (4x4 bold crescent) | 4x4 | 10.56 | -30 | 0:0 1:1 | 0 / 1 | 0 |
| `…Slash.27` | 12402863039 (soft blurred double arc) | none | 10.56 | -60 | 18-key ease-in 0→1 | 0 / 8 | -0.1 |
| `…Slash.Images/117233312299691` | 84309225447430 (4x4 ring of fine strands) | 4x4 | 12 | 0 | 0:0 1:0 | 0 / 8 | 0.5 |
| `…Slash.Images/24252` | 13378750401 (4x4 thin circles) | 4x4 | 12 | 0 | 0:0 1:0 | 0 / 8 | 0.5 |
| `Projectile.Slash.*` (6) | same first five textures | 4x4, 64 fps (life 0.25) | 9.24–11.6 | same | same; extra `Images/texture` with life 0.5, 0:0.5 1:0.5 | same | same, all **LockedToPart** |

Beams `VFX.Slash.Slash.Inner.Start.*` and `…Outer.Start.*`: 7 each, FaceCamera, Segments 40, CurveSize0/1 ±14.52 (Inner) or ±15.84 (Outer), Width1 0 (tapered tip), colour #5A7BDA→#7E63FF, LE 0, EffectDuration 0.4, Width0 tweened to 0 (`Width0_End=0`, `Speed_End` 3 Inner / 2 Outer).

| Beam | Tex | Width0 | Br | Z | Transparency |
|---|---|---|---|---|---|
| `76` | 12402903335 (soft vertical glow gradient) | 19.8 | 8 | -0.3 | 0:1 .363:1 .54:0.831 .731:0.819 1:1 (faint 17% halo) |
| `Images/trail13` | 15937996601 (torn streaky energy) | 4.356 | 1 | -0.2 | window (below) |
| `Images/middlebig (2)` | 16510012123 (solid white rect) | 3.564 | 1 | -0.1 | window |
| `Images/Mid stri[` ×4 | 16510042588 (solid white rect) | **3.96 / 2.772 / 1.98 / 1.188** | **1 / 2 / 4 / 8** | -0.009/-0.009/-0.008/-0.007 | window |

Window transparency: `0:1 .125:1 .239:0.612 .446:0 .71:0.019 .822:1 1:1`. Only 45–71% of the arc is solid, so the curved beam reads as a crescent with two soft ends.

Trails `VFX.Slash.Trails.SpinModel.Part.{1-4}.*`: 4 arms 10 studs out on a spin rig (`SpinRotation [0,-180,0]`, SpinSpeed 2→0 over 2 s, SpinDuration 1). Each arm carries:
- `Beam Slash`: 129799098294780, Br 15, #4A2AFF, Lifetime 0.2, WidthScale 1.
- `Beam Slash 1`: 132896267631926, Br 15, #3363FF, Lifetime 0.2, WidthScale 0→1(0.199)→0.
- `Wind`: 74505180922435 (white wind ribbon), Br **0** (black), Lifetime 0.4, WidthScale 0→1→0, transparency 1→0(0.198)→1.

Why it works:
- The crescent is built from **8 flipbook layers rotated -60/-30/0/180** with sizes stepped 9.24 / 10.56 / 11.6 / 12. That gives a thick, layered arc in 0.2 s, and each layer's frames wipe it out.
- **The stacked beams are a value gradient, not shape-building.** Width ×1.67/×1.4/×1.43 while Br halves (8→4→2→1), with the narrowest beam on top (Z −0.007). The result is a hot core with a soft falloff, plus one 19.8-wide 17% halo.
- Trails are driven by a spinning rig, not particle streams. One 360° sweep gives a smooth ribbon, and the black `Wind` trail (Br 0, life 0.4) lingers twice as long as the bright blades (0.2) as a dark after-image.

### 2.5 Energy body / blooms (Explosion.Misc.Misc, Slash.Hit)

`VFX.Explosion.Misc.Misc.*`: EmitDelay 0.1, spread [360,-360] (random plane), VPerp unless FC, colour #7E63FF→#4769FF (reversed: violet first), LE 0, RotSpeed ±10 unless noted.

| Path | Tex | Flip / fps | Count | Life | Size | Transp | Br | Z |
|---|---|---|---|---|---|---|---|---|
| `main.Images/EnergyVFX8` ×2 | 11446801985 (8x8 small energy wisps, low value, max 109/255) | 8x8 OneShot, 173 fps | 2+2 | 0.37 | 18 keys 6→21 (±7.5) | 17 keys late fade: 0 .504:0.07 .748:0.215 .892:0.484 .971:0.873 1:1 | 5 | 0 / -0.003 |
| `main.S` | 105164420635468 (Custom, spiky white ring frames) | Custom @16 | 3 | 0.37 | 19 keys 0→21, **S-curve**: 0 .283:1.54 .392:4.23 .494:11.96 .594:17.43 1:21 | 0:0 1:0 | 5 | 0 |
| `main.T` | 92991665171281 (Custom, thick torus → broken ring) | Custom | 1 | 0.37 | 18 keys 0→15 (±1.5) | 0:0 1:0 | 5 | 0 |
| `main.Images/12656840930_blur (1)` | 101845528452864 (4x4 blurred smoke wisps) | 4x4, 43 fps | 5 | 0.37 | 7.5→21 (±7.5) | 18-key ease-in | 15 | -0.001 |
| `main.E` | 13521633748 (4x4 thick ring → thin ring) | 4x4, 43 fps | 1 | 0.37 | 0→22.5 (±6) | 0:0 1:0 | 5 | 0 |
| `main.Images/13486409973_2` | 133891493735697 (4x4 small spike rings) | 4x4 | 1 | 0.37 | 0→22.5 | 0:0 1:0 | 3 | 0 |
| `impactig.mi` | 110703113355989 (4x4 crescent bubble splashes) | 4x4, 47 fps | 4 | 0.34 | 18 keys 0→34.65 (±2.5) | 0:0 1:0 | 4 | -1.2 |
| `impactig.no` / `.ig` | 110017652984281 (Custom radial spike rings) | Custom | 4 / 4 | 0.34 | 0→19.8 | 0:0 1:0 | 4 / 1 | -1 / -1.2 |
| `Misc.Misc.Glow` | 6673021984 (soft round glow) | none | 1 | 0.7 | 25.2→31.5 (18 keys) | 0→1 ease-in (18 keys) | 4, FC, speed 0.004 | -1 |
| `Slash.Hit.Images/Circle_Disolve_2_00000` | 119057920510209 (4x4 eroding ring) | 4x4, 46 fps | 1 | 0.35 | 20 keys 5→20 | 0:0 1:0 | 8, #3D94FF→#8921FF | 0 |
| `Slash.Hit.Images/firebub` | 135127539536518 (jagged white blob/rock) | 4x4, 23–53 fps | 2 | 0.3–0.7 | 5→15 (±5) | 0:0.594 1:1 | 1, **LI 1**, white | 0 |

Why it works:
- Lifetime is fixed at 0.37 for every `main` layer and 0.34 for every `impactig` layer, so they finish together. Variety comes from texture and size (15/21/22.5/34.65), not from timing noise.
- Late-fade transparency (opaque for about 50% of life, gone in the last 10%) keeps the bloom solid while it expands.
- `main.S` uses an S-curve size (slow start, fast middle, settle). It lags the ease-out layers, so the ring visibly leaves the core.

### 2.6 Wind / shock rings

| Path | Tex | Flip | Count | Life | Size | Transp | LE / Br / LI | RotSpeed | Z |
|---|---|---|---|---|---|---|---|---|---|
| `Slash.Hit.Wind.Shockwave`, `Dash.Wind.Shockwave` | 17613747219 (soft glow ring with streaks) | none | 2 | 0.201–0.356 | 0:0.83(±.83) .167:6.62(±3.9) .679:12.52(±4) 1:14.65(±4.25) | **0:0 .128:0 .185:0.693(±.2) .648:0.926(±.07) 1:1** | 1 / 0.3 | 0 | 1 |
| `Explosion.Misc.Wind/Smoke.Shockwave` | same | none | 2 | same | ×1.5: to 21.97 | same | 1 / 0.3 | 0 | 1 |
| `Slash.Hit.Wind.gradient` ×2, `Dash.Wind.gradient` ×2 | 15855894460 and 102929865519087 (bright glow ring) | none | 1+1 | 0.945–1.512 (TS 0.9) | 2→26.7, 12 keys expo-out | 0:0.4 .1:0.698 .2:0.852 ... 1 | 1 / **0.1** / 0, colour **#FFFFFF→#000000** | ±15.9 | 0 |
| `Explosion.Misc.Wind/Smoke.gradient` ×2 | same | none | 1+1 | same | 3→40.05 | same | 1 / 0.1 | ±15.9 | 0 |
| `Explosion.Misc.Wind/Smoke.gradient` | 114199959187614 (thin glass ring) | none | 1 | 1.068–1.708 | 2.06→27.45 | 0:0.1 .1:0.549 ... | 0.5 / **0** | ±42.6 | 0 |
| `Slash.Hit.Wind.winds` (a/b), `Dash.Wind.winds`, `Explosion…winds` | 109440284900004 (4x4 brushy wind swirl, A grade) | 4x4, 8–32 fps | 1+1 | 0.505–1.92 (Expl 0.4–0.8) | 0→17.2 (±4.7) | **0:1 .03:0.918 1:1** (max 8% opacity) | pair: LE0/Br0 (black) + LE1/Br1, #848484 | Expl ±50 | 0 |
| `…winds` (10149702982) | thin double wind arcs ring | none | 2 | 0.253–0.758 | 0→16.6 | 0:0 .043:0.356 .114:0.625 .241:0.819 .395:0.9 1:1 | 1 / 1 | **±55.4**, Rotation 45 | 0 |
| `…winds` (88867995909352) | 4x4 smoke-ring puff (C grade) | 4x4 OneShot (Framerate 11.7 ignored), 42 fps | 2 | 0.377 | 0→22.2 | 0:0.806±0.081 1:1 | 0 / 1 / **LI 1** | 0 | 1 |
| `Dash.Wind.winds` (17409991165) | thin twin crescent arcs | none | 2 | 0.253–0.758 | 0→11.3 | 0:0 .273:0 .399:0.55 .604:0.856 1:1 | 1 / 2 | **±580.9** | 1 |
| `Dash.Wind.winds` (10859315454) ×2 | thin twin arcs (B) | none | 2+2 | 0.505–1.516, TS 0.6 | 0→9 / 0→10.9 | **0:1 .069:0 .248:0.425 .565:0.819 1:1** | 1 / 0.895, **LI 0.55**, colour **#4B4B4B / #373737** | ±316.7 / -284.5 | 0 |
| `Dash.Wind.winds` (11820076505) | soft ring with streaks | none | 2 | 0.505–0.758 | 0→7.1 | 0:1 .076:0.069 .142:0 .301:0 .383:0.25 .447:0.488 .555:0.775 .668:0.887 1:1 | 1 / 0.1 | 0 | 0 |
| `Dash.Wind.LingerShock`, `Explosion…LingerShock` | 127240797498085 (broken thin crescent ring) | none | 2 | **1.749–2.915** | 0.08→12.6 / 0.13→18.97 expo-out | 0:0.8 .1:0.9 .2:0.951 ... 1 | 0.2 / 2 / **LI 0.6** | ±85.8 | 0 |

All are VPerp with spread 10 (Slash/Dash) or 360 (Explosion) and speed 5–20 or 0.015–1.5.

Why it works:
- **Wind is built from rings, not streams.** It expands and rotates (RotSpeed 55–580 °/s) with very low opacity: 8% for the brush swirls, Br 0.1 for the gradients, 20% start for LingerShock.
- **The shockwave is a hold-then-cliff.** Fully opaque for 13% of life, then 69% transparent by 18.5%. You get one solid ring frame, then a ghost.
- Grey or black copies (#373737 / #4B4B4B with LI 0.55, Br 0 brush winds) give wind a dark edge so it reads on bright skies.

### 2.7 Smoke and dust (including dark layers)

Start.Smoke and Slash.Smoke are identical 12-emitter sets. Representative rows:

| Path | Tex | Flip / fps | Count | Life (TS) | Size | Transp | Colour | LE / Br / LI | Speed / Drag / Acc | Orient | Z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `Start.Smoke.rizzsmoke` (125085407527682) | 4x4 detailed puffs (A) | OneShot, 10–17 fps sim (7–12 real) | 1 | 0.958–1.534 (0.7) | 12 keys 1.7→4.26 (±1.7) | **0:0.8 1:1** | #7D7D7D→#414141 | 0.45 / 0 / 0.85 | 6.8–27.5 / 1.35, Box InAndOut, spread 45 | FC | 2 |
| `…rizzsmoke` (116535655897049) | dense soft grey puff (B) | none | 1 | same | 0→2.8 | 0:0.8 1:1 | same | 0.3 / 1 / 0.85 | 11.5–43.5 / 4.5, dir Left, spread 180 | FC | 2 |
| `…rizzsmoke` (131667932715858) | speckle dust (value max 86) | none | 1 | 0.556–1.333 | 1.33→3.34 | 0:0.8 1:1 | #6D6D6D | 0.55 / 15 / 0.9 | 11.4–48 / 2.7 | FCWU | 3 |
| `…rizzsmoke` (13464599286) | 4x4 debris clumps | **Loop@13.5**, 2–6 frames seen | 1 | 0.167–0.444 (0.8) | 0.61→2.13 (.175)→5.57 | 0:0.8 1:1 | #767476, attr `UseGroundColor` | 0 / 1 / 0.9 | 61.8 / 6.3 | VPerp | 0 |
| `…rizzsmoke` (116686317011720) ×2 | 4x4 dark small puffs (B) | 14–19 fps | 1+1 | 0.833–1.111 | 2.58→6.45 / 1.72→4.3 | 0:0.8 1:1 | **#383838** / #535353 | 0.6 / 12 and 3 / 0.9, 0.8 | 25–43 / 4.5 | VPerp / FC | -0.5 |
| `…rizzsmoke` (15072761142) | 4x4 radial streak ring | 21–53 fps | 1 | 0.3–0.75 | 0→5.67 | 0:0.906 .496:0.881 1:1 | white | 0 / 1 / 0 | 50–63 / **10** | VPerp | -2, **Locked** |
| `…rizzsmoke` (14538969234) | radial wind-streak ring | none | 1 | 0.5–1.1 | 0→12.6 expo | 0:0 .1:0.674 .2:0.845 ... 1 | white | 0 / 1 | 0.008 | VPerp | 0 |
| `…smokeskib` (8527116276) ×2 | large fluffy puff (A) | none | 1+1 | 0.6–1.0 | 0→7.34 | 0:0 .097:0.453 .198:0.688 ... 1 (11 keys) | #616161 | 0 / 15 / 0.75 | 0.6–60 / 7 / **Acc -14.8 Y**, dir Back | FCWU | 2 |
| `…smokeskib` (15415212938) ×2 | 4x4 billow (A) | 16–27 fps | 1+1 | 0.6–1.0 (0.85) | 0→4.64 | 0:0 .095:0.533 ... | white | 0 / **0.4** / 0 | same | FCWU | 2 |

One copy of each `smokeskib` pair has squash 0→1.787 (flattens wide), the other has random Rotation ±360. Two versions of one puff give silhouette variety.

Explosion smoke `VFX.Explosion.Misc.Wind/Smoke.Smoke.*`: EmitDelay 0.1, speed 48–91, Drag 6.5–7, spread 360, FC, RotSpeed ±10.

| Path | Tex | Flip | Count | Life | Size | Transp | Colour / Br | Z |
|---|---|---|---|---|---|---|---|---|
| `Smoke.bl` | 12865691168 (8x8 small smoke puffs) | 8x8, 40–80 fps | **24** | 0.8–1.6 | 10.5→13.5 (±6) | **0:1 .057:0.969 .108:0.911 .327:0.956 ... 1** (max 9%) | white / **Br 0** (black) | -1.7 |
| `Smoke.blackig` | 13026594575 (8x8 dark puffs, value max 68) | 8x8, 40–46 fps | 12 | 1.4–1.6 | 0→11.7, 18-key ease-out | 0:0.5 → 1 (18 keys) | Br 0 (black) | -1.7 |
| `Smoke.blacktoo` | 80036442129265 (soft noisy cloud) | none | 12 | 1.4–1.6 | same | same | Br 0 | -1.6 |
| `Smoke.soft` (115742930526861) | thin energy strands | none | 5 | 1.4–1.6 | 0→12.15 | 0:0.8→1 | #7E63FF→#4769FF / 1 | -1.4 |
| `Smoke.soft` (80036442129265) | noisy cloud | none | 5 | same | same | 0:0.5→1 | **#000000** / 1 | -1.3 |
| `Smoke.soft` (80036442129265) | noisy cloud | none | 5 | same | same | same | violet / 1, **LE 1** | -1.1 |
| `Smoke.white` ×3 | 11943560085 / 82958008646366 (Custom white brush blobs), 89531304475987 (4x4 white ring wisps) | Custom / 4x4 @16 | 4 / 12 / 2 | 1–2 / **0.2** / 1–2 | 0→22.5 (±6) | 0:0.95 → 1 (max 5%) | white / LE 1, Br 0.4–0.7 | 0 |

Dash ground dust `VFX.Dash.Dash.DashDust.DustRaycast.*` (colour #9D9D9D→#646464, EmissionDirection Top from a ground-facing attachment):

| Path | Tex | Life | Size | Transp | LE / Br / LI | Speed / Drag | Notes |
|---|---|---|---|---|---|---|---|
| `smoke1` | 92256100738715 (soft grey puff) | 0.604–0.906 | 0→5.6 | 0:0 → 1 (11 keys) | 0.15 / 1 / 0.75 | 51–154 / 8.2 | Z -2 |
| `SmokeGround2` | 129439214802271 (4x4 white curly puffs) | 0.5 | 0→4.4 | 0:1 .23:0.522 .602:0.852 1:1 | **-1 / 4.85** / 0 | 7–59 / 3.2 | Locked |
| `SmokeGround` | 99243995635638 (big soft cloud) | 0.4 | same | 0:1 .188:0.587 ... | 0 / 1 / **1** | 1.5–80 / 2.4 | Locked |
| `Smoke` (116535655897049) | dense puff | 0.4–0.7 | 0→4.25 | 0:0 .1:0.549 ... | 0.4 / 1 / 0 | 22–44 / 0 | Z -0.5 |
| `Smoke` (109916114854926) | speckle dust | 0.789–1.894 | 0→7.6 (S-curve) | 0:1 .044:0 .508:0.229 .746:0.876 1:1 | 0.3 / **0** / 1 | 9.6–36 / 3.8 | FCWU |
| `Smoke` (125085407527682) | 4x4 puffs | 0.6–1 (TS 0.7) | 0→6 | 0:0.492 ... | **-0.3** / 0 / 1 | 14.6–66 / 4.2 | Z 1.25 |
| `SmokeWind` | 118726955290846 (horizontal smeared smoke) | 0.4 | 0→13.5 | 0:1 .059:0.841 1:1 | **-0.5** / 4 / 0 | 22–73 / 2.5 | VPar |
| `goatedngl` ×2 | 104565188420017 (fluffy swirl puff, A) | 0.474–1.579 / 0.631–1.105 (TS 0.7 / 0.6) | 0→4.2 / 4.9 | 0:1 .065:0.57 .114:0.457 1:1 / 0:1 .129:0.731 1:1 | 0 / 2 / **1** | 22–73 / 5 | squash 0→0.487 |

Why it works:
- **Smoke is lit by the scene** (LI 0.75–1) and mostly LE 0–0.6. Energy is LI 0. Smoke reads as matter and energy reads as light.
- **Many faint sprites instead of one strong sprite.** `bl` is 24 sprites at 3–9% opacity, and Start smokes start at 0.8 transparency. Density comes from overlap, which never shows a sprite edge.
- **Dark smoke sits behind the energy** (Z −1.7 to −1.1 vs `main` at 0) and darkens the background so the violet bloom pops.
- TimeScale 0.6–0.85 on the heavy puffs slows them to feel weighty without changing the curves. Drag 4.5–10 against speed 25–63 makes dust burst and then stop dead.

### 2.8 Dash energy wisps and sparkle specs

| Path | Tex | Flip | Count | Life | Size | Transp | Colour | LE / Br | Motion | Z |
|---|---|---|---|---|---|---|---|---|---|---|
| `Dash.Dash.Images/Comp_1_00006` | 109753530816456 (soft energy wisp, value max 85) | none | 2 | 0.2–0.4 | **0:0 .1:2(±1) .418:0.875 1:0** | 0:0 1:0 | #1E29FF .121#441EB8 1#6F91FF | **-1 / 40** | Disc, dir Back, spread 20, 30–100 / drag 7, **VelocityInheritance 1**, VPar rot -90, RotSpeed 3 | 1 |
| `Dash.Dash.Images/13521398126_2` | 106333249010550 (4x4 small curl wisps) | 4x4, 40–80 fps | 2 | 0.2–0.4 | same | 0:0 1:0 | same | -1 / 25 | same | 1 |
| `Dash.Dash.Images/12656840930_blur (1)` | 101845528452864 | 4x4 | 2 | 0.2–0.4 | 0 .1:2 1:1 | 18-key ease-in | same | -1 / 25 | same | 1 |
| `Dash.Dash.Images/13486409973_2` | 133891493735697 | 4x4 | 2 | 0.2–0.4 | same | same | same | -1 / 40 | same | 1 |
| `Dash.Dash.Images/Comp_1_00008 (1)` | 139230833136379 (caustic energy web) | none | 2 | 0.2–0.4 | same | same | same | 0 / 40 | same | 1 |
| `Explosion.Misc.Misc.Specs.o` | 16501229582 (Custom grid of dots @64) | Custom | 12 | 0.6–1.1 | **0 .5:0.74 1:0** | 0:0 1:0 | #7E63FF | 0 / 9 | 18–67.5 / drag 4 | -2 |
| `…Specs.Images/171443688123846323` (a) | 17334135713 (single dot in corner) | none | 7 | 0.9–1.8 | 0 .5:1.5 1:0 | late fade: 0 ... .83:0.242 .923:0.442 .972:0.713 1:1 | #7E63FF | 0 / 15 | same | -2 |
| `…Specs.Images/171443688123846323` (b) | same | none | 12 | 0.9–1.8 | same | same | #7E63FF | 0 / **0** (black specs) | 36–75 | -2 |
| `…Specs.Images/LeafSpecV2.4x4` | 96793444669610 (4x4 tiny leaf/spark frames) | 4x4, 15–27 fps | 12 | 0.6–1.1 | 0 .5:3(±.75) 1:1.5 | 0:0 1:0 | #7E63FF | 0 / 15, VPerp | 36–82.5 | -2 |
| `…soft.i rebuke thee / no / mh / POKEMON` | 17612093017 (Custom white splatter blobs) | Custom @16 | 1 each | 0.6–1.1 | 20 keys 0→7.5 | 18-key ease-in to 1 | violet→blue | 0 / 5, 1, 4, 1 | 75–105 / drag 10 | ≈0 (-0.001..-0.003) |
| `…soft.Images/WterBonneTaille1` | 71203942292797 (4x4 splash outline clusters) | 4x4 | 4 | 0.6–1.1 | 0→7.5 | 0:0 1:0 | same | 0 / 1 | same | -0.001 |
| `…soft.2` | 12386363554 (scattered round dots) | none | 8 | 0.8–1.4 | 0→7.5 | 20 keys smooth-step 0→1 | same | 0 / 5 | same | -0.001 |

Why it works:
- **Specs use a diamond size curve (0 → peak at 0.5 → 0)** plus late-fade transparency, so they twinkle out instead of popping.
- Half the specs are Br 0 black copies, which gives sparkle-with-shadow on bright backgrounds.
- **Dash wisps use VelocityInheritance 1** so they trail the moving character. With LE −1 at Br 25–40 they read as dense, saturated cobalt instead of additive white.

---

## 3. Texture verdicts

Particles (P), beams (B), trails (T), decals (D).

| Tex | Use | What it is / why it works |
|---|---|---|
| 15855894460 | P ground glint, gradient wind | 4 blurred angular glints. Soft-edged directional shards add a sense of radial motion when flat on the ground. |
| 15825676974 | P ring | 4x4 thin ring breaking into arcs. Self-dissolving frames, so no fade curve is needed. |
| 128717402708509 | P impact | 4x4 star pop → spiky ring → fragments. 16 frames in 0.08 s means only every 3rd frame is seen. Works as a pop, but the frame count is wasted. |
| 14091984485 | P impact | 4x4 small spike burst. Thin, high contrast. |
| 73649245182561 | P impact | 4x4 thick ring → thin crackle ring. Good value range (solid → hairline). |
| 16892233716 | P | Radial soft spikes around a hole. The hole keeps the centre free for the star core. |
| 18140248952 | P | 4x4 square pop → ring (B). The blocky first frames give a "smack" read. |
| 89956780005603 | P | 4x4 star pop into a ring of shards. One texture holds both flash and debris. |
| 17062452486 | P | Clean 4-point star. A sharp silhouette survives LE −1. |
| 14052683457 | P | 2x2 jagged lightning shards. The 4 frames match the ~4 render frames of a 0.063 s life exactly. |
| 124535207786292 | P | Tiny hot core plus horizontal flare. LE 1 makes the only additive "photographic" glint. |
| 10938996384 | P | Vertical lens streak. With squash −0.5 it becomes a thin horizontal bar of light. |
| 12402897209 | P | Soft glow ring, used black (Br 0) as a shadow ring. |
| 8133065785 | P | Soft spiky ring, used black (Br 0) as a 32-stud shadow shock. |
| 109873341088705 / 71676569644693 / 13550807043 | P | 4x4 crescent sweeps (thin, thick, bold). The frames do the swipe, so the particle stays static. |
| 10365549704 | P | Soft half-moon arc, the static glow under the flipbooks. |
| 12402863039 | P | Soft blurred double arc for afterglow. |
| 84309225447430 / 13378750401 | P | 4x4 fine strand rings / thin circles: outer detail lines around the crescent. |
| 119057920510209 | P | 4x4 eroding ring (dissolve). Its edge breakup carries the hit's aftermath. |
| 135127539536518 | P | Jagged white rock-blob 4x4, lit (LI 1). Reads as physical debris. |
| 132896267631926 / 129799098294780 | P, T | Spiky shard and blade sliver. Strong alpha with taper both ends, ideal under squash and on trails. |
| 16892305780 | P | Sharp spiky star (A). |
| 17613747219 | P | Soft glow ring with radial streaks; a strong ring for the hold-cliff curve. |
| 102929865519087 / 114199959187614 | P | Bright glow ring / glass ring, wide and faint. |
| 109440284900004 | P | 4x4 brushy wind swirl (A). A brush texture gives painterly wind at 8% opacity. |
| 10149702982 / 10859315454 / 17409991165 / 11820076505 | P | Thin arc rings. Thin lines stay readable at high RotSpeed. |
| 88867995909352 | P | 4x4 smoke-ring puff, **graded C**: only the top row is strong and later frames are nearly empty, so its 0.377 s life spends most of its frames on almost nothing. **Weak.** |
| 127240797498085 | P | Broken thin crescent ring, a good lingering motif because gaps rotate visibly. |
| 13869207552 | P | Thin 4-point star, ideal for 20 fast sparks. |
| 11037781450 / 16892226410 / 137638481942283 / 17268259842 | P | Star family: soft 8-spike, sharp holed, chromatic lens, soft flare. Four silhouettes stacked by ZOffset. |
| 86098327684215 | P | Halftone dot disc, a stylised (manga) texture under the flash. |
| 12865691168 / 13026594575 | P | 8x8 small smoke puffs, low value (max 68). Built to be black or faint. |
| 80036442129265 / 115742930526861 | P | Noisy cloud / thin strands, low alpha. Fine for layering, weak alone. |
| 11943560085 / 82958008646366 / 89531304475987 | P | White brush blobs (Custom) and ring wisps at 5% opacity. |
| 16501229582 | P | Custom dot grid at 64 fps; the frame count is unknown (Custom). |
| 17334135713 | P | **A single dot in the bottom-left corner** (17×17 of 150 px). With Rotation ±360 it orbits the particle centre (off-centre spec trick), but at Size 1.5 the dot is about 0.17 studs. **Weak / easy to misuse:** it only reads because 19 copies are emitted. |
| 96793444669610 | P | 4x4 tiny leaf sparks: shape variety in specs. |
| 17612093017 / 71203942292797 / 12386363554 | P | Splatter blobs, splash outlines, scattered dots. |
| 11446801985 | P | 8x8 energy wisps at low value (max 109). **64 frames in 0.37 s = 173 fps**, so most frames are never drawn at 60 Hz. **Weak use** of an 8x8. |
| 105164420635468 / 92991665171281 / 13521633748 / 133891493735697 | P | Spike ring, torus → broken ring, thick → thin ring, spike rings: the ring vocabulary of the bloom. |
| 101845528452864 | P | 4x4 blurred wisps, the soft body. |
| 110703113355989 / 110017652984281 | P | Crescent bubble splashes and radial spike rings. |
| 6673021984 | P | Plain round glow, the only "generic glow" in the effect, at Br 4 behind everything. |
| 109753530816456 / 106333249010550 / 139230833136379 | P | Soft wisp, curl wisps, caustic web: dash energy. |
| 92756777074741 / 18236638593 | P | Torn speed-line cluster and torn shard. Torn edges read as speed. |
| 92256100738715 / 129439214802271 / 99243995635638 / 116535655897049 / 125085407527682 / 116686317011720 / 15415212938 / 8527116276 / 104565188420017 / 109916114854926 / 131667932715858 / 118726955290846 / 13464599286 / 15072761142 / 14538969234 | P | Smoke and dust family: soft puffs, billows, curls, speckle dust, smeared wind-smoke, debris clumps, radial streak rings. Mostly A/B catalog grades. Speckle dust (131667932715858, 109916114854926) has very low value (max 86) and only works at Br 15 / LI 1. |
| 16510042588 / 16510012123 | B | **Solid white rectangles.** The beam's shape comes entirely from the transparency window, Width taper and curve. Clean and fully controllable. |
| 12402903335 | B | Soft vertical gradient, a wide halo. |
| 15937996601 | B | Torn streaky energy, the only textured slash beam. |
| 74505180922435 / 137097904100100 | B, T | Wavy wind ribbon and smoky wind ribbon. TextureSpeed 1 / 3 scroll gives motion along the curved beams. |
| 13348146849 | D | Soft glow ring on the shockwave dome. |
| 8216160845 | D | White spiky burst crown, HDR blue on cones and plates. |
| 9572542664 / 106666573243094 | D | Spiky radial bursts, HDR on dome and cone meshes. |

---

## 4. Curves craft

Key-count distribution over the 151 emitters:
- Size: 2 keys ×17, 3 ×10, 9 ×15, 11–12 ×56, 18–20 ×43.
- Transparency: 2 keys ×80, 11 ×16, 17–18 ×19, 3–10 ×33.
- Squash used on 32. Random Rotation on 95. RotSpeed ≠ 0 on 64.

Patterns:
1. **Ease-out expansion with dense keys.** Most size curves are generated 11–20-key ease-outs (`Size_Start/End/Envelope`). Growth is front-loaded (≈50% of final size by t=0.1–0.2) and settles. The envelope (±0.8 to ±7.5) randomises final size per particle without extra emitters.
2. **Ramp-and-hold, then hard cut.** Impact sprites reach full size at 0.516 and hold to death with transparency `0:0 1:0`. They vanish while opaque, which reads as a frame cut (`Slash.Impact.*`, `Slash.Hit.Impact.*`, `Explosion.Impact.1.*`).
3. **Spike-and-decay.** `Explosion.Starry` peaks at 13.3 by 10% of life, then halves at every key down to 0.
4. **Diamond.** Specs go 0 → peak at 0.5 → 0 (`Explosion.Misc.Misc.Specs.*`).
5. **Linear shrink.** `Explosion.Impact.2.Flare3` goes 15→0 and 25→0 in 0.07 s. A flare collapsing to a point is the opposite of most sprites, so the eye catches it.
6. **Inverse size/squash.** `Slash.Hit.Beam Slash 1`: size 11.25→0.75 while squash 2→5.
7. **Opacity is mostly constant (80 of 151 two-key curves).** Fading is left to flipbook frames or a sub-0.1 s life. When opacity is animated it uses:
   - late fade (opaque until 50–80%, gone in the last 10–20%): Specs, EnergyVFX8
   - hold-cliff: Shockwave, `0 .128:0 .185:0.693`
   - fade-in/hold/out windows: Dash winds, `0:1 .076:0.069 .142:0 .301:0 .383:0.25`
   - **ultra-faint starts** (0.8–0.95 start, max 5–20% opacity): Start smoke, white smoke, LingerShock, brush winds at `0:1 .03:0.918 1:1`
8. **Squash as animation.** `Flare3` wobbles `0 → −0.443 → 0.738 → 1.623` (flatten then stretch) within 0.07 s. `smokeskib` 0→1.787 spreads smoke flat. `rizzsmoke` debris pulses 0→1.8 (0.245)→0.375.
9. **Rotation.** Random ±360 on nearly all round sprites. Slashes use **fixed rotations** (−60/−30/0/180) to tile the arc. RotSpeed is high only on thin rings (55–581 °/s) and low on smoke (±3–16).

Exemplary curves (exact):
- `VFX.Slash.Hit.Wind.Shockwave` transparency: `[[0,0,0],[0.128,0,0],[0.185,0.693,0.199],[0.648,0.926,0.074],[1,1,0]]`, with size `[[0,0.827,0.827],[0.167,6.615,3.894],[0.679,12.521,4.031],[1,14.647,4.252]]`.
- `VFX.Explosion.Starry.ParticleEmitter` size: `[[0,0,0],[0.098,13.275,2.813],[0.172,6.417,2.62],[0.318,2.11,1.625],[0.429,0.687,0.687],[1,0,0]]`.
- `VFX.Explosion.Impact.2.Flare3` squash: `[[0,0],[0.149,-0.443],[0.275,0.738],[1,1.623]]` on a linear size 15→0 over 0.07 s.
- `VFX.Dash.Wind.winds` (11820076505) transparency: `0:1 .076:0.069 .142:0 .301:0 .383:0.25 .447:0.488 .555:0.775 .668:0.887 1:1`.
- `VFX.Explosion.Misc.Misc.Specs.Images/171443688123846323` transparency: `0:0 .195:0.009 .324:0.022 .454:0.042 .583:0.076 .71:0.134 .83:0.242 .923:0.442 .972:0.713 1:1`, with size `0:0 .5:1.5 1:0`.
- `VFX.Explosion.Misc.Misc.main.S` size (S-curve lag): `0:0 .145:0.31 .283:1.54 .392:4.23 .454:7.98 .494:11.96 .55:15.78 .65:18.75 .783:20.35 1:21`.

---

## 5. Colour, value and light

- **LE distribution:** 0 ×92 (61%), 1 ×29 (19%), fractional 0.15–0.65 ×19, **negative ×11** (−1 ×8, −0.5 ×2, −0.3 ×1). Additive LE 1 is a minority. It is reserved for wind rings and gradients (at Br 0.1–0.3), the glint (`Untitled_Artwork_34`), one flare and white wisp smoke.
- **Brightness spread:** 0 ×17, 0.1–0.7 ×18, 1 ×41, 2–5 ×25, 7–15 ×41, 25–40 ×8. Br 0 is a real tool: 17 black layers. Br 25–40 only appears on 0.06–0.4 s energy (`Start.Misc.fading circle` 25, `Slash.Hit` slash lines 25, Dash wisps 25–40).
- **LightInfluence:** 0 on all energy. 0.55–1 on smoke and dust (29 emitters), so grey smoke takes scene light and colour.
- **Dark layers:**
  - Br 0 rings: `Slash.Impact.68`, `HitFX2` (×3)
  - black flare: `Slash.Impact.BeamDouble sided flare` (b)
  - black brush winds (`…winds` LE 0/Br 0)
  - black smoke `Smoke.bl` / `blackig` / `blacktoo`, colour #000000 `Smoke.soft`
  - black specs (`Specs…` b), black shard `Dash.Dash.DashDust.Shard` (#000000, LE 0.65)
  - dark grey winds #373737 / #4B4B4B
  - Br 0 black trail `Slash.Trails…Wind`
  - Highlight-filled #111111 meshes (section 6)
- **Negative LE** sits only on high-Br blue energy: Star15 / 133 (−1, Br 8), Dash wisps (−1, Br 25–40), SmokeGround2 (−1, Br 4.85), SmokeWind (−0.5, Br 4), flare (−0.5). It gives a dense, saturated, non-washing colour that stays blue against bright skies, where LE 1 would go white.
- **Hue distribution:**
  - The main energy ramp is #4769FF→#7E63FF (blue→violet) on almost every hit sprite.
  - The Explosion bloom reverses it (#7E63FF→#4769FF), so the explosion starts violet.
  - Hit slash lines use #6333FF→#2773FF. The Circle dissolve goes #3D94FF→#8921FF (wider swing). Dash wisps go #1E29FF→#441EB8→#6F91FF (3 keys).
  - Explosion.Impact.2 is more cyan (#3B8AE9→#5C33E9).
  - Smoke is grey only (#383838–#9D9D9D) and winds are white or grey. The hue lives only in energy, and white goes to wind and shock.
- **Colour-to-black fade on additive:** `…gradient` emitters go #FFFFFF→#000000 at LE 1, so they vanish by colour as well as transparency.
- **HDR on decals:** Decal Color3 (0.494, 0.392, **10.02**) and (1.418, 2.231, 7.843) are blue pushed ×8–10. Shockwave decals are 3.922 grey HDR. Meshes get their glow from HDR decals, not from Neon colour.
- **PointLight** `VFX.Explosion.PointLight` is #7E63FF, Range 25, Brightness 0 (animated at runtime).

---

## 6. Meshes and blending

Mesh models use the Start/End convention. Unless stated, the part's own Transparency is 1 (only the decal shows) or Neon at 0.85–0.99.

| Model | Mesh (look) | Start → End size/scale | Motion | Time (delay / dur) | Material / colour / decal |
|---|---|---|---|---|---|
| `Start.Mesh.Shockwave.RunGrad` (also `Slash.Meshig…`, `Explosion.Mesh…`) | 8501563708 hemisphere | scale (0.013,0.128,0.124) → (0.35,0.5,0.5); Explosion → (0.35,1,1) | ×5, random roll ±360 X, RotAroundOrigin | 0 / 1.0 | part invisible; decal 13348146849 soft ring, HDR 3.922, decal transp 0.9→1 |
| `Start.Mesh.SpinWind.Model` | 4681227436 wind swirl | 12.6×5.9×12.6 → 27.2×8.8×26.3 | ×2, random yaw, spread 8, RotSpeed 1→0.1, Speed 1→0.7 | 0 / 0.8 | Neon #F8F8F8, 0.99→1 |
| `Start.Mesh.Wind.WindFlipForward` | 109369882856381 bowl | scale (0.2,1.186,0.2) → (2,2,2) | ×5, yaw 0..−360 | 0 / 1.0 | decal flipbook (FlipbookTextures, change 1 s), HDR 2.5, 0.95→1 |
| `Slash.Meshig.SpinWind.Model` / `Projectile.Mesh.SpinWind.Model` | 4681227436 | 7×3×7 → 27.2×8.8×26.3 | same | 0 / 0.8 | Neon white, 0.95→1 |
| `Slash.Meshig.Impact.mmmm2` / `Projectile.Mesh.Impact.mmmm2` | 7423457269 flat cone | scale (3,3,3) → (0.5,15,0.5) | wide → needle | 0 / 0.1 | decal 8216160845 HDR (0.49,0.39,10.0), decal transp 0 constant |
| `Slash.Meshig.Impact.mmmm` / `Projectile.Mesh.Impact.mmmm` | 7423457269 | (0.5,35,0.5) → (2,4,2) Slash, (5,6,1) Projectile | needle → wide | **0.1** / 0.1 | same |
| `Slash.Meshig.Circle.mesh` / `Dash.Mesh.Circle.mesh` | 7472102456 thin ring | 3.46×1.49×3.86 → 24.5×1.3×25.9 | expand, moves 1.5 studs | 0 / 0.5 | Neon white 0.9→1 |
| `Projectile.Mesh.Flipbooks.1/2/3/7 (spec)` | 13567208057 disc with lip | constant scale (0.475,0.19,0.475) | static (7: ×2, random yaw) | 0 / 0.1 (1), 0.5 (2,3,7) | decal 8216160845 HDR blue; 2/3/7 run decal flipbooks, transp 0→1 |
| `Projectile.Mesh.ColorWind(2).Model` | 4681227436 | 7×1×7 → 27.2×3×26.3 | ×2, RotSpeed 1→0.1 | 0 / **0.2** | Neon **#712AFF / #3A54FF → #262A76** (colour darkens), 0.5→1 |
| `Explosion.Mesh.Windy.MeshPartMesh` | 4681227436 | 12×3×12 → 45×7.5×45 | ×2, spread 180, RotSpeed 1→0.1 | 0.1 / 0.4–0.8 | **Plastic** white 0.8→1 (lit, not glowing) |
| `Explosion.Mesh.Circle.Model` | 7472102456 | 1×4×1 → 35×3×35 | expand | 0 / **0.15** | Neon 0.85→1 |
| `Explosion.Mesh.Wind.Model` | 4681227436 | 8×4×8 → 40×10×40, yaw 0→165 | twist | 0 / 0.5 | Neon 0.85→1, single-sided |
| `Explosion.Mesh.Wind2.Model` | 7430299023 swirl ring | 5×7×5 → 42×5×42, yaw −120→−180 | twist (keyframed MeshEmitter CFrame, Quad) | 0 / 0.25 | Neon 0.9→1 |
| `Dash.Mesh.Wind.mmmm` | 8501563708 hemisphere | scale (0.59,0.117,0.117) → (0.578,0.35,0.35) | flattened dome pushes 5.5 studs behind | 0 / 0.4 | decal 9572542664 spiky burst HDR 2.176, 0.8→1 |
| `Dash.Mesh.Impcts.Line.Impact` ×2 | 452960473 spiky shard cluster | 8.8×5.2×26.7 → 0.001³; 8.8×11.7×41.1 → 0.001×0.001×10.9 | collapse to a point / line | 0 / 0.243; 0.1 / 0.125 | Neon **#111111 opaque** (Part transp 0→0) + Highlight Fill #2B7CFF, **FillTransparency −55**, outline white |
| `Dash.Mesh.Impcts.Wind.FastWind` / `FastWind2` | 77635809559893 spiky splash crown | 0.6×44×0.6 → 39.5×34×45; 0.009×26×0.009 → 23.9×39×27 | needle → burst | 0.1 / **0.035**; 0.05 / 0.05 | Neon #E0E0E0 0.95 constant |
| `Dash.Mesh.Impcts.Wind.Wind` | 5922911496 thin wind ring | 23×13.8×24.7 → 10.4×46.6×11.1, tilt 85°→9.6° | contracts and stands up | **0.2** / 0.771 | Neon 0.955, Cubic Out |
| `Dash.Mesh.Impcts.Bright.Bright / 2 / 3` | 18739246604 tapered cylinder | 15×9.5×15 → 0.012×22.8×0.012 (2: 19.4×24.4 → 0.01×29; 3: 7.1×20.6 → 0.48×16.4) | wide flash → vertical needle | 0, 0.05, 0 / 0.187 | decal 106666573243094 HDR (1.42,2.23,7.84) and (0.81,2.30,7.84), decal transp 0 |
| `Dash.Mesh.Impcts.Bright.Model` | 6985411103 spiky crown ring | 23.7×18.8×22.7 → 0.002×27.2×0.002 | collapse to needle | 0.1 / 0.125 | #111111 opaque + Highlight #002FFF −55 |
| `Dash.Mesh.Impcts.Main.Model` (4 layers) | 6985411103; 108844912031049 spiky bowl crown; 77635809559893 ×2 | 23.7×18.8 → needle (EmitDuration 0.2); 16.5³ → 0.012×32.5×0.012 (#5A86FF); 73.5×30×83.6 → 0.003×45×0.003; 0.002×27×0.002 → 31.4×22.2×35.8 (reverse) | collapse and one expand | 0, 0.12, 0, 0 / 0.125–0.155 | #111111 / #5A86FF opaque + Highlights #4164FF / #4213FF (−55), #2A6BD3 (−5, no outline) |

How particles sit against meshes:
- **Co-location and scale ratio.**
  - Start: ground particles (≤15.6 studs, `Circular Smack`) sit inside mesh winds of 27 studs and shockwave domes of 22. Particles fill the inner ~55%, meshes own the silhouette.
  - Explosion: particle rings reach 32–35 (`HitFX2` 32.5, `impactig.mi` 34.65, `Glow` 31.5) against mesh Circle 35, Wind 40, Wind2 42, Windy 45. The particles' edge sits at ~0.8× the mesh edge, so meshes always lead the outer read.
  - Slash: `Hit.Wind.gradient` 26.7 vs `Meshig.SpinWind` 27.2. The gradient glow sits under the mesh swirl and supplies its missing soft fill.
- **Timing offsets.**
  - Fast mesh flashes (0.035–0.25 s) land with or before the 0.05–0.1 s particle stars.
  - The Explosion's mesh Circle (0.15 s) and Wind2 (0.25 s) fire at 0. The particle bloom `Misc` fires at 0.1, so the mesh shock leads and the particle body follows.
  - In Slash and Projectile, `mmmm2` (wide→needle) fires at 0 and `mmmm` (needle→wide) at 0.1, the same 0.1 s offset as the slash sprites and beams.
- **Particles add texture on top of smooth meshes.** Domes and rings are untextured or carry a soft decal (13348146849). The spiky/torn detail comes from particles at Z 0.5–3 and the 4681227436 swirl. Mesh edges are hidden by 0.85–0.99 transparency and by particle rings at near-identical radius (Shockwave particle 14.6–22 vs dome 22).
- **Value relationships.**
  - Meshes are faint (Neon at 85–99% transparency) or HDR-decal bright. The only solid meshes in the effect are the #111111 dash flashes, made bright by negative-fill Highlights. Their silhouette is a hard dark-cored, bright-outlined stroke no particle can produce, which is why dash particles stay small (wisps ≤2 studs, speedlines 6).
  - `Explosion.Mesh.Windy` is Plastic (lit) while the other winds are Neon. One lit mesh ties the explosion to the scene's lighting, like the LI 0.75–1 smoke.
  - `Projectile.Mesh.ColorWind` darkens to #262A76 by its end (0.2 s), a mesh-side version of the colour-to-black particle fade.
- **ZOffset ordering** (particles only; meshes sort by depth):
  - Explosion: specs −2, smoke −1.7..−1.1, glow −1, `impactig` −1.2/−1, `main` 0, wind rings 0–1, Impact.2 flares up to 3.
  - Slash: smoke +2/+3 (dust thrown in front), crescents 0/0.5, `27` afterglow −0.1, beams −0.3..−0.007.

---

## 7. Rules

1. **Build a hit from 5–7 differently shaped impact sprites with staggered lifetimes (0.07 / 0.1 / 0.15–0.35 / 0.2–0.35 / 0.5–0.7 s), not one sprite scaled up.** (`VFX.Start.Misc.*`)
2. **Give impact flashes 0.05–0.1 s lives (3–6 rendered frames).** Pair a 2x2 flipbook with a 0.063 s life so each frame is seen once. (`Slash.Impact.ShardVariant1`, `Explosion.Impact.2.*`)
3. **Keep LE 0 for most energy (61% here) and get intensity from Br 5–15 plus saturated colour.** Reserve LE 1 for faint wind/gradient rings at Br 0.1–0.3 and one glint per burst. (`Slash.Impact.Untitled_Artwork_34`, `Slash.Hit.Wind.gradient`)
4. **Put a black twin (Br 0, LE 0) under every bright burst, 1.5–2.5× larger.** `HitFX2` grows 2.6→32.5 behind ~20-stud stars, and the `68` ring sits under the Slash stars. (`Slash.Hit.Impact.Images/HitFX2`, `Slash.Impact.68`)
5. **Use LE −1 with Br 8–40 for energy that must stay saturated blue on bright scenes.** Don't use it on soft glows. (`Slash.Impact.Star15`, `Dash.Dash.Images/Comp_1_00006`)
6. **Turn flat sprites into a 3D burst:** SpreadAngle [-360,360], speed 0.02–0.04, VelocityPerpendicular. Every copy lands on a random plane and never drifts. (`Slash.Hit.Impact.*`)
7. **Ground marks: VelocityPerpendicular, EmissionDirection Top, SpreadAngle 0, speed 0.001** on an attachment 3 studs down. (`Start.Misc.*`, attachment at y −5.9)
8. **Let flipbooks do the fade.** Flipbook sprites keep transparency `0:0 1:0` and the frames dissolve them (80 of 151 emitters have 2-key constant opacity). Add an animated fade only to non-flipbook glows. (`Slash.Slash.Slash.Texture`, `Explosion.Misc.Misc.main.E`)
9. **Size impacts with ramp-to-full by 0.5 then hold, and cut while opaque.** Use dense eased keys (9–20) with ±10–25% envelope instead of 2-key linear. (`Slash.Impact.*` size `0 .094 .14 .2 .254 .329 .39 .516 1`)
10. **Shock rings: hold 100% opacity for 13% of life, drop to 31% by 18.5%, then trail to 0.** Life 0.2–0.36, size 0.8→14.6 with front-loaded growth. (`Slash.Hit.Wind.Shockwave`)
11. **Build wind from rotating rings, not sprite streams.** Use thin arc textures at RotSpeed 55–580 °/s, brush swirls at 8% max opacity, and gradient rings at Br 0.1 fading white→black on LE 1. (`Dash.Wind.winds`, `Slash.Hit.Wind.gradient`)
12. **Animate squash against size:** shards 0.5→−0.75 while growing, slash lines squash 2→5 while shrinking 11.25→0.75, flares wobble 0/−0.44/0.74/1.62 in 0.07 s. (`…ShardVariant1`, `Slash.Hit.Beam Slash 1`, `Explosion.Impact.2.Flare3`)
13. **Shards: 2x2 flipbook, VelocityParallel, speed 155–201, life 0.063** (travel ≈ the flash radius of 10–13 studs), with a Br 1 copy at Z −0.5 behind the Br 5 copy. (`Slash.Hit.Impact.ShardVariant1` ×2)
14. **Draw a slash crescent with 6–8 flat flipbook layers at fixed rotations (−60/−30/0/180) and stepped sizes (9.24/10.56/11.6/12), life 0.2.** For the projectile, lock them to the part. (`Slash.Slash.Slash.*`, `Projectile.Slash.*` LockedToPart)
15. **Stack beams only as a value gradient:** same curve, widths 1.19/1.98/2.77/3.96 at Br 8/4/2/1, narrowest on top (Z −0.007 vs −0.009), plus one 19.8-wide 17% halo. Shape comes from a transparency window (`0:1 .125:1 .239:.612 .446:0 .71:.019 .822:1`) and Width1 = 0. (`Slash.Slash.Inner.Start.*`)
16. **For a 360° sweep, put trails on a spinning rig:** 4 arms, SpinRotation 180° in 1 s; bright trails at life 0.2 / Br 15; a black wind trail at life 0.4 / Br 0 as an after-image. (`Slash.Trails.SpinModel`)
17. **Smoke takes scene light (LI 0.75–1) and energy doesn't (LI 0).** Start smoke at 0.8 transparency, or emit 24 sprites at ≤9% opacity, so density comes from overlap. (`Start.Smoke.rizzsmoke`, `Explosion.Misc.Wind/Smoke.Smoke.bl`)
18. **Make smoke heavy with TimeScale 0.6–0.85 and Drag 4.5–10 against speeds of 25–63.** It bursts, stops dead, then lingers 1.4–2.2 s real time. (`Start.Smoke.*`, `DustRaycast.goatedngl`)
19. **Put dark smoke behind the bloom** (Z −1.7..−1.1 vs bloom 0), using Br 0 or #000000 copies of the same textures as the coloured smoke. (`Explosion.Misc.Wind/Smoke.Smoke.blackig / blacktoo / soft`)
20. **Specs: diamond size (0 → peak at 0.5 → 0), late-fade transparency (≤25% gone by 0.83), Drag 4 against 18–82 speed.** Emit 12 lit plus 12 black. (`Explosion.Misc.Misc.Specs.*`)
21. **Delay the particle body 0.1 s after the mesh and flash beat.** Explosion meshes and impacts fire at 0, Starry at 0.05, bloom, smoke and specs at 0.1. Slash: centre at 0, blade and target at 0.1. (`Explosion.Misc` EmitDelay 0.1, `Slash.Hit` EmitDelay 0.1)
22. **Keep particle rings at ~0.8× the mesh ring radius** (32–35 vs 35–45), so meshes own the silhouette and particles add texture inside it. (`Explosion.Misc.Misc.impactig.mi` 34.65 vs `Explosion.Mesh.Windy` 45)
23. **For dash flashes, use solid #111111 Neon meshes with a Highlight FillTransparency −55** collapsing to a needle in 0.125–0.243 s. Keep dash particles small (≤2-stud wisps with VelocityInheritance 1). (`Dash.Mesh.Impcts.*`, `Dash.Dash.Images/*`)
24. **Give each burst one long, faint tail:** a rotating broken ring, life 1.75–2.9 s, transparency starting at 0.8, LI 0.6. (`Dash.Wind.LingerShock`, `Explosion.Misc.Wind/Smoke.LingerShock`)
25. **Match flipbook frame count to lifetime.** Avoid 8x8 sheets on lives under 0.5 s (`main.Images/EnergyVFX8`: 64 frames in 0.37 s, about 22 drawn) and 4x4 on 0.07 s lives (`Start.Misc.impacto3`: 5 of 16 frames drawn). Aim for 15–45 effective fps.

### Where this effect does the opposite of the builder's habits

| Builder habit | This effect |
|---|---|
| Mostly static single-image sprites | 75 of 151 emitters are flipbooks (4x4 ×55, Custom ×11, 2x2 ×5, 8x8 ×4). The static ones are reserved for stars, glows and rings. |
| LE 1 everywhere | LE 1 on 19%. Negative LE on 11. Br 0 black layers on 17. |
| 2–3 key curves | Median 11–12 size keys. Envelopes on most. Squash on 32. Shaped transparency (hold-cliff, late fade, window). |
| Continuous sprite streams for lines | Lines are VelocityParallel bursts with squash (`Slash.Hit.Beam Slash 1`), curved beams with a transparency window, and trails on a spin rig. No continuous rate streams. |
| Stacking many beams for one shape | Beams are stacked only as a value gradient of one shape (4 widths × 4 brightnesses). The shape comes from CurveSize, Width1 0 and the transparency window. |
