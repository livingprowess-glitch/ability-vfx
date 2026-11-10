# Group A: small modules

Twelve modules under ~60 script lines / ~40 instances. Most are thin glue: clone a template, place it, call the
shared emit helper, schedule a destroy. They are worth reading because they show the minimum viable shape of an
effect module and a handful of single-purpose tricks. Template colours given are authored values; several are
recoloured at run time.

Module entry points take either `(context, params)` or a single merged table; both forms appear below.

---

## BlockFX_Blunt
**Sees:** a small grey puff with a soft white ring at the point where a blunt hit was blocked; an extra red slash
tick if the blocked weapon was sharp. **Category:** hit-react.

| t | Fires | Values |
|---|---|---|
| 0 | Clone 0.1-stud invisible part at `Position`, emit 5 emitters | all `EmitCount` 1-3, no delays |
| 0 | If `Sharp`: clone shared slash attachment into Terrain at the point, `Emit(1)` | destroyed at 2 s |
| 3 | Part destroyed | |

Particles (longest life 0.85 s):

| Role | Texture | Count | Life | Speed/Drag | Size | Transparency | Notes |
|---|---|---|---|---|---|---|---|
| Flash disc | 1021559161 | 1 | 0.27 | 0 | 0 -> 3.9 | 1 -> 0 at 20% -> 1 | grey #848484, ZOffset 0.89 |
| Star | 6741875983 | 3 | 0.35 | 5-10 / 5 | 0 -> 4 at 56% -> 2.75 | 0.42 -> 1 | Squash 0.6, 360 spread |
| Soft ring | 8214517543 | 1 | 0.3-0.4 | 0 / 25 | 0.26 -> 8.3 | 0.89 -> 1 | LightEmission 1, ZOffset 2 |
| Smoke | 18463728040 (4x4) | 2 | 0.3-0.4 | 8-16 / 2, accel +20 up | 2 -> 2.9 | 0.83 -> 1 | rises |
| Wind wisps | 14329791140 (4x4) | 3 | 0.4-0.85 | 1.5-7 / 6 | 0 -> 2.9 | 0 -> 1 | warm white #fff4db, VelocityPerpendicular |
| Sharp tick (shared) | 6741904402 | 1 of 5 | 0.2 | 20 / 10 | 3.1 -> 1 | 0 -> 1 | red, VelocityParallel, Squash 2.3 -> -1.2 |

No camera, light, mesh or sound. **Why it works:** 10 particles total, largest 8 studs at 11% opacity, everything
gone in under a second: a block must read as "nothing happened" compared with a hit. Grey, low opacity and no shake
are the message. **Steal:** one boolean param adds a material-specific accent on top of a shared base.

## CritStartupEffect
**Sees:** a red ring collapses onto the character and the whole body flashes red for an instant: the tell that a
critical attack is starting. **Category:** aura / telegraph.

| t | Fires | Values |
|---|---|---|
| 0 | Shared attachment cloned onto the root part, emitted | 9 emitters, 22 particles |
| 0 | `HighlightFlash` effect on the character | colour (255, 75, 75) |
| 3 | Attachment destroyed | |

Particles: every sprite starts large and **shrinks to 0** (10 -> 0, 11.3 -> 0, 19.7 -> 0 over 0.15-0.3 s), with
`TimeScale` 0.75 baked in and `LockedToPart`. Ring flipbook 12209096020 (4x4) on a DiscSurface, shockwaves
17601478102 / 17601498070 (19.7 studs, life 0.15-0.2), shine 17601541378 spinning at 2000 deg/s, glow 1075864321,
10 needle sparks 1084982817 (speed 20-50, life 0.1, Squash 2), 5 hollow stars 14834478801. All pure red, LightEmission
1, ZOffset 2-5 so they draw in front of the body. One outward ring (0 -> 7.6) is the only expanding layer.

**Why:** inward motion means "gathering", the opposite of every impact effect in the game, so a wind-up can never be
mistaken for a hit. Peak sprite 19.7 studs is 4x character height so it is visible in a crowd; it lasts 0.3 s so it
does not hide the attack that follows. The highlight flash makes the tell readable even when particles are culled.
**Flaw:** hard-coded red ignores the caster's colour, which is deliberate (red = danger convention) (inferred).

## ReishiGunShot_HeavyAttack
**Sees:** two muzzle shots side by side instead of one. **Category:** projectile (wrapper).

Fires the existing single-shot effect twice, at `CFrame * (-0.75, 0, -4.5)` and `CFrame * (+0.75, 0, -4.5)` with the
caller's colour, one frame apart (`task.wait()` with no argument). 1.5 studs of separation at 4.5 studs ahead of the
weapon. **Steal:** a heavy variant can be composition of the light variant; the one-frame stagger avoids two
identical bursts landing on the same frame and reading as one brighter burst.

## FadeToTargetTransparency
**Sees:** nothing (see flaw). Intended: a model fades to per-part transparency targets. **Category:** utility.

For every BasePart / Texture / Decal under `Model` that has a `TransparencyTarget` attribute, a tween to that value
over `Duration` (default easing: Quad Out) is created. **Flaw:** the tween is created but never played, so the
module does nothing. **Steal the idea, not the code:** store the destination on each instance as an attribute and let
one generic module drive it, so artists control the end state without touching script.

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function fadeToAuthoredTargets(model: Model, seconds: number)
	local info = TweenInfo.new(seconds)
	for _, item in model:GetDescendants() do
		local target = item:GetAttribute("TransparencyTarget")
		if typeof(target) == "number" and (item:IsA("BasePart") or item:IsA("Decal") or item:IsA("Texture")) then
			TweenService:Create(item, info, { Transparency = target }):Play()
		end
	end
end
```

## RevealCultistHideout
**Sees:** a map barrier dissolves over one second with a reveal sting. **Category:** environment.

| t | Fires | Values |
|---|---|---|
| 0 | Sound 128191397223341 parented to workspace (non-positional, heard everywhere) | default volume |
| 0 | Every barrier part `CanCollide = false`; all emitters/beams/lights/trails under it disabled | |
| 0-1 | One dispatcher `Tween` over all parts | Transparency -> 1, 1 s |
| 5 | Barrier destroyed | |

**Why:** collision is removed at t=0, not at the end of the fade, so a player walking into a half-faded wall is not
blocked by something that looks gone. Particles are switched off rather than destroyed so live particles finish
naturally during the 1 s fade. The 4 s between invisible and destroyed is slack for late tweens.

## Shunpo
**Sees:** three after-image puffs in quick succession behind a dashing character. **Category:** dash.

Guard: only runs if the character currently has the dash status. Then every 0.06 s, up to 3 times (0.06, 0.12,
0.18 s), fire the shared flash-step effect with the original params. A status-removed listener sets a flag that
aborts the loop, and is disconnected either on removal or after the third puff.

**Why:** 0.06 s is ~4 frames at 60 fps: at dash speeds that spaces the puffs a few studs apart, so they read as a
dotted trail. Tying the loop to the status means a dash cancelled by a hit stops trailing immediately.

```lua
--!strict
-- Repeat a one-shot effect while a state holds, at most `count` times.
local function repeatWhileActive(count: number, interval: number, isActive: () -> boolean, fire: () -> ())
	task.spawn(function()
		for _ = 1, count do
			task.wait(interval)
			if not isActive() then
				return
			end
			fire()
		end
	end)
end
```

## DimensionalHighlight
**Sees:** the character is briefly filled solid blue with a purple outline, then fades back. **Category:** aura.

| t | Fires | Values |
|---|---|---|
| 0 | Highlight cloned onto character with fill and outline fully transparent; variant recolour applied | DepthMode Occluded |
| 0-0.25 | Tween in | FillTransparency -> authored (fully opaque), OutlineTransparency -> 0.5 |
| 0.6-0.95 | Tween out | both -> 1 over 0.35 s |
| 3 | Destroyed | |

Authored colours: fill (71, 105, 255), outline (81, 45, 117). Attack 0.25 s, hold 0.35 s, release 0.35 s.
**Why:** occluded depth mode keeps the silhouette from showing through walls (no information leak in PvP); an opaque
fill removes all body detail, which reads as "this character is not physically here right now". The fade-in is
shorter than the fade-out so the state change is felt immediately but ends softly. **Steal:** clone with transparency
1, tween to the template's authored values, so the template stays the single source of the final look.

## VizardPop
**Sees:** dark flipbook overlays creep over the screen for ~4 s, speed lines converge, then the whole screen drops
into a desaturated high-contrast grade for about 3 s. **Category:** screen effect / transform cutscene.

| t | Fires | Values |
|---|---|---|
| 0 | Invisible part cloned; a RenderStepped connection snaps it to the camera CFrame every frame until it leaves Debris | destroyed at 5 s |
| 0 | Two dark flipbook overlays (93033686703960, 77905989546320; 4x4) | 1 burst + enabled for 4 s; size 0 -> 5.4, life 0.46-0.56, peak opacity 13%, attachment 0.34 studs in front of the lens |
| 2.683 | Speed lines 109939570909864 (4x4) | enabled 1.25 s; black, speed 187.5, life 0.05-0.1, size 10, Squash -2, Disc shape, FacingCameraWorldUp, Brightness 15 with LightEmission -1.5 |
| 2.683 | Two "wind" sprites 14376604973 | enabled 1.25 s; life 0.022 s (1-2 frames), one black (LE -1), one white (LE 1, Brightness 0.12) |
| 4.5 | ColorCorrection added to Lighting from zero | tween 0.5 s to Brightness -0.25, Contrast 2, Saturation -0.5 |
| 6.8 | ColorCorrection tween back to zero | 0.5 s |
| 7.3 | Effect destroyed (2.8 s after creation) | |

**Why:** particles parented to a camera-locked part 0.34 studs from the lens are the cheapest full-screen overlay
that still uses flipbooks and blend modes; at that distance a 5-stud sprite covers the view. The 22 ms black/white
pair is a per-frame flicker (strobe) without touching post-processing. The grade arrives at 4.5 s, timed to the
transformation's reveal (2.683 = 161 frames, 4.5 = 270 frames at 60 fps): contrast 2 with half saturation is a
"world changed" state, held 1.8 s at full and removed symmetrically. **Flaws:** the grade instance is created with
its target values and then zeroed, which can flash one frame at full strength if replication order differs; the
camera part is destroyed at 5 s while nothing depends on it after ~4 s.

```lua
--!strict
local RunService = game:GetService("RunService")

-- Keep a particle rig glued to the lens for `seconds`.
local function attachToCamera(rig: BasePart, seconds: number)
	rig.Anchored = true
	rig.CanCollide = false
	rig.Parent = workspace
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function()
		if rig.Parent then
			rig.CFrame = workspace.CurrentCamera.CFrame
		else
			connection:Disconnect()
		end
	end)
	task.delay(seconds, function()
		rig:Destroy()
	end)
end
```

## FireballEnableVFX
**Sees:** a travelling projectile sheds expanding wind shells and kicks up ground debris under itself as it flies.
**Category:** projectile (follow effect).

One RenderStepped connection with two accumulators, alive until the projectile object is destroyed; skipped entirely
if the projectile starts farther than 300 studs from the camera.

| Every | Fires | Values |
|---|---|---|
| 0.175 s | Clone the mesh rig at the projectile pivot, auto-fire its mesh models, destroy after 3 s | 5 Start/End models, 0 emitters |
| 0.15 s | `PartBits` ground debris request | 2 bits, size 1, speed 5, raycast range 12 studs, straight down from the projectile, material preset "Magma" |

Mesh layers (offsets along the projectile's forward axis, relative to the rig root):

| Layer | Mesh / texture | Start -> End size | Travel | Duration | Notes |
|---|---|---|---|---|---|
| Wind decal | SpecialMesh 8501563708, decal 13348146849 (HDR x10) | 0.3 x 4 x 4 -> 10.8 x 16.9 x 16.9 | from 22.6 ahead to 5.9 behind (28.5 studs backward) | 0.25 s Cubic Out | decal 0.7 -> 1 |
| Swirl shell | 92402376579619, tex 86209946558702 | 20.9 x 36 x 20.9 -> 36.9 x 6 x 36.9 | 2.6 behind -> 8.5 ahead | 0.6 s | flattens from tall to wide while rolling ~48 deg |
| Flash decal | SpecialMesh 8501563708, decal 9622368924 (extreme HDR) | 1.7 x 6 x 6 -> 13.2 cube | 4.2 studs | 0.7 s | decal 0 -> 1 |
| Ring | 5922911630 | 5.8 x 0.9 x 5.6 -> 21.3 x 11.9 x 20.5 | 5.6 studs backward | 0.67 s | Neon; 3.7x wider, 13x taller |
| Tall shell | 5423346840 | 18.8 x 7.5 x 18.8 -> 23.3 x 38.8 x 23.3 | 4.8 studs | 0.6 s | authored start transparency 1, so it never shows |

**Why:** an effect that follows a fast object looks stuck if it is welded; spawning world-anchored copies at a fixed
cadence leaves a wake instead. 0.175 s between shells with 0.25-0.7 s lifetimes keeps 2-4 generations visible. The
two cadences (0.175 and 0.15) are deliberately different so shells and debris never pulse in lockstep (inferred).
The wind decal starts ahead of the projectile and is thrown backward past it: the air is moving relative to the
ball, which sells speed better than anything attached to the ball itself. **Flaws:** the connection keeps running a
frame after disconnect is requested and will index a destroyed object once; two of the five layers carry an
`Enabled = false` attribute that the auto-fire path does not read, so whether they play depends on the dispatcher.

```lua
--!strict
local RunService = game:GetService("RunService")

-- Drop world-anchored copies of `rig` along a moving object's path.
local function shedAlongPath(target: PVInstance, rig: Model, interval: number, play: (Model) -> ())
	local elapsed = 0
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function(dt)
		if not target.Parent then
			connection:Disconnect()
			return
		end
		elapsed += dt
		if elapsed >= interval then
			elapsed -= interval
			local copy = rig:Clone()
			copy:PivotTo(target:GetPivot())
			copy.Parent = workspace
			play(copy)
			task.delay(3, copy.Destroy, copy)
		end
	end)
end
```

## ELOGainEffect
**Sees:** five small glowing orbs pop out around the local player, arc outward and curve back into the body, ending
in a warm flare burst. **Category:** UI / reward feedback (local player only).

| t | Fires | Values |
|---|---|---|
| 0, 0.015, ... 0.06 | Spawn 5 orbs, 15 ms apart | each at a random point within +-15 studs (X and Z) of the player; spawn sound 1232448158 at pitch 1.5, volume 0.25, parented to the orb |
| per orb, 0 -> 0.625 | Quadratic bezier on Heartbeat | progress += dt x 1.6; start = spawn point, control = start + random (+-15, 0..10, +-15), end = the player's **current** position each frame |
| ~0.63 | First orb to arrive: absorb sound 138498992667102 (volume 0.25) and one flare rig at the player | only once for all five orbs |
| arrival | Orb parts set invisible, trail and emitters disabled | orb destroyed 3 s later so the trail can finish |
| ~4.6 | Flare rig destroyed (4 s) | |

Orb: two welded MeshParts 0.37-0.39 studs (inner 116910731309687 with a SurfaceAppearance at EmissiveStrength 40,
outer Neon 81201759750966, pale blue #afddff) and one camera-facing Trail (texture 9541055154, life 0.5 s,
LightEmission 1, static texture length 12, fading 0 -> 1 with a soft start at 5%).

Arrival flare (16 emitters, 1-6 particles each): four soft flares 122239622083983 / 87203151749747 / 93685768627018 /
124609931702102 with lifetimes 1, 2, 3 and 0.9-1.9 s (size 0 -> 5.7-7.9, Brightness 5-35, white -> olive #62623b);
rays 17110934285 (0.2 s, Brightness 24); ground flash 79721299885465 (4x4, 4 particles, 0.1 s, 0 -> 8.7); ring
107743122724994 and wave 135326978114122 (0.13 s); dots flipbook 109349005528719 (8x8, Brightness 55); rising motes
71537263761576 / 283710844 (life 1-2.5 s, speed 0.4-4.3).

**Why:** the bezier end point is re-read every frame, so orbs home on a moving player and always land. Random control
points up to 15 studs sideways and 10 up give five different arcs from one line of maths. Speed 1.6/s (0.625 s) is
long enough to follow one orb with the eye and short enough not to delay the reward. The burst is fired once, not
five times: five stacked additive flares would white out. Staggered flare lifetimes (1 / 2 / 3 s) make the glow
decay in steps instead of blinking off.

```lua
--!strict
local RunService = game:GetService("RunService")

local function quadBezier(t: number, a: Vector3, b: Vector3, c: Vector3): Vector3
	local ab = a:Lerp(b, t)
	return ab:Lerp(b:Lerp(c, t), t)
end

-- Fly `orb` from `from` to wherever `getTarget()` is when it arrives.
local function homeIn(orb: Model, from: Vector3, control: Vector3, getTarget: () -> Vector3, rate: number, onArrive: () -> ())
	local t = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt)
		if not orb.Parent then
			connection:Disconnect()
			return
		end
		t = math.min(t + dt * rate, 1)
		local position = quadBezier(t, from, control, getTarget())
		orb:PivotTo(CFrame.lookAt(position, orb:GetPivot().Position) * CFrame.Angles(0, math.pi, 0))
		if t >= 1 then
			connection:Disconnect()
			onArrive()
		end
	end)
end
```

## WolfJump
**Sees:** a summoned creature leaps in a low arc to a target point and explodes there in the caster's colour.
**Category:** projectile (scripted arc) + slam.

Per Heartbeat for `Duration` seconds: position = lerp(start CFrame, `Goal`, p^1.05) lifted by sin(p x pi) x 3.5
studs, where p = elapsed / Duration. On arrival (unless `ExplosionEffect == false`): clone a shared 179-emitter
explosion at the goal, emit it, recolour it, play its sound at the point, tween its PointLight (range 9, blue
#0586ff, default brightness) to 0 over 0.3 s, destroy after 4 s; then destroy the creature.

**Why:** a sine hump of fixed height on a straight lerp gives a readable hop without physics, and is identical on
every client because it depends only on elapsed time. The exponent 1.05 is a barely-there ease-in (2-3% lag at
mid-flight) that takes the mechanical edge off linear motion. The light's 0.3 s fade matches the flash layers of
the explosion so the ground stops being lit when the sprites stop being bright. **Flaw:** recolour is applied after
the emit call; it still works because particles read emitter colour over their life only for sequences set before
spawn on some properties, so the first frame may show template colour. Recolour before emitting.

```lua
--!strict
-- Position on a hop from `from` to `to` at progress p in [0, 1].
local function hop(from: CFrame, to: CFrame, p: number, height: number): CFrame
	return from:Lerp(to, p ^ 1.05) * CFrame.new(0, math.sin(p * math.pi) * height, 0)
end
```

## BalaDiscSummon
**Sees:** a flat disc weapon snaps open with a ground-hugging ring of wind, ember sparks and a short orange flash.
**Category:** aura / summon.

| t | Fires | Values |
|---|---|---|
| 0 | Shake at the disc | Intensity 15, 0.2 s, range 40 studs |
| 0 | Clone burst part at the disc pivot, recolour, emit 34 emitters | destroyed at 5 s |
| 0-0.2 | Tween a bone of the disc model | Position -> (-1.55, 0, 0) |
| 0-0.15 | Tween two disc meshes | Size -> 8.12 x 0.36 x 8.12 and 4.88 x 0.6 x 4.88 |

Particles (all burst, no delays): 8 flat shock rings (105473414882660, 98068304051362, 116119631993494,
115221335598516, 139339131551272, 105527493253705, 73266635627220; 4 each, life 0.1-0.4, 0 -> 4.4-10.3, grey at
82% transparency, RotSpeed up to +-1200); glow 16879789169 (orange #eb4b1a, 3.7 -> 14.7, Brightness 25 at 90%
transparency); spinning wind crescents (138620594194128, 108551956450327, 108230275425176, 71539114081580,
100613109627758, 17617633011; RotSpeed -45 to -900, life 0.3-1.5); wind discs 15636474724 / 131319214482170 /
16336256306 (0 -> 14-17 studs, life up to 2.3 s); slash flipbook 86612075492544 (8x8, 0.1 s); 25 + 15 ember sparks
15996217352 (speed 3-28, gravity -5 to -24, LightEmission -3/-4 with Brightness 55/125); 12 + 8 debris tics
79477345432715 and 12 rising smoke 14945509165 with baked `TimeScale` 0.96.

**Why:** the effect animates the prop itself (bone slide + mesh growth in 0.15-0.2 s) and wraps it in particles of
the same duration, so the summon is the object arriving, not sprites covering a pop-in. Shake 15 for 0.2 s is the
house "small local event" value. Embers use extreme Brightness with negative LightEmission: tiny (0.2-0.4 stud)
sparks stay saturated orange instead of white. **Flaw:** a leftover debug print of the arguments on every fire.

## VizardPop, DimensionalHighlight, CritStartupEffect: shared lesson
Three different ways to say "state change on this character" without geometry: full-screen grade (owner only, 3 s),
occluded highlight (everyone, 0.95 s), inward ring + highlight flash (everyone, 0.3 s). Duration scales with how
rare the event is.

---

## Rules

1. Minimum module shape: guard inputs -> clone template -> place -> recolour -> parent to the debris folder -> emit ->
   schedule destroy at (longest particle life + 1 s). The small modules use 2-5 s.
2. Recolour before parenting and emitting.
3. Blocks and non-events: under ~10 particles, peak opacity under 60%, no shake. Starts/tells: shrink inward.
   Hits: expand outward.
4. For effects that follow a moving object, shed world-anchored copies on a timer (0.15-0.175 s) instead of welding.
5. Use two different cadences for two repeating layers so they do not sync.
6. Home on a live target by re-reading the end point of the curve every frame; fire the arrival burst once per
   group, not once per orb.
7. Cheap full-screen overlay: particles on a part snapped to the camera each RenderStepped, attachment ~0.3 studs in
   front of the lens.
8. Post-processing: clone disabled or at neutral values, tween in over 0.5 s, hold, tween out over 0.5 s, destroy.
9. Highlights: clone at transparency 1, tween to the template's authored values in 0.25 s, out in 0.35 s; use
   occluded depth mode for anything other players can see.
10. Remove collision at the start of a dissolve, not the end.
11. Loops that depend on a character state must check that state each iteration and disconnect their listeners on
    every exit path.
12. Small local events: shake Intensity 15, Duration 0.2 s, range 40 studs.

## Anti-patterns seen

- Creating a tween and never calling `Play` (FadeToTargetTransparency).
- Debug prints left in a Fire path (BalaDiscSummon).
- Recolouring after emitting (WolfJump).
- Boilerplate copied into every module regardless of use: a RaycastParams excluding the character and debris
  folders is built at load in 8 of these 12 modules and used by none of them.
- Using an object after requesting disconnect in the same frame (FireballEnableVFX).

## Gaps

- `HighlightFlash`, `FlashStepEffect`, `PartBits`, the single gun-shot effect and the variant colouring helper are
  implemented outside group A; only the parameters passed are documented here.
- The shared 179-emitter explosion used by WolfJump was not broken down (shared asset, not a group A module).
