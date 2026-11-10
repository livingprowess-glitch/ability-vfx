# FlyingCyclone

58-line script, 101 instances: 64 ParticleEmitters (all burst-only, no EmitDelay), 4 mesh layers, 3 sounds, no
beams, lights or post-effects. Two templates: `Model` (the cyclone wind-up at the caster) and `FireEffect` (the
release burst 4 studs in front). The travelling projectile is a separate module (`FlyingCycloneProjectile`, not in
this batch).

## 1. What the player sees

A white wind cyclone spins up around the caster for about one second (a tall swirl that collapses into a ground
ring, with whirling wind cards), then the caster swings and a forward-facing burst of white shock rings and slash
cards pops 4 studs ahead as the cyclone is launched. Category: **projectile (wind-up + launch muzzle)**.

## 2. Timeline

Fire params: `Character`, `Speed`. Times for Speed = 1.

| t (s) | What fires | Values |
|---|---|---|
| 0 | `Model` | Cloned, pivoted to the root part CFrame, `workspace.Debris`, destroyed at 6.0. One emit call fires all 43 emitters plus the 4 mesh layers in `MeshEffects_AutoFire`. |
| 0 | Sound `Tornado` | id 80948439885942, vol 1 (default), on the root part. |
| 0 | Shake | Intensity 15, Range 40, Duration 0.9 (speed-scaled): a low rumble over the whole wind-up. |
| 0-0.1 | Meshes | All four mesh tweens finish in 0.084-0.1 s. |
| 0-1.6 | Wind particles | Lives 0.06-1.6 s (most 0.1-1.1). |
| 0.5 | Gate 1 | If `MoveActive` is gone: destroy the model immediately (kills live particles) and stop. |
| 0.967 | Gate 2 | 0.5 + 0.467. If not active: stop (model is left to its 6 s timer). |
| 0.967 | Release | Sounds `Slash` (6594869919, vol 0.8) and `Slash2` (140277245983305, vol 1) together on the root. `FireEffect` placed at root x (0, 0, -4) = 4 studs forward, destroyed at 2.967, 21+ emitters fired once. |
| 0.967 | Shake | Intensity 50, Duration 0.4, Range 50 at the burst. |
| ~2.2 | Particles gone | Longest burst lives 1.6 s. |
| 6.0 | Cleanup | Wind-up model destroyed. |

Total: ~1 s wind-up, ~1.2 s release burst, 6 s to last destroy. The first gate at 0.5 s is the only one that
actively removes visuals: cancelling mid-wind-up cuts the cyclone instantly, which reads correctly as an
interrupted move; after 0.5 s most of the wind-up is already fading, so leaving it is harmless.

## 3. Camera, screen and lighting

- Wind-up shake 15 (camera magnitude 0.75) for 0.9 s within 40 studs: a long, low vibration that lasts almost
  exactly as long as the wind-up (0.967 s). It tells nearby players something is charging without disturbing aim.
- Release shake 50 (magnitude 2.5) for 0.4 s within 50 studs: the contrast between 15 and 50 marks the launch.
- No flash, no colour correction, no lights. The effect is white/grey wind: it stays readable by value contrast
  (white additive cards, black LE 0 twins, LE -15 shock card) instead of brightness.

## 4. Mesh VFX

Fired through the simple mesh tween helper (because the model is emitted without the library option): only
`Duration` (default 0.1), the start transparency and the tween style are used; the library-only attributes on
these models (`EffectDuration` 0.5-1.0, `EmitCount` 4, `Part_RotSpeed`, `MinInitRot`, `Rate`, `Movement`,
`Offset`) are ignored, so the authored 1.0 s spin never plays (flaw, see Rules). Offsets relative to the root part:
(right, up, forward).

| Layer | Mesh / texture | Start: offset, size | End: offset, size | Dur | Start transp | Notes |
|---|---|---|---|---|---|---|
| S2 | MeshPart 92402376579619, tex 114596849579469, Neon white | (0, +2.6, -0.8), 15.4 x 17.8 x 15.4 | (0, -2.5, +0.5), 27.1 x 4.4 x 27.1 | 0.1 | -1 | tall swirl collapses into a 27-stud ground ring |
| S23 | same mesh, tex 130908160381655 | (0, +2.5, -0.8), 12.3 x 14.2 x 12.3 | (0, -2.5, +0.5), 21.6 x 3.5 x 21.6 | 0.1 | -1 | inner copy, 80% the size |
| Wind | mesh 8501563708 + decal tex 111412742399906 HDR x2.18 (Top) | (-0.1, -0.3, +0.5), 10.6 x 3.0 x 3.0, mesh scale (0.46, 0.10, 0.10) | (-0.1, -1.6, +0.5), 4.7 x 18.1 x 18.1, scale (0.17, 0.46, 0.46) | 0.1 | decal 0.7 | horizontal streak turns into a vertical disc, yaw 180 -> -60 |
| Impact | mesh 8501563708 + decal tex 91739474345530 HDR x39.2 | (-0.1, +2.4, +0.5), scale (0.11, 0.46, 0.46) | (-0.1, +0.6, +0.5), scale (0.43, 0.16, 0.16), yaw 90 -> 35 | 0.084 | decal 0.85 | flat disc stretches into a streak while dropping 1.7 studs |

Why:

- **Column to ring**: both S layers start as a 14-18-stud-tall cylinder centred at chest height and end as a
  3.5-4.4-stud-thin ring 2.5 studs below the root (on the ground), 1.75x wider. The volume flattens onto the
  floor: the cyclone "plants" itself around the caster.
- **Start transparency -1**: with the Cubic Out default the part stays fully opaque for the first ~40% of the
  0.1 s tween (about 2-3 frames) before fading. Opaque Neon white for 2 frames is the impact read; the 0.1 s length
  makes it a flash rather than a solid object.
- **Two copies at 0.8x and 1x with different textures**: depth and texture variation in the ring without a
  rotation system.
- Streak <-> disc swaps (Wind, Impact): the classic "slash becomes shock disc" read in 5-6 frames.
- All four are under 0.1 s, so the lasting cyclone feel comes entirely from particles (section 5). The authored
  attributes suggest the designer intended a 1-second spinning mesh; on this code path it is a flash.

## 5. Particle stack

### 5a. Wind-up (`Model.spintest` part at the root, 43 emitters, white/grey)

| Role | Emitters (tex) | Count | Life | Size | Bright / LE | Notes |
|---|---|---|---|---|---|---|
| Whirl cards | `wind` x9 (108159585520170, 123609695630744, 74523380018851, 119303887930651, 139946503438976, 127670412975280, 123377072448937) | 1-6 each, 29 total | 0.075-1.08 | 0 -> 9.2..12.2 | B 0-2, LE 0-1 | speed 2.5, Drag 5.3, VelocityPerpendicular, RotSpeed 95-2520 deg/s; two are B 0 / LE 0 dark copies |
| Slash cards | `Slash14` (17069522501, flipbook) 5x; `White Slash` (13712001094) 1x | 6 | 0.23-0.43 | 0 -> 9 / 13.4 | B 15, LE 0.76 | RotSpeed -1366..-2735 on the white slash: the visible spin of the cyclone |
| Impact rings | `Impact433` (85531164199719) x2, `Impact443` (14902601560) x2 | 1 each | 0.057-0.23 | 0 -> 7.2..7.6 | B 5-44, LE 0 | one black (#000000); RotSpeed 780-2735 |
| Shockwaves | 103517272574292, 123667589944968 (#8fb1ff), 134331135780741 | 1-2 | 0.11-0.75 | 0 -> 11.4 | B 1, LE 0 | the only tint (pale blue) |
| Root flash (`HumanoidRootPart` att, 0.29 below) | `Charge1` (11037533424) 3 -> 6.5; `Glow` (77024587778878) 0 -> 9.5, **B 55 on #222222**; `Shock` (92648906578804) x2 0 -> 10.4 / 11.4 in 0.05 s, one B 0, one **B 15, LE -15**, ZOffset 3 / -2 | 1 each | 0.05-0.18 | | | 1-3 frame flash at the body |
| Front impact (`Impact` att, 1 stud forward, 0.84 down) | `idekimpacto` x3 (131371255676741 x2, 96116411883179) | 2 each | 0.024-0.077 | 8-9.7 | B 0 / 44 / 55, LE -1 / -3 / 1 | black, inverted and bright copies of one burst |

All have speed 0-2.5 except the speed-less flash cards: nothing travels, the cyclone is drawn by rotation
(RotSpeed up to 2735 deg/s) and growth. Sizes stay at 7-13 studs, i.e. about one character height around the
caster.

### 5b. Release (`FireEffect`, 4 studs ahead; 37 emitters)

| Group | Role | Values |
|---|---|---|
| `hits` top level (11) | Impact core | `MainRings` / `MainRings2` (17886475363 / 17886450414) 5 + 5, life 0.05-0.15, 0 -> 2.9..4.2, B 16, TimeScale 0.5, RotSpeed 0-950; `Rings` (11037297979) 0.3 -> 9.1; `FBImpact` (15370170613, flipbook) 3x, white -> #303030; `4` (8512404223) 4x 0 -> 7, B 6; `wind` (10859315454) 3x up to 9.8, life up to 1 s; `8` black twin (LE 0), TimeScale 0.45; `1` (11037527808) 0 -> 4.5 -> 0 in 0.07 s; two `Flare` emitters with EmitCount 0 (dead). |
| `hits/Attachment` (pitched 90 deg, faces along the throw) | Layered rings | 12 rings (17409991165, 17440856011, 17410127065, 17440867886 x4, 17454377530 x2, 17554983356), counts 1.35-2.7 (fractional, see anti-patterns), life 0.09-1.22, 0 -> 2.2..5.9, RotSpeed 75-375, one black twin `SW2x`. Durations step 0.1 / 0.2 / 0.45 / 0.65 / 0.75 / 0.9 / 1.2 s: a ladder of rings that fade one after another. |
| `QuickShockwaves` (same facing) | Fast pop | 5 rings (17296443284, 17296456452, 17296514835, 17296579364, 16878134274), life 0.056-0.115, 0 -> 4.3..9.2, Drag 37-58, B 1-15. |
| `hits` debris | Drifting dust | `10` / `11` (16867354344 / 16867389591) 10 + 10 flipbook puffs, life 1.6, speed up to 49-54, Drag 8.7, rising +1.5, LE 0.5, B 0.25. |
| `AttachmentA` (pitched -90, faces the other way) | Wind shell | `transparent`, `light wind`, `5` (9163249315, 10214381323, 7394759196): 1.5-2.5, life 0.45-0.96, 0 -> 8.8..11.6; outward shocks (15056677063, 15239406796, 14378454717, 14902601560) white -> black over life, up to 10.2 studs; `nice flip` (16695093349) and `impact` (13634052022) 7-7.6-stud single frames 0.064 / 0.096 s, #272727. |

Two attachments pitched +90 and -90 degrees around the same point: one set of rings faces forward along the
throw, the other backward toward the caster, so the camera behind the player always sees full discs.

## 6. Beams/trails, sound, scripting

No beams or trails. **Sound**: a looping-sounding wind-up (`Tornado`) and two slash sounds layered on the same
frame at release (0.8 and 1.0 volume): two different swish recordings started together give a thicker swing
without a custom asset.

**Technique**:

- Fire params `Character`, `Speed`; everything is placed from the root part CFrame once (world-locked).
- Two gates: at 0.5 s (destroy the wind-up on cancel) and at 0.967 s (skip the release on cancel).
- Muzzle offset `root * CFrame.new(0, 0, -4)`: the release burst sits where the projectile spawns.
- Wind-up shake duration equals the wind-up length (0.9 / Speed), so the rumble stops as the release shake starts.

```luau
-- Wind-up rumble that lasts exactly as long as the charge, then a sharper release shake.
type ShakeFn = (position: Vector3, intensity: number, duration: number, range: number) -> ()

local function chargeAndRelease(root: BasePart, speed: number, chargeTime: number, isActive: () -> boolean,
	shake: ShakeFn, onRelease: (CFrame) -> ())
	shake(root.Position, 15, chargeTime / speed, 40)
	task.wait(chargeTime / speed)
	if not isActive() then
		return
	end
	local muzzle = root.CFrame * CFrame.new(0, 0, -4)
	shake(muzzle.Position, 50, 0.4, 50)
	onRelease(muzzle)
end
```

## 7. Why it works / what to steal

- A cyclone with almost no velocity: rotation speed (95-2735 deg/s) and growth sell the spin; the particles never
  leave the caster.
- Long low rumble (15 for 0.9 s) versus short strong release (50 for 0.4 s).
- Forward and backward-facing ring sets at the muzzle so the burst reads as a disc from the default camera.
- Ring ladder with lives 0.1 -> 1.2 s.
- Every bright card has a black (LE 0 or negative LE) twin.

Flaws: mesh models are authored with library attributes (1 s spin, EmitCount 4, random initial rotation) but are
fired through the simple helper, so they flash for 0.1 s instead; `Flare` emitters with EmitCount 0; fractional
EmitCounts (1.35, 2.025, 2.7) are truncated by the engine; the second gate does not destroy the wind-up model;
sound volumes are the only per-sound tuning (no speed or pitch).

### Rules

1. Draw a cyclone with rotation, not velocity: speed <= 2.5 studs/s, RotSpeed 100-2700 deg/s, sizes ~1 character
   height.
2. Match the charge shake duration to the charge length; release shake ~3x stronger and ~0.4 s.
3. Gate the release and destroy the charge visuals on an early cancel.
4. Put the release burst at the projectile spawn point (here 4 studs ahead of the root).
5. Use paired ring attachments facing forward and backward at a muzzle.
6. Make sure mesh layers are emitted by the system whose attributes they carry.
7. Use whole-number EmitCounts.

### Anti-patterns seen

- Authoring mesh attributes for one emitter system and firing through another (intended 1 s spin plays as 0.1 s).
- Emitters with EmitCount 0 left in a template.
- Fractional EmitCounts.
- Cancel path that cleans up at the first gate but not the second.

## Gaps

- The projectile itself (`FlyingCycloneProjectile`) is a separate module outside this batch.
- Mesh easing curves stored as binary on the models are not used on this code path; only the `Cubic,Out` /
  `Sine,Out` labels apply.
- Whether the server calls this effect once per cast or also per projectile hit is not visible here.
