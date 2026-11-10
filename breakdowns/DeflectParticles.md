# DeflectParticles

**What the player sees.** A parry spark: a red-orange star flash with a ring, a spray of sparks that fall under gravity, a small dust kick and a light blink at the contact point. Stronger parries double the light and add large ring layers; a perfect-posture parry adds physical sparks and a mesh shockwave. Category: **hit-react (parry/deflect)**. 103 lines; the main template lives in the shared assets folder (about 30 emitters), the module itself holds a lightning variant and a spark trail part.

Args: `Position`, `NeutralDeflected` (weak/neutral parry), `BluntParry`, `HighPostureParry`, `BaseAttack`, `ArterieActive` (blue recolour), `TsuzuriParry` (lightning add-on).

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | Distance gate | skipped entirely if the camera is more than 200 studs from the position |
| 0 | Clang sound at the position | one of 4 random metal deflect samples; pitch 1.0 for neutral, 1.05 for a real parry; high-posture non-basic parries use one of 3 "big" samples instead; blunt weapons add a blunt sample |
| 0 | Template cloned to the position, light zeroed | cleanup 4 s |
| 0 | Burst: category group (`Attachment` for blades, `Blunt` for blunt) + `Main` group; `HighLevelParry` group added unless neutral | all via EmitCount attributes, no delays |
| 0 -> 0.12 | Light in | Brightness 0 -> 0.9 (blade) or 1.0 (blunt), x2 when not neutral; Range 0 -> 8, 16 when not neutral |
| 0.12 -> 0.22 | Light out | Brightness -> 0, Range -> 4 |
| 0 | High posture only: shared `PhysicsSparks` (colour RGB(255, 54, 19), or blue) + `HighPostureHit` mesh shockwave (see `_small_B.md`) | |
| 0 | Lightning variant only: 4 extra emitters + zap sound | |
| 4.0 | Destroyed | longest particle is 1.2 s |

Visible length: about 0.35 s for the flash, 1.0-1.2 s for falling sparks.

## Camera, screen and lighting

One PointLight, template colour #ff8945 (white for blunt), blinked with an asymmetric envelope: 0.12 s up, 0.1 s down. Why: a 0.22 s blink is two to three animation frames at combat pace, long enough to tint nearby characters and floor, short enough not to read as a lamp. Range doubles (8 -> 16) with parry quality, so quality is readable from the size of the lit area even when the sprites are hidden behind a body. No shake here: the dispatcher's hit handling owns shake, which keeps a parry spark reusable.

## Particle stack (shared template)

Three tiers selected by script: **Categories** (weapon type), **Main** (always), **HighLevelParry** (non-neutral only). Inside Main the emitters sit in sub-attachments `Shared`, `Dust` (4.4 studs below, at floor height) and `Sparks`.

| Role | Emitters | Texture | Count | Lifetime (s) | Motion | Size | Notes |
|---|---|---|---|---|---|---|---|
| Core flash | Hit2, Hit1 | 1021559161, 2058077944 | 1 each | 0.15, 0.34 | speed 0, locked to part | 0 -> 6.1, 0 -> 7.9 | Hit1 spins at 2500 deg/s; transparency never below 0.59, so it is a soft bloom, not a white card |
| Star / cross | `1`, `3` | 99112674085090 | 1 each | 0.15, 0.3-0.5 | speed 0 | 0.68 -> 4.6 -> 0.68; spike to 7.9 at 20% then 0 | Brightness 45; Squash flips +3/-3 four times in 0.15 s so the star flickers between horizontal and vertical streaks |
| Horizontal line | MiddleLine | 7994629137 | 1 | 0.22 | speed 0 | 0 -> 8.7 @50% -> 0 | Squash -1.35: a thin anamorphic streak, Brightness 15 |
| Rings | ShockwaveDark, Shockwave, Shockwave3, Outer2 | 17110328995, 17110338511, 8187306950, 17110297269 | 1, 1, 1, 3 | 0.65, 0.24, 0.15, 0.4-0.85 | speed 0 | 0 -> 4.1-7 with 70% of growth in the first 15% | random rotation; three ring speeds give a "pop then linger" |
| Gravity sparks | ForwardsSpark, ForwardsSparkDown | 134531274 | 8 each | 0.4-1.0 | speed 10-30, accel -50 / -15, drag 3 / 6, spread 90x60 | 0.12-0.19 -> 0 | LightEmission 10, Brightness 10 |
| Flutter sparks | FlutterSparks, spark | 12486978769 (4x4 ping-pong), 15409607001 (2x2 random) | 12, 11 | 0.2-1.2, 0.5-0.8 | speed 3-13 / 10-35, accel -2.5 / -12, velocity-parallel | 1.3 -> 0, 0.9 -> 0 | Brightness 150; Squash oscillates so each spark twinkles |
| Texture sparks | Sparks group (5 emitters) | 14703705841, 15500519203, 12398274584, 3052949762, 14169614137 | 11, 2, 4, 1, 11 | 0.125-0.5 | speed 0-25, inward shape | 0.9-6.5 | dark red (#640a03) at Brightness 150: saturated without clipping to white |
| Dust | Dust1, Dust, Bits_1 | 7216855238, 15612970009, 15740276373 | 13, 12, 12 | 0.4-1.0 | Back, speed 5-40, drag 5-7 | 3; 0.2 -> 4.3; specks 0.13 | transparency 0.89-0.96: barely there |
| Weapon category | 2 emitters per type | blade: 17110317927, 7216856402; blunt: 1084999891 (grey), 7216856402 | 1 each | 0.24-0.35 | speed 0 | blade 1 -> 5.25; blunt 1 -> 8.1 | blunt reads duller and wider |
| High-level rings | Shockwave, Shockwave2, Outer | 14837899287, 12043778355, 17110279814 | 3 each | 0.07-0.16, 0.4-0.82 | VelocityPerpendicular, speed ~0 | 0 -> 9-12 | twice the base radius |

Why it works: about 100 particles in total, but 80% die within 0.35 s. All flash layers have speed 0 and `LockedToPart`, so the impact point is unambiguous; only sparks and dust travel. Dark-red base colours with Brightness 150 is the house trick for hot sparks that stay red instead of bleaching.

**Lightning variant** (module child): Bolts 7 (tex 6741905134, 0.15 s, 19-key flicker transparency), Core 1 (tex 867619398, squash 0.1), Lightning1 2 (tex 11372187376, 4x4 flipbook, Brightness 13), Shockwave 3 (tex 14837899287, 0 -> 12.3), all #ffff7f. Speed 50-200 with Drag 100: particles jump out about 1 stud and stop dead, which is how to draw a static bolt shape with a moving emitter.

## Scripting technique

- **One template, tiered groups.** Quality is chosen by which attachments get `EmitParticles`, not by separate assets.
- **Recolour with an opt-out tag.** For the blue variant every emitter under `Main` gets a flat RGB(0, 170, 255) sequence unless tagged `DontColor` (white cores stay white).
- **Light envelope through the dispatcher** (`LightFlash` with in/out times and property tables) rather than local tweens.
- **Random sample + pitch tier**: 4 clang variants, +5% pitch on a clean parry.

```luau
local function flashLight(light: PointLight, peakBrightness: number, peakRange: number)
	local TweenService = game:GetService("TweenService")
	light.Brightness, light.Range = 0, 0
	local up = TweenService:Create(light, TweenInfo.new(0.12), { Brightness = peakBrightness, Range = peakRange })
	up.Completed:Once(function()
		TweenService:Create(light, TweenInfo.new(0.1), { Brightness = 0, Range = peakRange * 0.5 }):Play()
	end)
	up:Play()
end
```

## What to steal

1. Distance-gate hit sparks (200 studs) before cloning anything.
2. Scale light range and brightness (x2) with hit quality; keep the same sprites.
3. Flash layers: speed 0, locked, 0.15-0.35 s, size curve that reaches 70% in the first 15% of life.
4. Sparks: two gravity tiers (accel -15 and -50) so some arc and some drop.
5. Tag white layers `DontColor` so recolours keep a hot core.
6. Blunt vs blade is two emitters and a light colour, not a second effect.

**Flaws.** A raycast is performed before the clone is positioned and its result is discarded. `Light.Range` ends at 4 with Brightness 0 and the light stays alive for 4 s. Blue recolour replaces gradients with a flat colour, losing the red-to-orange ramps.
