# Mesh-first ability VFX (the house style)

**Read this before designing any hit, slam, charge, pillar, burst or dash.** It overrides the particle-led habits
of the measured reference game for hero abilities.

Source: the `vfx-artist` repo (github.com/livingprowess-glitch/vfx-artist), its 11 breakdowns: StarStruck [SS],
MeshFlipSUCCESS [MF], Startup [St], ShapeAndValue2 [SV2], ShapeAndValuePractice [SVP], Water [W], Dash [Da],
arrow [Ar], spin [Sp], Up_Down, Wind_Smoke_OS. Every number below comes from a breakdown and is tagged with it.
The repo's Crimson Eclipse showcase is **not** a source here: the repo marks it as never reviewed by the user.
Per-layer data for every studied mesh: `vfx_artist_mesh_layers.md`. Runtime: `runtime/MeshLayers.lua`.

---

## 1. Two styles, and which one to build

| | Measured reference game (`mesh_vfx.md`) | House style (vfx-artist) |
|---|---|---|
| Mesh layers per effect group | median 4 | about 16 per hit [SS], 7 per beat set [MF] |
| What carries the read | particle stacks | meshes carry shape, direction, push-pull and residue; particles carry the impact frame, hue, sparkle, smoke |
| Time structure | lifetimes ladder | three mesh bands: hot ≈ 0.2 s, body 0.4-0.7 s, residue 1-2 s [SS] |

Build the house style for hero abilities. Exceptions the references make themselves: projectile bodies are trails
plus a head flare, not a mesh [Ar]; Up_Down and Wind_Smoke_OS use no meshes at all (hand-drawn particle rings).

## 2. The mesh property model (read this before writing any layer)

A layer is a Model holding a `Start` part and an `End` part, both stored at Transparency 1 in the editor (only so the
template is invisible). The runtime clones `Start` and drives it toward `End`. The Forge attributes the references
use, and what each does:

| Property | What it does | Values seen |
|---|---|---|
| `Part_CFrame` / `Part_Size` Start→End | pose and footprint. Default curve **outCubic** `bezier(.215,.61,.355,1)` | all [SS] |
| `Mesh_Scale` Start→End | `SpecialMesh.Scale` for decal layers: multiplies the mesh's native size; **may be negative**; can reach 0 on an axis | [MF] [Ar] [SS] |
| Size vs scale curves | footprint (`Part_Size`) eases gentler, `bezier(0,0,.58,1)`, than the mesh scale (outCubic), so footprint and band thickness ease differently | [Ar] |
| `Mesh_Scale_Curve` for pillars | `bezier(.95,.05,.795,.035)`: holds nearly full, then snaps to 0 | [MF] |
| `SpecialMesh.Offset` | tweened too: StarStruck's wind decal Offset Y 0.21 → −5.23 | [SS] |
| `Part_Transparency_Start/End` | **missing Start means 0, fully visible** | [SS] |
| Transparency curve | hot (≤ 0.2 s) layers **linear**; everything else outCubic; fade-in curves exist: `1 → 0.825 → 1` [W], overshoot `bezier(.321,1.2,.747,1.006)` that flashes nearly invisible early, settles, then fades [Sp] | |
| `Part_RotSpeed_Start/End` | continuous spin about the mesh's own axis, **on top of** the Start→End rotation, decaying: 5 → 0.3 [SS], 9 → 0, 15 → 0 [Sp], 40 → 0 [Ar], constant 10 [SS W4], −10 [Ar pillars]. Treat as rad/s | |
| `Min/MaxInitRot` | random initial rotation per axis on every copy: Y 0-360 for rings [MF][SS]; **X 360 for the 8501563708 band**, whose axis is X [Ar] | |
| `SpreadAngle` | random tilt of each copy: (10,10) [SS cone], (5,5) [SS needle], (0,90,0) extra yaw [Sp] | |
| `EffectDuration` | number or **NumberRange** (random per copy: black shell 0.2-0.5 [SS]) | |
| `Rate` + `EmitDuration` | re-emit the layer: Rate 5 × 0.3 s gives 1-2 copies at different angles [MF]; Rate 5-6 for 1.4 s pulses rings [Ar]; Rate 5 world-anchored stamps [Da] | |
| `EmitDelay` | baked per layer; a big effect is a repeated unit with delays written on every child [SS] | |

**Neon volume** (MeshPart or Part+SpecialMesh, Material Neon): colour **white, default grey `#A3A2A5` / `#A2A2A2`,
or black**. Saturated Neon only on hot ≤ 0.2 s layers, and only two of them in StarStruck's 16 (orange drill
`#FF8D60`, blue cone `#6078FF`) [SS]. "Meshes are white Neon: no hue, only shape" [MF]. A coloured glowing shell is
mid-value (`#2268A5`, not `#2F66FF`) [SVP]. `DoubleSided` on open shells and cones [SS].

**Decal on mesh**: an invisible Part (Part_Transparency 1 → 1 throughout) + `SpecialMesh` (FileMesh) + a `Decal`.
Only the decal's transparency animates [SS][Ar][Da][St][SVP].
- **One decal on one face**: `Face Top` on the streak decals [SS W2], `Face Right` on the wind ring [SS Wind], `Face Top`
  on the muzzle shells "so the texture projects along the shot" [Ar], **Top and Bottom** only when a flat ring must
  read from above and below [SVP]. Do not stamp a decal on every face.
- **HDR `Decal.Color3`**: 21.78 blooms even at 0.8 transparency; 1.96 is "bright but textured"; one channel
  overbright gives a saturated glow without white-out: (0.35, 0.47, 10) blue [SS], (0.80, 3.92, 0.78) green [Ar],
  (1.96, 0, 39.2) violet [MF]. `(0,0,0)` is the black twin of the same mesh and texture [Ar][SS].
- **Decal start transparency**: 0.8 typical, 0.6-0.85 range; black decals start more opaque (0.4 or 0); default 0
  when not set [SS][Ar].
- **Two decals at different `ZIndex`** on one mesh layer two hue temperatures (hot core, cool rim) [MF].
- **Negative `SpecialMesh.Scale` on all three axes** turns the mesh inside out so the decal draws on the inner wall,
  facing the camera across the ring or from inside the tube [Ar][SS].
- Alternatives: `SurfaceAppearance` AlphaMode Transparency with a Color on a MeshPart [Da]; a painted prop's own
  `TextureID` [Sp lotus].

**Textured lead meshes: SurfaceAppearance flipbook (the user's rule, 2026-11-13).** Any mesh at the forefront of an
effect, or one that assists the particles instead of sitting behind them as faint background, is textured with a
flipbook, not left as plain Neon:
- MeshPart (Neon, DoubleSided, as the [Da] implode) + `SurfaceAppearance` with `ColorMap` = the frame,
  **`AlphaMode = Transparency`** (the texture's empty alpha is cut out of the mesh, so the mesh shows only the
  painted shape), `Color` = the hue (the frames are grey/white).
- Flipbook: game scripts cannot set `ColorMap`, so each frame is its own SurfaceAppearance under a `SAFrames` folder
  on the Start part (named 1..N); `runtime/MeshLayers.lua` parents the current frame to the mesh and steps across
  the life (`FlipTime`, `FlipLoop`). Part transparency still drives the fade.
- Frames must have real alpha. Check every frame first: the [W] water set (16 frames: splash grows, tears, breaks
  into droplets) cuts out cleanly; the [MF] beam set is painted black-and-white with no alpha and stays a solid tube
  as a SurfaceAppearance (it works only as an HDR decal).
- Use frame ids as image ids; a decal asset id fails to load as a ColorMap and the mesh renders solid.
- Proven: `_build/meshflip` examples (2026-11-13), the [W] VFX1 ater2 cone 117825344749393, ater3 twist
  128408217404396, VFX2 ater 119075613348711, each with the water flipbook, recorded in Play at 60 fps.
- **A SurfaceAppearance cannot glow.** `SurfaceAppearance.Color` clamps every channel at 1 (tested 2026-11-13: set
  (0.52, 1.39, 3), read back (0.52, 1, 1); 21.78 reads back 1, 1, 1; no bloom). Use the SA path only for flipbook
  meshes that should read as matte, unlit matter.

**Glowing flipbook meshes: HDR decal + colour ramp (the user's rule, 2026-11-13).** A flipbook mesh glows at the same
rate as the particles around it, and its colour is never flat across its life:
- Invisible Part (Transparency 1) + `SpecialMesh` (FileMesh) + ONE `Decal` carrying the frame. The decal's empty
  alpha is see-through, so the shape is still cut out of the mesh, and `Decal.Color3` takes HDR values (read back 10).
- `Flipbook` attribute = the frame ids (space separated), stepped across the life by `runtime/MeshLayers.lua`.
- `DecalColorKeys` attribute = an HDR hot -> cool ramp, `"t:r,g,b;t:r,g,b"`, sampled every frame (values above 1 are
  kept). Use the repo scale: one channel overdriven to about 10 gives a saturated glow without white-out; a hot
  start (all channels lifted, e.g. `2,4,10`) and a cool end near 1 ("core cools", as the [MHA] 39 -> 1 cores). Water
  example: `0:2,4,10;0.3:0.35,0.47,10;1:0.17,0.46,1`.
- `TransparencyKeys` still drive the fade on the decal.
- Proven: the same three `_build/meshflip` examples rebuilt this way, recorded in Play at 58 fps: each emission
  flashes cyan-white, cools to deep blue, cutout intact.

**Mesh 8501563708 is a band/ring with its axis on X**, not a dome. The references turn its parts `(0, 180, −90)` so
mesh-X is world-up and `Scale.X` is the band height, and use negative scales [Ar]. It appears 52 times in arrow and
in every decal-on-mesh effect, driven only by scale and decal colour.

**Mesh flipbook**: the Start decal steps through 16 frame ids across the whole EffectDuration (`FlipbookEnabled`,
`FlipbookTextures`, `Flipbook_Change_Duration` = EffectDuration) [MF]; water cones play 16 frames over 0.5-0.6 s [W].
Frame sets are in the repo's `reference/assets/decal_flipbooks.tsv` (orb, cylinder, water).

## 3. Rules (each with its evidence)

1. **About 16 mesh layers per hit, in three bands**: hot (0.2 s, starting fully visible), body (0.4-0.7 s), residue
   (1-2 s, starting at 0.9-0.96 and living 5-10× longer) [SS].
2. **0.1 s mesh = impact frame; 1 s mesh = follow-through; fire both together** [MF].
3. **Solid only for a handful of frames**: transparency 0 for ≤ 0.2 s [SS], 0.2 for 0.15 s [St], 0 for 0.05 s [W].
   Everything else peaks at 2-30 % opacity: 0.7-0.97 start [MF][W][Da][St].
4. **Anti-correlated non-uniform scale is the motion**: ring → needle (cross ×7.4, length ×0.1), needle → ring,
   column → disc (XZ ×3.3 while Y ×0.21) [SS][W]. Kill a layer by thinning an axis to 0 as well as fading [Da].
5. **Shape front-loads**: 75 % of the change in the first 20-40 % of the life [W]; outCubic everywhere [SS].
6. **Every swirl twists and spins**: Start→End rotation 40-165° [SS], 135-195° inside 0.15-0.2 s reads as motion blur
   [St]; RotSpeed decays (5 → 0.3) or is a slow constant on residue; random initial yaw on every copy [SS][MF].
7. **Push-pull**: about 8 layers travel forward, about 7 travel back or implode [SS].
8. **Ground rings drop as they expand** (End below Start, 9.5-40 studs) and flatten to a disc [MF]. **Rising
   pillars start under the floor** (−10.6…−16 → +11.6…+22.1) [Ar]; shells start ~2.2 studs below and rise [Sp].
9. **Pulse rings by re-emitting at a Rate** with random rotation, not one tween [Ar][MF].
10. **Stack shells with staggered durations and spin rates**: 0.325 / 0.62 / 1.5 s at RotSpeed 9 / 15 / 3 [Sp].
11. **Nest two copies** at ×0.75 and 1.2 studs lower: warm inside, cool outside [SVP].
12. **Stretch primitives ×5-×7 on one axis** to invent shapes: torus → shock column, flat cone → erupting spikes [SV2].
13. **Throw directional shells along the action line**, lengthening ×5.5 while pinching ×2.6 [Ar].
14. **Speed = world-anchored stamps at Rate 5** [Da].
15. **Every bright layer has a dark twin**: black Neon shell under bright cones, black decal swirl travelling the
    other way, black band copy [SS][Ar].

## 4. Recipes (exact, from the breakdowns)

Sizes are studs for Neon layers, `SpecialMesh.Scale` for decal layers. Scale whole recipes by one factor k.

| Recipe | Mesh | Start → End | Motion | Time | Transparency | Src |
|---|---|---|---|---|---|---|
| Spike crown pop | 102470267627424, white Neon | 28.5×52.7×26.9 → 106×84×100 | drops 40, rot 118 | 0.1 s | 0.7 → 1 | MF |
| Torn swirl drop ring | 129778117978668, white Neon | 61×20×63 → 93×0.9×96 | drops 9.5, rot 142, Rate 5 × 0.3 s, init Y 0-360 | 1 s | 0.9 → 1 | MF |
| Shell pancake | 71849885439764 | 58×63×54 @y+31 → 121×11.6×125 | rot 183 | ~1 s | 0.9 → 1 | MF |
| Hot drill | 5922911630, Neon `#FF8D60`, DoubleSided | 31×17×31 → 12×54×12 | along the strike 10 → 37, rot −90 → +30, RotSpeed 5 → 0.3, init Y 0-360 | 0.2 s | 0 → 1 linear | SS |
| Inner drill | same, `#6A85FF` | 21×16×21 → 10×53×10 | +165, same spin | 0.4 s | 0 → 1 linear | SS |
| Reverse drill (residue) | same, white | 15×59×15 → 31×14×31 | travels back 32 → 12, −45 | 1 s | 0.95 → 1 | SS |
| Pinch cone | 113322248153294, Neon `#6078FF`, DoubleSided | 42×20×42 → 5.6×22×5.6 | forward 11 → 30, 180 flip, Spread (10,10) | 0.2 s | 0 → 1 outCubic | SS |
| Imploding plate | same, grey | 54×11×54 → 1.7×2.7×1.7 | 180, Spread 10 | 1 s | 0.9 → 1 | SS |
| Black mass | 74181482131152, black Neon, DoubleSided | 14×6×15 → 44×17×46 | 180 | 0.2-0.5 random | 0.6 → 1 | SS |
| Sonic ring | 95063569401865, grey, DoubleSided | 3.8×7.5×3.8 → 28×0.8×28 | | 0.2 s | 0.7 → 1 | SS |
| Speed needle snap-back | same | 2.9×37×2.9 → 22×1.1×22 | travels back 39 → 16, Spread 5 | 0.2 s | 0.7 → 1 | SS |
| Envelope | 87273433428492, grey | 20×8×22.5 → 58×71×65 | forward 10 → 25, +50 → −90 | 1 s | 0.5 → 1 | SS |
| Long spin (residue) | 4681227436, white | 31×26 → 57×48 | RotSpeed 10 | 2 s | 0.963 → 1 | SS |
| Back-rushing swirl | same | 20×8 → 65×42 | travels back 38 → 14, Spread 5, RotSpeed 10 | 0.5 s | 0.9 → 1 | SS |
| Wind ring decal | 122638957149603, scale −(0.018, 0.011, 0.018) → −(0.249, 0.261, 0.249), Offset Y .21 → −5.23 | decal 84938636872942 Face Right, Color3 21.8 | −45 | 0.2 s | decal 0.8 → 1 | SS |
| Slow wind decal | 103992871225921, scale −(0.001, 0.015) → −(0.271, 0.114), Offset Y 0 → −8.14 | decal 74266965397559, 21.8 | −135 | 1 s | decal 0.7 → 1 | SS |
| Blue slash streak | 8501563708, scale (0.92, 1.37, 1.33) → (2.81, 0.23, 0.22) | decal 9581481497 Face Top, (0.35, 0.47, 10) | forward 23 → 34, +40 | 0.5 s | decal 0 → 1 | SS |
| Black decal swirl | 136867373491158, scale (0.9, 3.4) → (5.65, 15.3) | decal 13530571563, black | back 48 → 27, RotSpeed 3 | 0.7 s | decal 0 → 1 | SS |
| Sonic hoop (dash) | 18434669670 (X thin), Neon | 1.18×8.2×8.2 → 0.001×15.7×15.7 | flung 13.5 back, Rate 5 | 0.3 s | 0.8 → 1 | Da |
| Kick-off crown | 7472102456, Neon `#F8F8F8`, DoubleSided | 3.46×1.49×3.86 → 24.5×1.3×25.9 | 17.5 back | 0.7 s | 0.8 → 1 | Da |
| Implosion pinch | 76812637992657, SurfaceAppearance `#FF2403` | 19.6×9.3×18.5 → 0.38×19×0.36 | yaw −75 → 180, Rate 5 | 0.1 s | default | Da |
| One-frame hoop slam | 8089863097 (X thin), white Neon | X 10 → 1.8, YZ 2.3 → 18.8 | | 0.05 s | 0 → 0.988 | W |
| Column → disc | 7430299023, `#A2A2A2` Neon | XZ 6.5 → 21.6, Y 15.6 → 4.5 by 19 % → 3.3 | | 0.6 s | 1 → 0.825 → 1 (fade-in) | W |
| Flash dome then lingering dome | 8501563708 + decal 14277319792 | YZ 0.22 → 0.71 / 0 → 0.99 | | 0.1 s white, then 0.6 s tinted | 0 → 1 | W |
| Torn wind ring | 6351288405, Neon | 5.7×3.7×6.3 → 24.7×15.2×27.3 | rot 135 → −30, Y −1 | 0.2 s | 0.93 → 1 | St |
| Funnel | 125349505454888 + TextureID 108085242936725 | 5×0.43×5 → 27×2.5×27 | rot 135 → 0 | 0.15 s | 0.2 → 1 | St |
| Lens → dome ×2 | 8501563708 + decal 15249897265, HDR 10 | scale (0.41, 0.10, 0.10) → (0.37, 0.51, 0.50), Y −3.3; twin (0.56, 0.10, 0.10) → (0.18, 0.33, 0.32), Y −10 | | 0.2 s | decal 0.8 → 1 | St |
| Shock column | torus 7722530552 + decal 108886089477305, HDR 1.96 | scale (22.8, 23.5, 10.2) → (39.8, 118.75, 17.8) | rises 10.5 | 0.6 s | | SV2 |
| Erupting spike ring | flat cone 7423457269 + decal 18280512172, HDR 3.9 | scale (2.5, 1.06, 5.8) → (3.4, 7.8, 8.0) | drops 3.5 | | | SV2 |
| Air dome | 8501563708 + decal 14277319792, `#C8C8C8` | scale (0.90, 0.78, 0.73) → (0.74, 1.28, 1.20) | | 0.1 s | | SV2 |
| Nested shells | 6351288405 Neon, outer `#2268A5`, inner `#FF5B1A` ×0.75, 1.2 lower | 6.63×9.53×7.33 → 38.8×9.13×42.9 | rot (0,180,180) → (0,−76,180): +104 yaw | | 0.6 → 1 | SVP |
| Lens shockwave | 9729834399 + 2 decals 10423614733 Top and Bottom, HDR 1.176 | 13.5×1.49×13.5 → 43.5×10.3×43.5 | yaw 180 → −94, drops 1.4 | | decal 0.8 → 1 | SVP |
| Pulsing band | 8501563708 turned (0,180,−90), negative scale, decal 14261953171, 21.78 | −(0.053, 0.303, 0.293) @y −1.6 → −(0.394, 0.733, 0.709) @y +3.3 | yaw 180 → 15, Rate 5-6 × 1.4 s, MaxInitRot (360,0,0) | 0.7 s | decal 0.8 → 1 | Ar |
| Ring from nothing | same, decal 14101024770, 21.78 | 0 → −(0.155, 0.387, 0.375) | | 0.45 s | decal 0.8 → 1 | Ar |
| Ring column from under the floor ×3 | same, decal 15190416756; 21.78 / black / tinted | 4.6-6.6 → 35-50 wide | y −10.6…−16 → +11.6…+22.1, RotSpeed −10 | 0.6 s | 0.85 / 0.4 / 0 → 1 | Ar |
| Muzzle shell | 8501563708 + decal 9572542664 Face Top, 6.10 | (0.208, 0.312, 0.317) → (1.152, 0.119, 0.12) | 21 forward, 12 up along the shot | 0.2 s | 0.98 → 1 | Ar |
| Swirl shell trio | 113793875136271 / 4681227436 ×2, white | ×1.2 wide ×2.35 tall / ×2.16 wide ×1.5 tall | rise 2.2-2.6 from below, RotSpeed 9 → 0 / 15 → 0 / 3 | 0.325 / 0.62 / 1.5 s | 0.95 / 0.9 overshoot / 0.92 → 1 | Sp |
| Charge orb | 137603874842453 + decal flipbook (16 frames), HDR (5.88, 1.96, 5.88) + ZIndex-2 copy (1.96, 0, 39.2) | scale 0.067 → 0.113 (×1.7) | light `#862FFF` Brightness 5000 Range 15 | 1.3 s outCubic | | MF |
| Beam pillar | 137685697016553 / 106381405601872 + 16-frame decal flipbook | scale (0.13, 0.2, 0.13) → (0, 0.1, 0) | hold then snap `bezier(.95,.05,.795,.035)` | 1 s | | MF |

## 5. Checklist
- [ ] Every layer is a recipe above (scaled by one k), or a variation you can name against one.
- [ ] Neon colours are white / grey `#A3A2A5` / black, except at most two ≤ 0.2 s hot layers.
- [ ] Hot layers start at 0 (or the recipe's value) and fade linearly; residue starts at 0.9-0.96.
- [ ] Decal layers: invisible part, one decal face (Top+Bottom only for flat rings), HDR colour, decal fades from 0.6-0.85.
- [ ] 8501563708 is turned so X is up and uses negative scale for band and ring layers.
- [ ] Swirls carry RotSpeed and a random initial rotation; rings drop; pillars rise from under the floor; half the
      layers travel back or implode.
- [ ] Remove every particle in your head: shape and direction still read from the meshes.
- [ ] Continuity (§6): streams keep ≥ 6 alive, pulses overlap and fade in, gathering lines are bezier trails,
      no cloned twins on random-position streams, every flipbook frame viewed and used at its authored scale.

## 6. Continuity (nothing may look choppy)

Learned from the Big Bang v2 correction (`corrections.md`). Charges, auras and gathering motion must read as one
continuous thing, not a series of blinks.

1. **Stream density:** any continuous emitter needs Rate × Lifetime ≥ 6 particles alive at once (never below 3).
   A re-emitted mesh layer needs Duration × Rate ≥ 2 copies alive at once.
2. **Nothing pops in:** streaming particles and re-emitted mesh copies start fully transparent and fade in over
   the first 15-30 % of their life (`1 → 0.6 → 1`, keys `0:1,0.3:0.55,1:1`) [SVP principle 38, W fade-in].
3. **Gathering / converging lines are trails moved along curves** ([Ar] ChargeBezier: spawn on a sphere surface,
   fly a bezier path into the center over ~0.1-0.16 s with an accelerating ease, 0.1 s trail, width
   1 → 0.6 → 0.27 → 0, mirrored twin rolled 180°). Sprite streaks are only for one-shot bursts of ≤ 0.1 s.
4. **Dark value on streams rides on the same element:** fade the trail or particle colour to near-black along its
   length or over its life [principle B12]. A cloned "black twin" emitter is only valid when both emitters burst
   from the same point on the same frame (impact cores, rings). Never twin a random-position stream.
5. **Streak textures are single clean shapes.** Check the texture at size in a pick sheet; a blurry clump of lines
   reads as a smudge when stretched.
6. **Flipbook decals only at their authored scale, after viewing every frame.** Tiling surface textures (the MeshFlip
   orb frames are black diagonal noise) need the large mesh they were made for (≥ 13 studs); never on a small
   mesh near the camera. At least 16 frames per second of life, or use a static decal with RotSpeed instead.
7. **Charges spin up, impacts spin down:** a charge swirl's RotSpeed rises (6 → 18) as the charge builds; impact
   and residue spin decays (5 → 0.3, 15 → 0).
8. **Held movement states (sprint, run auras) fork the [Da] ConstantVFX rig, not a one-shot dash** (2026-11-13,
   sprint build): mesh stamps re-emitted at Rate 5-7 with a fade-in, world-anchored, spacing = speed. Re-emitting the
   0.06 s speed-line sprites with the stamps leaves 0.3 alive (blinking): keep them on the one-shot kick-off only.
   Count the stamp's real size first: 8501563708 is 37.79 x 50 x 50 native, so the [Da] DASH scale (0.578, 0.482,
   0.482) is a 24-stud dome; a state held most of the time gets a whole-set scale (0.6 was used) and fainter decal.
   Dark twins of streaks stay co-located (speed 0): a twin thrown back at 150 studs/s flies into the player's camera.

## 7. Runtime
`runtime/MeshLayers.lua` plays this model: one RenderStepped loop; CFrame and Part.Size and SpecialMesh.Scale/Offset
each on their own curve; transparency keyframes (fade-in supported) on decals or the part; decaying RotSpeed
integrated about the mesh's axis; MaxInitRot and SpreadAngle; NumberRange durations; Rate pulses; decal flipbooks;
hold-then-sink for props. Template attributes are documented at the top of the file.
