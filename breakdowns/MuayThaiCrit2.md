# MuayThaiCrit2

**What the player sees.** Two quick footsteps kick up ground-tinted dust with a brief orange glow under each foot, then a forward knee/strike lands about 3.8 studs ahead of the fighter with an orange-and-black impact burst, a cone of four twisting wind beams, a stack of bright decal shock rings that roll toward the target, and lingering grey smoke.
**Category.** Hit/strike (critical-hit finisher of a melee combo).
**Size.** Script 93 lines. 230 instances: 92 ParticleEmitters, 6 MeshParts + 22 Parts with SpecialMesh+Decal (16 mesh layers), 4 Beams, 2 PointLights, 1 ForgeEmit camera shake (RayValue), 0 trails, 0 sounds.

Arguments: the shared context (unused) and a table with `Model` (the attacking character; everything is placed at its HumanoidRootPart CFrame). No speed argument and no `MoveActive` gate: once fired it always plays. No distance cull.

## Timeline

| t (s from Fire) | What fires | Values |
|---|---|---|
| 0 | `StepEffect1` pivoted to root, emitted (old path) | 19 emitters on `run1` (ground, 2.5 below root); orange PointLight on; model destroyed at 3 s |
| 0.15 | `StepEffect2`, same recipe on `run2` (the other foot, 1.4 studs to the side) | destroyed at 3.15 s |
| 0.417 | `CritBeams` cloned; its 4 beams enabled and faded by script | per-beam transparency keys and TextureSpeed (3.5 -> 0.5) tweened over 1.2 s Quad Out; beams destroyed at 1.717 |
| 0.434 | Screenshake at root | 0.25 s, intensity 40, range 40 |
| 0.434 | `FinishEffect` emitted through the attribute-driven emitter (ForgeEmit): 14 mesh layers, ~50 emitters, plus a ForgeEmit camera shake | meshes 0.14-1.0 s; particles 0.04-3 s |
| 3.434 | FinishEffect destroyed | |

Total about 3.4 s; the strike itself is 0.417 to ~1.2 s.

Why: 0 and 0.15 are the two steps of the dash-in, 0.417 the extension frame and 0.434 the contact frame (one frame later). Firing the beams one frame *before* the impact makes the wind cone appear to be the strike's own motion, and the impact layers then land on top (inferred). There is no speed scaling, so this crit animation is assumed to play at a fixed rate.

## Camera, screen and lighting

| When | Effect | Numbers | Why |
|---|---|---|---|
| 0 and 0.15 | PointLight in each step model | colour #ff7818 (orange), Range 15, Brightness 5, Shadows on; never tweened, removed with the model at 3.0 / 3.15 s | Warm glow under the feet ties the steps to the orange crit palette. Because it is not faded it stays on for 3 s after a 0.3 s dust puff (see Flaws) |
| 0.434 | Screenshake (dispatcher) | 0.25 s, intensity 40, range 40 | Contact |
| 0.434 | ForgeEmit camera shake inside FinishEffect | amplitude 0.04, frequency 0.15, fade in 0, sustain 0.3 s, fade out 0.7 s, falloff 60.6 studs, position influence (3, 3, 3), rotation influence (2, 2, 2) | Layered on the short dispatcher shake: the 0.25 s hit jolt plus a 1 s low-frequency sway that decays, so the crit feels heavier than a normal hit (inferred) |

No flash, no colour correction, no FOV change.

## Mesh VFX

All FinishEffect layers live inside the `finish` part (4 x 5 x 2.6, 1.2 studs ahead of the root) and are fired by the attribute-driven emitter: lifetime = `EffectDuration`, mesh/part transparency from `Mesh_StartTransparency` / `Part_Transparency_Start` to 1, decal from `Decal_StartTransparency` (or the decal's own `Transparency_Start`) to 1. Several layers set a random start spin (`MinInitRot`/`MaxInitRot` 0-720 deg) and a spin that decays from 12 to 1 (`Part_RotSpeed_Start/End`). Positions: `fwd` = studs ahead of the root along its facing, `side` = right, `y` = up. The hit point (the `hit` attachment) is at fwd 3.8.

### Decal shock rings rolling toward the target

All use SpecialMesh 8501563708 (a ring/sphere-cap mesh that this game uses as a decal carrier) with an HDR-multiplied decal.

| Layer | Decal tex (role) | Decal colour | Start size -> End size | fwd start -> end | Tilt | Life | Decal transp | Spin |
|---|---|---|---|---|---|---|---|---|
| wind3 | 13463779259 (impact ring) | white HDR x100 | (18.8, 19.5, 18.2) -> (22.6, 14.9, 14.4) | 0.2 -> 3.9 | 90 -> 52 deg | 0.2 | 0.35 -> 1 | random 0-720, 12 -> 1 |
| wind2 | 12318427672 (smoky shockwave) | white HDR x100 | (21.7, 22.5, 21.1) -> (26.1, 17.2, 16.7) | -0.7 -> 3.7 | 90 -> 52 | 0.45 | 0.79 -> 1 | none |
| wind7 | 12318427672 | **black** | (19.9, 20.7, 19.4) -> (24.0, 15.8, 15.3) | -2.4 -> 1.6 | 90 -> 52 | 0.6 | 0 -> 1 | random 0-720, 12 -> 1 |
| wind | 12318427672 | white HDR x100 | (17.4, 18.0, 16.9) -> (20.9, 13.8, 13.3) | 0.5 -> 4.0 | 90 -> 52 | 1.0 | 0.79 -> 1 | random, 12 -> 1 |
| imp | 17230437889 (flare) | white HDR x100 | (12.1, 13.8, 13.3) -> (23.9, 24.3, 23.1) | **7.4 -> 1.1** | 52 -> 90 | 0.2 | 0.85 -> 0.76 start keys, to 1 | random, 12 -> 1 |
| DecalMesh | 12318427672 | white HDR x10 | (10.6, 3.7, 4.1) -> (1.1, 9.5, 9.6) | 3.9 -> 9.3 (y -0.7) | none | 0.35 | 0.7 -> 1 | random, 6 -> 0 |

Why:
- **Position.** Four ring layers start at or just behind the fighter (fwd -2.4 to +0.5) and slide 3.5-4.4 studs forward to the hit point while their tilt drops from upright (90 deg) to 52 deg. The rings ride the strike into the target, then lean as if blown over.
- **One layer moves the other way.** `imp` starts 7.4 studs ahead (behind the target) and rushes back to 1.1 while doubling in size: a flare that converges on the contact point from the far side, which reads as the hit "punching through" (inferred).
- **One black copy.** `wind7` uses the same smoky ring texture in black at full opacity for 0.6 s, between white copies. Black ring + white rings gives the shock a dark core edge on any background.
- **Size.** End sizes cluster at 21-26 studs (about 4x character height), the same band as the beams' far width; DecalMesh is the exception, a 10-stud smear that folds into a 9.5-stud disc 9 studs ahead (the exit wound of the wind).
- **HDR x100 decals** are effectively pure white bloom at any transparency; the read comes from the decal's alpha, not the colour.
- **Spin 12 -> 1 with random start angle**: every cast looks different and the rings settle as they fade.

### Thin Neon layers (speed and slipstream)

| Layer | Mesh / texture | Colour | Start size -> End size | Start -> End (fwd, side) | Life | Transparency | Why |
|---|---|---|---|---|---|---|---|
| TBottom (1) | 7472102456, double-sided, stood upright (Z 90) | #f8f8f8 Neon | (3.6, 0.4, 3.6) -> (13.0, 1.7, 13.0) | fwd 7.2 -> 3.5 | 0.5 | 0.8 -> 1 | A disc facing the camera axis that grows and comes back to the contact point |
| TBottom (2) | same | #f8f8f8 | (5.1, 0.6, 5.1) -> (18.5, 1.3, 18.5) | fwd 4.9 -> 2.5 | 0.2 | 0.8 -> 1 | Faster, wider copy |
| Wind1 | SpecialMesh 7628060784 (spiral spike), decal 7555875456 HDR x4.71 -> x3.92 | white | (0, 11.7, 0) -> (7.3, 20.9, 7.3) | fwd -4.0 -> 3.0, tilted ~80 deg (lies along the strike) | 0.24 | decal 0.85 -> 1, Cubic Out | A drill spike growing from zero width along the attack line through the fighter to the target |
| Wind2 | 8501563708, Neon, decal with a flipbook texture list, HDR x3.38 | white | (3.9, 0.04, 0.08) -> (0.9, 0.2, 0.4) | fwd -9.8 -> 4.8 | 0.15 | from authored curve | A 14.7-stud speed streak that overtakes the fighter in 9 frames; the flipbook (texture swap over 0.75 s) animates the streak's interior |
| finalmesh Model / Model1 (mirrored pair) | 74866045971507, double-sided planes | white Neon | (5.0, 4.5-5.1, 0.08) -> (14.2-14.6, 0.84-0.89, 0.11) | fwd 2.4 -> -5.2, side +-2.4 -> +-3.5 | 0.23 | 0.92 -> 1 | Two thin blades on either side sweep backward past the fighter: the air displaced around the body |
| finalmesh Model | 5697180926 | #c8c8c8 Neon | (3.2, 1.0, 4.0) -> (7.9, 4.3, 7.7) | fwd 2.7, side -1.9 -> fwd -1.7, side -3.0; yaw 72 -> 122 | 0.15 | 0.8 -> 1 | A small puff thrown back on one side |
| finalmesh Model (decal) | 8501563708, decal 119902961527895 at HDR x3529 | white | mesh scale (0.03, 0.06, 0.06) -> (0.29, 0.19, 0.19) | fwd 4.8 -> -2.6 | 0.15 | decal 0.4 -> 1, Quad Out (mesh Sine Out) | Bright ring stamp travelling back toward the fighter |
| finalmesh Model (flipbook) | SpecialMesh 17700114556 (negative scale, mirrored), decal 89458847117516 HDR x3.92, flipbook ids from 17737429399 down | white | (1.6, 3.3, 1.6) -> (5.9, 0.7, 5.9) | fwd -5.7 -> 5.7, stood up (Z 87) | 0.14 | decal 0.7 -> 1, Cubic Out | Animated ring that crosses 11.4 studs through the contact in 8 frames |

Why the thin layers work: the forward layers (streak, spike, discs) are very short (0.14-0.24 s) and travel 7-15 studs, so they read as velocity, not objects. The backward pair (finalmesh blades and puff) makes the air visibly part around the fighter, which sells forward speed without moving the camera.

## Particle stack

### Steps (`run1`, `run2`, 19 emitters each, identical)

| Role | Textures | Count | Life (s) | Speed / drag / acc | Size | Transparency | Colour | LE / Brightness | Notes |
|---|---|---|---|---|---|---|---|---|---|
| Dust puff | 129636738423942 (x4), 129479417003210 (x2) | 2 each | 0.11-1.08 | 2.8-32, drag 7.3-9, acc y -0.02 to -5 | 0 -> 1.3-2 | ~0 -> 0.49 at 4% -> 0.89 -> 1 | #c0c0c0, #fffcf7, #d6d6d6, white | 0.1 (one -1 B4, one -0.2 B5) | `Ground_Only` + `UseCastColor`: dust takes the floor colour, and does not appear in the air |
| Pebbles | 12017724587 (2x2) | **0** | 0.22-0.55 | 4.6-20, acc y -50 | 0 -> 0.39 -> 0 | 0 | white | 0 | EmitCount 0: disabled layer kept in the template |
| Step stamp | 78289336898838, 102512690051054, 122083349842646, 109715168062590, 130887643105959, 115333221294793, 118174545279505 (4x4), 74682825679124 | 1-3 | 0.04-0.55 | 0 | 0 -> 3-4.6 | 0 or 1 -> 0.86 -> 1 | white | 0-1 / 0-3 | VelocityParallel `hold` sprites at TimeScale 0.15 and 1-frame life: a 1-2 frame white footprint stamp |

Why: footsteps are tiny (1.5-4.6 studs) and short (most under 0.5 s) so they only add rhythm before the crit.

### Finish (`finish` part attachments)

| Role | Emitters | Textures | Count | Life (s) | Speed / drag / acc | Size (studs) | Transparency | Colour | LE / Brightness | Z |
|---|---|---|---|---|---|---|---|---|---|---|
| Orange impact core (Attachment 1.7 ahead) | Impact158, Impact1 x2, Impact13, Impact554 x2, imapct3311, Sideways Spec x2, Impact289 x2, Impact550, impactcircles, random, shjockwave, Flare170New x2 | 14005262616, 16879949189 (4x4), 16892226410, 16357973363, 14687560696 (4x4), 82623418759453, 18446116513, 12713735498, 12939193247, 136173686873233, 125941661453742, 103416690981327, 12105193694, 15556583761 | 1-3 | 0.05-0.11 core; 0.18-1.27 rings | ~0 (Sideways Spec 99) | 0-1.7 -> 8-15.6 | 0 or 1 -> 0.28 dip -> 1 | **#ff8056**, #ff7358, #858585, #646464, white | most LE -1 or -0.3 with Brightness 7-15; rings LE 1 | 0-1 |
| Hit stamp (`hit`, 2.64 ahead of the finish part) | impacto1, impacto2, impacto3, impacto4, impacto | 83574205548902 (4x4), 100321885944106 (4x4), 75417230387731, 99184148772370 (4x4), 122550818235400 | 1-5 | 0.04-0.3 | 0; impacto3 215 with drag 12; impacto 54 | 2-6 -> 13-24 | 0 | #ff6c3a, #ff7541, #ff632e, #ffc092, #ff421c | 0.15-1 / 12-16; impacto4 LE -1 | 2-2.5 |
| Hit shock rings | shockwave1-8 | 115342853537654, 110269508727133 (4x4), 125446463783524, 100084549022864, 129194290613004, 132802214729058, 115609424139449, 72398861428273 | 1-2 | 0.34-3.0 | 0-13, drag 5-6 | 1-3 -> 8-16 | 0-0.5 -> 1 | white, #8a8a8a, #515151, two black | 0-1 / 0-8 | 0-2 |
| Side flash (attachment beside the impact) | shockwave x8 | 114681073274543, 75626826621495, 76067629611984, 123667589944968, 134323380005873, 130316879750562 | 1 | 0.1-1.5 | 0.4-13 | 0 -> 6.5-17.4 | 1 -> 0-0.83 -> 1 | #e5e5e5, #7e7e7e, #5f5f5f -> black | mixed: LE 1 B15, LE 0, LE -1 | -0.5 to 0 |
| Boost (welded plate) | Impact x3, Star | 129238107177914, 89336281498216, 86391248718589 | 1-2 | 0.07-0.14 | 59-123, drag 3-5 | 0 -> 6-7.5; Star 12.8 -> 0 | 0 until 64%, 1 at 76% | #ffc15e, white | 0 or -0.5 / 0-8; Star RotSpeed 500 | -1 to 5 |
| Smoke (below and behind) | Smoke x14, wind x2, shockwave | 140112533856157, 105224678084304, 78757677359825 (4x4), 78812417752389, 129479417003210, 111198654916397 (4x4), 84296947750332, 97642476138458, 71503848625809 | 1-2 | 0.2-2.8 (most 1.5-2.5) | 0.1-61, drag 3-4, acc y -2.5 to -17 | 0 -> 3-8.6; wind/shockwave 8.6-12.8 | 1 -> 0.28-0.81 -> 1 | #8c8c8c, #9d9d9d, #b6b6b6, #d2d2d2 | 0-0.2 (several -0.1, -0.5), Brightness up to 55 on one | -1 to 1 |

Why the finish stack works:
- **Orange through negative LightEmission.** The crit colour #ff8056 is mostly drawn with LightEmission -1 to -0.3 and Brightness 7-15. That renders as a saturated, slightly darkened orange that survives bloom, instead of washing to white like the HDR decals around it. White is carried by the meshes; orange by the particles; black by `wind7` and two black shock rings. Three values, one hue.
- **Lifetimes.** Core 0.04-0.11 s (2-7 frames), rings 0.2-1.5 s, smoke 1.5-2.8 s, same three-band structure as the other modules in this batch.
- **Counts are low** (1-5 per emitter, ~110 particles total at the finish) because the 14 mesh layers do most of the volume work.

## Beams/trails

`CritBeams` holds four identical beams arranged around an axis (holders 2.4-2.5 studs off-axis at 0/90/180/270 deg), each spanning ~12 studs from A0 to A1:

| Property | Value |
|---|---|
| Texture | 137171041731390, TextureLength 28, Static mode |
| Width0 -> Width1 | 3.9 -> 57.6 (authored attributes suggest 12.2 for a ForgeEmit path that this module does not use) |
| CurveSize0 / CurveSize1 | +2.62 / -3.49 (S-twist) |
| Segments | 100 |
| LightEmission | 1, colour white |
| Authored transparency | 1 at 0, 0.60 at 15%, 0.93 at 44%, 1 at end (only the near 15-44% is visible) |
| Runtime | Enabled at 0.417; every keypoint's value tweened to 1 over 1.2 s Quad Out, TextureSpeed 3.5 -> 0.5 over the same tween, applied each frame before render; destroyed at 1.3 s |

Why: the authored gradient keeps only a band near the root visible, so the beam reads as a short twisting cone of wind leaving the strike, 58 studs wide at its far edge but invisible there. Fading each keypoint toward 1 (instead of replacing the sequence with one value, as StarLariat does) keeps the gradient's shape while it disappears. Slowing the texture from 3.5 to 0.5 makes the wind decelerate as it fades.

Fresh generic version of the shape-preserving beam fade:

```lua
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

-- Fades a beam out while keeping the authored transparency gradient's shape,
-- and slows its scroll speed over the same time.
local function fadeBeamPreservingShape(beam: Beam, duration: number, endTextureSpeed: number)
	local keypoints = beam.Transparency.Keypoints
	local progress = Instance.new("NumberValue")
	progress.Value = 0
	local startSpeed = beam.TextureSpeed

	local connection = RunService.PreRender:Connect(function()
		local alpha = progress.Value
		local faded = table.create(#keypoints)
		for index, keypoint in keypoints do
			local value = keypoint.Value + (1 - keypoint.Value) * alpha
			faded[index] = NumberSequenceKeypoint.new(keypoint.Time, value, keypoint.Envelope)
		end
		beam.Transparency = NumberSequence.new(faded)
		beam.TextureSpeed = startSpeed + (endTextureSpeed - startSpeed) * alpha
	end)

	local tween = TweenService:Create(progress, TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = 1 })
	tween.Completed:Once(function()
		connection:Disconnect()
		progress:Destroy()
		beam.Enabled = false
	end)
	beam.Enabled = true
	tween:Play()
end
```

One NumberValue and one connection per beam is enough; the module's version creates one NumberValue per keypoint.

## Sound

None in this module (hit sounds are presumably played by the combat system, inferred).

## Scripting technique

- **Fire-and-forget with `task.delay`.** All four beats are scheduled up front with `task.delay` from a single Fire call, so nothing yields and nothing can be cancelled. Suitable for a crit that is already confirmed by the server.
- **Two emit paths in one module.** Steps use the classic emitter (EmitCount/EmitDelay attributes on emitters), the finish uses the attribute-driven ForgeEmit path (mesh layers, random start rotation, decaying spin, camera-shake RayValue, decal flipbooks). Beams are driven by hand.
- **Placement:** every model is pivoted to the attacker's root CFrame at its own delay, so the effect follows the attacker's position at each beat (useful when the crit includes a lunge).
- **Ground awareness:** `UseCastColor` and `Ground_Only` on step dust.

## Why it works / what to steal

1. For a crit, give the impact its own hue (orange #ff8056) drawn with LightEmission -1 to -0.3 and Brightness 7-15 so it stays saturated next to white HDR meshes.
2. Fire the wind beams one frame (0.017 s) before the impact layers.
3. Roll several shock rings from the fighter to the hit point (3.5-4.4 studs) while tilting them 90 -> 52 deg; send one flare the opposite way (7.4 -> 1.1) so the contact is hit from both sides.
4. Mix one black copy of a white ring texture into the stack for a dark edge.
5. Add a backward-sweeping pair of thin blades beside the body (0.23 s) to show air parting; forward streaks of 7-15 studs in 0.14-0.24 s for speed.
6. Randomise start spin (0-720 deg) and decay the spin 12 -> 1 so repeated crits differ.
7. Layer a short strong shake (0.25 s, 40) with a long low-frequency sway (sustain 0.3 s, fade 0.7 s) for weight.
8. Fade beams by moving every authored keypoint toward 1, not by replacing the gradient, and slow TextureSpeed as they fade.
9. Footstep beats: 1-3 particles of 1.5-4.6 studs, dust tinted from the floor.

## Flaws / anti-patterns

- The step PointLights (Brightness 5, Range 15, shadows on) are never faded: they stay fully on for 3 s after a 0.3 s puff and switch off abruptly. Tween Brightness to 0 over ~0.3 s, and shadows are unnecessary at this range.
- The beam cleanup destroys the beam inside the disconnect loop and creates a NumberValue per keypoint; no `MoveActive`-style gate and no distance cull at all.
- Two screen shakes (dispatcher + ForgeEmit RayValue) fire at the same instant, from two different systems; tune one place.
- HDR multipliers of x100 and x3529 on decals are far past the point where they change anything visible.
- Pebble emitters with EmitCount 0 and unused `Width0_Start/End` beam attributes are dead data left in the template.
- `game.Debris:AddItem` is used here while the other modules use the shared debris helper.
- Waits are not speed-scaled; if the crit animation is ever sped up the effect drifts.
- No sound.

## Gaps

- Exact easing curves of ForgeEmit layers are stored as binary bezier attributes and are unreadable in the extract.
- The flipbook texture lists on two decal layers are binary-encoded; only the first ids were readable.
- The world-space direction of the CritBeams cone after pivoting (its holder sits 4.2 studs behind the root in the template) could not be confirmed without rendering.
