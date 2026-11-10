# WhitewalkerSlam

## 1. What the player sees
A black streak drops from 14 studs overhead into the ground and flattens into a 27 stud disc while pale-blue wind
shells spin outward to 50-70 studs, with a saturated blue flash, ice shards and grey ground smoke. Eighteen flat,
half-transparent neon ice slabs then appear in three widening rings around the caster and stay for 3-4 s.
Category: **slam / AoE with lingering ground residue**.

Fire params: only `Character` (root part read directly, no nil guard). Single-shot: everything fires on the Fire call.

## 2. Timeline (seconds from Fire)

| t | what fires | values |
|---|---|---|
| 0 | `SlamMove` model pivoted to root CFrame, parented to the debris folder | cleanup 3 s |
| 0 | all 60 emitters burst (about 330 particles) | every EmitDelay is 0 |
| 0 | 5 mesh layers start (explicit mesh-emit call) | durations 0.3 / 0.45 / 0.6 / 0.6 / 0.7 s |
| 0 -> ~0.1 | ring 1: 5 ice slabs, one per frame, spread +-5 studs, about 9 studs wide | fade in 0.25 s to alpha 0.5 |
| +0.05 | ring 2: 6 slabs, +-10 studs, about 13 wide | |
| +0.05 | ring 3: 7 slabs, +-15 studs, about 17 wide | all spawned by ~0.4-0.45 s at 60 fps |
| 0.3 | drop streak mesh finished | |
| 0.45-0.7 | shell, wind and swirl meshes finished | |
| ~1.5 | most smoke and wind sprites gone; ice shard sprites to ~2.2, crack decal sprite to 5 (cut at 3 by cleanup) | |
| 3-4 (random per slab) | slab fades to alpha 1 over 0.5 s | |
| 10 | slabs destroyed | |

Impact reads in 0.7 s; residue lasts about 4.5 s; last instance gone at 10.4 s.

## 3. Camera, screen, lighting
None in this module: no shake, flash, light or sound objects (see Gaps). Brightness is carried by emitters with
Brightness 22-55 and by neon meshes.

## 4. Mesh VFX
Five `Model{Start, End}` pairs in a folder named `MeshEffects` (not the auto-fire folder name, so the script calls the
mesh emitter itself). Each clones Start and tweens to End's size and CFrame while fading. The model's `root` part sits
at the character root; the effect centre is authored **2.7 studs right and 3.2 studs forward** of it, where the blow
lands, not under the feet. Heights below are above ground (root is at 3).

| layer | asset | start -> end size | height | yaw turn | dur / ease | start alpha | why |
|---|---|---|---|---|---|---|---|
| Mesh1 (drop streak) | SpecialMesh 8501563708, decal tex 16892258895, **black** | 24.6 tall x 2.4 wide -> 5.1 tall x 27 wide | centre 16.7 -> 3.4 | none | 0.3 Cubic Out | decal attr -2 | a thin vertical line that falls 13 studs and spreads into a disc is the whole slam told in one mesh: direction first, area second. Black gives contrast against the blue glow that follows |
| gig (shell) | SpecialMesh 104200487677378, inverted (negative scale), decal tex 99376117551803 tinted #abddff | (7.1, 9.9, 7.1) -> (33.7, 7.1, 34.0) | 3.9 -> 2.4 | 149 deg | 0.45 Cubic Out | decal attr -1 | 4.8x wider, 28 percent shorter: a dome squashing outward. The turn makes the texture streak |
| wind3 A | MeshPart 4681227436, Neon #f8f8f8 | (15.3, 4.2, 14.8) -> (51.2, 15.3, 50.2) | 2.1 -> 6.5 | 180 deg | 0.6 Cubic Out | 0.5 | rises 4.4 studs while tripling: air thrown up and out |
| wind3 B | same | (21.3, 5.9, 20.6) -> (71.4, 21.3, 69.9) | -3.7 -> 2.5 | 101 deg | 0.6 Cubic Out | 0.9 | starts below the floor so only its rim shows; 71 studs wide but nearly invisible (alpha 0.9), it sets the outer limit of the blast without covering the screen |
| Spin | SpecialMesh 136867373491158, inverted, decal tex 107138475066304, **black** | (0.6, 0.7, 0.3) -> (15.3, 0.1, 7.7) | 4.6 -> -0.3 | 176 deg | 0.7 Cubic Out | 0 | slowest layer: a black swirl that screws down into the floor after the flash |

Negative start transparency (-1, -2): the fade tween runs from that value to 1, and anything below 0 renders as fully
opaque, so the decal stays solid for the first third (-1) or half (-2) of the tween value range before it starts to
fade. With Cubic Out that still happens early, but it guarantees a solid first few frames. The fastest mesh (0.3 s)
gets the biggest hold.

Two yaw directions and five durations (0.3 to 0.7) stop the stack reading as one rigid object.

## 5. Particle stack
60 emitters, all burst once. Blue family #267eff, #417aff, #4687ff, #5d9eff, #72b2ff; grey smoke #626262-#9e9e9e.

| role | emitters (attachment) | tex | count | life (s) | size | key settings | why |
|---|---|---|---|---|---|---|---|
| core flash | `wave` (Startice, at floor) | 9556807995 | 6 | 0.02-0.12 | 0 -> 25.5 | **Brightness 55, LightEmission -5**, colour white -> #267eff at 6 percent -> #053b9c -> near black, drag 20 | 1-7 frame impact frame. Negative LightEmission with huge Brightness gives a hard-edged saturated blue instead of an additive white-out |
| ground rings | `Wave` x2, `Glow` x3, `glowFlare1` (Circles) | 101697937379717, 77024587778878, 6679618752, 6736814308, 9040996014 | 1, 1, 1, 1, 3, 4 | 0.14-1.0 | 0 -> 31.5; one shrinks 26 -> 0; glows 21-53 | Brightness 4-6, #4687ff / #3982ba, alpha 0.56-0.86 at birth | one ring grows while its twin shrinks: reads as a pulse. The 53 stud glow lasts 0.14-0.21 s as a soft area flash |
| crack decal sprite | `Crack` (Bottom) | 10977381003 | 1 | 5 | 10.8 constant | `VelocityPerpendicular`, alpha 0.76 hold | ground scar under the slabs |
| ground flare | `Flare`, `wind` (Bottom) | 17478678301 (4x4), 111453160791180 | 7, 1 | 0.05-0.2 | 0 -> 10.7 / 27 | Brightness 0 | |
| wind discs | `Wind` x2, `w`, `Wave`, 6 x `wind`, 2 x `smoke` (Wind, shockwaves) | 72558801694475, 73797719822860, 93598549245941, 107010242593227, 95752524558827, 111453160791180, 95143770508905, 74406026456360, 94660750010418, 85563186076856, 91230378159183, 74149687949243 | 1-3 each | 0.07-1.6 | 0 -> 20-50 | `VelocityPerpendicular`, speed about 0, alpha 0.6-0.85 from birth | a dozen different faint swirl textures, one sprite each, at 20-50 studs: fills the 50-70 stud mesh volume with texture at almost no overdraw cost |
| radial ground smoke | 4 x `Smoke` + 4 x `smoke` (Dust) | 18118931443, 82761263816477, 16867490141, 91230378159183, 74149687949243, 102567538643487, 84251750889260 | 7, 7, 7, 7, 2, 4, 1, 1 | 0.21-1.7 | 0 -> 6.8-10.9 (puffs), 0 -> 31-41 (flat sheets) | speed 22-75, drag 10-14, spread (0,180), EmissionDirection Right | puffs fired outward at up to 75 studs/s and stopped within about 5 studs by the drag: a ring that snaps out then hangs |
| heavy burst smoke | 5 x `Smoke` (Smoke) | 125085407527682, 11799607237 (8x8), 76719524962789, 119610264801902, 101885835391776 | 7, 4, 14, 9, 9 | 0-1.47 | 0 -> 5.6-34 | speed 65-266, drag 5-13, TimeScale 0.3-0.5, one with gravity -110; tagged `UseGroundColor` / `GroundOnly` | TimeScale under 0.5 slows the whole simulation, so very fast launch values turn into a thick slow-motion billow |
| ice shards | `glass` (ice vfx box 14.8 x 10.2 x 18.7) | 13413826512 (8x8) | 24 | 0.08-2.21 | 0 -> 1.6 -> 0 | speed 74, drag 5, gravity -12.7, Brightness 10 | |
| ice sparks | `ice1`, 2 x `Color` | 131310346942031 (2x2), 10213978205 | 17, 35, 35 | 0.35-1.48 | 1 -> 0, 1.6 -> 0 | Brightness 25-30, speed 11-226, ZOffset up to 16 | 87 small very bright sparks: the only fine detail, so they get the highest brightness |
| ice mist | `Mist`, `IceSmoke`, `Shocks`, `1Smoke` x3 | 14919880888, 90803204678658, 72835570049188, 18642494805, 114870038325062, 74941455059408 | 8, 2, 3, 6, 6, 6 | 0.32-2.97 | 0 -> 10-21 | #5d9eff-#7eb1ff, LightEmission 1; `Shocks` colour white -> blue -> near black with Brightness 22 | cold haze that outlives the flash and bridges to the slabs |

## 6. Ice slabs (scripted residue)
Template: MeshPart 120122174162771, Neon #799dff, authored (8.9, 1.5, 9.9). For ring n = 1, 2, 3:
- count n + 4 (5, 6, 7);
- position: root CFrame offset by random x and z in +-5n studs (a square, not a circle), y -3.3 (0.3 below the floor,
  so only the top 0.2-0.4 studs of a 1.0-1.4 stud tall slab shows... sunk on purpose to hide the mesh's underside);
- width (4n + 5) x random 0.8-1.2 = 9, 13, 17 studs nominal; height random 1-1.4; random yaw 0-360;
- spawn invisible, tween to alpha 0.5 in 0.25 s (default Quad Out), wait random 3-4 s, tween to alpha 1 in 0.5 s,
  destroy at 10 s;
- one frame between slabs, 0.05 s between rings.

Why: larger slabs further out with more of them per ring keeps coverage roughly even as the ring area grows. Random
3-4 s lifetimes make the ice melt in patches instead of vanishing as one object. Alpha 0.5 neon lets the crack sprite
and the floor show through.

## 7. Scripting technique
```lua
--!strict
local TweenService = game:GetService("TweenService")
local rng = Random.new()

local function scatterRings(origin: CFrame, template: BasePart, groundOffset: number, rings: number)
	for ring = 1, rings do
		local spread = ring * 5
		for _ = 1, ring + 4 do
			local slab = template:Clone()
			local width = (ring * 4 + 5) * rng:NextNumber(0.8, 1.2)
			slab.Size = Vector3.new(width, rng:NextNumber(1, 1.4), width)
			slab.CFrame = origin
				* CFrame.new(rng:NextNumber(-spread, spread), groundOffset, rng:NextNumber(-spread, spread))
				* CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
			slab.Transparency = 1
			slab.Anchored = true
			slab.CanCollide = false
			slab.Parent = workspace.Debris
			TweenService:Create(slab, TweenInfo.new(0.25), { Transparency = 0.5 }):Play()
			task.delay(rng:NextNumber(3, 4), function()
				local fade = TweenService:Create(slab, TweenInfo.new(0.5), { Transparency = 1 })
				fade.Completed:Once(function()
					slab:Destroy()
				end)
				fade:Play()
			end)
			task.wait() -- one per frame: avoids a single-frame spike and gives a ripple
		end
		task.wait(0.05)
	end
end
```
(The snippet destroys on fade end; the studied module keeps faded slabs alive until 10 s, which is wasteful.)

## 8. Why it works / what to steal
- Three time scales: 0.02-0.3 s (flash, drop streak), 0.45-1.5 s (shells, smoke), 3-4.5 s (ice). Each layer hands off
  to the next.
- Black meshes and a negative-LightEmission core give value contrast, so the blue reads on bright maps.
- Size hierarchy: flash 25, glow 53, shells 34-71 studs; slabs cover +-15 studs. The visual is larger than the
  residue, which marks the real area.
- The effect is authored at the strike point offset from the root, so one `PivotTo` aligns with the animation.

Flaws: slab height is a fixed -3.3 from the root with no raycast, so slabs float or sink on slopes and when airborne;
scatter is a square; slabs exist 5.5-6.5 s after becoming invisible; the 5 s crack sprite is cut at 3 s by cleanup;
no root nil-check; fractional EmitCounts (7.42, 2.5) are truncated; no audio or shake inside the module.

## Rules
1. Tell the slam with one mesh: tall-thin at height -> short-wide at ground, 0.3 s, Cubic Out.
2. Stagger mesh durations (0.3 / 0.45 / 0.6 / 0.7) and alternate rotation direction.
3. Very large shells (over 50 studs) start at alpha 0.5-0.9.
4. Core flash: lifetime under 0.12 s, Brightness 50+, negative LightEmission, colour ramp white -> hue -> dark.
5. Fast smoke: speed 20-75 with drag 10-14, or speed 65-266 with TimeScale 0.3-0.5.
6. Residue rings: count n + 4, spread 5n, size 4n + 5 with +-20 percent jitter, random hold 3-4 s.
7. Spawn scattered parts one per frame.
8. Author the stage at the strike point, with a root-aligned PrimaryPart.

## Anti-patterns seen
- Fixed vertical offset instead of a ground raycast for ground props.
- Keeping invisible parts alive for seconds after their fade.
- Particle lifetime (5 s) longer than container cleanup (3 s).
- Fractional EmitCount attributes.

## Gaps
- No sound or camera shake is in this module or its children; whether the ability's server/hit code plays them is not
  visible here.
- Several emitters carry `UseGroundColor` / `GroundOnly` attributes, but this module does not sample ground colour;
  the shared emit helper as documented does not either, so their effect is unknown.
- The mesh models also carry `Flipbook` id lists on Start/End with `Flipbook=false` on the model: unused here.
