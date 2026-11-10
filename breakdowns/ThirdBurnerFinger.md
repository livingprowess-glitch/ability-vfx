# ThirdBurnerFinger

Family: Second / Third / Fourth BurnerFinger are three tiers of one fire kit. This is the middle tier: the first one
that uses mesh VFX and the first with two beats. See "Family" at the bottom.

## 1. What the player sees

Two wide fire slashes around the caster 0.55 s apart: the first sweeps nearly flat from front-left to the right, the
second is tilted 38 degrees and rises from low right to 8 studs high on the left. Each one is a locked flipbook
crescent with a ring of expanding grey wind meshes, five clumps of fireballs left along the arc, and a spark burst
at the tip 10 studs out. Category: **slash (two-hit melee AoE, about 10-12 stud radius)**.

## 2. Timeline

Args: `p.Character`, `p.AbilityVariant`, `p.Speed` (`S`; divides the two waits only).

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone model `slash1`, `PivotTo(root CFrame)` | Lifetime 5 s. Children: `SlashMain`, 5 x `AreaFireSlash`, `Root` |
| 0 | Per child: variant recolour, then `EmitParticles` | `SlashMain`: 45 emitters. Each `AreaFireSlash`: 9 emitters, 43 particles |
| 0 | PointLight on `SlashMain` tweened out | Brightness 4 -> 0, Range 10 -> 0 over 0.5 s, started on the same frame it appears |
| 0 | Sound `flameslash1` on the root part | |
| 0 | `MeshSet1`: 4 mesh models cloned, pivoted to root, Start -> End tween | durations 0.35 / 0.35 / 0.45 / 0.5 s. Lifetime 3 s |
| 0 | Screen flash, ContrastFlash, shake at slash root | flash 0.015 / 0.005 / 0.015 at 35 % opacity in the variant colour; shake Duration 0.25, Intensity 50, Range 60 |
| 0.05 | `SlashHit` spark group (17 emitters, authored `EmitDelay`) | tip of the arc, 10.3 studs from the slash origin |
| 0.11 | `Middle` afterimage group (5 emitters, authored `EmitDelay`) | second copy of the crescent, 0.11 s late |
| 0.15 / S | Attachment `spinfx` cloned onto the right arm | 4 emitters `Enabled` for 0.2 s (rate ~5/s, so about 1 particle each). Lifetime 3 s |
| 0.55 / S | Clone `slash2`, same sequence as slash 1 | Lifetime 4 s. Sound `flameslash1` again |
| 0.55 / S | `MeshSet2`: 4 mesh models | durations 0.7 / 0.7 / 0.85 / 1.2 s. Only the model named `6` is recoloured |
| 0.55 / S | Screen flash, ContrastFlash, shake (same numbers) | flash colour reuses slash 1's root colour |
| 0.60, 0.66 | slash 2 `SlashHit` and `Middle` delays | |
| ~1.75 | Last mesh (`MeshSet2.Wind`, 1.2 s) finishes | |
| ~2.7 | Last ember dies | `UpSpecks` life 1-2 s, `SpecsBall3` up to 2.05 s |
| 4.55 / 5.0 | Destroy `slash2` / `slash1` | |

Total: 0.55 s between hits, about 1.75 s of readable effect, 2.7 s to last particle, 5 s to cleanup.

Why 0.15 then 0.40: the 0.15 s flourish on the hand sits in the recovery of swing one and tells the eye which arm
carries swing two; the 0.4 s gap after it is long enough for slash 1's 0.25-0.3 s crescents to be fully gone, so the
two arcs never overlap and each gets its own impact frame (inferred from the lifetimes).

## 3. Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Screen flash (x2) | 35 % opacity peak, 0.015 in / 0.005 hold / 0.015 out, tinted with the slash root's colour after recolour | One 2-frame tint per hit. The colour is sampled once and reused for hit two, so both flashes match even though slash 2's own root is authored grey |
| ContrastFlash (x2) | Brightness +0.1, Contrast +2, Saturation -1, tint RGB 163; 0.1 s in, reversed from 0.05 s, removed at 0.25 s | Desaturated impact frame on each cut |
| Shake (x2) | Intensity 50 (magnitude 2.5, roughness 9, fade-in 0.02), Duration 0.25, Range 60 | Shorter than the lane shot's 0.4 s because there are two of them 0.55 s apart: two short jolts read as two cuts, one long shake would smear them together |
| PointLight (x2) | #ff4b27, Brightness 4, Range 10, faded to 0/0 over 0.5 s from the frame it spawns | A light that only ever decays is a flash. Range 10 covers the 10-stud arc; fading range as well as brightness makes the lit pool shrink instead of just dim |

No FOV, blur or highlight.

## 4. Mesh VFX

Eight Start/End mesh tweens (4 per slash), all Neon, double-sided, untextured, grey: they are wind, not fire. Offsets
are relative to the effect root (= the caster's root part); forward is -Z. Values rounded to about 0.5 stud.

### MeshSet1 (slash 1, t = 0)

| Model | Mesh id | Colour | Size start -> end | Offset start -> end | Rotation start -> end (deg) | Dur / ease | Transp. |
|---|---|---|---|---|---|---|---|
| Wind | 7430299023 | #a2a2a2 | 5.3 x 1.2 x 5.3 -> 23.4 x 2.6 x 23.4 | (-1, -1, -2) -> (-2, 0, -2) | (8, -149, -13) -> (-8, 31, 13) | 0.5 Cubic Out | 0.6 -> 1 |
| 7 | 93715862823147 | default grey | 1.7 x 1.5 x 1.7 -> 24.5 x 1.7 x 24.5 | (-1, 0, -1), fixed | (-6, 31, -166) -> (16, -83, 180) | 0.35 Quint Out | 0.35 -> 1 |
| 6 | 5922911838 | #888888 | 6.3 x 2.5 x 6.3 -> 24.4 x 4.8 x 24.4 | (-1.4, 1, -1.2), fixed | (3, -164, 167) -> (-13, 107, 177) | 0.45 Cubic Out | 0.4 -> 1 |
| 5 | 7211026250 | #9e9c9c | 3.8 x 1.7 x 3.7 -> 25.3 x 4.6 x 24.8 | (-1, 0, -1), fixed | (7, -27, 11) -> (-4, 167, -13) | 0.35 Cubic Out | 0.35 -> 1 |

### MeshSet2 (slash 2, t = 0.55)

| Model | Mesh id | Colour | Size start -> end | Offset start -> end | Rotation start -> end (deg) | Dur / ease | Transp. |
|---|---|---|---|---|---|---|---|
| 5 | 7211026250 | #9e9c9c | 3.3 x 1.5 x 3.2 -> 22.4 x 4.1 x 21.9 | (-1, 2, 0) -> (-2, 2, 0) | (20, 23, 139) -> (-10, -169, -136) | 0.7 Cubic Out | 0.65 -> 1 |
| 6 | 5922911838 | #88611e, recoloured to the variant | 5.2 x 2.1 x 5.2 -> 20.2 x 4.0 x 20.2 | (-2, 2, 0), fixed | (11, 170, 44) -> (-45, -91, -3) | 0.85 Cubic Out | 0.65 -> 1 |
| 7 | 93715862823147 | default grey | 0.8 x 0.7 x 0.8 -> 11.8 x 0.8 x 11.8 | (-3, 0, 0), fixed | (-21, -22, -38) -> (42, 83, -7) | 0.7 Quint Out | 0.55 -> 1 |
| Wind | 7430299023 | #a2a2a2 | 4.7 x 1.1 x 4.7 -> 20.7 x 2.3 x 20.7 | (-1, 3, -1) -> (-1, 2, -1) | (-41, -59, 158) -> (41, 121, -158) | 1.2 Cubic Out | 0.55 -> 1 |

Why these choices:

- **Size.** Every mesh grows 4-14x in X and Z while Y barely changes (ring `7`: 1.5 -> 1.7 high, 1.7 -> 24.5 wide).
  The end diameter of 20-25 studs is a radius of 10-12.5, which is exactly where the tip sparks (10.3 studs) and the
  fireball clumps (10-11 studs) sit. The meshes draw the hit area; they are the readable hitbox.
- **Rotation.** Start and End differ by roughly 90-200 degrees of yaw, so the tween spins the ring while it grows:
  motion along the direction of the swing with no per-frame code. The pitch/roll signs also flip between Start and
  End (for example +8 / -13 to -8 / +13), so the disc wobbles through horizontal instead of staying on one plane,
  which stops four concentric rings from reading as one flat decal.
- **Tilt per slash.** Set 1 is within about 15 degrees of flat (horizontal swing). Set 2 is authored 2-3 studs higher
  with 20-45 degrees of tilt, matching the 38-degree plane of the second crescent.
- **Position.** Centres sit 1-2 studs forward and 1 stud left of the root, not on it: the pivot of a swing is the
  shoulder, and the offset keeps the caster's body out of the ring's centre hole.
- **Ease-out everywhere** (Cubic or Quint Out): about 80 % of the growth happens in the first third of the duration,
  so over a 0.35 s mesh the ring is near full size by frame 6 and spends the rest fading. Fast out, slow settle is the
  shape of a shockwave. Quint is used on the thinnest ring (`7`) because it has the largest scale ratio (14x) and
  needs the hardest snap.
- **Duration and opacity per beat.** Slash 1: 0.35-0.5 s starting at 35-60 % transparent. Slash 2: 0.7-1.2 s
  starting at 55-65 % transparent. The finisher lingers twice as long but is fainter, so the second hit feels bigger
  without hiding the character during recovery.
- **Colour.** Seven of the eight are neutral grey Neon and are not recoloured; only `MeshSet2.6` takes the variant
  colour. Grey wind keeps value contrast against the saturated particle crescents; one coloured ring on the
  finisher ties the wind to the fire.

## 5. Particle stack

Both slash models carry the same emitters; only the transforms differ. `SlashMain` in slash 1 is 1 stud up, pitched
7.4 degrees; in slash 2 it is 3 studs up, pitched -37.6 degrees. Default colour #ff4b27 (orange-red), dark layers
#0f0f0f / #080808.

### 5a. Crescent body (attachments `1`, `Slash`, `Middle`): flipbook slashes

| Emitter | Texture (4x4 one-shot) | Count | Life (s) | Size | RotSpeed (deg/s) | Brightness / LE | ZOffset | Delay |
|---|---|---|---|---|---|---|---|---|
| 1.Slash1 | 111372328934818 | 5 | 0.25 | 0 -> 9.8 | 300 | 30 / 0 | 0.1 | 0 |
| 1.real | 13447156433 | 3 | 0.25-0.45 | 0 -> 10.9 | +-100 | 10 / 0.55, colour #080808 | 0.04 | 0 |
| 1.big wh | 16121920335 | 2 | 0.3 | 0 -> 10.2 | 700 | 25 / -1 | 0.1 | 0 |
| 1.black | 16121920335 | 3 | 0.3 | 0 -> 9.3 | 700 | 10 / 0.45, colour #080808 | 0.03 | 0 |
| 1.1x, 1.1, 1.4 | 13805841956, 12697203738, 13958962776 | 1 each | 0.05-0.3 | 6.3-8.9 -> 11-12.5 | 360, 230, -800 | 0-21 | about 0 | 0 |
| Slash.Slash1 / 2 / 3 | 15633534373, 11236466031, 15124481454 | 6 each | 0.18-0.43 | 9-10.9 -> 9.6-11.6 | 0, -674, 650 | 2.5-20 / 0-0.4 | 1.8-2 | 0 |
| Slash.Slash8 | 9893305384 | 3 | 0.23 | 0 -> 12.6 | 441 | 44 / 0.55, dark | 0 | 0 |
| Middle.Slash1 / 2 / 3 / 5 | 13805841956, 9181472195, 13780268621, 12697203738 | 1 each | 0.31-0.4 | 8.8-9.9 constant | 0 to -353 | 5-55 | -0.3 to 0.2 | 0.11 |
| Middle.Crecent | 13447156433 | 3 | 0.68-1.13 | 0 -> 12.3 | +-88 | 15 / 0.35, orange -> black by 48 % | 0 | 0.11 |

How it works and why:

- `Orientation = VelocityPerpendicular`, Speed 0-0.1, `LockedToPart`: the sprite is a flat disc fixed on the slash
  plane. The swing is not movement through space; it is the flipbook playing (a 16-frame wipe over 0.25 s is 64 fps)
  plus RotSpeed 300-700 deg/s (75-175 degrees of turn in 0.25 s). Tilt the attachment and the whole slash tilts.
- About a dozen different slash textures at nearly the same size (9-12.5 studs), each with a different fixed
  `Rotation` (-280 to 220) and spin direction. No single texture's shape is recognisable; the stack reads as one
  thick, irregular blade.
- Bright and dark copies of the same flipbook: Brightness 25-30 orange next to #080808 copies with LightEmission
  0.45-0.55, at ZOffsets 0.1 vs 0.03. The dark copy is the ink outline behind the glow. `big wh` uses LightEmission
  -1 with Brightness 25, giving a saturated, non-additive core that does not wash out to white.
- Transparency holds at 0 until 60-70 % of life, then drops to 1 within about 5 % (0.74 -> 0.8): a hard cut-off, not
  a fade. Slashes should vanish, smoke should fade.
- The `Middle` group repeats the crescent 0.11 s later (about 7 frames) at constant size: a deliberate afterimage that
  extends the read of a 0.25 s slash to about 0.5 s without slowing the slash itself.

### 5b. Shock rings (attachment `Attachment`), 11 emitters

Grey (#747474 to #bfbfbf) and black discs, Speed 0-3.6, `VelocityPerpendicular`, size 0 -> 6.6-12.2 ease-out, life
0.08-0.87 s, counts 1-2.7 (fractional `EmitCount`), textures 126755071876766, 70839003017395, 86909596823538,
140362134524123, 99188828191044, 17409991165, 17440856011, 14850595833, 14902601560, 9163249315. Same additive /
normal / LightEmission -1 triple as the rest of the family. They start at transparency 0.48-0.68, so they are the
faint air disturbance under the opaque crescents.

### 5c. Tip impact (`SlashHit`, 10.3 studs out, delay 0.05 s)

| Emitter | Texture | Count | Life | Speed / Drag | Size | Notes |
|---|---|---|---|---|---|---|
| SparkFlip (x3) and `x]` spark copies (x3) | 18227138407 (4x4) | 8 or 4 each | 0.2-0.6 | 6-110 / 4, spread 25 | 0.16-4.3 with +-4.7 to +-8 envelope | `VelocityParallel`, Squash 0.7. Orange and near-black copies; the huge size envelope gives a few long streaks among many short |
| Stars | 8622303602 | 8 | 0.2-0.3 | 0.6-67 / 1 | 0 -> 5.6 -> 0 three times | Size strobes: flicker without a flipbook |
| UpSpecks | 14542238252 | 30 | 1-2 | 2-48 / 3, spread 30 | 0.5-0.9 -> 0 | The long-tail embers; orange -> black at 73 % |
| smoke | 13980317982 (8x8) | 25 burst, then `EmitDuration` 0.2 s | 0.2-1.2 | 0-131 / 13 | 4.35 | Black at 40 % transparency |
| streak sheets (`x]`) | 16172858603, 11783806829 | 15 each | 0.6-2 | up to 123-190 / 7-10 | 3.3-7.8 | Fast-out, hard-stop puffs |
| dots (`x]`) | 11133563100 | 20 + 20 | 0.2-1.2 | up to 123 / 5, spread 55 | 0 -> 0.8 -> 0 | One orange, one black emitter: lit and unlit debris |
| glow | 12160798454 | 6 | 0.2 | 0 | 9.1 | Transparency 0.93: barely there, ZOffset 3 |

Why a tip group 0.05 s late: the crescent is the swing, the tip burst is the contact. Three frames of separation and
a 10-stud offset make it read as "blade arrives, then sparks", and it puts the densest particles at the far edge of
the hit area rather than on the caster.

### 5d. Arc fire (`AreaFireSlash`, 5 invisible parts per slash, about 6.5 x 3.4 x 1.1 each)

Positions relative to root. Slash 1: (-10, 0, -6), (-5, 1, -9), (0, 1.6, -10), (4, 2, -6), (5, 3, -1): a
semicircle of radius about 10 from the left, through the front, to the right, rising 3 studs. Slash 2: (4, -2, -2),
(3, -1, -7), (-1, 2, -10), (-5, 5, -9), (-8, 8, -5): right-low to left-high.

| Emitter | Texture | Count | Life | Speed / Drag | Size | Notes |
|---|---|---|---|---|---|---|
| Fireball1 / 3 / 4 | 12865605173, 74966623400152, 11844017484 (4x4) | 3 each | 0.32-0.79 | 8-30 / 1.3-1.9 | 1.2-1.5 -> 4.2-5.1 | `VelocityParallel`, Squash to 0.3-0.9, Brightness 9-20 |
| Fireball2 | 140554910231840 | 2 | 0.32-0.64 | 11-22 / 2.8 | 2 -> 8.1 | Black, larger than the lit ones: the smoke shadow behind each fireball |
| SpecsBall1 / 2 | 10495041768 | 8 each | 0.55-1.09 | 4-30 / 2-3.9 | 0 -> 0.8 -> 0 three times | Twinkling embers, Brightness 30-33 |
| SpecsBall3 | 12396156913 | 8 | 0.17-2.05 | 2-25 / 3.3 | 0 -> 0.27 -> 0 | Fine sparks |
| SpecsBall4 (x2) | 13821134435 | 4 each | 0.58-1.56 | 7-28 / 2.2-3, accel y +3 and -4.4 | 0 -> 0.39 -> 0 | One rising, one falling copy |

43 particles per part, 215 per slash. Why separate parts instead of one big emitter: five small volumes placed by
hand along the swing give an arc of discrete flame clumps that follows the blade path exactly, with no shape maths.
The fire outlives the 0.25 s crescent by about 0.5 s, so it is the trail.

### 5e. Hand flourish (`spinfx`, t = 0.15)

Four `LockedToPart` discs on the right arm (tex 118419559495460, 135535427438365, 99188828191044, 15642850379),
life 0.39 s, size 0 -> 4.4-8.3, RotSpeed up to -1271 deg/s, white/grey, transparency 0.7-0.85 at peak. Enabled for
0.2 s at rate 5/s: about one particle each. A faint spinning ring on the hand that marks the wind-up of the second
swing; it follows the arm because the attachment is parented to it.

## 6. Beams, sound, scripting

**Beams / trails:** none.

**Sound:** `flameslash1` id 6455691350, PlaybackSpeed 1.15, Volume 1, played at t = 0 and t = 0.55 parented to the
caster's root part (so it follows the caster). The same sample for both hits; no pitch variation between them.
`flameslash2` (id 16898133698, speed 1.5, volume 2) is in the module and never played.

**Scripting technique:**

- A slash is a **Model with a `Root` PrimaryPart** authored around a dummy at the origin; at runtime it is cloned and
  `PivotTo`'d to the caster's root CFrame. Everything inside keeps its authored offset, tilt and arc. Each beat is
  its own model, so the designer poses beat two independently of beat one.
- Mesh sets are folders of models, each cloned, pivoted and handed to the Start/End mesh tweener individually.
- Authored `EmitDelay` attributes (0.05, 0.11) do the sub-beat timing; the script only knows two waits.
- Only one thing follows the character (the `spinfx` attachment, by parenting to the arm). The slashes are world-space.
- The light is tweened to zero by the same call that spawns it.

Generic version of "pose-authored multi-beat slash":

```lua
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")

type Beat = { model: Model, meshes: Folder?, wait: number }

local function emitTree(root: Instance)
	for _, d in root:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			local n = d:GetAttribute("EmitCount") or 1
			task.delay(d:GetAttribute("EmitDelay") or 0, d.Emit, d, n)
		end
	end
end

local function tweenMesh(model: Model)
	local start = model:FindFirstChild("Start") :: BasePart
	local goal = model:FindFirstChild("End") :: BasePart
	local dur = model:GetAttribute("Duration") or 0.35
	start.Transparency = model:GetAttribute("StartTransparency") or 0
	TweenService:Create(
		start,
		TweenInfo.new(dur, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out),
		{ Size = goal.Size, CFrame = goal.CFrame, Transparency = 1 }
	):Play()
end

local function playSlashCombo(rootCF: CFrame, beats: { Beat }, speed: number)
	for _, beat in beats do
		task.wait(beat.wait / speed)

		local slash = beat.model:Clone()
		slash:PivotTo(rootCF)
		slash.Parent = workspace
		Debris:AddItem(slash, 5)
		emitTree(slash)

		local light = slash:FindFirstChildWhichIsA("PointLight", true)
		if light then
			TweenService:Create(light, TweenInfo.new(0.5), { Brightness = 0, Range = 0 }):Play()
		end

		if beat.meshes then
			for _, template in beat.meshes:GetChildren() do
				local m = template:Clone()
				m:PivotTo(rootCF)
				m.Parent = workspace
				Debris:AddItem(m, 3)
				tweenMesh(m)
			end
		end
	end
end
```

## 7. Why it works / what to steal

1. One model per beat, posed in Studio around the origin, pivoted to the caster at runtime. The tilt of a swing is a
   property of the model (7 degrees vs -38 degrees), not of the code.
2. A slash sprite does not travel: Speed 0, `VelocityPerpendicular`, `LockedToPart`, 4x4 one-shot flipbook over
   0.25-0.3 s, RotSpeed 300-700 deg/s, size 0 -> 10 in the first 10-13 % of life.
3. Stack 10+ slash textures at the same size with different fixed rotations; pair every bright layer (Brightness
   20-30) with a near-black copy 0.05-0.07 ZOffset behind it.
4. Slash transparency: 0 until 60-70 % of life, then gone within 5 %. Do not fade slashes.
5. Add an afterimage group at +0.11 s and a tip-impact group at +0.05 s, 10 studs out, using `EmitDelay` attributes.
6. Draw the hit radius with 4 grey Neon ring meshes: 4-14x growth in X/Z, flat Y, 90-200 degrees of yaw between
   Start and End, pitch/roll signs flipped, Cubic/Quint Out, 0.35-0.5 s, start transparency 0.35-0.6.
7. Make the finisher's meshes 2x longer (0.7-1.2 s) and about 0.2 more transparent, and tilt them to match the swing.
8. Leave fire along the arc with 5 small emitter parts on a radius equal to the mesh end radius (10-11 studs).
9. Two hits: shake 0.25 s each (not one 0.5 s shake), a flash and contrast spike per hit, 0.55 s apart.
10. Spawn the light at Brightness 4, Range 10 and start its 0.5 s fade on the same frame.

### Flaws / anti-patterns

- Both hits use the same sound at the same pitch while a second, punchier sample sits unused. The finisher has no
  audio escalation.
- The two flash/contrast spikes are not range-gated or owner-gated; only the shake checks distance (60).
- `AreaFireSlash` parts have `Transparency = 12` (out of range) and their fireballs have `VelocityInheritance = 2` on
  a part that never moves: leftovers from an earlier moving version.
- `spinfx` relies on `Enabled` for 0.2 s at 5/s, which yields 0-1 particles depending on frame timing. `Emit(1)` would
  be deterministic.
- 184 emitters in the module and about 45 + 45 per slash fire at once; several `x]` emitters are exact duplicates.
- The two timing constants (0.15, 0.40) are divided by `Speed` but the mesh durations, light fade and particle
  lifetimes are not, so at high animation speed beat two starts while beat one's 0.5 s meshes are still expanding.
- Slashes are world-space: if the caster is moved between beats, beat one stays behind (acceptable at 0.55 s).

## Family: what the three tiers share and how they escalate

Shared: variant recolour under one ability key; placement relative to the root part at fire time; timed-destroy
cleanup; tinted screen flash (0.015 / 0.005 / 0.015, 35 %) + ContrastFlash + ranged shake; the grey shock-ring
texture set; PointLight #ff4b27 range 10; the `7430299023` and `93715862823147` wind meshes (Third and Fourth).

| | Second | Third | Fourth |
|---|---|---|---|
| Shape | 15-stud lane shot | two slashes, radius 10-12 | clap, 1.2 s charge, 90-stud flame beam |
| Beats | 1 | 2 + hand flourish | 3 |
| Time to last hit | 0.08 s | 0.55 s | 1.37 s |
| Shake (intensity / duration / range) | 50 / 0.4 / 60 | 50 / 0.25 / 60 x2 | 60 / 0.4 / 60, then 75 / 0.5 / 80 |
| Mesh layers | 0 | 8 (rings to 25 studs) | 18 (rings to 35, cones to 63 studs) |
| Mesh durations | - | 0.35-0.5, then 0.7-1.2 | 0.1-1.0, then 0.1-1.25 |
| Beams | 6 wind | 0 | 5 flame + 6 wind |
| Follows character | nothing | one hand attachment | hand flame parts |

Third's contribution to the ladder is geometry and rhythm: it introduces Start/End meshes and the two-beat
structure with a longer, fainter second set. Fourth reuses the same ring meshes at 1.4x the size and adds a charge.

## Gaps

- Mesh offsets come from the rounded dump (about +-0.5 stud).
- Texture images and mesh shapes were not viewed; "ring", "crescent" and "wind" are from names, sizes and settings.
- The dispatcher's generic `Tween` type was not located; the light fade easing is assumed to be the TweenInfo default.
