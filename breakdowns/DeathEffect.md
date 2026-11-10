# DeathEffect

134 script lines, 8 instances: two loose ParticleEmitter templates (`DeathParticle`, `DeathParticle2`) and an
unused `Model` holding four variants. One shared sound. The reference for **dissolving a dead character**:
freeze every part, fade every visible surface (including welded props that live outside the model), mute its
sounds, and parent size-scaled smoke emitters directly to each body part so the whole silhouette smokes away.

## 1. What the player sees
A killed character stops dead mid-pose, smokes from every limb (black wisps and rising specks, or blue/custom
glowing ones), and fades to nothing over 2 s while its sounds die out and a death sound plays.
**Category:** hit-react (death dissolve).

Params (second argument): `{ Model, Color?, Race? }`. `Color` overrides the smoke colour; `Race` selects black
smoke for two monster races; otherwise blue.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Walk all descendants (and descendants of externally welded parts); anchor every BasePart; disable every emitter in the model; collect visible surfaces and sounds | |
| 0 | Fade surfaces: Transparency -> 1 over 2 s (dispatcher multi-object tween, Quad Out default) | every BasePart / Decal / Texture with Transparency < 1 |
| 0 | Fade sounds: Volume -> 0 over 2.5 s (Quad Out) | |
| 0 | Death sound 7451955427 (vol 1.25) on the root | |
| 0 | Direct children: disable Beams and emitters; for each visible BasePart add two smoke emitters, CanCollide false, CollisionGroup `Intangible`, velocity 0, anchored | rates scaled by part size (below) |
| 2 | Smoke emitters disabled | |
| ~4.25 | Last smoke particle (life up to 2.25 s) gone | |

2 s fade, ~4.3 s total. The module never destroys the model (respawn/despawn does).

## 3. Camera, screen, lighting
None. A death that happens many times per minute in a crowd should not touch the camera (inferred).

## 4. Mesh VFX
None; the character's own parts are the "mesh".

## 5. Particle stack

| Template | Texture | Rate after scaling | Life | Size | Motion | Opacity | Notes |
|---|---|---|---|---|---|---|---|
| DeathParticle (smoke) | 12441202218 (8x8 flipbook, OneShot) | 7 x k (3.5-8.75) | 1-2.25 | 1.95 -> 1 (x 1.1k) | speed 1-3 (x k), spread 60, drag 3, accel +5 up | 1 -> 0.79 -> 1 (21% peak) | starts big and shrinks: the smoke contracts as it rises |
| DeathParticle2 (specks) | 6741904721 | 4.8 x k (2.4-6) | 1-2 | 0.15 flat (x 1.1k) | speed 0, accel +5, LockedToPart | 1 -> 0 at 15% of life -> 1 | tiny bright specks that rise from the surface |

`k = clamp(|part.Size| / 2.5, 0.5, 1.25)`. For an R6 rig: arms/legs/head (|size| 2.45) k = 0.98, torso
(|size| 3) k = 1.2. So the torso smokes about 20% more and bigger than the limbs, and tiny accessories are
floored at half rate so they still visibly smoke.

Colour by case:
| Case | Colour | LightEmission | Read |
|---|---|---|---|
| `Color` given | that colour | 1 | glowing, owner-themed |
| monster race | black | 0 | ink smoke that reads on bright and dark maps |
| default | #0055ff | 1 | blue glowing dissolve |

Why emitters on the parts: a ParticleEmitter parented to a BasePart spawns across that part's volume, so 6 parts
x 2 emitters reproduce the body's silhouette with no attachment placement. The unused `Model` folder has
humanoid-specific variants (#00aaff/#0055ff, accel +12, 360 spread) that this script never reads.

## 6. Beams, sound, scripting
Sound: `HollowDeath` from the shared sound folder, 7451955427, volume 1.25, parented to the root. The model's own
sounds are faded rather than stopped, so footsteps or loops trail off under the death sound.

**Collect-and-fade with weld following.** A recursive handler with a visited set:
- BasePart -> anchor.
- Visible BasePart/Decal/Texture -> fade list.
- ParticleEmitter -> disable.
- Sound -> volume-fade list.
- Weld/WeldConstraint whose `Part1` is **outside** the model (weapons or props welded to a hand but parented
  elsewhere) -> add that part to the fade list and recurse into its descendants.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Freeze and fade a character, including props welded to it from outside its hierarchy.
local function dissolveCharacter(model: Model, smokeTemplates: { ParticleEmitter }, fadeTime: number)
	local visited: { [Instance]: boolean } = {}
	local surfaces: { Instance } = {}
	local sounds: { Sound } = {}

	local function visit(item: Instance)
		if visited[item] then return end
		visited[item] = true
		if item:IsA("BasePart") then
			item.Anchored = true
		end
		if (item:IsA("BasePart") or item:IsA("Decal")) and (item :: any).Transparency < 1 then
			table.insert(surfaces, item) -- Texture is a Decal subclass
		elseif item:IsA("ParticleEmitter") then
			item.Enabled = false
		elseif item:IsA("Sound") then
			table.insert(sounds, item)
		elseif item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			local other = (item :: any).Part1 :: BasePart?
			if other and not other:IsDescendantOf(model) then
				visit(other)
				for _, d in other:GetDescendants() do visit(d) end
			end
		end
	end
	for _, d in model:GetDescendants() do visit(d) end

	local info = TweenInfo.new(fadeTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, s in surfaces do TweenService:Create(s, info, { Transparency = 1 }):Play() end
	local soundInfo = TweenInfo.new(fadeTime * 1.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, s in sounds do TweenService:Create(s, soundInfo, { Volume = 0 }):Play() end

	-- Smoke from each visible body part, scaled by part size.
	local spawned: { ParticleEmitter } = {}
	for _, child in model:GetChildren() do
		if child:IsA("BasePart") and child.Transparency < 1 then
			local k = math.clamp(child.Size.Magnitude / 2.5, 0.5, 1.25)
			for _, template in smokeTemplates do
				local e = template:Clone()
				e.Rate *= k
				e.Speed = NumberRange.new(e.Speed.Min * k, e.Speed.Max * k)
				local keys = {}
				for _, kp in e.Size.Keypoints do
					table.insert(keys, NumberSequenceKeypoint.new(kp.Time, kp.Value * k * 1.1, kp.Envelope * k * 1.1))
				end
				e.Size = NumberSequence.new(keys)
				e.Enabled = true
				e.Parent = child
				table.insert(spawned, e)
			end
			child.CanCollide = false
			child.AssemblyLinearVelocity = Vector3.zero
		end
	end
	task.delay(fadeTime, function()
		for _, e in spawned do e.Enabled = false end
	end)
end
-- Source values: fadeTime 2; base rates 7 and 4.8 per emitter at k = 1.
```

## 7. Why it works, flaws, rules
Works: anchoring first freezes the death pose (no ragdoll flop), so the dissolve reads as the body evaporating.
Smoke stops exactly when the body is invisible (both 2 s), and particles alive at that moment carry ~2 s of tail.
Sounds fading over 2.5 s (0.5 s longer than the visuals) avoids a hard audio cut on the last visible frame.

Flaws:
- Externally welded parts are added to the fade list without the `Transparency < 1` check and are not anchored
  themselves (only their descendants are visited).
- Smoke is added only for direct children of the model; accessories (handles inside Accessory) fade but do not
  smoke.
- Writes the deprecated `Velocity` property.
- No distance culling; in a crowd, every death runs a full descendant walk and adds ~12 emitters.

Rules:
1. Death dissolve: anchor all parts first, fade visible surfaces to 1 over ~2 s, fade sounds over ~1.25x that.
2. Follow welds to parts outside the model so held props vanish with the body.
3. Parent smoke emitters to the parts themselves; scale rate, speed and size by `clamp(|Size| / 2.5, 0.5, 1.25)`.
4. Smoke: 8x8 flipbook, 1-2.25 s life, 20% peak opacity, size shrinking 2 -> 1, accel +5 up; specks: 0.15 stud,
   LockedToPart, opaque at 15% of life.
5. Disable the emitters at the same time as the fade completes; let particles finish on their own.
6. Move dead parts to a non-colliding collision group so living characters do not trip on the frozen corpse.

Anti-patterns seen: `Velocity` writes; unused template variants left in the module.

## Gaps
- `Shared.MultiplyParticleSize` comes from a separate module (`SharedModules.ParticleMultiplier`) that is not in
  the extract; whether it scales envelopes too is unknown. The snippet scales both.
- `Race` values are game-specific; documented here only as "two monster races -> black smoke".
