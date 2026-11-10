# PropFall

**What the player sees.** A tree or lamppost that has been cut tips over away from the attacker, accelerating like a real falling object, slams down with a dust ring and a camera jolt, then lies as loose physics debris. Trees burst into leaves; lampposts spark, flicker and shed glass. Category: **environment (destructible prop)**. 159 lines, 20 instances, 8 emitters.

Args: `Object` (Model or part), `Position` (where the hit came from), `PropType` (`"Tree"` or `"Lamppost"`).

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | Distance gate | 600 studs |
| 0 | All parts: collisions, queries and touch off; welded to the primary part; any Highlight fill fades to 1 over 0.3 s | |
| 0 | Tree: creak sound parented to the trunk (snd 1911995155, Volume 0.65, min distance 35) | |
| 0 | Lamppost: 2 lightning emitters cloned into the bulb (looping), bulb material -> SmoothPlastic, glass burst 15 + 5, SurfaceLight flickers 4 times (0.1 s on, 0.1 s off = 0.8 s), init + idle buzz sounds | |
| 0 -> ~1.46 | Tip over | pitch 0 -> 80 degrees about the base, away from `Position`; stepped every 0.02 s; angular progress `p` grows by `dt * 0.1 * k` while `k` grows by `8 * dt` from 1, i.e. p(t) = 0.1 t + 0.4 t^2 |
| ~1.46 | Impact: parts unanchored into an "Intangible" collision group, primary part collidable | |
| ~1.46 | Screen shake | Duration 0.25 s, Intensity 30 |
| ~1.46 | Tree: slam sound (snd 7133455558, Volume 1.5, audible to 1000 studs); every leaf part hidden and replaced by 50 leaf particles split across them + rustle (snd 9114518077 at 1.5x) | |
| ~1.46 | Lamppost: metal crash (snd 1842491550 at 1.25x) | |
| ~1.46 | `FallFX` burst on the primary part: 18 dust, 40 bits, 6 ground rings | emitters removed after 3 s |
| ~4.96 | Parts re-anchored where they came to rest | 3.5 s of physics settle |
| ~11.5 | Prop destroyed | 10 s after impact |

## Camera, screen and lighting

- **Shake 0.25 s, intensity 30** at impact. Short and strong: a single thud, not a rumble. It lands on the same frame as the slam sound and dust.
- **Lamppost light flicker**: 4 cycles of 0.1 on / 0.1 off, starting at the cut. Why: the flicker tells the player the object is "dying" before it moves much; the fall starts slowly (first 0.5 s covers only 12 degrees), so the flicker fills that dead time.
- Highlight fill fade 0.3 s removes the "interactable" cue as soon as the prop is spent.

## Why the fall curve

Progress p(t) = 0.1 t + 0.4 t^2 is constant angular acceleration with a small initial velocity: 3 degrees in the first 0.25 s, 12 by 0.5 s, 40 by 1.0 s, 80 at 1.46 s. A tween with Quad In would give the same shape; the hand-rolled loop exists so the module can run code the instant it ends. The slow start is the anticipation, and it is why the impact effects feel earned. Stopping at 80 degrees rather than 90 leaves the last settle to physics, so the prop conforms to terrain instead of clipping flat.

The pivot math: build a frame at the object looking from the attacker's position toward the object (flattened to the same height), express the object's pivot in that frame once, then each step rotate the frame by the pitch and re-apply the stored offset, keeping the original position. Result: the prop always falls directly away from the hit.

## Particle stack

| Role | Emitter | Texture | Count | Lifetime (s) | Motion | Size | Transparency / colour |
|---|---|---|---|---|---|---|---|
| Ground dust | FallFX.Dust | 15612970009 | 18 | 3-5 | speed 15-20, drag 5, accel (0,-5,0), spread 20x360 | 9 constant | 1 -> 0.79 @14% -> 0.94 -> 1; #cccccc, LE 0.1, LightInfluence 0.35, ZOffset 5 |
| Debris bits | FallFX.DustBits | 15740276373 (2x2 random frame) | 40 | 1-3 | speed 10-100, drag 8, accel (0,-20,0) | 0 -> 0.5 -> 0 | LightEmission -1 (dark, lit by scene), random squash |
| Ground ring | FallFX.cres1 | 15380148205 | 6 | 0.1-1.2 | speed 0, VelocityPerpendicular, rot speed 20-70 | 0 -> 40 (50% of growth by 14%) | 1 -> 0.875 -> 1; tagged DontColor |
| Leaves | LeafParticle | 4117882200 | 50 total | 2-4 | speed 20-60, drag 4, accel (0,-5,0), spread 360, rot speed 30-120 | 1, squash -0.5 | #2e5d45; fade in over 11%, out over the last 11% |
| Bulb arcs | morelighnting x2 | 16210396279, 12848554034 (4x4) | looping | 0.1-0.2 | speed 18 drag 16 / speed 0 | 2.9 / 2.2 | #fff3ae, Brightness 8, ZOffset 2-3.5 |
| Glass | Glass1 x2 | 13413826512 (8x8) | 15 + 5 | 0.16-0.47 | speed 12-58, accel -263 / -132, drag 6-11 | 0 -> 0.5 -> 0 | Brightness 6, velocity-parallel |

Notes: the 40 stud ring is the scale reference: it is about the footprint of a fallen tree. Dust at size 9 with 3-5 s life and 0.79 minimum transparency is a haze, not a cloud, so it does not hide the fight. Glass uses gravity of -263 studs/s^2 (heavier than world gravity) so shards drop out of the air in under 0.5 s; small bright things that fall fast read as "sharp".

## Scripting technique

- **Hide-and-replace**: leaf parts are set invisible and each emits its share of 50 particles (`50 / leafPartCount`), so the budget is fixed regardless of tree complexity.
- **Scripted fall, then hand over to physics** in a non-colliding group for 3.5 s, then re-anchor to stop simulating.
- **Weld everything to the primary part** first so one `PivotTo` moves the lot and the later unanchor does not explode the model.

```luau
-- Accelerating tip-over away from a point, then callback at impact
local function tipOver(model: Model, from: Vector3, maxDegrees: number, onImpact: () -> ())
	local pivot = model:GetPivot()
	local origin = pivot.Position
	local facing = CFrame.lookAt(Vector3.new(from.X, origin.Y, from.Z), origin)
	local offset = facing:ToObjectSpace(pivot)
	local progress, rate = 0, 1
	while progress < 1 do
		local dt = task.wait()
		rate += dt * 8
		progress = math.min(progress + dt * 0.1 * rate, 1)
		local rotated = facing * CFrame.Angles(math.rad(-maxDegrees * progress), 0, 0) * offset
		model:PivotTo(CFrame.new(origin) * rotated.Rotation)
	end
	onImpact()
end
```

## What to steal

1. Give falling objects a slow start: under 15% of the angle in the first third of the time.
2. Put every impact element (shake, sound, dust, ring, debris) on the same frame.
3. Impact shake: 0.25 s. Ring diameter about equal to the object's length.
4. Fixed particle budget divided across parts.
5. Fill slow anticipation with a secondary cue (flicker, creak).
6. Re-anchor debris after a few seconds to stop physics cost.

**Flaws.** The shake distance check subtracts the camera position from itself, so it is always 0 and the shake plays for every client inside the 600 stud gate, even 500 studs away; it should compare camera to prop. The loop uses `task.wait(0.02)`, so fall speed is tied to frame pacing granularity. The lamppost lightning emitters and idle buzz are never stopped before the prop is destroyed. Leaf `Emit(50 / n)` passes a fraction when n does not divide 50.
