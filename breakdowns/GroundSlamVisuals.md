# GroundSlamVisuals

## 1. What the player sees
A two-phase move. **Leap**: the character kicks off the ground with a grey dust ring, black speed lines streaming past the body and a few hot orange-red glints on the torso. **Slam**: on landing, a 25-50 stud grey shock/smoke bloom with an orange-red core flash, two corkscrew ribbons spiralling 10-15 studs upward, a ring of raised ground slabs and loose rubble.

Category: **slam / AoE** (with a dash-style launch phase). One module, two entry strings (`"Leap"`, `"Slam"`), so launch and landing can be timed by the server/animation independently.

Fire params: `root` (the character root part), `string` ("Leap" or "Slam"), `speed` (animation speed multiplier, only used to scale one delay).

## 2. Timeline

### Leap (t from Fire("Leap"))
| t (s) | what fires | values |
|---|---|---|
| 0 | Shared take-off ring (`AirwalkStart` template) placed 2 studs below root, emitted | 7 emitters, 55 particles total; debris 5 s |
| 0 | `JumpModel` pivoted to root CFrame, emitted | 10 emitters, 37 particles (one has EmitCount 0); debris 4 s |
| 0 | `LinesModel` pivoted to root and **welded** to it (WeldConstraint). Its `speedlines` emitter is authored Enabled=true so it streams at Rate 12 from the moment it is parented | debris 4 s |
| 0.10 | 3 `CharacterEffects` emitters cloned **into the root part** and emitted (2 + 2 + 6); `Charge` sound parented to root | emitter clones removed after 3 s |
| 0.65 / speed | every emitter in `LinesModel` disabled | speed lines last exactly the rising part of the jump |
| ~2.1 | last jump dust gone (longest lifetime 2 s) | |
| 4-5 | clones destroyed | |

### Slam (t from Fire("Slam"))
| t (s) | what fires | values |
|---|---|---|
| 0 | Raycast from root +3 studs, 8 studs down (ignores characters and debris) | gives hit position and normal |
| 0 | `Final` part cloned, pivoted 0.3 studs above the hit, **Y axis aligned to the surface normal**, all emitters fired | 57 emitters, ~200 particles; debris 4 s |
| 0 | Screen shake at hit point | Duration 0.25, Intensity 40, Range 30 |
| 0 | `TrailModel` cloned to the same pivot; each `Start` part tweens Position to its `End` part over 1.1 s (default Quad Out) while spinning at 14 rad/s | debris 4 s |
| 0 | `PartBits` (6 physical rubble cubes) and `GroundRocks` (slab ring, radius factor 12, slab size 2.2 x 1.35 x 2.2, shrink on despawn) | rocks sit 5 s, then fade 1 s / shrink 0.6 s |
| 0.075 | `Up` attachment: down-stab streak | EmitDelay 0.075 |
| 0.10 | `wave3Up` rising ring | EmitDelay 0.1 |
| 0.17 | two spinning `Wind` rings | EmitDelay 0.17 |
| 0.18 | second rock burst + ground-hugging dust streaks, and one late ground decal ring | EmitDelay 0.18 |
| 0-2.0 | two `Color` ember emitters stream (EmitDuration 2, but their Rate is 0, so only the 6+6 burst is visible) | see flaws |
| 0.55 | AngularVelocity off (spin stops) | |
| 0.60 | Trails disabled; tails fade out over their 0.29 s lifetime | ribbons gone by ~0.9 s |
| 1.1 | trail parts reach End | |
| ~3 | ground scorch decals (lifetime 3 s) and slow smoke finish | |
| 4 | clones destroyed | |

Total: Leap reads for 0.65/speed s (residue to ~2 s). Slam reads for ~0.3 s of flash, ~1 s of motion, ~3 s of residue; hard cleanup at 4 s.

## 3. Camera, screen and lighting
- **One shake only**, on the slam: Intensity 40, Duration 0.25, Range 30. The shared helper turns that into a camera-shaker instance with magnitude `Intensity * 0.05 = 2.0`, roughness 9, fade-in 0.02 s, position influence 0.55 studs per axis, rotation influence 0.18 per axis, fading out after 0.25 s. It only plays when the local character is within 30 studs of the hit point. Why: the shake is the weight of the landing; 0.25 s equals the lifetime of the core flash so the camera settles exactly as the bright frames end, and the 30 stud range is about the radius of the dust bloom, so only players inside the visual feel it.
- No shake on the leap. The launch is anticipation; keeping the camera still makes the slam shake read as the single accent (inferred).
- No FOV, blur, colour correction, highlight or light instance. All "light" is particle Brightness (15-55) on orange-red sprites against grey smoke. That is cheap and cannot flash-blind anyone.

## 4. Mesh VFX
There are no mesh parts. Two things play the mesh role:

**Slab ring (GroundRocks helper)**. Position = hit pivot + 1 stud up; 8 angular steps x 2 rows = up to 16 slabs on a circle of radius `(12/2 + 12/10) * random(0.7..1.15)` = 5.0-8.3 studs. Each slab is found by a 20 stud down-ray from 10 studs up, so slabs follow uneven ground. Base size 2.2 x 1.35 x 2.2: row 1 is (x1.3, /1.4, x1.3) * random(1..1.5), sunk 0.5 studs and tilted -0.25..0.5 rad; row 2 is (x1.3, x0.7, x1.3) * random(1..1.5), sunk 0.4 * height and tilted -1..-0.3 rad so it leans outward. Every slab faces the centre, copies the ground material and colour, and gets a thin cap part (25 % height) that carries the ground colour. Why these numbers: slab footprint ~2.9-4.3 studs is about one character width, so the crater reads at character scale; radius 5-8 studs sits just inside the 9-13 stud radius of the shock sprites, so the stones are revealed as the smoke opens. `shrink = true` makes them scale to 0.01 over 0.6 s after 5 s instead of popping.

**Rubble (PartBits helper)**: 6 cubes, 0.4 stud +-10 %, ground colour and material, launched at 25-55 studs/s within a +-50 degree cone of the pivot's look direction, collidable in an intangible collision group, start fading after 1 s over ~3 s.

**Corkscrew ribbons (TrailModel)**: two invisible flat parts with trails:
| | Ribbon A | Ribbon B |
|---|---|---|
| Part size | 12.3 x 0.76 x 11.0 | 7.9 x 0.49 x 7.1 |
| Start height vs pivot | +0.17 | -0.13 |
| End height vs pivot | +9.6 | +14.8 |
| Trail attachment pairs | 4 pairs, inner 2.7 / outer 9.6 studs from part origin on +X, mirrored offsets on -X, +Z, -Z | 4 pairs, inner 1.7 / outer 6.1 |
| Trail Brightness / Lifetime | 25 / 0.235 | 8 / 0.291 |
| Authored Enabled | **false** (never switched on by the script) | true |

Motion: Position tween 1.1 s Quad Out to the End part; AngularVelocity (0, 14, 0) rad/s = 2.2 rev/s for 0.55 s = ~1.2 turns. Quad Out has covered ~75 % of the height by 0.55 s, so the visible spiral is fast and steep at first and flattens as it dies. Why this rotation: spinning about the surface normal while rising converts four radial trail segments into a helix, the classic "energy screws out of the impact" read. Why the size: the 6 stud outer radius equals the slab ring radius, so the spiral appears to rise out of the crater edge. Why the height: 15 studs is ~3 character heights, enough to be seen above the smoke bloom.

## 5. Particle stack

### Leap: jump dust (`JumpModel`, at feet, 2.5 studs below root)
| role | tex | count | lifetime | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| ground ring flash | 116494857437710 | 2 | 0.144 | 2.3 | 0 -> 14.8 | VelocityPerpendicular, Brightness 5, LE 0.7, alpha 0 -> 0.9 at 32 % |
| spinning ring | 84385680611076 | 3 | 0.17-0.8 | 2-11 / 3.5 | 0 -> 13.2 +-3.9 | RotSpeed 120-250 |
| dust puffs | 95126788464035 | 6 | 0.3-0.6 | 24 / 3, gravity -15 | 0 -> 3 | grey 797979, spread 20 |
| smoke flipbook 8x8 | 132537238667080 | 5 | 0.49-1.47 | 14-31 / 6.1, gravity -21 | 0 -> 4 | spread 55, random start frame |
| dark smoke | 116344752679792 | 6 | 0.7-2 | 5-23 / 2 | 0 -> 3 | 585858 |
| pebbles 2x2 | 111347014020918 | 5 | 0.1-0.77 | 18-47, gravity -112 | 0.49 -> 0 | ZOffset -0.1 |
| kick streaks (black + white pair) | 125667037332991 | 6 black + 2 at Brightness 14 | 0.15-0.6 | 8-31 / 5 | 0.63 -> 2.3 -> 0, Squash -1.9 -> +1.1 | on a part 2.2 studs behind the feet tilted -38 degrees, VelocityParallel, spread 1 |

Why: every curve is "0 -> full size fast, alpha fading from the first third". Rings are flat on the ground (VelocityPerpendicular with near-zero speed) to mark the launch point; the black/white streak pair behind the feet gives a direction cue. Counts are tiny (2-6) because each sprite is large.

### Leap: body
- `speedlines`: tex 17657522953 (4x4 flipbook, OneShot), black, Rate 12/s, lifetime 0.10-0.19, speed 50, drag 9.2, VelocityParallel, size 0 -> 5.3 -> 0, Squash 0.53 -> -2.8 (stretches thin), ZOffset 1. Welded to the root so the lines stay in a fixed relation to the body while the stream itself is world-space, so the lines appear to rush past. Black lines read against any sky colour.
- `CharacterEffects` (parented into root, LockedToPart): `dots` tex 112529870454942 x2, Brightness 40, colour ff561d, lifetime 0.66-1.7, size 0 -> 8.4, ZOffset -0.5 (a glow behind the torso); `Specs` tex 17226939594 (4x4 OneShot) x2 at Brightness 0 and x6 at Brightness 55, colour ff421c, speed 20-44, drag 6, disc surface emission, lifetime 0.25-0.7, ZOffset 1.5 / 3.2. The Brightness 0 copy is a dark underlay that gives the Brightness 55 copy an outline. Delayed 0.1 s so the glints land after the dust ring, which is the "power gathers" beat.

### Slam (`Final`)
Core flash (orange-red ff421c -> 1d0803 -> black colour ramp, i.e. hot to burnt):
| name | tex | n | life | size | Brightness / LE | notes |
|---|---|---|---|---|---|---|
| C (ground disc) | 140125495254603 | 1 | 0.3 | 7.0 -> 16.3 | 15 / 0.65 | flat, alpha 0 by 8 % then out |
| C (bigger disc) | 100182391582632 | 1 | 0.2 | 11.3 -> 26.3 | 15 / 0.65 | ZOffset 0.4 |
| impact (4x4 OneShot) | 15434990762 | 1 | 0.1 | 16.5 -> 7.5 | 25 / 1 | alpha fixed 0.7, shrinks: an impact frame |
| impacto1 (vertical spike) | 115212355971004 | 1 | 0.05 | 0 -> 39 -> 0 | 15 / 1 | speed 137, Squash -0.34 -> 1.43, alpha 0.8 |
| impacto (3.1 studs up) | 122550818235400 | 1 | 0.1 | 0 -> 24 -> 0 | 15 / 1 | speed 84 |
| Glow x2 | 77024587778878 | 1+1 | 1.0 | 0 -> 16.8 / 18.6 by 20 % | 8 and 5 | alpha 0.8 -> 1: a soft warm halo that lingers |
| beam1 (camera-facing pillar) | 14204497474 | 1 | 0.35 | 0 -> 7.75, Squash to 1.4 | 24 / 1 | FacingCameraWorldUp |
| wave3Up | 78089592556228 | 1 | 0.3-0.4 | 0 -> 13.4 | 15 / 1 | delay 0.1, accel +169, drag 45: a ring that jumps up then stalls |
| F (ground flipbook 4x4) | 101327012471438, 13189666095 | 2 + 1 | 0.5 | 0 -> 23 / 1.8 -> 10.9 | LE 1 | flagged for ground colour |

Shock and wind (grey/white, additive, flat on ground):
| name | tex | n | life | size | notes |
|---|---|---|---|---|---|
| Shock | 120678672944827 | 1 | 0.1 | 0 -> 33.4 | Rotation 45, alpha 0 -> 0.9 by 40 % |
| Shock | 17785823287 | 3 | 0.1 | 0 -> 26.4 +-3.6 | LE 1, Brightness 2 |
| Shock | 9659008631 | 2 | 0.075 | 0 -> 13.6 | camera-facing, spread 360 |
| big ring | 90529225584124 | 1 | 2.14 (TimeScale 0.85) | 0 -> 48.9 | alpha 0.77 by 14 %: a huge faint ring that keeps expanding |
| ring | 127207110667427 | 1 | 0.25 | 0 -> 36.7 | ZOffset 1.5 |
| ring | 89229348545107 | 1 | 2.7 | 0 -> 36.7 | RotSpeed 26 |
| Wave | 101697937379717 | 1 | 1.0 | 0 -> 39.4 | LockedToPart, RotSpeed -75..-35 |
| Wind (several) | 103734654072840, 133023702740075, 15811890822, 122373709914958, 122374425625561 | 2-5 each | 0.2-0.9 | 0 -> 18-37 | RotSpeed up to -755, two delayed 0.17 |
| Impact (black) | 127143849984599 | 2 | 0.2-0.3 | 0 -> 18.9 | black, LightInfluence 0.05: value contrast under the flash |

Smoke (grey 969696 / 9e9e9e, mostly flagged to take ground colour):
| name | tex | n | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| Smoke | 101885835391776 | 12 | 0.25-1.5 | 50-71 / 5 | 1.8 -> 15.7 | spread 0-360, TimeScale 0.8 |
| Smoke 2x2 | 108461569595357 | 3 | 2-3 | 12-24 / 1.2 | 0 -> 17.3 | TimeScale 0.5, alpha 0.42 -> 1 |
| Smoke | 95636161015924 | 6 | 1.0-3.4 | 26-58 / 2.4, gravity -21 | 0 -> 10.2 | TimeScale 0.35, Squash -0.79 -> 1.1 |
| Smoke (streaks) | 119610264801902 | 6 | 0.2-0.5 | 9-28 / 2 | 0 -> 20.4 +-10 | VelocityParallel, ground only |
| Smoke | 74240793633603 | 9 | 0.38-0.63 | 133 / 4.7, gravity -107 | 0 -> 11.4 | TimeScale 0.5 |
| column | 10077113527 | 2 | 0.7-1.2 | 46-138 / 7, gravity -200 | 6 -> 16.8 | Squash to 2.2: a tall dirt fountain |
| Dust3 | 17687137636 | 25 | 0.2-2 | 7-126 / 3, gravity -97 | 0.15 -> 6.4 | the highest count in the stack |
| Dust1 / Dust2 | 17687137636 | 2 + 2 | 0.2-1 | 22-97 / 4-12 | to 5-10.9 | |

Sparks, debris, residue:
| name | tex | n | life | speed | size | notes |
|---|---|---|---|---|---|---|
| 3b embers | 82960878212619 | 12 | 0.6-2 | 1-56, drag 12, accel +30 | 0 -> 1.6 -> 0 | Brightness 4, ZOffset 4.1, LockedToPart |
| Color streaks | 10213978205 | 6 + 6 | 0.7-2.4 | 26-108 | 1.6-2.3 and 0.66-0.71 -> 0 | Brightness 10, ZOffset 5, spread 720 |
| Specs | 17226939594 | 2 (Brightness 0) + 6 (Brightness 55) | 0.25-0.7 | 25-55 | 1.5 -> 7 | same dark-under-bright pair as the leap, ~25 % larger |
| dots | 112529870454942 | 2 | 0.66-1.7 | 0-4.8 | 0 -> 10.5 | Brightness 40 |
| Rock1 / Rock / rocks | 17689426999, 129855365273903, 111347014020918 | 3 + 12 + 6 (last delayed 0.18) | 0.3-3 | 22-141, gravity -87..-186 | 0.36-0.75 -> 0 | ground-coloured |
| ground streak dust | 93058936006063 | 5 (delay 0.18) | 0.8-3 | 12-37 / 6 | 2.8 -> 6.7 | VelocityParallel, disc shape |
| Ground3 / Extra (scorch decals) | 99167929535652, 100006062299754 | 1 + 1 | 3.0 | ~0 | 13.3 -> 16 and 8.7 -> 10.5 | flat, appear by 2-7 %, fade over 3 s |
| Up attachment (8.3 studs above) | 92903763222828, 117918431417993, 82073630435900, 85524610490829, 84385680611076 | 2,4,1,1,2 | 0.08-0.5 | 16-122 **downward** (EmissionDirection Bottom) | to 6-19 | streaks arriving from above: sells the descent even if the character has already landed |

Why it reads: three value bands. Black sprites (2) under, grey smoke (about 70 particles) as the mass, orange-red at Brightness 15-55 (about 30 particles) as the accent. The accent is under 15 % of the particle count but owns the first 0.1-0.3 s. Lifetimes are staggered in four tiers: 0.05-0.1 (impact frame), 0.2-0.5 (shock rings), 0.6-1.5 (smoke, embers), 2-3 (ground decal, slow smoke).

## 6. Beams / trails, sound, scripting
**Trails**: tex 119215073696165 (Static texture mode, TextureLength 39.9 / 62.1), FaceCamera, colour ramp ffcda1 -> e16426 (18 %) -> 4c1308 (63 %) -> 432017, alpha 0 until 69 % then out, WidthScale 0 -> 0.41 (21 %) -> 0.14 (61 %) -> 0: a tapered tongue, widest just behind the head. LightEmission only 0.2 with Brightness 8, so it stays saturated orange rather than blowing out to white.

**Sound**: `Charge` 139301538516960, volume 0.75, at leap +0.1 s on the root. The slam has **no sound in this module** (it is presumably played by the hit or the server side; see Gaps).

**Scripting technique**
- Split phases by a string param instead of one long yielding function. The landing time depends on physics, so the caller fires "Slam" when it actually lands.
- `speed` only scales the speed-line cut-off (0.65 / speed); bursts are not scaled.
- Surface alignment: builds an orthonormal basis from the hit normal (cross with world up, fallback axis when the normal is vertical) so the whole impact stack tilts with slopes.
- Follows the character by welding (lines) or by parenting emitters into the root part (glints) rather than per-frame CFrame updates.
- Cleanup is fixed-time debris (3, 4, 5 s), no pooling.

Fresh snippet: aligning an impact template to the ground.
```lua
local function groundFrame(origin: Vector3, params: RaycastParams): CFrame?
	local hit = workspace:Raycast(origin + Vector3.new(0, 3, 0), Vector3.new(0, -8, 0), params)
	if not hit then
		return nil
	end
	local up = hit.Normal
	local side = up:Cross(Vector3.yAxis)
	if side.Magnitude < 1e-4 then
		side = Vector3.xAxis -- flat ground: any horizontal axis works
	end
	side = side.Unit
	local forward = side:Cross(up).Unit
	return CFrame.fromMatrix(hit.Position + up * 0.3, forward, up, side)
end

local function spawnImpact(template: BasePart, origin: Vector3, params: RaycastParams)
	local frame = groundFrame(origin, params)
	if not frame then
		return
	end
	local fx = template:Clone()
	fx:PivotTo(frame)
	fx.Parent = workspace.Debris
	for _, d in fx:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			local count = d:GetAttribute("EmitCount") or 1
			task.delay(d:GetAttribute("EmitDelay") or 0, function()
				d:Emit(count)
			end)
		end
	end
	task.delay(4, fx.Destroy, fx)
end
```

Fresh snippet: a rising helix from trails.
```lua
local TweenService = game:GetService("TweenService")

local function riseAndSpin(carrier: BasePart, height: number, turnsPerSecond: number)
	local spin = Instance.new("AngularVelocity")
	spin.Attachment0 = carrier:FindFirstChildOfClass("Attachment")
	spin.AngularVelocity = Vector3.new(0, turnsPerSecond * 2 * math.pi, 0)
	spin.MaxTorque = 1e4
	spin.Parent = carrier
	TweenService:Create(carrier, TweenInfo.new(1.1), { Position = carrier.Position + Vector3.new(0, height, 0) }):Play()
	task.delay(0.55, function() spin.Enabled = false end)
	task.delay(0.6, function()
		for _, t in carrier:GetChildren() do
			if t:IsA("Trail") then t.Enabled = false end
		end
	end)
end
```

## 7. Why it works / what to steal
- Launch and landing share an identity: the same glint pair (`Specs`, `dots`) at the same colour appears on the body at take-off and 25 % larger on the ground at impact, so the two phases read as one ability.
- Grey first, colour second. The ground reacts in its own colour (ground-colour flags, copied slab materials); only the energy is tinted. Recolouring the move means changing ~12 emitters.
- Downward streaks from an attachment 8.3 studs above the hit point restate the direction of travel at the moment of impact.
- Delays of 0.075 / 0.1 / 0.17 / 0.18 s spread a single `Emit` call into a 0.2 s ripple: core, then rising ring, then wind rings and thrown rocks.

Flaws
- The raycast result is not nil-checked; a slam fired more than 5 studs above ground errors and plays nothing.
- Ribbon A's four trails are authored disabled and never enabled, so only the smaller, dimmer ribbon is visible. Likely unintended.
- The two `Color` emitters have EmitDuration 2 with Rate 0: the helper enables them for 2 s but nothing extra is emitted.
- One jump emitter has EmitCount 0 (dead layer).
- All eight trail attachments per part share the names "1" and "2"; the trail links only work because references are stored by instance.
- No slam sound and no distance culling call in the module (only the shake is range-limited).

## Rules
1. Split a move whose second beat depends on physics into separately fired phases; never `task.wait` for a landing.
2. Align ground impacts to the hit normal and lift them 0.3 studs to avoid z-fighting.
3. Build impact stacks in four lifetime tiers: 0.05-0.1, 0.2-0.5, 0.6-1.5, 2-3 s.
4. Keep the accent colour to ~15 % of particles at Brightness 15-55; make the bulk neutral and ground-coloured.
5. Pair every very bright sprite with a Brightness 0 copy underneath (lower ZOffset) for an outline.
6. Use EmitDelay 0.075-0.18 to ripple one burst; do not write a wait per layer.
7. Size slab rings at 50-70 % of the shock sprite radius; make slabs one character wide.
8. Match the shake duration (0.25 s) to the core flash lifetime and its range (30) to the bloom radius.
9. Weld streaming emitters to the root; parent glints into the root with LockedToPart.
10. Stop a trail 0.05 s after stopping its motion, and let Lifetime (0.2-0.3 s) do the fade.

## Anti-patterns seen
- Unchecked raycast result.
- Layers authored off (trail Enabled=false, EmitCount 0, Rate 0 with EmitDuration) that silently do nothing.
- Unused requires (lightning, mesh emitter, place ids) left in the module header.
- Duplicate child names for attachments.

## Gaps
- `Anchored` is not in the extract, so whether the trail carriers are physically simulated (needed for AngularVelocity) is inferred. The BodyVelocity child (MaxForce 541115) suggests they are unanchored and held against gravity.
- `Ring4.Rings` carries rock-ring attributes (Radius 2.864, Segments 2, MinSize 1.25 x 0.31 x 1.25, MaxSize 3.74 x 1.74 x 2.49, Lifetime 1-2.5) for an authoring plugin; nothing in this module reads them.
- Emitters carry `Use_Ground_Color` / `UseGroundColor` / `GrassColor` attributes; this module does not apply them and the consumer was not found in the files read here.
- Slam sound source unknown.
