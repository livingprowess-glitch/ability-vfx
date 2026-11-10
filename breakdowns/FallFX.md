# FallFX

82 script lines, 134 instances: 3 live templates (79 emitters), a legacy `old` folder (27 emitters, unused), 1
sound with an equalizer. The landing effect for fall damage, in **three tiers chosen by fall distance**. The
reference for scaling one impact across intensities: the tiers are the same rig at x0.67, x1 and x1.7.

## 1. What the player sees
A character lands from a height: a small dust ring and pebbles for short drops; a 15-stud grey shockwave with smoke,
rocks and a short shake from 50+ studs; from 90+ studs a 25-38 stud blast with a crack decal, three rings of rock
chunks, a heavier shake, a 0.25 s blur and a bass-heavy thud.
**Category:** environment / hit-react (landing impact).

Params: `{ Character, Position, FallDistance, LargeEffect (unused), ClientEffects }`.

## 2. Timeline
All on one frame; only fades follow.

| t (s) | Fires | Values |
|---|---|---|
| 0 | distance gate | camera within 400 studs of `Position`, else nothing |
| 0 | Shared `LandingSound` snd 268933900 (vol 0.756) at `Position` | every tier |
| 0 | tier select | < 50 small, 50-89 medium, >= 90 large |
| 0 | Shared `LargeFall` snd 9118617342 (vol 0.4) | medium and large |
| 0 | `LargeDistanceFall` snd 4418405082 + EQ (low +10 dB, mid +5, high -10), RollOffMode InverseTapered | large only |
| 0 | `ScreenShakeDT` (not distance-gated by the shake itself) | medium 0.2 s / 40, large 0.3 s / 80, only if the camera is within 60 studs |
| 0 | `BlurEffect` Size 12 -> 0 in 0.25 s | large, camera within 60 studs |
| 0 | ray 20 studs down from `Position` (ignores water, characters, debris) | if no hit: no particles (template destroyed at 5) |
| 0 | template placed at hit point + 0.1 up, `EmitParticles` | 19 / 25 / 35 emitters |
| 0 | `GroundRocks` x3 (large only) | Size 1 / 2 / 3, Distance 6.5 / 13 / 19.5 (rings at ~4 / 8 / 12 studs) |
| 5 | template destroyed | crack decal lives 5 s |

## 3. Camera, screen and lighting
| Tier | Shake (dur / intensity) | Blur | Why |
|---|---|---|---|
| small | none | none | ordinary landings should not move the camera |
| medium | 0.2 / 40 | none | |
| large | 0.3 / 80 | 12 -> 0 in 0.25 s | doubling intensity and adding a blur marks the damage threshold (inferred) |

The 60-stud camera gate is measured from the camera, not the character, so a spectator near the landing also
feels it. The blur instance is parented to Lighting and destroyed at 3 s (the tween finishes at 0.25 s).

## 4. Mesh VFX
None. Rocks come from the shared `GroundRocks` effect (2 chunks at each of 8 angles per ring, coloured from the
ground surface, 5 s life). Large falls get three concentric rings: 16 chunk positions per ring, chunk size 1, 2, 3
from inside out, so the crater gets coarser toward its edge.

## 5. Particle stack
Medium tier listed; the other tiers scale it. Ratios (small : medium : large): sizes 0.67 : 1 : 1.67 (shockwave
10.2 / 15.2 / 25.4, wind 15.4 / 23 / 38.4), speeds the same ratio, counts mostly unchanged (rocks 3 / 6 / 15).

| Role | Textures | Count | Life | Size (medium) | Motion | Why |
|---|---|---|---|---|---|---|
| Flat flash rings | 14829059799, 8528430235 | 3 + 5 | 0.07-0.2 | 0 -> 19; 3.5 -> 15.4 | static, spin 50-900 deg/s, Brightness 5-15, ZOffset 3-5 | the 4-12 frame impact flash, flat on the ground |
| Shockwaves | 134323380005873 (x2 emitters), 123667589944968 | 1-2 | 0.15-0.7 | 10.4-15.6 | flat, speed 0.1-2.7, drag 5 | |
| Circling rings | 18434854423, 8047533775 | 2 + 3 | 0.33-0.65 | 12.2; 9.4 constant | LockedToPart, spin 50-150 / 1,000 deg/s | constant-size spinning discs (not growing): a swirl |
| Wind | 10859315454 | 5 | 0.2-1 | 0.15 -> 23 | rises +0.45, spin 20-200 | |
| Ground lines | 12867450128 | 4 | 0.02-0.25 | 0 -> 11.5 -> 0.3 | velocity-parallel, Squash 0.5 -> -4.4 | short radial spikes |
| Side smoke | 116535655897049, 126720863891108, 73380537414131, 97613847488497 | 1-6 | 0.2-2.25 | 4.5-12.7 | speed 2-61, drag 3-6, gravity up to -20 | brown-grey #8c8584, LE 0.3 |
| Low smoke (`sm`) | 104565188420017, 97086074255338 | 2 each x5 | 0.4-4 | 3-9.6 | speed 11-46, gravity -11 to -99 | FacingCameraWorldUp so the puffs stay upright when viewed from above |
| Dust puffs | 72939281433366 | 5 | 1-2.3 | 1.3 -> 4.35 | speed 18-54, spread 999 | |
| Rocks | 137408050749149 | 6 | 0.43-1.32 | peak 0.6 | speed 42-53, gravity -18 | |
| Crescents | 17388366135 | 3 + 3 | 0.3-0.8 | 7.2; 9.9 | | |
| Crack | 10977381003 | 1 | **5** | 5 (medium), 13.5 (large) | flat, transparency 1 -> 0.76 -> 1 | the 5 s mark on the ground; the small tier has none |

Large-tier extras (on top of the scaled set): `ksmoke` 78765314552810 x10 (7.5-17.5 studs, life up to 4 s),
`goatsmoke` 140624716594147 x13 (speed 35-94, 1.5-3 s), `mspec` 134710062445961 (black specks, LE 0) and 15 rocks
instead of 6, with speed -24 to 110 and spread +-360, so chunks scatter in every direction.

### Legacy (`old` folder, unused by the script)
`FallFX` and `FallFX_LargeDistance` old templates: dust 6741906057 x25 pushed sideways by acceleration (0, 0, -10),
bits 15740276373, constant-size LockedToPart rings 7216847656 / 1084996536 / 8047533775 spinning at exactly +-1,000
deg/s, 0.065 s init shockwave 18494961148 at 22.5 studs, wind 10859315454 / 14329791140. Compared with the live
set: no flat flash rings, no tiered smoke, rings mostly at 0.82-0.97 transparency (barely visible), dust drifts one
way because of the hard-coded Z acceleration, and all rings spin at the same 1,000 deg/s, which reads mechanical.

## 6. Sound and scripting
- Up to three layered sounds: a generic landing (always), a heavy fall (>= 50) and a bass-boosted crash (>= 90) with
  an EqualizerSoundEffect (+10 low, +5 mid, -10 high). Layering by threshold is cheaper than separate samples per tier
  and keeps the light landing inside the heavy one (inferred).
- Ground found by a 20-stud downward ray, effect placed 0.1 above the hit, so flat sprites do not z-fight the floor.
- The template is cloned before the raycast and only parented on a hit; a miss still costs a clone.
- The camera distance check runs once (400 studs); the shake and blur have their own 60-stud gate.

```lua
--!strict
type Tier = { minDistance: number, template: Instance, shake: { duration: number, intensity: number }?, blur: number?, rockRings: number }

-- Pick the highest tier whose threshold the fall reaches.
local function pickTier(tiers: { Tier }, fallDistance: number): Tier
	local chosen = tiers[1]
	for _, tier in tiers do
		if fallDistance >= tier.minDistance and tier.minDistance >= chosen.minDistance then
			chosen = tier
		end
	end
	return chosen
end

-- local tiers = {
-- 	{ minDistance = 0,  template = small,  rockRings = 0 },
-- 	{ minDistance = 50, template = medium, shake = { duration = 0.2, intensity = 40 }, rockRings = 0 },
-- 	{ minDistance = 90, template = large,  shake = { duration = 0.3, intensity = 80 }, blur = 12, rockRings = 3 },
-- }
```

## 7. Why it works, flaws, rules
Works:
- **Same rig, three scales** (x0.67 / x1 / x1.7 with speeds scaled alike): the tiers look related, and authoring one
  rig gives all three.
- **Add channels, not just size**, as the stakes rise: sound layers 1 / 2 / 3, shake none / 40 / 80, blur only on
  the top tier, rocks only on the top tier.
- Flat flash rings at ZOffset 3-5 on the ground give the impact frame without a vertical flash in the player's face.

Flaws:
- `LargeEffect` is passed and ignored.
- The clone happens before the ground check; on a miss the template is created for nothing.
- The legacy folder ships with the module but is never used: 27 emitters of dead weight.

Rules:
1. Tier landing effects at about 50 and 90 studs of fall distance.
2. Scale one rig x0.67 / x1 / x1.7 (size and speed together); add the crack decal from the middle tier up (5 s, 5 -> 13.5
   studs) and rock rings only on the top tier (3 rings, chunk size 1-3).
3. Shake 0.2 s / 40 for medium, 0.3 s / 80 + blur 12 -> 0 in 0.25 s for large, within 60 studs of the camera.
4. Layer the sound: base landing always, heavy layer from medium, EQ-boosted bass layer on large.
5. Raycast 20 studs down and place the rig 0.1 above the hit.

## Gaps
- `GroundRocks` and `ScreenShakeDT` internals were taken from shared documentation in this study, not re-read here.
