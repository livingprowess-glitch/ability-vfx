# SweepKick

**What the player sees.** A kick connects 7 studs ahead: three decal meshes (a stretched streak, a tube of wind and a flat impact ring) swell out of nothing while fading, on top of a tight cluster of white shock rings, a few yellow speed lines and a hard camera jolt. Category: **melee hit / slash impact**. 71 lines, 32 instances, 13 emitters, 3 decal meshes.

The module is called with the dispatcher and a single CFrame (the attacker's facing at the hit).

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | `MeshEffects` model cloned; every mesh scale set to 0; pivot to `CFrame * (0, 0, -7)` | cleanup 3 s |
| 0 | `HitEffect` burst | 13 emitters, about 45 particles, no delays |
| 0 | Screen shake at the point | Duration 0.25 s, Intensity 60, Range 30 studs |
| 0 -> 0.35 | `Start` mesh scale 0 -> authored, Quad Out; its decal fades to 1 over 0.30 s | fade ends 0.05 s before the scale |
| 0 -> 0.5 | `Start2` and `End` mesh scale 0 -> authored, Quad Out; decals fade over 0.64 s | fade ends 0.14 s after the scale |
| 0 -> 0.3 | PointLight | Brightness 0.3 -> 0, Range 11 -> 0 |
| 1.0 | Last wind sprite gone | |
| 3.0 | Destroyed | |

All tweens are collected into one list and sent to the dispatcher in a single call. Read length: 0.65 s.

## Camera, screen and lighting

- **Shake: 0.25 s, intensity 60, range 30.** The strongest per-hit shake among the small modules here (the heavy kick uses 12 over 0.15 s, the lightning strike 20 over 0.2 s). It is distance-attenuated from the hit point, so only fighters inside 30 studs feel it. Fires on frame 0: the shake is the impact frame.
- **PointLight** starts lit (Brightness 0.3, Range 11) and decays to zero in 0.3 s. No ramp up: light at its peak on the first frame, like the shake. Brightness 0.3 is low because the white sprites already carry the flash; the light only tints the floor.

## Mesh VFX (decal carriers: the parts are invisible, the texture is a Decal on the mesh)

Offsets are relative to the model's `Base` part, which sits at the pivot; all three sit about 2 studs above it.

| Layer | Mesh | Decal texture | Authored part size | Offset fwd | Rotation | Scale tween | Decal fade | Why |
|---|---|---|---|---|---|---|---|---|
| `Start` (streak) | 18739246604 | 132618291249051 | 2.3 x 9.8 x 2.3 | 2.0 back | rolled 90: long axis lies along the kick | 0 -> full, 0.35 s Quad Out | 0 -> 1 in 0.30 s | Long thin form aligned with the leg's travel: the direction line. Shortest life because direction only needs to read on the first frames. |
| `Start2` (wind tube) | 7628060784 (open cylinder) | 107730493714449, starts 0.5 transparent | 4.8 x 9.7 x 4.8 | 1.6 back | pitched 60 and rolled 90 | 0 -> full, 0.5 s | 0.5 -> 1 in 0.64 s | A tilted sleeve around the kick path gives volume from any camera angle, where a flat card would vanish edge-on. Half transparent from the start so it never hides the fighters. |
| `End` (impact ring) | 8501563708 (flat card, top face) | 125292877384397 | 4.4 x 4.7 x 4.8 | 0.35 fwd | faces along the kick | 0 -> full, 0.5 s | 0 -> 1 in 0.64 s | A ring facing the attacker at the contact point: the shock front. |

Why grow from zero with Quad Out while fading: 75% of the size arrives in the first half of the tween and the fade is linear, so the mesh is at its most opaque while moving fastest, then coasts and dissolves. Why 0.64 s fade on a 0.5 s scale: the last 0.14 s is a still, nearly transparent hold, which softens the exit. The streak does the opposite (fade 0.30 inside scale 0.35) so it disappears while still moving and never sits as a static shape.

## Particle stack (`HitEffect`, about 45 particles)

| Role | Emitters | Texture | Count | Lifetime (s) | Size | Notes |
|---|---|---|---|---|---|---|
| Shock rings | Shockwave x2, WaveBig, MainWave, Circle | 17604029439, 17771408658, 17820043242, 7216856402 | 3+3, 1, 1, 2 | 0.18-0.37 | 0 -> 4.8-9.1 | VelocityPerpendicular, emit Front, Brightness 6-10, start transparency 0.93-0.98 (stacked faint rings add up to one soft ring) |
| Core disc | Middle1 | 8214517543 | 2 | 0.2 | 0.13 -> 4.2 | Drag 25, ZOffset 2 |
| Thin rings | Shockwaves group: 12923251942 x2, 12043778355 | 2, 2, 6 | 0.1-0.2 | 0 -> 2.3-6 | locked to part, Squash 0 -> 0.19 |
| Wind swirls | Wind3, Wind1, Wind360 | 14329791140 (4x4), 10859315454 | 6, 6, 3 | 0.1-1.0 | 0 -> 3-6 | Drag 6, rot speed -15..-21, opaque for the first 3% of life then 0.86+: a one-frame pop |
| Speed lines | Lines | 7216853032 | 7 | 0.03-0.1 | 0.48, Squash 4 | velocity-parallel, speed 9-36, spread 3 degrees, #ffff7f, 0.5 transparent |

Size hierarchy: particles top out at about 9 studs, the same as the mesh streak length, so sprites and meshes read as one event. The only colour on screen is the pale yellow of 7 speed lines and a cream tint (#fff4db) on one wind layer; everything else is white, which keeps a common basic hit from fighting ability colours.

The same emitter set at roughly 2.2x scale is the body of the heavy kick module (see `_small_B.md`): one authored hit, rescaled, serves two moves.

## Scripting technique

- **Zero-then-restore scale.** Read each mesh's authored scale, set it to zero, tween back to the stored value. The asset stays viewable at full size in Studio and no separate "start" copy is needed.
- **Name-based timing.** The part named `Start` gets the fast pair (0.35 / 0.30), every other mesh gets the slow pair (0.5 / 0.64).
- **Batch dispatch.** Building one array of tween descriptors and firing it once keeps all tweens on the same frame.

```luau
local TweenService = game:GetService("TweenService")

local function popDecalMesh(part: BasePart, growTime: number, fadeTime: number)
	local mesh = part:FindFirstChildOfClass("SpecialMesh") :: SpecialMesh
	local decal = part:FindFirstChildOfClass("Decal") :: Decal
	local full = mesh.Scale
	mesh.Scale = Vector3.zero
	TweenService:Create(mesh, TweenInfo.new(growTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = full }):Play()
	TweenService:Create(decal, TweenInfo.new(fadeTime), { Transparency = 1 }):Play()
end
```

## What to steal

1. Three mesh roles per hit: a direction streak, a volume tube, a contact ring.
2. Streak: fade shorter than grow (0.30 vs 0.35). Ring and tube: fade longer than grow (0.64 vs 0.5).
3. Light and shake start at peak on frame 0 and only decay.
4. Light for a basic hit: Brightness 0.3, Range 11, 0.3 s.
5. Keep basic hits white with one small warm accent.
6. Author at full size; zero the scale in code.

**Flaws.** Intensity 60 is high for a basic kick and relies entirely on the 30 stud falloff. Uses the engine Debris service directly while the rest of the codebase uses its own helper. The hit position is a fixed 7 studs ahead rather than the actual contact point.
