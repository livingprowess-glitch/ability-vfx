# TempestCombo

## 1. What the player sees
A blue flash on the body, a forward dash burst, then ten rapid punches: each one stamps a tilted white arc decal in
front of the fists, a dash cone further ahead and a ghost copy of the character. Eight blue orbs then curve in from all
around and are absorbed into the right fist, and a final punch releases a 15-25 stud blue shock ring, three mesh
bursts, a contrast flash and a shake. Category: **melee rush combo with charge-up finisher**.

Fire params: `Character` only. The module receives the dispatcher table as first argument and uses its generic
`Tween`, `TrueCharacterClone` and `ContrastFlash` effects.

## 2. Timeline (seconds from Fire)

| t | what fires | values |
|---|---|---|
| 0 | Sound `Step` on root | id 5326864404, vol 0.61 |
| 0 | `StartupEffect.Start` attachment parented to root, burst (34 particles) | cleanup 3 s |
| 0 | Listener: when status child `TempestComboActive` is removed -> destroy startup fx, set cancelled flag | |
| 0.6 | `StartDash` model 6 studs ahead: cone scales 0 -> full in 0.3 s (Quad Out), its decal fades in 0.3 s; disc scales 0 -> full in 0.34 s, decal fades in 0.34 s | cleanup 1 s |
| 0.81, 1.05, 1.33, 1.56, 1.83, 2.10, 2.283, 2.65, 2.86, 3.133 | Punch beat (10x). Pattern: RightPunch, LeftPunch, then RightUp / LeftPunch alternating | gaps 0.18-0.37 s, mean 0.26 s |
| each beat | hit decal 4 studs ahead: mesh scale -> 0.8x and decal alpha -> 1 over 0.2 s | cleanup 1 s |
| each beat | afterimage of the whole character | start alpha 0.75, life 0.24 s (hold 0.12, linear fade 0.12) |
| each beat | dash cone 12 studs ahead: scale 0 -> 0.7x in 0.2 s, decal fade 0.2 s | cleanup 1 s |
| even beats (5x) | `Bottom` dust part at root, +0.05 up, yawed 180 deg: 9 particles | cleanup 3 s |
| 3.133 | Sound `Startup` (id 9045206449, speed 2); 8 orbs spawned 0.06 s apart (last at 3.553) | each flies 0.5 s |
| 3.63-4.05 | Orbs arrive at right arm: stream emitters/light off, `OnHit` burst (7 particles), sound `Shine` (id 5693220817, speed 2) | orb cleanup 5 s |
| 4.19 | Sounds `EndSwing` (17577462391) + `FinalHit` (4602827568, vol 2) | |
| 4.19 | `FinalHitMeshEffects` 3 studs ahead: three meshes scale from 0 (0.3 / 0.5 / 0.58 s), decals fade (0.5 / 0.8 / 0.64 s) | cleanup 3 s |
| 4.19 | `HitEffect` part 3 studs ahead: 67 particles; PointLight 0.5 brightness / 18 range -> 0 / 0 in 0.3 s | cleanup 4 s |
| 4.19 | ContrastFlash + shake (Duration 0.225, Intensity 40, Range 50) | |
| ~5.0 | last mesh decal gone; wind sprites linger to ~5.8 | |

Total: about 5 s visible; last instance destroyed at 8.6 s.

Why these beats: the list is hand-copied from the animation's punch keyframes (uneven gaps 0.183-0.367 s). Uneven
spacing reads as a flurry rather than a metronome. The 1.06 s between the last punch and the finisher is the only long
gap in the move, and it is filled by the orb gather so the pause reads as charging, not as a stall.

## 3. Camera, screen, lighting
- **No shake during the ten punches.** Only the finisher shakes: Intensity 40 (x0.05 = magnitude 2, roughness 9),
  0.225 s, 50 stud range. Ten small shakes in 2.3 s would blur the whole combo and make the last hit feel no bigger.
- **ContrastFlash** at 4.19: a ColorCorrection tweened in 0.1 s toward Brightness 0.1, Contrast 2, Saturation -1, grey
  tint, reversed after 0.05 s, removed at 0.25 s. Because the reverse starts mid-tween the screen only reaches roughly
  half of those targets: a 3-4 frame desaturated punch frame. Used once, on the finisher.
- **PointLight** #00aaff, range 18, brightness 0.5, tweened to 0 in 0.3 s: tints nearby ground blue for the hit frame.
  Each orb also carries a light (range 19, brightness 0.3, #70c1ff) that is switched off on arrival.
- Afterimages: full character clone, anchored, every part set to alpha 0.75, a short line-burst emitter added per limb
  (count = floor of part size magnitude), fade starts at half life. The module passes alternating white / blue colours
  but this clone variant does not apply colour (see Flaws).

## 4. Mesh VFX
All meshes are invisible Parts holding a SpecialMesh and a Decal; only the decal is seen. The script stores the
authored mesh scale, sets scale to 0, then tweens back up while the decal fades.

| layer | mesh / decal | authored part size | scale tween | decal fade | placement and why |
|---|---|---|---|---|---|
| StartDash.Dash (cone) | mesh 18739246604, decal tex 132618291249051 tinted #c3c3c3, Neon | (13.0, 21.8, 11.9), rolled -90 deg so the 21.8 stud axis lies along travel | 0 -> 1x, 0.3 s Quad Out | 0 -> 1, 0.3 s | 6 studs ahead: a stretched cone along the dash line says "moved forward fast" |
| StartDash.End (disc) | mesh 8501563708, decal tex 125292877384397 on Top | (19.6, 15.7, 15.9) | 0 -> 1x, 0.34 s Quad Out | 0.34 s | 2.8 studs behind the cone: 16 stud ring that the cone bursts through; 0.04 s longer so it is the last thing left |
| per-punch cone | same Dash, `End` deleted | same | 0 -> 0.7x, 0.2 s | 0.2 s | 12 studs ahead (twice the opener's distance): shows each punch's pressure travelling past the target |
| RightPunch / LeftPunch / RightUp | mesh 8501563708, decal tex 124310982584633 on Top | (2, 6.8, 3.4), (2, 4.9, 5.6), (2, 6.8, 4.7) | 1x -> 0.8x, 0.2 s | 0.2 s | 4 studs ahead; pitched -27, +32 and -33 deg and spread over 3 studs of height, so successive arcs cross each other. **Shrinking** (not growing) makes each read as a snap, and keeps ten of them from piling into one blob |
| Final Start (cone) | mesh 18739246604, decal 132618291249051 | (5.1, 22.1, 5.1) | 0 -> 1x, 0.3 s Quad Out | 0.5 s | thin 22 stud spike through the target |
| Final End (disc) | mesh 8501563708, decal 125292877384397 | (17.7, 19.1, 19.3) | 0 -> 1x, 0.58 s Quad Out | 0.64 s | 19 stud ring, slowest: the lingering frame |
| Final Start2 (tube) | mesh 7628060784, decal tex 107730493714449 at alpha 0.25 | (19.5, 39.2, 19.5), tilted about 60 deg | 0 -> 1x, 0.5 s Quad Out | 0.8 s | 39 stud long shell about 10 studs past the hit: the blast continuing behind the target |

Staggered durations on the finisher (0.3 / 0.5 / 0.58 grow, 0.5 / 0.64 / 0.8 fade): thin and fast in front, large and
slow behind, so the eye is led along the punch direction.

## 5. Particle stack
Blue family: #00aaff (saturated), #26d0ff, #60cdff, #c5e8ff (near white). All additive, `LightEmission` 1.

### Startup flash (root, t = 0)
| emitter | tex | count | life | size | notes |
|---|---|---|---|---|---|
| Particle1 | 11352901168 | 1 | 0.3 | 4.25 -> 0 | Brightness 7, RotSpeed 700, ZOffset 1.8: star flare drawn in front of the body |
| Particle2 | 1084991215 | 1 | 0.2 | 5.1 -> 0 | white, alpha 0.86: soft halo |
| Hit1 | 2058077944 | 1 | 0.2 | 0 -> 7.9 | RotSpeed 2500 |
| Deflect | 7216848307 | 16 | 0.1-0.2 | 2.1 -> 0 | speed 30-60, drag 5, gravity -30, VelocityParallel: spark spray |
| glow | 1084976679 | 4 | 0.5 | 0 -> 4.4 | Brightness 10, opaque for 62 percent of life |
| Shockwave2 / Shockwave | 12043778355, 14837899287 (one-shot flipbooks, 32 fps) | 6, 5 | 0.1-0.45 | 0 -> 6.6 / 10 | rings |

### Ground dust (`Bottom`, even beats)
Dust attachment 2.6 below root: tex 15612970009 x2 (2 and 3 particles, speed 15-40, drag 9.3, size 1 -> 3.3, life
0.44-1.43, #cccccc, LightEmission 0.1) and pebble flipbook tex 15740276373 (3, size 0.14, LightEmission -1). One
stretched streak tex 16007998944 (1, life 0.3, size 0 -> 5, Squash 0.5 -> 2, alpha 0.92). The part is yawed 180 deg so
the dust kicks backwards, opposite the punches. Only every second beat: 5 dust puffs is enough to sell footwork, 10
would hide the feet.

### Orbs (`Projectile`)
Continuous while flying: Trail (10 studs wide attachments, WidthScale 0.01 -> effective 0.1 stud line, life 0.3,
#67cfff, FaceCamera), ring emitter tex 12923251942 (rate 20, life 0.2, size 0.6 -> 3.25, speed -20, 5 studs behind),
`Sparks` tex 1084982817 (rate 10, speed 10-30, Squash 1.5 -> 2.8). Burst on spawn: `Smoke` tex 10180479311 (12, alpha
0.96). On arrival `OnHit`: flare 11352901168 (1, 0.15 s, RotSpeed 700), halo 1084991215, ring 18226121144, 4 bits.

### Finisher (`HitEffect`, 3 studs ahead)
| role | emitter | tex | count | life | size | colour / brightness |
|---|---|---|---|---|---|---|
| big rings | Shockwave | 17604029439 | 3 | 0.2 | 0 -> 25 | white, B 6, alpha 0.96, spread 360 |
| | WaveBig | 17771408658 | 1 | 0.25 | 0 -> 13.5 | #d1d1d1, B 10 |
| | MainWave | 17820043242 | 1 | 0.37 | 0 -> 15 | #60cdff, B 10 |
| | Circle | 7216856402 | 2 | 0.18 | 0 -> 13.2 | #d1d1d1, B 10 |
| | Middle1 | 8214517543 | 2 | 0.2 | 0.4 -> 11.6 | #c5e8ff |
| flicker rings | Shockwaves x4 | 12923251942 | 2 each | 0.15-0.2 | 0 -> 6.4 / 9.8 / 16.6 | #26d0ff, B 4-6; alpha curve drops to invisible between 36 and 47 percent of life, then returns |
| | Shockwave2 | 12043778355 flipbook | 6 | 0.1-0.15 | 0 -> 15 | #26d0ff |
| sparks | unnamed | 1084982817 | 6 | 0.18-0.25 | 0.22 -> 0 | #00aaff, B 15, speed 32-70, same alpha blink at 50-64 percent |
| glow | Glow x2 | 1075864321 | 1 + 3 | 0.25-0.35 | 6 -> 10 | #00aaff, alpha 0.96; `Shifty` Squash oscillates 0.75 / -0.41 / 1.12 / -0.41 / 0.52 |
| wind | Wind3, Wind1, Wind360 | 14329791140, 10859315454 | 6 each | 0.2-1.6 | 0 -> 7.5 / 18 | alpha 0.86 after 2 percent of life |
| dust | DustUp, Bits (4.6 below) | 6741906057, 15740276373 | 10 each | 0.4-1.1 | 0 -> 5 / 0.25 | grey, speed 0-80, drag 6 |

Why the blinking alpha: a keyframe pair that jumps to 1 and back mid-life makes a ring strobe for one or two frames
without a second emitter. Why alpha 0.93-0.98 on 13-25 stud rings with Brightness 6-10: big additive sprites at high
brightness and near-full transparency give a clean glow that never clips to white.

## 6. Beams / trails
One Trail per orb (above). No beams.

## 7. Sound
`Step` at 0; nothing per punch from this module (five more sounds sit in the module unused: per-hit audio is
presumably played by the hit logic) (inferred); `Startup` at double speed when the orbs spawn; `Shine` at double speed
per orb arrival (eight chimes 0.06 s apart = a rising shimmer); `EndSwing` + `FinalHit` at volume 2 on the finisher.

## 8. Scripting technique
- **Beat table.** One array of `{time, variant}` drives the loop; each iteration waits `time - previousTime`, so
  errors do not accumulate and re-timing the move is a data edit.
- **Variant picking.** The hit prefab holds all three variants; the clone deletes every child except the wanted one.
- **Cancellation.** A boolean is checked after every wait; it flips when the server removes the "active" status tag.
  The listener is disconnected once the punches finish, so the finisher can no longer be cancelled.
- **Homing bezier with a live end point.** Each orb goes from a random point within a 20 stud cube around the root,
  through a control point pushed up to 20 studs sideways and 44 percent of the way in, to the right arm's *current*
  position, re-read every frame. Progress adds `dt * 2` (0.5 s flight). The orb looks back at its previous position so
  its rear-mounted emitters trail correctly.

```lua
--!strict
local RunService = game:GetService("RunService")

local function quadBezier(t: number, a: Vector3, b: Vector3, c: Vector3): Vector3
	local ab = a:Lerp(b, t)
	return ab:Lerp(b:Lerp(c, t), t)
end

local function gatherOrb(orb: BasePart, from: Vector3, control: Vector3, target: BasePart, flightTime: number, onArrive: () -> ())
	local alpha = 0
	orb.Anchored = true
	orb.Position = from
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt)
		alpha = math.min(alpha + dt / flightTime, 1)
		if alpha >= 1 or not target.Parent then
			conn:Disconnect()
			onArrive()
			return
		end
		local nextPos = quadBezier(alpha, from, control, target.Position) -- end point is live
		orb.CFrame = CFrame.lookAt(nextPos, orb.Position)
	end)
end

type Beat = { at: number, variant: string }
local function runBeats(beats: { Beat }, startAt: number, isActive: () -> boolean, onBeat: (number, Beat) -> ())
	local last = startAt
	for index, beat in beats do
		task.wait(beat.at - last)
		if not isActive() then
			return
		end
		onBeat(index, beat)
		last = beat.at
	end
end
```

## 9. Why it works / what to steal
- Repeated beats are cheap and identical in cost (2 decal meshes + 1 clone, 5 of 10 with 9 dust particles); all the
  particle budget (67 + 56 orb particles), the light, the flash and the shake are saved for one frame.
- Per-beat variety comes from three decal orientations and an alternating pattern, not from new assets.
- Hit decals shrink, dash cones grow: two opposite motions per beat give depth.
- The pause before the finisher is filled with an inward motion (gather) so the outward burst contrasts with it.

Flaws: afterimage colour argument is ignored by the clone effect used; the orb is created at the arm position and
jumps to its start point on the first frame, which can draw a one-frame trail streak; the unused `Effects` part
(3 attachments, 15 emitters) and five unused sounds ship with the module; a cleanup table is iterated but never
filled; cancelling stops the loop only at the next beat; mesh models have no PrimaryPart.

## Rules
1. Drive multi-hit combos from one `{time, variant}` table and wait on differences.
2. No shake or flash on repeated light hits; one shake (0.2-0.25 s) and one flash on the finisher.
3. Per-beat mesh life 0.2 s, cleanup 1 s; finisher meshes 0.3-0.6 s grow with fades 1.3-1.7x longer than the grow.
4. Start scale-in meshes at 0 and tween the mesh scale with Quad Out; fade the decal on a separate, longer clock.
5. Place the per-hit mark 4 studs ahead and a follow-through shape 12 studs ahead.
6. Emit ground dust on alternate beats only.
7. Fill any gap over 0.8 s before a finisher with a converging effect that ends on the striking limb.
8. Read a moving target's position every frame when homing.
9. Large glow rings: Brightness 6-10 with transparency 0.93-0.98.

## Anti-patterns seen
- Passing parameters the callee ignores (afterimage colour).
- Shipping unused attachments, emitters and sounds inside the module.
- Spawning a trailed part at one position and teleporting it next frame.
- Dead cleanup tables.

## Gaps
- The three mesh models have no PrimaryPart and their pivots are not in the extract, so the exact orientation of each
  layer relative to the character after `PivotTo` cannot be stated; sizes and relative spacing above are from the
  template parts.
- Whether per-punch hit sounds/particles are played elsewhere is not visible from this module.
