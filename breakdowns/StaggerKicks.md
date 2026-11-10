# StaggerKicks

**What the player sees.** The fighter flashes orange and throws three kicks in a rising line (low, mid, high) about 0.26 s apart; each kick lands with a forward-facing shock ring, a cone streak that collapses into a disc, a spinning wind column at the feet and an orange spark burst, with ground smoke under the first and last. Category: **melee combo (multi-hit kick string)**. 103 script lines, about 190 instances, roughly 100 emitters, 6 mesh-emit models per kick, 3 beams.

Args: `Fire(dispatcher, character)`. No position, no hit target, no speed. Everything is placed from the HumanoidRootPart (HRP) at the moment each kick fires. Each delayed stage checks a status flag `StaggerKicksActive` on the character (a child of `Status`) and silently skips if the move was cancelled.

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | HighlightFlash on the character | fill `#ff6f1c`, FillTransparency 0.5 -> 1 over 0.35 s, outline off, DepthMode Occluded, destroyed 0.5 s |
| 0 | Sound `Startup` on HRP | 9113455616, PlaybackSpeed 3, Volume 1 |
| 0 | `StartupEffect.Attachment` cloned onto HRP, 3 emitters recoloured `#ff6f1c`, burst | 23 particles, cleanup 3 s |
| 0 | Sound `Woosh` on HRP | 138097048, PlaybackSpeed 0.8, Volume 1.4 |
| 0.771 | `Kick1` model pivoted to HRP, burst + 3 mesh emits | low kick (effects 1.5 studs below HRP centre), cleanup 4 s |
| 1.033 | `Kick2` model, burst + 5 mesh emits | mid kick (HRP height) |
| 1.250 | `Charge` model welded to HRP | loops beams (it has none): no visible output, see Flaws |
| 1.267 | `Beams` model welded to HRP, beams enabled | disabled again at 1.417 (0.15 s) |
| 1.287 | `Kick3` model, burst + 5 mesh emits | high kick (1.4 studs above HRP centre) |
| 0.771-1.537 | mesh tweens | 0.12-0.45 s each (see Mesh VFX) |
| ~3.9 | last smoke gone | Kick3 smoke 1.4-1.8 s life at TimeScale 0.7 = 2.0-2.6 s real |
| 4.771 / 5.287 | Kick1 and Kick3 PointLights destroyed with their models | they are never faded |

Kick cadence: 0.771 -> 1.033 -> 1.287, gaps 0.262 and 0.254 s. The numbers are animation-marker times baked into the script (inferred: three-decimal values that are not round). Total: 5.29 s to cleanup, about 3.9 s of visible residue, 0.77 s wind-up.

## Camera, screen and lighting

- **No camera shake and no FOV change.** For a three-hit string this is deliberate restraint (inferred): three shakes 0.26 s apart would blur together; the hit read is carried by flashes instead. Compare the single sweep kick, which spends intensity 60 on one hit.
- **HighlightFlash at t=0**: orange fill at 50% transparency fading to fully clear in 0.35 s. It marks the startup ("this fighter is committing to a move") before any kick lands, giving the opponent a 0.77 s tell. Occluded depth mode so it never shows through walls.
- **PointLight per kick** (Kick1 and Kick3 only, on the hit part): Range 15, Brightness 5, `#ff7818`, Shadows on. It is placed lit and never tweened, so it stays at full strength until the model is destroyed 4 s later, and the two lights overlap from 1.29 s to 4.77 s. Brightness 5 at range 15 is a strong orange pool on the floor; as a hit flash it should decay in 0.2-0.3 s (the sweep kick uses 0.3 -> 0 over 0.3 s). Treat this as a bug, not a reference.
- Kick2 has no light. Low and high kicks are lit, the middle one is not; the reason is not visible in the code.

## Mesh VFX

All kick meshes are mesh-emit Start/End pairs under `MeshEffects_AutoFire`, fired by the particle helper when it sees that folder. Offsets below are relative to the model root, which is pivoted onto the HRP: x right, y up, negative z forward. The model is pivoted once and not welded, so the kick shapes stay where the kick happened while the fighter keeps moving.

### Shared layers (all three kicks)

| Layer | Mesh / texture | Start -> End | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|
| `Shock1` ring | MeshPart 84070513778170 (thin ring), Neon `#bcbcbc` | K1: 1.89 x 1.01 x 1.89 at 4.2 fwd, 1.5 down -> 8.92 x 0.12 x 8.92 at 1.1 fwd. K2/K3: 2.32 x 1.25 -> 10.97 x 0.15 at 4.5 fwd -> 0.7 fwd | K1 0.25 s, K2/K3 0.12 s, Cubic Out | 0 -> 1 | The ring faces along the kick (its thin axis lies on the forward axis). It grows 4.7x and flattens 8x while sliding about 3.5 studs back toward the kicker, so the shock front appears at the target's distance and closes over the extended leg (inferred). Neon at 0 transparency is the brightest object in the hit frame. |
| `Model` cone -> disc | SpecialMesh 8501563708, Decal 9622368924 (white, HDR colour, Face Top) | part 6.31 x 0.84 x 0.84, mesh scale (0.21, 0.04, 0.04) -> 1.81 x 6.08 x 6.08, scale (0.06, 0.3, 0.3); 4.2 fwd -> 1.45 fwd (K1) | K1 0.4 s, K2/K3 0.12 s; part Cubic Out, mesh Sine Out, decal Cubic Out | decal 0 -> 1 | One shape that reads as a long spike along the kick on frame 1, then collapses into a disc facing forward. That converts "direction" into "impact" inside one mesh instead of two. Decal colour multiplied far above 1 so the texture renders pure white. |
| `Wind3` column | SpecialMesh 7423457269 (twisted tube), Decal 18280512172 (HDR x3.9) | scale (0.16, 2.56, 0.16) -> (2.27, 3.81, 2.27); centre 4.5 -> 5.8 below HRP (K1), 3.3 -> 4.7 (K2/K3); yaw -90 -> 0 | K1 0.45 s, K2/K3 0.2 s, Sine Out mesh | decal 0 -> 1 | A thin column that widens 14x, rises 1.5x in height and turns 90 degrees while sinking. Centred below the floor so only the top flares out around the feet: grounded wind that says the fighter is planted (inferred). |

### Kick2 and Kick3 extras

| Layer | Mesh / texture | Start -> End | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|
| Arc swoosh | MeshPart 5697180926 (arc), Neon `#c8c8c8` | 3.15 x 0.95 x 4 at 5 fwd, 2 left, 2.7 down -> 7.88 x 4.27 x 7.67 at the root, 3.4 left, 1.5 down; yaw swings 51 degrees | 0.15 s, Sine Out | StartTransparency 0.8 -> 1 | A faint arc sweeping in from in front and below to beside the hip: the path of the kicking leg (inferred). At 0.8 it is a ghost, so it adds motion without competing with the white ring. |
| Front flare card | SpecialMesh 8501563708, Decal 119902961527895 (HDR white) | part 0.28 x 0.88 x 0.88, scale (0.04, 0.06, 0.06) -> 2.14 x 2.75 x 2.75, scale (0.29, 0.2, 0.2); 7.6 fwd -> 0.2 fwd | 0.15 s; part Sine Out, mesh Sine Out, decal Quad Out | decal 0 -> 1 | A forward-facing flare that rushes 7.4 studs from reach distance back to the body while growing 3x. Same "front closes on the leg" direction as the ring. |

Speed-up across the string: Kick1 meshes run 0.25-0.45 s, Kick2 and Kick3 run 0.12-0.2 s. The opener gets a slower, more readable shape; the follow-ups are snappier to match the faster rhythm (inferred). Kick2/3 meshes are also 23% larger (ring 10.97 vs 8.92).

Height ladder (ring centre relative to HRP): K1 -1.5, K2 +0.3, K3 +1.4. The particle parts follow the same ladder (`two` -1.66, `Jump2` -0.08, `three` +1.25), all 2.7-2.9 studs forward. This is how the effect sells "stagger": the same hit rises up the body.

Ignored data: the mesh models carry `EmitDelay 0.09`, `EffectDuration`, `StartCFrame`, `EndCFrame`, size/CFrame curves and `_EasyMeshEmitData` from the authoring plugin. The runtime reads only `Duration`, the start transparency attributes and the three `*_TweenParams`. The 0.09 s delay on the cone model is therefore not applied.

## Particle stack

### Startup (on HRP, t=0, orange `#ff6f1c` forced on three emitters)

| Role | Emitter | Texture | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|---|
| Spark spray | Deflect | 7216848307 | 16 | 0.1-0.2 | 2.1 -> 0 | speed 30-60, drag 5, accel -30, VelocityParallel, Brightness 10 |
| Glow puffs | ParticleEmitter1 | 1084976679 | 4 | 0.5 | 0 -> 4.4 | Brightness 10, opaque until 62% of life |
| Spinning ring | Hit1 | 2058077944 | 1 | 0.34 | 0 -> 7.9 | RotSpeed 2500, starts invisible, peaks 0.59 at 30% |
| Grey halo | ParticleEmitter | 1084999891 | 1 | 0.35 | 0 -> 10 | `#7a7a7a`, peaks 0.47 |
| Faint ring | Shockwave | 7216856402 | 1 | 0.24 | 0 -> 8 | 0.91 transparent |

Old-style textures (seven-digit and ten-digit ids from the older library) and plain linear curves: this startup block is reused legacy content tinted by script. Recolouring three emitters at runtime lets one template serve every move colour.

### Per-kick hit burst (`two` / `three` part, Center attachment, Kick1 and Kick3 identical)

| Role | Emitter | Texture | Count | Lifetime | Speed | Size | Colour / light | Why |
|---|---|---|---|---|---|---|---|---|
| Core flare | Blurred Flare | 105427977618886 (4x4) | 1 | 0.16 | 0 | 0 -> 5.1 | `#ff4415`, Brightness 15, locked | Single bright orange frame at the contact point |
| Flash | `1`, `2` | 11037485195, 86281698946849 | 1 + 1 | 0.1-0.18 | 0 | 0 -> 3.8-5.1 | `#ff4415` / `#ff702e`, Brightness 5 / 1.5 | Second and third flash layers with different shapes |
| Directional bursts | Breaking Impact | 17170913066 (2x2) | 3 | 0.1 | 36.7 | 0 -> 5.2 | `#ff4f1a`, Brightness 9 | VelocityParallel shards, opaque for 67% of a 0.1 s life |
| Sparks | `12` x2 | 114606219066118 | 4 + 5 | 0.03-0.7 | 25 / 5-35 | 0 -> 0.25-0.4 -> 0 | `#ff4415`, Brightness 25, accel -15..-26 | Squash curve -3 -> 1.46 -> 3 stretches them into streaks that fall |
| Rings | Crescents, Windy Crescent | 15426684133, 15011468690 (4x4) | 3 + 2 | 0.13-0.36 | ~1 | 0 -> 4-13 | grey, colour fades to black on Crescents | Fast rotating crescents (184-410 deg/s) give spin |
| Wind pop | `ga`, `hold2` | 118174545279505 (4x4), 74682825679124 | 1 + 1 | 0.08-0.12 at TimeScale 0.15 | 0 | 0 -> 8-10.4 | Brightness 0.03 | Simulated at 15% speed: a 0.1 s sprite holds about 0.67 s on screen. A built-in hit-stop on the sprite itself |
| Blast cards | `hold6` x3 | 115333221294793, 130887643105959, 109715168062590 | 2 + 1 + 2 | 0.07-0.2 | 0 | 0.5-0.7 -> 6.7-9.2 | Brightness 3 | Emit Back, ShapeInOut InAndOut, ZOffset -0.03 (just behind the flash) |
| Faint shells | ParticleEmitter x4 | 102512690051054, 78289336898838, 122083349842646 | 1-3 | 0.2-1 | 0 | 0 -> 6-6.6 | start 0.86 transparent | Soft volume around the hit |
| Kick3 only | wind7 | 135451725931320 (4x4) | 5 | 0.12-0.17 | 0 | 0.4 -> 8.7 | `#ff3613 -> #ff602b`, Brightness 25, locked | Extra orange wind bloom on the finisher |

### Ground layer (`Dust` attachment, at floor level under the hit)

| Role | Emitter | Texture | Count | Lifetime | Speed | Notes |
|---|---|---|---|---|---|---|
| Rocks | Rocks | 12017724587 (2x2) | **0** | 0.4-1 | 5-22 | EmitCount 0: authored but switched off |
| Ground smoke | Smoke x5 | 129636738423942, 93097026938985 | 2 each (10) | 0.2-1.98 | 15-23, drag 4 | `#fffcf7`, LightInfluence 0.9 (lit by the scene), SpreadAngle 360 radial, size 0 -> 3-3.9 |
| Side smoke | Smoke (Left) | 80665320442407 (2x2) | 3 | 1.4-1.8 at TimeScale 0.7 | 3-35 | `#959595`, 0.69-0.76 transparent, slow drifting residue |

The smoke carries `Ground_Only` and `UseCastColor` attributes. This module never raycasts, and the particle helper ignores both attributes, so the smoke always plays and stays off-white even in mid-air.

### Kick2 (`Jump2` part, two attachments)

| Role | Texture | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| Ring | 110356293363721 | 1 | 0.4 | 0 -> 5 | RotSpeed -100, peaks then 0.77+ |
| Flipbook puff | 137921585341185 (4x4) | 1 | 0.34 | 0 -> 3.7 | 0.73 transparent |
| Flash | 112232179184718 | 1 | 0.12 | 0 -> 6.6 | Brightness 4 |
| Smear | 80803868691171 | 2 | 0.2 | 0.6 -> 7.6 | |
| Pushed ring | 97140575750992 | 1 | 0.2 | 3 -> 7 | Speed 15, squash |
| Black streak | 82073630435900 | 1 | 0.08 | 2.6 -> 3.6 | `#000000`, VelocityParallel, ZOffset 2: a dark one-frame accent in front of the flash |
| Burst | 85524610490829 | 1 | 0.09 | 0 -> 15 | speed -25..35 |

Kick2 is uncoloured (all white/grey plus one black streak), while kicks 1 and 3 are orange. The middle hit reads as a lighter, airy hit between two heavy ones (inferred).

## Beams

`Beams` model: three beams `Wind4/5/6` on a part 5.8 studs ahead and 0.4 up, welded to the HRP so they follow the fighter. Texture 71145108379743, TextureLength 0.62, Width0 3.2 -> Width1 16.1 (a fan that opens 5x along its length), CurveSize0 4.8, LightEmission 1, transparency hidden at both ends with a peak of 0.06 at 30% of the length. Enabled at 1.267 s, disabled at 1.417 s: a 0.15 s whoosh that leads Kick3 by 0.02 s.

They are authored with **Brightness 0**. With LightEmission 1 and the default LightInfluence 0, a beam at Brightness 0 adds nothing to the frame (inferred), so as shipped these may be invisible. The `Charge` stage at 1.25 s tweens Beam Brightness 0 -> 0.1 (0.18 s Quint) then -> 0 (0.46 s Quint) and TextureSpeed 6 -> 1, but it runs that loop over the `Charge` model, which contains no beams. That tween looks like it was written for these three beams.

## Sound

| Sound | Id | Pitch | Volume | When |
|---|---|---|---|---|
| Startup | 9113455616 | 3.0 | 1 | t=0 |
| Woosh | 138097048 | 0.8 | 1.4 | t=0 |
| kick1 | 9120727877 | 1.5 | 0.8 | not played by this script |
| Metal Scrape | 1843144224 | 1 | 0.5 default | not played |
| Electro | 579715256 | 2.2 | 0.6, Flange depth 0.2, Distortion 0.6 | not played |

Pitch 3 on a startup sting makes it short and bright; the woosh is pitched down to 0.8 and pushed to 1.4 for weight. No per-kick sound on the client: the hits are presumably voiced elsewhere (server or hit module), so three sounds sit unused in the folder.

## Scripting technique

- **Marker-timed delays with a cancel gate.** Every stage is a `task.delay(t)` that first checks a status flag. If the move is interrupted (stunned, parried), later kicks never draw. This is cheaper than a heartbeat loop and safer than raw waits.
- **Two placement modes in one move.** Hit models are pivoted once (world-locked, they stay where the kick landed). Beams and charge are welded to the HRP (they travel with the fighter).
- **Runtime recolour of a shared startup.** The startup template is neutral; the script sets three emitters to the move colour before emitting.
- **Hit-stop on sprites via TimeScale.** Emitters with TimeScale 0.15-0.7 keep a fast-authored sprite on screen several times longer without changing its curves.

```luau
local Shared = require(path.To.Shared) -- EmitParticles, AddItemToDebris, HasEffect

local KICK_TIMES = { 0.771, 1.033, 1.287 } -- from the animation's markers
local KICK_TEMPLATES = { script.Kick1, script.Kick2, script.Kick3 }

local function scheduleKicks(character: Model, flagName: string)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart
	for i, t in KICK_TIMES do
		task.delay(t, function()
			if not Shared.HasEffect(character, flagName) then
				return -- move was cancelled: skip this and every later hit
			end
			local fx = KICK_TEMPLATES[i]:Clone()
			fx:PivotTo(root.CFrame) -- world-locked at the moment of the hit
			fx.Parent = workspace.Debris
			Shared.EmitParticles(fx)
			Shared.AddItemToDebris(fx, 4)
		end)
	end
end

local function attachToRoot(template: Model, root: BasePart): Model
	local fx = template:Clone()
	local weld = Instance.new("Weld")
	weld.Part0 = root
	weld.Part1 = fx.PrimaryPart
	weld.Parent = fx
	fx.Parent = workspace.Debris -- follows the fighter
	return fx
end
```

## Why it works / what to steal

1. **Rise the hits.** Put each hit of a string at a different height (-1.5, +0.3, +1.4 studs from the root) and 2.7-2.9 studs forward. Same assets, new read per hit.
2. **Space string hits 0.25-0.27 s.** Fast enough to read as one combo, slow enough for three separate flashes.
3. **Skip camera shake on multi-hits under 0.3 s apart;** use bright 0.1-0.16 s flares (Brightness 9-25) instead.
4. **Startup tell:** a 0.35 s highlight fill at 0.5 transparency plus a coloured burst at t=0, 0.7-0.8 s before the first hit.
5. **One mesh, two reads:** stretch a dish/cone mesh along the hit axis at Start and flatten it into a disc at End (scale X 0.21 -> 0.06 while Y/Z 0.04 -> 0.3) for spike-then-ring in 0.12-0.4 s.
6. **Shock ring:** thin ring 1.9 -> 9-11 studs, thickness 1 -> 0.12, Neon at 0 transparency, 0.12-0.25 s Cubic Out.
7. **Faster follow-ups:** first hit meshes 0.25-0.45 s, later hits 0.12-0.2 s and about 20% larger.
8. **Gate every delayed stage on a "move active" flag** so cancelled moves stop drawing.
9. **TimeScale 0.15 on one or two wind sprites** gives a sprite-level hit-stop without freezing the rig.
10. **Colour rhythm:** orange, white, orange. A neutral middle hit makes the coloured ones hit harder.

**Flaws and anti-patterns.**
- PointLights (Brightness 5, Range 15, shadows) are never faded and live 4 s; two overlap for 3.5 s. Tween them to 0 in 0.2-0.3 s.
- The `Charge` stage clones a model of disabled emitters, then tweens beams that are not in it: zero visual output. The `Beams` stage enables beams authored at Brightness 0. The finisher's wind beams are probably invisible.
- `Rocks` has EmitCount 0; `Ground_Only` / `UseCastColor` are never honoured; mesh-model `EmitDelay 0.09` is ignored. Dead authoring data.
- Three sounds in the folder are never played here.
- Hard-coded marker times with no speed argument: if the animation is sped up or slowed (compare WaypointKick, which divides by `Speed`), the kicks drift off the feet.
- The startup block is legacy (old ids, linear curves) next to modern 4x4 flipbooks in the hit bursts.

## Gaps

- Exact shape of meshes 84070513778170, 8501563708, 7423457269 and 5697180926 is inferred from sizes and naming; no thumbnails were checked.
- Whether a Brightness 0 beam renders at all was not verified in engine.
- Where the per-kick sounds and hit reactions are played (server or another module) is not in this extract.
