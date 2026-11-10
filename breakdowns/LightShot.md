# LightShot

## 1. What the player sees
A golden glow gathers in the left hand, then a bolt fires from just in front of the chest: a hot yellow muzzle bloom with whirls, embers and line sparks, and a tiny projectile that crosses the full range in 0.15 s, leaving a tapering gold trail. The cycle repeats `Repeats` times while the move stays active.

Category: **projectile (repeating hitscan-speed bolt)**.

Fire params: `Character`, `AbilityVariant` (colour variant), `Speed` (animation speed multiplier), `Repeats` (shots), `Range` (studs), `FireDelay` (charge-to-fire time at Speed 1).

## 2. Timeline (one shot; the loop repeats it)
Let `c = FireDelay / Speed`, `r = 0.275 / Speed`.

| t (s from shot start) | what fires | values |
|---|---|---|
| 0 | Stop if the character no longer has the `MoveActive` effect | cancel check |
| 0 | `ChargeAttach` cloned onto the left arm (1.1 studs below the arm centre = the hand), variant-recoloured, emitted | 11 emitters; debris 5 s |
| 0 | Hand PointLight tweened Brightness 1 -> 0, Range 12 -> 0 over 0.35 s (Quad Out default) | colour fffa66 |
| 0 | Sound `Fire2` on the root | 4815421159, speed 1.5, volume 0.33 |
| 0 | Swirl / Swirl2 burst at once (6 + 6) | the inward spin |
| 0.129 | Star sprite | EmitDelay 0.129 |
| 0.15 | Glow, five flash rings, Emit sparks (20), embers (20) | EmitDelay 0.15 |
| c | Wait ends; cancel check again | |
| c | Sound `Fire3` on the root | 4815421352 |
| c | `FireFx` part placed at root * (-0.4, 0, -3) (3 studs ahead, 0.4 left, toward the left hand), variant-recoloured, all emitters burst | 21 emitters, ~200 particles; debris 5 s |
| c | `Projectile` part placed at the same point, tweened forward by `Range` studs over **0.15 s** (Sine InOut, Heartbeat-stepped) | 3 trails ride on it; debris 5 s |
| c | Screen shake at the shooter | Duration 0.4, Intensity 60, Range 50 |
| c + 0.3 | FireFx PointLight tweened Brightness 0.5 -> 0, Range 16 -> 0 over 0.35 s | |
| c + 0.15 | projectile arrives; trails finish over 0.35-0.6 s | |
| c + r | next shot starts | |

Per shot: `c + r` seconds. Total: `Repeats * (FireDelay + 0.275) / Speed`, then ~1.3 s of embers/smoke, cleanup 5 s after the last shot.

## 3. Camera, screen and lighting
- **Shake per shot**: Intensity 60 for 0.4 s, range 50, centred on the shooter. Shaker magnitude `60 * 0.05 = 3.0`, roughness 9. That is the strongest shake in this batch (slam 40, breach 45). Why: the shot is near-instant, so the recoil has to be felt rather than watched; 0.4 s is longer than the projectile flight (0.15 s) so the camera is still settling when the trail fades. With range 50, nearby enemies feel each shot too.
- **Two point lights**, both warm yellow fffa66: the hand light (Range 12, Brightness 1) dies over 0.35 s from charge start, i.e. it is fully dark about when the shot leaves; the muzzle light (Range 16, Brightness 0.5) holds for 0.3 s and then fades over 0.35 s. Why: light on the character and nearby ground sells "energy in the hand" without screen effects; the muzzle light outlives the bloom so the area stays lit through the shake.
- No FOV, blur or colour correction.

## 4. Mesh VFX
None. Two invisible carriers:
- `Projectile`: 0.5 stud Neon part (transparent). Two attachments 0.673 studs in front of and behind its centre (1.35 studs apart along Z) carry the trails. Its motion is a straight CFrame tween, 0.15 s, Sine InOut, to `Range` studs ahead. Why this duration: at a typical 100-200 stud range that is 650-1300 studs/s, effectively hitscan, but 0.15 s is ~9 frames at 60 fps, so the trail draws a visible streak instead of popping.
- `FireFx`: 5.3 x 4 x 1 part, the muzzle origin. Its `Light` attachment sits 11.9 studs further forward (local -Z) to put the beam-up glow partway along the shot.

## 5. Particle stack
All colours are gold/yellow (ffdd53, ffd453, ffc94b, ffaa42, ff9f3e) before the variant recolour.

### Charge (hand)
| name | tex | n | delay | life | size | notes |
|---|---|---|---|---|---|---|
| Swirl2 | 7517429886 | 6 | 0 | 0.22-0.47 | 10.1 -> 0 | RotSpeed -2793..-1676 deg/s, Brightness 15, LockedToPart, alpha fades in |
| Swirl | 6770889554 | 6 | 0 | 0.27-0.49 | 7.9 -> 0 | RotSpeed -2379..-1647, Brightness 15 |
| Star | 1084970835 | 1 | 0.129 | 0.42 | 0 -> 8.5 (20 %) -> 0 | ZOffset 2, RotSpeed 236 |
| Glow | 12160798454 | 1 | 0.15 | 0.8 | 6.24 | alpha 0.9 floor: soft halo |
| flash rings "1" x5 | 17860058383, 17875722355, 17848837505 (x2), 17848614566 | 1 each | 0.15 | 0.08-0.4 | 0 -> 6.24 | Brightness 5, staggered lifetimes 0.08 / 0.16 / 0.24 / 0.4 |
| Emit (sparks) | 138909764951768 | 20 | 0.15 | 0.56-1.68 (TimeScale 0.66) | 2.8 -> 0 | speed 16-29, VelocityParallel, Squash 0.5 |
| embers | 10213978205 | 20 | 0.15 | 0.74-2.6 | 0.5 -> 0 | speed 13-46, drag 7.7, RotSpeed +-235 |

Why: two fast counter-spinning swirls that shrink to 0 read as energy being pulled in; 0.15 s later a star and five rings pop at the same 6.24 stud size with lifetimes in a 0.08 s ladder, which looks like one flash with a decaying tail. Sparks and embers then spill out as the charge "overflows".

### Muzzle (FireFx, at fire)
| role | name | tex | n | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|---|
| glints | ShineBig x2 | 1084970835 | 3 + 3 | 0.22 | ~0 | 4.6 -> 0, Squash 0 -> -3 -> 0 | Left/Right emission, one rotated 90: a cross glint |
| whirls (4x4) | whirl x4 | 14301666734 (x2), 16940393267, 108337364443325 | 24, 12, 12, 12 | 0.42-1.1 | 4-102 / 8 | 0.73-1.2 -> 5.1-8.4 | flat, LockedToPart; the 24 at speed 5.7 stay as a disc, the rest shoot out |
| forward glow | BeamUp | 1470871817 | stream only (never emitted by count) | 0.68 | ~0 | 4.35 | alpha 0.99 floor: effectively invisible (see flaws) |
| light flipbook 8x8 | Light | 16503694665 | 5 | 0.63-1.26 | 0-55 / 4 | 1.8 -> 5 | disc spread 5 |
| light 4x4 | Light | 16924666767 | 5 | 0.63-1.26 | 0-69 / 4 | 2.7 -> 3 -> 0 | Brightness 1.3 |
| embers | Embers | 9781687320 | 15 | 0.32-1.26 | 0-92 / 8.7 | 0 -> 1.2 -> 0 | Brightness 8, VelocityParallel, spread 25 |
| smoke | DarkSmoke x2 | 79019458026606, 15072761142 | 5 + 5 | 0.35-1.17 (TimeScale 0.5) | 0-123 / 7.9 | 1.8-2.7 -> 3.5-5.2 | named dark but coloured gold, alpha 0.9 floor |
| line sparks | lines2 | 18355792124 | 30 | 0.35-0.52 | 2-93 / 3.2 | 3 | VelocityParallel, Squash 0.65, no LightEmission: solid gold lines |
| streaks | ParticleEmitter | 15311758625 | 12 | 0.63-1.26 | 3-77 / 6.3 | 0 -> 0.87, Squash 3 -> 8 | very long thin needles |

About 140 muzzle particles, all emitted forward (Front direction, spread 5-25), so the bloom is a cone pointing down the shot, not a sphere.

## 6. Beams/trails, sound, scripting
**Trails on the projectile** (1.35 stud attachment spread, FaceCamera):
| name | tex | life | width | alpha | brightness | role |
|---|---|---|---|---|---|---|
| 3 | 13471965738 | 0.345 | 0.92 -> 0 | 0 throughout | 2, LE 1, MaxLength 92 | the core streak, capped at 92 studs so it never spans the whole range |
| 4 | 98642089377935 | 0.407 | 1.0 -> 0 | 0 -> 1 | 0.5, LE 1, TextureLength 0.79 | tiled detail texture |
| SmokeTrail | 6045867277 | 0.601 | 1 -> 0.97 -> 0.58 -> 0 | 1 for the first 14 %, ~0.45-0.5 in the middle | LE 0.8 | a softer wake that starts a few frames behind the head |
Why three trails: a solid core (alpha 0), a textured mid layer that fades, and a delayed soft wake. The wake's first 14 % invisible keeps the head of the bolt clean.

**Sound**
| id | settings | when |
|---|---|---|
| 4815421159 | speed 1.5, volume 0.33 | charge start, on root |
| 4815421352 | default | fire, on root |
Charge sound is quiet and pitched up 50 % so it reads as a whine leading into the louder shot.

**Scripting technique**
- Yielding loop with a cancel check before and after the charge wait; all waits scale with `Speed` so the visuals stay synced to a faster animation.
- Hand-anchored charge via an attachment template parented to the arm (follows animation for free).
- Variant recolour applied to each cloned piece before emitting.
- The projectile is a pure visual tween on the client; the hit is decided elsewhere (inferred: server raycast over `Range`).
- Cleanup with the engine Debris service, 5 s per clone.

Fresh generic snippet: repeat charge-and-fire with cancel checks and a fast visual bolt.
```lua
local TweenService = game:GetService("TweenService")

type ShotParams = {
	hand: BasePart,
	root: BasePart,
	chargeTemplate: Attachment,
	muzzleTemplate: BasePart,
	boltTemplate: BasePart,   -- carries trails
	repeats: number,
	range: number,
	fireDelay: number,
	speed: number,
	isActive: () -> boolean,
}

local function emitAll(root: Instance)
	for _, e in root:GetDescendants() do
		if e:IsA("ParticleEmitter") then
			local n = e:GetAttribute("EmitCount") or 1
			task.delay(e:GetAttribute("EmitDelay") or 0, function() e:Emit(n) end)
		end
	end
end

local function playShots(p: ShotParams)
	for _ = 1, p.repeats do
		if not p.isActive() then break end
		local charge = p.chargeTemplate:Clone()
		charge.Parent = p.hand
		emitAll(charge)
		task.delay(5, charge.Destroy, charge)

		task.wait(p.fireDelay / p.speed)
		if not p.isActive() then break end

		local origin = p.root.CFrame * CFrame.new(-0.4, 0, -3)
		local muzzle = p.muzzleTemplate:Clone()
		muzzle.CFrame = origin
		muzzle.Parent = workspace.Debris
		emitAll(muzzle)

		local bolt = p.boltTemplate:Clone()
		bolt.CFrame = origin
		bolt.Parent = workspace.Debris
		TweenService:Create(bolt, TweenInfo.new(0.15, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
			{ CFrame = origin * CFrame.new(0, 0, -p.range) }):Play()

		task.delay(5, muzzle.Destroy, muzzle)
		task.delay(5, bolt.Destroy, bolt)
		task.wait(0.275 / p.speed)
	end
end
```

## 7. Why it works / what to steal
- **Charge -> 0.15 s beat -> flash** inside the charge itself: swirls first, then star and rings 0.129-0.15 s later. Anticipation is built into one emit call via EmitDelay.
- **Lights on the body**, not on the screen: two small yellow point lights do more for "light" than a colour-correction flash and cost nothing to readability.
- **0.15 s bolt + 92 stud capped trail**: near-instant but still visible.
- **Forward cone muzzle**: every muzzle emitter emits Front with 5-25 degrees spread.
- Heavy shake (60) only because the shot itself has almost no screen time.

Flaws
- `BeamUp` is never emitted (no EmitCount, stays disabled) and has alpha 0.99 at best: dead layer.
- FireFx light fade loop skips nothing useful (it also walks attachments) but works; the hand light tween starts at 0, so the hand is never brighter than its authored value; there is no ramp up.
- If `FireDelay / Speed` is under 0.15 s, the charge flash (EmitDelay 0.15) fires after the shot.
- The muzzle origin is fixed to the root, not the hand, so a strongly animated arm can be off the bolt line.
- Uses the engine Debris service in some places and the shared helper in others in sibling modules; harmless, but inconsistent.
- No distance culling.

## Rules
1. Put anticipation inside the charge rig with EmitDelay 0.13-0.15 s on the flash layers; swirls fire at 0.
2. Keep FireDelay/Speed at or above the largest charge EmitDelay, or the tell lands late.
3. Visual bolts: 0.1-0.2 s straight tween, trail Lifetime 0.35-0.6 s, MaxLength cap around 90 studs.
4. Use three trails: solid core, faded textured layer, delayed soft wake (alpha 1 for the first ~15 %).
5. Emit muzzle layers Front with 5-25 degrees spread; the muzzle is a cone.
6. Put a small point light (Range 12-16) on the hand and muzzle and fade it in 0.35 s.
7. For near-instant shots, use a stronger shake (60, 0.4 s) than for slams; for slow, visible attacks use less.
8. Scale every wait by the animation speed; check the cancel flag after every wait.

## Anti-patterns seen
- Dead emitter (never emitted, near-invisible alpha).
- Fixed muzzle offset relative to the root for a hand-cast shot.
- Unused raycast params and services in the header.

## Gaps
- The variant colour tables live in the shared colouring helper's sequences, not read here; the exact recolour per variant is unknown.
- Typical `Range`, `Repeats` and `FireDelay` come from the caller.
