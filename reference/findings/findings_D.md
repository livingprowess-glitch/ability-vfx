# Group D findings: cross-module patterns (49 effect modules)

Scope: the 49 `EffectModules` in study group D, about 6k script lines and 7.6k instances. There are 38 full breakdowns
in `breakdowns/<Module>.md`, 11 small ones in `breakdowns/_small_D.md`, and one row per module in
`breakdowns/_index_D.tsv`. The numbers below are ranges across modules; the per-module files cite the exact values.

## 1. The single most important trap: two emit runtimes, one set of assets

Templates are written for two different players, and the scripts often play them with the wrong one.

| | Plain path (`Shared.EmitParticles(x)` / `EmitMeshes` / MeshEmitModule) | Curve runtime (`EmitParticles(x, {ForgeEmit = true})`) |
|---|---|---|
| Emitters | `EmitCount`, `EmitDelay`, `EmitDuration` only | Same, plus `TimeScale_*` ramps, RotSpeed and init rotation, emitting from unparented clones |
| Mesh layer `Model{Start,End}` | `Duration` (default **0.1 s**), `StartTransparency` / `Mesh_StartTransparency`, `Decal_StartTransparency`, `Part_/Mesh_/Decal_TweenParams` (default Cubic Out / Sine Out). Nothing else. | `EffectDuration` range, `Part_Transparency_Start/End`, `MinInitRot/MaxInitRot`, `Part_RotSpeed_Start/End`, bezier `*_Curve` attrs, decal flipbooks, per-layer `EmitDelay` |
| Beams | not handled | `Width0/1_Start/End` tweens |
| Extras | none | Pooled parts moved with BulkMoveTo, raycast ground rocks that copy floor colour and material, `RayValue` property tweens (camera shake, Highlight fill), a single speed-scaled clock |

Modules seen playing curve-runtime assets through the plain path, so the authoring is silently lost:
- **FlashStrike**: 7 mesh layers drop from the authored 0.2-0.65 s to 0.1 s, opaque start.
- **FlyingCyclone**: an intended 1 s spin plays as a 0.1 s flash.
- **Ressureccion**: a falling streak authored at 0.23 s plays in 0.1 s.
- **DragonFist**: the mesh `EmitDelay` stagger of 0.05-0.35 s is ignored, so every layer starts on the same frame.
- **EvoSwordCrit, FlameShikaiFX, 360Gelum**: ground-colour and shake attributes are present but never read.

**Rule:** play an asset with the runtime that authored it. The skill's runtime should implement the richer
attribute set (ForgeEmit is the model) and warn on attributes it does not read.

## 2. Recurring timings (seconds)

| Beat | Range | Typical | Why |
|---|---|---|---|
| Pre-delay, Fire to first visual | 0.017-0.88 | 0.18-0.23 | Matches the animation keyframe of contact or release. Newer modules write it as `keyframeTime / Speed`. |
| Wind-up / charge | 0.22-3.05 | 0.85-1.1 | Anticipation. Kept grey and small, with at most a shake-15 rumble, so the release reads as the change. |
| Telegraph before a big hit | 1.117 (Schlagen), pulses 0.53 / 0.37 / 0.27 (ArmadilloFX) | | Shrinking gaps between pulses signal that the hit is coming. |
| Impact-frame sprites | 0.006-0.12 | 0.05 | One or two frames of white or tinted flash. Longer would wash out the shapes. |
| Shock/expand mesh layers | 0.1-0.25 | 0.1 | The shockwave snaps out. The fast-shock / slow-body split is the core mesh recipe. |
| Body mesh layers | 0.3-0.9 | 0.54-0.67 | The readable silhouette that stays after the snap. |
| Linger/residue meshes | 0.8-1.9 | 1.0-1.4 | Start at transparency 0.6-0.96 so they never compete with the core. |
| Body particles | 0.3-1.3 | | |
| Smoke / scorch / residue particles | 1.5-4.3 | 2-3 | |
| EmitDelay sub-beats | 0.032-0.3 | 0.05, 0.075-0.18 | Ripples one burst; smoke held about 0.2 s so it never covers the impact frame. |
| Light pulse | in 0.1, out 0.35 (0.3-0.5) | 0.35 fade | A flash, not a glow. Brightness and Range both go to 0. |
| Afterimages | life 0.24-0.25, every 0.1-0.2 | | ForceField clones while dashing. |
| Beam open / close | 0.25 / 0.25 (new Sokatsui); widths to 0 over 0.46-0.95 | | Close by shrinking width to 0 rather than fading transparency, so the beam reads as collapsing. |
| Cleanup (`AddItemToDebris`) | 1-13 | 3 (attached), 4-5 (world bursts), 8-10 (pillars, auras) | Usually longest particle life + about 1 s. Several modules get this wrong (section 7). |

The ladder of durations matters more than any single number: flash 0.05, shock 0.1, body 0.5, linger 1.2,
residue 3. Start transparency rises with duration.

## 3. Camera, screen and lighting house values

Shake goes through the dispatcher's screenshake-at-point (magnitude = Intensity × 0.05, roughness 9, position
influence 0.55, rotation influence 0.18). The parameters are duration / intensity / range in studs.

| Use | Intensity | Duration | Range |
|---|---|---|---|
| Pistol, per-hit rattle | 10-15 | 0.2-0.25 | 15-40 |
| Charge / hold rumble | 10-16 | whole charge (0.9-2.5) or continuous with a stop handle | 40-70 |
| Buff, basic hit | 20-30 | 0.2-0.3 | 25-50 |
| Commit jolt, medium AoE | 35 | 0.25 | 40-90 |
| Standard heavy hit / slam | 40-50 | 0.25-0.35 | 30-90 |
| Hitscan bolt, slash release | 60-65 | 0.4 | 50-55 |
| Beam blast | 80 | 0.4 | 80 |
| Execution / finisher | 100 | 0.4 | 100 |
| Lightning strike (ultimate) | 200 | 0.42 | 90 |

- Shake is spent on the payoff only. Combos give the light hits no shake (TempestCombo: 10 punches get none,
  the finisher gets 40). Travel and dash phases never shake.
- Shorter screen time gets a harder shake: a 0.15 s bolt uses 60, a long slam 40. The shake stands in for the
  frames the eye did not get. (inferred)
- **Screen flash**: an impact flash is 0.015 in / 0.005 hold / 0.015 out at about 35 % opacity, in the effect
  colour. A cinematic flash is 0.2 / 0.05 / 0.2 at 50 %. Schlagen uses 0.085 / 0.0125 / 0.085 at 0.125
  transparency.
- **Contrast flash** (ColorCorrection Contrast 2, Saturation -1, Brightness 0.1): 0.1 in, 0.05 hold, 0.1 out
  (about 0.25 s). It is always paired with the screen flash, only on the damage frame of big moves, and gated
  to the camera within 20-35 studs so distant players are not blinded.
- **Shake timing**: shake ends just before a flash (Ressureccion stops it 0.15 s early), so the flash frame is
  sharp.
- **Highlight pulse**: fill 0.45-0.49, 0.125 in, about 0.15 hold, 0.3 out. Used for buff giver and receiver
  (0.4 s apart), boss telegraphs and transform silhouettes (black highlight).
- **PointLights**: only blasts and eruptions use them, at Range 9-35 and Brightness 0.5-5, faded over 0.35 s.
  Slashes use no lights; HDR decal colour and emitter Brightness carry the glow.

## 4. Recurring layer recipes

1. **Dark twin.** Every bright additive card has a copy on the same texture with Brightness 0, black colour or
   negative LightEmission (-0.3 to -25), often at a lower ZOffset. Found in every batch. It keeps the effect
   readable on bright floors and skyboxes and gives it a value structure.
2. **Saturated glow without clipping.** A very dark colour (#061522, #221e0a) at Brightness 10-125 with
   LightEmission 0 to -5 keeps the hue instead of blowing out to white. Fire is a colour ramp to black with
   LightEmission -0.5 to -5.
3. **Ring triplet / lifetime ladder.** One ring texture at 3-5 lifetimes (0.07 / 0.2-0.4 / 0.85-1 s) in white,
   grey #747474 and black.
4. **Flat discs and arcs.** `VelocityPerpendicular`, speed about 0, EmitCount 1, RotSpeed 50-1500 deg/s (speed
   discs 2000-8000), with fixed rotation phases per sprite for slash arcs (EvoSwordCrit: 20 sprites).
5. **Bounded bursts.** Speed 30-1000 with drag 6-55. The burst radius is roughly speed ÷ drag studs, so it
   explodes fast and stops at a set size.
6. **Sparks.** Speed 35-230, drag 7-9, acceleration -25 to -370, life 0.2-0.4. Floating embers use +18-38 lift
   and live up to 1.8 s.
7. **Mesh shell motion.** Expand 4-12× on XZ with Y nearly constant (ground shells), yaw 75-225° between Start
   and End, random initial yaw. Two shape moves dominate: "line collapses into disc" and "ring drops and
   flattens to the floor" (flatten-and-drop for anything that hits the ground).
8. **Hold-then-fade.** A negative start transparency (-1 to -5) on a decal or mesh holds it fully opaque for the
   first part of a single linear fade.
9. **Beam stack.** 8-12 beams between two attachment rings: a black core, an opposite-sign CurveSize per strand,
   TextureSpeed 3-9 per ribbon, some scrolling in reverse, transparency 1 at both ends, and width tweened to 0 to
   close (StarFlash, Sokatsui).
10. **Stream rigs.** `EmitCount 0` + `EmitDuration`, or authored `Enabled` emitters, run for 0.5-0.8 s and are
    then disabled; the part is destroyed only after the last particle dies.
11. **Accent budget.** The accent colour is under about 15 % of particles; the rest is neutral smoke, debris
    and black.

### Numeric house values

| Property | Values |
|---|---|
| EmitCount | 1-3 for big flat sprites, rings and flashes; 3-15 for smoke and fire; 10-35 for sparks and debris; 6-24 for rocks |
| Big sprite sizes | 25-76 studs (widest lives 0.05-0.3 s) |
| Ring start transparency | 0.7-0.94, ending at 1 |
| Emitter TimeScale | 0.3-0.9, to stretch short lifetimes without re-authoring curves |
| Decal HDR colours | ×2 up to several million, so the decal clips to white |
| Mesh start transparency | 0 for layers under 0.25 s; 0.5-0.96 for layers 0.8 s and longer |
| Placement | 9-9.5 studs ahead for ground blasts; 2.4 for melee contact; 3-4.5 for the muzzle; -2.7 to -3.3 for foot level when no raycast is used |

## 5. Conventions in naming and hierarchy

- **World stage**: a Model with an invisible `Root` PrimaryPart (0.1 studs), pivoted to the HumanoidRootPart CFrame
  (sometimes times an offset) and parented to `workspace.Debris`. The root is re-sampled at each stage, so later
  beats follow the character but lock in world space once spawned.
- **Mesh layer**: `Model{Start, End}` with attributes. Layers in a `MeshEffects_AutoFire` folder fire
  automatically from EmitParticles; layers in `MeshEffects` need an explicit EmitMeshes call; `Manual` holds
  layers the curve runtime fires.
- **Following the character**: welds, WeldConstraint, RigidConstraint to a bone, or attachments parented into
  the root, arm or weapon. HakudaSwingEffect welds for 0.5 s, then anchors so lingering puffs do not slide.
- **Fire params** are tables with inconsistent key casing (`root` / `Character` / `RootPart`, `Speed`, `Enemy`,
  `Target`).
- **Cancel gate**: after each wait, check a status (`MoveActive`, `<Move>Active`, `<Move>DisableEffects`).
- **Recolour opt-in/out**: tags `DontColor` / `Color`, emitter name `ColorChange`, model name `ColorMesh`, and
  emitter attributes `Light` / `Dark` / `BlackGradient`. Black and white layers stay fixed.
- **Names do not matter**: emitters keep throwaway names (`sadasda`, twelve `ColorChange`, eight `2`), so
  authoring is visual.
- **Ground kit**: a shared kit is reused and only rescaled: disc mesh 8501563708 + tex 9572542664, meshModel
  121387125059545, DecalMesh tex 12318427672. The disc mesh appears in 4 of the 7 modules in batch 7.

## 6. Old versus new

| | Legacy (`BreakerFist[OLD]`, `OLDSokatsui`, MenosM1, FlameShikaiFX old models) | Newer modules |
|---|---|---|
| Mesh motion | SpecialMesh scale tweened from zero by script; timing chosen by instance name | `Start/End` models with attributes, or the curve runtime |
| Timing | Fixed waits | `keyframe / Speed`, with a cancel gate after each wait |
| Rig | Single R6 limb names | Root-pivot stages |
| Particles | Soft fog at 0.73-0.98 transparency, lives 0.2-2 s, 4-25 emitters | High-contrast sprites at 0.025-0.3 s, 20-60+ emitters per stage, dark twins |
| Shock speed | Shocks 0.5-1 s | 0.1 s snaps with slow bodies |
| Screen treatment | Shake only | Shake + screen flash + contrast flash, distance-gated |
| Beams | 16 camera-facing pulse cards | A visible neon mesh core (12.8 × 65) with 56 beams (Sokatsui) |

Two things the old versions did better: OLDSokatsui spins with delta time (the new one uses 5° per frame, which
depends on frame rate) and lights the ground along the beam with SurfaceLights.

## 7. Flaws seen repeatedly (anti-patterns for the skill)

1. **Attributes ignored because of the wrong runtime** (section 1). The most common and most damaging flaw.
2. **Particles outlive their cleanup.** Lifetimes of 13 s inside a 5 s Debris timer; the StarFlash beam is
   destroyed at 2.5 s while its residue lives 4.3 s.
3. **Stale cancel flags.** Schlagen copies the flag before the wait; LeichterSturm checks once before a yielding
   loop. In both the move keeps firing after a cancel. LightShot shows the right way: re-check after every wait.
4. **Mixed timers.** Waits scaled by `Speed` sit next to unscaled ones (VortexEdge, BlastPunisherDash,
   Ressureccion fades, StarFlash release).
5. **No floor raycast** for ground layers, which assume root height minus 3 studs. The one module that does
   raycast (GroundSlamVisuals) never checks for a nil result.
6. **No distance culling** on most player moves. Only ArmadilloFX (150 studs), BuildingSink and the gated
   flashes cull. `CanPlayEffect` (300 studs) exists but is rarely called.
7. **Budget blowouts.** LightOrbs pops 826 particles per orb, and all orbs pop in the same frame when the buff
   expires. BalaBlaster has 111 emitters, many of them 0.7-count duplicates.
8. **Dead content.** EmitCount 0 emitters, fractional EmitCounts (0.7, 1.4, 3.03) from a density tool, trails
   that are never enabled, unused RaycastParams in nearly every module, a wrong-case name check (`"Smoke"` vs
   `smoke`), a mesh layer about 706 studs from its root, StarFlash's StartTransparency of 50, and a
   MedallionSummon size multiplier that reaches only 3 of 25 emitters.
9. **Leaks**: BuildingSink's dust part and sunk building, and the HollowInnerWorldRise rig, are never destroyed.
10. **Recolouring flattens gradients** to one colour (BlockFX, BalaBlaster).

## 8. The 10 best references in group D

1. **360Slash**: the clearest wind-up (0.85 s) to release (0.3 s) slash. It has 19 mesh layers with yaw turns, a
   wind-up mesh that converges while the others grow, a 44-stud blade for 0.167 s against a 12-stud body for
   0.67 s, a black twin and a black flash.
2. **DefaultBladeSnap**: the best three-act structure (contact, 1.5 s clash, snap). Shake goes 15 → 100, colour
   temperature shifts blue/orange/blue, meshes flatten and drop, and the flashes are gated.
3. **ForgeEmit**: the runtime architecture to copy. Attributes write their defaults back, the clock is
   speed-scaled, parts are pooled and moved with BulkMoveTo, ground rocks raycast and copy the floor, and
   camera shake falls off with distance.
4. **Sokatsui** (with OLDSokatsui as the contrast): the complete charged-beam arc with cancel gating, and a
   point-by-point upgrade comparison.
5. **GroundSlamVisuals**: the best slam. An EmitDelay ripple (0.075 / 0.1 / 0.17 / 0.18), four lifetime tiers,
   a normal-aligned impact, dark-under-bright pairs, slabs and rubble.
6. **360Lightning**: staged charge → release with a grey-to-orange value plan, follow versus world-lock, a
   cancel flag, and beams, meshes and particles together.
7. **HeiligVerbegun**: big beam blast layering. 16 mesh layers on a clear duration ladder, an opaque 0.124 s
   hard-cut core, opposed motion, a far-end cap burst and three charge tells.
8. **LightShot**: the best projectile. Anticipation inside the charge via EmitDelay, hand and muzzle lights, a
   0.15 s bolt with a three-layer trail, and a cancel check after every wait.
9. **TempestCombo** (with RoundKick for single hits): multi-hit structure with a beat table, no shake on light
   hits, the whole budget on the finisher, and a live-target bezier gather.
10. **Ressureccion**: the transform/set-piece reference. A 2.7 s build, flash frame, hold, then a second
    release at 5.3 s; the shake stops before the flash; a black-highlight silhouette; a pillar beam revealed
    by growing its width from zero; music volume fades.

Honourable mentions: FirstBurnerFinger (cleanest ground eruption), StarFlash (beam construction, but buggy),
BlastPunisher/BlastPunisherDash (compact melee burst plus dash layer), ArmadilloFX (boss telegraph).

## 9. Rules for builders (distilled)

1. Derive every wait from the animation (`keyframeTime / Speed`) and re-check the cancel status after each one.
2. Lay out each beat on the duration ladder: flash 0.05, shock 0.1, body 0.5, linger 1.2, residue 3.
   Longer-lived layers start more transparent.
3. Give every bright layer a dark twin.
4. Spend shake, screen flash and contrast flash only on the damage frame. Scale shake with the beat (15
   rumble, 40-50 hit, 100 finisher), stop the shake just before the flash, and distance-gate the flashes.
5. Bound bursts with speed and drag, not lifetime.
6. Play assets with the runtime that authored them, and make the runtime read every attribute the templates
   carry.
7. Set the cleanup timer to the longest particle life plus 1 s, and disable streams before destroying them.
8. Raycast to the floor for ground layers, and handle a nil hit.
9. Cull by distance (`CanPlayEffect`) and cap per-frame particle counts when many instances can fire at once.
10. Keep accent colour under about 15 % of particles; the rest stays neutral.

## Gaps

- CollectionService tags are absent from the extract, so the recolour opt-ins and opt-outs (`DontColor`,
  `Color`) and the constant-emitter tags are unknown.
- Curve and bezier attributes and flipbook frame lists are stored in binary, so the curve shapes are not decoded.
- No consumer of the ground-colour attributes (`UseGroundColor`, `UseCastColor`) appears in these modules
  (ForgeEmit's ground rocks are the only floor sampling).
- No reader exists for the procedural lightning attributes (360Lightning, Schlagen).
- Animations, hitboxes, caller-side parameters and sound contents are outside the extract; sounds are known
  by id only.
- Textures and meshes were not viewed; their roles are inferred from names, sizes and motion.
