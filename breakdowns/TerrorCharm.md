# TerrorCharm

## 1. What the player sees

Six thin purple-black streaks spawn in the air around a character and curve into the torso over 0.7 s while the
body is tinted purple; the moment they arrive, a 30-70 stud purple/black burst erupts from the body with a hard
shake and a purple screen tint, leaving grey smoke that hangs for up to ~14 s.

Category: **hit-react / status application** (a debuff landing on a target), built as *converge then detonate*.

Args: `p.character` (the affected character), `p.duration` (how long the status highlight is allowed to live).
The module also receives the dispatcher (`ClientEffects`) as first parameter, used for the screen flash.

## 2. Timeline

Frame-waits of 0.01 s resolve to one frame each, so "0.1" below is 6 frames at 60 fps.

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Highlight cloned onto the character | fill #aa00ff, outline black at 0.5 transparency, depth mode Occluded; debris after `p.duration` |
| 0.00-0.10 | 6 homing streak parts, one per frame | spawn offset from torso: X -5..5, Y -5..10, Z -1..1 studs (torso space); each flies a cubic bezier to the torso over 0.7 s; debris at 0.75 s after spawn |
| ~0.10 | Sound `Charge` at the root position | id 123067956349093, volume 1, speed 1 |
| 0.70-0.80 | Streaks arrive (first spawned arrives first, 1 frame apart) | staggered arrival = a 0.1 s "drum roll" into the burst |
| ~0.80 | Highlight fade | fill and outline transparency -> 1 over 0.5 s (default Quad Out) |
| ~0.80 | Sound `Poison` | id 113792860184500, volume 3, speed 0.75 (pitched down for weight) |
| ~0.80 | Burst model placed at the character pivot, all emitters fired | ~85 emitters, almost all EmitDelay 0 |
| ~0.80 | Camera shake | Duration 0.75, Intensity 70, Range 90, contrast flash on |
| ~0.80 | Screen flash | purple (0.667, 0, 1), fades to 0.5 transparency in 0.1 s, holds 0.01 s, fades out in 0.25 s |
| ~1.00 | 5 delayed shockwave rings | EmitDelay 0.2, the only delayed emitters |
| ~1.30 | Highlight fully gone | |
| ~8.80 | Burst model destroyed | debris 8 s; the longest smoke (lifetime up to 13.8 s) is cut off here |

Total: ~0.8 s anticipation, ~0.35 s of impact, 2-8 s of residue. Cleanup at 8.8 s.

Why 0.7 s: it is the travel time of the streaks and nothing else is waited on; the burst fires on the same clock
that drives the streaks, so arrival and detonation cannot drift apart. 0.7 s is long enough to read "something is
closing in on me" and short enough that the victim cannot act on it (inferred).

## 3. Camera, screen and lighting

| Effect | Numbers | Why at this moment |
|---|---|---|
| Highlight | fill #aa00ff, default fill transparency (0.5), outline black 0.5, Occluded | Marks *who* is affected during the 0.8 s windup when no particles are on the body yet. Occluded mode keeps it from showing through walls, so it is not a wallhack. |
| Highlight fade | 0.5 s, starts on the burst | The burst takes over as the marker; fading instead of deleting avoids a pop under the flash. Note the debris timer (`p.duration`) is independent of the fade: if `p.duration` < 0.8 s the highlight dies before the fade starts. |
| Shake | Intensity 70, Duration 0.75 s, Range 90 studs | Highest values of this group of modules (others use 20-55 and 20-50 studs). The effect has no mesh and no light, so the shake carries the weight. Range 90 means bystanders well outside the 25-35 stud visible burst still feel it. |
| Contrast flash | flag on the shake call | Adds a brief contrast punch on the same frame as the particles (the implementation lives in the shared shake helper, see Gaps). |
| Screen flash | purple, peak 50% opacity, 0.1 in / 0.01 hold / 0.25 out | A tint, not a white-out: 50% keeps the world readable. Fade-in of 0.1 s is slower than a true impact frame (0-0.03 s), which suits a "curse washes over the screen" read rather than a physical hit (inferred). |

No PointLight, no FOV change, no blur. The brightness comes from emitter `Brightness` 10-45 on HDR purple.

## 4. Mesh VFX

None. `MeshEmitModule` and a lightning module are required but never used. Everything is particles and trails.
The two invisible parts in the burst model exist only as emitter carriers:

- `Root` (primary part, 1.6 x 1.6 x 0.8): pivot target, placed on the character's primary part.
- `Main` (50.75 x 0.62 x 52.89, transparent), 2 studs below the root. Its attachments sit 1.1 to 3.5 studs above
  it, so the emitters end up between 0.9 below and 1.5 above the root: centred on the torso, not on the ground.
  The plate is 50 studs wide but every emitter uses point emission, so the size is irrelevant.

## 5. Particle stack

All purple emitters use one hue family: core #792bff, deep #4e13ff / #4f18fe, dark #290f56 / #281463, near-black
#0a061c, plus neutral grey #9f9d9b for smoke. One hue plus black plus grey is why 85 emitters still read as one
effect. Sizes are very large (30-95 studs) with few particles each (1-12).

Fractional `EmitCount` values (0.67, 1.33, 2.18) appear on ~12 emitters next to `BaseEmitCount` attributes: they
are the residue of a global count-scaling pass. `Emit` takes an integer, so 0.67 most likely emits nothing and
1.33 emits one (unverified). Treat those layers as "0 or 1 particle".

### 5a. Core flash (lifetime <= 0.25 s)

| Emitter | Texture | Count | Life | Size (studs) | Look | Why |
|---|---|---|---|---|---|---|
| Flash | 12374646972 | 1 | 0.08-0.17 (TimeScale 0.5) | 0 -> 58 at 16% -> 0 at 41% | Brightness 25, LightEmission -5, colour #801abb -> #6a71ff -> #36026d | Negative light emission makes a *dark* purple flash: reads against bright skies where additive would vanish. |
| star/glare layers (`1` x3) | 17848837505, 17848614566, 17875722355 | 1 each | 0.17 / 0.5 / 0.84 | 0 -> 51, 21 -> 43, 0 -> 47 | LightEmission 1, linear fade | Three lifetimes of the same shape = bright pop that decays in steps instead of all at once. |
| SparkleGlare | 14700027213 (4x4) | 0.67 | 0.15 | 58 -> 0, RotSpeed 194 | Brightness 15, locked to part | Shrinking spinning glare: the "implosion" beat. |
| Spin | 17826438728 (4x4) | 1 | 0.08 | 13 -> 26, RotSpeed -4515 deg/s | black #030303 | 5 frames of a black disc spinning one full turn: a subliminal impact frame. |
| ring flashes (no name, x4) | 73708280456601, 108484710586973, 101114862189447, 88443766240406 | 1 each | 0.14-0.25 | 0 -> 34-38 (+-13-14) | VelocityPerpendicular, Brightness 0-10 | World-oriented rings at random angles: gives the burst a 3D "star" instead of a flat billboard. |
| huge slash flare | 18457400581 (2x2) | 2 | 0.14-0.20 | 0 -> 96 at 8% -> 0 | Brightness 13, ZOffset 1.2 | The largest single sprite (96 studs) lives 9-12 frames. Big and brief sells scale without covering the screen for long. |
| glow x2 | 1075864321 | 1 each | 0.17 / 0.51 | 0 -> 34-35 | Brightness 15 / 5, LightEmission 1 | Soft additive bloom under everything; the 0.51 s one is the afterglow. |

### 5b. Body (0.4-1.5 s)

| Emitter | Texture | Count | Life | Speed / Drag | Size | Notes |
|---|---|---|---|---|---|---|
| Chakra | 14261754295 (8x8) | 9 | 0.4-1.2 | 36-108, drag 4.9, inward shape, 360 spread | 0 -> 11.3 | colour #792bff -> black; flipbook wisps flying outward then stalling |
| Energy | 133011341892029 (4x4) | 8 | 0.25-0.42 (TimeScale 0.15, so ~1.7-2.8 s real) | 60-109, drag 5.4 | 0 -> 22 | near-black, ZOffset -3 (behind): the dark backing that makes purple pop |
| Ink | 126463197571813 (4x4) | 6 | 0.11-0.53 | 1.9, drag 9.4 | 0.2 -> 32 | Brightness 30; ink-splat silhouettes |
| qimpact10 / qimpact12 | 128209793618811, 97922881462522 | 1 each | 0.85-1.06 / 0.4 | ~0-6 | 21 -> 38 -> 0 / 0 -> 84 | Brightness 25 / 15; the two "hero" impact flipbooks |
| fire | 14005903992 (4x4) | 4 | 0.21-0.45 | 0.02 | 7.8 -> 23.5, squash to 3 | stretched upward by Squash: a vertical flame lick |
| upward streaks (#7323ff) | 93312335197925 | 12 | 0.39-1.3 | 10-112, drag 2, accel +13.5 Y, spread 80 | 14 -> 0 | VelocityParallel, squash to -0.97: thin lines that rise |
| Poison drops | 126265669533624 (2x2) | 12 | 1.0-2.0 | 38, accel -54 Y, spread 90 | 3.4 -> 0 | the only gravity-heavy purple layer: droplets arc and fall |
| Poison clouds x2 | 98086205667576, 13190040322 | 6 + n | 2.6-3.4 / 0.3-1.25 | 7-100, drag 3.1-3.4 | 2 -> 12 / 0 -> 23 | colour #ab14ff -> #3a1170 -> #1b063c: clouds darken as they age |

### 5c. Shockwaves and rings

| Emitter | Texture | Count | Delay | Life (x TimeScale) | Size | Transparency |
|---|---|---|---|---|---|---|
| ColorChange x4 (first wave) | 13280251453, 15694384576, 105620597187485, 9841260857 | 1 each | 0 | 0.33-0.72 (TimeScale 0.55-0.65) | 0 -> 37-68 | starts 0.54-0.57, 0.9 at 65%, 1 |
| shockwave1-5 (second wave) | same four + 15056677063 | 1,1,1,1,3 | 0.2 | 0.76-2.0 (TimeScale 0.55-0.7) | 0 -> 39-74 | starts 0.54-0.66 |
| Shock1 x3 | 18717051505, 18717095108 | 0.67-1.33 | 0 | 0.97-2.8 | 0 -> 36-59 | LightEmission -0.5 (dark rings) |
| windy1 / windy1red | 128308390985581 (2x2) | 3 each | 0 | 0.24-0.48 / 1.3-2.6 | 0 -> 27 / 0 -> 40 | VelocityPerpendicular, white then purple |

Why two waves 0.2 s apart with the same four textures: the second ring set re-reads the shape after the flash
has faded, so the eye gets "impact, then expansion" instead of one blob. Rings start half transparent (0.54+)
because at 40-70 studs an opaque ring would hide the fight. All ring size curves are ease-out (half the final size
by 20-25% of life): fast start, slow settle.

### 5d. Smoke residue

| Emitter | Texture | Count | Life | Speed / Drag / Accel | Size | Transparency |
|---|---|---|---|---|---|---|
| Billowing x3 | 99600387348429 | 4, 3, 4 | 3.9-7.9, 3.9-9.9, 5.9-13.8 | 12-96, drag 5.3, accel -1.3 to -12.7 Y | 0 -> 17-36 | 1 -> 0.6 at 4% -> 1 |
| Smoke x6 | 133639430328137, 82804901664521, 140112533856157 | 3 each | 0.5-2.7 | 6-68, drag 2.65-3.7, accel 0 to -18 Y | 0 -> 14-22 | 0.78 -> 0.9 plateau -> 0.99 (never opaque) |
| Steam1 x2 | 136176930424941 (4x4) | 6 each | 0.5-1.6 | 13-67, drag 2.8 | 0 -> 16.6 | same 0.78-0.99 curve; one copy LightEmission 0.7, one Brightness 0.05 |
| w4 dark puffs | 131439895799946 | 9 | 1.7-3.4 | 0.4-80, drag 3, disc shape | 1.7 -> 15 | 0.46 -> 0.83 -> 1 |

Grey #9f9d9b, LightEmission -0.11, LightInfluence 0.1: smoke that neither glows nor goes black at night. The six
`Smoke` emitters carry `rayColor=true`, a hook for tinting from the surface below (the script does not raycast, so
it only works if the shared emit helper honours it). Smoke falls slightly (negative Y acceleration) rather than
rising: it reads as heavy miasma settling on the floor, fitting a poison theme.

### 5e. Sparks, debris, dots

| Emitter | Texture | Count | Life | Motion | Size |
|---|---|---|---|---|---|
| DotsRotating | 12473103355 | 17 | 1.1-2.2 | speed 22-152, drag 3.7, accel +6.7 Y, RotSpeed +-224 | 0 -> 2.2 -> 0, ZOffset 5 |
| small sparks x2 (purple + black twin) | 91766540973417 | 11 + 11 | 0.3-1.25 | 9-59, drag 4.6, accel +26 Y | 0 -> 2.6 -> 0 |
| grey chips | 122738812313761 | 6 | 0.5-2.4 | 46-116, accel -63 Y, spread 33 | 0.8 -> 0 |
| disc sparks x2 | 13280154167, 8399529129 | 10 + 5 | 0.45-1.9 | 30-77, drag 4.6, disc shape | 0 -> 10 -> 0 with squash -0.67 -> 0.57 |
| WhiteShard | 17826285655 | 2 | 0.15-0.33 | 193-347, drag 12 | 58 -> 13 -> 0, VelocityParallel |

The purple/black twin pattern (identical emitter, one #8035ff, one black at 0.5-0.78 transparency) gives every
spark a dark companion, so sparks stay visible over the bright core.

## 6. Trails, sound, scripting

### Streak part (`trail1`)

A 1-stud invisible part carrying 7 trails, all `FaceCamera`, all colour black (0-32%) -> #aa00ff:

| Trail | Texture | Lifetime | Width | Notes |
|---|---|---|---|---|
| Trail (core) | 8746844159 | 0.10 | 1 -> 0 (eased) | Brightness 5 |
| Trail on `1`/`2` | 17867304586 | 0.12 | 0.8 -> 0 | #aa55ff, Brightness 2, static texture length 25 |
| DemonSlicerTrail | 10895552329 | 0.20 | constant | Brightness 4, fades 0 -> 1 |
| RedTrail, RedTrail2 | 114190856259163 | 0.12 | 1 -> 0, 0.75 -> 0 | attachments 3 studs apart: the wide ribbon |
| Trail, Trail2 (ghost) | 125917196462406, 120345290986133 | 0.35 / 0.20 | 1 -> 0 at 82% | start 0.85 / 0.5 transparent: faint long tail |

Several trails name the same attachment for both ends in the extract (ambiguous duplicate names), so exact widths
cannot be confirmed. Lifetimes of 0.1-0.35 s at ~15-20 studs/s average speed give tails 2-6 studs long.

Black at the head, purple at the tail: the head reads as a dark needle against any background and the colour only
shows in the wake. Three lifetimes stacked (0.1, 0.2, 0.35) fake a soft falloff that one trail cannot give.

### Sound

- `Charge` (123067956349093) at ~0.1 s, covering the streak flight.
- `Poison` (113792860184500) on the burst at volume 3 and speed 0.75. Slowing a sound 25% lowers pitch about 5
  semitones: cheap way to make a stock impact sound heavier.
- `Roar` (136249803818013, speed 1.4) is in the module but never played.

### Homing bezier streaks

Each streak stores four points when it spawns: start, two control points and the torso CFrame *at that moment*.
The control points are the 25% and 75% points of the straight line, pushed sideways along world X by 3 and 6 studs,
same sign for both (sign picked at random). That bends the path into a one-sided arc rather than an S. A
NumberValue tweens 0 -> 1 over 0.7 s (default Quad Out: fast launch, slow arrival) and on every change the part is
placed on the curve and aimed at the point 0.001 further along, so it always faces its direction of travel.

Flaws in the original worth avoiding: the target is a snapshot, so streaks land where the torso *was*; the offset is
world X, so the arc looks flat when the camera looks along X; and the update handler yields one frame before
moving the part, adding a frame of lag.

```luau
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local function cubicBezier(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local u = 1 - t
	return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3
end

-- Flies `streak` (a part carrying Trails) from `from` into `target`, re-reading the target every frame.
local function flyStreak(streak: BasePart, from: Vector3, target: BasePart, duration: number, bend: number)
	local rng = Random.new()
	local startTime = os.clock()
	-- Bend sideways relative to the flight line, not a fixed world axis.
	local flight = target.Position - from
	local side = flight:Cross(Vector3.yAxis)
	side = if side.Magnitude > 1e-3 then side.Unit else Vector3.xAxis
	side *= if rng:NextInteger(0, 1) == 0 then -bend else bend

	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function()
		local alpha = math.clamp((os.clock() - startTime) / duration, 0, 1)
		local eased = TweenService:GetValue(alpha, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		local goal = target.Position
		local c1 = from:Lerp(goal, 0.25) + side
		local c2 = from:Lerp(goal, 0.75) + side * 2
		local here = cubicBezier(from, c1, c2, goal, eased)
		local ahead = cubicBezier(from, c1, c2, goal, math.min(eased + 0.01, 1))
		streak.CFrame = if (ahead - here).Magnitude > 1e-4 then CFrame.lookAt(here, ahead) else CFrame.new(here)
		if alpha >= 1 then
			connection:Disconnect()
			task.delay(0.4, streak.Destroy, streak) -- let the longest trail (0.35 s) finish
		end
	end)
end
```

### Cleanup

Everything is parented to the shared debris folder with a timed destroy: streaks 0.75 s, burst 8 s, highlight
`p.duration`. Nothing follows the character after the burst: the burst model is placed once and left in the world,
which is correct for an explosion (smoke should stay where it happened).

## 7. Why it works / what to steal

1. **Converge, then detonate on one clock.** Travel time of the incoming elements (0.7 s) is the only wait before
   the burst. Never time the two separately.
2. **Stagger spawns by one frame each** (6 streaks over 0.1 s) so arrivals ripple instead of landing as one.
3. **Mark the target during windup with something cheap** (a Highlight at 0.5 fill, Occluded) and fade it over
   0.5 s when the particles take over.
4. **One hue + black + neutral grey.** Purple for energy, black twins for contrast, grey for smoke.
5. **Use negative LightEmission (-0.5 to -5) on some flash and ring layers** so the burst darkens as well as
   brightens; it survives bright maps.
6. **Big sprites, short lives.** 58-96 stud flashes live 0.08-0.2 s; 40-70 stud rings start at >= 0.54
   transparency.
7. **Echo the shockwave**: same ring textures again at +0.2 s, slightly larger.
8. **Residue outlasts impact by 5-10x**: impact 0.35 s, sparks 1-2 s, smoke 3-8 s at 0.6+ transparency.
9. **Pitch the impact sound down** (speed 0.75) and raise volume instead of sourcing a new sound.
10. **Shake scales with importance**: 70 / 0.75 s / 90 studs here versus 20-25 for minor beats elsewhere.

### Flaws / anti-patterns

- ~85 emitters, 16 of them near-duplicates (6 Smoke, 3 Billowing, 4+5 rings): 3 smoke emitters with wider
  randomisation would look the same.
- Fractional EmitCounts left by a scaling pass: several layers probably emit nothing.
- Debris at 8 s cuts smoke whose lifetime reaches 13.8 s (visible pop if any particle draws the long end).
- Snapshot target and world-axis bend on the streaks (see above).
- Unused requires, unused `Roar` sound, unused raycast params.
- No distance or performance gate before spawning 85 emitters on every client.

## Gaps

- The shared shake helper (`ScreenshakeAtPoint`) body was not found in the extracted helper file, so the meaning of
  Intensity units, the falloff over Range and what `ContrastFlash` changes (and for how long) are not confirmed.
- `TimeScale_Start/End/Duration` attributes exist on every emitter (mostly 1 -> 1 over 0.15 s). Whether the emit
  helper tweens `TimeScale` from them was not verified; they are no-ops at 1 -> 1.
- Trail attachment pairs are ambiguous in the dump because sibling attachments share names.
