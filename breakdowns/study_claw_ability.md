# claw_ability breakdown (study_3.json)

All paths below are relative to `Workspace.study.claw_ability`. "x4" after a path means the same emitter exists in that many sibling copies with identical properties. Curves are written `time:value~envelope`. Every emitter is `Enabled=false` and fires by EmitCount (Forge attribute `EmitCount`, `EmitDelay`, `EmitDuration`). There are no scripts in the dump, so beats are triggered by the game's runtime.

Totals: 217 ParticleEmitters (93 distinct property sets), 36 Beams, 6 Trails, 23 Forge mesh Models (Start/End pairs), 55 distinct particle textures. Palette: violet `#871EFF`-`#B031FF` with red `#FF0000` end-keys, plus near-black `#25073A`/`#000000` dark layers and one orange-red ground accent `#FF3511`/`#FF3815`.

---

## 1. Structure

### 1.1 Top level

| Part | World pivot (rel. root) | Rot | Role |
|---|---|---|---|
| `Jab` | (0, 11.5, 6.53) | 0 | Beat 1: a double claw stab forward (-Z), with impact flash, stab spikes, wind cone, ground swirl and dust |
| `Slash1` | (0, 11.5, 6.53) | 0 | Beat 2: a three-line claw rake. Three parallel slash rigs `Slash1.1/.2/.3` plus two ground scars `Slash1.Ground.1/.2` |
| `Slash2` | (0, 11.5, 6.53) | Z -80 | Beat 3: a single near-vertical slash `Slash2.1` plus one ground scar `Slash2.Ground.1` |
| `Trailig` | (1.5, 11, 6.53) | 0 | Three always-on Trails (claw finger trails), meant to be welded to the hand |

All three effect parts share one pivot. The beats are told apart by part rotation (`Slash2` Z -80), not by position.

### 1.2 Jab (beat 1) hierarchy

- `Jab.Impact` (att z -5.566): 5 flash emitters (core flash).
  - `Jab.Impact.Wind` (z +5 back toward the caster, so world z about -0.57 from pivot):
    - `Mesh1.we` (Model): dome SpecialMesh 8501563708 with a decal; it travels forward.
    - `Impact.Model` (Model): swirl-fan MeshPart 76812637992657 that collapses into a needle.
    - `Ring.RunMesh` (Model): ring MeshPart 7472102456 that travels forward and grows.
    - `beamwind.shinko windy` (8 radial wind-trail beams) and `beamwind.windy` (4 radial Beam100 beams): a 3D wind cone.
    - `Winds` (8 emitters): wind rings, shockwave and glint sprites.
    - `Misc.Dash` (Part at y 8.5, 3 studs below the pivot): 5 flame/speed emitters, `DashImpact` (3 speedline/shard emitters), `DashImpact.Winds` (13 copies of the Winds layer), `DashImpact.Attachment` (rot X 75; 11 smoke/rock emitters).
- `Jab.Lines` (att z -9.5, the stab tip): 8 line/spike emitters.
- `Jab.Meshes.Impact` (z -7.566, rot X 90): crown-burst meshes `2`, `2_Back`, `3_Back`, ring `Circle`. Also `Jab.Meshes.ImpactFlip` (decal flipbook on a cone) and `Jab.Meshes.Shockwave.1` / `1_wite` (black and white rings).
- `Jab.Ground` (y -3): `Ground.Meshes.Wind.windig` (tornado swirl mesh). `Ground.Smoke` is an empty attachment.
- `Jab.Stab1` / `Jab.Stab2` (x -2.168 / +1.832, z -5.5, roll +25 / -25 degrees, so the two claws form a V): each has a Part `..` (1.5x1.5x7) with 6 wisp emitters, `..imp` with 3 spike emitters, and 4 mesh models `Meshes.Impact`, `Impact2`, `Mesh`, `Mesh2`.

### 1.3 Slash rigs (beats 2 and 3)

Each `SlashN.M` attachment (rot Z 5, or -5 on `Slash2.1`) contains:
- `Misc` with 4 invisible Parts `..` (6x1x4) spread along the arc, at (3.38, 13.68, 3.33), (-0.51, 11.81, 0.95), (-4.52, 9.49, 3.45), (-4.90, 9.28, 8.43) for `Slash1.2.Misc`. Each Part emits 6 emitters along its Right axis (24 per rig, 96 in total).
- `Mesh` (rot Z +25, so 30 degrees total): crescent MeshPart 93275700630678.
- `Beam` (rot Z +25): two spin Models `Beam` and `Beam2`. Each has 3 beams between attachments at x -7 and x +7. `Beam.Part.Att` is yawed -45 degrees relative to `Beam2`.
- `Slash` (rot Z +25): 4 slash flipbook emitters plus `Slash.Wind` with 4 wind emitters.

The three rake lines are `Slash1.1` at (0.918, -0.98), `Slash1.2` at (0.168, 0.319) and `Slash1.3` at (-0.582, 1.618). That is a step of exactly (-0.75, +1.30) studs, a diagonal stagger of 1.5 studs between claw lines. All three fire at EmitDelay 0, so the rake lands as one frame.

Ground scars: `Slash1.Ground.1` (rot -89, 0, -35) at (-3, -2.792) and `Slash1.Ground.2` (rot -89, 0, 0) at (-5.722, -2.792) lie flat on the floor 2.8 studs below. `Slash2.Ground` (rot Z 80, at 3.448, 2.28) counter-rotates the parent's -80 back to level.

### 1.4 Delays and timeline (seconds after each beat fires)

Only three objects carry a non-zero delay: `Jab.Meshes.Impact.2.MeshPartMesh`, `Jab.Meshes.Impact.Circle.shockwave` and `Jab.Meshes.Shockwave.1_wite.shockwave` (EmitDelay 0.1 each). Everything else fires at t=0. The staging comes from lifetimes, not delays. The order between beats is set by the game and is inferred here from the names (Jab, then Slash1, then Slash2).

Beat 1, `Jab`:

| t (s) | What is visible | Source |
|---|---|---|
| 0.000-0.050 | 5 core flashes, 15-50 studs, collapsing to 0 (0.075 for `136`) | `Jab.Impact.*` life 0.05/0.075 |
| 0.000-0.044 | Stab spikes and lines: 2-3 rendered frames each | `Jab.Lines.stab5/7/8/9` life 0.033; `stab10` 0.044; `Jab.Stab*...imp.*` 0.044 |
| 0.000-0.050 | Crown mesh `3_Back` (21x9x21 to 3x24x3, purple to red) | `Jab.Meshes.Impact.3_Back.MeshPartMesh` EffectDuration 0.05 |
| 0.000-0.080/0.100 | Stab cone meshes: purple 0.1 s, black backing 0.08 s | `Jab.Stab*.Meshes.Impact.idk`, `Impact2.idk` |
| 0.000-0.100 | Crown `2_Back` (wide to tall spike); swirl fan collapses into a needle | `Jab.Meshes.Impact.2_Back`, `Jab.Impact.Wind.Impact.Model` |
| 0.000-0.100 | `stab impacts4/8`, `Images/image (2) (6)` keep emitting for EmitDuration 0.1 | `Jab.Lines.*` attr EmitDuration 0.1 |
| 0.000-0.200 | Black shockwave ring 4.5 to 22.5 studs | `Jab.Meshes.Shockwave.1.shockwave` |
| 0.100-0.150 | Crown `2` re-pops (3x36x3 to 15x15x15), EmitDuration 0.2 | `Jab.Meshes.Impact.2.MeshPartMesh` |
| 0.100-0.300 | White ring twin and front ring `Circle` (2 to 18 studs) | `Shockwave.1_wite`, `Impact.Circle.shockwave` |
| 0.000-0.400 | Wind dome and 8 wind-trail beams; spiral mesh | `Wind.Mesh1.we`, `beamwind.shinko windy`, `Jab.Stab*.Meshes.Mesh.mesh` |
| 0.000-0.600 | 4 big wind beams (Width1 up to 90 studs) | `beamwind.windy...Beam100` |
| 0.000-0.700 | Traveling ring 7 to 16 studs | `Jab.Impact.Wind.Ring.RunMesh` |
| 0.000-0.800 | Broken-ring swirl meshes x2 per claw | `Jab.Stab*.Meshes.Mesh2.mesh` (0.6-0.8) |
| 0.000-1.000 | Ground tornado swirl x2 | `Jab.Ground.Meshes.Wind.windig` (0.6-1.0) |
| 0.000-1.300 | Violet wisps drifting off the claws | `Jab.Stab*..*` life 0.4-1.3 |
| 0.000-1.9 | Wind rings, gradients, dust and smoke tail | `Jab.Impact.Wind.Winds.*` (to 1.92), `DashImpact.Attachment.*` (to 1.89) |

Beat 2 and 3 (`Slash1`, `Slash2`; identical per rig):

| t (s) | What is visible | Source |
|---|---|---|
| 0.000-0.200 | Beam arcs spin 360 degrees while Width1 tweens 31/46/51 to 0 | `SlashN.M.Beam.Beam(2).Part.Beams.*` EffectDuration 0.2; Model SpinDuration 0.3 |
| 0.000-0.200 | Orange ground glow streak plus black crack slit; `Finished fade` dandelion pop | `SlashN.Ground.K.Slash` x2, `Finished fade` life 0.2 |
| 0.000-0.300 | Slash crescent flipbooks (0.4 for the sparkle-edge variant); crescent mesh 10 to 18 studs, purple to near-black | `SlashN.M.Slash.*`, `SlashN.M.Mesh.MeshPartMesh` 0.3 |
| 0.000-0.500 | Violet splash bits `purp`, dark clumps `Dark1` (0.43 real s at TimeScale 0.7) | `SlashN.M.Misc...purp/Dark1` |
| 0.000-0.900 | Slash wind rings, ground kickup | `SlashN.M.Slash.Wind.*` 0.6-0.9; `Kickup.*` 0.3-0.9 |
| 0.000-1.500 | Specks `spec`/`2`, dark smoke `FLAME PARTICLE` (2.14 real s at TimeScale 0.7), floor crack | `Misc...spec` 0.4-1.5, `FLAME` 0.8-1.5, `Dark Ground Crack` 1.5 |

The general pattern: hard shapes live 0.03-0.3 s, wind/rings 0.4-1.0 s, and residue (wisps, smoke, specks, cracks) 0.8-2.1 s. Each layer roughly doubles to triples the lifetime of the one before it.

### 1.5 Scripts and attribute conventions

- No `source` fields: the effect is pure data for a Forge-style emitter runtime.
- Particle attrs `Size_Start/Size_End/Size_Envelope`, `Squash_End/Squash_Envelope`, `Transparency_Start` and `TimeScale_*` are curve-editor metadata. The baked NumberSequences are what renders. Some attrs are stale: `Slash1.Ground.1.Dark Ground Crack` has Size_Start 8 / Size_End 10 but a baked size of 0:2 1:2, and `Misc...Dark1` has Size_End 2 but a baked size of 1:1. Trust the property curves.
- Mesh Models: `EffectDuration` [min,max], `Part_Transparency_Start/End`, `Part_RotSpeed_Start/End` (decaying spin), `MinInitRot/MaxInitRot` (random initial rotation), `SpreadAngle`, `RotAroundOrigin`, `SyncPosition`. Start/End children hold the tween endpoints (Size, CFrame, Color).
- Beam spin Models (`SlashN.M.Beam.Beam`, `Beam2`): `SpinRotation` [0,360,0], `SpinDuration` 0.3, `SpinSpeed_Start` 0 to `SpinSpeed_End` 1 over `SpinSpeed_Duration` 0.1 (spin accelerates in during the first 0.1 s), `ResetOnFinish` true.
- Beam attrs: `Width0/1_Start/End`, `CurveSize*_Start/End`, `Transparency_Scale_Start/End`, `Speed_Texture_*`, `EffectDuration`.

---

## 2. Particle roles

Column key: Tex = texture id; FB = flipbook layout/mode, fps = frames per second actually played (OneShot: frames / real lifetime, where real lifetime = Lifetime / TimeScale); EC = EmitCount; Life in s; Size and Transp = all keys; LE/Br/LI; Spd/Drag/Spread/Dir/Shape; Orient; Sq = squash; Rot/RS = rotation/rotspeed; Z = ZOffset; Lock = LockedToPart.

### 2.1 Core flash (Jab.Impact, 5 emitters)

All five share: EC 2, life 0.05 (0.075 for `136`), Transparency 0:0 1:0 (fully opaque all life), LE -5, LI 0, Orient VelocityPerpendicular, Speed 0.001, Spread 360, Rot random +/-360, Z 0, Lock false, colour `#942AFF` (to `#FF0000` on `136` and `HIT EFFECTS 2`). The size curve is a baked 19-key exponential decay from Size_Start to 0.

| Path | Tex (looks like) | FB / fps | Br | Size curve |
|---|---|---|---|---|
| `Jab.Impact.Imag#######` | 10357935135 chunky radial burst, solid white petals, hard edges | none | 25 | 0:15 0.076:11.81 0.116:10.257 0.157:8.761 0.201:7.349 0.248:6.048 0.298:4.881 0.35:3.863 0.405:2.997 0.462:2.277 0.52:1.688 0.579:1.215 0.638:0.84 0.698:0.551 0.758:0.334 0.819:0.178 0.879:0.075 0.939:0.018 1:0 |
| `Jab.Impact.Images/133` | 16892305780 sharp spiky star burst | none | 25 | same shape, 20 to 0 |
| `Jab.Impact.14` | 12386396405 soft blurred radial burst | none | 25 | same shape, 20 to 0 |
| `Jab.Impact.136` | 12403112662 thin ring, bright right arc | none | 50 | 15 to 0, life 0.075 |
| `Jab.Impact.HIT EFFECTS 2` | 10198439352 4x4 sparkle-shard burst | Grid4x4 OneShot, 16 frames / 0.05 s = 320 fps (about 3 frames rendered at 60 Hz) | 25 | 50 to 0 |

Why it works:
- Five silhouettes (chunky, spiky, soft, ring, shards) stack at different sizes (15/20/20/15/50), so the flash has a hard core, a soft halo, a ring edge and scattered shards in a single frame.
- Life 0.05 s is 3 frames. The exponential collapse (size at 25% of life is already 40%) makes a "pop", not a fade. Transparency is never animated. The size collapse is the fade.
- LE -5 with Br 25-50 keeps the violet saturated instead of washing to white the way LE 1 would. This is the opposite of the beginner's additive LE 1.
- The random 360 rotation stops repeats from looking identical between hits.

### 2.2 Stab spikes and lines (Jab.Lines 8, Jab.Stab*..imp 3x2)

| Path | Tex (looks like) | FB / fps | EC / EmitDur | Life | Size | Transp | Sq | LE / Br | Spd / Drag / Spread / Shape | Orient / Rot | Z / Lock | Colour |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Jab.Lines.stab10` | 12921172449 soft vertical jagged spike | none | 1 / 0 | 0.044 | 0:5.444 0.069:2.112~2.112 0.566:1.219 1:0 | 0:0 1:0 | 0:0.088 0.224:8.038 1:0.452 | -10 / 30 | 130 / 0 / 0 / Box Vol Inward | VelParallel / 90 | 4 / true | #8725FF |
| `Jab.Lines.stab5`, `stab9` | 12921172449 | none | 1 / 0 | 0.033 | 0:7.231 0.137:2.6~2.519 0.589:2.607 1:0 | **0:-50 1:-50** | 0:0.872 0.318:4.416~1.722 1:1.674 | 0 / 30 | 130 / 0 / 0 / Box InAndOut | VelParallel / 90 | 4 / false | #8725FF |
| `Jab.Lines.stab7` | 12921172449 | none | 1 / 0 | 0.033 | same as stab5 | **-50 const** | same | 0 / 30 | Outward | VelParallel / 90 | 0 / false | #8725FF |
| `Jab.Lines.stab8` | 12921172449 | none | 1 / 0 | 0.033 | 0:12.35 0.122:5.444~5.444 0.589:2.607 1:0 | **-50 const** | 0:0.872 0.307:3 1:1.674 | 0.4 / 0 | InAndOut | VelParallel / 90 | 4 / false | #FFFFFF |
| `Jab.Lines.stab impacts4` | 18707464177 4x4 ring of spikes, only the first row has content | Grid4x4 OneShot, 160 fps | 1 / 0.1 (Rate 21) | 0.1 | 0:0 0.122:2.678 0.414:4.317 1:5.191 | 0:0 1:0 | 0 | -5 / 25 | +/-1000 / 1000 / 360 / Box Surface | VelPerp / random | 0 / true | #951CFF |
| `Jab.Lines.stab impacts8` | 10198439352 sparkle shards 4x4 | OneShot, 400 fps | 1 / 0.1 | 0.04 | 0:3 1:7.158 | 0:0 0.598:0 1:1 | 0 | -5 / 25 | same | VelPerp | 0 / false | #951CFF |
| `Jab.Lines.Images/image (2) (6)` | 100955378623032 4-point star glint | none | 1 / 0.1 | 0.04 | 0:3 1:7.158 | 0:0 0.598:0 1:1 | 0 | -5 / 25 | same | FacingCamera / 0 | 0 / false | #951CFF |
| `Jab.Stab1...imp.stab impacts5` (x2) | 17170917686 2x2 cel-shaded jagged burst | Grid2x2 OneShot, 91 fps (3 frames) | 2 | 0.044 | 0:0 0.102:2.575 0.346:4.973 1:5.772 | 0:0 1:0 | 0:0 1:1.656 | 0 / 25 | 5-500 / 100 / 0 / Box Surface | VelParallel / 90 | 0 / true | #9D26FF |
| `Jab.Stab1...imp.stab11` (x2) | 104431684789902 2x2 V-shaped spike fan with dark tips | Grid2x2 OneShot | 2 | 0.044 | 0:0 0.093:3.41 0.363:5.541 1:4.617 | 0:0 1:1 | 0:-0.311 1:3 | -5 / 25 | 5-500 / 100 | VelParallel / 90 | -0.1 / true | #9D26FF |
| `Jab.Stab1...imp.Images/Impact24 (1)` (x2) | 13273908539 cartoon star splat with round core | none | 2 | 0.044 | as stab impacts5 | 0:0 1:0 | 19-key ease 0 to 3 (env 1) | 0 / 25 | 5-500 / 100 | VelParallel / 90 | 0.1 / true | #9D26FF |

Why it works:
- Lines are single particles, not streams: EC 1, life 0.033-0.044 s (2-3 frames), Speed 130, VelocityParallel, so each spike is one stretched sprite that flies 4-6 studs and dies. This is the opposite of the beginner's continuous sprite stream.
- `stab10` squash goes 0.088, then 8.038 at 22% of life, then 0.452. The spike is stretched hard in the middle frame, then snaps back. Combined with size 5.4 to 2.1 in the first 7%, it reads as a lunge.
- Transparency -50 (`stab5/7/8/9`) multiplies texel alpha by 51 and clamps it. The soft, blurred spike texture 12921172449 becomes a hard-edged solid cutout. One soft texture gives both a soft variant (`stab10`, T 0) and crisp variants (T -50).
- `stab8` is the same spike in white at LE 0.4 / Br 0 behind the violet ones, a value-contrast copy 1.7x larger (12.35 vs 7.231 start).
- Speed +/-1000 with Drag 1000 (`stab impacts4/8`, `image (2) (6)`) gives a random offset of about 1 stud at birth and then a frozen particle. That is cheap spatial jitter on a Box Surface.
- Speed 5-500 with Drag 100 (`..imp.*`) shoots the spike splats 0.05-5 studs down the stab axis, so the 2 copies separate along the line.
- `stab impacts4` has 16 frames but only 4 drawn; at 160 fps the content plays in 0.025 s and the rest of its 0.1 s life is blank. It works as a 1-2 frame ring pop.

### 2.3 Stab wisps / energy residue (Jab.Stab1.. and Jab.Stab2.., 6 emitters each)

Shared: EC 6, Rate 15, transparency 20-key "pop-in then long ease-out" `0:1 0.081:0.6 0.122:0.014 0.184:0.027 0.244:0.047 0.304:0.073 0.364:0.109 0.421:0.158 0.475:0.224 0.523:0.31 0.562:0.416 0.594:0.535 0.623:0.657 0.658:0.771 0.704:0.863 0.758:0.925 0.817:0.964 0.878:0.986 0.939:0.997 1:1`, Br 15, LI 0, Orient VelocityParallel, Drag 5, Spread 5, Dir Front, Box Volume over the 1.5x1.5x7 claw part, Rot +/-360, Z -0.2 (-0.5 for the LE -5 copy), Lock false.

| Path | Tex | FB / fps | Life | Size (const, env) | LE | Speed | RS | Colour |
|---|---|---|---|---|---|---|---|---|
| `Jab.Stab*..Images/chat_5 (1)` | 94641713343555 sparse sparkle specks | none | 0.7-1.2 | 3~2 | 0 | -5..50 | +/-10 | #871EFF |
| `Jab.Stab*..Images/Comp_1_00000 (3)` (a) | 84817802147948 faint wispy haze | none | 0.4-0.8 | 3~2 | 0 | -5..50 | +/-10 | #871EFF |
| `Jab.Stab*..Images/Comp_1_00000 (3)` (b) | 84817802147948 | none | 0.7-1.2 | 3.6~2.4 | **-5** | -6..60 | +/-10 | #871EFF |
| `Jab.Stab*..Images/3222` | 16708557658 4x4 dark-outlined shaded blobs breaking into shards | Grid4x4 OneShot, 23-40 fps | 0.4-0.7 | 2.1~1.4 | 0 | -3.5..35 | +/-10 | #871EFF |
| `Jab.Stab*..2` | 12386363554 scattered dust specks | none | 0.6-1.3 | 2.1~1.4 | 0 | -3.5..35 | +/-10 | #871EFF to #FF0000 |
| `Jab.Stab*..Images/276_20250414135829` | 94547935404271 tiny sparse dots | none | 0.6-1.3 | 2.1~1.4 | 0 | -8..35 | +/-50 | #871EFF to #FF0000 |

Why it works:
- Negative minimum speed (-3.5 to -8) with a positive max sends some particles backward along the claw while most go forward, so the residue fills the whole 7-stud claw volume instead of streaming one way.
- The size is constant (2 keys) but has a size envelope (~2/3 of the value), so variation comes from per-particle randomness and the texture, not from a curve.
- The transparency curve pops to 0.014 in 12% of life (about 0.1 s), then holds near opaque until 40% before the long ease-out. It reads as a deliberate "appear, then hang, then dissolve".
- The violet-to-red colour shift across life (`2`, `276_...`) gives cooling embers without a second emitter.

### 2.4 Slash crescents (SlashN.M.Slash, 3 emitters per rig, 4 rigs)

Shared: EC 1, Speed 0.001, Orient VelocityPerpendicular with EmissionDirection Bottom (Slash1) / Top (Slash2), so the sprite lies in the rig plane and Slash2 is mirrored. Rot fixed -40, RS 0, Transparency 0:0 1:0, LI 0, Lock false, constant size.

| Path | Tex (looks like) | FB / fps | Life | Size | LE / Br | Z | Colour |
|---|---|---|---|---|---|---|---|
| `SlashN.M.Slash.ParticleEmitter` | 13496952886 4x4 solid crescent that thins and wipes out (~11 live frames) | Grid4x4 OneShot, 53 fps | 0.3 | 10 const | 0 / 15 | 0 | #9E3DFF to #FF0101 |
| `SlashN.M.Slash.Images/117233312299691` | 84309225447430 4x4 dotted, sparkling crescent rim that dissolves | Grid4x4 OneShot, 40 fps | 0.4 | 9 const | **-10 / 50** | 0.2 | #9E3DFF to #FF0101 |
| `SlashN.M.Slash.Images/Slash 7` | 98680174673703 4x4 crescent that grows in from a sliver (frames 1-3), peaks at 5-7, decays | Grid4x4 OneShot, 53 fps | 0.3 | 9 const | 0 / 15 | 0.1 | #9E3DFF |

Why it works:
- The slash is animated by its frames, not by size or transparency curves: three 16-frame OneShot flipbooks at 40-53 fps with constant size 9-10. The sweep, thinning and break-up are drawn into the texture. This is the opposite of the beginner's static sprite plus 2-3 key curves.
- Three complementary flipbooks: a solid body (`ParticleEmitter`), a grow-in leading sweep (`Slash 7`) and a sparkle rim that outlives the body by 0.1 s (`117233...`, life 0.4 vs 0.3). The rim is the only layer at LE -10 / Br 50, so it reads as the hottest edge.
- Lying flat in the rig plane (VelocityPerpendicular + Speed 0.001 + fixed Rot -40) keeps the arc locked to the claw direction from any camera angle. It matches the crescent mesh and beams, which share the same 30-degree plane (`SlashN.M.Mesh`, `.Beam`, `.Slash` all at rot Z 25 under a Z 5 parent).
- The colour key to `#FF0101` at the end of life gives a violet-to-red "cooling" on the tail frames.

### 2.5 Slash wind (SlashN.M.Slash.Wind 4 + SlashN.M.Slash.Images/winddd_00015 1, per rig)

| Path | Tex | Life | Size | Transp | LE / Br | RS | Z | Colour |
|---|---|---|---|---|---|---|---|---|
| `.Slash.Wind.Images/FinalWindTest` | 14850595833 thin brush wind ring arcs | 0.6-0.9 | 20-key ease-out 2 to 8, env 5 (0:2~5 0.129:4.85~5 0.33:6.767~5 0.63:7.741~5 1:8~5) | 14-key 0.8 to 1 (0:0.8 0.154:0.839 0.327:0.913 0.588:0.975 1:1) | 0 / 1 | +/-100 | 0 | #FFFFFF |
| `.Slash.Wind.Images/GroundWind` | 13131393513 thin arc ring, gaps | same | same | same | 0 / 1 | +/-100 | 0 | #FFFFFF |
| `.Slash.Wind.Images/winddd_00015` (a) | 14525931482 faint broken arc fragments | same | same | same | 0 / 1 | +/-100 | 0 | #FFFFFF |
| `.Slash.Wind.Images/winddd_00015` (b) | 14525931482 | same | same | same | 0 / 1 | +/-100 | 0 | **#000000** |
| `.Slash.Images/winddd_00015` | 14525931482 | 0.2-0.4 | 20-key ease-out 5 to 10, env 2 | hold 0 to 25%, then ease to 1 (0:0 0.252:0 0.44:0.025 0.625:0.103 0.792:0.293 0.874:0.507 0.967:0.879 1:1) | 0 / 2 | -50 fixed | -0.5 | #AA33FF to #FF0004 |

All EC 2, VelocityPerpendicular (in the slash plane), Speed 0.001, Rot +/-360.

Why it works: the wind starts at 80% transparency and only fades from there (max opacity 0.2), so it is a faint shape rather than glow. One white and one black copy of the same texture (`winddd_00015` a/b) give a light and a dark arc of air at equal strength. The coloured inner copy is opaque for the first 25% and expands to 10 studs, slightly larger than the 9-10 stud crescent, so it frames the slash, sitting behind it at Z -0.5.

### 2.6 Slash sparks, splash and dark layers (SlashN.M.Misc.., 6 emitters per Part, 4 Parts per rig, 16 Parts total)

Shared: EmissionDirection Right (along each Misc Part's long 6-stud axis), Box Volume, Orient VelocityParallel, LI 0.

| Path | Tex (looks like) | FB / fps | EC | Life (real) | Size | Transp | Sq | LE / Br | Spd / Drag / Spread | Rot / RS | Z / Lock | Colour |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `..Images/3222` | 16708557658 4x4 dark-outlined shaded blobs | Grid4x4 OneShot, 23-53 fps | 5 | 0.3-0.7 | 19-key ease 1.25 to 0.75~0.5 | 0:0 0.061:0 0.123:0.006 0.245:0.042 0.36:0.133 0.453:0.312 0.517:0.55 0.591:0.769 0.697:0.908 0.816:0.973 1:1 | 0 | 0 / 15 | -5..25 / 5 / 5 | 90 / 0 | 0 / false | #9411FF |
| `..Dark1` | 11858203067 4x4 clumpy burst fading to crumbs | Grid4x4 OneShot, 37 fps | 5 | 0.3 (0.43 at TS 0.7) | 1 const | 0 const | 18-key ease 0 to 1~0.5 | 0 / **1** | -10..35 / 2 / 10 | -90 / 0 | **-2** / true | #A81DFF |
| `..purp` | 16845151306 4x4 small liquid splash wisps curling | Grid4x4 OneShot, 32-53 fps | 15 | 0.3-0.5 | 1.2~0.2 const | 0 const | 0.5 const | 0 / 10 | -10..30 / 5 / 20 | -90 / 0 | 1 / true | #9721FF to #FF0000 |
| `..spec` | 77024587778878 soft round glow blob | none | 15 | 0.4-1.5 | 12-key ease 0.15 to 0 (env shrinks with value) | 0 const | 0 | 0 / 15 | -10..20 / 5 / 30 | 0 / +/-50 | 1.5 / true | #9721FF to #FF0000 |
| `..2` | 12386363554 scattered dust specks | none | 15 | 0.4-1.0 | 1 const | 18-key ease-in 0 to 1 | 0 | 0 / 15 | -10..20 / 5 / 30 | 0 / +/-50 | 1.5 / true | #9721FF to #FF0000 |
| `..FLAME PARTICLE` | 14641036736 4x4 flame puff breaking up | Grid4x4 OneShot, 7.5-14 fps | 5 | 0.8-1.5 (1.14-2.14) | 2~1.5 const | 17-key 0.6 to 1 | 0 | 0 / 1 | -5..35 / 7 / 10 | -90 / 0 | **-2.2** / true | **#25073A** |

Why it works:
- Value separation by Brightness, not LightEmission. Everything is LE 0. The front sparks run Br 10-15, and the dark backing layers (`Dark1` Br 1 with a pale violet colour, `FLAME` Br 1 with near-black violet `#25073A` at 0.6-1 transparency) sit 2.0-2.2 studs behind via ZOffset. Bright violet ends up framed by a dark smoky silhouette.
- TimeScale 0.7 on the two dark layers stretches their flipbooks to 37 and 7.5-14 fps. The background moves visibly slower than the 32-53 fps foreground.
- 16 Misc Parts times 6 emitters scatter the debris over the whole arc. The 4 Parts are placed along the crescent (see 1.3), so sparks trace the arc shape instead of bursting from one point.
- Squash 0.5 const on `purp` and the eased squash 0 to 1 on `Dark1` stretch the splash along velocity as it flies.

### 2.7 Ground scars (SlashN.Ground.K, 4 emitters each, 3 sites)

| Path | Tex (looks like) | FB / fps | Life | Size | Transp | Sq | LE / Br | Z | Colour |
|---|---|---|---|---|---|---|---|---|---|
| `.Dark Ground Crack` | 13784241004 4x4 black spiky crack splat with white core, fading | Custom OneShot (about 14 frames / 1.5 s, roughly 9 fps) | 1.5 | 2 const | 0:0 1:1 | **6 const** | 0 / 1 | 0.01 | #000000 |
| `.Finished fade` | 13781849388 4x4 dandelion spiky disc burst | Custom **Loop @16 fps** (3.2 frames in 0.2 s) | 0.2 | 0:0 0.09:1.781~0.06 0.255:3.75~0.117 1:4.5 | 0:0 0.193:0 0.224:0.369 0.274:0.663 0.354:0.894 1:1 | 0:1 0.045:2.025 0.12:2.587 1:3 | 0 / 50 | 0.4 | #FF3511, then #000000 at 0.435, black to 1 |
| `.Slash` (a) | 82576941307593 dark jagged slit with grey rim | none | 0.2 | 7 const | 0:0 1:1 | -0.65 | 0.6 / 5 | 2 | #000000 |
| `.Slash` (b) | 17511015942 soft vertical streak on an **opaque black background** | none | 0.2 | 4 const | 0:0 1:1 | 1 | **10 / 10** | 3 | #FF3815 |

All VelocityPerpendicular with Speed 0.001, so they lie flat on the ground plane, EC 1, Lock false.

Why it works:
- Squash 6 on a 2-stud crack turns a round splat flipbook into a long thin floor gash without a new texture.
- The orange-to-black colour key at 43.5% of the 0.2 s life on `Finished fade` (Br 50) gives one hot orange frame, then a black scorch silhouette. Its transparency holds at 0 until 19% and then drops fast, so the flash lasts about 2 frames.
- `17511015942` has no alpha (black background). LE 10 makes the black fully additive, so only the orange streak shows. That is the one place in this effect where heavy additive blending is used, and it is used because the texture needs it.
- Z order on the floor: crack 0.01 < dandelion 0.4 < dark slit 2 < orange glow 3, so the hot line always draws over the dark slit that frames it.

### 2.8 Ground kickup (SlashN.Ground.K.Kickup, 2 emitters, 3 sites)

| Path | Tex | FB / fps | EC | Life | Size | Transp | Sq | LE / Br | Spd / Acc / Spread | Orient | Colour |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `.Kickup.2` | 12386363554 specks | none | 2 | 0.3-0.6 | 2~0.5 const | 19-key ease-in 0 to 1 | 18-key 0 to 1~0.5 | 0 / 15 | -25..0 / (0,-20,0) / 15x5 | VelParallel | #FF6F0F |
| `.Kickup.FLAME PARTICLE` | 14641036736 flame puff 4x4 | OneShot, 18-27 fps | 4 | 0.6-0.9 | 3~1 const | 0.9 to 1 (14 keys) | 0 | 0 / 1 | -35..2 / (0,-20,0) / 15x5 | FacingCamera | **#000000** |

Why it works: negative speed (-25..0 / -35..2) with gravity -20 throws the orange chips and black puffs back out of the ground cut. The black puff caps at 10% opacity, a faint soot cloud that never covers the orange.

### 2.9 Wind rings, shockwave and gradients (Jab.Impact.Wind.Winds 8; the DashImpact.Winds copy 13)

Shared: Speed -5..20, Spread 10, Dir Back, Box Volume, Orient VelocityPerpendicular (except one FacingCamera gradient), Rot +/-360, Lock false.

| Path | Tex (looks like) | FB / fps | EC | Life (real) | Size | Transp | LE / Br / LI | RS | Z | Colour |
|---|---|---|---|---|---|---|---|---|---|---|
| `Winds.Shockwave` | 17613747219 soft smoky ring | none | 2 | 0.201-0.356 | 0:0.827~0.827 0.167:6.615~3.894 0.679:12.521~4.031 1:14.647~4.252 | 0:0 0.128:0 0.185:0.693~0.199 0.648:0.926~0.074 1:1 | 1 / 0.3 / 0 | 0 | 1 | #FFF |
| `Winds.gradient` (a) | 15855894460 four angular blurred glints | none | 1 | 0.945-1.512 (/0.9) | 12-key ease-out 2.0 to 26.7 | 0:0.4 0.1:0.698 0.2:0.852 0.3:0.927 0.5:0.983 1:1 | 1 / 0.1 / 0 | +/-15.9 | 0 | #FFF to #000 |
| `Winds.gradient` (b) | 102929865519087 soft ring with radial fibres | none | 1 | same | same | same | 1 / 0.1 / 0 | +/-15.9 | 0 | #FFF to #000 |
| `Winds.gradient` (c) | 114199959187614 faint hazy ring | none | 1 | 1.068-1.708 | ease-out 1.37 to 18.3 | 0:0.1 0.1:0.549 0.2:0.78 0.3:0.892 1:1 | 0.5 / **0** / 0 | +/-42.6 | 0 | #FFF (FacingCamera) |
| `Winds.winds` (a) | 109440284900004 4x4 wind swirl brush rings | Grid4x4 OneShot, 8-32 fps | 1 | 0.505-1.92 | 11-key ease-out 0 to 12.76~3.48 | **0:1 0.03:0.918 1:1** | **0 / 0** / 0 | 0 | 0 | #848484 |
| `Winds.winds` (b) | 109440284900004 | same | 1 | same | same | same | 1 / 1 / 0 | 0 | 0 | #848484 |
| `Winds.winds` (c) | 88867995909352 4x4 smoke-ring puff (top row) | OneShot, 42 fps | 2 | 0.377 | 11-key 0 to 16.47~2.35 | 0:0.806~0.081 1:1 | 0 / 1 / **1** | 0 | 1 | #FFF |
| `Winds.winds` (d) | 10859315454 thin twin-arc wind ring | none | 2 | 0.505-1.516 (/0.6) | 11-key 0 to 10.94~4.69 | 0:1 0.069:0 0.248:0.425 0.565:0.819 1:1 | 1 / 1 / 0.55 | **-284 fixed** | 0 | **#373737** |

DashImpact.Winds adds 5 variants not in Winds: `LingerShock` (127240797498085 broken ring arcs, LE 0.2, Br 2, LI 0.6, life 0.749-1.915, 0.084 to 12.645, T 0.8 to 1, RS +/-85.8), `winds` 17409991165 (twin thin arcs, LE 1 Br 2, T 0:0 0.273:0 0.399:0.55 0.604:0.856 1:1, RS +/-581), a `10859315454` copy at `#4B4B4B` Br 0.895 RS +/-317, `10149702982` (smoky ring wisps, Rot 45 fixed, T 0:0 0.043:0.356 0.114:0.625 0.241:0.819 0.395:0.9 1:1, RS +/-55) and `11820076505` (soft radial-fibre ring, T 0:1 0.076:0.069 0.142:0 0.301:0 0.383:0.25 0.447:0.488 0.555:0.775 0.668:0.887 1:1).

Flag: every Lifetime in `Jab.Impact.Wind.Misc.Dash.DashImpact.Winds` equals the `Winds` value minus 1.0 s. For example, `Shockwave` [-0.799,-0.644] vs [0.201,0.356] and `gradient` [-0.055,0.512] vs [0.945,1.512]. Fully negative ranges never render (Shockwave, `17409991165`, `10149702982`, `88867995909352` at -0.623). Mixed ranges cull a random share at birth. This layer is either deliberately muted or a broken copy. Do not copy it as-is.

Why it works:
- Rings are slow, faint and rotating: transparency starts at 0.4-0.92 or pops in from 1. Sizes ease out to 7-27 studs over 0.4-1.9 s. RotSpeed 16 to 580 deg/s makes the arcs visibly turn.
- `Winds.winds` a/b is the same flipbook at the same opacity (max 8%) once at LE 0 / Br 0 (a black swirl) and once at LE 1 / Br 1 (a grey additive swirl). It is a dark and light pair of the same air shape.
- The gradient colour goes white to black on LE 1 layers, so the additive contribution reaches zero before the transparency does. That is a second, softer fade.
- `winds (d)` uses dark grey `#373737` with LE 1 and LightInfluence 0.55: a dim, partly lit ring that spins one way at a fixed -284 deg/s (TimeScale 0.6).
- `Shockwave` stays fully opaque for 13% of life, then drops to 0.69 at 18.5% and lingers. That is a hard ring frame, then a ghost.

### 2.10 Dash flames and speedlines (Jab.Impact.Wind.Misc.Dash 5, DashImpact 3)

| Path | Tex (looks like) | FB / fps | EC | Life | Size | Transp | Sq | LE / Br | Spd / Drag / Spread / Shape | Orient / Rot / RS | Z | Colour |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Misc.Dash.Fir` (a) | 99467489605633 flame-tongue rows, custom sheet | Custom OneShot | 2 | 0.2-0.4 | 0:0 0.1:2~1 0.418:0.875~0.875 1:0 | 0 const | 0:0 1:3 | -1 / 40 | 30-100 / 7 / 0x20 / Disc partial 0.5 | VelParallel / -90 / 3 | 1 | #1E29FF to #FF0000 |
| `Misc.Dash.Fir` (b) | 125933365360022 white flame spikes 8-frame | Custom OneShot | 2 | 0.2-0.4 | same | 0 | 0:0 1:1.988 | -1 / 40 | same | VelParallel / -90 / 3 | 1 | same |
| `Misc.Dash.Fir` (c) | 90450352696620 flame licks | Custom OneShot | 2 | 0.2-0.4 | 0:0 0.1:2~1 1:0 | 0 | 0:0 1:2.212 | -1 / 25 | same | VelParallel / 90 / 3 | 1 | same |
| `Misc.Dash.Images/chat_5 (1)` | 94641713343555 specks | none | 2 | 0.2-0.4 | as (c) | 0 | 0 | 0 / 40 | same | VelParallel / random | 1 | same |
| `Misc.Dash.Images/3222` | 16708557658 shaded blobs | 4x4 OneShot, 40-80 fps | 2 | 0.2-0.4 | as (a) | 0 | 0 | -1 / 40 | same | VelParallel / random / 3 | 1 | same |
| `DashImpact.MainSpeedline` | 92756777074741 contrast speed-line burst | none | 1 | 0.06 | 6.095 to 0 (12-key ease) | 0 | 0:-0.488 1:3 | 0 / 15 | 0 | VelParallel / 90 | -1 | #6C0AFF |
| `DashImpact.SpeedlineContrast` | 92756777074741 | none | 1 | 0.07 | 6.095 to 0 | 0 | 0:-0.488 1:3 | -5 / 25 | 0 | VelParallel / 90 | -1 | #FF2377 |
| `DashImpact.Shard` | 18236638593 blurred bold spike waveform | none | 1 | 0.06 | 0:0 0.203:3.61 1:0 | 0 | 0:-0.488 1:3 | 0.65 / 15 | 0.001 / 15.8 | VelParallel / -90 | -1 | **#000000** |

Why it works: the flames start blue `#1E29FF` and end red, with a size pop to 2 at 10% and a squash from 0 to 2-3 as drag 7 slows them. They read as stretched licks thrown back along a disc (Dir Back). The speedline pair is the same texture twice, violet LE 0 and pink LE -5, with a black `Shard` underneath: three 0.06-0.07 s value layers (black, violet, pink) of one shape. Note that `Jab.Impact.Wind.Misc.Dash` sits 3 studs below the main impact (y 8.5), so this cluster reads as the ground-level dash burst.

### 2.11 Smoke and debris (Jab.Impact.Wind.Misc.Dash.DashImpact.Attachment, 11 emitters, att rot X 75)

| Path | Tex (looks like) | FB / fps | Life (real) | Size | Transp | LE / Br / LI | Spd / Drag / Spread | Orient / RS | Z / Lock | Colour |
|---|---|---|---|---|---|---|---|---|---|---|
| `Rocks` (a) | 81575182597575 2x2 grey cartoon rocks | Grid2x2 **PingPong @1-3, StartRandom** (one random rock per particle) | 0.3 | 10-key 0.932 to 0~0.112 | 0 | -0.2 / 3 / 0 | 121.5 / 1.9 / 40 | FacingCamera | 2 / false | #707070 |
| `Rocks` (b) | 81575182597575 | Grid2x2 OneShot, StartRandom, 13 fps | 0.3 | 0:0 0.016:0.116~0.193 1:0 | 0 | 0 / 5 / 0.5 | same | FacingCamera / Rot +/-180 | 0.3 | #64766B |
| `Smoke` | 109916114854926 sparse smoke specks | none | 0.789-1.894 | 11-key ease-in 0 to 7.62 | 0:1 0.044:0 0.508:0.229 0.746:0.876 1:1 | 0.3 / 0 / **1** | 9.6-36.4 / 3.8 / 40 | FacingCameraWorldUp / +/-3.2 | 0 | #9D9D9D to #646464 |
| `Smoke` | 125085407527682 4x4 detailed smoke puffs | Grid4x4 OneShot, 11-19 fps | 0.6-1 (0.86-1.43) | 11-key 0 to 6.03~0.402 | 0:0.492 0.2:0.693~0.087 0.5:0.892~0.077 0.775:0.968~0.032 1:1 | -0.3 / 0 / 1 | 14.6-65.9 / 4.2 / 20 | FacingCamera | 1.25 | same |
| `SmokeGround` | 99243995635638 big fluffy smoke | none | 0.4 | 12-key ease-out 0 to 4.4 | 0:1 0.188:0.587 0.602:0.852 1:1 | 0 / 1 / 1 | 1.5-80.5 / 2.4 / 30 | FacingCamera | 0 / true | same |
| `SmokeGround2` | 129439214802271 4x4 cartoon cloud puffs | OneShot, 32 fps | 0.5 | same | 0:1 0.23:0.522 0.602:0.852 1:1 | -1 / 4.85 / 0 | 7.3-58.6 / 3.2 / 25 | FacingCamera / +/-10 | 0 / true | same |
| `SmokeWind` | 118726955290846 diagonal smoke streak | none | 0.4 | 11-key 0 to 13.54 | 0:1 0.059:0.841 1:1 | -0.5 / 4 / 0 | 22-73 / 2.5 / 40 | VelParallel / Rot 0 | 0 | same |
| `goatedngl` (a) | 104565188420017 fluffy swirl puff | none | 0.474-1.579 (/0.7) | 11-key 0 to 4.19~1.05 | 0:1 0.065:0.57 0.114:0.457 1:1 | 0 / 2 / 1 | 22-73 / 5 / 0x40 | FacingCameraWorldUp / +/-7 | 0 | same; Sq 0 to 0.487 |
| `goatedngl` (b) | 104565188420017 | none | 0.631-1.105 (/0.6) | 0 to 4.92~0.98 | 0:1 0.129:0.731~0.037 1:1 | 0 / 2 / 1 | 15.5-39.8 / 2.2 / 40 | FacingCamera / +/-15.8 | 0 | same |
| `smoke1` | 92256100738715 soft smoke | none | 0.604-0.906 | 12-key 0 to 5.615~0.8 | 0:0 0.099:0.068 0.2:0.227 0.3:0.482 0.4:0.642 0.5:0.768 0.6:0.861 0.8:0.969 1:1 | 0.15 / 1 / 0.75 | **51-154 / 8.2** / 0x40 | FacingCamera | **-2** | same |
| `Smoke` | 116535655897049 dense grey smoke | none | 0.4-0.7 | 11-key 0 to 4.25~1.7 | 0:0 0.1:0.549~0.087 0.48:0.831~0.077 0.774:0.913~0.069 1:1 | 0.4 / 1 / 0 | 22-44 / 0 / 40 | FacingCamera / Rot +/-15 | -0.5 | same |

Why it works:
- One grey ramp (`#9D9D9D` to `#646464`) across 9 smoke layers. Variety comes from 9 different textures, LE from -1 to 0.4, LI 0 to 1, speeds of 1.5-154 studs/s and drags of 0-8.2, not from colour.
- Smoke is mostly lit (LI 0.75-1) so it sits in the scene. The one unlit violet-free layer `SmokeGround2` uses LE -1 / Br 4.85 for a bright, solid cartoon cloud.
- High speed with high drag (`smoke1` 51-154 at drag 8.2) is a fast burst that parks. Most smoke sizes ease out (fast early growth), and the opacity peak is in the first 4-20% of life.
- Rocks use a 2x2 sheet as a random-variant atlas (PingPong at 1-3 fps with StartRandom, over a 0.3 s life, so it effectively holds one random frame), with a dark Br 3 / LE -0.2 grey and Z 2 so the chips sit in front of the smoke.

### 2.12 Beams and trails (supporting the particles)

| Path | Tex | Count | Width0/Width1 (tween) | Curve | Transparency | LE / Br | Z | Duration |
|---|---|---|---|---|---|---|---|---|
| `SlashN.M.Beam.Beam(2).Part.Beams.Beam Slash 1` | 132896267631926 cel ink slash: white core, dark jagged rim | 8 | 1 / 9; attrs W0 1 to 0, W1 31 to 0 | +8 / -8 | 0 const | 0 / 15 | 1.2 | 0.2 |
| `...Beam Slash 2` | 12991508490 ink slash with black outer rim and grey mid | 8 | 2 / 24; W1 46 to 0 | +8 / -8 | 0 const | 0 / 15 | 1.0 | 0.2 |
| `...Beam Slash 3` | 12991508490 | 8 | 5 / 29; W1 51 to 0 | +8 / -8 | 0 to 1 along length | 0 / **0.5** | 0.8 | 0.2 |
| `Jab.Impact.Wind.beamwind.shinko windy.Beams.Beam1.Images/wind-trail` | 12823611043 wispy vertical wind strands | 8, radial at 45-degree steps, radius 4.6 | 8.27 / 55.14 (attrs 8 / 30) | +5.5 / -5.5 | 0:1 0.405:0.418 0.563:0.845 0.647:0.948 0.879:0.974 1:1 | 1 / **0.1** | 0 | 0.4, TexSpeed 3 |
| `Jab.Impact.Wind.beamwind.windy.Attachment.Beams.A0.Beam100` | 85772363699785 white swirl ribbon | 4, radial at 90 degrees | 6.1 / 90.5 (attrs 15 / 40) | +4.1 / -5.5 | 0:1 0.152:0.601 0.443:0.939 1:1 | 1 / 1 | 0 | 0.6, TexSpeed 2 |
| `Trailig.N.70` | 12402898856 blurred vertical streaks | 3 | WidthScale 0:1 0.699:0.737 1:0 | n/a | 0 const | 0 / 15 | n/a | Lifetime 0.25 |
| `Trailig.N.Beam1` | 9988507605 lightning wisps | 3 | same | n/a | 0 | 0 / 15 | n/a | **no Attachment0/1, never renders** |

The slash arc is not "many beams for one shape". It is 3 beams with 3 roles: a thin bright core (W1 9), a mid ink band (24) and a wide dim shadow band (29, Br 0.5, fading along its length). They are ordered by ZOffset 1.2 / 1.0 / 0.8. Two such sets sit 45 degrees apart (`Beam.Part.Att` yaw -45 vs `Beam2.Part.Att` 0), and each set spins 360 degrees in 0.3 s while its width collapses to 0 in 0.2 s. The wind cone does use 12 beams, but they are arranged radially in 3D (45 and 90 degree steps) and kept at Br 0.1-1 with 0.42-0.6 peak opacity, so they add volume rather than brightness.

---

## 3. Texture verdicts

Particle textures (55 distinct):

| Tex | What it is | Role | Why it works / flag |
|---|---|---|---|
| 10357935135 | Chunky radial burst, solid petals | Core flash | Hard silhouette survives a 3-frame life; solid alpha takes LE -5 colour cleanly |
| 16892305780 | Spiky star burst, thin rays | Core flash | Adds sharp rays over the chunky one at 1.33x size |
| 12386396405 | Soft blurred radial burst | Core flash | The soft member of the flash stack; gives the glow without LE 1 |
| 12403112662 | Thin ring with a brighter right arc | Core flash ring | The asymmetric arc plus random rotation means each hit's ring differs |
| 10198439352 | 4x4 small sparkle shards | Flash shards, `stab impacts8` | Played at 320-400 fps, only 2-3 frames show, so it reads as scatter, not animation |
| 12921172449 | Soft-edged vertical jagged spike | Stab lines (5 emitters) | Soft alpha lets one texture serve as soft (T 0) or crisp (T -50) |
| 18707464177 | 4x4 spike ring; only row 1 drawn | `stab impacts4` | Weak: 12 of 16 frames are empty, so 75% of its 0.1 s life is invisible. Use a 2x2 or a shorter life |
| 17170917686 | 2x2 cel-shaded jagged burst (white plus grey shading) | Stab impact | Two-tone shading inside the sprite reads as anime impact without extra layers |
| 104431684789902 | 2x2 V spike fan with dark tips | Stab impact | The shape points down the stab axis; dark tips give built-in contrast |
| 13273908539 | Cartoon star splat, round core | Stab impact | Bold, simple, readable at 0.044 s; squash eases 0 to 3 to stretch it |
| 100955378623032 | Clean 4-point star glint | Lines glint | Small highlight on the stab tip |
| 94641713343555 | Sparse sparkle specks | Wisps, Dash | Low coverage means 6 particles do not fog the claw |
| 84817802147948 | Faint wispy haze | Wisps | Very low internal value; needs the LE -5 copy to show at all |
| 16708557658 | 4x4 dark-outlined shaded blobs to shards | Wisps, Misc, Dash | Built-in dark outline: violet blobs read on bright skies without a dark layer |
| 12386363554 | Scattered specks field | Wisps, Misc `2`, kickup | One particle = many specks; cheap density |
| 94547935404271 | Tiny sparse dots | Wisps | Weak alone (almost empty); works only at EC 6 with +/-50 rotspeed |
| 13496952886 | 4x4 solid crescent thinning out | Slash body | Frame-drawn sweep and thinning; 11 live frames at 53 fps |
| 84309225447430 | 4x4 dotted sparkle crescent rim | Slash rim | Broken edge adds texture over the solid body |
| 98680174673703 | 4x4 crescent growing from a sliver | Slash lead | Drawn anticipation (frames 1-3 tiny) |
| 14850595833 | Brush wind ring arcs | Slash wind | Thin strokes with gaps; good at 80%+ transparency |
| 13131393513 | Thin broken arc ring | Slash wind | Same family, different gaps |
| 14525931482 | Faint broken arc fragments | Slash wind (white, black and coloured copies) | Low value; reused 3 ways by colour |
| 11858203067 | 4x4 clumpy burst crumbling | `Dark1` backing | Soft clump silhouette; crumbles to bits |
| 16845151306 | 4x4 small liquid splash curls | `purp` sparks | Organic splash motion instead of round dots |
| 77024587778878 | Soft round glow blob | `spec` | Fine as a speck at 0.15 studs; soft falloff avoids pixel aliasing |
| 14641036736 | 4x4 flame puff breaking up | Dark smoke (`FLAME`, kickup) | Used dark (`#25073A`/`#000000`) as smoke, not fire; the flipbook gives motion at 7.5-27 fps |
| 13784241004 | 4x4 dark spiky crack splat with white core | Ground crack | Squash 6 turns it into a gash; the white core can be tinted |
| 13781849388 | 4x4 dandelion spiky disc | Ground pop | Only 3.2 frames shown at Loop 16 fps; fine for a 0.2 s pop |
| 82576941307593 | Dark jagged slit, grey rim | Ground slit | Ready-made gash shape |
| 17511015942 | Soft vertical streak on opaque black | Ground glow | Needs LE 10; flag: black background textures only work fully additive |
| 17613747219 | Soft smoky ring | Shockwave | Soft ring reads as air, not neon |
| 15855894460 | Four blurred angular glints | Wind gradient | Large (26 studs) faint glints add sparkle to the air |
| 102929865519087 | Soft ring of radial fibres | Wind gradient | Fibrous edge for expanding air |
| 114199959187614 | Faint hazy ring | Wind gradient | Used at Br 0 as a dark ring |
| 109440284900004 | 4x4 wind swirl brush rings | Wind | Animated swirl; used both dark and light |
| 88867995909352 | 4x4 smoke ring puff (top row only) | Wind | Weak: mostly empty frames; works because life 0.377 is short |
| 10859315454 | Thin twin wind arcs | Wind | Clean arcs that spin at 284-317 deg/s |
| 17409991165 | Thin twin arcs (variant) | Dash wind | Only in the muted Dash copy |
| 10149702982 | Smoky ring with swirl wisps | Dash wind | Only in the muted Dash copy |
| 11820076505 | Soft ring of radial fibres | Dash wind | Only in the muted Dash copy |
| 127240797498085 | Broken thin ring arcs | Dash `LingerShock` | Lit (LI 0.6) faint ring |
| 99467489605633 / 125933365360022 / 90450352696620 | Custom-layout flame-tongue / spike sheets | Dash `Fir` | Spiky silhouettes stretched by squash 2-3; custom layout grid not recorded in the dump |
| 92756777074741 | Contrast speed-line burst | Dash speedlines | Used twice (violet, pink) at 0.06-0.07 s |
| 18236638593 | Bold blurred spike waveform | Dash `Shard` | Black backing for the speedlines |
| 81575182597575 | 2x2 cartoon rocks | Debris | Used as a random-variant atlas |
| 109916114854926 | Sparse smoke specks | Smoke | Thin fill |
| 125085407527682 | 4x4 detailed smoke puffs | Smoke | Animated smoke volume |
| 99243995635638 | Big fluffy smoke | Ground smoke | Soft, lit |
| 129439214802271 | 4x4 cartoon cloud puffs (outlined) | Ground smoke | Stylised cloud; LE -1 keeps it solid |
| 118726955290846 | Diagonal soft smoke streak | Smoke wind | Directional; VelocityParallel |
| 104565188420017 | Fluffy swirl puff | Smoke | Rich interior value |
| 92256100738715 | Soft smoke | Smoke | Background layer (Z -2) |
| 116535655897049 | Dense grey smoke | Smoke | Core smoke body |

Beam/trail textures: 132896267631926 and 12991508490 (cel ink slashes with white core, grey mid and black jagged outline; the dark value is drawn in, so LE 0 is mandatory), 12823611043 (wispy strands, good at Br 0.1), 85772363699785 (swirl ribbon), 12402898856 (blurred streaks for the claw trails), 9988507605 (lightning wisps; unused because its trail has no attachments). Decals: 9572542664 (radial spiky burst on the wind dome) and 128598236397646 (crescent swirl, decal flipbook on `ImpactFlip`).

---

## 4. Curves craft

Patterns, measured over the 217 emitters:
- Size keys: 105 have 2 keys, 20 have 4, 4 have 3, and 88 have 11-20 keys (baked tweens). Almost all 2-key curves are constant-size flipbooks (`SlashN.M.Slash.*`, `Misc...Dark1/purp/2/FLAME`, wisps), where motion lives in the frames. Every non-flipbook moving sprite gets an 11-20 key eased curve.
- Transparency: 98 have 2 keys, the rest have 3-20. Of all emitters, 142 start fully opaque (T 0) and 26 start invisible and pop in (0:1 to near 0 within 3-12% of life). 17 start at 0.8 and 16 at 0.6 (pre-faded wind/smoke). 4 use T -50.
- Envelopes: 137/217 have size envelopes; the typical envelope is 30-70% of the value (`Winds.winds` 3.48 on 12.76, stab wisps 2 on 3).
- Squash: 67/217. It is used as a time-based stretch, not a static value: `stab10` 0.088, then 8.038 at 0.224, then 0.452; `Fir` 0 to 3; speedlines -0.488 to 3; `Finished fade` 1 to 3; `Impact24` 0 to 3 eased. Static squash appears only where it reshapes a texture (crack 6, ground slit -0.65, `purp` 0.5).
- Rotation: 72 random-start, 91 with RotSpeed. Fixed rotation (Rot -40 for slashes, 90 for spikes) is used wherever the sprite must line up with a direction. RotSpeed scales with size and role: 3 deg/s for smoke, 10-50 for wisps, 100 for slash wind, 284-581 for thin wind arcs.
- TimeScale: 34 emitters at 0.7, 4 at 0.6, 4 at 0.9. Background and smoke layers run in slow motion against a 1.0 foreground.

Exemplary curves:

1. `Jab.Impact.HIT EFFECTS 2` size, a 3-frame exponential collapse (19 keys):
   `0:50 0.076:39.367 0.116:34.191 0.157:29.205 0.201:24.497 0.248:20.159 0.298:16.269 0.35:12.876 0.405:9.991 0.462:7.589 0.52:5.627 0.579:4.049 0.638:2.802 0.698:1.837 0.758:1.113 0.819:0.594 0.879:0.251 0.939:0.06 1:0`, with Transparency `0:0 1:0`. The shrink is the fade.

2. `Jab.Impact.Wind.Winds.Shockwave`, size and transparency with enveloped keys:
   Size `0:0.827~0.827 0.167:6.615~3.894 0.679:12.521~4.031 1:14.647~4.252`
   Transp `0:0 0.128:0 0.185:0.693~0.199 0.648:0.926~0.074 1:1`. The ring is solid for 13%, drops to a ghost in 6% of life, then lingers. The envelope widens with size, so late rings vary more.

3. `Jab.Lines.stab10`, a squash pop on a single line particle:
   Size `0:5.444 0.069:2.112~2.112 0.566:1.219 1:0`
   Squash `0:0.088 0.224:8.038 1:0.452`, over a 0.044 s life with Speed 130. One frame is stretched 8x, then it snaps back.

4. `Jab.Stab1..Images/chat_5 (1)` transparency, pop-in then hang then dissolve (20 keys):
   `0:1 0.081:0.6 0.122:0.014 0.184:0.027 0.244:0.047 0.304:0.073 0.364:0.109 0.421:0.158 0.475:0.224 0.523:0.31 0.562:0.416 0.594:0.535 0.623:0.657 0.658:0.771 0.704:0.863 0.758:0.925 0.817:0.964 0.878:0.986 0.939:0.997 1:1`

5. `Slash1.Ground.1.Finished fade`, everything keyed in the first third:
   Size `0:0 0.09:1.781~0.06 0.255:3.75~0.117 1:4.5`; Transp `0:0 0.193:0 0.224:0.369 0.274:0.663 0.354:0.894 1:1`; Squash `0:1 0.045:2.025 0.12:2.587 1:3`; Colour `0:#FF3511 0.435:#000000 1:#000000`.

6. `Jab.Impact.Wind.Misc.Dash.DashImpact.Winds.winds` (11820076505) transparency, fade-in, hold, eased fade:
   `0:1 0.076:0.069 0.142:0 0.301:0 0.383:0.25 0.447:0.488 0.555:0.775 0.668:0.887 1:1`

---

## 5. Colour, value and light

- LightEmission mix over 217 emitters: 163 at 0 (75%), 14 at 1 (6.5%), 26 negative (13 at -5, 5 at -1, 5 at -10, plus -0.2/-0.3/-0.5), and 14 other positive values (0.15-0.65, plus 3 at 10). The beginner's "LE 1 everywhere" is inverted: LE 1 appears only on faint wind layers whose Brightness is 0.1-2 (`Winds.Shockwave` Br 0.3, `gradient` Br 0.1, `winds` Br 1).
- Negative LE is reserved for the hottest, shortest elements, always with Br 15-50: the core flash (`Jab.Impact.*` LE -5, Br 25-50), the tip pops (`Jab.Lines.stab10` -10/30, `stab impacts4/8` -5/25), the slash rim (`117233312299691` -10/50), `stab11` -5/25, speedline contrast -5/25, the wisp haze copy -5/15, and `Fir` -1/25-40. These keep the saturated violet/pink instead of blowing out to white.
- Brightness carries the value hierarchy at LE 0: Br 15 on 73 emitters (bright sparks, slashes, wisps, beams), Br 10 on `purp`, Br 1 on 64 (wind, dark layers, smoke), Br 0 on 7 (dark rings and smoke). Br 15 on a saturated violet pushes the opaque interior into HDR, which tonemaps toward white while soft edges keep the hue. That gives a white-hot core and violet rim from one sprite (`Misc...spec/2/3222`, `Beam Slash 1/2`).
- Dark layers (black or near-black colour, or Br 0-1 behind): `Misc...FLAME PARTICLE` `#25073A` at Z -2.2; `Misc...Dark1` Br 1 at Z -2; `Kickup.FLAME PARTICLE` `#000000`; `Slash.Wind...winddd_00015` `#000000`; `Ground...Dark Ground Crack` and `.Slash` (a) `#000000`; `DashImpact.Shard` `#000000`; `Winds.winds` a (Br 0); `Winds.gradient` c (Br 0); `Winds.winds` d (`#373737`); and the meshes `Jab.Meshes.Shockwave.1` (black ring), `Jab.Stab*.Meshes.Impact2.idk` (black spike backing), `SlashN.M.Mesh` End colour `#300001`. Counting all copies, about 50 of 217 emitters (roughly a quarter) exist to add darkness.
- Hue: the violet family `#871EFF`, `#8725FF`, `#9411FF`, `#9721FF`, `#9D26FF`, `#9E3DFF`, `#A81DFF`, `#AA33FF`, `#B031FF` (beams), `#A930FF` (trails). 87/217 emitters key a hue shift over life, usually violet to `#FF0000` (`Jab.Impact.136`, wisps, `purp`, `spec`, slashes). Accent hues appear once each: blue `#1E29FF` start on `Fir`, pink `#FF2377` speedline, orange `#FF3511`/`#FF3815`/`#FF6F0F` for ground heat. Smoke is neutral grey `#9D9D9D` to `#646464`, and wind is white or grey, so the violet stays the only saturated colour.
- LightInfluence: 204/217 at 0. Only smoke and a few wind rings are lit (LI 0.5-1: `DashImpact.Attachment.Smoke/SmokeGround/goatedngl/smoke1`, `Winds.winds` c/d, `LingerShock`), so environment smoke sits in the scene while energy stays self-lit.
- HDR decals: `Jab.Impact.Wind.Mesh1.we.*.Decal` Color3 HDR (2.176, 2.176, 2.176); `Jab.Meshes.ImpactFlip...Start.Decal` HDR (0.62, 0.09, 10.02), a blue-violet driven to 10.

---

## 6. Meshes and blending

| Model path | Mesh id (shape) | Start, then End (size / pos / rot / colour) | Dur / delay | Part transp | Spin / other |
|---|---|---|---|---|---|
| `Jab.Impact.Wind.Mesh1.we` | SpecialMesh 8501563708 (dome) + Decal 9572542664 (radial burst, HDR 2.176) | Part 3.12x1.17x1.17, scale (0.59, 0.117, 0.117), z 9.46, rot (90, 179.7, 0); then 3.04x4.82x4.82, scale (0.578, 0.482, 0.482), z 12.19, rot (48.2, -178.9, 0) | 0.4 / 0 | Part 1 to 1; Decal 0.95 to 1 | Moves 2.7 studs and tilts 42 degrees; only the decal shows, at 5% |
| `Jab.Impact.Wind.Impact.Model` | 76812637992657 (swirl fan), Neon, SurfaceAppearance `#7627FF` | 19.6x9.3x18.5, rot (-15, 90, 90); then 0.38x18.98x0.36, rot (90, 0, 0) | 0.1 / 0 | 0 to 0 | Collapses from a wide fan to a needle |
| `Jab.Impact.Wind.Ring.RunMesh` | 7472102456 (ring), Neon `#F8F8F8` | 7x1.49x7 at z 4.60; then 16x1x16 at z 8.96 | 0.7 / 0 | 0.9 to 1 | Travels 4.4 studs |
| `Jab.Meshes.Impact.2.MeshPartMesh` | 77635809559893 (spiky crown), Neon white | 3x36x3; then 15x15x15 | 0.05 / 0.1, EmitDuration 0.2 | 0 to 1 | Tall spike pops wide |
| `Jab.Meshes.Impact.2_Back.MeshPartMesh` | 77635809559893 | 21x15x21; then 3x36x3 | 0.1 / 0 | 0 to 1 | The reverse: wide to tall spike |
| `Jab.Meshes.Impact.3_Back.MeshPartMesh` | 108844912031049 (spiky bowl) | 21x9x21 `#9215FF`; then 3x24x3 `#FF0000` | 0.05 / 0 | 0 to 0 | Purple to red in 3 frames |
| `Jab.Meshes.Impact.Circle.shockwave` | 750305703 (thin ring), white | 2x5x2 z 3.65; then 18x2x18 z 6.15 | 0.2 / 0.1 | 0.95 to 1 | Travels 2.5 studs |
| `Jab.Meshes.Shockwave.1.shockwave` | 750305703, **black** | 4.5x10.7x4.5 y 11.5; then 22.5x1.1x22.7 y 9 | 0.2 / 0 | 0.95 to 1 | Flattens and sinks 2.5 studs |
| `Jab.Meshes.Shockwave.1_wite.shockwave` | 750305703, white | same as the black one | 0.2 / **0.1** | 0.95 to 1 | Light ring follows the dark ring by 0.1 s |
| `Jab.Meshes.ImpactFlip.ts unnnecessary` | SpecialMesh 16006576221 (cone), scale 0.04/0.12 then 0.02/0.12; Decal flipbook 128598236397646 HDR (0.62, 0.09, 10.02) | z 6.53 then -9.47 | 0.5 / 0 | Part 1; Decal 0 to 1 | Travels 16 studs; the author named it unnecessary |
| `Jab.Ground.Meshes.Wind.windig` | 4681227436 (tornado swirl), Neon white, single-sided | 6x2x6; then 25x4x25 at y 8.5 | 0.6-1.0 / 0, EC 2 | 0.85 to 1 | Random Y rot +/-360, Spread 15, RotSpeed 2 to 0.1, RotAroundOrigin |
| `Jab.Stab*.Meshes.Impact.idk` | 5671930987 (spiky cone), `#871EFF` | 10x10x10 z 6.03; then 18.5x2x2 z -1.47 | 0.1 / 0 | 0 to 1 | Becomes a long needle and moves 7.5 studs along the stab |
| `Jab.Stab*.Meshes.Impact2.idk` | 5671930987, **black** | 11x11x11 z 6.33; then 20.35x2.2x2.2 | **0.08** / 0 | 0 to 1 | 1.1x the purple one, 0.3 studs behind, dies 0.02 s earlier, so it acts as a dark outline |
| `Jab.Stab*.Meshes.Mesh.mesh` | 113725566783994 (spiral fragments), `#9615FF` | 4x8x4 rot (90, 0, 0); then 4x15x4 rot (-85, 90, 90) | 0.4 / 0 | 0 to 1 | Twists 90 degrees while stretching |
| `Jab.Stab*.Meshes.Mesh2.mesh` | 5922911630 (broken swirl ring), `#520C8C` | 5x1x5 z 9.11; then 4x15x4 z 4.02 | 0.6-0.8 / 0, EC 2 | 0 to 1 | Random Y init rotation, RotSpeed 3 to 0.5, Spread 10 |
| `SlashN.M.Mesh.MeshPartMesh` (x4) | 93275700630678 (twisted crescent) | 10x0.1x10 `#6C16AA`; then 18x0.75x18 `#300001` | 0.3 / 0 | 0 to 1 | Random Y rot 0-360, Spread 5, RotSpeed 5 to 0.2, RotAroundOrigin |

How particles sit against the meshes:
- Co-location along the stab axis: flashes at `Jab.Impact` z -5.566, crown meshes at `Jab.Meshes.Impact` z -7.566, spikes and lines at `Jab.Lines` z -9.5. The three layers step 2 studs apart, so the impact reads as depth (flash, then crown, then tip spikes) instead of one blob.
- Size ratios at t=0: core flashes of 15-50 studs cover the 21-stud crown meshes (`2_Back`, `3_Back`) during their first 3 frames. The flash hides the mesh pop-in. By the time the flash collapses (0.05 s), the meshes have narrowed to 3-stud spikes that read as solid.
- Timing offsets: a 0.1 s delay on the second crown, the white ring and the front ring creates a two-hit rhythm (t=0 black ring and crown A, t=0.1 white ring and crown B). Particles all fire at 0 and handle the in-between with lifetimes.
- Dark-on-light pairs repeat in every medium: black ring then white ring (meshes), black stab spike behind purple (meshes), black `Shard` under violet/pink speedlines (particles), `#000000` and `#FFFFFF` copies of `winddd_00015` (particles), and Br 0 vs Br 1 copies of `Winds.winds` (particles).
- Slash plane alignment: mesh, beams and flipbooks share the same 30-degree plane (attachments rot Z 25 under rot Z 5). The flipbook size (9-10) matches the mesh's midway size (10 to 18), and the beam span is 14 studs (attachments at x +/-7). The particles provide the drawn crescent; the mesh provides a spinning, thickening 3D body (RotSpeed 5 to 0.2) that darkens to `#300001`; the beams add the ink-outlined, spinning outer sweep.
- Texture on top of meshes: the `Slash.Images/117233312299691` sparkle rim (Z 0.2, LE -10) and `Misc` specks sit over the crescent mesh's Neon surface, breaking its clean edge. `Jab.Stab*..` wisps (Box Volume on the 7-stud claw part) cover the stab cone mesh's length after it dies at 0.1 s.
- ZOffset ordering: foreground spikes Z 4 (`Jab.Lines`), slash layers 0 to 0.2, sparks 1-1.5, dark layers -2 to -2.2, smoke -2 to 1.25, rocks 2, ground glow 3 over ground slit 2 over crack 0.01.
- Value relationship: meshes are Neon at transparency 0 with saturated violet (`#871EFF`, `#9615FF`, `#9215FF`), the brightest solid shapes. Particles around them are either brighter-hotter (LE -5/-10 at Br 25-50, at most 0.05 s) or darker (Br 0-1, black). Few particles compete at the mesh's own value.

---

## 7. Rules

1. **Animate hard shapes with flipbooks, not curves.** Use a 16-frame Grid4x4 OneShot at 40-53 fps (life 0.3-0.4 s) with constant size 9-10 and Transparency 0:0 1:0. (`SlashN.M.Slash.ParticleEmitter`, `Images/Slash 7`, `Images/117233312299691`)
2. **Build one slash from three complementary flipbooks**: a solid body (life 0.3), a grow-in lead (0.3) and a sparkle rim that outlives them by 0.1 s at LE -10 / Br 50. Order them by ZOffset 0 / 0.1 / 0.2. (`SlashN.M.Slash.*`)
3. **Lock slash sprites to the attack plane**: VelocityPerpendicular, Speed 0.001, fixed Rotation (-40), and EmissionDirection Bottom vs Top to mirror. Put the mesh, beams and particles under the same rotated attachment (Z 25 under Z 5). (`SlashN.M.Slash`, `SlashN.M.Mesh`, `SlashN.M.Beam`)
4. **Core flash = 5 silhouettes, 3 frames, size-only fade**: life 0.05, EC 2, sizes 15-50 collapsing to 0 on an exponential curve (40% size at 25% life), transparency constant 0, LE -5, Br 25-50, random rotation. (`Jab.Impact.*`)
5. **Lines are single particles, not streams**: EC 1, life 0.033-0.044, Speed 130, VelocityParallel, Rot 90, squash spike to 8 at 22% of life. (`Jab.Lines.stab5/7/8/9/10`)
6. **Use Transparency -50 to harden a soft texture** into a crisp cutout, and keep a T 0 copy of the same texture for the soft version. (`Jab.Lines.stab5/7/8/9` vs `stab10`, all 12921172449)
7. **Default to LE 0 and set value with Brightness.** 75% of emitters are LE 0; Br 15 for bright energy, Br 1 for wind and dark layers, Br 0 for dark rings. Reserve LE 1 for faint wind with Br 0.1-2. (`Misc.*`, `Winds.*`)
8. **Use negative LE only on sub-0.1 s hot elements, always with Br 15-50.** (`Jab.Impact.*`, `Jab.Lines.stab10`, `stab impacts4/8`, `117233312299691`, `SpeedlineContrast`)
9. **Every bright layer gets a dark partner.** Place a dark layer 2 studs behind (ZOffset -2 to -2.2) with near-black colour `#25073A` or Br 1, starting at transparency 0.6, and run it at TimeScale 0.7 so it moves slower. (`Misc...FLAME PARTICLE`, `Misc...Dark1`)
10. **Duplicate a shape in black and white** at equal parameters for contrast instead of adding glow: `winddd_00015` white plus black; `Winds.winds` Br 0 plus Br 1; black ring followed 0.1 s later by a white ring; black stab spike 1.1x size and 0.02 s shorter behind the purple one. (`SlashN.M.Slash.Wind.*`, `Jab.Impact.Wind.Winds.winds`, `Jab.Meshes.Shockwave.1` / `1_wite`, `Jab.Stab*.Meshes.Impact2.idk`)
11. **Stagger lifetimes by layer**, each tier 2-3x the previous: hard shapes 0.03-0.1 s, slashes and meshes 0.2-0.4 s, wind 0.4-1.0 s, residue 0.8-2.1 s. Use EmitDelay only for a second hit at 0.1 s. (Timeline, section 1.4)
12. **Pre-fade air layers**: start wind at Transparency 0.8 (max 20% opacity) or pop in to 0.918 (max 8%). Ease size out from 2 to 8, or 0 to 12.8, with a 30-70% envelope. Spin 100-580 deg/s on thin arcs. (`SlashN.M.Slash.Wind.*`, `Jab.Impact.Wind.Winds.winds`)
13. **Fade additive layers through colour as well as alpha**: key Color `#FFFFFF` to `#000000` on LE 1 gradients so the glow reaches zero before transparency does. (`Jab.Impact.Wind.Winds.gradient`)
14. **Pop-in residue**: Transparency 1, then 0.6 at 8%, then 0.014 at 12%, hold, then a long ease-out (20 keys). EC 6 on a Box Volume over the 7-stud claw part, speed -3.5..35 so some particles drift backward, colour violet to red. (`Jab.Stab*..*`)
15. **Use squash as a time curve**: 0 to 3 while drag 7 slows the particle, or -0.488 to 3 on speedlines. Use static squash only to reshape a texture (6 for a floor gash, -0.65 for a slit). (`Jab.Impact.Wind.Misc.Dash.Fir`, `DashImpact.MainSpeedline`, `SlashN.Ground.K.Dark Ground Crack`)
16. **Get a random offset at birth for free**: Speed +/-1000 with Drag 1000 on Box Surface jitters each particle by about 1 stud and freezes it. (`Jab.Lines.stab impacts4/8`)
17. **Use flipbooks as variant atlases**: Grid2x2 PingPong at 1-3 fps with StartRandom over a 0.3 s life holds one random frame per particle (4 rock shapes from one texture). (`DashImpact.Attachment.Rocks`)
18. **Distribute debris along the arc, not from a point**: place 4 invisible 6x1x4 Parts along the crescent, each emitting 6 layers along its Right axis (EC 5-15). (`SlashN.M.Misc..`)
19. **Turn a hot ground flash into a scorch with colour**: key Color orange `#FF3511` to `#000000` at 43.5% of a 0.2 s life at Br 50, hold transparency 0 until 19%, then cut. Put an LE 10 streak (black-background texture) over a black slit at Z 3 over 2. (`SlashN.Ground.K.Finished fade`, `.Slash`)
20. **Let the flash hide the mesh pop**: flash size (15-50) is at least the mesh's start size (21), and the flash dies (0.05 s) when the mesh has narrowed into a spike (3 studs wide). Step flash, mesh and tip layers 2 studs apart along the attack axis. (`Jab.Impact`, `Jab.Meshes.Impact.2_Back/3_Back`, `Jab.Lines`)
21. **Light smoke, not energy**: LightInfluence 0.75-1 on smoke with a single grey ramp `#9D9D9D` to `#646464`; LI 0 on all violet energy (204/217 emitters). (`DashImpact.Attachment.*`)
22. **One saturated hue family**: violet `#871EFF`-`#B031FF` everywhere, ending in `#FF0000` on 87 emitters. Other hues (blue start, pink, orange ground) appear only as single accents. (sections 2.1-2.10)
23. **Three beams per arc only when each has a different job**: a core W1 9 at Br 15 / Z 1.2, an ink band W1 24 at Br 15 / Z 1.0, and a shadow band W1 29 at Br 0.5 / Z 0.8 fading along its length. Two sets 45 degrees apart, spun 360 degrees in 0.3 s, width 31-51 to 0 in 0.2 s. (`SlashN.M.Beam.Beam(2).Part.Beams.*`)
24. **Pitfalls to avoid**: lifetimes shifted negative (`Jab.Impact.Wind.Misc.Dash.DashImpact.Winds.*`, some ranges fully below 0, never render); Trails with no attachments (`Trailig.N.Beam1`); 4x4 sheets with 12 empty frames on a 0.1 s life (`Jab.Lines.stab impacts4`). Check these before copying the rig.
