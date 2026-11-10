# Group A findings (37 modules)

Cross-module patterns from the 37 group A effect modules. Per-module detail is in `breakdowns/` (see
`breakdowns/_index_A.tsv`). Numbers are measured from scripts and templates; `(inferred)` marks reasons the code
does not prove.

Coverage: 25 own breakdown files + 12 compact sections in `breakdowns/_small_A.md`.

## 1. Runtime paths: know which one fires a rig before reading its attributes

| Path | Triggered by | Reads | Ignores |
|---|---|---|---|
| Plain emit | `Shared.EmitParticles(rig)` | emitter `@EmitCount`, `@EmitDelay`, `@EmitDuration` (burst + stream for N s), `@IgnoreEmitDuration`; Start/End models in a `MeshEffects_AutoFire` child via MeshEmitModule | beams (never enabled) |
| MeshEmitModule | the above, or `Shared.EmitMeshes` | `@Duration` (default **0.1 s**), `@StartTransparency` / `@Mesh_StartTransparency`, `@Decal_StartTransparency`, `@Part/Mesh/Decal_TweenParams = "Style,Direction"` (defaults Cubic Out for the part, Sine Out for the mesh scale) | `@EffectDuration`, every `*_Curve` |
| Forge curve runtime | `EmitParticles(rig, {ForgeEmit = true})` | `@EffectDuration` (NumberRange), binary per-channel bezier curves, `@MinInitRot/@MaxInitRot`, `@Part_RotSpeed_Start/End`, beam `Width0_Start/End`; default curve = Cubic Out | every `*_TweenParams` |
| Hand-scripted | module code | whatever it tweens | |

Two shipped mistakes come from mixing them. BreakerFist's charge meshes carry only `@EffectDuration 0.832` but are
fired through MeshEmitModule, so they play for the 0.1 s default. MedallionCrack's Forge layers carry TweenParams that
nothing reads. A third, dead attribute family (`@Lifetime`, `@Movement`, `@RotationX`...) is left over from another
authoring plugin.

**Rule:** author mesh layers for exactly one runtime and set its duration attribute explicitly.

## 2. Timing

- **Waits come from animation frames.** Delays are frame counts at 60 fps: 0.096 (6), 0.233 (14), 0.333 (20),
  0.517 (31), 0.733 (44), 0.767 (46), 0.783 (47), 1.084 (65), 1.267 (76), 1.733 (104), 2.133 (128), 2.567 (154),
  2.683 (161), 3.167 (190). Newer modules divide them by an animation `Speed` param (ThrustFX, CLTHollow,
  MaskedWarriorBlast, Reishigriff, SlicingDropkick for the second beat). Particle and mesh lifetimes and hit-stop
  holds are **never** scaled.
- **Beat structure.**
  - Two-hit crits: tell at 0, hit 1 at ~0.1 s, hit 2 at ~0.86 s (EvoSpearCrit).
  - Charged moves: 1.08 s busy wind-up, 0.33 s from the glint to the release (ThrustFX).
  - Story finisher: gaps shrink 0.71 -> 0.48 -> 0.08 s into the key beat (MedallionCrack).
  - Two-stage slam: stomp at 0.4 s, after-shock 0.85 s later with 1.5x the shake and 2x the footprint
    (BreakerFist).
  - Cutscene ultimate: 0.95 s busy, 1.42 s held still, then one hit (ColmilloEffect).
- **Typical lengths.** Weapon crits 0.4-1.6 s; AoE bursts 1.4-3.8 s with smoke tails; cutscenes 4.8-7.3 s.
  Cleanup with `AddItemToDebris` at 2-5 s (longest particle life + 0.7-2 s).
- **Freeze techniques.**
  - Hit-stop: `TimeScale = 0` 0.05 s after the emit, hold 0.45 s, then tween to 1 over 0.2 s (SlicingDropkick).
  - Slow-motion hold: `TimeScale` 0.02-0.025 with `Enabled = false` (ColmilloEffect). The beam equivalent is
    `TextureSpeed` cut to ~10% of normal; the mesh equivalent is a long Linear middle stage.
  - Permanently slower layers: `TimeScale` 0.3-0.97 baked into individual emitters.
- **Repeating cadences.** Shells every 0.175 s plus debris every 0.15 s, with different periods so they never sync
  (FireballEnableVFX). Others: 0.06 s after-images, 0.075 s motes, 0.075-0.15 s arcs and rings in a barrage,
  0.125 s crackle rounds.

## 3. Camera, screen and light house values

| Event | Shake (Intensity / s / range) | Examples |
|---|---|---|
| Helper default | 15 / 0.25 / 35 | |
| Frequent small hit | 10-15 / 0.2 / 40 | KatanaCrit, BalaDiscSummon |
| Ordinary hit or release | 25-40 / 0.25 / 35-40 | ThrustFX, EvoSpearCrit hit 1 |
| Finisher | 50 / 0.35 / 45 | EvoSpearCrit hit 2 |
| Slam | 50-75 / 0.4 / 40-60 | BreakerFist, SurgeFistExplosion (60 / 0.4 / 60) |
| Barrage rumble | 40 / 0.9 / 80 | ColmilloEffect storm |
| Single impact frame | 75 / 0.25, plus ContrastFlash | ColmilloEffect detonation |
| Story beat | 100 / 0.4 / 100 | MedallionCrack |
| Fall | 40 / 0.2, or 80 / 0.3 with blur 12 -> 0 in 0.25 s | FallFX tiers |

- Shake only on the release or impact beat, never during the wind-up. From hit 1 to the finisher, intensity,
  duration and range each step up by ~1.4x.
- **Screen flash:** target transparency 0.5-0.6, fade in 0.1-0.15 s, hold 0.05 s, fade out 0.125-0.15 s, in the
  effect's hue, always paired with `ContrastFlash`. Gated by distance: 100 studs for a hit, 40 for a charge-up.
- **Highlight pulse:** clone the highlight at transparency 1, tween to the template's values (fill ~0.25) in 0.2 s,
  start fading back to 1 at 0.35 s over 0.35 s, destroy at 0.9 s. DepthMode Occluded. Telegraph flashes run
  0.35-0.5 s, exits 1 s.
- **PointLight:** full on frame 0, then tween Brightness **and** Range to 0 together, so the lit pool shrinks
  rather than just dims.
  - Fade times: 0.3-0.5 s for bursts; 1 s for auras.
  - For a shot, hold the light while anything is still moving: 0.55 s, then a 0.275 s fade (EvoRifleCrit).
  - Ranges 9-20 studs, Brightness 2-4.
- **Colour correction:** clone it at neutral values, tween to Brightness -0.25 / Contrast 2 / Saturation -0.5 in
  0.5 s, hold 1.8 s, tween back out in 0.5 s. Used only for the owner's transformation (VizardPop).

## 4. Mesh recipes

- **Axis inversion** is the house mesh move. A layer starts long and thin and ends short and wide, or the
  reverse, while yawing 55-180 degrees: streak -> disc, disc -> bar, flat ground disc -> 10-stud column (updraft),
  Neon pillar 1.6 x 6.2 x 1.6 -> ground disc 32 x 0.33 x 32 in 0.35 s Quad Out (the end of a downward strike).
  Pair two inverse shapes in the same beat to read as compression.
- **Expanding rings** (ColmilloEffect): 5x radial growth (25x for a finisher), height only 1-2.6x, Exponential Out
  over 0.3-0.5 s. Each ring yaws 70-180 degrees, one counter-rotates, and each lifts to a different height
  (1-3 studs). The outer ring ends 2.5x the hit-zone size.
- **Duration ladders** inside one mesh set make the layers peel apart and the effect evolve:
  0.1 / 0.4 / 0.4 / 0.8 / 1.1 s (ThrustFX), 0.35 / 0.44 / 0.56 / 1.2 s (SurgeFistExplosion), 0.15-0.83 s
  (MedallionCrack).
- **Height:** slam layers start at fist height (5-6 studs) and end at the floor. Domes use ForceField material and
  grow 3x while sinking, so their base stays below ground.
- **Decal shell carrier:** SpecialMesh 8501563708 on an invisible part with a Decal whose colour is HDR (x3 to
  x3.5M). The decal carries the look; the mesh scale tweens. Sphere shells are 18-25 studs, travel 3-4 studs through
  the victim, spin from 14 down to 1.2 rad/s, and each set includes one opaque black shell (MedallionCrack).
- **Multi-stage tracks** overlap their stages by 0.1 s to hide easing seams (ColmilloEffect).

## 5. Particle recipes

- **Neutral mass, coloured accent.** 80-90% of a burst is grey or white at 60-98% transparency; 1-4 layers carry
  saturated colour. Saturated cores use LightEmission -1 to -5 (up to -50 for dark needles) with Brightness 15-150,
  so red and blue stay saturated instead of blooming to white. Wind and smoke use LightEmission 1 with Brightness
  0.01-1.
- **Dark twin for every bright layer.** Examples: black crescents under coloured ones, black sparks with bright
  sparks, colour -> black gradients (`@BlackGradient`), opaque black mesh shells. Dark layers sit at ZOffset -2,
  bright at +2 to +5, giant glows up to +11. Tag black layers `DontColor` so recolouring keeps them dark.
- **Distinct textures instead of more particles.** Use 5-15 one- or two-particle emitters, each with a different
  texture, rather than one emitter with many particles (EvoRifleCrit wind, EvoSpearCrit arcs, SlicingDropkick
  impact frames). This avoids visible repetition.
- **Spin effect:** 10-15 arc emitters with lifetimes of 35-105 ms and RotSpeed 650-2400 deg/s, a few
  counter-rotating, one saturated accent arc, and one long-lived dark arc as the afterimage.
- **Paired impact frames:** one sprite growing 0 -> big and one shrinking big -> 0 over the same 0.1-0.2 s.
- **Bloom without edges:** 4-5 sprites 17-41 studs across at 89-98% transparency and Brightness 1-20, stacked.
- **Speed lines:** lifetime 0.02-0.12 s, speed 100-1000 with drag 50-125 (they stop within 2-6 frames), Squash -3
  to +4, often black.
- **Debris in two classes:** fast chips with very high gravity (-38 to -251) and life under 0.5 s, plus slow rocks
  with ~1/3 the gravity and 3x the life. The "ground kick-off" preset (25 pebbles, crescents, 4 flat shockwaves,
  dust) is copy-pasted across MaskedWarriorBlast, BreakerFist, Reishigriff and SlicingDropkick.
- **Inward = wind-up, outward = hit.** Tells and charges shrink sprites inward: CritStartupEffect 19.7 -> 0 studs;
  ThrustFX torso swirls 26 -> 1.9; BowChargeVisuals rings 8.4 -> 0 plus bezier motes flying in.
- **Crackle:** Rate 30-64 per second with 2-6 frame lifetimes, so only ~30 particles are alive at once.
- **Low-rate residue:** 6% opacity at Rate 50 for 3 s (barrel steam); burst rigs left looping at Rate 1-8
  (WaypointMarker).

## 6. Scripting conventions

- **Rig hierarchy:** a Model with a 0.1-stud `Root` part as PrimaryPart, sitting at the character position, with
  all content authored at its real offset. Code only calls `PivotTo(root.CFrame)` (and `ScaleTo` for size
  variants, as in SurgeFistExplosion). Templates live as children of the module script.
- **Status child as lifetime.** The server adds or removes a named child under `Character.Status`, and the client
  checks it before each beat. How they watch it, best to worst: `ChildRemoved` listener plus an `active` flag
  (Hainawa), RenderStepped polling with a 0.05 s grace period (BowChargeVisuals), `task.wait()` busy loops
  (ErasureEffects).
- **Interrupt safety.** Each `task.delay` block re-checks the status and destroys the templates if it is gone
  (ColmilloEffect). Use one idempotent cleanup for "timer OR flag" (WaypointMarker).
- **Follow vs lock.**
  - Lock bursts to the cast position.
  - Follow by welding to the target (SlicingDropkick) or by parenting to the weapon part (glints, steam).
  - For floating props, use AlignPosition (Responsiveness 100) with AlignOrientation (25) so they trail behind
    (FlawlessCharm).
  - For fast objects, shed world-anchored copies on a timer instead of welding (FireballEnableVFX).
- **Curves.**
  - A quadratic bezier whose end point is re-read every frame homes in on a moving target (ELOGainEffect).
  - Random control points 8-15 studs to the side turn one tracer into a volley (EvoRifleCrit).
  - A hop is a lerp plus `sin(p*pi) * height` with `p^1.05` (WolfJump).
- **Character copies.**
  - Copy pose rather than re-animating: anchored, jointless clone parts take the source part CFrames every
    Heartbeat, mirrored with a reflection CFrame (CloneIllusion).
  - Gore debris launches at Y 0-40 and sideways ±33-40 studs/s, holds 4 s, fades over 1.5 s, and is destroyed at
    8-9 s (LimbSever).
  - Death dissolve: anchor everything and fade over 2 s; scale emitters with `clamp(|Size|/2.5, 0.5, 1.25)`
    (DeathEffect).
- **Owner-only layers.** Planning information is shown only to the caster: range sphere, destination ghost, hidden
  own-nametag. Deception targets everyone else.
- **Distance culling** exists (`CanPlayEffect`, 300 studs by default; 200 in LimbSever; 450 in ColmilloEffect) but
  more than half the modules skip it.

## 7. Old vs new

| Aspect | Older modules | Newer modules |
|---|---|---|
| Meshes | hand-written decal tweens (KatanaCrit), or plugin-exported code: 32 copies of an 85-line tween player, 4,300 lines (ColmilloEffect) | Start/End models with attributes, zero code per mesh |
| Code per beat | many lines | one helper call per beat, a status guard, root-pivot rigs, 60-90 lines total |
| Particle density | ~25 emitters | 80-140 emitters |
| Lights | PointLights | screen flash, highlight and contrast flash instead |
| Rings | uniform ±1000 deg/s at 0.82-0.97 transparency (FallFX `old`) | tiered rings |

- BreakerFist new vs old: directional punch blast -> self-centred two-stage slam; 25 -> 139 emitters; one shake of
  60 -> two shakes of 50 and 75.
- Leftovers still shipped: `MarkerOld` beside the new marker; WolfTrack beside GoryuTrack (the newer one lost the
  animation-stop cleanup).

## 8. Bugs and dead content seen (anti-patterns)

- **Dead content:**
  - A tween created and never played (FadeToTargetTransparency).
  - Templates cloned but never emitted (KatanaCrit, half of EvoRifleCrit's second rig).
  - Beams in plain-emit rigs, which never turn on (MaskedWarriorBlast, PenguinFX).
  - Emitters with both count and rate at 0.
  - Unused sounds, templates and beams (Hainawa ships 14 emitters, 7 beams and 8 sounds it never uses).
- **Fractional `@EmitCount`** (0.5, 0.7, 1.35, 2.7) left by global density scaling. `Emit` takes an integer, so the
  core layers silently vanish (WaypointExplode, CloneIllusion, MedallionCrack).
- **Logic mistakes:**
  - Distance check written as `if magnitude then`, which is always true (ColmilloEffect).
  - `return` where `continue` was meant, and nil-ing list entries during iteration (GoryuTrack).
  - Checking the viewer's status instead of the owner's (GoryuTrack).
  - Capturing a stack count once, so the effect repeats forever (FlawlessCharm).
- **Cleanup and lifetime:**
  - Lights never faded (EvoSpearCrit).
  - Light loop over a template with no lights (SurgeFistExplosion).
  - Parts welded to the character and never destroyed (ColmilloEffect hands).
  - `SprintEffect` turned on and never off (ThrustFX).
  - Rig destroyed before its smoke dies (BreakerFist, 6.4 s rig vs 6-16 s smoke).
- **Mutation and staleness:**
  - Mutating the source character (CloneIllusion removes `SmartBone` from the real parts).
  - Deprecated BodyVelocity, `Velocity` and `RotVelocity`.
- **Boilerplate:** a RaycastParams, a Random and requires that are never used, in nearly every module header.
- **Recolour mistakes:**
  - Flat recolour that wipes the dark layers (SurgeFistExplosion).
  - Recolouring after emitting (WolfJump).
  - Wrong colour table for the danger telegraphs (BossZoneIndicator).

## 9. Ten best reference modules in group A

1. **ColmilloEffect.** Best model of phase design: busy / still / hit. It shows a slow-motion hold built on every
   layer type, curved multi-layer beam slashes, expanding-ring mesh recipes, and shakes that bracket the phases.
   Study the design, not the code.
2. **MedallionCrack.** Sphere-decal mesh shells (sizes, travel, spin, duration ladder), beat gaps that accelerate
   into the key beat, and a clear shake hierarchy (40-60 -> 100).
3. **EvoRifleCrit.** A complete projectile shot: muzzle blast at two depths, constant-time tracer, bezier side
   tracers, a three-trail projectile, and four time scales (0.1 / 0.3 / 0.8 / 3-5 s).
4. **SlicingDropkick_FX.** The `TimeScale` hit-stop freeze, the cleanest reusable impact trick in the group.
5. **EvoSpearCrit.** A spin built from single-particle arc emitters, root-pivot rigs, status-gated beats and
   escalating shake. 61 lines.
6. **SurgeFistExplosion.** The pillar-to-ground-disc collapse, a sinking ForceField dome, `ScaleTo` size variants
   and slam shake values.
7. **BreakerFist (new).** The two-stage slam (stomp, then after-shock 1.5x bigger), a beam pinch close, and a
   direct before/after against its OLD version.
8. **ThrustFX.** A charged dash: five mesh layers on a duration ladder, the updraft column, a warm glint 0.33 s
   before release, and speed-divided waits.
9. **Hainawa.** The model for an interruptible wind-up: a status listener, an `active` flag checked each beat, and
   disconnect on commit.
10. **CloneIllusion.** Live pose-copy decoy with mirroring, plus owner-only presentation.

Honourable mentions:
- WaypointExplode: the minimal burst skeleton.
- FlawlessCharm: a persistent aura with a constraint follower.
- BossZoneIndicator_Circle with `_Box`: the full telegraph vocabulary.
- FireballEnableVFX: shedding a wake behind a fast object.

## Gaps

- Binary Forge curve attributes (including flipbook frame lists) could not be decoded. Exact easing on that path
  is assumed to be the default Cubic Out.
- Missing from the extract: `Shared.ApplyVariantColoring`, `Shared.ApplyVollColor` and
  `SharedModules.ParticleMultiplier`. The dispatcher's `ContrastFlash`, `ScreenShakeDT`, `SprintEffect`,
  `HighlightFlash`, `PartBits` and `CharacterClone` internals are covered by the core session.
- No animations, mesh geometry or texture images were viewed. Shape reads are inferred from sizes and use.
- Several modules have no sounds; their audio is fired from server or ability scripts outside this extract.
- Beams and trails whose two attachment references share a name cannot be resolved to exact endpoints.
