# JunichiroIntroCam

## 1. What the player sees

A boss introduction: the camera is taken over and driven by an animated camera rig locked to the boss while
letterbox bars and a title text appear; the boss spins his blade (three faint expanding disc afterimages), draws
it with a white glint at the hand, then stamps or slams twice, each time kicking a grey dust ring off the floor.

Category: **cutscene** (scripted camera + animation-synced VFX cues).

Args: `p.model` (the boss character), `p.Animation` (the *camera rig's* animation), `p.Looped` (optional
override), `p.text` (title passed to the cutscene UI).

## 2. Timeline

All cue times are hard-coded to match keyframes of the boss animation, which is played elsewhere. Times are
cumulative waits: 2.333, +0.85, +1.367, +1.917.

| t (s) | What fires | Values |
|---|---|---|
| 0.000 | Camera rig cloned and pivoted onto the boss | boss pivot, 3 studs down, turned 180 degrees about Y |
| 0.000 | Cutscene audio, non-positional | id 100546549431874, volume 1, parented to workspace |
| 0.000 | Weapon hidden | every part of `WeaponModel` set to transparency 1, original value remembered |
| 0.000 | Invisible carrier part welded to the left grip | offset (-0.63, 0.35, 0) with a 90 degree re-orientation; massless, no collision; destroyed at 7 s |
| 0.000 | Rig animation played with 0 fade; camera set Scriptable | camera copies the rig's camera part every render frame; rig re-pivoted to the boss every frame |
| 0.000 | Cutscene UI on | letterbox + `p.text` |
| 2.333 | Weapon shown again | each part back to its remembered transparency |
| 2.333 | Blade-spin mesh, fired 3 times | at 2.333, 2.418, 2.503 (every 0.085 s inside a 0.25 s window); each lives 0.3 s |
| 3.183 | Unsheathe glint burst at the hand area | ~33 emitters, 1-5 particles each; delays 0, 0.07, 0.10, 0.15 s |
| 3.183 | Continuous star glint attached to the carrier part | Rate 25 /s, stopped at 3.933 (0.75 s) |
| 3.183 | Wind beams on the rig switched on and off in the same frame | net effect: nothing (bug, see flaws) |
| 4.550 | Slam dust #1 | at the root, 0.5 studs lower; ~45 emitters; 3 of them delayed 0.12 s |
| 6.467 | Slam dust #2 | identical clone |
| anim end | Camera restored | type Custom, FOV forced to 70, per-frame connection dropped, UI ended, rig destroyed |
| 7.0-11.5 | Cleanup | carrier 7 s; blade-spin 7.3 s; unsheathe 8.2 s; slams 9.55 and 11.47 s (each 5 s after spawn) |

Total authored cue length: 6.47 s, dust visible to ~8.7 s. The real cutscene length is the rig animation's
length, which is not in the extract.

Why the weapon is hidden for 2.333 s: the model's weapon is replaced by the animation's own pose or is sheathed
until the spin starts (inferred); the reveal lands on the first blade-spin mesh so the pop-in is covered by VFX.

## 3. Camera, screen and lighting

### Animated camera rig

The rig is a small model with a root part, a `camera` part on a Motor6D (3 studs above the root), an
AnimationController, two letterbox bar meshes, wind beams and leaf meshes, all jointed to the camera part.

| Element | Numbers | Why |
|---|---|---|
| Rig placement | boss pivot x (0, -3, 0) x 180 degree yaw, re-applied every render frame | The rig root sits on the floor under the boss and faces him; the 3-stud Motor6D lift puts the neutral camera back at chest height. Re-pivoting each frame keeps the shot glued to the boss if he moves or is on a moving platform. |
| Camera drive | camera type Scriptable; camera CFrame = rig camera part CFrame on RenderStepped | The shot is authored in an animation editor, not in code: cuts, dollies and handheld wobble are keyframes. Code never contains a camera CFrame. |
| Animation fade | 0 s in, 0 s out | A blend on a camera would show as a swoop from the rig's rest pose. |
| Letterbox bars | two 3.2 x 0.4 x 0.2 black Neon meshes jointed 0.65 studs above/below and 0.9 studs in front of the camera | Bars that live in the rig can be animated in and out with the same keyframes as the camera. Template transparency is 1; how they are shown is in the UI/dispatcher code (see Gaps). |
| Wind beams | 2 pairs across the lens, 1.0-1.06 studs in front, 12 studs long, widths 0.8-8, scrolling 0.56-1.25, 50 segments | Screen-space speed lines without a ScreenGui: a beam parked in front of the camera. |
| Leaves | 3 mesh pairs (1.9 x 0.5 x 5 studs, alpha-mapped) on their own Motor6Ds | Foreground props that cross the lens during the animation for depth. |
| Restore | camera Custom, FOV 70 | FOV is forced to 70 because the rig animation or other effects may have changed it. Hard-coding 70 ignores a player's custom FOV setting. |

No shake, no flash, no lights: the cutscene relies on the authored camera move and sound. That restraint fits an
intro: nothing has hit anything yet.

## 4. Mesh VFX

### Blade spin disc (the only mesh layer)

| Property | Start | End |
|---|---|---|
| Mesh | 117822161592368 (flat ring/disc), no texture | same |
| Material / colour | Neon, #ebebeb | same |
| Size | 2.84 x 1.79 x 2.84 | 6.08 x 0.46 x 6.08 |
| Position (root space) | 1 stud forward, 1 stud to the left, 0.63 below the root | same point |
| Rotation | tilted roughly 56 degrees off horizontal | mirrored tilt (the listed Euler angles flip sign): about half a turn about the disc's own axis plus a tilt change |
| Transparency | 0.85 | 1 |
| Duration / easing | 0.3 s, Cubic Out | |

Fired three times 0.085 s apart, so up to three discs overlap (each lives 0.3 s).

Why these choices:

- **Size**: diameter grows 2.14x while thickness drops to 26%. The disc starts as a chunky hub at the hand and
  ends as a thin 6-stud plate: the swept area of a spinning sword, flattening as it "speeds up".
- **Rotation**: start and end orientations differ so the tween itself rotates the mesh: motion comes from the
  tween, no per-frame code.
- **Position**: offset to the hand side and slightly below the root, where the blade is being twirled; it does
  not follow the hand (0.3 s is short enough that drift is invisible).
- **Transparency 0.85 -> 1**: a Neon mesh at 0.85 is a ghost. Three overlapping ghosts read as motion blur;
  one opaque disc would read as a solid object.
- **Cubic Out**: 70% of the growth happens in the first 0.1 s, so each disc snaps open then lingers.
- **Cadence 0.085 s** (about 5 frames) inside a 0.25 s window: roughly one disc per blade revolution (inferred).

## 5. Particle stack

Everything is greyscale (#535353 to #e6e6e6) because the boss's theme is steel and wind, and neutral dust works
on any map. Emit counts are tiny: most emitters fire exactly 1 particle. The look comes from ~45 *different*
textures, not from particle count.

### 5a. Slam dust (fired twice), 4 studs in front of the root, at floor level

| Role | Emitters | Texture ids | Count | Life (s) | Size (studs) | Key settings | Why |
|---|---|---|---|---|---|---|---|
| Ground rings | `shockwave` x4 | 106217475479092, 123667589944968 | 1 each | 0.24-0.95 | 0 -> 11-16.5 | VelocityPerpendicular (lies on the floor), LightEmission 1 and one at -0.5 / -3 | bright ring plus a dark twin: visible on light and dark floors |
| Wind swirls | `wind` x12, `swirls`, `slashwind`, `travelingwind`, `skw`, `shocks`, `spiked` | 131121980015337, 72044701323550, 123202167367389, 86412025622401, 128779539270950, 74174863626781, 130169879143278, 109440284900004, 10859315454, 16892233716, 126415992922420, 100450803255897 | 1-4 | 0.12-1.9 | 0 -> 3.5-16 | floor-oriented, RotSpeed up to +-420 (one 338-1049), transparency starts 0.8-1.0 | spinning low-opacity ground wind; each texture appears once so no two rings match |
| Delayed echo | 3 `wind` | same as above | 1 each | 0.3-1.3 | 0 -> 6-9.3 (60% of the first set) | EmitDelay 0.12 | a smaller second ripple 0.12 s later: the dust "settles" |
| Smoke puffs | 6 unnamed + `Fading Smoke Hole` + 2 `smoke` | 84248727325765, 87816341631404, 80407985487256, 90853144038509, 127341721930623, 90481773210395, 18326864825, 91230378159183, 102567538643487 | 1-2 | 0.39-1.57 (TimeScale 0.5-0.7) | 0 -> 4-14 | speed 4-58, drag 2.4-6.7, spread 360, start transparency 0.5-0.9 | one puff per texture thrown radially, braked hard by drag |
| Dust specks | `s2`, `s3`, 2 unnamed | 72939281433366, 133861825046365 | 16, 7, 14, 6 | 0.15-1.85 | 1-4.3 | speed 18-53, drag 4.7-6.2 | the only layers with real counts: the grain |
| Rocks | `rock`, `rocksnspecs`, `rockspeckies`, `roickies` | 74525657508213, 84134303851807, 117426125902934 | 5, 16, 13, 30 | 0.27-2.2 | 0.05-3.8 | gravity -3.7 to -27, speed 7-74, spread 25-65 | debris with gravity gives the slam weight; small sizes (0.05-1.4) keep it from looking like boulders |

The three rock emitters carry ground-colour attributes (`UseGroundColor`, `GroundColor`, `GrassColor` =
(0.67, 0.54, 0.45), `MaterialIgnore = Glass`, `Material_Blacklist = Water`): the shared emit path can tint debris
to the floor under the effect and skip glass or water. That is the single most reusable idea in this module:
debris that matches the floor it came from.

Typical ring curve: transparency 1 -> 0 at 7% -> 0.51 at 18% -> 0.86 at 35% -> 1. The ring is fully visible for
about 5% of its life: a flash of a ring, then a long faint tail.

### 5b. Unsheathe glint, 2 studs in front of the root, 0.6 above

| Role | Emitters | Texture ids | Count | Life (s) | Size | Notes |
|---|---|---|---|---|---|---|
| Star / cross | `Star`, `Rainbow`, `flare` | 112336978601260, 73452279854915, 75291700184033 | 1-2 | 0.17-0.42 | 0 -> 5.8 -> 0 / 0 -> 3-4 | RotSpeed 225 and -331: the glint rotates as it opens and closes |
| Rings | `RING` x5, `circle2` x3, `Circle2` | 131811029570995, 126982940951474, 118472799477300, 12099390065, 7185003058, 86530048445971, 107620808130817, 16877839414 | 1-3 | 0.13-0.7 | 0 -> 1.3-3.5 | Brightness 10-25; transparency hits 0.75-0.94 by 7-15% of life: a 1-2 frame ring |
| Shrinking flares | `2` x4 | 125086710725926, 130395220843022, 96753220091910 | 1 | 0.08-0.24 | 5.4 -> 1.1, 4.5 -> 0.9 | start big and collapse: light pinching to a point |
| Glow | `glow` x2, `Blurred Flare`, `iMpshock` x2 | 1075864321, 105427977618886, 84853368882512, 102252812451827 | 1 | 0.1-0.37 | 0 -> 2.3-3.5 | soft bloom under the star |
| Late glare | `1`, `GlowGlare`, `OuterHighlight`, `InnerGlare`, `RingLines` | 13376730002, 15878619597, 85917171893376, 15501999565, 108523870700360 | 1-5 | 0.15-0.6 | 1.9-3.7 | EmitDelay 0.07-0.15; transparency 0.9+ | a faint second pulse after the main glint |
| Held sparkle (on the hand) | `Star1` | 1053548563 | Rate 25 for 0.75 s | 0.35 | 0 -> 3.8 at 5% -> 0.3 | VelocityParallel + Squash to 64: stretched into a needle; RotSpeed 425-485 |

Everything in the glint is <= 5.8 studs and <= 0.7 s. A sword draw is a small, sharp event; scale and duration
match it. Almost all layers are `LockedToPart` so the glint stays a tight cluster.

## 6. Beams, sound, scripting

- **Beams**: only the lens wind beams on the rig (section 3). In this module they never show.
- **Sound**: one pre-mixed cutscene track (100546549431874) started at t = 0 and parented to workspace so it is
  not positional. All foley is baked into that one file, which guarantees sync with the animation and costs one
  sound instance. No per-cue sounds.
- **Follow / lock**: the rig follows the boss every frame; the held sparkle follows the hand through a weld
  (carrier part welded to the grip, sparkle part welded to the carrier); the three burst models are placed once at
  the root CFrame.
- **Cue scheduling**: one coroutine with cumulative waits. Simple, but drifts with frame time and cannot be
  skipped or cancelled.

### Reusable technique: animation-driven camera rig with marker cues

Better than the original's hard-coded waits: fire VFX from animation marker events, so retiming the animation
retimes the effects.

```luau
--!strict
local RunService = game:GetService("RunService")

type CueMap = { [string]: () -> () }

-- rig: Model with PrimaryPart, an AnimationController/Animator and a part named "camera".
local function playRigCutscene(rig: Model, subject: Model, offset: CFrame, animation: Animation, cues: CueMap)
	local camera = workspace.CurrentCamera
	local previousType, previousFov = camera.CameraType, camera.FieldOfView
	local cameraPart = rig:FindFirstChild("camera") :: BasePart
	local animator = rig:FindFirstChildWhichIsA("Animator", true) :: Animator

	rig:PivotTo(subject:GetPivot() * offset)
	rig.Parent = workspace

	local track = animator:LoadAnimation(animation)
	for markerName, callback in cues do
		track:GetMarkerReachedSignal(markerName):Connect(callback)
	end

	camera.CameraType = Enum.CameraType.Scriptable
	local follow = RunService.RenderStepped:Connect(function()
		rig:PivotTo(subject:GetPivot() * offset) -- keep the shot glued to a moving subject
		camera.CFrame = cameraPart.CFrame
	end)

	local finished = false
	local function finish()
		if finished then
			return
		end
		finished = true
		follow:Disconnect()
		camera.CameraType = previousType
		camera.FieldOfView = previousFov -- restore what the player had, not a constant
		rig:Destroy()
	end
	track.Stopped:Connect(finish)
	subject.Destroying:Connect(finish) -- never leave the player stuck in Scriptable
	track:Play(0)
end
```

### Reusable technique: ghost-mesh afterimages

Fire the same Start -> End mesh tween several times at a fixed cadence while an action lasts:
`interval = 0.085`, `window = 0.25`, mesh at 0.85 transparency, 0.3 s life. Keep `life >= 3 x interval` so
at least three ghosts overlap.

## 7. Why it works / what to steal

1. **Author camera moves as an animation on a rig**, copy the rig's camera part to the real camera each render
   frame, and re-pivot the rig to the subject each frame.
2. **Put lens-space extras on the rig** (bars, wind beams, foreground leaves) so they are keyed with the camera.
3. **Play camera animation with 0 fade.**
4. **One pre-mixed audio track for a fixed-length cutscene**; non-positional.
5. **Hide a prop until its VFX cue** and reveal it on the same frame as a mesh or flash.
6. **Motion blur from ghosts**: Neon mesh, 0.85 -> 1 transparency, 0.3 s, Cubic Out, 3 copies 0.085 s apart,
   diameter x2.1, thickness x0.26.
7. **Scale effects to the action**: sword glint <= 6 studs and <= 0.7 s; foot slam 10-16 studs and <= 2 s.
8. **Variety over count**: 1 particle from each of 40 textures looks richer than 40 particles of one.
9. **Tint debris from the ground** and skip glass/water.
10. **Echo ripple**: repeat 2-3 ring emitters at 60% size, 0.12 s late.
11. **No shake or flash in an intro**: save them for hits.

### Flaws / anti-patterns

- Cues are fixed waits (2.333, 0.85, 1.367, 1.917) instead of animation markers: any animation edit breaks sync.
- The rig's wind beams are enabled and disabled in the same frame with no yield between: they never render.
- The "restore" camera CFrame is captured *after* the camera was already moved to the rig, so it restores the
  first cutscene frame, not the player's view (harmless only because Custom mode retakes control).
- FOV restored to a constant 70.
- If the boss model is destroyed mid-cutscene the per-frame callback errors and the camera stays Scriptable; the
  cue coroutine also keeps running and indexes a dead model.
- Slam dust is ~45 emitters x 2 for an effect seen once; a third could go.
- No skip path and no check that the local player should see the cutscene (handled, if at all, by the caller).

## Gaps

- The rig animation and the boss animation are not in the extract: camera path, cut timing, FOV keys and the true
  cutscene length are unknown.
- How the letterbox meshes become visible, and what the cutscene UI call does with `p.text`, live in the UI module
  and were not read.
- Wind-beam attachment pairs and blade-disc Euler angles are taken from the dump; the exact tween rotation path
  between the two listed orientations was not reconstructed.
- `Offset = (0, 6.41, 0)` and other attributes on the blade-spin model belong to a mesh-emit plugin format; the
  simple Start/End tween path used here ignores most of them.
