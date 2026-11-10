# SuperstarCheer

158-line script, 315 instances: 220 ParticleEmitters (all `Enabled = false`, burst-only), 10 mesh layers, 2
Highlights, 2 sounds, no beams, trails or lights. One module, two unrelated branches selected by a `Mode` flag:

- **Cheer branch** (`Mode` false): a small companion model ("fan") cheers and buffs the caster.
- **Form branch** (`Mode` true): a two-beat transformation burst on the caster.

A third template (`Effects.SpawnEffect`, ~50 emitters, blue-to-yellow ramp) is not referenced by this script.

## 1. What the player sees

Cheer: the fan flashes gold with a small spark pop and a cheer sound, then 0.4 s later the caster flashes blue and
a blue star burst pops on their torso. Form: a grey wind puff and shock rings at the chest, then 0.93 s later an
orange column slams down into a 17-stud burst with ground wind rings, sparks in 8 directions and star particles on
the caster's own screen. Category: **aura/transform (buff hand-off + form change)**.

## 2. Timeline

`Speed` divides the script waits and the highlight tween times. Times for Speed = 1.

### Cheer branch (needs `Mini` = the fan model with a PrimaryPart; silently does nothing otherwise)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Sound | `Cheer1` (76564961761505, vol 4.5) or `Cheer2` (139722315160264, vol 4), picked at random, parented to the fan. |
| 0 | `FanCheering` burst | Invisible 0.4 x 0.6 x 0.7 part placed at the fan's CFrame in `workspace.Debris`, 15 emitters fired once, destroyed at 3.0. |
| 0 | Fan highlight in | `FanCheer` Highlight cloned onto the fan with fill and outline at 1, tweened to fill 0.45 / outline 0 in 0.125 s (Sine InOut). Gold (1, 0.89, 0.451). |
| 0 | Shake | Intensity 20, Duration 0.2, Range 25, centred on the **caster's** root. |
| 0.275 | Fan highlight out | Tween back to 1 / 1 over 0.3 s (ends 0.575). Highlight destroyed at 0.6. |
| 0.4 | Caster highlight in | `StarCheer` Highlight on the caster, to fill 0.492 / outline 0.077 in 0.125 s. Blue (0.42, 0.643, 1). |
| 0.4 | `Cheered` burst | The 4 children of the `Cheered` template (3 attachments + 1 loose emitter, 52 emitters) cloned onto the caster's PrimaryPart, each fired once, destroyed at 2.4. |
| 0.675 | Caster highlight out | 0.3 s, destroyed at 1.0. |

Total 1.0 s of readable effect, last destroy at 3.0 s.

### Form branch

| t (s) | What fires | Values |
|---|---|---|
| 0 | `StartupModel` | Cloned, pivoted to caster root CFrame, in `workspace.Debris`, destroyed at 3.0. Its 2 mesh models are fired through the mesh tween helper, its `grabchest` part's 41 emitters are fired once. |
| 0 | Shake 1 | Intensity 45, Duration 0.4, Range 60. |
| 0.934 | Shake 2 | Same numbers. |
| 0.934 | Screen stars | Only for the caster's own client: screen-space particle overlay `Stars` for 0.55 s. |
| 0.934 | `MidEffectModel` | Cloned, pivoted to root (CFrame re-read now), destroyed at 3.934. 8 mesh models + `RipoffShirt` part with ~75 emitters. One emitter (`DarkSmoke1`, 21 particles) has EmitDelay 0.1. |
| 1.08 | Impact frame over | Tornado mesh (0.15 s) gone; wind layers continue to 1.93. |
| ~4.7 | Longest particles gone | Wind card life up to 3.74 s, squares up to 3.55 s (destroyed with the model at 3.934, so the tail is cut). |

No status re-check after the 0.934 s wait: an interrupted transformation still plays its second beat (flaw).

Why 0.4 and 0.934: 0.4 s is long enough for the fan flash to finish its 0.125 s rise and hold before the caster
lights up, so the eye can travel from fan to caster and read "A gave something to B". 0.934 matches an animation
beat (inferred: 28 frames at 30 fps).

## 3. Camera, screen and lighting

- **Highlights as the main beat** (cheer): full-character Highlight, DepthMode Occluded, fade in 0.125 s, hold
  0.15 s, fade out 0.3 s = 0.575 s total. Fill never goes below 0.45 so the character is tinted, not replaced.
  The fan's is fill-only gold; the caster's adds a nearly solid blue outline (0.077). Two colours = two roles
  (giver / receiver). Using a Highlight instead of particles means the flash has exactly the character's
  silhouette at any distance.
- **Shake**: 20 / 0.2 s / 25 studs for the cheer (camera magnitude 1.0: a nudge, the buff should not disturb
  aim); 45 / 0.4 s / 60 studs twice for the form change (magnitude 2.25). Shaker: roughness 9, fade-in 0.02 s,
  position influence 0.55, rotation 0.18. Both form beats use the same strength; the second beat is made bigger
  by content, not by shake.
- **Screen particles** `Stars`, 0.55 s, only on the transforming player's client: a private reward that does not
  clutter other players' screens.
- No flash, no colour correction, no lights. Emitters carry the value contrast (Brightness 55-100 glows with
  dark colours, see section 5).

## 4. Mesh VFX

Fired by the simple mesh tween helper: clone `Start`, set transparency to `StartTransparency`, tween Size, CFrame
and Transparency -> 1 to `End` over `Duration` with `Part_TweenParams` (all Cubic Out here unless noted).
Offsets are from the caster root (root is ~3 studs above the ground): (right, up, back).

### StartupModel (beat 1)

| Layer | Mesh / look | Start: offset, size, yaw | End: offset, size, yaw | Dur | Start transp |
|---|---|---|---|---|---|
| wind | mesh 7430299023, Neon #a2a2a2, double sided | (0.3, -2.1, 0), 4.1 x 1.65 x 4.1, -90 | (0.3, -2.3, 0), 13.6 x 1.43 x 13.6, +90 | 0.75 | 0.9 |
| wind3 | mesh 4681227436, Neon -> SmoothPlastic #f8f8f8 | (0.3, -2.4, 0), 4.2 x 1.2 x 4.1, -105 | (0.6, -1.1, 0.2), 14.2 x 4.2 x 14.0, +120 | 0.45 | 0.8 |

Both are ground rings just above the feet: 3.3x wider, half a turn (180 and 225 degrees of yaw) while fading.
Why: the yaw difference between Start and End *is* the spin; no separate rotation code. Cubic Out puts most of
the turn and growth in the first third, so it reads as a puff released at the feet. Two rings with different
durations (0.45 / 0.75) and start alphas (0.8 / 0.9) avoid a single uniform ring.

### MidEffectModel (beat 2)

| Layer | Mesh / look | Start: offset, size | End: offset, size | Dur | Start transp | Easing |
|---|---|---|---|---|---|---|
| Tornado | mesh 101026750100280, Neon #ffb561, double sided | (-0.4, +3.0, 0.7), 5.9 x 1.95 x 6.0, yaw -70 | (-0.3, 0, 0.6), 16.9 x 16.7 x 17.3, yaw 145 | 0.15 | **-5** | Cubic Out |
| Impact | mesh 8501563708 + decal tex 18766556311 (HDR x3.92, Top face) | (-0.3, +3.1, 0.7), 10.5 x 4.7 x 4.7 | (-0.3, -1.6, 0.7), 5.9 x 18.9 x 18.9, turned 90 | 0.25 | decal 0.5 | Cubic Out, mesh Sine Out |
| Wave | mesh 17700114556 + decal tex 17736066486 (HDR x3.45) | (-0.6, +5.7, 0.8), mesh scale (0.009, 0.098, 0.009) | (-0.6, +0.8, 0.8), mesh scale (0.073, 0.035, 0.073) | 0.45 | 0.15 | Cubic Out |
| Wind | mesh 4681227436, Neon white, double sided | (-0.3, -0.1, 0.7), 3 x 6 x 3 | (-0.3, -0.6, 0.7), 23.6 x 7 x 23.6, yaw 175 | 0.45 | 0.7 | Cubic Out |
| wind3 | mesh 4681227436, #f8f8f8 | (0.5, -2.3, -0.3), 5.2 x 1.4 x 5.0, yaw -105 | (0.8, -0.8, -0.1), 17.4 x 5.2 x 17.1, yaw 120 | 0.55 | 0.7 | Cubic Out |
| spin3 | mesh 4681227436, #acacac | (0.5, -2.2, -0.3), 5.9 x 1.6 x 5.7, yaw -135 | (0.7, -0.9, 0.1), 18.3 x 5.9 x 18.3, yaw 90 | 0.7 | 0.8 | Cubic Out |
| wind | mesh 7430299023, Neon #a2a2a2 | (0.5, -2.0, -0.3), 5.0 x 2.0 x 5.0, yaw -90 | (0.5, -2.2, -0.3), 16.7 x 1.75 x 16.7, yaw 90 | 0.85 | 0.8 | Cubic Out |
| SlashWind3 | mesh 5423346840, Neon #a7a7a7 | (0.5, -2.1, -0.3), 18.6 x 2.0 x 17.9, yaw -5 | (-0.4, +2.0, -0.5), 3.3 x 6.0 x 3.2, yaw 180 | 1.0 | 0.6 | Quad Out, mesh Quint Out |

Why:

- **Top-down strike**: Tornado, Impact and Wave all start 3-5.7 studs above the root (above the head) and end at
  or below chest height while widening 3-8x. The motion is downward, so the burst reads as something landing on
  the caster (the "transformation hits"), and the ground rings then spread it outward.
- **Tornado with StartTransparency -5**: the tween runs transparency from -5 to 1 over 0.15 s. Anything below 0
  renders opaque, and with Cubic Out the value crosses 0 about 45% of the way through (~0.07 s), so the mesh holds
  solid orange for ~4 frames and then fades in the remaining ~0.08 s. A negative start value is a one-attribute way
  to get "hold then fade" from a single tween. It is the only coloured, fully opaque layer and the shortest: the
  impact frame.
- **Impact decal mesh** changes proportions (10.5 long x 4.7 thick -> 5.9 x 18.9) while dropping 4.75 studs: a
  falling streak that flattens into a disc. Half transparent at start (0.5) because it overlaps the opaque Tornado.
- **Three sizes of the same ring** (wind3 / spin3 / wind: 0.55, 0.7, 0.85 s; end 17.4, 18.3, 16.7 studs; yaw
  travel 225, 225, 180 degrees). Same recipe as beat 1 but 25% bigger and 0.1 s longer: beat 2 is recognisably the
  payoff of beat 1.
- **SlashWind3 runs in reverse**: starts as an 18.6-stud ring on the ground and contracts to 3.3 studs while
  rising 4 studs and turning 185 degrees over a full second. After everything has blown outward, one layer pulls
  energy back into the body: the "power settles into the character" beat. Longest layer, lowest priority
  (start 0.6).
- Everything is centred within 0.8 stud of the root; this is a self effect, so no forward offset.

## 5. Particle stack

### 5a. Cheer: `FanCheering` (15 emitters, on the fan, gold #ffbc66)

| Role | Texture | Count | Life | Speed | Size | Bright / LE | Notes |
|---|---|---|---|---|---|---|---|
| Pop flashes (5) | 13911378268 x3, 14251671102, 10282221742 | 2-5 | 0.03-0.2 | 2.1 | 1.1-1.7 -> 0 | B 35, LE 0 | FacingCameraWorldUp, Squash 3 -> -3 / 1.2 -> -0.6 (tall then wide: a twinkle), ZOffset 2.2 |
| Soft rings (6) | 15315042989, 12329453824, 4609193944, 13634052022, 8943878058, 12329257954 | 1-4 | 0.1-0.7 | ~0 | 0.2-1.6 -> 2.2-3.4 | B 17.5, LE 0.5-1 | VelocityPerpendicular, random rotation |
| Sparkle dust | 11757783027 | 12 | 0.19-0.82 | 2.4-6 | 1.1 -> 0 | B 17.5 | rises (accel +3.5), Drag 4, spread 90 |
| Shards | 11888784039 | 10 | 0.4-1.36 | 17-43 | 0 -> 0.9 -> 0 | B 7, LE -0.2 | Drag 15, VelocityParallel, TimeScale 0.68 |
| Fire card | 14379758359 (4x4, 30 fps) | 1 | 0.5 | 0 | 3.2 | B 10, LE -0.5 | ZOffset 4, RotSpeed 360 |

Everything is under 3.5 studs: sized for a small companion model.

### 5b. Cheer: `Cheered` (52 emitters, on the caster's root part)

| Group | Emitters | Role | Values |
|---|---|---|---|
| `WindUp/Smoke` (2.7 below root = feet) | 30 | Ground pop | 15 single cards named alike: life 0.1-0.23, size 0 -> 4.7..13.5, transparency 1 -> 0.86 -> 1 (never more than 14% visible), B 0-15, half of them LE 0 / B 0 (dark twins); `Shocks` x3 0 -> 8 / 19.6 with TimeScale 0.7, LockedToPart; `wind` 2 + 4, 0 -> 7 / 12, life 0.2-1.2, RotSpeed up to 999; `FlashBlack` 3x #272727 Squash 4 -> 1.7; `Spec19` 21.3-stud streak x2 (Squash -2), transparency 0.75 -> 1, 0.32 s; two 2-particle whites with RotSpeed 4500 and -8400..-10900 deg/s, life 0.03-0.17. |
| `Attachment` (torso) | 18 | Blue star burst | Colour ramp #f4f5ff -> #638de7 -> #18397e -> #0f234d -> #0e1c39 (white-hot to navy inside each particle's life). `FLARE` tex 14827671171 x4: 0 -> 8.8..13.3, life 0.1-1.0, B 5-15, ZOffset 1 / 3. `Shocks` x10 (textures 94372556195062, 128717402708509, 136926348489476, 96507975999098, 106384825026670, 72835570049188): 1 or 5 each, 0 -> 2.2..12.2, life 0.1-0.43, B 2-25, three with LE -0.5 / -1. `Rainbow` 3x, life 0.79-1.45. |
| `1` | 3 | Residue | `Squares` 10x tex 12696956592, size 0.34 -> 0, life 1.5-3.55, speed 39-96, Drag 15, gravity -4, LE -0.5; `Shards2` 10x; `Fire` card 6 studs. |
| loose `q` | 1 | Sparks | tex 12216503692, 15x, life 0.53-1.24, speed 11-57, Drag 11.9, 0 -> 1.24 -> 0, B 8. |

Why: the burst is concentrated in 0.1-0.3 s (matching the 0.125 s highlight rise) and leaves only tiny
0.3-stud squares for up to 3.5 s. A buff should confirm instantly and then get out of the way.

### 5c. Form beat 1: `grabchest` (41 emitters, chest, greys/white)

| Group | Emitters | Values |
|---|---|---|
| `Impact` | 9 | 1 particle each, 9 different textures, 0 -> 3.3..4.9, life 0.07-0.45, B 0.5-30, LE 0.25-1, ZOffset 1, VelocityPerpendicular with random spread: 9 small rings at random angles = a sphere of rings. |
| `def` + `flash` | 18 | 1-2 each, 0 -> 2.4..9.9, life 0.04-0.39 (one 0.38-0.76), Drag 0.5-2.5, ZOffset 2. Three are pure black (#000000, LE 0) and one LE -1: dark rings between the white ones. |
| `wind` (feet) + `smoke` | 14 | wind cards 0 -> 6.8..11.2, life 0.08-1.4; smoke 4x speed 0-49 Drag 9; `smokeBack` x3 speed 5-69, life 0.08-0.77, size 1.5-2. All LE 0 (lit, opaque-ish). |

No colour at all in beat 1: grey anticipation, colour is saved for beat 2.

### 5d. Form beat 2: `RipoffShirt` (~75 emitters, chest; orange #ff9c4c / #ffab66 + blue #1c60ff + greys)

| Group | Emitters | Values |
|---|---|---|
| `StartUp` ground set (3.06 below) | 24 | Wind/wave cards 0 -> 13.5..31.2 studs, life 0.13-3.74, B 0-5; `Glow` tex 77024587778878 x2: 0 -> 21.3, life 0.2, **Brightness 100 with colour #061522** (near-black blue at huge brightness = a deep saturated glow that does not clip to white); `Shock` 0 -> 28.5 in 0.13 s at TimeScale 0.55; 6 smoke emitters, 4-14 particles each (51 total), speed 23-162, Drag 4-12.7, size 3.4-20.8, life up to 1.48. |
| `Specs` | 4 | `C1` tex 10213978205: 24 + 24 blue sparks, speed 26-101, Drag 6-8, life 0.48-1.68, size 0.5-1.3 -> 0, ZOffset 5; `Hit` 4 + 4 orange streaks, speed 35-100. |
| Rainbow rings | 3 | tex 136286563947703 / 71872368105304, 4 each, 0 -> 7.3 / 14.5 / 18.9, life 0.5 at TimeScale 0.35 (plays ~1.4 s), #f8ffd2, ZOffset -0.3, LockedToPart. |
| `Spark` 1-8 | 8 | 8 attachments on a 5-6.7 stud circle, each tilted 10-25 degrees and yawed outward, one emitter each: 3 gold specks (#ffc34a), speed 22-50, accel +34.7 up, Drag 2.3, life 0.38-0.77. Eight fixed directions instead of one random-spread emitter guarantees an even star pattern every time. |
| Lower glows (2.78 below) | 4 | `Glow` 0 -> 22 at B 55 with colour #221e0a (dark gold), life 0.5; smoke 5 + 5. |
| `ColorChange` set | 12 | Same 12 emitters as the fan pop, 2.5x larger (2.9-8.5 studs), orange. |
| Ground waves (2.47 below) | 15 | `Wave*` 3-15 particles each, 0 -> 9.6..13.9, life 0.1-1.2, B 0.05-4, RotSpeed up to -700..500; `circle`/`rotating` 0 -> 15.5 / 20.6 with RotSpeed 240; `DarkSmoke1` 21x at **+0.1 s**, speed 60-75, Drag 10, ZOffset -2; `Squares` / `Shards2` 10 each, speed 60-151. |
| Top attachment | 1 | 25 small flipbook bits, speed 16-22, Drag 3.5, LockedToPart. |

Recurring choices:

- Size ratio between the fan's pop and the caster's: identical emitter set at 1x (fan), ~1.9x (cheered), 2.5x
  (form). One authored stack reused at three scales.
- Glow recipe: Brightness 55-100 on a very dark colour (#061522, #221e0a) with LightEmission 1.
- TimeScale 0.35-0.7 on rings to stretch them without editing curves.
- Smoke is the only high-count role (4-21 per emitter) and the only one with real velocity (23-162 studs/s with
  Drag 4-13, so it stops within 5-12 studs).

## 6. Beams/trails, sound, scripting

No beams or trails. **Sound**: only the cheer has audio here (two alternates at volume 4-4.5, random pick, parented
to the fan so it is positional); the form branch is silent in this module (its audio comes from elsewhere).

**Technique**:

- Fire params: `Character`, `Speed`, `Mode` (true = form branch), `Mini` (fan model, cheer branch).
- Form branch walks the template model's children by class: Model -> mesh tween helper on its `Start`; BasePart
  other than the PrimaryPart -> particle burst. Adding a layer to the template needs no script change.
- Cheer highlights: clone with both transparencies forced to 1, tween to the *template's* authored values, so the
  look is tuned on the template and the script holds no colour or alpha constants.
- Cheered attachments are parented to the caster's root part so they follow the character; form models are world
  locked in `workspace.Debris` (the caster is rooted during the transformation, inferred).
- Shake uses the caster position for both branches even when the visual is on the fan.

```luau
local TweenService = game:GetService("TweenService")

-- Pulse a Highlight to the values authored on its template, then back out.
local function pulseHighlight(template: Highlight, target: Instance, speed: number)
	local highlight = template:Clone()
	highlight.FillTransparency = 1
	highlight.OutlineTransparency = 1
	highlight.Parent = target

	TweenService:Create(highlight, TweenInfo.new(0.125 / speed, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), {
		FillTransparency = template.FillTransparency,
		OutlineTransparency = template.OutlineTransparency,
	}):Play()

	task.delay(0.275 / speed, function()
		local fade = TweenService:Create(highlight, TweenInfo.new(0.3 / speed, Enum.EasingStyle.Sine), {
			FillTransparency = 1,
			OutlineTransparency = 1,
		})
		fade.Completed:Once(function()
			highlight:Destroy()
		end)
		fade:Play()
	end)
end

-- "Hold then fade" from one tween: start below zero.
local function holdThenFade(part: BasePart, duration: number, holdBias: number)
	part.Transparency = -holdBias -- e.g. 5: opaque for roughly the first half with Cubic Out
	TweenService:Create(part, TweenInfo.new(duration, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out), {
		Transparency = 1,
	}):Play()
end
```

## 7. Why it works / what to steal

- Giver -> receiver is told with two silhouette flashes 0.4 s apart in two colours; particles only decorate.
- Two-beat transformation: grey, small, no colour (beat 1) then coloured, 25% larger, with a 0.15 s opaque core
  (beat 2). Same ring recipe in both beats ties them together.
- Downward strike then outward rings then one inward layer: three directions in 1 s.
- One emitter stack reused at 1x / 1.9x / 2.5x for fan, buffed caster and transformation.

Flaws: no cancel check before beat 2; the highlight debris timer (0.6 s) is not divided by Speed while its tweens
are, so a slow Speed (< ~0.96) cuts the fade; beat-2 particle tails (3.5-3.7 s) outlive the 3 s model cleanup;
shake for the fan's pop is centred on the caster; a ~50-emitter template ships unused.

### Rules

1. For a hand-off between two characters, flash the giver, wait ~0.4 s, flash the receiver; different colours.
2. Highlight pulse: in 0.125 s, hold ~0.15 s, out 0.3 s; fill no lower than ~0.45.
3. Author the highlight's target values on the template and tween to them from 1.
4. Buff confirmation: shake <= 20 for 0.2 s within 25 studs; transformation: 45 for 0.4 s within 60 studs.
5. Two-beat build: beat 1 desaturated and smaller, beat 2 coloured and ~25% larger, same shapes.
6. Give the payoff one opaque coloured mesh of 0.15 s; use a negative start transparency for hold-then-fade.
7. Encode mesh spin as the yaw difference between Start and End (180-225 degrees per 0.45-0.85 s).
8. After outward layers, add one slow (1 s) inward/upward layer to settle the effect on the character.
9. Use fixed, evenly spaced attachments (8 on a circle) when a spark pattern must be symmetrical.
10. Screen-space particles only on the owning player's client.
11. Scale every timer that belongs to a speed-scaled tween by the same Speed.

### Anti-patterns seen

- Unscaled cleanup timers next to speed-scaled tweens.
- Second beat fired after a wait with no "still casting" check.
- Model cleanup (3 s) shorter than the longest particle lifetime inside it (3.74 s).
- Dead template content left in the module.
- Dozens of emitters with identical placeholder names: impossible to tune by name.

## Gaps

- The `Stars` screen overlay asset lives in the screen-particle module, not here; its content is not described.
- Audio and animation for the form branch are not in this module; the 0.934 s sync target is inferred.
- `Wave` and `Wind` mesh models carry extra attributes (`Lifetime`, `Movement`, `Offset`, `RotationSpeed`,
  `RotationX/Y`) from another tool that the mesh tween helper used here does not read.
- Whether `SpawnEffect` is used by another script was not checked.
