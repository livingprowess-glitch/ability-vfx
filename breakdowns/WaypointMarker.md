# WaypointMarker

145 script lines, 37 instances: one sound, two template parts (`Marker`, used; `MarkerOld`, legacy and unused),
28 particle emitters (21 on `Marker`, 7 on `MarkerOld`), one PointLight (on `MarkerOld`). No meshes, beams or trails.
Worth studying for three things: **a persistent world marker built from an impact rig left streaming**, **owner-only
information layers** (range sphere and ghost of yourself only the caster sees), and **a lifecycle with two end
triggers and an idempotent cleanup**.

## 1. What the player sees
A small orange portal crackles on the ground where the caster marked a recall point, and stays there for the
marker's duration; the caster alone also sees a translucent ghost of themselves standing on the spot and a shimmering
sphere showing how far away they can be and still recall. When the marker is used or expires, its particles stop,
the sphere shrinks away in 0.5 s and the ghost blinks out in 0.1 s.

**Category:** UI/world marker (persistent ability state marker). A sibling module (`WaypointTarget`) reuses this
module's `CreateRange` function and the same template to put a welded marker on an enemy instead of the ground.

Params from the server: `{ Character, CFrame, Duration, Range, AbilityVariant, Concealed }`.

## 2. Timeline
`D` = `Duration` (server value; not in the extract).

| t (s) | Fires | Values |
|---|---|---|
| 0 | `Marker` cloned at `CFrame`, parented to the debris folder | safety destroy at D + 3 |
| 0 | Sound `portal open`, parented to the marker (3D, follows it) | id 134847459602515, PlaybackSpeed 1.05, Volume 1.15 |
| 0 | Variant recolour of the marker (emitters, lights and the part's own Color) | Normal keeps orange `#ff8337`; variant A `rgb(85,170,255)` blue; variant B `rgb(120,20,150)` purple with its own colour sequence |
| 0 | Marker Size 0 -> 1x1x1 over 0.5 s (default Quad Out) | **no visible effect**: the part is Transparency 1 and its emitters do not scale with the part. Leftover from the visible neon `MarkerOld` (inferred) |
| 0 | Position check: if the marker is more than **15 studs** from the character's root, it is moved to `root * (0, -2.85, -1.25)` | foot level (an R15 root sits about 3 studs above the floor), 1.25 studs in front |
| 0 | 21 emitters already `Enabled` in the template start streaming | about **122 particles/s** combined, all `LockedToPart` |
| 0 (caster only) | Ghost clone of the caster at their current position | dispatcher `CharacterClone`: anchored copy, every part ForceField material in the marker's colour, `baseTransparent` 0.7, `infiniteLasting` (no timer) |
| 0 -> 0.35 (caster only) | Range sphere: Ball part, ForceField material, Size 0 -> `2 * Range` per axis, Transparency 1 -> 0 | TweenInfo(0.35) = Quad Out; destroyed at D by debris timer |
| 2 (others, if `Concealed`) | Early cleanup for non-caster clients | emitters off, size tween to 0 over 0.5 s, destroyed at 4 s |
| D, or the moment the caster's `Status` folder loses its `WaypointMarker` child | `cleanUp` (runs once, guarded by a flag) | emitters `Enabled = false`; marker destroyed 2 s later (the 0.05-1 s particles finish naturally) |
| same (caster only) | Ghost: `ClearClones` | every ghost part Transparency -> 1 over 0.1 s Linear, ghost destroyed at 0.1 s |
| same (caster only) | Sphere: Size -> 0 and Transparency -> 1 over 0.5 s | destroyed at 0.5 s |

Total: **D + 2 s** for the marker, D + 0.5 s for the sphere. The D + 3 debris timer is a backstop.

## 3. Camera, screen and lighting
None. A persistent marker must not touch the camera: it can last many seconds and coexists with combat (inferred).
The legacy `MarkerOld` carried a PointLight (Range 5, Brightness 2, `#ffaa7f`); the new marker has no light and gets
its glow from LightEmission 0.4-1 and Brightness 5-36 particles instead, which costs nothing per pixel of world
geometry and does not flicker floor lighting for a long-lived object (inferred).

## 4. Mesh VFX
No meshes. The two parts are carriers:

| Part | Size | Material | Colour | Transparency | Role |
|---|---|---|---|---|---|
| `Marker` | 1x1x1 block | Neon | `#ffaa7f` | 1 | invisible carrier of 2 attachments; its Color is read back after the variant recolour to tint the ghost and the sphere |
| `MarkerOld` (unused) | 1x1x1 block | Neon | `#ffaa7f` | 0 | visible glowing cube + light + 7 emitters |
| Range sphere (script-made) | 0 -> 2R | ForceField | marker colour | 1 -> 0 | caster-only range read |

**Why ForceField for the sphere:** a ForceField-material ball at Transparency 0 is not a solid ball; the engine draws
an animated, view-angle-dependent shimmer that is strongest at the silhouette. From inside the sphere the caster sees
a faint moving boundary rather than a wall, so a 2R sphere that may be 50+ studs across never blocks view (inferred
from the material's known look). The same material is used for the ghost clone, so both caster-only layers share one
visual language: "only you see this".

## 5. Particle stack
21 emitters on `Marker`, all **Enabled in the template** (streaming), all `LockedToPart`, colour `#ff8337` before
the variant recolour. They are an impact rig (names "Imp", "Explosion", "Spiked Right Impact", "Dusty Impact")
reused as a loop: each burst element is given a low Rate (1-8/s, one shard layer 50/s) so the marker keeps
re-detonating on a small scale. All 21 sampled.

Two attachments set the planes:
- `Explosion/Imp2`: unrotated, emission Up. VelocityPerpendicular layers are **flat on the ground**.
- `Explosion/Imp`: rotated -90 degrees about X, emission along the part's look vector. VelocityPerpendicular layers
  stand **upright, facing the marker's forward**, like a portal disc. With the snapped CFrame (foot level, facing the
  caster's forward) that disc stands on the ground in front of the caster.

### Imp2 (ground plane), 7 emitters, about 83 particles/s

| Role | Texture | Rate | Life | Size | Other | Why |
|---|---|---|---|---|---|---|
| Ground rings x3 | 11820076505 (soft ring) | 6 each | 0.08-0.13, 0.08-0.21, 1.0 | 0 -> 4.6-5.9 | TimeScale 0.55; one ring LightEmission -2, Brightness 0 | the dark ring (negative LightEmission) under the bright one gives the ring an edge on bright floors; 0.55 TimeScale stretches the short lives to 0.15-1.8 s real time |
| Spiked impact | 14379746490 (4x4 OneShot) | 6 | 0.23-0.76 | 0 -> 4.5 | speed 11-22, drag 7, VelocityParallel, Brightness 11, ZOffset 3 | spikes fly outward and stop: a pulse |
| Star flare | 8905832887 | 6 | 0.3 | 0 -> 11.5 | RotSpeed 433, Brightness 15, ZOffset 5 | biggest and front-most element: the twinkle that reads at distance |
| Shards x2 | 16090738601 (4x4, random start) | 3.24 and 50 | 0.011-0.13 | 0 -> 1.7-1.9 -> 0 | speed 10-30, drag 10.8, Squash 0.15 -> 3-3.9, Rotation -90, TimeScale 0.65, ZOffset -1 | high-rate, very short streaks = constant crackle; squash stretches them along velocity |

### Imp (upright plane), 14 emitters, about 39 particles/s

| Role | Texture | Rate | Life | Size | Other | Why |
|---|---|---|---|---|---|---|
| Core flashes "Aura" x3 | 117657940661936 (2x2), 138155301871774 (4x4) | 3 | 0.11-0.17 | 0 -> 6.4 (+-1.3) | flipbook 22 fps, Brightness 35, transparency 0 until 26% then 0.9 | very bright, very short: the portal "pops" 9 times per second |
| Disc shockwaves x2 | 114681073274543 | 3 | 0.37 (B0) / 0.17 (B25) | 0 -> 5.3 / 6.6 | dark copy lives twice as long | same bright-over-dark pairing as the ground rings |
| Soft halo | 87154945076020 (4x4) | 1 | 0.33-0.66 | 0 -> 5.3 | Transparency 0.93, ZOffset 4 | barely-there glow that fills gaps between pops |
| Sparks | 89556028133835 | 1 | 0.07-0.24 | 0 -> 1.1 -> 0 | speed 35-86, drag 4, Squash 0.5 | fast radial spits |
| Grow/shrink pair | 87213431126269 (0 -> 4.7), 103380308213829 (7.5 -> 0.09) | 1 each | 0.05-0.07 | opposite curves | Brightness 33-36 | one implodes while the other explodes, in 3-4 frames: reads as a flicker, not a shape |
| Dust impact | 10198439352 (4x4) | 8.1 | 0.07-0.24 | 0 -> 8.9 | Brightness 11, LightEmission 0.32 | widest element, low emission: body |
| Squash wind | 111887319306165 (4x4) | 3 | 0.15-0.37 | 0 -> 5.1 | Squash curve oscillates -1.95 to +0.68 | the oscillating squash makes the shape wobble |
| Embers | 117393586941131 | 3 | 0.4-0.91 | 0 -> 0.6 -> 0 | speed 1.8-26, accel (0,-5,0), all directions | the only gravity-affected layer: residue |
| Swirls x2 | 119917415602217 | 3 | 0.55 | 0 -> 9 | RotSpeed -785 to -4228 deg/s, Transparency 0.85-0.68 | spinning faint vortex: the "portal" read |

`@TimeScale_Start/End/Duration` attributes (0.55/0.65/1, 0.055-0.1 s) are authoring metadata for an editor tool
(only that tool reads them); at runtime only the baked `TimeScale` property matters.

### MarkerOld (legacy, unused), 7 emitters, `#ffaa7f`
Glow 12160798454 (size 5, Transparency 0.9-1, Rate 5), three rings 17848837505 / 17848614566 (life 0.08-0.24,
size 2.2-4.9, VelocityPerpendicular), a centre flash, and 20 sparks 10213978205 (speed 10-100, drag 20) at Rate 25,
plus the PointLight. All `@EmitDelay` 0.15. A glowing cube with a halo: it marks a point but has no motion
vocabulary. The new rig replaces it with an "always mid-impact" loop.

## 6. Beams, sound, scripting
No beams or trails. One sound: `portal open` 134847459602515 at 1.05 speed (a hair higher, brighter), Volume 1.15,
parented to the marker so it is positional.

### Techniques
- **Impact rig as a loop.** Instead of authoring a looping effect, the burst rig is left `Enabled` with low Rates.
  Because every layer has a 0.05-0.4 s life, the result is a continuous series of tiny overlapping detonations.
  Stopping is one loop setting `Enabled = false`, and the 2 s wait lets live particles finish (no pop).
- **Trust the local character when the server position disagrees.** If the server CFrame is more than 15 studs
  from where this client sees the caster, the marker is moved to the caster's feet (inferred purpose: latency or a
  stale server position).
- **Owner-only layers.** `LocalPlayer == GetPlayerFromCharacter(character)` gates the ghost clone and the range
  sphere. Opponents see only the marker (or, with the concealed upgrade, see it for 2 s then lose it).
- **Two end triggers, one guarded cleanup.** End when the duration expires *or* when the status child disappears
  (the ability consumed the marker early). A boolean makes cleanup idempotent; the status listener disconnects
  itself. Flaw: the timer path does not disconnect the listener, so it stays connected until the next status change
  or the character is destroyed.
- **Sphere grow 0.35 s, shrink 0.5 s.** Appear fast (information should arrive with the action), leave a little
  slower so the change is noticed.

```lua
--!strict
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

-- A caster-only range sphere plus a marker with two end conditions and one cleanup.
local function createRangeSphere(at: CFrame | BasePart, radius: number, color: Color3, life: number): Part
	local sphere = Instance.new("Part")
	sphere.Shape = Enum.PartType.Ball
	sphere.Material = Enum.Material.ForceField
	sphere.Color = color
	sphere.Size = Vector3.zero
	sphere.Transparency = 1
	sphere.CanCollide, sphere.CanQuery, sphere.CanTouch, sphere.CastShadow = false, false, false, false
	if typeof(at) == "Instance" then
		sphere.Massless = true
		local weld = Instance.new("WeldConstraint")
		sphere.CFrame = at.CFrame
		weld.Part0, weld.Part1 = at, sphere
		weld.Parent = sphere
	else
		sphere.Anchored = true
		sphere.CFrame = at
	end
	sphere.Parent = workspace
	TweenService:Create(sphere, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * radius * 2,
		Transparency = 0,
	}):Play()
	task.delay(life + 1, function() sphere:Destroy() end) -- backstop
	return sphere
end

local function runMarker(marker: BasePart, owner: Model, statusName: string, duration: number, radius: number)
	local isOwner = Players.LocalPlayer.Character == owner
	local sphere = if isOwner then createRangeSphere(marker.CFrame, radius, marker.Color, duration) else nil
	local status = owner:WaitForChild("Status")
	local done = false
	local connection: RBXScriptConnection? = nil

	local function finish()
		if done then return end
		done = true
		if connection then connection:Disconnect() end
		for _, item in marker:GetDescendants() do
			if item:IsA("ParticleEmitter") then item.Enabled = false end
		end
		task.delay(2, function() marker:Destroy() end) -- let live particles finish
		if sphere and sphere.Parent then
			TweenService:Create(sphere, TweenInfo.new(0.5), { Size = Vector3.zero, Transparency = 1 }):Play()
			task.delay(0.5, function() sphere:Destroy() end)
		end
	end

	connection = status.ChildRemoved:Connect(function()
		if not status:FindFirstChild(statusName) then finish() end
	end)
	task.delay(duration, finish)
end
```

## 7. Why it works, flaws, rules
Works:
- **Two audiences, two levels of information.** Opponents get a small, readable, coloured beacon (where the caster
  can come back to). The caster also gets *where I will be* (the ghost) and *how far I may roam* (the sphere).
  Neither caster layer is shown to others, so they cannot be used against the caster.
- **Living marker.** A static glow on the ground is easy to miss and looks like map decoration; a marker that pops
  9 times a second with sparks and a spinning swirl reads as an active ability.
- **Colour comes from one place.** Variant recolour runs on the marker, then the marker's Color is read back for the
  ghost and the sphere, so all three always agree.

Flaws:
- The 0.5 s grow and shrink tweens of the invisible marker part do nothing; they are left from the old visible part.
- About 122 particles/s for D seconds per marker with no distance culling (`CanPlayEffect` is not called).
- The status listener is not disconnected on the timer path.
- Particles are `LockedToPart` on a marker that never moves (on the ground); harmless here, needed in the welded
  enemy variant, which shares the template.

Rules:
1. For a persistent marker, reuse a short burst rig with each layer's Rate at 1-8/s (one crackle layer up to 50/s)
   and lifetimes 0.05-0.4 s; stop by disabling emitters and destroy 2 s later.
2. Pair each bright ring with a dark one (LightEmission negative, Brightness 0) so the shape survives bright floors.
3. Put a ground-plane attachment and an upright attachment (rotated -90 degrees on X) in the same rig to get a
   floor ring and a standing disc from the same textures.
4. Caster-only information (range, preview of the destination) goes in ForceField-material geometry, gated on
   `LocalPlayer`.
5. Range sphere: grow 0 -> 2R in 0.35 s Quad Out; remove in 0.5 s.
6. End persistent effects on whichever comes first: the timer or the status flag disappearing; make cleanup
   idempotent and disconnect every listener in it.
7. Read the final colour back from the recoloured template and feed it to every satellite layer.

Anti-patterns seen: tweening the size of an invisible part; no distance culling on a long-lived streaming rig; a
listener only disconnected on one of two exit paths; a legacy template (`MarkerOld`) shipped alongside the new one.

## Gaps
- The server values of `Duration` and `Range` are not in the extract.
- `CharacterClone`'s handling of `baseTransparent` is ambiguous in the decompiled dispatcher (the comparison result is
  discarded); the intent appears to be a minimum transparency of 0.7 for the ghost, not verified.
- Texture images were not viewed; roles are inferred from names, curves and usage.
