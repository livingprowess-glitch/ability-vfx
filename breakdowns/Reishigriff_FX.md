# Reishigriff_FX

151 script lines, 171 instances: 144 emitters, 4 trails, 2 Highlights, no meshes, beams, lights or sounds.
A **string-switched helper module** with three small effects for one move: a charge-up with converging energy
streaks (`Startup`), a ground pop (`StartExplosion`) and a black afterimage for a teleport step
(`AfterimageHighlight`). Worth studying for its **bezier "gather" trails** and the **highlight pulse** recipe that
is shared with PenguinFX.

## 1. What the player sees
- `Startup`: seven short blue streaks fly in on curved paths from up to 15 studs around a point and converge on the
  caster's hand in 0.35 s while the body flashes blue (Highlight) and a small blue-white burst plays at the right
  hand; optionally a blue screen flash 0.8 s later.
- `StartExplosion`: a blue ring-and-wave pop on the ground with dust, rocks and a grey shockwave.
- `AfterimageHighlight`: the body flashes near-black for 0.7 s, then a 17-stud strip of black speed lines and
  black wind rings appears for 0.15 s.
**Category:** aura / charge-up + dash afterimage (supporting effects).

Params: `{ string, model, speedMulti?, part?, delayedFlash?, customOffset?, noArmEmit?, ClientEffects }`.

## 2. Timeline

### `Startup` (S = speedMulti, default 1)
| t (s) | Fires | Values |
|---|---|---|
| 0 | 7 gather streaks start (spawned) | one every 0.015 s (all 7 launched within 0.09 s); each flies 0.35 s; each destroyed 0.5 s after spawn |
| 0.017/S | `ArmEmit` attachment on `Right Arm` (0.6 studs down = the hand) | 27 emitters, burst + `@EmitDuration` 0.01 s; destroyed at 5 |
| 0.017/S | `Highlight` on the model | Fill/Outline transparency 1 -> 0.25 in 0.2 s, hold, -> 1 in 0.35 s from t = 0.35; destroyed at 0.9 |
| 0.8/S (if `delayedFlash`) | ScreenFlash colour (0, 98, 255) to transparency 0.6, in 0.1 / hold 0.05 / out 0.125; `ContrastFlash` | only if the camera is within **40 studs** of the model |

### `StartExplosion`
| t | Fires | Values |
|---|---|---|
| 0 | `StartExplosionModel` at the model's primary part, destroyed at 4 | 99 emitters; 18 of them `@EmitDelay` 0.2 |
| 0.2 | delayed layer | blue waves, stars, spheres, rings (see 5b) |
| ~2.9 | last rock / smoke gone | |

### `AfterimageHighlight`
| t | Fires | Values |
|---|---|---|
| 0 | `TPHighlight` (near-black) | in 0.2 s, out from 0.35 s over 0.35 s, destroyed at 0.9 |
| 0.1/S | `Afterimage_Line` at the primary part, destroyed at 4 | 18 emitters set `Enabled` for 0.15 s at rates 11-555/s |

## 3. Camera, screen and lighting
- **Highlight pulse** (both variants): 0.2 s fade in, 0.15 s hold, 0.35 s fade out = 0.7 s, destroyed at 0.9 s.
  DepthMode Occluded, so it does not show through walls. `Highlight`: fill (83, 152, 255) and outline (189, 219, 255),
  both at 0.25 transparency: a blue body glow with a paler rim. `TPHighlight`: fill and outline (5, 5, 5) at 0.05:
  a solid black silhouette.
- **Flash** (optional): 0.275 s blue screen tint reaching transparency 0.6 (40% opacity), plus contrast flash,
  gated to 40 studs (much tighter than the 100 studs of hit flashes: a charge-up should not flash bystanders).
- No shake, light or FOV.

## 4. Mesh VFX
None.

## 5. Particle stack
144 emitters, all sampled.

### 5a. `ArmEmit` (hand burst, 27 emitters)
All LockedToPart, all grey (#808080-#979797, recoloured by the server colour helper if used), all 0.06-0.52 s.

| Role | Textures | Count | Life | Size | Light | Why |
|---|---|---|---|---|---|---|
| Rings | 131811029570995, 126982940951474, 118472799477300 (4x4), 12099390065 (4x4) | 1-2 | 0.22-0.52 | 0 -> 1.75-4.15 | LE 0.5-1, Brightness 0-25, spread 1000 | random-angle rings around the fist |
| Circles / shocks | 7185003058, 86530048445971, 107620808130817, 84853368882512, 102252812451827, 16877839414 (4x4) | 1-3 | 0.07-0.47 | 1.85-3.1 | Brightness 10-25, ZOffset 2-6 | ZOffset up to 6 pulls them in front of the arm |
| Flares | 105427977618886 (4x4), 1075864321, 112336978601260, 75291700184033, 11037528577 | 1 | 0.09-0.44 | 2.6-5.8 | Brightness 1-15 | |
| Spinning shards | 125086710725926, 130395220843022, 96753220091910, 86281698946849 | 1 | 0.06-0.18 | 4.3 -> 0.9; 0 -> 2-2.8 -> 0 | RotSpeed 131-460 | |
| Wind / sparks | 10859315454, 11037291253, 10149702982, 8512404223 | 2-5 | 0.09-0.33 | 2.5-3.8 | the "4" layer is black at LE 0.7 | one dark layer for contrast |

Hand-sized: nothing above 5.8 studs. The same 27-emitter recipe appears scaled 3-4x and tinted blue in the
explosion's `Attachment` (5b): one authored burst reused at two scales.

### 5b. `StartExplosionModel` (ground pop, 99 emitters)
| Role | Textures | Count / delay | Life | Size | Colour | Why |
|---|---|---|---|---|---|---|
| Hand-burst recipe x3.5 | same 27 textures as 5a | 1-5, delays 0 and 0.2 | 0.08-0.7 | 7-21 | blue #1f75ff-#67a1ff | big blue version of the charge |
| Blue waves | 112183634792924, 82247956323653, 122793042083463, 77024587778878, 127837059486249, 101697937379717 | 1-2 at **0.2 s** | 0.75-1.0 | 0 -> 13-18.7 | #5592ff, transparency 0.94 -> 0 -> 1 | the delayed bloom: rings that fade in then out over a second |
| Stars / spheres | 92851540916904, 111207574960794, 103511118726660 (4x4), 90373061389328 (4x4), 74218971195811 | 1-2 at 0.2 s | 0.2-0.3 | 7-39.6 | blue, Brightness 1-24 | a 40-stud star for 12 frames |
| Rays | 86854159760904 | 6 | 0.24-0.6 | 0 -> 18.9 | #3068d9 | |
| Floor shocks (`og`) | 134323380005873, 8904012224, 123667589944968, 114681073274543 | 1-3 | 0.1-1.0 | 8.5-19.7 | grey, two at LE -2 Brightness 0 | dark-and-light ring pairs |
| Wind-up / dash smoke | 102121110258491, 73014404969018, 17627858096 (4x4), 16880037488 (4x4), 121282538198418, 118726955290846, 12713735498, 17409991165, 11820076505, 10149702982, 140717343980870, 74406026456360, 126415992922420, 16892233716, 130169879143278, 109440284900004 (4x4), 123202167367389 | 1-4 | 0.1-1.5 | 4.3-16 | pale blue-white #e5edf5, dark blue #223d58 | |
| Slash marks | 106601009593513 (4x4), 17085222506 (4x4), 18465146997 | 1 | 0.07-0.4 | 9-13.8 | blue, LE -10 on one | |
| Ground kick-off preset | 104366780293196 (2x2), 18914193507, 17717027574, 12385813444, 119469865097672, 17721874069, 17448698692, 124752080511673, 139878739860882, 84908087206219, 101885835391776 | 1-25 | 0.03-2.65 | 0.4-26 | grey / white | same preset as BreakerFist and MaskedWarriorBlast |

The 0.2 s `@EmitDelay` split is the one sequencing device: the grey ground pop and the hand-burst recipe go off at
0, then the blue wave and star bloom 12 frames later. Pop first, colour second (inferred: colour reads as the
energy released by the pop).

### 5c. `Afterimage_Line` (17-stud strip, side to side through the root)
Streamed for 0.15 s rather than burst. At rates of 11-555/s that is 2-83 particles per emitter.

| Role | Textures | Rate | Life | Size | Notes |
|---|---|---|---|---|---|
| Black rings | 8254709346, 12356382511 | 50, 75 | 0.2-0.3 | 0 -> 11.1 | spin +-1,500-2,300 deg/s, transparency 0.24-0.53 |
| Wind | 9163249315, 95143770508905, 85563186076856, 111453160791180, 74406026456360, 94660750010418, 95752524558827 (4x4), 15254061120 | 11-200 | 0.03-0.52 | 4.9-8.9 | grey and white at 0.37-0.83 transparency |
| Speed lines | 128620618296138 (8x8), 8187308066 | 30, 35 | 0.05-0.2 | 7.9; 11.6 -> 15.3 -> 9.3 | black, Squash 0 -> -3; white with drag 55 |
| Black streaks | 4704486269, 123331711329790 (4x4) | 40, 555, 100 | 0.1-0.3 | 0 -> 7.8-9.9 -> 0 | black, FacingCameraWorldUp, Squash -3 -> +3, speed 1-67 |

The strip runs along the root's X axis (17 x 0.9 x 6 studs), so it reads as a sideways step (inferred; the
teleport direction is set elsewhere). All black and grey: it matches the black `TPHighlight`.

## 6. Trails, sound, scripting

### Trails (gather streaks)
One 1-stud part per streak with two attachments 3.25 studs apart (y -1.97 and +1.29) and four FaceCamera trails,
colour #4f9eff -> #6fb2ff:

| Trail | Texture | Lifetime | Transparency | WidthScale | LightEmission / Brightness |
|---|---|---|---|---|---|
| 1 | 114190856259163 | 0.148 | 0.25 | 1 -> 0 | 1 / 1 |
| 2 | 125917196462406 | 0.296 | 0.933 | 0.37 -> 0 at 80% | 1 / 0.5 |
| 3 | 120345290986133 | 0.197 | 0.624 | 0.52 -> 0 at 80% | 0 / 2 |
| 4 | 135807933924564 | 0.197 | 0.617 | 0.73 -> 0.06 at 82% -> 0 | 1 / 1 |

A bright narrow core that dies fastest (0.15 s) inside a faint wide body that lives twice as long (0.3 s). Over a
0.35 s flight each streak leaves a tail roughly half its path long.

### Gather path (the reusable technique)
- Start: random point in a box around `part` (X +-15, Y +-15, Z +-5 studs in the part's space).
- End: `part * customOffset`, default (1.25, 0, -1): just in front of and beside the hand.
- Cubic bezier with control points at 25% and 75% of the straight line, pushed sideways in world X by +-3 and
  +-6 studs (the same random sign for both, so the curve bows to one side, more strongly near the end).
- Progress 0 -> 1 by tweening a NumberValue over 0.35 s (default Quad Out: fast start, slow arrival, so streaks
  ease into the hand). The streak is oriented by looking 0.001 ahead along the curve.
- The update runs on the NumberValue's `Changed` event and yields one frame before reading, so every position is
  one frame behind; a Heartbeat loop is cleaner.

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local function cubicBezier(t: number, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3): Vector3
	local u = 1 - t
	return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3
end

-- Streaks that converge on a target point along bowed curves.
local function gatherStreak(template: BasePart, origin: CFrame, target: Vector3, rng: Random, flight: number)
	local start = (origin * CFrame.new(rng:NextNumber(-15, 15), rng:NextNumber(-15, 15), rng:NextNumber(-5, 5))).Position
	local side = if rng:NextNumber() < 0.5 then -3 else 3
	local c1 = start:Lerp(target, 0.25) + Vector3.new(side, 0, 0)
	local c2 = start:Lerp(target, 0.75) + Vector3.new(side * 2, 0, 0)

	local streak = template:Clone()
	streak.CFrame = CFrame.new(start)
	streak.Parent = workspace

	local easing = TweenInfo.new(flight, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local elapsed = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		local t = TweenService:GetValue(math.min(elapsed / flight, 1), easing.EasingStyle, easing.EasingDirection)
		local here = cubicBezier(t, start, c1, c2, target)
		local ahead = cubicBezier(math.min(t + 0.01, 1), start, c1, c2, target)
		if (ahead - here).Magnitude > 1e-4 then
			streak.CFrame = CFrame.lookAt(here, ahead)
		end
		if elapsed >= flight then
			connection:Disconnect()
			task.delay(0.15, streak.Destroy, streak) -- let the trails finish
		end
	end)
end
-- Values used: 7 streaks, 0.015 s apart, flight 0.35 s.
```

### Highlight pulse (shared with PenguinFX)
Clone a template Highlight, set both transparencies to 1, tween to the template's values in 0.2 s, tween back to 1
in 0.35 s starting at 0.35 s, destroy at 0.9 s. In `AfterimageHighlight` the fade-in targets the *blue* template's
0.25 instead of the black template's own 0.05, so the black silhouette never reaches its authored opacity (copy-paste
bug).

### Sound
None in the module.

## 7. Why it works, flaws, rules
Works:
- **Gather before release**: streaks converge on the hand in 0.35 s while the body glows; the flash (if used) lands
  0.8 s later, after the gather has finished, so cause precedes effect.
- **Bowed paths**: offsetting the 25%/75% control points by 3 and 6 studs makes every streak curve, which reads as
  energy being pulled rather than shot.
- **One burst recipe at two scales** (hand x1 grey, ground x3.5 blue).
- **0.2 s colour delay** in the ground pop.

Flaws:
- One-frame-late bezier updates (yield inside `Changed`).
- `TPHighlight` fades to the wrong template's transparency.
- 4 s cleanup on rigs whose particles are gone by ~2.9 s (harmless but wasteful).
- `Startup` does not check `part`/`model` validity after its waits.

Rules:
1. Charge-up gather: 5-8 streaks, 0.015 s apart, random start in a 30 x 30 x 10 box, cubic bezier with 3 / 6 stud
   sideways bows, 0.35 s Quad Out flight, 4 trails (0.15 s bright core + 0.2-0.3 s faint wide bodies).
2. Highlight pulse: 0.2 s in, hold to 0.35 s, 0.35 s out, Occluded depth mode; blue at 0.25 for power-up, near-black
   at 0.05 for a teleport/afterimage.
3. Gate charge-up screen flashes to 40 studs; hit flashes to ~100.
4. Delay the coloured layer of a pop by 0.2 s after the neutral dust layer.
5. Afterimage strips: stream (Enabled) for 0.15 s at high rates rather than one big Emit, so particles spread along the
   strip's volume over 9 frames.

## Gaps
- The animation and the server code that choose `customOffset`, `part` and the teleport direction are not in this
  module.
