# SpawnSenkaimon

**What the player sees.** A sliding-door gate fades into existence, its two doors slide apart to reveal a glowing doorway breathing mist, it stays open for a set time, the doors shut, and the frame fades away with a small flash. Category: **environment / cutscene prop (portal)**. 170 lines; the gate model is a shared asset (2 SpotLights, 2 smoke emitters, 1 close flash), the module holds only the open and close sounds.

Args: `CFrame`, `Duration` (open time, default 5 s).

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | Gate cloned; every part and Texture set fully transparent (original values remembered); lights enabled at Brightness 0; smoke off | hard cleanup 10 s (see flaws) |
| 0 | Pivot to `CFrame` rotated 90 degrees in yaw | model was authored side-on |
| 0 | Open sound on the gate | snd 5162851723 |
| 0 -> 0.5 | Fade in: frame and doors tween to their stored transparency | 0.5 s; inner gate parts are skipped (they pop in at 0.5 s when stored values are re-applied) |
| 0.75 | Smoke emitters on; doors slide | each door part +/-2.5 studs along local Z over 0.5 s (5 stud opening) |
| 0.75 -> 1.75 | Both SpotLights | Brightness 0 -> 0.75 over 1 s |
| 1.25 | Fully open | hold `Duration` (default 5 s) |
| 1.25 + D | Collisions off, smoke off, doors close | 0.35 s (30% faster than opening); lights 0.75 -> 0 over 1 s |
| 1.6 + D | Doorway parts hidden instantly; 1 close-flash particle; close sound | flash: tex 7029770407, 0.175 s, size 0 -> 3.85, locked, Brightness 2; snd 9125402735 at 2.5x pitch, Volume 1.5 |
| 1.6 + D -> 2.1 + D | Everything fades out | 0.5 s |
| 5.6 + D | Destroyed | 4 s tail for sound and smoke |

Total with default duration: about 10.6 s.

## Camera, screen and lighting

Two SpotLights (Angle 180, facing out of each side of the doorway) ramp 0 -> 0.75 over 1 s, twice as long as the door slide (0.5 s). Why: the light keeps growing after the doors stop, which reads as the space beyond "warming up" and stops the open from ending abruptly. On close the same 1 s fade outlasts the 0.35 s door slam, so light spills through the closing gap until the last frame. Brightness 0.75 is low on purpose: it tints the floor and the people walking through without flaring.

## Particle stack

| Role | Texture | Rate | Lifetime | Motion | Size | Transparency |
|---|---|---|---|---|---|---|
| Thin haze (`Smoky`) | 10180479311 | 10/s | 2-4 s | speed -5..5 (drifts both ways), spread 35 | 5 | 1 -> 0.95 -> 1 |
| Volumetric mist (`ParticleSmoke`) | 13049182941 (4x4, 2 fps) | 18/s | 2-4 s | same | 15 | 1 -> 0.963 -> 1 |
| Close flash | 7029770407 | 1 | 0.175 s | static, VelocityPerpendicular | 0 -> 3.85 | 0.86 -> 1 |

Mist peaks at 5% opacity with sprites 15 studs wide: about 55 overlapping sprites at steady state build a soft volume with no visible card edges. Negative-to-positive speed makes the fog breathe in and out of the doorway instead of blowing one way.

## Scripting technique

- **Fade in by remembering transparency.** Record every part and Texture's authored transparency in a table, set all to 1, tween back. This works for any prop without authoring a second "hidden" version.
- **Door motion as a relative CFrame per part**, tweened, then written again after the tween time so the final pose is exact even if a tween was dropped.
- **Asymmetric open and close**: 0.5 s open, 0.35 s close.
- **Sequenced with waits in one thread**: 0.75 (fade + beat), 0.5 (doors), D (hold), 0.35 (close), 4 (tail).

```luau
local TweenService = game:GetService("TweenService")

local function fadeInModel(model: Model, seconds: number): { [Instance]: number }
	local original = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Texture") or d:IsA("Decal") then
			original[d] = d.Transparency
			d.Transparency = 1
			TweenService:Create(d, TweenInfo.new(seconds), { Transparency = original[d] }):Play()
		end
	end
	return original
end
```

## What to steal

1. Leave a 0.25 s beat between "prop has appeared" and "prop starts moving".
2. Light ramp = 2x the door time; let it trail the mechanical motion.
3. Close faster than you open (0.35 vs 0.5 s) and cover the removal of the interior with a single 0.175 s flash plus a pitched-up sound.
4. Portal fog: 5% peak opacity, very large sprites, bidirectional speed.
5. Turn collisions off before the closing animation, not after.

**Flaws.** The gate is given a 10 s debris timer at spawn, but the full sequence takes 5.6 s + Duration, so with the default 5 s it is destroyed about 0.6 s before its own fade-out ends and any Duration above about 4.4 s is cut short; the timer should be derived from Duration. The inner gate pops in at 0.5 s instead of fading. Door tweens run per part rather than on a welded root.
