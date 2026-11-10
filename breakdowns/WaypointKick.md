# WaypointKick

**What the player sees.** A ground puff and a flattening swirl mark the push-off, a dark spinning smear wraps the torso as the fighter turns, and then a horizontal spin kick cuts a wide grey disc of slashes, crescents and wind around the waist, finished by a ring of smoke that rolls outward for several seconds. Category: **melee spin kick (slash / AoE sweep around the body)**. 46 script lines, about 140 instances, about 85 emitters, 7 mesh-emit models, no lights, no beams.

Args: `Fire(dispatcher, { Character, Speed })`. `Speed` is the animation playback speed; both waits are divided by it, so the effect stays on the animation at any speed. Every stage is placed from the HumanoidRootPart (HRP).

## Timeline (Speed = 1)

| t (s) | What fires | Values |
|---|---|---|
| 0 | `start` model pivoted to HRP, burst + 4 mesh emits | about 32 particles, cleanup 5 s |
| 0 | Sound `Woosh` on HRP | 8120249833, Volume 1 |
| 0 -> 0.1 | start meshes | all four use the default 0.1 s duration |
| 0.200 | `Spin` attachment parented to the Torso, burst | 22 particles, then Enabled for 0.15 s at rates 22.6 / 10 / 55 (about 13 more); cleanup 3 s |
| 0.417 | `kick` model pivoted to HRP, burst + 4 mesh emits | about 125 particles, cleanup 5 s |
| 0.417 | Sounds `Woosh2` + `KickBoom` on HRP | 541909763 at pitch 0.9, Volume 0.7; 140044274209142, Volume 1 |
| 0.417 | Screen shake at HRP | Duration 0.25 s, Intensity 30, Range 30 studs |
| 0.467 | delayed residue under the kick (`wind` sub-attachment) | EmitDelay 0.05 on 13 emitters |
| 0.417 -> 1.05 | kick meshes | 0.1 s (ring, swirl), 0.54 s (two arc discs), 0.63 s (crescent mesh) |
| ~1.5 | slashes and wind gone | slash sprites live 0.07-0.37 s |
| ~5.4 | `kick` model destroyed | slow smoke (life up to 5.55 s) is cut off about 0.6 s early, already 0.86+ transparent |

Waits are written as 0.2 and 0.217 divided by Speed; the float noise in the source (0.20000000000000007) shows they were computed as differences of animation marker times (inferred). Total: 0.42 s wind-up, about 1.1 s of strong read, smoke residue to about 5.4 s.

## Camera, screen and lighting

- **One shake, on the kick frame only:** 0.25 s, intensity 30, range 30. Half the intensity of the basic sweep kick (60) for the same duration and range. The spin kick spreads its energy over a wide disc of sprites, so it needs less camera to sell it (inferred). The push-off and spin get no shake: only contact is felt.
- **No light, no highlight, no colour correction.** The whole effect is greyscale. With no hue, a PointLight would only brighten the floor; the module instead relies on additive white wisps (inferred).

## Mesh VFX

Offsets are relative to the model's `Root` part, which is pivoted onto the HRP: x right, y up, negative z forward. The `kick` model's Root was authored rolled 90 degrees, so its world coordinates in the dump are sideways; the numbers here are already converted into the HRP frame. Both models are pivoted once and stay where the move started.

### `start` (push-off, t=0, all 0.1 s)

| Layer | Mesh / texture | Start -> End | Easing | Transparency | Why |
|---|---|---|---|---|---|
| `meshModel` ground ring | MeshPart 121387125059545, Neon white, DoubleSided | 2.83 x 1.28 x 2.34 -> 13.58 x 1.8 x 13.09; 2.38 -> 1.85 below HRP (floor level) | Cubic Out | 0 -> 1 | A floor ring that grows 4.8x in 0.1 s: the foot pushing off. Neon at 0 transparency for a one-frame pop, DoubleSided so it reads from above and below. |
| `wind` swirl disc | SpecialMesh 8501563708, Decal 13580353396 (white, HDR x10) | horizontal disc about 6 studs wide; thickness part 6.6 -> 3.1, scale X 0.29 -> 0.14; centre 0.8 above -> 0.9 below HRP | part Cubic Out, mesh Sine Out | decal 0 -> 1 | A swirl that drops 1.7 studs and flattens: air pressed down by the plant. |
| `DecalMesh` floor disc | SpecialMesh 8501563708, Decal 12318427672 (smoky shockwave, HDR x10) | 2.7 x 1.7 x 1.7 -> 3.1 x 8.6 x 8.7 (scale 0.06 -> 0.22, 3.7x); 1.6 -> 2.0 below HRP | Cubic Out | 0 -> 1 | Smoky dust disc that spreads just above the floor. |
| `Mesh2` dust tube | SpecialMesh 7423457269 (twisted tube), Decal 12318427672 | scale (0.86, 2.63, 0.95) -> (1.73, 5.54, 1.62); centre 1.8 -> 5.6 below HRP; yaw 0 -> 180 | Cubic Out / Sine Out | 0 -> 1 | A dust column that doubles in size and half-turns while sinking, so mostly its top lip flares at the feet (inferred). Carries `@Enabled=false` which the runtime ignores: it always plays. |

### `kick` (contact, t=0.417)

| Layer | Mesh / texture | Start -> End | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|
| Arc disc A | SpecialMesh 8501563708, Decal 125292877384397 tinted `#888888` | 9.3-stud horizontal disc at HRP height, 0.7 left; same size and place, spins 118 degrees about its own vertical axis | 0.54 s Cubic Out | decal 0 -> 1 | The disc is the kick plane. Rotating in place rather than scaling makes the ring itself sweep like the leg, and Cubic Out puts most of the 118 degrees in the first 0.15 s. Grey tint keeps it under the white slashes. |
| Arc disc B | same mesh and texture, white | 11.7-stud disc, same centre, spins 118 degrees | 0.54 s Cubic Out | 0 -> 1 | A second, 26% larger copy at a different start angle so the two decals never align: a doubled sweep with depth. |
| Crescent mesh | SpecialMesh 14251493221 at scale (-0.1, -0.14, -0.1), decals `Main` 14251744066 and `Accent` 14251973169 (ZIndex 5) | same place, rotates 98 degrees | 0.63 s Cubic Out | Main 0 -> 1; Accent stays hidden | Negative scale mirrors the mesh so its inside faces render toward the viewer (inferred). The runtime tweens only the first Decal it finds, so `Accent` is never shown. |
| Waist ring | MeshPart 121387125059545, Neon white | 5.51 x 2.5 x 4.57 -> 26.48 x 3.51 x 25.53; 1.2 -> 0.1 below HRP, 0.9 left | 0.1 s Cubic Out | 0 -> 1 | The same ring as the push-off at 1.9x the end size, now horizontal at the waist: the 360-degree reach of the kick drawn in one frame. |
| Swirl disc | SpecialMesh 8501563708, Decal 13580353396 (HDR x10) | 13-stud horizontal disc; thickness 5.3 -> 3.1; 1.65 above -> 0.63 below HRP | 0.1 s | 0 -> 1 | Same swirl as the push-off at twice the width, again pressing downward. |

Sizes are matched on purpose (inferred): the arc discs (9.3, 11.7 studs) sit inside the slash sprites (12-17.7 studs), and the waist ring ends at 26.5 studs, just outside the largest wind sprites (22.6). Meshes define the edges, sprites fill them.

Ignored authoring data: `MaxInitRot (720, 0, 0)`, `Part_RotSpeed_Start/End`, curves and `EffectDuration` from the mesh-emit plugin. The runtime only interpolates Start to End, so the random initial spin those attributes describe never happens.

## Particle stack

### Push-off (`start.floor`, ground level)

| Role | Emitters | Texture | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|---|
| Ground shock rings | Full Shockwave, Impact617 x3, Impact435, Cartoony Shards (4x4) | 10529371971, 13280251453, 13276318464, 131725470525741 | 2, 1-2 each (10) | 0.2-0.92 | 0.5 -> 6-9.6 | `#969696`, VelocityPerpendicular, Rotation fixed 36 so stacked rings line up, transparency 1 -> 0 at 12% -> 0.64 at 23% |
| Vertical wave lines | BeamLine wave, Beam97 | 8120278361, 77189927291566 | 1 + 1 | 0.1 | 0.4 -> 6, Squash 0.4 | 2.7 studs up, FacingCameraWorldUp, ZOffset 4 |
| Dust | ParticleEmitter x4 | 132035136984347, 79939392172048 | 1 each | 0.36-1.54 | 0.7-2 -> 2.3-6.5 | `#b9b9b9`, speed 0-58, accel -3..-12, ShapeInOut Inward |
| Pebbles | rock x2 | 104366780293196 (2x2) | 9 + 9 | 0.25-1.48 | 0 -> 0.19 -> 0 | accel -36.6, speed 1.7-19, one set locked to part |

### Torso spin (`Spin`, on the Torso, t=0.2)

| Emitter | Texture | Burst + stream | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `6` | 140272067921072 | 6 + 22.6/s for 0.15 s | 0.07-0.4 at TimeScale 0.55 | 0.3 -> 5.9 | `#1b1b1b`, RotSpeed 755-4529, Rotation 85-95 |
| `16` | 84820110259015 | 7 + 10/s | 0.2-0.4 | 1.3 -> 3.9 | `#3d3d3d`, RotSpeed -1359..226 |
| `11` | 84820110259015 | 9 + 55/s | 0.13-0.46 | 1 -> 3.7 | `#989898`, RotSpeed 1359-2264, ZOffset -1 |

Locked to the torso so the smear turns with the body. Rotation speeds of 750-4500 degrees per second make the sprites blur into a spin even at 0.07 s life. The 0.15 s stream (EmitDuration) covers the half-turn before contact.

### Kick slash disc (`kick.fx`, nested attachments rotated into the kick plane)

| Role | Emitters | Texture | Count | Lifetime | Size | Colour, light | Why |
|---|---|---|---|---|---|---|---|
| Slash arcs | Slash14, Slash31, White Slash, Drawn Slash 2, Slash13 (4x4) | 17069522501, 91842381194398, 13712001094, 89721091901462, 17069521113 | 1 each | 0.1-0.37 | 0 -> 13-15.5 | `#828282`-`#f2f2f2`, Brightness 0.01-0.5 | Five arc sprites at fixed rotations (-180, 120, 75, 15, +-45) so together they cover the circle |
| Heavy arcs | `1`, Top x3 (4x4) | 12697203738, 17202494311, 16734954586 | 1 each | 0.07-0.26 | 5.8-8.6 -> 14-17 | `#626262`-`#6f6f6f`, Brightness 4-5, TimeScale 0.9 | Start large (5.8-8.6) so the arc exists on frame 1 |
| Spinning cards | Flat3d, crescents (4x4) | 103161208163139, 12900945158 | 1 + 1 | 0.07-0.15 | 0 -> 12.9-15.5 | `#2f2f2f`, `#3c3c3c` | Flat3d spins at -4649 deg/s and flies at 22 studs/s with drag 20.7 |
| Swirl smears | ParticleEmitter x2, `6` | 18527700887, 136186507178613, 8811061868 | 2 + 2 + 4 | 0.1-0.37 | 0 -> 14.7-17.7 | `#4f4f4f`, black | RotSpeed -575..-1149 and 500-2000 |
| Wind blooms | Wind1, `w` x3, Cold, Copy, ParticleEmitter x2, `4`, Crescnet x2 | 18542137316, 77084003646182, 75087846062290, 108294410021582, 138203222654814, 98668612368247, 130587676771801, 122006638565464, 12018086505, 83415822432501 | 1-5 each, about 26 | 0.1-1.34 | 0 -> 10-21.8 | white to `#9f9f9f`, Brightness 0-4 | The disc fill. `4` emits 5 at 0.74 transparency for a soft outer haze up to 21.8 studs |
| Residue shock | shockwave, shock, wind x3 (EmitDelay 0.05) | 96984696399691, 77084003646182, 15269685466, 85563186076856 | 1-2 each | 0.1-0.92 | 0 -> 12-27 | `shockwave` Brightness 6 | Arrives 3 frames after the slashes as a second beat |
| Rolling smoke | smoke x3, smokeBack x3 (EmitDelay 0.05) | 87970624465524, 110895518751204, 129240015273477, 96984696399691 | 5, 10, 2, 8, 10, 14 (49) | 0.27-5.55 | 0 -> 6-25 | white / `#7c7c7c` / `#a7a7a7`, LightEmission 0-0.2 | Disc shape with ShapePartial 15 and speed 10-83, drag 3: a thin ring of smoke shoots out and stops. Lifetimes up to 5.5 s leave a long ground ring |

Colour logic: every particle is grey between `#000000` and `#f2f2f2`, almost all at LightEmission 1. For additive sprites, a darker colour is a dimmer layer: `#2f2f2f` and `#4f4f4f` give faint ghost arcs under the `#f2f2f2` main slash without touching transparency (inferred). Pure black additive layers (`6` at `#000000`) add nothing visible and are likely leftovers from a non-additive version (inferred).

TimeScale use: 0.4 on Drawn Slash 2, 0.6 on `6`, 0.75 on Wind1, 0.9 on the Top arcs. The lead slash lasts 2.5x its authored life, so the clean white arc holds while the darker layers vanish around it (inferred).

`@Dust`, `@TimeScale_*` and `@Transparency_Curve` attributes are authoring-plugin data the runtime ignores.

## Sound

| Sound | Id | Pitch | Volume | When |
|---|---|---|---|---|
| Woosh | 8120249833 | 1 | 1 | push-off, t=0 |
| Woosh2 | 541909763 | 0.9 | 0.7 | contact |
| KickBoom | 140044274209142 | 1 | 1 | contact |

Two layers on contact: a pitched-down woosh for the swing and a boom for the hit, with the woosh 30% quieter so the boom leads.

## Scripting technique

- **Speed-scaled staging.** Each wait is a marker-time difference divided by the animation speed. Any change to attack speed keeps the effect on the animation.
- **Three anchors, three behaviours.** Push-off and kick models are pivoted to the HRP once (world-locked marks). The spin smear is parented to the Torso (moves and turns with the body).
- **Rotation-only mesh tweens.** Two arc discs keep size and position and only change orientation by 118 degrees. A Start/End pair with identical size is a cheap way to sweep a decal around an axis.

```luau
local TweenService = game:GetService("TweenService")

-- Stage a move's effects on animation marker times, scaled by playback speed.
local function runStages(stages: { { at: number, run: () -> () } }, speed: number)
	local elapsed = 0
	for _, stage in stages do
		local waitFor = (stage.at - elapsed) / speed
		if waitFor > 0 then
			task.wait(waitFor)
		end
		elapsed = stage.at
		stage.run()
	end
end

-- Sweep a decal disc around its own normal: same size, new orientation.
local function sweepDisc(disc: BasePart, degrees: number, duration: number)
	local goal = disc.CFrame * CFrame.Angles(math.rad(degrees), 0, 0) -- X is the disc normal here
	TweenService:Create(disc, TweenInfo.new(duration, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out), { CFrame = goal }):Play()
	local decal = disc:FindFirstChildOfClass("Decal")
	if decal then
		TweenService:Create(decal, TweenInfo.new(duration, Enum.EasingStyle.Cubic), { Transparency = 1 }):Play()
	end
end
```

Note: a single tween between two orientations takes the shortest path, so one tween cannot exceed 180 degrees. For a full spin, chain tweens or drive the angle with a NumberValue.

## Why it works / what to steal

1. **Three beats: plant (t=0), turn (0.2), hit (0.417),** each with its own anchor and only the hit gets shake and the boom.
2. **Divide every stage delay by animation speed.**
3. **Spin kick plane = horizontal discs at waist height:** two decal discs (9.3 and 11.7 studs) rotating 118 degrees over 0.54 s Cubic Out, plus a Neon ring 5.5 -> 26.5 studs in 0.1 s.
4. **Cover the circle with fixed-rotation slash sprites** (5-8 arcs at different Rotation values), sizes 12-17.7 studs, lifetimes 0.07-0.37 s.
5. **Dim additive layers with darker grey, not transparency.**
6. **TimeScale 0.4-0.9 on the lead slash** to hold it slightly longer than its support layers.
7. **Second beat 0.05 s after contact** (EmitDelay on the shock and smoke) so the hit has an impact and an aftershock.
8. **Smoke ring:** Disc shape with ShapePartial 15, speed 10-83, drag 3, 8-14 particles, gives a flat rolling ring that stops on its own.
9. **Shake 0.25 s / 30 / 30 for a kick whose sprites already fill the screen.**

**Flaws and anti-patterns.**
- No `pcall` or flag check between stages: if the fighter is stunned during the 0.42 s, the kick still draws (StaggerKicks gates each stage on a status flag; that is better).
- Model cleanup (5 s) is shorter than the longest smoke lifetime (5.55 s + 0.05 s delay).
- The crescent mesh's `Accent` decal is never shown because the runtime tweens only the first Decal.
- `Mesh2` is marked `@Enabled=false` but plays anyway; `MaxInitRot` and RotSpeed attributes describe motion the runtime does not perform.
- Black additive emitters cost particles and draw nothing.

## Gaps

- The meshes 8501563708, 121387125059545, 7423457269 and 14251493221 were not viewed; shapes are inferred from sizes and how they are used.
- The orientation of the nested attachments under `kick.fx` was not resolved to world axes; the claim that they lie in the kick plane comes from the disc meshes and VelocityPerpendicular emitters (inferred).
- The server-side hitbox timing that the 0.417 s contact should match is not in this extract.
