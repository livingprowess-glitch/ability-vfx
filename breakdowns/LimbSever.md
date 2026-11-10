# LimbSever

83 script lines, no instances of its own. A pure character-manipulation effect: **clone the victim, keep only the
cut limb(s), fling them as physics debris, spray blood from the stump end, fade, clean up**. The original limb is
hidden elsewhere (server or another module; not in this script).

## 1. What the player sees
At the moment of a cut, the victim's limb comes away as a separate piece that flies off with a random tumble, a short
spray of 5-6 blood droplets bursts from its cut end and splats where they land, and the limb lies on the ground for
4 s before fading out over 1.5 s.

**Category:** hit-react (dismemberment / gore debris).

Params: `{ model, mainLimb (part name), limbNames ({string}), cf (CFrame for the main limb), saveHumanoid?,
ClientEffects }`.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Distance cull | return if the model's pivot is **200 studs or more** from the camera |
| 0 | Clone of the whole model, stripped to the listed limbs | see scripting |
| 0 | Main limb: unanchored, CanCollide on, CFrame = `cf` | |
| 0 | Linear velocity | X random -40..40, Y random **0..40**, Z random -33..33 studs/s |
| 0 | Angular velocity | X -30..30, Y -40..40, Z -33..33 rad/s (up to about 6 revolutions/s) |
| 0 | Blood burst via the dispatcher | origin 0.5 studs along the limb's up axis (the cut end), direction = limb up vector, 5-6 droplets |
| 0 -> ~3 | Droplets fly, raycast ahead every frame, splat on contact | splat 1.8-3 studs wide, lives 3.6 s |
| 4 | Each kept limb: Transparency -> 1 | 1.5 s, **Linear** |
| 5.5 | Fully invisible | |
| 8 | Kept limbs destroyed | |
| 9 | Clone model destroyed | |

Total: **5.5 s visible, 9 s to full cleanup**.

## 3. Camera, screen and lighting
None here. A sever is a consequence of a hit that already has its own impact, shake and flash; the gore is a
follow-through layer (inferred).

## 4. Mesh VFX
The "mesh" is the victim's own limb geometry, so the debris always matches the character's body, skin colour and
clothing (when `saveHumanoid` keeps the Humanoid, R6 shirt and pants textures keep rendering on the limb; without a
Humanoid they disappear) (inferred from engine behaviour).

## 5. Particle stack
None owned. Blood comes from the shared `Blood` effect:

| Property | Value |
|---|---|
| Droplets | cloned physical part with a Trail, from a shared template |
| Count | 5-6 here (that effect's default is 3-5) |
| Velocity | `(direction.Unit + random(-0.5..0.5) per axis) * random(5..30)` studs/s |
| Collision | per-frame raycast from the droplet along `velocity * dt * 10` (10 frames of look-ahead), ignoring characters and debris |
| On hit | droplet hidden; a flat splat part 1.8-3 studs across, oriented to the surface normal, sunk 0.15 studs, its emitters fired only if the droplet travelled more than 1.5 studs |
| Life | droplets 3 s, splats 3.6 s |
| Cull | skipped beyond the shared 300-stud camera range |

The 1.5-stud minimum travel stops a splat from exploding at the spawn point when the limb is lying against a wall or
floor (inferred).

## 6. Beams, sound, scripting
No beams or sounds.

### Stripping the clone
1. `Archivable = true`, `Clone()`, `Archivable = false` (characters are non-archivable).
2. Destroy every Script, LocalScript, ModuleScript, BodyColors, Tool, Accessory, Folder and Sound.
3. Destroy the Humanoid unless `saveHumanoid`.
4. For each BasePart: remove its `SmartBone` tag (on the copy, correctly), then keep it only if its name is in
   `limbNames`. Kept parts: Transparency 0 (the victim's real limb may already be hidden, and the copy inherits that),
   CanCollide true, CollisionGroup set to a group that does not collide with characters (inferred from the name),
   destroy after 8 s.
5. Every other part is destroyed. Motor6Ds live inside parts, so joints whose parent part was destroyed go with it;
   joints between two kept parts survive. Listing `UpperArm, LowerArm, Hand` therefore produces one rigid, jointed
   arm, and only `mainLimb` needs a CFrame and velocity.

### Why random tumble and positive-only Y
Y velocity is 0..40, never negative: the limb always pops up or sideways, never straight into the floor. Horizontal
ranges are symmetric and large (+-33..40), so two severs in a row never land the same way. The spin (up to 40 rad/s)
makes the piece read as loose mass instead of a sliding block (inferred).

### Why a clone instead of detaching the real limb
Detaching the real part would require the server to break the joint, replicate it and own the physics. A client-side
clone is free to simulate locally, cannot be desynced into the victim's real rig, and is culled at 200 studs.

```lua
--!strict
local TweenService = game:GetService("TweenService")

type SeverParams = {
	character: Model,
	keep: { string },      -- part names to keep, e.g. {"RightUpperArm", "RightLowerArm", "RightHand"}
	main: string,          -- the part that receives cf and velocity
	cf: CFrame,
	collisionGroup: string?,
}

local rng = Random.new()
local CULL_DISTANCE = 200

local function severLimb(p: SeverParams): BasePart?
	local camera = workspace.CurrentCamera
	if (p.character:GetPivot().Position - camera.CFrame.Position).Magnitude >= CULL_DISTANCE then
		return nil
	end

	local keepSet: { [string]: boolean } = {}
	for _, name in p.keep do keepSet[name] = true end

	local wasArchivable = p.character.Archivable
	p.character.Archivable = true
	local copy = p.character:Clone()
	p.character.Archivable = wasArchivable

	local kept: { BasePart } = {}
	for _, item in copy:GetDescendants() do
		if item:IsA("BasePart") then
			if keepSet[item.Name] then
				item.Transparency = 0
				item.Anchored = false
				item.CanCollide = true
				if p.collisionGroup then item.CollisionGroup = p.collisionGroup end
				table.insert(kept, item)
			else
				item:Destroy()
			end
		elseif item:IsA("LuaSourceContainer") or item:IsA("Accessory") or item:IsA("Tool") or item:IsA("Sound") then
			item:Destroy()
		end
	end

	copy.Parent = workspace
	local main = copy:FindFirstChild(p.main, true) :: BasePart
	main.CFrame = p.cf
	main.AssemblyLinearVelocity = Vector3.new(rng:NextNumber(-40, 40), rng:NextNumber(0, 40), rng:NextNumber(-33, 33))
	main.AssemblyAngularVelocity = Vector3.new(rng:NextNumber(-30, 30), rng:NextNumber(-40, 40), rng:NextNumber(-33, 33))

	task.delay(4, function()
		for _, part in kept do
			TweenService:Create(part, TweenInfo.new(1.5, Enum.EasingStyle.Linear), { Transparency = 1 }):Play()
		end
		task.wait(1.6)
		copy:Destroy()
	end)
	return main -- caller spawns blood at main.CFrame * CFrame.new(0, 0.5, 0) along main.CFrame.UpVector
end
```

## 7. Why it works, flaws, rules
Works:
- **Exact match for free**: the debris is the victim's own geometry, so it fits any avatar.
- **Short life, slow fade**: 4 s on the ground lets the player register the result; a 1.5 s linear fade avoids a
  pop; 9 s full cleanup keeps physics cost bounded.
- **Blood starts at the stump**, aimed along the limb's up axis, not at the limb centre.

Flaws:
- Uses deprecated `Velocity` / `RotVelocity`; use `AssemblyLinearVelocity` / `AssemblyAngularVelocity`.
- Clones the entire character (every accessory and part) and then deletes almost everything: wasteful for one limb.
  Cloning only the listed parts would be cheaper.
- `Archivable` restored to false instead of its previous value.
- Destroying BodyColors is harmless (colours are already on the parts) but pointless.
- The fade, destroy and model-destroy timers (4 + 1.5, 8, 9) are three separate magic numbers; one sequence would do.

Rules:
1. Cull gore debris beyond 200 studs from the camera.
2. Make severed parts from a stripped client-side clone of the victim, never by detaching the real rig.
3. Launch with Y velocity 0..40 (never down), horizontal +-33..40 studs/s, spin +-30..40 rad/s.
4. Emit blood from 0.5 studs along the cut end, along that axis, 5-6 droplets, with forward raycast collision and
   surface-aligned splats.
5. Hold 4 s, fade linearly over 1.5 s, destroy shortly after.
6. Put debris in a collision group that hits the world but not characters, so it never blocks movement.

Anti-patterns seen: deprecated velocity properties; cloning a whole character for one part; scattered cleanup timers.

## Gaps
- The caller (which limbs, where the real limb is hidden, how `cf` is computed) is server-side and not in the
  extract.
- Collision group setup (`Intangible`) is not in the extracted scripts; its collision rules are inferred from the
  name.
- The blood droplet and splat templates' own particles were not broken down.
