# ErasureEffects

142 script lines, no instances of its own in the extract (the script references `script.Effects.EraseBass`,
which is missing). A grab-bag of six client-side helpers for one time-stop style ability, selected by a `type`
string: anchor/release, a camera-relative steered dash, a neon afterimage clone, its removal, and a music cue that
jumps to its outro. Worth studying for **camera-relative dash direction with per-frame re-aiming**, **the neon
afterimage**, **jump-to-tail music timing**, and **flag-or-timeout release**.

## 1. What the player sees
During the ability the user (or the target) freezes in place, can blink-dash forward, back or sideways relative to
the camera, leaves a translucent blue neon silhouette behind, and a bass-heavy music cue plays under it and skips
to its ending 1.5 s before the effect ends. **Category:** screen/state effect + dash (support module, mostly
character manipulation, little VFX).

Calling convention differs from most modules: `Fire(params)` with the params table as the **first** argument, so
it is sent through the generic dispatcher request (`{ Type = "ErasureEffects", type = ..., ... }`). Params by type:

| `type` | Params |
|---|---|
| `Illusion` | `model`, `dur` |
| `TimeSkip` | `model`, `velocity` (number), `dur`, `includeY?`, `stuckForward?` |
| `IllusionEnd` | `model` |
| `Shadow` | `model`, `dur` |
| `ShadowRemoval` | none |
| `Bass` | `model`, `dur` |

The end of the ability is signalled by the server adding a `Status.EraseOver` child to the model. A dispatcher
effect (`EraseLighting`, documented elsewhere) watches the same flag to darken the atmosphere and bounce FOV to 120
over 0.5 s and back.

## 2. Timeline (per type)

| Type | t (s) | Action | Values |
|---|---|---|---|
| Illusion | 0 | `HumanoidRootPart.Anchored = true` | |
| | every frame | poll: released already, model gone, or `EraseOver` present -> unanchor | |
| | dur | fallback unanchor if still held | single `released` flag prevents double release |
| TimeSkip | 0 | destroy any existing BodyVelocity on the root; pick a direction (below); new BodyVelocity "FlashVelocity", MaxForce 25000 on X/Z (and Y if `includeY`) | destroyed at `dur` |
| | every frame | velocity re-aimed along the root's *current* look or right vector x signed speed | the dash steers as the character turns |
| | dur | per-frame connection disconnected | |
| IllusionEnd | 0 | unanchor the root | |
| Shadow | 0 | clone of the model under a fixed name, stripped to parts, neon blue | parts fade in Transparency 1 -> 0.75 over 0.25 s Linear; clone destroyed at `dur` |
| ShadowRemoval | 0 | destroy every clone with that name in the debris folder | |
| Bass | 0 | music cue cloned to the debris folder and played | hard cap 30 s |
| | every 0.1 | poll `EraseOver` (or model gone) -> destroy the cue | |
| | dur - 1.5 | `TimePosition = 20` (jump to the outro), destroy 3.5 s later | outro plays 1.5 s before the end and 2 s past it |

## 3. Camera, screen, lighting
None in this module. Direction choice reads the camera (see below) but never moves it.

## 4. Mesh VFX
None authored. The afterimage is built from the character's own parts.

### Afterimage recipe (Shadow)
- Clone the model (forcing `Archivable = true` first), set Humanoid health to infinite and name display off,
  anchor the root.
- Walk every descendant. Keep `Accessory`, `BasePart` (incl. MeshPart/Union), `BodyColors`, `SpecialMesh`;
  destroy everything else (clothing, face decal, scripts, joints, the Humanoid, attachments, sounds, emitters).
- For every part: Color #0055ff, Material Neon, Anchored, CanCollide false, Transparency 1; accessory handles lose
  their SpecialMesh texture so they take the flat colour. Then tween Transparency to **0.75 over 0.25 s Linear**.

Why these numbers: 25% opacity neon reads as a ghost (the background shows through) yet stays bright because
Neon ignores lighting. The 0.25 s fade-in stops the clone from popping in on the same frame the real character
dashes away, which would read as a duplicate rather than an echo (inferred). Stripping clothing and the face
removes all detail so only the silhouette remains.

## 5. Particle stack
None.

## 6. Sound and scripting

**Music cue with a jump to the outro.** The cue (`EraseBass`, asset not in the extract) is authored so that its
ending lives at 20 s. Whatever the ability's duration, 1.5 s before the end the script sets `TimePosition = 20`, so
the outro always lands on the end of the effect. The cue also dies immediately if the end flag appears early.
This is a cheap way to sync a fixed music asset to a variable-length state.

**Camera-relative dash.** Input direction comes from `Humanoid.MoveDirection` compared with the camera:
dot with -camera look > 0.75 -> backward; with camera right > 0.75 -> right; with -camera right > 0.75 -> left;
otherwise forward. 0.75 is about a 41-degree cone, so diagonals fall back to forward. `stuckForward` overrides to
forward. The velocity is then applied along the **root's** look/right vector and re-applied every frame, so the
dash follows the character's facing as it turns.

```lua
--!strict
local RunService = game:GetService("RunService")

type DashAxis = "Look" | "Right"

-- Pick a dash axis and sign from move input relative to the camera (0.75 = ~41 degree cone).
local function pickDashDirection(moveDirection: Vector3, camera: Camera): (DashAxis, number)
	local look, right = camera.CFrame.LookVector, camera.CFrame.RightVector
	if moveDirection:Dot(-look) > 0.75 then
		return "Look", -1
	elseif moveDirection:Dot(right) > 0.75 then
		return "Right", 1
	elseif moveDirection:Dot(-right) > 0.75 then
		return "Right", -1
	end
	return "Look", 1
end

-- Steered dash with the modern constraint (BodyVelocity is deprecated).
local function steeredDash(root: BasePart, speed: number, duration: number, includeY: boolean, camera: Camera,
	moveDirection: Vector3)
	local axis, sign = pickDashDirection(moveDirection, camera)
	local attachment = Instance.new("Attachment")
	attachment.Parent = root
	local mover = Instance.new("LinearVelocity")
	mover.Attachment0 = attachment
	mover.RelativeTo = Enum.ActuatorRelativeTo.World
	mover.MaxForce = 25000 * root.AssemblyMass -- scale with mass instead of a fixed number
	if not includeY then
		mover.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
		mover.PrimaryTangentAxis = Vector3.xAxis
		mover.SecondaryTangentAxis = Vector3.zAxis
	end
	mover.Parent = root

	local function aim()
		local v = (if axis == "Look" then root.CFrame.LookVector else root.CFrame.RightVector) * speed * sign
		if includeY then
			mover.VectorVelocity = v
		else
			mover.PlaneVelocity = Vector2.new(v.X, v.Z)
		end
	end
	aim()
	local connection = RunService.Heartbeat:Connect(aim)
	task.delay(duration, function()
		connection:Disconnect()
		mover:Destroy()
		attachment:Destroy()
	end)
end
```

**Release on flag or timeout (whichever first).**

```lua
--!strict
-- Run `release` once: when `flagName` appears under `folder`, when `owner` leaves the game, or after `timeout`.
local function releaseOnFlagOrTimeout(owner: Instance, folder: Instance, flagName: string, timeout: number,
	release: () -> ())
	local done = false
	local connections: { RBXScriptConnection } = {}
	local function finish()
		if done then return end
		done = true
		for _, c in connections do c:Disconnect() end
		release()
	end
	if folder:FindFirstChild(flagName) then finish() return end
	table.insert(connections, folder.ChildAdded:Connect(function(child)
		if child.Name == flagName then finish() end
	end))
	table.insert(connections, owner.AncestryChanged:Connect(function()
		if not owner:IsDescendantOf(game) then finish() end
	end))
	task.delay(timeout, finish)
end
```

The source polls with `task.wait()` every frame (and every 0.1 s for the music) instead of listening; events are
cheaper and react on the same frame.

## 7. Why it works, flaws, rules
Works: everything visible in a time-stop is about the characters, so the module manipulates the characters
(anchor, clone, recolour) instead of spawning particles; the afterimage costs zero textures.

Flaws (as extracted):
- The dash reads a global `cam` that is never assigned in this module; as extracted, `TimeSkip` would error before
  creating the velocity (possibly a decompile artifact, but worth noting). It has already destroyed the previous
  BodyVelocity by then.
- The per-frame dash loop guards on the BodyVelocity variable, which stays truthy after destruction; only the
  `dur` timer stops it.
- `ShadowRemoval` deletes every clone with that name in the folder, including other players' afterimages. Tag clones with
  their owner.
- The afterimage keeps `BodyColors`, which can re-apply skin colours over the neon blue on R6 limbs (inferred).
- Uses deprecated BodyVelocity with a fixed 25000 force.
- Busy-wait polling loops for flags.

Rules:
1. Afterimage: clone, strip everything but parts and accessories, Neon + one colour, anchored, no collision,
   fade in to 0.75 transparency over 0.25 s, destroy on a timer.
2. Dash direction from MoveDirection vs camera vectors with a 0.75 dot threshold; default forward.
3. Re-aim dash velocity every Heartbeat along the root's current axes if the dash should steer.
4. Sync a fixed-length music cue to a variable state: author the outro at a known time and jump `TimePosition`
   there N seconds (1.5) before the end; destroy N + 2 s later.
5. Anchor/hold states release on whichever comes first of an end flag, the owner leaving, or a timeout; guard with
   a `done` flag.

Anti-patterns seen: global-by-name cleanup; per-frame polling for a replicated flag; truthiness checks on
destroyed instances; deprecated body movers.

## Gaps
- `script.Effects.EraseBass` (the music cue) is not in the extract: no sound id, length or volume.
- The undefined `cam` global: cannot tell from the decompile whether the original had a local camera reference.
