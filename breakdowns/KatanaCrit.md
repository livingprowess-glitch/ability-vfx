# KatanaCrit

73 script lines, 19 instances (9 emitters, 2 decal-mesh parts). The smallest of the three weapon critical-hit
modules and the oldest in style: two hand-scripted decal meshes, no sound, no light.

## 1. What the player sees
A pale cone of rushing air stretches forward from the swordsman, then 0.15 s later a flat circular shock decal pops
8.5 studs ahead with a light shake. **Category:** slash / dash thrust (weapon critical).

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Rush cone placed at `CFrame * (0, 0, -3)`, rotated (0, 90, 180) deg | decal transparency forced to 0.4 |
| 0-0.25 | Rush cone tween | decal 0.4 -> 1; mesh scale x (1.45, 1.15, 1.15) |
| 0.15 | Shake | Intensity 10, 0.2 s, range 40 studs |
| 0.15 | End disc placed at `CFrame * (0, 0, -8.5)`, rotated (-90, 180, 0) deg | decal starts at 0.5 |
| 0.15-0.42 | End disc tween | decal -> 1; mesh scale x 1.3 uniform, 0.27 s |
| 0.15 | Particle part cloned at the same point | never emitted (see flaws); destroyed at 3.15 |
| 0.5 / 0.65 | Rush cone / end disc destroyed | 0.5 s after spawn each |

Visible length 0.42 s.

## 3. Camera, screen, lighting
One shake: Intensity 10 for 0.2 s inside 40 studs, at 0.15 s, on the frame the forward disc appears. It is the
smallest shake in group A (house small-event value is 15; the newer crit modules use 25-50). No flash, no light.

## 4. Mesh VFX

| Layer | Mesh / decal | Start | End | Time | Why |
|---|---|---|---|---|---|
| Rush cone | SpecialMesh 8501563708 (scale 0.295, 0.211, 0.204; part 6.75 x 6.3 x 6.3), decal 10269759573 on Top face | 3 studs ahead of the root, long axis along the attack | 45% longer, 15% wider | 0.25 s, dispatcher default easing | Stretching 3x more along the travel axis than across it is what makes a static decal read as a streak moving forward. Starting at 40% opacity instead of 0 gives a hard first frame. |
| End disc | SpecialMesh 18739246604 (scale 0.009, 0.017, 0.008; part 7.7 x 11.6 x 7.1), decal 132618291249051, grey #c3c3c3 | 8.5 studs ahead, turned to face back along the attack | 30% larger | 0.27 s | The disc is perpendicular to the thrust, so from the default third-person camera it is seen edge-on to three-quarter: a ring of pressure at the tip. 8.5 studs = the weapon's reach plus about one character width. |

The cone leads by 0.15 s and the two fades overlap for 0.1 s: wind first, impact second, never both at full
strength.

## 5. Particle stack (authored but not fired)

| Role | Texture | Count | Life | Speed/Drag | Size | Notes |
|---|---|---|---|---|---|---|
| Dust | 6741906057 | 10 | 0.7-1.1 | 0-50 / 6, accel 10 backward | 0 -> 5 | grey, peak opacity 27%, 3 studs below the point (ground) |
| Chips | 15740276373 (2x2 random frame) | 10 | 0.4-0.6 | 0-80 / 6 | 0 -> 0.25 -> 0 | LightEmission -1, baked TimeScale 0.85 |
| Wind sheets | 14329791140 (4x4), 10859315454 | 4 + 4 + 3 | 0.35-1.6 | -15 to -5 (moves backward) / 6 | 0 -> 7.5-10.8 | peak opacity 14-18%, VelocityPerpendicular, 4.7 studs ahead |
| Wave rings | 17771408658, 17604029439, 17820043242, 8214517543 | 1-4 each | 0.2-1.0 | ~0 | 0 -> 9.7-13.5 | 96-98.5% transparent with Brightness 6-10: additive rings that only show as a faint lens |

Recipe worth keeping: very transparent (0.96-0.985) rings at Brightness 6-10 give a refraction-like shimmer
without any visible texture edge.

## 6. Beams, sound, scripting
No beams, trails or sounds. The module is a straight-line script: place, tween through the dispatcher's generic
`Tween` effect, wait 0.15 s, place the second mesh. Everything is positioned from a single `CFrame` param captured
by the server, so the effect stays where the attack started even if the character moves.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Stretch-and-fade streak: longer along `travelAxis` than across it.
local function streak(template: BasePart, at: CFrame, stretch: Vector3, seconds: number)
	local part = template:Clone()
	part.CFrame = at
	part.Parent = workspace
	local mesh = part:FindFirstChildWhichIsA("SpecialMesh") :: SpecialMesh
	local decal = part:FindFirstChildWhichIsA("Decal") :: Decal
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(mesh, info, { Scale = mesh.Scale * stretch }):Play()
	TweenService:Create(decal, info, { Transparency = 1 }):Play()
	task.delay(seconds * 2, part.Destroy, part)
end
```

## 7. Why it works, flaws, rules

Works: two shapes, two beats 0.15 s apart, total under half a second: a crit that fires often must not obscure
the fight.

Flaws:
1. The 9-emitter part is cloned and destroyed but `EmitParticles` is never called on it, and all its emitters are
   disabled, so the whole particle layer is dead weight (3 s of an invisible part per crit).
2. The script addresses the mesh child by a different name than the template child carries in the extract. If the
   names really differ at run time the second half of the function never runs. Could not be verified.
3. No sound hook; no caster colour.

Rules:
1. Lead with the wind shape, land the impact shape 0.1-0.15 s later, overlap their fades by ~0.1 s.
2. Stretch a streak mesh 1.4-1.5x along travel and only 1.1-1.2x across.
3. Place the impact disc at reach + ~1 character width, facing back along the attack.
4. Frequent effects: total under 0.5 s, shake 10-15.

Anti-patterns: cloning templates that are never played; mixing hand-rolled tweens with a mesh system that already
exists (the newer modules use Start/End models for exactly this).
