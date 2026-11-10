# DragonFist_Part2

**What the player sees:** the attacker drives a grabbed enemy down from the air; the instant they come within 10 studs of the ground the enemy leaves three shattering after-images and a ~25-stud orange impact erupts: a cone slams down, rings flatten outward, an updraft twists up and dust rolls out.
**Category:** slam / AoE landing (second half of a two-part grab move).
**Size:** script 93 lines; 119 instances (67 emitters, 14 mesh instances forming 7 mesh layers, 1 sound). No beams, trails or lights.

Arguments: `Character` (attacker), `Enemy` (victim model), `ReiatsuColor` (the player's energy colour). No speed scaling.

## Timeline

`T` = the frame the downward raycast first finds ground (the module waits for it, so the impact syncs to the real landing instead of a fixed animation time).

| t (s) | What fires | Values |
|---|---|---|
| 0.000 / 0.015 / 0.030 | 3 after-images of the enemy (`CharacterClone`) | ForceField material, tinted `ReiatsuColor`, life 0.1 s, `breakAway`: at 0.05 s parts unanchor with velocity X +-30, Y 0-15, Z +-8 and shrink to 0 over 0.05 s |
| every frame from 0 | Raycast 10 studs straight down from the attacker's root (ignores characters and debris) | loops until a hit |
| T | Mesh model cloned, placed at hit position + 3.35 studs, keeping the attacker's facing | 5 s debris |
| T | `ContrastFlash`, only if the local character is within 20 studs | ColorCorrection to Brightness 0.1, Contrast 2, Saturation -1, Tint grey 163 over 0.1 s, reversed from 0.05 s, removed at 0.25 s |
| T | Screen shake | Duration 0.5, Intensity 60, Range 55 |
| T | Sound `Smash` | id 289842971, pitch 1.2, vol 1 |
| T | 7 mesh layers fired in one dispatcher batch | durations 0.3 / 0.44 / 0.6 / 1.0 / 1.0 / 1.3 / 2.5 s |
| T | `EmitParticles` on the `gaz` part (67 emitters, ~215 particles) | all at T except one ground ring at T + 0.18 |
| T + 0.18 | Delayed 19-stud ground ring | lifetime 0.8 s x TimeScale 0.8 |
| T + 3.0 | Last smoke gone | |
| T + 5.0 | Model destroyed | |

Total: T + ~3 s visible, T + 5 s cleanup. T is typically a few tenths of a second (fall time).

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| ContrastFlash | 0.1 s in, starts returning at 0.05 s, total ~0.15 s; desaturate to -1, contrast +2 | A black-and-white high-contrast frame is the impact frame. Gated to 20 studs from the local character so only the two fighters (and anyone adjacent) get the screen hit; spectators keep a clean view |
| Shake | 0.5 s, intensity 60, range 55 | The strongest shake in this batch for a single hit: this is the finisher of a grab. Range 55 is about 2x the visual radius |
| After-images | 3 clones 15 ms apart, 0.1 s life | Marks the moment the victim is torn downward; breaking apart converts the victim's silhouette into debris so the eye follows the fall |

No lights, no FOV change. Brightness is carried by Neon meshes and emitters with Brightness 15-800.

## Mesh VFX

All layers are Start -> End pairs fired through the mesh-emit helper. Heights are relative to the ground hit (model root sits 3.35 studs above it). All tween to Transparency 1.

| Layer | Mesh / texture | Start: height, size, yaw | End: height, size, yaw | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|---|
| Down-cone | mesh 5671930987, Neon grey `#a3a3a3`, double-sided | +9.45, 5.7 x 5.2 x 5.2, rot (0,90,90) | +2.97, 14.6 x 15.4 x 15.4, same rot | 0.3 s, Cubic Out | 0.8 -> 1 | Drops 6.5 studs while growing x2.8: a pressure cone following the fist. Shortest layer, so it reads as the hit itself. 0.8 start keeps a 15-stud Neon shape from blowing out |
| Colour column (`ColorMesh`) | mesh 15400721273 with decal tex 13575244871, decal tinted to `ReiatsuColor`; SpecialMesh scale negative on all axes | +15.5, scale (-4.24, -4.24, -2.67), yaw 78.4 | +2.93, scale (-5.39, -5.39, -2.77), yaw -42.9 | 1.0 s, part Cubic Out, mesh Sine Out | start -2 -> 1 | Travels 12.6 studs down with a 121 deg twist: the trail of the dive. Start transparency -2 means it stays fully opaque until the eased tween passes 2/3 (about 0.3 s) and only then fades: a hold-then-fade from a single tween. Negative scale turns the mesh inside out so the textured inner faces are seen |
| Spike-to-ring (white HDR) | mesh 8501563708, decal tex 9572542664, decal colour white overdriven (HDR) | +5.34, mesh scale (0.58, 0.105, 0.105), yaw -137 | +0.99, scale (0.183, 0.701, 0.701), yaw 0 | 0.44 s, Sine Out | 0 -> 1 | Long axis shrinks x0.32 while the cross-section grows x6.7: a vertical lance collapses into a flat disc at ground level. One mesh gives both the strike line and the ring |
| Faint shock | same mesh and texture, untinted | +4.16, (0.219, 0.107, 0.107), yaw 180 | +1.85, (0.125, 0.614, 0.614), yaw 144.5 | 0.6 s, Cubic Out | 0.95 -> 1 | Same motion, 36% longer, at 5% opacity: an echo that thickens the first ring without adding brightness |
| Slow wind (`SlashWind5`) | mesh 8501563708, decal tex 18766556311 on the Top face | +5.24, (0.447, 0.154, 0.149), yaw 174.7 | +1.52, (0.252, 0.615, 0.595), yaw -95.3 (90 deg turn) | 2.5 s, part Quad Out, mesh Quint Out | 0.84 -> 1 | The long tail. Quint Out on scale means 90% of the growth is done in the first ~0.9 s, then it drifts and rotates while fading: residual air |
| Updraft (`Swirl`) | mesh 4936753590, Neon white | +2.47, 15.8 x 4.8 x 11.9, yaw -3 | +6.16, 5.3 x 12.2 x 4.0, yaw 103 | 1.0 s, Cubic Out | 0.6 -> 1 | The only layer that goes up: wide and low becomes narrow and tall (width x0.34, height x2.5) with a 106 deg twist. Reads as air rebounding off the ground and gives the impact a vertical silhouette after the flat rings |
| Ground wave (`WindShock`) | mesh 4920625565, Neon `#f8f8f8`, double-sided | +0.09, 5.5 x 1.5 x 5.3, yaw 90 | +0.35, 24.0 x 2.05 x 23.4, yaw 40 | 1.3 s, Cubic Out | 0.96 -> 1 | Diameter x4.4 to 24 studs at ground level with a 50 deg turn. At 4% opacity it is a distortion-like rim that defines the final radius |

Read order by duration: 0.3 (cone) -> 0.44 (ring) -> 0.6 (echo) -> 1.0 (column, updraft) -> 1.3 (ground wave) -> 2.5 (wind). Downward layers finish first, outward next, upward and drifting last.

Rotation rule seen in every layer: Start and End differ in yaw by 35-121 deg. With an Out easing the spin is fast at first and settles, so even a plain ring has motion after it stops growing.

## Particle stack

Source part `gaz` is 6.2 x 2.2 x 6.7 studs, centred 1.2 studs above ground. Fixed fire colours `#ff421c`, `#ff643d`, `#c52a0b`; emitters tagged `Color` are recoloured to `ReiatsuColor`.

| Role | Emitters | Texture | EmitCount | Lifetime (s) | Size (studs) | Motion | Brightness / LE / ZOffset | Why |
|---|---|---|---|---|---|---|---|---|
| Core flash | Impact2 | 5755091589 | 4 | 0.10 | 24.8 -> 1.7 (shrinks) | static, flat | B 77, LE -2, Z 1 | Starts at full size and collapses in 0.1 s: an implosion flash. LE -2 with B 77 gives a saturated disc with dark edges instead of white-out |
| Core glows | Glow1, Glow2, Glow4, Glow3, Glow | 9515524899, 13348146849, 16879789169 | 1 each | 0.2-0.5 (ground glow 1.0) | 6.5-17; ground glow 9.7 -> 26 | static | B 3-6, Z -0.3 to 8.9 | Stacked at different ZOffsets so one sits behind and one in front of the smoke. The 1 s flat ground glow at 50% -> 100% transparency is the lingering heat |
| Vertical strike | impacto1, impacto (attachment +3.3) | 115212355971004, 122550818235400 | 1 each | 0.05, 0.10 | 0 -> 14.8 -> 0 | speed 52, VelocityParallel, squash -0.34 -> 1.43 | B 15, LE 1, Z 2 | Two 1-3 frame vertical streaks along the dive axis, stretched by squash: the line of the punch |
| Streak lines | yestripes, Shafitypathing, wtfblack | 110914231784894, 78672385724269, 14379736824 (4x4) | 2 each | 0.2-0.3 | 3.7-6.8 | speed 51-148, drag 9-25, VelocityParallel, squash up to 3 | orange B 25; one pure black B 0 Z -1 | High speed with drag 25 stops within ~5 studs. The black copy behind the orange ones gives each line an outline |
| Black backing | BLACKED circles, wtfblack, ExtraSpinDetails (LE -2.5, RotSpeed 1435) | 136173686873233, 98810796648814 | 1-2 | 0.2-0.6 | 0 -> 15-17 | static | B 0, colour black or LE below -2 | Dark shapes under the bright ones create value contrast so orange reads on any floor |
| Shock rings | shockwave x2, wave x3, CircleWhite, HalfWinds x2, ground ring (+0.18 s) | 134323380005873, 123667589944968, 116210118270349, 102121110258491, 13759144942, 81647741642420 | 1-2 | 0.15-1.2 | 0 -> 10-21.5 | static, flat, RotSpeed 300 on waves | LE 1, grey or orange | Fast rings (0.15-0.2 s) for the hit, slow spinning ones (0.4-1.2 s) for the air. The delayed ring at +0.18 s is a second beat after the meshes peak |
| Ground cracks | C, Ground | 140125495254603, 12118180335 | 1 each | 0.5, 0.75-1.2 | 4.2 -> 9.8; 7.0 | static, flat | B 15 with colour orange -> black; B 4 | Burn mark that cools to black |
| Fire body | RealisticSmoke, rea, Tornado x2, ddadadadad, g | 14066311352 (8x8), 13365068138 (8x8), 15861117170 (4x4), 125941661453742 | 1-8 | 0.3-1.8 | 0 -> 8-15 | speed 9-27, drag 5-10 | B 3.4-15, LE 1, Z -1 to 0.5 | The coloured volume. 8x8 one-shot flipbooks with random start so 4-8 sprites do not look cloned |
| Sparks | {guid}2 (25), Specs x2 (2 + 15), FreeSparks x2, C1 x2, 5, g x2, specs | 16879797476, 17226939594, 8511527728, 10213978205, 11037547494, 17582247573 | 2-25 (total ~90) | 0.1-1.45 | 0.5-5 -> 0 | speed 32-168, drag 2-15; one set accel +28 Y, one -12 Y | B 15-55 (two at 160 and 800), Z 1-5 | Largest burst uses drag 15 so it stops dead ~8 studs out. Upward-accelerated set rises like embers while the gravity set falls: two behaviours avoid a uniform sphere |
| Smoke / dust | irregularcloud1 x2, kazosmoke x2, ParticleEmitter2 (7), ParticleEmitter3, s2, s3, Smoke, Smoke1, 2 ground puffs (7 + 3), ParticleEmitter5, 2 squash puffs (6 + 6) | 80666333023927, 133861825046365, 119511358247689, 109979966595590, 72939281433366, 127900103415485, 10077113527 | 1-9 (total ~60) | 0.3-3.0 | 0 -> 5-11 | speed 5-74, drag 2-7, accel -13 to -87 Y, spread 0-999 (full sphere) from a ground attachment | B 0.3-5, LE -0.1 to 0.4, grey `#9d9d9d`-`#716e6a`, Z -0.1 to 2 | Fast start with drag 5 gives a ring that expands for ~0.3 s then hangs up to 3 s. One pair (grey + near-black copy of the same emitter) layers a dark core under a light edge |
| Rocks / chips | Rocks x2, t, ez x2, Derbi Grid1, Debree | 12111686783 (2x2), 12322749825, 15740276373, 117869062503783 | 2-9 | 0.17-2.35 | 0.2-0.5 (chips), 3-6 (slabs) | speed 6-180, accel -4 to -2058 Y | B 0.1-0.35, LE -0.9 to 0 | Unlit, small, gravity-driven: weight. One streak uses accel -2058 with TimeScale 0.3 to snap back to the ground within a frame or two |

Totals: 67 emitters, ~215 particles. Lifetime distribution: 60% of emitters under 0.6 s, smoke 1-3 s.

## Beams / trails

None.

## Sound

`Smash`, id 289842971, pitch 1.2, volume 1, parented to the impact root so it is positional. One sound only: the hit is a single beat and the grab's first part carries the build-up. Pitch 1.2 shortens and tightens a stock crash.

## Scripting technique

- **Land detection by polling.** Instead of a timed delay, the module raycasts 10 studs down from the attacker each frame and fires on the first hit. The effect therefore lands on the true ground height wherever the move is used, and on the right frame even if the fall length varies.
- **Placement.** The model is first pivoted to the attacker's CFrame (to copy facing), then repositioned to the hit point + 3.35 studs keeping that rotation. Meshes are authored relative to a root 3.35 studs above the floor.
- **Colour.** Only the `ColorMesh` decal and emitters tagged `Color` take the player's colour; fire stays orange. Limited tinting keeps the element identity (fire) while still signing the move with the player's colour.
- **Batching.** All mesh layers are collected into one array and sent to the dispatcher in a single call.
- **Distance gating.** Screen flash within 20 studs; shake within 55.

Reusable pattern (fire an impact when a falling character reaches the ground):

```lua
local RunService = game:GetService("RunService")

local function onLanding(root: BasePart, maxWait: number, probeDistance: number,
	params: RaycastParams, callback: (RaycastResult) -> ())

	local started = os.clock()
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function()
		if not root.Parent or os.clock() - started > maxWait then
			connection:Disconnect() -- never leave the probe running
			return
		end
		local hit = workspace:Raycast(root.Position, Vector3.new(0, -probeDistance, 0), params)
		if hit then
			connection:Disconnect()
			callback(hit)
		end
	end)
end

-- usage: place an authored impact model on the ground, keeping the character's facing
onLanding(rootPart, 1.5, 10, groundParams, function(hit)
	local impact = impactTemplate:Clone()
	local facing = rootPart.CFrame.Rotation
	impact:PivotTo(CFrame.new(hit.Position + Vector3.new(0, ROOT_HEIGHT, 0)) * facing)
	impact.Parent = workspace.Debris
end)
```

## Why it works / what to steal

1. Trigger the impact from a ground probe, not a timer, for any move that ends a fall.
2. Order mesh layers by direction and duration: down (0.3 s), out (0.44-0.6 s), up (1.0 s), drift (1.3-2.5 s). Each stage hands off to the next.
3. One mesh, two reads: scale the long axis down x0.3 and the cross-section up x6-7 to turn a spike into a ring.
4. Give every mesh a yaw difference of 35-120 deg between Start and End.
5. Start transparency below 0 (-2) to hold a mesh opaque for the first ~1/3 of its tween before it fades.
6. Start transparency 0.84-0.96 for large Neon wind shapes: they should be felt, not seen.
7. Pair each bright sprite family with a black or negative-LightEmission copy behind it.
8. A flash that begins at maximum size (24.8 studs) and shrinks over 0.1 s hits harder than one that grows.
9. Gate full-screen colour effects to a tight radius (20 studs) and shake to a wider one (55).
10. Three 15 ms-staggered after-images that break apart sell a violent direction change in 0.1 s.

## Flaws / anti-patterns

- The 1.5 s timeout does not work: the loop tests a local copy of the "done" flag taken before the timer runs, so if the attacker never comes within 10 studs of ground the per-frame raycast continues forever. The loop also keeps running one extra iteration structure after the hit only because that copy is refreshed there. Use a connection that disconnects on both hit and timeout (snippet above).
- No nil check on `Enemy` before the after-image calls beyond the dispatcher's own guard; no check that the attacker still exists inside the loop (errors if the character is removed mid-fall).
- The impact model is cloned with all 67 emitters before any distance check; far cameras pay full cost.
- Leftover tool attributes on meshes and emitters (`_EasyMeshEmitData`, `TimeScale_*`, `UseGroundColor`) are not read by this script; the dust is not tinted by the floor.
- Emitter names are throwaway (`ddadadadad`, `wtfblack`, a raw GUID), which makes the stack hard to maintain.

## Gaps

- CollectionService tags (`Color`) are not in the extract, so which emitters take the player's colour cannot be listed.
- Mesh ids are known but their shapes are not; shape descriptions (cone, lance, ring, twister) are inferred from size ratios, names and motion.
