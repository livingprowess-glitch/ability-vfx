# ArmDetach

Grab-and-rip finisher: a blunt contact hit, a two second "squeeze" hold, then a red burst with flying blood arcs,
screen flash and a 1.4 s blood fountain. 447 emitters (275 of them are five copies of one 55-emitter splash), 5 mesh
layers, 25 trails on 5 path-driven droplets, 1 sound.

## 1. What the player sees

The caster's arm lunges with speed lines and a small grey-orange impact 3 studs in front of them, shockwave rings
keep pulsing there for two seconds while a squeezing sound plays, then the target erupts: a red star flash, wind
rings up to 36 studs wide, five blood streaks arcing to the ground and splashing, the screen flashing dark red and
desaturating for a moment, and droplets spraying upward for another 1.4 s. Category: **grab / execution hit-react**.

## 2. Timeline

`Fire(ctx, {Character: Model, Target: Model})`. Returns immediately if either model or either root part is missing.
No speed parameter: the timings are fixed to one animation.

| t (s) | what fires | values |
|---|---|---|
| 0 | `Dust` model at caster root CFrame, in `workspace.Debris` | 12 emitters, floor part 2.5 below and 5.1 studs in front of the root; destroyed at 5.0 |
| 0 | `AttackSpeedLines` attachment parented to caster `Right Arm` | Line1 x1, Shards x3 (EmitDelay 0.03); destroyed at 3.0 |
| 0.017 | `hit` part at root * (0, +0.35, -3.25) (3.25 studs in front, chest height) | 23 emitters, one-frame burst; destroyed at 5.017 |
| 0.034 | `enablepart` at the same offset, emitted through the curve runtime | 44 emitters: 1 burst each, then streaming for 2.0 s (smoke group 1.25 s); destroyed at 5.034 |
| 0.167 | Sound `Squeeze` on caster root | snd 2698157893, PlaybackSpeed 0.9, Volume 1.2 |
| 0.167 - 2.05 | Hold: only the 2 s shockwave/wind stream and the sound | 1.883 s wait |
| 2.05 | `Model` at target root * (0, 0, -0.5), emitted through the curve runtime | 5 meshes, 5 droplet paths, 91 burst emitters; destroyed at 7.05 |
| 2.05 | Screen shake at caster position | Duration 0.4, Intensity 100, Range 100 |
| 2.05 | If camera is within 35 studs of the caster: screen flash + contrast flash | see section 3 |
| 2.06 / 2.11 / 2.14 / 2.23 / 2.25 | Droplets 1, 2, 3, 4, 5 launch | path EmitDelay 0.01 / 0.06 / 0.09 / 0.18 / 0.20 |
| 2.28 / 2.37 / 2.38 / 2.57 / 2.59 | Droplets land, each fires its 55-emitter splash | flight 0.22 / 0.26 / 0.24 / 0.34 / 0.34 s |
| 2.05, 2.25, ... 3.25 | Physical blood droplets, 7 waves 0.2 s apart | 4-6 per wave (28-42 total) from caster Torso * (1, 0, 0), aimed along the torso's up vector |
| 3.45 | Script returns | |
| 7.05 | Last clone destroyed | splat decals from the physical droplets live 3.6 s after landing |

Total 7.05 s. Structure: 0.03 s contact, 2.0 s hold, about 0.5 s payoff, 1.4 s aftermath.

Why three staggered clones in the first 34 ms (0, 0.017, 0.034 = one frame apart at 60 fps): dust first, impact
shapes one frame later, sustained rings one frame after that. The eye reads a 3-frame "pop" instead of one flat
frame (inferred).

## 3. Camera, screen and lighting

| effect | numbers | why at this moment |
|---|---|---|
| Shake | Intensity 100 (shaker magnitude 5.0, roughness 9, fade-in 0.02 s, position influence 0.55, rotation 0.18), 0.4 s, Range 100 | the strongest value in this batch; reserved for the rip after 2 s of stillness. Nothing shakes on the first contact, so the payoff is not diluted |
| Screen flash | full-screen frame, colour (170, 0, 0), transparency 1 -> 0.5 in 0.2 s, hold 0.05 s, -> 1 in 0.2 s (0.45 s total) | dark red at half opacity tints the view instead of blinding it; the 0.2 s fade-in is slow enough to feel like a swell, not a strobe |
| Contrast flash | ColorCorrection: Brightness 0.1, Contrast 2, Saturation -1, tint (163, 163, 163) reached in 0.1 s; revert starts at 0.05 s and takes 0.1 s; removed at 0.25 s | a 3-9 frame black-and-white, high-contrast impact frame. Stacked under the red overlay it gives a red-on-monochrome look |
| Distance gate | both flashes only when the camera is within 35 studs of the caster | spectators further away keep a clean screen; shake uses its own 100 stud range |

No lights, no FOV change, no blur.

## 4. Mesh VFX (all inside `Model`, t = 2.05)

`Model {Start, End}` pairs driven by the curve runtime: size, relative CFrame and transparency interpolate over
`EffectDuration` with the default ease-out cubic; `Part_RotSpeed` is a spin in rad/s on axes that received a random
initial rotation (the runtime applies the rotation term twice, so visible spin is double). Heights are relative to
the model root (= target root); the group sits about 2 studs in front of it.

| layer | mesh / texture | look | size start -> end | height start -> end | rotation | dur | transparency |
|---|---|---|---|---|---|---|---|
| meshModel (ground ring) | mesh 121387125059545 | Neon white, double sided | 7.46 x 3.39 x 6.18 -> 35.85 x 4.75 x 34.57 | -1.30 -> -0.01 | random yaw 0-720, spin 5.65 -> 1.61 rad/s | 0.74 | 0.85 -> 1 |
| ShootMesh | mesh 4681227436 | Neon white | 4.80 x 2.88 x 4.80 -> 24.35 x 7.2 x 24.35 | -1.32 -> -0.81 | random yaw 0-360, spin -4.2 -> 0 rad/s (opposite direction) | 1.9 | 0.85 -> 1 |
| Wind | mesh 5922911496 | Neon `#f8f8f8` | 11.26 x 6.76 x 12.08 -> 21.23 x 12.75 x 22.78 | -0.75 -> +2.41 | yaw 90 -> 165 (75 degree twist) | 1.42 | 0.9 -> 1 |
| DecalMesh | mesh 8501563708 + decal tex 12318427672 (white x10 HDR) | decal only | 7.86 x 5.02 x 5.03 -> 9.03 x 25.30 x 25.33 | -0.51 -> -1.54 | random 0-720 about the long axis, spin 6 -> 0 rad/s | 1.3 | decal 0.82 -> 1 |
| Kick | mesh 8501563708 + decal tex 9572542664 (white x100 HDR) | decal only | 3.92 x 1.47 x 1.47 -> 0.43 x 7.70 x 7.70 | +4.58 -> -3.16 | fixed (0, 90, 90): long axis vertical | 1.0 | decal 0.85 -> 1 |

Why:
- **Size**: the two flat rings end at 36 and 24 studs wide, 5 x their start, while staying under 8 studs tall. Wide
  and flat means the shock travels along the ground and never hides the two characters.
- **Rotation**: the rings counter-rotate (+5.65 vs -4.2 rad/s) and both decelerate to near zero; opposite spin makes
  overlapping transparent shells shimmer instead of looking like one rigid disc. Random start yaw hides seams.
- **Position**: `Kick` starts 4.6 studs above the root as a 3.9 stud vertical streak and ends 3.2 studs below it as
  a 7.7 stud disc: a 7.7 stud drop in 1 s (ease-out, so most of it in the first 0.3 s) that reads as something
  slamming into the floor. `Wind` does the reverse (rises 3.2 studs while doubling), carrying the eye upward
  toward the blood fountain.
- **Transparency**: every layer starts at 0.82-0.9. Mesh layers are barely-there motion cues; the red particles own
  the contrast.
- **Durations** 0.74 / 1.0 / 1.3 / 1.42 / 1.9 s: staggered so the shells peel away one by one.

The same `Kick` / `meshModel` / `DecalMesh` trio (same ids, smaller sizes) appears in the 360Lightning module: it
is a shared "ground shock" kit scaled per ability (about 2.4 x here).

## 5. Particle stack

### 5a. Lunge (t = 0)

| where | name | tex | N | life | size | notes |
|---|---|---|---|---|---|---|
| Right Arm | Line1 | 97119816149363 (2x2) | 1 | 0-0.2 | 1.61, Squash -1 | LockedToPart, VelocityParallel, Br 15: a streak glued to the arm |
| Right Arm | Shards | 72538986598009 (2x2) | 3 | 0.01-0.05 | 1.65 | Drag 51, EmitDelay 0.03 |
| Dust floor | Smoke x4 | 125085407527682, 70406282944999, 85059017229425, 101885835391776 | 3, 8, 4, 9 | 0.24-0.95 at TimeScale 0.3-0.5 | 0 -> 1.8-5.2 | speed 15-97, drag 4.7-14.7, LightInfluence 0.75-0.9, ground-colour attrs |
| Dust floor | 2, 2x, 2xx, 3, 5xx (flat rings) | 10859315454, 8904012224, 10149702982, 8048608283, 12404181199 | 1-2 | 0.04-0.69 | 0 -> 6-14 | dark grey, LE 1 |
| Dust floor | Impact x2, 1 (streaks) | 89336281498216, 129238107177914, 8708744804 | 2, 1, 5 | 0.02-0.07 | 0 -> 4-5 | speed 182-316, drag 12-48 |

Why: tiny (1.6 stud) and short (under 0.2 s). The lunge only needs direction; LockedToPart keeps the line on the
moving arm.

### 5b. Contact (`hit`, t = 0.017): grey with a little orange, all 3-7 studs, life 0.03-0.7 s

| group | names | tex | N | life | size |
|---|---|---|---|---|---|
| rings (11) | shockwave | 134323380005873, 134331135780741, 80216495702435, 123667589944968, 103517272574292 | 1 each | 0.03-0.73 | 0 -> 4.8-6.7 |
| impact (11) | Impact27 x5, Impact158, Full Shockwave, Hit Blunt x2, Wind18, Emit | 16892268625, 111843680360183, 14005262616, 10529371971, 6820821916, 118726955290846, 14712560199 | 1-5 | 0.04-0.33 | 1.2 -> 3.7, 4 -> 0 |
| WaveReal | | 13584871267 | 2 | 0.07-0.14 | 1.4 -> 6.3 |

Colours: grey `#7e7e7e / #979797 / #cacaca` with two orange accents `#ff6030 / #ff6b26`. Same ring texture is
layered with five lifetimes (0.03, 0.06, 0.12-0.18, 0.19-0.58, 0.26-0.40) so one burst leaves rings at five stages
of expansion. No red yet: the grab is a blunt hit, and withholding red makes the rip's red new.

### 5c. Squeeze hold (`enablepart`, t = 0.034, 44 emitters)

Same ring/wind family as 5b, but every emitter has `EmitDuration = 2` (smoke group 1.25): after its 1-4 particle
burst it is switched on and streams at its own Rate (mostly 6-7 per second, range 3.5-24) for 2 s.

| group | count | colour | life | size | notes |
|---|---|---|---|---|---|
| Main/Shockwave | 9 | dark grey `#4a4a4a`, two light `#cbcbcb` | 0.04-1.05 | 0 -> 4.8-6.7 | ZOffset 2 |
| Main/Wind + Impacts | 9 | grey, 3 orange `#ff5f2f` | 0.04-0.74 | 1.5 -> 4.6 | `Burst` N 4, LockedToPart |
| Wind | 12 | grey, 2 orange | 0.06-0.79 | 0 -> 7.75 | |
| Smoke (+ child attachment, 4.1 studs forward and 3.4 down = ground under the target) | 13 | grey `#616161`-`#d4d4d4` | 0.2-2.8 | to 9-14 | sink -3 to -20, FacingCameraWorldUp on some |

Why: at about 7 particles per second per emitter with 0.1-0.5 s lifetimes, there are always 1-3 rings alive per
layer. The result is a continuous pressure pulse at the grab point that fills the 1.9 s hold with almost no
motion from the characters. The stream ends at 2.03 s, exactly when the rip lands at 2.05 s.

### 5d. Rip burst (`Model/rip`, t = 2.05, 78 emitters, red)

Core flash and star (N 1-10, life 0.03-0.5):

| name | tex | N | life | size | notes |
|---|---|---|---|---|---|
| impactswhite (big) | 113574284526942 | 1 | 0.11 | 19.6 -> 0 by 74% | Br 13, ZOffset 5: largest sprite, collapses |
| glow | 16746828489 | 1 | 0.05 | 0 -> 19.4 | ZOffset -2: back glow |
| flare1Glow | 16746843422 | 10 | 0.05-0.09 | 0 -> 10.4 | Br 25, `#ff2a2a` |
| flareFlash | 103225240796839 | 1 | 0.04 | 0 -> 16.2 | Br 8 white |
| rays | 18281681296 | 8 | 0.15-0.41 | 0 -> 14.7 | Br 25, red -> near black over life |
| imapct / impactthinggyy | 75440925439815, 18118762332 | 2 / 2 | 0.05-0.1 | 0 -> 6.9 / 8.1 -> 0 | LightEmission -2.5 (dark) |
| impactobvio / impactee | 16892268625, 73739504588580 | 3 / 2 | 0.09 / 0.25-0.5 | | Br 25-35, red -> black |
| Images/shockwave x2 | 129828090045011, 13272043107 | 1 / 1 | 0.03 | 9.1 -> 16 | 2-frame ring |
| Star32, 136 x2 | 106684436267586, 110092523392015, 73181525653780 | 1-3 | 0.05-0.2 | 4-6 | LockedToPart |
| circle1 / circle2 / blackwave | 97463521190262, 17721874069 | 1 each | 0.07-0.2 | 0 -> 8-10.4 | one red additive, one white with LE -0.7 (dark outline) |

Wind and crescents (`WindsAndStuff`, greys fading to black, LE 1, flat, N 1-3, life 0.06-2.0): flareType x3 (tex
140686870635416, 116298366082478, 95795309194039), crescentType x2 (110353323499128, 14506396096), crescent
(17848837505), crescent2 (10039693328, 0 -> 15), wind x3 (10859315454, 18781673034), flareWind x4 (18781784628,
83729294067012, 109612635415162, 121827314644815), flaresWind3 (16638875175, 0 -> 11.3), ring1 (16477162837).
Their colour sequences run white -> black, which under LightEmission 1 means they fade out by colour as well as by
transparency.

Blood shapes on the body (`character/blood`, `real`, `myBlood`, LockedToPart, colour `#ff4040 / #ff1d1d`):

| names | tex | N | life | notes |
|---|---|---|---|---|
| Images/Splash1 x5, slash splash x2, Images/water, Images/1 | 17408628827, 85239189459475, 74154593356933, 17496393760, 137469139444626, 79597545966318 | 1-4 | 0.1-1.6 | flipbook splashes, Brightness 0.1 (matte, reads as liquid not light), opaque then fading from 15-35% |
| Energy Esque x5 | 88986059451150, 95352904391913, 81432116407510, 74439364108559 | 1-5 | 0.1-1.2 | speed 4-73, drag 5, red -> black; one set with gravity -47 |
| newaddkili x4 | 16010204912, 91132963511226 | 3-6 | 0.08 | Br 55, speed 76-172, drag 47: 4-stud spurts stopped dead |
| Slash | 97676719837723 | 5 | 0.02 | size 12.6, dark `#280303`: a one-frame black-red slash mark |
| Liq, Liq2, LiqA, BloodRop, BloodMist2 x2, Emit/Enable x2, B3, blood2 | 107890696006145, 135430052658408, 115729846840872, 139572406554811, 75737145293655, 14198059051, 83568995817183, 105582947077747, 117376464810798 | 1-5 | 0.12-1.77 | drops 0.2-2 studs, gravity -7 to -25, LE -0.5 to -1 |

Ground smoke (`Model/Floor/Smoke`, 13 emitters): Smoke x6 (tex 105224678084304, 129479417003210, 111198654916397;
N 3-5; life 0.5-2.5; speed 23-49; drag 2.8-4; sink -7 to -22), wind x5 and shockwave x2 (flat grey rings to
9.8-18.4 studs, life 0.23-1.4).

Why the value plan works: red sprites use Brightness 0.1 (matte liquid) or 12-55 (hot core), dark sprites use
negative LightEmission, and the wind is grey-to-black. So the burst has a bright red centre, black edges and a
neutral envelope; it stays readable against the red screen overlay.

### 5e. Droplet landing splash (`EmitOnFinish`, 55 emitters x 5 droplets)

Fires at each droplet's landing point. Everything is small (1-5 studs) and short (0.03-0.9 s):

| group | examples (tex) | N | life | notes |
|---|---|---|---|---|
| liquid (19) | Blood x4 (97538754874316, 83787962352147, 108683847219084, 108187380266607), Blood2/3 (97882896302924, 114528796951522), Squirt (4231233461, N 25, size 0.11, Squash -1.3, gravity -560), Mist1 (N 10), Puddle (3193359153, N 15, 3.9 -> 4.7 flat, transparency 0.97), Liq/Liq2/LiqA | 1-25 | 0.04-0.52 | near-black reds `#2a0404`, `#580707`; gravity -35 to -560; LE about -0.1 |
| flash and rings (26) | glow x2 (1075864321), Flash (12374646972, LE -5), 1 x3 (17848837505, 17848614566, 17875722355), Wind x2, windy1 / windy1red (128308390985581), Impact252 / 333131l (12385813444, 0 -> 5.7-9), Wave, SmokB1/3 | 1-6 | 0.01-0.83 | 1.5-9 studs; a miniature of the main burst |
| ground bloom (10) | B (84050605709216, N 8, Disc), blood2 (17316354567, N 12), Blood (17304739074, 3.8 flat) | 1-12 | 0.06-0.88 | flat red discs on the floor |

Why: each landing gets its own complete micro-impact (flash + ring + liquid + puddle), so five staggered landings
between 2.28 and 2.59 s extend the payoff by 0.3 s with five small beats.

## 6. Beams / trails: the blood arcs

Five `Droplets` parts sit in a rough ring 3-6 studs around the model root, each facing a different yaw (-100, -30,
35, 65, 150 degrees). Each holds a path object: a start, two control points with tangent handles, and an `End`
attachment about 7-8.7 studs away horizontally and 2.9-3.0 studs down (floor level). A tiny carrier part
(0.02 studs) is moved along that curve over the path Duration, then its `EmitOnFinish` folder is emitted where it
stops. Arc-space interpolation, mirrored-path option on, no projectile mode, no hitbox.

| droplet | launch delay | flight time | authored speed |
|---|---|---|---|
| 1 | 0.01 | 0.22 | 134 |
| 2 | 0.06 | 0.26 | 114 |
| 3 | 0.09 | 0.24 | 122 |
| 4 | 0.18 | 0.34 | 87 |
| 5 | 0.20 | 0.34 | 87 |

Each carrier has two attachments 1.16 studs apart and five trails between them (all FaceCamera, enabled when the
droplet launches):

| trail | tex | colour | brightness | lifetime | width scale | role |
|---|---|---|---|---|---|---|
| Beam100 (hot) | 90005435621636 | `#ff4b4b` -> `#751818` | 100 | 0.04 | 1 -> 0.75 -> 0 | white-hot head, 2-3 frames long |
| Beam100 | 90005435621636 | same | 12 | 0.08 | 1 -> 0.55 -> 0 | body |
| 1 | 11547159458 | `#ff0e0e`, LE 0.35 | 45 | 0.13 | 0 -> 0.26 at 5% -> 0.16 -> 0 | thin core line, static texture |
| Beam116 (dark) | 135648138924396 | `#6d1c1c` | 35 | 0.09 | 0.55 -> 0 | dark outline |
| Beam116 | 86702035192688 | `#e22b2b` | 15 | 0.12 | 1 -> 0.47 -> 0 | soft outer |

Why: trail lifetimes of 0.04-0.13 s at about 30-40 studs/s of real travel give streaks 1.5-5 studs long: a comet,
not a ribbon. Five stacked trails with different lifetimes make a taper: the brightest layer is the shortest, so the
head is hot and the tail cools to dark red. Staggered launches (0.01 to 0.20 s) and two flight speeds make the
spray look organic instead of a synchronised star.

## 7. Sound

One sound in the module: `Squeeze` (snd 2698157893) at t = 0.167, PlaybackSpeed 0.9 (pitched down for weight),
Volume 1.2, parented to the caster root. There is no impact sound for the contact or the rip in this module
(see Gaps).

## 8. Scripting technique

- **Parameters**: caster and target models. Opening pieces are placed from the caster root (hit point is assumed to
  be 3.25 studs ahead), the payoff from the target root. Nothing is welded: all clones are static in
  `workspace.Debris`, which is safe because both characters are locked in the grab animation.
- **Follow**: only `AttackSpeedLines` (parented to the arm) follows a limb.
- **Stream via attribute**: the hold is not scripted frame by frame. Emitters carry `EmitDuration = 2`; the emit
  call bursts them, enables them, and disables them after that time.
- **Path-driven droplets**: authored bezier paths with on-finish emit folders; the script only calls emit on the
  model.
- **Physical droplets**: 7 calls to the shared blood effect, 0.2 s apart. Each spawns 4-6 unanchored droplet parts
  with a trail, velocity = (direction + random offset up to 0.5 per axis) * 5-30 studs/s, raycasts ahead every
  Heartbeat (10 frames of travel), and on contact hides the droplet and spawns a 1.8-3 stud splat aligned to the
  surface normal for 3.6 s. The whole thing is skipped beyond 300 studs.
- **Distance gating**: full-screen effects only within 35 studs of the caster; shake within 100 studs.
- Unused in the script: a RaycastParams object, RunService/TweenService handles.

Generic versions:

```lua
--!strict
-- Burst, then stream for a while: the "hold" pattern driven by attributes.
local function emitWithHold(root: Instance)
	for _, inst in root:GetDescendants() do
		if not inst:IsA("ParticleEmitter") then
			continue
		end
		local emitter = inst
		local count = emitter:GetAttribute("EmitCount") or 1
		local hold = emitter:GetAttribute("EmitDuration") or 0
		task.delay(emitter:GetAttribute("EmitDelay") or 0, function()
			emitter:Emit(count)
			if hold > 0 then
				emitter.Enabled = true
				task.delay(hold, function()
					emitter.Enabled = false
				end)
			end
		end)
	end
end

-- Full-screen feedback only for nearby cameras.
local function isCameraNear(position: Vector3, radius: number): boolean
	local camera = workspace.CurrentCamera
	return camera ~= nil and (camera.CFrame.Position - position).Magnitude < radius
end
```

```lua
--!strict
-- Move a trail carrier along a quadratic bezier, then fire a landing callback.
local RunService = game:GetService("RunService")

local function flyArc(carrier: BasePart, p0: Vector3, p1: Vector3, p2: Vector3, seconds: number, onLand: (Vector3) -> ())
	for _, child in carrier:GetChildren() do
		if child:IsA("Trail") then
			child.Enabled = true
		end
	end
	local elapsed = 0
	local conn: RBXScriptConnection
	conn = RunService.RenderStepped:Connect(function(dt)
		elapsed += dt
		local t = math.min(elapsed / seconds, 1)
		local a = p0:Lerp(p1, t)
		local b = p1:Lerp(p2, t)
		carrier.Position = a:Lerp(b, t)
		if t >= 1 then
			conn:Disconnect()
			onLand(p2)
		end
	end)
end
```

## 9. Why it works / what to steal

- **Hold, then release**: 2 s of low-intensity grey pulses with no shake and no colour, then the maximum of
  everything at once (shake 100, red, flash, desaturation). The contrast is the effect.
- **Colour budget**: grey and a hint of orange for the grab, red only from 2.05 s.
- **Payoff extended by sub-beats**: main burst at 2.05, five landings from 2.28 to 2.59, seven droplet waves until
  3.25. About 1.2 s of decaying activity from one event.
- **Screen treatment stacked**: monochrome contrast frame (0.15 s) under a half-opacity dark red swell (0.45 s).
- **Matte vs emissive red**: Brightness 0.1 for liquid, 25-100 for the flash core and trail heads.

Flaws:
- Fixed 1.883 s wait with no speed parameter and no cancel check: if the grab is interrupted the rip still plays.
- Shake and the camera-distance test are centred on the caster while the visuals are on the target.
- The physical blood is spawned from the caster's torso (right side, +1 stud on X), not from the target; if that is
  intended (the caster's own arm detaches) the burst model at the target is the odd one out. See Gaps.
- 275 emitters cloned for five splashes; a single shared splash template emitted five times would be lighter.
- The hit point is hard-coded 3.25 studs ahead of the caster instead of using the target or a hit position.

## 10. Rules

1. For a grab finisher, keep the hold phase colourless, small (under 8 studs) and shake-free; spend colour, shake
   and screen effects on the release only.
2. Fill a static hold with stream emitters (Rate 6-7, lifetime 0.1-0.5 s) switched by an `EmitDuration` attribute
   that ends on the release frame.
3. Offset opening clones by one frame each (0, 0.017, 0.034 s): dust, impact, sustained rings.
4. Layer one ring texture at 4-5 lifetimes (0.03 to 0.6 s) to get nested rings from a single burst.
5. Release shake for an execution: Intensity about 100 for 0.4 s; gate full-screen flashes by camera distance (35).
6. Screen flash: coloured overlay to 0.5 transparency, 0.2 in / 0.05 hold / 0.2 out, plus a 0.15 s
   contrast 2 / saturation -1 frame.
7. Blood arcs: 5 carriers, launch delays spread over 0.2 s, flight 0.22-0.34 s, 5 stacked trails with lifetimes
   0.04-0.13 s (shortest = brightest), landing splash emitted on finish.
8. Liquid sprites: Brightness 0.1-2, LightEmission 0 or negative, gravity -35 to -560, lifetime under 0.5 s.
9. Ground-shock meshes: start 0.82-0.9 transparent, 5 x XZ growth, counter-rotating pairs that decelerate.
10. Follow up with 5-7 small droplet waves 0.2 s apart to let the hit breathe out.

Anti-patterns seen:
- Hard-coded waits tied to one animation speed, no interruption handling.
- Duplicating a 55-emitter subtree five times instead of reusing one.
- Feedback (shake, flash gate) measured from a different position than the visual focus.
- Unused RaycastParams and service handles left in the module.

## Gaps

- CollectionService tags are not in the extract; the droplet objects are assumed to be handled by the path runtime
  because their attribute set matches it exactly (inferred).
- Which character loses the arm is not stated: speed lines and physical blood are on the caster, the burst model is
  on the target.
- No hit or rip sound is in this module; they may be played by the server or the animation.
- Per-emitter Rate values for the 2 s streams were sampled (mostly 6-7 per second), not listed one by one.
- Curve attributes are binary blobs; the ones inspected equal the runtime default (ease-out cubic).
