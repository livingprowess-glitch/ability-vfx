# GrapplersGambit — four-beat grab combo (caster-side hit VFX)

## 1. What the player sees
A close-range grapple: two quick strikes each preceded by a black speed-line and a white arc, a third strike announced
by a red flash on the attacker's left arm, then a one-second pause and a ground slam with red sparks, dust and a
contrast flash. Every beat is small (2-11 studs) and lasts under 0.3 s apart from the slam's smoke.

Category: **grab / melee combo** (animation-synchronised multi-hit, particles only).

## 2. Timeline

Args: `p.Character` (attacker, needs HumanoidRootPart and a `Left Arm`), `p.Speed` (animation speed multiplier; every wait
is divided by it). The module contains no sounds, meshes, beams or lights: 190 burst emitters and four shakes.

At Speed = 1:

| t (s) | Beat | What fires | Values |
|---|---|---|---|
| 0 | Wind-up 1 | Clone `Effects`, pivot to root; emit `ilines` + `bat2` | 2 black speed-lines, 8 arc/slash cards |
| 0.016 | **Hit 1** | Re-pivot; emit `p2`; shake | Duration 0.3, Intensity 35, Range 25 |
| 0.400 | Wind-up 2 | Re-pivot; emit `ilines` + `bat2` again | same emitters reused |
| 0.416 | **Hit 2** | Re-pivot; emit `p3`; shake | 0.3 / 35 / 25 |
| 0.932 | Wind-up 3 | Re-pivot; emit `ilines2` | different angle, 77 % size |
| 0.966 | Arm flash | Clone `ArmEmit` attachment into the attacker's Left Arm, emit (7 emitters, 11 particles), destroy after 3 s | red, locked to the arm |
| 0.982 | **Hit 3** | Re-pivot; emit `p5`; shake | 0.3 / 35 / 25 |
| 1.966 | **Slam** | Re-pivot; emit `p4` + `Smoke`; shake + contrast flash | Duration 0.4, Intensity 65, Range 40, ContrastFlash |
| 2.0-2.15 | | delayed slam smoke | 3 emitters with `EmitDelay` 0.05 / 0.18 / 0.18 |
| 8 | | Clone destroyed | flat debris timer from spawn |

Gaps between hits: 0.400, 0.566, 0.984 s. Each gap is longer than the last (x1.4, then x1.7): the combo decelerates into
the finisher, which makes the last hit feel heaviest. Total 1.97 s to the slam, about 4 s until the last smoke is gone.

The 0.016 s wait (one 60 fps frame) between wind-up and hit is a deliberate two-frame structure: frame 1 shows only a
black line and an arc, frame 2 shows the impact. All raw waits (0.016, 0.384, 0.516, 0.034, 0.984) are differences between
animation event times, so the module is a hand-transcribed copy of the animation's marker track.

## 3. Camera, screen and lighting
| Element | Values | When | Why |
|---|---|---|---|
| Hit shake x3 | Intensity 35, 0.3 s, Range 25 | 0.016, 0.416, 0.982 | High amplitude, short, tiny radius: only the two fighters and anyone within 25 studs feel it. 0.3 s is shorter than the smallest gap (0.4 s), so shakes never overlap and each hit is distinct |
| Slam shake | Intensity 65, 0.4 s, Range 40 | 1.966 | 1.86x the hit amplitude, 1.33x the time, 1.6x the radius. The finisher is the only beat bystanders feel |
| Contrast flash | ColorCorrection tweened toward Brightness +0.1, Contrast 2, Saturation -1, Tint (163,163,163) over 0.1 s; reversed after 0.05 s over 0.1 s; removed at 0.25 s | 1.966, only for players inside the 40-stud shake range | A 0.15 s desaturated high-contrast blink: an impact frame done with one post effect. Reserved for the finisher; using it on all four hits would cheapen it. The return tween starts at 0.05 s, so the screen only reaches about half of the target values (inferred from linear timing) |

No light, no FOV, no blur. The shake helper is a hard range gate on the local player (full shake inside, none outside).

## 4. Mesh VFX
None. Every "mesh-like" shape (arcs, rings, shock discs) is a flipbook particle. For a 2-second, 4-stud-wide combo this
is the right call: nothing has to be tweened or cleaned up, and the cards face the camera.

## 5. Particle stack

All emitters are `Enabled=false` and fired through the shared emit helper with their `@EmitCount` (1-7 typical, one of
56). Offsets below are relative to the root part: the effect lives about 3.7 studs in front of the attacker (where the
victim is held), and the hit sets sit 2.45 below root height (0.55 above the floor).

### Wind-up (frame before each hit)
| Part | Offset | Emitter | Texture | Count | Life | Size | Look | Why |
|---|---|---|---|---|---|---|---|---|
| ilines | 3.3 forward, 1.3 down, rolled ~42 deg | speedlines | 17657522953, 4x4 | 2 | 0.10-0.19 | 0 -> 4.6 -> 0, Squash 0.53 -> -2.8 | black, VelocityParallel, ZOffset 1 | A black streak that gets thinner as it dies. Black on the first frame gives the eye a dark value to contrast with the white impact one frame later |
| ilines2 | 3.3 forward, 0.4 down, 1 left, different tilt | speedlines | same | 2 | same | 0 -> 3.5 -> 0 | black | third strike comes from another angle, so the line is re-aimed and 23 % smaller |
| bat2 | 1.3 forward, 0.7 down, 1 right, rolled 56 deg | slash1, slash2, slash4 | 88849651346300 (4x4, 32 fps), 118596674133386 | 1 each | 0.12-0.2 | 2.2-4.2 | white additive, RotSpeed 150-700, VelocityPerpendicular | The swing arc, placed between attacker and victim. Three copies at RotSpeed 150, 300, 700: a sharp arc plus two smeared ones give motion blur |
| bat2 | | Black Linger3, Front Winds3 | 110685543677898, 113702537309163 | 1, 2 | 0.05-0.1 | 4-4.5 | dark red (#bc0202, #8c1515), LightEmission -2 / -3 | subtractive dark-red shadow of the arc |
| bat2 | | mesh Winds3 | 120291803806049 | 2 | 0.2-0.3 | 3.8 | white-grey-white | soft trailing wind |

### Hit sets (p2, p3, p5 share one recipe at different scales)
| Role | Emitters | Texture | Count | Life | Size (p2) | Key props |
|---|---|---|---|---|---|---|
| Core flash | hold6 x3, ga, hold2 | 115333221294793, 130887643105959, 109715168062590, 118174545279505, 74682825679124 | 1-2 | 0.07-0.2 | 0.4 -> 4.4-6.8 | white, LightEmission 1, ShapeInOut both ways; `ga`/`hold2` run at TimeScale 0.15 so a 0.1 s card lasts about 0.7 s (cheap linger) |
| Impact flare | Burst, Flare, ImpactFlare, ImpactFlare2 | 83704447421249, 94196328033941, 15860138158, 15883550458 | 1-2 | 0.05-0.15 | 0 -> 2.7-3.9 | VelocityParallel + SpreadAngle 360: star spikes in random directions, ZOffset 1.5-2 |
| Rings | 3 unnamed, shock, shockwave | 102512690051054, 78289336898838, 122083349842646, 8048608283, 8904012224 | 1-3 | 0.07-1.0 | 0 -> 3.7-4.5 | VelocityPerpendicular, alpha floor 0.74-0.86 (faint), grey |
| Wind | Wind | 15883763954 | 3 | 0.1-0.2 | 0.1 -> 3.4 | Speed 5-19, Drag 10 |
| Blood | blood2 x2, BloodRop, B3 | 11748869083 (2x2), 17316354567 (4x4), 15733361026, 16509877465 | 1-2 | 0.25-2 | 0.2-6 | dark red #550000 / #a50000, gravity -4 to -17, ZOffset 1.5-5, not additive |

Scale by beat (same curves multiplied): hit 1 = 1.00, hit 2 = 1.34, hit 3 = 1.25, slam = 1.63. Speeds and accelerations
are scaled by the same factor, so each set is a uniformly enlarged copy. Hit 2 and the slam also add colour:

### Hit 2 extras (p3: the "red" beat)
| Role | Emitters | Count | Life | Size | Key props |
|---|---|---|---|---|---|
| Red centre | Blurred Flare, glow x2, Circle2, iMpshock, `1`, C | 1 each | 0.1-0.6 | 3.2-6.1 | #ff151e, Brightness 15-155, LightEmission 1 |
| Red sparks | `12` (114606219066118), Star4 (17062426399), `16` (7216848307) | 7, 5, 4 | 0.03-2 | 0.5-2 | Speed 5-50, Drag 1.4-15, gravity -3.6 to -42; Star4 size jitters 15 times over its life (twinkle) |
| Tinted wind | windy1red, windy1 (16777577977) | 3, 3 | 0.14-1.5 | 3.1-5 | colour fades red -> grey over life |
| Side splash (`hit`, rotated 90 deg) | ~18 emitters: splash cards, "Energy Esque", Fire45, rings | 1-4 | 0.06-1 | 0.3-3.5 | #ff4040, several with colour -> black over life; sideways acceleration +-13 |

### Arm flash (ArmEmit, attachment 0.57 below the left arm centre, i.e. the fist)
| Emitter | Texture | Count | Life | Size | Brightness |
|---|---|---|---|---|---|
| Start x3 | 132274752727837, 77594091546713, 116441751223948 | 1-2 | 0.025-0.215 | 3.6-4.9 | 7-15 |
| RGB, Star | 74218971195811, 104260647878791 | 1, 3 | 0.05-0.11 | 3.6-4.1 | 125 |
| Wave, shockwave | 96689422006216, 86115524637041 | 1 | 0.1-0.37 | 2.7-3.2 | 8-25 |

All `LockedToPart`, so the flash rides the fist through the swing. Fires 16 ms before hit 3: a tell that the next strike is
the strong one, and the only effect in the module attached to a limb instead of the world.

### Slam (p4 + Smoke, 1.966 s)
| Role | Emitters | Count | Life | Size | Key props |
|---|---|---|---|---|---|
| Core flash | ga, hold2, hold6, Emit (15439360454), Blurred Flare | 1-2 | 0.07-0.16 | 3.7-11 | largest cards in the module (11 studs); red-white gradient on `Emit` |
| Slam discs (`Slam`) | Wave, wave, Impact x2, Glow1, `3` (black) | 1-4 | 0.05-0.3 | 5-13 | flat ground discs, one red 13-stud glow for 0.05 s (3 frames), one black |
| Red lines | Lines (14355840103) | 6 | 0.2-0.5 | 2.9 | Speed 18-21, Drag 10, TimeScale 0.65 |
| Hand sparks (`hands`, `hit`) | 6 red splash/ring emitters | 1-4 | 0.06-0.7 | 1.6-4.3 | |
| Ground debris (`ground`) | dust x2, rock (104441171017200), realistic smoke | 2-4 | 0.5-1.6 | 0.4-2.6 | grey, gravity -4 to -58 |
| Smoke plate (`Smoke`, 2.2 x 2.7 studs on the floor) | Smoke x4, smoke, ParticleEmitter | 2-12 | 0.2-3.4 | 3.8-7.5 | grey #969696-#474747, Speed 3-41, Drag 1-5, TimeScale 0.35-0.8 |
| Embers | 2 unnamed (81196899901731, 86089857645106), `12` x2, spark | 10, 56, 2-5 | 0.02-0.8 | 0.3-1.5 (spark 11) | orange-red #ff4c2c, Brightness 45-65, gravity -10 to -44. The 56-count ember burst is the single densest emit |
| Delayed smoke | Smoke, ParticleEmitter1, ParticleEmitter3 | 1-3 | 0.4-4 | 3.3-8.6 | EmitDelay 0.05 / 0.18 / 0.18: dust arrives after the flash |
| Blood | blood2, BloodRop, B3 | 1-2 | 0.25-1.8 | 0.4-7.2 | same recipe x1.63 |

Budget: about 40-60 particles per normal hit, about 150 for the slam. Small counts work because each emitter is a
different texture: variety comes from 25+ distinct cards, not from quantity.

## 6. Beams, sound, scripting
- **Beams / trails**: none.
- **Sound**: none in this module (the hit sounds come from the combat code).
- **Follows the character by re-pivoting**: one world-space model is cloned once, and before every beat it is pivoted
  to the root part's current CFrame. Particles already emitted stay where they were (world space), new ones appear at the
  new position. This gives "attached at spawn, free afterwards" without welding, and one clone serves eight emit calls.
- **Named sub-parts as a cue list**: the script only knows part names (`ilines`, `bat2`, `p2`...`p5`, `Smoke`). Each part
  is a self-contained beat with its own offset and rotation baked in relative to the root part, so artists re-aim a beat by
  moving a part.
- **Animation speed scaling**: every wait is divided by `Speed`; particle lifetimes are not scaled. At high speed the
  beats pack together while each burst keeps its natural length.
- **Limb-attached burst**: an Attachment template is cloned into a body part and emitted with LockedToPart emitters.
- **No validity checks after start**: the sequence yields for 2 s and never re-checks that the character or root part
  still exists.

```lua
-- Cue-list driver: one clone, re-pivoted before each beat, waits scaled by animation speed.
type Cue = { at: number, emit: {string}, shake: {Duration: number, Intensity: number, Range: number}? }

local function playCues(template: Model, root: BasePart, speed: number, cues: {Cue}, emit: (Instance) -> (), shake: (Vector3, any) -> ())
	local fx = template:Clone()
	fx.Parent = workspace.Debris
	game:GetService("Debris"):AddItem(fx, 8)
	local start = os.clock()
	for _, cue in cues do
		local due = cue.at / speed - (os.clock() - start)
		if due > 0 then
			task.wait(due)
		end
		if not root.Parent then
			break -- caster gone: stop instead of emitting at a stale position
		end
		fx:PivotTo(root.CFrame)
		for _, name in cue.emit do
			emit(fx[name])
		end
		if cue.shake then
			shake(root.Position, cue.shake)
		end
	end
end
```
Scheduling against absolute cue times (as above) avoids the drift that chained `task.wait` calls accumulate; the studied
module chains relative waits and can run a frame or two late by the fourth beat.

## 7. Why it works / what to steal
1. Give every melee hit two frames: a dark anticipation frame (black speed-line + swing arc) and, 16 ms later, the bright
   impact. The dark frame is what makes the white flash read.
2. One impact recipe (flash, spike flares, faint rings, wind, blood), reused per hit at scales 1.0 / 1.34 / 1.25 / 1.63.
   Scale Speed and Acceleration with Size.
3. Escalate with colour, not only size: hits 1 and 3 are white-grey, hit 2 adds red, the slam adds red plus orange embers
   plus ground smoke.
4. Lengthen the gap before each stronger hit (0.40 -> 0.57 -> 0.98 s).
5. Hit shake 35 / 0.3 s / 25 studs; finisher 65 / 0.4 s / 40 studs with a 0.15 s contrast flash. Keep shake duration
   under the gap to the next hit.
6. Signal the heavy strike on the limb that delivers it: a 0.03-0.2 s LockedToPart flash at Brightness up to 125, one
   frame before impact.
7. Use TimeScale 0.15 on a short flipbook card when you need a lingering glow that matches a flash texture.
8. Delay floor smoke 0.05-0.18 s after a slam flash so the flash is not buried on its first frames.
9. Keep counts low (1-7) and textures many; reserve one high-count emitter (56 embers) for the finisher.
10. Re-pivot one clone per beat instead of cloning per beat.

### Flaws and anti-patterns
- Timing is a hard-coded copy of the animation's event times. Any edit to the animation silently desyncs the VFX;
  animation markers (`GetMarkerReachedSignal`) would remove the duplication.
- No check that the combo was interrupted: if the grab is broken at 0.5 s the remaining beats and the slam shake still
  play. No distance cull either.
- Effects are placed relative to the attacker only (fixed 3.7 studs ahead); the victim's real position is never read, so
  on uneven ground or with a large victim the blood and flashes can miss the body.
- The slam smoke plate sits at a fixed offset under the root part with no raycast; on slopes or in the air it floats or
  sinks.
- The arm flash indexes `Left Arm` directly, so it errors on rigs without that part name.
- The hit recipe is duplicated four times as separately scaled emitter copies (about 190 emitters). One set plus a
  runtime size/speed multiplier would be a quarter of the instances.
- `task.wait(0.016)` is not a guaranteed single frame; at low frame rates wind-up and hit merge.

## Gaps
- Root-part orientation in the prefab was assumed to be identity when converting world coordinates to offsets
  (forward = -Z); the dump does not list a rotation for it.
- The victim-side effects, the sounds and the animation itself are outside this module.
- Shake intensity units belong to the shared camera-shaker module, not studied here.
