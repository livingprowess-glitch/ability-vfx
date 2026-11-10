# GoryuTrack

76 script lines, no instances. Not a visual effect in itself: a **per-frame follow controller for summoned creatures**
that keeps them in formation around their owner on the ground and blends their run and idle animations by speed. A
near-identical older sibling, `WolfTrack` (89 lines), shows the before and after of the same code.

## 1. What the player sees
A group of summoned creatures runs alongside the caster in a fixed formation, staying on the ground over slopes and
steps, turning to face where they are running, settling into an idle facing the caster's direction when they arrive,
with run cycles that speed up and slow down with their actual speed.

**Category:** aura/transform (summon follower behaviour).

Params: `{ Objects = { { Model, Offset (CFrame), RunAnimation, IdleAnimation (AnimationTracks), RunSpeedOffset } },
Owner (boolean: this client drives the physics), OwnerCharacter }`.

## 2. Timeline
Continuous. One Heartbeat connection per call, alive until the owner character is nil or leaves the characters folder,
or the list is empty.

| Per frame, per creature | Values |
|---|---|
| Drop it if it has the disable tag or its model is gone | entry set to nil |
| Non-owner clients only: skip if its root is more than **300 studs** from the owner | see flaws: it skips the whole frame |
| Owner only: target = `ownerRoot.CFrame * Offset.Position` | formation slot in the owner's local space |
| Owner only: ground snap | ray from target + **3.5** studs up, **8.5** studs down (to 5 below the slot); on hit, target = hit + **1.75** up |
| Owner only: `AlignPosition.Position = target` | the constraint does the motion, not the script |
| Owner only: facing | within **1 stud** of the target: face the owner's root CFrame (same heading as the owner); otherwise face the target on a flat plane (target X/Z, own Y) |
| All clients: animation | root speed > **1** stud/s: run playing, idle stopped; speed factor `max(0.6, speed / 18) * RunSpeedOffset`; else idle playing, run stopped |
| Exception | the run speed is not updated while the **local** player has a speed-burst status |

## 3. Camera, screen and lighting
None.

## 4. Mesh VFX
None.

## 5. Particle stack
None.

## 6. Beams, sound, scripting

### Owner drives, everyone animates
Only the client that owns the creatures (`Owner = true`) writes `AlignPosition` and `AlignOrientation` targets; with
network ownership on that client, positions replicate to everyone else for free. Every client, owner or not, reads the
replicated root velocity and picks run or idle locally. No animation state crosses the network (inferred).

### Why these numbers
- **Ray from +3.5 down 8.5**: tolerates the slot being up to 3.5 studs inside a rise and 5 studs above a drop.
  Starting above the slot means a creature climbing a step still finds the top surface.
- **+1.75 above the hit**: the creature's root height above the floor (inferred from the creature's rig).
- **1 stud arrival radius**: inside it, copy the owner's heading so a standing formation all faces the same way;
  outside it, face the direction of travel (flattened, so creatures do not tilt up or down slopes).
- **Speed / 18**: the run cycle is authored for about 18 studs/s; `max(0.6, ...)` stops it dropping into an obvious
  slow-motion shuffle at low speed (inferred).
- **RunSpeedOffset** (randomised 0.95-1.05 in the older sibling): keeps a pack from running in lockstep.

### Old vs new
`WolfTrack` loads its own run and idle tracks per creature (skipping models named "Old") and randomises
`RunSpeedOffset` itself, and **stops both tracks when a creature is removed**. `GoryuTrack` takes the tracks from the
caller (more generic) but no longer stops them on removal, so a creature that is disabled but not destroyed keeps
its last animation playing. Keep the old cleanup.

```lua
--!strict
local RunService = game:GetService("RunService")

type Follower = {
	model: Model,
	root: BasePart,
	alignPosition: AlignPosition,
	alignOrientation: AlignOrientation,
	slot: Vector3,           -- offset in the owner's local space
	run: AnimationTrack,
	idle: AnimationTrack,
	speedJitter: number,     -- 0.95..1.05
}

local RAY_UP, RAY_DOWN, ROOT_HEIGHT = 3.5, 8.5, 1.75
local ARRIVE_RADIUS, RUN_AUTHORED_SPEED, MIN_RUN_RATE = 1, 18, 0.6

local function setAnim(f: Follower, moving: boolean, speed: number)
	if moving then
		if not f.run.IsPlaying then f.run:Play(0.15); f.idle:Stop(0.15) end
		f.run:AdjustSpeed(math.max(MIN_RUN_RATE, speed / RUN_AUTHORED_SPEED) * f.speedJitter)
	elseif not f.idle.IsPlaying then
		f.idle:Play(0.15); f.run:Stop(0.15)
	end
end

local function startFormation(ownerRoot: BasePart, followers: { Follower }, isDriver: boolean, rayParams: RaycastParams)
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function()
		if not ownerRoot.Parent or #followers == 0 then
			connection:Disconnect()
			return
		end
		for i = #followers, 1, -1 do -- reverse so removal is safe
			local f = followers[i]
			if not f.model.Parent then
				f.run:Stop(); f.idle:Stop()
				table.remove(followers, i)
				continue
			end
			if isDriver then
				local target = ownerRoot.CFrame * f.slot
				local hit = workspace:Raycast(target + Vector3.yAxis * RAY_UP, Vector3.yAxis * -RAY_DOWN, rayParams)
				if hit then target = hit.Position + Vector3.yAxis * ROOT_HEIGHT end
				f.alignPosition.Position = target

				local here = f.root.Position
				local flatTarget = Vector3.new(target.X, here.Y, target.Z)
				f.alignOrientation.CFrame = if (here - target).Magnitude < ARRIVE_RADIUS or (flatTarget - here).Magnitude < 1e-3
					then ownerRoot.CFrame.Rotation
					else CFrame.lookAt(here, flatTarget).Rotation
			end
			local speed = f.root.AssemblyLinearVelocity.Magnitude
			setAnim(f, speed > 1, speed)
		end
	end)
	return connection
end
```

## 7. Why it works, flaws, rules
Works:
- **Physics constraints, not CFrame writes**: AlignPosition/AlignOrientation give smoothing, acceleration limits and
  collision for free, and replicate through network ownership.
- **Animation from measured speed**, not from intent: if a creature is blocked, it stops running in place.
- **Formation in owner space**: offsets rotate with the owner, so the pack keeps its shape around turns.

Flaws:
- The 300-stud check on non-owner clients uses `return` inside the loop, which ends the **whole frame's** update, not
  just that creature; one far creature freezes the animation of all the others listed after it. Use `continue`.
- Entries are removed by setting `list[i] = nil` while iterating, and the end condition is `#list == 0`; with holes
  in an array `#` is unreliable: once the first entry is nil, `#` may return 0 while other creatures remain, and the
  controller disconnects early, freezing them. Remove with `table.remove` in reverse order.
- The speed-burst exception checks the **local** player's status, not the owner's, so a bystander using that state
  freezes everyone's creature run rates.
- No track stop on removal (regression from the older sibling).
- No fade time on `Play`/`Stop`; switching run and idle snaps (the engine default fade of 0.1 s applies).
- Deprecated `Velocity` property.

Rules:
1. Drive summons with AlignPosition/AlignOrientation on the owner's client; animate on every client from replicated
   velocity.
2. Formation slots are offsets in the owner's root space; ground-snap each slot with a ray from 3.5 studs above to 5
   below, then add the creature's root height.
3. Face travel direction on a flat plane; within 1 stud of the slot, face the owner's heading.
4. Run playback rate = `max(0.6, speed / authoredSpeed) * jitter(0.95..1.05)`; switch to idle under 1 stud/s.
5. When a follower leaves, stop its tracks and remove it from the list safely.

Anti-patterns seen: `return` where `continue` was meant; nil holes plus `#`; checking the viewer's status instead of the
owner's; dropping a cleanup step when generalising old code.

## Gaps
- The creature models (constraint settings: MaxVelocity, Responsiveness, root height) and the code that builds the
  `Objects` list and fires this module are not in the extract; tracks cannot travel over remotes, so the caller must
  be another client script.
- The 18 studs/s authored run speed and 1.75 root height are inferred from the constants, not from the rigs.
