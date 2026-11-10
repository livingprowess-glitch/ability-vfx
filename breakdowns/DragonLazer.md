# DragonLazer

## 1. What the player sees

A boss dragon gathers fire at its mouth for 3.3 s while the whole screen darkens and warms: 14 streaking orbs curve
in from 60 studs around and a glow builds on its chest. Then the screen flashes, the camera kicks, and a 200-stud
orange beam sweeps the ground for 2.5 s, dragging a burning impact zone that follows wherever the head points.

Category: **beam (boss, channelled, head-tracked) with a long charge-up**.

Script: 181 lines. Assets: 2 sounds, 1 PointLight rig, charge orb (22 looping emitters), bezier orb (8 trails),
muzzle burst (6 emitters), beam part (15 beams + 23 looping emitters), ground-contact model (66 looping emitters,
1 light, 1 trail), first-contact explosion (94 burst emitters). No mesh parts.

## 2. Timeline

Args: `p.Character` (the dragon model; needs `HumanoidRootPart`, a `HeadBox` part and a bone chain
`RootPart > DEF-spine > DEF-spine.001 > DEF-spine.002`), `p.ClientEffects` (dispatcher), `p.NPCStage` (phase number;
2 or more swaps the charge orb, bezier orb and ground model for lightning-themed variants).

All times are seconds from Fire. The script blocks 1.633 s, then schedules everything else relative to that point.

| t | What fires | Values |
|---|---|---|
| 0.000 | Wind-up sound at root | id 112317262964751, vol 0.8, min distance 200 |
| 0.000-1.633 | Nothing visual | animation-only anticipation (jaw opens / head rears, inferred); 1.633 s is an animation marker, not a round number |
| 1.633 | Charge orb cloned and welded to `HeadBox` | 22 looping emitters, orb part 8.1 studs, emitters offset (0, -2.46, -3.43) = in front of and below the head centre (the mouth) |
| 1.633 | ColorCorrection created, tween 3.3 s | Brightness 0 -> -0.2, Contrast 0 -> -0.1, Tint white -> (255, 226, 206) |
| 1.633 | Chest PointLight tween 3.3 s | Brightness 0 -> 5, Range 20, colour `#ff7d20`, Shadows on, parented to the 3rd spine bone |
| 2.133-3.633 | Bezier orbs: 7 waves x 2, one wave every 0.25 s | spawn in a +-60 stud cube around the head, travel time 0.21 s each (progress rate 4.75 /s), destroyed after 5 s |
| 3.933 | Light Range 20 -> 0 over 0.75 s | light pool contracts while still brightening |
| 4.433 | Charge orb emitters switched off; muzzle burst emitted at `HeadBox` | 6 emitters, see 5c; burst attachment destroyed after 5 s |
| 4.433-4.933 | 0.5 s gap | orb particles die out (lifetimes 0.05-1.8 s): the "inhale" before release |
| 4.933 | Light Brightness -> 0 in 0.15 s; ColorCorrection Brightness -0.2 -> +0.1 in 0.15 s | flash; note 1.633 + 3.3 = 4.933, so the darkening tween finishes on exactly this frame |
| 4.933 | Shake | Duration 0.25, Intensity 45, Range 200, Blur on (blur 0 -> 10 in 0.15 s, back in 0.15 s) |
| 4.933 | Beam on: `A0` to head, `A1` to raycast hit; ground model enabled | follows every render frame for 2.487 s |
| 4.933 (first frame) | Fire sound; first-contact explosion emitted at the hit point | id 114259643873046, vol 0.8; 94 emitters, destroyed after 5 s |
| 4.933-7.42, every 0.1 s | Rumble shake at the hit point + flame debris | Duration 0.11, Intensity 10, Range 200; 2 debris bits, size 4, speed 7, type Flame, facing up |
| 5.133 | ColorCorrection back to neutral in 0.15 s, destroyed 0.25 s later | |
| 7.420 | Follow loop disconnected; beam, end attachment and ground emitters disabled | particles finish their lives; beam attachments destroyed 5 s later, ground model at 10.93 |
| 8.000 | Fire returns | the module yields 8 s in total, which keeps a caller that waits on it busy for the full move |

Proportions: 1.63 s silent anticipation, 3.3 s visible charge, 0.5 s hold, 2.49 s beam, ~0.6 s decay. Charge is
1.3x the payoff. For a 200-stud boss attack that is the dodge window.

## 3. Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Slow darken | ColorCorrection Brightness -0.2, Contrast -0.1, warm tint (255,226,206), 3.3 s default easing (Quad Out) | Lowers the scene value so the additive orange charge gains contrast without getting brighter itself. The warm tint pre-loads the palette of the beam. Slow enough that the player feels it rather than sees it. Global (not range-gated): everyone in the arena gets it. |
| Release flash | Brightness jumps from -0.2 to +0.1 in 0.15 s, held ~0.05 s, back to 0 in 0.15 s | A swing of 0.3 in brightness reads as a white flash even though +0.1 alone is mild. Dark-before-bright is the cheap way to get a strong flash without blowing out the image. |
| Chest light | PointLight `#ff7d20`, Range 20, Brightness 0 -> 5 over 3.3 s, Shadows on; Range -> 0 over 0.75 s starting 1.0 s before release; Brightness -> 0 in 0.15 s at release | Lights the dragon's own body from inside so the charge has a physical source. Shrinking the range in the last second pulls the lit area in toward the body: energy being drawn in before the shot (inferred). |
| Release shake | Intensity 45 (shaker magnitude 2.25, roughness 9, fade-in 0.02 s), 0.25 s, 200 studs, with blur 10 for 0.3 s total | The largest single shake of the three dragon modules (lightning strike uses 25). Blur hides the first frames of the beam appearing at full length. |
| Sustain rumble | Intensity 10 (magnitude 0.5), 0.11 s, re-fired every 0.1 s **at the hit point**, range 200 | Overlapping short shakes make a continuous rumble that stops within 0.1 s of the beam ending, with no state to clean up. Centred on the impact, not the dragon. |
| Ground light | PointLight `#ff8635`, Brightness 3, default range, rides with the ground model | Moving light where the beam lands; walls and players near the impact are lit orange. |

## 4. Mesh VFX

None. Beam body is 15 Beam objects; charge, impact and ground are particles. The generic debris helper spawns small
flame-coloured parts at the hit point (2 every 0.1 s, about 50 over the beam).

## 5. Particle stack

Palette: orange `#ff7631` / `#ff5a19`, hot yellow `#f29c45`, cooling to `#58171a` and `#390e0f`; smoke greys
`#5b5b5b`-`#7e7e7f`. One shared 5-key fire ramp (`#ff5a19 -> #f29c45 -> #c84922 -> #58171a -> #390e0f`) is reused on
more than 15 emitters, which is why the layers look like one fire.

### 5a. Charge orb (looping, welded to head, 3.3 s)

All `LockedToPart`, near-zero speed, so the orb stays glued to a moving head.

| Role | Emitters | Rate /s | Life | Size | Notes |
|---|---|---|---|---|---|
| Core glow | Glow (tex 86111744276822), Mist2, Swirl (76395946199266) | 15 / 6 / 8 | 0.5-1 | 0 -> 11-22 | LE 1; transparency never below 0.47-0.82, so the core stays soft |
| Converging aura | AURA x2 (133247530363919, 96122990496247) | 8 / 25 | 0.2-0.5 | **20 -> 2.8** (shrinks) | Size curve runs big to small: rings collapsing into the mouth. This is the visual "gathering" even without the bezier orbs. |
| Pulses | Charge (128992844263626, 4x4), Star (94831266055236), Symbolics (134799158782579) | 15 / 8.6 / 5 | 0.1-0.4 | 5 -> 32, 25 const, 0 -> 50 | Short-lived, Brightness 12-25: flicker |
| Fire wisps | F (12123878312, 4x4) | 8 | 0.5-1.8 | 0 -> 20 | colour fire -> black; trails off the orb |
| Dark accents | Shock (LE -2), Aura (LE -0.5), 3 emitters `#262626`/black at life 0.05 | 6-75 | 0.05-0.2 | 9-42 | Negative emission and black flicker frames inside the glow give it an outline against bright sky |
| Ground-tinted dust | Smoke (89092719295437) | 55 | 0.15-0.5 | 1.5 -> 13 | attribute `Use_Ground_Color` |

### 5b. Bezier orbs (14 total)

An invisible 18.8-stud part carrying 8 Trails between two attachments 2 studs apart (no emitters fire; the part
only moves). Trail stack, all FaceCamera:

| Trail | Tex | Lifetime | Width scale | Brightness | Role |
|---|---|---|---|---|---|
| Beam100 x3 | 90005435621636 / 121958197503903 | 0.05, 0.1, 0.14 | 1 -> 0 | 100, 30, 15 | white-hot head; shortest life + highest brightness |
| c1 / c2 | 111054806410228, 82916118448327 | 0.15-0.18 | 0 -> 0.93 -> 0.7 | 5-25 | body, fire ramp to near black |
| c1 (dark) | 121314477623157 | 0.35 | same | 0 | unlit smoke tail |
| 1 x2 | 11547159458, 6091474388 | 0.25, 0.55 | peak 0.26 | 15 / 1 | thin long tail |

Life scales inversely with brightness (0.05 s at 100, 0.55 s at 1): bright short head, dim long tail, from one
moving point. Travel takes 0.21 s over up to ~100 studs, so each orb is a streak, not a ball.

### 5c. Muzzle burst (t = 4.433, one-shot at the head)

| Emitter | Tex | Count | Life | Size | Why |
|---|---|---|---|---|---|
| Rays | 98002094375305 | 3 + enabled 0.1 s | 1.2-1.6 | 44 -> 12 -> 29 | Brightness 25, ZOffset 5; long-lived star that covers the 0.5 s hold |
| Flare2 | 14675808174 | 2 | 0.5 | 27.5 | soft bloom |
| Glow / Glow1 | 8708637750 / 13305785116 | 1 / 3 | 0.3 / 0.15 | 5 -> 13, 3 -> 24 | fast pop |
| Impact | 129238107177914 | 1 | 0.08 | 0 -> 31, speed 471 | LE -1 dark streak: the punctuation frame |
| Shock | 101697937379717 | 2, delay 0.2 | 0.15-0.5 | 0 -> 32 | grey ring, delayed so it follows the flash |

This burst fires 0.5 s **before** the beam. It marks the moment the charge is complete and gives a last half-second
warning; the beam then starts on a clean frame.

### 5d. Beam origin and along-beam particles (looping while the beam is on)

Fire (tex 17207695762, 4x4, Brightness 35, speed 86, drag 3.6, life 1 s), two dark fire layers with LightEmission -5
(tex 18705736727), needle sparks C1 x2 (speed 137-460, drag 6-12, life 0.33-0.62, rate 4-30), heat shimmer
(rate 40, life 0.12), background glows 24-30 studs (tex 12160798454, 17404943957). All LockedToPart on the start
attachment, so they stream out of the mouth along the beam direction and turn with the head.

### 5e. First-contact explosion (one-shot, 94 emitters, at the first hit point)

| Role | Examples (tex) | Count | Life | Size | Key numbers |
|---|---|---|---|---|---|
| Impact frame | impacto (119076577549605) x2, impactoo | 1 each | 0.03-0.05 | 12 -> 111 and 5 -> 182 | upright (VelocityParallel + Squash -0.5 -> 2), Brightness 5, ZOffset 2 |
| Fire pillar | dragon (122019087803545), boom (85000097833312), thing, glow (115212355971004) | 1 each | 1, 1, 4, 5 | 15 -> 58-104 | upright sheets with Squash up to 2; the two long ones start at transparency 0.6-0.73 and act as lingering heat glow |
| Shockwaves | shockwave1-6 (110552790604831, 119116986956945, 110269508727133, 119850609912139, 114290163238838, 81361931878548) | 1-2 each | 0.24-4 | 6 -> 67-203 | flat rings; fastest is 0.24 s to 93 studs, slowest is 3 s to 203 studs at transparency 0.6+ |
| Flames | Flame, FlameA, FlameA2 (118580246332848, 91783948251510, 86416894761655) | 4-6 each | 0.5-1 | 5 -> 25-32 | LightEmission -0.5 to -1 with Brightness 10-25: saturated, not washed out |
| Embers | "4" (126273618998746) | 45 | 0.5-2 | 1.3 -> 0 | speed 18-134, drag 2, slight upward accel +4, Brightness 35 |
| Smoke | smoke1-3, Smokes x5, Smoke48 | 2-16 each (~55) | 0.5-6 | 12-30 | speed up to 300 with drag 4-5; greys, LightInfluence 0.75; several carry `Use_Ground_Color` |
| Debris | rock x2 (109325650149102), Rock (13747235665) | 5-8 | 0.3-3 | ~1.2 | gravity -436, speed up to 405; `GroundColor`, `Material_Blacklist=Water` |
| Scorch decals | Gronud x3, C x2, cracks | 1 each | 0.5-4 | 0 -> 42-56 | flat, LockedToPart, fire -> black colour ramp |

### 5f. Ground-contact model (66 looping emitters, follows the hit point)

A 51 x 48 stud invisible plate moved to the ray hit every frame. Because the emitters are **not** locked to the
part, moving the plate leaves a trail of fire and smoke behind the beam.

| Role | Examples | Rate /s | Life | Size / speed |
|---|---|---|---|---|
| Hot core flashes | flare1/flare2 (97857952785064, 92217374415331), Impact Particles Small (10198439352) | default-3 | 0.04-0.2 | 43-107 studs, locked |
| Sparks | FreeSparks x2 (8511527728), Sparks x2 (15287960804, 135151867166420), Spark3 | 150, 150, 55, 55, 25 | 0.1-1.5 | speed 210-700, drag 3-8 |
| Splash streaks | specs1/2/3 | 27 / 12 / 21 | 0.06-0.24 | speed 591-1034, gravity -3200 to -5660: shoot up and snap back down inside 0.2 s |
| Fire | RealisticSmoke (14066311352, 8x8), rea (13365068138), Fire36, Magic | 15-35 | 0.5-1.8 | 0 -> 56-84 |
| Smoke | kazmoske, Smoke x3, Derbi Grid1 | 4-75 | 0.25-4 | 18-73 |
| Ground glow / scorch | bg (133269519579916, dark, 60 -> 139), C, Wave | 4-15 | 0.35-2 | flat |
| Rocks | Rocks x2 | 5 / 14 | 0.4-2.35 | speed up to 692 |

Plus one Trail between two attachments 23.6 studs apart: lifetime 3 s, Brightness 15, colour blue `#5286ff` (first
5 %) -> red `#ff3d02` -> black, width scale 0.15 -> 0. It draws a glowing scorch line along the beam's path that
cools to black over 3 s.

## 6. Beams, sound, scripting

### Beams

Main beam: 12 Beam objects sharing one attachment pair (`start` at the mouth, `end` at the hit), all FaceCamera,
colour `#ff7631`. Asset length 120 studs; runtime length up to 200.

| Layer | Tex | Width 0 -> 1 | Tex speed / length | Transparency | Role |
|---|---|---|---|---|---|
| lazer5 | 9386313984 | 1.45 | static | 0 | solid hot core line |
| lazer, lazer2 | 13972936589 | 2.1 -> 4.1 | 6 and 0.6 / 134 and 384 | 0 | core energy, same texture at two scroll speeds |
| lazer3 | 13972936589 | 2.1 -> 12.4 | 4.5 / 96 | 1 -> 0 along length | widens and appears toward the far end |
| lazer4, tx1 | 79385844865731, 119021815108465 | 12.4 -> 8.3, 6.8 -> 7.3 | 1-1.5 | 0-0.81 | mid-body detail |
| bg2, "5" | 13859233838 | 16.6 | 2.25 and 0.75 | 0 | Brightness 0: dark body behind the core for contrast |
| glowfrong, glowfrong2, glowb1 | 13576015697 | 6-12, 21-33, 41 | 6 / 134 | 0, 0.27-0.87, 0.5 | three nested glows; widest is the dimmest (Brightness 0.5, LE 0.5) |
| wind1 | 13315689896 | 29 | 0.6 / 288 | 0.88 | slow wide air streaks |

Width ladder: 1.45 / 2-4 / 7-12 / 17 / 21-33 / 41. Each step is roughly 1.5-2x the last, and brightness falls as
width rises (4 -> 2 -> 0.5). Scroll speeds 0.6, 1.5, 2.25, 4.5, 6 across layers so nothing visibly repeats.

Muzzle cone: 3 extra Beams from the start attachment to points ~41-50 studs ahead, CurveSize -14.77 / +14.77,
widths 6-12 -> 27-53, each rolled a different angle (-135, -30, 90 degrees). They form a spiralling flare that
hides the hard start of the beam at the mouth.

### Sound

Two samples: wind-up at t = 0 (covers the 1.63 s before any VFX) and fire on the first beam frame. Both volume 0.8,
min distance 200 with a custom rolloff: a boss sound heard across the arena. The beam hum is inside the fire sample
(no looped sound to stop).

### Scripting technique

- **Curved homing orbs.** Quadratic bezier from a random start to the head; control point is 40 % of the way along
  the straight line plus a random +-35 stud sideways/vertical offset. Progress advances 4.75 per second on Heartbeat
  and the end point is re-read from the head every frame, so orbs land on the mouth even while the head animates.
- **Head-tracked beam.** Every render frame: aim = head CFrame pitched by 10 degrees, 200 studs out; raycast
  (excluding the debris folder) shortens it to the first hit. The start attachment is parented to the head (moves
  free), the end attachment is parented to Terrain and positioned in world space.
- **Throttled side effects inside the frame loop.** Shake + debris only when 0.1 s has passed since the last one.
- **One-time work inside the loop** (sound, first-contact explosion) guarded by a flag so it uses the first valid
  hit position rather than a guess made before the loop.
- **Phase variants** picked by `NPCStage >= 2`: same code path, different templates.
- **Soft shutdown.** Emitters, beams and lights are disabled, then destroyed 5 s later so live particles finish.

```lua
--!strict
-- Head-tracked channelled beam with a throttled impact tick.
local RunService = game:GetService("RunService")

local MAX_RANGE = 200
local TICK = 0.1

local function runBeam(head: BasePart, endAttachment: Attachment, groundFx: Model, duration: number,
	onTick: (hit: Vector3) -> (), onFirstHit: (hit: Vector3) -> ())

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { workspace:FindFirstChild("Debris") :: Instance }

	local lastTick, started = 0, false
	endAttachment.Parent = workspace.Terrain

	local conn = RunService.RenderStepped:Connect(function()
		local origin = head.Position
		local aim = (head.CFrame * CFrame.Angles(math.rad(10), 0, 0)).LookVector
		local result = workspace:Raycast(origin, aim * MAX_RANGE, params)
		local hit = if result then result.Position else origin + aim * MAX_RANGE

		endAttachment.WorldPosition = hit
		groundFx:PivotTo(CFrame.new(hit))

		if not started then
			started = true
			onFirstHit(hit)
		end
		local now = os.clock()
		if now - lastTick > TICK then
			lastTick = now
			onTick(hit) -- short shake + debris at the hit point
		end
	end)

	task.delay(duration, function()
		conn:Disconnect()
	end)
end
```

```lua
-- Homing streak along a quadratic bezier whose end point is re-sampled every frame.
local function homingOrb(orb: BasePart, from: Vector3, target: BasePart, travelTime: number, bend: number)
	local rng = Random.new()
	local toTarget = target.Position - from
	local control = (CFrame.lookAt(from, target.Position)
		* CFrame.new(rng:NextNumber(-bend, bend), rng:NextNumber(-bend, bend), -toTarget.Magnitude * 0.4)).Position
	local t = 0
	local conn: RBXScriptConnection
	conn = game:GetService("RunService").Heartbeat:Connect(function(dt)
		t = math.min(t + dt / travelTime, 1)
		local goal = target.Position
		local a = from:Lerp(control, t)
		local b = control:Lerp(goal, t)
		orb.CFrame = CFrame.new(a:Lerp(b, t))
		if t >= 1 then conn:Disconnect() end
	end)
end
```

## 7. Why it works / what to steal

1. **Charge longer than the payoff** for big boss attacks: 3.3 s charge + 0.5 s hold for a 2.5 s beam. Put a sound
   and animation-only beat (1.6 s) before any VFX so players get an audio cue first.
2. **Darken the scene during the charge, then overshoot on release.** -0.2 brightness over 3.3 s, +0.1 for 0.15 s,
   neutral 0.15 s later. Time the darken tween so it ends on the release frame (same duration as the charge).
3. **Light the caster from inside** with a shadow-casting PointLight on a bone (range 20, brightness to 5), and pull
   the range to 0 during the last second.
4. **Gathering = things getting smaller toward a point**: aura size 20 -> 2.8, plus 14 bezier streaks arriving in 7
   waves 0.25 s apart, stopping 0.8 s before release. The pause between last orb and shot is the tension.
5. **Fire a muzzle burst 0.5 s before the beam** and switch the charge loop off at the same time. The emptying orb
   is the tell.
6. **Build a beam from 12+ layers on one attachment pair**: width ladder x1.5-2 per step, brightness falling with
   width, at least two Brightness-0 dark layers behind the core, 5 different scroll speeds.
7. **Hide the beam's start** with curved, rolled cone beams (CurveSize +-15, width growing 5x over 45 studs) and
   LockedToPart mouth fire.
8. **Move a looping, non-locked ground rig with the hit point.** Unlocked particles and a 3 s trail leave a burning
   path for free; locked flashes keep the contact point hot.
9. **Rumble by re-firing a 0.11 s shake every 0.1 s at the impact**, 1/4 to 1/5 the intensity of the release shake
   (10 vs 45).
10. **Separate first-contact explosion from the sustained loop.** One 94-emitter burst on the first frame at the real
    hit position, then the cheaper loop.
11. **Disable, then destroy 5 s later.** Never destroy a rig with live particles.
12. **Phase variants via template swap**, not code branches.

### Flaws / anti-patterns

- The chest light rig is never destroyed: after every cast one Attachment + PointLight (range 0, brightness 0) stays
  on the spine bone. Add a timed destroy.
- The follow loop has no guard for the character or `HeadBox` disappearing mid-beam (boss death): it would error
  every frame until the 2.487 s timer disconnects it. Check for ancestry and bail out.
- If the first function errors after the ColorCorrection is created but before the release, the darkened screen
  stays forever (cleanup is only scheduled inside the release branch). Schedule the destroy when the effect is made.
- Ground rig is always world-upright; on walls or slopes the flat rings and scorch do not align to the surface
  normal even though the raycast result has it.
- Uses `tick()` for throttling; `os.clock()` is the correct monotonic clock.
- 66 emitters looping at rates up to 150 /s for 2.5 s, plus 94 burst emitters and 23 at the mouth: heavy on low-end
  devices and there is no quality tier.
- Beams carry leftover `EmitDelay 1.15 / EmitDuration 2.5` attributes that this script never uses (it never runs
  the emit helper on the beam part). Dead configuration left from an earlier version.
- The darken is applied to every client regardless of distance; fine in a boss arena, wrong in an open world.

## Gaps

- The lightning-phase templates (`DragonChargeVFX_Lightning`, `BezierCharge_Lightning` in shared assets, and the
  in-module `LightningGround`) were only skimmed: `LightningGround` shares most emitters with `Ground` and adds
  ~30 lightning flipbook emitters (tex 77782212156657, 16210396279, 12848554034, 78613935618442) and ground-tinted
  rocks (count 25). Not broken down per emitter.
- The generic debris helper (`PartBits`, type "Flame") was not read; values passed are quoted, behaviour is assumed.
- The dragon's animation is not in the extract, so the meaning of 1.633 s and 2.487 s (animation markers) is inferred.
- The bezier orb's `SharedEndBezier` attachment carries a large attribute block for a path/projectile plugin; the
  script ignores it and drives the part itself, so those attributes were not analysed.
