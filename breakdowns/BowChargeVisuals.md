# BowChargeVisuals

152 script lines, 43 instances: a charge rig (one Attachment with 3 sub-attachments, 29 emitters, 1 PointLight)
and a `Projectile` template (an invisible orb MeshPart with 4 trails). The reference for **a held charge-up**:
looping stream emitters gated by a status flag, plus **energy motes spawned on a fixed cadence that fly inward
along cubic bezier curves**.

## 1. What the player sees
While a bow is drawn, the arrow point pulses with a blue core, crackling micro-shockwaves and swirls, and a
steady stream of blue streaks curls in from all around (up to 11 studs out) and lands on the arrow tip about 13
times a second. On release the core stops, the light fades in a third of a second and the last streaks finish.
**Category:** aura/charge-up (weapon charge).

Params (second argument): `{ Character, ToParent? }`. `ToParent` is any Attachment or PVInstance; if absent the
module looks for `Character.WeaponModel.Blade.FirePoint` and silently returns if that chain is missing. Another
effect module fires it with `ToParent` set to its own attachment, which is how the same charge is reused on
different weapons.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Charge rig cloned onto the fire point; every already-Enabled emitter is tagged `IgnoreEmitDuration`; per-player recolour | |
| 0 | `EmitParticles(rig)` | 16 looping emitters burst their EmitCount (1-12) and keep streaming; 13 disabled one-shot emitters burst once (opening pop) |
| 0.075, 0.15, ... | One mote per 0.075 s (13.3/s) | spawns at a random offset, flies to the fire point in 0.25 s, destroyed 1 s after spawn |
| each mote + 0.25 | Arrival | script shrinks beams and disables emitters on the mote (the template has neither, so this is a no-op); trails die out over 0.13-0.5 s |
| >= 0.05, on flag loss | `Status.BowCharge` missing (checked only after a 0.05 s grace) or fire point/character gone | all rig emitters disabled; PointLight Brightness and Range -> 0 over 0.35 s (dispatcher Tween, Sine InOut); rig destroyed 3 s later |

Open-ended while charging; tail 0.35 s light + up to 1 s for the last mote; cleanup at +3 s.

## 3. Camera, screen, lighting
No camera work: the player is aiming, so the screen must stay still (inferred). One **PointLight** #0055ff,
Brightness 1.5, Range 8 (default) on the rig: tints the bow and hands blue while charging. Faded with
Brightness and Range together over 0.35 s on release.

## 4. Mesh VFX
The mote template's MeshPart (mesh 81201759750966, 0.39 stud, Neon #6589ff) is **Transparency 1**: it exists only
to carry the trail attachments. No mesh is ever visible.

## 5. Particle stack (29 emitters, all read)

### Looping core (16 emitters, Enabled in the template; burst EmitCount then stream at Rate)

| Role | Emitters | Texture | Rate (/s) | Life | Size | Light / notes |
|---|---|---|---|---|---|---|
| Inward pulse | Pulse | 9277259582 | 5.8 | 0.345 | 8.4 -> 0 | LE 1, ZOffset -1, LockedToPart; transparency peaks at 60% of life. A ring that *shrinks* reads as energy being drawn in. |
| Hot spec | spec moving | 91743806400545 (8x8) | 64 | 0.055-0.11 | 6.1 -> 2.4 | Br 55, LE -1, TimeScale 0.2 (so it really lives 0.28-0.55 s), VelocityParallel, Squash flicker |
| Swirls | Swirls x2 | 123725432737713 | 7, 18.5 | 0.52-1.3 | 5.4-7.2 -> 0 | RotSpeed 230-350, shrink to 0: spiralling in |
| Smoke spin | Smoke | 100691110919459 | 13.9 | 0.09-0.13 | 1.7 -> 3.8 | Br 24, RotSpeed -2960 deg/s |
| Specs | Specs | 86803938979691 (8x8) | 64 | 0.26 | 0 -> 3.2 (+-1.1) | Br 24, drag 8 |
| Wind | Wind x2 | 118974432600167, 111822692737559 (4x4) | 7, 13.9 | 0.26-0.6 | 5.2 -> 0, 1 -> 4 | RotSpeed up to 1800 |
| Crackle | Shockwave x2, Shock | 72992933728177, 95312176890390 | 29-35 | 0.043-0.086 | 0 -> 5.1-6.8 | 3-5 frame expanding rings at ~30/s: a constant electric stutter |
| Flicker | "3" | 70574682513107 | 19.7 | 0.045 | 2.8 -> 3.5 -> 0.7 -> 3.3 -> 0 | Squash 3 -> -1.8 -> 0.4 -> -3: a 3-frame shape jitter |
| Needles | ParticleEmitter | 107250072532219 | 40.6 | 0.043-0.069 | 0 -> 1.3 -> 0 | speed +-124, drag 29: tiny streaks that dart and stop |
| Flash rings | ParticleEmitter3 | 101574925795548 | 13.9 | 0.022-0.074 | 0 -> 5.2 (+-1.6) | Br 0.2 |
| Body | 2 x ParticleEmitter | 132606885341583 (4x4), 137397309273253 | 13.9, 8.1 | 0.17-0.6 | 4.3 flat; 2.1 -> 4.2 | ZOffset 2-3: the readable blue blob in front of the bow |

Total stream rate ~330 particles/s, but almost all live under 0.1 s, so only ~25-40 are alive at once. That is
the trick for an "energised" look at low cost: high rate, 2-6 frame lifetimes.

### Opening pop (13 emitters, Enabled false, fired once)

| Role | Emitters | Texture | Count | Life | Size | Notes |
|---|---|---|---|---|---|---|
| Expanding waves | Wave x7 | 101697937379717, 112183634792924, 82247956323653, 122793042083463, 127837059486249, 77024587778878 | 1-2 | 0.75-1 | 0 -> 8.5-15.4 | Br 0.5-15; opaque only 4-7% of life then fades: a ring flash that keeps spreading faintly |
| Strobe | RGB | 74218971195811 | 1 | 0.18-0.25 | 0 -> 9.9 | transparency toggles 1/0 five times over life: a hard strobe |
| Star | Star x2 | 92851540916904, 111207574960794 | 1, 2 | 0.2 | 0 -> 4.6 -> 23 -> 0 -> 0.7 -> 32 | size curve that collapses to 0 mid-life and re-explodes: a double flash in 12 frames |
| Rays | Ray | 86854159760904 | 6 | 0.24-0.6 | 0 -> 10-15.5 | spread 720 = random orientations |
| Sphere | Sphere x2 | 90373061389328, 103511118726660 (4x4) | 1 each | 0.3 | 5.8 -> 9.7 | ZOffset -2: behind everything |

All blues #1a6aff-#5592ff with LightEmission 1, then recoloured per player.

## 6. Trails, sound, scripting

### Mote trails (4 per mote, attachments +-0.25 stud = 0.5 stud wide, FaceCamera, TextureMode Static)
| Trail | Texture | Lifetime | Brightness / LE | Width curve | Transparency |
|---|---|---|---|---|---|
| FHand1 | 9541055154 | 0.5 | 1 / 1 | 1 -> 0.84 -> 0.56 | 0 at 5%, fading to 1 |
| c1 | 111054806410228 | 0.129 | 25 / 0.85 | 0 -> 0.93 -> 0.73 | solid to 40%, gone by 66% |
| c1 | 121314477623157 | 0.302 | 1 / 1 | same | 50% opacity peak |
| c2 | 82916118448327 | 0.155 | 25 / 0.25 | 0 -> 0.93 -> 0 | solid to 70% |

Two short hot trails (0.13-0.16 s, Brightness 25) give a bright head; two longer soft ones (0.3-0.5 s) give the
curved tail. Width keys start at 0.006 so the tip is a point.

No sounds in this module (the calling ability plays them).

### Bezier motes
For each mote: target `T` = fire point CFrame nudged +-1 stud on its local X. Start `S` = `T * (rand(-7, 7),
rand(-7, 7), rand(-5.5, 5.5))`. Control points: `P1` = lerp(S, T, 0.25) + (+-3, 0, 0), `P2` = lerp(S, T, 0.75) +
(+-6, 0, 0), same sign for both, so the path bows to one side and the bulge grows toward the end, giving a hook
into the target. A NumberValue is tweened 0 -> 1 over 0.25 s (default Quad Out, so motes decelerate as they
arrive), and each change places the orb at B(t) facing B(t + 0.001). Average speed up to ~45 studs/s.

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local function cubicBezier(t: number, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3): Vector3
	local u = 1 - t
	return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3
end

-- Fly a trail carrier from a random point around `target` into it along a hooked curve.
local function spawnInwardMote(template: Model, target: CFrame, rng: Random, flightTime: number)
	local mote = template:Clone()
	local start = target * CFrame.new(rng:NextNumber(-7, 7), rng:NextNumber(-7, 7), rng:NextNumber(-5.5, 5.5))
	local side = target.RightVector * (if rng:NextInteger(0, 1) == 0 then -3 else 3) -- local, not world X
	local p0, p3 = start.Position, target.Position
	local p1 = p0:Lerp(p3, 0.25) + side
	local p2 = p0:Lerp(p3, 0.75) + side * 2
	mote:PivotTo(start)
	mote.Parent = workspace

	local info = TweenInfo.new(flightTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local elapsed = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt: number)
		elapsed = math.min(elapsed + dt, flightTime)
		local t = TweenService:GetValue(elapsed / flightTime, info.EasingStyle, info.EasingDirection)
		local here = cubicBezier(t, p0, p1, p2, p3)
		local ahead = cubicBezier(math.min(t + 0.01, 1), p0, p1, p2, p3)
		if (ahead - here).Magnitude > 1e-4 then
			mote:PivotTo(CFrame.lookAt(here, ahead))
		end
		if elapsed >= flightTime then
			connection:Disconnect()
		end
	end)
	task.delay(1, mote.Destroy, mote) -- let trails finish
end

-- Charge loop: spawn on a cadence while a state flag exists; grace period avoids a same-frame race.
local function runCharge(statusFolder: Instance, flagName: string, getTarget: () -> CFrame,
	template: Model, onEnd: () -> ())
	local rng = Random.new()
	local started, lastSpawn = os.clock(), os.clock()
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function()
		local now = os.clock()
		if now - started >= 0.05 and not statusFolder:FindFirstChild(flagName) then
			connection:Disconnect()
			onEnd()
		elseif now - lastSpawn >= 0.075 then
			lastSpawn = now
			spawnInwardMote(template, getTarget(), rng, 0.25)
		end
	end)
end
```

### Other techniques
- **Turning stream emitters into "burst + keep going".** Before `EmitParticles`, every emitter that is already
  Enabled gets `IgnoreEmitDuration = true`, so the shared helper only emits its EmitCount and does not switch it
  off after `@EmitDuration`. Loopers start with a dense first frame; one-shot emitters (Enabled false) behave as
  normal.
- **Grace period.** The status flag is only checked after 0.05 s, so a flag that replicates a frame later than
  the effect event does not kill the charge instantly.
- **Fire point resolution:** Attachment -> `WorldCFrame`, anything else -> `GetPivot()`, re-read each spawn so
  motes always home on the current bow position.

## 7. Why it works, flaws, rules
Works: the charge has two motions that both point inward (shrinking pulse rings, swirls that shrink to 0, motes
that converge and decelerate), so the eye reads "gathering". The core is made of 2-6 frame particles at high
rates, which reads as crackling energy rather than a static glow.

Flaws:
- Mote driving: a NumberValue's `Changed` handler that yields one frame before reading the value. It lags the
  motion one frame and spawns a thread per step. Drive the curve from Heartbeat with `TweenService:GetValue`.
- Bezier side offsets are added in **world X**, not the fire point's right vector: when the player faces along
  world X the curl collapses into depth and the motes fly straight.
- At arrival the script shrinks beams and disables emitters that the template does not have: dead code from an
  older mote. Up to 14 motes with 4 trails each (56 trails) are alive at once; 2 trails per mote would read the
  same.
- RenderStepped for spawning; Heartbeat is the right step for non-camera work.

Rules:
1. Charge-ups: everything moves inward. Shrinking rings (size N -> 0), swirls shrinking to 0, motes converging.
2. Mote cadence 0.06-0.1 s, flight 0.2-0.3 s with ease-out, spawn radius 5-7 studs, carrier destroyed at ~1 s.
3. Curve motes with a cubic bezier whose control offsets grow toward the end (1x then 2x), on the target's local
   right vector.
4. Crackle = rings and needles with 0.04-0.09 s life at 30-60/s. Keep a steady body sprite (0.2-0.6 s life,
   ZOffset 2-3) for the readable shape.
5. Gate loops on a replicated status flag with a 0.05 s grace; on release disable emitters, fade light 0.3-0.4 s,
   destroy at +3 s.
6. Use 2 short hot trails (0.13-0.16 s, Brightness ~25) plus 1-2 long soft trails (0.3-0.5 s) per mote.

Anti-patterns seen: yielding inside property-change handlers to drive motion; world-axis offsets for
character-relative paths; cleanup code for children the template no longer has.

## Gaps
- `Shared.ApplyVollColor(player, instance)` (per-player recolour) is not defined in the extracted scripts.
- Charge sounds are played by the calling ability, not here.
