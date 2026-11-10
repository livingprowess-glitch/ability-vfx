# Group C findings (49 effect modules, ~6.1k script lines, ~7.1k instances)

Cross-module patterns from the group C breakdowns (`breakdowns/<Module>.md`, `breakdowns/_small_C.md`, index in
`breakdowns/_index_C.tsv`). Numbers are ranges across modules with typical values; `(inferred)` marks reasoning
the code does not prove.

## 1. Recurring timings

| Element | Range | Typical | Why |
|---|---|---|---|
| Impact-frame sprites (flash, star, black card) | 0.01-0.12 s (1-7 frames) | 0.05 s | seen, not studied; the biggest sprite in a stack always has the shortest life (15-45 stud flashes live 1-6 frames) |
| Flash cores | 0.05-0.25 s | 0.1 s | |
| Rings / shock layers | 0.1-0.7 s, ghost copies to 1.5 s | 0.3 s | carries the area read after the flash |
| Body sprites (slash cards, wind) | 0.15-1.0 s | 0.3 s | |
| Smoke / dust | 0.5-3 s | 1.5 s | tail, 3-5x the hit length in every module |
| Floor residue (cracks, stains, fog) | 1.5-7 s | 2.5 s | |
| Mesh snap layers (payoff) | 0.084-0.25 s | 0.15 s | start transparency -3 to 0.3 so they stay solid most of their life |
| Mesh support layers | 0.4-1.5 s | 0.6 s | start transparency 0.7-0.97 |
| Mesh residue layer | 1.1-2.3 s | | one per burst, about 5x the fast layers |
| Secondary beat inside a burst (`EmitDelay`) | 0.025-0.5 s | 0.05 s | 0.05-0.18 s gives a "double hit"; 0.4-0.5 s gives a second pulse |
| Tell -> payoff (highlight, glint, hover) | 0.35-1.1 s | 0.4 s | |
| Highlight telegraph | in 0.15-0.35, hold 0.15-0.5, out 0.15-0.4 s | under 0.85 s total | finishes 0.4-1.1 s before the hit |
| Global state restore (FOV, grade, beams, lights, map) | 0.35-1.0 s | 0.4-0.5 s | |
| Beam retire | width -> 0 over 0.35 s | 0.35 s | appears in 4+ modules with identical shape |
| Cleanup of one-shot clones | 2-8 s | 3 s | should be longest particle + 1 s; several modules violate it either way |
| Contact after Fire in melee | 0.26-1.36 s | 0.65 s | from animation keyframes divided by `Speed` |

Structure of large abilities: anticipation : payoff about 2 : 1 (Kurohitsugi 4.58 s build, 2.3 s decay; EvolveEffect detonation at 3.5 of 7.0 s; CeroMetralleta holds still for 0.85 s, 35% of its 2.43 s build).

Animation sync: waits are authored keyframe times (0.065, 0.15, 0.267, 0.417, 0.467, 0.6, 1.067, ...) divided by a speed argument, then a `Status.MoveActive` check before anything spawns. The best version (FellCrescent) scales only up to `hitTime - 0.5` and keeps the last 0.5 s fixed so trails stay on the hit frame. In about half the modules only the waits scale while emitter lifetimes, tweens, shakes and cleanup do not: effects drift at high attack speed.

## 2. Camera and screen house values

Shake is always `ScreenshakeAtPoint(pos, {Duration, Intensity, Range})`; the shaker uses magnitude = Intensity x 0.05, roughness 9, position influence 0.55, rotation influence 0.18.

| Use | Duration (s) | Intensity | Range (studs) |
|---|---|---|---|
| Per-swing / light basic | 0.2 | 15 | 35 |
| Ready glint / first light hit | 0.15-0.2 | 20-25 | 30-45 |
| Wind-up / cast start | 0.35-1.0 | 20-50 | 35-50 |
| Main hit, regular skill | 0.25-0.4 | 35-50 | 40-90 |
| Ranged release (bow) | 0.25 | 45 | 60 |
| Heavy single impact / grab finisher / crit | 0.25-0.5 | 55-70 | 40-70 |
| Channel rumble | 2.5-3.4 | 15-22 | 60-400 |
| Ultimate detonation / boss | 0.35-3.5 | 70-100 | 150-700 |

- Durations cluster at 0.15-0.35 s (median 0.25). Range = 2-3x the visual radius for players; 40-45 for single target, 50-75 for area, 150+ for arena, 700 for bosses.
- In a sequence the later beat is 1.4-1.8x stronger (25 -> 45, 35 -> 50, 40 -> 55). In rising moves (UpwardsKick, StarLariat) the biggest shake is the launch, not the landing.
- Slash swings and combo hits often fire no shake at all; the hit-react module on the target carries it.

Screen effects:
- **ContrastFlash** is the house impact frame (ColorCorrection to Brightness 0.1, Contrast 2, Saturation -1, grey tint 163 over 0.1 s, reversed from 0.05 s, gone at 0.25 s). Used on the payoff frame only, usually gated to 20-100 studs of the camera.
- **ScreenFlash**: tinted frame at transparency 0.65 (35% opaque), fades 0.071 s (violent) or 0.1 s (soft), hold 0.01 s. White for big detonations (EvolveEffect in 0.25, out 2.5 s, to hide a model swap).
- FOV used only in screen takeovers: 70 -> 85 -> 100 in CeroMetralleta, 70 -> 60 over 1 s for a rift state. Never on regular hits.
- Colour correction beyond ContrastFlash appears only on ultimates and bosses (Contrast +0.25 to +2.4, Bloom 1.5/size 30 for 0.3 s).
- Lights are rare and short: PointLights held 0.25-0.5 s then faded 0.35-0.75 s to Brightness 0 and Range 0. Several modules ship lights too weak or never faded.
- Blur only via the shake helper's `Blur` flag (size 10, 0.15 in, 0.15 out) on boss channels.

## 3. Recurring layer recipes

1. **Bright/dark twin.** Every important bright sprite has a copy with Brightness 0 or LightEmission -1 to -3, 0.01 ZOffset behind it. It gives an outline and contrast on bright skies. Seen in about 30 of 49 modules, 10+ times in some. The shared punch-ring preset (tex 119469865097672, 17721874069, 97463521190262) is copied verbatim between PsychoCrash, SurgeFist, GuardbreakFX, ImpaleHit and BruteForce.
2. **Negative LightEmission for saturation and black.** LightEmission -0.25 to -6 with Brightness 5-200 keeps a saturated colour from washing to white under additive stacks, or draws pure black. It shows up in nearly every new module. Black-first impact frames are drawn in world space this way (FellCrescent beam at Brightness 0 for 0.2 s, BladeFlow black ink cuts, BowFireVisuals and QuincySummon 2-6 frame black stars), replacing a screen flash.
3. **Spike-to-ring / slit-to-fan on SpecialMesh 8501563708 + HDR decal.** This is the most reused mesh: 16+ modules. The long axis scales x0.1-0.3 while the cross-section grows x3-7 over 0.1-0.44 s (Sine/Cubic Out). The decal starts at transparency -2 so it holds opaque for the first third. HDR decal colour x2-x40 (default about x3.9); values of x100+ are accidents.
4. **Collapsing column ("air sucked in").** A flat ring 15-63 studs wide shrinks to 3-9 studs while rising 3.4-8.7 studs, paired with an expanding ring (ends 14-30 studs, start transparency 0.8-0.97, Cubic Out 0.45-1.0 s). Pull then push. Used in 3 of 4 kick modules.
5. **Shape inversion.** Long-thin turns into short-wide (length to 26-56%, cross-section x5-24) in 0.1-0.6 s, so one mesh reads as both a strike and its shockwave.
6. **Counter-motion.** In directional blasts 1-2 layers move forward 15-20 studs while 2 move back 20-31 studs. Shell pairs counter-rotate ±145-150 degrees. This gives recoil and volume.
7. **Rotate-only mesh rings.** Start and End are the same size with a 90-225 degree yaw difference, so with an Out ease about 70% of the turn happens in the first 0.15 s. Every mesh layer has a 35-145 degree yaw delta.
8. **Faint shell stacks.** 3-6 Neon, DoubleSided shells at 90-96% transparency with different travel and opposite scaling (Tenran 6, PiercingDraw 3). About 60% of mesh layers in the group start at 0.7 transparency or above: meshes mostly add volume, and the read comes from a few snap layers.
9. **Flat sprite slash stack.** 5-7 one-particle flipbook cards, VelocityPerpendicular, speed about 0, fixed rotations 10-25 degrees apart, size 0 -> 12-30 studs reaching 60-70% by 20% of life, life 0.04-0.22 s, with one or two black copies under them.
10. **Heavy-drag launch.** Speed 50-1400 studs/s with Drag 7-25 (48-300 for needles) so bursts stop within 5-10 studs in about 0.1 s. Needles use VelocityParallel with Squash 0 -> 2-4.
11. **Staggered-life copies.** One ring texture repeated at lifetimes like 0.05/0.12/0.3/0.6/1.2 s gives continuous expansion from a single frame of emission.
12. **Bezier convergence.** 7-25 orbs or streaks on a cubic bezier with control points at 25% and 75%, pushed 3 and 6 studs sideways, 0.21-1.0 s flight, fade from 50%. Used for charge-ins (Kurohitsugi, LetztStil, PiercingDraw, StarEagleKick, ParasiteFX, AriseEffect, DragonMagmaFly).
13. **Grey wind-up, coloured release.** Wind-ups are neutral grey or white; the theme hue appears only at the release. Under 15% of emitters are saturated, and greys and blacks are never recoloured, so the value structure survives any player colour.
14. **Rate x short life for barrages.** About 900 particles/s at 0.01-0.1 s life keeps only 60-100 on screen. Volume emitters on invisible parts are sized to the hit area and toggled with `Enabled` or `EmitDuration`.

## 4. Numeric house values (particles)

| Property | Values |
|---|---|
| EmitCount | 1-3 on 70%+ of emitters (rings, flashes, cards); 5-25 sparks, streaks, smoke; 25-70 dust and debris; one 100-count glitter or spark layer per big module |
| Burst totals | per-swing 60-70 particles; regular skill hit 240-610; ultimate 900+ (Kurohitsugi swap frame 214 emitters / about 920 particles) |
| LightEmission | 1 additive glow, rings and wind; 0.1-0.6 smoke; -0.25 to -6 dark or saturated |
| Brightness | 0.03-0.5 large faint overlays and wind; 5-25 colour cores; 35-100 on 1-3 frame flashes; 150-200 single cores |
| ZOffset | -6 to -2 backings; 0.001-0.2 to sort coplanar sheets; 1-3 colour; 4-7 sparks and cards; 9-37 forced-front flashes |
| Large ring start transparency | 0.8-0.97 on 15-92 stud rings so they show the area without hiding players |
| Orientation | VelocityPerpendicular for rings and wind sheets (~70%); VelocityParallel + Squash for needles and streaks |
| Flipbooks | Grid4x4 OneShot default for shapes; 8x8 for smoke and wind; 2x2 Random for sparks and chips; TimeScale 0.25-0.9 to stretch short flipbooks |
| Gravity | smoke and dust -5 to -68; rocks -150 to -840; "suction" +445 to +595 with drag 6-10 |
| LightInfluence | 0.1-0.9 only on smoke and dust (the only lit layers) |

Recurring asset ids:
- Meshes: 8501563708 (ring/disc/spike carrier, 16+ modules), 4681227436 (swirl shell), 7430299023 (wind ring), 1851169338 (flat ring), 7472102456 (thin disc), 18651634841 (thin ring), 5697933202 (sphere, ForceField), 5644846238 (rock chunk).
- Floor shock set: 134323380005873, 123667589944968, 114681073274543 (8+ modules).
- Glows: 1075864321, 9515524899, 77024587778878, 16879789169.
- Flash disc: 10039693328. Wind ring: 10859315454 (6 modules).
- Hit kit: 105427977618886 (blurred flare), 131811029570995 / 126982940951474 (rings), 129168684324286 / 12385813444 (impact).
- Dust: 6741906057, 10077113527.
- Mesh tween styles: Cubic Out (~60-70% of part tweens), Sine Out for SpecialMesh scale, Quint Out for snap rings and slow wind, Quad Out for long tails. Script tweens fall back to Quad Out (TweenService) or Sine InOut (dispatcher Tween).

## 5. Naming and hierarchy conventions

- **Signature:** `Fire(context, args)`, where context carries `ClientEffects` (the dispatcher, used to call shared effects by `Type`) and args carries `Character`, `CFrame`, `Speed`, colour and an entry key. Multi-entry modules branch on a string (ParasiteFX 6 entries, FlowerVisuals 3, PiercingDraw Startup/Slash).
- **One Model per beat** (`StartModel`, `KickModel`, `SlashModel`, `FinishEffect`) with an invisible 0.1-stud or 2x2x1 `Root` PrimaryPart. Clone it, `PivotTo` the caster root, parent to `workspace.Debris`, emit, then destroy on a timer. Invisible carrier parts exist only to orient emitters; a part's volume is the spawn region for volume emitters.
- **Mesh layer:** a Model holding a `Start` and an `End` part, with tween attributes on the Model (`Duration`, `Part_TweenParams = "Cubic,Out"`, `Mesh_StartTransparency`, `Decal_StartTransparency`). Layers sit inside `MeshEffects_AutoFire` so the emit helper fires them with the particles.
- **Timing in attributes on new content:** `EmitCount`, `EmitDelay`, `EmitDuration`, `TimeScale_*`. Old content sequences everything in script; Kurohitsugi has 418 of 436 EmitDelays at 0.
- **Weapon hooks by name:** `WeaponModel` -> `Blade` with `Base`/`Tip` attachments. Server state is read from the character's `Status` folder (`MoveActive`, `Gripping`, per-move flags).
- **Colour:** one runtime recolour helper, with tag opt-out `DontColor` or opt-in `Color`. Opt-in is safer because authored gradients survive. A `hakiColor` attribute marks a second recolour hook.
- **Emitter names are unreliable** (`1`, `ddadadadad`, GUIDs, `wtf`); roles must be read from values.

## 6. Old vs new modules

| | Older | Newer |
|---|---|---|
| Emit path | `EmitParticles` + MeshEmitModule, Start/End tween only | `EmitParticles(model, {ForgeEmit = true})`: per-layer `EffectDuration` ranges, curve attributes, random start rotation 0-720 deg, spin decay 12 -> 1, beam width tracks, trails, camera shake stored on the model |
| Timing | script waits, EmitDelay 0 | attributes (EmitDelay, EmitDuration, TimeScale ramps) |
| Assets | 7-10 digit texture ids, no flipbooks, constant-size rings, Rate-only emitters, flat single-colour tint | 14-15 digit ids, 4x4/8x8 one-shot flipbooks, per-particle colour ramps to black, negative LightEmission, HDR decals |
| Weight | heavier, more opaque | lighter (FlashStepEffect's newer model cut ground rocks 12 -> 3 and raised smoke start transparency 0 -> 0.6-0.7) |
| Structure | copy-pasted beats, deep nesting | re-check gate after each wait, single cleanup closure (UpwardsKick) |

**Hazard:** mixed generations. SurgeFist's cone and DragonMagmaFly's flipbook layer carry new-tool attributes but are fired by the legacy helper, which ignores them, so they do not play as authored. LetztStil authored 12 library beams but fires them through the simple path, so they never render. Several modules ship superseded templates beside the live ones: Kurohitsugi has 126 dead emitters (27%), GuardbreakFX has 62 and FlashStepEffect has a `_semiold` model.

## 7. Systemic flaws (put these in the anti-pattern list)

- **No distance cull on visuals** in about 40 of 49 modules. Only shakes carry a range. Bursts of 66-245 emitters fire for players 500 studs away. Use the cull helper (300-stud default) at Fire and on each later beat.
- **Speed scaling applied only to waits.** Fixed waits mixed with scaled ones (`0.72 - 0.61/Speed`) land late at one speed and overlap at another.
- **Cleanup out of step with content.** Timers start at Fire instead of at release (BowFireVisuals), emitters outlive their model (5.74 s cracks on a 3 s model), welds and attachments leak, and the global state restore is not guaranteed (FOV hard-reset to 70).
- **Tween bugs:** transparency tweened from 4 to 1 (it never shows), sound template volume faded instead of the playing clone, fractional EmitCount (0.667, 16.5) that truncates, HDR values in the millions.
- **R6-only limb names** without guards in about 10 modules.
- **Dead content** cloned every cast: zero-count emitters, beams without attachments, lights at Range 0, unused sounds.
- **Authored ground-colour attributes** (`UseGroundColor`, `UseCastColor`, `Ground_Only`) on emitters in 5+ modules that no runtime reads. Only SurgeFist and the shared rocks/raise helpers sample floor colour.
- **Sound** is thin: most modules play 0-2 sounds, none pitch-randomised, none retimed with Speed. CeroMetralleta repeats one sound 12.5 times per second.

## 8. Ten best reference modules in group C

1. **Kurohitsugi**: multi-phase pacing (charge, telegraph, pause, build, swap, decay at a 2:1 ratio), constructing a large solid from layered shells, swap-on-impact with a 920-particle burst, a three-tier shake (8 / 22 / 75), and a dark-energy palette.
2. **Beurteilung**: the cleanest single-hit cinematic (0.5 s reveal, 0.4 s hover, 720-degree spin in 0.2 s, 23.5-stud plunge in 0.1 s, 1 s linger), trails offset 6-7 studs to draw the spin, frame-time-integrated motion and two cull radii.
3. **BloodTax**: the heavy melee slash. Pre-flash, mesh, then particles + shake + flash one frame apart; a disc-stack arc with dark twins; liquid and ink recipes; floor residue.
4. **IcePillar**: a full multi-phase AoE with a Neon shell flash and warning glow, a chunk shatter that swaps to 5 pre-cut physics pieces, and ranked shakes 35 -> 50. The best mesh-timing reference.
5. **SwingingThrow_OnGrab**: the best mesh stack (9 Start/End layers with counter-rotation, counter-motion, negative scale and HDR decal flare) plus an animation-marked pulse loop.
6. **DragonFist_Part2**: the slam. Clean down/out/up mesh ordering, a ground-probe trigger, a proximity-gated ContrastFlash, and every particle role present.
7. **UpwardsKick**: the newest structure. Three-beat launcher with a shake ramp and progressive tilt (0 / 40 / 70 degrees), built with the ForgeEmit authoring path, a gate after every wait, and one cleanup closure.
8. **FlowerVisuals**: speed-normalised sync with cancel gates, a grey-to-colour release, escalating shakes 40 -> 55, velocity comets, and a full persistent-zone rig (beams, orbit trails, streaming emitters).
9. **EvolveEffect**: escalation structure (rumble 15, warning jolt 25 0.75 s before, blast 75), beam pillars, and a white flash hiding a model swap.
10. **CeroMetralleta**: environment takeover (map void-out with save and restore, closing dome, colour grade, FOV 70 -> 100) and sustained fire with cheap and heavy shots alternating every 0.08 s.

Honourable mentions: SurgeFist (directional punch, beam funnel), ImpaleHit (hit-react beat structure and liquid), FellCrescent (hit-frame-anchored timing, black-first beam), BowFireVisuals (two-phase template with status gate), RockCharm (procedural buff orbit).

## Rules

1. Size an effect by its impact-frame budget: the largest sprite lives 1-6 frames, rings 0.1-0.7 s, smoke 0.5-3 s, residue 3-5x the hit.
2. Pair every bright sprite with a dark twin (Brightness 0 or LightEmission -1 to -3, ZOffset 0.01 behind).
3. Fire ContrastFlash only on the payoff frame, gated to the camera within about 100 studs; use ScreenFlash at 0.65 transparency for themed hits.
4. Pick shake values from the table above, and make the second beat 1.4-1.8x the first.
5. Let a few solid snap meshes (0.1-0.25 s) carry the read and many faint meshes (0.8-0.97 start transparency) add volume. Give every mesh layer a different duration and a yaw delta.
6. Keep wind-ups grey and release in colour; recolour only tagged layers.
7. Scale every timing (waits, lifetimes, tweens, shakes, cleanup) by the same speed factor, or anchor to the hit frame like FellCrescent.
8. Cull visuals by distance at Fire and at each beat; destroy clones at the longest particle + 1 s, timed from the beat that emitted them.
9. Check that the runtime firing a model reads the attributes it was authored with.

## Gaps

- The newer ForgeEmit runtime's easing curves are stored as binary attributes, so exact easing shapes for new-path mesh layers are unknown.
- CollectionService tags (`Color`, `DontColor`) are not in the extract; which emitters keep their authored colour is inferred.
- Server-side timing (hitboxes, animation lengths, barrage durations) is not in the extract; anim-sync values come from client waits only.
- Mesh and texture images were not viewed; shape names come from instance names, sizes and motion.
