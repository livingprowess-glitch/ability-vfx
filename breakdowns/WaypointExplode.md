# WaypointExplode

44 script lines, 72 instances: 61 emitters, 1 PointLight, 1 sound. The textbook "one-shot burst" module: clone,
place, recolour, emit, sound, fade the light.

## 1. What the player sees
A placed marker detonates in a warm 30-stud flash with dark smoke streaks, sparks and a brief pool of orange
light. **Category:** slam / AoE burst.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Burst part cloned at `CFrame`, variant recolour applied, all 61 emitters emitted (no delays) | destroyed at 3 s |
| 0 | Sound 139210252225248 parented to the burst part | |
| 0-0.4 | PointLight tween | Brightness 2 -> 0, Range 20 -> 0 |
| 0.06-0.2 | Flash layers end | |
| 0.8-1.4 | Smoke and glow layers end | |
| 2.3 | Last spark dies | |

Total ~1.4 s of readable effect, 2.3 s with stragglers.

## 3. Camera, screen, lighting
No shake or flash is fired here (the ability's hit logic adds them). One PointLight, peach #ffaa7f, Range 20,
Brightness 2, starts at full on frame 0 and collapses to nothing in 0.4 s. 0.4 s is about twice the life of the
flash sprites (0.06-0.2 s): the ground stays lit just long enough to register after the white frame, then is gone
before the smoke phase, so the smoke is not lit from inside.

## 4. Mesh VFX
None.

## 5. Particle stack
Authored colour is one peach tone on nearly every emitter (it is a neutral base for the variant recolour).
`EmitCount` values are fractional (0.7, 1.4, 2.1, 3.5, 10.5...), i.e. the rig was globally scaled by 0.7 after
authoring. See flaws.

| Role | Textures | Count (authored x 0.7) | Life | Size | Light | Why |
|---|---|---|---|---|---|---|
| White-out frame | 88294356550483 | 0.7 | 0.06 | 25 -> 0 | LightEmission -5, Brightness 25, RotSpeed -1500, ZOffset 4 | 4-frame core; negative LightEmission keeps it the base colour rather than white. |
| Impact frames | 16892268625, 16892228336, 13801373992 (2x2), 14379750639 (4x4), 13853120945 | 0.7-2.1 | 0.1-0.2 | 15-42 -> ~1 or 0 -> 17-23 | Brightness 15-25, ZOffset 3-5 | Half shrink (big -> 0), half grow (0 -> big) over the same 0.1-0.15 s: the shape inverts instead of just scaling. |
| Dark impact | 16467648320, 16467645316 (4x4), 14364640501 (4x4) "black" | 0-7 | 0.1-0.4 | 2 -> 12-18 | LightEmission -1, ZOffset -2 | Drawn behind (ZOffset -2) as the dark backing for the bright frames. |
| Directional slam | 13997926164 (4x4) x2, 15343221274 (4x4) | 3.5-6.3 | 0.1-0.65 | 0 -> 17-34 | Brightness 0, yellow #ffd186 -> #ffc146, speed 149-174 with drag 22-32 | Brightness 0 = unlit dark shapes shooting out ~5 studs and stopping. |
| Muzzle-style spike | 12363833757, 15343221274 | 0.7 | 0.085-0.34 | 0 -> 8-10 | Squash to -3 | A directional jet along the attachment (rotated 87 degrees: pointing up from the ground). |
| Glows | 96288653875185, 17844277603, 11751891032, 2286345527, 13417142950 | 0.7-3.5 | 0.2-0.77 | 17-31 | Brightness 1-20 at 89-98% transparency | Five huge near-invisible sprites; summed they make a soft 30-stud bloom with no visible edge. |
| Rings / wind | 16353111554, 113773032724838 (4x4), 16659993490 (4x4), 132520323071403 | 0.7-1.4 | 0.2-1.5 | 0 -> 15-29 | white, 5-9% or opaque->fade | |
| Smoke streaks | 17789739351 (4x4), 11866744589 (4x4) | 4.9-11.3 | 0.25-1.36 | 0 -> 8.9 | grey #5b5b5b and near-black #111111, Brightness 0-1, speed 41-113, drag 9-12 | VelocityParallel with negative Squash: smoke drawn as radial streaks, not puffs. Baked TimeScale 0.65. |
| Flames | 11858203067 (4x4) | 3.5 | 0.3-0.76 | 3.2 -> 5.6 | speed 28-50, drag 7 | |
| Sparks | 16879808635, 16879804431, 15316530495 | 5.6-10.5 | 0.2-2.3 | 0 -> 0.9-2.4 -> 0 | Brightness 15-35 | The 2.3 s ones fall (gravity -7.6): last thing alive. |
| Rising specs | 13712002093 | 3.5 | 0.6-2.1 | 5.6 -> 0 | acceleration +34 up | |

Layout: 5 attachments: a centre 1.7 studs below the part (ground level), one 1.2 studs above, and a rotated branch
holding the 25-emitter impact group and 14-emitter wind group 1.3 studs along its axis. Three heights give the
burst vertical depth.

## 6. Beams, sound, scripting
- No beams or trails. One sound, parented to the burst part so it is positional and cleaned up with it.
- **Variant recolour before emit**: a shared helper maps (ability name, variant) to a palette and rewrites the
  template clone. The module itself contains no colours.
- **Generic light fade**: the script does not name the light; it loops every PointLight under the clone and sends
  each to the dispatcher's `Tween` with Brightness 0 and Range 0 over 0.4 s. Adding a second light to the template
  needs no code change.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Collapse every light under `root` to nothing.
local function fadeLights(root: Instance, seconds: number)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, item in root:GetDescendants() do
		if item:IsA("PointLight") or item:IsA("SpotLight") or item:IsA("SurfaceLight") then
			TweenService:Create(item, info, { Brightness = 0, Range = 0 }):Play()
		end
	end
end
```

## 7. Why it works, flaws, rules
Works: 44 lines; everything interesting is authored. Shrinking and growing impact frames together, dark backing at
negative ZOffset, smoke as streaks, light gone before the smoke.

Flaws:
1. Fractional `EmitCount`. `Emit` takes an integer; 0.7 becomes 0 and 1.4 becomes 1, so every layer authored with
   a count of 1 (the white-out frame, both glows, one impact frame, the jet) emits nothing after the 0.7 scale
   (inferred from the attribute values; the engine truncates). If the look was approved after scaling, those
   layers are simply dead; if before, the shipped burst is missing its core.
2. Destroy at 3 s is fine for 2.3 s particles but leaves only 0.7 s margin.

Rules:
1. One-shot burst skeleton: clone -> CFrame -> recolour -> parent -> emit -> sound on the part -> fade lights.
2. Light: full on frame 0, Brightness and Range to 0 in ~0.4 s (about 2x the flash sprite life).
3. Pair each growing impact frame with a shrinking one of the same duration.
4. Put dark layers at ZOffset -2, bright at +3 to +5.
5. Never scale emit counts with a multiplier that produces fractions; round up, minimum 1.
6. Use three attachment heights (ground, centre, above) for any burst over 20 studs.
