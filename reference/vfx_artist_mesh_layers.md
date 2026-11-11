# vfx-artist breakdowns: mesh VFX extract

Source: all 11 files in `C:\Users\osaya\.claude\skills\vfx-artist\breakdowns\` (Dash, MeshFlipSUCCESS, ShapeAndValue2, ShapeAndValuePractice, StarStruck, Startup, Up_Down, Water, Wind_Smoke_OS, arrow, spin), read in full. Only mesh layers are extracted; particles appear only where a file pairs them with a mesh layer. All numbers are copied from the files. "—" = not stated in the file.

Conventions used by the files:
- **Forge Start/End model**: a Model holding a `Start` and an `End` part (MeshPart, or Part + SpecialMesh + Decal). The runtime clones Start and tweens CFrame/Size (and SpecialMesh.Scale/Offset) to End over `EffectDuration`. Attributes: `Part_Transparency_Start/End`, `Part_Transparency_Curve`, `Mesh_Scale_Curve`, `Part_RotSpeed`, `RotSpeed_Curve`, `MaxInitRot`, `SpreadAngle`, `EmitCount`, `Rate`, `EmitDuration`, `EmitDelay`, `#ConstantVFX`, decal `Transparency_Start/End`, `Color_Curve`, `Transparency_Curve`, `FlipbookEnabled`, `FlipbookTextures`, `Flipbook_Change_Duration`.
- Default Forge easing is outCubic `bezier(.215,.61,.355,1)` (Dash, StarStruck, MeshFlip).
- **A missing `Part_Transparency_Start` means 0, fully visible** (StarStruck; `u4_effects.EmitMesh` also defaults StartTransparency to 0). Start/End parts sit at Transparency 1 in the editor only so the template is invisible.
- Ropilot's preview runtime does **not** play Forge mesh/beam tweens (EffectDuration stored as NumberRange), so mesh reads in Dash and StarStruck come from data, not captures.
- **PartIcle mesh particles** (Water): meshes emitted as particles from a `Configuration`, with per-axis size curves as sequences, rather than a single Start/End tween.
- **EasyMeshEmit dialect** (arrow muzzle shells): `Mesh_StartTransparency`, `*_TweenParams` "Sine/Cubic Out", `Flipbook = true`.

---

## 1. Per-breakdown mesh layer tables

### 1.1 Dash (`Workspace.modern_vfx.Dash`)
Inventory: 150 instances: **47 emitters, 16 Beams, 6 MeshParts plus SurfaceAppearance, 2 SpecialMeshes**. 4 mesh models. Pivot rot(−90, 180, 0); travel axis = pivot-local Y; **+Y = behind the runner**; every mesh tweens from −Y toward +Y. All mesh CFrames relative to pivot. All mesh models: tween outCubic `.215,.61,.355,1`. All anchored, placed once at emit CFrame, **world-anchored** while runner moves on.

| model | mesh id | decal / texture | material | colour | Start size → End size | position / motion | rotation | duration / timing | easing | part transp | decal transp | driven by | WHY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `DASH` (wind swirl tube) | SpecialMesh `8501563708` | Decal `9572542664`, ZIndex 0 | (part invisible) | Decal Color3 HDR ≈ (2.18, 2.18, 2.18) | Part 3.12 × 1.17 × 1.17 → 3.04 × 4.82 × 4.82; mesh Scale (0.59, 0.117, 0.117) → (0.578, 0.482, 0.482): **×4.1 across, length held** | pos (0.87, 2.87, −0.26) → (0.63, 1.68, −0.59) | rot (0, −180, 90.3) → (−0.7, 138.2, 89.2): **42° roll about the travel axis** | EffectDuration 0.4, **Rate 5, `#ConstantVFX`** (re-spawns every 0.2 s while dash held) | outCubic | `Part_Transparency 1 → 1` (never shows) | **0.8 → 1** | Forge Start/End tween, ConstantVFX re-emit | "decal-on-mesh trick: the part never shows, and the decal carries the texture and its fade. HDR Color3 above 1 makes the decal glow without Neon." |
| `Dash` (sonic-boom ring) | MeshPart `18434669670` | — | Neon | (default, white-ish; "ring Neon at 0.8") | 1.18 × 8.2 × 8.2 → **0.001** × 15.72 × 15.72 (diameter ×1.92, thickness → 0) | y −5.97 → y +7.58 (**flung 13.55 studs back**) | — | 0.3 s, Rate 5, ConstantVFX, `Part_TweenParams=Cubic,Out` | Cubic Out | 0.8 → 1 (outCubic) | — | Forge tween, ConstantVFX | "Thinning to zero kills it by geometry as well as by fade, so there is no hard pop." |
| `RunMesh` (kick-off crown) | MeshPart `7472102456` | — | Neon, DoubleSided | `#F8F8F8` | 3.46 × 1.49 × 3.86 → 24.46 × 1.3 × 25.86 (**×7 wider**) | y −10.9 (ahead of body) → y +6.55 (**17.5 studs back**) | — | 0.7 s, EmitCount 1, **one-shot (not ConstantVFX)** | outCubic | 0.8 → 1 | — | Forge tween, one-shot at start | "Near-white, but **never more opaque than 0.8**." Kick-off ring. |
| `Model` (implosion pinch) | MeshPart `76812637992657` | **SurfaceAppearance AlphaMode=Transparency, Color #FF2403** (replaces a decal) | Neon, DoubleSided | `#FF2403` (via SurfaceAppearance) | 19.6 × 9.33 × 18.49 → 0.38 × 18.98 × 0.36 (**X/Z collapse ×50 (×0.02) while Y doubles**) | at body | rot y −75 → rot y 180 (**yaws 105°**) | **0.1 s** (EffectDuration 0.1), Rate 5, ConstantVFX | outCubic | no Part_Transparency attributes (runtime default = 0 start) | — | Forge tween, ConstantVFX | "A pinch that becomes a vertical spike"; "A red flicker at the body on each pulse. The SurfaceAppearance (alpha-tested texture plus tint) replaces a decal on this mesh." |

Timeline placement of mesh layers: 0–0.1 implode `Model`; 0–0.3 every 0.2 `Dash` ring; 0–0.4 every 0.2 `DASH` swirl; 0–0.7 `RunMesh` one-shot.
Spacing: "**The spacing between stamps encodes the speed**: at 60 studs/s the rings land 12 studs apart."
Mesh colour summary (Dash §5): "Meshes: `#F8F8F8` at 0.8 transparency; decal HDR 2.18; ring Neon at 0.8." "Implosion: `#FF2403` SurfaceAppearance."
Rebuild recipe (mesh lines, verbatim intent): pulse every 1/5 s: `emitMesh(DASH)` decal fade 0.8→1, scale ×4.1 across, roll 42, 0.4 s outCubic; `emitMesh(DashRing)` ring diam ×1.9, thickness→0, +13.5 studs back, 0.3 s; `emitMesh(Implode)` 0.1 s pinch, X/Z ×0.02, Y ×2, yaw 105. Start: `emitMesh(RunMesh)` one-shot crown ×7, 17.5 back, 0.7 s. Template: "weld/anchor the template to the root each pulse: ConstantVFX children re-spawn at Rate while the dash is held".

### 1.2 MeshFlipSUCCESS (charge orb → sky beam, pink/magenta)
Named for "**meshes with flipbook decals** (`DecalMesh` models, `FlipbookEnabled`, 16 textures stored as f64 ids in `FlipbookTextures`)". Beats: charge 0–1.3, ring slam 0.8, beam release 1.3.

| model | mesh id | decal / texture | material | colour | Start → End size/scale | position / motion | rotation | duration / timing | easing | part transp | decal transp | driven by | WHY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Sphere/DecalMesh` copy A (charge orb) | SpecialMesh `137603874842453` (sphere) | 16-frame decal flipbook (`FlipbookTextures` 16 ids, `Flipbook_Change_Duration` = EffectDuration) | part invisible | Decal **Color3 hdr(5.88, 1.96, 5.88)** (overdriven pink) | mesh scale **0.067 → 0.113 (×1.7)** | at orb centre | — | **0 → 1.3 s**; 16 frames over 1.3 s | outCubic (scale); `Color_Curve`/`Transparency_Curve` outCubic | invisible | via `Transparency_Curve` (values not stated) | Forge DecalMesh tween + flipbook swap | "HDR `Color3` values above 1 push the decal past white into bloom while keeping the hue in the highlights." |
| `Sphere/DecalMesh` copy B | same sphere `137603874842453` | 16-frame flipbook (`flipbook16b`), **ZIndex 2** | part invisible | Decal **hdr(1.96, 0, 39.2)** (overdriven violet) + **PointLight #862FFF, Brightness 5000, Range 15** | same as A | same | — | 0 → 1.3 | outCubic | invisible | — | same | "Two decals at different ZIndex on the same sphere layer two hue temperatures (pink over violet). That gives the orb a hot core and a cool rim." "The huge-brightness, short-range light paints the floor and nearby parts, so the orb feels like a light source, not a sticker." |
| spike crown Model | `102470267627424` | — | white Neon MeshPart, Transparency 1 in editor | white | **28.5 × 52.7 × 26.9 → 106 × 84 × 100** (28×53×27 → 106×84×100) | start y+39 → **drops 40** | **rotates 118°** | **0.1 s**, at t = 0.8 | Forge default outCubic | **0.7 → 1** | — | Forge MeshPart Start/End | "a 0.1 s mesh is an impact frame (it pops and is gone)." |
| torn swirl ring Model | `129778117978668` | — | white Neon MeshPart | white | **61 × 20 × 63 → 93 × 0.9 × 96** (flattens Y ×0.045 while widening ×1.5) | start y+9.5 → **drops 9.5** | **rotates 142°**; `MaxInitRot (0,360,0)` random Y | **1 s** life (timeline row reads 0.8 → 1.8), **Rate 5 × EmitDuration 0.3** (1–2 copies) | outCubic | **0.9 → 1** | — | Forge MeshPart, re-emit at Rate | "The 1 s ring is the follow-through that carries the energy outward." "Flattening the ring (Y ×0.045) turns a tall swirl into a ground shock disc, the same collapse trick as Water's Meshdown." Random rotation: "repeats never look identical." |
| beam `DecalMesh` cylinder | `137685697016553` | DecalMesh, 16-frame flipbook | part invisible | (decal colour not given; meshes white, pink from particles/decals) | scale **(0.13, 0.2, 0.13) → (0, 0.1, 0)**: width collapses to 0 | vertical pillar at orb | — | **1.3 → 2.3 (1 s)** | **`Mesh_Scale_Curve` bezier(.95,.05,.795,.035)**, strong ease-in | invisible | — | DecalMesh tween + flipbook | "the width stays nearly full for most of the duration, then **snaps to 0** at the end." "a beam should hold and then cut off. Easing out (shrinking early) would make it look weak." Scale animated via `SpecialMesh.Scale`, "That's why the End scale can be 0 on X/Z." |
| twisted cylinder | `106381405601872` | DecalMesh, 16-frame flipbook, **ZIndex 3** | part invisible | — | same curve as cylinder | same | — | 1.3 → 2.3 | same bezier(.95,.05,.795,.035) | invisible | — | same | same |
| torn shell Model (crumpled dome) | `71849885439764` | — | white Neon MeshPart | white | **58 × 63 × 54 → 121 × 11.6 × 125** (×2 wide, ×0.18 tall) | start y+31 → lower (pancakes) | **rotates 183°** | 1.3 → ~2.3 | outCubic | **0.9 → 1** | — | Forge MeshPart | "The blast pressure pushes down and out after the beam fires." |

Mesh-paired particles (explicitly paired with mesh layers): the beam pillar is "built from a mesh pillar with a scrolling or flipbook decal plus streak particles": `Flare296New` (9504165696, #FF5CDC, Speed 228.6, Drag 2, Squash 3→−3), `Spiked Spec` (12800351319, Lifetime 0.03, Rate 50 for 0.6 s), `Black Smoke 3` (15222191191, Brightness 5, size {0:0, .07:29.5, .19:54.8, 1:76}, life .3–.6) "a dark column that frames the bright pillar"; "the black smoke column against the white beam meshes".
Other mesh rules (§4): "The DecalMesh pattern: `Start`/`End` Parts each hold a `SpecialMesh` (FileMesh) plus a `Decal`. The Start decal has `FlipbookEnabled`, `FlipbookTextures` (16 ids), `Flipbook_Change_Duration` = EffectDuration, and `Color_Curve`/`Transparency_Curve` (outCubic)." "The MeshPart Start/End pattern (rings and shell): Neon white `MeshPart`s with Transparency 1, and Forge `Part_Transparency_Start` 0.7–0.9. Even the boldest ring peaks at 30% opacity." "The vertical drop: every ground ring's End is **lower** than its Start (9.5–40 studs)."

### 1.3 ShapeAndValue2 (fire meteor / pillar slam, orange)
3 mesh models, all decal-on-mesh. Impact at t = 1.0.

| model | mesh id | decal / texture | material | colour | Start → End | position / motion | rotation | duration | easing | part transp | decal transp | driven by | WHY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| shock column | **torus `7722530552`** | decal `108886089477305` (crescent ring) | part invisible (decal mesh) | Decal **hdr 1.96** | scale **(22.8, 23.5, 10.2) → (39.8, 118.75, 17.8)**: Y ×5 (23.5 → 118.75), X ×1.7 | **y +10.5** | — | **EffectDuration 0.6** (1.0 → 1.6) | — | — | — | decalMesh tween | "a torus stretched ×5 vertically becomes a tube of crescent streaks"; "a vertical shock column" |
| spike ring | **flat cone `7423457269`** | decal `18280512172` (thin ring) | invisible | Decal **hdr 3.9** | scale **(2.5, 1.06, 5.8) → (3.4, 7.8, 8.0)**: Y ×7.4, XZ ×1.4 | **y −3.5** | — | at 1.0 (duration not stated) | — | — | — | decalMesh tween | "a flat cone popping tall becomes erupting ground spikes" |
| air dome (`wind6`) | **`8501563708`** | decal `14277319792` (spiky radial) | invisible | **#C8C8C8 grey** | scale **(0.90, 0.78, 0.73) → (0.74, 1.28, 1.20)**; part sizes 20×23×23 → 17×38×37 | — | — | **Duration 0.1** (1.0 → 1.1) | **Cubic/Sine Out** | — | — | decalMesh tween | "a 0.1 s pressure flash" |

Rules: "**Primitive meshes stretched far out of proportion** (×5–×7 on one axis) become new shapes. A torus becomes a column, a flat cone becomes spikes." "**Decal color stays neutral** (hdr white or #C8C8C8 grey). Orange comes from particles, beams and the light." Principle 4: "Stretch primitive meshes ×5–×7 on one axis to invent shapes (torus → column, flat cone → spikes) and wrap them in a broken decal."
Rebuild: `decalMesh(torus 7722530552 + 108886089477305 hdr1.96, scaleY 23.5->118.75, .6s)`; `decalMesh(cone 7423457269 + 18280512172 hdr3.9, scaleY 1.06->7.8, y-3.5)`.

### 1.4 ShapeAndValuePractice (blue/orange comet + Explodie impact)
Inventory: Folder, 355 instances: **92 emitters, 40 Beams, 51 Folders, 12 MeshParts** (includes loose turntable copies identical to originals). 3 mesh models in Explodie. World coords, Explodie at y 130.5. **No EffectDuration** on meshes, so runtime default applies.

| model | mesh id | decal / texture | material | colour | Start → End size | position / motion | rotation | duration | easing | part transp | decal transp | driven by | WHY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| outer dome | `6351288405` | — | Neon, DoubleSided | **`#2268A5`** (mid-value blue) | **6.63 × 9.53 × 7.33 → 38.82 × 9.13 × 42.91** (**×5.9 wide, height held**) | y 133.04 → y 132.84 | rot (0, 180, 180) → (0, −76, 180): **+104° yaw** | runtime default | — | **0.6 → 1** | — | Forge MeshPart (EmitOnFinish → Explodie) | "A blue dome shell expanding outward and spinning. The blue is deliberately **dark** (`#2268A5` is mid-value), so even Neon at 0.6 does not blow out." |
| inner dome | `6351288405` | — | Neon | **`#FF5B1A`** | **4.96 × 7.13 × 5.48 → 29.05 × 6.84 × 32.11** (×0.75 of outer) | y 131.84 → y 131.69 (**1.2 studs lower** than outer) | same **104° yaw** | default | — | **0.6 → 1** | — | same | "An orange shell **nested inside** the blue one, at ×0.75 size and 1.2 studs lower. You see orange through blue, a two-tone shell." |
| shockwave | `9729834399` (+ **TextureID 9729834609**) | **two Decals `10423614733` on Top and Bottom**, ZIndex 0 | part invisible | Decal **Color3 HDR 1.176** | **13.5 × 1.49 × 13.5 → 43.48 × 10.29 × 43.48** (**×3.2 wide, ×6.9 taller**) | y 131.21 → y 129.81 (**drops 1.4 studs**) | rot y 180 → rot y −94: **+86° yaw** | default | — | part stays invisible | **0.8 → 1 (Bottom decal)** | Forge decal-on-mesh | "A ground shock ring that rises into a wall as it widens. The decal on both faces is visible from above and below. HDR 1.176 adds a slight glow." |

Timeline row: "+0 → ? | three mesh models (no EffectDuration, so the runtime default applies) | Dome shells and a shockwave ring expand and fade from 0.6 (domes) or 0.8 (decal) to 1." Capture: "0.45 s: a translucent blue dome shell with falling specks". Mesh rule: "**The domes rotate while they scale**: 104° and 86° over the tween. A scaling-only shell looks like a balloon. Adding yaw makes the texture sweep, which reads as energy." Paired particles: orange `ZOffset 0.001` particles sit inside blue like the inner dome ("Colour temperature in depth: orange sits **inside**, as the inner dome and the ZOffset-0.001 particles, wrapped by a cooler blue outside"); "mid-value smoke and shell (`#2268A5`, `#3F3F3F`)" share the 0.2–0.45 s value band.
Rebuild: "meshes: blue dome #2268A5 Neon 0.6->1 x5.9 +104 yaw; orange dome inside x0.75; decal shockwave x3.2 wide x6.9 tall +86 yaw".

### 1.5 StarStruck (pentagram of 5 strokes)
Inventory: 1,222 instances; 5 lines; per line **132 emitters** (66 origin + 66 end), **16 Start/End mesh models**, 4 beams. Totals: 660 emitters, **80 mesh models (+1 Whirlwind)**, 28 beams, 10 disabled Highlights. All mesh models: **EmitCount 1, `#ConstantVFX`, outCubic CFrame/Size curves `bezier(.215,.61,.355,1)`, Part_Transparency_End 1**. Line delays D = 0, 0.15, 0.30, 0.45, 0.60 **baked onto every mesh model** (`StarStruckLineN@EmitDelay`). Meshes pivot = boom × CFrame(15.48, 0, 0) × rotZ(+90°); **mesh-local −Y = forward along the stroke**; `d = 15.48 − local Y` = forward distance from impact origin.

| # | model | mesh / decal | material / colour | Start → End size (d) | rot delta + spin | dur | part transp | decal transp | band | role / WHY |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Spin2 (orange) | MeshPart `5922911630` (flat twisted ring, MeshSize 6.6×1×6.3), DoubleSided | **#FF8D60 Neon** | **31×17×31 → 12×54×12** (cross ×0.39, length ×3.1); **d 10 → 37** (forward) | Y −90 → +30 (**+120°**), **RotSpeed 5 → 0.3**, random init Y 0–360 | **0.2** | **0 → 1 linear** | — | hot | "the hot **drill**: a wide short ring stretches into a long thin tube while it twists, so it reads as a spiral bore shot down the line." |
| 2 | Spin2 (blue) | `5922911630`, single-sided | **#6A85FF Neon** | **21×16×21 → 10×53×10**; d 9 → 35 | **+165°**, same spin | **0.4** | **0 → 1 linear** | — | body | "a cooler, thinner, 2x longer copy **inside** the orange one. It leaves a blue tail after the orange drill dies." |
| 3 | Spin2 (white) | `5922911630` | **#FFFFFF Neon** | **15×59×15 → 31×14×31**; **d 32 → 12 (backward)** | **−45°**, same spin | **1.0** | **0.95 → 1** | — | residue | "the reverse of the drill: a long tube collapsing back into a ring at the origin. A faint recoil/residue." |
| 4 | Model (blue cone) | `113322248153294` (dome/cone, 196×79×196), DoubleSided | **#6078FF Neon** | **42×20×42 → 5.6×22×5.6** (cross ×0.13); d 11 → 30 | **180° flip**, Spread (10,10) | **0.2** | **0 → 1 outCubic** | — | hot | "a funnel that **pinches** to a spike while flying forward. It sells direction in 12 frames." |
| 5 | Model (grey disc) | `113322248153294` | **#A3A2A5 Neon** (default grey) | **54×11×54 → 1.7×2.7×1.7** (×0.03); d 15 → 20 | 180°, Spread 10 | **1.0** | **0.9 → 1** | — | residue | "a huge faint plate **imploding** to a point. Mid-value glow (grey Neon), so it never competes with the core." |
| 6 | Model (black shell) | `74181482131152` (rounded shell, 49×42×50), DoubleSided | **#000000 Neon** | **14×6×15 → 44×17×46** (×3.1); **d 18 → 12.5** (back) | 180° | **0.2–0.5 random** (NumberRange) | **0.6 → 1** | — | hot | "a **dark expanding mass** behind the bright cones. Value contrast in 3D. The random duration keeps 5 strokes from fading in lockstep." |
| 7 | Wind (decal) | SpecialMesh `122638957149603`, **scale negative (−0.018, −0.011, −0.018) → (−0.249, −0.261, −0.249)**, **Offset Y .21 → −5.23**; Decal `84938636872942` **Face Right** | Decal Color3 **(21.8, 21.8, 21.8)** HDR | **×14 cross, ×24 length**; d 23 → 18 | **−45°** | **0.2** | **part 1 → 1** | **0.8 → 1** | hot | "a wind ring. A negative scale turns the mesh inside out, so the decal reads from the inside. A Color3 of 21.8 makes a decal at 80 % transparency still bloom white." |
| 8 | Wind (ring) | MeshPart `95063569401865` (flat ring, 50×5.9×50), DoubleSided | **#A3A2A5 Neon** | **3.8×7.5×3.8 → 28×0.8×28** (×7.4 cross, ×0.1 length); d 21.5 → 18 | – | **0.2** | **0.7 → 1** | — | hot | "a **sonic-boom ring** perpendicular to the stroke. A tall needle flattens into a wide disc." |
| 9 | Wind (decal 2) | SpecialMesh `103992871225921`, **scale (−0.001, −0.015) → (−0.271, −0.114)**, **Offset Y 0 → −8.14**; Decal `74266965397559` | Decal Color3 **21.8** | **×270 cross, ×7.6 length**; d 21 → 20 | **−135°** | **1.0** | (1 → 1) | **0.7 → 1** | residue | "a slow wind swirl that grows from a point. The 1 s residue." |
| 10 | Wind (needle) | `95063569401865` | **#A3A2A5 Neon** | **2.9×37×2.9 → 22×1.1×22**; **d 39 → 16 (backward)** | Spread (5,5) | **0.2** | **0.7 → 1** | — | hot | "a long speed-line needle **snapping back** into a ring at the origin." |
| 11 | W | `87273433428492` (wide swirl shell 44×14×50), DoubleSided | **#A3A2A5 Neon** | **20×8×22.5 → 58×71×65** (×2.9 cross, ×8.9 length); d 10 → 25 | Y +50 → −90 (**−140°**) | **1.0** | **0.5 → 1** | — | residue/body | "a big grey twisting envelope around the whole stroke. It is the mid-value 'body' of the mesh tunnel." |
| 12 | W2Decal | SpecialMesh `8501563708`, **scale (0.92, 1.37, 1.33) → (2.81, 0.23, 0.22)**; Decal `9581481497` **Face Top** | Decal Color3 **(0.35, 0.47, 10.0)**, overbright blue only | **long ×3.1, cross ×0.17**; d 23 → 34 | **~+40°** | **0.5** | (1) | **0 → 1 (default start)** | body | "a **stretched blue slash** that gets longer and thinner. The B channel at 10 gives a saturated electric blue without white-out." |
| 13 | W3Decal | same mesh `8501563708` + decal `9581481497` | Decal Color3 **(3.7, 3.7, 3.9)** near-white HDR | **long ×1.6, cross ×5.4**; d 22 → 47 | **+85°** | **0.7** | (1) | **0.8 → 1** | body | "the inverse of W2: a thin streak that **fattens** into a puff downstream." Carries 2 disabled Highlights (red fill .5, white outline, AlwaysOnTop): "an authoring aid to see the invisible part in the editor, not a runtime layer". |
| 14 | W4 | `4681227436` (swirl, 11×8.7×11), DoubleSided | **#FFFFFF Neon** | **31×26 → 57×48** (×1.8); d −1.5 → 27 | Y flip, **RotSpeed 10** | **2.0** | **0.963 → 1** | — | residue | "barely visible long spin. The final residue that keeps the line alive." |
| 15 | W5 | `4681227436` | **#FFFFFF Neon** | **20×8 → 65×42** (×3.3/×5.4); **d 38 → 14 (backward)** | upside-down flip, **RotSpeed 10**, Spread 5 | **0.5** | **0.9 → 1** | — | body | "a swirl rushing back toward the origin while it grows." |
| 16 | Spin (black decal) | SpecialMesh `136867373491158`, **scale (0.9, 3.4) → (5.65, 15.3)**; Decal `13530571563` | **Decal Color3 #000000** | **×6.3 cross, ×4.5 length**; **d 48 → 27 (backward)** | **RotSpeed 3** | **0.7** | (1) | **0 → 1 (default)** | body | "a **black spinning swirl**: the dark twin of the bright tunnel, travelling the opposite way." |
| + | Whirlwind (Line 1 only) | invisible Part (Part_Transparency 1 → 1) carrying 4+4 beams (124753331461910 / 92479326699673, #FF7A21, LE .6, Br 10) | — | **Part 3.4 → 0.64** | **−165°** | 1.0 (beams 0.2) | 1 → 1 | — | — | "an orange 4-arm spiral burst on the first stroke only. It is the 'opening flourish'." 4 beams fan at 45° from hub, CurveSize ±10, TexSpeed −15 / −1. |

Easing: "all CFrame/Size are outCubic. The hot spiral meshes fade **linearly** (Part_Transparency_Curve linear) while their shape eases out... The rest fade outCubic (mostly gone early, long faint tail)."
Mesh timeline: "D + 0 | 16 mesh models | fire together. The 0.2 s hot neon cones/rings and the 0.4–0.7 s decal streaks and dark swirls give way to 1–2 s faint residue." End at 0.6 + 2.0 = **2.6 s** (W4 2 s mesh residue); destroy at about 2.7 s.
Rebuild (mesh part): "clone Start, set Transparency = Part_Transparency_Start or 0 (or Decal.Transparency = Decal@Transparency_Start or 0 and part = 1), random yaw in [MinInitRot, MaxInitRot], tween CFrame/Size (and SpecialMesh.Scale/Offset) to End with outCubic, Transparency with Part_Transparency_Curve, RotSpeed lerp Start->End about local Y, Duration = EffectDuration (random if NumberRange)". Checklist: "keep the HDR decal Color3 values; keep the negative SpecialMesh scales".

### 1.6 Startup (projectile wind-up, green + orange accent)
5 mesh model rows (6 mesh instances: dome ×2 per Bwar variant).

| model | mesh id | decal / texture | material | colour | Start → End | position / motion | rotation | duration | easing | part transp | decal transp | driven by | WHY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wind ring | `6351288405` (torn wind ring) | — | Neon | **#A3A2A5 / #A2A2A2** (meshes) | **5.7 × 3.7 × 6.3 → 24.7 × 15.2 × 27.3** (5.7 → 24.7 wide) | **Y −1** | **rot 135 → −30** ("flips orientation") | **0.2** (0–0.2) | — | **0.93 → 1** | — | Forge tween | translucent ring after the funnel |
| funnel | `125349505454888` + **TextureID `108085242936725`** (texture on MeshPart) | MeshPart TextureID | Neon (meshes #A3A2A5/#A2A2A2) | grey | **5 × 0.43 × 5 → 27 × 2.5 × 27** (5→27 wide, 0.43→2.5 tall) | — | **rot 135 → 0** (rotates 135°) | **0.15** (0–0.15, 9 frames) | — | **0.2 → 1** | — | Forge tween | "the boldest mesh, alive for 9 frames"; "solid shapes are only allowed for a handful of frames. They give the impact silhouette, then hand over to translucent rings." |
| wavy ring | `7430299023` | — | Neon | grey | **8 × 1.1 × 7.3 → 20 × 5.4 × 18.4** (8→20 wide) | + **`MeshEmitter` JSON wobble**: CFrame keyframes ping-pong (**Sine Out ↔ Linear In**) every **~0.25 s** | **rot −135 → 60** | **1.0** | Sine Out ↔ Linear In keyframes | **0.9 → 1** | — | Forge tween + JSON CFrame keyframes | wobble |
| dome ×2 (`Bwar`) | SpecialMesh `8501563708` | decal `15249897265` (swirl) | part invisible | Decal **hdr(10,10,10)** (HDR 10×) | scale **(0.41, 0.10, 0.10) → (0.37, 0.51, 0.50)**: flat lens (Y 0.1) → wide dome (Y 0.5) | **Y −3.3** (moves down) | — | **0.2** | — | (invisible) | **0.8 → 1** (`Transparency_Start 0.8 → End 1`) | decalMesh tween | "HDR makes even 20% opacity read as a bright energy swirl, and the low opacity keeps it from hiding the character." "The dome flattens into a lens and then opens. That's air being pushed out." |
| dome ×2 (`Bwar2`) | same `8501563708` + `15249897265` hdr 10 | same | invisible | hdr 10 | scale **(0.56, 0.10, 0.10) → (0.18, 0.33, 0.32)** | **Y −10** | — | **0.2** | — | — | **0.8 → 1** | same | "Two dome copies at different scales and drop distances give a nested, parallax look." |

Paired: the meshes sit with the CenterWinds 14-emitter radial pop (Lifetime 0.1, shared size curve `0 → 0.44@7% → 3.6`), "the wind rings and dome flatten outward" after "the central white/green flash pops at frame 1". `SpinModel` (Bezier carrier, spins **700° in 1 s**, spin speed outCubic) is a model spin, not a mesh shape.
Mesh rules (§4): "**Rotation deltas are large** (135°–195° in 0.15–0.2 s). The rotation itself is motion blur." "Both domes start as **thin lenses** (two axes at 0.1) and open up: a pressure wave." Colour: "Meshes are #A3A2A5 / #A2A2A2 Neon. Decals are hdr(10,10,10) white." Principles 6–7: "**Solid meshes only for ≤0.15 s;** otherwise opacity stays at 0.07–0.2." "**Big rotation deltas (135–195°)** within short mesh lifetimes act as motion blur."
Rebuild: `meshEmit(125349505454888, 5x.43x5 r135 -> 27x2.5x27 r0, .15s, transp .2->1)`; `meshEmit(6351288405, 5.7x3.7x6.3 r135 -> 24.7x15.2x27.3 r-30, .2s, transp .93->1)`; `decalMeshEmit(8501563708 + decal 15249897265 hdr10, lens -> dome, .2s, decal .8->1, y -3.3) -- and a smaller, deeper twin`.

### 1.7 Water kit (WaterPractice, VFX1, VFX2, BALLVFX)
VFX1 mesh layers. **All meshes are emitted as mesh particles (PartIcle `Configuration`), not tweened once.** Everything fires at t = 0 (EmitDelay 0).

| mesh layer | id / shape | material / colour | lifetime | size curve X/Y/Z | position / motion | rotation | transparency | driven by | role / WHY |
|---|---|---|---|---|---|---|---|---|---|
| `Meshdown` | `7430299023`, thin wavy tilted ring | **#A2A2A2 Neon** | **0.6** | **XZ 6.5 → 21.6** linear-ish; **Y 15.6 → 4.5 by 19% → 3.3** (rebuild: sx {6.5, 21.6}, sy {15.6, 4.5@0.19, 3.3}) | **rise = 0.3** | **rotSpeedY {0, 102@0.4, 149}** (accelerating spin) | **1 → 0.825 (@0.17) → 1** | PartIcle mesh particle | "the column-to-disc collapse that sells the splash shape"; "Meshdown grows XZ ×3.3 while Y shrinks ×4.7. A column that collapses into a disc is a splash crown in two keyframes. Uniform `Size*k` tweens can't do this." |
| `redmesh2` | `12070899434`, open band ring | white | **1.0** | **XZ 0.26 → 22 by 39% → 29**; **Y const 2.7** | — | — | **0.973 → 0.98 → 0.995** | PartIcle | "a barely-there sheen ring"; "an almost invisible expanding ring ... that adds a sheen" |
| `wind` | `8089863097`, vertical hoop | **white Neon** | **0.05** | **X 10 → 1.8** (rebuild: sx {10, 2.7@0.06, 1.85}); **YZ 2.3 → 18.8** | — | — | **0 → 0.988** | PartIcle | "a flat disc slams out ... This is the impact frame." "It's the only fully opaque mesh, and it exists for a single frame." "an impact needs one frame of solid, high-contrast shape. Any longer and it reads as a solid object, not energy." |
| `BrightFrontWind` ×2 | `7211026250`, torn swirl ribbon | **#8D8C8B, Brightness 0.4** | **0.4–1.0** | **XZ 0.15 → 15.4 by 20% → 19** (env ±4); **Y 0 → 7.3 → 8.6** | — | **random RotY 0..360**, **RotSpeedY 135 → 63** (decelerating); `EmitCount=2` | **0.9 → 1** | PartIcle | "wind spin-out"; "torn wind ribbons spin out with decelerating spin" |
| `ater2` / `ater3` | `117825344749393` / `128408217404396`, cone / twist | **#2C76FF / #2A6AC4, Brightness 2.5–3.5** | **0.5–0.6** | **XZ 0.15–0.23 → 0.3–0.65** | — | **RotY random, RotSpeed up to 287°/s** | **1 → 0 → 0.97** | PartIcle + **16-frame decal flipbook on a mesh** (`MeshFlipbooks` 1..16) | "the mesh gives a 3D shape and the 16 decals animate the water surface on it. It's a 3D flipbook." |
| `wind6` | `8501563708` dome + decal `14277319792` (spiky radial) | **white (0.1 s) then #286CFF (0.6 s)** | **0.1 / 0.6** | **YZ 0.22 → 0.71 / 0 → 0.99** | — | — | **0 → 1** | PartIcle decal mesh | "a white flash dome followed by a blue dome that lingers" |

Paired particles: VFX1 timeline puts `wind` mesh (0–0.05) with `SCREENEFFECT` ImageLabel (#559CFF, 8×8, 0.15 s, peak transparency 0.58); "The mesh provides **volume and motion direction** (a perspective-correct ring, a spinning ribbon), while particles provide the color and detail." Flipbook water sheets (`Images/42`, `waterflipbook` #277AFF Brightness 10) carry the splash animation.
WaterPractice: a spinning model (`SpinRotation (0,360,0)`, 3 s) carries an orb of glow, ripple and lens flare (no mesh numbers given).
VFX2: same kit scaled ~2.5× ("multiply size, speed and acceleration together (VFX2 uses about ×1.6 speed, ×1.6 gravity and ×2.5–3 sizes). This is `u4_effects.ScaleParticles`."); adds bubble pop, big ring wave, one-frame flash `14` Lifetime 0.1 (mesh status not stated).
Rebuild: `meshParticle(7430299023, { life = 0.6, sx = {6.5, 21.6}, sy = {15.6, 4.5@0.19, 3.3}, rotSpeedY = {0, 102@0.4, 149}, transp = {1, 0.825@0.17, 1}, color = "#A2A2A2", material = Neon, rise = 0.3 })`; `meshParticle(8089863097, { life = 0.05, sx = {10, 2.7@0.06, 1.85}, syz = {2.3, 18.8}, transp = {0, 0.988} }) -- impact frame`; `meshParticle(7211026250, { count = 2, rotY = {0,360}, life = {0.4,1}, sxz = {0.15, 15.4@0.2, 19}, transp = {0.9, 1}, rotSpeedY = {135, 63} })`.

### 1.8 Wind_Smoke_OS
"**No meshes.** This is the pure particle reference for **lit residue**. Pair it with mesh wind rings (see Startup/Water) when the effect needs a perspective ring." Particle count: Smoke 8 textures × 2 (warm/grey) + 3 Transparenct Blast + Wind5/24/44, Blast 5, Drawn Crescent + grains. Only mesh-relevant content is that pairing note.

### 1.9 Up_Down
"There are **no meshes.** The ring that an old-style effect would build from a tweened torus mesh is made of particles spawned in a broken ring of tangential emitters. That gives a hand-drawn, uneven ring with internal value variation that no single mesh provides." 181 ParticleEmitters, 2 beams. Principle 3: "Build rings from tangential emitters around a broken circle, not from a ring mesh." (6 parts 4 × 0.001 × 4 at radius 6.2–7.3, angles 89°, −5°, −48°, 41°, 138°, 178°; quadrant 178°–312° empty; Disc ShapePartial 0.5.)

### 1.10 arrow (Windup → Shoot → Rain)
Inventory: Folder of 558 instances: **253 ParticleEmitters, 82 Parts, 52 SpecialMesh+Decal pairs, 12 Trails, 33 Models, 1 MeshPart**. One mesh, **SpecialMesh `8501563708`** (cylindrical band/shockwave ring, axis along mesh X), "appears 52 times". Parts rotated `(0, 180, −90)`, so mesh-X is world-up and **Scale.X = band height**. Texture is a Decal on the invisible Part (**Part_Transparency 1 → 1**); only Decal transparency animates. **Scales negative on all three axes** ("inverts the mesh so the decal draws on the inner wall facing the camera across the ring"). Re-instancing: Windup.GroundMeshes = Rain.TopMesh ×1.28 = Rain.BottomMesh ×1.7.
Curves: **Mesh_Scale outCubic, Part_CFrame outCubic, Part_Size `out` = cubic-bezier(0, 0, .58, 1)** ("gentler than the scale curve. So the ring footprint and the band thickness ease differently").
Re-emission: Windup Chargeup 6 ring models `#ConstantVFX`, **Rate 5–6 for EmitDuration 1.4**, each re-emits ~7× with random yaw **`MaxInitRot (360,0,0)`**, each copy lives 0.45–1 s ("the rings **pulse**"). Mesh summary: "ConstantVFX + Rate 5–10 + EmitDuration 1.4 + `MaxInitRot (360,0,0)` makes ~7–14 overlapping ring copies per model at random yaw."

A. Pulsing HDR ring stack (Windup.GroundMeshes; Rain.Top/Bottom):

| # | dur | decal tex | Decal.Color3 | decal transp | Start → End (Scale, Y offset, twist) | WHY / read |
|---|---|---|---|---|---|---|
| 1 | 0.45 | `14101024770` | **(21.78, 21.78, 21.78)** | .8 → 1 | (0,0,0) → (−.155, −.387, −.375), same CFrame | "**grows from nothing**" |
| 2 | 0.7 | `14261953171` | (21.78)³ | .8 → 1 | (−.053, −.303, −.293) @y −1.6 → (−.394, −.733, −.709) @y +3.3, **yaw 180 → 15 (165° twist)** | "band gets 7.4× taller and 2.4× wider" |
| 3 | 1.0 | `88983666349740` | **(1.96)³** | .6 → 1 | ~0 @y .8 → (−.207, −.687, −.665) @y .5 | "flat wide disc" |
| 4 | 1.0 | `88983666349740` | **(0.40, 1.00, 0.63)** | (default) → 1 | (−.053…) @y −1.1 → (−.378, −.571, −.552) @y +1.85, 165° twist | tinted |
| 5 | 0.5 | `88983666349740` | **(0.80, 3.92, 0.78)** | → 1 | @y −2.3 → (−.322, −.486, −.47) @y +.2, 165° twist | "**green-only overbright**: a saturated glow that doesn't wash to white" |
| 6 | 0.45 | `88983666349740` | (1.96)³ | .7 → 1 | ~0 → (−.222, −.553, −.534) | |
| Rain.Top +7 | 0.4 | `88983666349740` | **(0,0,0)** | → 1 | ~0 → (−.396, −.988, −.955), **yaw −15, Spread (10,10)** | black band |
| Rain.Top +8 | 0.4 | `88983666349740` | **(0,0,0)** | .4 → 1 | @y 13.8 → (−.695, −.988, −.955) @y 27.9 | "a black band rising 14 studs" |
| Rain.Bottom pillar ×3 | 0.6 | `15190416756` | (21.78)³ / (0,0,0) / (0.40, 1.96, 0.63) | .85 / .4 / → 1 | Start @y −10.6…−16 → End @y 11.6…22.1, sizes **4.6–6.6 → 35–50 wide**, **Part_RotSpeed −10** | "**a ring column shooting from under the floor up to the sky**" |

WHY HDR: "`Color3` > 1 on a Decal multiplies the texture past white. At 21.78 even a 0.8-transparent decal on a dark texture region blooms. At 1.96 it is 'bright but textured'. ... A black copy (0,0,0) of the same mesh and texture gives the dark band. One texture yields white-hot, tinted, green-HDR and black layers just by Color3."

F. Muzzle shells (Shoot.ShootMesh), same mesh `8501563708`, **Decal Face=Top**; all three: **`Mesh_StartTransparency .98`, `Part_Transparency .98 → 1`, `Flipbook = true`, `*_TweenParams` Sine/Cubic Out** (EasyMeshEmit dialect). Fire ~0.6–1.4 s along the 30° launch line.

| model | dur | decal | Color3 | Start → End scale | motion | rotation | WHY |
|---|---|---|---|---|---|---|---|
| ImpactMeshNW | **0.2** | `9572542664` | **(6.10)³** | **(.208, .312, .317) → (1.152, .119, .12)**: stretches 5.5× long while pinching 2.6× thin | **21 studs forward / 12 up** (exactly the 30° launch line) | — | "the cone is thrown *along* the shot and elongates, so it reads as recoil or air being punched. A ring expanding in place would read as an explosion." |
| ImpactMeshBlue | **0.2** | `9572542664` | **(1.08, 1.37, 6.10)** blue-HDR | **(.094, .285, .29) → (1.268, .106, .107)** | **17 forward / 8 up** | — | same |
| ShockwaveWind | **0.4 (Duration .67)** | `9622368924` | "extreme overbright", blue-weighted (value not given) | **(.822, .171, .143) wide flat → (.267, .342, .381) compact** | **9.6 forward / 5.5 up** | **rot (−48, −129, −132) → (−28, 106, −34)** | same |

Other: the only MeshPart is a static prop (**81511712010328, Neon #3FA561, 4.97 × 0.47 × 1.01**, stuck-in-ground arrow of `Windup.Arrow`, rot z −90, 1.4 studs above hit point). "**There is no arrow mesh on the projectile.** ... At 37.5 studs in 0.23 s (~163 studs/s), a mesh arrow would be a 1-frame blur anyway. The trail *is* the shape." `StartSwirlTrail` uses a Forge Start/End carrier part (0.8 cube) **+11.85 Y in 0.4 s (Part_CFrame outCubic)**, **Part_RotSpeed 40 → 0**, `MaxInitRot (1,0,0)`, `SpreadAngle (5,5,0)` that drags 4 trail pairs at r 7–10 (mesh-emit machinery driving trails; no visible mesh).
Mesh summary (§4): "**Start scale 0 or near 0** for the burst rings, so they grow from a point. **Start below the floor + 165° yaw twist** for the rising bands." "Durations are short: 0.2–1 s. Nothing in the mesh layer outlives the particles." Rain particle pairing: ground cracks (2.5 s) outlast meshes.

### 1.11 spin (whirlwind)
Inventory: 607 instances: **416 ParticleEmitters, 40 MeshParts, 40 Beams**, 27 Models, 8 Motor6Ds, 3 Trails. Mesh layers: 3 wind shells + 18 working Lotus models (3 rings × 6) + 2 dead Lotus1 leftovers (Start only, no End, `dur=1`: skip).

Wind meshes (`Meshes`):

| model | mesh | material / colour | Start (size @ offset) | End | scale | rise | time | spin | transparency | WHY |
|---|---|---|---|---|---|---|---|---|---|---|
| SpinWind | `113793875136271` (wind shell) | white Neon (#FFFFFF/#F8F8F8) | **39.6 × 8.06 × 35.5 @ (−.59, −2.23, 1.78)** | **47.7 × 18.9 × 42.8 @ (−.38, 0, .26)** | **×1.2 wide, ×2.35 tall** | **+2.2** | **0.325 s outCubic** (Mesh_Scale, Size, CFrame) | **Part_RotSpeed 9 → 0 outCubic (RotSpeed_Curve .39,.575,.565,1)** | **.95 → 1 outCubic** | fast burst; stretches mostly vertically |
| Spinnywind | `4681227436` (classic swirl/tornado shell), DoubleSided | white Neon | **22.7 × 10.6 × 22.7 @ (.57, −2.14, −.11)** | **49 × 15.8 × 47.4 @ (0, .43, 0)** | **×2.16 wide, ×1.5 tall** | **+2.6** | **0.62 s**; Speed 1 → .7 over the first 0.155 s | **RotSpeed 15 → 0** | **.9 → 1, curve bezier(.321,1.2,.747,1.006): overshoot** | "the shell flashes nearly invisible early, settles back, then fades" |
| Spinnywind_A | `4681227436` | white Neon | **17 × 7.9 × 17** | **36.8 × 11.9 × 35.6** | ×2.16 / ×1.5 | +2.6 | **1.5 s** | **RotSpeed 3** | **.92 → 1**, same overshoot | "the residue copy" |

Shared: `MaxInitRot = (0,1,0)` random initial yaw per emit; `SpreadAngle (0,90,0)` on the swirls adds up to 90° extra random yaw. All Starts ~2.2 studs below End and below root ("the shells rise *out of* the spin plane"). "No decal-on-mesh here. These are plain Neon white MeshParts driven by `Part_Transparency`. Color comes entirely from the particle and beam layers beneath them." WHY (§3C): "They are a **sheen, not a shape**: at that transparency the white only lifts value where the shells overlap the colored layers." "three shells, not one, with **different durations (0.33 / 0.62 / 1.5 s) and spin rates (9 / 15 / 3)**. The eye sees a fast burst, a mid swirl, then a slow ghost. The fastest shell stretches mostly **vertically** (×2.35) while the swirls stretch horizontally (×2.16), so the silhouettes diverge as they grow."

Lotus ground blooms:

| ring | count | radius | Start width | delay | mesh / texture | Start → End | rise | time | transparency | easing | driven by |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G2 inner | 6 | r ≈ 7.3 | 4.2 | **0** | MeshPart `117547468732069` with **TextureID `108137537040363`** | **×1.8 on X/Z, Y ×2.2** | **0.6–1.05** (0.63–1.05) studs, Start below y 0 | **2 s** | **Part_Transparency 0 → 1** | all outCubic | `#ConstantVFX`, **Rate 1** (emits once in 2 s window) |
| G1 middle | 6 | r ≈ 10 | 5.23 | **+0.2 s** | same | same | same | 2 s | 0 → 1 | outCubic | same |
| G3 outer | 6 | r ≈ 13.5 | 7.04 | **0** | same | same | same | 2 s | 0 → 1 | outCubic | same |

Yaws vary in **15° steps (−165…135)**. "half-transparent by about t = 0.4 s"; last lotus transparent at 2.2 s. WHY: "This is the one place in the effect where a texture sits directly on a mesh, because the lotus is a modelled, painted prop rather than a VFX shell." "Size grows with radius, so perspective-like scaling pushes the eye outward." Middle ring delay: "so the rings read as a ripple (inner + outer first, then the gap fills)". The bloom "emerges *through* the ground". **Paired particles**: each lotus `Start.Start` attachment bursts its own **16-emitter stack** (Fir ×7, debris, Star, Petal, linesup ×2, Extra) at **Speed 1–10, Spread 50, default Top direction, no acceleration**, sizes ×1.2 middle, ×1.35 outer: "The bloom pops with the same vocabulary as the spin, which ties the ground layer to the body."
Rebuild: `for _, m in fx.Meshes:GetChildren() do forge.emitMesh(m) end -- clone Start, tween to End, RotSpeed decays, random yaw`; lotus rings `task.delay(ring:GetAttribute("EmitDelay") or 0, ...)`, `if lotus:FindFirstChild("End") then forge.emitMesh(lotus) ; forge.emitAll(lotus.Start) end`. Key numbers: "Lotus rings r 7.3/10/13.5 with the middle ring +0.2 s, ×1.8 bloom over 2 s. Wind shells 0.325/0.62/1.5 s."

---

## 2. Cross-breakdown analysis

### 2.1 Mesh layers vs particle emitters, and what carries the read

| effect | mesh layers | particle emitters | beams | who carries the read |
|---|---|---|---|---|
| Dash | 4 mesh models (6 MeshParts + 2 SpecialMeshes); 3 of them ConstantVFX at Rate 5 | 47 | 16 | **Meshes carry the speed read** (world-anchored rings stamped at 5/s; spacing = velocity). Beams carry the wake. Particles carry the small saturated fire/speed-line accent and dust. Value envelope "wind, sheath, rings" is pale, low-contrast. |
| MeshFlipSUCCESS | 7 (2 orb DecalMesh, spike crown, torn swirl ring, cylinder, twisted cylinder, torn shell) | ~13 named (lightning ×2, specs + black twin, triangles, galaxy smoke + twin, fog, wave blur, flare, spiked spec, glow, black smoke) | 0 | **Meshes carry the shapes** (orb, ring slam, beam pillar, shell collapse). Hue comes from HDR decals + particles; "Meshes are white Neon: no hue, only shape." Particles = lightning strobes, specs, streaks, black smoke framing. |
| ShapeAndValue2 | 3 decal meshes | many (20 flares, debris ×5 + black twins, fire ×3, ground, smoke, fog) | 4 pillar beams per side | **Beams + particles carry it**; meshes are support (column, ground spikes, 0.1 s air dome) with neutral decal colour. |
| ShapeAndValuePractice | 3 (outer dome, inner dome, shockwave) | 92 total in folder (incl. loose copies) | 40 | **Particles carry it** (star frame, core, rings); meshes carry the 0.2–0.45 s mid-value "mass/shell" band and the warm-inside/cool-outside two-tone. |
| StarStruck | **16 per stroke** (80 + Whirlwind) | 132 per stroke (660) | 4 per stroke (28) | Particles carry the impacts (vertex pops); **the mesh tunnel carries the stroke's direction, speed and residue** ("the part to copy"); beams draw the star outline. |
| Startup | 5 rows / 6 meshes | 14 CenterWinds + head ~4 | 0 (3 trails) | Particles carry frame-1 pop; meshes carry the 0.15–0.2 s silhouette (funnel at 0.2 transparency) and the outward push (rings, lens→dome); trails carry the projectiles. |
| Water VFX1 | 6 mesh-particle types (7–8 instances incl. ×2 duplicates) | ~15+ | 0 | **Particles/flipbooks carry colour and detail**; "The mesh provides volume and motion direction"; meshes are translucent (peak opacity 2–18%) except the 0.05 s slam. |
| Wind_Smoke_OS | 0 | ~20 | 0 | particles only |
| Up_Down | 0 | 181 | 2 | particles only (ring built from tangential emitters instead of a mesh) |
| arrow | 52 SpecialMesh+Decal pairs (≈26 Start/End ring models over 3 phases; 6 Windup ring models + Top +7/+8 + Bottom pillar ×3 + 3 muzzle shells listed) + 1 prop MeshPart | 253 | 0 (12 trails) | Particles + trails carry projectiles and impacts; **meshes carry the pulsing charge rings, the rising pillar and muzzle recoil**. "Nothing in the mesh layer outlives the particles." |
| spin | 3 wind shells + 18 lotuses (40 MeshParts) | 416 | 40 | **Particles + beams carry the whirl**; wind meshes are a ≥90%-transparent sheen; lotus meshes carry the ground layer (each paired with its own 16-emitter burst). |

Pattern: in mesh-heavy pieces (Dash, MeshFlip, StarStruck) meshes carry shape, direction and residue while particles carry hue, sparkle and the impact frame. In particle-heavy pieces (SVP, Water, spin, SV2) meshes are translucent volume, sheen or a single shell band. Two pieces (Up_Down, Wind_Smoke) deliberately use no meshes. Up_Down says a particle ring beats a torus mesh for hand-drawn unevenness.

### 2.2 Layer-count / time-band structure
- **StarStruck:** "About 16 mesh layers per hit, not one. Three bands": **hot (0.2 s, fully opaque at the start)**: orange drill, blue cone, black shell, two rings (Wind ring, Wind needle), wind decal; **body (0.4–0.7 s)**: blue drill, W2/W3 decal streaks, black Spin, W5; **residue (1–2 s, starting at 0.9–0.96 transparency)**: white drill, grey disc, wind decal 2, W, W4. Principle 4: "Mesh VFX = about 15 layers in 3 time bands (0.2 / 0.5 / 1–2 s), not one ring. Hot layers start opaque. Residue layers start at 0.9–0.96 transparency and live 5–10x longer." Push-pull: "About 8 layers travel forward ... and about 7 travel backward or implode."
- **spin:** 3 shells at **0.325 / 0.62 / 1.5 s** with spin rates **9 / 15 / 3** (fast burst, mid swirl, slow ghost) + lotus rings over 2 s with middle ring +0.2 s.
- **MeshFlip:** beats **0 / 0.8 / 1.3 s**; at 0.8 a **0.1 s** impact-frame mesh plus a **1 s** follow-through ring fire together ("0.1 s mesh = impact frame; 1 s mesh = follow-through. Fire both together.").
- **Dash:** 0.1 (implode) / 0.3 (ring) / 0.4 (swirl) at Rate 5 + one-shot 0.7 (crown).
- **Startup:** 0.15 (funnel, 0.2 transparency) / 0.2 (wind ring, domes) / 1.0 (wavy ring + wobble).
- **Water VFX1:** 0.05 (slam) / 0.1 (white dome) / 0.4–0.6 (Meshdown, ater, BrightFrontWind, blue dome 0.6) / 1.0 (redmesh2 sheen, BrightFrontWind upper).
- **arrow:** 0.2 (muzzle cones) / 0.4 (ShockwaveWind, Rain.Top) / 0.45–1.0 (Chargeup rings) / 0.6 (pillar), all re-emitted at Rate over 1.4 s; "Durations are short: 0.2–1 s."
- **SV2:** 0.1 (air dome) / 0.6 (shock column).
- **SVP:** runtime default (domes and shockwave together).

### 2.3 Recurring mesh recipes

**Ring / shockwave (perpendicular disc)**
- Dash `Dash` ring 18434669670: diameter ×1.92, thickness 1.18 → 0.001, flung 13.55 back, 0.3 s, 0.8 → 1.
- StarStruck Wind (ring) 95063569401865: needle 3.8×7.5×3.8 → disc 28×0.8×28 (×7.4 cross, ×0.1 length), 0.2 s, 0.7 → 1, #A3A2A5 Neon. Wind (needle) same mesh 2.9×37×2.9 → 22×1.1×22 backward.
- MeshFlip torn swirl ring 129778117978668: 61×20×63 → 93×0.9×96, drop 9.5, rot 142°, 1 s, 0.9 → 1, Rate 5 × 0.3 s, MaxInitRot (0,360,0).
- Startup wind ring 6351288405: 5.7×3.7×6.3 → 24.7×15.2×27.3, rot 135 → −30, 0.2 s, 0.93 → 1; wavy ring 7430299023: 8×1.1×7.3 → 20×5.4×18.4, rot −135 → 60, 1.0 s, 0.9 → 1, + JSON wobble.
- Water Meshdown 7430299023 (column → disc), redmesh2 12070899434 (sheen), wind 8089863097 (one-frame slam).
- SVP shockwave 9729834399 decal Top+Bottom: ×3.2 wide, ×6.9 taller (ring rises into a wall), +86° yaw, drop 1.4.
- arrow 8501563708 negative-scale decal rings, growing from 0, re-emitted at Rate 5–10 with MaxInitRot (360,0,0).
- Common: ring rings thin to zero on one axis or flatten (Y ×0.045, ×0.1); ground rings drop as they expand (End below Start 9.5–40 studs in MeshFlip; SVP 1.4; Startup Y −1); start transparency 0.7–0.93 (Dash 0.8; MeshFlip 0.7/0.9; StarStruck 0.7; Startup 0.93/0.9; Water 0.973).

**Sphere / dome / shell**
- MeshFlip charge orb 137603874842453 (2 DecalMesh copies, HDR pink + violet, ZIndex 2, flipbook 16, ×1.7 over 1.3 s) and torn shell 71849885439764 pancakes (×2 wide, ×0.18 tall, 183°).
- SVP domes 6351288405: outer #2268A5 ×5.9 wide height held +104°, inner #FF5B1A ×0.75 nested 1.2 lower; 0.6 → 1.
- Startup Bwar/Bwar2 8501563708 + decal 15249897265 hdr 10: thin lens (Y 0.1) → dome (Y 0.5 / 0.33), drop 3.3 / 10, 0.2 s, decal 0.8 → 1.
- SV2 air dome 8501563708 + 14277319792 #C8C8C8, 0.1 s; Water wind6 same mesh/decal, white 0.1 s then #286CFF 0.6 s.
- StarStruck black shell 74181482131152 #000000 Neon ×3.1, 0.2–0.5 random, 0.6 → 1; blue cone / grey disc 113322248153294.
- Dash implode 76812637992657 (X/Z ×0.02, Y ×2, 105° yaw, 0.1 s).

**Pillar / column**
- MeshFlip cylinder 137685697016553 + twisted cylinder 106381405601872: DecalMesh flipbook 16, scale (0.13,0.2,0.13) → (0,0.1,0), 1 s, Mesh_Scale_Curve bezier(.95,.05,.795,.035) (hold then snap).
- SV2 torus 7722530552 stretched Y ×5 → shock column (0.6 s, decal crescent hdr 1.96, y +10.5).
- arrow Rain.Bottom pillar ×3 (8501563708 + 15190416756): Start y −10.6…−16 → End y 11.6…22.1, 4.6–6.6 → 35–50 wide, Part_RotSpeed −10, 0.6 s, Color3 21.78 / 0 / (0.40,1.96,0.63), decal .85 / .4 / default → 1.
- SV2 flat cone 7423457269 Y ×7.4 → erupting ground spikes.

**Swirl / twist / tornado**
- StarStruck Spin2 5922911630 drill (ring → tube, +120°/+165°/−45°, RotSpeed 5 → 0.3), W 87273433428492 (−140°), W4/W5 4681227436 (RotSpeed 10), Spin black decal 136867373491158 (RotSpeed 3).
- spin SpinWind 113793875136271 + Spinnywind/_A 4681227436 (RotSpeed 9/15/3 → 0, rise 2.2–2.6).
- Dash DASH 8501563708 decal swirl tube (42° roll, ×4.1 across).
- Water BrightFrontWind 7211026250 (RotSpeedY 135 → 63, ×2 random RotY).
- arrow Chargeup bands 165° twist (yaw 180 → 15).

**Slash / streak / directional cone**
- StarStruck W2Decal (8501563708 + 9581481497, long ×3.1 cross ×0.17, Color3 (0.35,0.47,10)), W3Decal (long ×1.6 cross ×5.4, (3.7,3.7,3.9)), blue cone pinch ×0.13.
- arrow muzzle shells 8501563708 Face=Top: (.208,.312,.317) → (1.152,.119,.12) "stretches 5.5× long while pinching 2.6× thin", 21 forward / 12 up in 0.2 s along the 30° launch line.

**Mesh flipbook (3D flipbook)**
- MeshFlip DecalMesh sphere ×2, cylinder, twisted cylinder: 16-frame decal flipbooks.
- Water ater2/ater3 (117825344749393 cone / 128408217404396 twist): `MeshFlipbooks` 1..16, 0.5–0.6 s, #2C76FF / #2A6AC4, Brightness 2.5–3.5, transparency 1 → 0 → 0.97, RotY random, RotSpeed up to 287°/s.
- arrow muzzle shells carry `Flipbook = true` (EasyMeshEmit dialect; frames not detailed).

**Ground prop bloom**
- spin Lotus 117547468732069 + TextureID 108137537040363: ×1.8 (Y ×2.2), rises 0.63–1.05 through floor, 2 s, 0 → 1, three rings r 7.3/10/13.5, middle +0.2 s, yaw 15° steps.

**Speed stamps**
- Dash: ConstantVFX Rate 5 world-anchored stamps; "at 60 studs/s the rings land 12 studs apart".

### 2.4 Decal-on-mesh technique details
- Structure: an invisible Part (Transparency 1 → 1 throughout) + `SpecialMesh` (FileMesh) + `Decal`; visibility runs through the decal's `Transparency_Start/End` (Dash DASH, StarStruck Wind/W2/W3/Spin, arrow all rings, Startup Bwar, SVP shockwave, MeshFlip DecalMesh, SV2 all three).
- Scale is animated via `SpecialMesh.Scale` (Start → End), not Part.Size, which allows End scale 0 on X/Z (MeshFlip). StarStruck also tweens `SpecialMesh.Offset` (Wind Offset Y .21 → −5.23; Wind decal 2 Offset Y 0 → −8.14).
- Part.Size and Mesh_Scale can ease differently: arrow uses Mesh_Scale outCubic but Part_Size `out` = cubic-bezier(0, 0, .58, 1).
- **HDR Decal.Color3 values seen**: Dash 2.18; MeshFlip (5.88, 1.96, 5.88) and (1.96, 0, 39.2); SV2 1.96 and 3.9; SVP 1.176; StarStruck 21.8, 21.8, (0.35, 0.47, 10.0), (3.7, 3.7, 3.9), #000000; Startup (10, 10, 10); arrow 21.78, 6.10, 1.96, (0.40, 1.00, 0.63), (0.80, 3.92, 0.78), (1.08, 1.37, 6.10), (0.40, 1.96, 0.63), (0, 0, 0), ShockwaveWind "extreme overbright". Single-channel overbright (B 10, G 3.92, B 39.2, B 6.10) = saturated glow without white-out. Color3 (0,0,0) = black dark twin of the same mesh and texture.
- Decal transparency starts: 0.8 (most: Dash, StarStruck Wind/W3, arrow #1/#2, Startup, SVP), 0.7 (StarStruck decal 2, arrow #6), 0.6 (arrow #3), 0.85 / 0.4 (arrow pillar), 0.4 (arrow Top +8 black), 0 default (StarStruck W2, Spin black; arrow #4/#5/#7). End always 1. Black decals start more opaque (0.4 or 0).
- **Negative SpecialMesh.Scale** on all axes inverts the mesh so the decal draws on the inner wall, facing the camera across the ring or from inside the tube (StarStruck Wind, Wind decal 2; every arrow ground/sky ring).
- Decal faces: StarStruck Wind Face Right, W2Decal Face Top; arrow muzzle Face=Top "so the texture projects along the shot"; SVP shockwave two decals on **Top and Bottom** so it is "visible from above and below".
- ZIndex stacking: MeshFlip copy B ZIndex 2 over A (hot core, cool rim), twisted cylinder ZIndex 3; Dash/SVP ZIndex 0.
- Alternatives: **SurfaceAppearance AlphaMode=Transparency + Color** on a MeshPart (Dash implode, #FF2403); **MeshPart TextureID** (Startup funnel 108085242936725; SVP shockwave TextureID 9729834609 in addition to decals; spin lotus 108137537040363, "a modelled, painted prop rather than a VFX shell").
- Authoring aid: disabled red AlwaysOnTop Highlights on W3Decal for seeing invisible parts in the editor, strip in production.

### 2.5 Mesh flipbook technique details
- MeshFlip: Start decal has `FlipbookEnabled`, `FlipbookTextures` (16 ids stored as f64), `Flipbook_Change_Duration` = EffectDuration (so 16 frames across the whole life, e.g. 16 over 1.3 s for the orb), plus `Color_Curve`/`Transparency_Curve` outCubic. Applied to sphere, cylinder, twisted cylinder.
- Water ater2/ater3: `MeshFlipbooks` 1..16 under PartIcle mesh particles, life 0.5–0.6 s, random RotY, RotSpeed up to 287°/s: "the mesh gives a 3D shape and the 16 decals animate the water surface on it. It's a 3D flipbook."
- arrow muzzle shells: `Flipbook = true` in EasyMeshEmit dialect.
- Beam pillars are "built from a mesh pillar with a scrolling or flipbook decal plus streak particles" (MeshFlip principle 4).

### 2.6 Colour / value rules specific to meshes
- Meshes are mostly **neutral**: white Neon (MeshFlip "no hue, only shape"), default grey Neon **#A3A2A5 / #A2A2A2** (StarStruck, Startup, Water), #8D8C8B (Water BrightFrontWind, Brightness 0.4), #C8C8C8 decal (SV2), #F8F8F8 (Dash). Hue comes from particles, beams, lights or HDR decals.
- Saturated Neon only on short hot meshes: StarStruck orange #FF8D60 (0.2 s), blue #6A85FF (0.4 s), #6078FF (0.2 s). "Only 2 meshes are saturated hue."
- Coloured glowing shells use a **mid-value** colour: SVP #2268A5 at 0.6 start, "Neon plus a bright hue plus low transparency blows out."
- White only as a ≥90%-transparent sheen (spin .9–.95; StarStruck white residue 0.9–0.963; Dash #F8F8F8 at 0.8).
- **Black Neon / black decal twins**: StarStruck black shell #000000 Neon and Spin black decal; arrow Color3 (0,0,0) bands.
- Warm inside, cool outside: SVP orange inner dome inside blue outer.
- Opacity ceilings: Water peak 2–18%; MeshFlip "even the boldest ring peaks at 30% opacity"; Startup 0.07–0.2 opacity except ≤0.15 s solids; Dash never more opaque than 0.8 transparency. Exceptions: single-frame or 0.2 s hot meshes start at 0 (Water wind 0.05 s; StarStruck hot band; spin lotus props 0 → 1 over 2 s; Startup funnel 0.2 for 0.15 s).
- Value by role (StarStruck): saturated Neon = hot 0.2 s; grey Neon = mid-value body envelope; white = faint residue; black = dark mass.

---

## 3. Every stated rule / claim about meshes (quoted briefly, by file)

**Dash.md**
- "the travel axis is pivot-local Y ... every mesh tweens from −Y toward +Y."
- "Ropilot's runtime does not run Forge mesh/beam tweens, because EffectDuration is stored as a NumberRange."
- "The decal-on-mesh trick: the part never shows, and the decal carries the texture and its fade."
- "HDR Color3 above 1 makes the decal glow without Neon."
- "Thinning to zero kills it by geometry as well as by fade, so there is no hard pop."
- RunMesh: "Near-white, but never more opaque than 0.8."
- "The SurfaceAppearance (alpha-tested texture plus tint) replaces a decal on this mesh."
- "All mesh models are anchored and placed once at the emit CFrame. They stay world-anchored while the runner moves on."
- "The spacing between stamps encodes the speed: at 60 studs/s the rings land 12 studs apart."
- P1 "A speed read comes from world-anchored stamps at a fixed Rate."
- P3 "Kill a mesh by thinning it to zero as well as fading it."
- P4 "Mesh rings start at 0.8 transparency, never opaque, and never pure white plus Neon at full opacity."
- P5 "Decal-on-mesh with HDR Color3 gives glow without Neon."
- P6 "Use SurfaceAppearance with AlphaMode Transparency to texture a MeshPart directly."

**MeshFlipSUCCESS.md**
- "the core technique is meshes with flipbook decals."
- "HDR Color3 values above 1 push the decal past white into bloom while keeping the hue in the highlights."
- "Two decals at different ZIndex on the same sphere layer two hue temperatures."
- "a 0.1 s mesh is an impact frame (it pops and is gone). The 1 s ring is the follow-through."
- "Flattening the ring (Y ×0.045) turns a tall swirl into a ground shock disc."
- "a beam should hold and then cut off. Easing out (shrinking early) would make it look weak."
- "Scale is animated through SpecialMesh.Scale (Start→End), not Part.Size. That's why the End scale can be 0 on X/Z."
- "Even the boldest ring peaks at 30% opacity."
- "MaxInitRot (0,360,0) plus Rate 5 × EmitDuration 0.3 gives 1–2 copies at different angles, so repeats never look identical."
- "every ground ring's End is lower than its Start (9.5–40 studs)."
- "Meshes are white Neon: no hue, only shape."
- P3 "HDR decal Color3 (2–40×) turns meshes into glowing energy without Neon-white blowout."
- P4 "Beams hold and then snap (ease-in on width), and are built from a mesh pillar with a scrolling or flipbook decal plus streak particles."
- P5 "0.1 s mesh = impact frame; 1 s mesh = follow-through. Fire both together."
- P6 "Ground rings drop as they expand (End below Start) and flatten to a disc."

**ShapeAndValue2.md**
- "a torus stretched ×5 vertically becomes a tube of crescent streaks"; "a flat cone popping tall becomes erupting ground spikes"; air dome "a 0.1 s pressure flash".
- "Primitive meshes stretched far out of proportion (×5–×7 on one axis) become new shapes."
- "Decal color stays neutral (hdr white or #C8C8C8 grey). Orange comes from particles, beams and the light."
- P4 "Stretch primitive meshes ×5–×7 on one axis to invent shapes ... and wrap them in a broken decal."

**ShapeAndValuePractice.md**
- "The blue is deliberately dark (#2268A5 is mid-value), so even Neon at 0.6 does not blow out."
- "You see orange through blue, a two-tone shell."
- "The decal on both faces is visible from above and below. HDR 1.176 adds a slight glow."
- "The domes rotate while they scale ... A scaling-only shell looks like a balloon. Adding yaw makes the texture sweep, which reads as energy."
- P3 "Nest two copies offset in depth to get a stepped silhouette" (orange dome inside blue at ×0.75).
- P4 "Expanding shells rotate as they scale."
- P11 "Glowing mesh shells use a mid-value colour ... Neon plus a bright hue plus low transparency blows out."
- P12 "Put warm colours inside and cool colours outside."

**StarStruck.md**
- "A missing Part_Transparency_Start means 0, fully visible ... Start/End parts sit at Transparency 1 in the editor only so the template is invisible."
- "About 16 mesh layers per hit, not one. Three bands."
- "Push-pull ... The opposite motion gives a single stroke depth and 'suck-and-blast' energy."
- "Non-uniform scale is the motion ... a ring becomes a needle and a needle becomes a ring. That is what reads as speed."
- "Twist plus spin ... so 5 strokes never look stamped."
- "Decal-on-mesh for texture ... the decal Color3 is HDR (3.7–21.8, or a single channel at 10) so a mostly-transparent decal still blooms."
- "A negative scale turns the mesh inside out, so the decal reads from the inside."
- "Only 2 meshes are saturated hue ... No mesh is pure white at low transparency."
- "The hot spiral meshes fade linearly ... The rest fade outCubic."
- "The random duration keeps 5 strokes from fading in lockstep."
- Highlights on W3Decal are "an authoring aid ... not a runtime layer".
- P4 "Mesh VFX = about 15 layers in 3 time bands (0.2 / 0.5 / 1–2 s), not one ring."
- P5 "Push-pull motion."
- P6 "Animate the shape with anti-correlated non-uniform scale ... Uniform scale reads as an outdated 'bubble'."
- P7 "Twist plus decaying spin plus random initial yaw on every swirl mesh."
- P8 "Textured mesh layers go through decal-on-mesh ... Use a negative SpecialMesh.Scale to view a tube from inside."
- P9 "black Neon shell under the neon cones, black spinning decal opposite the bright swirls."
- P11 "Mid-value Neon grey (#A3A2A5) is the default body for big mesh envelopes. Reserve saturated Neon for the 0.2 s hot meshes and white Neon for very-transparent residue."
- P13 "Fade the hot meshes linearly while their shape eases out."
- P14 "Random EffectDuration (NumberRange) on dark/volume meshes."
- P15 strip disabled Highlights from production templates.

**Startup.md**
- Funnel: "solid shapes are only allowed for a handful of frames. They give the impact silhouette, then hand over to translucent rings."
- Bwa: "HDR makes even 20% opacity read as a bright energy swirl, and the low opacity keeps it from hiding the character." "The dome flattens into a lens and then opens. That's air being pushed out."
- "Rotation deltas are large (135°–195° in 0.15–0.2 s). The rotation itself is motion blur."
- "Two dome copies at different scales and drop distances give a nested, parallax look."
- P6 "Solid meshes only for ≤0.15 s; otherwise opacity stays at 0.07–0.2."
- P7 "Big rotation deltas (135–195°) within short mesh lifetimes act as motion blur."

**Water.md**
- "All meshes are emitted as mesh particles (PartIcle Configuration), not tweened once."
- wind: "the only fully opaque mesh, and it exists for a single frame ... Any longer and it reads as a solid object, not energy."
- "Most meshes never get more opaque than 0.8–0.97. The mesh provides volume and motion direction ... while particles provide the color and detail. The old approach made the mesh the opaque hero."
- "Uniform Size*k tweens can't do this."
- "Front-loaded growth. 75% of the radius is reached in the first 20–40% of life, then the mesh crawls."
- "Neutral grey meshes in a blue effect ... read as bright air/water sheen, not as more blue."
- "Spin decelerates (RotSpeed 135→63) or accelerates (0→149). It's never a constant spin."
- "Duplicates with random rotation (EmitCount=2, RotY 0..360) break symmetry for free."
- "Decal flipbooks on meshes ... It's a 3D flipbook."
- P3 "Meshes are translucent volume, not the hero. Peak opacity is 2–18%, except for single-frame slams (0.05 s at full opacity)."
- P4 "Shape change beats size change. Animate X, Y and Z separately."

**Wind_Smoke_OS.md**
- "No meshes ... Pair it with mesh wind rings (see Startup/Water) when the effect needs a perspective ring."

**Up_Down.md**
- "There are no meshes. The ring that an old-style effect would build from a tweened torus mesh is made of particles ... a hand-drawn, uneven ring with internal value variation that no single mesh provides."
- P3 "Build rings from tangential emitters around a broken circle, not from a ring mesh."

**arrow.md**
- "The texture is a Decal on the invisible Part ... Only the Decal's transparency animates."
- "Scales are negative on all three axes, which inverts the mesh so the decal draws on the inner wall."
- "At 21.78 even a 0.8-transparent decal on a dark texture region blooms. At 1.96 it is 'bright but textured'."
- "One texture yields white-hot, tinted, green-HDR and black layers just by Color3."
- "Part_Size out ... is gentler than the scale curve. So the ring footprint and the band thickness ease differently."
- Muzzle: "the cone is thrown along the shot and elongates, so it reads as recoil or air being punched. A ring expanding in place would read as an explosion."
- "There is no arrow mesh on the projectile ... a mesh arrow would be a 1-frame blur anyway. The trail is the shape."
- "Start scale 0 or near 0 for the burst rings ... Start below the floor + 165° yaw twist for the rising bands."
- "Durations are short: 0.2–1 s. Nothing in the mesh layer outlives the particles."
- P1 "Projectiles are trails + a head flare, not meshes."
- P2 "Make one ring mesh do everything through Decal.Color3 overbright and black copies."
- P3 "Pulse meshes by re-emitting the template at a Rate, with random initial yaw, instead of tweening one ring."
- P4 "Rising bands start under the floor and twist about 165° as they grow."
- P5 "Throw muzzle/recoil shells along the action line, lengthening while pinching."
- P12 "Build a skill from reusable blocks re-instanced at scale" (Chargeup rings ×1 / ×1.28 / ×1.7).

**spin.md**
- Wind meshes "are a sheen, not a shape: at that transparency the white only lifts value where the shells overlap the colored layers."
- Lotus: "the one place in the effect where a texture sits directly on a mesh, because the lotus is a modelled, painted prop rather than a VFX shell."
- "Size grows with radius, so perspective-like scaling pushes the eye outward." Bloom "emerges through the ground"; middle ring +0.2 s "so the rings read as a ripple".
- "three shells, not one, with different durations (0.33 / 0.62 / 1.5 s) and spin rates (9 / 15 / 3)."
- "The fastest shell stretches mostly vertically (×2.35) while the swirls stretch horizontally (×2.16), so the silhouettes diverge as they grow."
- Spinnywind overshoot curve: "the shell flashes nearly invisible early, settles back, then fades."
- "No decal-on-mesh here ... Color comes entirely from the particle and beam layers beneath them."
- P5 "Stack mesh shells with staggered durations and spin rates (fast, mid, slow ghost)."
- P6 "Ripple ground props in rings with one ring delayed."
- P9 "Pure white is acceptable only as a ≥ 90%-transparent sheen."
