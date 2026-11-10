# EvoRifleCrit

90 script lines, 126 instances: 90 emitters, 4 trails, 1 PointLight, 1 sound. The most complete of the three weapon
critical-hit modules: muzzle blast, a tweened main tracer, five bezier side tracers, barrel steam.

## 1. What the player sees
A heavy rifle shot: a 20-stud blue-white muzzle ring burst with ground dust, one thick tracer that crosses the full
range in a fifth of a second, five thin tracers that splay out and converge downrange, and steam curling off the
barrel for three seconds afterwards. **Category:** projectile (hitscan-style, cosmetic tracers).

Signature is `Fire(context, character, range)`: positional arguments, not a params table.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Muzzle blast rig at `root * (0, 0, -5)` | 67 emitters, all delay 0; destroyed at 4 s |
| 0 | Secondary fire rig at `root * (0, 0, -3)` (only its `Main` branch is emitted) | ~17 emitters; destroyed at 2 s |
| 0 | Sound 5351660889, pitch 0.95, volume 0.75, on the root part | |
| 0 | Steam attachment cloned onto the weapon at the barrel tip | continuous, Rate 50 |
| 0 | Main tracer part at `root * (0, 0, -3)` | 3 trails; destroyed at 5 s |
| 0 | 5 side tracers start (Heartbeat bezier) | each destroyed at 2 s |
| 0.05 | Main tracer tween | `range` studs forward in 0.22 s (range 100 = 455 studs/s) |
| 0.25-0.33 | Side tracers arrive | progress rate 3-4 per second, random per tracer |
| 0.55-0.825 | PointLight fade | Brightness 2 -> 0 and Range 19 -> 0 over 0.275 s |
| 3 | Steam emitter disabled | particles live 1-2 s more |
| 5 | Steam attachment and main tracer destroyed | |

Core event 0.33 s; light gone at 0.83 s; steam tail to ~5 s.

## 3. Camera, screen, lighting
- **No screen shake** in this module (the server or the hit effect supplies it); the shot's weight is carried by
  size, sound and light.
- PointLight #0586ff, Range 19, Brightness 2, at the muzzle: held at full for 0.55 s, then both Brightness and Range
  tween to 0 in 0.275 s. Tweening Range as well as Brightness makes the lit pool shrink toward the muzzle instead of
  just dimming, which reads as the flash being sucked back. The 0.55 s hold is long for a muzzle flash; it covers
  the tracers' whole flight so the gun stays lit while anything is still moving.

## 4. Mesh VFX
None.

## 5. Particle stack

### Muzzle blast (67 emitters, 5 studs ahead of the root)

| Role | Textures | Count | Life | Size | Opacity / light | Why |
|---|---|---|---|---|---|---|
| Core flash | 14850810949 | 1 | 0.1 | 0 -> 31 -> 0 | #2036ff, Brightness 200, Disc, VelocityParallel | One 31-stud sprite for 6 frames at extreme brightness: the over-exposed frame. |
| Roar ring | 10039693328 | 1 | 0.035 | 0 -> 20.5 | grey additive, Brightness 10 | 2 frames. Exists only to make the first frame bigger than the second. |
| Big rings | 12738486019, 15845863724, 14908854320, 15602224467, 17248900410 (4x4) | 1-2 each | 0.09-1.4 | 0 -> 19-23 | grey #2f2f2f-#6c6c6c, LightEmission 1, Brightness 0.36-1 | Dark grey on additive blend = low-contrast pressure rings; ZOffset 6.8-8.2 pushes them toward the camera so they are not buried in the flash. |
| Fast rings | 15837106885, 16911920502, 14897910514 | 1-3 | 0.05-0.5 | 0 -> 8-13 | RotSpeed 1440-5760 on one | Spread 720 with VelocityPerpendicular: random orientations. |
| Barrel rings (second attachment, 23 emitters) | 13931762875, 13521391318 (4x4), 70469934965682, 10859315454, 11037291253, 16718731802 (4x4) | 1-6 | 0.06-0.83 | 0 -> 4.6-15.6 | baked TimeScale 0.5-0.85 | A second, smaller stack offset along the barrel so the blast has depth: rings at two distances. |
| Wind sheets | 95752524558827, 111453160791180, 95143770508905, 74406026456360, 94660750010418, 85563186076856 | 1 each | 0.06-0.89 | 0 -> 11-21 | 17-42% opacity, LightEmission 0-1 | Six different single-particle textures instead of six particles of one: no visible repetition. |
| Smoke flipbooks | 91230378159183, 74149687949243 (4x4) | 2 each | 0.09-0.85 | 0 -> 18-22 | 14-16% | |
| Colour accent | 75499158209761 (4x4) | 2 | 0.25-0.33 | 0 -> 12.4 | #2f82ff, Brightness 15 | One of very few saturated layers; most of the blast is grey. |
| Impact wave | 13634052022 (4x4), 14312599234 (4x4) | 5 + 1 | 0.1-0.29 | 0 -> 5.6-6.5 | blue, Brightness 6-10, ZOffset up to 6 | |
| Shard | 15008391648 | 1 | 0.14 | 0 -> 12.2 -> 0 | speed 54, Squash 1 -> -3 | Forward spike along the barrel. |
| Thin shocks | 11137114186 | 15 | 0.04-0.19 | 0 -> 10.3 | 10% opacity, speed -14..28, TimeScale 0.3 | Smeared along the barrel axis in both directions. |
| Wind crescents | 16626463153, 12388380491 | 15 + 5 | 0.13-2.9 | 0 -> 7.8-11.8 | Brightness 0.01-0.05 | speed up to 110, drag 9-15. Nearly invisible individually; volume by count. |
| Ground dust (attachment 3.2 studs down, 6.5 back) | 14851677797 (8x8), 11867465395 (4x4), 14398614668 | 15 + 10 + 5 | 0.5-2.5 | 0.5-3.2 -> 3.3-8 | Brightness 0.015-1, 12.5-60 degree cone, accel +3.5..7 up | Dust is behind and below the muzzle: back-blast kicked off the ground at the shooter's feet. |

### Secondary fire rig (`Main` branch, 3 studs ahead)
25 ground dust puffs (6741906057, speed 0-70, drag 6, pushed backward by acceleration 10), 15 ember bits
(13803331652 8x8, Squash to 2.4), fast-spinning wind rings (10278362571 at RotSpeed 2000, 1084965356 at 500), a toon
lightning flipbook (13778471930), 12 speed lines (17074124102, acceleration 200 forward, 70 degree cone), a flat
shockwave (6741876174, 5.8 -> 0) and wind sheets (14329791140). Its `Init` branch (a 26-stud 0.05 s flash and a
12-stud ring) is not emitted by this module.

### Steam
Texture 242255193, Rate 50, life 1-2 s, size 2, speed 0, rises with acceleration +3, transparency 1 -> 0.94 -> 1
(6% peak). At any moment ~75 sprites at 6% opacity: a soft column, not puffs. Enabled for 3 s.

## 6. Beams, trails, sound, scripting

### Trails
| Tracer | Trail | Lifetime | Texture | Width curve | Look |
|---|---|---|---|---|---|
| Main | core | 0.5 | none | 1 -> 0.59 at 18% -> 0.19 at 57% -> 0 | blue #0055ff, LightEmission 0.6 |
| Main | glow | 0.7 | 6091341618 | holds full width to 35%, 0.83 at 81%, then 0 | blue, LightEmission 1 |
| Main | smoke | 3.0 | 6045867277 | same as core | invisible for the first 14% of its length, then 50-56% transparent: the smoke starts a short way behind the bullet |
| Side x5 | single | 0.5 | none | 1 -> 0.42 at 13% -> 0.16 at 41% -> 0 | recoloured to (0, 85, 255) in code |

All trails use `FaceCamera`. Both attachments of each trail are the same attachment in the extract (see Gaps).
The 3 s smoke trail is the lasting read of the shot: a line in the air that shows where it went after the 0.22 s
tracer is gone.

### Sound
One shot sample at pitch 0.95, volume 0.75. Slightly lowered pitch = heavier.

### Scripting
- **Main tracer = one tween.** The part waits 0.05 s (3 frames, so the muzzle flash is seen first), then tweens
  `range` studs along its look vector in 0.22 s regardless of range. Constant time, not constant speed: the shot
  always "lands" on the same frame the server resolves the hit.
- **Side tracers = quadratic bezier per Heartbeat.** Start at the muzzle; control point at X +-10, Y -3.75..+5,
  Z 8-10 studs ahead (a wide splay just past the barrel); end at X +-5, Y +-5 and somewhere between 110 studs and
  `range` downrange. Progress speed 3-4 per second (0.25-0.33 s). Each tracer orients along its motion by looking
  from its new position toward its previous one and flipping 180 degrees.
- The side tracers do not emit anything on arrival and are not tied to the hit; they are pure decoration that makes
  one shot look like a volley.
- Steam is parented to the weapon at the tip attachment's position, so it follows the gun.

```lua
--!strict
local RunService = game:GetService("RunService")

local function quadBezier(t: number, a: Vector3, b: Vector3, c: Vector3): Vector3
	return a:Lerp(b, t):Lerp(b:Lerp(c, t), t)
end

-- Cosmetic tracer that splays out near the muzzle and converges downrange.
local function sideTracer(template: BasePart, muzzle: CFrame, range: number, rng: Random)
	local control = (muzzle * CFrame.new(rng:NextNumber(-10, 10), rng:NextNumber(-3.75, 5), rng:NextNumber(-10, -8))).Position
	local finish = (muzzle * CFrame.new(rng:NextNumber(-5, 5), rng:NextNumber(-5, 5), -rng:NextNumber(math.min(110, range), range))).Position
	local rate = rng:NextNumber(3, 4)
	local tracer = template:Clone()
	tracer.CFrame = muzzle
	tracer.Parent = workspace
	local t = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt)
		t = math.min(t + dt * rate, 1)
		local position = quadBezier(t, muzzle.Position, control, finish)
		if (position - tracer.Position).Magnitude > 1e-3 then
			tracer.CFrame = CFrame.lookAt(position, position + (position - tracer.Position))
		end
		if t >= 1 then
			connection:Disconnect()
		end
	end)
	task.delay(2, tracer.Destroy, tracer)
end
```

## 7. Why it works, flaws, rules
Works:
- Four time scales in one shot: 0.035-0.1 s flash, 0.22-0.33 s tracers, 0.55-0.83 s light, 3-5 s smoke and steam.
  Each outlives the previous by roughly 3x, so there is always something left on screen explaining what happened.
- 90% of the muzzle blast is grey and near-transparent; three or four layers are saturated blue. Colour is an
  accent on a neutral mass, so the blue tracers pop.
- Blast depth: rings at two distances along the barrel plus dust behind the shooter.

Flaws:
- In the side-tracer end point the random range is drawn between `-range` and -110; for `range` below 110 the
  bounds are inverted. Clamp as in the snippet.
- If the tracer is destroyed at 2 s before reaching progress 1 (cannot happen at rate 3-4, but would with a lower
  rate) the Heartbeat connection would keep writing to a destroyed part. Disconnect on destroy.
- Hard-coded blue; no caster colour parameter.
- Half of the secondary rig is never emitted.

Rules:
1. Muzzle blast: one 6-frame core sprite ~1.5x the size of everything else at extreme Brightness (100+), one
   2-frame ring, then grey additive rings at 2 depths, then dust behind the shooter.
2. Delay the tracer 0.05 s after the flash.
3. Make tracer flight time constant (0.2-0.25 s) and scale distance, so visuals and hit timing agree at any range.
4. Add 3-5 decorative bezier tracers with random control points 8-10 studs ahead and +-10 studs sideways, rates
   3-4 per second.
5. Give the projectile three trails: bright core 0.5 s, glow 0.7 s, smoke 3 s with a transparent head.
6. Hold the light for the duration of everything that moves, then tween Brightness and Range to 0 in ~0.275 s.
7. Leave a 3 s low-opacity (6%) continuous residue on the weapon.

## Gaps
- Each Trail's two attachment references resolve to the same attachment name in the extract (two sibling attachments
  share a name), so the authored trail width in studs could not be measured.
- Screen shake and hit effects for this shot are fired elsewhere.
