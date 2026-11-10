# LetztStil

**What the player sees.** A three-part name callout pops up beside the caster, then a 72-stud blue light pillar grows out of the ground around them with five spiralling wind beams, a ground storm of rings, smoke and rocks, and a 5.5 s camera shake. The pillar collapses, 25 small glowing orbs curve in from all around and converge on a point beside the caster's back, and a blue burst closes the transformation.

**Category.** Aura / transform (long self-buff cinematic played in world space, no camera takeover).

**Size.** Script 204 lines. 183 instances: 3 templates + 1 attachment + 8 sounds. ~125 ParticleEmitters, 22 Beams, 1 Trail, 2 PointLights, 3 MeshParts.

**Arguments.** `Character`, `Speed` (animation speed multiplier; every `task.wait` between beats is divided by it). No distance cull.

Templates (children of the module):

| Template | Class | Role |
|---|---|---|
| `Text` | Part, invisible, 3 attachments | name callout (3 glyph textures) |
| `LetztBeam` | Model (`Root` primary, `MAINBEAM` mesh, `Fx` model with `BeamEffect`, `WindBeams`, `Beam` parts) | the pillar phase |
| `WingMid` | Attachment, offset (-4.855, 1.613, 0.6) rot (-20, -90, 0) | convergence point, parented to Torso |
| `Projectile` | Model (`Orb / Trail` neon mesh + trail + emitters, `Middle` mesh) | gathering orb |
| `EndParticles` | Model (`Root`, `endletz`) | closing burst |

## Timeline

`S` = Speed argument. Script waits scale with S; emitter `EmitDuration`, tween durations, shake and debris times do **not**.

| t (s) | What fires | Values |
|---|---|---|
| 0 | `Text` cloned to the root part's CFrame, emitted | debris 5 s. Glyph 1 at +0, glyph 2 at +0.07, glyph 3 and its glow group at +0.14 (authored `EmitDelay`). Each glyph lives 5 s |
| 0.8/S | `LetztBeam` cloned to root CFrame | debris 8 s |
| 0.8/S | Lights fade in | both PointLights set to 0 then tweened to authored brightness (4 at range 48, 2 at range 84) over 0.5 s, default Quad Out |
| 0.8/S | Pillar mesh grows | every visible BasePart (only `MAINBEAM`): size (0, 72.1, 0) -> (13.5, 72.1, 13.5), transparency 1 -> 0, 0.5 s |
| 0.8/S | Wind beams open | 10 beams under `WindBeams`: width 0 -> authored (60.2/10.0 and 26.8/0), 0.5 s, enabled |
| 0.8/S | All emitters in the model emitted | every emitter has `EmitDuration` 2.5: one burst of `EmitCount`, then enabled at its `Rate` for 2.5 s. One flash has `EmitDelay` 0.1 |
| 0.8/S | Sounds | `Start` on root; `Theme` cloned onto root at volume 0.1, tweened to 0.8 over 0.4 s; `WindSpin` (looped) on the model's Root |
| 0.8/S | Screen shake | Duration 5.5, Intensity 50, Range 60 studs |
| 3.0/S | `Whoosh` sound; collapse | all beams width -> 0 over 0.5 s then disabled; `MAINBEAM` size -> (0, 72.1, 0) and transparency -> 1 over 0.75 s |
| 3.25/S | `PowerUp_1` sound | pitch 0.65, volume 3 |
| 3.3 (unscaled: 0.8/S + 2.5) | Pillar emitters stop | authored `EmitDuration` |
| 3.867/S | Lights fade out | brightness -> 0 over 0.75 s |
| 3.867/S | Gathering orbs | `WingMid` attachment on Torso (debris 5 s). 25 orbs, one per `task.wait(0.01)` (really one per frame, ~0.42 s at 60 fps). Each travels 1 s along a cubic Bezier into the attachment; at +0.5 s its beams/parts fade over 0.5 s and its emitters stop; debris 1.5 s |
| 5.5/S | `EndParticles` at root CFrame, emitted | debris 4 s; `Disappear` sound; `Theme` volume -> 0 over 1 s |
| 6.3 (0.8/S + 5.5) | Shake ends | |
| 8.8 / 9.5 / 10.8 | Cleanup | `LetztBeam` (0.8+8), `EndParticles` (5.5+4), `Theme` clone destroyed 10 s after it started |

Visible length about 6.7 s at S = 1 (end burst particles live up to 1.25 s).

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Screen shake | 5.5 s, intensity 50, only for clients within 60 studs of the pillar | One long shake instead of pulses: the pillar is a sustained force, not an impact. 5.5 s is chosen so it ends 0.8 s after the closing burst at S = 1, covering pillar, collapse and gathering (inferred). Range 60 is larger than the 35 default because the pillar is 72 studs tall and seen from far |
| PointLight 1 | range 48, brightness 0 -> 4 in 0.5 s, colour #3590ff; -> 0 in 0.75 s at 3.867/S | Tints nearby ground and characters blue so the pillar reads as a light source rather than a sticker |
| PointLight 2 | range 84, brightness 0 -> 2, same colour and timing | Wide low fill; two lights give a hot centre with soft falloff, cheaper than one light with brightness 6 that would clip nearby surfaces (inferred) |

Lights are faded, never snapped, and they fade out 0.87 s **after** the mesh starts collapsing, so the glow lingers past the geometry. No FOV, blur, colour correction or screen flash: the effect is visible to everybody and the caster keeps control.

## Mesh VFX

No Start/End mesh pairs; meshes are tweened directly by the script.

| Layer | Mesh / look | Start -> end | Time, easing | Why |
|---|---|---|---|---|
| `MAINBEAM` | mesh 17298932627 (cylinder-like pillar), Neon, colour #bdd4ce (pale mint-white) | size (0, 72.11, 0) -> (13.5, 72.11, 13.5), transparency 1 -> 0; reversed at collapse | 0.5 s in, 0.75 s out, Quad Out | Height is constant and only X/Z scale, so the pillar "opens" from a hairline to full width instead of rising. Full height on frame one makes it readable from across the map immediately; the 0.5 s widen is the anticipation. Centre sits 32.9 studs above the root so the base is exactly at ground level (root is 3 studs up). Pale neon core against saturated blue particles gives the hot-core / coloured-rim value structure. Slower exit (0.75 vs 0.5) reads as dissipating rather than switching off |
| `Projectile.Orb / Trail` | mesh 81201759750966 (sphere), Neon, #6589ff, 0.388 studs | moved along Bezier, transparency -> 1 in the last 0.5 s | 1 s, Quad Out on the path parameter | Tiny on purpose: the orb is only a head for the trail and emitters |
| `Projectile.Middle` | mesh 116910731309687, 0.369 studs, transparency 0.2, SurfaceAppearance (colour map 100393673976177, metalness 81278968084414, roughness 134437975085013, tint #1e1e1e, EmissiveStrength 40) | same motion | same | An emissive PBR core inside the neon shell so the orb has a bright centre that survives bloom |

## Particle stack

All pillar-phase emitters sit on `BeamEffect` (37.5 x 0.001 x 37.5 invisible plate at ground level) and use `EmitDuration` 2.5. Many have `EmitCount` 0 and rely only on `Rate` (5-25/s typical) with lifetimes of 0.05-0.5 s, so each layer is a strobe of 1-3 live particles that keeps re-drawing a large decal. Almost all are `LockedToPart`.

### Pillar phase, by role

| Role | Emitters (texture) | Count / rate | Lifetime | Size | Motion | Look | Why |
|---|---|---|---|---|---|---|---|
| Ground flash decals | `flash` x5 (81677905571632, 18118762332, 131132020280227, 120020282625226), `Crack` (100666372324288) | rate 5-40, EmitCount 0 | 0.059 (crack 0.161) | 20.8-29.7 -> 0; crack 0 -> 31.7 | speed ~0, VelocityPerpendicular (flat on ground) | Brightness 5-36, LE -0.5 to 1, #2578ff | 0.059 s lifetime at 20/s default rate = constant flicker under the caster; shrinking size pulls the eye to the centre |
| Ground rings / shock | `Ground` x2 (108791779184174, 71570654111653), `Shock` (71337938508028), `ParticleEmitter` (14050611407, PingPong flipbook 45 fps), `Ring` (15426684133), `Impact` x3 (13366469414, 76536046017191) | EmitCount 1-10, rate 7-22 | 0.2-0.5 | 0 -> 24-31 (rings), 0 -> 38/67/87 (impacts), ring 0 -> 103 +-20 | flat, speed 0-10 | blue #3e81ff plus black/grey copies (#050505, #bfbfbf -> #2b2b2b) | Repeating expanding rings sell continuous outward pressure. The black and grey copies under the blue ones add value contrast so the rings read on bright floors |
| Wide wind sheets | `3` (15081702105), `Crescent2` x2 (90221488437066), `1` family (10801256897, 13318950246, 18103054869, 15314587909, 7417145436), `Impactttt` x2 (551638771) | EmitCount 1-15, rate 4-31 | 0.25-1.15 | start 3-20, end 32-69 | flat, speed < 0.3 (one at 2-60 with drag 9) | LE 1, brightness 0-20, transparency never below 0.5 on the large ones | Large, mostly transparent sheets fill the 35-70 stud footprint without hiding characters |
| Smoke skirt | `Smoke2` x2 (16867356453, 96591270925023), `Smoke` (113742813325973), `Dust` x2 (96591270925023) | EmitCount 8-12, rate 12 | 0.15-1.43 | 0 -> 7.3-17.8 | speed 44-132, drag 4-5, EmissionDirection Left/Right, SpreadAngle (0,180) i.e. a horizontal fan | grey #c7c7c7 / #363636, LE 0.1-0.5, brightness 0.1-0.9, peak opacity 0.3-1.0 | Fast launch plus drag 4 = smoke shoots out 20-30 studs then hangs. Low brightness keeps it as a dark base for the neon |
| Rocks | `Rock` x2, `Rock1` (18569840034, 132059607447623) | EmitCount 15, rate 16.9 | 0.157-0.941 | 1.42 +-1.42 (0.78 for Rock1) -> 0 | speed 6-232, drag 7.2, gravity -186 (-102), SpreadAngle 9, RotSpeed +-1148 | LE -1, #7b7b7b, flipbook frame random and frozen (framerate 0) | Narrow 9 degree cone straight up with very strong gravity: debris fountains up and snaps back down in under a second. Frozen random flipbook frame = free shape variety |
| Vertical streaks | `Smudge` dark (12800351319, 2x2), `Smudge` x2 blue (77189927291566), `3` x2 (16056965573) | EmitCount 1-15, rate 20-53 | 0.05-0.5 | 3-10; squash up to +5 (stretch) | speed 16-79, VelocityParallel | brightness 3-25, ZOffset 6 | Stretched, short-lived streaks running up the pillar give the mesh a sense of upward flow that a static neon cylinder lacks |
| Pillar sparks | 2 unnamed (8071207852) | EmitCount 100 each, rate 10 | 0.23-0.5 | 3.5 -> 0 -> 2.3 -> 0 (double blink) | speed 0-140 and 0-421, drag 10 / 20, upward acceleration 1053 | brightness 20, #3a89ff | The only high-count layer. Extreme upward acceleration turns a 360 degree burst into a rising column of glints; the size curve blinks twice so sparks twinkle |
| Camera-facing glow | `GlowFacingCamera` x2 (8708637750), `Rainbow2` x3 (96288653875185, 138111953688137), `AuraBurst` (17226921546), `Flash` (14006783533) | EmitCount 1-2, rate 10-15 | 0.15-1 | 0 -> 16.7 / 33.3 / 27 / 35 / 70 / 106 | speed ~0 | min transparency 0.75-0.96, ZOffset 6-34 | Very large, very faint billboards (peak opacity 4-25 %) pushed toward the camera with ZOffset: a bloom halo that never hides the scene. `Flash` size flickers 88 -> 0 -> 74 -> 0 -> 88 inside 0.2 s for a strobe |
| Rising aura cards | `AH` (16930950211, 8x8), `AH2` (89980205148449), `SpreadBlack` (13323116797), `qimpact10` (128209793618811) | rate 10-100 | 0.35-1 | 5-9 -> 35-63 | speed 31-39, upward acceleration 98-211 | LE 0.6-1, start transparency 0.5-1 | Soft bodies that drift up the pillar and fill its silhouette |

### Callout (`Text`)

| Emitter | Texture | Timing | Values | Why |
|---|---|---|---|---|
| glyph 1 (`text1`, offset (-3.36, 1.0, -1.45)) | 127661532270093 | EmitDelay 0, EmitCount 1 | lifetime 5, size 1.77, speed 1.8 down, drag 6, LockedToPart, brightness 1.5, transparency 1 -> 0.04 at 10 % -> 0 until 68 % -> 1 | Speed with drag 5-6 makes each glyph slide ~0.35 stud and settle: a cheap ease-out entrance with no script |
| glyph 2 (`text2`, (3.04, 0.69, 0.84)) | 117115962793115 | EmitDelay 0.07 | size 1.76, speed 2.2, drag 5 | 0.07 s stagger reads as writing order |
| glyph 3 (`text3`, (-1.55, 2.17, 0)) | 140468646026237 | EmitDelay 0.14 | size 2.24, #7baeff, brightness 2.5 | The last, largest, tinted glyph is the emphasis |
| glyph 3 accent | `Glow` 11503727043 (x3, 0 -> 5.4, 0.8 s), `Lightning` 127661168488425, `HT` 87367467943595 (squash -7 -> 0.75), ring 131041670664485, 114018771450506 | EmitDelay 0.14 | sizes 3.5-5.4, 0.5-0.9 s | A small pop on the final glyph only; the other two stay clean for legibility |

Glyphs fade from 68 % of a 5 s life, so they are fully readable for about 3.4 s: the whole pillar phase.

### Gathering orb (continuous, `Enabled` by default, cut after 0.5 s)

| Emitter | Texture | Rate | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `Orb` | 136909269406866 (8x8) | 18.6 | 0.68-1.58 | 0 -> 0.09 -> 0 | drag 5.9, brightness 22 |
| `Reishi2` | 87301765343114 | 26 | 0.51-0.85 | 0 -> 0.4 -> 0 | VelocityParallel, speed 0-11, drag 5.9 |
| `Fire2`/`Fire24`/`Fire36`/`Fire45` | 14005903992, 13712000835, 16860419961 | 11-17 | 0.12-1.06 | 0 -> 0.9-1.1 | drag 3-32, brightness 10-50 |
| `Spec` | 18268750108 | 17 | 0.05-0.23 | 0.09 -> 0 | brightness 90, ZOffset 3, speed 7-17, drag 16 |
| `Space Smoke 1` | 92739826225814 | 18.6 | 1.48 | 0 -> 0.77 | ZOffset -1, colour #c8d0ff -> near black |
| Flares / `Rainbow` | 108270101876122, 12105193694, 90155137627841 | 3-6 | 0.06-1.7 | 0 -> 1.7-2.9 | ZOffset 0.5, colour ramps to black so additive cards fade by colour |

Sizes are 0.1-3 studs, i.e. 10-30 times smaller than the pillar layers. The contrast in scale between phases is what makes the gathering feel delicate.

### Closing burst (`EndParticles.endletz`)

| Emitter | Texture | EmitCount | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `Glow` | 11503727043 | 3 | 0.8 | 0 -> 13.75 | LE 1, ZOffset 3, transparency from 0.475 |
| `Impact` | 85814758142614 (4x4) | 2 | 0.15-0.6 | 0 -> 8.9 | brightness 55, LE -2, ZOffset 6 |
| `Sparks` | 85814758142614 | 13 | 0.35-1.25 | 2.7 -> 4.5 | speed 2-57, drag 4, VelocityParallel, brightness 45, LE -2 |
| `Lightning` x2 | 108567019262841, 127661168488425 | 3 / 1 | 0.15-0.5 | 0 -> 12.9 / 8.9 | first one blinks 3 times through its transparency curve |
| `HT` | 87367467943595 | 3 | 0.7-0.9 | 0 -> 11.6, squash -7 -> 0.75 | horizontal line that snaps open |
| `Reishi1`/`Reishi2` | 136909269406866, 87301765343114 | 15 / 15 | 0.4-1.2 | 0 -> 0.55 / 3.4 -> 0 | speed 6.5-87.5, drag 7, upward acceleration 19-27 |
| ring, wave | 131041670664485, 114018771450506 | 2 / 2 | 0.5-0.7 | 10.7 / 0 -> 9.6 | |

About 45 particles total, 9-14 studs: a body-sized pop, not another screen-filler, because the pillar already was the climax.

## Beams and trails

| Group | Count | Geometry | Texture / look | Script |
|---|---|---|---|---|
| `WindBeams` | 5 pairs (10 beams), parent attachments rotated -125, -50, 10, 70, 145 degrees about Y | each runs from a point ~29 studs out and 22-39 studs along, to 2.5 studs from centre; `CurveSize0` -20 / -53.6 so it arcs | 105056145295155 and 85647077653207, width 60.2 -> 10.0 and 26.8 -> 0, TextureSpeed -1.3 / -2, TextureLength 0.5, LE 1, brightness 2, min transparency 0.89-0.91, FaceCamera | width 0 -> authored over 0.5 s at 0.8/S; -> 0 over 0.5 s at 3.0/S |
| `Beam` part (pillar beams) | 12 beams from ground to 76-87 studs up, widths 9.6-45.7, textures 12781750620, 14050983225, 16892584726, 88405378022930, 16056965573, 138061581256149, 98640898584176, 82491966155708, 99022465202099, 71610892812782, 85647077653207, 134099913986664, scroll speeds -3 to 6 | authored `Enabled = false` | | **Never enabled by this script** (only `WindBeams` beams are switched on, and the legacy emit path ignores beams). They carry authoring-tool attributes (`Duration` 2.5, `Width0_Start/End`) meant for the newer emit path. See Flaws |
| Orb trail | 1 Trail between attachments 1.7 studs apart | 9541055154, lifetime 0.5, LE 1, #217aff, FaceCamera, width scale 1 -> 0.56, transparency 1 -> 0 at 5 % -> 1 | follows the Bezier; fades with the part |

Five wide, 90 % transparent beams with five unevenly spaced yaw angles and negative texture speed (scrolling toward the centre) make a vortex being drawn into the pillar. Uneven spacing (75, 60, 60, 75, 90 degrees) avoids a propeller look.

## Sound

| Sound | Id | Pitch | Volume | When | Note |
|---|---|---|---|---|---|
| `Start` | 6869983703 | 1.1 | 1.5 | 0.8/S | ignition |
| `Theme` | 9753187109 | 1 | 0.1 -> 0.8 in 0.4 s; -> 0 in 1 s at 5.5/S | 0.8/S | music sting parented to the root part, so it is positional. Fade in avoids a click; destroyed after 10 s |
| `WindSpin` | 5113213873 | 1 | default | 0.8/S | looped; it only stops because its parent model is destroyed at 8 s |
| `Whoosh` | 9125806414 | 1 | 2 | 3.0/S | marks the collapse |
| `PowerUp_1` | 9058751039 | 0.65 | 3 | 3.25/S | pitched down 35 % for weight; leads the gathering by 0.62 s |
| `Disappear` | 2162238854 | 2.1 | 1 | 5.5/S | pitched up to a short "tick" for the closing pop |
| `Throw`, `Finished` | 608600954, 1085613132 | | | never played | leftovers |

## Scripting technique

- **Grow-in by caching authored values.** For lights, visible parts and beams the script reads the authored value, zeroes it, then tweens back. The artist authors the final look; the script supplies the entrance. Reuse this everywhere.
- **Bezier convergence with a tweened parameter.** One NumberValue per orb is tweened 0 -> 1; its Changed handler evaluates the curve and orients the orb along the tangent by sampling slightly ahead. Start = target offset by a random box of +-15, +-10, +-15 studs; the two control points sit at 25 % and 75 % of the straight line and are pushed sideways by 3 and 6 studs in the same direction, so every path is a C-curve, half bending left and half right. Quad Out on the parameter means orbs arrive decelerating.
- **Fade before arrival.** Orbs start fading at 0.5 s of a 1 s flight, so they are invisible when they reach the target and no pop-off is seen.
- **Follows the character?** No. Text, pillar and end burst are placed once at the root CFrame and stay in the world; only the gathering target is an attachment on the Torso, and each orb's target is sampled once at spawn.
- **Cleanup.** Every clone goes through the debris helper with a fixed lifetime (5, 8, 1.5, 4 s).

Generic version of the convergence:

```lua
local TweenService = game:GetService("TweenService")

local function cubicBezier(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local u = 1 - t
	return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3
end

local function flyInto(orb: Model, target: CFrame, rng: Random, flightTime: number)
	local start = target * CFrame.new(rng:NextNumber(-15, 15), rng:NextNumber(-10, 10), rng:NextNumber(-15, 15))
	local side = if rng:NextInteger(0, 1) == 0 then -3 else 3
	local c1 = start.Position:Lerp(target.Position, 0.25) + Vector3.new(side, 0, 0)
	local c2 = start.Position:Lerp(target.Position, 0.75) + Vector3.new(side * 2, 0, 0)

	local alpha = Instance.new("NumberValue")
	alpha.Parent = orb
	alpha.Changed:Connect(function(t)
		local here = cubicBezier(start.Position, c1, c2, target.Position, t)
		local ahead = cubicBezier(start.Position, c1, c2, target.Position, math.min(t + 0.001, 1.001))
		orb:PivotTo(CFrame.lookAt(here, ahead))
	end)
	TweenService:Create(alpha, TweenInfo.new(flightTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = 1 }):Play()

	task.delay(flightTime * 0.5, function()
		for _, item in orb:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item.Enabled = false
			elseif item:IsA("BasePart") then
				TweenService:Create(item, TweenInfo.new(flightTime * 0.5), { Transparency = 1 }):Play()
			end
		end
	end)
end
```

## Why it works / what to steal

1. **Three scales in sequence.** Pillar layers are 20-100 studs, orbs 0.1-3 studs, closing burst 9-14 studs. Big -> tiny -> medium gives the 6 s sequence a shape; a second big burst at the end would flatten it.
2. **Name callout first, 0.8 s alone.** The glyphs appear 0.8/S before anything else and stay readable 3.4 s, so the identity of the move is established before the screen fills.
3. **Full height on frame one, widen over 0.5 s.** Scale X/Z only on a tall neon mesh for an instantly readable pillar with built-in anticipation.
4. **Sustain = `EmitDuration`, not loops.** Each layer bursts once and then runs at 5-25/s with 0.05-0.5 s lifetimes for 2.5 s. One attribute per emitter gives a sustained storm with at most a few live particles per layer.
5. **Dark copies under bright layers.** Rings and impacts exist in blue, grey and near-black versions with LE from -2 to 1, so the effect holds its shape on any floor colour.
6. **Huge faint billboards for bloom.** 17-106 stud cards at 4-25 % peak opacity with ZOffset 6-34.
7. **Staggered exits.** Emitters stop at 3.3 s, mesh and beams collapse 3.0-3.75 s, lights fade 3.87-4.6 s. Nothing ends on the same frame.
8. **Sound leads the visual by 0.25-0.6 s** on the gathering (`PowerUp_1` at 3.25, orbs at 3.867).
9. **Fade moving props before they arrive.**

## Flaws / anti-patterns

- **12 authored pillar beams never render.** They are disabled in the template and the script only enables beams under `WindBeams`; at 3.0/S it even tweens their width to 0. Either emit the model through the newer path (which plays beam attributes) or enable them explicitly. A future build should not copy the dead layer.
- **Mixed time bases.** Script waits divide by `Speed` but emitter durations (2.5 s), tweens, shake (5.5 s) and debris do not. At S = 2 the pillar mesh collapses at 1.5 s while particles still run until 2.9 s and the shake outlasts the move by 2.75 s.
- **No distance cull** although the model holds ~90 emitters and 22 beams.
- **One connection and one NumberValue per orb**, with a yield inside the Changed handler; 25 orbs is fine, but one Heartbeat loop over a table would be cleaner.
- `task.wait(0.01)` is below one frame, so spawn spacing is frame-rate dependent (0.42 s at 60 fps, 0.21 s at 120 fps).
- The looped wind sound is never stopped or faded; it cuts off when the model is destroyed at 8 s, 4 s after the wind visuals ended.
- Two unused sounds and a generic emitter naming (`1`, `3`, `ParticleEmitter`) make the template hard to maintain.
- If the character dies mid-sequence nothing is cancelled.

## Gaps

- The units of shake `Intensity` and the internals of the screen-shake dispatcher were not re-read here.
- Glyph textures were not viewed; "name callout" is inferred from the template name `Text` and the staggered 5 s LockedToPart cards.
