# SuperstarBuddy

**What the player sees.** A companion character jogs along 7 studs to the owner's left, matching the owner's speed, jumping when the owner jumps and snapping back to them if left behind. Category: **companion follow (client-side movement, no VFX)**. 69 lines, no instances.

Args: `character` (owner), `buddy` (companion rig with a Humanoid), `cframeOffset` (where to teleport it relative to the owner).

## Behaviour per render frame

| Check | Action | Values |
|---|---|---|
| Owner or buddy gone, or buddy has no root part | disconnect | |
| Speed match | buddy WalkSpeed = owner WalkSpeed clamped | 15-28 |
| Buddy stunned | WalkSpeed | 3.5 |
| Buddy immobile | WalkSpeed | 0 |
| Owner is moving (MoveDirection > 0) or buddy has a `Return` marker | `MoveTo` owner position minus 7 studs along the owner's right vector | slot 7 studs to the left |
| Buddy speed > 1 stud/s | play sprint animation, else stop it | |
| Owner jumping | buddy jumps | |
| Distance > 60 studs | teleport to owner CFrame x offset | |

Runs until either character is removed; there is no timeline.

## Why these numbers

- **Clamp 15-28**: the lower bound stops the companion crawling when the owner is slowed; the upper bound keeps its run animation from sliding when the owner sprints or dashes. The teleport covers what the cap cannot.
- **7 studs to the side, not behind**: beside the owner the companion is in frame for a third-person camera and does not get walked into when the owner reverses.
- **Only re-target while the owner moves**: when the owner stops, the last MoveTo finishes and the companion stands still instead of shuffling.
- **60 stud leash**: about two to three seconds of running at speed 28; beyond that pathing would take too long.

## Scripting technique

Humanoid `MoveTo` re-issued every frame toward a slot in the owner's local space; animation driven by measured velocity rather than by intent, so it stops if the buddy is blocked; status effects read from the shared status folder override speed.

```luau
local RunService = game:GetService("RunService")

local function follow(owner: Model, buddy: Model, side: number, leash: number, snapOffset: CFrame)
	local ownerHum = owner:WaitForChild("Humanoid") :: Humanoid
	local buddyHum = buddy:WaitForChild("Humanoid") :: Humanoid
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function()
		local oRoot, bRoot = owner.PrimaryPart, buddy.PrimaryPart
		if not (oRoot and bRoot and owner.Parent and buddy.Parent) then conn:Disconnect() return end
		buddyHum.WalkSpeed = math.clamp(ownerHum.WalkSpeed, 15, 28)
		if ownerHum.MoveDirection.Magnitude > 0 then
			buddyHum:MoveTo(oRoot.Position - oRoot.CFrame.RightVector * side)
		end
		if ownerHum.Jump then buddyHum.Jump = true end
		if (oRoot.Position - bRoot.Position).Magnitude > leash then
			buddy:PivotTo(oRoot.CFrame * snapOffset)
		end
	end)
	return conn
end
```

## What to steal

1. Follow a slot in the leader's local space, re-targeted only while the leader moves.
2. Clamp follower speed and back it with a distance leash teleport.
3. Drive locomotion animation from actual velocity.

**Flaws.** A BodyGyro is created and configured but never parented, so it does nothing. The existence checks are nested in an order that tests `buddy.Parent == nil` after already using the buddy. The loop runs on RenderStepped although nothing here is camera-dependent; Heartbeat is the right event. The module is in the effects folder but contains no visual effect; it shows the dispatcher being used as a general client-task runner.
