# CeroMetralleta

**What the player sees.** The world inside a 105-stud radius turns into a dark, tinted void (map parts fade out, terrain darkens, a 215-stud dome closes overhead) while ten small energy orbs fan out in front of the caster; after a 2.4 s build-up the orbs are replaced by a wall of rapid-fire beams, one every 0.08 s from random points in a 50 x 23 stud window, with the screen strobing and the FOV creeping from 85 to 100 until the status ends. Then everything is restored in 0.4-0.5 s.

**Category.** Beam barrage + environment/screen takeover (ultimate-style). Caster-anchored, sustained while a status is present.

**Size.** Script 330 lines, 181 instances: 114 ParticleEmitters, 4 mesh layers (2 SpecialMesh+Decal, 2 MeshPart), 2 large dome meshes, 4 Beams (never enabled), 1 PointLight, 2 Sounds. The beams themselves come from another effect (the single-beam module, called through the dispatcher).

**Arguments.** `StartCF` (aim origin CFrame), `ReiatsuColor` (the caster's energy colour; all VFX are recoloured to it), `Character`, dispatcher handle. Culled entirely if the local character (or camera, when there is no character) is more than 450 studs from `StartCF`. "Near" = within 103 studs: only near viewers get the dome and the screen grading.

Derived colours: `dark` = colour lerped 85% to black (void colour); `tint` = colour lerped 50% to white; `beamColour` = colour with HSV value capped at 0.7.

---

## Timeline

Single entry point. t in seconds from Fire.

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Terrain material colours saved (21 materials) and stepped toward `dark` | 6 steps x 21 materials, one frame per material: ~126 frames, about 2.1 s at 60 fps |
| 0.00 | Every map part within 105 studs of the origin (2.9 studs below `StartCF`): original Material/Color/Transparency saved, Material set to Neon, tween 0.5 s (default Quad Out) to Transparency 1 + Color `dark`. Child Decals/Textures tween to Transparency 1 in 0.5 s | all viewers within 450 studs |
| 0.00 | Near only: `BlackSphere` (206-stud sphere, invisible) placed at origin; its emitter's ShapePartial tweened 0 -> 1 over 0.8 s | emitter Rate 400, life 1 s, sprite size 0 -> 51.8 (17%) -> 51.8 (86%) -> 0, Sphere surface shape, VelocityPerpendicular, locked, ZOffset -6, colour `dark`, transparency 0.01 |
| 0.50 | Near only: ColorCorrection added; tween 1.0 s to Contrast 0.8, Saturation -0.2, Brightness 0.5, TintColor `tint` | |
| 0.80 | Near only: `NewInversion` dome mesh (215 studs, Neon, colour `dark`) fades Transparency 1 -> 0 in 0.2 s | |
| 0.90 | Sphere emitter disabled; 1.00 particles cleared | handover from sprite dome to mesh dome |
| 1.00 | Near only: workspace attribute set and the lighting manager refreshed (dark ambient preset) | |
| 1.00 | Aim origin starts following the caster every Heartbeat (root CFrame, 2 studs forward) | |
| 1.00 | `Glint` on the right-hand weapon blade | 1 sprite, tex 1084970835, 0.5 s, size 7.9 -> 0, RotSpeed +-500, Brightness 3, LE 1 |
| 1.00-1.32 | 10 orbs (`MetralletaPart`) spawned every 0.035 s | each gets a random slot: X -12..12, Y -1..3, Z -7..-10 (ahead). Spawns 15 studs out along the origin->slot ray, then eases to the slot at `alpha = dt * 3` per frame |
| 1.035, 1.105, ... | `metralletasummon` 108367348851279 on every 2nd orb (5 plays, 0.07 s apart), parented to the orb | |
| 1.35-2.20 | Hold 0.85 s; orbs settle and track the caster | |
| 2.20 | Origin stops following. `OrbFlashEffect` at the root | 25 flares, tex 11037778996, life 0.4-1.3 s, speed 136-181, drag 7.35, size 22.5 -> 0 by 7% of life, Brightness 88, LE -5, VelocityParallel |
| ~2.28 | (5 frames later) camera FOV tween to 85 over 0.4 s | |
| ~2.43 | Orbs destroyed. `MetralletaEffect` cloned to the root (continuous emitters: muzzle `Barrage` plane 60 x 24.7 studs + `motion` streaks). Follow connection disconnected | |
| 2.43 -> end | **Fire loop every 0.08 s** while the caster has status `MetralletaActive`: ColorCorrection Brightness alternates 0.8 / 0.5; `rightgunsfx_fire` 72276855628698 (vol 0.82, reverb decay 0.25 s, wet -6 dB) at the origin; one beam at origin x (X -25..25, Y -3..20, Z 0) | beam: width 15, length 80, hold 0.08 s, fade-out 0.12 s, fade-in speed x2.5, idle pulse speed x3, beam particles off, colour `beamColour` |
| every 2nd shot (0.16 s) | `MetralletaGunEffect` at the beam CFrame: 4 mesh layers + ~95 emitters + PointLight (Range 9) tweened to Brightness 0 / Range 0 over 0.5 s | clone destroyed after 4 s |
| ~2.68 | FOV tween 85 -> 100 over 4 s; Contrast 0.8 -> 2.4 over 4 s | |
| ~5.43 | Screen fade UI effect, white, args (false, 1, white, 0.9, 0.1) | 3 s after the loop starts |
| end (status removed) | FOV -> 70 in 0.4 s. ColorCorrection -> neutral in 0.4 s, destroyed at 0.4 s. Dome mesh Transparency -> 1 in 0.5 s. Lighting attribute cleared and lighting refreshed. `MetralletaEffect` emitters and lights disabled, its beams faded 0.45 s, destroyed at 3 s. Parts: Material restored at once, Color/Transparency tweened back 0.5 s. Decals back in 0.5 s. Terrain colours restored at once | |

**Total.** 2.43 s build-up + sustained phase (server-controlled; the FOV/contrast ramp and the white fade imply a design length of ~3-4.3 s) + 0.5 s restore, residue cleaned 3-4 s later. Roughly 6-7 s.

Build-up structure: 0.8 s world closes, 0.35 s orbs appear, 0.85 s hold, 0.23 s flash and FOV punch, then fire. Each stage starts as the previous one finishes, so there is always exactly one thing changing.

---

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| ColorCorrection grade (near only) | from t=0.5 over 1 s: Contrast +0.8, Saturation -0.2, Brightness +0.5, tint 50% colour / 50% white | Starts when the map has finished fading (0.5 s) so the grade lands on the void, not on the normal map. High brightness + contrast on a nearly black scene keeps the character and VFX readable while the background stays dark |
| Lighting preset | workspace attribute switches the lighting manager to a black-ambient preset | Removes sky/ambient colour so the dome reads as a sealed space |
| FOV punch | -> 85 in 0.4 s at ~2.28 s (0.15 s before first shot) | +15 deg (from an assumed 70) widens the view right before a 50-stud-wide barrage appears so all muzzle points fit on screen |
| FOV creep | 85 -> 100 over 4 s | Slow escalation over the sustained phase instead of repeated shakes; a continuous change the player feels but cannot pin to one shot |
| Contrast creep | 0.8 -> 2.4 over 4 s | Same idea: image gets harsher as the barrage continues, peaks at the planned end |
| Brightness strobe | alternates 0.8 and 0.5 each shot (period 0.16 s, 6.25 Hz) | A per-shot flash without creating objects: one property write per 0.08 s |
| White screen fade | at +3 s of firing | Finisher cue near the end of the creep (exact fade semantics not in the extract) |
| PointLight per gun effect | Range 9, recoloured, to 0 over 0.5 s, 6.25 per second | Local muzzle light; small range because up to ~3 overlap at once |
| Restore | FOV 70 and neutral grade in 0.4 s | Fast release: the takeover ends as one beat |

No camera shake anywhere in this module: at 12.5 shots/s a shake per shot would be noise, so screen energy is carried by FOV, contrast and the strobe (inferred).

---

## Mesh VFX

### World takeover

| Layer | Instance | Size | Behaviour | Why |
|---|---|---|---|---|
| Sprite dome | `BlackSphere`, emitter tex 98430749285981 | 206-stud sphere; 400 sprites/s, each 51.8 studs, 1 s life | ShapePartial 0 -> 1 in 0.8 s: the covered part of the sphere surface grows from one pole to the full sphere. Disabled at 0.9, cleared at 1.0 | A mesh can only fade in; a surface emitter with animated ShapePartial gives a *closing* dome built from tiles. ~400 live sprites for 1 s only |
| Solid dome | `NewInversion`, mesh 15288629614, Neon | 215 studs (4% larger than the sprite sphere) | Transparency 1 -> 0 in 0.2 s at 0.8 s, colour `dark`; 1 -> in 0.5 s at the end | Takes over from the sprites once closed: one draw instead of 400 particles for the sustained phase. Slightly larger so it sits behind the sprites during the 0.2 s crossfade |

Radius logic: map parts are collected in a 105-stud radius, the domes are 103-107 studs in radius, and "near" is 103 studs: everything inside the dome is voided, and only viewers inside it get graded.

Unused children: `BlackSphere_old` (ForceField version of the sprite dome) and `JailContainer` (215-stud ForceField mesh 5697933202, texture 2930247814).

### Per-shot muzzle meshes (`MetralletaGunEffect`, every 2nd shot)

All four stretch forward along the shot direction. Positions are distance ahead of the model root (the muzzle point).

| Layer | Mesh / texture | Start size -> End size | Ahead: start -> end | Rotation | Duration (Cubic Out) | Transparency |
|---|---|---|---|---|---|---|
| `ehe7` | SpecialMesh 8501563708 + decal 102387714002516 (Top face, HDR colour x2.18) | 9.4 x 3.7 x 3.9 -> 43.4 x 10.0 x 11.5 | 3.7 -> 27.6 | 180 deg roll flip | 0.25 s | part hidden; decal 0 -> 1 |
| `ehe5` | same mesh + decal 127876512394561 (HDR x1.39) | 6.2 x 5.2 x 5.5 -> 40.9 x 18.1 x 19.2 | 8.9 -> 31.1 | pitch -40 -> -20, flip | 0.30 s | decal 0 -> 1 |
| `ehe3` | MeshPart 5922911630, Neon | 1.9 x 13.2 x 1.8 -> 18.4 x 49.8 x 18.5 | 13.1 -> 31.3 | 60 deg twist about the long axis | 0.40 s | 0 -> 1 |
| `ehe2` | MeshPart 4681227436, Neon, double-sided | 10.3 x 6.6 x 10.3 -> 20.5 x 73.7 x 20.8 | 10.0 -> 27.6 (3.9 above) | 85 deg twist | 0.28 s | 0 -> 1 |

Why these numbers:
- **Length grows 4-11x, width 2-10x, and the centre moves 18-24 studs forward.** Start poses are short and close to the muzzle; end poses are 40-74 studs long. With Cubic Out, ~90% of the stretch happens in the first third (0.08-0.13 s), which equals the 0.08 s shot interval. Each shot visibly "throws" a cone forward, then the cone hangs and fades.
- **Staggered durations 0.25 / 0.28 / 0.30 / 0.40 s** so the four layers do not vanish on the same frame.
- **Twist of 60-180 deg during the stretch** scrolls the texture/mesh ridges around the axis, giving spin without a flipbook.
- **Two textured decal cones (HDR x1.4-2.2) + two plain Neon meshes**: decals carry streak detail and bloom, Neon meshes give a solid silhouette.
- End length 50-74 studs against a beam length of 80: the muzzle cone covers the first 60-90% of the beam, hiding the beam's plain start.

---

## Particle stack

All emitters, parts, lights and decals are recoloured to the caster colour by a shared recolour helper (flat colour unless an emitter opts into light/dark/gradient variants), so the authored blues (#2f82ff, #194fff, #4687ff) are placeholders. Authored greys and whites become the colour too.

### Orbs (`MetralletaPart`, x10, 1.0-2.43 s): continuous emitters on a 0.5-stud ForceField ball

| Emitter | Texture | Rate | Life (s) | Size | Brightness / LE | Role |
|---|---|---|---|---|---|---|
| `Color` | 13712002536 (4x4) | 150 | 0.13-0.25 | 2.3 -> 0.06 | 25 / 0, ZOffset 1 | shrinking swirl, VelocityPerpendicular |
| `inner` | 15587772886 | default | 0.32 | 3.4 -> 0 | 50 / 1, RotSpeed 180 | hot core |
| `waves` | 16718731802 (4x4) | default | 0.23 | 0 -> 1 | 25 / 1 | small ripple |
| `GlowDark`, `GlowMiddle` | 16879789169 | 25 | 0.375 | 1.15 / 0.6 | 5 / 0 and 1 | soft glow, one normal one additive |

Core at Brightness 50 with a 3.4 -> 0 shrink: each orb reads as a point that keeps collapsing inward (charging), small enough (1-3 studs) that ten of them do not merge.

### Orb flash (2.20 s)

One emitter, 25 flares (see timeline). Size snaps from 22.5 to 0 within 7% of life while speed 136-181 with drag 7.35 throws them ~20 studs: a 2-3 frame wide star that marks "charge complete".

### Sustained muzzle wall (`MetralletaEffect.Barrage`, 60 x 24.7 stud plane, continuous)

16 emitters left enabled at low rates, spawning at random points of the plane, lifetimes **0.025-0.3 s**:

| Emitter | Texture | Rate /s | Life (s) | Size | Speed | Brightness / LE |
|---|---|---|---|---|---|---|
| streak pair (black + light) | 97073167273125 (2x2) | 18 each | 0.025-0.036 | 8.9 | 403, VelocityParallel | 5 |
| `Specs3` | 15443407801 (4x4) | 87 | 0.2-0.33 | 0 -> 1.2 -> 0 | 45-308, drag 15 | 25, ZOffset 2 |
| `shards` | 16028031917 (2x2) | 25 | 0.07 | 4.8 | 215-358 | 15, LE -1 |
| `small imp` | 16028033353 (4x4) | 25 | 0.1 | 0 -> 12.2 | 0 | 25 |
| `impacts` x2 | 89897555476931, 16028030795 | 25 / 18 | 0.1 / 0.3 | 0 -> 6.7 / 9.0 | 0 | 7.5 / 1.8, LE 1 |
| `new` | 14939824438 (4x4) | 35 | 0.1 | 1.3 -> 6.0 | 0 | 5, LE 1 |
| `Black25` | 15941193829 | 15 | 0.058 | 1.3 -> 12.9 | 279, drag 11 | 0, ZOffset -2.9 |
| `Rings` | 9118752864 | 15 | 0.05-0.1 | 0 -> 7.8 | ~0 | LE 1 |
| `Impact10`, `Impact61` x2, `Lines`, `Normal` x2 | 16880045313, 115257157082446, 135767287933837, 16302016117, 16803096443, 16803119404 | 4-5 | 0.04-0.25 | 8.6-17 | 0 or 416 | 5-18, LE -0.5 to -1 |

Total ~330 particles/s, but with lifetimes of 2-18 frames only ~25-30 are alive at once. This is a random flicker of muzzle flashes across the whole firing window that fills the gaps between the scripted shots (12.5/s) and hides their regular rhythm.

`motion` (on the caster): streak emitter tex 9660685442, Rate 300, life 0.02-0.07 s, speed 67-360, drag 7, Squash -0.15 -> 3, LE -1.25: dark speed lines pushed backward from the body (recoil cue). Two more emitters there have Rate 0 and are never emitted.

### Per-shot gun effect (`MetralletaGunEffect`, ~95 emitters, burst via attributes, every 0.16 s)

| Role | Emitters | Textures (examples) | Count | Life (s) | Size | Speed / drag | Brightness / LE |
|---|---|---|---|---|---|---|---|
| Core flash | `Flash` | 14850810949 | 1 | 0.1 | 0 -> 45.6 (11%) -> 0 | 17 | **200** |
| Muzzle frames | `b` group: `7`, `5`, `Impact11`, 2 unnamed | 72744244926823, 115756926561961, 16892049507, 130942317737223, 70376287099078 | 1-5 | 0.01-0.25 | 14-29 -> 0 | 0 | 4-15; two spin at 3000 deg/s |
| Forward shards | `Shard` x8, `8`, `3`, `1` | 17184193319, 15008391648, 18458330411, 16281732630, 112998922423290, 111645198326084 | 1-10 | 0.06-0.15 | 0 -> 10-21 (20%) -> 0 | 80-300, drag 0-10 | 0.25-15 |
| Directional streak pair | `1` x2 | 16177800441 | 16.5 each | 0.1 | 10.1 and 25.3 | 228 with accel +1264; 569 with accel -3160; drag 15 | LE 0.45 / 1, transparency 0.84-0.95 |
| Colour discs | `ColorChange` x12, `Splash2` | 18143597709, 70574682513107, 79011503859879, 75499158209761, 138949781338061, 135535427438365, 95444149177305, 115277291970389, 16030531648, 14355738489, 14045123768, 17077942641 | 1-6 | 0.06-0.44 | 11-42 | ~0, VelocityPerpendicular | 2-25, LE 0.25-1 |
| Shock rings | `shock` x9, `impact` x3, `Shockwaves`, `ShockwaveRin1`, `ExtraShockwaves`, `Roar`, `ring` x4 | 95143770508905, 70839003017395, 126755071876766, 87860081484419, 74406026456360, 140362134524123, 91317851614358, 15845863724, 16911920502, 12738486019, 10039693328, 10859315454, 11037291253 | 1-3 | 0.05-1.6 | 0 -> 17-41 | ~0 | 0.25-2.5, LE 1; two black |
| Impact pop | `impact` x2 | 110121077668891, 117030977127874 | 2 | 0.048 | 0 -> 15.6-17.1 (90%) -> 1.6 | 0.5 | 12.5, LE -2 |
| Wind | `wind` x6, `Wind`, `Wind Gust` x2, `windShock` x2, `windCrescent1/2`, `windimpact4` x2, `Seperate`, `Shock` | 95752524558827, 111453160791180, 94660750010418, 85563186076856, 70469934965682, 17248900410, 15602224467, 10196107097, 16626463153, 13388646818, 12388380491, 14897910514, 11137114186 | 1-15 | 0.04-2.9 | 0 -> 11-39 | 0-162, drag 4-15 | <=0.5, LE 1, transparency floor 0.6-0.95 |
| Smoke / dust | `Smoke` x2, `smoke` x2, `Dust1`, `Dust2`, `Dust` | 110483131566684, 91230378159183, 74149687949243, 7216855238, 15612970009 | 2-18 | 0.2-1.4 | 4-40 | 14-151, drag 4-19 | 0-0.005, transparency floor 0.35-0.95 |
| Hot sparks | `FlutterSparks`, `ForwardsSpark`, `spark1`, `shimmer`, `Sparks` x3 | 12486978769, 134531274, 14703705841, 12398274584, 73182990442487, 16880037488, 137638481942283 | 3-25 | 0.03-1.0 | 0.5-22 | 17-115; gravity -47 to -114 | **150** (four of them), LE 0.75-1 |

Structure per shot: a 6-frame flash at Brightness 200 (size 45), forward shards for 4-9 frames at 80-300 studs/s, colour discs 0.1-0.4 s, faint wind and smoke up to 1-3 s. One `Sparks` emitter (speed 186-549, gravity -4957) has no EmitCount and is never fired.

The pair `1` shows a useful trick: same texture, one copy fast with strong negative acceleration (569 studs/s, -3160), one slow with positive acceleration (228, +1264), both 0.1 s. They cross during their lifetime, producing a stretch-and-snap streak along the barrel.

---

## Beams / trails

- `MetralletaEffect` holds four Beams (textures 16001866725 and 16001877312, Width 8 -> 35 and 8.2 -> 49, TextureSpeed 2, LE 1, transparency 1 -> 0.55 -> 1) forming two side streak fans 25 studs long. They are authored `Enabled = false` and nothing enables them; the script only fades their transparency at the end. They do not render.
- The shot beams are produced by the single-beam effect module, called once per shot with: width 15, length 80, hold 0.08 s, fade-out 0.12 s, fade-in 2.5x faster than default (0.2 / 2.5 = 0.08 s), idle width pulse 3x faster, its own particle groups disabled except the first. Each beam therefore lives ~0.28 s, so 3-4 beams overlap at any time at 12.5 shots/s.
- No Trails.

---

## Sound

| Sound | Id | When | Notes |
|---|---|---|---|
| `metralletasummon` | 108367348851279 | on orbs 2, 4, 6, 8, 10 (0.07 s apart from 1.035 s) | parented to the orb, so the five plays are spread left-right across 24 studs |
| `rightgunsfx_fire` | 72276855628698 | every shot, 12.5 per second | Volume 0.82, ReverbSoundEffect decay 0.25 s, wet -6 dB; played at the fixed origin |

Halving the orb sound (5 plays for 10 orbs) avoids phasing of an identical sample at 35 ms spacing. No pitch randomisation on the fire sound (see Flaws).

---

## Scripting technique

**Environment takeover with save/restore.** Collect map parts with a spatial query (include-filter on the map folder), store original values in dictionaries keyed by instance, force a single look (Neon + dark colour + transparent), and restore from the dictionaries at the end, checking the instance still exists. Terrain is handled through per-material colours.

```lua
--!strict
local TweenService = game:GetService("TweenService")

type Saved = { Material: Enum.Material, Color: Color3, Transparency: number }

local function voidOut(center: Vector3, radius: number, mapRoot: Instance, voidColor: Color3, seconds: number)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { mapRoot }

	local saved: { [BasePart]: Saved } = {}
	local info = TweenInfo.new(seconds)
	for _, part in workspace:GetPartBoundsInRadius(center, radius, params) do
		saved[part] = { Material = part.Material, Color = part.Color, Transparency = part.Transparency }
		part.Material = Enum.Material.Neon -- unlit, so the fade is a clean colour wipe
		TweenService:Create(part, info, { Transparency = 1, Color = voidColor }):Play()
	end

	return function() -- restore; always call it, even on error
		for part, original in saved do
			if part.Parent then
				part.Material = original.Material
				TweenService:Create(part, info, { Color = original.Color, Transparency = original.Transparency }):Play()
			end
		end
	end
end
```

Call the returned function from a `task.spawn` wrapped in `pcall`/`xpcall` cleanup so a mid-effect error cannot leave the map invisible (the studied module has no such guard).

**Closing dome from a surface emitter.** Sphere-surface emitter, `LockedToPart`, `VelocityPerpendicular`, emission direction inward, big sprites, then tween `ShapePartial` 0 -> 1 and swap to a mesh.

**Lagging followers.** Each orb stores a local offset; every Heartbeat its CFrame is lerped toward `origin * offset` with `alpha = dt * 3`. That is exponential smoothing with a ~0.33 s time constant: orbs trail behind when the caster moves and settle in ~1 s. Frame-rate independent form:

```lua
local function follow(part: BasePart, target: CFrame, dt: number, rate: number)
	local alpha = 1 - math.exp(-rate * dt) -- rate 3 ~ the studied feel; never exceeds 1
	part.CFrame = part.CFrame:Lerp(target, alpha)
end
```

Spawn pose: on the ray from the origin to the slot, 15 studs out, so every orb appears beyond its slot and slides back in toward the caster.

**Status-driven sustain loop.** The fire loop runs while the character carries a status marker; the server ends the move by removing it. Per iteration: pick a random muzzle CFrame in a rectangle, fire the cheap beam every time and the expensive burst model every second time.

```lua
local function barrage(origin: CFrame, isActive: () -> boolean, fireBeam: (CFrame) -> (), fireMuzzle: (CFrame) -> ())
	local rng = Random.new()
	local heavy = false
	while isActive() do
		heavy = not heavy
		local muzzle = origin * CFrame.new(rng:NextNumber(-25, 25), rng:NextNumber(-3, 20), 0)
		fireBeam(muzzle)
		if heavy then
			fireMuzzle(muzzle) -- ~95 emitters + 4 meshes: half rate keeps the budget
		end
		task.wait(0.08)
	end
end
```

**Colour pipeline.** One caster colour drives everything: `dark` (85% black) for the void, `tint` (50% white) for grading, value capped at 0.7 for beams so very bright colours do not blow out against the dark dome, and the recolour helper for all particles.

**Culling tiers.** > 450 studs: nothing. 103-450: map fade, orbs, beams, FOV changes. <= 103: plus dome, grading, lighting preset.

---

## Why it works / what to steal

1. **Remove the world before the big attack.** Fading map parts to a dark Neon void in 0.5 s and closing a dome in 0.8 s gives total value contrast for free: every later particle is bright on dark.
2. **One change at a time in the build-up**: map fade (0-0.5), grade (0.5-1.5), dome close (0-1.0), orbs (1.0-1.35), hold (0.85), flash (2.2), FOV punch (2.28), fire (2.43).
3. **Hold 0.85 s after the last orb**: about 35% of the build-up is stillness. That pause is what makes the first shot hit.
4. **Sustain with ramps, not repeats.** FOV 85 -> 100 and Contrast 0.8 -> 2.4 over 4 s plus a 6.25 Hz brightness strobe. No shake at 12.5 shots/s.
5. **Split cheap and expensive per-shot work**: beam + sound every 0.08 s, full muzzle model every 0.16 s, ambient flicker emitters with 2-18 frame lifetimes to fill the rest.
6. **Randomise the muzzle point in a wide rectangle** (50 x 23 studs) around a fixed origin: reads as many guns; ten orbs explain where the shots come from.
7. **Muzzle meshes: stretch forward 4-11x with Cubic Out in 0.25-0.4 s**, moving the centre 18-24 studs, with a twist. Stagger durations by 0.03-0.1 s.
8. **Peak brightness hierarchy**: flash 200 (0.1 s) > sparks 150 > orb core 50 > discs 10-25 > wind <= 0.5. Shortest life gets the highest brightness.
9. **Sprite dome -> mesh dome handover**: animated ShapePartial for the motion, a single mesh for the hold.
10. **Derive every colour from one input** with fixed lerps (85% black, 50% white, value cap 0.7).

## Flaws / anti-patterns

- **No failure safety.** The map, terrain colours, lighting attribute, FOV and ColorCorrection are mutated and only restored at the bottom of one long yielding function. An error (e.g. caster character removed while the Heartbeat handler indexes its root part) leaves the map transparent and Neon for that client. Use a restore closure and guarded cleanup.
- **Not re-entrant.** Two casters with overlapping radii: the second saves already-voided values as "original" and restores to the void. Terrain colours have the same problem. Needs a shared reference-counted manager.
- **Tier mismatch.** Viewers 103-450 studs away get the map fade and FOV 85/100 but no dome or grading; FOV is forced back to a hard-coded 70 regardless of the player's setting.
- **Terrain fade takes ~2.1 s and is frame-rate dependent** (one yield per material per step) while parts fade in 0.5 s; the restore is instant. A single 0.5 s loop over all materials per frame would match.
- **Dead content**: 4 Beams never enabled, 3 emitters with no count/Rate 0, `BlackSphere_old`, `JailContainer`, a Highlight with both transparencies at 1.
- **Dome mesh never destroyed** after its fade-out (one 215-stud part leaks per cast for near viewers).
- **Load**: a ~95-emitter model cloned 6.25 times per second and kept 4 s means ~25 live clones (~2,400 emitter instances) although no particle in it lives beyond 2.9 s and most under 0.5 s. A 1.5 s lifetime or a pooled model would cut this by more than half.
- **Fire sound has no pitch/volume variation** at 12.5 plays per second: audible machine-gun repetition. Randomise speed +-5-8%.
- Orb follow uses `alpha = dt * 3` (not clamped, frame-rate dependent); five bare frame waits are used as a timer (~0.083 s at 60 fps, 0.17 s at 30 fps).

## Gaps

- The screen-fade UI function and the meaning of its arguments (false, 1, white, 0.9, 0.1) are not in the extracted scripts.
- The lighting manager's variables set under the void preset were not traced to named Lighting properties (values seen: black, grey 80, 25, 3, 0.4, 0).
- Tags (e.g. an opt-out tag for recolouring) and the light/dark/gradient attributes are not visible in the dump for most emitters, so which emitters keep their authored colour (the red/orange sparks) is unknown.
- Actual sustained duration is server-side (status lifetime); 3-4.3 s is inferred from the 3 s fade delay and the 4 s ramps.
- The camera's base FOV (assumed 70 from the restore value).
