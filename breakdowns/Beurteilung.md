# Beurteilung

**What the player sees.** A 32-stud glowing blue sword fades in point-down 27.5 studs above the target and hangs there for 0.4 s. It spins two full turns in place, drills straight down 23.5 studs in a tenth of a second while spinning two more turns, and buries itself beside the target with a camera kick, a 45-62 stud blue shockwave, a black scorch decal, lightning, and dust; it stands for a second and then fades away.

**Category.** Slam / AoE (summoned weapon dropped on a target).

**Size.** Script 117 lines. 123 instances: 6 sounds, `Blade` (MeshPart-like Part with SpecialMesh, light, beams, trails, ~20 emitters), `GroundHit` (~40 emitters), plus three unused templates (`Circle`, `Effects`, `HitEffect`).

**Arguments.** `Target` (the victim model), `Character` (the caster). Distance cull: nothing plays if the camera is more than 200 studs from the target. Screen effects only within 100 studs.

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | Optional sub-effect | if the caster carries a `QuincyMedallion` model, a separate `MedallionSummon` effect is fired on it (caster-side flourish) |
| 0 | `Blade` cloned | position = target root + 27.5 studs up, random yaw 0-360; transparency 1 -> 0 over 0.5 s (Quad Out default); debris 6 s |
| 0 | `Summon` sound on the blade | pitch 0.876, volume 2 |
| 0 | Blade welded to the target root, then anchored | the blade hovers over where the target is |
| 0 | Blade emitters emitted | ~110 particles: sparkles, toon lightning, wind discs, a 60-stud flash, crescents |
| 0 | Contrast flash (camera within 100 studs) | Contrast 2, Saturation -1, Brightness 0.1, grey tint, about 0.25 s |
| 0.4 | Lock-on | target root CFrame recorded; weld destroyed; drilling emitters enabled (rates 25-200 per second) |
| 0.4 -> 0.6 | Spin in place | yaw 0 -> 720 degrees, linear, progress advanced by frame delta x 5 (0.2 s) |
| 0.6 -> 0.7 | Plunge | drops 23.5 studs while spinning another 720 degrees, progress by delta x 10 (0.1 s), linear |
| 0.7 | Impact | drilling emitters off; camera shake 0.25 s, intensity 60 (within 100 studs) |
| 0.7 | `GroundHit` at the recorded target root, 2.5 studs lower (about floor level) | ~270 particles; debris 3 s |
| 0.7 | `Explode` sound at that position | volume 0.9, roll-off min distance 50 |
| 1.2 | `Sparks` sound on the blade | |
| 1.7 | Exit | blade transparency -> 1 over 0.5 s; `Desummon` sound (volume 4); all emitters and beams disabled; point light brightness -> 0 over 0.5 s |
| 2.2 | Blade invisible | lingering ground particles (up to 2.5 s life) finish around 3.2 s |
| 6 | Blade destroyed | |

Total about 3.2 s; the readable action is 0.7 s from summon to impact.

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Contrast flash at summon | contrast 2, saturation -1, brightness +0.1, tint #a3a3a3; in 0.1 s, out from 0.05 s over 0.1 s, removed at 0.25 s; camera within 100 studs | Desaturating the screen the instant the sword appears is the "judgement" beat: the world goes grey and the blue sword is the only colour. It is on the summon, not the impact, because the summon is the dramatic reveal; the impact gets the shake |
| Impact shake | 0.25 s, intensity 60 (shaker magnitude 3.0), camera within 100 studs | Short and strong: one jolt synced to the 0.1 s plunge. Intensity 60 is at the top of the house range for single hits |
| Blade PointLight | range 25, brightness 1 (default), colour #578cff; faded to 0 over 0.5 s at exit | Lights the target and ground blue while the sword is present, so the falling blade is visibly near the target |

The two gates are different: 200 studs for the whole effect, 100 for screen effects.

## Mesh VFX

| Layer | Asset | Values | Why |
|---|---|---|---|
| `Blade` | SpecialMesh 9645431458 with texture 9645434864, scale (12.25, 5.86, 7.57) on a 3.06 x 31.95 x 4.59 part; Neon, colour #58d8ff; `VertexColor` (1, 4, 9) | fades 1 -> 0 in 0.5 s; spins 720 degrees in 0.2 s; drops 23.5 studs + 720 degrees in 0.1 s; fades 0 -> 1 in 0.5 s | `VertexColor` above 1 multiplies the texture: (1, 4, 9) pushes it hard toward cyan-blue and over-bright, so a normal texture glows without a Neon material on the mesh. 32 studs tall (about 6 characters) makes it read from 200 studs. Point-down from 27.5 studs means the tip starts about 11.5 studs above the target's head: visible, clearly overhead, not off-screen |

Position logic: centre at target root + 27.5, after the drop at target root + 4. With a 32-stud blade, the tip ends 12 studs below the root, i.e. about 9 studs into the floor, and the hilt stands 20 studs high. It looks embedded, and it stays planted for one second as a monument to the hit.

Motion logic: spin in place first (0.2 s, 3600 deg/s) so the player sees the blade wind up, then a 0.1 s drop at 235 studs/s that is too fast to follow, so the impact frame lands as a cut. Both steps are linear on purpose; ease-in on a 0.1 s move would only delay the hit (inferred).

## Particle stack

### Blade (emitted once at summon, on the 32-stud part, so particles spawn along its whole volume)

| Role | Emitters (texture) | Count | Lifetime | Size | Notes | Why |
|---|---|---|---|---|---|---|
| Summon flash | `Flash` (15292526242) | 1 | 0.075 | 60 -> 0 | #55beff, VelocityParallel | a 4-frame 60-stud flare: the "appear" |
| Electric skin | `Emit5` (13803331652, 8x8), `Sparkles` (13711999895), `ToonLightning` + `_Contrast` (13778464872, 13778471930) | 20, 25, 5+5 | 0.1-0.5 | 3 constant; 0.1 -> 1.3; 0.6-2.2 -> 4.6-6.3 | brightness 10-35, LE -2 / -5 on the first two | Small crackles over the blade surface. Two toon-lightning textures are a matched pair (fill and outline) |
| Wind discs | `Windsfr` (17006200673) | 5 | 0.15-0.35 | 0 -> 13 | #28496c, transparency 0.87+ | air pushed aside by the appearing blade |
| Motes | `Bits_small` (1084962479) | 30 | 0.4-1.4 | 0.19 -> 0 | speed 0-15, upward drift 5 | floating specks that keep the hovering blade alive |
| Crescent | `cres1` (15380148205) at 14.3 up | 5 | 0.1-1.2 | 0 -> 26.6 | brightness 0.475 | soft halo near the hilt |
| Glow puff | `DustUp` (16426854591) | 1 | 0.2 | 12, squash -0.06 -> 1.5 | #61d0ff | |

### Drilling (enabled 0.4 -> 0.7 s, attachments at the tip, 12-15 studs below the blade centre)

| Emitter | Texture | Rate | Lifetime | Size | Motion | Why |
|---|---|---|---|---|---|---|
| `Lines` x2 | 1084982817 | 90 + 90 | 0.15-0.2 | 1.06 / 0.5 -> 0, squash 1.5 -> 2.8 | speed 10-100 in a 90 degree cone, acceleration +2000 / +500 up | Downward-launched streaks that are yanked back up by enormous acceleration: they read as air rushing past a falling blade |
| `Circle` x3 at three heights (6.6, 2.8, -0.6) | 17733311139 | 25 each | 0.3 | 0 -> 3.4 / 7.4 / 8.7 | speed -15 (backwards), brightness 0 | Rings of increasing size down the tip, like a drill's thread |
| `cres1` | 15380148205 | 200 | 0.1-0.25 | 8.4 -> 0 | speed 60, emitted downward | dense crescent stream off the tip |

About 190 particles in 0.3 s.

### Ground hit (`GroundHit`, 0.5 stud above the floor; all one burst)

| Role | Emitters (texture) | Count | Lifetime | Size | Notes | Why |
|---|---|---|---|---|---|---|
| Impact frame | `InitialShockwave` (18226068368), `Flash` (15292526242) | 1 / 1 | 0.08 / 0.075 | 14 -> 62.7 / 60 -> 0 | #396eff / #55beff | Two 4-5 frame flares, 60 studs: the brightest moment of the effect |
| Rings | `Shockwave` (15314587909) x6, `Shockwave` (18226121144), `Lightning3` x2 (11372187376) | 6, 1, 5+5 | 0.05-0.5 | 0 -> 55.5; 0 -> 45; 16 | flat on the floor; transparency 0.84-0.94 | Thin floor rings: the 45-55 stud reach tells everyone nearby how big the hit was |
| Wind | `Windsfr` (17006200673) x2, `cres1` x2 (15380148205), `Shocky` (16468875274), `Wind_Bottom` (14329791140) | 2+6, 7+8, 5, 2 | 0.15-2.5 | 0 -> 14-50 | mostly 0.86-0.97 transparent | big faint discs; `Wind_Bottom` lasts 1.5-2.5 s as the long residue |
| Scorch | `Crack_Burn` (15314637838) | 1 | 2 | 30 | pure black, transparency 0.84 -> 1, flat | a 30-stud dark crater mark under the blade for 2 s |
| Lingering sparks | `Lightning2_Linger` (11372187376) | 10 | 1.7-2.5 | 4 | #396eff, brightness 13 | electric residue around the embedded blade |
| Flare | `Flare` (1075864321) | 1 | 0.35 | 35, squash oscillating 0.75 / -1.1 / 2.6 / -1.4 / 0.5 | #57c4ff | a 35-stud glint that wobbles between wide and tall |
| Up-lines and bits | `Lines` (1084982817) 12, `Bits` (1084982817) 5 at 80-300 speed, `Bits_small` 30+15, `ParticleEmitter` (13711999895) 7 at 75-150 speed with LE -5 | 69 | 0.1-3 | 0.2-3.7 | | sharp sparks thrown up and out |
| Ice smoke | `IceSmoke` (10180479311) | 15 | 0.5-1 | 0 -> 17 | #5cb8ff | coloured mist that ties the dust to the blade colour |
| Dust | `Dust` (15612970009) 12, `DustUp` 35 (size 6, speed 35-125), `Dust3D` 6, `5` (73727063672670) 6, `8` / `2` (86674561720572) 7+7 | ~73 | 0.4-2 | 2.4-6 | grey, gravity -5 to -50 | the ground reacting; grey so it reads on any floor |
| Rocks | `DustBits` 8, `Bits` 6+10 (15740276373, 2x2 random frame) | 24 | 0.2-1.5 | 0.2-0.38 | LE -1, gravity -5 to -50 | small debris |

About 270 particles. Size hierarchy: 60-stud flash (4 frames) > 45-55 stud rings (0.1-0.5 s) > 30-stud scorch (2 s) > 14-50 stud faint wind (up to 2.5 s) > 2-17 stud dust and smoke > sub-stud bits.

## Beams and trails

| Item | Values | Note |
|---|---|---|
| Main blade beam | runs the full blade length (A0 15.6 below to A1 15.4 above centre), width 8 -> 0, tex 16892453445, #a7c9ff, LE 1, transparency 1 -> 0.77 -> 0.78 | A faint glow strip along the blade; tapering width puts the glow at the tip |
| Two side beams | 9.2 studs long, pitched about 56 degrees each way at 7 studs up, width 2, same texture, transparency 0.76 | a cross-guard glow (inferred from geometry) |
| 9 green beams (`Beam52`, `Beam57`, `Beam11`, colour #8dff6a) | no attachments assigned | never render; leftover |
| `MainTrail` | between points 6 studs either side of the blade, 13.9 below centre (near the tip); tex 16892453445, #2579ff, lifetime 0.8, transparency 0.61 -> 1, width tapering to 0 | Draws a 12-stud-wide ribbon behind the tip during the spin and drop: the spin becomes a visible disc and the plunge a vertical sheet |
| Two thin trails | attachments 0.4 apart at 7 studs out, 11.1 below centre, one rotated 180 degrees; tex 79731260160008, #397dff, brightness 8, lifetime 1 | During the 720 degree spins these trace two bright circles of radius 7 around the blade: spiral lines on the plunge |

The trails are always enabled, so they also draw the 0.5 s fade-in at a stationary blade (nothing visible, since there is no motion) and all the motion afterwards: zero script needed to make the spin legible.

## Sound

| Sound | Id | Pitch | Volume | When | Note |
|---|---|---|---|---|---|
| `Summon` | 4144456942 | 0.876 | 2 | 0 | pitched down 12 % for weight |
| `Explode` | 7486848874 | 1 | 0.9 | 0.7 | played at a world position with roll-off min distance 50, so it is loud across a wide area |
| `Sparks` | 9116278356 | 1 | default | 1.2 | crackle while the blade stands |
| `Desummon` | 134613578275163 | 1 | 4 | 1.7 | the loudest sound is the exit, a clear "it's over" cue |
| `Burning`, `StabStart` | 8533770574 (looped, pitch 1.4), 5272307781 | | | never played | leftovers |

## Scripting technique

- **Target-anchored, client-side.** All placement comes from the target's root part. The blade is welded to it for the 0.4 s hover, then the target CFrame is captured and the weld is cut, so the drop lands where the target was at lock-on even if they move later (the gameplay hit is presumably resolved on the server at the same time).
- **Frame-rate-independent procedural motion without tweens.** Progress is accumulated from the frame delta (`delta x 5` for a 0.2 s spin, `delta x 10` for a 0.1 s drop), clamped to 1, and the CFrame is rebuilt each frame from the captured base CFrame. Spin and drop share one formula: base * translate(0, -23.5 * p, 0) * rotateY(720 * p).
- **Cull radii:** 200 studs for the whole effect, 100 for flash and shake.
- **Optional sub-effect** fired through the dispatcher by name when the caster owns a specific accessory.
- **Cleanup:** blade 6 s, ground hit 3 s.

Generic spin-then-plunge:

```lua
local function animateProgress(duration: number, onStep: (number) -> ())
	local progress = 0
	while progress < 1 do
		progress = math.min(1, progress + task.wait() / duration)
		onStep(progress)
	end
end

local function spinThenPlunge(blade: BasePart, dropDistance: number, spinDegrees: number)
	local base = blade.CFrame
	animateProgress(0.2, function(p)
		blade.CFrame = base * CFrame.Angles(0, math.rad(spinDegrees * p), 0)
	end)
	animateProgress(0.1, function(p)
		blade.CFrame = base
			* CFrame.new(0, -dropDistance * p, 0)
			* CFrame.Angles(0, math.rad(spinDegrees * p), 0)
	end)
end

-- spinThenPlunge(bladeClone, 23.5, 720)
```

## Why it works / what to steal

1. **Reveal, hold, act, linger:** 0.5 s fade-in with a desaturating contrast flash, 0.4 s hover, 0.3 s spin + plunge, 1 s standing, 0.5 s fade. The action itself is only 0.3 s; the frames around it make it readable.
2. **Spin fast before the drop** (720 degrees in 0.2 s) as anticipation, then a 0.1 s linear drop that is effectively one frame of motion.
3. **Trails offset from the blade** (radius 6-7 studs) turn the spin into discs and spirals with no particles.
4. **Bury the weapon:** end position 9 studs into the floor, stand for 1 s.
5. **VertexColor above 1** to over-brighten and tint a textured mesh.
6. **Contrast flash on the reveal, shake on the impact.** Different screen effects for different beats.
7. **Impact stack ordered by size and life:** 60-stud 4-frame flash, 45-55 stud rings, 30-stud 2 s scorch, then dust.
8. **Lock the landing to the target's position at lock-on**, not at impact.
9. **Loudest sound on the exit** (volume 4) for a clear end.

## Flaws / anti-patterns

- **Anchoring a part that is welded to the target's root** freezes the target's assembly on every client for 0.4 s (an anchored part anchors everything welded to it). If this is meant as a visual pin it should be explicit; if not, it is a bug that fights the server's physics (inferred).
- The blade is placed with the target's root position only (no ground raycast); on slopes or ledges the sword lands in the air or deep in terrain, and the scorch decal floats.
- No nil checks on `Target.HumanoidRootPart` after the 0.4 s wait; a target that dies or leaves errors the thread.
- Nine green beams with no attachments, two unused sounds and three unused templates (`Circle`, `Effects` with permanently enabled charge emitters, `HitEffect`).
- The spin and plunge loops are linear; fine for 0.1 s, but the 0.2 s spin would read better with an ease-in so it accelerates into the drop.
- Several emitter names repeat (`cres1` x5, `Bits` x3).

## Gaps

- `MedallionSummon` was not read; its contribution is not described.
- The blade's real silhouette depends on mesh 9645431458, which is not viewable from the extract.
