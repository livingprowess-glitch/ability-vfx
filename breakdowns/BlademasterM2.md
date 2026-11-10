# BlademasterM2

**What the player sees.** A heavy lunge attack: the character flashes dark red twice, leaves a row of red afterimages, kicks a dust plume backwards off the floor and gets a wind streak on the leading arm. Category: **dash / melee startup** (script-only orchestration of shared effects, 84 lines, 12 instances, 7 emitters, no meshes).

Args: `Character`, `Speed` (animation speed multiplier, scales the afterimage cadence).

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | Swing whoosh on the root part | snd 6776044661 (sledgehammer swing), PlaybackSpeed 1.9, Volume 0.7 |
| 0 | Shared `PunchWind` on the left arm | dur 0.5 s, start transparency 0.8 |
| 0 | `DustBack` part cloned at root CFrame offset (0, -2.8, 0), all 7 emitters burst | debris after 2 s |
| 0 | Highlight pulse 1 fades in | fill + outline transparency 1 -> 0 over 0.15 s |
| 0.15 | Pulse 1 fades out | 0 -> 1 over 0.15 s |
| 0.30 | Pulse 2 in, 0.45 out | same values; highlight removed 3 s later |
| 0 -> 0.7/Speed | Afterimages: `7/Speed` clones, one every `0.1/Speed` s | each `CharacterClone` lives 0.05 s, colour RGB(170, 0, 0) |
| 0 | `UpdatingVelocity` | 60 studs/s for 0.2 s (12 studs of travel) |
| 2.0 | Dust part destroyed | |

Total read: about 0.7 s of action at Speed 1, 2 s until the last dust sprite is gone.

## Camera, screen and lighting

No shake, FOV or post effect. The only "lighting" is the **Highlight** (DepthMode Occluded, fill RGB(31, 0, 0), outline RGB(125, 0, 0)) pulsed twice, 0.15 s in and 0.15 s out. Why: a 0.6 s double blink is a telegraph the defender can read at any camera distance without covering the animation, and using a dark fill instead of white keeps the silhouette readable against the bright dust. Occluded depth mode stops the cue leaking through walls.

## Particle stack (DustBack, one attachment, 2.8 studs below the root = floor level)

All emit toward `Back` so the plume leaves opposite to the travel direction; that contrast in direction is what sells the launch.

| Role | Emitter | Texture | Count | Lifetime | Speed / Drag / Accel | Size | Transparency | Colour / light |
|---|---|---|---|---|---|---|---|---|
| Debris specks | Bits | 972187391 (speck) | 14 | 0.5-1.4 | 10-30, drag 5, accel (0,-5,0), spread 15-50 | 0.125 -> 0 | opaque | black, LE 0.4, ZOffset 2.2 |
| Long dust | Dust | 14683477626 (4x4 flipbook, random start, one-shot) | 5 | 0.85-4.2 | 13.5, drag 2 | 2.1 -> 5.2 | 0.29 -> 0.72 @17% -> 0.94 @40% -> 1 | #ded0cd, LE 0.75, Brightness 0.1 |
| Fast puffs | Dust2 | 14851677797 (8x8) | 15 | 0.24-1.2 | 25, drag 7 | 2.1 -> 5.2 | 1 -> 0.19 @50% -> 1 | same |
| Mid puffs | Dust3 | 12306158846 (8x8) | 8 | 0.34-1.7 | 0-33.6, drag 5.3 | 2.1 -> 5.2 | same bell | same |
| Thin mist | Mist | 11867465395 (4x4, 17 fps, TimeScale 0.75) | 5 | 0.47-1.7 | 12.7-36.6, drag 5.3 | 0 -> 4.85 | 0.96 -> 0.75 -> 0.76 | #d1d1d1, LE 0.9 |
| Dark core smoke | SmokB2 / SmokB3 | 14148906175 / 14398614668 | 4 / 2 | 0.83-0.96 / 1.42 | 17-34, drag 5 | 0.4 -> 2.5-2.9 (ease-out curve) | 0 -> 0.72 -> 1 / 0.85 -> 1 | grey to black |

Why this stack works: three puff emitters share the size curve (2.1 -> 5.2) but differ in speed (13, 25, 0-34) and drag (2, 7, 5.3), so one burst produces a plume with a fast leading edge and a slow tail instead of one blob. High drag (5-7) with high launch speed is the house recipe for "burst then hang". Brightness 0.1 keeps dust from glowing; the black `Bits` on ZOffset 2.2 give contrast in front of the pale smoke.

## Sound

One swing sample pitched to 1.9x. Why: pitching a heavy "sledgehammer" whoosh up shortens it to fit the 0.2 s dash and makes it sharper without needing a new asset.

## Scripting technique

The module owns almost no visuals of its own. It composes four dispatcher effects (`PunchWind`, `Tween`, `CharacterClone`, `UpdatingVelocity`) and one local dust burst. Two `task.spawn` threads run the highlight pulse and the afterimage loop so neither blocks the other.

```luau
-- Afterimage cadence that tracks animation speed
local function afterimages(character: Model, speed: number, fire: (any) -> ())
	task.spawn(function()
		for _ = 1, math.floor(7 / speed) do
			fire({ Type = "CharacterClone", model = character, dur = 0.05, color = Color3.fromRGB(170, 0, 0) })
			task.wait(0.1 / speed)
		end
	end)
end
```

## What to steal

1. Scale every loop interval by the animation speed argument (`0.1 / Speed`, `7 / Speed`) so VFX stay locked to sped-up or slowed animations.
2. Telegraph with a double highlight blink: 0.15 s in, 0.15 s out, twice.
3. Dust for a launch: 7 emitters, one burst, emitted opposite to motion, 2.8 studs below the root, drag 5-7, lifetimes spread from 0.24 to 4.2 s.
4. Afterimages should be short (0.05 s) and frequent (10 per second); long-lived clones smear the pose.

**Flaws.** The dust is placed at a fixed -2.8 offset with no ground raycast (a raycast params object is created and never used), so it floats on slopes and in the air. The left arm is hard-coded. No `CanPlayEffect` distance check.
