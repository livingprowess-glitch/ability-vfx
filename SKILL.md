---
name: ability-vfx
description: Build, script, review and tune Roblox front-end ability VFX at shipped-game quality, from a measured study of a full client effect system (217 ability modules, 14,900 particle emitters, 549 mesh layers, 770 beams) plus the mesh-first house style from the user's vfx-artist study (about 16 Start/End mesh layers per hero hit on the Forge property model: decaying spin, random initial rotation, decal-on-mesh with HDR glow, negative-scale bands, mesh flipbooks) and a searchable catalog of 3,988 quality-graded textures and 220 VFX meshes with native sizes and thumbnails. Use whenever asked to make or script an ability effect on the client (beam, projectile, slash, slam, dash, grab, aura, transformation, hit effect, ultimate, cutscene), to write the effect dispatcher / EmitParticles / mesh-emit runtime, to add camera shake, FOV, blur, flashes, highlights, lights or a distortion bubble to an ability, to choose particle textures or VFX meshes, or to explain why an effect's timing, lighting, camera, mesh rotation/size/position or particle property is what it is. Also use when an ability "has no impact", looks flat, cheap or mistimed.
---

# Ability VFX (front-end effects and the scripting that drives them)

Two sources. The references, breakdowns and catalog were measured from one shipped combat game's client effect
system and written up in our own words; numbers are medians and ranges across real abilities, and reasons marked
`(inferred)` were not provable from the code. That game is particle-carried. The **house style** comes from the
user's `vfx-artist` study (github.com/livingprowess-glitch/vfx-artist) and is **mesh-carried**: it is in
`reference/mesh_first.md` and it wins wherever the two disagree.

**Before anything else: follow `PROTOCOL.md`** (load the sources in full, write a rules ledger with
citations, design with a cited value for every layer, view every asset, audit yourself and with a fresh subagent).
It applies to every build, review and fix, including small ones. Building from a general impression of this skill
is the failure it exists to prevent.

**Three hard rules**

1. **Never guess an asset id.** Every texture and mesh id you put in an effect comes from `tools/pick.py`, and
   you have **Read the pick sheet image** it wrote and can say in one line why that asset fits. If nothing fits,
   say so; do not invent an id or reuse one from memory.
   **Start from the proven set**: `grep -i <role> catalog/study_textures.tsv` and Read `catalog/study_sheets/<role>_*.png`;
   those textures carry the user's A+/S study effects. Then `pick.py` for anything the study set lacks.
   **Use only grade A and B textures** (study textures count as proven). A grade C texture is a last resort: use it only when the picker shows
   it as LAST RESORT and no A/B texture can do the job, and tell the user which one and why. Never use grade D.
2. **Meshes carry hero effects.** Any hit, slam, burst, charge, pillar, dash or ultimate is designed **mesh stack
   first**, as a band table (hot ≈ 0.2 s / body 0.4-0.7 s / residue 1-2 s). Layer counts in the references: about
   16 per hero hit (StarStruck), 5-7 per beat for a wind-up or charge (Startup, MeshFlipSUCCESS), 3-4 pulsed layers
   for a dash (Dash); dark twins count. Particles are added afterwards as accents: impact flash, sparks, smoke,
   debris, strobes. If the effect's shape and direction stop reading when every particle is removed, it is built
   wrong. Read `reference/mesh_first.md` (property model §2, recipes §4) before every build.
3. **Read before you build.** Find the closest reference ability in `breakdowns/INDEX.md` and the closest mesh
   recipe in `reference/mesh_first.md` section 4, read them, then read the reference file for each layer type you
   will use. Quote the numbers you are borrowing.

## Workflow for a new ability effect

1. **Classify each beat of the ability** by the row names of the lookup table in
   `reference/camera_screen_lighting.md` §15: light hit, heavy hit, projectile launch, beam, AoE slam, ultimate,
   transformation. A compound ability uses one row per beat (a projectile that bursts = "projectile launch" at
   the cast, "AoE slam" at the impact). The row fixes the shake, flash, blur, FOV and light budget.
2. **Find 1-3 reference abilities**: `grep -i <category or technique> breakdowns/INDEX.md`, read those files.
3. **Write the beat sheet** before any instance: wind-up → impact frame (t = 0) → +0.05-0.15 s echo → 0.25-0.5 s
   screen effects end → 1-3 s residue → cleanup. Each beat lists meshes first, then particles, sound, camera, light.
4. **Design the mesh stack** for each beat: a table of layers (mesh, decal + HDR colour or Neon colour, start ->
   end size per axis, move, yaw, spin, duration, start transparency, band), each row a recipe from
   `reference/mesh_first.md` section 4 scaled by one factor, on the property model in section 2. Only then list
   the particle accents.
5. **Pick assets by looking** (see below). One pick per role in the stack; meshes with `pick.py mesh`, decals for
   meshes with `pick.py tex <words> --class Decal`.
6. **Author templates** (mesh layers as `Start` + `End` Models with the attributes read by `runtime/MeshLayers.lua`; disabled emitters with `EmitCount` / `EmitDelay` / `EmitDuration`): `reference/runtime.md` §5.
7. **Script the module** against the runtime contract (`Fire(params)`, cull, clone, emit, schedule destroy):
   `reference/runtime.md` §2-§9 has an original reference implementation to adapt to the project's own pipeline.
8. **Self-check** with the checklist at the bottom, then capture or playtest it.

Work in the project through whichever Studio tooling the session has; the `ro-dev` skill covers safe Studio
editing. This skill does not need Studio to be read.

## Picking textures and meshes

```bash
python tools/pick.py tex ring spiky --flipbook none --top 18
```
```bash
python tools/pick.py tex smoke --flipbook 8x8 --min-uses 3
```
```bash
python tools/pick.py mesh swirl --family "wind swirl"
```
```bash
python tools/pick.py tex "ring|swirl|spike" --class Decal
```
```bash
python tools/pick.py id 8501563708 134323380005873
```
```bash
python tools/pick.py stats
```

```bash
python tools/pick.py tex "ice|frost|crystal" --not blood --class PE
```

- Words match the visual name, look description, tags, role/family, the names the reference game gave the
  emitter, and the modules that use it. `"a|b"` = either (keep the quotes), `--not word` = exclude.
- Mesh rows list the decal textures worn on that mesh: view them with `pick.py id <ids>` (also writes a sheet).
- 8x8 flipbooks are too small to judge in a sheet; for those lean on the look text, role and measured usage, and
  say you did. If no asset fits (e.g. a specific weapon shape), say so and propose making one; do not force a
  near miss silently.
- Each row shows how the game actually used the asset: flipbook grid/mode/fps, median lifetime, peak size, speed,
  LightEmission, orientation, colours, typical EmitCount; for meshes: median size, material, transparency, the
  decal textures worn on it, drive system and scale behaviour. Start from those values.
- It prints `PICK SHEET: <path>.png`. **Read that image**, then choose. State the choice as
  `tex <id> (<name>): <why it fits this beat>`.
- **Quality grades** (`catalog/quality.tsv`, shown on every row and in front of each sheet label): A excellent,
  B good, C weak, D broken or unusable (moderated "unavailable" placeholders, blank, baked square background).
  The picker hides C and D by default, ranks A above B at equal relevance, adds C only when fewer than 4 A/B
  textures match (marked LAST RESORT), and collapses duplicate uploads of the same image onto one id.
  Prefer A for the hero layers (core flash, main ring, slash, the shape the eye lands on); B is fine for
  supporting layers. `--min-grade C` shows weak ones on purpose, e.g. to compare.
- Between equal grades, prefer assets with many uses (proven, and their measured settings are reliable).
- `catalog/vfx_assets.xlsx` is the same catalog as a spreadsheet with embedded thumbnails for the user to browse.
  `catalog/textures.tsv` and `catalog/meshes.tsv` are the grep-able source.
- These ids belong to other creators' uploads. Tell the user when an effect depends on them, and offer to swap in
  their own uploads of similar shape if they want to own every asset.

## Reference map

| Read | For |
|---|---|
| `reference/runtime.md` | Dispatcher, module contract, culling distances, clone/destroy lifecycle, the full emit attribute schema, sound, threading, animation sync, reference implementation |
| `reference/utilities.md` | DistortionBubble and DistortionBubbleTrack (glass refraction), MeshEmitModule, Tween, ground rocks/crater debris, physics sparks, lightning, blood, screen helpers: parameters, real call values, re-implementations |
| `reference/camera_screen_lighting.md` | Shake, FOV, blur, colour correction, flashes, bloom, highlights, point lights, lighting swaps, cutscene camera: measured distributions, timing vs the hit, per-class lookup table |
| `reference/mesh_first.md` | **The house style. Read first.** The Forge mesh property model (curves, RotSpeed, MaxInitRot, SpreadAngle, decal-on-mesh faces and HDR, negative scale, the 8501563708 band axis, flipbooks), 15 rules with evidence, 36 exact recipes from the vfx-artist breakdowns, checklist |
| `runtime/MeshLayers.lua` | The mesh-layer runtime that plays that model (one RenderStepped loop, all attributes documented at the top) |
| `reference/vfx_artist_mesh_layers.md` | Every mesh layer of the 11 vfx-artist reference effects with exact numbers (mesh, decal, HDR colour, sizes, motion, rotation, timing, easing, transparency) |
| `reference/mesh_vfx.md` | How the measured game used meshes: Start/End authoring, both of its runtimes, size ratios, rotation, position, duration, easing, transparency, materials, per-family reasons, 12+ worked examples |
| `reference/particles_stier.md` | **The particle authority.** How the user's A+/S study effects (`Workspace.study`) build hits, flipbooks, curves, lines, air, smoke, ground, dark layers and mesh blending, with numbers and paths; outranks `particles.md` / `particle_stacks.md` |
| `breakdowns/study_*.md` | The five study effects in full: every particle role with all curve keys, texture verdicts, mesh layers, 23-25 rules each |
| `catalog/study_textures.tsv`, `catalog/study_sheets/<role>_*.png` | Every texture the study effects use (309), with role, flipbook, LE, Brightness, lifetime, size; sheets grouped by role. Pick proven textures here first |
| `reference/particles.md` | Roles, every ParticleEmitter property with values per role and why, one full recipe per role, dark layers (measured particle-led game: below `particles_stier.md`) |
| `reference/particle_stacks.md` | How roles combine in a burst, size/lifetime ladders, EmitDelay staggering, value structure, element palettes, worked stacks |
| `reference/beams_trails.md` | Beam layering, attribute animation, trails on weapons, limbs and projectiles |
| `breakdowns/INDEX.md` | Every studied ability: category, length, techniques, file. `breakdowns/<Module>.md` = timeline, camera, meshes, particles, scripting, what to steal |
| `reference/findings/findings_{A,B,C,D,mesh,particles}.md` | Cross-module patterns: recurring timings, layer recipes, house values, old-vs-new differences, and each group's ten best reference abilities |
| `reference/corrections.md` | The user's feedback on effects built with this skill. Create on first correction; read before every build |

## The rules that matter most

**Timing**
- Everything for the hit fires on one frame: burst, mesh layers, sound, shake, flash, light. Sequence comes from
  *lifetimes*, not waits: big layers are short (flash/glow 0.5-0.67x the ring's life), small layers are long
  (sparks, debris, smoke 2.6-3.3x). `EmitDelay` is the exception: 0.05 s (contact then spray), 0.15-0.2 s (echo ring).
- Screen effects are over by ~0.5 s; world residue lasts 3-5 s. The camera lets go fast, the ground remembers.
- Fire from the gameplay beat (swing, confirmed hit). Split multi-beat abilities into modules; no long wait chains.

**Particles (S-tier: `reference/particles_stier.md` is the authority; read it before any emitter)**
- **LightEmission 0 + Brightness 5-50 is the default for energy** (64 % of the study's 806 emitters). LE 1 only for
  faint air (Brightness 0.01-2) and textures painted on black. LE -1..-10 with Brightness 15-50 only on < 0.1 s
  saturated hot shapes.
- **Flipbooks for anything that moves or changes shape** (51 % of study emitters, mostly 4x4 OneShot). Lifetime sets
  the fps: hits 80-400, slashes 40-107, fire 15-50, wind 8-32, ground 2-15. Flipbooks keep flat transparency.
- **A hit is 5-7 different silhouettes**, 0.03-0.1 s, fully opaque, dying by size on an 18-19-key ease, over a black
  twin; plus a hold-then-cliff ring and one faint growing ring.
- **Curves have 6-20 eased keys with envelopes**; squash animates against size; transparency holds then cuts with a
  random envelope; `-50` transparency hardens a soft texture.
- **No streams**: lines are single fast particles, burst volumes along the shape, trails, beams or rotating crescent
  flipbooks; strobes are 0.3-0.5 s rate windows with big size/squash envelopes.
- Bursts, not loops: emitters ship disabled and fire `Emit(EmitCount)`; median count 2.
- Travelling particles: high speed with Drag 1-10 (smoke also TimeScale 0.6-0.85), so they stop dead and hang.
- ZOffset ladder: glow -1..-0.5 < dark discs < slash crescents 0.5 < puffs 1 < sparks and disc bursts 3 < hit stars 3-4.

**Colour and value**
- One saturated hue family per effect; mesh and particle colours match to the hex. Big particle shapes are white or
  grey textures; Color + Brightness carry hue and value.
- **Every bright layer has a dark partner**: same texture family at `#000000` / Brightness 0, 1.1-2.5x larger,
  ZOffset behind, longer-lived (TimeScale 0.7). LightEmission on a black layer dials how much it darkens (0 full,
  0.6 ≈ 40 %). Dark often fires first (0.1 s before its white twin).
- Colour ramps burn to black while still opaque (fire `#FF3C15 → #661111 → #000000`); additive gradients fade by
  colour (white → black). Hit stars may start black and end on the hue.
- LightInfluence 0 on energy, 0.5-1 on matter (smoke, dust, rocks).

**Meshes (they lead; property model and recipes in `reference/mesh_first.md`)**
- About 16 mesh layers per hero hit in three bands: hot ≈ 0.2 s (start fully visible, fade linearly), body
  0.4-0.7 s, residue 1-2 s (start at 0.9-0.96). A 0.1 s mesh is the impact frame, a 1 s mesh the follow-through.
- Neon layers are white, grey `#A3A2A5` or black. Saturated Neon only on two ≤ 0.2 s hot layers. Glowing shells
  use mid-value colours.
- Decal on mesh: invisible part + SpecialMesh + ONE decal face (Top+Bottom only for flat rings), only the decal
  fades (0.6-0.85 start), HDR `Decal.Color3` (21.78 bloom, 1.96 textured, one channel ~10 for saturated, black
  for the twin). Mesh 8501563708 is a band with its axis on X: turn it (0, 180, -90) and use negative scale so the
  decal draws on the inner wall. Scale eases outCubic, Part.Size gentler.
- Every layer: Start -> End outCubic, non-uniform (ring <-> needle, column -> disc), plus decaying RotSpeed
  (5 -> 0.3, 15 -> 0), a random initial rotation and a spread tilt. Half the layers travel back or implode.
- Ground rings drop as they expand; pillars and shells rise from under the floor; rings pulse by re-emitting at
  Rate 5-6; dashes leave Rate 5 world-anchored stamps; pillars hold then snap.
- Use `runtime/MeshLayers.lua`; it plays all of the above.

**Camera, screen, light**
- Shake at the impact point with a range, on the impact frame, as (duration, intensity): light hit (0.15 s, 15), heavy
  hit (0.25 s, 30-45), AoE slam (0.4-0.5 s, 60-80); 100+ only for one signature beat. Longer than 1 s stays under ~35.
- Contrast flash (contrast 2, saturation -1, 0.1 s in + 0.1 s out) is the impact frame; about one ability in
  eight earns it. Heavier screen effects are rarer: keep the pyramid (shake 44%, light 20%, highlight 15%,
  contrast flash 13%, colour flash 7%, blur/FOV/bloom 1-3%).
- Lights are flares: range 10-15 → 40-90 in 0.2-0.35 s, then brightness and range to 0 in ~0.35 s. No shadows.
- New post-effect instance per use, destroyed after; restore FOV/lighting to captured values through one exit path.
- Distortion bubble: inverted sphere, Glass, Transparency ≥ 1 (2 in the template), invisible Highlight child,
  16-20 studs collapsing to zero in ~0.4 s for slams. Pure refraction: no colour, reads on any background.

**Runtime**
- One dispatcher, `name -> Fire(params)`; requests carry who/where/size/colour/duration only, tuning lives in
  template attributes. Cull by camera distance at the top of `Fire` (300 default, 150-200 small, 70-85 per-frame work).
- Clone, never mutate templates. Parent to one debris folder every raycast excludes. Set the destroy time at
  creation: last emit + longest lifetime + margin (3 s for a typical burst).
- Play an asset with the runtime that authored it. The reference game often fires curve-authored mesh layers
  through the plain tween path, which silently drops their duration (falls back to 0.1 s), delay and spin. Your
  runtime should read the full attribute set and warn on attributes it does not understand.
- Clone sounds, jitter pitch 0.9-1.1 on repeatable ones. Re-check `Parent` after every yield.

## What this skill does not decide
- Gameplay ownership: who simulates a projectile, how the hit position reaches the client, hitbox sizes. Take
  those from the project (see `ro-dev`); scale reference effect sizes to the project's real AoE radius.
- Real projectile flight time: the references document cosmetic bolts (0.15-0.22 s). Use the gameplay speed.
- Sounds: breakdowns list the sound ids and timing each ability used, but there is no sound catalog.
- Where a reference file's general statement disagrees with a catalog row (e.g. the material a mesh was used
  with), the catalog row is the measurement; say which you followed.

## Never ship
- A hero effect whose main shape is particle cards; fewer mesh layers than its weight-class budget.
- One emitter or one mesh doing a whole role; a uniform-scale opaque Neon sphere; a ring that only scales.
- A small decal stretched over a long or thin mesh (it pixelates); saturated Neon on a layer that lives past 0.2 s.
- Choppy continuous motion: sparse streams (Rate × Lifetime < 6), pulses that pop in, sprite streaks used as gathering
  lines, a cloned black twin on a random-position stream, a flipbook on a mesh smaller than it was authored for
  (`reference/mesh_first.md` §6).
- Additive-only stacks with no dark layer; hue on the big shapes.
- Beginner particles (the user's grade for the Getsuga builds): LightEmission 1 on energy, static single sprites
  where a flipbook belongs, 2-3 key curves, one fading glow as "the hit", sprite streams for lines.
- `task.wait` chains for stagger; emitting from templates; destroying a live emitter's parent to stop it.
- Shake on wind-up, FOV restored to a constant, edits to the map's main ColorCorrection, bloom without a stack guard.
- Dead attributes and two timings on one layer; zero-size Start poses; start transparency far above 1.
- An asset id you have not looked at, or a grade D texture.

## Checklist before showing an effect
- [ ] Beat sheet exists; every hit-frame element fires in the same call; cleanup time set at creation.
- [ ] Mesh stack designed first as a band table, every row a named recipe from `reference/mesh_first.md` §4;
      the checklist in its §5 passes (colours, start transparency, one decal face, band axis, spin, drop/rise).
- [ ] Remove every particle in your head: the shape and direction still read from the meshes alone.
- [ ] Particle accents: one hue, a dark twin, ladder of lifetimes (big short, small long).
- [ ] Camera/screen/light values taken from the lookup table for this weight class, all over by ~0.5 s.
- [ ] Every texture and mesh id came from a pick sheet you read; each has a one-line reason.
- [ ] Every texture is grade A or B (any grade C is named to the user with the reason); no grade D.
- [ ] Culling distance set; templates untouched; nothing yields at module top level.

## Maintaining the study
`tools/` rebuilds everything from a place file: `rbxlx_extract.py` (place → scripts, instances), `vfxdump.py`
(compact subtree dump), `build_catalog.py usage|sheets|merge|xlsx`, `fetch_thumbs.py`, `build_index.py`,
`grade_quality.py` (texture quality grades), `studio.py` (command-line client for the official Roblox Studio MCP). `vfxlab/lab.py` (record an effect in motion from a fixed camera, frame sheets in ms, coverage per layer group, rule lint, side-by-side against a study effect; `measure` / `match` hold a build to its base reference in numbers, `profile` builds per-role targets, `audition` shows a texture moving at its size; `vfxlab/restore.py` rebuilds the study effects in any place; see `tools/vfxlab/README.md`). Every build is an original design by default (a fork of a base reference only when the user asks) and passes `match` against a reference of its role before the user sees it (PROTOCOL Phase 1b and Phase 5.5). See `tools/README.md`. To add a new
reference game or new assets: extract, run `usage`, fetch thumbnails, tag the new sheets, grade them
(`grade_quality.py metrics`, `sheets`, grade by eye, `merge`), then `build_catalog.py merge` and `xlsx`.
