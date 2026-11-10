# StarEagleKick

**What the player sees.** Six blue energy streaks curve in from the air around the caster and converge on the left leg, which flares with a 5-layer star glint; about 0.57 s later the kick releases a forward-facing stack of vertical wind rings, a stretching vortex cone and roughly 100 one-shot particle layers in blue/white/grey.
**Category.** Slash/strike (charged forward kick) with a gather-in anticipation.
**Size.** Script 115 lines. 170 instances: 105 ParticleEmitters, 8 MeshParts + 2 Parts with SpecialMesh+Decal (5 mesh layers), 8 Trails, 1 Sound, 1 Highlight (unused), 0 beams, 0 lights.

Arguments: `character`, `moveSpeed` (animation speed multiplier; every wait is divided by it). No distance cull, no camera work.

## Timeline

`s` = moveSpeed. Times are seconds from Fire.

| t | What fires | Values |
|---|---|---|
| 0 | `LegFx` (1x1x1 invisible part, 5 emitters) cloned into the character, welded to the left leg | weld offset (0.005, 0.469, 0.024); destroyed at 4 s |
| 0 | `Bubble` mesh cloned into LegFx, welded, size multiplied by 0.2 | template size 0.002 studs, Glass, Transparency 4: never visible (dead layer, see Flaws) |
| 0.01 to ~0.1 (not speed-scaled) | 6 `trail1` parts spawned one per ~frame (wait 0.01 between) | each starts at a random offset of X +-5, Y +-5, Z +-1 studs in left-leg space and flies a cubic Bezier to 1 stud below the leg in 0.14 s (default Quad Out); each destroyed 0.5 s after spawn |
| each trail arrival (~0.15-0.25) | Bubble size x1.1 per arrival | 6 arrivals = x1.77 total; invisible in practice |
| 0.067/s | gate: caster still has `MoveActive`; then `EmitParticles(LegFx)` | 5 emitters, EmitCount 1 each, lifetimes 0.17-0.51 s |
| 0.634/s (0.067 + 0.567) | `KickModel` cloned to `workspace.Debris`, pivoted to HumanoidRootPart CFrame; sound `Kick`; 5 mesh layers fired; `eaglekick` part emits ~100 emitters | meshes 0.5-1.0 s; particle lifetimes 0.03-1.6 s; all EmitDelay 0 |
| 0.634/s + 1.0 | last mesh layer gone | |
| 0.634/s + ~1.6 | last particle (explosion2 smoke, life up to 1.6 s) gone | |
| 0.634/s + 3 | KickModel destroyed | |
| 4 | LegFx destroyed | |

Visible length about 2.2 s at speed 1; the important part is 0 to 0.9 s.

Why these times: 0.067 s is 4 frames at 60 fps and 0.634 s is frame 38 of the animation; the waits are animation keyframe times divided by playback speed so the effect lands on the foot's contact frame at any attack speed. The gather trails start at t=0 without a gate so the anticipation reads even when the server later cancels the move; everything expensive sits behind the `MoveActive` gate.

## Camera, screen and lighting

None. No shake, no flash, no FOV, no light, no highlight tween (a `Highlight` child of Bubble exists with fill and outline transparency 1 and is never animated). The hit feedback is carried by the sibling hit-react modules, so the kick itself relies on mesh scale (28-30 stud rings) and Brightness 25-100 particles. Compared with StarLariat and UpwardsKick in the same kit (shake 45-60, ContrastFlash) this is the weakest moment-of-release in the batch; a shake of intensity ~40, 0.25 s, range 40 at 0.634/s would match the house style.

## Mesh VFX

All five layers live in `KickModel`, are fired through MeshEmitModule at 0.634/s, are Neon, untextured (except the decal layer), near-white, and start nearly transparent (0.82-0.97) then fade to 1. Offsets are relative to the caster's root; forward is -Z. All ring meshes are stood up vertically so their flat face points along the kick (rotation about (52, 91, 90) degrees = disc axis laid along the forward axis).

| Layer | Mesh id | Colour | Start size -> End size | Start offset -> End offset (studs) | Rotation change | Dur | Easing | Transp start -> end |
|---|---|---|---|---|---|---|---|---|
| AiraShi (thin ring burst) | 18651634841, double-sided | #f8f8f8 | (0.65, 6.98, 0.65) -> (27.87, 4.02, 27.88) | z 0.0 -> z -4.86 | none | 0.7 | Cubic Out | 0.85 -> 1 |
| GShock (ground-shock ring reused vertically) | 4849911853 | #f8f8f8 | (3.35, 4.73, 3.46) -> (27.74, 1.44, 28.64) | z -4.18 -> z -5.82 | none | 0.5 | Cubic Out | 0.82 -> 1 |
| ShockNew (flat disc) | 1726537151, double-sided | #ffffff | (7.88, 1.22, 7.88) -> (29.89, 0.001, 29.89) | z -1.67 -> z -5.96 | rolls about its own axis (~135 deg) | 1.0 | Quint Out | 0.97 -> 1 |
| Wind (vortex cone) | 5922911496 | #f8f8f8 | (17.43, 10.46, 18.70) -> (7.87, 21.35, 8.44) | (z -3.61, y +0.4) -> z -14.06 | rolls ~75 deg about the forward axis | 1.0 | Cubic Out | 0.87 -> 1 |
| blyablyablya (decal ring) | Part + SpecialMesh 8501563708, Decal tex 9572542664 (ring texture, #c8c8c8) | #a3a2a5 part, decal carries the look | part (1.79, 1.29, 1.29) -> (1.56, 5.02, 5.02); mesh scale (0.33, 0.12, 0.12) -> (0.29, 0.50, 0.50) | z -1.47 -> z -9.96 | half turn (yaw -89 -> +92) | 1.0 | Part Cubic Out, Mesh Sine Out, Decal Cubic Out | 0.83 -> 1 |

Why each choice:
- **Position.** Start points are staggered along the kick line at 0, -1.5, -1.7, -3.6 and -4.2 studs and the end points at -4.9, -5.8, -6.0, -10.0 and -14.1. The viewer sees a column of rings fanning out from the foot rather than one ring, which gives the kick a direction and a reach of 14 studs without any projectile.
- **Size.** Three rings end at 28-30 studs across. That is about 5x character height, so the release reads from any camera distance; the two travelling layers (cone, decal ring) stay small (5-8 studs wide) so the centre line stays readable.
- **Thickness inversion.** AiraShi goes from a 7-stud-long needle 0.65 wide to a 28-stud ring 4 thick; GShock from 4.7 thick to 1.4; ShockNew to 0.001. Thick-and-small to thin-and-large makes the ring look like it is spending its energy (inferred).
- **Cone inversion.** The Wind cone does the opposite: it narrows from 17-19 to 8 studs and doubles in length (10.5 -> 21.4) while moving 10.5 studs forward. That is a "drill" read: pressure focusing forward along the leg.
- **Rotation.** Only the layers with a visible swirl pattern rotate (75-180 deg over 1 s). With an Out ease most of the turn happens in the first 0.2 s, so it reads as a snap then a drift.
- **Easing and duration.** 0.5 s Cubic Out for the hard shock, 0.7 s for the thin ring, 1.0 s Quint Out for the faintest disc: the more transparent the layer, the longer it is allowed to linger.
- **Transparency 0.82-0.97 on Neon white.** Neon blooms; at 0.85+ the mesh is a soft haze that adds volume without hiding the particle sprites that carry the colour.

## Particle stack

### Gather glint on the leg (`LegFx`, attachment 0.71 below part centre), fired at 0.067/s

All: EmitCount 1, Speed 0, LockedToPart, TimeScale 0.95, LightEmission 1, LightInfluence 0.4, RotSpeed 180 (22.5 for Shine).

| Emitter | Texture | Life | Size | Transparency | Colour | Brightness | ZOffset | Rotation |
|---|---|---|---|---|---|---|---|---|
| Flash | 15933059085 (4-point flare) | 0.40 | 10.75 -> 4.11 at 12% -> 0 | 0 -> peaks 1 at 16% then flickers (14 keys) | #57a0ff | 55 | 2.1 | 45 |
| Rainbow | 15933191948 (lens ring) | 0.35 | 0 -> 4.39 | 1 -> 0.83 at 35% -> 1 | white -> black | 55 | 2.1 | 45 |
| Define | 15933167030 (sharp star) | 0.51 | 0 -> 4.10 | 1 -> 0.70 at 35% -> 1 | white | 10 | 2.1 | 180 |
| Shine | 15289905230 | 0.17 | 1.47 -> 5.86 | 0 -> 1 | white | 7.5 | 2.1 | 180 |
| Glow | 15601489180 (soft glow) | 0.35 | 0 -> 7.32 | 1 -> 0.35 at 20% -> 1 | white -> black | default | 0.1 | 180 |

Why: one big flash that starts at full size (10.75 studs) and collapses is the "ping"; the four slower layers grow outward so the glint has a core that shrinks and a halo that expands. LockedToPart keeps it on the moving leg. ZOffset 2.1 pulls it in front of the leg so the limb never occludes it.

### Kick burst (`KickModel.eaglekick`, part at (-0.35, +0.93, -2.63) from root, rotated 90 deg on X so attachments face forward), fired at 0.634/s

About 100 emitters across 9 attachments. Representative values:

| Role | Emitters (count) | Texture ids | EmitCount | Life (s) | Speed | Drag | Size (studs) | Transparency | Colour | LE / Brightness | Z | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Core flash | Roblox, Impact31, ImpactShine, ImpactSpark, Hit | 18601496949, 16892284280, 72663269358847, 77199206279972 (4x4), 17613731084 | 1-5 | 0.03-0.12 | ~0 | 0 | starts 9-18, shrinks to 0 | 0 | #3067ff / #3c7df7 / #e5e5e5 | LE 1, B 15-25 (ImpactShine 0.1) | 1-9 | 2-7 frame impact pop; Z 9 puts it over everything |
| Colour body | Impact (77138699084647, 4x4), Glow (11503727043), Lightning (15524931111), "2" energy flipbook (87930499803743, 8x8, 44 fps), Color (13805841956), BeanCrescent (14002915397), 3x (12404181199) | | 1-7 | 0.06-0.88 | 0-1 | 0-5 | 0 -> 9-15 | mostly 0 -> 1; Glow 0.47 -> 1 | #204fb4 to #58a3ff | LE 0.8-1, B 7-100 | 0-6 | the only saturated layers; everything else is grey |
| Vertical wind rings (VelocityPerpendicular, Spread 5-35) | windShock2 x4, ring x2, Wave, cresents, Windxx/Windx/Wind3/Wind2/Wind, shocks1/2, ExtraShockwaves, Wind Gust, Impact245/580, shockwave1/3/6/8, WindCrescent1/2, Wind3/4/5 | 16659993490, 10196107097, 10859315454, 11037291253, 17296001987, 14152783729, 16216750064, 16215587348, 13957188547, 15865895986, 14908854320, 12738486019, 17248900410, 10176632695, 12402901395, 105473414882660, 110902722360768, 115661242557765, 140604525056775, 18903726795, 15011468690, 111322144631662, 106658576934941, 82722386128264 | 1-8 (ShockwaveQ 18) | 0.08-1.45 | 0-1.5 | 0-14 | 0 -> 8-18 typical, Impact245/580 0 -> 36.7, WindCrescent1 0 -> 28 | start 0.3-0.9, end 1 | greys #030303 to #e5e5e5 | LE 1 (so dark grey = faint additive), B 0.1-5 | 0-8 | RotSpeed 100-1000 deg/s on the crescent swirls |
| Speed lines (VelocityParallel) | Lines x3, WindDirectionShock, ParticleEmitter x2, Specs, C1 | 8747784536, 18431189827 (4x4), 17410548229, 14774464220, 11448304274, 10213978205 | 3-10 | 0.11-1.0 | 23-175 | 0-9 | 0.6-5.6, Squash -1.3 -> +2 | 0 or fade | #4f95ff, #3561ff | LE 1, B 5-45 | 0.3-2 | Spread 110-135: a forward cone |
| Sparks | q (12216503692), Lightning dots (13080042470), C1 x2 | | 9-35 | 0.36-1.29 | 0-100 | 3-12 | 0.16-2.0 peak mid-life | 0 | #4c86ff, #54a1ff, #3561ff | LE 0-1, B 5-15 | 1.4-2 | Acc (0, +1.5, 0): they float up |
| Smoke/dust | explosion2 (13712000835, 8x8), explosion6 (11773081059, 4x4), Energy (97130732091369, 8x8), "4" (9160490836) | | 4-15 | 0.27-1.6 | 3-147 | 5-17 | 0 -> 4-6.6 | 0.82-0.9 body, 1 at ends | white / #61adff | LE 0.8-1 | 0-1.5 | drag 15-17 stops a 100+ studs/s burst within ~0.15 s |
| Radial shards | Shard (16281732630), "1" x2 (16177800441), Flat3d x2 (14973797453, 2x2) | | 3-16 | 0.03-0.11 | 91-303 | 14-44 | 2.8-13 | 0.75-0.95 | greys | LE 0.45-1 | -0.5 to 0.5 | Disc shape; Acceleration +-730 to 1824 along local Z to pull them back |

Why the stack works: 60+ of the 100 emitters are grey VelocityPerpendicular rings with LightEmission 1. Additive grey behaves like low-opacity white, so stacking many different ring textures at transparency 0.5-0.9 gives a rich, non-repeating wind volume that never clips to solid white. The blue comes from fewer than 15 emitters with Brightness 7-100, so hue lives only in the core. Sizes all start at 0 and reach max at the end of life (ease-out curves of 11-13 keys), which matches the mesh rings' Cubic Out growth.

## Beams/trails

No beams. `trail1` (1x1x1 invisible part, cloned 6 times) carries 8 Trails that all draw at once, FaceCamera on:

| Trail | Texture | Lifetime | Colour | Brightness / LE | Width scale | Transparency |
|---|---|---|---|---|---|---|
| Trail (wide, attachments 2.0 apart) | 17867304586, TextureLength 25, Static | 0.12 | #5687ff | 2 / 1 | 0.8 -> 0 | 0 |
| Trail (core) | 8746844159 | 0.10 | #3c67d4 | 5 / 1 | 1 -> 0 (7 keys) | 0 |
| DemonSlicerTrail | 10895552329 | 0.20 | #1a1a1a -> #336eff | 4 / 1 | 1 | 0 -> 1 |
| RedTrail, RedTrail2 | 114190856259163 | 0.12 | white | 1 / 0.5 | 1 -> 0, 0.75 -> 0 | 0 |
| Trail / Trail2 / Trail3 | 125917196462406 / 120345290986133 / 135807933924564 | 0.35 / 0.2 / 0.4 | white / #9f9f9f / #6ac3ff | 0.5 / 1 | 1 until 20%, 0 at 82% | 0.85 -> 1 / 0.49 -> 1 / 0 |

Why: a 0.14 s flight with 0.10-0.40 s trail lifetimes means the whole curved path is still drawn when the head arrives, so each streak reads as a complete arc into the leg. Tapered WidthScale gives a comet shape.

## Sound

`Kick` id 139287928126151, volume 1.15, played once at 0.634/s parented to the KickModel root part (3D, at the caster's position at release). No pitch variation. The gather phase is silent in this module (the animation or server plays the whoosh, inferred).

## Scripting technique

- **Weld a carrier part to a limb.** A 1-stud invisible part holding attachments and emitters is cloned, parented to the character and welded to the limb; emitters use LockedToPart so the glint follows the animation. Cleanup by timed destroy (4 s).
- **Gather-in streaks on a cubic Bezier.** A NumberValue is tweened 0 -> 1 in 0.14 s; on every change the part is placed at the Bezier point and oriented toward the point 0.001 further along the curve, so trails bank through the curve. Control points are the 25% and 75% points of the straight line pushed sideways by +-3 and +-6 studs (same sign), which makes a one-sided hook rather than an S.
- **Release pattern used by the whole kit:** clone a Model, pivot it to the root CFrame, then loop its children: child Models are mesh layers (fire `Start`), child BaseParts other than the PrimaryPart are particle carriers (emit). The effect is left in world space, not attached, so it stays where the kick happened.
- **Gate** on the `MoveActive` status tag after each wait so a cancelled move stops spawning.

Fresh generic version of the gather streak:

```lua
local TweenService = game:GetService("TweenService")

local function cubicBezier(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local u = 1 - t
	return u * u * u * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t * p3
end

-- Flies a trail-carrying part from a random point around `target` into it along a hooked curve.
local function flyStreakInto(streakTemplate: BasePart, target: BasePart, rng: Random, flightTime: number)
	local startPos = (target.CFrame * CFrame.new(rng:NextNumber(-5, 5), rng:NextNumber(-5, 5), rng:NextNumber(-1, 1))).Position
	local endPos = (target.CFrame * CFrame.new(0, -1, 0)).Position
	local side = if rng:NextInteger(0, 1) == 0 then -3 else 3
	local control1 = startPos:Lerp(endPos, 0.25) + Vector3.new(side, 0, 0)
	local control2 = startPos:Lerp(endPos, 0.75) + Vector3.new(side * 2, 0, 0)

	local streak = streakTemplate:Clone()
	streak.CFrame = CFrame.new(startPos)
	streak.Parent = workspace.Debris

	local progress = Instance.new("NumberValue")
	progress.Parent = streak
	progress.Changed:Connect(function(t)
		local here = cubicBezier(startPos, control1, control2, endPos, t)
		local ahead = cubicBezier(startPos, control1, control2, endPos, math.min(t + 0.01, 1.01))
		streak.CFrame = CFrame.lookAt(here, ahead)
	end)
	TweenService:Create(progress, TweenInfo.new(flightTime), { Value = 1 }):Play()
	task.delay(flightTime + 0.4, streak.Destroy, streak) -- let trails finish
end
```

## Why it works / what to steal

1. Anticipation is cheap: 6 streak parts and 5 single-particle glints sell a 0.57 s charge. Spawn them one per frame (not all at once) so arrivals are staggered across ~0.1 s.
2. Make the streak flight (0.14 s) shorter than the trail lifetimes (0.10-0.40 s) so the entire curve is visible on arrival.
3. For a directional strike, stand ring meshes vertically, facing along the attack, and stagger their start (0 to -4 studs) and end (-5 to -14 studs) positions along the attack line.
4. Mix one inverted layer (cone that narrows 17 -> 8 and lengthens 10 -> 21) with the expanding rings; the contrast gives a forward "drill".
5. Neon white meshes at start transparency 0.82-0.97; Cubic Out 0.5-1.0 s; the fainter the layer the longer it lives.
6. Colour budget: under 15% of emitters saturated (Brightness 7-100), the rest additive grey rings at transparency 0.5-0.9.
7. Divide animation-synced waits by the playback speed argument; do not divide effect-internal durations.
8. Re-check the move's active tag after every wait.

## Flaws / anti-patterns

- The `Bubble` mesh is 0.002 studs with Transparency 4 and is scaled by 0.2 then 1.1 six times: it can never be seen. Its weld also passes degree values (-59, -84, -140) to a radians function. Dead content; do not copy.
- No screenshake, flash or light on release, unlike its sibling modules.
- No distance cull and no check that the left-leg part exists (R6-only name); a missing limb would error.
- The Bezier update yields one frame inside the Changed handler, so the part lags a frame, and the last handler can run after the part is destroyed.
- One emitter carries a `Delay = 0.4` attribute that the shared emit helper does not read (it reads `EmitDelay`), so it fires at 0.
- Several emitters have fractional EmitCount (16.5), which truncates.
- Trail waits (0.01) are not divided by speed while the release time is, so at high speed the gather overlaps the kick.

## Gaps

- The real silhouettes of mesh ids and texture images were not viewable; shape names (ring, cone, disc) are inferred from sizes, names and how they are tweened.
- Default for `Decal_StartTransparency` when unset was not confirmed.
