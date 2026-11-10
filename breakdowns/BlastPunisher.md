# BlastPunisher

Sibling of `BlastPunisherDash` (same charge and blast assets; see that file for the exact differences).

## 1. What the player sees

A red energy charge flickers on the right fist for about 0.2 s, then a short-range blast bursts just in front of
the right shoulder; the left fist charges and a second, mirrored blast goes off 0.4 s later. Category:
**melee burst / short-range AoE punch (two-hit combo)**, colour-tinted to the caster's energy colour.

Fire receives `{ Character, Speed, ReiatsuColor }`. `Speed` divides every wait (animation speed scaling).

## 2. Timeline (Speed = 1; divide waits by Speed)

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Charge attachment cloned onto **Right Arm** | Attachment moved to (0, -1.5, 0) in arm space, inner emitters another 0.525 lower: about 1 stud beyond the fist. Recoloured. Destroyed at +3 s |
| 0.00 | Charge light fade | PointLight Brightness 1.4 (default Range) tweened to Brightness 0 / Range 0 over 0.35 s, started immediately |
| 0.00 | Charge sound | snd 8634774193, PlaybackSpeed 2, Volume 1, flange (Depth 0.5, Mix 0.5), parented to the arm |
| 0.22 | Charge emitters disabled | Enabled=false on all; light tween issued again (redundant) |
| 0.22 | Gate | Continues only if the character still has status `MoveActive` (move not cancelled) |
| 0.22 | **Blast 1** | `FireEffect` model pivoted to root * (0.75, 0.5, -0.5): right side, half a stud up, half a stud forward. All emitters burst once, 10 mesh layers fire. Destroyed at +4 s |
| 0.22 | Blast light | PointLight Range 10, Brightness 3 -> 0/0 over 0.35 s |
| 0.22 | Blast sound | snd 134338756460577 at default speed/volume on the root part |
| 0.22 | Camera shake | Duration 0.35, Intensity 40, Range 50 |
| 0.28 | Charge on **Left Arm** | same as t=0 (sound included) |
| 0.62 | Left charge disabled | |
| 0.62 | **Blast 2** | same model at root * (-0.75, 0.5, -0.5), same light/sound/shake |
| ~0.72-2.6 | Tail | longest mesh layer 1.35 s, longest particle life 2 s |
| 3.0 / 3.28 | Charge attachments destroyed | |
| 4.22 / 4.62 | Blast models destroyed | |

Readable length: about 0.62 s of action plus ~1.5 s of decay. Last instance removed 4.62 s after Fire.

Why these times (inferred): 0.22 s of charge is just long enough to register as anticipation at 60 fps (13
frames) without slowing a combo move; the 0.40 s gap between blasts matches a left-right punch rhythm, and the
left charge starts only 0.06 s after the first blast so the eye is handed from one fist to the other with no dead
frame.

## 3. Camera, screen and lighting

- **Shake** per blast: Intensity 40 maps to shaker magnitude 2.0 (intensity * 0.05), roughness 9, fade-in 0.02 s,
  held 0.35 s. Only the local player is shaken, and only within 50 studs of the caster's root. Two medium shakes
  0.4 s apart overlap slightly, which reads as a "one-two".
- **Lights**: every PointLight is tweened to Brightness 0 and Range 0 over 0.35 s from the frame it appears. The
  light is therefore a decaying flash, never a steady glow: brightest on the contact frame, gone before the smoke.
  Charge light 1.4 brightness (small), blast light 3 brightness / Range 10 (roughly the blast diameter).
- No FOV change, blur, colour correction or highlight in this variant.

## 4. Mesh VFX (blast model, 10 layers, all fired at the blast frame)

Every layer is a `Model{Start, End}`; a clone of Start tweens to End's Size and CFrame while fading to
transparency 1. Offsets below are relative to the model pivot; "fwd" is along the caster's look direction
(negative = behind the pivot). MeshParts are Neon and get recoloured to the energy colour; decal layers keep
their authored colour.

| Layer | Asset | Start size -> End size | Start fwd -> End fwd | Dur / ease | Start transp | Read |
|---|---|---|---|---|---|---|
| meshModel | mesh 121387125059545, double-sided | (1.86, 0.84, 1.54) -> (8.93, 8.73, 8.61) | +4.49 -> -4.26 | 0.1 s (default), Cubic Out | 0 (default) | 5x growth in 6 frames, fully opaque: the white-hot core pop |
| Ring | mesh 5370376390 | (1.58, 1.90, 1.58) -> (7.86, 0.10, 7.86) | +1.10 -> -2.53 | 0.25 s Quint Out | 0 | tube collapses into a paper-thin 7.9 stud ring: classic shock ring |
| Model (disc) | mesh 84070513778170, double-sided | (3.13, 1.05, 3.13) -> (6.39, 0.04, 6.39) | +0.53 -> -1.83, 0.8 below | 0.3 s Cubic Out | 0.9 | faint second ring, slightly later and lower, adds thickness |
| Circle | mesh 750305703 | (0.17, 0.13, 0.17) -> (9.55, 0.52, 9.55) | +4.00 -> -4.13 | 1.349 s Sine In | 0.83 | slow, faint 9.5 stud ring that accelerates outward: the lingering pressure wave |
| SideRight / SideLeft | mesh 5769821635 | (1.99, 0.04, 0.45) -> (7.51, 0.04, 3.30) | +3.89 -> +0.73; x from 1.9 to 3.2 right (mirrored left: 0.9 to 2.6), y -1.08 -> +0.10, roll +-18.9 deg | 0.8 s Cubic Out | 0.9 | two flat blades fanning out sideways and up: side wind "wings" that widen the silhouette |
| Shock (red) | decal tex 9572542664 on mesh 8501563708, decal colour red HDR x2.57 | part (1.43, 0.28, 0.31) -> (0.12, 1.68, 1.88) | -2.56 -> +3.92, pitch -60 -> 0 deg | 0.2 s; part Cubic Out, mesh Sine Out | decal starts at **-2** | a streak 6.5 studs long that flattens into a disc as it lands |
| Shock (white) | same, white HDR x2.35 | (1.21, 0.24, 0.26) -> (0.10, 1.43, 1.59) | -2.67 -> +2.82 | 0.1 s | decal -2 | same motion at twice the speed and 85% size: white core inside the red |
| Model (flash decal) | decal tex 9622368924, extreme HDR white | (0.28, 0.97, 0.97) -> (2.11, 2.11, 2.11) | 0 -> +0.29 | 0.34 s Cubic Out | decal 0.66 | small flare growing 2x at the fist |
| Model (needle decal) | decal tex 8133065785, HDR x3.92 | (0.001, 6.08, 6.09) -> (6.01, 1.34, 1.34), rotated 45 deg | ~0 | 0.12 s, mesh Quint Out | decal 0.3 | a flat 6 stud disc turns into a 6 stud needle in 7 frames: impact-frame cross flare |

Why:
- **Durations are staggered on purpose**: 0.1, 0.1, 0.12, 0.2, 0.25, 0.3, 0.34, 0.8, 0.8, 1.35 s. Three layers end
  inside the first 7 frames (the impact frame), three more by 0.34 s (the body), three linger. One spawn frame
  yields a complete attack-sustain-release envelope with no timers.
- **Start transparency tracks duration**: short layers start opaque (0), long ones start at 0.83-0.9. Anything
  that stays on screen longer is made fainter so it never competes with the flash.
- **Decal start transparency of -2** is a hold trick: the value is tweened from -2 to 1, and anything below 0
  renders fully opaque, so with Cubic Out the decal stays solid for the first ~31% of the tween and only then
  fades. A hold-then-fade curve from a single linear property tween.
- **Axis squash** (Ring Y 1.9 -> 0.1 while X/Z grow 5x): volume moves from length into radius, which sells
  expansion far better than uniform scaling.
- **Travel along the look axis** of 3-8 studs while scaling: a ring that only scales looks pinned; one that
  slides reads as a pressure front. Several layers start ahead of the pivot and finish behind it (see Gaps for
  the facing caveat).

## 5. Particle stack

### Charge (attachment on the fist, continuous while enabled, ~0.22 s)

All locked to the part, so the glow rides the arm through the animation.

| Emitter | Texture | Rate | Lifetime | Size | Other | Role |
|---|---|---|---|---|---|---|
| Charge | 8625342224 | 51.8 | 0.097 | 3.2 -> 0.34 | LE 1, transp 0.8 -> 1, ZOffset 3, TimeScale 0.75 | soft halo shrinking inward |
| Wind | 1084996976 | 120 | 0.058-0.232 | 2.57 -> 0 | Brightness 5, VelocityPerpendicular, RotSpeed +-104, Squash 1.7 -> 3, hard cut at 72% life | fast converging swirls |
| WindUp | 1084999891 | 36 | 0.139-0.208 | 5.94 -> 0 | Brightness 5, transp 1 -> 0.51 -> 1 | large outer gather ring |
| 8X | 15370111476 (4x4 flipbook, one-shot, 90 fps) | 44.8 | 0.067-0.117 | 1.0 -> 2.66 | Brightness 3, LE 0.55 | crackle sprite |
| BitsClose / Bits | 13712002093 | 150 / 50 | 0.1-0.3 | 1.75 -> 0 | Brightness 15, Speed 0, Squash 0.49 +-0.41 | hot core specks |
| Emit1 | 13711999895 | 2 | 0.31 | 1.74 -> 2.42 -> 0 | invisible for 58% of life then snaps opaque, Squash spike 1.43 at 80% | delayed "glint" that pops as the charge ends |

Why: every size curve shrinks (3-6 studs down to 0) with zero speed, so the motion is purely "energy collapsing
into the fist". Lifetimes are 0.06-0.3 s so the whole thing dies within 0.3 s of being disabled, exactly when the
blast appears. ZOffset 3 pulls it in front of the arm so it is never hidden by the character.

### Blast (about 100 emitters, each emitted once; EmitCount mostly 1-5)

House style: Speed near 0 with size growing from 0 on a 12-key ease-out curve, `VelocityPerpendicular`
orientation, random rotation +-360. The emitter is a stamped, expanding card, not a moving particle.

| Role | Count | Typical values | Example textures |
|---|---|---|---|
| Impact frame flashes | ~12 | lifetime 0.03-0.1, EmitCount 1-3, size 0 -> 3-5.3 (or 4.8 -> 0), Brightness 7-25, LE 1 | 16892231149, 16892226410, 82623418759453, 16879949189 (4x4), 78314159936585 (flare, Brightness 25) |
| Star streaks | 2 | lifetime 0.05, Speed 105, Drag 21, size 6.1 -> 0.7, Squash to -2.8, VelocityParallel, Brightness 4 | 17448698692 |
| Shockwave cards | ~20 | lifetime 0.2-0.8, EmitCount 1-3, size 0 -> 3.9-5.3, transp 1 -> 0.28 -> 1, LE 1, ZOffset 1 | 10529371971, 10149702982, 103416690981327, 13280251453 |
| Dark contrast cards | ~6 | same shapes with LightEmission -0.3 to -1, Brightness 0 | 17721874069, 119469865097672, 97463521190262 |
| Forward wind rings | ~18 | Speed 3-13 forward, Drag 5.9, lifetime 0.2-1.6, size 0 -> 3-5.9, RotSpeed 23-235 (one at 2600-5100), SpreadAngle 5-25 | 94127130628036, 87502307350831, 134884555599758, 102133554299530 |
| Big shock discs | 3 | lifetime 0.11-0.21, Speed 5-7, size 0 -> 8.4 / 9.2 / 13.4 | 99893018273288, 11820076505, 83840274526878 |
| Speed lines | ~8 | VelocityParallel, Speed 35-63, lifetime 0.1-0.34, Squash up to 3, EmitCount 1-4 | 8415143764, 73506891738239 (4x4), 15347951850, 119049425726439 |
| Smoke | 4 | EmitCount 4-10, Speed 9.6-44, Drag 3-4, lifetime 0.1-0.82, size 0 -> 1.3-2.4, LE 0.1-0.35 | 110895518751204, 129240015273477, 92400226165208 |
| Energy core (launch part) | ~25 | Brightness 13-55, 4x4 flipbooks, lifetime 0.15-0.77, size 0 -> 4.5-10.2 | 17248900410, 14762708319, 15416043805, 16382762837, 98380369997356 |
| Sparks / specks | ~8 | EmitCount 5-35, Speed up to 100, Drag 5-20, lifetime 0.05-1.2, size 0.08-1.6 -> 0, Squash stretch | 5076152048, 13712004045, 13080042470 (35 at once, size 0.085), 11448304274 |
| Lingering embers | 2 | EmitCount 7 each, lifetime 1-2, Speed 3-30, Drag 5, size 0 -> 3.3 -> 0, SpreadAngle 90 / 180 | 13712002093 |

Delays: only three emitters use `EmitDelay` (0.05 and 0.1 s) for a second, slightly later shock and two wind
streaks, so the blast has a faint double-beat.

Why it reads: a 1-3 frame white flash, then high-contrast pairs (each bright additive card has a dark twin at the
same size with negative LightEmission, which keeps the shape visible against bright skies), then forward-moving
rings that carry direction, then a few 1-2 s embers so the effect does not vanish abruptly.

## 6. Beams, sound, scripting

- **Beams**: the blast model contains a `beam` sub-model with four cone beams (tex 10240434007, Width 17.5 ->
  1.46, LightEmission 1, TextureSpeed 5.06), all `Enabled=false`. Nothing in this script enables them: dead
  content left from an earlier version.
- **Sound**: charge snd 8634774193 at 2x pitch with a flanger (short, metallic rise), blast snd 134338756460577.
  A third sound `Explode` (snd 5801257793, speed 2.5, volume 0.7) is stored but never played.
- **Technique**:
  - *Charge then release, speed-scaled*: one helper builds the charge on a limb and returns it; the caller waits
    `window / Speed`, switches the emitters off (so live particles finish naturally) and spawns the blast.
  - *Cancel gate*: the blast only fires if the character still carries the "move active" status after the wait.
  - *Side offset parameter*: the same blast function is called with +0.75 then -0.75 studs lateral offset.
  - *Local recolour*: a module-level function walks the clone and sets every emitter/beam/trail to a flat
    ColorSequence of the energy colour, and every part/light Color, unless tagged `DontColor`.
  - Blast is parented to the debris folder at a fixed world CFrame (does not follow the caster); the charge is
    parented to the limb (follows it).

```luau
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")

local function fadeLights(root: Instance, seconds: number)
	for _, item in root:GetDescendants() do
		if item:IsA("PointLight") then
			TweenService:Create(item, TweenInfo.new(seconds), { Brightness = 0, Range = 0 }):Play()
		end
	end
end

local function startCharge(template: Attachment, limb: BasePart, tint: Color3): Attachment
	local charge = template:Clone()
	charge.Position = Vector3.new(0, -1.5, 0) -- just past the hand
	charge.Parent = limb
	fadeLights(charge, 0.35)
	Debris:AddItem(charge, 3)
	return charge
end

local function stopCharge(charge: Attachment)
	for _, item in charge:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Enabled = false -- let live particles finish
		end
	end
end

local function punchCombo(character: Model, speed: number, isStillActive: () -> boolean, blast: (side: number) -> ())
	local right = startCharge(script.Charge, character["Right Arm"], Color3.new(1, 0, 0))
	task.wait(0.22 / speed)
	stopCharge(right)
	if not isStillActive() then
		return
	end
	blast(0.75)
	task.wait(0.06 / speed)
	local left = startCharge(script.Charge, character["Left Arm"], Color3.new(1, 0, 0))
	task.wait(0.34 / speed)
	stopCharge(left)
	blast(-0.75)
end
```

## 7. Why it works / what to steal

- Anticipation (0.22 s converging charge) -> 1-3 frame flash -> 0.3 s body -> 1-2 s residue, all from two
  spawns.
- Lights are flashes: tween Brightness and Range to 0 over 0.35 s from spawn.
- Mesh layers with staggered durations (0.1 to 1.35 s) and transparency rising with duration.
- Dark twins behind bright cards for value contrast.
- One blast asset reused with a mirrored offset.

Flaws:
- The flat recolour replaces every authored ColorSequence, so grey value steps (#4d4d4d to #e8e8e8) and black
  speed lines all become the same tint unless tagged; shading between layers then relies on Brightness and
  LightEmission only (tags are not in the extract, see Gaps).
- `meshModel` carries authoring data for a 0.82 s spinning layer starting at 0.89 transparency, but the mesh
  helper only reads `Duration` and `StartTransparency`, both missing here, so it plays as a 0.1 s opaque pop.
- Dead beams and an unused sound ship with the module.
- No distance culling: ~100 emitters and 10 tweened meshes spawn twice for every client regardless of range.
- The light fade is issued twice on the charge.
- 3 s and 4 s cleanup for effects whose longest element is 0.3 s and 2 s.

### Rules
1. Scale every wait by the animation speed parameter; never scale particle lifetimes.
2. Stop a charge by disabling emitters, not destroying the attachment, and keep its lifetimes under 0.3 s.
3. Re-check the move's active status after each wait before spawning the payoff.
4. Give each mesh layer its own duration; cover 0.1 s, ~0.3 s and ~1 s bands.
5. Start transparency rises with duration (0 for 0.1-0.25 s, 0.8-0.9 for 0.8 s and above).
6. Squash one axis toward 0 while the other two grow 4-5x.
7. A negative decal start transparency gives a hold before the fade.
8. Blast lights: Range about equal to blast radius, fade to 0 within 0.35 s.
9. Shake: 0.35 s, intensity 40, range 50 for a medium melee blast.
10. Mirror a two-handed move by parameterising the lateral offset, not by duplicating assets.

### Anti-patterns
- Shipping disabled beams and unplayed sounds inside an effect template.
- Authoring attributes for one mesh tool and firing through another that ignores them.
- Flat recolouring without preserving value gradients.
- No range check before a 100-emitter burst.

## Gaps
- `DontColor` tags are not present in the extract, so which emitters keep their authored colour is unknown.
- The template's authored facing cannot be confirmed without Studio. Offsets are reported assuming the model's
  -Z is the caster's look direction (how the pivot is applied); under that reading the rings sweep from in front
  of the fist back over the caster.
- Emitters with LightEmission below 0 or above 1 (values from -4 to 1) are reported as stored; their exact render
  result was not verified.
- Tween style used by the dispatcher's generic "Tween" effect was not read; durations are exact.
