# BossZoneIndicator_Circle

91 script lines, 6 instances: one Model with three MeshParts and one SurfaceLight. No emitters, beams or sounds of its
own (the centre icon and warning sound come from the shared danger-marker module). The circular sibling of
`BossZoneIndicator_Box` (see `breakdowns/BossZoneIndicator_Box.md`); the interesting difference is that this one
**shows time remaining**.

## 1. What the player sees
A red disc appears on the floor under a boss attack: a shimmering ring marks the edge, a faint red fill covers the
area and **shrinks linearly to the centre over the telegraph time**, a red pool of light tints everything inside,
and a danger icon with a warning sound sits at the centre. When the fill reaches zero the attack lands; the ring
fades over 0.75 s and the light dies.

**Category:** environment / telegraph (AoE warning).

Params: `{ CFrame, Size (Vector3, X and Z used as the diameters), Duration (default 0.75), color? }`.

## 2. Timeline
`D` = `Duration`.

| t (s) | Fires | Values |
|---|---|---|
| 0 | Ground snap | shared lowest-point helper: one ray **10 studs** straight down from `CFrame` (ignores characters, debris, area markers), then +0.75 studs up |
| 0 | Template cloned and sized | `Fill` and `OuterRing` -> (X, 1, Z); `Light` slab -> (X/2, 1, Z/2) |
| 0 | Optional recolour | flat colour on emitters/beams/trails and lights only (see flaws) |
| 0 | Pivot (pivot = `Fill`) and parent | full strength on the first frame, no fade-in |
| 0 -> D | `Fill` Size -> (0,0,0) | dispatcher Tween, **Linear**, Heartbeat-stepped |
| 0 | Shared danger marker at the model's primary part | icon particles + warning sound, 2.5 s on its own timer |
| D | SurfaceLight Brightness and Range -> 0 | over **D** again (dispatcher default Sine InOut) |
| D | `Fill` and `OuterRing` Transparency -> 1 | 0.75 s, Quad Out (dispatcher default for object lists) |
| D + 1 | Model destroyed | with D > 1 the light fade is cut off before it ends |

Total: **D + 1 s** (1.75 s at the default). Readable part: 0 to D (countdown), then a 0.75 s fade overlapping the
attack.

## 3. Camera, screen and lighting
No camera effects (correct for a telegraph: it must not move the view the player needs to dodge with).

**SurfaceLight**: `#ff0000`, Brightness 0.5, Range 60, **Angle 35**, Face Bottom, on an invisible disc slab hung
**23.3 studs** above the fill centre (template positions). The slab is resized to half the zone's diameter.

Footprint estimate: the pool's radius is about half the slab plus `height * tan(angle)` = 0.25 * diameter + 23 * 0.70
= 0.25 * diameter + 16 studs. At the template's 40-stud diameter: 10 + 16 = 26 studs radius against a 20-stud zone,
so the light spills about 6 studs past the ring, softened by the cone falloff (geometry estimate, not measured).

Contrast with the box: the box uses the full-size slab, Angle 15 and 25 studs height (overhang 25 * tan 15 = 6.7
studs). Both end up with a few studs of spill. The circle's half-size slab with a wide cone makes a softer, rounder
pool, which suits a disc (inferred). Neither scales the hang height with the zone size, so small zones get a pool much
larger than themselves (a 10-stud circle gets a pool about 37 studs across by the same estimate).

## 4. Mesh VFX

| Layer | Mesh | Material | Colour | Template size | Runtime size | Transparency | Motion |
|---|---|---|---|---|---|---|---|
| `Fill` | 7337203849 (flat disc / cylinder) | Neon | `#ff5a5a` | 40 x 2 x 40 | (X, 1, Z) -> 0 over D Linear | 0.92 -> 1 at D over 0.75 s | the countdown |
| `OuterRing` | 12640007832 (thin ring) | ForceField | `#ff5a5a` | 40 x 2 x 40 | (X, 1, Z), static | 0 -> 1 at D over 0.75 s | ForceField's built-in animated shimmer |
| `Light` | 7337203849 | ForceField, Transparency 1 | `#ff5a5a` | 25 x 0.85 x 25 | (X/2, 1, Z/2) | invisible | carries the SurfaceLight |

Heights in the template: ring centre 0.42 studs below the fill centre, light slab 23.3 studs above.

Why each choice:
- **Neon at 0.92 transparency** for the fill: a very faint additive-looking wash. It must tint without hiding the
  floor (a 0.5 fill would hide terrain detail and other telegraphs under it) (inferred).
- **Linear shrink to the centre**: the area left filled is exactly the time left. Linear is right here; an eased
  shrink would lie about the remaining time at the ends. The fill shrinks toward the centre rather than the ring
  growing inward, so the boundary never moves; only the timer does.
- **ForceField ring at Transparency 0**: ForceField renders as an animated, angle-dependent shimmer, so the edge
  looks alive with no script and no scrolling texture. Same job as the box's scrolling beam walls, but flat on the
  floor, so it does not show from far away or behind cover as well as the box's 5-stud walls.
- **Ring 0.42 studs below the fill**: the fill draws over the ring's inner edge and the two do not z-fight
  (inferred).
- **+0.75 stud lift** after the ground snap: clears uneven ground and floor decals; same value as the box.

## 5. Particle stack
None owned. The shared danger marker supplies the centre icon (see `BossZoneIndicator_Box.md`).

## 6. Beams, sound, scripting
No beams or sounds of its own. The warning sound is the danger marker's.

### Box vs circle

| | Box | Circle |
|---|---|---|
| Edge | 4 beams turned sideways, 5-stud walls, gradient up, TextureSpeed 5, Brightness 25 | 1 flat ForceField ring mesh |
| Inside | nothing but light | Neon fill at 0.92, shrinking |
| Time cue | none | linear fill shrink over D |
| Light | 15 degree cone, full-size slab, 25 studs up | 35 degree cone, half-size slab, 23 studs up |
| Exit | walls stepped out in about 0.15 s (frame-based), light 0.35 s | ring 0.75 s Quad Out, light over D |
| Recolour | beams and light | light only (meshes stay red) |
| Script | resizes 8 attachments and 4 beam widths | resizes 3 parts |

Best of both: the box's walls (read from any angle) and short exit, plus the circle's countdown fill.

```lua
--!strict
local TweenService = game:GetService("TweenService")

type DiscTelegraph = { cframe: CFrame, diameter: number, duration: number?, color: Color3? }

local template = script.DiscTelegraph :: Model -- Fill (Neon disc), Ring (ForceField ring), LightSlab + SurfaceLight
local GROUND_RAY = 10
local LIFT = 0.75

local function groundSnap(cf: CFrame, params: RaycastParams): CFrame
	local hit = workspace:Raycast(cf.Position, Vector3.new(0, -GROUND_RAY, 0), params)
	return if hit then cf + Vector3.new(0, hit.Position.Y - cf.Position.Y + LIFT, 0) else cf
end

local function showDiscTelegraph(p: DiscTelegraph, rayParams: RaycastParams)
	local duration = p.duration or 0.75
	local model = template:Clone()
	local fill = model:FindFirstChild("Fill") :: BasePart
	local ring = model:FindFirstChild("Ring") :: BasePart
	local slab = model:FindFirstChild("LightSlab") :: BasePart
	local light = slab:FindFirstChildOfClass("SurfaceLight") :: SurfaceLight

	fill.Size = Vector3.new(p.diameter, 1, p.diameter)
	ring.Size = fill.Size
	slab.Size = Vector3.new(p.diameter / 2, 1, p.diameter / 2)
	if p.color then
		fill.Color, ring.Color, light.Color = p.color, p.color, p.color -- recolour the meshes too
	end
	model:PivotTo(groundSnap(p.cframe, rayParams))
	model.Parent = workspace

	-- the countdown: linear, so remaining area == remaining time
	TweenService:Create(fill, TweenInfo.new(duration, Enum.EasingStyle.Linear), {
		Size = Vector3.new(0, 1, 0),
	}):Play()

	task.delay(duration, function()
		local out = TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(ring, out, { Transparency = 1 }):Play()
		TweenService:Create(light, TweenInfo.new(0.35), { Brightness = 0, Range = 0 }):Play()
		task.wait(0.5)
		model:Destroy()
	end)
end
```

## 7. Why it works, flaws, rules
Works:
- **Where and when.** The ring answers where, the shrinking fill answers when. The box answers only where.
- **Cheap**: 3 parts and 1 light, no emitters, no per-frame script work beyond one tween.
- **Exact footprint** from the attack's own CFrame and size, as in the box.

Flaws:
- The `color` parameter recolours only emitters, beams, trails and lights. The template has none of the first three,
  so a custom colour changes only the light; the fill and ring stay red.
- The danger marker's colour is read from the dispatcher context instead of the params (same bug as the box).
- If `Duration` is nil, the delay falls back to 0.75 but the tweens receive nil durations.
- The light fade reuses D as its length; with D > 1 the model is destroyed mid-fade.
- The 0.75 s ring fade overlaps the attack's own impact VFX; the box's 0.15 s exit leaves the impact frame clean.
- A flat ring is invisible from low angles and behind props; it has no vertical element.

Rules:
1. Every telegraph longer than about 0.5 s should show time remaining. A linear fill shrinking to the centre over the
   full duration is the simplest readable timer.
2. Keep the boundary static and animate only the timer element.
3. Fill: Neon at about 0.9 transparency. Edge: an animated material (ForceField) or a scrolling texture.
4. Project a low-brightness (0.5) coloured SurfaceLight from 23-25 studs up; Angle 15 with a full-size slab for
   sharp boxes, Angle 35 with a half-size slab for soft discs. Scale the hang height with the zone if zones vary a
   lot in size.
5. Snap to ground with a 10-stud ray, lift 0.75 studs; offset stacked flat layers by about 0.4 studs vertically.
6. Exit within 0.15-0.35 s of the hit time so the impact owns the frame.
7. When adding a colour parameter, make sure it reaches every visible layer, including BaseParts.

Anti-patterns seen: recolour helper that skips the part classes the template actually uses; parameter read from the
wrong table; reusing the telegraph duration as a fade duration; an exit fade that outlives the hit.

## Gaps
- Mesh ids 7337203849 and 12640007832 were not viewed; "disc" and "ring" are inferred from names and use.
- The light-pool size is a geometry estimate from SurfaceLight Angle and height, not a measurement.
