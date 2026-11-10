# AriseEffect

**What the player sees:** a violet summoning circle with curling energy ribbons opens on the ground 3 studs in front of the caster and spins fast, while small dark-violet wisps appear at random points up to 15 studs away and spiral into its centre every 0.1 s. After about 1.9 s the wisps stop and the circle thins out and fades.

**Category:** aura/transform (ground summon channel with converging projectiles).
**Size:** script 153 lines; 117 instances; 61 ParticleEmitters (36 circle, 4 floor, 21 wisp); 14 Beams; 1 Trail; 2 PointLights; 2 Sounds; 0 meshes.

Arguments: `Character`, `Speed`, `AbilityVariant` (colour variant key).

## Timeline

`s` = Speed. Wisp spawning and wisp flight are not speed-scaled.

| t (s from Fire) | at s=1 | what fires | values |
|---|---|---|---|
| 0 | 0 | Cancel listener: if the caster's status object for this move is removed, destroy the circle and stop | only armed until 0.4/s |
| 0 | 0 | Sound `Start` on the root part | volume 1, RollOffMin 50 |
| 0 | 0 | Circle model cloned, pivoted to root CFrame x (0, -2.75, -3): at foot level, 3 studs ahead, facing with the caster. Parented to debris folder | debris 8 s |
| 0 | 0 | Variant recolour applied to the whole circle model | every emitter/beam/light not tagged `DontColor` takes the variant colour |
| 0 | 0 | Sound `Using` on the root part | pitch 1.654, volume 0.125 |
| 0 | 0 | Shake | Duration 0.5, Intensity 35, Range 35 |
| 0 | 0 | All 40 circle emitters are authored `Enabled = true`, so they start streaming the moment the clone is parented. No emit call is made | rates 1-80 /s |
| 0, 0.1, 0.2 ... | | Wisp loop: every 0.1 s one wisp part is cloned at a random offset from the circle and tweened along a cubic Bezier into the circle centre over 0.4 s | about 19 wisps at s=1 |
| each wisp +0.4 | | wisp emitters disabled | |
| each wisp +1.0 | | wisp destroyed | |
| 0.4/s | 0.4 | Checkpoint: if cancelled, stop the wisp loop and return. Otherwise the cancel listener is disconnected | after this the effect always runs to the end |
| 0.4/s + 1.267 + 0.2/s | 1.867 | Wisp loop stopped. All circle emitters disabled; every beam tweens Width0/Width1 -> 0 over 0.35 s; lights tween Brightness and Range -> 0 over 0.35 s | Sine InOut |
| about 2.2-5.6 | | remaining particles die (longest lifetimes 3.7 s and 5 s) | |
| 8 | 8 | circle destroyed | |

Total: 1.87 s active at s=1 (0.6/s + 1.267), 8 s to cleanup.

The hold is written as a fixed 1.267 s plus a speed-scaled 0.2 s: the fixed part matches a section of the animation that is not affected by the speed stat (inferred).

## Camera, screen and lighting

| Effect | Values | Why |
|---|---|---|
| Shake at t=0 | Duration 0.5 s, Intensity 35 (camera-shaker magnitude 1.75), Range 35 studs | Medium jolt at the moment the circle opens. Short range: only the caster and adjacent players feel it; it is a cast cue, not an impact |
| PointLight in the circle | Range 8.5, Brightness 21.5, colour #6842ff, 0 shadows listed | Very bright but tiny (8.5 studs): it makes a hot violet pool on the ground and lights the caster's legs from below without tinting the arena. Tweened to 0/0 over 0.35 s at the end so it shrinks rather than snaps off |
| PointLight on each wisp | Range 15, Brightness 0.5, colour #4a006f | Faint moving glow; with up to 4 wisps alive at once it makes the ground flicker around the circle |

No FOV, blur, flash or colour correction.

## Mesh VFX

None. The circle is flat sprites lying on the ground (`VelocityPerpendicular` on an upward-facing attachment) and the rising shapes are curved beams.

The circle part itself is physical: an AngularVelocity constraint of 15 rad/s about Y (about 860 deg/s, 2.4 turns per second) spins it, and a zero-velocity BodyVelocity with very high force holds it in place. Everything attached (beams, emitters, the welded floor part) rotates with it. Why: spinning the part spins the 14 curved beams as one rigid shape, which a script would otherwise have to do every frame; world-space particles shed off the spinning attachments form spiral smears for free.

## Particle stack

All circle emitters are continuous (Rate), not bursts. Authored colour family is violet #5926ff-#9966ff with dark violet #17103b-#331446 and black accents; all of it is replaced by the variant colour unless tagged.

### Circle, ground layer (flat, lying on the floor)

| Role | Emitter | Texture | Rate /s | Lifetime (s) | Size (studs) | Light | Other | Why |
|---|---|---|---|---|---|---|---|---|
| Rune rings | magiccircles, "4" | 72711876614999 | 4, 25 | 1.33; 0.1-0.42 | 9.4 constant; 0 -> 16.4 | Brightness 2-5, LightEmission -1 / -5; peak opacity 4-33 % | fixed Rotation 90 on the slow one; RotSpeed -700..-1050 on the fast one | One slow, nearly static rune disc and a fast expanding, spinning copy of the same texture: the static one is the readable glyph, the fast one is the energy leaving it. Negative LightEmission with Brightness above 1 keeps saturated colour that does not wash to white |
| Ground wind | wind (8x8), wind1 (4x4), WindFlip (4x4), Wind1 (8x8) | 97130732091369, 111908618376419, 15710960745, 127104276637924 | 4, 4, 5, 1 | 0.25-3.7 | 8.5, 23.2, 17.1 constant; 0.5 -> 6.4 | peak opacity 7-60 % | locked to part, random rotation | Constant-size flipbooks (the animation is in the sheet, not the size curve). The 23-stud one in dark blue #281174, additive, is the outer boundary of the effect |
| Dark smears | "more", "Layered Dark Slash" (4x4), unnamed 2x2 | 82033827591449, 72997020611436, 120172990379142 | 15, 3, 12 | 0.86-2.0 | 14.2, 7.0 constant; 0 -> 7.0 | colour ramps violet -> #220847 -> black; peak opacity 4-8 % | RotSpeed -117 | 15 per second at only 4 % opacity each: builds a soft dark vortex by accumulation instead of one visible sprite |
| Scribbles | scriblecast (4 frames), "k", ChangeColor | 70446154249450, 103161208163139, 106103393676411 | 5, 2, 7 | 0.05-2.2 | 0 -> 6.1; 0 -> 9.5; 0 -> 14.1 | Brightness 10-40 | Squash -3 -> +2 on ChangeColor; colour violet -> black -> violet | Hand-drawn accent shapes. The squash flip (-3 to +2) makes a ring that inverts from wide to tall over its 0.3-0.5 s life |
| Flat glow | Glow1 | 76821546700165 | 8 | 0.25 | 25.2 (+-10) | Brightness 0.1 | colour sequence of 5 violets | Dim 25-stud floor wash, re-randomised 8 times a second so it shimmers |

### Circle, volume layer (camera-facing, at or above the floor)

| Role | Emitter | Texture | Rate /s | Lifetime (s) | Speed / forces | Size | Light | Why |
|---|---|---|---|---|---|---|---|---|
| Impact-frame flickers | IF1, IF2, IF3, IFs, Elec, Dust | 117082277271663, 71259871286383, 88833424041408, 94361772526834 (4x4), 97816166059136 | 1-35 | 0.01-0.1 | 0 | 8 (+-2.4); 0.9-1.2; Dust 8 (+-4) black | LightEmission 1 or Brightness 15 | Sprites that live 1-6 frames. At 1-5 per second the big ones pop as random single-frame flashes; at 35 per second the small `Elec` and black `Dust` ones form a continuous crackle. Black 8-stud `Dust` frames interleaved with violet ones give stroboscopic contrast |
| Rising aura | aura (4x4), aura3, Stm1, fire (4x4) | 90312667507923, 93168616983154, 112699966570961, 16985517959 | 3, 15, 15, 1.9 | 0.6-2.8 | Accel +4 to +28 Y, Drag 2-14 | 0.5 -> 1.8; 0.9 -> 3.2 | Brightness 5-25 | Small (1-3 stud) wisps drifting up from the disc: the vertical element between floor and beams |
| Sparks | unnamed streaks, spec (4x4), dots, "1" | 10213978205, 16879659749, 112529870454942, 15334999537 | 15, 23, 9.5, 25 | 0.4-5 | Speed 6-94 with Drag 2-10 | 0.07-3.3 | Brightness 15-150 | "1" is 0.07 studs at Brightness 150 with LightEmission -1, living 5 s: pin-point motes that stay saturated. They are the only thing left 3-5 s after the circle closes |
| Waves | wave x2, agaga (4x4) | 17000888013 (4x4), 78364395780768, 95627368454673 | 25, 4, 24.6 | 0.12-0.32 | Speed ~0 or 6-12, VelocityParallel | 0 -> 9.5; 0 -> 15.5; 7.9 | Brightness 0.4-25, LightEmission -2 to 1 | Upright pulses radiating every 0.04 s |
| Smoke | AmbienceSmoke5 (4x4), DustA (2x2, on the floor part) | 13743483729, 120842767801956 | 80, 25 | 0.5-2 | Speed 8-45, Drag 2-9, Spread 85-360 | 4.6; 2.2 -> 6.5 | dark #331446 at peak opacity 6-9 %; grey #696969 LightEmission -1 | 80 per second at 6-9 % opacity: a dark haze volume around the circle that makes the bright layers read against a light floor |
| Glow | Glow x3 | 1075864321, 12189101933 | 5, 8, 6.2 | 0.25-0.6 | Accel (4, 28, 0) on one | 8; 3.9; 10.3 | LightEmission 1, peak opacity 5-10 %, ZOffset 0.6-5 | Faint additive halos |

Total stream is about 480 particles/s for 1.87 s, mostly at under 10 % opacity.

### Wisp (per wisp, 21 emitters, enabled for 0.4 s of flight)

A 1-stud invisible part. Emitters sit on it and on an attachment 3.9 studs ahead (local Z -3.9), so the visible head leads the part's position.

| Role | Emitter | Texture | Rate /s | Lifetime (s) | Speed / Drag | Size | Colour / light | Why |
|---|---|---|---|---|---|---|---|---|
| Head | wowmain (4x4), ghostface x2 (4x4 / 4-frame) | 99745132943216, 86632544944409, 70446154249450 | 4, 30, 4 | 0.1-0.6 | Speed 0.1-11, Drag 15.9 | 1.2-1.3; 0 -> 1.9 | violet -> #1f1f1f -> black over life; Brightness 3-25 | The colour-over-life ramp to black turns every head particle into its own dark tail as it is left behind |
| Body smoke | smokes x5 (2x2, 4x4, 8x8 sheets), Smoke | 80539684123347, 73467924267020, 139577237918716, 122625693055648, 77624251110754, 10180479311 | 10-47 | 0.16-0.7 | Speed 0.4-2.4 (Smoke 1-45 with Drag 12, gravity -15) | 0 -> 0.9-2.7; Smoke 3 | sequence #4547fe -> #9f50fe -> #100d38 -> black, Brightness 0 | World-space particles with near-zero speed emitted from a moving part = a trail whose length is lifetime x part speed. Five sheets at three flipbook sizes avoid visible repetition |
| Sparks | Specs1-3, Specs (8x8), Bits, Bits_small | 110291896529570, 86803938979691, 6430908053 | 70 x3, 70, 3, 3 | 0.33-3 | Speed 5-19, Drag 6; Bits Speed 10-40, Drag 6-8 | 0.12-0.23; 0.6-1.9; 0.17-0.22 | #6739fe Brightness 30; Bits #2f0046 Brightness 10-25 | 210 tiny sparks per second per wisp (about 84 during a 0.4 s flight) shed sideways: the glitter around the smoke ribbon |

## Beams / trails

Two beam clusters on the circle (one at full size, one at 74 % scale, yawed 95 deg and offset 1.3 studs), 7 beams each, all texture 89625316523590, colour #8446ff, transparency 1 -> 0 at mid-length -> 1.

| Beam | From -> to | Width0 -> Width1 | Curve | Other | Why |
|---|---|---|---|---|---|
| Centre column | cluster base -> 6.7 studs straight up, FaceCamera | 1.35 -> 4.04 | none | Brightness 5, TextureSpeed 0.1, ZOffset 0.65 | A short flare that widens 3x toward the top: the "something is coming up" cue |
| 6 curved ribbons | base attachments rotated (-45, 90, 45), (0, 90, -45), (0, 180, -45) -> end points 1.7-12 studs out at heights -1.3 to +3 | 2.7-5.4 -> 1.35 | CurveSize0 +6.7, -4.0, -2.7, -8.1 (one also CurveSize1 -8.1) | 15-25 segments, TextureLength 0.75, TextureSpeed 0.5, Brightness 0-4, half FaceCamera | The base attachment's rotation sets the launch direction of the curve, so tilting it 45 deg makes the ribbon leave the centre diagonally and bend over to its end point. Mixed positive and negative curve sizes make ribbons arc both clockwise and counter-clockwise. Wide at the root (up to 5.4), 1.35 at the tip: tendrils |

Because the host part spins at 15 rad/s, these ribbons sweep around the centre 2.4 times per second; fading both ends to transparency 1 hides the pivot.

Retire: widths tween to 0 in 0.35 s (Sine InOut). Beams are not revealed with a tween; they pop in at full width at t=0, masked by the shake and impact-frame sprites.

Wisp trail: one Trail between attachments 5.44 studs apart, FaceCamera, Lifetime 0.3 s, MinLength 0.6, TextureMode Static with TextureLength 15, colour #2f0046, Brightness 3, transparency 0 -> 1, **WidthScale 0.01**. The effective width is 0.054 studs: a hairline. The visible tail is the smoke emitters, not the trail.

## Sound

| Sound | Id | When | Settings | Why |
|---|---|---|---|---|
| Start | 6535064807 | t=0, on the root part (follows the caster) | volume 1, RollOffMinDistance 50 | The cast stinger, full volume within 50 studs |
| Using | 5822757014 | t=0, on the root part | pitch 1.654, volume 0.125 | A quiet pitched-up bed under the stinger |

Neither is stopped on cancel or at the end; both play to their natural length.

## Scripting technique

- **Cancellable wind-up window.** A listener on the caster's status folder watches for the move's status object being removed. During the first 0.4/s this destroys the circle and stops the loop. After the checkpoint the listener is disconnected and the effect commits. This matches a move whose start-up can be interrupted but whose active phase cannot.
- **Bezier homing wisps without per-frame code.** Each wisp carries a NumberValue tweened 0 -> 1 over 0.4 s (default Quad Out, so wisps launch fast and settle into the centre). A Changed handler evaluates a cubic Bezier at the value and at value + 0.001, and sets the part CFrame to look from the first point to the second, which gives position and tangent-facing in one step.
- **Path shape:** P0 = random point in the circle part's local box of +-15, +-15, +-5 studs; P3 = circle centre; P1 and P2 are the points 25 % and 75 % of the way along the straight line, pushed sideways on world X by +-3 and +-6 studs (same sign). Result: a C-shaped hook, randomly left or right.
- **Emitter tail-off:** wisp emitters are disabled at arrival (0.4 s) and the part is destroyed 0.6 s later so existing particles finish.
- **Variant colouring** through one shared helper that walks the model and recolours emitters, beams, trails, lights, highlights and decals unless tagged `DontColor` (an `AltColor` tag selects a second colour). Wisps are not passed through it and stay the authored violet.
- **Retire pattern:** `Enabled = false` on emitters, width tween on beams, Brightness + Range tween on lights, then a late Destroy.
- **Placement:** fixed offset from the root (-2.75 Y, -3 Z), no raycast. No distance cull.

Fresh sketch of the Bezier wisp:

```lua
local TweenService = game:GetService("TweenService")

local function cubicBezier(t: number, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3): Vector3
	local u = 1 - t
	return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3
end

local function launchWisp(template: BasePart, from: Vector3, to: Vector3, side: number, seconds: number)
	local wisp = template:Clone()
	local p1 = from:Lerp(to, 0.25) + Vector3.new(side, 0, 0)
	local p2 = from:Lerp(to, 0.75) + Vector3.new(side * 2, 0, 0)
	wisp.CFrame = CFrame.new(from)
	wisp.Parent = workspace.Debris

	local alpha = Instance.new("NumberValue")
	alpha.Parent = wisp
	alpha.Changed:Connect(function(t: number)
		local here = cubicBezier(t, from, p1, p2, to)
		local ahead = cubicBezier(math.min(t + 0.001, 1.001), from, p1, p2, to)
		wisp.CFrame = CFrame.lookAt(here, ahead) -- position + face along the path
	end)
	TweenService:Create(alpha, TweenInfo.new(seconds), { Value = 1 }):Play()

	task.delay(seconds, function()
		for _, d in wisp:GetDescendants() do
			if d:IsA("ParticleEmitter") then
				d.Enabled = false -- let live particles finish
			end
		end
	end)
	task.delay(seconds + 0.6, wisp.Destroy, wisp)
end
```

Fresh sketch of the cancel window:

```lua
local function runWithCancelWindow(statusFolder: Instance, statusName: string, window: number, onCancel: () -> ())
	local cancelled = false
	local conn = statusFolder.ChildRemoved:Connect(function(child)
		if child.Name == statusName then
			cancelled = true
			onCancel()
		end
	end)
	task.wait(window)
	conn:Disconnect() -- committed: later removals no longer cancel
	return not cancelled
end
```

## Why it works / what to steal

1. A channel effect can be 100 % continuous emitters authored `Enabled = true`: clone, wait, disable. No emit calls, no EmitDelay bookkeeping.
2. Build density from many low-opacity particles (4-10 % peak opacity at 15-80 per second) rather than a few opaque ones; the result has soft edges and no visible individual sprite.
3. Interleave 1-6 frame sprites (lifetime 0.01-0.1 s) in both the hue and black for crackle.
4. Pair one slow static glyph (lifetime 1.3 s, constant size, fixed rotation) with a fast expanding, spinning copy of the same texture.
5. Spin the host part with a constraint (15 rad/s) so attached beams and world-space particles spiral without script.
6. Curved tendril beams: rotate the base attachment 45 deg to aim the curve, CurveSize 3-8, width 3-5 at the root to 1.35 at the tip, transparency 1-0-1, mix curve signs.
7. Converging wisps sell "gathering": one every 0.1 s, 0.4 s flight, ease-out, spawn box 30 x 30 x 10 studs, C-shaped Bezier with side offsets of 3 and 6 studs.
8. A moving emitter with speed-0 world-space particles and a colour ramp to black makes its own trail; skip the Trail instance.
9. Tiny hot light: Range 8.5, Brightness 21.5. Retire lights by tweening Range as well as Brightness.
10. Tie interruption to a status object and stop listening once the move commits.
11. Fixed 0.35 s wind-down for beams and lights regardless of Speed.

## Flaws / anti-patterns

- The wisp Trail has WidthScale 0.01 and is effectively invisible: dead instance on every one of about 19 wisps.
- Wisp cadence (0.1 s) and flight time (0.4 s) ignore Speed, and each wisp holds its own NumberValue, Changed connection, PointLight and 21 emitters: about 19 x 26 instances are created over 1.9 s.
- The Changed handler yields one frame before reading the value, so the wisp lags its tween by a frame and still runs once after arrival.
- On cancel, only the circle is destroyed. Wisps already in flight continue toward a centre that no longer exists; the two sounds keep playing.
- If the circle is destroyed by cancel while the loop is mid-iteration, the loop still reads the destroyed part's CFrame for one more spawn.
- Wisps do not receive variant colouring, so a recoloured circle gets default-violet wisps.
- The spawn box extends 15 studs below the circle, so about half the wisps start underground and are hidden by terrain for part of their flight.
- Placement is a fixed offset below the root with no ground ray: floats or sinks on slopes and when cast in the air.
- Beams pop in at full width (no reveal tween) although they get a width tween on exit.
- The spin relies on physics: if the circle part is anchored or the client does not simulate it, nothing rotates.

## Gaps

- The dump does not list `Anchored` or collision flags for the circle part, so the physics spin is inferred from the constraints being present.
- CollectionService tags (`DontColor`, `AltColor`) are not in the extract; which circle layers keep their authored colour under a variant is unknown.
- The model carries plugin attributes (`SpinDuration = 15`, `SpinRotation = (0, 90, 0)`, `Scale_Curve`) that no code in this module reads.
