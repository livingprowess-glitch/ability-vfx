# FlawlessCharm

159 script lines, 31 instances: one flat halo MeshPart carrying 6 looping flame emitters, a PointLight and a
Highlight; a 17-emitter `Burst` attachment; 2 sounds. Worth studying for three techniques: **a physics-constraint
follower that lags behind the head**, **a status-value watchdog that owns the aura's whole lifetime**, and
**emitter rate scaled by a stack ratio from a stored base rate**.

## 1. What the player sees
A ring of fire appears 1.5 studs above the character's head with an orange-and-black fire burst, floats there
with a slight drift as the character moves and turns, and every few seconds spins once with a whoosh and burns
denser as stacks build. When the buff ends the halo stops in place, bursts again and fades out over 1 s.
**Category:** aura/transform (persistent buff indicator).

Params (second argument): `{ character, ability?, abilityVariant? }`. Requires a `Status.PerfectionStacks`
IntValue-like object with `Value` and `MaxValue` on the character; without it the module does nothing.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Halo cloned into the character, pivoted to `Head * (0, 1, 0)`, unanchored | 6 flame emitters stream immediately (total ~32 particles/s) |
| 0 | AlignPosition + AlignOrientation from halo attachment `(0, -1.5, 0)` to a new attachment at the head centre | halo settles 1.5 studs above head centre (drifts up 0.5 stud from the pivot spot) |
| 0 | Optional variant recolour of the halo (only if ability and variant are non-empty strings) | |
| 0 | `burst()`: Burst attachment cloned into the halo, `EmitParticles`, sound `Fire` 138257634793906 (vol 1) | 17 emitters, all delay 0; Burst destroyed at 3.1 s |
| every frame | RenderStepped watchdog | see section 6 |
| >= 5, then every 6 | Spin, only if current stacks exceed the stack count captured at Fire | head attachment `Orientation.Y += 360` over 1 s (Quad Out default); sound `Spin` 101106354295336; emitter Rate = BaseRate x (1 + stacks/max) |
| T (status removed) | `clean()` | halo anchored, burst again (+ Fire sound), halo Transparency -> 1 over 1 s, emitters disabled, Highlight fill/outline -> 1 over 1 s, PointLight Brightness/Range -> 0 over 1 s |
| T + 3 | Halo destroyed | flame particles (life <= 0.73 s) long gone; burst smoke (life 2-2.5 s) ends at ~T + 2.5 |

Open-ended: lives as long as the status object. Fade-out 1 s, cleanup 3 s.

## 3. Camera, screen, lighting
- No shake, FOV or post effect: this is a persistent indicator, and anything screen-level would be fatiguing on a
  buff that can last minutes (inferred).
- **PointLight** #ff5500, Brightness 2, Range 8 (default) on the halo: a warm pool on the head and shoulders that
  ties the halo to the character visually. Faded with Range as well as Brightness on exit so the pool shrinks
  instead of dimming in place.
- **Highlight** on the halo part only (parented to the MeshPart, so it adorns just the halo): FillColor
  (1, 0.333, 0) at FillTransparency 0.7, black outline at 0.75, DepthMode Occluded. The 30%-opaque orange fill
  plus a faint black outline gives the thin neon ring a readable silhouette against a bright sky, where Neon alone
  would wash out (inferred).

## 4. Mesh VFX
| Layer | Mesh | Material / colour | Size | Placement | Why |
|---|---|---|---|---|---|
| FlameHalo | 137425180738001 | Neon #ff8a47, DoubleSided, CanCollide/CanQuery/CanTouch false, Massless | 2.53 x 0.117 x 2.35 | centre 1.5 studs above head centre, flat (Y up) | A thin flat ring, wider than the head (head is 2 studs wide in R6/1.2 in R15) so it reads as a halo from the side and above. DoubleSided so the underside renders when the camera is below. |

No size or CFrame tweens on the mesh; it only fades (Transparency 0 -> 1, 1 s, Quad Out default) on exit.

## 5. Particle stack

### Halo (always on, emitters parented to the MeshPart, Shape Disc so they spawn across the ring's footprint)

| Emitter | Texture | Rate | Life | Size | Light | Notes |
|---|---|---|---|---|---|---|
| EF 1 | 9470659899 (8x8) | 2.6 | 0.37-0.73 | 0 -> 2.6 | LE 1, Br 25 | soft flame bloom |
| EF 2 | 16859930558 (4x4, 41 fps) | 15 | 0.22-0.36 | 0 -> 1.0 -> 0 | LE -1.2, Br 30 | densest layer: small fast flame licks |
| EF 3 | 6673021984 | 1.3 | 0.5-0.72 | 0 -> 3.3 | LE 1, RotSpeed 498 | spinning glow, colour drifts #ff5c2a -> #ff1100 |
| EF 4 | 14005903992 (4x4) | 4 | 0.36 | 0 -> 5 | LE -1, Br 35 | biggest flame, grows over life |
| EF 5 | 14727016281 (8x8) | 4.8 | 0.54-0.72 | 1.15 -> 1.87 -> 1.28 | LE -1, Br 35, VelocityInheritance 1 | inherits halo motion: smears when the character runs |
| EF 6 | 12159555294 | 4.8 | 0.4-0.56 | 0.21 -> 0 | LE -1, Br 35, RotSpeed +-691 | embers, Squash 0.5 |

All: Speed 0.08 (effectively still), colour #ff5c2a -> #ff1100. Negative LightEmission with Brightness 30-35 is the
house fire recipe: saturated, solid-looking orange that does not bloom to white on light backgrounds (inferred).
Lifetimes under 0.75 s keep the fire tight to the ring; nothing drifts away.

### Burst (17 emitters, fired at start and at exit)

| Role | Emitter(s) | Texture | Count | Life | Size | Notes |
|---|---|---|---|---|---|---|
| Fire core | Fire1, Fire2 | 11395089850 (4x4) | 25 + 5 | 0.18-0.45 | 1.3-1.6 shrinking | Br 5.5-20, Disc spawn (ShapePartial 27), speed 0-19, Fire2 rises (accel +6.25) |
| Accent | ParticleEmitter | 11395090403 (4x4) | 1 | 0.2-0.35 | 1.3 -> 0 | pink #ff62b6, Br 9: one off-hue sprite so the burst is not monochrome |
| Smoke | Smoke1 | 11163763158 (4x4) | 25 | 2-2.5 | 2.6 -> 3.1 | #2c2c2c -> black, peak opacity 20%, rises +1.9; longest layer |
| Grey ring | Emit100 | 10180479311 | 25 | 0.4-1.5 | 0 -> 1.25 | speed 19.4, drag 9, 360 spread: a quick puff ring around the halo |
| Sparks | Bits / Bits_small / Bits_Black | 1084982817 / 1084962479 / 8271975883 | 25 / 1 / 12 | 0.2-3 | 0.02-0.09 | VelocityParallel streaks, speed 5-19; Bits blinks off at 50-65% of life (transparency key 0.502:1 -> 0.649:0) for a flicker; black bits fall (accel -6.25) |
| Wind | Wind1, Wind3 | 10859315454, 14329791140 (4x4) | 3 + 3 | 0.55-1.6 | 0 -> 2.8-4.5 | 11-16% opacity, VelocityPerpendicular |
| Shock rings | Shockwave, Shockwave2-4 | 14837899287, 12043778355 | 4-5 each | 0.1-0.45 | 0 -> 2.6-3.5 (+-1) | two orange, two black (`@DontColor`); TimeScale 0.8 |
| Dark punch | Shocky | 16468875274 | 5 | 0.15-0.25 | 0 -> 4.5 | black, LightEmission -5: darkens what is behind it |
| Crescents | cres1 | 15380148205 | 7 | 0.1-1.2 | 0 -> 3.7 | 12% opacity, RotSpeed 20-70 |
| Impact | Impact | 16151326058 | 3 | 0.05-0.125 | 0 -> 2.1 -> 0 | Br 8.8, 3-8 frames: the over-exposed first frame |

Black layers (`@DontColor`) survive the variant recolour, so any palette keeps the same dark contrast ring.

## 6. Beams, sound, scripting
No beams or trails. Sounds: `Fire` 138257634793906 on burst (start and end), `Spin` 101106354295336 on each spin,
both parented to the halo (follow it).

**Constraint follower.** The halo is not welded. An Attachment on the head (at its centre) is the target;
AlignPosition (RigidityEnabled false, Responsiveness 100) pulls the halo's own attachment at `(0, -1.5, 0)` onto
it, and AlignOrientation (Responsiveness 25, MaxTorque infinite) copies rotation. Position catches up within a
few frames; rotation trails noticeably. Turning the character makes the halo swing round late, which reads as a
floating object, not a hat. The spin is done by tweening the *target* attachment's Orientation by 360 degrees: the
halo chases it with the same lag, so the spin eases in and out for free.

**Watchdog loop.** One RenderStepped connection decides everything: character gone or dead -> disconnect; halo
gone -> disconnect; status object gone -> `clean()`; otherwise, the spin check. All exits converge on the same
connection, so nothing leaks.

**Rate by stacks.** Every emitter's authored Rate is saved as an attribute `BaseRate` once; on each spin the rate
is rewritten as `BaseRate * (1 + stacks / maxStacks)`, so the halo burns at 1x with no stacks and 2x at max.
Storing the base avoids compounding when rescaling repeatedly.

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

-- Float a prop above a body part with lag, scale its emitters by a 0-1 intensity, and tear it down with a fade
-- when the owning state object disappears.
local function attachFloatingAura(character: Model, anchorPart: BasePart, aura: BasePart,
	heightOffset: number, stateName: string, stateFolder: Instance)
	aura.Anchored = false
	aura.Parent = character
	aura:PivotTo(anchorPart.CFrame * CFrame.new(0, heightOffset, 0))

	local target = Instance.new("Attachment")
	target.Parent = anchorPart
	local own = Instance.new("Attachment")
	own.Position = Vector3.new(0, -heightOffset, 0)
	own.Parent = aura

	local alignPos = Instance.new("AlignPosition")
	alignPos.Attachment0, alignPos.Attachment1 = own, target
	alignPos.Responsiveness = 100 -- fast position catch-up
	alignPos.Parent = aura
	local alignRot = Instance.new("AlignOrientation")
	alignRot.Attachment0, alignRot.Attachment1 = own, target
	alignRot.Responsiveness = 25 -- lazy rotation: the "floating" lag
	alignRot.MaxTorque = math.huge
	alignRot.Parent = aura

	for _, item in aura:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item:SetAttribute("BaseRate", item.Rate)
		end
	end

	local function setIntensity(alpha: number) -- 0..1, e.g. stacks / maxStacks
		for _, item in aura:GetDescendants() do
			local base = item:GetAttribute("BaseRate")
			if item:IsA("ParticleEmitter") and typeof(base) == "number" then
				item.Rate = base * (1 + alpha)
			end
		end
	end

	local function spin(seconds: number)
		TweenService:Create(target, TweenInfo.new(seconds),
			{ Orientation = target.Orientation + Vector3.new(0, 360, 0) }):Play()
	end

	local connection: RBXScriptConnection
	local function fadeOut(seconds: number)
		connection:Disconnect()
		target:Destroy()
		aura.Anchored = true
		local info = TweenInfo.new(seconds)
		TweenService:Create(aura, info, { Transparency = 1 }):Play()
		for _, item in aura:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item.Enabled = false
			elseif item:IsA("Light") then
				TweenService:Create(item, info, { Brightness = 0, Range = 0 }):Play()
			elseif item:IsA("Highlight") then
				TweenService:Create(item, info, { FillTransparency = 1, OutlineTransparency = 1 }):Play()
			end
		end
		task.delay(seconds + 2, aura.Destroy, aura)
	end

	local humanoid = character:FindFirstChildOfClass("Humanoid")
	connection = RunService.RenderStepped:Connect(function()
		if not character.Parent or not aura.Parent or not humanoid or humanoid.Health <= 0 then
			fadeOut(0.5) -- the source just disconnects here; fading is the better exit
		elseif not stateFolder:FindFirstChild(stateName) then
			fadeOut(1)
		end
	end)

	return setIntensity, spin
end
```

## 7. Why it works, flaws, rules
Works: the aura is cheap (6 emitters, ~32 particles/s, one light) yet alive, because constraint lag gives it
secondary motion that a weld cannot. The exit reuses the entry burst, so on and off read as the same event.

Flaws:
- The stack count is captured once at Fire and never updated, and the spin cooldown becomes 6 s after the first
  spin. So once stacks exceed the starting count, the halo spins every 6 s forever, not on each new stack. A
  "spin on gain" should compare against the last seen count and update it.
- On death or character removal the loop just disconnects: the halo is left burning (until the character model is
  removed) with no fade.
- The head attachment is created in the character every Fire; two Fires would stack two halos (no "already active"
  guard).
- RenderStepped for a check that needs ~10 Hz; Heartbeat or a `ChildRemoved` listener on the status folder would do.

Rules:
1. Floating props (halos, orbiting orbs, crowns): AlignPosition Responsiveness ~100, AlignOrientation ~25,
   RigidityEnabled false, Massless + no collision/query/touch on the prop.
2. Animate the constraint target, not the prop: the prop inherits the easing lag.
3. Persistent auras: total particle rate 20-40/s, lifetimes under 0.8 s, Speed ~0 so the shape stays tight.
4. Store authored rates as `BaseRate` before scaling; scale 1x-2x by a 0-1 intensity.
5. Exit = entry burst + 1 s fade of part transparency, highlight and light (Brightness and Range together),
   disable emitters, destroy 2-3 s later.
6. Fire layers: Brightness 25-35 with LightEmission -1 for solid orange; keep 1-2 black `@DontColor` layers so
   recolours keep contrast.

Anti-patterns seen: stale captured state used as a trigger; abandoning the effect without a fade on death.

## Gaps
- `Shared.ApplyVariantColoring` is not defined anywhere in the extracted scripts; its recolour rules are unknown.
- Mesh 137425180738001 shape is inferred (flat ring) from its 2.5 x 0.12 x 2.35 bounds only.
