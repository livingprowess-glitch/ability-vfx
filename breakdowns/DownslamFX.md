# DownslamFX

**What the player sees:** a body or fist hits the floor and a brown-grey dust crown about 15 studs wide jumps up, with flat wind rings racing across the ground, a few orange sparks, pebbles, and a ring of rock chunks popping out of the floor 7 studs across. Nothing is coloured: the whole effect is earth tones so it works for any character or ability.

**Category:** slam / AoE (generic ground impact). Script 38 lines, 59 instances: 55 emitters on 2 invisible parts, 1 sound. No meshes of its own (rocks come from the shared `GroundRocks` effect).

## Timeline

Arguments: the second argument is a bare `Vector3` (impact position), not a table.

| t (s) | what fires | values |
|---|---|---|
| 0 | Clone the `DownslamFX` model, pivot to the lowest ground point under the position (`GetLowestPoint`, a shared ground-snap helper) | destroyed at 3.0 s |
| 0 | Shared `GroundRocks` | Size (0.8, 0.8, 0.8), Distance 7, at pivot + 0.5 studs; defaults: 8 positions x 2 rocks, 5 s despawn |
| 0 | Shared `PhysicsSparks` | at the pivot, defaults |
| 0 | `EmitParticles(model)` | all 55 emitters at EmitDelay 0 |
| 0 | Sound `Explode` at the pivot position | id 7486848874, Volume 0.9, RollOffMinDistance 50 |
| 0 | `ScreenshakeAtPoint` at the original position | Duration 0.25, Intensity 35 (magnitude 1.75), Range 75 studs |
| 0.02 - 0.1 | 1-6 frame layers end | `Star10` 0.02 s, `Impact19` 0.05 s, `B` 0.1 s, `SpeedLines` 0.05-0.1 s |
| 0.2 - 0.8 | wind rings and crescents fade | lives 0.12-0.8 s |
| 0.5 - 2.5 | smoke hangs and sinks | lives 0.5-3 s with gravity -4 to -142 |
| 3.0 | model destroyed | two ground-stain emitters have life 2.5 and 3 s and end exactly here |
| 5.0 | rock chunks despawn | from `GroundRocks` |

Total: about 3 s (5 s with rocks).

## Camera, screen and lighting

- **Shake:** Intensity 35 for 0.25 s within 75 studs. Stronger and much wider than the single-target hits in this batch (25-30 within 45 studs): a ground slam is an area event, so bystanders 75 studs away feel it. Magnitude passed to the shaker is 35 x 0.05 = 1.75.
- No flash, FOV, blur or light. Why (inferred): this module is a reusable ending for many moves; colour correction is left to the calling ability so it is not stacked twice.

## Mesh VFX

None owned. `GroundRocks` (shared) raycasts down at 8 angles around the point at radius about 7/2 + 7/10 = 4.2 studs x random 0.7-1.15, and builds two parts per hit coloured from the hit surface (terrain material colour or part colour). Passing Size 0.8 (default 2) keeps the chunks small: a body slam, not a meteor.

## Particle stack

Two carriers: `Part` (7.5 x 0.17 x 6.96, the thin impact plate) and `floor` (15.65 x 2.13 x 14.48, 1.1 studs above, the dust volume). Emitters parented straight to a part spawn across its volume, which is how the dust comes from a 15-stud area without a Shape setting.

Palette: `#7d7d7d` / `#6a655e` / `#71655e` / `#564c4b` / `#463520` / `#826c54` (stone and dry soil), with one orange `#ff522f` spark layer. Several emitters carry `UseCastColor` so the helper can recolour them to the floor.

### Impact frame (lives under 0.12 s)

| emitter | tex | count | life (s) | size | notes |
|---|---|---|---|---|---|
| `Star10` | 17062451932 | 1 | 0.02 | 0 -> 14.7 | Brightness 10, Rotation 45, flat on the ground: a 1-frame 15-stud white star |
| `Impact19` | 16892242416 | 1 | 0.05 | 0 -> 21.1 | VelocityParallel, colour `#c2c2c2 -> #a7978b`: 3-frame, 21-stud flash, the largest element |
| `B` | 13894730107 | 1 | 0.1 x TS 0.75 | 0 -> 15.7 | Speed 171 with Drag 6, VelocityParallel, Squash -0.15: a vertical spike that shoots up about 10 studs |
| `SpeedLines` | 18465146997 | 1 | 0.05-0.1 | 7.2 -> 2.7, Squash -0.03 -> 3 | Speed 115, dark `#424242` |
| `shockwave` | 110119932167752 | 1 | 0.12 | 0 -> 6.6 | Speed 1.8, Brightness 2 |
| `5` x2 | 12444217105 | 2, 2 | 0.07-0.1 and 0.2-0.7, TS 0.45 | 0 -> 17 | Speed 48 / 1.6: flat rings, the first travels |

### Ground rings and wind (VelocityPerpendicular, lying on the floor)

| emitter | tex | count | life (s) | size | transparency | notes |
|---|---|---|---|---|---|---|
| `shockwave` | 123667589944968 | 1 | 0.2 | 0 -> 10.7 | 1 -> 0.55 at 0.15 -> 1 | Brightness 5, LE 1 |
| `shockwave` | 110119932167752 | 1 | 0.7 | 0 -> 8.8 | 1 -> 0.85 at 0.35 | Brightness 0, ZOffset -1: dark slow twin |
| `Impact283` x2 | 13911306541 | 1, 1 | 0.65-1.78 x TS 0.6 | 0 -> 11.8-14.7 | 1 -> 0.7 at 0.04 -> 1 | long-lived crater ring |
| `Wind28` x4 | 107553774843106, 102162913631048 | 1-3 | 0.2-2.0 | 0 -> 6-17 | 1 -> 0.27-0.87 -> 1 | RotSpeed 15-200; one dark `#424242` copy, life 0.6-2 s |
| `Crescent15` | 85736187156500 | 3 | 0.3-0.8 | 0 -> 11.5 | 1 -> 0.72 at 0.1 | Speed 6.5-56, Drag 7, RotSpeed 322: spinning crescents thrown outward |
| `2` x4, `5`, `r12` | 10859315454, 91400756067025, 128308390985581, 11820076505, 126911513624516, 17516414086 | 1-2 | 0.2-2.5 | 0 -> 6.8-16.6 | 1 -> 0.5-0.87 | swirl sheets, one with RotSpeed 400-600 |
| `windShock2` x2 | 10196107097, 16659993490 (4x4) | 2, 2 | 0.25-1.25 | 0 -> 16.5 (+-5) | 1 -> 0.95: 5% visible | very faint 16-stud haze |
| `extra` | 135354189015913 (4x4) | 3 | 0.5 | 0 -> 13.5 | 0 | Disc shape, ShapePartial 35, `UseCastColor` |
| stains: `Black`, `2`, unnamed, `floor`, `blood` | 91798955387944, 11155929795, 116670358763388, 134710062445961, 106073620483574 | 2-9 | 0.4-3.0 | 2.5-10 -> 7-11.6 | 1 -> 0.65-0.83 -> 1 | dark `#262626` / `#261d11` decal-like marks that sit on the floor for up to 3 s |

### Dust and smoke (the body)

| emitter | tex | count | life (s) | speed / drag / gravity | size | colour | notes |
|---|---|---|---|---|---|---|---|
| unnamed column | 10077113527 | 4 | 0.7-1.2 x TS 0.6 | 33-98 / 7 / -142 | 4.25 -> 11.9, Squash 0 -> 2.2 | `#423b35 -> #5a5048` | shoots up about 5-12 studs and is yanked down; stretches tall as it falls |
| unnamed column (floor) | 10077113527 | 2 | 0.7-1.2 | 17-50 / 7 / -72.7 | 2.2 -> 6.1 | `#a69685` | lighter, half-size copy |
| `SmokePar` | 10077113527 | 3 | 1-2.5 x TS 0.3 | 17-50 / 7.5 / -66 | 1.75 -> 4, Squash 0 -> 2.5 | `#564c4b` | ZOffset 5, FacingCameraWorldUp, slow-motion copy |
| `fsmoke` | 140624716594147 | 13 | 1.5-3 x TS 0.8 | 17-46 / 7 / -8.6 | 0 -> 4.1 | `#5f5653` | spread 90, VelocityInheritance 0.35: the lingering cloud |
| `ttsmoke` | 78765314552810 | 3 | 0.87-1.87 | 14.4 / 5 / -6.8 | 0 -> 5.3 | `#958a86` | spread 360 |
| `Smoke` x2 | 73380537414131, 8527116276 | 3, 4 | 0.5-2.25 | 1.7-34 / 3-5 / 0 to -24.8 | 3.4 -> 8 / 0 -> 5.9 | `#8c8888`, `#685f56` | FacingCameraWorldUp so puffs never tilt |
| `Smoke` x2 (Right) | 129420018700887 (4x4) | 4, 4 | 0.42-1.41 | 36-120 / 16.7 | 0 -> 3-4.75 | `#463520` | spread (0,180): a flat radial skirt, ZOffset 3-3.5 |
| `ksmoke` | 121944251607016 | 4 | 0.5-1.9 | -5 to 26 / 5 / -6.3 | 0 -> 3.5 | `#71655e` | Brightness 12, LE -0.35 |
| `Smoke2` | 15574235597 (4x4) | 9 | 0.5-1 x TS 0.5 | 1.7 | 0 -> 11.7 (+-7.1) | `#826c54` | start transparency 0.84: wide soft ground fog |
| `Dust` x2 | 100489303589150 | 2, 8 | 0.5-1.2 | 0-34 / 5 / -4 to -20 | 0.7 -> 1.7 / 0 -> 4.3 | `#514641`, `#483a21` | ZOffset 5, transparency 1 -> 0.22 at 0.52 (fades IN late) |
| `HT` | 17756309547 | 2 | 0.7-0.9 x TS 0.5 | 20-33 / 5 | 0 -> 5.3, Squash -7 -> 0.7 | `#4d301d` | starts as a flat line and inflates |

### Debris and sparks

| emitter | tex | count | life (s) | speed / drag / gravity | size | notes |
|---|---|---|---|---|---|---|
| `debris1` x2 | 16833457316 (4x4) | 14, 4 | 0.25-0.75 | 9.6-38 / 5.5 / -20 to -27 | 1.35-1.78 -> 2.4 | opaque until 0.76, FacingCameraWorldUp, Locked |
| `zspec` | 118350692098778 | 14 | 0.25-1.25 | 0.1-21 / 0 / -28 | 0 -> 5.1 | start transparency 0.71 |
| `Rocks` | 105144298416020 | 14 | 0.2-2 | 18-43 / 6 / -58 | 0.46 -> 0 by 0.42 | VelocityParallel, spread 80 |
| `rock` | 74525657508213 (2x2) | 5 | 0.5-1.87 | 12.6-99 / 3 / -49 | 0 -> 0.42 -> 0 | spread 65: the few stones that fly high |
| `spec2` | 16879797476 | 12 | 0.35-1.2 x TS 0.65 | 20-53 / 10 | 2.44 -> 0.46 at 0.16 -> 0, Squash -0.6 | orange `#ff522f`, Brightness 10, LE 1, EmissionDirection Bottom with spread 100: the only colour, friction sparks |

## Beams / trails

None.

## Sound

`Explode` id 7486848874, Volume 0.9, RollOffMinDistance 50 (full volume within 50 studs, matching the 75-stud shake so most players who feel it also hear it at full level). Played at a position (temporary attachment in Terrain), not on a part.

## Scripting technique

- Ground snap first, then everything uses the snapped pivot: particles, rocks (+0.5 studs so the rock raycasts start above the surface), sparks, sound. The shake uses the raw input position.
- Batched dispatch: one `Fire` call is given an array of two effect descriptors (`GroundRocks`, `PhysicsSparks`), so shared ground reactions are composed, not re-authored.
- Volume emission from part size (7.5 x 7 plate and 15.7 x 14.5 box) instead of emitter Shape.
- Uses the engine Debris service directly for the model (3 s).
- No distance cull of its own; `GroundRocks` culls internally.

```lua
-- Generic ground impact: snap, compose shared reactions, emit, shake.
local function groundImpact(effects, template: Model, position: Vector3)
	local groundCFrame = snapToGround(CFrame.new(position)) -- raycast down, keep yaw
	local burst = template:Clone()
	burst:PivotTo(groundCFrame)
	burst.Parent = workspace.Debris
	task.delay(3, burst.Destroy, burst)

	local origin = groundCFrame.Position
	effects.Fire({
		{ Type = "GroundRocks", Size = Vector3.one * 0.8, Distance = 7, Position = origin + Vector3.yAxis * 0.5 },
		{ Type = "PhysicsSparks", Position = origin },
	})
	emitAll(burst)
	shakeNear(position, { Duration = 0.25, Intensity = 35, Range = 75 })
end
```

## Why it works / what to steal

1. Three time bands: 0.02-0.1 s giant flat flashes (15-21 studs), 0.2-0.8 s rings and crescents, 0.5-3 s smoke. Size is inversely tied to life: the biggest sprite lives 3 frames.
2. Dust goes up fast and comes down hard: Speed 33-98 with Drag 7 and gravity -66 to -142, Squash rising to 2.2-2.5. That arc is what reads as heavy; slow rising smoke would read as fire.
3. Keep a generic impact colourless (stone greys and browns) plus one small warm accent (12 orange sparks). It can then end any ability without palette clashes.
4. Use FacingCameraWorldUp for dust puffs so they stay upright, VelocityPerpendicular for anything that should lie on the floor.
5. Leave dark stains (transparency floor 0.65-0.83, life 2.5-3 s) so the spot stays marked after the dust clears.
6. Compose shared pieces (rock ring sized 0.8 at radius 7, physics sparks) rather than baking them into each module.
7. Area events get wider shake range (75) than single-target hits (45) at similar intensity (35 vs 30).

## Flaws / anti-patterns

- The public argument is a bare Vector3 while every sibling module takes a table: inconsistent API.
- Four near-identical faint layers (`windShock2` x2, `Wind28` copies) at 95% transparency cost overdraw on a 16-stud quad for little gain.
- An emitter named `blood` is a brown ground stain; names such as `2`, `5`, `B`, `HT` say nothing.
- No sound variation (single sample, fixed pitch).
- Cleanup 3 s equals the longest life exactly, with TimeScale under 1 on some layers stretching past it.

## Gaps

- `GetLowestPoint` was not located in the extracted helper source; its ground-snap behaviour is inferred from the name and usage.
- `PhysicsSparks` internals (85 lines, physical spark parts with random velocities of +-35) are only summarised.
