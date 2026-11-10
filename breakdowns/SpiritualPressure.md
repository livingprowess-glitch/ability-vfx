# SpiritualPressure

**What the player sees.** A stronger opponent's presence presses on the local player: the screen desaturates and gains contrast, blurs in a slow pulse, flickers through random colour tints, shakes for seven seconds, and black vertical streaks rain down the screen while the source character is outlined. Category: **screen effect (debuff / intimidation)**. 155 lines, 5 instances, no particles. Everything is local to the victim's client.

Args: `Target` (source character, optional), `Intensity` (I, 0..1 inferred from the formulas), `ReiatsuColor` (outline and aura colour, default white).

## Timeline

| t (s) | What fires | Values at I = 0 -> I = 1 |
|---|---|---|
| 0 | Guard: abort if the colour effect already exists in Lighting | no stacking |
| 0 | Drone sound | Volume 0.12 -> 0.20 |
| 0 -> 0.4 | ColorCorrection tween | Saturation -0.30 -> -0.75; Contrast +0.15 -> +0.45; Brightness 0 -> -0.05 |
| 0 -> 0.4 | Blur tween | Size 0 -> 4 ... 13 |
| 0 -> 7 | Screen shake | Duration 7 s, Intensity 5 -> 34 |
| 0 | Highlight on the source (outline only, 0.85 transparency, occluded depth) + its aura if not already on | removed after 10 s |
| 0 | Streak ScreenGui added | |
| 0.4 -> 7.0 | Per-frame loop (6.6 s) | sine wobble on saturation, contrast (+/-10%) and blur (+/-25% -> 45%), period 6.28 s; tint flicker toward random colours, 0% -> 35% strength, each over 0.1 s; streak spawner |
| 7.0 | Loop stops; outline fades over 0.75 s; aura emitters off (removed 4 s later) | |
| 7.0 -> 7.5 | Colour correction and blur tween back to neutral | 0.5 s, then destroyed |

Total: 7.5 s.

## Camera, screen and lighting: each piece and why

| Effect | Numbers | Why |
|---|---|---|
| Desaturate + contrast | sat -0.3..-0.75, contrast +0.15..+0.45, 0.4 s in | Draining colour while raising contrast is the standard "dread" grade: the world looks harsher and the coloured outline of the source becomes the only saturated thing on screen. 0.4 s is fast enough to feel like a hit, slow enough not to be a flash. |
| Slight darken | brightness up to -0.05 | Just enough to offset the contrast lift on bright maps. |
| Blur | 4-13 px base, breathing +/-25-45% on a 6.3 s sine | Blur limits how far the player can read the fight; the slow breathing reads as dizziness. At I = 1 it swings 7-19 px: unpleasant but still playable. |
| Tint flicker | random BrickColor mixed with white; white share 100% at I = 0 down to 65% at I = 1 | At low intensity there is no tint at all; at high intensity the screen jitters through faint hues. Lerping toward white caps how wrong the colours can get. |
| Shake | 7 s, intensity 5-34 | The only sustained shake in this group; it works because it is the whole point of the effect and every other layer is slow. |
| Outline | 0.85 transparent, depth-occluded | A hint of who is causing it, not a wallhack. |

Everything scales linearly with one Intensity scalar (derived upstream from the power gap), so a slightly stronger foe gives a mild grade and a much stronger one makes the screen hard to read. One scalar, many mapped ranges is the pattern to copy.

## Streak overlay

A hidden ImageLabel template (tex 7216847852, soft vertical streak) is cloned at a rate of about 100 + 400 x I per second (the accumulator advances faster with intensity as well, so the real rate rises more steeply):

| Property | Value |
|---|---|
| Width | 1-3.7% of screen |
| Height | 60-90% of screen |
| Start position | X anywhere; Y from -0.9 to 0.75 |
| Colour / transparency | black, 0.45-0.9 |
| Motion | falls 1.8-2.2 screen heights in 0.3 s while fading to 1 |
| Lifetime | 0.3 s |

Black streaks moving down at about 6.7 screen heights per second read as weight pushing down on the camera. They are UI rather than particles so they stay screen-locked regardless of camera motion and cost nothing in the 3D scene. Steady-state count is rate x 0.3 s: 30 labels at I = 0, about 150 or more at I = 1.

## Scripting technique

- **Singleton by name.** The colour effect is given a fixed name in Lighting and the module returns at once if it exists; on exit it is renamed before its fade so a new instance can start during the 0.5 s tail.
- **Fixed-step accumulator inside Heartbeat.** Delta time is accumulated and spent in 1/60 s steps, so spawn counts do not depend on frame rate.
- **Base + sine wobble**: store the target value, then write `base + sin(t) * base * k` each frame.
- **One cleanup list** holds the highlight and every aura instance; the exit loop handles each by class.

```luau
-- Frame-rate independent spawner
local acc = 0
local function step(dt: number, perSecond: number, spawn: () -> ())
	acc += dt
	local n = math.floor(acc * perSecond)
	acc -= n / perSecond
	for _ = 1, n do spawn() end
end
```

## What to steal

1. Drive a whole screen debuff from one 0..1 scalar with explicit min and max per property.
2. Ease in 0.4 s, hold with slow sine wobble, ease out 0.5 s.
3. Pair desaturation with a saturated cue on the thing that matters.
4. Use UI streaks for screen-space motion.
5. Guard against stacking with a named singleton, and rename before fading out.

**Flaws.** The blur effect is created but never parented, so in the extracted code the blur has no visible effect; it needs `Parent = Lighting` (or the camera). The tint accumulator is never reset, so after the first 0.1 s a new 0.1 s tint tween is created every frame. Up to 150 ImageLabels are created and destroyed per 0.3 s at high intensity; a pool of reused labels would remove that churn. No reduced-motion setting bypasses a 7 s shake.

## Gaps

The shared aura helper and the shake implementation (`ScreenShakeDT`) live in the dispatcher and shared library, outside this group.
