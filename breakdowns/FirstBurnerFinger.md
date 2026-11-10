# FirstBurnerFinger

## 1. What the player sees
A pillar of red-orange fire erupts from the ground 9.5 studs in front of the caster: a white-hot 0.1 s flash, five
spinning cone/ring meshes that widen to 15-25 studs while rising, a thick stack of flat shock rings on the floor,
upward flame streaks, sparks and a scorch mark. A beat later a patch of small flames burns on the floor for 0.8 s
under a flickering point light and then dies out.

Category: **slam / AoE (ground eruption) with a lingering burn zone**. 121 script lines, 147 instances: 111
emitters (98 in the eruption, 12 streaming floor flames, all firing with zero stagger), 5 mesh layers, 1 light,
2 sounds.

## 2. Timeline
`s` = `Speed` param (animation speed multiplier).

| t (s) | what fires | values |
|---|---|---|
| 0 | Anchor computed | root CFrame * (0, -2.7, -9.5): 9.5 studs ahead, at foot level |
| 0 | Eruption part cloned | invisible 11.7 x 0.7 x 11.8 plate at the anchor; destroyed at 5.0 |
| 0 | Sound | fire burst `snd 698224146`, speed 0.9, vol 1, parented to the plate |
| 0 | Variant recolour | whole plate recoloured for the caster's ability variant |
| 0 | Particle burst | 98 emitters, every one EmitDelay 0 |
| 0 | Screen flash | 35 percent opaque (target transparency 0.65), in 0.015 / hold 0.005 / out 0.015 s, coloured with the plate colour (`#bc3c15` by default) |
| 0 | Contrast flash | colour correction to contrast 2, saturation -1, brightness 0.1, grey tint over 0.1 s, reversed from 0.05 s, removed at 0.25 s |
| 0 | Camera shake | intensity 50, range 60 studs, 0.4 s |
| 0 | 5 mesh layers | each placed 2.8 studs above the plate and tweened Start -> End over 0.5 / 0.6 / 0.9 / 1.1 / 1.25 s |
| 0.15 / s | Floor raycast | from the server-supplied spawn position + 1 stud, 4 studs down, ignoring characters and debris |
| 0.15 / s | Floor flames | plate aligned to the hit normal, lifted 0.15 studs; 12 emitters enabled; light on (Brightness 5, Range 10); destroyed 3 s later |
| 0.15 / s | Loop sound | `snd 7978653185`, speed 1.5, vol 0.4, destroyed after 0.8 s |
| 0.15 / s + 0.8 | Burn ends | emitters disabled; light Brightness and Range -> 0 over 0.35 s |
| ~1.25 | Last mesh gone | |
| ~3.3 | Last floor flame particle gone | lifetimes up to 2.35 s |
| ~4 | Scorch and cracks faded | residue lifetimes 2.5-4 s |
| 5.0 | Eruption plate destroyed | a few smoke/ember particles (up to 4.6 s) are cut slightly short |

Total: about **4 s** (impact 0.1 s, body 1.25 s, burn 0.95 s, residue to 4 s).

## 3. Camera, screen and lighting
- **Screen flash, 0.035 s total, 35 percent opacity, effect-coloured.** Two frames at 60 fps. Why: it is an impact
  frame, not a fade. It is short enough that it cannot hide gameplay, and tinting it with the (variant) fire colour
  makes the whole screen momentarily "lit by the fire". Not distance-gated inside this module.
- **Contrast flash, about 0.15 s visible.** Contrast 2 with saturation -1 turns the frame into a near black-and-white
  high-contrast image for a few frames, the classic manga impact frame, and makes the saturated orange that
  follows look richer by comparison (inferred).
- **Shake, intensity 50 (magnitude 2.5), range 60, 0.4 s.** A medium-heavy hit by this game's scale (15 light,
  45-60 heavy, 100 finisher). Range 60 is about four times the 15 stud visual radius so nearby fighters feel it.
- **PointLight on the burn patch**: `#ff4b27`, Brightness 5, Range 10, held 0.8 s then tweened to 0 in 0.35 s. Why:
  small flames (1-3 studs) do not light anything by themselves; a short-range warm light makes the floor and
  characters standing in the zone glow, which marks the area as still dangerous. Fading range and brightness
  together shrinks the pool of light instead of just dimming it.
- All three screen effects fire on the same frame as the burst and the meshes. Nothing leads the impact; the
  anticipation is in the character animation.

## 4. Mesh VFX
All five are Start/End pairs driven by the shared mesh-emit helper. Each model is pivoted so its **Start** part sits
2.8 studs above the plate centre (about 3 studs above the floor) with the plate's orientation; End keeps its
authored offset from Start. "Rise" and "yaw" below are End relative to Start. Part transparency tweens from the
start value to 1; easing applies to size, CFrame and transparency together.

| layer | mesh id | look | Start size | End size | rise | yaw swept | duration, easing | transparency |
|---|---|---|---|---|---|---|---|---|
| Mesh1 | mesh 119539621916735 | white Neon, double-sided | 1.25 x 3.03 x 1.25 | 19.6 x 4.84 x 19.6 | +2.5 | 148 deg | 0.5 s Cubic Out | 0.75 -> 1 |
| Mesh5 | mesh 4681227436 | orange `#ff5f33` Neon, double-sided, variant-coloured | 1.14 x 2.76 x 1.14 | 22.7 x 9.25 x 22.7 | +1.8 | 96 deg | 0.6 s Cubic Out | 0.5 -> 1 |
| Mesh4 | SpecialMesh mesh 16400873344 + decal tex 119777942303338 | yellow `#fffa64` at 10x HDR, variant-coloured | 0.52 x 3.41 x 0.52 (scale 0.12, 1.24, 0.12) | 14.6 x 8.78 x 14.6 (scale 3.41, 3.18, 3.41) | +2.4 | 158 deg | 0.9 s Cubic Out | 0 -> 1 |
| Mesh2 | mesh 4681227436 | off-white `#f8f8f8` Neon, double-sided | 2.80 x 1.46 x 2.80 | 24.5 x 9.41 x 24.5 | +1.2 | 133 deg | 1.1 s Quad Out | 0.8 -> 1 |
| Mesh3 | mesh 5922911630 | grey `#a3a2a5` Neon | 2.01 x 1.32 x 1.93 | 21.1 x 10.75 x 20.2 | +4.9 | 172 deg | 1.25 s Quad Out | 0.65 -> 1 |

Why these choices:
- **Size**: every layer starts as a thin column 0.5-2.8 studs wide and ends 15-25 studs wide: width grows 9-28x
  while height grows only 1.6-8x. A column that turns into a wide cup is the shape of a blast hitting the ground
  and spreading. End widths (14.6, 19.6, 21.1, 22.7, 24.5) are deliberately different so the rims do not coincide.
- **Position**: all rise 1.2-4.9 studs while expanding, so the stack lifts off the floor like heat. The slowest,
  greyest layer (Mesh3) rises most: it reads as smoke leaving.
- **Rotation**: each sweeps 96-172 degrees of yaw during its life. With Out easing most of the spin happens in the
  first third, so the texture streaks whip round at the start and settle, which is the read of a vortex losing
  energy. Different sweep amounts stop the layers moving as one rigid object.
- **Duration ladder** 0.5 / 0.6 / 0.9 / 1.1 / 1.25 s, brightest first: the white and orange layers are gone in
  0.6 s, the grey ones trail to 1.25 s. Hot core first, cool residue last.
- **Start transparency 0.5-0.8** on the neon layers: they never appear solid, so five overlapping shells do not
  white out the particles inside. The one decal layer (Mesh4) starts fully visible because its texture already
  has gaps.
- **Easing**: Cubic Out for the fast layers (harder snap), Quad Out for the slow ones (gentler drift).

## 5. Particle stack
Burst emitters only unless noted; all at t = 0. Common colour ramp: `#ff7765` -> `#ff5921` -> `#ff430a` ->
`#000000`, or flat `#ff3c1a`. Many flame layers pair that ramp-to-black with **negative LightEmission (-0.5 to -5)
and Brightness 10-60**: particles are drawn over-bright but not additively, so they keep their red hue instead of
adding up to white, and they finish dark like burnt-out embers rather than fading to transparent.

### 5a. Eruption (98 emitters)

| role | emitters | key textures | count each | lifetime (s) | size (studs) | motion | look |
|---|---|---|---|---|---|---|---|
| Core flash | 4 | tex 15556583761 (glow), 14501897518, 10556525755, 13348146849 | 1-2 | 0.09, 0.11, 0.15; one soft glow 1.23 | 0 -> 37; 37 -> 0; 22 -> 0 (squash 1 -> -3); 0 -> 12 | static, 1.1 studs above the plate | `#ff3c1a`, LE 1, Brightness 30-50 |
| Two-frame rings | 2 | tex 12911962998, 75656814683002 | 1, 2 | 0.031; 0.07-0.14 | 0 -> 27; 0 -> 12 | static | white Brightness 6; black |
| Ground shock rings | about 24 | tex 70395408679231, 114592278634521, 79011503859879, 91317851614358, 87860081484419, 70929015970253, 74406026456360, 124692159307028, 92949373282527, 14355738489 and others | 1-2 (one has 6) | 0.07-0.7, one 0.66-1.33 | 0 -> 11.5-31 | speed about 0, velocity-perpendicular on attachments rotated to lie flat | white, grey `#747474`, black, and red `#ff3c1a` with LE -1/-2 and Brightness 15-25; transparency floors 0.35-0.8 |
| Fire body (flipbooks) | 9 | tex 13712000835 (8x8), 11841348746, 15686804789, 13997926164, 16867490141, 17554467442 (all 4x4) | 8-15 | 0.14-1.3, one lingering 1.1-2.5 | 0 -> 3.7-9.2 | speed 9-50, drag 2.8-6, spread 360 or 100 | orange and one black copy (LE 0.8, Brightness 13) for dark flame cores |
| Upward jets | 9 | tex 16847138652, 17629991673, 117409052912937, 14961113153, 17410548229, 16192772255, 15413764911 | 3-12 | 0.08-1.0 | 0 -> 6-9, or 10 -> 0.65 | speed up to 100-258 with drag 10-51, spread +-10 to +-50, velocity-parallel, Squash 1-2.2 | Brightness 6-60, locked to part |
| Stretched smoke streaks | 4 | tex 11871320339, 11841348746 (4x4) | 4-9 | 0.12-0.86 (TimeScale 0.3) | 0 -> 8-13 | speed 16-117, drag 5-15, accel +9 to +47 up, velocity-parallel, Squash 0 -> 0.9 | white, LE 0.35-0.6, Brightness 0 |
| Sparks / specks | 10 | tex 5076152048, 8511527728, 13386858482, 13387960381, 13712002093, 15288826534 | 16-35 (total about 230) | 0.2-1.8, one 1.1-3.1 | peak 0.7-1.7, or 3.2 -> 0 | speed 19-134, drag 4.8-9.3, spread 360 or +-50; some rise (+17 to +38), one falls (-39) | LE -2 to -4, Brightness 10-25; one all-black copy |
| Rising rings | 3 | tex 15380148703, 92232979811632, 134414996752534 | 10, 10, 2 | 0.56-2.8 | 0 -> 10 | speed 2.5-100, drag 7.6, spread 7, flat | white LE 1, Brightness 0.04 (a faint heat shimmer) |
| Burst smoke | 8 | tex 73418054202064, 100702327080903, 127112981690465, 8684351794, 13712000835, 17554467442, 16177865104 | 1-21 | 0.13-1.2; black wisps 1.9-4.6 | 1.4 -> 8-23 | radial speed 61-137 with drag 9; one set falls (-64) | white LE 1 at Brightness 0.1 (grey-white), plus black |
| Dark accents | 5 | tex 16007411809, 15380148205, 11037291253, 8514111785, 10149702982 | 2-5 | 0.1-1.5 | 0 -> 13-22 | static, flat | black / `#2d2d2d` / `#4b4b4b` |
| Debris | 3 | tex 626588936, 11923617316, 15687490074 (4x4) | 5-6 | 1-2; 0.5-4.1 | 0.3-0.6 -> 0 | speed 45-150, gravity -89 to -100 | near-black `#15110f` |
| Residue (0.05 below the plate) | 7 | scorch tex 2828069358 (`#812f16`, Brightness 35); cracks tex 99197004872210, 17137667240, 138241506642100; dark tex 99911247720869, 13782458713; glow tex 15556583761 | 1 (3 for one) | 2.5; 4; 3; 0.5-1.5; 0.94 | constant 10.5-15 | static, flat | cracks LE 0.65-0.8, Brightness 0 |

Reads:
- **Value structure**: for almost every bright ring there is a grey and a black sibling with the same size and
  lifetime. That is why the eruption has visible edges instead of being an orange blob.
- **Lifetime tiers**: 0.03-0.15 s flash, 0.1-0.5 s rings and jets, 0.5-1.3 s fire and smoke, 2.5-4 s residue.
- **Radius**: shock rings end at 11-31 studs (most 22-27), meshes at 15-25, scorch at 13-15: the ground mark is
  about the size of the plate (hit area), the air effects overshoot it by roughly 2x.

### 5b. Floor flames (12 emitters, enabled for 0.8 s)

| role | n | textures | rate /s | lifetime | size | motion | look |
|---|---|---|---|---|---|---|---|
| Flame tongues | 2 | tex 133691891926583 (4x4) | 12, 4 | 0.74 | 0 -> 2.8 | speed 2.7-4.4 up | `#ff2c14`, Brightness 25; one copy ZOffset 4.1 |
| Flame licks / sparks | 4 | tex 10205180639, 16192772255, 14774464220, 17410548229 | 8-11 | 0.18-2.35 | peak 1.3-2.9 | speed 0-43, drag 0.5-8, slight rise | `#ff2f14`, LE -1 to -2.5, Brightness 15-50 |
| Heat smoke | 3 | tex 11841348746, 11871320339 | 20-52 | 0.09-0.61 (TimeScale 0.3) | 0 -> 4.8-5.9 | speed 5-48, accel +18 to +35 | white, Brightness 0, ZOffset -1 (behind flames) |
| Dark ground haze | 3 | tex 71746990601828 (2x2), 133691891926583 | 4.5-8 | 1.0-2.1 | 1.9-2.6 -> 4.8-6.6 | almost static, two flat | black, transparency 0.57-0.93 |

All emit from the plate's 11.7 x 11.8 footprint, so flames are scattered across the zone rather than in one clump.

## 6. Beams, trails, sound, scripting
- No beams or trails.
- **Sound**: one burst pitched down to 0.9 for weight; a quiet fire loop pitched up to 1.5 (crackle rather than
  roar) that is destroyed, not faded, after 0.8 s.
- **Params**: `Character`, `AbilityVariant`, `SpawnCF` (server-chosen ground point), `Speed`.
- **Two anchors**: the eruption is placed from the caster's root at fire time (root * (0, -2.7, -9.5)); the burn
  patch from the server's spawn CFrame with a ray to find the real floor. They agree only if the server uses the
  same 9.5 stud offset.
- **Surface alignment**: `CFrame.new(hit, hit + normal)` then a -90 degree pitch so the plate's top faces along the
  normal, plus 0.15 studs of lift against z-fighting.
- **Variant colouring** is applied to each clone before it is shown; mesh layers opt in with a `Color` attribute
  and the decal layer is recoloured through its decals.
- **Mesh loop**: every child of the mesh folder whose name contains "Mesh" is cloned, pivoted and fired, so adding
  a sixth layer needs no code.

```lua
--!strict
-- Burst now, then a short burn zone aligned to the floor.
local RAY = RaycastParams.new()
RAY.FilterType = Enum.RaycastFilterType.Exclude
RAY.FilterDescendantsInstances = { workspace.Living, workspace.Debris }

local function spawnBurnZone(groundGuess: Vector3, burnTime: number)
	local hit = workspace:Raycast(groundGuess + Vector3.yAxis, Vector3.new(0, -4, 0), RAY)
	if not hit then return end

	local zone = script.BurnZone:Clone() :: BasePart
	zone.CFrame = CFrame.lookAt(hit.Position, hit.Position + hit.Normal)
		* CFrame.new(0, 0, -0.15)            -- lift off the surface
		* CFrame.Angles(-math.pi / 2, 0, 0)  -- part's +Y along the normal
	zone.Parent = workspace.Debris

	local emitters = {}
	for _, d in zone:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d.Enabled = true
			table.insert(emitters, d)
		end
	end

	task.delay(burnTime, function()
		for _, e in emitters do e.Enabled = false end
		local light = zone:FindFirstChildOfClass("PointLight")
		if light then
			game:GetService("TweenService")
				:Create(light, TweenInfo.new(0.35), { Brightness = 0, Range = 0 })
				:Play()
		end
		task.delay(2.5, zone.Destroy, zone) -- longest particle lifetime
	end)
end
```

## 7. Why it works / what to steal
- **One-frame impact stack**: flash (0.035 s) + contrast flash (0.15 s) + shake (0.4 s) + 0.03-0.15 s core sprites
  37 studs wide all land together. Each lasts a different length, so the impact decays in steps, not all at once.
- **Meshes give the silhouette, particles give the texture.** Five translucent spinning shells define a clean cup
  shape; 98 emitters fill it.
- **Bright / grey / black triplets** for rings.
- **Negative LightEmission + high Brightness + ramp to black** keeps fire red.
- **Aftermath**: scorch, cracks and a small burn patch with its own light keep the location marked for 1-4 s.
- **Artist-driven**: every count, delay and mesh tween lives in attributes; the script is placement and timing.

Flaws:
- 98 emitters in one frame with zero EmitDelay: no internal sequencing, and a heavy single-frame spawn. Staggering
  the smoke and residue by 0.03-0.08 s would cost nothing and add a beat.
- Screen flash and contrast flash are not gated by distance in this module (only the shake has a range).
- `Speed` scales only the 0.15 s wait; mesh durations, shake and the 0.8 s burn are fixed.
- Two different position sources for the two halves of one effect.
- The loop sound is cut, not faded.
- Around 24 near-identical ring emitters with 1-2 particles each could be 8 without a visible change.
- No ground-colour sampling: dust and debris are the same on grass, sand or stone.

## Rules
1. Heavy ground hit recipe: screen flash 0.03-0.04 s at 30-40 percent opacity in the effect colour, contrast flash,
   shake 50 / 0.4 s / 60 stud range, all on the burst frame.
2. Mesh shells: start as a narrow column (0.5-3 studs), end 15-25 studs wide, rise 1-5 studs, sweep 90-170 degrees
   of yaw, Out easing, start transparency 0.5-0.8 for neon shells.
3. Ladder mesh durations (0.5, 0.6, 0.9, 1.1, 1.25 s), hottest colour shortest.
4. Give every bright ring a grey and a black twin.
5. For fire, use LightEmission below 0 with Brightness 10-60 and a colour ramp ending in black.
6. Tier lifetimes: flash under 0.15 s, rings and jets 0.1-0.5 s, body 0.5-1.3 s, residue 2.5-4 s.
7. Lingering zones: stream small flames across the whole footprint, add a PointLight (Brightness 5, Range about
   the zone radius), and end by disabling emitters and tweening the light to 0 in 0.35 s.
8. Align ground effects to the raycast normal and lift 0.1-0.2 studs.
9. Recolour clones before parenting them.

## Anti-patterns seen
- Everything on one frame with no EmitDelay.
- Ungated full-screen effects.
- Partially applied speed scaling.
- Client-derived and server-derived anchors mixed in one effect.
- Many duplicate low-count emitters.

## Gaps
- The variant recolouring helper was not read; which properties it changes per variant is not documented here.
- Whether the dispatcher range-gates this module before calling it is outside this module's script.
- Mesh and texture appearance (cone, ring, vortex) is inferred from sizes, names and motion; images not viewed.
- The decal layer's starting transparency uses the mesh helper's default because no decal start attribute is set.
