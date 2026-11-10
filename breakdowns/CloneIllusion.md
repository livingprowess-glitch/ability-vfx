# CloneIllusion

86 script lines, 53 instances: two sounds and one spawn-burst part (`clonespawn`) with 44 emitters on four
attachments. No meshes, beams or lights. Worth studying for one technique: **a decoy clone that copies the caster's
live pose every frame and mirrors the caster's movement across a plane**.

## 1. What the player sees
With a purple puff and a high-pitched summon sound, a copy of the caster appears and moves as their mirror image:
when the caster steps left the copy steps right, when they step forward it steps forward, and it plays every
animation the caster plays, nametag included for everyone except the caster. After 7.5 s (or when the server ends
it) a second purple puff and a de-summon sound replace it.

**Category:** aura/transform (decoy / clone illusion).

Params: `{ Character, StartPos (CFrame), Duration? (default 7.5), Actor? (an instance whose removal ends the clone) }`.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | `CloneSummon` sound at `StartPos.Position` | id 91458170737978, **PlaybackSpeed 2** (an octave up, half length) |
| 0 | Clone built (see scripting) and pivoted to `StartPos`, parented to the debris folder | |
| 0 | First pose update | clone snaps to the mirrored pose immediately, before the first frame renders |
| 0 | `clonespawn` burst at the clone's root, all 44 emitters at once (no `@EmitDelay`) | about 157 particles requested; part destroyed at 3 s |
| every Heartbeat | Pose copy + mirrored root | all parts |
| until 7.5 s, or the `Actor` is removed | polling loop, one `task.wait()` per frame | |
| end | Heartbeat disconnected; second `clonespawn` burst at the clone's root; `CloneDesummon` sound | id 87715133394693, speed 1; clone destroyed the same frame |
| end + 3 | Second burst part destroyed | longest particle 3.2 s |

Total: Duration + about 3 s of trailing particles (10.5 s at the default).

## 3. Camera, screen and lighting
None. A decoy that shook the camera or flashed would announce itself (inferred).

## 4. Mesh VFX
None. The "mesh" is the cloned character itself.

## 5. Particle stack
44 emitters, all `Enabled = false`, all fired once per burst. Purple family `#973cff` / `#9f29ff` / `#b162ff` /
`#a95dff`, white rings, grey dust. All sampled.

Three attachments sit at the root (the `clonespawn` part is placed on the clone's root, about 3 studs above the
floor); one child attachment is offset **-2.55 studs**, i.e. at the feet, and carries every ground element.

| Role | Textures (examples) | Count | Life | Size | Motion / other | Why |
|---|---|---|---|---|---|---|
| Impact frames | 131918057982275, 82473136093916, 88146287569612 (4x4), 97905058601812 | 0.5-1 | 0.095-0.24 | 0 -> 4-8.5 | static, Brightness 5, LightEmission 0, ZOffset 1-2, squash on two | the "pop": a 0.1-0.2 s stylised burst frame at chest height |
| Fast outward discs | 18738249123 x2 | 3 | 0.18-0.33 | 0 -> 5-6.6 | static, LightEmission 1 | quick bright expansion behind the impact frame |
| Circles | 867619398 x2 | 0.5 | 0.72-1.04 | 0 -> 5.8-6.4 | Brightness 0.1 | soft lingering disc |
| Fire / energy | 13712000835 (8x8) x2, 11841348746 (4x4), 16867490141 (4x4) | 4.5-5.4 | 0.28-2.9 | 0 -> 1.8-5.3 | speed 2.6-20, drag 1.7-5, slight upward accel 0.1-1.2 | the purple body; slow and long, rises a little |
| Rough streaks | 13751934467 x2 | 5 | 0.08-0.24 | 0 -> 1.6-2 -> 0 | speed 12-60, drag 5-8.4, VelocityParallel, Squash -1.1 | fast radial streaks: speed of the split |
| Specks | 13386858482, 13387960381, 13712002093, 8511527728 | 10-11.5 | 0.24-2.6 | 0.45-2.4 -> 0 | speed 8-60, drag 5.9-8.4, Brightness 25, one with upward accel 9.4 | glitter that decelerates and floats up |
| Spiral rings "1" | 9626835260 x2 | 5 | 0.77-1.16 | 0 -> 2.2 | speed 11.7, Spread 500, RotSpeed 258, Transparency 0.93-0.95 | faint spinning wisps |
| Dark ring | 119175605555395 (4x4) | 0.5 | 0.46 | 4.2 -> 7.4 | black, LightEmission 0.3, Transparency 0.88 | slight darkening under the bright layers |
| White flat rings (feet) | 128859179370323, 89987616093488, 91485173614603, 106324357388744, 138889574626806, 76134858400570, 91805742607453, 89499126269426 | 0.5-2 | 0.09-0.75 | 0 -> 5-8.4 | VelocityPerpendicular (flat on the floor), Transparency 0.64-0.89, TimeScale 0.3-0.75 | layered floor shockwaves, mostly very faint; slow TimeScale stretches them |
| Wind sheets (feet) | 95752524558827 (4x4), 74406026456360, 85563186076856, 95143770508905, 94660750010418, 111453160791180 | 0.5-1.5 | 0.3-3.2 | up to 13 | flat, Transparency 0.37-0.83 | wide pale disc of displaced air, the longest-lived layer |
| Dust (feet) | 16871608254, 14945509165 (4x4) | 3-7 | 0.6-2.2 | 0 -> 3.2-4 | speed 9-36, drag 6-7, grey, `LockedToPart` | ground kick-up |
| Smoke (feet) | 13464599286 (4x4) | 27.5 | 0.4-0.8 | 0.3 -> 3.2 | speed 19, drag 3.8, TimeScale 0.75, Transparency 0.82 | thin smoke ring hugging the floor |
| Sphere (feet) | 15556583761 | 0.5 | 0.66 | 0 -> 6.2 | Disc shape, Brightness 10 | |

Fractional `@EmitCount`s (0.5, 1.5, 4.5, 11.5, 27.5) look like authored integers halved by a global density pass.
`Emit` takes an integer, so a 0.5 count probably emits nothing (unverified); if so, about 12 of the 44 layers never
appear. Round counts after scaling.

## 6. Beams, sound, scripting
No beams or trails. Two sounds: summon 91458170737978 at **2x speed** (a short, bright chirp: the copy splitting
off), de-summon 87715133394693 at 1x. Both are played at a Vector3 (temporary attachment), not attached to the
clone, so they do not follow it.

### Building the clone
1. Toggle `Archivable` true on the character, `Clone()`, set it back to false (characters are not archivable).
2. If the clone belongs to the local player, `Humanoid.DisplayDistanceType = None`. Opponents still see a
   nametag and health bar on the copy, the caster does not (no confusing double name over their own decoy).
3. Delete every script, tool, ForceField, trail, seat **and every BasePart** from the clone. What remains is the
   Model, Humanoid, clothing and other non-part objects.
4. For each BasePart of the real character: remove its `SmartBone` tag, clone it, set CollisionGroup to a
   non-colliding group, `Anchored = true`, `CanCollide = false`, strip all children except visuals (Texture,
   SpecialMesh, Decal, SurfaceAppearance, name tag and anything flagged `@CharacterEffect`), parent it directly
   to the clone. This yields a **flat set of anchored visual parts with no joints**, including accessory handles.
5. `PrimaryPart = HumanoidRootPart` copy. Disable FallingDown and Ragdoll states on the clone's Humanoid.

### Per-frame update
- Every part copy takes its source part's **world CFrame**. The whole clone is now an exact overlay of the caster in
  the current animation pose.
- Then `PivotTo` the clone so its root sits at the caster's root CFrame **reflected** across a vertical plane through
  `StartPos` that contains `StartPos`'s look and up vectors. The reflection helper mirrors the position and
  orientation and re-flips one axis so the result is a proper rotation.
- Net effect: the pose is copied rigidly (left arm stays the left arm, it is not a true mirror image), but the root
  path is mirrored: lateral motion is inverted, forward and vertical motion are shared. At fire time the caster is
  at `StartPos`, so the clone appears on top of them and splits away as soon as they strafe.

### Why rebuild the parts instead of using the clone's own
Cloned characters keep Motor6Ds and physics; to make them follow you would have to drive every joint or replay every
animation track. Copying the world CFrames of anchored, jointless parts is one assignment per part per frame and
mirrors any animation, emote, tool pose or ragdoll exactly, with no animator on the clone (inferred).

### Ending
A `repeat task.wait() until` loop checks elapsed time against `Duration` and whether `Actor` (server-side object
for the decoy) still has a parent. The server can end the illusion early just by destroying that object.

```lua
--!strict
local RunService = game:GetService("RunService")

-- Mirror a CFrame across the plane through `plane.Position` spanned by plane.LookVector and plane.UpVector.
local function mirrorAcrossPlane(cf: CFrame, plane: CFrame): CFrame
	local normal = plane.RightVector
	local function reflect(v: Vector3): Vector3
		return v - 2 * v:Dot(normal) * normal
	end
	local pos = plane.Position + reflect(cf.Position - plane.Position)
	-- reflect look and up, rebuild a right-handed frame
	return CFrame.lookAlong(pos, reflect(cf.LookVector), reflect(cf.UpVector))
end

local VISUAL_CHILDREN = { "Texture", "Decal", "SpecialMesh", "SurfaceAppearance" }

local function isVisual(child: Instance): boolean
	for _, className in VISUAL_CHILDREN do
		if child:IsA(className) then return true end
	end
	return false
end

-- Returns a stop function. `source` is the live character; `plane` is the mirror plane.
local function startMirrorDecoy(source: Model, plane: CFrame, hideNameForViewer: boolean): () -> ()
	source.Archivable = true
	local decoy = source:Clone()
	source.Archivable = false

	for _, item in decoy:GetDescendants() do
		if item:IsA("BasePart") or item:IsA("LuaSourceContainer") or item:IsA("Tool") then
			item:Destroy()
		end
	end
	local humanoid = decoy:FindFirstChildOfClass("Humanoid")
	if humanoid and hideNameForViewer then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	end

	local copies: { [BasePart]: BasePart } = {}
	for _, part in source:GetDescendants() do
		if part:IsA("BasePart") then
			local copy = part:Clone()
			for _, child in copy:GetChildren() do
				if not isVisual(child) then child:Destroy() end
			end
			copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch = true, false, false, false
			copy.Parent = decoy
			copies[copy] = part
			if part.Name == "HumanoidRootPart" then decoy.PrimaryPart = copy end
		end
	end
	decoy.Parent = workspace

	local root = source:FindFirstChild("HumanoidRootPart") :: BasePart
	local function update()
		for copy, original in copies do
			copy.CFrame = original.CFrame -- exact pose overlay
		end
		decoy:PivotTo(mirrorAcrossPlane(root.CFrame, plane)) -- then move the whole pose
	end
	update()
	local connection = RunService.Heartbeat:Connect(update)

	return function()
		connection:Disconnect()
		decoy:Destroy()
	end
end
```

## 7. Why it works, flaws, rules
Works:
- **Believable by construction.** The clone is the caster's own geometry in the caster's own pose every frame, so no
  animation set can drift out of sync; only the path differs. Mirrored lateral motion keeps the two separating
  while both visibly "do the same thing".
- **Deception tuned per viewer.** Opponents see a nametag on the decoy; the caster does not.
- **Spawn and despawn share one burst.** The same purple puff at the clone's root covers the pop-in and the
  pop-out, so the clone never visibly appears or vanishes on its own.

Flaws:
- `RemoveTag("SmartBone")` is called on the **real** character's parts, not the copies, permanently removing that
  tag (and whatever soft-body behaviour it drives) from the caster. Remove tags on the copies.
- Polling with `repeat task.wait()` when `Actor.AncestryChanged` or `Destroying` would do.
- No distance culling; the clone updates every frame for every viewer, and the per-frame cost scales with part count
  (accessories included).
- The pose is not mirrored, only the root. A true mirror would also swap left and right limb CFrames reflected
  across the plane; the half-mirror is fine for a decoy but reads oddly if both stand face to face.
- `Archivable` is restored to false rather than to its previous value.
- Fractional emit counts (see section 5).

Rules:
1. To make a live copy of a character, clone anchored, jointless visual parts and copy world CFrames every Heartbeat;
   do not try to re-animate the clone.
2. Move the copied pose as one rigid body with `PivotTo` after the copy, so the per-part copy and the root transform
   stay independent.
3. Strip scripts, tools, ForceFields, trails, seats and every non-visual child from the copy; keep Texture, Decal,
   SpecialMesh, SurfaceAppearance.
4. Hide the decoy's nametag only for its owner.
5. Cover spawn and despawn with the same short burst (0.1-0.3 s pop frames over a 1-3 s ground wind and dust layer,
   all at the root with the ground layers 2.5 studs below).
6. Let the server end the effect by destroying a handle object, and also enforce a client-side duration cap.
7. Never mutate the source character while building an effect from it.

Anti-patterns seen: mutating the real character's tags; poll loops instead of events; fractional emit counts.

## Gaps
- The server side (what `Actor` is, how the decoy's hitbox works) is not in the extract.
- Whether `Emit(0.5)` emits 0 or 1 particle was not verified in the engine.
- Textures were not viewed.
