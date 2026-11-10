# SlicingDropkick_FX

65 script lines, 69 instances: 54 emitters in two rigs, no meshes, lights or sounds. Worth studying for one
technique: **freezing a particle burst in mid-air as hit-stop**.

## 1. What the player sees
The kick connects and its impact burst hangs motionless on the target for half a second, as if time stopped on
contact, then resumes; a moment later a ring of dust and pebbles kicks off the ground where the kicker pushes off.
**Category:** hit-react (impact freeze) + ground kick-off.

Params: `{ string = "Kick", model = <the rig being kicked from>, speedMulti = number? }`.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Kick rig placed at the model's primary part `* (0, -1, -0.15)` and welded to it | 23 emitters, each `Emit(EmitCount)` immediately; destroyed at 5 s |
| 0.05 | Every emitter in the kick rig: `TimeScale = 0` | particles are 3 frames old and stop there |
| 0.5 | `TimeScale` tweened 0 -> 1 over 0.2 s | resumes with an ease, not a snap |
| 0.7 | Particles at full speed again, play out their remaining 0.05-0.6 s | |
| 0.733 / speedMulti | Jump rig placed at primary part `* (0, -0.3, 0)`, emitted | 31 emitters, no delays; destroyed 3 s later |
| ~2.2 | Last pebble gone | |

Hit-stop length 0.45 s hard + 0.2 s ramp. 0.733 s = 44 frames at 60 fps.

## 3. Camera, screen, lighting
None in this module. The freeze does the work a shake would normally do: it is a hit-stop expressed in the VFX
rather than in the camera or animation.

## 4. Mesh VFX
None.

## 5. Particle stack

### Kick rig (frozen burst). All lifetimes are deliberately short: they are stretched ~10x by the freeze.

| Role | Textures | Count | Life | Size | Rotation | Notes |
|---|---|---|---|---|---|---|
| Colour core | 17247242166 (4x4) | 1 | 0.15 | 0 -> 10.7 | 50 | LightEmission -2, Brightness 15 |
| Impact frames "Fast" | 83415822432501, 94060812627859, 87672629227152, 130587676771801, 70892316062240, 111676747660098, 131637240475311 | 1-2 each | 0.04-0.4 | 0 -> 5.1 (one 9.2) | +-117 to +-1068 deg/s | 7 different single textures, Brightness 0-4, ZOffset 0 to -1 |
| Swipe | 16028033353 (4x4) | 2 | 0.17-0.29 | 0 -> 4.6 | | grey gradient, LightEmission -1, Brightness 25, `LockedToPart` |
| Pow | 14939399803 | 1 | 0.11-0.44 | 0 -> 7.4 | | dark grey with Brightness 125 and LightEmission -1, baked TimeScale 0.6 |
| Flare | 17613731084 | 2 | 0.083 | 0 -> 8.7 -> 0 | 159 | ZOffset 3 |
| Wind rings | 15837106885 | 2 | 0.05-0.15 | 0 -> 6.5 | 1585-6339 | spread 720 = random orientation |
| Black crescents | 12900945158 (4x4) | 2 | 0.066 | 0 -> 9 | +-274 | colour black, ZOffset 1.6, in front |
| Soft wind | 11820076505 | 2 + 0.15 s stream | 0.4-0.6 | 0 -> 10.8 | | Brightness 0.1 |
| Speed lines | 129847091378482, 127555531114195 (+5 more) | 1-2 each | 0.105 | 5.3-5.9 -> 0 | | speed 82-164, drag 10.7, Squash 0.5 -> 2.5-5 |

At 0.05 s into lifetimes of 0.05-0.4 s, most particles are 12-100% through their life when frozen. Sizes are at
30-100% of peak, the 0.04-0.066 s layers are already at their last frame. The frozen picture is therefore a
*composed impact frame*: big shapes fully open, small fast shapes caught mid-growth. The part is tilted -25 degrees
and the impact attachment rotated 90 degrees so the burst sits on the kicking foot, 4.3 studs ahead and 1 stud up
from the model root.

### Jump rig (ground kick-off, 2.5 studs below the root)

| Role | Textures | Count | Life | Motion | Size |
|---|---|---|---|---|---|
| Pebbles | 104366780293196 (2x2) x2 emitters | 25 + 25 | 0.08-0.5 | speed 5-84, gravity -38 to -214, 55-85 degree cone or 360 disc | 0 -> 0.07-0.27 -> 0 |
| Rocks | same sheet x2 | 9 + 5 | 0.25-1.5 | speed 0-68, gravity -37 to -73 | 0 -> 0.19-0.38 -> 0 |
| Ground rings | 12385813444 x2, 134323380005873 x2, 119469865097672 | 1 each | 0.14-1.15 | static or drag 9-15 | 1 -> 6.6-21 |
| Crescents | 18914193507, 17717027574 | 1 each | 0.1-0.66 | RotSpeed 60-1477 | 0.7 -> 10 |
| Wind | 15811890822, 133793860760571 | 2-3 | 0.16-0.53 | RotSpeed -190 to -533 | 0 -> 7.6-9.4 |
| Dust puffs | 132035136984347, 115170437214409 | 1 each | 0.33-1.46 | speed 0-89, gravity -4 to -28, hemisphere | 1.2-1.5 -> 3.8-4.9 |

Gravity of -214 on the fast pebbles (5x workspace gravity relative to their speed) makes them arc and land in
under 0.3 s: debris that snaps back down reads as small and heavy. The slower "rock" emitter with 1/3 the gravity
and 3x the life is the part of the debris the eye can follow.

## 6. Beams, sound, scripting
No beams, trails or sounds.

- **Weld, then freeze.** The kick rig is welded to the model's primary part, so while particles are frozen in
  world space (they are not `LockedToPart`, apart from two layers) the emitters keep following the target.
- **Freeze after a 3-frame head start.** Emit at 0; set `TimeScale = 0` at 0.05 s. Freezing at 0 would freeze
  zero-size particles.
- **Eased release.** `TimeScale` is a tweenable property; 0 -> 1 over 0.2 s gives a slow-motion ramp out.
- **Animation-speed aware.** Only the second beat is divided by the speed multiplier; the freeze timings are
  absolute. A hit-stop should not shrink when the animation is sped up.
- The module manually loops emitters and calls `Emit` (ignoring `EmitDelay`) for the kick rig, but uses the shared
  helper for the jump rig.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Emit a burst, freeze it as an impact frame, then let it resume.
local function frozenBurst(rig: Instance, headStart: number, hold: number, release: number)
	local emitters: { ParticleEmitter } = {}
	for _, item in rig:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			table.insert(emitters, item)
			item:Emit(item:GetAttribute("EmitCount") or 1)
		end
	end
	task.delay(headStart, function()
		for _, emitter in emitters do
			emitter.TimeScale = 0
		end
	end)
	task.delay(headStart + hold, function()
		for _, emitter in emitters do
			TweenService:Create(emitter, TweenInfo.new(release), { TimeScale = 1 }):Play()
		end
	end)
end

-- Values used by the source: frozenBurst(rig, 0.05, 0.45, 0.2)
```

## 7. Why it works, flaws, rules
Works: a freeze makes one frame of a burst into a held illustration. Because lifetimes are 0.04-0.4 s, the same
rig without the freeze would be a barely visible 0.2 s pop; with it, the best frame is displayed for half a
second, at no extra authoring cost. Compare ColmilloEffect, which uses `TimeScale` 0.02-0.025 for a 1.4 s hold: a
near-zero value keeps a slight creep (better for long holds), exact 0 is a still frame (better for hit-stop).

Flaws: only the string "Kick" is handled; any other value silently does nothing. The module does not check that
the model still exists at 0.5 s or 0.733 s. No distance culling.

Rules:
1. Hit-stop in VFX: emit, wait 0.05 s, `TimeScale = 0`, hold 0.4-0.5 s, tween back to 1 over 0.2 s.
2. Author frozen bursts with lifetimes of 0.05-0.4 s and mixed lifetimes, so the freeze catches layers at different
   stages.
3. Weld the rig to the target so the frozen frame travels with it.
4. Keep hit-stop durations absolute; scale only the animation-synced beats by the speed multiplier.
5. Ground debris: two emitters per size class, one fast with very high gravity (life < 0.5 s), one slow with ~1/3
   the gravity and 3x the life.
