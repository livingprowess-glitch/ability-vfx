# PenguinFX

145 script lines, 136 instances: 98 emitters, 1 beam, 3 sounds, 1 Highlight, 3 mesh parts (ice slab, ice disc,
unused cylinder). A belly-slide that **freezes the ground as it goes**: streaming emitters welded to the body for
1.8 s plus an ice slab dropped under the character every 0.1 s. The reference here for a **duration-based
"trail of objects"** (spawn-on-interval along a moving character) and its cost.

## 1. What the player sees
The character flashes blue and slides forward wrapped in black speed streaks and a blue vortex; under them a
continuous spray of ice shards, frost mist and blue sparkles, and behind them a trail of translucent blue ice
slabs that crack out of the ground every 0.1 s and shrink away over about a second. Lasts 1.8 s; the trail is gone
about 1.3-1.7 s later.
**Category:** dash (slide) with environment trail.

Params: `{ string = "SlideStart", model }`. Any other string does nothing.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | gates | `CanPlayEffect` with Range 150, then again with the default 300 (redundant) |
| 0 | `Startup` snd 4612386679 pitch 1.5 on the primary part | |
| 0 | Highlight pulse | fill and outline (85, 170, 255) at 0.25: in 0.2 s, out over 0.35 s from 0.35 s, destroyed at 0.9 |
| 0 | `SlideModel` pivoted to the primary part and attached with a WeldConstraint | 29 emitters `Enabled` for 1.8 s; destroyed at 4 |
| 0 | `IceTrail` disc at primary part * (0, -2.5, 0), welded, made fully transparent | all 27 emitters enabled for 1.8 s; destroyed at 4 |
| 0, 0.1, ... 1.7 | ice slab loop (~18 iterations) | ray 8 studs down; on a hit: slab + `Ice` snd 15749927835 (vol 1.2) on the slab |
| slab + 0.3-0.7 | slab shrink | Size -> 0 and Transparency -> 1 in 1 s, Sine In; slab destroyed 5 s after spawn |
| slab + 1.8 | slab emitters disabled | |
| 1.8 | loop ends, emitters off; `IceTrail` Size -> 0, Transparency -> 1 in 1 s Sine In | |
| ~3.5 | last slab gone | 1.7 + 0.7 + 1.0 |

The `Fire` call itself yields for the full 1.8 s loop.

## 3. Camera, screen and lighting
- Highlight pulse only (same 0.2 / 0.15 / 0.35 s recipe as Reishigriff_FX), DepthMode Occluded, light blue.
  A body tint at the start says "transformed into the slide" before any particles have built up (inferred).
- No shake, flash, FOV or light.

## 4. Mesh VFX
No Start/End layers; the meshes are spawned objects tweened by script.

| Object | Mesh | Material / colour | Size | Placement | Animation | Why |
|---|---|---|---|---|---|---|
| Ice slab (`IcePart`) | mesh 120122174162771 | Neon, #799dff, Transparency 0.5 | 8.95 x **1.0-1.4 (random)** x 9.95 | on the ray hit, aligned to the surface normal, random offset +-2.5 studs on X/Z, sunk 0.5, random yaw 0-360 | after 0.3-0.7 s: Size -> 0, Transparency -> 1 in 1 s Sine In | random height, offset and yaw make 18 copies of one mesh read as a jagged ice field; sinking 0.5 hides the flat bottom; Sine In keeps the slab full-size for most of the tween and collapses it at the end, so the trail stays readable then vanishes |
| Ice disc (`IceTrail`) | mesh 563974169 | Glacier, #82cfff | 13.7 x 0.05 x 13.7 | 2.5 below the root, welded | set to Transparency 1 at spawn; size and transparency tweened at 1.8 s | used only as an emitter carrier; the disc itself is never seen |
| `IceTrail2` | cylinder part | Glacier | 0.05 x 13.8 x 13.4 | | not used by the script | leftover template |

Surface alignment: the slab is built from the hit position looking along the hit normal, then rotated 90 deg about
X so the mesh's Y axis matches the normal. On slopes the slabs tilt with the ground.

## 5. Particle stack
98 emitters, all sampled. Everything here streams (`Enabled` for 1.8 s), so **Rate** matters, not EmitCount.

### 5a. `SlideModel` (around the body, 29 emitters)
| Role | Textures | Rate (/s) | Life | Size | Look / motion | Why |
|---|---|---|---|---|---|---|
| Black speed streaks | 16010204912, 77985811381306 (2x2), 71498388158941, 97449122529607 (4x4), 12270584922, 100273122167227, 110607187566325 | 15-55 each | 0.02-0.1 | 2.4-6.1 | black, speed 27-184, velocity-parallel, Squash up to 3 | 1-6 frame dark dashes: speed read without brightening the frame |
| Bow vortex (8 studs ahead) | 12396278345 x2, 17826438728 (4x4) | 5.2-7.1 | 0.1-0.34 | 7.7-9.8 | blue #5b91eb, **LE -2, Brightness 100**, RotSpeed +-4,669 | a saturated blue spinning cone at the nose |
| Bow wind | 100709569608839, 12900945158 (4x4), 115067328331148 (4x4), 113580275494213 | 11-46 | 0.04-0.15 | 7-13.6 | grey / light blue #73c8ff, speed 35-130 | |
| Side wisps | 15184178432, 119024205777518, 111377675614247, 75039671860788, 13548576250, 11037291253, 14621031119, 96507975999098 | 0.2-8 | 0.2-1.3 | 2.3-15 | white / grey, drag 1-18 | slow layer so the slide has some lingering air |
| Repeat flipbook | 15370174971 (4x4) | 2 | 0.2-0.4 | 3.8-7 | near-black, speed 21.6 | |

### 5b. `IceTrail` (at the feet, 27 emitters)
| Role | Textures | Rate (/s) | Life | Size | Motion | Why |
|---|---|---|---|---|---|---|
| Ice debris | 15423959208 (4x4) | **119** | 0.58-0.83 | 2.25-2.5 | speed +-8, drag 9.6, pushed back by (0, 0, -4.7) | the main ice spray; a fixed backward acceleration in the disc's space drifts it behind the slider |
| Shards | 95522848974626 (8x8), 15841621175 (8x8), 13413826512 (8x8) | 12-25 | 0.1-2.2 | 0.9-3.1 -> 0 | speed 22-77, gravity -4 to -39, 90-155 deg cone | glassy chips thrown up and falling |
| Specks | 16349972603 (2x2), 15423959208 (4x4) | 22-48 | 0.3-1.6 | 2-4.9 | slow | sparkle |
| Frost smoke | 132035136984347, 100337334180959, 10180479311, 134776069006661 | 7-17 | 0.08-1.5 | 3.2-8.7 | speed up to 280, drag 19-38 (puffs shoot out and stop) | |
| Mist | 14919880888 (4x4) | 6 | 0.4-2.0 | 4.8 | | low ground haze |
| Flat shocks / wind | 134323380005873, 108159585520170, 18527700887, 136186507178613, 73708280456601, 108484710586973, 101114862189447, 135313241856086, 14973797453 (2x2) | 7.5-33 | 0.06-0.66 | 10.7-21 | flat on the ground, spins up to 3,400 deg/s, `Flat3d` blue at Brightness 55 | repeated ground pulses under the slider |
| Flash | 81677905571632 | 30 | 0.078 | 10.1 -> 0 | blue, Brightness 10 | |

About 450 particles/s at the feet and 450/s around the body for 1.8 s.

### 5c. Ice slab emitters (on each `IcePart`)
Five emitters authored Enabled: mist 6/s, smoke 7.4/s, specks 48/s, glass 25/s, specks 22.5/s, about 110/s per slab
for 1.8 s each. With a slab every 0.1 s, the trail adds up to ~2,000 particles/s at the end of the slide (18 slabs
emitting at once). This is the module's main cost.

## 6. Beams, sound, scripting
- **Beam**: one wide (18 -> 12.6 studs) FaceCamera beam (texture 80581895176084, Brightness 0.7, LightEmission 1,
  colour black -> white -> black, transparency 0.75 at its centre, TextureSpeed -1.1, 20 studs long) in
  `SlideModel`. The script enables only ParticleEmitters, so the beam never appears.
- **Sound**: startup pitched up 1.5; one ice crack per slab, every 0.1 s, 18 overlapping one-shots. `Ice2`
  (snd 10109483270, pitch 1.4) is never played.
- **Interval trail loop**: while a flag is true (cleared by a 1.8 s delay), raycast under the character, place an
  anchored slab, schedule its fade, wait 0.1 s. Spacing on the ground equals slide speed x 0.1 s.
- **Welding**: both the body rig and the foot disc are attached with WeldConstraints to the primary part after
  being pivoted, so they follow the slide.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Drop a surface-aligned object under a moving part every `interval` seconds for `duration` seconds.
local function dropTrail(root: BasePart, template: BasePart, duration: number, interval: number, params: RaycastParams)
	local rng = Random.new()
	local stopAt = os.clock() + duration
	task.spawn(function()
		while os.clock() < stopAt and root.Parent do
			local hit = workspace:Raycast(root.Position, Vector3.new(0, -8, 0), params)
			if hit then
				local onSurface = CFrame.lookAt(hit.Position, hit.Position + hit.Normal) * CFrame.Angles(math.rad(90), 0, 0)
				local piece = template:Clone()
				piece.Anchored = true
				piece.CFrame = onSurface
					* CFrame.new(rng:NextNumber(-2.5, 2.5), -0.5, rng:NextNumber(-2.5, 2.5))
					* CFrame.Angles(0, math.rad(rng:NextNumber(0, 360)), 0)
				piece.Size = Vector3.new(piece.Size.X, rng:NextNumber(1, 1.4), piece.Size.Z)
				piece.Parent = workspace
				task.delay(rng:NextNumber(0.3, 0.7), function()
					TweenService:Create(piece, TweenInfo.new(1, Enum.EasingStyle.Sine, Enum.EasingDirection.In),
						{ Size = Vector3.zero, Transparency = 1 }):Play()
				end)
				task.delay(2, piece.Destroy, piece) -- 0.7 + 1 s, plus margin
			end
			task.wait(interval)
		end
	end)
end
-- Values used: duration 1.8, interval 0.1.
```

## 7. Why it works, flaws, rules
Works:
- **Black streaks + one saturated blue element**: speed lines are black (dark dashes stay readable on snow and do not
  add glare); colour is reserved for the bow vortex and the ice.
- **Randomised copies**: one slab mesh, random height x1.0-1.4, offset +-2.5, yaw 0-360: no visible repetition.
- **Sine In fade** keeps the trail solid then collapses it, with a 0.3-0.7 s random start so slabs do not vanish in
  lockstep.

Flaws:
- ~2,000 particles/s at peak from slab emitters, plus 900/s from the body rigs; slabs keep emitting while they shrink
  to nothing. Disabling slab emitters when the shrink starts (0.3-0.7 s) instead of at 1.8 s would cut that by ~70%.
- 18 one-shot sounds in 1.8 s.
- Beam, `Ice2` sound and `IceTrail2` are dead content.
- Two `CanPlayEffect` calls with different ranges; the second is redundant.
- `Fire` blocks for 1.8 s.

Rules:
1. Slide/dash trails: spawn one surface-aligned object every 0.1 s, random offset +-2.5 studs, random yaw, sunk 0.5
   studs; start its fade after a random 0.3-0.7 s; fade with Size -> 0 and Transparency -> 1 over 1 s Sine In.
2. Stream body emitters for the dash duration with rates of 15-55/s for 1-6 frame streaks and 5-10/s for the
   bow element.
3. Use black for speed lines on bright surfaces; keep the colour for one feature.
4. Turn off a trail object's emitters when its fade begins.
5. Highlight pulse 0.2 / 0.15 / 0.35 s at the start of a transformation-like dash.

## Gaps
- The slide's movement and speed are server-driven and not in this module, so on-ground slab spacing (speed x 0.1 s)
  cannot be computed.
