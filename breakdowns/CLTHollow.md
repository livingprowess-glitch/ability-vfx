# CLTHollow

126 script lines, 63 instances: two Highlights, two sounds, an `UnshellFX` part (43 emitters on 3 attachments)
and a `SpinFX` part (9 emitters). Two moves of one boss-style enemy, selected by `String`. Worth studying for
**animation-synced beats divided by a speed multiplier**, **a Highlight flash as a colour-coded telegraph**,
**a looped sound clipped to the spin by its destroy timer**, and **a timed stream on a welded massless part**.

## 1. What the player sees
`StaticBarrage`: the enemy flashes white, slams the ground (grey shock rings, dust, flying rocks) and then spins
in place inside a blurred wheel of grey slashes for about a third of a second. `MovingBarrage`: the enemy flashes
red, spins for about two seconds while moving, then ends with the same ground slam. **Category:** slam/AoE +
spin (enemy attack with telegraph).

Params (second argument): `{ Character, String = "StaticBarrage" | "MovingBarrage", Speed }`. `Speed` is the
animation speed multiplier and divides every wait.

## 2. Timeline (Speed = 1; every time divides by Speed)

### StaticBarrage
| t (s) | Fires | Values |
|---|---|---|
| 0 | `Highlight` cloned into the character | white fill, FillTransparency 0.25, white outline 0.25, DepthMode Occluded; fill and outline -> 1 over 0.35 s (Sine InOut); destroyed at 0.35 |
| 0.233 | `UnshellFX` at `root * (0, -1, 0)`, `EmitParticles` | 43 emitters; 3 ground wind emitters at `@EmitDelay` 0.119 (t = 0.352); destroyed at 3.233 |
| 0.233 | Sound `GroundSlam` 9118613444, pitch 0.9, vol 1, on the root | |
| 0.867 | Sound `Spin` 4510530385, Looped, pitch 2.5, vol 5; destroyed at 0.35 s | the loop is cut exactly when the spin ends |
| 0.867 | `SpinFX` part at the root, welded (C0 (0, -0.15, 0.1)), its 9 emitters Enabled | stream for 0.35 s |
| 1.217 | SpinFX emitters disabled | particles finish within 0.29 s |
| 4.867 | SpinFX destroyed | |

Note the second wait and the spin length divide by `2 x Speed` (1.267 and 0.7 authored), so this section runs at
double the animation rate.

### MovingBarrage
| t (s) | Fires | Values |
|---|---|---|
| 0 | `HighlightRed` | red fill (default), red outline, both 0.25 -> 1 over 0.5 s |
| 0.517 | Spin sound (looped, cut at 2.1 s) + SpinFX welded and streaming | |
| 2.617 | SpinFX emitters disabled | |
| 3.083 | `UnshellFX` at `root * (0, -1, 0)`, emitted | no GroundSlam sound in this variant |
| 6.083 | UnshellFX destroyed | |

Authored times 0.233, 0.517, 0.7, 1.267, 2.1, 2.567 are 14, 31, 42, 76, 126 and 154 frames at 60 fps: animation
marker times hard-coded in seconds (inferred).

## 3. Camera, screen, lighting
No shake, flash or light. The **Highlight is the telegraph**: a 25%-transparent full-body fill on the enemy for
0.35-0.5 s before the hit lands. White = static slam (stand-and-hit), red = the moving spin (a longer, roaming
threat; the red flash lasts longer, 0.5 s vs 0.35 s, matching a longer wind-up of 0.517 s vs 0.233 s). DepthMode
Occluded so the flash does not show through walls (inferred: avoids giving away position). The fade is the
dispatcher's single-object tween, so it eases Sine InOut on Heartbeat.

## 4. Mesh VFX
None. `UnshellFX` (4.2 x 0.4 x 3.6) and `SpinFX` (4 x 1 x 2) are invisible carrier parts; SpinFX is
CanCollide false and Massless so welding it to the root does not change the enemy's physics.

## 5. Particle stack

### UnshellFX: ground slam (43 emitters; 2 burst attachments at the part, 1 `Ground` attachment 0.22 up)
All attachments are unrotated, so VelocityPerpendicular sprites lie flat on the ground.

| Role | Emitters | Texture | Count | Life | Size | Notes |
|---|---|---|---|---|---|---|
| Flat shock rings | shockwave x4, ParticleEmitter (Ground) | 106217475479092, 123667589944968, 81647741642420 | 1 each | 0.24-0.95 | 0 -> 14.7-21.6 | grey #949494, one with LightEmission -3 (darkening ring), one TimeScale 0.8 |
| Wind rings | wind x7 | 131121980015337, 72044701323550, 123202167367389, 86412025622401, 128779539270950 | 1-4 | 0.19-1.9 | 0 -> 12.8-19.8 | Br 0.1-0.8, 25 degree spread; 3 delayed 0.119 s for a second ring wave |
| Ground swirls/slashes | swirls x2, skw, slashwind x2, spiked, shocks, travelingwind x3 | 74174863626781, 16892233716, 130169879143278, 100450803255897, 126415992922420, 109440284900004 (4x4), 10859315454 | 1 each | 0.12-1.13 | 0 -> 4.7-21.2 | RotSpeed +-315-420, TimeScale 0.4-0.55 on two |
| Smoke puffs | 5 x ParticleEmitter | 84248727325765 (4x4), 87816341631404, 80407985487256 (4x4), 90853144038509, 127341721930623, 90481773210395 | 1 each | 0.4-0.86 | up to 9 | speed 5-76, drag 3.7-6.7, TimeScale 0.5-0.7, greys #535353-#e6e6e6 |
| Fading smoke | Fading Smoke | 18326864825 (4x4) | 1 | 0.64-1.57 | 0 -> 9.2 | rises (accel +8.4) |
| Dust bursts | s2, s3 x2, ParticleEmitter | 87425167950609 (2x2), 133861825046365, 113533540951164 (2x2), 72939281433366 | 7-16 | 0.18-1.85 | 1.4-2.3 -> 4.4-5.7 | speed 22-70, spread up to 999 |
| Rocks | rock, rocksnspecs, rockspeckies, roickies | 74525657508213 (2x2), 84134303851807 (4x4), 117426125902934 (2x2) | 5, 16, 13, 30 | 0.27-2.2 | 0.37-5 | speed 9-97, gravity -4.9 to -35.5 |

Debris split as elsewhere in the house style: 30 small fast chips with gravity -35.5 and life under 0.82 s, and
5 bigger rocks with gravity -30 that live up to 2.2 s (the ones the eye follows). Monochrome greys keep the slam
readable on any floor colour without ground sampling.

### SpinFX: spin wheel (9 emitters, streamed for the spin duration)
The attachment is rolled 90 degrees on Z, so each emitter's Top direction points sideways and VelocityPerpendicular
sprites stand vertically, edge-on to the enemy's side: a vertical wheel aligned with the facing direction
(inferred from the rotation).

| Emitter | Texture | Rate | Life | Size | Notes |
|---|---|---|---|---|---|
| Slash14 | 17069522501 (4x4) | 22.6 | 0.24 | 0 -> 13.2 | LE -1, Br 5 |
| shockwave | 134323380005873 | 19.5 | 0.29 | 0 -> 21.4 | 43% opacity |
| wind | 123377072448937 | 22 | 0.16 | 0 -> 15.8 | RotSpeed 276-488 |
| ParticleEmitter | 136186507178613 | 19.5 | 0.22-0.41 | 0 -> 18 | RotSpeed -515 to -1030 |
| Top x2 | 16216750064, 17202494311 (4x4) | 34, 23.6 | 0.018-0.26 | 0 -> 21.8-41 | colour white -> black over life; one LockedToPart |
| Black Linger3 | 110685543677898 | 34 | 0.07-0.25 | 0 -> 14.5 | LockedToPart |
| mesh Winds3 | 120291803806049 | 28.7 | 0.07-0.29 | 0 -> 19.5 | LockedToPart, white -> grey |
| Flat3d | 14973797453 (2x2) | 34 | 0.085-0.15 | 0 -> 14.1 | speed 16, drag 16.5, RotSpeed -3600 to -4700 |

Total ~240 particles/s with lifetimes 0.02-0.4 s: the wheel is a continuous blur of 13-41 stud discs. Rotation
speeds of 300-4700 deg/s, all mostly one sign, make the blur spin one way. LockedToPart layers ride the weld; the
rest stay in world space and smear behind the moving enemy in MovingBarrage.

## 6. Sound and scripting
Sounds: `GroundSlam` 9118613444 (pitch 0.9, slightly heavier than authored), `Spin` 4510530385 (Looped, pitch 2.5,
vol 5: a fast whirr). Both through `Shared.PlaySound` on the root, which follows the enemy.

**Looped sound clipped by its destroy timer.** The spin loop is started and handed to the debris helper with the
spin duration, so it stops on the same frame the emitters are disabled, at any animation speed.

**Speed-scaled beats.** Every wait is `authoredSeconds / Speed`; the emitter stream length too. Particle lifetimes
are not scaled.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Telegraph flash on a character.
local function flashHighlight(character: Model, template: Highlight, seconds: number)
	local h = template:Clone()
	h.Parent = character
	TweenService:Create(h, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
		{ FillTransparency = 1, OutlineTransparency = 1 }):Play()
	task.delay(seconds, h.Destroy, h)
end

-- Stream a carrier's emitters for `seconds`, welded to `root`, with a looped sound cut at the same moment.
local function timedStream(root: BasePart, carrier: BasePart, loopSound: Sound, seconds: number, lifetime: number)
	carrier.Massless = true
	carrier.CanCollide = false
	carrier.Transparency = 1
	carrier.CFrame = root.CFrame
	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = carrier, root
	weld.Parent = carrier
	carrier.Parent = workspace
	for _, d in carrier:GetDescendants() do
		if d:IsA("ParticleEmitter") then d.Enabled = true end
	end
	local sound = loopSound:Clone()
	sound.Looped = true
	sound.Parent = root
	sound:Play()
	task.delay(seconds, function()
		sound:Destroy()
		for _, d in carrier:GetDescendants() do
			if d:IsA("ParticleEmitter") then d.Enabled = false end
		end
	end)
	task.delay(seconds + lifetime, carrier.Destroy, carrier)
end

-- Animation-synced sequence: authored marker times, all divided by the playback speed.
local function staticSlam(character: Model, speed: number, assets: { [string]: Instance })
	local root = character.PrimaryPart :: BasePart
	flashHighlight(character, assets.WhiteFlash :: Highlight, 0.35)
	task.wait(0.233 / speed)
	-- ground slam burst at root * (0, -1, 0) ...
	task.wait(0.633 / speed)
	timedStream(root, (assets.SpinCarrier :: BasePart):Clone(), assets.SpinLoop :: Sound, 0.35 / speed, 0.5)
end
```

## 7. Why it works, flaws, rules
Works: the enemy tells the player what is coming (colour-coded flash) for 0.23-0.52 s before the attack, and the
two moves reuse the same two rigs in opposite order (slam then spin; spin then slam), so one set of assets
produces two readable attacks. Every beat scales with the animation speed, so faster enemy variants stay in sync.

Flaws:
- `Character.PrimaryPart` is read before the nil check on `Character`.
- The Highlight fade duration is not divided by `Speed` while the wind-up is: at Speed 2 the white flash (0.35 s)
  outlasts the 0.117 s wind-up and is still visible during the slam.
- The slam is placed 1 stud under the root, not raycast to the floor; on tall rigs or slopes the rings float or
  clip (inferred).
- No distance culling (two big rigs, ~95 emitters).

Rules:
1. Enemy telegraph: Highlight with fill/outline 0.25 transparency, DepthMode Occluded, fade to 1 over 0.35-0.5 s;
   use colour to distinguish attacks; scale the fade with the wind-up.
2. Divide every animation-synced wait and stream length by the speed multiplier; never particle lifetimes.
3. Loops tied to a stream: start a Looped sound and destroy it with the stream's timer.
4. Spin wheel: 8-10 streamed emitters at 20-35/s, life 0.05-0.4 s, sizes 13-40 studs, RotSpeed 300-4700 one sign,
   on an attachment rolled so the sprites stand in the spin plane; mix LockedToPart and world-space layers.
5. Carriers welded to characters: Massless, CanCollide false, Transparency 1.
6. Ground slam in greys: 4-5 flat rings 15-22 studs, a 0.12 s delayed second ring wave, 30 small chips (high
   gravity, < 0.8 s) + 5 big rocks (up to 2.2 s).

Anti-patterns seen: telegraph not scaled with speed; nil check after first use.

## Gaps
- Mesh/texture shapes are not in the extract; roles are inferred from names and curves.
- The animations themselves are not in the extract, so the marker-time interpretation is inferred.
