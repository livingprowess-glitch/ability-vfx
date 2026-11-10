# RadiantEdge

## 1. What the player sees

A glowing spirit greatsword grows out of the caster's right hand in two pulses (tiny -> 55% -> full size), is
swung once as a 120 degree beam arc with a cone of wind streaks blasting forward, then freezes in the air and
shatters into shards and smoke.

Category: **slash** with a **summoned-weapon (aura/transform)** wrapper. Recolourable per player.

Args: `p.Character`, `p.MoveColor` (optional Color3: recolours every layer), `p.AttackSpeed` (default 1; divides
almost every time below), plus the dispatcher (`p.ClientEffects`) used for generic property tweens.

## 2. Timeline

`s` = AttackSpeed. Values marked *fixed* are not divided by it.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Sword model cloned, scaled to 0.01, recoloured, welded to the right grip | parented to the debris folder |
| 0 | Cancel watch starts | if the status tag for this move is removed from the character, the sword is destroyed and all later steps are skipped |
| 0 | Sound `Summon1` on the root part | id 182765513, volume 1 |
| 0 -> 0.34/s | Grow pulse 1 | model scale 0.01 -> 0.55, Quad Out, applied every Heartbeat with `ScaleTo` |
| 0.45/s | Shake | Duration 0.25 (*fixed*), Intensity 25, Range 30 |
| 0.45/s | `GROWS` burst welded to the blade, emitted | ~17 emitters; destroyed after 3 s |
| 0.45/s | Sound `Summon2` | id 8592853360, volume 1.3 |
| 0.45/s -> 0.65/s | Grow pulse 2 | scale 0.55 -> 1.0 in 0.2/s, Quad Out |
| 0.65/s | Scale driver disconnected | |
| 0.75/s | `spawn` burst on the sword emitted | ~11 emitters: the "fully formed" flare |
| 1.583/s | Cancel watch disconnected | from here the move always completes |
| 1.617/s | Slash arc: beam part sweeps 120 degrees in 0.2 s (*fixed*), destroyed at 0.2 s | 4 curved beams |
| 1.617/s | Wind cone: 4 beams fade in | Brightness 0 -> 0.3 over 0.5/s, texture speed 3 |
| 1.617/s + 0.5 (*fixed*) | Wind cone fades out | Brightness -> 0 over 0.5/s; model destroyed 3 s after spawn |
| 2.532/s | Desummon: weld removed, blade anchored in place, beams/trails hidden | |
| 2.532/s | Sound `Desummon` at the root position | id 105444498376157, speed 1.6 |
| 2.532/s | `gshatter` burst emitted; blade transparency -> 1 in 0.2 s (*fixed*) | ~11 emitters, lifetimes up to 2.65 s |
| 2.532/s + 3 | Sword model destroyed | |

Total at speed 1: 2.73 s of action, last particle ~5.2 s, cleanup 5.53 s.

Timing logic:

- **0.34 + 0.11 hold + 0.2**: the sword does not grow in one tween. It grows to 55%, sits for 0.11 s, then pops
  to 100% on a shake, a burst and a second sound. Two-stage growth gives an anticipation beat and an impact
  beat inside the summon itself.
- **0.1 s after full size**: the `spawn` flare fires once the blade has stopped changing size, so the flare sizes
  match the final blade.
- **0.87 s gap (0.75 -> 1.617)**: the character's wind-up animation; no VFX is added, the idle blade trails carry it.
- **Cancel watch ends 0.034 s before the slash**: the slash cannot be half-cancelled.

## 3. Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Shake at pulse 2 | Intensity 25, Duration 0.25 s, Range 30 studs | A small local bump: the weapon "locks in". Low values because this is preparation, not the hit; range 30 keeps it to the caster and close neighbours. |

That is the only camera effect. There is **no shake, flash or light on the slash itself** (1.617/s). Hit
confirmation is left to the hit-react effects on victims, which keeps a whiffed swing from shaking the screen
(inferred), but the swing feels lighter than the summon as a result.

Glow comes from HDR vertex colour on the blade (below) and emitter Brightness 15-25, not from lights.

## 4. Mesh VFX

### The spirit blade

| Property | Value |
|---|---|
| Carrier | Part 6.86 x 1.72 x 3.43, SpecialMesh 128776190160271, texture 115683223348859, mesh scale 1.72 |
| Colour | `VertexColor` (0.35, 0.8, 5) by default; with a move colour: colour x 5.5 per channel |
| Transparency | 0.01 while alive, tweened to 1 over 0.2 s on desummon |
| Attachment | welded to the right grip; blade axis runs along the part's local Y (aura attachments span -3.9 to +8 studs) |
| Scale | whole model 0.01 -> 0.55 (0.34 s, Quad Out) -> 1.0 (0.2 s, Quad Out) |

Why:

- **VertexColor above 1** multiplies the texture into HDR range, so the textured blade blooms like Neon while
  keeping its painted detail. Multiplying the player's colour by 5.5 keeps the same glow level for any hue.
- **Transparency 0.01** instead of 0: moves the mesh into the transparent render pass so it blends with the
  additive beams and particles around it rather than cutting a hard opaque silhouette (inferred).
- **Scale from 0.01, never 0**: `ScaleTo(0)` is invalid. Scaling the *model* scales welds, attachments, beam
  widths and particle sizes with it, so the aura grows with the blade for free.
- **Quad Out twice**: each pulse starts fast and settles; the plateau between them is the anticipation.
- **Anchor then fade on desummon**: the weld is destroyed and the blade anchored, so it hangs where the swing ended
  while the shatter particles (which are not locked for the smoke layers) spread from a fixed point. A blade that
  kept following the hand would drag its own debris.

### Blade aura (always on while the blade is visible)

| Layer | Texture | Numbers | Why |
|---|---|---|---|
| Aura beams x6 (2 sets of 3, tip -> near hilt, ~11 studs) | 117833841787079, 11829306338 | FaceCamera, 100 segments, widths 3 -> 3, 2.82 -> 1.13, 15 -> 3; texture speed 0.5 / 1.25 / 1.5; Brightness 2.5 / 0.5 / 0.5; transparency 1 at both ends | Scrolling energy along the blade. Three widths at three speeds never line up, so the flow does not look like one sliding texture. Ends faded so beams have no hard caps. |
| Tip trail | 11744201766 | lifetime 0.1 s, Brightness 25, colour #265094 | short, very bright edge streak: the cutting edge |
| Main trail | 132269318717032 | lifetime 0.17 s, Brightness 8, transparency 0.75 -> 1 | wider faint body behind the edge |

Trail lifetimes of 0.1-0.17 s are short on purpose: a 14-stud blade swept through 120 degrees in 0.2 s covers
about 30 studs at the tip, so 0.1 s of trail is already a 15-stud smear.

The blade part also holds four emitters (`Ice` 20, `Flames1` 12, `CloudMIddle2` 1, `C1` 12). They are disabled
and the script never emits them: authored but dead.

## 5. Particle stack

Default palette is blue: #20498d (dark body), #3471ff / #3d6aff / #4586ff (mid), #35a1ff / #4aa8ff (light),
white-blue #c8d0ff at flash peaks. With `MoveColor` each emitter is recoloured by hue/saturation of the player
colour with its own brightness multiplier (`FX_ValueMultiplier` 0.55-1.0), so the dark/mid/light separation
survives recolouring.

Most layers are `LockedToPart`, `VelocityParallel` and use a constant sideways acceleration along the part's
local -X (-25 to -95 studs/s^2) with Squash rising to 3: sprites slide and stretch *along the blade* instead of
drifting in world space.

### 5a. `GROWS` (t = 0.45/s, pulse 2), 9.2 x 1 x 2 stud carrier laid along the blade

| Role | Emitter | Texture | Count | Life (s) | Size | Notes |
|---|---|---|---|---|---|---|
| Core flash | `ColorChange` | 70574682513107 | 3 | 0.07 | 2.1 -> 2.6 -> 0.5 -> 2.4 -> 0, squash 3 -> -1.8 -> 0.4 -> -3 | 4-frame flicker: size and squash jump every frame: a strobe |
| Core flash | `center` | 118623838788745 (4x4) | 1 | 0.3 | 0 -> 5 | opaque for 67% of life, drag 25 |
| Converge lines | `absorbLines` | 7814449642 | 4 | 0.3 | 16 -> 0, transparency 1 -> 0 | lines that *shrink and become opaque*: energy pulled into the blade |
| Body | `Swirl`, `ash`, `ac` | 13603608421, 14496415643, 15011464541 (8x8 / 4x4) | 1, 4, 4 | 0.2-0.35 | 2.9-4.9 constant | flipbook playing at 20-54 fps is the motion; size is constant |
| Body | `Smoke`, `Glow` | (8x8 flipbook), 867619398 | n, 2 | 0.2-0.4, 0.3 | 0 -> 4, 2.8 | accel -28 / -95 along the blade, squash to 3 |
| Sparks | `Shards`, `ParticleEmitter2`, `Specs1` | 75919569329152, 75305878542003, 10495041768 | 7, 4, 12 | 0.2-1.0 | 0.5-1.1 | speed 1-31, upward accel 28-44: sparks float up |
| Residue | `Specs3` | 16349972603 (2x2) | 7 | 0.29-1.43 | 1.9 -> 3.8 | soft flecks, transparency 1 -> 0.5 -> 1 |

The model's internal `GROWS` copy (not the one the script clones) is ~25% larger and adds `asddsadd` (15 streaks),
`SwipeFull` and `Dust`; it is never emitted.

### 5b. `spawn` (t = 0.75/s), 11.5 x 1.2 x 2.5 carrier along the blade

| Role | Emitter | Texture | Count | Life (s) | Size | Notes |
|---|---|---|---|---|---|---|
| Wave | `Wave` | 73452279854915 | 4 | 0.4 | 1.9 -> 6.3, squash to 3 | accel -33 along blade: a flare running down the edge |
| Glow | `Glow` | 16924687261 | 2 | 0.7 | 2.4 -> 8, squash to 3 | soft stretched bloom, the longest layer |
| Core | `center`, `ColorChange` | as above | 1, 3 | 0.3, 0.07 | 0 -> 6.3 | same strobe + pop as GROWS, 25% bigger |
| Body | `Smoke` | 8x8 flipbook | n | 0.35-1.25 | 0 -> 5 | |
| Sparks | `Shards`, `ParticleEmitter2`, `Specs1`, `Specs3` | as above | 7, 4, 12, 7 | 0.2-1.4 | 0.6-4.7 | |
| Residue | `Dust` | 16857822821 (8x8) | n | 1.2-2.65 | 0 -> 2.8 | dark #323232 additive haze |

### 5c. `gshatter` (t = 2.532/s)

| Role | Emitter | Texture | Count | Life (s) | Motion | Size |
|---|---|---|---|---|---|---|
| Glass shards | `glass` | 13413826512 (8x8, random start frame) | 9 | 0.07-1.7 | speed 0-36, drag 5.3, accel +23 Y, spread 90, velocity inheritance 3 | 0 -> 1.1 -> 0 |
| Burst needles | `5` | 13869207552 | 8 | 0.12-0.24 | speed 24-48, drag 8.4 | invisible until 80% of life, then 5 -> 0 |
| Smoke | `SideSmoke` x2 | 9139094373 (8x8) | 45, 4 | 0.6-1.5 | speed 12-15, drag 6-7, accel +35-40 Y | 2 and 4.5 constant, transparency peak 0.81 |
| Dark-to-light flash | `Shocks` | 72835570049188 | n | 0.5-1.9 | locked, accel -25 along blade | 0 -> 4; colour #c8d0ff -> #3d74e1 -> #112959 -> near black |
| Sparks | `Spec`, `ParticleEmitter2`, `Specs1`, `Specs3` | 124562718254706, as above | 3 (delay 0.05), 8, 12, 7 | 0.3-1.4 | upward accel 33-55 | 0.6-4.7 |
| Core | `center`, `ColorChange`, `Dust` | as above | | | | |

The `5` emitter is a trick worth copying: size is 0 for the first 80% of its 0.12-0.24 s life, then jumps to 5 and
collapses. The particles travel unseen for ~0.15 s and appear as a ring of needles a few studs out: a delayed
secondary pop with no script delay. `SideSmoke` at count 45 is the only high-count emitter in the module; at 0.81+
transparency it needs the count to read at all.

Everything in the shatter accelerates **upward** (+13 to +55 studs/s^2): the blade dissolves into rising motes
rather than falling debris, which says "spirit energy" rather than "broken metal".

## 6. Beams, sound, scripting

### Slash arc (`CeroSlash`)

One invisible part with two attachments ~27 studs apart and 4 beams between them:

| Beam | Texture | Width | Curve | Brightness / colour |
|---|---|---|---|---|
| outer x2 (one FaceCamera) | 12991508490 | 1 -> 15 | +17.25 / -17.25 | 50 dark #1c339a, 5 light #2f8ce5 |
| inner x2 (one FaceCamera) | 13292221548 | 19.92 -> 0 | same | 5 light, LightEmission 1, ZOffset 0.1-0.2 |

Texture speed 0 on all: the motion is the part rotating. The part is placed at the root CFrame, turned +90
degrees about Y, then tweened -120 degrees in 0.2 s and destroyed at 0.2 s. Equal and opposite curve sizes bend the
beam into a crescent. Outer grows 1 -> 15 while inner shrinks 20 -> 0 so the crescent has a thick leading end and a
tapered tail on opposite sides. Each beam exists twice, world-facing and camera-facing, so the arc has width
from every view angle. The dark beam at Brightness 50 under the light one gives a saturated rim.

It lives exactly as long as the tween (0.2 s) and is deleted at full opacity: no fade. A hard cut on a 12-frame
slash reads as a clean impact frame.

### Wind cone (`Beams`)

Four attachment pairs arranged at right/top/left/bottom, 2.8 studs off the axis and ~5 studs ahead of the root,
each beam running ~16 studs with curve +-4.16, width 6.24 -> 55, texture 78770451554212 at length 0.5 and speed 3,
100 segments, transparency 1 -> 0.42 at 41% -> 0.95+. Brightness is tweened 0 -> 0.3 over 0.5/s and back to 0 from
0.5 s. Peak brightness of only 0.3 on beams 55 studs wide: a barely-there cone of streaks that shows the reach
and direction of the cut without covering targets.

### Sound

| Sound | Id | When | Trick |
|---|---|---|---|
| Summon1 | 182765513 | 0 | follows the root part |
| Summon2 | 8592853360 | 0.45/s | volume 1.3: louder on the second pulse |
| Desummon | 105444498376157 | 2.532/s | speed 1.6 (pitched up ~8 semitones: glassy), played at a position, not parented, because the blade has stopped following the caster |

No sound is played for the swing here (handled by the ability's server/animation side or missing).

### Scripting technique

- **Speed scaling**: every wait and most tween durations are divided by `AttackSpeed`, so the VFX stays on the
  animation when attack speed changes. Durations left fixed (slash 0.2, shake 0.25, fade-out start 0.5, blade
  fade 0.2) are short impact beats that should not stretch, though the fixed 0.5 s delay before the cone fade is
  an oversight at high speeds.
- **Cancellation**: one boolean, flipped by a status-tag removal listener, checked after every wait. The listener
  is disconnected just before the commit point.
- **Recolour**: one helper walks the model and sets emitter/beam/trail colours from the player colour's hue and
  saturation times a per-instance brightness multiplier attribute.
- **Generic tween effect**: property tweens go through the dispatcher (`Type = "Tween"`) instead of creating
  TweenService objects locally.

```luau
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

-- Two-stage "summon" growth for a welded weapon model. Returns a cancel function.
local function growInStages(model: Model, speed: number, onLockIn: () -> ()): () -> ()
	local scale = Instance.new("NumberValue")
	scale.Value = 0.01
	model:ScaleTo(scale.Value)

	local alive = true
	local connection = RunService.Heartbeat:Connect(function()
		model:ScaleTo(scale.Value)
	end)

	local function stop()
		alive = false
		connection:Disconnect()
		scale:Destroy()
	end

	task.spawn(function()
		local out = Enum.EasingDirection.Out
		TweenService:Create(scale, TweenInfo.new(0.34 / speed, Enum.EasingStyle.Quad, out), { Value = 0.55 }):Play()
		task.wait(0.45 / speed) -- 0.11 s plateau = anticipation
		if not alive then
			return
		end
		onLockIn() -- shake + burst + second sound
		TweenService:Create(scale, TweenInfo.new(0.2 / speed, Enum.EasingStyle.Quad, out), { Value = 1 }):Play()
		task.wait(0.2 / speed)
		if alive then
			stop()
			model:ScaleTo(1) -- snap to the exact final scale
		end
	end)

	return stop
end
```

```luau
-- Recolour that keeps value contrast: each instance carries its own brightness multiplier.
local function tintEffect(root: Instance, colour: Color3)
	local h, s, v = colour:ToHSV()
	for _, item in root:GetDescendants() do
		if item:IsA("ParticleEmitter") or item:IsA("Beam") or item:IsA("Trail") then
			local multiplier = item:GetAttribute("ValueMultiplier") or 1
			item.Color = ColorSequence.new(Color3.fromHSV(h, s, math.clamp(v * multiplier, 0, 1)))
		end
	end
end
```

## 7. Why it works / what to steal

1. **Summon in two pulses**: 0 -> 55% (0.34 s, Quad Out), hold 0.11 s, -> 100% (0.2 s, Quad Out) with shake,
   burst and a louder second sound on the second pulse.
2. **Scale the whole model** so beams, trails and attachments grow with the mesh; start at 0.01, not 0.
3. **HDR vertex colour (x5-5.5) on a textured mesh** for a glowing weapon that keeps surface detail; multiply
   the player colour instead of swapping materials.
4. **Divide timings by attack speed**; leave only sub-0.25 s impact beats fixed.
5. **Blade-aligned particles**: LockedToPart + VelocityParallel + constant local acceleration + Squash to 3.
6. **Slash arc = static-texture curved beams on a rotating part**: 120 degrees in 0.2 s, destroyed at full
   opacity. Duplicate each beam with FaceCamera on.
7. **Opposed width tapers** (1 -> 15 and 20 -> 0) for a crescent with a heavy head and thin tail.
8. **Reach indicator at very low brightness**: 55-stud-wide cone beams peaking at Brightness 0.3 for 0.5 s.
9. **Small shake for preparation** (25 / 0.25 s / 30 studs).
10. **Desummon by anchoring in place**, hiding beams/trails, bursting, then fading the mesh in 0.2 s.
11. **Delayed pop without code**: size curve at 0 until 80% of life.
12. **Per-instance brightness multipliers** (0.55-1.0) so recolours keep dark/mid/light layers.
13. **Commit point**: allow cancel during wind-up, disconnect the watcher just before the hit.

### Flaws / anti-patterns

- No camera or sound beat on the slash itself; the summon is punchier than the attack.
- The scale driver is disconnected without a final `ScaleTo(1)`; the last Heartbeat can leave the model at 0.98-1.0.
- If cancelled, the Heartbeat connection keeps calling `ScaleTo` on a destroyed model until the coroutine notices
  at its next wake-up (up to 0.45/s later), and the NumberValue is never destroyed on that path.
- Four authored idle emitters on the blade and one larger internal `GROWS` set are never fired: dead weight in
  every clone.
- The cone fade-out delay (0.5 s) and slash duration are not speed-scaled.
- Slash and cone are placed at the root CFrame captured at 1.617/s; they do not follow a moving caster (fine for
  0.2 s, visible on the 1 s cone during a dash).
- `ScaleTo` every Heartbeat on a model with ~60 emitters and 10 beams is not free; fine for one sword, not for many.

## Gaps

- The shared shake helper body was not found in the extract: Intensity units and range falloff unconfirmed.
- `SetVFXVisible` was not read; "hides beams/trails" on desummon is inferred from its name and call site.
- The four wind-cone beams all resolve to the first same-named attachment pair in the dump; their true pairing
  (one per `Beam1` holder) is assumed from the layout.
- Several long emitter lines (`Smoke`, `Shocks`, `Dust`) were truncated in my read: their counts are given as `n`.
- The character animation that the 1.617/s and 2.532/s cues sync to is not in the extract.
