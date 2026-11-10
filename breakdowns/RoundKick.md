# RoundKick

## 1. What the player sees
The character plants, a small grey dust ring and shockwave pop at the feet, a blurred spin ribbon wraps the torso for
about half a second, then a 15-27 stud horizontal slash disc with warm amber rim, wind swirls and a wide smoke skirt
bursts at waist height when the leg connects. Category: **melee slash / spinning kick (self-centred AoE)**.

Fire params: `Character`, `Speed` (animation speed multiplier; every wait is divided by it).

## 2. Timeline (t in seconds at Speed = 1; divide waits by Speed)

| t | what fires | values |
|---|---|---|
| 0 | `start` model cloned to the debris folder, pivoted to root CFrame, all emitters burst, 4 mesh layers auto-fire | cleanup 5 s |
| 0 | Sound `Woosh` on root | id 8120249833, vol 1 |
| 0.017 | Gate: status child `MoveActive` must exist, else stop (cancelled move plays only the plant) | |
| 0.017 | `Spin` attachment parented to Torso, 3 emitters burst 6/7/9 and stream for 0.15 s | cleanup 3 s |
| 0.483 | `kick` model cloned, pivoted to root CFrame; bursts + 5 mesh layers | cleanup 5 s |
| 0.483 | Sounds `Woosh2` (id 541909763, speed 0.9, vol 0.7) + `KickBoom` (id 140044274209142) | |
| 0.483 | Screen shake | Duration 0.25, Intensity 30, Range 30 |
| 0.533 | Delayed layer (EmitDelay 0.05): wind discs, shock rings, all smoke | 60 particles total |
| 0.58-0.6 | 0.1 s meshes done; slash flipbooks (0.07-0.37 s life) mostly gone | |
| 1.02-1.11 | Rotating decal discs finish (0.538 / 0.628 s) | |
| ~1.7 | Bulk of smoke faded (long tail to 5 s is near-invisible) | |

Readable length: about 1.1 s. Hard cleanup at 5.5 s.

Why the 0.466 s gap: it is the animation's wind-up; the effect has no remote for the hit, it trusts the animation
timing and scales with `Speed` so buffs/slows stay in sync.

## 3. Camera, screen, lighting
- One shake only, on the kick frame: Intensity 30 (the shake helper multiplies by 0.05 -> magnitude 1.5, roughness 9,
  fade-in 0.02 s), 0.25 s, only for a local player within 30 studs. Small because this is a basic move, not a finisher.
- No flash, no light, no FOV. Brightness comes from neon mesh + additive particles only.

## 4. Mesh VFX
All layers are `Model{Start, End}` pairs in a `MeshEffects_AutoFire` folder and are tweened by the shared mesh helper
(clone Start, tween to End size/CFrame, fade to transparent, Cubic Out part / Sine Out mesh unless stated). Offsets
below are relative to the root part (3 studs above ground).

### `start` (plant, t = 0)
| layer | mesh / texture | start -> end | dur | why |
|---|---|---|---|---|
| meshModel | MeshPart 121387125059545, Neon white, double-sided, alpha 0 -> 1 | size (2.83, 1.28, 2.34) -> (13.58, 1.80, 13.09); y -2.38 -> -1.85 | 0.1 | ground ring that grows 4.8x wide but only 1.4x tall: reads as a flat pressure wave; rising 0.5 studs keeps it clear of the floor |
| wind | SpecialMesh 8501563708 + decal tex 13580353396 (swirl, white HDR x10) on Top face, rot (0,0,90) so the disc lies flat | size (6.6, 6.0, 6.1) -> (3.1, 6.0, 6.1), y +0.83 -> -0.92 | 0.1 | swirl disc that drops 1.75 studs while thinning: air pulled down to the planted foot |
| DecalMesh | same mesh, decal tex 12318427672 (smoky shockwave, HDR x10), rot (0,-90,90) | size (2.69, 1.72, 1.72) -> (3.09, 8.64, 8.65), y -1.64 -> -2.03 | 0.1 | 5x radial growth at shin height: the expanding ring |
| Mesh2 | SpecialMesh 7423457269 + decal 12318427672 | (7.45, 8.92, 8.69) -> (14.9, 18.8, 14.9), y -1.79 -> -5.6 | 0.1 (default) | tall smoky column sinking into the floor; flagged `Enabled=false` by the authoring tool but the helper still fires it (see Gaps) |

### `kick` (t = 0.483)
| layer | mesh / texture | start -> end | dur | why |
|---|---|---|---|---|
| spin disc A | 8501563708, decal tex 125292877384397 (slash arc), grey #888888 | fixed size (0.79, 9.28, 9.29); yaw 78.9 deg -> -162.9 deg (118 deg by shortest path), tilted about 5 deg | 0.538 Cubic Out | size never changes, only rotation: the arc texture sweeps round the body like the leg did. Cubic Out = fast first 0.15 s then drifts |
| spin disc B | same, white decal | size (1, 11.71, 11.72); yaw 119.2 -> -122.5 (118 deg) | 0.538 | 26 percent larger and 40 deg ahead of A: two arcs at different radii stop it looking like one flat sticker |
| inner shell | SpecialMesh 14251493221 with NEGATIVE scale (-0.104, -0.145, -0.105) = inside-out; decals 14251744066 (main) + 14251973169 (accent) | yaw 32.8 -> 131 (98 deg) | 0.628 | inverted mesh shows its inner faces so the swirl is visible from outside at any angle; longer duration lets it trail the two discs |
| meshModel | 121387125059545 Neon white | (5.51, 2.50, 4.57) -> (26.5, 3.51, 25.5); y -1.19 -> -0.14 | 0.1 | same ring as the plant at 1.95x scale: the hit is twice the size of the anticipation |
| wind | 8501563708 + swirl decal 13580353396 | (5.26, 13.07, 13.24) -> (3.09, same), y +1.65 -> -0.63 | 0.1 | 2.17x the plant's swirl, same downward squash |

All kick discs sit at root height (y +0.0): the kick is horizontal at waist level, so the VFX plane is too.

## 5. Particle stack
Every emitter is `Enabled=false` and burst via `EmitCount`. Everything is greyscale (#969696, #b9b9b9, #4f4f4f) except
three amber layers; additive (`LightEmission` 1) so grey reads as soft white without clipping.

### Plant (`start.floor`, feet, y -2.4)
| role | emitters | tex | count | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|---|
| ground rings | Full Shockwave, Impact617 x3, Impact435, Cartoony Shards | 10529371971, 13280251453, 13276318464, 131725470525741 (4x4 flipbook) | 1-2 each | 0.2-0.92 | 2.4-7.2 / drag 4-9 | 0.48 -> 6-9.6, ease-out curve | `VelocityPerpendicular`, LockedToPart, alpha 1 -> 0 at 12 percent -> 0.64 at 23 percent -> 1: a 0.03 s flash then a long faint ghost |
| vertical streak | BeamLine wave, Beam97 (attachment +2.68 up) | 8120278361, 77189927291566 | 1 each | 0.1 | 1 and 7 | 0.4 -> 6, Squash 0.4 | `FacingCameraWorldUp`, ZOffset 4: an upward line that marks the body axis for 0.1 s |
| dust | 4 emitters at +0.55, tagged `@Dust` | 132035136984347, 79939392172048 | 1 each | 0.36-1.54 | speed 0-58, drag 3-7, gravity -3 to -12, spread 185, Inward | 0.7 -> 2.3-6.5 | high speed + high drag = pops out then hangs |
| pebbles | rock x2, tagged `@Dust` | 104366780293196 (2x2 flipbook) | 9 each | 0.25-1.48 | 1.7-19 / drag 0.3, gravity -36.6 | 0 -> 0.19 -> 0 | `VelocityParallel`; tiny on purpose: texture detail, not a focal point |

### Spin (`Spin` attachment on Torso, t = 0.017)
Three `VelocityPerpendicular`, `LockedToPart`, EmissionDirection Bottom emitters, speed 0.001-0.005 (they do not move;
they sit on the torso and spin): tex 140272067921072 (6 burst, rate 22.6, RotSpeed 755-4529 deg/s, size 0.3 -> 5.9,
dark #1b1b1b, ZOffset 3.17, TimeScale 0.55) and tex 84820110259015 twice (7 and 9 burst, rate 10 and 55, size 1 -> 3.8).
EmitDuration 0.15 adds a 0.15 s stream on top of the burst. Why: discs that rotate at up to 12 turns per second on a
body that is itself turning sell rotational speed without a trail.

### Kick (`kick.fx`, t = 0.483)
| role | emitters | tex | count | life | size | brightness / LE | why |
|---|---|---|---|---|---|---|---|
| slash discs | Flat3d, crescents, Wind1, Drawn Slash 2, Slash14, Slash31, White Slash, `1` | 103161208163139, 12900945158, 18542137316, 89721091901462, 17069522501, 91842381194398, 13712001094, 12697203738 (4x4 one-shot flipbooks) | 1 each | 0.07-0.37 | 0 -> 15.4 (jump to 60 percent of final in first 10 percent) | 0.01-4 / 1 | eight different arc textures, one particle each, each with a fixed start Rotation (15, 75, 120, 135, -180...) so arcs fan round the circle instead of stacking |
| amber rim | `Top` x3 | 17202494311, 16734954586 | 1 each | 0.07 / 0.13 / 0.26 | 5.8-7 -> 14-17 | Brightness 2.5-5, **LightEmission -3**, #ffaa00 | negative LightEmission makes a dark-outlined saturated rim: the only colour in the move, so it marks the hit frame |
| dark core | `6` | 8811061868 | 4 | 0.1-0.35 | 0 -> 14.7 | black, RotSpeed 500-2000 | value contrast behind the white arcs |
| soft arcs | 2 unnamed | 18527700887, 136186507178613 | 2 each | 0.19-0.36 | 0 -> 17.7 | alpha 0 -> 1 linear, second starts at 0.7 | filler glow |
| wind centre | Cold, Copy, Crescnet x2, `4`, Slash13, 2 unnamed | 138203222654814, 98668612368247, 83415822432501, 12018086505, 17069521113, 130587676771801, 122006638565464 | 1-5 | 0.12-1.34 | 0 -> 10-22 | 0-4 | larger, longer, fainter (alpha hits 0.9 by 32 percent of life) |
| `w` swirls | 3 | 77084003646182, 75087846062290, 108294410021582 | 1, 4, 4 | 0.15-0.47 | 0 -> 10-17.7 (+-6.6) | RotSpeed 275-547 | |
| delayed wind (+0.05) | wind x4, shock, shockwave, smoke (flat) | 104939638360239, 15269685466, 85563186076856, 77084003646182, 96984696399691 | 1-2 | 0.1-1.18 | up to 27 | shockwave Brightness 6, alpha 0 -> 0.96 by 24 percent | the 27 stud ring 0.05 s after the arcs is the "air catches up" beat |
| delayed smoke (+0.05) | smoke x2, smokeBack x3 (Disc shape, ShapePartial 15) | 87970624465524, 110895518751204, 129240015273477 | 5, 10, 8, 10, 14 | 0.26-5.5 | 0 -> 6-13 | speed up to 83, drag 3, alpha starts 0.1-0.5 then >0.8 by 40 percent | 47 smoke sprites flung outward along the ground disc, braking hard; mostly transparent so it reads as haze, not a cloud |

## 6. Sound
Two whooshes and one boom. `Woosh` at t = 0 (anticipation), `Woosh2` pitched to 0.9 and `KickBoom` stacked on the hit
frame: mid whoosh + low boom gives the hit a body the single whoosh lacks. All parented to the root so they follow.

## 7. Scripting technique
- Three prefab stages (`start`, `Spin`, `kick`). World-space stages are Models with a tiny invisible `Root` PrimaryPart
  placed where the character root should be, so `PivotTo(root.CFrame)` drops authored offsets (floor at -2.4, discs at
  waist) in the right place with no per-layer maths.
- The plant and kick are parented to the debris folder (they stay where the move started); the spin is parented to the
  Torso (it must follow the body).
- A status gate after the first wait cancels later stages if the move was interrupted.

```lua
--!strict
type Stage = { prefab: Instance, at: number, follow: BasePart? }

local function playStages(root: BasePart, speed: number, stages: { Stage }, stillActive: () -> boolean)
	local elapsed = 0
	for _, stage in stages do
		task.wait((stage.at - elapsed) / speed)
		elapsed = stage.at
		if not stillActive() then
			return
		end
		local fx = stage.prefab:Clone()
		if stage.follow then
			fx.Parent = stage.follow
		else
			(fx :: Model):PivotTo(root.CFrame)
			fx.Parent = workspace.Debris
		end
		emitAll(fx) -- bursts emitters by attribute and fires Start/End mesh pairs
		task.delay(5, fx.Destroy, fx)
	end
end
```

## 8. Why it works / what to steal
- Anticipation is a third of the hit: plant ring 13.6 studs vs kick ring 26.5, plant swirl 6 vs 13.
- One particle per arc texture with hand-set rotations gives a designed silhouette every time; randomness is confined
  to smoke and pebbles.
- Colour budget: greyscale everywhere, amber only in three 0.07-0.26 s rim sprites.
- Two clocks: 0.1 s for anything that expands, 0.54-0.63 s for anything that rotates.

Flaws: no hit confirmation (the kick stage plays even if it whiffs, as long as the move is active); smoke lifetimes up
to 5.5 s exceed the 5 s cleanup; duplicate unused services at file top; `Mesh2` is marked disabled yet plays.

## Rules
1. Scale every wait by the animation speed parameter.
2. Build the anticipation with the same mesh as the hit at about half scale.
3. Expanding meshes: 0.1 s, Cubic Out, grow 4-5x in width, under 1.5x in height.
4. Rotating decal discs: keep size constant, rotate about 120 deg over 0.5-0.65 s, Cubic Out, two radii offset by 40 deg.
5. Slash arcs: EmitCount 1 per texture, fixed Rotation per emitter, lifetime 0.07-0.37 s, size reaching 60 percent in the first tenth.
6. Delay smoke and the big ring by 0.05 s after the arcs.
7. Use a `Root` PrimaryPart so one `PivotTo` positions the whole stage.
8. Gate later stages on the move still being active.

## Anti-patterns seen
- Particle lifetimes longer than the container's cleanup time.
- Authoring flags (`Enabled=false`) that the runtime ignores.
- Kick stage fired on a timer with no hit check.

## Gaps
- The mesh models carry many authoring-tool attributes (`EffectDuration`, `Part_RotSpeed_Start/End`, `MaxInitRot`,
  curve blobs) that the shared helper as documented does not read; whether another code path consumes them is not shown.
- Audio content of the three sounds is unknown (ids only).
