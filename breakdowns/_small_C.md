# Group C: small modules

Compact breakdowns of the group C effect modules that are too small for their own file (under about 60 script lines and 40 instances). Same content as the full breakdowns, shorter. Shared helpers referenced here (screen flash, contrast flash, positional shake, emit-by-attribute) are described in the core notes.

## BlademasterScreen

**Sees:** a 0.15 s dark-red wash over the screen with a hard contrast pop, fired on a blade-stance hit. **Category:** screen effect. 27 lines, no instances.

| t (s) | What | Values |
|---|---|---|
| 0 -> 0.071 | Full-screen flash frame fades in | colour RGB (85, 0, 0), target transparency 0.65 (35% opaque) |
| 0.071 -> 0.081 | Hold | 0.01 s |
| 0.081 -> 0.152 | Fade out | 0.071 s |
| 0 -> 0.05 -> 0.15 | Contrast flash (shared helper): a ColorCorrection tweens toward Brightness 0.1, Contrast 2, Saturation -1, tint grey 163 over 0.1 s, is reversed after 0.05 s, removed at 0.25 s | reversing at half time means it peaks at roughly Contrast 1.5, Saturation -0.75 for about 1 frame |

**Why:** 0.071 s is about 4 frames at 60 fps: 4 in, 1 hold, 4 out. The flash never exceeds 35% opacity, so the fight stays visible; dark red rather than white because the contrast flash already whitens highlights, and the red fills the shadows (blood read). The two effects together give a tinted impact frame without any world VFX. Total 0.15 s (correction object lives 0.25 s).

**Steal:** tinted flash at 0.65 transparency + desaturating contrast spike, 4-1-4 frames. **Flaw:** boilerplate (raycast params, unused requires) copied into a 6-line effect.

## FlowerScreen

**Sees:** a soft pink screen wash with a contrast pop, then petals drifting across the screen for half a second. **Category:** screen effect. 33 lines, no instances.

| t (s) | What | Values |
|---|---|---|
| 0 -> 0.1 -> 0.11 -> 0.21 | Screen flash | colour RGB (255, 170, 255), target transparency 0.65, fade in 0.1, hold 0.01, fade out 0.1 |
| 0 | Contrast flash | same shared helper as above |
| 0 -> 0.5 | Camera-overlay particle set `PetalsMany` (particles parented to a part locked in front of the camera) | duration 0.5 s, unique id per call so overlapping calls do not cancel each other |

**Why:** identical recipe to BlademasterScreen with three changes that set mood: 0.1 s fades instead of 0.071 s (6 frames, softer), pink instead of dark red, and a 0.5 s screen-space petal layer that outlives the flash so the hit has a gentle tail. Shows the house rule: one flash recipe, re-skinned by colour and fade time; character comes from the added overlay layer.

**Steal:** flash fade 0.07 s for violent, 0.1 s for elegant. Screen-space particles for 0.5 s as the "afterglow" of a themed hit.

## DimensionalScreen1

**Sees:** the view narrows and tints blue with a slowly rotating spiked vignette while the player is inside a dimension rift, with a short violent camera jolt. **Category:** screen effect (sustained state). 26 lines, no instances.

| t (s) | What | Values |
|---|---|---|
| 0 -> 0.7 | ColorCorrection tint RGB (85, 170, 255), Brightness -> 0.1, Contrast -> 0.25 | 0.7 s |
| 0 -> 1.0 | Camera FOV -> 60 (from 70) | 1.0 s |
| loop | Spiked vignette image rotates 4 degrees per second; its transparency breathes between 0.85 and 1.0 on a sine of real time (period 6.3 s) | until the state flag is cleared by another call |
| on end | FOV -> 70 over 1 s, correction back to neutral over 0.7 s, vignette fades over 1 s, objects destroyed at +3 s | |
| after | Legacy screen shake: Duration 4.5, Intensity 80 | the legacy helper treats Duration as a step count at 0.03 s per step, so this is 4 steps = 0.12 s of random camera offset up to +-0.8 studs per axis |

**Why:** FOV -10 over a full second is a slow push-in: it signals "enclosed space" without motion sickness. The vignette is nearly invisible (15% opacity at peak) and rotates at 4 deg/s, so it is felt as unease, not seen as an overlay. Tint and FOV both ease over 0.7-1.0 s because this is a state, not a hit.

**Flaws:** the shake uses the old offset-based helper where "4.5" does not mean seconds; with Intensity 80 it is a 0.8-stud jolt, far stronger than the newer shaker's typical 15-45. If the state loop blocks the caller, the shake only plays when the state ends `(not provable from this module)`. Use the newer shaker with explicit seconds.

## HapticEffect

**Sees:** nothing; the controller rumbles. **Category:** screen effect (feedback channel). 36 lines, no instances.

- Reads the local player's settings once at load. On Fire: creates a `HapticEffect` instance, sets its type from the `HapticType` string argument, parents it to workspace, plays it and destroys it when it ends.
- Called alongside visual effects by the server, so rumble is authored per ability like a shake.

**Flaws:** the settings gate is inverted: it plays only when the "Controller Haptics" setting is false. Settings are cached at module load, so toggling the option mid-session has no effect. No intensity or duration scaling; only the engine's preset types.

**Steal:** treat haptics as one more effect type in the dispatcher with a single enum argument, gated by a user setting (checked at fire time).

## GreatswordM1Slam

**Sees:** a heavy blade tip hits the ground: a low dust ring and upward dust burst with a few orange sparks, small rocks pop out of the floor, and the camera kicks. **Category:** slam/AoE (light, per-swing). 43 lines, no own instances; uses the shared `DustExplode` template (14 instances, 8 emitters).

| t (s) | What | Values |
|---|---|---|
| 0 | Raycast 5 studs straight down from the given CFrame; abort if no ground | filter excludes characters and debris |
| 0 | Dust template placed on the ground point (raised by half its height), all emitters fired | destroy at 2.0 |
| 0 | Sound `MetalImpact1` on the dust part | |
| 0 | Shake at the point | Duration 0.2, Intensity 15, Range 35 |
| 0 | `PartBits` helper at the impact attachment, aimed straight up | terrain-coloured chips |
| 0 | `GroundRocks` helper: 3 rocks of 0.4 studs at 2 studs spread, centred 4 studs in front of the impact | |

Particle stack (all on one attachment 7.35 studs forward of the part origin, i.e. at the blade tip):

| Role | Texture | Count | Life (s) | Speed | Size | Other | Why |
|---|---|---|---|---|---|---|---|
| Ground rings x2 | 16426748860 | 1 each | 0.3 and 0.7 | 0 | 0 -> 10 and 0 -> 12.5, 90% of growth in the first 40% | VelocityPerpendicular (flat on the floor), transparency 0.93 -> 1, one with LE 1 | two rings of different life read as a fast shock and a slower dust front |
| Flat dust disc | 2443461141 | 3 | 0.6 | 0 | 5 -> 10 -> 5 | transparency 0.956 -> 1 | barely visible ground haze |
| Dust puffs | 7216854921 | 15 | 0.4-2.35 | 12-35, spread 80 deg | 1 -> 6.4 | accel -20, drag 3, transparency 0.56 -> 1 | main body; long random life staggers the fade |
| Directional dust | 7216855364 | 15 | 0.4-1.0 | 16-50, spread 25 deg | 1 -> 6.75 | VelocityParallel, transparency 0.97 | streaks along the swing direction |
| Chips | 7216849215 | 15 | 0.6-1.8 | 12-50, spread 360 | 1 -> 0 | accel -15, drag 3 | debris |
| Grit | 15740276373 (2x2 flipbook, random frame) | 10 | 0.5-1.0 | 10-60 | peak 0.13 | LE -1, accel -20, drag 6.9 | dark specks for contrast against the pale dust |
| Sparks | 7216855914 | 7 | 0.35 | 25-80 | 0.35 -> 0 | orange `#ff4608`, Brightness 10, LE 1, accel -50, drag 8 | the only saturated element: metal on stone |

**Why:** a basic attack fires many times a minute, so it is 66 particles, one sound, the default shake at 0.2 s (shorter than the 0.25 default) and 3 tiny rocks. The rocks land 4 studs ahead of the dust so debris appears to be thrown forward along the swing. **Steal:** ground effects always raycast and abort on a miss; never spawn dust in mid-air. **Flaw:** drag 3 with speeds up to 50 lets a few puffs travel 10+ studs; the template is anchored at its authored offset, so the "tip" position depends on a hard-coded 7.35-stud attachment offset rather than the real weapon length.

## QuincySummon

**Sees:** a bright blue star-burst and inward shine on the weapon as it materialises in the hand. **Category:** aura/transform (weapon summon flash). 46 lines, no own instances; shared template `SharedAssets.QuincySummon` (34 instances).

| t (s) | What | Values |
|---|---|---|
| 0 | Target part = `ToParent` argument, else the weapon blade, else its handle; abort if none | |
| 0 | Sound `QuincySummon` on that part | |
| 0 | Each child attachment of the template is cloned onto the part, recoloured to the player's energy colour, emitted | destroy at 3.0 |

Sample of the stack (blue `#2f8aff`, all EmitDelay 0):

| Role | Texture | Count | Life (s) | Size | Other | Why |
|---|---|---|---|---|---|---|
| Star flash | 10762715160 (8x8 flipbook, one-shot) | 1 | 0.08 at TimeScale 0.3 (about 0.27 s real) | 12 -> 5 -> 9 -> 0 | RotSpeed 500, Brightness 4 | a 64-frame flipbook slowed by TimeScale: the size dip at 10% then rebound makes a double pulse |
| Black flicker | 73666309925862 | 1 | 0.1 | 0 -> 54 -> 5 -> 22 -> 5 -> 15 -> 0 | **LightEmission -3**, Brightness 15, RotSpeed 1500, ZOffset 1.4 | a negative-light shape strobing between huge and small for 6 frames: the contrast frame |
| Inward shine | 18494961148 | 3 | 0.35 | 11.9 -> 1.25 | VelocityPerpendicular, LE 1 | shrinking = energy condensing into the weapon |
| Expanding hit discs | 6741875983 | 10 | 0.35 | 0 -> 7.5 | speed 25-43, drag 15, spread 360, VelocityPerpendicular | 3D burst of discs facing outward so it reads from any angle |
| Haze | 6741906057 | 2 | 0.4 | 0 -> 12.3 | transparency 0.81 -> 1, Brightness 3 | soft glow carrying the colour |

**Why:** summon = converge then exist: one shrinking layer (shine in), one strobing contrast frame, one soft outward haze. Attached to the weapon part itself so it follows the hand during the draw animation. **Flaw:** the size multiplier is applied only when a child is itself a ParticleEmitter, but the template's children are attachments, so `SizeMultiplier` does nothing here; iterate descendants instead.

## ParryShine

**Sees:** a quick star-glint on the tip of the blade (or on the fist, twice as large, with a puff of wind and a few speed lines) the instant a parry lands. **Category:** hit-react. 54 lines, 7 instances, 3 emitters.

| t (s) | What | Values |
|---|---|---|
| 0 | Glint attachment cloned to the blade's `Tip` attachment (weapon) or to the named limb (unarmed, size x2) | destroy at 0.25 |
| 0 | Glint emitter fires | 1 particle, life 0.15 s |
| 0 (unarmed only) | Shared punch-wind helper on the limb | 0.2 s |
| 0.1 (unarmed only) | Speed-line attachment cloned to the limb and fired | destroy at +1.0; its emitters carry EmitDelay 0 and 0.035 |

| Emitter | Texture | Count | Life (s) | Size | Other | Why |
|---|---|---|---|---|---|---|
| Shine | 17603900459 (2x2 flipbook at 22 fps) | 1 | 0.15 | default 1 (x2 unarmed) | LE 1, ZOffset 2, LockedToPart, speed 0, transparency flat 0.2 | one locked glint that plays 3-4 flipbook frames; ZOffset 2 keeps it in front of the blade; locked so it rides the weapon during recoil |
| Line1 | 97119816149363 (2x2, one-shot) | 1 | 0-0.2 | 1.6 | Brightness 15, VelocityParallel, LockedToPart, squash -1 +-1 | a single stretched streak along the limb |
| Shards | 72538986598009 (2x2, random start frame) | 3 at +0.035 s | 0.012-0.058 | 1.66 +-1.33 | Brightness 12, drag 51, ZOffset 2.2, grey `#b8aca6` | 1-3 frame flecks: reads as sparks without lingering |

**Why:** a parry must be confirmed in under 0.2 s and must not hide the next attack, so it is 1 particle on a weapon and 5 on a fist, all dead by 0.2 s. The fist version is doubled because a fist has no long silhouette to carry a small glint. The 0.1 s delay on the speed lines places them on the recoil frame, after the glint, giving a two-beat read (contact, rebound). **Steal:** put a `Tip` attachment on every weapon so effects can target the point of contact by name. **Flaw:** if no blade tip is found the glint is still emitted while unparented (wasted work, no visual).

## BossSummon

**What the player sees:** a boss arrives with a single huge ground blast: a 45-stud flash disc, spinning dark and white shock rings 15-25 studs wide, dust thrown up and outward, and a big textured ground sigil that scales up and turns 18 degrees while it fades, under the strongest screen shake in this batch.
**Category:** slam / AoE (spawn / summon). Script 60 lines, 23 instances: 1 emitter carrier part (19 emitters), 1 sigil part with SpecialMesh + Decal. Argument: `CFrame` (spawn point).

| t (s) | what fires | values |
|---|---|---|
| 0 | `BossSummonEffect` (4 x 0 x 4 plate) at the CFrame, emit; shared `Explosion1` sound | destroyed at 5 s |
| 0 | Shake | Duration 0.26, Intensity 100 (magnitude 5), Range 150 studs |
| 0 - 0.42 | Sigil `MeshImage`: SpecialMesh 15992361409, decal 15900785401 (ZIndex 2) on a Neon part 29.8 x 3.9 x 29.8; mesh Scale (0.1, 0.1, 0.1) -> (1.54, 0.192, 1.54) and yaw +18 degrees | 0.42 s, Sine InOut (shared Tween default) |
| 0 - 0.5 | Sigil decal Transparency 0 -> 1 | 0.5 s; part destroyed at 5 s |

**Camera:** Intensity 100 within 150 studs is 2x the next-largest shake in this batch (50) and 3x the usual range: a boss entrance is an arena-wide event, everyone should feel it. Duration stays short (0.26 s) so it is a jolt, not a rumble.

**Mesh:** the sigil grows 15x in X/Z while staying flat (Y 0.1 -> 0.19), and turns 18 degrees during the growth: a stamped seal opening. The fade (0.5 s) outlasts the growth (0.42 s) by 5 frames, so it is seen near full size briefly before vanishing.

**Particles** (all Locked; greys `#474747`, white, dust `#aaaaaa` to `#e1e1e1`):

| role | emitters | tex | count | life (s) | size | notes |
|---|---|---|---|---|---|---|
| flash disc | `Shockwave_Init` | 18494961148 | 1 | 0.06 | 0 -> 23.7 -> 45 | Disc shape, VelocityPerpendicular, start transparency 0.51: 4-frame 45-stud flash |
| spinning rings | `ShockwaveLarge`, `Shockwave`, `CirclingBlack`, `CirclingWhite`, `Circling` | 7216847656, 1084996536, 8047533775, 18434854423 | 2-3 | 0.09-0.65 | 15.6-25.2 constant (CirclingWhite 0 -> 14.7) | RotSpeed +-1000 deg/s, fixed start Rotation 60-200; transparency 0.81-0.97 (faint) except `Shockwave` (0 -> 1 in 0.09-0.13 s); a Brightness-0 black ring under white ones |
| wind | `Wind1`, `Wind3` | 10859315454, 14329791140 | 6, 6 | 0.55-1.5 | 0 -> 11-21 | RotSpeed 50-175, faint |
| ring | `Shockwave` (on part) | 16426748860 | 3 | 0.3 | 0 -> 10 | Disc |
| dust up | `DustUp` (attachment rotated -90 on X) | 6741906057 | 25 | 0.7-1.1 | 0 -> 6.6 | Speed 40-80, Drag 6, spread 25-180: a dust crown |
| dust out | `DustUp` (part) | 16426854591 | 5 | 0.3-0.5 | 15 -> 0 | Speed 50 radial, VelocityPerpendicular |
| debris | `Bits`, `DustBits` | 15740276373 (2x2 random frame) | 10, 5 | 0.4-1 | 0.25-0.43 | Speed 15-100, gravity -50 / -100, LE -1 |
| lines | `LinesSmall` | 1084982817 | 12 | 0.15 | 0.73 -> 0, Squash 5.5 | Speed 0-200, Disc ShapePartial 12, transparency 0.95 |
| smoke | `BigSmoke` | 13722306832 (4x4, 32 fps) | 5 | 1-1.5 | 10.8 | Speed 40, transparency 0.97, FacingCameraWorldUp |

**Technique:** one clone and emit, one mesh tween trio through the shared Tween effect, shake sized by audience (range 150). Placement uses the passed CFrame as-is (no ground snap).

**Steal:** for an entrance, pair a 4-frame giant flash disc (45 studs) with 2-3 constant-size spinning rings (RotSpeed 1000, 15-25 studs, transparency 0.8-0.97) and a flat sigil that scales 15x and turns about 18 degrees in 0.42 s. Give it the biggest, widest, shortest shake.

**Flaws:** no ground snap; most rings start at 0.94-0.97 transparency and are nearly invisible; the sigil part is Neon but fully transparent (only the decal shows), so the material choice does nothing; no distance cull for 19 emitters (the shake has a range, the visuals do not).

## WrestlingHeavy

**What the player sees:** a grappler plants and dust sprays forward off their feet; on a critical version a second dust spray kicks backward 0.61 s later and then a white air-burst ring explodes 10 studs in front of them with a hard shake and a pitched-up smash sound.
**Category:** hit-react (heavy grapple strike with crit branch). Script 47 lines, 20 instances: 2 sounds, 3 carrier parts, 14 emitters. Arguments: `Character`, `Speed` (animation speed).

| t (s, Speed 1) | what fires | values |
|---|---|---|
| 0 | `DustFront` at root - 2.8 studs (feet), emit | `DustUp3D` 70 particles forward + 14 black bits; destroyed at 1.5 s |
| 0.61 / Speed | Gate: character alive and status `CritActive` present | otherwise stop |
| 0.61 | `DustBack` at the feet (same emitters, EmissionDirection Back) | destroyed 1.5 s later |
| 0.72 | (waits 0.72 - 0.61/Speed) `PunchFx` at root + 10 studs forward, pitched -90 degrees so its up axis points forward | destroyed 3 s later |
| 0.72 | Shake at PunchFx | Duration 0.3, Intensity 55 (magnitude 2.75), Range 40 |
| 0.72 | Sounds `Hit` (187137517, PlaybackSpeed 2.1) and `Smash` (9118613444, PlaybackSpeed 2, Volume 0.7) | both pitched up 2x: shorter, sharper (inferred) |

**Camera:** 55 for 0.3 s within 40 studs, the second-strongest hit shake in this batch; only on the crit branch, so normal hits feel lighter by contrast.

**Particles:**

| part | emitter | tex | count | life (s) | size | motion | notes |
|---|---|---|---|---|---|---|---|
| Dust | `DustUp3D` | 6741906057 | 70 | 0.5-1.3 | 0 -> 3.3 -> 2.8, Squash -0.33 -> 0 | Speed 15-30, Drag 9, spread 15-50, Front or Back | `#cccccc`, LE 0.1, VelocityParallel: a fan of dust skidding along the ground |
| Dust | `Bits` | 972187391 | 14 | 0.5-1.4 | 0.12 -> 0 | Speed 10-30, gravity -5 | black specks, ZOffset 2.2 |
| PunchFx | unnamed | 12923251942 | 2 | 0.2 | 0 -> 16.6 | Speed 17, spread 1 | VelocityPerpendicular disc that travels forward while growing; start transparency 0.85 |
| PunchFx | `wind` x2 | 10278362571 | 3, 3 | 0.1-0.17 x TS 0.55 | 3.5-5 -> 11.7 | RotSpeed 2000, Speed 1-12, acceleration +20 up | spinning air rings |
| PunchFx | unnamed | 1084982817 | 5 | 0.18-0.25 | 0.22 -> 0, Squash 1.5 -> 2.8 | Speed 32-70, spread 60 | Brightness 15 speed lines |
| windvfx (rotated -90) | `Wind1`, `Wind3` | 10859315454, 14329791140 | 18, 6 | 0.55-1.6 | 0 -> 16.3 / 6.4 | Speed 1.5-7, Drag 6 | faint (0.86-0.95 after the first 2% of life) |

**Technique:** feet-level dust placed once (not welded) because the grappler is planted; impact placed 10 studs ahead along the root's look vector, where the struck target is (inferred); server status gate before the payoff.

**Steal:** 70 small VelocityParallel dust sprites with Drag 9 and spread 15-50 make a convincing skid fan; mirror it with EmissionDirection Back for a second step. Gate heavy shakes on the crit branch.

**Flaws:** the second wait is `0.72 - 0.61/Speed` instead of `(0.72 - 0.61)/Speed`: at Speed 2 the impact comes at 0.72 s instead of 0.36 s, and below Speed 0.85 the wait goes negative and the impact fires with no gap. `HumanoidRootPart` and `Status` are indexed without guards. No distance cull.

## Rules from the small modules

1. One screen-flash recipe, re-skinned: tinted full-screen frame at 0.65 transparency, 0.07 s fades for violent hits and 0.1 s for elegant ones, always paired with the 0.15 s contrast spike.
2. State screen effects (rift, buff) ease in and out over 0.7-1.0 s and change FOV by no more than 10; hit screen effects finish inside 0.25 s.
3. Per-swing and per-hit effects stay under about 70 particles, one sound, default shake (15 intensity, 0.2-0.25 s, 35 studs) or none.
4. Confirmation glints (parry, proc) are 1-5 particles, locked to the part, dead by 0.2 s.
5. Ground effects raycast first and abort on a miss.
6. Clone effect attachments onto the weapon or limb itself when the effect must follow an animation; clone anchored parts into the debris folder when it must stay in the world.
7. Give weapons a named tip attachment so effects can target the contact point.

Anti-patterns seen: copied boilerplate (unused raycast params and requires) in 6-line modules; a legacy shake helper whose Duration is a step count, not seconds; an inverted settings check; a size multiplier applied to the wrong hierarchy level; cleanup timers 4-10x longer than the visible effect.
