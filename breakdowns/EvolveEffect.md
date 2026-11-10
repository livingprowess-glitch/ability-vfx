# EvolveEffect

**What the player sees:** the character turns into a solid glowing silhouette that pulses between its energy colour and white while a 150-stud pillar of streaked light, speed lines and ground lightning roars up around it for 3.5 s. Then everything detonates in one frame (a 100-160 stud burst of spikes, rings and smoke), the screen whites out for nearby players and fades back over 2.5 s, and the pillar thins away at 7 s.

**Category:** aura/transform (long channel + single detonation). Environment-scale: visible from hundreds of studs.
**Size:** script 205 lines; 284 instances; 166 ParticleEmitters (143 burst, 23 continuous); 31 Beams; 1 PointLight; 3 Sounds; 0 meshes.

Arguments: `Character`, `Speed`, `ReiatsuColor` (Color3, the character's energy colour), `isMenos` (large-form flag: whole effect scaled x3).

## Timeline

`s` = Speed. All script waits divide by it except the body colour pulse (fixed 0.5 s steps).

| t (s from Fire) | at s=1 | what fires | values |
|---|---|---|---|
| 0 | 0 | Body override: every MeshPart texture cleared, unions set to use part colour, every BasePart's material name saved in an attribute then set to Neon | whole character becomes a flat emissive silhouette |
| 0 | 0 | Ray 150 studs down from the root part (ignores characters and debris). Effect model placed at hit + 0.25 studs, upright (world axes, no character yaw) | if the ray misses, no model at all: only body pulse, sounds and flash play |
| 0 | 0 | Recolour: emitters and beams tagged `Color` get a flat ColorSequence of the energy colour; the PointLight takes it too | authored colour is red #e42a2a / #ff2827 |
| 0 -> 0.4/s | 0-0.4 | Every beam's Width0/Width1 set to 0 then tweened to its authored width | Sine InOut, 0.4 s |
| 0 | 0 | If large form: model scale x3 | pillar 150 -> 450 studs tall |
| 0 | 0 | Continuous emitters start (authored `Enabled = true`, they run as soon as the clone is parented): 23 emitters, rates 3-120/s | see particle stack |
| 0 | 0 | Shake at the model | Duration 2.5, Intensity 15, Range 60 |
| 0 | 0 | Looping sound `HollowEvolve1` on the root part | pitch 3, volume 3 |
| 0, 0.5, 1.0 ... | | Body colour loop: all parts tween Color to the energy colour (0.5 s), then to white (0.5 s), repeat | Quad Out, period 1.0 s, not speed-scaled; about 7 half-cycles |
| 2.75/s | 2.75 | Warning beat: sound `HollowEvolve3` at the root position; second shake | Duration 0.3, Intensity 25, Range 75 |
| 3.5/s | 3.5 | **Detonation:** 143 emitters fire 615 particles in one frame (all EmitDelay 0) | lifetimes 0.03-0.9 s for the burst, smoke up to 18.7 s |
| 3.5/s | 3.5 | Third shake | Duration 3.5, Intensity 75, Range 150 |
| 3.5/s | 3.5 | Screen flash if the camera is within 75 studs of the character | white, fade in 0.25 s to fully opaque, fade out 2.5 s |
| 3.5/s | 3.5 | Loop sound stopped; `HollowEvolve2` played at the root position | roll-off 100-2000 studs |
| 7.0/s | 7.0 | Colour loop stops; saved materials restored | textures and original colours are not restored here |
| 7.0/s | 7.0 | Wind-down: all emitters disabled; beams tween width -> 0 over 0.35/s (Sine InOut) while their transparency is replaced by a flat value animated 0.25 -> 0 -> 0.75 over about 1 s; light Brightness and Range -> 0 over 0.35/s | |
| 12 | 12 | Model destroyed | fixed, not speed-scaled; long smoke (up to 18.7 s) is cut |

Total: 7.0/s of show, 12 s to cleanup.

Structure: 2.75 s build, 0.75 s warning, detonation at exactly half of the 7 s. Why: the transformation needs time for the server to swap the character and for everyone nearby to look; the warning shake + sound 0.75 s before the burst is the anticipation beat that makes the white-out feel caused rather than random.

## Camera, screen and lighting

Shake intensity is multiplied by 0.05 to get the camera-shaker magnitude (roughness 9, fade-in 0.02 s, position influence 0.55 studs per axis, rotation influence 0.18 per axis), and only applies if the camera is within Range of the point.

| When | Duration | Intensity (magnitude) | Range | Why |
|---|---|---|---|---|
| 0 | 2.5 s | 15 (0.75) | 60 | A long low rumble for the channel. Magnitude 0.75 is the house default for a normal hit, held here 10x longer than the 0.25 s default: reads as ground vibration, not an impact |
| 2.75/s | 0.3 s | 25 (1.25) | 75 | A short jolt 0.75 s before the burst: the wind-up tick |
| 3.5/s | 3.5 s | 75 (3.75) | 150 | 5x the rumble magnitude, 150-stud range, and as long as the remaining show. The range steps 60 -> 75 -> 150 so more distant players are pulled in as it escalates |

Screen flash: full-screen white frame, transparency 1 -> 0 in 0.25 s, then 0 -> 1 in 2.5 s, only within 75 studs. Why: (1) it hides the frame where 615 particles of 100+ studs spawn on top of the camera, which would otherwise be an unreadable overdraw mess up close; (2) it hides the character swap; (3) the 10:1 out/in ratio gives a slow reveal of the new form through the smoke. Far players (75+ studs) get no flash and watch the burst itself, which is the better view at that distance.

Light: one PointLight on the ground part, Range 50, Brightness 1, recoloured to the energy colour, tweened to 0 at the end. Weak relative to the effect size; its job is to tint nearby ground and characters.

Body: Neon material + colour tween is used instead of a Highlight. Why: Neon parts bloom and keep the silhouette's true shape at any distance, and Color tweening on parts is cheap; clearing MeshPart textures is required because a textured mesh would still show its albedo through the colour.

## Mesh VFX

None. The pillar is built from 31 beams and the burst from large flat sprites (VelocityPerpendicular particles up to 166 studs); no MeshPart or SpecialMesh is used.

## Particle stack

### Continuous layer (runs 0 -> 7.0/s, authored Enabled, 23 emitters)

All on flat invisible parts at ground level. Colour red (recoloured) unless noted.

| Role | Emitter | Texture | Rate /s | Lifetime | Speed, forces | Size | Light | Why |
|---|---|---|---|---|---|---|---|---|
| Rising speed lines | "stylized blast232" (disc shape, VelocityParallel, 4x4) | 74690812410453 | 50 | 0.5 | Speed 218-623, Drag 9, Accel +935 Y, Spread 90 | 0 -> 10.3 (+-7.3) -> 0, Squash -0.5 -> -2.06 | Brightness 15 | Streaks spawn on a 16-stud disc 5.4 studs below ground and are flung upward. The +935 Y acceleration bends the 90 deg spread into a vertical column within 0.1 s |
| Rising streak sheets | "Ski" x2 (one Brightness 0.05, one additive Brightness 5) | 120771131337076 (4x4, framerate 0 = one random-less frame) | 35 each | 0.1-0.4 | Speed 286-572, Drag 15, Accel +1707 Y, Spread 70 | 0 -> 17.2 | pair: dark + additive | Same shape emitted twice, once near-black and once additive: the dark copy gives contrast on bright skies, the additive one on dark ground |
| Spikes | RoseSpike1 | 90842897983420 | default 10 | 0.2-0.4 | Speed 177, Accel +344 Y, Spread 60 | 18.3 constant | Brightness 15, ZOffset -2.5 | Thick 18-stud spikes behind the lines |
| Flame wall | FlameOld (sphere surface), DissolveDots (disc surface) | 126875441081895, 129225067985793 (both 4x4) | 35, 120 | 0.4-0.8 | Speed 63-263, Drag 4-8, Accel +105..126 Y | 23.6 -> 51.8; 13.1 -> 26.3 | Brightness 10, colour #ff3939 | On a 32.8-stud disc: the outer wall of the aura. Transparency fades IN over the first 20-50 % of life (1 -> 0) and particles die opaque: they pop out at the top instead of fading, which reads as upward flow |
| Ground rings | Shock, Shockwave2, SpreadBlack x2, "rin", "rings", "Wind crescents", "wind stuff", "Start" | 15422304881, 16082257301, 13323116797, 16009567511, 80405856413833, 106488490711262, 17085222506, 15333808121 | 3-35 | 0.12-1.2 | Speed ~0 (VelocityPerpendicular, lies on the ground) | 0 -> 26-88 | grey/white/black, LightEmission 1, Brightness 0.065-5 | Expanding ground rings at 4-12 per second in three values (black, grey, white) so the ring pulse shows on any floor colour |
| Ground lightning | "LInes" x3, C6 x2, ChargBEz | 135322163053359, 121467425234906, 88669093650260, 14707966237 (4x4) | 5-120 | 0.05-0.3 | Speed 1.5-610, Drag 5-25 | size curves with 2-3 spikes per life (0 -> 25 -> 0 -> 27 -> 0 -> 9 -> 0) | Brightness 5-15, ZOffset 5-15 | On a 64-stud ground square. The spiky size curve makes each particle flash 2-3 times in 0.2-0.3 s: lightning flicker without a script. ZOffset 15 pulls it in front of the smoke |
| Core disc | Circle (on an attachment 23 studs up) | 131750838430171 | 3 | 0.75 | Speed 0 | 80 constant, Squash 0.25 | Brightness 6.56, peak opacity 27 % | A soft 80-stud glow around the character's upper body |

About 440 particles/s in total for the channel.

### Detonation (t = 3.5/s, 143 emitters, 615 particles, EmitDelay 0 on all)

Orientation split: 58 VelocityPerpendicular (flat rings/crescents), 53 VelocityParallel (spikes/streaks), 26 camera-facing (glows, smoke), 6 world-up. Colour split: 88 red (recoloured), 41 grey #5b5b5b-#e5e5e5, 10 white, 4 black. 66 distinct textures.

| Role | Examples | Textures | Count each | Lifetime (s) | Speed / Drag | Size (studs) | Light | Why |
|---|---|---|---|---|---|---|---|---|
| White impact frame | unnamed flash, Flare147New | 17496866163, 9509570418 | 6, 1 | 0.03-0.09 | 0 | 103 -> 21 (shrinks), 0 -> 49 | Brightness 45, white | The first 2-5 frames are a huge white shape that collapses. It is the hit frame; everything else is seen through its afterimage |
| Radial spikes | Bluey, Spike, spark, "Color" x4 | 13745079473, 112694300264541 (4x4), 13386858482, 13751934467, 15687178002 | 10-28 | 0.05-0.45 | Speed 390-1400, Drag 3.4-20.5, Spread 360 | 0 -> 152 (+-66) at 11 % -> 10 -> 0; 0 -> 29; 12 -> 1.5 | Brightness 10-75, LightEmission -2 to 0.8 | Speeds of 400-1400 studs/s with Drag 14-20 put the particle at its final radius (40-100 studs) inside 0.05 s. The size spike at 11 % of life (152 studs) is a one-frame starburst. LightEmission -2 with Brightness 55-75 on the 4x4 spike sheet makes a dark-cored, hot-edged spike that stays visible against the white flash |
| Flat shock rings | circle1/2, blurry circles, RingsFade x2, shockwave x9, "cres" x5 | 17721874069, 119469865097672, 12999552602 (4x4), 12540960765 (4x4), 134323380005873, 123667589944968, 114681073274543, 18914193507, 17717027574 | 1-11 | 0.05-1.2 | Speed 0-34 (a few 90-285 with Drag 16) | 4-7 -> 76-133; rings 0 -> 40-97 | grey rings LightEmission 1; coloured ones Brightness 0-15 | Several rings on the same plane with lifetimes 0.05, 0.12, 0.3, 0.6, 1.2 s: the ring appears to keep expanding because short ones die inside longer ones. Grey rings start at transparency 1, snap to 0 at 7 % of life, then are 91 % gone by 27 %: a sharp edge then a long faint tail |
| Black accents | "5" x2, imp3, SpreadBlack | 7153311499, 12444217105, 116219164133423 | 2-5 | 0.2-0.8 | Speed 6-16 | 0 -> 59-95 | colour #000000, LightEmission 0.15-0.8 | 4 emitters only: enough black inside the red and white to give the burst an interior shape |
| Angled line jets | Lines1/Lines2 on 16 attachments in two rings (8 at 23 studs up, 8 at 7.5 studs up) | 80722718541686 | 3 each (96 total) | 0.1-0.8 | Speed 190-508, Drag 8.7, sideways Accel +-632 or +-1087, Spread 15 | 0 -> 1.3 -> 0 | Brightness 15, TimeScale 0.5, locked to part | Each attachment is tilted 10-25 deg and yawed around the pillar, with a strong sideways acceleration, so the jets curve like arcs peeling off a column |
| Big glows | Glow, RGB, "Color" (2x2) | 77024587778878, 80722718541686, 13801373992 | 3 | 0.07-0.43 | 0 | 0 -> 109; 0 -> 100; 142 -> 2.6 | Brightness 5-9, starts at transparency 0.8 | 100-stud soft glows at 80 % transparent: tint the air without hiding the spikes |
| Embers | "Color" 13712002093, "Color" 13852784974 | | 20-23 | 0.4-1.6 | Speed 90-500, Drag 5.5-9.5, Accel +38..+398 Y | 24 -> 0; 15 -> 0 with Squash 2 -> 0 | Brightness 10-15, ZOffset 12-37 | Residue that floats up for 1-1.5 s after the burst. ZOffset 37 keeps them in front of the smoke |
| Wind | Wind28 x2, Crescent15 | 78592280941627, 17388366135 | 2-3 | 0.35-2.3 | Speed 0-221, Drag 6 | 10 -> 102; 0 -> 66 | grey #424242-#a7a7a7, LightEmission 1 | Slow grey swirls lasting 2.3 s: what is left when the flash fades |
| Smoke | Smoke x3, goatsmoke | 8527116276, 87647898976812, 12921155184 | about 8 | 1.5-18.7 | Speed 33-78, Drag 2.1-3.6, gravity -4 to -6.4 | 0 -> 19-57 | #5b5b5b, Brightness 2, LightEmission 0.3, peak opacity 30-40 % | Ring of smoke thrown 15-35 studs outward that then sinks slowly. It is what the nearby player sees first when the white-out fades at about 4-6 s |

## Beams / trails

31 beams, all recoloured, all `Segments` 8-25, on one flat part with `Bottom` at ground and `Top` 142-150 studs up. Widths are scripted 0 -> authored in 0.4/s and back to 0 in 0.35/s.

| Group | Count | Geometry | Texture / scroll | Width | Transparency along length | Other | Why |
|---|---|---|---|---|---|---|---|
| Ring of ribbons, layer 1 | 12 | each from a point 7.0 studs from the axis straight up 148 studs; the 12 parents are yawed about every 30 deg (27.5, 60.1, 93.9 ...). Not camera-facing; end attachment rolled 90 deg | 132411764553415, TextureLength 2.5, speed 3 | 14 | 1 -> 0.26 at 10 % -> 0 at 72 % -> 1 at 91 % | LightEmission 1, 25 segments | Twelve 14-stud ribbons on a 7-stud radius overlap into a tube. Not facing the camera on purpose: a real cylinder has parallax when you walk around it. The start/end attachment orientation difference (90 deg roll) twists each ribbon a quarter turn over its height |
| Ring of ribbons, layer 2 | 12 | same attachments | 113976364584353, TextureLength 5, speed 10 | 12.6 | 1 -> 0.58 at 5 % -> 1 | Brightness 0 (non-emissive dark), ZOffset 7 | A dark, 3x faster streak layer on top of the bright one, fading out by the top: gives the tube internal motion and value contrast. Two scroll speeds (3 and 10) avoid a visible repeating pattern |
| Core beam | 1 | Bottom -> Top, FaceCamera | 79882396353549, TextureLength 0.1, speed 4 | 14 -> 8.4 | opaque only around 59 % | Brightness 0, ZOffset 15 | Thin dark core that tapers 40 % |
| Billboard details | 5 | Bottom -> Top, FaceCamera, TextureMode Static with TextureLength 160-800 (one stretch of the image over the full height) | 117494970359197, 72332347563111, 96882034728592, 103688735962522 (+ "ee" 90365415434959 wrapped) | 39 -> 88, 40 -> 80, 56, 64 -> 96, 110 -> 156 | 0 between roughly 12 % and 50-80 % of height, 1 at both ends | Brightness 0-25, LightEmission 0-0.6, ZOffset -1 to 7 | These are single large paintings of flame/energy shapes stretched over 150 studs and always facing the camera: the silhouette of the pillar. Widths grow toward the top (x1.4 to x2.2) so the pillar flares like a torch. Both ends are transparent so there is no hard cut at the ground or the sky |

Layering principle: a real 3D tube (24 fixed ribbons, radius 7) for near-field parallax, plus 5 camera-facing billboards 40-156 studs wide for the far-field silhouette.

## Sound

| Sound | Id | When | Settings | Why |
|---|---|---|---|---|
| HollowEvolve1 | 9116390056 | 0 -> 3.5/s, looped, parented to the root part | pitch 3, volume 3, RollOffMinDistance 50 | A loop pitched up 3x becomes a high tense whine; stopped by handle exactly at the detonation |
| HollowEvolve3 | 6290067239 | 2.75/s, at position | volume 1 | The warning cue that lines up with the 0.3 s jolt |
| HollowEvolve2 | 243702774 | 3.5/s, at position | volume 1, roll-off 100-2000 studs | Full volume inside 100 studs and audible to 2000: a server-wide event sound |

Sounds are not retimed by Speed (only their start times move).

## Scripting technique

- **Body silhouette override** with restore data stored on the instances themselves (an attribute per part holding the old material name), so the restore pass needs no table and survives the closure being lost.
- **Ground anchoring** by one downward ray (150 studs) excluding characters and debris; model is placed upright in world space, +0.25 studs to avoid z-fighting.
- **Tag-driven recolour:** only instances tagged `Color` are tinted to the player's colour; untagged greys, whites and blacks keep their authored values, which is what preserves the value structure when the hue changes.
- **Beam reveal** by zeroing widths then tweening to the authored values, so authors set final widths in Studio and the script never hard-codes them.
- **One flag for size class:** `Model:ScaleTo(scale x 3)` scales emitter sizes, speeds, beam widths and attachment offsets together.
- **Sound handle kept** to stop a loop at a later beat.
- **Camera-distance gate on the flash** (75 studs from the camera, not from the local character).
- No `CanPlayEffect` cull: every client builds all 284 instances regardless of distance.

Fresh sketch of the silhouette override and restore:

```lua
local SAVED = "SavedMaterial"

local function setGlowSilhouette(character: Model): { BasePart }
	local parts = {}
	for _, inst in character:GetDescendants() do
		if inst:IsA("BasePart") then
			inst:SetAttribute(SAVED, inst.Material.Name)
			inst.Material = Enum.Material.Neon
			table.insert(parts, inst)
		end
	end
	return parts
end

local function restoreSilhouette(character: Model)
	for _, inst in character:GetDescendants() do
		local saved = inst:GetAttribute(SAVED)
		if saved and inst:IsA("BasePart") then
			inst.Material = Enum.Material[saved]
			inst:SetAttribute(SAVED, nil)
		end
	end
end

-- pulse between two colours until told to stop
local function pulse(parts: { BasePart }, a: Color3, b: Color3, step: number, isRunning: () -> boolean)
	local info = TweenInfo.new(step, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	task.spawn(function()
		local target = a
		while isRunning() do
			for _, part in parts do
				TweenService:Create(part, info, { Color = target }):Play()
			end
			task.wait(step)
			target = if target == a then b else a
		end
	end)
end
```

Fresh sketch of the authored-width beam reveal:

```lua
local function revealBeams(root: Instance, seconds: number)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for _, beam in root:GetDescendants() do
		if beam:IsA("Beam") then
			local w0, w1 = beam.Width0, beam.Width1
			beam.Width0, beam.Width1 = 0, 0
			TweenService:Create(beam, info, { Width0 = w0, Width1 = w1 }):Play()
		end
	end
end
```

## Why it works / what to steal

1. Three-step escalation with one warning beat: rumble (magnitude 0.75, 2.5 s, range 60) -> jolt (1.25, 0.3 s, range 75) 0.75 s before -> blast (3.75, 3.5 s, range 150). Widen the shake range with each step.
2. Detonate at the midpoint of the total length and spend the second half on aftermath (smoke, embers, slow ring tails, flash fade 2.5 s).
3. Close-range white-out: fade in 0.25 s, out 2.5 s, gated at 75 studs from the camera. Use it to cover a character swap and extreme overdraw.
4. Build a pillar as 12 x 2 fixed ribbons on a 7-stud radius (bright layer scroll 3, dark layer scroll 10) plus 5 FaceCamera billboards with Static texture mode, 40-156 studs wide, widening 1.4-2.2x toward the top, transparent at both ends.
5. Reveal and retire beams by tweening widths (0.4 s in, 0.35 s out), never by toggling Enabled.
6. For upward flow use huge upward acceleration (+935 to +1707) with drag 9-15 and wide spread (70-90 deg): particles leave in a cone and bend vertical.
7. Emit the same streak twice: once near-black (Brightness 0.05), once additive.
8. Lightning flicker from a size curve with 2-3 spikes to zero inside a 0.2-0.3 s life.
9. Burst composition for a 100-stud explosion: 2 white impact-frame emitters (0.03-0.09 s), about 80 particles of radial spikes at speed 400-1400 with drag 14-20, 15-20 flat rings with staggered lifetimes 0.05-1.2 s, 4 black accents, embers 1.5 s, smoke 3-18 s.
10. Recolour only tagged instances; leave greys, whites and blacks authored.
11. Silhouette pulse: Neon + colour tween A <-> white at 0.5 s per half.
12. One `ScaleTo` for size variants.

## Flaws / anti-patterns

- MeshPart textures are cleared and never restored, and part colours are left at whatever the pulse last set. The restore pass looks for a saved colour-map attribute that this module never writes. This only works because the server replaces the character's appearance during the white-out (inferred); reused elsewhere it would leave a blank white character.
- The body pulse is not speed-scaled and not synchronised to the detonation.
- If the ground ray misses (more than 150 studs up, or over void) the whole model is skipped but the flash and sounds still play.
- The model always stands upright in world space and ignores slope normal.
- End-of-life beam fade overwrites each beam's authored transparency gradient with a flat value that goes 0.25 -> 0 -> 0.75 and never reaches 1; the hard ends of the billboards become visible for about 0.35 s while the width shrinks. Tweening width alone would have been cleaner.
- 143 emitters / 615 particles of 30-166 studs in one frame with no distance cull and no quality tier. The white flash hides the cost only inside 75 studs.
- Cleanup at a fixed 12 s cuts 18.7 s smoke; at Speed below 0.6 the wind-down would start after the model is destroyed.
- One loop sound at volume 3 pitched x3 for 3.5 s is harsh at close range (inferred).

## Gaps

- CollectionService tags are not in the instance extract, so which emitters/beams carry the `Color` tag is unknown. 88 burst emitters and all beams are authored red, which suggests those are the tagged ones (inferred); several emitters are literally named "Color".
- The `Width0_Curve`, `Width0_Start/End` and `TimeScale_*` attributes on beams/emitters belong to an authoring plugin runtime that this module does not call; their curve payloads are binary and unreadable.
