# Camera, screen and lighting techniques

Every camera, screen-space and lighting technique the effect system uses, with the measured distribution of
values across the 217 effect modules (plus the weapon heavy-attack definitions that call the same helpers),
which kinds of ability get which intensity, when it fires relative to the hit, and why. Mechanics of each
utility are in `utilities.md` §11; this file is about the numbers. `(inferred)` marks reasons the code does not
prove.

Contents: 1 Budget overview · 2 Screen shake · 3 FOV · 4 Blur · 5 Colour correction flashes · 6 Full-screen
colour flash · 7 Long white-out (bloom + exposure) · 8 Screen-edge flash · 9 Screen particles · 10 Highlights ·
11 Point lights · 12 Lighting and atmosphere swaps · 13 Cutscene camera · 14 Timing relative to the hit ·
15 Lookup table · 16 Rules · Gaps

---

## 1. Budget overview

Share of the 217 effect modules that use each technique at least once:

| Technique | Modules | Share |
|---|---|---|
| Screen shake (any route) | 95 | 44% |
| Point light in the template | 43 | 20% |
| Point light tweened by script | ~35 | 16% |
| Highlight (template or runtime) | 32 | 15% |
| Contrast flash (impact frame) | 29 | 13% |
| Full-screen colour flash | 16 | 7% |
| Colour correction built in the module | 8 | 4% |
| Blur | 6 | 3% |
| Screen particles | 6 | 3% |
| FOV change | 4 | 2% |
| Bloom | 2 | 1% |
| Lighting/atmosphere swap | 2 | 1% |
| Cutscene camera | 2 + the shared utility | 1% |

So the pyramid is: **shake on nearly half of all abilities, lights on a fifth, a contrast flash on one in
eight, and everything heavier (blur, FOV, bloom, lighting swaps, cutscenes) on a few percent.** The rarity is
the point: a screen effect that fires on every ability stops meaning "this one is big".

---

## 2. Screen shake

### How it works

One persistent shaker bound to the camera render step. A request adds a shake instance:

- magnitude = `Intensity x 0.05`
- roughness 9 (a fast, jittery shake rather than a slow sway)
- fade-in 0.02 s (effectively instant: the peak is on the hit frame)
- position influence 0.55 studs per magnitude unit on each axis, rotation influence 0.18 degrees per unit
- after `Duration` it starts its fade-out (the fade-out time of the shaker class, not a parameter here)

So intensity 45 (the median) is magnitude 2.25: about ±1.2 studs of camera translation and ±0.4 degrees of roll
and pitch. Intensity 15 (the helper's default) is about ±0.4 studs; intensity 100 about ±2.75 studs and
±0.9 degrees. Translation dominates: it shakes the view without making it swim, which is the comfortable
choice `(inferred)`.

Optional: `FinalIntensity` ramps the magnitude over the duration (for a rumble that builds or dies),
`Continuous` keeps it going until a returned stop function is called, `Blur` adds a 0 → 10 → 0 blur over
0.15 + 0.15 s.

### The routing that matters

88 modules (141 calls) use the shared "shake at a point" helper; 9 modules (16 calls) fire the shake directly.
The helper takes a world position and a `Range`; it shakes only players whose character is within `Range` of
the point (server side it does this with a hitbox query, so only those clients get a packet). **Shake is a
property of the place, not of the caster.** A player 100 studs away does not feel a punch. Inside the range
there is no falloff.

### Measured distribution (138 calls with explicit values)

| | Min | p10 | Median | p90 | Max |
|---|---|---|---|---|---|
| Duration (s) | 0.10 | 0.2 | **0.30** | 0.75 | 5.5 |
| Intensity | 6 | 15 | **45** | 75 | 200 |
| Range (studs) | 10 | 30 | **50** | 150 | 700 |

Duration histogram: 0.25 s (41 calls), 0.4 (22), 0.35 (18), 0.2 (12), 0.3 (9), 0.5 (8), 1.0 (5); everything else
is rare. **85% of shakes last 0.2-0.5 s.**

Intensity histogram: 50 (26), 40 (15), 35 (13), 45 (13), 60 (10), 15 (9), 20 (8), 30 (8), 25 (7), 75 (6).

Most common (duration, intensity) pairs: (0.35, 50) x11, (0.25, 40) x8, (0.25, 30) x7, (0.25, 50) x6,
(0.25, 45) x6, (0.25, 35) x5, (0.4, 50) x5, (0.2, 20) x5, (0.4, 60) x4.

Ranges: 50 (22), 40 (21), 60 (18), 35 (12), 45 (11), 90 (9), 30 (8). Range grows with intensity: shakes of 75+
mostly use range 60-100; shakes of 10-20 use 25-45. Bosses and set pieces use 200-700.

### Who gets what

| Ability kind (examples by name in the data) | Duration | Intensity | Range |
|---|---|---|---|
| Light hit, gun shot, crit proc, small summon | 0.15-0.2 s | 10-20 | 35-45 |
| Weapon heavy, kick, M1 slam | 0.2-0.25 s | 15-35 | 35-45 |
| Standard ability impact | 0.25-0.35 s | 35-50 | 40-60 |
| Heavy ability impact, explosion, finisher | 0.4-0.5 s | 60-80 | 50-90 |
| Signature "break" moments (blade snap, medallion crack, arm detach) | 0.4 s | 100 | 100 |
| Single strongest hit in the data (a guard-break punch) | 0.42 s | 200 | 90, with contrast flash |
| Transformation / evolution / ultimate activation | 2.5-5.5 s | 10-75 (lower for longer) | 60-150 |
| Beam fired over time | 0.11-0.25 s per tick | 10-45 | 200 |
| Ambient rumble (gate opening, pressure aura) | 4-7 s | 3-16, continuous | - |

The rule hidden in that table: **duration and intensity trade off.** Long shakes are quiet (a 4 s
transformation shake is intensity 10; a 2.5 s one 15-35; the 5.5 s one 50 is the outlier), short ones are loud.
A long, loud shake is nauseating and hides the effect it is meant to sell. Per-tick shakes on beams are short
and light so they stack into a buzz rather than a lurch.

### Timing

Shake fires on the **impact frame**, in the same line as the hit's particle burst and sound, never on wind-up
(no shake was found preceding an impact in the same module). Charge-ups get a low continuous rumble instead.
Multi-hit abilities shake on every hit with the same or rising values; finishers add the contrast flash.

### Anti-pattern

The dispatcher still contains an old shake that writes random `Humanoid.CameraOffset` values in a loop of
`task.wait(0.03)` steps: duration counted in iterations, amplitude in hundredths of a stud, no decay, offsets
snapping every 30 ms. It feels like a broken camera, not an impact. Use a noise-based shaker with fade-out.

---

## 3. Field of view

Used by 4 modules plus a shared `FOVManipulate` function (defaults: tween to **120** over 0.45 s, hold `dur`,
back to 70 over 0.35 s).

Measured uses:

| Use | Change | In | Hold | Out |
|---|---|---|---|---|
| Rapid-fire beam barrage (wind-up) | 70 → 85 | 0.4 s | 0.15-0.25 s | - |
| Same barrage (sustain) | 85 → 100 | 4 s | while firing | 100 → 70 in 0.4 s |
| A reality-erase ultimate | 70 → 120 → 70 | 0.5 s each way (reversing tween) | 0 | - |
| Cutscenes | per-frame authored values | - | - | restore 70 |

So FOV is used for **sustained power** (widen while something big is happening) and for a single warp pulse,
never on ordinary hits. Widening makes the scene recede and the centre of the screen feel faster, which reads as
force pushing outward. Zooming in (lowering FOV) was not found in any ability; it would read as focus or a
dramatic pause and belongs to cutscenes.

Deltas: +15 for a wind-up, +30 for a sustained channel, +50 for a one-off warp. Ease is the default (Quad Out).
Every user restores to a hard-coded 70; capture the previous FOV and restore that instead.

---

## 4. Blur

6 modules, 7 instances. Values:

| Use | Peak size | In | Hold | Out | Total life |
|---|---|---|---|---|---|
| `QuickBlur` utility (hit punctuation) | 10 | 0.03 s | 0 | 0.06 s | destroyed at 1 s |
| Shake option `Blur = true` (used by a beam and a flying boss) | 10 | 0.15 s | 0 | 0.15 s | 3 s |
| Landing from a big fall | 12 (set instantly) | 0 | 0 | 0.25 s | 3 s |
| Charged beam ultimate release | 10 | 1 s Quint | 0 | 2.25 s Quint | 3.25 s |
| Pressure aura (scales with power `p` 0-1) | 4 + 9p (4-13) | 0.4 s | while active | - | - |
| Long white-out (`FlashEffect`) | 10 | 0.6 s linear | `dur` | 1.2 s linear | `dur` + 3 s |

Peak blur is **10-13 in every case.** The difference between uses is only the envelope:

- **0.03-0.15 s in, equal or shorter out**: a hit flinch. The blur is barely visible as blur; it reads as the
  eye losing focus on impact.
- **Instant 12, 0.25 s out**: a heavy landing; the impact is already over, the blur is the recovery.
- **1 s in, 2+ s out**: an ultimate's release, a slow swell that pushes everything except the bright beam into
  mush, so the beam is the only sharp thing on screen.

Above 13 the scene becomes unreadable and players lose their own character; below 6 it is not noticed. Blur is
always paired with something brighter (a beam, a flash): it lowers detail everywhere so the bright element wins
the value contrast `(inferred)`.

---

## 5. Colour correction flashes

### Contrast flash (the impact frame)

The most used post effect after shake: 29 modules, 33 calls, plus 5 shake calls with `ContrastFlash = true`.

Values (fixed in the utility): brightness **+0.1**, contrast **+2**, saturation **-1**, tint grey (163,163,163);
in over 0.1 s, out over 0.1 s starting at 0.05 s; destroyed at 0.25 s. The colour is gone for about two frames
at 60 fps around the peak, then returns.

What it does visually: the scene goes nearly black-and-white with crushed mid-tones, so the brightest effect
elements (white cores, neon meshes) blow out and everything else drops toward black. That is the anime "impact
frame" approximated with one ColorCorrection.

Who gets it: finishers and the strongest hit of an ability (breaks, crushing punches, guard breaks, a dragon
fist's final hit, a sealing ultimate's slam). 5 of the 29 users gate it on the local player being close (within
20 studs of the effect, or a 100-stud power check), so bystanders do not get a screen flash from someone else's
fight.

Timing: on the impact frame, in the same instant as the shake, a full-screen colour flash (§6) and the hit sound.
In 4 modules it is fired 0.2 s **after** a wind-up flash as the hit lands.

### Other colour-correction recipes found

| Recipe | Values | Envelope | Used for |
|---|---|---|---|
| Impact frame (strong, dispatcher) | brightness 2, contrast 10, saturation -1 | destroyed at 0.1 s | Single-frame white blowout with particles at the root |
| Impact frame (character) | contrast 1, saturation -1, plus a full white Highlight on everything and a black one on the target | 0.0416 s (2.5 frames) | Silhouette frame: world white, target black |
| Flash correction template | brightness 1, contrast 0.25, saturation -2 | - | Near white-out |
| Black-and-white filter | contrast 0.7, saturation -1.01 | `dur` in (default 0.25 s), hold 2 x dur, `dur` out | Time stop, dramatic beat |
| Red damage flash | brightness -0.5, contrast 1, tint pure red | 0.25 s in, out 0.39 s from 0.22 s | Player took a heavy hit |
| Woozy | contrast 3, saturation -0.5, tint orange (255,118,26) | sustained | Status effect |
| Screen heat | brightness 0.12, tint (188,60,21) | sustained | Burning status |
| Cutscene filter | brightness -0.1, contrast 0.1, saturation +0.25; tint = caster colour lerped 78% to white | while the cutscene plays | Gives a cinematic its caster's colour cast |
| Beam ultimate wind-up | brightness -0.2, contrast -0.1, tint warm (255,226,206) | 3.3 s | Darkens and warms the world before a beam |
| Flying boss strike | brightness -0.1, contrast 0.25, saturation 0.1, tint grey 190 | 0.3 s in, 0.45 s out | Strike accent with bloom |
| Sealing ultimate | contrast 0.3 | 2 s in | Slow pressure build |
| Rapid-fire beam | brightness 0.5, contrast 0.8, saturation -0.2, tint caster colour 50% white; contrast to 2.4 over 4 s while firing | 1 s in, 0.4 s out | Long channel, world bleaches |
| Pressure aura (power `p` 0-1) | saturation -0.3 - 0.45p, contrast 0.15 + 0.3p, brightness -0.05p | 0.4 s in | Desaturates more the stronger the aura |
| Parry edge | saturation -0.05, brightness -0.02 | 0.125 s in, 0.15 s out | Subtle confirm |

Patterns:

- **Short flashes desaturate hard and raise contrast**; long states shift tint and lower brightness a little.
- **Desaturation scales with power.** The pressure aura computes it from the power ratio; the same idea gives
  weight classes (see §15).
- Tints come from the caster's colour lerped 50-78% toward white, so the cast is visible but never saturates
  the whole screen.
- Every module creates a new ColorCorrection rather than editing the world's main one, and destroys it. The base
  look of the area is never touched by an ability. A global lighting manager (§12) owns that.

---

## 6. Full-screen colour flash

A ScreenGui frame of a colour faded to `TargetTransparency`, held, faded out. 16 modules, 17 calls.

| | Min | Median | Max |
|---|---|---|---|
| Fade in (s) | 0.015 | 0.1 | 0.25 |
| Hold (s) | 0 | 0.01 | 0.1 |
| Fade out (s) | 0.015 | 0.1 | 2.5 |
| Target transparency | 0 | **0.65** | 0.65 |

Clusters:

- **Micro flash** (0.015 / 0.005 / 0.015, transparency 0.65): a single-frame tint on each of a four-hit combo,
  coloured by the move. Fast enough to read as the hit, not as a fade.
- **Hit flash** (0.07-0.1 / 0.01 / 0.07-0.1, 0.65): the standard; colour = the ability's colour (white, pink,
  dark red, blue).
- **Break flash** (0.15-0.2 / 0.05 / 0.15-0.2, 0.5): stronger and slower for the signature break moments; dark
  red, blue or black.
- **Guard break** (0.085 / 0.0125 / 0.085, **0.125**): nearly opaque, very dark blue, the strongest single hit.
- **Transformation** (0.25 in, 2.5 s out, opaque white): the screen goes fully white and the new form is revealed
  as it clears.

Always paired with the contrast flash in the same instant (12 of 16 modules fire both back to back). The colour
flash carries hue; the contrast flash carries value. Transparency 0.65 lets the impact read through the colour.

---

## 7. Long white-out (bloom + exposure)

`FlashEffect` (fired from a weapon's heavy attack and 2 modules): blur to 10 over 0.6 s, bloom to intensity
**50**, size 56, threshold 0.3 over 0.7 s, `Lighting.ExposureCompensation` to **+2.2** over 0.7 s, hold `dur`,
release everything over 1.2 s. A tone rises 0.5 → 1.6 volume over 0.6 s and fades over 0.6 s after `dur`. A
marker folder prevents a second white-out from stacking.

A beam ultimate's bloom: intensity 15, size 40, threshold 0.7 over 0.35 s, hold 0.65 s, fade 2.65 s. A flying
boss: intensity 1.5, size 30 over 0.3 s.

Bloom intensity **15-50 is far beyond normal grading** (1-2). These are not grading; they are a whiteout used
for the one moment an ability is meant to blind. Threshold drops to 0.3-0.7 so ordinary surfaces bloom too.
Exposure +2.2 is the single largest global change found. Use it at most once per ability, on an ultimate or a
"something massive is happening" beat, and always release over at least a second so the eye adapts.

---

## 8. Screen-edge flash

A HUD vignette image to transparency 0.8 in 0.2 s plus a faint desaturate (saturation -0.05, brightness -0.02)
for 0.125 s. Used for parries (fired from combat code, not abilities). An existing one is destroyed first, so
rapid parries restart the flash instead of stacking. It confirms a defensive action without covering the
centre of the screen, where the player is looking.

---

## 9. Screen particles

Particles emitted onto a camera-locked holder 2.5 studs in front of the camera, sized to the viewport
(`ViewportSize / 200` studs), with four copies of each emitter set to emit inward from the top, left, right and
bottom faces. 6 modules, 7 calls.

Durations: 0.1-0.6 s, median 0.5 (petals 0.5, fire 0.1, dimensional rift 0.5, stars 0.35-0.6). On stop, emitters
are disabled and the holder destroyed 5 s later so particles finish.

Used by stylised abilities (flower petals, stars on a showman's attacks, fire on an incinerate) at the hit or
cast, to bring the ability's motif onto the lens. Emitting from the edges keeps the centre clear. Durations are
short: a lens full of petals for longer than half a second blocks the fight.

---

## 10. Highlights

32 modules, 65 template highlights plus runtime ones.

| Recipe | Fill T | Outline T | Depth | Life | Use |
|---|---|---|---|---|---|
| Hit flash on a character | 0.5 → 1 | 1 (none) | Occluded | 0.35 s fade, destroyed 0.5 s | Generic hit confirm |
| Strong hit flash | 0.5 → 1 | 1 | Occluded | 0.75 s fade | Heavy punch |
| Prop hit | 0.65 → 1 | 1 | Occluded | 0.35 s | Destructible props |
| Aura on caster | 0.25-0.45 | 0.08-0.45 | Occluded | while active | Buff state, caster colour |
| Summon outline | 1 (none) | 0.5 | Occluded | while active | Spectral constructs: outline only |
| Teleport silhouette | 0.05 | 0.05 | Occluded | brief | Near-black silhouette at a teleport |
| Portal edge | 1 | 0.8, black | Occluded | effect life | Soft dark outline on generated geometry |
| Glass distortion carrier | 1 | 1 (or disabled) | - | - | See `utilities.md` §2 |

Template fill transparency modes: 0.25 (most common), 0.45-0.5, 0.7-0.8, 1. **Every one that is visible uses
`Occluded` depth mode** so it does not show through walls (the default AlwaysOnTop would be a wallhack).

Why fill 0.5 fading to 1 for hits: half-fill tints the whole body the ability colour on the hit frame (the
target "takes" the colour of what hit it) and the 0.35 s fade returns it before the next hit in a combo. No
outline on hits: an outline reads as a selection or a status, not as damage.

---

## 11. Point lights

### Templates (65 lights in 43 modules)

| | Min | p25 | Median | p75 | p90 | Max |
|---|---|---|---|---|---|---|
| Brightness | 0.2 | 1 | **2** | 4 | 5 | 21.5 |
| Range (studs) | 2 | 8.5 | **12** | 18 | 25 | 84 |

Common pairs (brightness, range): (5, 15), (0.2, 5), (1, 25), (2, 12), (0.5, 18), (5, 10), (3, 10). Shadows on
only 5 of 65 (shadow-casting lights are expensive and the light lives 0.3 s). 12 ship disabled and are switched
on by script.

### Tweened at runtime (~35 modules)

Light is animated mostly through the `Tween` utility (61 brightness and 47 range tweens):

- **Fade out** (51 tweens): brightness and range to 0. Duration median **0.35 s**; modes 0.35 (19), 0.5 (7),
  0.3 and 0.4 (5 each), 0.75 (4); range 0.125-1 s.
- **Flare up** (25 tweens): range raised to median **60 studs** (range 4-400), brightness to 1-5, over a
  median 0.3 s (0.1-3.4 s).

So the typical impact light is: **template brightness 2-5, range 10-15 at rest; on the hit flare range to
40-90 in 0.2-0.35 s; fade brightness and range to 0 in 0.35 s.** A light that flares in range lights the
ground and nearby walls in the ability colour for the instant of the hit, which ties the effect to the
environment far more than particle brightness can.

By weight:

| Kind | Flare range | Flare time | Fade |
|---|---|---|---|
| Small hit / summon | 30-40 | 0.175-0.2 s | 0.3 s |
| Standard ability | 50-70 | 0.25-0.35 s | 0.35 s |
| Heavy explosion / beam | 90 | 0.25-0.42 s | 0.5-0.75 s |
| Boss lightning / flying boss | 200-250 | 0.3-1.3 s | 0.75-1 s |
| Sealing ultimate | 400 | 3.4 s | with the effect |
| Long wind-up glow on the caster | brightness 0 → 5 | 3.3 s | at release |

Why fade range together with brightness: fading brightness alone leaves a hard-edged dim disc on the floor;
shrinking range pulls the light in toward its source as it dies, which reads as the energy collapsing.

---

## 12. Lighting and atmosphere swaps

Abilities almost never touch `Lighting` properties directly. A global lighting manager owns the base look
(per-area settings, day/night blend, weather) and re-targets values with 1.5 s tweens whenever it updates. Two
abilities change the world look:

1. **A reality-erase ultimate**: captures every Atmosphere value and fog, then over 0.5 s linear: atmosphere
   density 0.8, haze 0.75, offset 0.1, glare 0, colour and decay black; fog 20-60 studs, red (the fog tween is
   created but never played in the source); swaps in a space skybox; FOV pulse to 120. When the effect ends,
   everything is tweened back over 1 s from the captured values.
2. **A rapid-fire beam ultimate**: sets a workspace attribute that the lighting manager reads as a special
   preset (colour shift black, ambient grey 80, haze 25, brightness 3, exposure 0.4, glare 0) and asks it to
   apply immediately; clearing the attribute lets the manager restore the area preset.

The second is the better pattern: the ability **requests a preset from the lighting owner** instead of writing
Lighting itself, so there is one place that knows the base values and nothing can be left in a broken state if
the ability is interrupted. The first works but duplicates the restore logic and has a dead tween.

Swaps are only for ultimates that "take over the world" for several seconds. Darken and desaturate the world
(lower exposure, black atmosphere, high haze) so the ability's own emissive effects carry all the light.

---

## 13. Cutscene camera

Two forms:

- **Authored**: a folder per cutscene holds numbered CFrameValues (`Frames/1..N`) and NumberValues (`FOV/1..N`)
  baked from an animated camera rig at 60 fps. Each render step advances `dt x 60 x Speed` frames and sets
  `camera.CFrame = base.CFrame * frame` and the FOV. Base follows a part (the caster) every frame, so the shot
  moves with the character. Optional cutscene audio, a tint filter (caster colour lerped 78% to white) and a
  letterbox UI with text.
- **Custom**: the camera is held at a given CFrame for `Duration`.

Exit restores camera type, the CFrame captured at start and FOV 70, destroys filters and ends the UI, in one
closure. Cutscenes are refused when the player is in a menu scene. One variant asks the server to move
replication focus to the shot's position for the duration (so the world around a remote camera streams in).

Used for ultimate activations and boss intros only. Two abilities use it.

---

## 14. Timing relative to the hit

Measured ordering inside impact code (same function, same frame unless stated):

1. **Wind-up** (ability start to impact, 0.1-1 s): charge particles, low continuous rumble on long charges,
   caster light brightening, FOV +15 on a few ultimates, colour correction darkening on beam ultimates (3.3 s).
2. **Impact frame (t = 0)**, fired together: particle burst + mesh pairs, hit sound, shake (0.2-0.5 s), contrast
   flash (0.1 + 0.1 s), colour flash (0.07-0.2 s in), light flare (range up over 0.2-0.35 s), highlight on the
   target (0.35 s), quick blur on some.
3. **t + 0.05-0.15 s**: second mesh ring or second burst via `EmitDelay`; the contrast flash is already
   reversing.
4. **t + 0.25-0.5 s**: post effects destroyed; light fading (0.35 s); emitter windows closing.
5. **t + 1-3 s**: smoke and debris still alive; parts destroyed at 3-5 s.

The screen effects are all over by about 0.5 s; the world effects (smoke, rocks, scorch) persist 3-5 s. The
camera returns to the player quickly so they can act; the environment remembers the hit.

---

## 15. Lookup table

Concrete starting values per ability weight class, from the measured clusters above. "Shake" is
(duration s, intensity, range studs) for the shake-at-point helper with the scale described in §2.

| Class | Shake | Contrast flash | Colour flash (in / hold / out, target T) | Blur | FOV | Light (rest → flare → fade) | Other |
|---|---|---|---|---|---|---|---|
| Light hit (M1, jab, shot) | 0.15-0.2, 10-20, 35-40 | no | no | no | no | none, or 1-2 / r8 → r30 in 0.175 s → 0 in 0.3 s | Highlight fill 0.5 → 1 in 0.35 s on the target |
| Heavy hit (heavy attack, kick, slam) | 0.25, 30-45, 40-45 | finishers only | 0.07-0.1 / 0.01 / 0.07-0.1, 0.65 | QuickBlur optional (10, 0.03 / 0.06) | no | 2-5 / r10-15 → r50-60 in 0.25 s → 0 in 0.35 s | Highlight 0.5 → 1 in 0.35-0.75 s |
| Projectile launch | 0.2-0.25, 10-25 at the caster, range 40 | no | no | no | no | muzzle 3-5 / r10 → r30-40 in 0.2 s → 0 in 0.3 s | Shake again at impact as a heavy hit |
| Beam | per tick 0.11-0.25, 10-45, range 200 | at the start only | 0.1 / 0.01 / 0.1, 0.65, beam colour | release swell: 10 over 1 s Quint, out 2.25 s | +15 wind-up, +30 sustained over 4 s, restore in 0.4 s | caster glow 0 → 5 over the wind-up; impact r90 → 0 in 0.5 s | Optional bloom 15 / size 40 / threshold 0.7 for 0.35 + 0.65 + 2.65 s; CC darken -0.2 over 3.3 s |
| AoE slam | 0.4-0.5, 60-80, 60-90 | yes | 0.15-0.2 / 0.05 / 0.15-0.2, 0.5 | landing: 12 → 0 in 0.25 s | no | r90 in 0.25 s → 0 in 0.5-0.75 s | Ground rocks / crater; distortion bubble 16-20 studs collapsing in 0.4 s |
| Ultimate | impact 0.4, 75-100 (one strongest beat up to 200), range 90-100; plus long rumble 2.5-3.5 s at 15-35, range 150-400 | yes, on the final hit | break flash 0.2 / 0.05 / 0.2, 0.5; or guard-break 0.085 / 0.0125 / 0.085, 0.125 | 10, 1 s in / 2.25 s out | warp 70 → 120 → 70 (0.5 s each way) | r200-400 over 0.3-3.4 s → 0 in 0.75-1 s | Whiteout (bloom 50, exposure +2.2) once; lighting preset swap; cutscene; distortion bubble |
| Transformation | 2.5-5.5 s, 10-50 (lower for longer), range 60-150 | no | opaque white 0.25 in, 2.5 s out (reveal) | aura blur 4-13 scaled by power, 0.4 s in | no | caster aura light r12-25 sustained | Black-and-white filter 0.25 / 0.5 / 0.25 s; CC desaturate -0.3 to -0.75 with power; highlight aura fill 0.25-0.45 |

---

## 16. Rules

1. Shake belongs to the place: fire it at the impact point with a range, so only players near the hit feel it.
   Range 35-45 for small hits, 50-60 standard, 60-100 heavy, 150+ only for set pieces.
2. Shake on the impact frame, never on wind-up. Charge-ups get a low continuous rumble that stops at release.
3. 85% of shakes are 0.2-0.5 s. Start at (0.25 s, 40) for a standard hit; (0.15 s, 15) light; (0.4 s, 70)
   heavy; 100+ only for the one signature beat.
4. Trade duration against intensity: anything over 1 s stays at or below intensity ~35.
5. Use a noise-based shaker with instant attack and smooth fade-out; translation-dominant (rotation about a
   third of translation).
6. The contrast flash (contrast 2, saturation -1, 0.1 + 0.1 s) is the impact frame. Give it to finishers and the
   strongest hit, about one ability in eight. Gate it on the local player being near.
7. Pair the colour flash (hue) with the contrast flash (value) on the same frame. Colour flash at transparency
   0.65; 0.5 for breaks; near-opaque only for the single strongest hit or a transformation reveal.
8. Blur peaks at 10-13. Hit blur is 0.03-0.15 s in; ultimate blur swells over about 1 s and leaves over 2+ s.
9. FOV widens only for sustained power or a single warp: +15 wind-up, +30 channel, +50 warp. Restore to the value
   captured before, not a constant.
10. Bloom 15-50 and exposure +2 are blinding tools for one beat of one ultimate. Release over at least 1 s and
    guard against stacking.
11. Every ability light is a flare: rest 2-5 brightness and 10-15 range; flare range 40-90 in 0.2-0.35 s; fade
    brightness and range to 0 together in about 0.35 s. No shadows.
12. Hit highlights: fill 0.5 → 1 over 0.35 s, no outline, Occluded depth mode. Outline-only for spectral summons.
13. Create a new post-effect per use and destroy it; never edit the area's main ColorCorrection or Lighting from
    an ability. Request presets from the lighting owner for world swaps, and keep the restore in one place.
14. Tint screen effects with the caster colour lerped 50-78% to white.
15. Screen effects end within about 0.5 s of the hit; world remnants (smoke, rocks) persist 3-5 s.
16. Screen particles emit inward from the screen edges and last 0.1-0.6 s.
17. Heavier screen effects get rarer: shake ~44% of abilities, lights ~20%, highlight ~15%, contrast flash ~13%,
    colour flash ~7%, blur/FOV/bloom/lighting/cutscene 1-3% each. Keep that pyramid.
18. Suppress screen effects and cutscenes when the player is in a menu scene; scale or skip them for bystanders.

**Anti-patterns seen**

- A `CameraOffset` random-step shake with no decay and step-counted duration.
- FOV and camera restored to a hard-coded 70.
- A fog tween created and never played in a lighting swap; per-ability Lighting writes that duplicate the
  lighting manager's job.
- A blinding whiteout with no anti-stack guard (the shipped one has one; copies of it should keep it).
- Shake with no falloff inside its range (the newer embedded shaker falls off linearly over 30 studs and is
  better).

---

## Gaps

- The camera-shaker class is not in the extract. The stud and degree interpretation of intensity assumes the
  common public shaker that uses the same `StartShake(magnitude, roughness, fadeIn, posInfluence, rotInfluence)`
  signature; its fade-out time is unknown.
- Calls to `QuickBlur`, `ScreenEdgeFlash`, `BlackWhiteFilter`, `HighlightFlash` (by name), `FlashEffect` and
  `Cutscene` mostly come from combat and status code outside the effect folder, so their real frequency is
  under-counted here.
- Weight classes in §2 and §15 were assigned from module names and values, not from gameplay data (damage,
  cooldown); the ability metadata that would confirm them is outside the effect folder.
- Point-light tween counts mix lights with other objects that tween `Range` (a few may be non-light objects);
  the distribution is approximate.
- The lighting manager's area presets (per-area exposure, atmosphere) were not tabulated; only the ability-driven
  overrides are covered.
