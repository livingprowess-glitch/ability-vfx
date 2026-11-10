# Hainawa

147 script lines, 74 instances: 30 emitters, 2 SpecialMesh shells with decals, 7 beams, 1 PointLight, 8 sounds.
The script uses only 16 of the emitters, both meshes and the light; the rest (beams, `Binding`, `FakePart`, `Idle`,
two loose emitters, all 8 sounds) are unused by this module. Worth studying for **a cancellable wind-up**: a
status-removal listener plus an alive flag that every later beat checks, and for **meshes that scale in from 0
while their decal fades on a different clock**.

## 1. What the player sees
Orange lightning crackles three times in the caster's left hand over a third of a second, then a burst detonates
9 studs in front of them: forward-facing orange rings, a grey shock circle, dust and gravel thrown forward along
the ground, and two textured shells that swell out of nothing and fade. If the move is interrupted during the
wind-up, the hand sparks are cut and no burst happens. **Category:** projectile-less ranged blast (wind-up + point
detonation).

Params (second argument): `{ Character, CameraTarget?, Perfected? }` (the last two are read and ignored).
Requires `Character.Status` and a `Left Arm` (R6 naming).

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | `Status.ChildRemoved` listener armed for `HainawaActive` | removal = cancel |
| 0.127 | `Charge` attachment cloned onto `Left Arm` (local offset (0, -1.2, 0), rolled 90 degrees: at the hand) | destroyed at 5.13 |
| 0.127, 0.252, 0.377 | 3 crackle rounds | each: Lightning1 x5, Lightning2 x1, Lightning3 x1 (`Emit` with `@EmitCount`) |
| 0.580 | If still active: listener disconnected, Charge emitters disabled | |
| 0.580 | `MeshEffects` pivoted to `root * (0, 0, -9)`; `EmitParticles(HitEffect)` | 13 emitters, all delay 0 |
| 0.580 | One batched dispatcher call with 5 tweens | both mesh `Scale` 0 -> authored over 0.5 s Quad Out; both decals -> Transparency 1 over 0.64 s (Sine InOut default); PointLight Brightness 0.5 -> 0 and Range 18 -> 0 over 0.3 s (Sine InOut) |
| ~1.1 | Shells fully grown (1.08) and gone (1.22) | |
| ~2.2 | Last wind/dust particle (life up to 1.6 s) | |
| 3.580 | MeshEffects destroyed | |

Wind-up 0.58 s, impact read ~0.6 s, total ~2.2 s visible, 3.58 s to cleanup. No timing is divided by an
animation speed.

## 3. Camera, screen, lighting
No shake, flash or FOV here. The only light is a PointLight on the hit part, #ff710c, Range 18, Brightness 0.5,
killed over 0.3 s: a dim, wide orange wash on the ground at the blast that is gone before the shells finish.
Low brightness with a big range tints the surroundings without clipping to white (inferred).

## 4. Mesh VFX
Both are Parts (Transparency 1) with a SpecialMesh (FileMesh) and a Decal. The part is invisible; the decal is what
renders on the mesh. The script records each mesh's authored `Scale`, sets it to 0, tweens it back.

| Layer | Mesh | Decal | Authored scale | Offset from hit point | Rotation | Scale tween | Decal fade |
|---|---|---|---|---|---|---|---|
| End | 8501563708 | 125292877384397, Face Top, starts opaque | (0.33, 0.27, 0.26) | 0.6 stud back toward the caster | (0, -90, 0) | 0 -> full, 0.5 s Quad Out | 0 -> 1 in 0.64 s |
| Start2 | 7628060784 | 107730493714449, starts at 0.8 | (3.44, 19.2, 3.44): 5.6x taller than wide | 1.9 back, 0.3 up | (60, 92, 90): long axis tilted ~30 degrees off the strike line | same | 0.8 -> 1 in 0.64 s |

Why: the decal fade outlasts the scale tween by 0.14 s, so each shell reaches full size while still faintly
visible and then dissolves in place, rather than vanishing mid-growth. Quad Out on scale front-loads the growth
(75% of size in the first half), which is the impact. The tall shell is tilted along the attack direction so it
reads as a forward-thrust column (inferred; the mesh shapes are not in the extract). Offsetting both shells
toward the caster keeps their bulk between the caster and the blast centre, where the camera sees it.

The script has a branch giving a mesh named exactly `Start` faster timings (0.35 s scale, 0.3 s fade); no mesh has
that name, so it never runs.

## 5. Particle stack

### Charge (3 emitters on the hand)
| Emitter | Texture | Count per round | Life | Size | Notes |
|---|---|---|---|---|---|
| Lightning1 | 11372187376 (4x4) | 5 | 0.1-0.4 | 3 | Br 25, Disc shape `ShapeInOut Inward` (partial 2.5), speed 15-30, drag 15, VelocityParallel: bolts converge on the hand |
| Lightning2 | 13778464872 (4x4, 32 fps) | 1 | 0.3 | 4 | Br 10, ZOffset 2 |
| Lightning3 | 13778471930 (4x4, 32 fps) | 1 | 0.2 | 3 | Br 10 |

Rounds 0.125 s apart with lifetimes 0.2-0.4 s overlap, so the hand never goes dark during the wind-up but each
round re-flashes it.

### Hit (13 emitters, 9 studs ahead)
| Role | Emitters | Texture | Count | Life | Size | Direction / notes |
|---|---|---|---|---|---|---|
| Forward shock rings | Shockwave, Circle, ParticleEmitter | 17604029439, 7216856402, 12923251942 | 3, 2, 2 | 0.18-0.2 | 0 -> 9.8-15.3 | EmissionDirection Front, VelocityPerpendicular: discs facing along the strike line. Shockwave travels forward at 11 studs/s. Opacity 3-6% (Br 6-10, LE 1) |
| Side crescents | Shockwave2 | 12043778355 | 6 | 0.1-0.15 | 0 -> 6 | Direction Right, Squash -0.25, TimeScale 0.8 |
| Strobe rings | 4 x ParticleEmitter (rotated attachment) | 12923251942 | 2 each | 0.2 | 0 -> 6.4-16.6 | #ff710c, Br 4-6, transparency blinks off between 37% and 48% of life; two travel back toward the caster at 17 studs/s |
| Flare | Flare | 1075864321 | no `@EmitCount` (count left to the helper's default) | 0.15 | 10 | Squash 0.75 -> -0.41 -> 0.53 |
| Ground dust | DustUp | 6741906057 | 10 | 0.7-1.1 | 0 -> 5.6 | 3.5 studs down; speed 0-56 forward, drag 6, accel 11 forward: dust thrown ahead |
| Gravel | Bits | 15740276373 (2x2, random frame) | 10 | 0.4-0.6 | 0 -> 0.28 -> 0 | speed 0-89, LE -1, grey |
| Wind | Wind1, Wind3 | 10859315454, 14329791140 (4x4) | 12, 6 | 0.55-1.6 | 0 -> 5.3-12.6 | facing forward, warm white |

Counts are low (1-12) and lifetimes short (0.1-0.2 s for every ring); dust and wind carry the 1-1.6 s tail.

## 6. Beams, sound, scripting
Beams, sounds: present as templates (a root beam with CurveSize1 10 and texture 12781852969 scrolling at 3.5;
six curved beams on `Binding` in mirrored pairs, CurveSize +-3.5) but not used by this script. No sound is played
here.

**Cancellable wind-up.**
1. Arm a `ChildRemoved` listener on the status folder before anything spawns.
2. Track everything spawned in a list; on cancel, disable emitters in it, destroy other instances, clear an
   `active` flag.
3. Every later beat (each crackle round, the detonation) checks `active` first.
4. Once the detonation commits, disconnect the listener: the blast must not be cancellable after it is visible.

```lua
--!strict
type WindUp = { active: boolean, spawned: { Instance }, track: (Instance) -> Instance, commit: () -> () }

-- Cancel a wind-up when a state marker is removed from a folder.
local function beginWindUp(statusFolder: Instance, markerName: string): WindUp
	local self = { active = true, spawned = {} } :: any
	local listener = statusFolder.ChildRemoved:Connect(function(child: Instance)
		if child.Name ~= markerName or not self.active then
			return
		end
		self.active = false
		for _, item in self.spawned do
			if item:IsA("ParticleEmitter") then
				item.Enabled = false
			else
				-- the source destroys outright; disabling emitters and destroying later keeps live particles
				for _, d in item:GetDescendants() do
					if d:IsA("ParticleEmitter") then d.Enabled = false end
				end
				task.delay(0.5, item.Destroy, item)
			end
		end
	end)
	function self.track(item: Instance): Instance
		table.insert(self.spawned, item)
		return item
	end
	function self.commit()
		listener:Disconnect()
	end
	return self :: WindUp
end

-- Usage: crackle 3 times, then detonate only if still active.
-- local w = beginWindUp(character.Status, "AbilityActive")
-- task.delay(0.127, function()
--     if not w.active then return end
--     local charge = w.track(chargeTemplate:Clone()) ...
--     for _ = 1, 3 do if not w.active then return end; burst(charge); task.wait(0.125) end
--     task.wait(0.2); if not w.active then return end
--     w.commit(); detonate()
-- end)
```

**Scale-from-zero shells with a separate decal clock.**

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Grow a decal-skinned SpecialMesh from 0 to its authored scale while the decal fades on a longer clock.
local function popShell(part: BasePart, growTime: number, fadeTime: number)
	local mesh = part:FindFirstChildOfClass("SpecialMesh")
	local decal = part:FindFirstChildOfClass("Decal")
	if not mesh or not decal then return end
	local fullScale = mesh.Scale
	mesh.Scale = Vector3.zero
	TweenService:Create(mesh, TweenInfo.new(growTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Scale = fullScale }):Play()
	TweenService:Create(decal, TweenInfo.new(fadeTime, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
		{ Transparency = 1 }):Play()
end
-- Source values: popShell(part, 0.5, 0.64)
```

Other details:
- **Batched dispatch:** all five tweens go out as one array to the dispatcher, which accepts a list of requests.
- The listener disconnects itself on cancel and is disconnected on commit, so it never outlives the wind-up
  except when the 0.127 s beat is skipped by an early cancel (then it has already disconnected).

## 7. Why it works, flaws, rules
Works: the wind-up is short (0.58 s) but has three distinct beats, so it reads as rhythm, not a glow. The
detonation is placed ahead of the caster with everything (rings, dust, wind) pointed along the strike line, so
the direction of the attack is legible from any camera angle.

Flaws:
- Cancel destroys the Charge attachment immediately, which deletes its live particles mid-air (a visible pop).
- Hard-coded `Left Arm`: R6 only.
- No distance culling, no animation-speed scaling.
- Half the template is unused; dead `Start` branch; an unused global helper function.

Rules:
1. Wind-ups: arm a cancel listener first; check an `active` flag before every beat; disconnect on commit.
2. Charge crackle: 3 rounds 0.125 s apart, lifetimes 0.2-0.4 s so rounds overlap; one emitter with Disc
   `ShapeInOut = Inward` for converging bolts.
3. Point detonation 8-10 studs ahead of the root; orient rings with EmissionDirection Front + VelocityPerpendicular
   so they face along the strike.
4. Shell meshes: scale from 0 with Quad Out over ~0.5 s; fade the decal over ~1.3x that.
5. Light at the blast: big Range (15-20), low Brightness (0.5), gone in 0.3 s.

Anti-patterns seen: destroying (not disabling) on cancel; unused template content shipped with the module.

## Gaps
- Mesh shapes for 8501563708 and 7628060784 are not in the extract; the "tall column" read comes from the scale
  ratio only.
- The 8 sounds and the beam/binding templates are presumably used by a server script or another client path not
  present among the effect modules.
