# WormArcFX

## 1. What the player sees
Something large bursts through (or dives into) the ground: a 25-45 stud brown/grey dirt eruption with thrown rocks, flat wind rings, a short spray of orange sparks and a ring of raised slabs about 20 studs across. It is a single-frame burst with 2-3 s of settling smoke.

Category: **slam / AoE** (ground breach for a burrowing creature's arc attack).

Fire params: `CFrame` (breach point and orientation) plus the dispatcher handle. Nothing else: no colour, no scale.

## 2. Timeline
| t (s) | what fires | values |
|---|---|---|
| 0 | Early exit if the local player has no character | see flaws |
| 0 | `WormArcFX` model cloned, pivoted to the given CFrame, parented to the debris folder | 2 parts, 55 emitters |
| 0 | `GroundRocks`: slab ring | Size 2.5 x 2.5 x 2.5, Distance 19, at position + 0.5 studs; 8 steps x 2 rows |
| 0 | `PartBits`: 6 physical rubble cubes at the CFrame | 0.4 stud cubes, 25-55 studs/s |
| 0 | Screen shake, only if the local root is within 55 studs | Duration 0.3, Intensity 45 |
| 0 | All 55 emitters burst once (no EmitDelay anywhere in this rig) | ~215 particles |
| 0.02-0.13 | impact frames end (lifetimes 0.02, 0.05, 0.1, 0.125) | |
| 0.2-1.0 | rings and wind finish | |
| 1-3 | smoke, ground stains (2.5 and 3 s) fade | |
| 5 | clone destroyed; slabs begin 1 s fade | |

Total ~3 s visible, 5 s cleanup.

## 3. Camera, screen and lighting
- Shake Intensity 45 for 0.3 s: shaker magnitude `45 * 0.05 = 2.25`, roughness 9, fade-in 0.02 s. It is gated by a manual distance test (local root within 55 studs of the breach) instead of the shared ranged helper. 55 studs is about 2x the visual radius: a boss-sized hit should be felt by players who are near but not in it. 0.3 s covers the impact frames plus the first expansion of the rings.
- No light, flash, FOV or post effect. The only saturated colour is one spark emitter (ff522f, Brightness 10, 12 particles); everything else is earth-toned or grey. That keeps it reading as "ground" and not "energy".

## 4. Mesh VFX
No mesh parts in the rig. The slab ring is procedural (shared GroundRocks):
- Radius: `(19/2 + 19/10) * random(0.7..1.15)` = 8.0-13.1 studs, 16 slabs.
- Slab size: base 2.5 cube -> row 1 (3.25 x 1.79 x 3.25) * random(1..1.5), row 2 (3.25 x 1.75 x 3.25) * random(1..1.5); row 2 leans outward 0.3-1 rad.
- Each slab copies ground colour/material from a down-ray and faces the centre. Default despawn 5 s, then a 1 s fade (no shrink flag here).
- Why this size and position: the hole should look big enough for the creature. A 16-26 stud crater diameter is about 4-5 character heights; the wind rings (26-46 studs) overshoot it so the slabs appear inside the blast, not at its edge.

## 5. Particle stack
Rig layout: `Part` (primary, 16.5 x 0.39 x 15.3, a flat plate at ground level) and `floor` (34.5 x 4.7 x 31.9, centred 2.5 studs above the plate). Emitters directly on a part emit from its volume, which spreads dust over a 34 x 32 stud area without scripting. Four attachments on `floor` at heights 0, -1.0, 0 and -2.55 relative to its centre (the last is at ground level for decals).

### Impact frames (white/grey, additive)
| name | tex | n | life | size | notes |
|---|---|---|---|---|---|
| Star10 | 17062451932 | 1 | **0.02** | 0 -> 32.5 | Brightness 10, Rotation 45, flat: a one-to-two frame star |
| Impact19 | 16892242416 | 1 | 0.05 | 0 -> 46.4 | VelocityParallel, colour c2c2c2 -> a7978b |
| B | 13894730107 | 1 | 0.1 (TimeScale 0.75) | 0 -> 44 | speed 378, LockedToPart, ZOffset -1.65: a vertical streak |
| SpeedLines | 18465146997 | 1 | 0.05-0.1 | 15.9 -> 5.9, Squash to 3 | speed 253, dark grey 424242 |
| shockwave x3 | 110119932167752 (x2), 123667589944968 | 1 each | 0.125 / 0.7 / 0.2 | 0 -> 15.9 / 24 / 28.4 | Brightness 2 / 0 / 5, flat |

### Wind and rings (flat on ground, VelocityPerpendicular)
| name | tex | n | life | size | RotSpeed |
|---|---|---|---|---|---|
| "5" spin ring | 126911513624516 | 1 | 0.2-0.7 | 0 -> 45.4 +-9 | 400-600, Brightness 6 |
| "5" x2 | 12444217105 | 2 + 2 | 0.2-0.7 and 0.07-0.1 (speed 106) | 0 -> 38-46 | TimeScale 0.45 |
| "2" | 11820076505 | 2 | 0.2-0.5 | 0 -> 44.7 | speed 27 |
| "2" 2x2 | 128308390985581 | 2 | 0.2-0.3 | 0 -> 34.2 | |
| Crescent15 | 85736187156500 | 3 | 0.3-0.8 | 0 -> 31.5 | 322, speed 14-123 |
| Wind28 x4 | 102162913631048, 107553774843106 | 3, 2, 2, 1 | 0.2-2 | to 17-37 | 15-200 |
| "2" slow | 10859315454 | 2 | 0.9-2.5 | 0 -> 43.5 | 15-87 |
| Impact283 x2 | 13911306541 | 1 + 1 | 0.65-1.8 | 0 -> 29.6 / 37.1 | one at Brightness 0 (dark twin) |
| windShock2 x2 | 16659993490, 10196107097 | 2 + 2 | 0.25-1.25 | 0 -> 36.3 | alpha never below 0.95: barely-there heat ripple |
| r12 | 17516414086 | 1 | 0.43-0.98 | 0 -> 19 | |

Fourteen ring/wind layers, 1-3 particles each, radii staggered from 16 to 46 studs and lifetimes from 0.07 to 2.5 s. Why so many: each texture is a different streak pattern; overlapped with random rotation and different spin they never show a recognisable repeating ring.

### Dirt and smoke (earth tones: 483a21, 514641, 463520, 826c54, 5f5653, 685f56, 8c8888)
| name | tex | n | life | speed / drag / accel | size | notes |
|---|---|---|---|---|---|---|
| fsmoke | 140624716594147 | 13 | 1.5-3 (TimeScale 0.8) | 38-101 / 7 / -19 | 0 -> 10.1 | spread 90, takes cast colour |
| Dust (volume) | 100489303589150 | 8 + 2 | 0.5-1.2 | 0-75 / 5 | 1.6 -> 4 and 0 -> 9.4 | ZOffset 5, FacingCameraWorldUp |
| Smoke2 4x4 | 15574235597 | 9 | 0.5-1 (TimeScale 0.5) | 3.7 | 0 -> 26 +-15.7 | flat, alpha 0.84: ground haze |
| Smoke x2 (radial) | 129420018700887 | 4 + 4 | 0.42-0.73 / 0.83-1.42 | 79-265 / 16.7 | 0 -> 6.8 / 10.6 | fast out, stops dead (high drag): the skirt |
| Smoke (fountain) | 8527116276 | 4 | 0.5-1 | 31-76 / 5 / -55 | 0 -> 14.2 | Squash to 0.4 |
| Smoke | 73380537414131 | 3 | 0.5-2.25 | 4-56 / 3 | 7.5 -> 18.6 | |
| ttsmoke | 78765314552810 | 3 | 0.87-1.87 | 32 / 5 / -15 | 0 -> 14.9 | |
| dirt columns | 10077113527 | 3 + 2 + 4 | 0.7-2.5 | 37-216 / 7 / -146..-312 | 4-9 -> 9-26, Squash to 2.2-2.5 | tall stretched columns that fall back |
| ksmoke | 121944251607016 | 4 | 0.5-1.9 | -11..56 / 5 | 0 -> 8.6 | LightEmission -0.35 |
| HT | 17756309547 | 2 | 0.7-0.9 | 44-72 | 0 -> 11.9, Squash -7 -> 0.75 | starts as a thin line and opens |

### Debris, sparks, residue
| name | tex | n | life | speed / accel | size | notes |
|---|---|---|---|---|---|---|
| Rocks | 105144298416020 | 14 | 0.2-2 | 41-96 / -128 | 1.0 -> 0 by 43 % | VelocityParallel |
| rock 2x2 | 74525657508213 | 5 | 0.5-1.87 | 28-219 / -108 | 0 -> 0.94 -> 0 | |
| debris1 4x4 | 16833457316 | 4 + 14 | 0.25-0.75 | 21-84 / -45..-60 | 3-5.5 | LightEmission -0.1, opaque to 76 % |
| zspec | 118350692098778 | 14 | 0.25-1.25 | 0-47 / -62 | 0 -> 12 | alpha 0.72-0.86 |
| spec2 (the only colour) | 16879797476 | 12 | 0.35-1.2 (TimeScale 0.65) | 45-118, drag 10 | 5.4 -> 1.0 by 17 % -> 0 | ff522f, Brightness 10, LE 1, spread 100 |
| blood / floor splats | 106073620483574, 134710062445961 | 9 + 3 | 0.25-1 | ~0 | 0 -> 4.6 / 16.6 | flat disc emission, dark brown |
| ground stains | 116670358763388, 11155929795 | 2 + 2 | 3 / 2.5 | ~0 | 13.6 -> 16 / 21.9 -> 25.7 | 262626, alpha 0.65-0.73 at 5-7 % then fade |
| Black | 91798955387944 | 2 | 0.4 | ~0 | 5.5 -> 22.4 | LockedToPart |
| extra | 135354189015913 | 3 | 0.5 | ~0 | 0 -> 34.7 | 383838, fully opaque: dark ground burst |

## 6. Beams/trails, sound, scripting
- No beams, trails or sounds in this module (the creature's own animation/sound presumably covers audio; see Gaps).
- The module batches two helper effects into one dispatcher call (an array of effect tables), then fires the shake separately only when in range.
- The rig carries `UseCastColor` on four smoke emitters, the hook for tinting to the ground the effect was cast on; this module does not do the tinting itself.
- Orientation comes entirely from the caller's CFrame. There is no raycast and no normal alignment: the caller must pass a ground-level, ground-aligned frame.
- Cleanup: one 5 s debris timer.

Fresh generic snippet: one-shot ground burst with ranged shake and batched helpers.
```lua
local Players = game:GetService("Players")

local SHAKE_RADIUS = 55

local function playBreach(effects, template: Model, at: CFrame)
	local rig = template:Clone()
	rig:PivotTo(at)
	rig.Parent = workspace.Debris

	effects.Fire({
		{ Type = "GroundRocks", Position = at.Position + Vector3.new(0, 0.5, 0), Size = Vector3.one * 2.5, Distance = 19 },
		{ Type = "PartBits", CFrame = at },
	})

	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and (root.Position - at.Position).Magnitude < SHAKE_RADIUS then
		effects.Fire({ Type = "ScreenshakeDT", Duration = 0.3, Intensity = 45 })
	end

	for _, emitter in rig:GetDescendants() do
		if emitter:IsA("ParticleEmitter") then
			emitter:Emit(emitter:GetAttribute("EmitCount") or 1)
		end
	end
	task.delay(5, rig.Destroy, rig)
end
```
Note the improvement over the original: the visual plays even when the local player has no character; only the shake needs one.

## 7. Why it works / what to steal
- **Monochrome mass, one accent.** ~200 earth-toned particles and 12 orange sparks. The eye reads "ground exploding", and the sparks give a single hot point of focus.
- **Lifetime ladder**: 0.02 -> 0.05 -> 0.1 -> 0.2-0.7 -> 1-3 s. The 0.02 s star at Brightness 10 is an impact frame built from a particle.
- **Dark twins**: several rings exist twice, once at Brightness 0, once bright, so the ring has a shadow edge.
- **Volume emitters on a 34 x 32 stud box** give footprint without multiple emit points.
- **High-drag radial smoke** (speed 80-265, drag 16.7) travels ~5-15 studs in 0.1 s then stops: a crisp skirt that marks the blast radius.

Flaws
- The whole effect is skipped when the local player has no character (dead or respawning spectators see nothing).
- No EmitDelay at all, so there is no secondary ripple; compare the ground slam in the same project which staggers 0.075-0.18 s.
- No sound, no distance culling on the particles.
- Emitters named "2", "5", "10": impossible to maintain.
- 14 wind/ring layers is heavy overdraw at 30-46 studs; half would read the same.

## Rules
1. Build big ground bursts from neutral earth colours and add one saturated accent layer of ~5 % of the particles.
2. Include one 0.02-0.05 s oversized flat sprite as an impact frame.
3. Slab ring radius = 40-60 % of the largest ring sprite; pass the ring a point 0.5 studs above ground.
4. Use high drag (15+) with high speed for blast skirts; use gravity -100 to -300 with Squash 2+ for dirt columns.
5. Gate shake by distance (about 2x the visual radius), never the visuals by local character state.
6. Put area dust on a box part sized to the footprint.
7. Stain the ground with 2.5-3 s flat decals so the hit location persists after the smoke.
8. One debris timer of max lifetime + 2 s (here 5 s).

## Anti-patterns seen
- Visuals gated on the local character existing.
- Numeric emitter names.
- Many near-identical ring layers stacked instead of fewer with tuned counts.
- Unused services and requires in the header.

## Gaps
- No sound in the module; the audio source for the breach was not found here.
- The consumer of `UseCastColor` is outside this module.
- Whether the caller fires this at emerge, dive or both is not visible from the module.
