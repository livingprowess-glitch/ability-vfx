# EvoSpearCrit

61 script lines, 104 instances: 81 emitters, 1 PointLight, 2 sounds, no meshes. A newer-style module: three
particle rigs, each fired by one helper call, gated on the move still being active.

## 1. What the player sees
The spear tip glints, the wielder whirls the spear in a grey cyclone of flat spinning arcs around the body, and
0.77 s later a blue-lit thrust burst lands about 9 studs ahead. **Category:** slash (spin) into thrust; weapon
critical, two hits.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Glint rig parented to the weapon's blade part | 6 emitters, 11 particles; destroyed at 2 s |
| 0.096 | Guard: move still active, else stop | |
| 0.096 | Spin rig pivoted to root CFrame | 30 emitters; 3 with delays 0.027 / 0.079 / 0.1 s; destroyed at 3.1 |
| 0.096 | Sound: cyclone 6006851551 at pitch 1.15, at the root position | |
| 0.096 | Shake | Intensity 35, 0.25 s, range 35 |
| 0.863 | Guard again | |
| 0.863 | Thrust rig pivoted to root CFrame (its content sits ~8.7 studs ahead) | 45 emitters, all delay 0; destroyed at 3.9 |
| 0.863 | Sound: impact 8591143313 at pitch 2.0, volume 0.385 | |
| 0.863 | Shake | Intensity 50, 0.35 s, range 45 |

Total ~1.6 s of visible effect (longest particle 3.1 s is a faint dust sprite). 0.096 s is 6 frames and 0.767 s is
46 frames at 60 fps: animation keyframe offsets.

## 3. Camera, screen, lighting
- Hit 1: shake 35 / 0.25 s / 35 studs. Hit 2: 50 / 0.35 s / 45 studs. Intensity, duration and audible range all step
  up by ~1.4x for the finisher, so the second hit is felt as bigger even by a bystander.
- PointLight on the thrust rig: blue #0055ff, Range 16, Brightness 4, enabled in the template and **not tweened**:
  it stays on at full strength until the rig is destroyed 3 s later. This is a flaw; the sibling modules fade their
  lights over 0.275-0.5 s.

## 4. Mesh VFX
None. All arcs are flat sprites with `VelocityPerpendicular` orientation.

## 5. Particle stack

### Glint (on the blade, t = 0)
| Role | Texture | Count | Life | Size | Notes |
|---|---|---|---|---|---|
| Streak | 7216979807 | 6 | 0.12-0.22 | 11.6 -> 0 | speed 3-21, drag 14, Squash 2.9 -> -2.9 (long line that collapses), FacingCameraWorldUp, Brightness 10 |
| Star | 16120333139 | 1 | 0.29 | 0 -> 2.1 -> 0 | RotSpeed -251, Squash to -6.7, Brightness 15 |
| Soft glows | 12715142246, 13376730002, 125456585056421 | 1 each | 0.23-0.75 | 2.3-4 | ZOffset up to 6 so the glint is never hidden by the weapon |

All `LockedToPart`: the glint rides the blade through the wind-up. Why: a 0.1 s tell before the spin, readable
because it is the only bright thing on screen for those 6 frames.

### Spin (t = 0.096): 30 emitters, nearly all 1-2 particles
| Role | Textures | Life | Size | Rotation | Look |
|---|---|---|---|---|---|
| Hard arc frames | 106601009593513 (4x4), 97793708029625 (4x4), 73169172315561, 94470262052028, 77207280746839, 16734954586 (4x4), 17202494311 (4x4), 12697203738 (4x4) | 0.035-0.105 | 5-8 -> 11-17 | RotSpeed 650 to 2400 deg/s, some -110 to -250 | white or grey, LightEmission -1 to 0.5, Brightness 2.5-15, `LockedToPart` |
| Soft arcs | 18527700887, 16216750064, 13780268621, 110685543677898 | 0.05-0.3 | 0 -> 15-23 | -740 to -1485 | additive, peak opacity 7-60% |
| Blue accent | 82704478244812 | 0.15-0.2, 6 particles | 0 -> 10.3 | 555-1255 | #1870fe, LightEmission -1, Brightness 66 |
| Dark under-arc | 100503997432266 | 0.57-0.79 | 0.8 -> 10.4 | -89 to -296 | #1e1e1e, Brightness 0 |
| Shock rings | 123667589944968, 134323380005873, 103517272574292 (4x4) | 0.2-1.75 | 0 -> 17-26 | none | grey, the long one at 5% opacity is residue |
| Wind | 123377072448937, 108159585520170 | 0.27-1.07 | 0 -> 16-24 | 60-630 | grey, 29% opacity |
| Ground wind | 13539863591, 78592280941627, 10529371971, 13280227271 | 0.2-1.0 | 0 -> 8-9 | 200-750 | Brightness 0.1-0.3, on a ground attachment 2.8 studs down |
| Chips | 15740276373 (2x2) | 0.4-0.6, 10 particles | 0 -> 0.29 -> 0 | | speed 60, gravity -58 |
| Stretch rays | 90005435621636 | 0.04-0.1 | 0 -> 9.9 -> 0 | | acceleration (0, 568, 1170): flung up and forward in under 0.1 s |

Why this works: the spin is not one sprite rotating. It is ~15 one-particle emitters, each a different arc texture,
each alive for 2-6 frames, each spinning at a different rate and several in the opposite direction. Lifetimes of
35-105 ms mean each arc is seen for a fraction of a turn, so the eye assembles a full revolution from fragments, like
motion blur drawn by hand. One blue arc at Brightness 66 among a dozen grey ones is the only colour: it marks the
blade edge. The dark arc lasts 5-10x longer than the bright ones and is the afterimage.

### Thrust (t = 0.863): 45 emitters at a point 8.7 studs ahead, 0.4 studs above the root
Sampled half of the 45 (every role):

| Role | Textures | Count | Life | Size | Colour / light | Notes |
|---|---|---|---|---|---|---|
| Black-in frame | 11198241185 | 2 | 0.07 | 26.4 -> 0 | black, 80% transparent | A dark 26-stud disc collapsing in 4 frames: the "impact frame" darkening before the colour arrives. |
| Shock-outs | 10385895727, 11707580805, 9790540820 | 3-7 each | 0.08-0.2 | 0 -> 9-12 | #0055ff, LightEmission 1, Brightness 5 | 360 spread with VelocityPerpendicular = rings at random 3D angles, a spherical pop. |
| Ring flipbooks | 14361614741 (4x4), 12431399262 (4x4) | 4-5 | 0.15-0.3 | 0 -> 12-22.5 | blue | RotSpeed 550 on the smaller |
| Grey mass rings | 8048608283, 10149702982, 11037291253 | 1-4 | 0.1-1.0 | 0 -> 25-28 | #3b3b3b-#565656 additive, Brightness 1-35 | Dark-grey additive = subtle; sets the outer size (28 studs). |
| Core flash | 13977586999 | 1 | 0.1 | 0 -> 9.1 -> 0 | Squash 1.5 -> -1.3 | Flips from tall to wide in 6 frames. |
| Spikes | 131210156876215 (4x4) | 7 | 0.016-0.032 | 0 -> 3.6 | cyan #45fed9, LE -2, Brightness 35 | Speed 410-517 with drag 95 and baked TimeScale 0.3: 1-2 frame needles. |
| Orb sparks | 8030760338, 87961455027511 (8x8) | 10 + 4 | 0.06-0.13 and 1.3-2.5 | 0 -> 0.5-1.9 -> 0 | blue, Brightness 10-22 | Short burst plus slow rising motes (accel +39 up) as residue. |
| Lightning | 111003044704406 (2x2), 129498941530590 (4x4) | 3 + 1 | 0.09-0.15 | 1.4-3.5 | #3471ff | `LockedToPart`, VelocityParallel |
| Slash frames | 75023279402257 (2x2), 107556227014203 | 2 + 2 | 0.1 | 5.5-8.4 | blue, FacingCameraWorldUp | baked TimeScale 0.65 |
| Dust | 8527116276, 72898490899294 | 10 + 3 | 0.5-3.0 | 1.6 -> 11 | grey, peak 33% | speed 14-71, 0-180 spread: hemisphere |

The forward attachment is tilted -5.5 degrees so the debris cone angles slightly into the ground. Unlike the grey
spin, the thrust is fully blue: colour is saved for the hit that matters.

## 6. Beams, sound, scripting
- No beams or trails.
- Sound: both sounds are pitched in the template (1.15 and 2.0). Pitching a heavy impact sample to 2.0 at volume
  0.385 turns it into a short sharp crack that does not mask the ability sounds layered by other modules.
- **State-gated chain:** `wait -> check status -> fire` twice. If the move is cancelled between the hits, the second
  rig never spawns. The check uses a generic "move active" status rather than a per-ability one, so this module needs
  no ability-specific knowledge.
- **Placement by pivot:** each rig is a Model whose PrimaryPart is a 0.1-stud "Root" at the character position; all
  content is authored at its real offset from that root. One `PivotTo(root.CFrame)` places the whole hit, 8.7 studs
  ahead, with no numbers in code.
- The glint is parented to the weapon part itself, so it follows the animation for free.

```lua
--!strict
type Beat = { delay: number, play: () -> () }

-- Run timed beats while a predicate holds; stop silently when it fails.
local function runWhile(isActive: () -> boolean, beats: { Beat })
	for _, beat in beats do
		task.wait(beat.delay)
		if not isActive() then
			return
		end
		beat.play()
	end
end
```

## 7. Why it works, flaws, rules
Works: three beats with rising weight (tell 11 particles -> spin 60 -> thrust 100+; shake none -> 35 -> 50), each
one helper call. All authored data, 61 lines of code.

Flaws: the blue PointLight is never faded or disabled (3 s of light after a 0.3 s burst). The rigs are placed at
the root CFrame at fire time and do not follow a moving character during the 0.77 s between hits; the second rig
re-reads the root, so it lands correctly, but the spin stays behind if the character is displaced.

Rules:
1. Build a spin from 10-15 single-particle emitters with different arc textures, lifetimes 0.035-0.1 s, RotSpeed
   650-2400 deg/s, a few counter-rotating, plus one long-lived dark arc as afterimage.
2. One saturated accent arc (Brightness 50+, negative LightEmission) among neutral ones.
3. Escalate shake by ~1.4x in intensity, duration and range from hit 1 to the finisher.
4. Author rigs around a tiny root part so code only ever pivots the root.
5. Put weapon tells on the weapon part with `LockedToPart`.
6. Always tween lights to zero over 0.3-0.5 s.
