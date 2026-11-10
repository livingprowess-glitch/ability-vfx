# HollowCutterFX

## 1. What the player sees

The caster pops a burst of spinning wind rings and ground smoke, flashes white, swings a wide slash arc that throws
a cutting projectile, and the projectile ends in a cross-shaped burst of rings and streaks. Every coloured layer is
tinted at runtime with one colour passed by the server. Category: **projectile** (with a slash launch and an
explosion on impact).

The authored colour is red (#ff1b1b family) on a grey/white wind base, but the script overwrites it, so treat red as
a placeholder.

## 2. Timeline

Args: `p.string` (`"Start" | "Highlight" | "Slash" | "Explode"`), `p.model` (the caster model; its pivot is used),
`p.color` (Color3 applied to everything recolourable), `p.projectile` (only for `Explode`: the live projectile
instance). The four stages are sent as four separate calls, so the gaps between them are owned by the server and the
animation, not by this module.

| Stage | t (s, from that call) | What fires | Values |
|---|---|---|---|
| Start | 0 | Clone `StartModel`, pivot to caster pivot, parent to `workspace.Debris` | destroyed at 4.0 |
| Start | 0 | Recolour every descendant, then emit all particles | about 55 emitters, all without delay |
| Start | 0 | Fire the Start/End mesh tween for each child model | 6 meshes: 0.3, 0.45, 0.5, 0.6, 0.7, 0.85 s |
| Start | 0.85 | Last mesh gone. Longest particle (wind sheet) ends about 3.06 | |
| Highlight | 0 | Clone `Highlight` on the caster at transparency 1, enable | white fill and outline |
| Highlight | 0 to 0.2 | Tween in | Fill and Outline 1 -> 0.25 |
| Highlight | 0.2 to 0.35 | Hold | 0.15 s at peak |
| Highlight | 0.35 to 0.55 | Tween out | -> 1 over 0.2 s; destroyed at 0.75 |
| Slash | 0 | Clone `SlashEffect` part at caster pivot, recolour, emit | about 80 emitters, lifetimes 0.02-1.2 s; destroyed at 4.0 |
| Explode | 0 | On the live projectile: disable every ParticleEmitter and PointLight; tween every Beam's Width0 and Width1 to 0 | 0.2 s |
| Explode | 0 | Clone `Explosion` at projectile pivot moved 2 studs forward, recolour, emit | 27 emitters, lifetimes 0.07-1.0 s; destroyed at 5.0 |
| Explode | 0 | Sound `big explosion` parented to the explosion part | id 7157159568, Volume 1 |
| Explode | 0 | Screen shake at the explosion position | Duration 0.25, Intensity 45, Range 45 |

Total visible length per stage: Start about 1.2 s (tail to 3 s), Highlight 0.55 s, Slash about 0.5 s (tail 1.2 s),
Explode about 0.55 s (one ring to 1.0 s).

## 3. Camera, screen and lighting

| Element | Numbers | Why at that moment |
|---|---|---|
| Highlight | white, 0.2 s in, 0.15 s hold, 0.2 s out, peak transparency 0.25, instance life 0.75 s | It is its own stage, so the server can place it exactly on the wind-up pose. White (not the skill colour) reads as a flash on any character palette. 0.55 s total is long enough to register as a tell and short enough not to hide the swing. Compare the sibling sword skill that uses 0.25 in / 0 hold / 0.2 out: adding the 0.15 s hold makes this one read as "charged". |
| Screen shake (Explode only) | Duration 0.25 s, Intensity 45, Range 45 studs, centred on the explosion | Only the impact shakes, not the launch. The shake is gated by distance from the explosion, so the caster feels it only if the projectile died within 45 studs of them. Shorter than the melee skill's 0.35 s because the explosion is remote. |
| PointLights on the projectile | disabled on Explode | The glow must die on the same frame the explosion sprite appears or the projectile reads as still alive. |

No FOV, blur or colour correction.

## 4. Mesh VFX

`StartModel` only. Offsets are relative to the model's primary part (the pivot, at the caster's pivot); the floor is
about `up -2.6`. Each layer is a Model holding `Start` and `End` parts and is driven by the Start/End tween helper:
size, CFrame and transparency tween to the End part over `Duration` with `Part_TweenParams`.

| Layer | Mesh / texture | Start -> End size | Start -> End position, rotation | Dur, easing | Transparency | Read and why |
|---|---|---|---|---|---|---|
| `Circle` | mesh 750305703, Neon #d1d1d1 | (3.12, 2.33, 3.12) -> (22.85, 0.3, 22.85) | up +0.95 -> -2.45 | 0.3 s, Quint Out | 0.8 -> 1 | A blob at chest height slams to the floor and flattens into a 23 stud disc (7.3x wider, 8x thinner). Quint Out puts most of the travel in the first 0.06 s: it is the impact frame of the pop. Shortest layer, so it leads. |
| `Wind` | mesh 4681227436 (wind ring), Neon white, double-sided | (2.78, 5.56, 2.78) -> (21.86, 6.49, 21.86) | up 0 -> -0.4, yaw 0 -> 175 | 0.45 s, Cubic Out | 0.85 -> 1 | Tall thin column opens into a wide ring at body height with half a turn of spin. Height stays about the same (5.6 -> 6.5) so only the radius reads. |
| `Wind2` | mesh 8501563708 + decal 9622368924 (Top face, HDR x1.18) | part (6.29, 2.22, 2.22) -> (4.43, 8.61, 8.61); mesh scale (0.21, 0.11, 0.11) -> (0.15, 0.43, 0.43) | up +4.3 -> -1.05, yaw -28 -> -113 | 0.5 s, part Cubic Out, mesh Sine Out, decal Cubic Out | decal 0.3 -> 1 | Starts 4.3 studs overhead and descends 5.4 studs while widening 3.9x: a textured cap dropping over the caster, which closes the silhouette from above. The only opaque-ish layer (0.3). |
| `Smth` | mesh 17700114556 with negative scale + decal 18560112342 (HDR x3.9), VertexColor 2 | part (0.32, 1.16, 0.32) -> (2.78, 0.53, 2.78); mesh scale (-0.02, -0.07, -0.02) -> (-0.07, -0.03, -0.07); mesh Offset y 7.83 -> 3.58 | part up -5.0 -> -6.8 (mesh Offset lifts the visible mesh back to about +2.8 -> -3.3) | 0.6 s, part Cubic Out, mesh Quad Out | 0.5 -> 1 | Negative mesh scale turns the mesh inside out so its inner faces render. Tall-narrow to short-wide while the Offset tween slides it 4.25 studs down: a sleeve of energy sinking into the floor. |
| `spin3` | mesh 4681227436, #acacac, Neon start / SmoothPlastic end | (8.62, 2.38, 8.35) -> (26.99, 8.62, 26.99) | up -1.66 -> +0.3, yaw -135 -> 90 | 0.7 s, Cubic Out | 0.8 -> 1 | The same ring mesh as `Wind` but starting 3x bigger, darker grey, and turning the other way round (135 degrees). Two copies of one mesh with different size, tint and spin read as two different layers. |
| `wind` | mesh 7430299023, Neon #a2a2a2, double-sided | (7.38, 2.96, 7.38) -> (24.55, 2.57, 24.55) | up -1.27 -> -1.61, yaw -90 -> 90 (180), upside down | 0.85 s, Cubic Out | 0.8 -> 1 | Low flat ring, 3.3x wider, half a turn. The longest layer and the lowest: the ground-level tail. |

Why this set works: six durations in an even ladder (0.3, 0.45, 0.5, 0.6, 0.7, 0.85 s) so one layer ends roughly
every 0.1 s. End diameters cluster at 22-27 studs, so the layers share one outer silhouette while their heights
differ (0.3, 2.6, 6.5, 8.6). Greys step from white through #d1 and #ac to #a2, which gives depth without colour.
Every start transparency except the decal cap is 0.8 or higher: Neon meshes at 0.8 read as air, at 0.3 they read as
plastic.

## 5. Particle stack

`N` = EmitCount, `life` in seconds, sizes in studs (start > peak > end), `LE` = LightEmission, `Br` = Brightness,
`Z` = ZOffset, `VPerp`/`VPar` = VelocityPerpendicular/VelocityParallel, `ts` = TimeScale. Colours are the authored
placeholders; at runtime every emitter without the `DontColor` tag or attribute is set to a flat `p.color`.

### Start (`StartModel.cutterpop`)

| Role | Where | Emitters | Texture ids | N | life | Speed / drag | Size | Look | Why |
|---|---|---|---|---|---|---|---|---|---|
| Ground wind sheets | attachment at up -2.65 | `wind` x8, `Wind` x3, `Wave` x2 | 74406026456360, 94660750010418, 95143770508905, 95752524558827, 83840274526878, 72558801694475, 85563186076856, 86412025622401, 72044701323550, 131121980015337, 73797719822860, 101256209538318, 94277320864505 | 1-3 | 0.16-3.06 | speed 0-5.7, drag 1-7 | 0 > 8.8-28.5 | VPerp, SpreadAngle 2-25, greys #1d to #b9, LE 1 or 0, start transparency 0.33-0.83 | Thirteen flat textures at slightly different tilts and sizes. They are the particle version of the mesh rings and match their 20-28 stud diameter. |
| Ground shock | same | `Shock` x2, `shockwave` x2, `Ring` | 111132678549767, 96081124815628, 134323380005873, 122878297110914 | 1-2 | 0.08-0.62 | `Shock` speed 18-67 at ts 0.55 | 0 > 10-26 | `Ring` white -> pink -> red -> dark red, Br 7, RotSpeed 183-427 | The coloured accent on the floor. One shock is additive and one is LE -0.5. |
| Soft colour glow | same | `Glow` x2 | 77024587778878 | 2 | 0.17 | 0 | 0 > 16.7 | transparency 0.85-0.9, one VPerp and one camera-facing | Same sprite flat on the floor and facing the camera: the tint is visible from above and from the side. |
| Rocks | same | `rock` | 104735312073174 | 3 | 0.25-1.15 | speed 4.5-104, drag 2.4, accel y -137 | 0 > 0.27 > 0 | #848174, LE -0.1 | Tiny, fast and heavy: debris without clutter. |
| Core flash | attachment at up -0.6 | `Impact156`, `Impact158`, `Impact183`, `Impact31`, `Impact180` x2, `Blurred Flare` | 15502029648, 14005262616, 463049245, 16892284280, 84282082245520, 103448482612468, 105427977618886 | 1-3 | 0.08-0.26 | about 0 | 0 > 9.5-11.2, and 19.4 > 1.1 | Br 5-15, LE 1, Z 3-4, several locked | Two families: sprites that grow from 0 (burst) and sprites that start at 18-19 studs and shrink to 1 in 0.08 s (implosion). Playing both on one frame gives a flash with a hard centre. |
| Body swirls | same | `2` x4, `Crescent15`, `Impact276`, `Rainbow3`, `Rainbow6` | 80290668404817, 114986045042624, 111847855362676, 10859315454, 17388366135, 12937922388, 85664013418740, 96288653875185 | 1-3 | 0.16-0.82 | speed 1-1.4, drag 8.6 | 0 > 9.5-18 | VPerp with SpreadAngle 360 (random planes), ts 0.67, start transparency 0.87 | Faint rings on random planes: a sphere of wind around the torso. |
| Smoke | attachment at up -2.26 | `Smoke` x6 | 132035136984347 | 2-8 | 0.3-2.0 | speed 2-146, drag 3-8, accel y -7 to -70 | 0.7-1.5 > 2.7-7.5 | #9d9d9d, LE -0.1, LightInfluence 0.1, ts 0.24-0.5, mixed billboard / VPar with Squash 0.5 / FacingCameraWorldUp | One texture, six emitters, each with a different speed band and orientation mode. Peak opacity is only 0.29 (transparency 0.706). |
| Centre winds | attachment at up -2.4, flipped | `winds` x8, `Glow` | 17409991165, 10859315454, 10149702982, 133650067075481, 88867995909352, 11037291253, 11820076505, 867619398 | 1-2 | 0.09-0.68 | speed 0-96 | 0 > 12-27.7 | VPerp, RotSpeed 0 to -844 | Fast spinning rings shot upward. |

### Slash (`SlashEffect`)

Three attachments at the part origin carry the slash plane as rotations: (20, -130, 77), (8.6, -167.6, 66.4) and
(0, 180, 155.5) degrees. A fourth, `Hit`, sits 7.63 studs forward rolled 22 degrees and holds the release burst.

| Role | Emitters | Texture ids | N | life | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| Slash arcs | `1`, `Slash1`, `Top` x5 | 12697203738, 111372328934818, 17202494311, 16216750064, 13780268621, 16734954586 | 1-5 | 0.02-0.29 | 4-6.5 > 9.5-12.8; one layer 0 > 36 | VPerp, one-shot 4x4 flipbooks, fixed `Rotation` (-200, -135, 70, 60, 45), RotSpeed up to 588, Br 2.5-25 | Same recipe as other slashes here: several single-particle flipbooks on a rolled attachment. The 36 stud layer at 0.57 transparency is a soft afterimage three times the size of the core. |
| Slash wind | `ParticleEmitter` x2, `spin sh`, `smooth`, `SW3x`, `SW3xx`, `xSW3`, `cresc`, `shock` x4, `transparent shock` | 18527700887, 136186507178613, 14850595833, 14902601560, 17409991165, 17440856011, 99188828191044, 126755071876766, 86909596823538, 140362134524123, 70839003017395, 9163249315 | 1-2.7 | 0.04-0.44 | 0 > 8.4-15.6 | VPerp, grey, drag up to 17, RotSpeed to -1016 | Third attachment is rolled 155 degrees: a second, flatter plane for the wind so it crosses the arc instead of hiding under it. |
| Release flash (`Hit`) | `Glow`, `Flash`, `Charge6`, `ChangeColor` x2, `Brother` x2, `Shockwave` x2 | 6679618752, 15292526242, 4728868369, 15606777441, 14506387041, 13603608421 (8x8), 16030531862, 15314587909 | 1-3 | 0.01-0.18 | 34.7 constant; 32.7 > 0; 22.6 > 0; 17.5 > 0 | Br 6-100, locked, one black LE -1 layer | A 33-35 stud flash that lives 0.04-0.08 s, i.e. 2-5 frames, with a black implosion ring inside it. This is the impact frame for the launch, placed 7.6 studs ahead where the projectile appears. |
| Release shock rings | `shock` x13, `shockwave` x2, `cresc`, `glow` | 95143770508905, 12911962998, 70839003017395, 126755071876766, 86909596823538, 140362134524123, 99188828191044, 114592278634521, 91317851614358, 79011503859879, 74406026456360, 87860081484419, 92949373282527, 70395408679231, 124692159307028, 97090591725724, 14045123768 | 1-2 | 0.03-0.54 | 0 > 6.6-22 | VPerp with SpreadAngle 360, mix of LE 1, LE -1 and black | Many 2-6 frame rings on random planes. |
| Release sprites | `ImpactFlare` x2, `ImpactFlare2` x2, `Impact61` x2, `hit`, `hit2`, `bighit`, `Color`, `FBImpact` | 15860138158, 15883550458, 135767287933837, 17090521281, 17300439900, 17281985565, 10213978205, 15370170613 | 1-6 | 0.02-0.34 | 0 > 10-11.8 > 0 | Br 15-55, VPar, `Impact61` speed 202-381 with life 0.02-0.04 | Star spikes plus needle streaks that cross 8 studs in one frame. |
| Lingering wind | `wind`, 4 unnamed sheets | 84105509644548, 90176417275683, 116915599907378, 86471699779147, 108696057039078 | 1-3 | 0.2-1.2 | 0 > 11.6-17.8 | start transparency 0.75-0.82 | The only part that outlives 0.5 s. |

### Explode (`Explosion`)

Two attachments rolled +45 and -45 degrees form an X; two more are unrotated.

| Role | Emitters | Texture ids | N | life | Speed / drag | Size | Look | Why |
|---|---|---|---|---|---|---|---|---|
| X streaks | `Slash` | 8030734851 | 15 | 0.2-0.5 | speed 0-100, drag 10 | 0 > 6.2 | VPar, Squash to 1.8, Br 4, Z 2 | Emitted from the -45 degree attachment so the streaks fly along a diagonal: the burst has a direction and reads as a cut. |
| Rings on the other diagonal | `1`, `1x`, `5`, `5x`, `6`, `Hit2` | 10149702982, 11820076505, 11037291253, 10859315454, 1021559161 | 1-6 | 0.08-1.0 | about 0 | 0 > 17-25.8 | VPerp, dark greys #2a to #7d at Br 15, RotSpeed 20-300 | Dark grey with Brightness 15 and LE 1 gives a ring that is bright but not white. |
| Flip rings | `RingFlip` x3, `RingsOut`, `RingOut`, `ShockFlip`, `ShockOut` x3, `ShockOutBlack`, `WindRings`, `WindOut` | 13793551259, 12431399262, 13220984848, 14361614741, 12863732477, 16028033353, 11707580805, 10385895727, 9790540820, 12885573099, 12999552602, 12208186192 | 1-11 | 0.05-0.55 | 0 | 0 > 7.6-20.5 | VPerp with SpreadAngle 360 and random rotation, 4x4 flipbooks | 60+ rings on random planes in total: a spherical burst built only from flat sprites. |
| Needles | `Stripes`, `Deflect` | 7246982406, 7270075281 | 15 / 20 | 0.09-0.15 and 0.4-0.93 | speed 54-119, drag 5-9 | 0 > 4.7 > 0; 3.8 > 0 | VPar | Two generations: `Stripes` is the 0.1 s flash, `Deflect` the 0.9 s scatter. |
| Flash in | `FlashIn`, `BlackIn`, `Flash` | 12577308698, 11198241185, 13977586999 | 1-2 | 0.07-0.1 | 0 | 16.5 > 0; 24.1 > 0 | shrinking | Shrinking sprites again: the eye is pulled to the centre on the first 4 frames. |

## 6. Beams, sound, scripting technique

**Beams/trails.** None are authored in this module. On `Explode` the module reaches into the projectile (owned by
another module) and tweens every Beam's `Width0` and `Width1` to 0 in 0.2 s while disabling its emitters and lights
at once. Emitters are disabled, not destroyed, so particles already in the air finish their lifetime and the
projectile fades instead of popping.

**Sound.** One sound, `big explosion` (id 7157159568, Volume 1), parented to the explosion part so it is positional.
Launch and slash sounds are not in this module (presumably played by the animation or the server).

**Scripting technique.**

- Stage-per-call. The server decides when each of the four stages happens; the module holds no waits at all. This is
  the cleanest sync model in this group: nothing can drift from the animation because nothing is timed here.
- Runtime recolour. A local function sets `Color` on every ParticleEmitter, Beam and Trail (as a flat
  ColorSequence) and on PointLights, skipping anything carrying a `DontColor` attribute or tag. One prefab serves
  every colour variant of the skill.
- Projectile shutdown, described above.
- Explosion placement: projectile pivot pushed 2 studs along its facing, so the burst sits on the surface it hit and
  not inside the projectile's centre.

```lua
-- Tint a prefab at runtime, with an opt-out for layers that must stay neutral (smoke, rocks, black rings).
local function tint(root: Instance, color: Color3)
	local sequence = ColorSequence.new(color)
	for _, item in root:GetDescendants() do
		if item:GetAttribute("KeepColor") or item:HasTag("KeepColor") then
			continue
		end
		if item:IsA("ParticleEmitter") or item:IsA("Beam") or item:IsA("Trail") then
			item.Color = sequence
		elseif item:IsA("Light") then
			item.Color = color
		end
	end
end

-- Retire a live projectile without popping it, then burst at the contact point.
local function explode(projectile: Model, burstPrefab: BasePart, color: Color3)
	for _, item in projectile:GetDescendants() do
		if item:IsA("ParticleEmitter") or item:IsA("Light") then
			item.Enabled = false                      -- particles in flight finish naturally
		elseif item:IsA("Beam") then
			TweenService:Create(item, TweenInfo.new(0.2), { Width0 = 0, Width1 = 0 }):Play()
		end
	end

	local burst = burstPrefab:Clone()
	burst:PivotTo(projectile:GetPivot() * CFrame.new(0, 0, -2)) -- 2 studs ahead = on the surface
	burst.Parent = workspace.Debris
	Debris:AddItem(burst, 5)
	tint(burst, color)
	emitAll(burst)
end
```

A better tint preserves value structure: multiply each keypoint of the authored sequence by the new hue instead of
replacing the sequence, so white-to-colour-to-black ramps survive (see flaws).

## 7. Why it works / what to steal

1. Let the server fire one call per beat (wind-up, tell, release, impact) and keep waits out of the effect module.
2. Tell: white highlight, 0.2 s in, 0.15 s hold, 0.2 s out, peak 0.25 transparency.
3. Mesh pop recipe: six Start/End layers, durations 0.3 to 0.85 s in about 0.1 s steps, Cubic Out (Quint Out for
   the single slam layer), start transparency 0.8-0.9, end diameters within 20 percent of each other (22-27 studs),
   heights spread from 0.3 to 8.6 studs.
4. Reuse one ring mesh twice with different start size (2.8 vs 8.6), tint (white vs #acacac) and spin direction.
5. Include one layer that travels vertically through the others (cap dropping 5.4 studs, sleeve sinking 4.25 studs).
6. Negative SpecialMesh scale shows the inside of a mesh; pair it with an `Offset` tween to move the visible mesh
   without moving the part.
7. Launch impact frame: 33-35 stud sprites for 0.04-0.08 s, at the projectile spawn point (7.6 studs ahead), with a
   black shrinking ring inside.
8. Mix growing sprites (0 -> 10) and shrinking sprites (18 -> 1 in 0.08 s) in every flash.
9. A spherical burst is 60+ VelocityPerpendicular rings with SpreadAngle 360 and random rotation, lives 0.05-0.55 s.
10. Give an explosion a direction with two attachments rolled +45 and -45 degrees and velocity-parallel streaks on
    one of them.
11. Kill a projectile by disabling emitters and lights and tweening beam widths to 0 in 0.2 s; spawn the burst
    2 studs ahead of its pivot.
12. Shake only on impact: 0.25 s, intensity 45, range 45 studs from the impact point.
13. Recolour at runtime from one prefab, with an opt-out tag.

### Flaws / anti-patterns

- The recolour replaces whole ColorSequences with a single flat colour. Authored ramps (white -> pink -> red -> dark
  red on `Ring`, white -> black fades used as a second fade channel, grey smoke, stone-coloured rocks, black
  subtractive rings) are all flattened unless each one carries the opt-out. No `DontColor` attribute appears on any
  instance in the extract (tags are not extracted), so by the visible data smoke and rocks get tinted too.
- A leftover debug `print` runs on every call.
- The Start stage iterates the model's direct children for meshes after the generic emit; if the prefab ever gains a
  `MeshEffects_AutoFire` folder the meshes would fire twice. Pick one mechanism.
- `Shock` carries `RepeatCount 2` / `RepeatDelay 0.07` attributes that the plain emit helper never reads. Dead data.
- No sound for Start, Highlight or Slash in the module, so audio sync depends on another system.
- `Explode` assumes `p.projectile` still exists; there is no nil check, so a projectile destroyed before the call
  errors and the explosion never shows.
- Debris lifetimes of 4-5 s for effects that are visually over in about 1.2 s.
- Unused requires (lightning module, place ids, RunService, a raycast params object).

## Gaps

- The projectile's own visuals (beams, emitters, lights that `Explode` shuts down) live in another module and were
  not studied here.
- CollectionService tags are not in the extract, so which emitters carry `DontColor` is unknown.
- The actual `p.color` values and the delays between the four stage calls are server-side and not in the extract.
- The model's facing convention was assumed (forward = -Z of the pivot); mesh offsets other than `up` are small
  (under 1 stud) so this does not change the reads above.
