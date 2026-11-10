# FlameShikaiFX

## 1. What the player sees
The blade strikes the ground 2.5 studs in front of the caster with a small orange flash and sparks; 0.4 s later the
ground erupts in a 40-75 stud fire blast (a white ring snaps flat, a wind disc slams down from 14 studs up, orange
neon shells spin outward) and a ring of flames keeps burning on the floor for 1.5 s.
Category: **slam / ground eruption (AoE)**, fire element, with variant recolouring.

Fire params: `string` (sub-effect name; only `"FlameSurge"` is implemented), `Character`, `AbilityVariant` (colour
variant key), `position` (read, unused).
Assets in use: `Fire_SwordImpact` (58 emitters), `Effect` (6 mesh layers, 97 emitters, 2 PointLights, 1 camera-shake
RayValue). Also shipped but **unused**: `Fire_SwordImpact (Old)` and `Effect (Old)` (about 200 emitters, 5 mesh layers):
see section 9.

## 2. Timeline
Seconds after Fire. Nothing here is divided by an animation speed.

| t | what fires | values |
|---|---|---|
| 0 | `Fire_SwordImpact` cloned, pivoted to root CFrame, variant-recoloured, all emitters burst (plain emit helper) | burst part 2.5 studs below and 2.55 studs in front of root (sword tip on the floor) |
| 0 | core flash `Glow` x2, sparks `Emit` (N 20), `wave`, smoke | life 0.1-1.5 |
| 0.05 | 4 flat `shockwave` rings (EmitDelay 0.05) | life 0.05-0.2, size 8-15 |
| 0.18 | falling debris (`ParticleEmitter2` N 6, `ParticleEmitter1` N 5 x2, EmitDelay 0.18) | life 0.3-3 |
| 0.4 | `task.wait(0.4)`: `Effect` cloned to the root CFrame (re-sampled), recoloured | |
| 0.4 | both PointLights tween Brightness and Range to 0 over 0.4 s (default Quad Out) | floor light Range 12, Brightness 1; burn light Range 15, Brightness 2 |
| 0.4 | 6 mesh layers fired (simple Start/End tween module) | 0.1-0.9 s each (one layer mis-placed, see Flaws) |
| 0.4 | `flamefloor` emitters burst (EmitDelay 0.02-0.23 on 5 of them; `Rays` streams 0.1 s, two `Color` sparks stream 2 s) | |
| 0.4 | `BurnPart` emitters `Enabled = true` (rate streams, EmitCount attributes ignored) | Rate 1-25 |
| 0.4 | Screen shake at the effect pivot | duration 0.25, intensity 40, range 90 |
| 0.42-0.63 | delayed ground layers: dark ground decal +0.02, rising wave +0.1, impact streak +0.075, scorch `GS 3` +0.12 and +0.23 | |
| 0.5-1.3 | all meshes done (0.1, 0.1, 0.65, 0.76, 0.9 s) | |
| 1.9 | `BurnPart` emitters disabled; lights tweened to 0 again (already 0) | 1.5 s of burning |
| about 5.2 | last particles (2 s spark stream + up to 2.4 s life) | |
| 8.0 / 8.4 | `Fire_SwordImpact` / `Effect` destroyed | |

Total: 0.4 s tip-hit, eruption at 0.4, 1.5 s burn, visible until about 5 s, cleanup 8.4 s.

Why the 0.4 s gap: the first beat (small flash where the blade touches) is the cause, the second (eruption) the
effect. A 0.4 s delay is long enough to read as two events, short enough to stay one action (inferred). A fixed wait
(not divided by speed) means the eruption will drift off the animation if the attack is sped up.

## 3. Camera, screen and lighting
- **Shake** (0.4 s): duration 0.25, intensity 40, range 90 studs. Fires on the eruption, not on the blade touch.
  40 sits between the batch's slam (30) and finisher (50) values. Range 90 is about 1.5x the visual blast width.
- **Second shake (dead)**: `flamefloor` holds a RayValue `CameraShake1` (amplitude 0.05, frequency 0.15, sustain 0.3,
  fade-out 0.7, falloff 80, position influence 3, rotation influence 2). Only the advanced emit module plays RayValue
  shakes; this module uses the plain helper, so it never fires.
- **PointLights**: both start at authored brightness on the eruption frame and fade to 0 in 0.4 s together with their
  Range. Orange #ff4006 / #ff722c. The fade of Range as well as Brightness makes the lit pool contract toward the
  centre, which reads as the flash collapsing (inferred). The 1.5 s burn has no light of its own (the second fade
  call does nothing): the floor fire relies on emissive particles only.
- No post effects. All glare is HDR decal colour (x33 to x3529) and emitter Brightness (up to 125).

## 4. Mesh VFX (Effect, t = 0.4)
Simple Start/End module: the Start part is cloned, tweened to End's Size and CFrame over `Duration`. A MeshPart fades
from `Mesh_StartTransparency` to 1; a part with a Decal stays invisible and its decal fades from
`Decal_StartTransparency` to End's decal transparency (1) and tweens to End's decal colour; a SpecialMesh scale tweens
to End's scale (`Mesh_TweenParams`, default Sine Out). Offsets are from the root part centre (floor about -3).

| layer | mesh / surface | start | end | rotation | dur, easing | transparency | read |
|---|---|---|---|---|---|---|---|
| `RingMesh` | meshpart 7472640445 (ring), Neon #f8f8f8 | 1.6 x 7.9 x 1.6 at +0.2 | **39.6 x 0.8 x 39.6** same place | none | **0.1**, Cubic Out | 0 > 1 | a tall thin column that snaps into a 40 stud flat ring in 6 frames: the shock front |
| `WindMeshFinal` | plane mesh 8501563708 scale 0.94 x 0.13 x 0.13 + decal 116988455101018 #dedede | +13.6 above root | scale 0.016 x 0.67 x 0.67 at -0.6 | yaw -95 > 13 (108 degrees) | **0.1**, Cubic Out, decal Cubic Out | decal 0 > 1 | a wind disc that falls 14 studs and widens 5x in 0.1 s: the downward slam of air |
| `ehe5` | meshpart 78165263765331, Neon orange #fa7334 | 2.8 x 2.0 x 2.7 at -1.8 | 32.8 x 7.2 x 32.5 at -0.1 | yaw 180 > 7 (173 degrees) | 0.76, Sine Out | **0 > 1** (starts opaque) | the solid orange body of the blast: 12x growth while half-turning |
| `ehe6` | plane mesh 8501563708 + decal 12482525722, #ff9600 HDR x33.5 | scale 0.005 x 0.096 x 0.091 at -0.1 | 0.091 x 0.72 x 0.68 at +0.5 | yaw -51 > 124 (175 degrees) | 0.65, Quad Out | decal 0 > 1 | swirling fire texture 7.5x growth |
| `ehe10` | plane mesh 8501563708 + decal 9841260857, #fffa64 HDR x196 | scale 0.30 x 0.12 x 0.12 at +4.6 | 0.31 x 0.68 x 0.66 at +1.7 | yaw 0 > -25 | 0.9, Cubic Out | decal 0 > 1 | hot yellow core disc that sinks 2.8 studs as it spreads 5.5x |
| `Model` | plane mesh 8501563708 + decal 9572542664, white HDR x3529 | scale 1.05 x 0.19 x 0.19, 7.8 above | 0.33 x 1.27 x 1.27, at ground | yaw 24 > 0 | 0.2, Sine Out | decal 0 > 1 | a falling white flash disc, **authored about 706 studs away from the root**, so it plays off screen |

Why:
- **Two 0.1 s layers first** (ring snap, wind slam): the impact frame is drawn by shape change, not by fading. A
  column-to-disc swap in 6 frames is read as "pressure released".
- **The body layers (0.65-0.9 s) all half-turn (108-175 degrees) and grow 5-12x**: fire that expands and rolls.
  Opposite yaw directions on `ehe5` (negative turn) and `ehe6` (positive) shear against each other.
- **Heights**: wind starts 14 studs up and lands; the yellow core sinks 2.8; the orange body rises 1.7. Opposed
  vertical motion inside one beat reads as "slam down, blast up".
- **Colour by layer**: white ring (shock) > yellow core (heat) > orange body > grey wind. The hottest colour is the
  smallest and shortest.

## 5. Particle stack

### 5.1 Sword impact (Fire_SwordImpact, t = 0)
| role | emitters | tex | N | life | speed / drag / accel | size | look |
|---|---|---|---|---|---|---|---|
| Flash | `Glow` x2 | 77024587778878 | 2 each | 0.1 | 0 | 0 > 9.7 at 20% | **Brightness 125**, #7d5d2e and #ff6a20, transparency 0.9 > 1 |
| Rings (+0.05) | `shockwave` x4 | 114681073274543, 101237502055064, 134323380005873, 134331135780741 | 1 | 0.05-0.2 | 1-20 / 10 | 0 > 8-15 | flat, LE 1, Brightness 5-35 |
| Hit discs | `ParticleEmitter5`, `ParticleEmitter3`, `Glow`, `wave` x2, `C` x2, `impact`, `Shock` x3, `Impact` | 114906485330680, 133545011641932, 14045123768, 12444217105, 17000888013, 140125495254603, 100182391582632, 15434990762, 120678672944827, 17785823287, 9659008631, 127143849984599 | 1-4 | 0.075-0.5 | about 0 | 6-19.2 | dark reds #93250e / #933518 at Brightness 40 shrinking 13.5 > 3.2 and 19 > 0; red > near-black > black colour sequences on `C` and `impact` (fire cooling to char) |
| Sparks | `Emit` | 138909764951768 | 20 | 0.3-0.95 | 23-40 / 4 | 2.2 > 0 | #ff320f, VelocityParallel, LE 1, B10 |
| | chip sparks x3 | 10213978205 | 2-13 | 0.4-3.3 | 7-60 / 2.6-6.4 | 0.3-0.56 > 0 | #ff5843, B10-15, ZOffset 5 |
| | `201degreefever` x2 | 137205114589400, 100943251563316 | 12, 3 | 0.36-0.83 | 46-83 / 9.5 / +8 to +11 | 0 > 2-2.8 | embers that rise, LE -0.8 to -3 B25, disc shape inward |
| Dust and smoke | `Smoke` x5, misc grey | 101885835391776, 108461569595357, 95636161015924, 119610264801902, 74240793633603, 88467445814889, 133023702740075 | 3-12 | 0.2-3.4 | 4-61 / 1-5 / up to -49 | 4.7-12 | greys #969696 > #474747, LE 0.3, Brightness 0.5-5 |
| Residue | `Ground3`, `Extra`, two long rings | 99167929535652, 100006062299754, 90529225584124, 89229348545107 | 1 | 2.1-3 | 0 | 4-17.6 | floor-flat grey patches |
| Debris (+0.18) | `ParticleEmitter2`, `ParticleEmitter1` x2 | 111347014020918 (2x2), 93058936006063 | 5-6 | 0.3-3 | 5-32 / 4-6 / -40 | 0.34; 1.3-5.8 | grey chunks falling back |
| Heavy chips | `ParticleEmitter` (10077113527) | | 2 | 1-2.1 | 31-74 / 7 / **-140** | 4.2 > 11.8 | #61574e clods |

Why: a small (6-19 stud) red-dark hit with Brightness 40-125 flashes. Its job is to mark the touch point. The debris
is delayed 0.18 s so chunks fly after the flash rather than inside it.

### 5.2 Eruption (Effect.flamefloor, t = 0.4)
Floor part 3 studs below root, 1 stud forward, 15.5 x 14.7. Groups (about 85 emitters):

| role | key emitters | tex | N | life | speed / drag / accel | size | look and why |
|---|---|---|---|---|---|---|---|
| Giant shock | `z` x2 | 18527700887, 17388367001 | 1 | 0.28-0.95 | 31-92 / **15.6** | 0 > **47-59** | flat white rings at 0.7 start transparency: the widest element, nearly invisible, sets the AoE edge |
| Flash frame | `ParticleEmitter4`, `RaysV`, `Rays`, `flare`, `Shock` x3, `ParticleEmitter`/`8`/`1`, `3` x2, `impactshock1`, `flash` | 118273025805267, 12015608405, 103285749763426 (4x4), 121582064811218, 120678672944827, 17785823287, 9659008631, 104805013801304, 72992933728177, 82154391051228, 18143597709, 70574682513107, 18449256519, 18235239525 | 1-3 | **0.05-0.3** | about 0 | 17-**76** | RaysV 19 > 76 in 0.05 s; one 72 stud disc for 0.14 s; flare 31 at Brightness 45; `impactshock1` B50. All the frame-one size lives here |
| Black impact | `ParticleEmitter2` | 101574925795548 | 3 | 0.07-0.11 | 0 | 0 > 19.6 | #000000 LE -1: a dark hole under the white flash (value contrast) |
| Vertical blast | `impacto` (5.7 up) | 122550818235400 | 1 | 0.1 | **173** | 0 > 49.5 at 6% > 0 | VelocityParallel rot -90: a column shooting up |
| | `ParticleEmitter` (+0.075) | 82073630435900 | 1 | 0.077 | 277 / 7 | 10.7 > 14.5 | second, later column |
| | `wave3Up` (+0.1) | 78089592556228 | 1 | 0.12 | 4-107 / **45** / **+215** | 0 > 17 | rising disc |
| Fire body | `smoke` (8x8), `fire higher` x2 (8x8), `-1`, `0`, `Flame`, `FlameA2`, `F`, `Fire` x5, `blare` x2 | 9144366618, 12406709969, 74037882453789, 121890167134574, 118580246332848, 86416894761655, 12123878312, 123465402549596, 137522316741539, 82768188289504, 137205114589400, 80859684668303, 16860267787 | 1-25 | 0.1-1.8 | 0-183 / 1-9 | 2-41.5 | `-1`: 25 near-black #140801 flames at LE 1 Brightness 12; `smoke` 17.8 > 41.5 grey at **Brightness 55**; flame colours run black > dark brown > orange (`fire higher`) or orange > dark red > black; Fire layers VelocityParallel rot -90 so the flipbook flames stand upright |
| Sparks | `specs1`, `Spec`, `Spec2`, `Emit`, `Orbs` x2, `Extra` (orange), `Color` x2 (2 s stream), `201degreefever` x3, `specs3`, `glarecustom` x2, `3b`, `Specs` x2, `ExtraDetails` | 96421246100567, 18268750108, 14007518610, 94938212693263, 138909764951768, 8030760338, 82186191180404, 10213978205, 137205114589400, 100943251563316, 75803544864527, 90248416204115, 122914780347288, 117724885163122, 82960878212619, 76182805072112, 132935702416414 | 1-21 | 0.1-2.4 | 30-235, drag 0.5-30, gravity from -368 to +38 | 0.8-14 | `specs1` leaves at 122-220 studs/s under -368 gravity (a short arc), `Spec`/`Spec2` 107-232 with +18-25 lift (sparks that float), `Orbs` 27-222 drag 7; Brightness 10-90 |
| Dark debris | `Extra` x2, `rocks`, `MultiRock`, `4` | 114136181891807, 82186191180404, 626588936, 7250560778, 96991945889335 | 1-6 | 0.45-1.8 | 66-140 / 1.6-16.5 / -12 to -185 | 0.4-22 | #35373a debris clouds, small rocks with heavy gravity |
| Smoke | `Smoke` x2, `6`, `SaketSmoke`, `C` (dark), wind x2, `4wardwind`, `spiral`, `8` | 108461569595357, 95636161015924, 18411302703 (8x8), 113398526623218, 133269519579916, 86068491595106, 13441431841, 82290379777184, 7180605578 | 1-3 | 0.15-3.4 | 1-83 | 6.5-30 | grey #3b3b3b-#969696; one wind at Brightness 65 for 0.15-0.5 s |
| Ground marks | `GS 3` (+0.12), `GS 3` (+0.23), `Geffects` (+0.02), `Geffects`, `Cracl`, `Ground3`, `Extra`, `C` | 2828069358, 118634951709939, 128592324662938, 137839452664466, 129407922571154, 99167929535652, 100006062299754, 140125495254603 | 1 | 1-3.1 | 0 | 8.8-28.8 | scorch #812f16 at Brightness 12-35 (glowing embers in the char), crack #ff6141 1.6-2 s, dark ground #141414 3 s. The scorch appears 0.12-0.23 s late, after the flash clears |

### 5.3 Burning floor (Effect.BurnPart, t = 0.4 to 1.9, rate streams)
| emitter | tex | rate | life | motion | size | look |
|---|---|---|---|---|---|---|
| `Smoke1` | 11163763158 (4x4 one-shot) | 25/s | 0.5 | 27-54 out, drag 6, **accel +402 up** | 12.6 > 8.8 | #ff5500 > #ff0000, LE 1, B15, VelocityParallel: flame tongues shooting up |
| `Fire` | 7216855030 | 3/s | 0.7-1 | 8.5, drag 10, accel +85 | 8 > 0 | same colours, B25, disc shape |
| `afterlfames` x4 | 81454798257036, 133691891926583, 137522316741539, 71027494556610 | 2-3/s | 0.5-1 | 3.5-42, drag 4 | 2.5-15 | orange > dark red, B5-25 |
| `C`, ember haze | 133269519579916, 133691891926583 | 1-3/s | 0.8-1.5 | slow | 3.6-20 | #2b2b2b / #872d00 > #240c00 dark smoke |

Why: total stream is only about 40 particles/s. The burn is a lingering tell of the damage area, not a second
explosion; low rate with very high upward acceleration gives tall, thin, fast licks that stay readable over the
residue smoke.

## 6. Beams / trails
None.

## 7. Sound
None in this module (no Sound children, no PlaySound call). The impact sounds must come from the ability's own code.

## 8. Scripting technique
- **Sub-effect switch**: one module, `Fire` dispatches on a string key (`FlameSurge`). Lets one effect file hold
  several stages of a transformation ability.
- **Variant recolouring** on both clones (`ApplyToBaseParts`): emitters, beams, lights, decals and base parts take the
  variant colour; anything tagged to opt out keeps its authored colour. One template, many skins.
- **Two clones, root re-sampled**: the eruption is placed where the root is at 0.4 s.
- **Burst + stream split**: the eruption part is burst with per-emitter EmitDelay; the burn part is just Enabled for
  1.5 s and disabled, so its density is set by Rate and its EmitCount attributes are ignored.
- Lights tweened by walking descendants for `PointLight`.

```luau
--!strict
local TweenService = game:GetService("TweenService")

-- Burst every emitter now (honouring EmitDelay), then run a separate rate stream for a fixed time.
local function burstAndBurn(burstRoot: Instance, burnRoot: Instance, burnSeconds: number)
	for _, inst in burstRoot:GetDescendants() do
		if inst:IsA("ParticleEmitter") then
			local count = math.max(1, math.round(inst:GetAttribute("EmitCount") or 1))
			task.delay(inst:GetAttribute("EmitDelay") or 0, function()
				inst:Emit(count)
			end)
		end
	end

	local streams: { ParticleEmitter } = {}
	for _, inst in burnRoot:GetDescendants() do
		if inst:IsA("ParticleEmitter") then
			inst.Enabled = true
			table.insert(streams, inst)
		elseif inst:IsA("PointLight") then
			TweenService:Create(inst, TweenInfo.new(0.4), { Brightness = 0, Range = 0 }):Play()
		end
	end
	task.delay(burnSeconds, function()
		for _, emitter in streams do
			emitter.Enabled = false
		end
	end)
end
```

## 9. Why it works / what to steal
- Cause then effect: 0.4 s between the blade touch (small, red, dark) and the eruption (huge, white > yellow > orange).
- Frame one carries the size: 47-76 stud flat flashes for 0.05-0.3 s, then 12-40 stud bodies for 0.6-0.9 s.
- Black under white: a 19.6 stud black disc for 0.1 s under the white flash; near-black flame sprites (#140801) inside
  the bright fire give it depth.
- Vertical columns (173-277 studs/s, 0.08-0.1 s) plus a 14 stud falling wind disc: the blast has height, not only
  radius.
- Scorch and crack decals appear 0.12-0.23 s late and stay 2-3 s.

Old vs new (both in the module, only the new is used):
- Old `Effect` mesh layers were slow (WindUp 1.0 s, Wind 0.6 and 0.5 s, Ring 0.5 s; ring 10 > 35 studs) with a 35
  stud light. The new version moves the shock to 0.1 s snaps (ring 1.6 > 40 studs) and keeps only the fire body slow.
  Faster shock + slower body is the better recipe: the old 0.5 s ring reads as a soft puff.
- Old sword impact used a decal at HDR x3529 on a 0.3 s mesh; the new sword impact uses particles only.

Flaws:
- The `Model` mesh layer sits about 706 studs from the template root, so its white falling disc never appears near the
  player (a template authoring slip).
- The RayValue camera shake is authored but never played (wrong emit path).
- Unused old models ship with the module (about 200 extra emitters loaded into memory).
- Fixed 0.4 s wait, not synced to animation speed; no MoveActive-style cancel check, so the eruption plays even if the
  caster is interrupted.
- No sound, no distance culling, no floor raycast (the floor parts assume a 3 stud root height).
- 8 s cleanup for an effect that is visually done at about 5 s.

## 10. Rules
1. Split a ground slam into touch (0-0.2 s, small, dark red) and eruption (0.3-0.5 s later, large, white-hot).
2. Shock layers snap in 0.1 s (column to flat ring, 1.6 > 40 studs); body layers grow 5-12x over 0.65-0.9 s and
   half-turn (110-175 degrees), in opposite directions.
3. Put the widest element (45-75 studs) on a 0.05-0.3 s flat sprite at 0.7 start transparency.
4. Add a black disc under the white flash for 0.1 s.
5. Add a vertical column (150-280 studs/s, life 0.1) so the blast has height.
6. Scorch decals 0.1-0.25 s after the flash, 2-3 s life, dark red with Brightness 12-35 to glow.
7. Lingering floor fire: rate streams (about 40 particles/s total) for 1.5 s, upward acceleration 85-400.
8. Fade lights' Range together with Brightness over 0.4 s on the impact.
9. Recolour from one template through a variant colour pass, with an opt-out tag for smoke and char.

Anti-patterns seen:
- Mesh layer authored far from the template origin.
- Authoring a shake object for a pipeline the module does not call.
- Shipping old effect versions next to the live ones.
- A fixed delay with no cancel check between two beats.

## Gaps
- The variant colour table (what `AbilityVariant` maps to) is outside this module.
- CollectionService tags (opt-out of recolouring) are not in the dump.
- Native size of plane mesh 8501563708 is unknown, so decal layers are given as SpecialMesh scales, not studs.
- No sound is in the module; whether the caller plays one is not visible here.
