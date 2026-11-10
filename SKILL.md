---
name: ability-vfx
description: Build, script, review and tune Roblox front-end ability VFX at shipped-game quality, from a measured study of a full client effect system (217 ability modules, 14,900 particle emitters, 549 mesh layers, 770 beams) plus a searchable catalog of 3,941 textures and 180 VFX meshes with thumbnails. Use whenever asked to make or script an ability effect on the client (beam, projectile, slash, slam, dash, grab, aura, transformation, hit effect, ultimate, cutscene), to write the effect dispatcher / EmitParticles / mesh-emit runtime, to add camera shake, FOV, blur, flashes, highlights, lights or a distortion bubble to an ability, to choose particle textures or VFX meshes, or to explain why an effect's timing, lighting, camera, mesh rotation/size/position or particle property is what it is. Also use when an ability "has no impact", looks flat, cheap or mistimed.
---

# Ability VFX (front-end effects and the scripting that drives them)

Everything here was measured from one shipped combat game's client effect system and written up in our own
words. Numbers are medians and ranges across real abilities, not taste. Reasons marked `(inferred)` in the
references were not provable from the code.

**Two hard rules**

1. **Never guess an asset id.** Every texture and mesh id you put in an effect comes from `tools/pick.py`, and
   you have **Read the pick sheet image** it wrote and can say in one line why that asset fits. If nothing fits,
   say so; do not invent an id or reuse one from memory.
   **Use only grade A and B textures.** A grade C texture is a last resort: use it only when the picker shows
   it as LAST RESORT and no A/B texture can do the job, and tell the user which one and why. Never use grade D.
2. **Read before you build.** Find the closest reference ability in `breakdowns/INDEX.md`, read its breakdown,
   then read the reference file for each layer type you will use. Quote the numbers you are borrowing.

## Workflow for a new ability effect

1. **Classify each beat of the ability** by the row names of the lookup table in
   `reference/camera_screen_lighting.md` §15: light hit, heavy hit, projectile launch, beam, AoE slam, ultimate,
   transformation. A compound ability uses one row per beat (a projectile that bursts = "projectile launch" at
   the cast, "AoE slam" at the impact). The row fixes the shake, flash, blur, FOV and light budget.
2. **Find 1-3 reference abilities**: `grep -i <category or technique> breakdowns/INDEX.md`, read those files.
3. **Write the beat sheet** before any instance: wind-up → impact frame (t = 0) → +0.05-0.15 s echo → 0.25-0.5 s
   screen effects end → 1-3 s residue → cleanup. Each beat lists particles, meshes, sound, camera, light.
4. **Pick assets by looking** (see below). One pick per role in the stack.
5. **Author templates** (disabled emitters with `EmitCount` / `EmitDelay` / `EmitDuration` attributes; mesh layers
   as `Start` + `End` Models with `Duration`): `reference/runtime.md` §5, `reference/mesh_vfx.md` §1.
6. **Script the module** against the runtime contract (`Fire(params)`, cull, clone, emit, schedule destroy):
   `reference/runtime.md` §2-§9 has an original reference implementation to adapt to the project's own pipeline.
7. **Self-check** with the checklist at the bottom, then capture or playtest it.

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
| `reference/mesh_vfx.md` | Mesh layers: Start/End authoring, both runtimes, size ratios, rotation, position, duration, easing, transparency, materials, per-family reasons, 12+ worked examples |
| `reference/particles.md` | Roles, every ParticleEmitter property with values per role and why, one full recipe per role, dark layers |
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

**Particles**
- Bursts, not loops: emitters ship disabled and fire `Emit(EmitCount)`; median count 2. Richness is 5-9 roles
  layered (about 18 emitters, 59 particles per effect group), never one emitter with a big count.
- Half of all emitters are flat `VelocityPerpendicular` sprites (rings, wind, crescents) with near-zero speed that
  grow along an ease-out size curve (33% of peak at t = 0.1, 80% at 0.5) and fade from ~0.45 transparency.
- Travelling particles: high speed with Drag ~5 (3-9), so they cover their distance in the first third of life and hang.
- Small solid particles shrink to 0 at constant opacity; big soft ones keep size and fade.
- Flipbooks are OneShot: fps = frames / lifetime. Random start only on variant sheets (debris, blood).
- ZOffset orders the stack: flat 0, smoke 0.7-1, glow 1.4, sparks/lines/flash 2, lightning 3.

**Colour and value**
- One hue per effect. Big shapes are white/grey; the hue lives on sparks, lines, glow and HDR decals, pushed with
  Brightness (~10 on saturated layers), not with colours above 1.
- 80% of effect groups have a dark layer: a twin of the bright layer (same texture, size, life, count, timing)
  with LightEmission -1 and Brightness 10-25, or Brightness 0, or black. Without it the effect washes out.
- Smoke and dust take scene light (LightEmission 0.1-0.5, LightInfluence 0.35-0.7) and never go below ~0.3 transparency.

**Meshes**
- A layer is a `Start` pose and an `End` pose tweened Cubic Out; templates are stored invisible.
- Scale non-uniformly (83% do): grow the travel axes 3-5x, collapse a ring's thin axis to 0.05-0.2x.
- Stagger by duration, not delay: 3-5 layers, 3+ different meshes, 0.1-0.25 s flash / 0.3-0.6 s body / 0.7-1.3 s tail.
- Rotate what has streaks (swirls 90-180° about their axis; use 175, not 180), never plain rings.
- Every layer moves about half its size: rings and domes sink into the floor, swirls and pillars rise, directed
  layers push along the attack line.
- Meshes stay white/grey and translucent (neon volumes start at 0.7-0.9 transparency); hue comes from HDR decals
  (2-10x) on an invisible shell mesh and from particles. Negative start transparency (-1 to -3) = hold then fade.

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
- One emitter or one mesh doing a whole role; a uniform-scale opaque Neon sphere; a ring that only scales.
- Additive-only stacks with no dark layer; hue on the big shapes.
- `task.wait` chains for stagger; emitting from templates; destroying a live emitter's parent to stop it.
- Shake on wind-up, FOV restored to a constant, edits to the map's main ColorCorrection, bloom without a stack guard.
- Dead attributes and two timings on one layer; zero-size Start poses; start transparency far above 1.
- An asset id you have not looked at, or a grade D texture.

## Checklist before showing an effect
- [ ] Beat sheet exists; every hit-frame element fires in the same call; cleanup time set at creation.
- [ ] 5-9 particle roles, one hue, a dark twin, ladder of lifetimes (big short, small long).
- [ ] 3-5 mesh layers, 3+ meshes, non-uniform scale, different durations, each one moves; streaked ones rotate.
- [ ] Camera/screen/light values taken from the lookup table for this weight class, all over by ~0.5 s.
- [ ] Every texture and mesh id came from a pick sheet you read; each has a one-line reason.
- [ ] Every texture is grade A or B (any grade C is named to the user with the reason); no grade D.
- [ ] Culling distance set; templates untouched; nothing yields at module top level.

## Maintaining the study
`tools/` rebuilds everything from a place file: `rbxlx_extract.py` (place → scripts, instances), `vfxdump.py`
(compact subtree dump), `build_catalog.py usage|sheets|merge|xlsx`, `fetch_thumbs.py`, `build_index.py`,
`grade_quality.py` (texture quality grades), `studio.py` (command-line client for the official Roblox Studio MCP). See `tools/README.md`. To add a new
reference game or new assets: extract, run `usage`, fetch thumbnails, tag the new sheets, grade them
(`grade_quality.py metrics`, `sheets`, grade by eye, `merge`), then `build_catalog.py merge` and `xlsx`.
