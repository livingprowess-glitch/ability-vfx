# LightOrbs

## 1. What the player sees
Small glowing gold orbs (about half a stud) fade in around the character and circle the torso on two counter-rotating,
oppositely tilted rings, each dragging a short golden trail. When an orb is spent, or the buff ends, it bursts into a
4-10 stud gold flash of sparks, flames and dust with a detonation sound. Category: **aura / orbiting charges
(status-driven, variable length)**.

Fire params: `character`, `duration` (seconds), `orbCount`, `AbilityVariant` (recolour key). Note the lower-case
`character`, unlike most modules.

## 2. Timeline

| t (s) | what fires | values |
|---|---|---|
| 0 | `orbCount` orbs created (two lists of `orbCount / 2`), parented to the character, anchored, size 0, alpha 1 | cleanup at duration + 10 |
| 0 -> 0.75 | each orb tweens Linear to alpha 0 and a random size 0.4-0.6 per axis | |
| 0 onward | RenderStepped: every orb repositioned every frame | 2.5 rad/s orbit = one lap per 2.51 s |
| continuous | per orb: 3 trails (life 0.34 / 0.40 / 0.60 s), 5 emitters at rate 5, PointLight range 2 brightness 0.3 | |
| any time | status value drops to N: orbs with index above N explode | |
| per explosion | `Explosion` part cloned at orb CFrame, recoloured, sound `Detonate` (id 74815142462727), 82 emitters burst 826 particles | cleanup 3 s |
| explosion +0 -> 0.2 | flashes and rings (lifetimes 0.04-0.2) | |
| explosion +0.2 -> 1.0 | flames, sparks, liquid blobs | |
| explosion +1 -> 3 | embers and dust (lifetimes to 2.2-4.2, cut at 3 by cleanup) | |
| `duration` | all remaining orbs explode, loop disconnected | |
| earlier | same shutdown if the status effect disappears or its value reaches 0; loop also stops if the character leaves the live folder | |

Length = `duration` + about 1.5 s of visible explosion residue.

## 3. Camera, screen, lighting
No shake, flash or post effect: this is a persistent buff that can pop several times, and it sits at the centre of
the owner's screen. The only lighting is each orb's PointLight (range 2, brightness 0.3, #fffa66): enough to tint the
torso as the orb passes, too short-ranged to light the floor. Explosions have no light.

## 4. Mesh VFX
The orb is a plain Neon ball part (#f8d96d). No mesh layers. Because the three size components are drawn
independently (0.4-0.6 each) and the part tumbles, each orb is a slightly irregular, visibly rotating ellipsoid.

## 5. Orbit maths (the core of the effect)
With n = orbCount / 2 orbs per ring and t = clock seconds:
- Ring A, orb i: angle = 2 pi i / n + 2.5 t. Offset from root = (2.2 cos a, 0.5 x + 0.2, 2.2 sin a) where x is the
  first component. Tumble: rotation (2t, 2.6t, 0) rad.
- Ring B, orb i: angle = 2 pi i / n - 2.5 t + pi. Offset = (2.2 cos a, 0.2 - 0.5 x, 2.2 sin a). Tumble (2.4t, 0, 2t).

Radius 2.2 studs: just outside the arms of a 4 stud wide character, so orbs never clip the body. Height = 0.2 +- 1.1:
each ring is a circle tilted about 27 deg (slope 0.5), and the two rings tilt in opposite directions and spin in
opposite directions, so they form an X seen from the side and orbs cross at two points per lap. Two flat co-rotating
rings would read as a hula hoop; this reads as an atom. The offset is added to the root **position** only, so the
rings do not turn when the character turns and the pattern stays stable while strafing.

## 6. Particle stack

### Orb (continuous, all gold #ffdd53 / #ffc558)
| item | asset | values | why |
|---|---|---|---|
| Trail `SmokeTrail` | tex 6045867277 | life 0.60, alpha 1 until 13 percent then 0.43-0.49, width 1 -> 0 | soft outer wake that starts a little behind the orb |
| Trail `3` | tex 13471965738 | life 0.34, Brightness 2, opaque, width 0.91 -> 0 | hot core streak |
| Trail `4` | tex 98642089377935 | life 0.40, TextureLength 0.79, alpha 0 -> 1 | textured middle layer |
| Glow | tex 12160798454 | rate 5, life 0.79, size 0.75, Brightness 10, alpha 0.9 | halo 1.7x the orb |
| 3 flares | tex 17848837505, 17848614566 | rate 5, life 0.08 / 0.16 / 0.24, size 0.6 | three lifetimes on the same spot make an irregular twinkle |
| sparks | tex 10213978205 | rate 5, life 0.5-1, speed 5-30, drag 20, size 0.5 -> 0 | shed embers |

Trail width comes from two attachments 0.67 studs either side of centre (1.34 total). At 2.2 studs radius and
2.5 rad/s the orb moves 5.5 studs/s, so trail lengths are 1.9 / 2.2 / 3.3 studs: under a quarter lap (3.5 studs), so
neighbouring trails never join into a solid ring even with four orbs per ring.

### Explosion (82 emitters, 826 particles, all burst at once)
Mostly #ffaa33 / #ffcc4b, LightEmission 1, Brightness 10-15.
| role | representative emitters | tex | count | life | size | notes |
|---|---|---|---|---|---|---|
| core flash | flash, Flash, Flash2, FlareSpawn, 4-stud star | 13853120945, 10556525755, 9710916533, 125250701410543 | 1-2 each | 0.04-0.2 | 3.7-4.8 -> 0 | Brightness 15-16, ZOffset 2.4, RotSpeed 438-655 |
| one-frame shapes | FBImpact, FBImpact=, classic, FastOutwardParallel | 18716593049, 11793797420, 18738249123 | 3-6 | 0.07-0.2 | 1.5-4 | ZOffset 13-15: drawn in front of the character |
| rings | Shockwaves, WindGreen2, Effect2, RingsOut, shockwave33 | 17404134040, 15539803911, 15502813143, 13487145428, 16353111554 | 14, 7, 10, 3, 2 | 0.04-0.9 | 0.3 -> 2.8-4 | `VelocityPerpendicular`, random facing (spread 360) so rings form a sphere |
| big glow | Glow1, glow, glow3, rb-flare | 76821546700165, 17844277603, 11751891032, 13417142950 | 1-3 | 0.2-0.76 | 2.7-9.9 | largest element; Brightness 0.7 or alpha 0.9+ |
| flames | Fire1, Fire2, Fire24, FlamesStripes, RoughAura x2 | 14005903992, 13712000835, 12780347743, 13751934467 | 9-26 | 0.07-0.7 | 0 -> 0.9-2.1 | speed 3-33, drag 5-10 |
| needles / sparks | lines2, BlackFireShards, FireyShard, Specs_1 x2, Sparks x3, shards | 18355792124, 15687178002, 13386858482, 15526320791, 14364640501, 15316530495 | 10-20 each | 0.1-0.7 | 0.2-1.2 | `VelocityParallel`, speed 10-40, drag 7-15; `shards` uses Brightness 35 with LightEmission -1 |
| blobs | Liquid, Explosion, Explosion2 | 16503694665 (8x8), 16924666767, 18555096063 | 30, 35, 30 | 0.3-1.0 | 0 -> 1.3-1.8 | alpha 0.8 at birth: soft volume |
| embers | Specs x2, Specs_3 x2, long sparks | 13712002093, 13387960381, 10213978205, 104365744464209 | 13-50 | 0.3-2.15 | 0.2-1 -> 0 | gravity +6.7 to +8.5 (they rise), flickering size keys |
| dust / smoke / rocks | Dust1, Dust2, DustFlatOut, DustStraight, smoke, Rocks, RocksOut | 14491843775, 10117777218, 8250000734, 13235750188, 11663275362, 17789739351, 15506651773, 12017724587 | 10-35 | 0.3-3.2 | 0.07-1.9 | uncoloured greys and browns |

## 7. Sound
`Detonate` once per explosion, parented to the explosion part. No loop or spawn sound for the orbs.

## 8. Scripting technique
- **State lives on the server, visuals poll it.** Each frame the loop reads a status object's numeric value
  (remaining charges). If it is lower than the cached count, the surplus orbs are popped from the end of the list.
  No remote per consumed orb.
- **Idempotent explode.** An attribute flag on the orb prevents double explosions when the per-frame check and the
  timed shutdown race.
- **Variant recolour.** Orb and explosion are passed through a recolour helper that looks up the ability's variant
  colour (or a ColourSequence) and writes it to every emitter, trail, light and part not tagged `DontColor`.
- **RenderStepped, not Heartbeat**, so orbs stay glued to a locally rendered character without one-frame lag.

```lua
--!strict
local RunService = game:GetService("RunService")

type Ring = { orbs: { BasePart }, direction: number, tilt: number, phase: number }

local RADIUS, ANGULAR_SPEED, LIFT = 2.2, 2.5, 0.2

local function startOrbit(root: BasePart, rings: { Ring }, getCharges: () -> number?, pop: (BasePart) -> ()): RBXScriptConnection
	local conn: RBXScriptConnection
	conn = RunService.RenderStepped:Connect(function()
		local charges = getCharges()
		if not root.Parent or not charges or charges <= 0 then
			conn:Disconnect()
			for _, ring in rings do
				for _, orb in ring.orbs do
					pop(orb)
				end
				table.clear(ring.orbs)
			end
			return
		end
		local alive = 0
		for _, ring in rings do
			alive += #ring.orbs
		end
		while alive > charges do -- drop surplus, alternating rings
			local ring = rings[(alive % #rings) + 1]
			local orb = table.remove(ring.orbs)
			if orb then
				pop(orb)
			end
			alive -= 1
		end
		local now = os.clock()
		for _, ring in rings do
			local count = #ring.orbs
			for index, orb in ring.orbs do
				local angle = index / count * math.pi * 2 + ring.direction * ANGULAR_SPEED * now + ring.phase
				local x, z = math.cos(angle) * RADIUS, math.sin(angle) * RADIUS
				orb.CFrame = CFrame.new(root.Position + Vector3.new(x, LIFT + ring.tilt * x, z))
					* CFrame.Angles(now * 2, now * 2.6, 0)
			end
		end
	end)
	return conn
end
-- rings = { {orbs = a, direction = 1, tilt = 0.5, phase = 0}, {orbs = b, direction = -1, tilt = -0.5, phase = math.pi} }
```
(The snippet re-spaces survivors evenly and removes popped orbs from the ring lists; the studied module does neither.)

## 9. Why it works / what to steal
- Charges are countable at a glance: discrete orbs, fixed radius, slow enough (2.5 s per lap) to count.
- Two tilted counter-rotating rings give depth and crossing motion from 12 lines of trigonometry.
- Three trails of different length and opacity per orb make a tapered comet from a 0.45 stud ball.
- Losing a charge is acknowledged where the charge was, with sound.

Flaws:
- 826 particles and 82 emitters per explosion for a 4-10 stud pop; when the buff expires with all orbs left, every orb
  explodes in the same frame (6 orbs = about 5,000 particles and 6 overlapping sounds). A quarter of the counts would
  look the same.
- The shutdown starts a 0.35 s shrink tween and then destroys the orb immediately, so the shrink never shows.
- Popped orbs stay in the two ring lists; the loop keeps writing CFrames to destroyed parts, and survivors keep their
  original slots, leaving gaps.
- An odd `orbCount` yields a fractional ring size: one orb fewer is created and spacing is uneven.
- No distance culling: the per-frame loop runs for every character with the buff, however far away.
- Explosion embers live up to 4.2 s but the container is destroyed at 3 s. Fractional EmitCounts (16.2, 5.44).

## Rules
1. Orbiting charges: radius = half character width + about 0.2, 2-3 rad/s, 0.4-0.6 stud orbs.
2. Use two rings with opposite spin and opposite tilt (slope 0.5) and a pi phase offset.
3. Add orbit offsets to the root position, not its CFrame, unless the pattern must face with the character.
4. Keep trail length under a quarter of the orbit circumference divided by orbs per ring.
5. Stack 3 trails: opaque core (0.34 s), textured mid (0.40 s), soft wake (0.60 s) that begins transparent.
6. Poll a replicated counter per frame and pop the difference; guard each pop with a flag.
7. No camera effects on persistent buffs.
8. Budget repeatable pops: they can all fire in one frame.

## Anti-patterns seen
- Finisher-sized particle counts on a small, repeatable sub-effect.
- Tweens started on instances destroyed in the same frame.
- Leaving destroyed instances in lists that are iterated every frame.
- Uneven particle lifetime vs container cleanup.

## Gaps
- Both trail endpoints print as the same attachment name; the two attachments at z +-0.67 are assumed to be the pair.
- Variant colours come from an ability info table outside this module; default (uncoloured) gold is described.
- The status effect's replication and who decrements it are outside this module.
