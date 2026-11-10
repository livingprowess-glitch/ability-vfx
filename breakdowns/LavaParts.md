# LavaParts

**What the player sees.** Three to five small glowing blobs are thrown up out of a point, arc under real physics, and where each lands it spreads into a flat lava puddle that sits for a few seconds and then shrinks away. Category: **environment / residue**. 72 lines, 7 instances (1 live mesh template, 1 legacy part).

Args: `Position`, `Amount` (default random 3-5), `MaxOffset` (default 1 stud of horizontal scatter).

## Timeline (per blob)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Blob cloned, unanchored, launched | final diameter D = random 0.4-2.0; flight size = 0.15 D cube; yaw random; velocity X,Z each -45..45, Y 24-38 studs/s; no shadow |
| 0 -> landing | Heartbeat raycast 2 studs straight down, excluding characters and debris | typical flight 0.8-1.3 s (apex 1.5-3.7 studs at workspace gravity 196, inferred) |
| landing | Anchor, snap to hit position, spread | size -> (D, 0.5, D) over 0.5-0.9 s, Sine InOut |
| landing + 2.5-4.5 | Emitters off, shrink | size -> 0 over 0.4 s, Cubic In; destroyed 2.5 s later |
| 3.0 | Safety: Heartbeat connection dropped if it never landed | |

Total: 4-7 s per blob.

## Mesh VFX

| Layer | Mesh | Material / colour | Size | Why |
|---|---|---|---|---|
| Blob / puddle (`Part`, MeshPart) | 94265884837681 (irregular flat blob, authored 9.6 x 1.47 x 9.69) | Neon, #ffa273 (pale orange) | flight: 0.06-0.3 stud cube; puddle: 0.4-2.0 wide, 0.5 tall | One mesh serves as droplet and puddle: squashed to a tiny cube it reads as a spark, stretched 6.7x wide it reads as a splat. Neon pale orange is the "white-hot" value; no texture needed at this size. |

Rotation: random yaw only, so puddles never share an outline. Size: random per blob over a 5x range, which matters more than count for a natural scatter. Position: horizontal velocity up to 45 studs/s against only 24-38 up means blobs fly low and wide, 10-30 studs out, which marks the area as dangerous rather than making a fountain (inferred).

The legacy `Part_old` (115 x 2.65 x 57 Neon plate at 0.95 transparency with two flat lava flipbook emitters, tex 13745021655, and a textured SpecialMesh 9692213763) is not referenced by the script: the old approach was one giant emitter plane, replaced by physical blobs.

## Scripting technique

**Physics throw, raycast landing, then anchor.** The engine does the arc; a 2-stud down-ray each frame detects the floor, after which the part is anchored and only tweens run. This is cheap (no per-frame CFrame math) and collides correctly with ramps.

```luau
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local function throwBlob(template: BasePart, origin: Vector3, params: RaycastParams, rng: Random)
	local width = rng:NextNumber(0.4, 2)
	local blob = template:Clone()
	blob.Size = Vector3.one * width * 0.15
	blob.Position = origin
	blob.Anchored = false
	blob.CastShadow = false
	blob.Parent = workspace.Debris
	blob.AssemblyLinearVelocity = Vector3.new(rng:NextNumber(-45, 45), rng:NextNumber(24, 38), rng:NextNumber(-45, 45))

	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function()
		local hit = workspace:Raycast(blob.Position, Vector3.new(0, -2, 0), params)
		if not hit then return end
		conn:Disconnect()
		blob.Anchored = true
		blob.Position = hit.Position
		TweenService:Create(blob, TweenInfo.new(rng:NextNumber(0.5, 0.9), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
			{ Size = Vector3.new(width, 0.5, width) }):Play()
		task.delay(rng:NextNumber(2.5, 4.5), function()
			local out = TweenService:Create(blob, TweenInfo.new(0.4, Enum.EasingStyle.Cubic, Enum.EasingDirection.In), { Size = Vector3.zero })
			out.Completed:Once(function() blob:Destroy() end)
			out:Play()
		end)
	end)
	task.delay(3, function() if conn.Connected then conn:Disconnect(); blob:Destroy() end end)
end
```

## What to steal

1. Flight size 15% of landed size; spread with Sine InOut over 0.5-0.9 s (liquid settles, it does not pop).
2. Exit with Cubic In over 0.4 s: slow start hides the moment it begins to vanish.
3. Randomise size (5x range), yaw, linger time (2.5-4.5 s) and spread time per piece.
4. Always pair a per-frame connection with a timeout (3 s here).

**Flaws.** The 2-stud ray can fire on the launch frame if the origin is within 2 studs of the floor, so some blobs "land" at once and never arc; start the check after the blob begins falling. A new RaycastParams is built per blob. The landing callback yields inside the Heartbeat handler. A blob that misses the floor for 3 s is never destroyed in the original (the snippet above fixes that). The surface normal is ignored, so puddles are flat on slopes.
