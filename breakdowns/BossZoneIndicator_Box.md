# BossZoneIndicator_Box

## 1. What the player sees
A red rectangular "danger zone" appears on the floor: four glowing walls, 5 studs high, that fade upward and scroll,
enclosing the exact footprint of an incoming boss attack, with a red wash of light on the ground inside and a danger
icon plus warning sound at its centre. It holds for the telegraph time, the walls blink out in about 0.15 s and the
light dies over 0.35 s.

Category: **environment / telegraph (AoE warning)**. 119 script lines, 33 instances, zero particle emitters of its
own (the danger icon comes from a separate shared module).

## 2. Timeline
`D` = `Duration` param (default 0.75 s).

| t (s) | what fires | values |
|---|---|---|
| 0 | Ground snap | raycast 10 studs straight down from the requested CFrame; the zone is placed on the hit height + 0.75 studs |
| 0 | Template cloned, resized | floor part and light part set to (Size.X, 0, Size.Z); 4 beam widths set to the matching edge length; 8 attachments moved to the edge midpoints at y = 0 and y = 5 |
| 0 | Recolour (optional) | if a `color` param is given every Beam/Trail/Emitter gets a flat ColorSequence of it and every light gets it |
| 0 | Shared danger marker | danger icon particles + warning sound, attached to the zone's primary part (lives 2.5 s on its own timer) |
| 0 | Parent to the debris folder | everything is visible at full strength on the first frame, there is no fade-in |
| D | Beams fade | each beam's Transparency replaced by a flat value stepped 0.2 -> 1.0 in +0.1 increments, one per frame (9 steps, about 0.15 s at 60 fps) |
| D | Light fade | SurfaceLight Brightness and Range -> 0 over 0.35 s (Quad Out) |
| D | Emitters off | any ParticleEmitter in the clone is disabled (template has none; this is future-proofing) |
| D + 1 | Destroy | whole model removed |

Total length: **D + 1 s** (1.75 s with the default), of which the readable part is D + about 0.15 s.

## 3. Camera, screen and lighting
- No shake, flash, FOV or post effect. Correct for a telegraph: the warning must not disturb aim or hide the thing
  the player has to read (inferred).
- **SurfaceLight**: red `#ff0000`, Brightness 0.5, Range 60, Angle 15, Face = Bottom, on an invisible slab the size
  of the zone hung about 25 studs above the floor part (template: slab centre 25.2 studs above the floor part
  centre). Why: a downward-facing surface light with a narrow 15 degree cone projects a rectangle of red onto
  whatever is below, so floor, props and characters inside the zone are tinted and the footprint is readable even
  when the walls are occluded or seen from directly above. Low brightness (0.5) tints without blowing out. It is the
  only element that survives the wall fade, so the zone "cools down" over 0.35 s instead of popping.

## 4. Mesh VFX
None. The walls are beams (below), which is the right call: a beam quad stretches to any length for free and scrolls
its texture, a mesh would need per-axis scaling and UV work.

## 5. Particle stack
None owned by this module. The centre icon is produced by the shared danger-marker module (clones an attachment of
emitters onto the given part, scales them by an optional size multiplier, recolours for an "unavoidable" variant,
emits once, plays the shared warning sound, cleans up after 2.5 s).

## 6. Beams, sound, scripting

### Beams (the four walls)
| property | value | why |
|---|---|---|
| count | 4, one per edge | a box outline |
| texture | tex 111126342580513 (vertical streak / gradient wall) | |
| TextureSpeed | 5 | constant upward scroll: motion makes a static shape read as "active / dangerous" |
| Color | flat `#ff0000` | universal danger colour, overridable per attack |
| LightEmission / Brightness | 1 / 25 | additive and far over-bright so the outline cuts through any floor colour and bloom makes it glow |
| Transparency | 0 at the floor -> 1 at the top | wall is solid where it marks the boundary and dissolves upward, so it never hides characters behind it |
| Width0 = Width1 | the edge length (template 100) | the beam is used sideways: its *length* is the 5 stud wall height and its *width* is the edge length |
| FaceCamera | off | the wall must stay a fixed plane in the world |
| Attachments | two per edge, at the edge midpoint, y = 0 (template -0.8) and y = 5, rolled 90 degrees about Z and yawed to face outward | the 90 degree roll turns the beam's width axis horizontal along the edge |

Hierarchy convention that drives the resize code: `CaptureZone/<Axis>/<Sign>/<Level>` where Axis is `X` or `Z`,
Sign is `1` or `-1`, Level is `0` (bottom) or `1` (top). Each leaf attachment holds an empty marker folder so the
script can find them. Position = `sign * Size[axis] / 2` on that axis, `max(0, level * 5)` on Y. Beams are named
after the axis whose length they must span (`X` beams sit on the +-Z edges and get width Size.X, and vice versa).

### Sound
Only the shared warning sound from the danger marker (optional there via a `PlaySound = false` flag). No loop.

### Scripting technique
- **Params**: `CFrame` (centre and yaw of the box), `Size` (Vector3, only X and Z used), `Duration` (default 0.75),
  `color` (optional Color3).
- **Data-driven resize**: nothing about the shape is hardcoded except the 5 stud wall height; names in the template
  encode which axis and sign each attachment belongs to.
- **Ground snap** with a short (10 stud) downward ray that ignores characters, debris and area markers, then a
  0.75 stud lift so the wall base does not z-fight or sink into uneven terrain.
- **Cleanup**: one delayed closure: stop, fade, wait 1 s, destroy.

Fresh generic version of the technique:

```lua
--!strict
local TweenService = game:GetService("TweenService")

type BoxTelegraph = { cframe: CFrame, size: Vector3, duration: number?, color: Color3? }

local WALL_HEIGHT = 5
local template = script.BoxTelegraph :: Model -- Floor part with 4 beams + 8 attachments, LightSlab with a SurfaceLight

local function showBoxTelegraph(params: BoxTelegraph)
	local model = template:Clone()
	local floor = model:FindFirstChild("Floor") :: BasePart
	local half = Vector3.new(params.size.X / 2, 0, params.size.Z / 2)

	-- attachments carry attributes instead of name-encoded paths
	for _, inst in model:GetDescendants() do
		if inst:IsA("Attachment") and inst:GetAttribute("Axis") then
			local axis = inst:GetAttribute("Axis") :: string -- "X" or "Z"
			local sign = inst:GetAttribute("Sign") :: number -- 1 or -1
			local top = inst:GetAttribute("Top") :: boolean
			local y = if top then WALL_HEIGHT else 0
			inst.Position = if axis == "X" then Vector3.new(sign * half.X, y, 0) else Vector3.new(0, y, sign * half.Z)
		elseif inst:IsA("Beam") then
			local span = if inst:GetAttribute("Spans") == "X" then params.size.X else params.size.Z
			inst.Width0, inst.Width1 = span, span
			if params.color then inst.Color = ColorSequence.new(params.color) end
		elseif inst:IsA("SurfaceLight") and params.color then
			inst.Color = params.color
		end
	end

	floor.Size = Vector3.new(params.size.X, 0.05, params.size.Z)
	model:PivotTo(params.cframe)
	model.Parent = workspace.Debris

	task.delay(params.duration or 0.75, function()
		local fade = TweenInfo.new(0.15, Enum.EasingStyle.Linear)
		for _, inst in model:GetDescendants() do
			if inst:IsA("Beam") then
				-- time-based fade (not per-frame steps) that keeps the vertical gradient
				local alpha = Instance.new("NumberValue")
				alpha.Changed:Connect(function(a)
					inst.Transparency = NumberSequence.new(a, 1)
				end)
				TweenService:Create(alpha, fade, { Value = 1 }):Play()
			elseif inst:IsA("SurfaceLight") then
				TweenService:Create(inst, TweenInfo.new(0.35), { Brightness = 0, Range = 0 }):Play()
			end
		end
		task.wait(1)
		model:Destroy()
	end)
end
```

## 7. Why it works / what to steal
- **Exact footprint**: the indicator is generated from the same Size/CFrame the hitbox uses, so what the player sees
  is what will hit. A telegraph that is approximate teaches players to distrust it.
- **Three redundant reads** of the same area: outline walls (silhouette from the side), projected light (read from
  above and on characters), centre icon + sound (attention grab even off-screen).
- **Walls fade upward** so the box never blocks sight of the boss or the player inside it.
- **Cheap**: 4 beams + 1 light, no emitters, so many zones can overlap in a boss fight.
- **Short exit** (0.15 s walls, 0.35 s light): the attack lands at D; the telegraph must be gone so the hit VFX owns
  the frame.

Flaws:
- The wall fade is one step per frame, so it lasts about 0.15 s at 60 fps but 0.04 s at 240 fps and 0.3 s at
  30 fps, and it replaces the vertical gradient with a flat transparency (the top edge pops to visible for a frame
  at 0.2). Use a time-based tween that keeps the gradient.
- No fade-in or grow-in: the zone pops to full strength. A 0.1 s width or transparency ramp would read as
  "appearing" rather than "teleported in" and gives one extra beat of anticipation.
- The colour passed to the danger marker is read from the wrong table (the dispatcher context instead of the
  params) and the marker does not take a colour anyway, so the icon ignores the zone's custom colour.
- Floor and light parts are sized with Y = 0 and rely on the engine clamping to its minimum.
- Path-encoded data (`X/-1/0`) is compact but fragile; attributes are clearer.
- Nothing communicates *time remaining* (no fill, no shrinking ring). The player knows where but not when.

## Rules
1. Build a telegraph from the hitbox's own CFrame and size. Never author a fixed-size indicator and hope it matches.
2. Use beams turned sideways for straight walls: length = wall height (5 studs here), width = edge length. One
   template then fits any rectangle.
3. Fade the wall to fully transparent at the top and keep it opaque at the floor.
4. Scroll the wall texture (speed about 5) so the shape feels live.
5. Over-brighten the outline (LightEmission 1, Brightness 20+) and add a low-brightness (0.5) coloured light
   projected onto the floor so the zone reads from any camera angle.
6. Snap to the ground with a short ray and lift 0.5-1 stud.
7. No camera effects on telegraphs.
8. Exit fast: walls gone within 0.15 s of the telegraph end, light within 0.35 s, destroy 1 s later.
9. Default telegraph 0.75 s; let the caller override.

## Anti-patterns seen
- Per-frame stepped fades (frame-rate dependent).
- Passing a parameter from the wrong table so a feature silently does nothing.
- Zero-size parts.
- Popping in at full strength with no intro beat and no countdown cue.

## Gaps
- The texture image itself was not viewed; "vertical streak / gradient wall" is inferred from how it is used.
- The danger marker's own emitters and sound belong to another module and are not broken down here.
