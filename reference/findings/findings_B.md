# Group B findings: cross-module patterns

Group B has 49 modules, about 6.3k script lines and 6.5k instances. It covers boss attacks and intros (dragon set, two cutscenes), named sword techniques (cutters, Radiant Edge, Final Breath), fire finger shots (a three-tier family), ultimates (the two Cero modules), melee combos and kicks, hit-reacts, screen effects and environment events. Per-module detail is in `breakdowns/` (one file per substantial module, plus `_small_B.md`) and indexed in `breakdowns/_index_B.tsv`. This file covers only what recurs across modules.

## 1. How an ability effect is structured

**Two control models.** Use the first for anything the server already sequences.
- **Stage per call (newer, better):** the server fires the module once per beat with a stage string (`Start`, `Highlight`, `Slash`, `Explode`; `Jump`, `Slash2`, `Glow`, `Rest`). The module contains no waits between beats, so it cannot drift from the server's animation timing. Seen in HollowCutterFX, SplittingStandstill_FX, GranReyCero (`PlantSword`, `CoreDetonation`, `ScreenFlash`, `Beam`) and FalseCutter.
- **One call, waits inside:** the module sleeps `frames / 60 / Speed` between beats. Seen in FinalBreath (beats at frames 2, 4, 12, 19, 20, 26, 40, 43, 47), Incinerator, GrapplersGambit, RadiantEdge and BlademasterM2. It works, but it is fragile: tween durations are usually not divided by Speed, and cancellation is weak (FinalBreath only stops future beats; Incinerator's cleanup list is never filled).
- **Status-driven loops** cover sustained effects: the loop runs while a replicated status object exists (RoarLoop `RoarEffect`, RushdownEffect `ClashActive`, FlyingCyclone's `Disabled` attribute, DeathBleed while alive). The server stops the effect by removing state, so no stop message is needed. Always pair one with a hard debris time.

**Prefab conventions.**
- One cloned model per beat, posed in Studio around the origin, pivoted to the caster or hit at runtime, parented to `workspace.Debris`, destroyed by a debris helper after 2-10 s (median about 4-5 s).
- A `Root` or `Base` PrimaryPart, attachments named by role (`Shockwaves`, `windvfx`, `Dust`, `Sparks`, `Glow`) and a floor-height sub-attachment 2.8-4.4 studs below the root for dust.
- Timing lives in attributes, not code. Emitters carry `EmitCount`, `EmitDelay` (typical 0.05-0.4 s, often 0) and `EmitDuration`. Mesh models carry `Duration`, `StartTransparency`, `Part_TweenParams` ("Cubic,Out"), `Mesh_TweenParams` ("Sine,Out") and `Decal_*`.
- Mesh layers live in a `MeshEffects_AutoFire` folder (or a `Meshes` model) of Start/End pairs, so artists retime layers without code.
- Many prefabs carry three generations of tween attributes at once (`_EasyMeshEmitData` JSON, `RotationX/Y/Z` ranges, simple Start/End); only the Start/End path is read by the simple helper.
- **Recolour contract:** a runtime recolour sets every emitter, beam and trail to the ability colour. A `DontColor` tag opts a layer out (white cores, neutral dust). `_Dark`-named twins and `FX_ValueMultiplier`, `Light` and `Dark` attributes give darker or lighter variants. GranReyCero caps value at 0.7 so recoloured layers never clip. Neutral dust is kept in a separate part that never gets recoloured.
- **Phase variants by template swap**, not code branches (DragonLazer, the heavy and light kicks).

## 2. Recurring timings (seconds)

| Beat | Range | Median / typical | Where |
|---|---|---|---|
| Impact flash sprite life | 0.03-0.2 | 0.05-0.1 | Fushibi 0.03-0.04, HollowCutter 0.04-0.08, DragonLightning 0.05-0.2 |
| Parry or clash mesh | 0.11-0.16 | 0.12 | HighPostureHit |
| Hit mesh layers (Start/End) | 0.1-1.4 | ladder 0.2 / 0.4 / 0.7 | Incinerator 0.2/0.4/0.7; HollowCutter 0.3-0.85 in 0.1 steps; WhiteWalker 0.1-1.8 |
| Telegraph highlight | in 0.15-0.25, out 0.15-0.2 | 0.2 in / 0.2 out, sometimes 0.15 hold | FalseCutter, HollowCutter, BlademasterM2 (two blinks of 0.15 / 0.15) |
| Gap from tell to hit | 0.27-0.4 | 0.3 | FalseCutter 0.27 |
| Gaps in a multi-hit | 0.09-0.98, lengthening before stronger hits | 0.15 for paired hits, 0.4-0.55 before a finisher | GrapplersGambit 0.40 -> 0.57 -> 0.98; SpecialSever 0.15 then 0.4; ThirdBurner 0.55 |
| Short charge | 0.6-1.2 | 0.7 | FinalBreath 0.67, TerrorCharm 0.7, ShikaiActivate 1.2 |
| Boss charge | 3.3 charge + 0.5 hold for a 2.5 s beam | | DragonLazer |
| Light flash | in 0-0.12, out 0.1-0.5 | peak on frame 0, 0.3 s decay | DeflectParticles 0.12/0.1, SweepKick 0.3, ThirdBurner 0.5 |
| Screen flash | 0.015-0.12 in, 0.1-0.25 out | about 0.26 s total | SecondBurner 0.015/0.005/0.015; FinalBreath 0.1/0.1/0.25; GranRey bloom 0.12/0.14 |
| Contrast pop | 0.15 | 0.15 | FinalBreath, GrapplersGambit |
| Residue | 3-20x the impact | 3-4 s | IceFreeze plates 4 s vs a 0.2 s burst; DragonLightning 0.3 s vs 1.5-4 s; TerrorCharm 5-10x |
| Release or fade | 0.2-0.75 | 0.5 | beams collapse in 0.2, everything else fades in 0.5, lights fade longest (0.75) |
| Afterimage clones | 0.05 life, every 0.05-0.1 s | | BlademasterM2, RushdownEffect |
| Sustain re-fire interval | 0.1-0.2 | about 65% of the mesh life | RoarLoop 0.14 for 0.2-0.25 s meshes; WhiteWalker 0.2 for 2-3x lifetimes |

Two ratios recur. Anticipation versus sustain in a transform is 27% / 73% (ShikaiActivate 1.2 / 3.2 s), and the end jolt comes 0.25 s before the cut. The release of a screen effect is 2x the attack.

## 3. Camera shake house values

Most shake goes through a point helper that only shakes clients within range. Intensity maps to magnitude at x0.05, with roughness 9, fade-in 0.02 s, position influence 0.55 and rotation influence 0.18 (from the fire modules' study).

| Tier | Intensity | Duration (s) | Range (studs) | Examples |
|---|---|---|---|---|
| Ambient or minor | 5-20 | 0.15-0.25 (sustain up to 7) | 30-40 | HeavyKick 12/0.15/40, HolyLightning 20/0.2/40, WhiteWalker repeat impacts 20 |
| Sustained rumble | 10 for 4 s, or a 0.11 s shake re-fired every 0.1 s at 1/4-1/5 of the release value | | | ShikaiActivate, DragonLazer |
| Melee contact | 30-50 | 0.25-0.35 | 25-45 | Incinerator 30 then 45, Grapplers 35/0.3/25, FalseCutter 50/0.35/35, HollowCutter 45/0.25/45, IceFreeze 35/0.2/50 |
| Heavy or finisher | 60-75 | 0.25-0.85 | 30-90 | SweepKick 60/0.25/30, Grapplers finisher 65/0.4/40, TerrorCharm 70/0.75/90, FinalBreath cut 75/0.85/70 |
| Debuff | 5-34 | 7 | local only | SpiritualPressure |

Rules seen everywhere: shake only on contacts, never on wind-up particles (Incinerator shakes 2 of 7 beats). Use one shake for N simultaneous bursts (Fushibi). Shake length equals visible action length (DragonLightning 0.3 s for a 0.3 s bolt). Range is a little larger than the effect. Use two separate 0.25 s shakes for two hits, not one 0.5 s shake. Intros and cutscenes do not shake (JunichiroIntroCam).

## 4. Screen and lighting values

- **Flash overlay:** 35% opacity, tinted dark red or the ability colour, 0.1 s in / 0.1 s hold / 0.25 s out, gated to 70 studs (FinalBreath, SecondBurner).
- **Contrast pop:** Contrast 2, Saturation -1 for about 0.15 s, 3 frames after the flash, gated to 100 studs.
- **Bloom flash:** intensity 0 -> 1, threshold 3 -> 0.1, 0.12 s in and 0.14 s out, gated to 125 studs; blur delayed 0.25 s after the impact frame (GranReyCero).
- **Charge grade:** brightness -0.2 over a 3.3 s charge, overshoot +0.1 for 0.15 s on release (DragonLazer).
- **Debuff grade:** saturation -0.3..-0.75, contrast +0.15..+0.45, blur 4-13, all from one intensity scalar (SpiritualPressure).
- **Highlight:** used as a telegraph (fill transparency 0.25-0.5, Occluded depth) or a white-out at the peak (fill HDR white (2, 2, 2) for 0.3 s with black lines over it, FinalBreath).
- **PointLights:** dim and short. Spawn at peak and fade, or blink 0.12 up and 0.1 down. Values: Brightness 0.3 / Range 11 (basic hit), 0.9-2 / 8-16 (parry), 4 / 10 (fire slash), up to 5 / 20 inside a boss mouth (shadow-casting, on a bone). Large glows are done with huge cards at 0.94-0.99 transparency, not bright lights. Lights get the longest fade, and Range shrinks with Brightness.
- Screen-space effects (UI streaks, fire overlay) fire only for the local caster or victim.

## 5. Recurring layer recipes

**Hit stack (light melee).** Flash sprites at speed 0, `LockedToPart`, 0.15-0.35 s life, size curve reaching 70% in the first 15%. Then 3-6 faint flat rings (start transparency 0.93-0.98, VelocityPerpendicular, 4-20 studs), a wind swirl that is opaque for 3% of its life then 0.86+, a few speed lines (Squash 4, 0.03-0.1 s), floor dust 2.8 studs below and one dim light. Keep it white with one small warm accent. Make the heavy tier with the same textures at about 2.2x size plus a ground layer (SweepKick -> HeavyKick).

**Mesh trio for a strike.** A direction streak along the motion (fade shorter than its growth), a volume tube or sleeve (start 0.5 transparent), and a contact ring facing the attacker (fade longer than its growth). Grow from zero with Quad or Cubic Out. Author meshes at full size and zero their scale in code.

**Mesh transparency budget.** Start transparency rises with size and duration: 0 for a single landmark or a sub-0.15 s layer; 0.6 for fast lances; 0.8-0.89 for body layers and stacks; 0.93-0.96 for 10-50 stud ground rings. Negative start transparency (-2, -3) holds a 0.11 s mesh opaque for its first third.

**Shape-change verbs.** Tall-thin to flat-wide reads as a slam or ground shock (RoarLoop ring: 7.6 -> 1 high while 25x wider). Wide-low to narrow-tall reads as suction or charge. A spike becoming a disc reads as impact. A thin sheet growing to (3, 0.2, 3) reads as a clash front. Radial wind meshes always rotate 75-240 degrees over the tween.

**Light and dark twins.** Every important flat ring or flash is emitted twice: additive (LightEmission 1) and dark (LightEmission 0, -1 or -2, Brightness 0). It reads on any floor colour, and the burst darkens as well as brightens. Seen in FalseCutter, SecondBurner, Cero (`_Dark`), GranRey (black core with a coloured rim 7-22% larger), TerrorCharm and DragonLightning.

**Hot red, not white.** Use a dark saturated base colour (#640a03, #c3170b) with Brightness 25-150 (sparks) or Brightness 25-50 with LightEmission -1 (fire). The sprite stays red instead of bleaching to white.

**Pop-and-hang motion.** High speed with high drag: speed 90-2400, drag 5-53. It covers the radius in a few frames, then hangs. This is the single most common particle setting in the group. Gravity sparks use two tiers (accel -15 and -50, or -1 / -10..-16 / -100..-190 for debris).

**Many emitters, few particles each.** EmitCount 1-3 across 10-40 different textures beats one emitter at 30. Variety comes from textures and fixed rotations, not counts (slashes built from 10+ single-particle 4x4 one-shot flipbooks on a rolled attachment).

**Slash sprites** do not travel: Speed 0, VelocityPerpendicular, LockedToPart. Transparency stays 0 until 60-70% of life, then cuts within 5%. The attachment's roll sets the slash plane. Add an afterimage group at +0.11 s and a tip burst at +0.05 s via EmitDelay.

**Beams.** Hero beams are doubled (flat + FaceCamera) with a wider black backing beam. Width ladders grow 1.5-2x per step, and transparency runs 1 -> 0 -> 1 so the ends never show. Fade with Brightness and ramp TextureSpeed with it. Arcs use two attachments yawed +/-90 degrees with CurveSize about 0.69 x the span. A time-freeze sets emitter TimeScale and beam TextureSpeed to 0.02, 0.1 s after emit.

**Gather then release.** Charge layers shrink or converge (negative speed, rings contracting, bezier streaks homing); release layers expand or travel out. Opposite motion marks the phase change (FinalBreath, DragonLazer, TerrorCharm, WhiteWalker, BrushStrikeStartup). The arrival is the release clock.

**Withhold the colour.** Wind-up beats are grey or white, and the signature colour arrives with the first contact (Incinerator, FinalBreath). A climax may drop colour entirely (DragonIntro landing). One complementary accent is spent once, on the smallest, hottest event.

**Residue.** Long, cheap and faint: low-rate emitters or anchored meshes for 3-4 s over a big footprint at 0.6+ transparency. Smoke under important things peaks at 3-40% opacity.

## 6. Scripting techniques worth reusing

- **Ground snapping:** raycast down (exclude characters and debris) at spawn and every pulse for sustained effects. Sample the floor's material and colour for debris tint, and skip glass and water.
- **Bezier homing:** a quadratic bezier with a random up-and-side control point and the end re-read each frame; flights of 0.2-0.7 s.
- **Physics debris:** throw unanchored parts, detect landing with a short down-ray, anchor and tween (LavaParts). Thrown limbs use mass-scaled impulses (SpecialSever). Re-anchor after 3.5 s (PropFall).
- **Following the caster:** players get welded effects, NPCs get anchored ones (FalseCutter). Bone-pinned rigs use RigidConstraint (DragonIntro). Blade effects are parented to `Base`/`Tip` attachments on the weapon.
- **Camera-locked layers:** a part snapped to the camera each frame carries locked emitters for screen overlays (DragonIntro roar, FrozenWind slab); a camera rig animation drives cutscenes (JunichiroIntroCam).
- **Distance gating:** a `CanPlayEffect` range check (200 for sparks, 600 for props). Global screen effects are tiered: flash 70, contrast 100, bloom and blur 125, 2D sound 150.
- **Disable, then destroy later:** never destroy a rig with live particles; give a 3-5 s tail.
- **Frame-rate independence:** fixed-step accumulators (SpiritualPressure). Several older loops use bare `task.wait()` per step and run faster or slower with the frame rate.

## 7. Old versus new

- **Fushibi** keeps both versions: the legacy explosion has 54 emitters, the current one 33. The cut removed large bright spinning star quads and negative-LightEmission flash layers, and the beam narrowed from width 5 to 2. Direction of travel: fewer, smaller, more varied layers.
- **LavaParts** keeps an unused `Part_old`, a single 115 x 57 stud emitter plane. It was replaced by physical blobs that land and spread. New effects prefer discrete objects with physics over one big emitter area.
- **FrozenWind** keeps `Blizzard_old`; the newer sound set is layered.
- Signs of age in a prefab: meaningless emitter names (`2`, `idek`, `ParticleEmitter`), three generations of mesh tween attributes, leftover colours from a previous recolour (blue or green emitters inside a red effect), Volume 0 sounds, unused children. Signs of a newer module: stage-per-call control, attribute-driven timing, `DontColor` and `_Dark` naming, `CanPlayEffect` gates, curve-driven emit (`ForgeEmit`).

## 8. Common flaws to avoid

1. Waits divided by Speed but tween durations not.
2. Debris timers shorter than the sequence (SpawnSenkaimon destroys the gate before its fade ends when Duration exceeds about 4.4 s; RoarLoop at 9 s).
3. Effects created but never parented (the SpiritualPressure blur; the SuperstarBuddy BodyGyro).
4. Distance checks that compare the camera with itself (PropFall).
5. Unbounded polling waits with no timeout or death check (WhiteWalker, BossDialogue's busy-wait queue).
6. Tween creation every frame (SpiritualPressure tint) and per-frame part spawning without pooling (FrozenWind at 360 parts per second, SpiritualPressure at up to 150 labels per 0.3 s).
7. Raycasts computed and discarded (DeflectParticles, BlademasterM2).
8. Recolour that flattens gradients to one flat colour.
9. Looping sounds faded to 0 but never stopped.

## 8b. Late additions from the last modules

- **The dispatcher's generic `Tween` type** (`EffectModules/Tween.luau`): with a single `Object` it steps on Heartbeat with Sine InOut by default; with an `Objects` list it uses TweenService with Quad Out by default. Mesh, beam-width and light tweens that pass no style use Sine InOut.
- **Author the release once and shrink it for the charge.** FourthBurnerFinger's charge groups are exact copies of the release groups with every size and speed x0.2, turned to face up.
- **Higher shakes at the top tier:** FourthBurnerFinger clap 60/0.4/60, release 75/0.5/80. Smaller cases: dash launch 20/0.2/20, multi-hit impact 45/0.75/35, hitscan bolt 55/0.2/50 (PunisherDrive, ByakuraiEffect).
- **R6 ground offsets from the root:** -3 is the floor (ground beams), -2.5 is dust, -2 is leg height (wind rings); a head icon sits at Head +3.
- **Sounds sped up 2.5-5.5x** to turn a long sample into a short transient (also BlademasterM2 at 1.9x and SpawnSenkaimon close at 2.5x).
- **Telegraphs do not shake** (DangerEffect: an icon pop with squash in and out, a 1-2 frame flare and a pitched-up ping, 0.7 s).
- **Kick strings** (StaggerKicks): hits 0.26 s apart with no shake; the hit height rises -1.5 / +0.3 / +1.4 studs from the root, 2.7-2.9 studs forward. Follow-up hit meshes are faster (0.12-0.2 vs 0.25-0.45 s) and about 20% larger. WaypointKick's contact shake (30/0.25/30) is half the basic sweep's 60.
- **Light fade that reads as expansion:** Range up (25 -> 33) while Brightness goes to 0 over 0.6 s (Shinten).
- **Cancellation house pattern:** a per-move status flag (`MoveActive`, `StaggerKicksActive`) checked before each delayed stage.
- **Ignored authoring data:** mesh-emit models carry editor-plugin attributes (`EmitDelay`, `MaxInitRot`, RotSpeed, curves, `Ground_Only`, `UseGroundColor`) that the simple runtime never reads, so those authored delays and spins never play. Check what the runtime reads before trusting an attribute.
- **Hitscan bolt:** tween the beam's end attachment out over 0.25 s and use Box-volume emitters on a long invisible part for sprites along its length (ByakuraiEffect).

## 9. The 10 best modules in group B to use as references

| # | Module | Why |
|---|---|---|
| 1 | FinalBreath | The best anticipation-to-release staging: a 0.67 s charge, a 0.1 s dash, a 3-beat impact 3-4 frames apart, a darken-then-brighten screen sequence, doubled beams with black backing, tiered distance gates. |
| 2 | GranReyCero | A full ultimate built as separately triggered beats with three scale tiers (10 / 100 / 500 studs), black-as-a-layer, implode before explode, bloom and colour flash, a runtime recolour with value cap. Long (720-line breakdown) but the most complete reference. |
| 3 | Cero | A cleaner, smaller beam: coaxial shells, a 0.19 s intro, a 4 Hz throb in the hold, a 0.2 s pinch exit and ground interaction as a sub-model. The template for any held beam. |
| 4 | DragonLazer | The boss beam pattern: a long charge with a darkening grade, bezier orbs, an internal mouth light, a muzzle burst 0.5 s early, a 12-layer beam and a moving ground rig with rumble shakes. |
| 5 | HollowCutterFX | The cleanest control model (stage per call, no waits), a textbook six-layer mesh ladder, projectile shutdown and an impact-only shake. |
| 6 | SweepKick + HeavyKick | The smallest complete hit: a mesh trio, ring stack, peak-first light and shake, plus the 2x template rescale for a heavy tier. The best starting point for basic attacks. |
| 7 | ThirdBurnerFinger (with the Burner family) | Slash recipes: locked flipbook crescents, rolled attachments set the plane, a wind mesh ring ladder, two shakes for two hits. The family shows how to tier one ability across three levels. |
| 8 | DragonLightning | A single-frame strike done right: height built from stacked attachments, squash instead of huge quads, a cool accent on the brightest frame, and 10x residue. |
| 9 | WhiteWalker_RockBarrage | Choreography of many props (orbit, lift, clump, volley), shake escalation, mesh duration staggering from one trigger, materialise in two steps. |
| 10 | SplittingStandstill_FX | The time-freeze technique (TimeScale and TextureSpeed 0.02 with a 0.1 s head start and 0.2 s release) and the curved-beam arc rig. Read it for the technique, not for the whole effect, which lacks sound and shake. |

Honourable mentions: ShikaiActivate (the transform timing split), TerrorCharm (converge then detonate), DeflectParticles (tiered parry quality from one template), SpiritualPressure (scalar-driven screen debuff), PropFall (accelerating fall plus impact sync), RoarLoop (status-driven pulse loop).

## Gaps

- The animations are not in the extract, so beat-to-keyframe sync is inferred from wait values (frames/60).
- Curve attributes used by the `ForgeEmit` path are binary blobs; only the default curve (about Cubic Out) was identified.
- CollectionService tags (for example `DontColor` as a tag rather than an attribute) are not in the extract.
- Server-side timings between stage calls are unknown, so totals for stage-per-call modules are per stage.
- Texture contents were not viewed; texture roles are inferred from names, sizes and settings.
