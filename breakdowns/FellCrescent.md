# FellCrescent

**What the player sees.** The caster winds up for about a second while white ghost copies of the body flicker, a ring spreads on the floor and red sparks drip from them. On the swing a 43-stud crescent appears in front first as a black silhouette, flares orange for 0.2 s and thins out, layered with 20-28 stud slash sprites, a forward impact flash and black speed streaks.

**Category.** Slash (heavy single swing with a wind-up).

**Size.** Script 147 lines. 185 instances: ~150 ParticleEmitters, 1 Beam, 2 Trails, 3 Start/End mesh pairs (unused by this script), 1 neon ring MeshPart.

**Arguments.** `model` (character), `speed` (animation speed), `blade` (weapon part that has `Base` and `Tip` attachments), plus the dispatcher handle. Distance cull: default range (300 studs) from the root part.

Templates:

| Template | Used here | Role |
|---|---|---|
| `Circle` (neon MeshPart, mesh 3454554153) | yes | ground ring at wind-up |
| `Sparks` (single emitter, enabled) | yes | charge sparks on the root part |
| `SwingEffect` (2 attachments, 2 trails, 1 glow emitter) | yes | blade trail |
| `FellCrescent_End` (model: `slaz1`, `beamcframe`, `RootPart`) | yes | the slash itself |
| `Swing` | cloned, but all its emitters are disabled and never emitted | legacy leftover |
| `FellCrescent_Start`, `innerz`, `BladeShine_Edge`, `Swing_old`, `Dust`, `BottomDust` | not referenced by any extracted client script | see Gaps |

## Timeline

`s` = speed. `H = 1.067 / s` is the hit frame of the animation. Only that one wait scales; everything else is fixed.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Ghost copies | 6 copies, one every 0.125 s (0 to 0.625). Each: white ForceField material, transparency 0.8, lives 0.25 s, fades to 1 over its last 0.125 s |
| 0 | Ground ring | `Circle` at root -1.7 studs, random yaw. Size (0, 0.7, 0) -> (30, 0.5, 30), transparency 0.6 -> 1, sinks 1 stud, 0.25 s, Sine InOut. Destroyed at 0.5 |
| 0 | Charge sparks | `Sparks` emitter parented to the root part, rate 19/s |
| H - 0.5 | (dead) `Swing.Attachment2` moved onto the blade | nothing visible |
| H - 0.1 | Blade trail on | `SwingEffect` children moved onto the blade: one attachment at the blade base, the other 20 studs beyond it along base -> tip. Two trails and a glow emitter (80/s) run |
| H | Slash | `FellCrescent_End` pivoted to the root CFrame, emitted. Authored delays: 0 (impact, flash, streaks, first slash sprites), +0.1 (main slash sprite stack), +0.15 (three wind discs) |
| H | Crescent beam in | brightness 0 -> 15 and TextureSpeed 0 -> 9.6 over 0.2 s (Sine InOut) |
| H + 0.11 | Trail and sparks off | sparks disabled; trails and glow disabled, destroyed 4 s later |
| H + 0.2 | Crescent beam dims | brightness -> 0, TextureSpeed -> 0 over 0.18 s |
| H + 0.3 | Crescent beam closes | Width0/Width1 -> 0, transparency -> 1 over 0.18 s (done at H + 0.48) |
| H + 3 | Cleanup | slash model destroyed |

At s = 1: wind-up 0-1.07 s, slash peak 1.07-1.55 s, residue (smoke discs up to 1.6 s life) until about 2.8 s.

## Camera, screen and lighting

None. No shake, flash, FOV change or light is fired from this module; the hit reaction module carries the camera work when the slash connects (inferred). Contrast inside the effect substitutes for a screen flash: the crescent beam starts at brightness 0 (a black shape) and the sprite stack includes pure black layers, so the first frames are a dark silhouette that then turns orange. That is an impact frame built into world space and it only covers the slash, not the whole screen, so bystanders are not flashed.

## Mesh VFX

| Layer | Asset | Start -> end | Time, easing | Why |
|---|---|---|---|---|
| `Circle` ground ring | mesh 3454554153 (flat ring), Neon, white, DoubleSided | size (0, 0.7, 0) -> (30, 0.5, 30); transparency 0.6 -> 1; position root -1.7 -> root -2.7; yaw random 0-360 | 0.25 s, Sine InOut | Marks "something started" at the caster's feet in 0.25 s and gets out of the way. 30 studs is about 1.5 times the slash radius, so the ring previews the danger area. Starts at 60 % transparency because full neon white at 30 studs would dominate the wind-up. It sinks 1 stud so the last frames hide in the floor instead of popping off |
| Ghost copies | the character itself, ForceField material, white, transparency 0.8 | static, fade to 1 | 0.25 s each, 0.125 s apart | Two copies overlap at any time. With the character moving through the wind-up animation they form an afterimage that says "power building" without any particle |

Unused in this script but present (`FellCrescent_Start.MeshEffects_AutoFire`), worth recording as recipes because the part is invisible (transparency 1 -> 1) and only its decal shows:

| Pair | Mesh / decal | Start -> end | Duration | Read |
|---|---|---|---|---|
| `Wind` | mesh 70748882767267, decal 86131384216074, decal colour white at HDR x10 | size (4.27, 2.89, 5.78) -> (10.17, 10.45, 22.84); yaw 172.7 -> -24.9 degrees (a 197 degree turn); rises 3.1 studs; decal transparency 0 -> 1 | 1.4 s, Cubic Out (part), Sine Out (mesh scale) | A wind shell that grows 4x while turning half a revolution: rising swirl around the body |
| `Model` | mesh 7423457269 (column), decal 18280512172, #c8c8c8 | size (0.6, 7.5, 0.6) -> (2.5, 5.5, 2.5); drops 4.5 studs; yaw 0 -> -90 | 1.0 s | Thin tall column that fattens and sinks: an updraft collapsing |
| `WindDecal2` | mesh 8501563708, decal 111412742399906, HDR x1.74 | size (2.85, 0.79, 0.80) -> (1.26, 4.88, 4.88); rises 3.9 studs; yaw -150 -> 90; decal transparency 0.35 -> 1 | 0.35 s | Fast disc that opens upward |

## Particle stack

### Wind-up

| Emitter | Texture | Rate | Lifetime | Size | Motion | Look | Why |
|---|---|---|---|---|---|---|---|
| `Sparks` (on root part) | 134531274 (dot) | 19/s, continuous for H + 0.11 s | 1 | 0.19 +-0.13 -> 0 | speed 10-17, 360 degrees, gravity -50, drag 1.5 | #ff2410, brightness 10, LE authored 10 (clamps to 1), ZOffset 2 | About 20 live embers that pop out and fall. Tiny size and strong gravity keep them a detail; the red is the first hint of the slash colour |
| `Glow` (blade base) | 1525327413 | 80/s for 0.21 s | 0.3 | 2.25 -> 1 | speed 1-2, drag 10 | LE 0.5, transparency min 0.75 | Soft halo on the blade for the last 0.1 s before the hit |

### Slash sprite stack (`slaz1.Attachment.Slash`, plane tilted about 35 degrees, roll 143.7)

All are flat cards in the slash plane (velocity-perpendicular, speed ~0), mostly 4x4 one-shot flipbooks, EmitCount 1-3.

| Role | Emitters (texture) | Delay | Lifetime | Size (studs) | Look | Why |
|---|---|---|---|---|---|---|
| First frame cut | `slash` (106601009593513), `test` (97793708029625), `test3` black (73169172315561), `test4` (14621031119), `F` (75944343338612) | 0 | 0.035-0.2 | 21-37 constant; `F` 8.7 -> 16 | brightness 12-25, LE -1 to 0.7; `test` and `test3` spin 800-2400 deg/s | Lifetimes of 2-12 frames: a hard, readable cut shape on the hit frame. Constant size (no grow) because the flipbook supplies the motion |
| Main body | `Slash1` (17062568784), `Slash3` (17062564754), `Slash2` (13805841956), `Slash` (70661028134324), `Black` x2 (138307887351883, 13580357521) | 0.1 | 0.185-0.3 | 21.5-27.6 constant; blacks 2.4 -> 26 | brightness 5-55, LE -5 to 0.2; each a different fixed rotation (-95, -180, -60, 110, -200) and ZOffset 0.002-1 | Six flipbooks stacked 6 frames after the first cut. Different rotations make one thick irregular crescent out of thin textures. Negative LightEmission with brightness 55 gives a dense saturated orange that does not wash out to white; the black layer under it (ZOffset -1.5) gives an outline |
| Spin rings | `CirclingX1` (16709589914), `CirclingX2` (80503520024584), `Edge2` (118309286626076), `5`, `4` (17516653489, 17516491398) | 0 | 0.1-0.4 | 20-28 constant | RotSpeed -600 or +900 deg/s, LockedToPart | A ring texture spun at 600-900 deg/s for 0.2 s sweeps 120-180 degrees: the motion of the swing itself |
| Lingering wind | `slashes` x3 (129954277972139, 110685543677898 in orange and black), `Wind` x4, `cres1` (15380148205), unnamed (128554160746493, EmitCount 12) | 0-0.1 | 0.25-1.6 | 0 -> 19-29; `cres1` 34.4 | LE 0.75-1, peak opacity 12-65 %, RotSpeed -20 to -300 | Slow, faint, growing discs that keep turning after the bright layers are gone, so the slash has an afterimage for about a second |
| Big faint bloom | `4` x2 (12192244175, 9893305384) | 0 | 0.1-0.2 | 0 -> 48-54 | orange and #262626 | Two-frame oversize flash |

Colour: one shared gradient on almost every orange emitter, #ff802c -> #ff8239 (23 %) -> #ff612c (32 %) -> #ff552a (44 %) -> #25254c (100 %), i.e. orange that dies into dark blue-grey. Emitters carry a `hakiColor` attribute so a recolour pass can swap the ramp.

### Around the slash (`slaz1.Attachment.Attachment`, 2.8 studs below centre)

| Emitter | Texture | Count | Delay | Lifetime | Size | Notes |
|---|---|---|---|---|---|---|
| `kazoz` x2 | 98689266732203 (2x2) | 8 / 1 | 0 | 0.15-0.3 | 0 -> 13 / 20 | speed 136-245 with drag 9, disc shape, grey #6c6c6c: wind shreds thrown out of the plane |
| `Wind` (84280158209363) | | 5 | 0 | 0.3-0.6 | 0 -> 19 | #353535, RotSpeed -300 |
| `Wind` x2 (92833790603281) | | 3 each | 0 | 0.2-0.5 | 0.4 -> 60 +-17 | bright and brightness-0 copy; transparency from 0.5 |
| `Wave` x2 (121070534463886) | | 2 each | 0 | 0.1-0.25 | 0 -> 22 / 33 | brightness 0 (dark) |
| `Shock` (92648906578804) | | 3 | 0 | 0.05 | 0 -> 43 | 3-frame dark ring |
| `Glow` x2 (77024587778878) | | 1 each | 0 | 0.15 | 0 -> 49 | colour #220d06 at brightness 255: a near-black tint driven to full brightness gives a deep red glow without white clipping |
| `Wind` x3 (133934648157727, 14769281256) | | 2 each | 0.15 | 0.1-0.5 | 2.4 -> 22-29 | the late follow-through |

### Impact point (`Impact`, 9 studs in front of the caster)

| Emitter | Texture | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `Flash2` | 12993580758 | 1 | 0.127 | 26.4 -> 4, squash -1.5 | velocity-parallel sliver that collapses: the "glint" |
| `IMPACTFAST` | 10039693328 | 1 | 0.5 | 0 -> 55 | brightness 0.3, min transparency 0.88 |
| `Impact` | 17524077902 | (rate only, not emitted) | 0.255 | 0 -> 31.5 | |
| `Shockwave2` | 9641756324 | 2 | 0.1 | 18 -> 46.6 | starts large: no grow-from-zero on a 6-frame ring |
| `ShockWaves` x2 | 82162930008123, 72230378900743 | 2 each | 0.085-0.256 | 0 -> 15-18 | second copy brightness 122, LE -1 |
| `Shocks` | 79649076173613 (4x4) | 3 | 0.1-0.2 | 0 -> 22 | #9c3614 |
| `wave`, `cresc` x2, `shockies` | 102121110258491, 11820076505, 10149702982, 126415992922420 | 1-4 | 0.1-0.68 | 0 -> 16-25 | grey/white wind crescents |

### Speed streaks (direct children of `slaz1`)

| Emitter | Texture | Count | Lifetime | Size | Motion | Why |
|---|---|---|---|---|---|---|
| `Clone` | 117674257773472 | 15 | 0.1-0.15 | 13.7 -> 4.5, squash -0.5 | speed 148-336, drag 25, emitted Left, spread 2 degrees | Black streaks fired sideways along the cut at up to 336 studs/s and stopped by drag 25 within 0.1 s. Pure black (brightness 5 on #000000 is still black) for the impact-frame read |
| `stripes` | 18465146997 | 1 | 0.08-0.12 | 13.9 -> 5.2, squash up to 2.3 | static | one black stretched bar, ZOffset 3.4 |

## Beams and trails

| Item | Geometry | Look | Animation |
|---|---|---|---|
| Crescent `beam` on `beamcframe` | part sits 10.7 studs in front of and 6.4 below the root, pitched -36.8 and rolled -14.9 degrees. Endpoints about 43 studs apart; `CurveSize0` -27.3, `CurveSize1` 34.2; 50 segments; width 19.4; FaceCamera | tex 128572925264817, colour ramp orange -> #4c1d07, transparency 0, authored brightness 0, ZOffset 1.5 | brightness 0 -> 15 and texture scroll 0 -> 9.6 in 0.2 s; back to 0 in 0.18 s; then width -> 0 and transparency -> 1 in 0.18 s |
| Blade trails (2) | between an attachment at the blade base and one 20 studs out along the blade | tex 6091329339, lifetime 1 s, transparency 0.65 -> 1. One white with LE 1 and width scale 1 -> 0; one black with constant width | emit for 0.21 s (H - 0.1 to H + 0.11), then disabled; the ribbon keeps fading for 1 s |

Why the beam is animated this way: a Beam with brightness 0 and transparency 0 draws its texture as a black shape. So the hit frame shows a black crescent, 0.2 s later it is at brightness 15 with the texture scrolling at 9.6, then it goes black again before it shrinks. Dark -> bright -> dark -> thin is a four-step impact sequence from one instance and three tweens. 50 segments are needed because both curve handles are large (27 and 34 studs on a 43-stud span).

Why the trail attachment is placed 20 studs past the blade: the sword is about 4 studs long, the slash reads 20+. Extending the far attachment along the blade direction gives a ribbon as wide as the slash without touching the weapon model.

## Sound

None in this module. The module has no Sound children; audio for the swing is played elsewhere (ability controller or animation markers).

## Scripting technique

- **Timing from the animation's hit frame.** One number (1.067 s) is the frame where the blade connects; the script computes `1.067 / speed - 0.5` and then uses fixed waits of 0.4 and 0.1. The last 0.5 s before the hit is therefore constant whatever the speed, so trail-on (0.1 s before) and beam timing stay correct under haste.
- **Borrowing weapon attachments.** The blade part exposes `Base` and `Tip` attachments. Effects are oriented with a look-at from base to tip, so any weapon with that pair works.
- **Batching through the dispatcher.** Property tweens are sent as request tables to a generic `Tween` effect (default Sine InOut, Heartbeat-stepped), singly or as an array of requests.
- **Placement.** The slash model is pivoted to the root CFrame once and left in the world; it does not follow the caster. The trail and sparks do follow because they are parented to the blade and root.
- **Cleanup.** Ring 0.5 s, slash model 3 s, trail parts 4 s after being switched off.

Generic black -> bright -> thin beam flash:

```lua
local TweenService = game:GetService("TweenService")

local function flashBeam(beam: Beam, peakBrightness: number, scrollSpeed: number)
	beam.Brightness = 0 -- transparency 0 + brightness 0 = black silhouette on the hit frame
	beam.TextureSpeed = 0
	beam.Enabled = true

	local rise = TweenInfo.new(0.2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local fall = TweenInfo.new(0.18, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)

	TweenService:Create(beam, rise, { Brightness = peakBrightness, TextureSpeed = scrollSpeed }):Play()
	task.delay(0.2, function()
		TweenService:Create(beam, fall, { Brightness = 0, TextureSpeed = 0 }):Play()
		task.wait(0.1)
		TweenService:Create(beam, fall, { Width0 = 0, Width1 = 0 }):Play()
		task.wait(0.18)
		beam.Enabled = false
	end)
end
```

Generic wide trail from a short blade:

```lua
local function attachWideTrail(blade: BasePart, trailTemplate: Trail, reach: number): () -> ()
	local base = blade:FindFirstChild("Base") :: Attachment
	local tip = blade:FindFirstChild("Tip") :: Attachment
	local along = CFrame.lookAt(base.WorldPosition, tip.WorldPosition)

	local near = Instance.new("Attachment")
	near.Parent = blade
	near.WorldCFrame = along
	local far = Instance.new("Attachment")
	far.Parent = blade
	far.WorldCFrame = along * CFrame.new(0, 0, -reach)

	local trail = trailTemplate:Clone()
	trail.Attachment0, trail.Attachment1 = far, near
	trail.Parent = blade

	return function()
		trail.Enabled = false
		task.delay(trail.Lifetime, function()
			trail:Destroy()
			near:Destroy()
			far:Destroy()
		end)
	end
end
```

## Why it works / what to steal

1. **Anchor every wait to the hit frame and keep the last 0.5 s unscaled.**
2. **Three cheap wind-up tells, zero heavy particles:** 6 ghost copies (0.125 s apart, 0.25 s life), one ring tween (0.25 s, 0 -> 30 studs), 19 sparks/s. The budget is saved for the 0.5 s slash.
3. **Slash = stack of 5-6 flipbook cards of the same size (21-28 studs) at different fixed rotations,** offset by ZOffset steps of 0.001-1, some with negative LightEmission and brightness 25-55, plus black copies beneath.
4. **Two waves 0.1 s apart:** 2-12 frame cut shapes at delay 0, the main body at 0.1, follow-through wind at 0.15. The eye gets edge, then mass, then residue.
5. **Black first.** Beam at brightness 0, black streaks at 150-340 studs/s with drag 25, black bar. A world-space impact frame.
6. **Spin a ring texture at 600-900 deg/s for 0.2 s** to show sweep direction.
7. **Dark colour x very high brightness** (#220d06 at 255) for deep glow without white clipping.
8. **Extend the trail attachment far past the weapon** (20 studs) to match the VFX scale.
9. **Residue lasts 3-5 times longer than the hit** (1-1.6 s discs at 12-65 % opacity).

## Flaws / anti-patterns

- **Leak:** the `Sparks` emitter is parented to the root part and only disabled, never destroyed. One dead emitter accumulates per cast.
- **Dead code and dead assets:** `Swing` is cloned, one attachment is moved to the blade and the part is placed in the world, but none of its emitters are ever emitted or enabled. `Swing_old`, `Dust`, `BottomDust`, `innerz`, `BladeShine_Edge` and `FellCrescent_Start` (with three authored mesh pairs) are not used by this script. Old and new generations of the effect live side by side: the old one is 7-emitter rings with constant size and yellow tint, the new one is ~75 flipbook emitters with gradients.
- **No cancel path.** If the caster is interrupted during the 1.07 s wind-up the slash still plays.
- **No sound and no camera response in the module,** so it depends on another system for weight.
- `LightEmission = 10` on the sparks is out of range; it behaves as 1.
- The second and third beam tweens overlap by 0.08 s on different properties, which works, but the timings (0.2, +0.1, 0.18) are magic numbers with no relation to the authored `StartDelay`/`EndDelay` attributes on the beam.
- Emitter names such as `test`, `test3`, `4`, `5` make the stack hard to edit.

## Gaps

- `FellCrescent_Start`, `innerz` and `BladeShine_Edge` are not referenced by any extracted client script. They may be emitted from the server through the replicated emit helper; that code is not in the extract.
- Whether this module is called with a hit confirmation or on cast is not visible here.
- The trail's black copy has `WidthScale` 15, above the normal 0-1 range; how the engine treats it was not verified.
