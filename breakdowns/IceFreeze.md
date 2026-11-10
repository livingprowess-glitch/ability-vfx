# IceFreeze

## 1. What the player sees

A blue-white slash blast shoots about 30 studs forward from the caster along the ground, and in the same sixth of a
second a row of 13 flat neon ice plates snaps onto the floor out to about 40 studs, each flashing white as it lands.
The blast is gone in under 1 s; the plates sit for 4 s as the "this ground is frozen" marker, then fade.

Category: **projectile-less ground line AoE** (slash burst + persistent environment residue).

## 2. Timeline

Args: `Fire(ctx, p)` with `p.CFrame` (origin, looking along the line; -Z is forward) and `p.AbilityVariant`
(recolour key). `ctx.ClientEffects.Fire` is the dispatcher, used here only for its generic `Tween` effect.
Nothing follows the character: everything is placed once in world space from `p.CFrame`.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `IceSlashEffect` (model, 13 invisible emitter parts), pivot to `p.CFrame`, parent to the debris folder | destroyed at 5.0 |
| 0 | Variant recolour pass over the clone | ability "Ice" + variant -> one Color3 (or a ColorSequence) written to every emitter/beam/part not tagged `DontColor` |
| 0 | 2 beams enabled | stay fully on for 0.5 s |
| 0 | Sound `Ice` 747238556 at the origin position | default volume/pitch |
| 0 | `EmitParticles` on the whole model | ~75 emitters, every `EmitDelay` = 0, so one single-frame burst, ~900 particles |
| 0 | `MeshImage` (decal on a stretched mesh) spawned at origin, yawed -90 deg | tween CFrame to 30 studs ahead in 0.3 s, decal 0.5 -> 1 in 0.3 s, both Sine InOut |
| 0 | Camera shake | Duration 0.2, Intensity 35, Range 50 |
| 0 .. ~0.17 | Ice plate loop: 10 steps, one per frame (`task.wait()` with no argument) | step i places a plate at 3.8-4.0 x i studs ahead; steps 3, 6, 9 place two -> 13 plates |
| per plate +0 | White neon shell (`IcePartHighlight`) over the plate | Transparency 0 -> 1 in 0.3 s (Sine InOut), destroyed at +0.5 |
| 0.5 | Beam fade | Transparency sequence -> constant 1 over 0.3 s |
| 0.75 | `MeshImage` destroyed | |
| 4.0 | Plates fade | Transparency 0.2 -> 1 over 0.5 s (Sine InOut) |
| 5.0 | Second fade call on the same plates | 1 s Quad Out to 1; already invisible, so it does nothing |
| 5.0 | Emitter model destroyed | |
| ~8.0-8.2 | Plates destroyed | 8 s after each one spawned |

Total: visible burst 0-0.8 s (longest particles 2.5-3 s but nearly transparent), residue to 4.5 s, cleanup at 8.2 s.

Why this pacing: the whole attack reads in the first 0.2 s (shake length = plate-run length = 0.17-0.2 s), so the
hit lands on one beat. The residue lasts 20x longer than the burst because its job is gameplay information (where
the frozen zone is), not spectacle (inferred).

## 3. Camera, screen and lighting

- **Shake** at t=0: Intensity 35 becomes magnitude 35 x 0.05 = 1.75 in the shared shaker, roughness 9, fade-in
  0.02 s, position influence 0.55 on all axes, rotation influence 0.18 on all axes, fade-out begins at 0.2 s. Only
  players whose character is within 50 studs of the origin get it. Why: 35 is the mid tier in this codebase (light
  hits 20, heavy slams 50); a one-beat attack gets a one-beat shake, and the short 50-stud range keeps bystanders'
  cameras still.
- **No lights, no post-effects, no FOV change.** The brightness comes from particles with LightEmission 1 and
  Brightness 15-30 on a few small layers. Why: a ground line that many players spam must not flash the whole screen.
- **Per-plate white flash**: a second neon mesh 0.1 studs larger than the plate, pure white (#f8f8f8), fading in
  0.3 s. Why: the 0.3 s white-to-blue transition is the "freezing" read; a plate that simply appears looks like a
  prop being placed. It is a mesh overlay rather than a Highlight instance, which avoids the engine's Highlight
  count limit when 13 appear in 10 frames.

## 4. Mesh VFX

### 4a. Ice plate (`IcePart`, 13 copies)

| Property | Value |
|---|---|
| Mesh | 120122174162771 (flat irregular ice slab), no texture |
| Material / colour | Neon, #799dff (overwritten by the variant colour), Transparency 0.2 |
| Size | X = Z = random 4.9-6.0 studs (square footprint), Y = random 0.3-0.85 |
| Position | i x (3.8-4.0) studs ahead, random -1..+1 sideways, snapped to the floor by a 5-stud down ray |
| Rotation | up axis aligned to the floor normal, then random yaw 0-360 deg |
| Lifetime | static 4 s, fade 0.5 s, destroyed at 8 s |

Why the size: 5-6 stud plates at a 3.8-4 stud pitch overlap by ~1.5 studs, so 13 separate meshes read as one
continuous frozen strip with a broken edge. Why random yaw: the same mesh 13 times in a row would show an obvious
repeat; yaw alone hides it because the slab outline is irregular. Why thin (0.3-0.85): it must not block the view
of feet or look like a wall. Why two plates on every third step: it breaks the even rhythm of the row and widens
the strip in places, at a cost of only 3 extra parts. Why Neon at 0.2 transparency: it stays readable in dark maps
with no light instance.

### 4b. Plate flash shell (`IcePartHighlight`)

Mesh 133743230147441 (same slab family), Neon #f8f8f8, size = plate size + 0.1 on every axis, same CFrame,
parented to the plate. Transparency 0 -> 1 over 0.3 s, destroyed at 0.5 s.

### 4c. Travelling slash card (`MeshImage`)

| Property | Value |
|---|---|
| Part | 13.57 x 12.88 x 12.89, Transparency 1 (only the decal shows) |
| Mesh | SpecialMesh 8501563708 (flat quad/plane used across the codebase as a decal carrier), Scale 0.59, 0.43, 0.41 |
| Decal | 9581481497 on the Top face, Transparency 0.5 -> 1 |
| Start | origin, yaw -90 deg |
| End | 30 studs forward, same rotation |
| Duration / easing | 0.3 s, Sine InOut (dispatcher default) |

Why: particles locked to a part cannot give one large shape that physically travels the line; a single decal card
moving 100 studs/s supplies the direction of travel. It starts at half opacity and fades over the whole move, so it
is a smear and never a readable image. The -90 yaw turns the card's long axis along the travel direction (inferred
from the mesh scale).

## 5. Particle stack

Root part `IceSlash` sits at the origin. The other parts are offset from it (dump precision is 1 stud):

| Part | Size | Offset from root | Role |
|---|---|---|---|
| `Part1` (box) | 5.5 x 5.5 x 30 | 13 ahead | body of the line |
| `Part1` (flat) | 5.5 x 0.1 x 34.3 | 13 ahead, 2 down | floor strip |
| `BigSlash` | 5.5 x 5.5 x 30, rolled -90 deg | 13 ahead | sideways-facing copy of the body |
| `Part` (smoke) | 5.2 x 5.1 x 17.8 | 11 ahead, 1 down | low smoke |
| `Mist1..4` | ~6-15 x 8-10 x 6-8, pitched -75, -22, -7, -47 deg | 2, 12, 16, 22 ahead | shard/mist fans thrown up and forward |
| `Left` / `Right` | 6.6 x 9.2 x 7.7, rolled +-20-25 deg | 12 ahead, 3 to each side | side fans |
| `Part` (beams) | tiny, pitched -6 deg | 5 ahead, 2 down | beam holder |

Why box-shaped emitter parts: an emitter on a 30-stud-long part spawns along the whole line in one frame, so the
"projectile" is drawn instantly without moving anything. Why the Mist parts are pitched: emitters fire along the
part's facing, so tilting the part 22-75 deg aims each fan up and forward without per-emitter tuning.

### Core flash (origin, lives 0.04-0.2 s)

| Emitter | Tex | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `Flash` | 10556525755 | 1 | 0.1 | 14.2 -> 0 | Brightness 15, LE 1, colour #53fff9, ZOffset 15.25, Squash 1.05 -> -3 |
| `Flash1` | 9710916533 | 3 | 0.04-0.09 | 0 -> 14.4 -> 0 | same colour/brightness, random rotation |
| `Shock` | 10149702982 | 4 | 0.11-0.18 | 2.7 -> 22.4 | VelocityPerpendicular ring, transparency 0.48 -> 1 |
| `ShockOut` | 11707580805 | 7 | 0.08-0.15 | 0 -> 17.2 | ring, #6a8dff, Brightness 5 |
| `fiash1` / `impact` | 12993580758 | 1 each | 0.1-0.2 / 0.15 | 0 -> 22.3 / 17.5 -> 0 | one grows while the other collapses; ZOffset 5 |

Why: one frame of cyan-white at 14 studs is the impact frame. ZOffset 15.25 pulls it in front of the caster so the
body does not hide it. The grow/collapse pair on the same texture gives a pop that both expands and implodes in
0.15 s. Cyan (#53fff9) for the flash against deeper blue (#5a9cff, #1a57ff) for the body is the value contrast:
hottest point = lightest, least saturated.

### Slash shapes

| Emitter | Tex | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `SlashArc` (root, 14 ahead) | 18251966320 | 2 | 0.15 | 18.3 -> 30.7 | VelocityPerpendicular, RotSpeed 1000, colour #45636a, Brightness 5 |
| `SlashArc` (BigSlash) | 7451697448 | 8 | 0.08-0.2 | 1.5 -> 10 -> 0 | transparency 0.956 (very faint), LE -0.3 (darkening) |
| `Slashes` / `BottomSlashes` | 1315202524 | 2 / 3 | 0.05-0.15 | 1 -> 11.7 | Squash 0 -> 1.9 -> -1.6 (stretch then flip) |
| `Shockwave` | 18226121144 | 1 | 0.15-0.21 | 0 -> 12.7 | flat on floor, Brightness 13, transparency 0.84 -> 1 |
| `Shockwave3` (floor strip) | 12043778355 | 5 | 0.1-0.25 | 0 -> 10.2 | spread along the strip |
| `cres1` | 15380148205 | 6 | 0.1-1.2 | 0 -> 10 | crescents, peak opacity only 0.125 |

Why RotSpeed 1000 on a 0.15 s arc: 150 deg of spin in its lifetime turns a static crescent texture into a swing.

### Speed lines

| Emitter | Tex | Count | Lifetime | Speed | Notes |
|---|---|---|---|---|---|
| `Lines` (blue) / `Lines_Black` | 1084982817 | 5 / 3 | 0.1-0.17 | 100-425, Drag 14 | VelocityParallel, Squash 4-4.5, SpreadAngle 2; transparency flickers 1,0,1,0 |
| `LinesUp` | 1084982817 | 3 | 0.15 | 0-200 | transparency 0.95 |
| `lineBurst1` / `lineFill1` | 15396412739 (4x4 flipbook) | 6 / 25 | 0.4-1.0 | 26-83, Drag 7 | #5892ff, Brightness 4 |
| `Dash` | 16007998944 | 1 | 0.3 | 0 | Squash 10, white -> black colour ramp |

Why 425 studs/s with Drag 14: the line covers ~25 studs in the first 0.1 s then stalls, matching the 30-stud card.
The black copy under the blue one gives the streaks an outline on bright maps. The stepped transparency (hard
on/off keys at 0.5 and 0.65) makes each line strobe once, which reads as speed at no extra particle cost.

### Body, smoke and mist

| Emitter | Tex | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `IceSmoke` (root) | 134776069006661 | 6 | 0.2-1 | 0 -> 9.6 | Speed 0-180, Drag 7, transparency floor 0.7 |
| `_10` | 134776069006661 | 4 | 0.44-1.43 | 1.3 -> 6.6 | Speed 33-200, Drag 9.3, Brightness 3.5 |
| `Smoke` | 10180479311 | 25 | 0.3-2.1 | 0 -> 6.2 | Speed 0.4-3.4, Drag 12, colour #5496ff -> white |
| `1Smoke2` / `1Smoke6` | 114870038325062 / 74941455059408 (4x4) | 9 / 9 | 0.2-0.7 | 0 -> 6-7 | transparency floor 0.68-0.82 |
| `sand2` (x7 parts) | 15772124548 (2x2) | 6-25 each | 0.5-0.8 | 0 -> 5.9 | Speed 3-66, Drag 10, TimeScale 0.45, not emissive |
| `Mist` | 14919880888 (4x4) | 15 | 0.25-1.2 | -> 3.3 +-3.3 | Drag 10 |
| `IceSmoke` (floor strip) | 90803204678658 | 12 | 1-3 | 0 -> 4.5 | Speed 0.01, ZOffset 2.5, transparency floor 0.79 |

Why every smoke has Drag 5-12 and a high transparency floor (0.6-0.97): the smoke must fill the 30-stud volume in
one frame and then hang, and it must not hide the ice plates under it. High initial speed + high drag does the
"burst then hang"; low opacity keeps it a tint. `sand2` is the only non-emissive layer (Brightness 0.8, no
LightEmission), which gives the additive blues something darker to sit on.

### Sparks, shards and debris

| Emitter | Tex | Count | Lifetime | Speed / accel | Size | Notes |
|---|---|---|---|---|---|---|
| `Bits` | 11663046141 (4x4) | 50 | 0.6-2.5 | 0-175, Drag 7, gravity -1 | 0 -> 0.28 -> 0 | Brightness 10 |
| `shards` (x7 parts) | 13008210057 (2x2) | 4-11 each | 0.5-1 | 27-58, gravity -16.5 | 0.43 -> 0 | Brightness 3, RotSpeed +-50 |
| `Glass1` | 17849514750 (8x8) | 5 | 0.16-0.47 | 42-83, gravity -190, Drag 11.4 | 1.15 -> 0 | Brightness 6 |
| `ice1` | 131310346942031 (2x2) | 15 | 0.5-1.4 | 6-26, gravity -9.6 | 0.48 -> 0 | Brightness 30, #1a57ff, ZOffset 16 |
| `snowy` | 17762024346 (4x4) | 5 | 0.3-1 | 5-25 | 1 -> 2.9 | Brightness 30 |
| `Specs2V` | 110960099033023 (8x8) | 15 | 0.18-1.8 | 0-81, gravity -9.5 | 0 -> 0.64 -> 0 | |
| `Debree` / `morespsecs` | 15423959208 (4x4) | 17 / 25 | 0.7-1 / 0.75 | -30..59 / 25.5 | 4.3-4.7 / 0 -> 3.3 | Brightness 5 / 25 |
| `DustBits` | 15740276373 (2x2) | 5 | 0.2 | 25-100, gravity -100 | 0.44 | grey, LE -1 |

Why three gravity tiers (-1, -10..-16, -100..-190): floating glitter, falling shards and heavy chips separate by
weight, so the burst has depth instead of one cloud. Why Brightness 30 on 0.5-stud particles: tiny sprites need
extreme brightness to survive bloom thresholds; large sprites at that value would white out the screen.

## 6. Beams, sound, scripting technique

### Beams

Two mirrored beams, tex 17616111847, LightEmission 1, 20 segments, Static texture mode, TextureLength 71.6.
Attachment0 is ~25 studs ahead of the origin (Width0 = 0), Attachment1 is ~4 studs behind it and 5.4 studs to one
side (Width1 = 62.2). CurveSize0 +-17.1, CurveSize1 -+5.7. Transparency sequence: 1 at both ends, 0 at 35 % of the
length. Stored disabled; the script enables them at t=0 and tweens the whole sequence to 1 from 0.5 to 0.8 s.

Why: the pair forms a 62-stud-wide curved fan that pinches to a point at the far end of the line, a cheap
"cone of cold" silhouette that particles cannot hold steady. Width0 = 0 keeps the far tip sharp. The beams carry
unused attributes (`StartWidth1` 0, `Width1` 62.2, `TweenParams` Quad Out, `Duration` 0.5, `EmitDelay` 0.1): they
were authored for a helper that grows the width from 0, but this module only toggles and fades them, so they pop in
at full width (see flaws).

### Sound

One sound, 747238556, played once at the origin position (the shared player creates a temporary attachment at that
point and destroys it when the sound ends). No pitch variation. One sound for a 0.2 s attack is enough; the shake
carries the weight.

### Scripting technique

- **Fire-and-forget world placement.** Everything is cloned, pivoted to the passed CFrame and scheduled for
  destruction up front with a delayed destroy (5 s model, 0.75 s card, 8 s plates). No connections, no state.
- **Frame-stepped ground trail.** A coroutine places one row per frame, so the strip "runs" forward at ~230-240
  studs/s at 60 fps without any tween. The speed is frame-rate dependent (120 fps = twice as fast).
- **Floor snap with a fallback.** Ray 5 studs down from the candidate point, excluding characters and the debris
  folder; on a miss it invents a hit 3 studs below with an up normal, so plates still appear over gaps.
- **Normal alignment.** Build a CFrame looking along the normal, pitch -90 deg so the part's up axis is the normal,
  then apply random yaw.
- **Variant recolouring.** One helper walks the clone and overwrites Color on emitters/beams/trails/lights/parts
  from a per-variant table, skipping instances tagged `DontColor` and using an alternate colour for `AltColor` tags.

```lua
-- Run a strip of ground decals/meshes forward from an origin, snapped to the floor.
local function runGroundStrip(origin: CFrame, template: BasePart, steps: number, pitch: number, params: RaycastParams)
	local rng = Random.new()
	local placed = {}
	task.spawn(function()
		for i = 1, steps do
			local probe = origin * CFrame.new(rng:NextNumber(-1, 1), 0, -i * pitch)
			local hit = workspace:Raycast(probe.Position, Vector3.new(0, -5, 0), params)
			local pos = if hit then hit.Position else probe.Position - Vector3.new(0, 3, 0)
			local normal = if hit then hit.Normal else Vector3.yAxis

			local plate = template:Clone()
			local w = rng:NextNumber(4.9, 6)
			plate.Size = Vector3.new(w, rng:NextNumber(0.3, 0.85), w)
			plate.CFrame = CFrame.lookAt(pos, pos + normal)
				* CFrame.Angles(-math.pi / 2, 0, 0)
				* CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
			plate.Anchored, plate.CanCollide, plate.CanQuery = true, false, false
			plate.Parent = workspace.Debris
			table.insert(placed, plate)
			task.wait(1 / 60) -- fixed step, not a bare task.wait(), so speed is frame-rate independent
		end
	end)
	return placed
end
```

## 7. Why it works / what to steal

1. Draw a ground line with **long emitter parts** (30 studs) and one emit call instead of moving a projectile. All
   `EmitDelay` = 0; the travel is implied by speed lines (100-425 studs/s, Drag 14) and one moving card.
2. Add **one physically moving element** (decal card, 30 studs in 0.3 s, fading the whole way) so the eye gets a
   direction. Without it the burst reads as an explosion, not a line.
3. Leave a **residue that outlives the burst 20:1** (4 s vs 0.2 s) when the area matters for gameplay. Make it
   thin (under 1 stud), neon, 0.2 transparent.
4. **Overlap repeated meshes**: footprint 5-6 studs on a 4-stud pitch, random yaw, random thickness, a double on
   every third step.
5. **Flash each spawned mesh white for 0.3 s** with a +0.1 stud neon shell instead of a Highlight.
6. **Three gravity tiers** for debris (-1, -10 to -16, -100 to -190) and three size tiers (0.3, 0.5-1, 3-5).
7. **Hot core is lighter and less saturated** (cyan flash, Brightness 15, 0.1 s) than the body (blue, Brightness
   2-5, 0.5-1 s). Tiny sprites may go to Brightness 25-30; large ones stay under 6.
8. Keep smoke **mostly transparent** (peak opacity 0.03-0.4) when something important sits under it.
9. Shake once, at t=0, for the length of the visible travel (0.2 s, Intensity 35, Range 50). No light, no post.
10. Aim emitters by **tilting the host part** (Mist parts at -7 to -75 deg), not by editing each emitter.

### Flaws / anti-patterns

- **Frame-rate dependent run speed**: bare `task.wait()` per step. Use a fixed step or a time-based loop.
- **Duplicate fade**: plates are faded at 4.0 s (0.5 s) and again at 5.0 s (1 s). The second is dead code, and the
  plates then sit invisible until 8 s. One fade and a destroy at 4.6 s would do.
- **Beams pop in at full width** although they carry start-width/tween attributes meant for a grow-in. A 0.1 s
  width tween from 0 would remove the hard first frame.
- **Beam Brightness 0.05** makes the 62-stud fan almost invisible; either it is deliberate subtlety or a leftover.
  Several emitters also sit at transparency 0.95-0.98 (`2P_RSmoke1`, `DustUp`, `Slashes`, `LinesUp`, `SlashArc` on
  BigSlash): ~30 particles of cost for almost no pixels.
- **~75 emitters and ~900 particles in one frame** for a spammable move, with no distance check (`CanPlayEffect`
  is not called here; only the shake is range-gated).
- Unused `Random`, `RunService` and service lookups at the top; the plate table is captured by two closures.
- Emitter names are editor leftovers (`_10`, `__10`, `fiash1`, `morespsecs`, `Debree`), which makes the stack hard
  to maintain. Name by role.

## Gaps

- `DontColor` / `AltColor` are CollectionService tags in the recolour helper, but the extract only shows
  attributes of similar names (`@DontColor`, `@recolorable`). Whether the tags are also present is not in the dump,
  so which layers keep their authored colour under a variant is unknown.
- Dump positions for this module are rounded to 1 stud; the part offsets in section 5 are +-0.5 stud.
- The sound has no stored Volume/PlaybackSpeed/roll-off overrides in the extract (engine defaults assumed).
- The shaker's fade-out time is set inside the camera shaker library, not passed by the caller; not read.
