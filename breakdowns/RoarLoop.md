# RoarLoop

**What the player sees.** While a creature roars, pressure waves pulse out along the ground under it: a white ring snapping outward, a wind dome dropping onto the floor and a twisting wind decal, repeated about seven times a second, with dust streaming outward. Category: **aura / sustained AoE (channel loop)**. 68 lines, 30 instances, 7 emitters, 3 mesh layers (6 parts).

Args: `Character`, `Position`, `RayDistance` (how far down to look for ground), `SizeMulti` (model scale, for larger creatures), `Offset` (vertical lift above the ground hit).

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | `GroundParticles` part cloned at `Position + (0, Offset, 0)`, all 7 emitters set Enabled | hard cleanup 9 s |
| 0 | `GroundMeshes` model cloned, pivoted to the same place, scaled by `SizeMulti` | hard cleanup 9 s |
| every 0.14 | While the character still has the `RoarEffect` status: raycast down from the root, move both clones to the hit, fire the model | each fire = 3 mesh tweens (0.2, 0.2, 0.25 s) via the auto-fire folder |
| status ends | Emitters disabled; particles drain | longest particle 2.3 s |
| 9.0 | Both clones destroyed | |

Pulse rate 7.1 per second. Because each mesh lives 0.2-0.25 s and the interval is 0.14 s, two generations overlap at all times: the eye sees a continuous outward flow, never a gap.

## Camera, screen and lighting

None in this module (the roar's shake and blur are driven elsewhere). Keeping the loop free of camera work means it can run for any channel length without stacking shakes.

## Mesh VFX (all fired by the Start/End mesh tween helper, positions relative to the ground point)

| Layer | Mesh / texture | Start | End | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|---|
| Ground ring (`RingMesh`) | MeshPart 7472640445 (ring), Neon #f8f8f8, double-sided | 2.1 x 7.6 x 2.1 at +0.7 | 51.8 x 1.0 x 51.8 at +0.05 | 0.2 s, Cubic Out | 0.8 -> 1 | A thin tall tube collapsing into a 52 stud flat ring: height 7.6 -> 1 while width grows 25x, so the first frame reads as an upward spike and the rest as a ground shock. Starting at 0.8 transparency keeps a Neon mesh this large from whiting out the screen. |
| Wind dome (`Model`) | SpecialMesh 93431986665839 with decal 10337734028 | scale 20 x 9.4 x 20, about 26 studs up | scale 47 x 26 x 47, about 5 studs up | 0.2 s, part Cubic Out, mesh scale Sine Out | decal 0 -> 1 | The dome falls 21 studs while widening 2.3x: pressure coming down from the mouth and spreading. Part itself is invisible; only the decal texture shows, so it is a soft wind streak surface, not a solid. |
| Twist decal (`WindDecal2`) | flat card 8501563708 with decal 111412742399906 (HDR tint x1.78), top face | 17 x 4.8 x 4.8, about 7.6 up, yaw 175 | 7.6 x 29 x 29, about 2.3 up, yaw -65 | 0.25 s, Cubic Out / Sine Out | decal 0 -> 1 | Grows 6x across while rotating 240 degrees and sinking 5 studs: a swirl that screws into the ground. The 0.05 s longer duration staggers its fade behind the ring. |

Cubic Out on everything: 87% of the growth happens in the first half (0.1 s), so each pulse hits its silhouette almost at once and spends the rest of its life fading. That front-loading is why a 0.2 s mesh still reads at 7 pulses per second.

## Particle stack (continuous, on one attachment)

| Role | Texture | Lifetime (s) | Motion | Size | Transparency / colour |
|---|---|---|---|---|---|
| Outward dust | 72939281433366 | 1-2.3 | speed 38-115, drag 5, spread wide | 2.8 -> 5.5 -> 9.4 | 0 -> 0.66 @6% -> 0.84 -> 1; #cccccc, LE 0.4 |
| Small puffs | 133861825046365 (13 fps flipbook) | 0.2-0.4 | speed 19-50, drag 2.2 | 1.6 -> 4.1 | bell, min 0.53; #9c9c9c |
| Flat ground flash | 81647741642420 | 0.2 | speed 0, VelocityPerpendicular | 0 -> 29 | 0 -> 0.70 @33% -> 1; EmitDelay 0.18 |
| Flat shock rings x2 | 72992933728177, 8811061868 | 0.15, 0.1 | perpendicular, rot speed up to 2000 deg/s | 0 -> 33 | fast fade; second is near-black at Brightness 15 for contrast |
| Flat wind swirls x2 | 122414454867272, 106506247582597 | 0.1-0.2 | perpendicular, emit Bottom | 0 -> 16, 0 -> 24 | 0 -> 1, Brightness 2-4 |

The flat layers are 16-33 studs, smaller than the 52 stud mesh ring: particles fill the centre, the mesh defines the edge.

## Scripting technique

- **Status-driven loop.** The loop condition is "character exists and still has the status effect", so the server ends the VFX by removing a status object: no stop message is needed and late joiners or lag cannot leave it running.
- **Ground follow.** Each pulse re-raycasts from the root part so the effect tracks a moving or airborne creature and stays glued to terrain.
- **Auto-fire meshes.** The model contains a folder that the shared emit helper recognises; every child model with a `Start` part is tweened to its `End` sibling using attributes on the model (`Duration`, `StartTransparency`, `Part_TweenParams`, `Mesh_TweenParams`, `Decal_StartTransparency`). Artists retime meshes without touching code.
- **`Model:ScaleTo`** resizes meshes for big bosses in one call.

```luau
local function pulseWhile(hasStatus: () -> boolean, root: BasePart, meshes: Model, lift: number,
	maxDrop: number, params: RaycastParams, emit: (Instance) -> ())
	task.spawn(function()
		while root.Parent and hasStatus() do
			local hit = workspace:Raycast(root.Position, Vector3.new(0, -maxDrop, 0), params)
			if hit then
				meshes:PivotTo(CFrame.new(hit.Position + Vector3.new(0, lift, 0)))
			end
			emit(meshes)
			task.wait(0.14)
		end
	end)
end
```

## What to steal

1. Loop interval = about 60-70% of the mesh lifetime (0.14 vs 0.2-0.25) for seamless overlap.
2. Ring recipe: start tall and thin, end flat and 25x wider, Cubic Out, start transparency 0.8.
3. Give each mesh layer a different motion verb: one expands, one drops, one twists.
4. End sustained effects by polling a replicated status, and always add a hard debris time (9 s) as a backstop.
5. Re-raycast every pulse rather than once.

**Flaws.** The dust emitters keep running at their authored Rate with no distance gate. `ScaleTo` does not scale the separate particle part, so big creatures get big meshes and normal-size dust. The 9 s debris timer destroys the clones even if the roar status lasts longer, after which the loop keeps firing a destroyed model.
