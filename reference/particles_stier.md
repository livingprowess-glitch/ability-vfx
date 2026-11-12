# S-tier particles (the user's A+/S study set)

**Read this before writing any ParticleEmitter.** It outranks `particles.md` and `particle_stacks.md` (those describe
the measured particle-led game) wherever they disagree. Source: `Workspace.study` in the user's place, five effects
the user grades A+ to S: `VFX` (slash / explosion / dash kit, 151 emitters), `vfx` (impact / kill, 57),
`claw_ability` (violet claw jab + slashes, 217), `fire_slash` (fire slash, 311), `idfk` (jump / slash / slam, 70).
Per-effect evidence with instance paths: `breakdowns/study_*.md`. Every texture they use: `catalog/study_textures.tsv`
and the sheets in `catalog/study_sheets/`. Aggregates below are over all 806 emitters.

The user's verdict on the builder's earlier particles: "painfully mediocre, almost a beginner". The habits that
earned it, and what the study does instead:

| Beginner habit | S-tier study (all five effects agree) |
|---|---|
| Static single-image sprites | **51 % of emitters are flipbooks** (382 of 806 are 4x4). Static sprites are kept for stars, glows, rings, sparks. |
| LightEmission 1 for "energy" | **LightEmission 0 on 64 %**; LE 1 on 13 %, almost only faint wind at Brightness 0.01-2 and textures painted on black. Value comes from **Brightness 5-50 at LE 0**. |
| 2-3 key curves | Size curves have a **median of 6 keys, 11-20 on eased ones**, usually with a ±10-25 % envelope. 2-key curves only where a flipbook or spin already animates the sprite. |
| Continuous sprite streams for lines | **No emitter streams for long.** Lines are single fast particles, burst volumes along the shape, beams, trails, or rotating crescent flipbooks. Rate windows exist only as 0.3-0.8 s strobes. |
| Many beams stacked for one shape | At most 2-4 beams per shape, each with a different job (core / body / shadow, or a value gradient). The fire slash uses **zero** beams. |
| One fading glow per hit | A hit is **5-7 different silhouettes** with staggered lifetimes, cut while still opaque, over a black twin. |

---

## 1. Value and light (the biggest single difference)

1. **LE 0 + Brightness is the default for energy.** LE 0 renders the texture as an opaque-ish painted shape; Brightness
   5-50 pushes it toward the colour's full value without additive wash. 61 % (VFX), 72 % (vfx), 75 % (claw), 61 %
   (fire_slash), 59 % (idfk). Hot core sprites: LE 0, Br 15-25 (vfx `KILL.Impact.*`, fire_slash `S/impact.*`).
2. **LE 1 only for air and for black-background textures**: wind and gradient rings at Br 0.01-2 (they must stay
   faint), textures painted on black (the black disappears additively: idfk `J|S.Impact.Down.Images/Add21`).
3. **Negative LightEmission (-1 to -10) with Brightness 15-50 on the hottest, shortest, saturated shapes** (< 0.1 s:
   core flashes, tip pops, sparkle rims, embers that must stay red on top of bright layers). It keeps the hue
   saturated instead of washing to white. claw `Jab.Impact.*` LE -5 Br 25-50; VFX `Slash.Impact.Star15` LE -1 Br 8-40;
   fire_slash embers LE -1..-7 Br 15-40. Never on soft glows.
4. **Every bright layer has a dark partner** (17-43 per effect): the same texture or texture family at
   `#000000` / Brightness 0, **1.1-2.5x larger, ZOffset behind (-0.1 to -2.5), and longer-lived** (TimeScale 0.7 or
   +0.1-1 s). It is what makes the bright layer read on any background. VFX `HitFX2` 2.6→32.5 behind ~20-stud stars;
   claw black stab spike 1.1x behind the violet one; fire_slash 43 black emitters.
   - **LE on a black layer is a darkness dial**: LE 0 = full darkening, 0.6 ≈ 40 %, 0.9 almost none (fire_slash `C/floor.*`).
   - **Dark before light**: a black ring fires 0.1 s before its white twin (claw / idfk `Shockwave.1` vs `1_wite`).
   - **Sandwich**: red copy behind (Z -2.5), black clumps (Z -0.6, TimeScale 0.7), red flecks in front (Z +1) (idfk `Slam.Misc`).
5. **Colour ramps burn to black while still opaque.** Fire `#FF3C15 → #661111 @0.615 → #000000`, opaque until 0.77
   (fire_slash `S/slash parts.*`); slash crescents hot orange → `#190801` by 0.18-0.66 → black (idfk). Hit stars can
   run the other way, **black first, orange last** (`0:#000000 .261:#100502 .536:#C03D1C 1:#FF6C0A`): a dark first frame.
   Additive gradients fade **by colour** (white → black on LE 1) so they reach zero before transparency does.
6. **One saturated hue family per effect** (claw: violet `#871EFF-#B031FF` ending in red on 87 emitters; other hues
   are single accents). Mesh and particle colours match to the hex (idfk `#FF8419` / `#FF8418`).
7. **LightInfluence 0 on energy, 0.5-1 on matter** (smoke, dust, rocks): 204 of 217 claw emitters are LI 0.

## 2. Hits and flashes

1. **A hit = 5-7 different silhouettes**, not one sprite scaled up (VFX `Start.Misc.*`, idfk `J|S.Impact.*` 4-5 star
   textures, claw 5 burst shapes). EmitCount 2-4 each with random rotation (`Rotation -360..360`).
2. **Flash lives are 0.03-0.1 s (2-6 frames) and stay fully opaque: `T 0:0 1:0`.** They disappear by size, not fade:
   shrink 15-50 → 0/1 on an 18-19-key exponential/S ease (claw: 40 % size at 25 % life). fire_slash: 44 such emitters,
   down to 0.003 s (one frame).
3. **Or ramp to full by t ≈ 0.5, hold, cut while opaque** (VFX size keys `0 .094 .14 .2 .254 .329 .39 .516 1`).
4. **Pop to full size inside the first 10 % of life** for burst particles: `0:0 0.1:2±1 1:0` (fire), `0:8.58 0.1:10.3`.
5. **Layer the flash by Brightness and ZOffset together**: sharp core Br 25 at Z +0.1, mid star Br 1 at Z -0.1, wide
   soft burst Br 0.5 at Z -0.2, a coloured twin behind (vfx `KILL.Impact`).
6. **Turn flat sprites into a 3D burst**: VelocityPerpendicular, SpreadAngle (-360, 360), Speed 0.02-0.04: each copy
   lands on a random plane and does not drift (VFX `Slash.Hit.Impact.*`).
7. **One faint ring at transparency 0.8 that grows 20 → 30** under an imploding flash (idfk).
8. **Shards**: 2x2 flipbook, VelocityParallel, Speed 155-201, life 0.063 (travel ≈ flash radius), a Br 1 copy at Z -0.5
   behind the Br 5 one (VFX `ShardVariant1`).

## 3. Flipbooks (how S-tier uses them)

1. **OneShot playback speed = frames / lifetime; choose the lifetime for the speed you want**:
   - hits: 80-400 fps (life 0.04-0.2 s): each particle shows 1-6 frames, and the *variety between particles* is the point;
   - slashes and crescents: 40-107 fps (life 0.15-0.4 s) (claw 40-53, idfk 40-107);
   - fire: 15-50 fps (0.3-1.0 s); wind: 8-32 fps (0.5-1.9 s); ground erosion: 2-15 fps (4-7 s).
   The jank to avoid is a sheet whose *readable motion* is skipped: an 8x8 sheet on < 0.5 s (VFX `EnergyVFX8`, 64 frames
   in 0.37 s), a 4x4 with 12 empty frames on 0.1 s (claw `stab impacts4`), a Loop at 16 fps on 0.2 s (idfk `Finished fade`).
2. **Let the frames do the fading**: flipbook sprites keep `T 0:0 1:0` (80 of 151 in VFX) or nearly flat; only
   non-flipbook glows get an animated fade.
3. **Hard shapes animate by flipbook, with constant size** (claw slash 4x4 OneShot at 40-53 fps, size 9-10 constant).
4. **Variant atlases**: Grid2x2 Random/PingPong at 0-3 fps with StartRandom = one random frame per particle (rocks).
5. **A slash crescent = 3-8 crescent flipbooks**, VelocityPerpendicular, Speed 0.001, **fixed Rotation per sprite**
   (-60 / -30 / 0 / 175...), stepped sizes (9.2 / 10.6 / 11.6 / 12), **RotSpeed 280-700 °/s** for a 70-175° sweep,
   life 0.09-0.4, two of them black or Br 0 (VFX `Slash.Slash.Slash.*`, claw `SlashN.M.Slash.*`, fire_slash `S/slash.*`,
   idfk `Slash.Attachment.*`). Three complementary layers: solid body, grow-in lead, sparkle rim (LE -10 Br 50,
   +0.1 s) ordered Z 0 / 0.1 / 0.2 (claw).
6. **Mesh flipbook via 16 decals** on one mesh, tint `#313131 → #FFFFFF`, EmitCount 3 at random yaw (fire_slash `M/charge`).

## 4. Curves craft

1. **Dense eased curves** (11-20 keys) with envelopes; 2-key only under flipbooks or spin.
2. **Transparency shapes**: hold-then-cliff for short hot sprites (opaque to 0.19-0.70 of life, then to 0.9 within
   0.16); shock ring `0:0 .128:0 .185:.693±.199 .648:.926±.074 1:1`; fire/sparks hold to 0.72-0.83 then **a random
   envelope cut** `≈0.867:0.519±0.481` so particles burn out at different moments; residue pop-in
   `1 → 0.6 @0.08 → 0.014 @0.12`, hold, long ease-out.
3. **Transparency below 0 hardens a soft texture** into a crisp cut-out: `-50` (claw `Jab.Lines.stab5/7/8/9`, a T 0
   copy of the same texture stays soft).
4. **Squash is a time curve** (220 of 806 emitters): shards 0.5 → -0.75 while growing; slash lines 2 → 5 while
   shrinking 11.25 → 0.75; speed lines spike to 8 at 22 % of life; bursts "splat then stretch" -0.5 → +1 with
   VelocityParallel and Drag 8-10; most of the stretch in the first 5-12 % of life. Static squash only to reshape a
   texture (6 for a floor gash, -0.65 for a slit).
5. **Spin only what has a direction**: radial rings Rotation ±360, RotSpeed 0; arcs and crescents RotSpeed 20-1000.
   Off-centre dot textures + RotSpeed ±200-400 = particles that tumble in arcs (fire_slash `OffCentered Spec`).
6. **TimeScale 0.4-0.9 slows one layer** (dark twins, smoke, a blurry crescent 0.12 → 0.3 s real) without touching the
   others.

## 5. Lines, speed and trails

1. **A speed line is one particle**: EmitCount 1, life 0.033-0.1, Speed 100-130, VelocityParallel, Squash 0 → 5 while
   Size 6 → 0, a black twin at Z -0.1 with Speed 150 and life 0.14 (vfx `impact.Line`, claw `Jab.Lines`).
2. **Long lines are burst volumes along the shape**: invisible elongated Parts (1.5 x 10 x 1.5) placed along the arc,
   n1 emitters fired once (fire_slash: 20 emitters x 5 segments = 100 unique flames at t = 0); debris from 4 Parts along
   a crescent, not from a point (claw).
3. **Random birth offset for free**: Speed ±1000 with Drag 1000 on a Box surface jitters ~1 stud and freezes (claw).
4. **Sweeps use trails on a spinning rig**: 4 arms spinning 180° in 1 s; bright trails life 0.2 Br 15; a black wind
   trail life 0.4 Br 0 as after-image (VFX `Slash.Trails.SpinModel`).
5. **Vertical streaks**: FacingCameraWorldUp, Squash 0 → 5, Size 15 → 1 over 0.1-0.2 s, co-located with a needle mesh (idfk).
6. **Strobes are short rate windows, not streams**: Rate 25-50 for 0.3-0.5 s, life 0.04-0.2, Size/Squash envelopes
   ±1.5-15 so every frame shows a new silhouette (fire_slash charge).

## 6. Beams (when they are used)

1. **2-4 beams per shape, each with a job**: core W1 9 Br 15 Z 1.2, ink band W1 24 Br 15 Z 1.0, shadow band W1 29 Br 0.5
   Z 0.8 (claw); or a wide textured body + a hot core at 1/4 width Br 50 Z +0.3; or bright + black twin (idfk).
2. **Or a value gradient of one shape**: widths 1.19 / 1.98 / 2.77 / 3.96 at Br 8 / 4 / 2 / 1, narrowest on top, plus one
   19.8-wide halo at 17 % opacity; the shape comes from CurveSize ±14.5, Width1 0 and a transparency window
   `0:1 .125:1 .239:.612 .446:0 .71:.019 .822:1` (VFX `Slash.Slash.Inner.Start.*`).
3. Radial shapes are 4 separate arms at 90°, not stacked copies. Arcs spin (360° in 0.3 s) while width → 0 in 0.2 s.

## 7. Air, smoke, debris, ground

1. **Wind is huge and almost invisible**: 15-28 studs, Brightness 0.01-0.3 or start transparency 0.57-0.92, expo-out
   size (half size by 10 % of life), thin arc textures spinning 55-580 °/s, 4x4 flipbooks with near-flat transparency
   (`0:1 .03:.918 1:1`, max 8 % opacity). Light and dark copies of the same wind texture (Br 1 LE 1 + Br 0 LE 0),
   random rotation, read as volume.
2. **Smoke is matter**: LI 0.5-1, grey ramp `#9D9D9D → #646464` (or `#939393 → #5B5B5B → #939393`), start transparency
   0.17-0.8, Speed 15-80 with Drag 2-10 and TimeScale 0.6-0.85 so it bursts, stops dead and lingers. **A pack of
   ~10 textures at EmitCount 2, not one texture at 20**; lifetimes staggered 0.3-1.9 s; pop-in by t 0.04-0.23; dark
   smoke behind the bloom (Z -1.7..-1.1); flame flipbooks reused as white dust skirts (Br 1, start 0.7).
3. **Sparks / specs**: constant size or a diamond (0 → peak at 0.5 → 0), late fade (≤ 25 % gone by 0.83), Drag 1-7
   against 18-82 speed, spin ±200-400, n 7-25, **12-18 % black**.
4. **Debris and embers separate by value and motion**: rocks Br 0.5, gravity -30..-149; embers Br 15 rising +15.
5. **Ground marks**: VelocityPerpendicular, EmissionDirection Top (or Bottom), SpreadAngle 0, Speed 0.001; 5-7 stacked
   black sprites with staggered lives 1.6-7 s and slow erosion flipbooks; scars **dark under light by ZOffset**
   (black crack 0.01 → red bursts 0.1 → black cut 2 → red streak 3); hot layers die in 0.2-0.4 s, black stays 1.5 s+.
6. **One long faint tail per burst**: a rotating broken ring, 1.75-2.9 s, starting 0.8 transparency, LI 0.6.
7. **One huge tint veil**: size 45 → 60, transparency 0.8 → 1, LE 0, Br 50, Z +5, life 0.3 at TimeScale 0.5 (idfk slam).

## 8. Blending particles with meshes

1. **Meshes own the silhouette, particles add texture inside it**: particle rings sit at ~0.55-0.8x the mesh ring
   (VFX 32-35 vs 35-45 studs; vfx glow 20 = mesh ring 20, shockwave sprites ≈ 0.55x).
2. **Or meshes are the faint outer outline**, 1.5-3x the particle size, transparency 0.6-0.96, living 0.25-2.5 s with
   decaying spin (7 → 1) after the particle hit is gone (fire_slash `M/*`).
3. **The flash hides the mesh pop**: flash size ≥ the mesh's frame-0 size (claw 15-50 vs 21; idfk 25-40 vs 35), and the
   flash dies (0.05 s) as the mesh narrows to a needle.
4. **Particle body 0.1 s after the mesh and flash beat** (VFX `Explosion.Misc` / `Slash.Hit` EmitDelay 0.1).
5. **Inhale → gap → exhale**: mesh wide → needle in 0.1 s, wait 0.05 s, needle → wide in 0.15 s (idfk).
6. **Shared rotated attachment**: slash mesh, beams and particle crescents sit under the same rotated attachment so they
   share one plane; mirror with EmissionDirection Bottom vs Top (claw).
7. **Dash flashes**: solid `#111111` Neon meshes with a Highlight FillTransparency -55, collapsing to a needle in
   0.125-0.243 s; dash particles stay small (≤ 2-stud wisps, VelocityInheritance 1) (VFX `Dash`).
8. **Lifetime tiers 2-3x apart**: hard shapes 0.03-0.1 s → slashes and meshes 0.2-0.4 s → wind 0.4-1.0 s → residue
   0.8-2.1 s (claw). Hold → release: one module re-fired with mesh durations x1.3-1.6 and particle lifetimes +0.8 s (vfx).

## 8b. Coverage (learned from the barrage review)
- Repeated units multiply coverage: copies alive = lifetime / interval. In the study, repeated pulses are faint
  (wind at 8-10 % opacity) or short (hit sprites 0.05-0.1 s); nothing opaque and large outlives one interval.
- Dark partners sit behind the bright layer from the player's view (ZOffset lower / further from the caster).

## 9. ZOffset ladder (fire_slash, consistent with the others)
glow -1..-0.5 < dark discs -1..0 < slash crescents 0.5 < box puffs 1 < disc bursts and sparks 3 < hit stars 3-4;
smoke 2-3 in front of floor rings; flat ground layers 0-0.1.

## 10. Texture verdicts (what works)

What the S-tier textures have in common (sheets in `catalog/study_sheets/`):
- **Hand-drawn, high-contrast silhouettes with lots of empty alpha**: anime smacks, cartoony shards, crescent winds,
  hooked fire licks, thin fibrous rings. White or grey, so Color and Brightness carry hue and value.
- **Animated sheets for anything that moves**: 4x4 winds, smacks, glowing stars, billowing smoke, fire licks, slash
  crescents; 2x2 for shards and rock variants.
- **Soft blobs only as glow under everything** (one per hit, behind at Z -0.5..-1).
- **Grade matters where the eye lands**: A-grade sheets (wind brush, star burst) carry the read; the few C/D-grade
  sheets in the study appear only at about 10 % opacity or as one of several overlapping layers (`study_vfx_impact.md`).
- **Haze peaks at 8-10 % opacity**; only the 0.1-0.2 s hit flashes and hit meshes are opaque (vfx impact).
What they avoid or what the breakdowns flag as weak: photographic clouds among cel puffs, cartoon props that clash in
style, sheets with many empty frames, 8x8 sheets on short lives, a hue set at Brightness 0 (lost).
Use `catalog/study_textures.tsv` (id, effect, emitter names, role guess, flipbook, LE, lifetime, uses) to pick from the
proven set first; every id there was used by an A+/S effect.

## 11. Checklist for any particle layer
- [ ] LE 0 + Brightness unless it is faint air (LE 1, Br ≤ 2) or a < 0.1 s saturated hot shape (LE -1..-10, Br 15-50).
- [ ] A dark partner (black / Br 0, 1.1-2.5x, Z behind, longer life) for every bright layer.
- [ ] Hits: 5-7 silhouettes, 0.03-0.1 s, opaque, die by size; a hold-cliff ring; one faint growing ring.
- [ ] Anything that moves or fades as a shape is a flipbook at the fps band for its role; flipbooks keep flat transparency.
- [ ] Curves eased with 6-20 keys and envelopes; squash animated against size where it should stretch.
- [ ] No streams: lines are single particles, burst volumes, beams, trails or rotating crescents.
- [ ] Smoke/dust lit (LI 0.5-1), a texture pack at n 2, staggered lives, TimeScale/drag so it stops and lingers.
- [ ] Particles sit at 0.55-0.8x the mesh rings, fire 0.1 s after the mesh beat, and a flash covers each mesh spawn.

## 12. Light hits and M1 combos (Workspace.MHA.M1s, `breakdowns/study_mha_m1s.md`)
A different budget from hero hits. Verified against the dump: 0 of 161 emitters and 0 of 48 mesh layers use
EmitDelay; decals are HDR 39.2 (44) and 10.0 (8).
1. **One package, one moment**: everything fires at t = 0; sequence comes from lifetime tiers (ink 0.05-0.23 s,
   domes 0.2-0.4 s, swirl 0.9 s, faint air 1-3.8 s) and per-layer TimeScale 0.1-0.95. (The "body 0.1 s late" rule
   in section 8 is a hero-hit pattern; light hits fire together.)
2. **White comes from the meshes, value from the particles**: decal meshes at HDR x39 (x10 on the cone) carry the
   bright; particles are grey or black, with only a few white sparks (Br 5) and one 0.157 s ring at Br 35. No hue.
3. **Push/pull dome pairs**: a half-sphere decal mesh collapses to a line while moving 3.4-9.7 studs forward while
   its partner grows from a line moving 2.1-5.9 back, both at once. Spiky-ring decal at 50 % with mostly empty
   alpha, so even 16-stud domes cover nothing.
4. **The core cools**: a ray-burst decal runs HDR 39 → x1 while fading over 0.53 s, random 360° roll per hit. Spin
   comes from Start/End rotation deltas (90-178°), RotSpeed 0.
5. **Black twins as ink**: 14 of 44 emitters per package are black or Brightness 0; negative LightEmission (-2 to -3)
   is used on BLACK layers to make the ink darker (section 1 rule 3 covers hot colours; this is the other use).
6. **Speed lines are single black shots that stop dead**: speed 27-343, Drag 100-401, 0.014-0.13 s real, squash
   flipping -3 → +3; ink slits are a star sprite squashed to -8.
7. **Rings and arcs are static sprites that spin (25-1342 °/s) and grow**; flipbooks (18 of 44) are kept for smoke,
   dust and chips. Size curves median 11 keys, half size by t 0.1-0.2.
8. **Air is big but faint**: ground ripple ≤ 12 %, smoke ≤ 14 %, echo ring ≤ 20 %, swirl meshes at 95 %
   transparency; particle rings at 0.44-0.63x the outer swirl mesh.
9. **Coverage**: combo cadence 0.778 s; nothing above ~20 % opacity outlives it; nothing over 6 studs stays more
   than 50 % opaque after ~0.06 s; all opaque black is hollow (rings, lines, smears).
10. **Combo escalation heavy → light → light → heavier**: HIT1 and HIT4 carry an 18-emitter impact package; HIT2
    swaps it for a 9-emitter ground kick; HIT3 drops it and tilts the whole package 42° (uppercut line); HIT4 is
    HIT1 scaled x1.159 in size and speed with the same timing and brightness.
11. **Placement**: every layer is laid out around one strike centre ~3.3 studs in front of the root (feet at y -2.5).

## 13. Lessons caught with VFXLab recordings (Ink Brawler, 2026-11-12; builder's own review, not yet user-graded)
- M1 flash silhouettes are sparks: 5-7 studs. At 10-14 studs, seen from the behind camera at 16 studs, they covered
  37 % of the view; at ~6 studs the combo peaks at 15 % and the swing arcs carry each hit.
- A decal drawn on both faces of a 60-stud lens mesh washes the whole floor; a bright white PointLight does the same
  on a light floor. Both read as "the screen went pale" for 0.4 s in a frame sheet.
- A long brush stroke from a beam needs: a beam texture used black (an ink plume on Color black reads as ink, on
  white as a white ribbon), soft ends in the transparency sequence (0 -> 1 over the first and last ~6 %), and an
  S-curve (endpoints turned so CurveSize bows the stroke).
- A dash seen from behind is edge-on: judge dashes from the side camera.
