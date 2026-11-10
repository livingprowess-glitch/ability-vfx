# 360Gelum

Ice ground burst around a point: a 360 degree frost detonation with shards, cracks, mist and a slow smoke tail.
Pure particle effect (91 emitters, no meshes, no beams, no lights) on one invisible 70 x 1 x 70 plate.

## 1. What the player sees

A wind-up sound plays, then after a speed-scaled delay the ground under the target point erupts: a blue-white flash
and star, ice shards and impact streaks radiating outward up to tens of studs, a frozen crack decal on the floor,
then mist and grey smoke that hang for several seconds. Category: **slam / AoE (ground burst)**.

## 2. Timeline

`Fire(ctx, {Position: Vector3, Speed: number})`. `Speed` is the animation speed multiplier; `T0 = 0.88 / Speed`.

| t (s) | what fires | values |
|---|---|---|
| 0 | Clone plate `Bubble`, anchor, place at `Position + (0, plate.Size.Y + 0.01, 0)` = 1.01 studs above the given point | parent `workspace.Debris`, destroy at t = 5 |
| 0 | Sound `Startup` at plate position | snd 3744390794, vol 1 |
| T0 (0.88 at Speed 1) | Sound `Ice1stSkill` | snd 3518139865, vol 1 |
| T0 | Screen shake at plate position | Duration 0.25, Intensity 35, Range 90 |
| T0 | Emit all 91 emitters (EmitCount attribute each; about 500 particles total) | see section 5 |
| T0 | Every emitter forced `Enabled = false`; any PointLight tweened to Brightness 0 / Range 0 over 0.35 s | no light exists in this template (dead branch) |
| T0 + 0.032 | `Wind` ground swirl, 5 particles | EmitDelay 0.032 |
| T0 + 0.07 | `Lines` set 1, 15 radial streaks | EmitDelay 0.07 |
| T0 + 0.19 | `Lines` set 2, 15 radial streaks (faster, larger) | EmitDelay 0.19 |
| T0 + ~0.2 | Core flash, stars, impact streaks are gone (lifetimes 0.03-0.22 s) | |
| T0 + ~1.3 | Floor cracks faded (lifetime 1.23 s) | |
| T0 + 2-3 | Mist / ice smoke gone | lifetimes up to 2.5-3.3 s |
| 5.0 | Plate destroyed | grey smoke with lifetimes up to 13 s is cut here |

Total: 5.0 s of object life; visible action is about 0.88 s of anticipation (sound only) + 0.25 s of impact + 2-3 s
of residue.

Why 0.88 / Speed: the burst must land on the animation's contact frame, so the delay is divided by the same speed
multiplier the animation uses (inferred from the parameter name and the same pattern in sibling modules).

## 3. Camera, screen and lighting

- **Shake** only: Intensity 35, 0.25 s, Range 90 studs. The helper converts Intensity to a camera-shaker magnitude of
  `Intensity * 0.05` = 1.75, roughness 9, fade-in 0.02 s, position influence 0.55 studs, rotation influence 0.18
  per axis, and starts the fade-out after Duration. It only plays if the local character is within Range of the point.
  Why: short and medium (35 is mid-scale; hits in this batch use 15-100), matching a single burst, and the 90 stud
  range is larger than the 70 stud plate so everyone inside the effect feels it.
- No flash, FOV, blur or colour correction. No lights: the script contains a light fade (0.35 s to zero) that is
  inherited from a template and does nothing here. Brightness comes entirely from emitter Brightness (up to 155).

## 4. Mesh VFX

None. The floor "decals" are flat particles (Orientation VelocityPerpendicular, Speed ~0.003) instead of meshes.

## 5. Particle stack

The plate holds: one attachment pitched 90 degrees (radial plane emitters), one flat attachment (floor layer), a
`Slam` attachment (ice core and shock rings), two offset attachments, and loose emitters on the plate itself (these
emit from the 70 x 70 surface, so they fill the whole area instead of a point). All emitters `Enabled = false`,
all fire by `Emit(EmitCount)`. Colour is one family: saturated blue `#3c9aff / #4174ff / #5482ff` with lighter
`#80b3ff / #a1b5ff` and a few black or grey layers for contrast.

### 5a. Core flash and stars (life 0.03-0.2 s)

| name | tex | N | life | size | notes |
|---|---|---|---|---|---|
| star | 17613731084 | 1 | 0.138 | 0 -> 99 at 10% -> 29 at 40% -> 0 | Br 25, LE 0.35, the biggest sprite; spike then collapse = impact frame |
| hitstuff (flare) | 17613731084 | 1 | 0.056 | 0 -> 75 -> 0 | Br 66, RotSpeed 237, ZOffset 3; a 3-frame pop in front of everything |
| Flash | 114830953709683 | 1 | 0.064-0.096 | 54 -> 8 | Br 16, RotSpeed 188-500, shrinks instead of grows |
| FastShock | 113632977071673 | 1 | 0.15 | 0 -> 66 | LE 1, ZOffset 4.2, opaque to 16% then fades |
| Imp | 11820076505 | 1 | 0.05-0.1 (TimeScale 0.55) | 0 -> 85 | Br 0, LE 0: a dark ring under the glow for value contrast |
| spark x2 | 75107866161208, 17143191793 | 1, 2 | 0.19, 0.15 | 0 -> 46, 0 -> 35 | Br 100, 4x4 flipbook one-shot |
| wave1 / wave2Cresc | 123132013842454, 13776019823 | 1, 2 | 0.13, 0.15 | 0 -> 44, 0 -> 94 (+-40) | flat rings, LE 1 |
| quicksw | 82623418759453 | 2 | 0.036-0.05 | 0 -> 50 (+-16) | 2-frame white-blue slash ring |
| glowflareray | 12105193694 | 1 | 0.2 | 0 -> 49 | transparency never below 0.89: a soft bloom only |

Why: every core sprite lives under 0.2 s and reaches most of its size in the first 10-20% of life (size curves are
ease-out with 11-12 keys). The read is "instant full-size, then gone", which is what sells impact. One dark sprite
(`Imp`, Br 0) sits under the additive ones so the flash has an edge on bright floors.

### 5b. Radial impact streaks (life 0.04-0.37 s, the "360" read)

| name | tex | N | life | speed | drag | size | notes |
|---|---|---|---|---|---|---|---|
| Impact x3 | 136618555123912, 116792941554183, 119562984853238 | 5 each | 0.036-0.219 | 26-780 / 36-1081 | 55.5 | 14.5 or 20.1 constant | VelocityParallel, Squash 0 -> 0.86, spread 360 |
| Ice | 112142573495201 | 5 | 0.061-0.365 | 16-468 | 33.3 | 14.5 | LE -1 (darkens), VelocityParallel |
| hitstuff | 113824402329464 | 5 | 0.136-0.204 | 413-724 | 13.2 | 0 -> 7.8 -> 2 | Squash 1.69 -> 0.9 (stretched), ZOffset 5 |
| Lines x2 | 14447680035 | 15 + 15 | 1.1 (TimeScale 0.75) | 305 / 425 | 31.6 | 9.7 -> 0 / 11.6 -> 0 | EmitDelay 0.07 and 0.19, Acceleration +Y 2687 / 4955 |
| lineBurst1 / f1 | 15396412739 | 10 / 25 | 0.4-0.6 | 159-244 / 98-147 | 7 / 4 | 30 -> 17 / 23 | spread 30-180 |
| 1 | 8708744804 | 5 | 0.08-0.30 | 0.8-264 | 12.3 | 0 -> 13 -> 7 | Squash to 3 |

Why: very high speed (400-1000 studs/s) with very high drag (13-55) means each streak covers most of its distance
in the first frames and then stops dead. With drag 55 and speed 780 the travel is about 780/55 = 14 studs; with drag
13 and speed 720 about 55 studs. That gives a burst with a hard radius instead of particles drifting forever.
VelocityParallel + Squash makes each sprite a streak aligned to its travel.

### 5c. Ice shards and debris (life 0.4-2.1 s)

| name | tex | N | life | speed | accel | size | notes |
|---|---|---|---|---|---|---|---|
| glassshards x5 | 13190013375 (8x8), 93873263123174 (2x2), 135279519844175 (4x4), 98543385765458 (8x8) | 3, 4, 2, 12, 3 | 0.4-1.6 | 199-516 | +Z 164-301 (local) | 7.3 -> 0, 2.5 -> 0, 0 -> 10.3 -> 0 | Drag 8, spread 90, LockedToPart, Br 3-155, random flipbook start, PingPong |
| breakingice x2 | 16879575363 (8x8) | 6, 6 | 0.23-1.35 | 15-130 | -Y 100-109 | 0 -> 2.4 -> 0 | Sphere shape, VelocityParallel; second one colours white -> cyan -> blue over life |
| rock | 74595374914087 | 6 | 0.45-2.1 | 81-269 | -Y 119 | 0 -> 0.8 -> 0 | dark `#1b3a7d`, spread 45: small dark chips |
| Texture | 124283109946757 (8x8) | 5 | 0.17-1.03 | 10-302 | -Y 325 | 3 -> 0 | Br 60, RotSpeed +-1046: fast tumbling chunks |
| Bits_small | 1084962479 | 15 | 0.4-1.7 | 40-80 | +Y 5 | 0.44 -> 0 | tiny glints |
| Debree | 72074035892695 (4x4) | 12 | 0.7-1.0 | 11-219 | | 8.2 -> 9.0 | Cylinder shape, LockedToPart |
| Dots / dots / Dots1 / Spec / specs / Extra / Multiple Specs x2 | 119898394612689, 112529870454942, 8511527728, 127186152406798, 16010223310, 82186191180404, 127693397123149, 93378976449975 | 7, 7, 6, 3, 3, 5, 5, 5 | 0.2-2.0 | 4-190 | | 2-9 peak | Br 15-55 sparkle layer |

Why: three size classes (7-10 stud shards, 2-3 stud chips, under 1 stud glints) give depth; gravity on the chips
(-100 to -325) but not on the big shards keeps big shapes readable while small ones fall. Brightness 155 on the
main shard makes it bloom white-blue against the darker crack layer.

### 5d. Floor layer (flat, Orientation VelocityPerpendicular, Speed about 0)

| name | tex | N | life | size | notes |
|---|---|---|---|---|---|
| Crack x3 | 133269519579916, 137267351088495, 108673223926595 | 1 each | 1.229 | 43.9 constant | transparency starts at 0.76 and fades to 1; one Br 0 (dark), two blue fading to black |
| Crack (Slam) x2 | 117282663792477, 77432116870203 | 1 each | 0.6-1.5 | 5.6 -> 33.5 / 53.1 | fade in to opaque at 30-70% then out by 80% |
| ray x2 (black) | 130059559798135, 131634568799134 | 3, 3 | 0.03-0.22 | 0 -> 32 / 38 | colour black, Br 0, ZOffset -1: dark radial shadow |
| Shocks x2 | 130336629359829 | 2, 2 | 0.14-0.28 (TimeScale 0.7) | 0 -> 150 | one additive grey, one Br 0 dark; the widest element (150 studs) |
| Shock (black) | 99893018273288 | 2 | 0.29-0.74 | 2 -> 63 | black ring |
| Shock / HolyShmokesDude x2 / Chromatic Shards 2 / Bubble / ICe / Breaking Tower | 105272331556576, 89402931822900, 74726543736458, 12401154143, 138697826452683, 134651797354136, 118641475728602 | 2, 2, 1, 1, 1, 1, 4 | 0.2-2.6 | grow to 25-96 | slow frost rings, transparency 0.6-0.85 minimum |
| C | 87376259525801 (4x4) | 3 | 0.45-1.8 | 0 -> 52 | LE -0.5, Squash 0.2 |
| Flare1 x2 | 85533079795675, 123504676961898 | 1, 1 | 1.0, 0.65 | 0 -> 41 / 84 | faint (transparency >= 0.79) lingering glow |

Why: a dark ring and a bright ring of the same texture are stacked (`Shocks` Br 0 + `Shocks` LE 1). The dark copy
gives the ring an outline on bright ground, the additive copy gives it glow on dark ground. The crack sprites use a
constant size and long life so the ground stays "marked" after the flash; they start at 0.76 transparency so they
do not compete with the flash.

### 5e. Mist and smoke (residue)

| name | tex | N | life | speed | drag | size | transparency |
|---|---|---|---|---|---|---|---|
| IceDust | 11871320339 (4x4) | 55 | 0.3-1.2 | 3-431 | 13 | 17.3 | 0.96 at best: 55 nearly invisible sheets that add up to haze |
| Mist | 14919880888 (4x4) | 45 | 0.25-1.2 | 63-118 | 10 | to 15 (+-15) | 0 -> 0.82 at 47% -> 1 |
| Smoke | 10180479311 | 35 | 0.3-2.1 | 38-131 | 12 | 0 -> 16 | 0 -> 0.62 at 20% -> 1, blue to white |
| cloud1 | 15394815693 (4x4) | 25 | 1.2-1.6 | 86-159 | 6 | 17.4 | Br 0, LE 0.85 |
| Impact (puffs) | 13897072411 | 25 | 0.1-0.175 | 0 | | 0 -> 14.9 -> 0 | |
| IceSmoke2 / smoke | 134776069006661 | 3, 2 | 0.5-2.5 | 41-221 | 7-8 | 17-24 | 0 -> 0.85 at 20% |
| IceSmoke_Bottom | 10180479311 | 2 | 1-3 | 0 | | 0 -> 12.4 | Disc shape |
| SmokeUpper | 8315447357 | 2 | 3.26 | 0-24 | 1.4 | 0 -> 13 | FacingCameraWorldUp |
| Smokes (ground colour) | 85609163701338 | 3 | 0.33-1.18 | 48-62 | 3.1 | 0 -> 14 | grey, attrs `UseGroundColor` |
| Smoke / Smoke1 x8 | 8527116276, 80665320442407, 140624716594147, 104565188420017, 78057788398317, 72898490899294, 15415212938 | 2-4 each (21 total) | 1.1-13.3 | 18-72 | 1.1-3 | 0 -> 13-40 | grey `#5b5b5b`, LE 0.3, min transparency 0.4-0.7, attr `UseCastColor` |

Why: the residue is the cheapest way to make an AoE feel large: high counts (25-55) of big, mostly transparent
sprites with strong drag (10-13) so they rush out and then hang. The grey smoke set is tagged for ground-colour
tinting (`UseGroundColor`, `UseCastColor`) but this script never applies it, so it stays neutral grey.

House numbers in this module: flash layers N = 1-2, streak layers N = 5, shard layers N = 3-12, haze N = 25-55;
ZOffset 2-5 for anything that must sit in front, -1 for dark underlays.

## 6. Beams / trails

None.

## 7. Sound

| t | sound | id | notes |
|---|---|---|---|
| 0 | Startup | 3744390794 | wind-up, played at the plate position (3D), default speed |
| T0 | Ice1stSkill | 3518139865 | impact, same position |

The wind-up sound is the only anticipation: there is no visual telegraph for 0.88 s. No pitch randomisation.

## 8. Scripting technique

- Position only: the effect is world-anchored at the point the server passed. It does not follow a character.
- No raycast: the caller is trusted to pass a ground point; the plate is lifted by its own height + 0.01 studs so
  flat sprites do not z-fight the floor.
- One clone, one emit pass, one timed destroy. `Enabled = false` is set on every emitter right after the emit pass,
  which also cancels the 0.1 s `EmitDuration` stream on the one emitter that asks for it (it still gets its burst).
- Fractional EmitCount values (3.105, 4.346, 12.418) are leftovers of a count-scaling pass; `Emit` truncates them
  (inferred).

Generic version of the pattern (delayed, speed-synced ground burst):

```lua
--!strict
local Debris = game:GetService("Debris")

local function emitAll(root: Instance)
	for _, inst in root:GetDescendants() do
		if inst:IsA("ParticleEmitter") then
			local count = math.floor(inst:GetAttribute("EmitCount") or 1)
			local delaySeconds = inst:GetAttribute("EmitDelay") or 0
			if delaySeconds > 0 then
				task.delay(delaySeconds, function()
					inst:Emit(count)
				end)
			else
				inst:Emit(count)
			end
		end
	end
end

local function groundBurst(template: BasePart, groundPoint: Vector3, animSpeed: number, contactTime: number)
	local plate = template:Clone()
	plate.Anchored = true
	plate.CFrame = CFrame.new(groundPoint + Vector3.new(0, plate.Size.Y + 0.01, 0))
	plate.Parent = workspace
	Debris:AddItem(plate, 5)

	-- anticipation cue now, burst on the animation's contact frame
	task.delay(contactTime / animSpeed, function()
		if plate.Parent then
			emitAll(plate)
		end
	end)
end
```

## 9. Why it works / what to steal

- Hard radius from speed/drag pairs (travel is roughly speed / drag): 14 studs for the inner streak ring, 55 for the
  outer one, 150 stud flat ring on top. Three nested radii read as one expanding burst.
- Dark + additive duplicates of rings and rays so the effect reads on any floor colour.
- Emitters placed directly on a 70 x 70 plate spread mist across the whole area for free.
- Two delayed line bursts (0.07, 0.19 s) give a second and third beat after the main flash without any script.

Flaws:
- 0.88 s with sound only and no ground telegraph; a faint growing ring during the wait would warn targets.
- Smoke lifetimes up to 13 s inside a 5 s cleanup: particles pop out of existence. Either extend the cleanup or cap
  lifetime at about 4 s.
- Dead code (light fade, unused raycast params) and unused ground-colour attributes.
- 91 emitters and about 500 particles for a single hit with no distance cull.

## 10. Rules

1. Sync the burst to the animation: `delay = contactTime / animSpeed`, and play the wind-up sound at t = 0.
2. Core flash sprites: N = 1-2, lifetime 0.05-0.2 s, size reaches peak by 10-20% of life.
3. For a bounded radial burst use speed 400-1000 with drag 13-55; plan the radius as speed / drag.
4. Stack one Brightness 0 (or black) copy under each additive ring or ray.
5. Floor marks: constant size, lifetime about 1.2 s, start at 0.75 transparency so they sit under the flash.
6. Haze: 25-55 particles, minimum transparency 0.6-0.96, drag 10+, on a plate-sized emitter surface.
7. Lift flat ground sprites at least 0.01 studs above the floor and use ZOffset -1 for underlays, 2-5 for flashes.
8. Cleanup time must be >= the longest lifetime plus the longest EmitDelay.

Anti-patterns seen:
- Lifetime (13.3 s) longer than the object's life (5 s).
- Copy-pasted light fade with no light in the template.
- Ground-colour attributes authored but never driven by the script.
- No distance check before spawning 91 emitters.

## Gaps

- Whether the caller raycasts the position to the ground is not in this module.
- Texture contents are not visible in the extract; roles above are inferred from names, sizes and orientation.
