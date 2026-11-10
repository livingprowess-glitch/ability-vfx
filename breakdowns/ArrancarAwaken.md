# ArrancarAwaken

**What the player sees:** a steady grey-white glare (rays, shards, an anime-style diagonal lens streak) burns at the caster's chest over a ground ring of rising streaks for 3 s, with a high-pitched looping whine. At 3.25 s it cuts off and the body erupts: swirling neon shells, flat discs that open from slits into 30-stud fans, four sweeping trail ribbons, huge curved black-and-white strokes falling from 40 studs up, smoke and wind, all in the player's energy colour, with a heavy shake.

**Category:** aura/transform (charge then release; a "form release" cast).
**Size:** script 105 lines; 185 instances; 82 ParticleEmitters (16 glare/floor + 66 explosion); 4 Beams; 16 Trails; 16 mesh parts (MeshPart and SpecialMesh) in 8 Start/End pairs; 1 PointLight; 2 Sounds.

Arguments: `Character`, `ReiatsuColor` (Color3). No `Speed` argument: every time is fixed.

This is the only module in the batch that fires its release through the authored-VFX runtime ("ForgeEmit" option of the emit helper) instead of the simple Start/End mesh helper. That runtime reads the full attribute set of an authoring plugin: per-layer `Duration`, `EmitDelay`, `EmitCount`, start/end part and mesh transparency, `Part_TweenParams`, random initial rotation (`MinInitRot`/`MaxInitRot`), rotation speed start/end, bezier curves for CFrame/size/transparency, beam width/curve/length tracks, and trail enabling.

## Timeline

| t (s from Fire) | what fires | values |
|---|---|---|
| 0 | Glare model cloned at the root part CFrame (follows nothing; stamped). Every emitter in it set `Enabled = true` | 16 emitters, rates 2.35-104 /s; debris 8 s |
| 0 | Shake at the root position | Duration 1, Intensity 20, Range 50 |
| 0 | Loop sound `Sound` on the root part | pitch 4, volume 1, roll-off max 1000 |
| 2.8 | Upper (chest) emitters disabled; any light under them would fade over 1 s (there is none) | tail of particles up to 1 s |
| 3.0 | Floor emitters disabled; floor PointLight Brightness and Range tween to 0 over 1 s | Sine InOut |
| 3.25 | Loop sound stopped. Explosion model cloned at the root CFrame | debris 8 s |
| 3.25 | Recolour: every emitter, trail and light not tagged `DontColor` set to the energy colour (beams and mesh parts are not touched) | |
| 3.25 | Explosion fired through the authored-VFX runtime: 66 emitters (about 240 particles), 8 mesh layers, 4 beams, 16 trails; every authored delay is 0 | layers last 0.1-1.8 s |
| 3.25 | `FinishSound` on the root part; shake | Duration 0.35, Intensity 70, Range 65 |
| 3.25 -> 5.05 | Longest mesh layer (`a`, 1.8 s) finishes; smoke and wind particles live to about 5.4 s on the slowest (`dwwd` up to 5.4 s) | |
| 8 / 11.25 | Glare model / explosion model destroyed | |

Total: 3.25 s charge + about 1.8 s release; 11.25 s to cleanup.

Why 2.8 / 3.0 / 3.25: the chest glare dies first, the floor 0.2 s later, and the release 0.25 s after that. The emitters' own lifetimes (0.5-1 s) mean the glare is still fading when the floor stops: a 0.45 s decrescendo that reads as an inhale before the burst (inferred).

## Camera, screen and lighting

| When | What | Values | Why |
|---|---|---|---|
| 0 | Shake | 1 s, Intensity 20 (shaker magnitude 1.0), Range 50 | Startup rumble, only once; the 3 s charge itself has no shake so it reads as stillness and tension |
| 3.25 | Shake | 0.35 s, Intensity 70 (magnitude 3.5), Range 65 | 3.5x stronger and 3x shorter than the opening: one hard kick on the release frame |
| 0-3.0 | Floor PointLight | Range 18, Brightness 0.55, white, fades 1 s from t=3.0 | Gentle up-light under the caster during the charge |
| 3.25 | Explosion lights | none present in the model | The release relies on Neon meshes and HDR decals (x6.1) for its light |

No screen flash, FOV or colour correction (compare EvolveEffect, which whites out).

## Mesh VFX

All explosion mesh layers are authored relative to the explosion root (character root at fire time). Heights below are relative to that root.

| Layer | Mesh / texture | Material, colour | Start -> End | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|---|
| `n` shell | MeshPart 4681227436 (swirl/burst shell) | Neon #d1d1d1 | 12.3 x 9.6 x 12.5 at -1.5, rot (5, 20, 0) -> 49.9 x 17.0 x 46.8 at -1.2, rot (-0.9, -80, -4.9) | 1.256 s, Cubic Out | part 0.925 -> 1 (mesh 0.9 start) | A wide, low dome that grows 4x in width but under 2x in height while yawing 100 deg: a flattened spiral blast that hugs the ground |
| `Swirl` x2 | 4681227436 | Neon grey #a3a2a5 and white | 22.7 x 12.0 x 22.7 at -2.9, yaw 155 / -150 -> 41.0-41.4 x 30.1-30.4 x 42.1-42.6 at +2.1, yaw 10 / 0 | 0.895 s, Cubic Out | start 0.925 (one at 0.7) -> 1 | Two copies of the same shell counter-rotate (145 deg and 150 deg) while rising 5 studs and growing 2.5x in height: a tornado that stands up. One at 0.7 start transparency is the bright core, the other at 0.9 the haze |
| `ShootMesh` | 4681227436 | Neon white | 10.1 x 6.0 x 10.1 -> 50.9 x 17.2 x 50.9, flipped upside down (roll 180), random initial yaw 0-360, spin -5 rad/s decaying to 0 | 0.1 s (EffectDuration 1.6) | 0.825 -> 1 | A 0.1 s 5x expansion: the impact frame of the release. Random yaw means two casts never look identical |
| `a` | MeshPart 4933939180, DoubleSided | Neon #ababab | 15.9 x 2.8 x 16.0 at -1.2 -> 28.4 x 32.2 x 28.4 at +3.8, yaw -32.5 -> -132.4 | 1.8 s, Cubic Out | mesh 0 -> 1, part 0.825 start | The longest layer: a thin disc that grows 11.5x taller into a column while turning 100 deg. DoubleSided so the inside wall shows when the camera is inside it |
| `Mesh1` | SpecialMesh 8501563708 (flat disc), decal 16892258895, decal colour white HDR x6.1 | invisible part, decal carries the image | 28.2 x 2.75 x 2.75 (a long thin slit, mesh scale 1.23, 0.09, 0.09) at +7.5 -> 5.9 x 30.6 x 30.8 (scale 0.26, 1.02, 0.99) at -6.0, rolled 90 deg | 0.3 s, Cubic Out (mesh Sine Out) | decal 0 (authored start 0.25) -> 1 | A horizontal line that opens into a vertical 30-stud fan while dropping 13.5 studs: a vertical slash-open "eye" of light. HDR x6.1 makes the decal bloom far brighter than a normal texture |
| `Mesh3` | same mesh and decal, HDR x6.1 | | 17.2 x 1.7 x 1.7 at +6.1 -> 14.0 x 12.5 x 12.6 at +3.7 | 0.1 s | 0 -> 1 | A smaller, 3x faster copy of Mesh1: the first-frame flash of the same shape |
| `Mesh2` | 8501563708, decal 18863726865 | | 11.7 x 2.7 x 2.7 at +1.4, roll 90 -> 14.1 x 30.0 x 30.2 at -1.1, yaw 126 | 0.6 s, Quad Out decal | decal 0.5 -> 1 | Same slit-to-fan trick at body height, slower, rotating 126 deg: the afterimage |
| `Trail` sweeper | invisible 9.5 x 33 x 0.73 Neon part carrying 4 attachments at +-12.4 studs (top, bottom, left, right) with 16 trails | Neon red authoring colour, part invisible | standing upright at -3 -> 8.3 x 9.5 x 0.7, rot (-78.9, 164.8, 116.1), 15.6 studs higher | 1.231 s, **Exponential Out** | part stays 1 | Not a visible mesh: a carrier that tumbles and rises so the trails on its four tips paint four curved ribbons. Exponential Out puts 90 % of the motion in the first 0.25 s, so the ribbons are drawn fast and then hang |
| `mar` streak rig | invisible 33 x 0.33 x 33 disc at +22 -> 17.9 x 0.18 x 17.9 at +0.9 | | random initial yaw 0-720, spin 7.9 -> 2.0 rad/s | EffectDuration 0.31-0.37 s | invisible | Carrier for 4 beams (below). Falling 21 studs and shrinking to half while spinning makes the beams sweep down around the caster |

Mesh layer timing summary: 0.1, 0.1, 0.3, 0.6, 0.9, 0.9, 1.23, 1.26, 1.8 s. Every layer starts at t = 3.25 with no delay; staggering is done purely by different durations with Out easings, so all layers explode together and leave in sequence.

## Particle stack

### Charge: glare at the chest (16 emitters on `Root`, about 0.6 studs below and 1.5 studs from the root pivot)

Colour grey/white (#727272-#9d9d9d, not recoloured: the charge is always white). All locked to part, Speed ~0.

| Role | Emitter | Texture | Rate /s | Lifetime | Size | Light | Why |
|---|---|---|---|---|---|---|---|
| Rays | Ray | 1053548563 | 12 | 0.5 | 12 -> 16.4 | LightEmission 1, peak opacity 97.5 % at mid-life, ZOffset 10 | Overlapping random-rotation ray bursts; 6 alive at any time create a flickering starburst |
| Shards | Shards | 8030734851 | 14.5 | 0.5 | 4.1 -> 7.5, Squash 1.5 | Brightness 2, ZOffset 10 | Spiky inner layer |
| Flares | Flare x4 | 1084975295, 101508205764852, 122220302868692, 123619962802347 | 3.5-4.5 | 0.5-0.7 | 13.6, 20.4, 23.0, 35.3 constant | Brightness 0-5; transparency 1 -> 0 at 12 % -> 0 until 86 % -> 1 | Constant-size flares with fast fade-in and long hold: they read as steady light, not pulses. Four sizes 13.6 to 35.3 build a radial falloff |
| Glow | Glow | 867619398 | 3.25 | 1 | 12.3 | peak opacity 25 % | Soft core |
| Ring | Ring, ActivateRing (4x4) | 14530167738, 71570654111653 | 2.35, 3.2 | 0.37-0.7 | 0 -> 18.6; 0 -> 26.9 | Brightness 5-10 | Expanding rings 2-3 times per second: the pulse of the charge |
| Lens streak | Glow x4 on an attachment rolled -45.7 deg | 78456340629119, 80041564039548 | 5.9-9.8 | 0.5-0.76 | 13.5, 19.5 | one at Brightness 15, three at 0.001 | The roll gives the classic diagonal anime glare. Emitted Right/Front with speed 0.005 so the sprite orientation follows the attachment. Brightness 0.001 copies are faint shadows of the bright one |

### Charge: floor (3 emitters on a 28 x 28 stud flat part about 3 studs below the root)

| Emitter | Texture | Rate /s | Lifetime | Speed | Size | Why |
|---|---|---|---|---|---|---|
| Streaks3 (8x8) | 109465107844144 | 104 | 0.2 | 2-34, Accel +1.1 Y | 1 -> 2.9, Squash 0.5 | Short upward streaks across the whole 28-stud floor: the ground is being pulled up |
| Spinning Petal | 89677099296173 | 104 | 1-2 | 27-53 | 0 -> 0.25 -> 0 -> 0.12 -> 0 (two blinks) | Tiny motes that blink twice in flight |
| stylized blast232 (4x4) | 16997139142 | 54 | 1-2 | 11-22 | 0 -> 1.7 -> 0, Squash -4, 90 % transparent | Faint long streaks |

262 particles/s on the floor during the charge, most of them under 3 studs.

### Release (66 emitters, about 240 particles, all EmitDelay 0)

| Role | Emitters | Textures | Count | Lifetime (s) | Speed / forces | Size (studs) | Light | Why |
|---|---|---|---|---|---|---|---|---|
| Core flash | "flare grow?", flare, flare light, clash, clash 2, glow | 3052949762, 17001685084, 12331415766, 15913253480, 18135149428 | 1-8 | 0.19-0.5 | ~0 (flare light 0-18, Drag 12.9) | 0 -> 43; 27.7; 0 -> 35 (+-70); 15-29; 73 | Brightness 75-150 on the flares, LightEmission 1, colour #3a13ff, ZOffset 4.7-11 | Brightness 150 sprite at 43 studs for 0.19 s: the hottest frame of the whole module, recoloured to the player's hue |
| Flat bursts | "1" x7, "3" x5, "6" x2, glow | 17848837505, 17848614566, 17850034096, 17873804669, 17860058383, 17875457442, 17875722355, 18423510035, 17848647033, 17844277603 | 1-6 | 0.12-2.4 | ~0, VelocityPerpendicular | 0 -> 22-41; one 41.9 -> 0 in 0.115 s | Brightness 0-3.75, LightEmission 0.5-1 | A sheet family (sequential asset ids) of flat burst shapes. Lifetimes 0.115, 0.23, 0.29, 0.35, 0.58, 1.1-1.5, 2.4 s: the same burst repeated at seven time scales so the shape seems to keep expanding. Two (`3`, `6`) ramp white -> grey -> #151515 to leave a dark ghost |
| Big flat rings | 4 unnamed + "dwwd" debris | 85929893898790, 91815192330353, 102528042435670, 84376011823186, 116143171251934, 7216856402, 126971804362236, 12486978769 (4x4) | 1-15 | 0.3-5.4 | 0-5, dwwd 0-73 with gravity -7 | 19-73 | Brightness 0.1-7.5 | `84376011823186` starts at 54 studs and shrinks to 0 with Squash -1.8 -> 1: an implosion ring inside the explosion. `dwwd` is the residue that falls for up to 5.4 s |
| Shockwaves / waves | Wave x2, wave, Ring, Shock, Water | 101697937379717, 9556807995, 122878297110914, 96081124815628, 92158603048457 (4x4) | 1 | 0.02-1 | ~0 | 0 -> 24-60 | `wave` Brightness 55 with LightEmission -5; colour sequence white -> 4 violets -> #2b059c -> #1d1d1d | The authored 7-key colour sequence (white flash then hue then near-black) on rings, spikes and water is a full value ramp inside one particle. These emitters are probably tagged `DontColor` since the sequence would be lost (inferred) |
| Spikes | Spike (4x4) | 123666961721550 | (attribute) | 0.05-0.29 | 75-117, Accel +200 Y, Spread 100 | 6.9 -> 13 -> 0 | same 7-key ramp | Upward thorns that pop in at 32 % of life (transparency 1 -> 0 at 0.32) |
| Smoke | Smoke x6 | 125085407527682 (4x4), 70406282944999, 11799607237 (8x8), 76719524962789, 119610264801902, 101885835391776 | 6-14 | 0-1.5 | 87-352 with Drag 4-12.7, one with gravity -146 | 0 -> 7.4-45 | grey #666666-#9e9e9e, LightEmission 0.1-0.6 | Fast radial jets that stall (speed 130-350, Drag 12.7): the dust ring kicked out by the release. One has gravity -146 so it slams down |
| Wind | Wind x7, Windy, w | 15347951850, 119354911434411, 71539114081580, 73797719822860, 72558801694475, 82704478244812, 15811890822, 104218984555791, 93598549245941 | 1-6 | 0.2-1.6 | 0-117 | 0 -> 16-67 | grey/white, LightEmission 1, Brightness 0.01-15 | Swirl and gust sprites in greys; `Wind` with RotSpeed 850 is a quick spinning vortex |
| Glow | Glow x2 | 77024587778878 | 1 | 0.25 | 0 -> 47 | Brightness 4, colour #3e39ba, 43 % opaque peak | Coloured haze |
| Sparks | unnamed | 10213978205 | 15 | 1.1-3.8 | 26-67, Drag 2.3 | 1.1 -> 0 | Brightness 7.5, #4622ff, ZOffset 5 | Residue motes |

## Beams / trails

**Streak beams (4, on the `mar` rig).** Texture 94706740613946, TextureLength 0.25 with TextureSpeed 0, Width0 55.7 -> Width1 4.6, CurveSize0 -1.4 / CurveSize1 11.1, colour gradient black -> white at the middle -> black, transparency 1 -> 0.73 -> 1, LightEmission 1, Brightness 1.5. Each runs from 42.6 studs above its anchor down to 2.3 studs, anchors placed 8 studs out on four sides. Why: a 56-stud wide top tapering to 4.6 at the bottom, curved, with a black-white-black colour band, makes four huge brush strokes that hook down into the caster; spinning the rig (7.9 -> 2 rad/s) and dropping it 21 studs whips them around. The black edges keep them readable in bright scenes. They are not recoloured.

**Sweep trails (16, 4 per tip of the `Trail` carrier).** All FaceCamera, enabled by the runtime when the carrier is emitted.

| Trail | Texture | Lifetime | Brightness | Colour | WidthScale | Why |
|---|---|---|---|---|---|---|
| Trail (thin) | 96882034728592 | 0.47 | 0.1, LightEmission 0.7 | white | 1 -> 0 | Faint tapering edge |
| Beam116 x2 | 86702035192688, 135648138924396; Static, TextureLength 11.7 | 0.39-0.51 | 15 | #452be2, #4e38d7 (recoloured) | 1 -> 0.8 -> 0.66 -> 0.48 -> 0 | Main coloured ribbon, tapering along its life |
| Trail (dark) | 115729846840872, Static, TextureLength 42.8 | 1.48 | 100, LightEmission 1 | #888888 -> black at 45 % | 0.69 -> 0.98 -> 0.73 | Longest-lived ribbon that goes from grey to black: the trailing shadow |
| "1" | 11547159458, Static 5.3 | 0.31 | 100 | #300eff | 0 -> 0.26 at 5 % -> 0 | Hot thin core that lives 0.3 s |
| gaz | 72423532765238, Static 11.7 | 0.99 | 0 | #f790ff | 5 (5x width) | Wide soft gas band behind the ribbon |

Width comes from the 0.75-1.4 stud distance between each tip's A and B attachments times WidthScale. Static texture mode stretches one painted stroke over the trail's length instead of tiling it.

## Sound

| Sound | Id | When | Settings | Why |
|---|---|---|---|---|
| Sound (loop) | 9125674722 | 0 -> 3.25 s, on the root part | Looped, pitch 4, volume 1, roll-off max 1000 | A loop at 4x pitch is a thin high whine: the charge tension. Hard stop at the release |
| FinishSound | 9120705982 | 3.25 s, on the root part | volume 1, roll-off 30-200 | The release boom, full volume within 30 studs |

## Scripting technique

- **Fixed-time module.** No speed argument; the charge length (3.25 s) matches a fixed-length animation (inferred).
- **Authored model, script toggles.** The glare model's emitters are authored disabled and enabled in one loop at t=0, then disabled by sub-part (`Root` at 2.8 s, `Floor` at 3.0 s). Grouping emitters under named parts is what allows staged shutdown with two lines of logic.
- **Charge colour vs release colour:** the charge is never recoloured (always white glare); only the release takes the player's colour. The bright neutral charge makes the coloured release the moment the colour appears.
- **Selective recolour by tag:** `DontColor` keeps authored multi-key ramps (white -> hue -> black) intact.
- **Authored-VFX runtime for the release:** one call fires particles, mesh tweens, beams with animated width/curve tracks, spinning carriers and trails, each layer with its own duration and easing curve stored as attributes. Use it when a release has more than 3-4 mesh layers with different timings; the script stays 10 lines.
- **Trail painting with a tumbling invisible carrier:** put 4 attachment pairs at the ends of a long invisible part, tween the part (rotate ~150 deg on two axes, rise 15 studs, Exponential Out 1.2 s) and let trails draw the arcs.
- **Slit-to-fan discs:** flat disc mesh scaled (1.2, 0.09, 0.09) -> (0.26, 1.0, 1.0): it starts as a line and opens into a disc on the perpendicular plane.
- No distance cull, no raycast; both models are stamped at the root CFrame and do not follow.

Fresh sketch of a staged charge and release:

```lua
type Stage = { at: number, run: () -> () }

local function setEmitters(root: Instance, enabled: boolean)
	for _, d in root:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d.Enabled = enabled
		end
	end
end

local function chargeThenRelease(rootPart: BasePart, charge: Model, release: Model, energy: Color3)
	local chargeFx = charge:Clone()
	chargeFx:PivotTo(rootPart.CFrame)
	chargeFx.Parent = workspace.Debris
	setEmitters(chargeFx, true)
	task.delay(8, chargeFx.Destroy, chargeFx)

	local stages: { Stage } = {
		{ at = 2.8, run = function() setEmitters(chargeFx.Upper, false) end },
		{ at = 3.0, run = function() setEmitters(chargeFx.Floor, false) end },
		{ at = 3.25, run = function()
			local burst = release:Clone()
			burst:PivotTo(rootPart.CFrame)
			recolourUntagged(burst, energy, "KeepColour") -- skip layers with authored ramps
			burst.Parent = workspace.Debris
			fireAuthoredLayers(burst) -- each layer reads its own Duration / easing attributes
			task.delay(8, burst.Destroy, burst)
		end },
	}
	local elapsed = 0
	for _, stage in stages do
		task.wait(stage.at - elapsed)
		elapsed = stage.at
		stage.run()
	end
end
```

## Why it works / what to steal

1. Charge in neutral white/grey, release in the player's colour: the hue arrives exactly on the impact frame.
2. Stage the shutdown: upper glare off at -0.45 s, floor off at -0.25 s, release at 0. Emitter lifetimes (0.5-1 s) blend the stages.
3. Two shakes only: startup 1 s at magnitude 1.0, release 0.35 s at 3.5. Leave the 3 s charge without shake so the release contrasts.
4. Glare recipe: constant-size flares at 13.6 / 20.4 / 23 / 35 studs with 12 % fade-in and 86 % hold, rays at 12 per second with random rotation, a -45 deg rolled lens streak at Brightness 15, rings 2-3 per second.
5. Fire every release layer at t=0 and stagger with duration only (0.1, 0.1, 0.3, 0.6, 0.9, 1.25, 1.8 s) and Out easings.
6. Counter-rotating copies of one shell mesh (145-150 deg each way), one at 0.7 start transparency and one at 0.9, rising 5 studs and growing 2.5x in height: tornado from two parts.
7. Slit-to-fan disc with an HDR (x6) decal for the brightest shape on screen without a light.
8. Repeat one burst sprite at 6-7 lifetimes from 0.1 to 2.4 s for continuous expansion.
9. 7-key colour sequence white -> hue (4 keys) -> dark blue -> near-black on rings and spikes: flash, colour and shadow in one particle.
10. Paint arcs with trails on a tumbling invisible carrier, Exponential Out, plus a long dark trail (1.5 s) under short coloured ones (0.3-0.5 s).
11. Big curved beams with a black-white-black colour band, 56 -> 4.6 stud taper, on a spinning falling rig.
12. Pitched-up loop (x4) for charge tension, hard-stopped on release.

## Flaws / anti-patterns

- No `Speed` argument: if the animation is sped up the VFX desyncs.
- The 2.8 s light fade looks for lights under the chest part, which has none; the code path does nothing.
- Beams and mesh parts are excluded from the recolour (only emitters, trails and lights are tinted), so the four big streaks and the neon shells stay white/grey for every player colour. This may be intended for value contrast, but the shells are Neon grey at 0.7-0.9 transparency, so they read as white fog over the colour (inferred).
- No distance cull and no quality tier for 66 emitters, 16 trails and 8 mesh layers.
- The glare and the explosion are stamped at the fire position and do not follow the caster if it moves during the 3.25 s charge.
- Debris lifetimes (8 s) exceed the longest visible layer (about 5.4 s) by 2.6 s: harmless but wasteful.
- Authoring-plugin attributes (`@Enabled`, `@Relative`, `@StartOffset`, `_EasyMeshEmitData`) are left on every instance, including the charge model that never goes through the runtime.

## Gaps

- The runtime's bezier curve payloads (`Part_CFrame_Curve`, `Mesh_Scale_Curve`, beam `Width0_Curve` and so on) are binary strings in the extract, so exact easing shapes for the release layers are unknown; the stated easings come from the `*_TweenParams` attributes.
- Without CollectionService tags, which explosion emitters carry `DontColor` is inferred from their authored multi-key colour sequences.
- Whether the runtime ever disables the 16 trails it enables is not visible from the top-level runtime file; they are destroyed with the model at 11.25 s at the latest.
- The beam runtime's width/curve tracks (`Width0_Start/End`, `CurveSize0_Start/End`, `Length_Scale`) exist as attributes; how they combine with the authored widths was not traced.
