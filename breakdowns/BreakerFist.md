# BreakerFist

108 script lines, 231 instances: 139 emitters, 8 beams, 3 mesh layers (6 Start/End parts), 4 sounds. The current
version of the move; the legacy one is documented in `breakdowns/BreakerFist[OLD].md` (contrast in section 8).
A **self-centred double ground shockwave**: a stomp at 0.4 s and a bigger after-shock at 1.25 s, each with smoke
ribbon beams, ground rocks and debris.

## 1. What the player sees
The fighter breathes in while dust and a falling wind ring hit the floor at their feet; 0.4 s later (only if they
are on the ground) a grey flash, black-and-grey shock rings, a burst of pebbles and four smoke ribbons flare up
around them; 0.85 s later a second, larger shockwave goes off with a spinning wind ring at chest height, a ring of
rock chunks 12 studs out and flying debris bits, leaving slow grey smoke.
**Category:** slam / AoE (self-centred, two-stage).

Params: `{ Character, Speed }`. `Speed` is read and then overwritten with 1 at the release; it has no effect.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Cancel listener on `Character.Status.ChildRemoved` | if `BreakerFistActive` is removed, the release never plays |
| 0 | `Model` rig pivoted to root, destroyed at 3 | 2 auto-fire meshes (0.1 s each) + ground kick-off preset (34 emitters) at the feet |
| 0 | Sounds on root | `BreathIn` snd 7048829330 pitch 0.9 vol 1; `charge` snd 933420012 pitch 1.2 vol 0.525 |
| 0.4 | gate | listener disconnected; stop if cancelled |
| 0.4 | ground check | ray 4 studs down from the root (excludes characters and debris) |
| 0.4 (grounded only) | `ReverbSlam` rig at root * (0, 0.4, 0), destroyed at 6.4 | 59 emitters + 4 beams; `Smash` snd 9118613444 pitch 1.2 vol 0.7 |
| 0.4 (grounded only) | 4 beams: Enabled, Width0/Width1 -> 0 in 0.5 s (default Quad Out) | |
| 0.4 (grounded only) | Shake | 0.4 s, intensity 50, range 50 |
| 1.25 | `ReverbAfter` rig at the root's **current** CFrame * (0, 0.4, 0), destroyed at 7.25 | 1 mesh (0.437 s) + 43 emitters + 4 beams |
| 1.25 | `Explosion` snd 3802269741 pitch 1.4 vol 0.65 | |
| 1.25 | Beams Width -> 0 in 0.5 s; Shake | 0.4 s, intensity 75, range 60 |
| 1.25 | Dispatcher `GroundRocks` + `PartBits` | rocks Size 3, Distance 20 at root + 0.25 up; bits at root CFrame |
| ~1.25 + 2.5 | after-shock smoke gone | |
| 6.4 | `ReverbSlam` destroyed | cuts its 6-16 s smoke (see flaws) |

Beats: 0.4 s anticipation, stomp, 0.85 s, after-shock. The after-shock is not ground-gated, so in the air the
player still gets the second blast (but not the first).

## 3. Camera, screen and lighting
- Two shakes: 50 for 0.4 s (range 50) on the stomp, 75 for 0.4 s (range 60) on the after-shock. The second is
  1.5x stronger and reaches 10 studs further: escalation, the delayed shock is the payoff (inferred).
- No flash, light, colour correction or FOV. The old version had a 0.5-brightness PointLight; this one has none.

## 4. Mesh VFX
All three layers are in `MeshEffects_AutoFire` folders and are fired by the in-house `MeshEmitModule`. That
module reads only `@Duration` (default **0.1 s**) and `@*_TweenParams`. The two charge layers carry only plugin
attributes (`@EffectDuration` 0.832, `@Lifetime`, `@EasingStyle`), which this module ignores, so they play in 0.1 s
with the defaults (part Cubic Out, mesh Sine Out, decal Cubic Out). Decals fade from `@Decal_StartTransparency` to
the End decal's transparency (1). Positions below are relative to the root (rig space, forward = -Z, floor y -3).

| Layer | Mesh / texture | Dur | Start | End | Rotation | Transparency | Read |
|---|---|---|---|---|---|---|---|
| `WindImpact` (charge) | mesh 8501563708 + tex 84602260638023 (Top face, HDR x6.1) | 0.1 (authored 0.832, ignored) | y **+4.2**, part 11.5 x 14 x 14, mesh (0.60, 0.066, 0.066): a tall column (X is vertical after the 90 deg roll) | y **-3.2**, part 9.5 x 14 x 14, mesh (0.11, 0.35, 0.35): short and 5x wider, a flat ring at the floor | yaw -90 -> 80 (170 deg turn) with roll 90 | decal 0.8 -> 1 | a wind column slams from above the head to the floor and flattens into a ring |
| `Wind` (charge) | mesh 18739246604 (cone) + tex 10439914655 (HDR x1.57) | 0.1 | y -1.05, part 1.35 x 5.3 x 1.35, mesh (0, 0.015, 0): invisible needle | y -2.5, part 11.4 x 1.9 x 11.4, mesh (0.013, 0.003, 0.013): wide flat cone | yaw 80 -> 170 (90 deg twist) | decal 0.4 -> 1 | a spike at the hips that spreads into a floor disc |
| `ThickWind` (after-shock) | mesh 8501563708 + tex 9572542664 | **0.437** | (-0.8, +1.6, -1.8), part 1.7 x 2.7 x 2.4, mesh (0.32, 0.27, 0.24) | (-0.9, +2.2, -1.9), part 2.1 x 6.3 x 6.5, mesh (0.40, 0.63, 0.66) | (-2, -77, 90) -> (0, 174, 91): ~110 deg twist about the vertical | decal 0 -> 1 | a horizontal ring at chest height that widens 2.5x, rises 0.6 studs and twists 110 deg |

`ThickWind` easing: part **Sine Out**, mesh scale **Exponential Out**, decal **Quad Out**. Exponential Out on the
scale means ~90% of the growth happens in the first quarter (0.1 s) and the rest creeps: a snap-open ring that then
hangs while the decal fades on a gentler Quad. Its `@EmitCount` 3, `@Rate` 2 and `@SpreadAngle` are plugin values
the in-house module ignores (one ring plays).

Why:
- **Vertical travel** (above head to floor, 7.4 studs in 0.1 s) on the charge sells the stomp's direction: force
  goes down into the ground before the ground answers.
- **Twist during growth** (90-170 deg) makes the decal texture swirl, a cheap spin without an angular velocity.
- **Chest-height ring** on the after-shock separates it in height from the floor rings of the stomp, so the two
  beats do not look like the same effect twice.

## 5. Particle stack
139 emitters, no `EmitDelay`. All sampled.

### 5a. Charge (`startfloor`, at the feet, 34 emitters)
The shared ground kick-off preset (same as MaskedWarriorBlast `start`, ~0.85x scale): 25 fast pebbles (gravity
-214, life 0.09-0.5), 9 + 5 slower rocks (gravity -37 / -73), crescents 18914193507 / 17717027574 (7.5-10.5
studs, spin up to 8,400 deg/s), ground rings 12385813444 (13-21 studs, 0.66-1.15 s), four flat shockwaves
134323380005873 on `og` (6.8-11.6 studs), dust 115170437214409 / 132035136984347 (2-7 studs, gravity -2.5 to
-63), wind 15811890822 / 139438232152559 / 133793860760571. Read: the foot plants hard (inferred from the timing:
it fires with the inhale, before the slam).

### 5b. Stomp (`ReverbSlam`, 59 emitters)
| Role | Textures | Count | Life | Size | Light / colour | Why |
|---|---|---|---|---|---|---|
| Flash | 17496866163, 9509570418, 17062451932, 16879792868, 16892242416 | 1-6 | 0.02-0.08 | 13-27.7 | white, Brightness 3-45 | 1-5 frame white pop |
| Impact discs | 87688117126990, 79612833322877 | 3 + 3 | 0.12-0.24 | 34.3 -> 0; 0 -> 23.3 -> 0 | white, Brightness 12-25, ZOffset 2-3 | the biggest sprites, shrinking: a pressure "inhale" right after the flash |
| Black pressure | 116219164133423 (imp3), 7153311499, 12444217105 | 2-5 | 0.2-0.7 | 15.8-25.6 | **black**, LE 0.15-0.8, Squash 0 -> -3 | dark mass behind the white flash |
| Grey shock rings | 134323380005873 (x9), 123667589944968, 114681073274543 (x3), 11820076505 | 1-2 | 0.07-1.3 | 6.8-35.4 | grey #7e7e7e / #9f9f9f, two at LE -2 Brightness 0 | 12+ rings, TimeScale 0.35-0.55 on several: slowed rings that hang |
| Wind / crescents | 78592280941627 (Wind28 x4), 17388366135, 10859315454, 13911306541 | 1-3 | 0.2-2.5 | 12-28 | grey #a7a7a7, transparency 0.6-0.87 | swirling air out to 28 studs |
| Downward streak | 13894730107 | 1 | 0.1 | 0 -> 24.9 | speed 213, velocity-parallel, Squash -0.15 -> -0.23 | one long vertical slash of air |
| Pebbles | 104366780293196 (2x2) | 25 | 0.15-0.9 | 0.43 | gravity -106 | |
| Ground crack | 116670358763388, 88213275779430 | 2 + 2 | 1.5-2 | 7.2, 15.1 | near-black, transparency 0.5 | scorch mark under the stomp |
| Long smoke | 8527116276, 87647898976812, 12921155184, 140624716594147, 14198059051, 77915448453901 | 2-8 | **1.3-16** | 5-15 | grey #5b5b5b, LE 0.3, speed 7-29, gravity -1 to -5 | slow-hanging dust; most lifetimes exceed the 6 s cleanup |

### 5c. After-shock (`ReverbAfter`, 43 emitters, 18-stud floor plate)
| Role | Textures | Count | Life | Size | Notes |
|---|---|---|---|---|---|
| Flash stack | 10556525755, 9710916533, 14501897518, 14080556170, 11707580805, 13851448810 (4x4) | 1-7 | 0.06-0.42 | 13.7-31.7 | grey #a4a4a4 at **LE 2**, Brightness 2-30, ZOffset up to 15 |
| Star | 101514010796161 | 2 | 0.15 | 33.6 -> 0.45 | grey -> black, LE -3, Brightness 100, disc |
| Shards | 15111969065 | 15 | 0.28-0.56 | 3.3 -> 9.5 -> 0 | speed 36-128 |
| Effect streaks | 15502818840 (4x4) | 10 | 0.22-0.67 | 1.3 -> 13.3 | speed 121, Squash -1.7, LockedToPart |
| Floor lines | 16028031917 (2x2), 96801204423393 (4x4), 113088277379170 | 25 x 3 | 0-0.3 | 0.5-1.3 | speed 0-116, Squash +-3, drag 8-27 |
| Ground rings | 119469865097672, 17388026649, 17717027574, 17721874069, 12385813444, 14049993216, 13276318464, 18457400581 (2x2) | 1-2 | 0.06-4.1 | **18.6 -> 57.6** | the 57.6-stud ring lives 1.9 s: the after-shock's footprint is 2.5x the stomp's |
| Pebbles / rocks | 104366780293196 (2x2) | 25 + 5 | 0.25-6.9 | 0.75; 1.5 | rocks with gravity -14 hang in the air up to 6.9 s |
| Smoke | 109706700091445, 119900096190037 | 1-2 | 0.7-3.9 | 9.6-14 | speed up to 162, drag 5 |

## 6. Beams, sound, scripting

### Beams (4 per rig)
Texture 71888349839446 (smoke ribbon), colour white -> black, Brightness 0.2, LightEmission 1, transparency peaks at
0.42 near 40% of the length and is 0.85-0.97 elsewhere. Each beam is 10.7 studs from `front` to `back`; the four
holder attachments are rolled 0 / 90 / 180 / -90 deg, so the ribbons form a cross around one axis.

| Rig | Holder tilt | Width0 -> Width1 | CurveSize | TextureSpeed |
|---|---|---|---|---|
| `ReverbSlam` | pitched -69 deg, 3.3 studs up | 8 -> 32 | +2 / -2 | 7 |
| `ReverbAfter` | pitched -90 deg (straight up), 3.8 studs up | **19 -> 76** | +5.4 / -5.4 | 8-10.2 |

Each set is enabled on its beat and its widths are tweened to 0 over 0.5 s: four smoke petals that flare up and
pinch shut. The after-shock petals are 2.4x wider than the stomp's. The `@Width0_Start/End`, `@EffectDuration`
attributes on the beams are plugin data; the script overrides them with its own tween.

### Sound
Inhale pitched down 0.9 + charge pitched up 1.2 at the start (same pair and values as the old version), smash at
1.2 on the stomp, explosion at 1.4 on the after-shock. Higher pitch on the bigger hit keeps it short and snappy
rather than boomy (inferred).

### Scripting
- **Cancel by status.** A `ChildRemoved` listener on the character's status folder flips a flag if the move's
  marker disappears; the release checks the flag at 0.4 s. Cheap and server-authoritative.
- **Ground gate** with a 4-stud downward ray from the root: the stomp needs a floor, the after-shock does not.
- **Live position for the second beat**: `ReverbAfter` uses the root's CFrame at 1.25 s, so a moving player gets the
  after-shock where they are, not where they stomped.
- Rocks and bits come from shared dispatcher effects (`GroundRocks`: 8 positions x 2 chunks around the point,
  radius ~0.6 x Distance = 12 studs here, coloured from the hit surface, 5 s; `PartBits`: 6 cubes of 0.4 studs
  launched at 25-55 studs/s).

```lua
--!strict
-- Second beat that follows the caster and only needs ground for the first beat.
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local function isGrounded(root: BasePart, depth: number): boolean
	params.FilterDescendantsInstances = { workspace:FindFirstChild("Living"), workspace:FindFirstChild("Debris") }
	return workspace:Raycast(root.Position, Vector3.new(0, -depth, 0), params) ~= nil
end

local function spawnRig(template: Model, at: CFrame, life: number): Model
	local rig = template:Clone()
	rig:PivotTo(at)
	rig.Parent = workspace
	task.delay(life, rig.Destroy, rig)
	return rig
end

-- if isGrounded(root, 4) then spawnRig(stompRig, root.CFrame * CFrame.new(0, 0.4, 0), 6) end
-- task.wait(0.85)
-- spawnRig(afterRig, root.CFrame * CFrame.new(0, 0.4, 0), 6) -- read root.CFrame again here
```

## 7. Why it works, flaws, rules
Works:
- **Two-stage escalation**: stomp footprint ~25 studs and shake 50, after-shock 57-stud ring, 76-stud-wide beams and
  shake 75. The delay (0.85 s) is long enough to read as a separate event.
- **Black under white**: black pressure sprites and near-black cracks sit under every white flash.
- **Hang time**: TimeScale 0.35-0.55 on rings and rocks with gravity -14 that hover for seconds give the blast a
  heavy, slow aftermath against 1-5 frame flashes.

Flaws:
- The charge meshes were authored for the curve plugin (`@EffectDuration` 0.832) but fired through `MeshEmitModule`,
  which plays them for 0.1 s. Either add `@Duration` or emit through the plugin.
- `ReverbSlam` smoke has lifetimes of 6.4-16 s but the rig is destroyed at 6.4 s; the longest smoke is cut mid-fade
  (a visible pop if any are still on screen).
- `Speed` is read and discarded; the 0.4 / 0.85 s beats do not follow animation speed.
- No distance culling; every client within render distance builds 139 emitters.

Rules:
1. Two-stage AoE: stomp at 0.4 s, after-shock 0.8-0.9 s later; give the second 1.5x the shake, ~2x the ring size
   and ~2.4x the beam width.
2. Gate floor effects on a short downward ray (4 studs); let the airborne-safe parts still play.
3. Re-read the caster's CFrame for every delayed beat.
4. Smoke ribbons: 4 beams in a cross, Brightness 0.2, LightEmission 1, transparency peaking ~0.4 at 40% length,
   Width0:Width1 = 1:4, pinched to 0 over 0.5 s.
5. Keep particle lifetimes below the rig's destroy time, or destroy after the longest lifetime.
6. Use Exponential Out on a ring's mesh scale with Quad Out on its decal for a snap-open, slow-fade ring.

## 8. New vs old

| Topic | `BreakerFist[OLD]` | This version |
|---|---|---|
| Shape of the move | directional punch blast 9 studs ahead of the caster | self-centred ground stomp + after-shock around the caster |
| Beats | charge 0.675 s -> one release | 0.4 s charge -> stomp -> 0.85 s -> after-shock |
| Charge | 4 streaming emitters on the right arm | ground kick-off preset at the feet + 2 falling wind meshes |
| Meshes | 3 SpecialMesh layers inflated from scale 0 by script | Start/End mesh pairs (vertical travel, twist, axis inversion) |
| Emitters | 25 | 139 |
| Beams | none | 8 smoke ribbons pinched shut |
| Light | PointLight 0.5 / 18 | none |
| Shake | one, 60 | two, 50 then 75 |
| Ground | none | raycast gate, GroundRocks ring, PartBits |
| Cancel | status `ChildRemoved` listener | same listener, same idea |
| Sounds | inhale + charge + explosion (smash unused) | same three plus the smash on the stomp |
| Weak points | inflate-from-zero meshes, no staggering | authored mesh durations ignored, smoke cut by cleanup |

The upgrade moved weight from a single forward burst to a vertical, ground-anchored read with two escalating hits,
and moved the layout work from code into Start/End templates. The cancel logic and the sound palette survived
unchanged.

## Gaps
- Beam attachments under each `Holds` are four siblings named `Beam1`, each with `front`/`back` children; the
  extract resolves every beam to `Beam1.front`/`Beam1.back`, so which beam belongs to which holder is assumed to be
  its parent.
- `GroundRocks` internals were taken from the shared module's documentation in this study, not re-read.
