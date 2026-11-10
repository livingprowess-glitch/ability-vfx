# WolfTrack

**What the player sees.** A pack of summoned wolves runs in formation around their owner, hugging the ground on slopes, turning to face where they are heading, and switching between a run cycle that matches their speed and an idle when they stop.

**Category:** environment / summon follower (client-side movement and animation driver; no VFX assets). Script 90 lines, 1 instance (the script). No particles, meshes or sounds.

## Timeline

There is no fixed length: the module starts a per-frame loop that lives as long as the pack does.

| t | What fires | Values |
|---|---|---|
| 0 | For each wolf entry: load a run and an idle animation track on its AnimationController, pick a personal run-speed factor | random 0.95-1.05 |
| every Heartbeat | Stop condition: owner character gone or left the live-characters folder, or the wolf list is empty | disconnects the loop |
| every Heartbeat, per wolf | Removal: wolf tagged `WolfDisabled` or unparented | stop both tracks, drop from list |
| every Heartbeat, per wolf (owner's client only) | Formation target = owner root CFrame * the wolf's stored offset; raycast from 3.5 studs above, 8.5 studs down; if ground found, target = hit + 1.75 studs | written to the wolf's AlignPosition |
| same | Facing: if within 1 stud of target, copy the owner's facing; else look from current position toward the target on the wolf's own height | written to AlignOrientation |
| every Heartbeat, per wolf (all clients) | Speed over 1 stud/s: play run, stop idle, set run speed = max(0.6, speed / 18) * personal factor | below 1 stud/s: play idle, stop run |

## Camera, screen and lighting

None.

## Mesh VFX / Particle stack / Beams / Sound

None in this module. It is included in the effect folder because the effect dispatcher is the game's general "run this on clients" channel.

## Scripting technique

- **Owner simulates, everyone animates.** Only the owner's client (`Owner` flag true) computes targets and writes the constraints, which works because the owner has network ownership of the wolves `(inferred)`. Every other client runs only the animation half, driven by the replicated velocity. Result: zero server CPU per frame and no remote traffic after the first Fire.
- **Constraint-driven following.** Writing a goal to AlignPosition / AlignOrientation instead of setting CFrame gives free smoothing, collision and replication. The script never touches the wolf's CFrame.
- **Ground snap by short raycast.** Start 3.5 studs above the formation slot and cast 8.5 down (5 studs below it). Hit + 1.75 is the wolf's root height. If nothing is hit (ledge, air), the raw formation point is used, so wolves float with a jumping owner instead of dropping.
- **Flat look-at.** The look target uses the wolf's own Y, so wolves yaw toward their slot but never pitch into the ground. Inside 1 stud they adopt the owner's facing: the pack lines up with the player at rest.
- **Speed-matched run cycle.** Playback speed = velocity / 18, where 18 studs/s is the speed the run animation was authored for; floored at 0.6 so slow trots do not look like slow motion. The per-wolf 0.95-1.05 factor de-synchronises the pack's footfalls, which is what stops it reading as one cloned animal.
- **State toggling without thrash.** Run and idle are switched only when the other is not already playing, so `Play` is not called every frame.
- **Distance cull for spectators.** Non-owners skip the frame when a wolf is more than 300 studs from the owner.
- The run-speed update is skipped while the local player is in a flash-step state (the camera is moving too fast for it to matter `(inferred)`).

```lua
-- Follower slot with ground snap and flat facing; write results to Align constraints.
local function updateFollower(ownerRoot: BasePart, follower: Model, slot: Vector3, params: RaycastParams)
	local root = follower.PrimaryPart :: BasePart
	local goal = ownerRoot.CFrame * slot
	local hit = workspace:Raycast(goal + Vector3.new(0, 3.5, 0), Vector3.new(0, -8.5, 0), params)
	if hit then
		goal = hit.Position + Vector3.new(0, 1.75, 0)
	end
	follower.AlignPosition.Position = goal

	local facing = ownerRoot.CFrame
	if (root.Position - goal).Magnitude >= 1 then
		facing = CFrame.lookAt(root.Position, Vector3.new(goal.X, root.Position.Y, goal.Z))
	end
	follower.AlignOrientation.CFrame = facing
end

local function updateGait(root: BasePart, run: AnimationTrack, idle: AnimationTrack, authoredSpeed: number, jitter: number)
	local speed = root.AssemblyLinearVelocity.Magnitude
	if speed > 1 then
		if not run.IsPlaying then run:Play(); idle:Stop() end
		run:AdjustSpeed(math.max(0.6, speed / authoredSpeed) * jitter)
	elseif not idle.IsPlaying then
		idle:Play(); run:Stop()
	end
end
```

## Why it works / what to steal

1. Split a follower into "who decides where it goes" (one client, the network owner) and "how it looks moving" (every client, from replicated velocity).
2. Drive followers through constraints, not CFrame writes.
3. Ground snap: ray from +3.5 to -5 studs around the slot, root height +1.75.
4. Run speed = velocity / authored speed, floor 0.6, plus a per-instance 5% jitter.
5. Flatten look-at targets to the follower's own height; adopt the leader's facing inside 1 stud.

## Flaws / anti-patterns

- The spectator distance check uses `return` inside the per-wolf loop, so one far wolf skips every remaining wolf that frame; it should skip only that wolf.
- Entries are removed from the list by setting the slot to nil while iterating and the stop test uses the array length; with holes the length is unreliable, so the loop can end early or never end.
- The facing branch compares against the raw target but the animation branch reads the deprecated per-part velocity property.
- No interpolation of formation offsets when wolves die; the remaining wolves keep their original slots, leaving gaps.
- Animation tracks are not destroyed when the loop ends.
