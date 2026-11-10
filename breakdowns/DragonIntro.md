# DragonIntro

## 1. What the player sees

A boss entrance, 17 s long. A storm cloud with red lightning opens in the sky, lightning streaks converge in front
of it, the dragon fades in out of a 160-stud smoke mass and dives with curved wind sheets wrapped round its body,
scrapes a claw along the ground, lands in a dust blast, then roars with black speed lines filling the screen.

Category: **cutscene / boss intro (animation-synced VFX track, camera-attached screen effects)**.

Script: 177 lines, 8 parallel timed tracks. Assets used: portal (13 looping emitters), head smoke rig (30 looping),
bezier lightning orb (4 trails), flight rig (10 beams + 3 emitters), camera rig (4 beams + 7 emitters), claw sparks
(12), landing (58 burst), roar (19 + 8 looping). No mesh parts, no lights, no post-effects. A `ScreenEffects` part
(9 emitters + decal) sits in the module but is never referenced (dead asset).

## 2. Timeline

Args: `p.Model` (the dragon; needs `HumanoidRootPart` with a bone root `RootPart`, a `HeadBox` part, and bones
`DEF-headBottom`, `DEF-spine > DEF-spine.001 > DEF-spine.002`, and the left leg chain down to `DEF-toe.L`),
`p.ClientEffects` (dispatcher, used for generic property tweens).

Every track is scheduled from t = 0 with its own delay; the function returns immediately. The odd numbers (7.167,
7.75, 3.47) are animation keyframe times.

| t (s) | Track | What fires | Values |
|---|---|---|---|
| 0.0 | body | Every visible part of the dragon set to Transparency 1 (original values saved) | the model is already in place and animating, just invisible |
| 0.0 | sound | One intro sound, parented to workspace (not positional) | shared asset `DragonIntroSFX`; one baked track for the whole 17 s |
| 1.6 | portal | Storm portal cloned at the root's CFrame; looping | clouds 14-98 studs, red lightning; emitters off at 3.6; destroyed at 11.6 |
| 2.6 | head smoke | Smoke rig rigid-constrained to the head-bottom bone; looping | smoke puffs 65 -> 162 studs; off at 6.0; destroyed at 16 |
| 2.6-5.9 | lightning orbs | 12 orbs, one every 0.3 s | start in a +-120 stud cube round the head, fly to a point 140 studs in front of the head, 0.21 s each |
| 2.8 | camera | Camera rig created, glued to the camera every render frame; 4 wind beams fade in | beam transparency 1 -> 0.55 over 1 s |
| 4.8 | body | All parts tween back to their saved transparency | 2.5 s (default Quad Out): fully visible at 7.3 |
| 4.8 | flight | Flight rig rigid-constrained to the 3rd spine bone; looping | curved wind sheets up to 124 studs wide; off at 6.0; destroyed at 10 |
| 6.5 | camera | Wind beams fade out over 1 s; radial line burst + 2 wind overlays | each has EmitDuration 1.75 (until 8.25) |
| 7.167 | claw | Spark rig parented to the left toe bone, emitted | EmitDuration 1.0 on most emitters (until 8.17) |
| 7.75 | land | Landing burst at ground under a point 10 studs to the root's right (raycast 25 studs down) | 58 emitters, one shot; destroyed at 11.75 |
| 9.97 | camera | 3 speed-line emitters + roar lines | EmitDuration 6 (until 15.97) |
| 10.0 | roar | Roar rig welded to `HeadBox` (looping) + ground blast attachment under the root (looping) | 7.05 s; off at 17.05; destroyed at 22.05 |
| 19.97 | camera | Camera rig scheduled for destroy (+4 s), follow connection dropped | |

Structure: 1.6 s empty (sound only) -> 3.2 s sky build-up -> 2.5 s reveal during the dive -> 0.6 s claw scrape ->
landing hit at 7.75 -> 2.2 s settle -> 7 s roar. The longest single beat is the roar at 41 % of the total.

## 3. Camera, screen and lighting

This module moves no camera and adds no shake, blur, colour correction or light. The cutscene camera and any shake
are driven elsewhere (inferred: the animation/cutscene system). What it does do is **attach world-space VFX to the
camera** so they behave like a screen overlay:

| Effect | Numbers | Why |
|---|---|---|
| Flight wind (2.8-7.5 s) | 4 Beams on attachments 6 studs left and right of a point 1.4 studs in front of the camera; widths 0.8-8 studs, scroll speeds 1.1-2.5, Brightness 0-0.01 (dark), grey `#a6a6a6`; faded to transparency 0.55 over 1 s and back over 1 s | Dark streaks crossing the lens during the dive say "moving fast through cloud". Kept at 55 % transparent so the dragon reveal behind them stays readable. A 1 s fade avoids a pop on a cutscene where nothing else cuts. |
| Dive impact lines (6.5-8.25 s) | radial black flipbook lines (tex 109939570909864, 4x4), size 10, life 0.05-0.1 s, speed 187, rate 100 /s, LightEmission -1.5; two full-view wind overlays (tex 14376604973) life 0.02 s at rate 125 /s | Starts 1.25 s before touchdown and ends 0.5 s after: the screen itself braces for the landing. Lifetimes of 1-6 frames at 100+ per second make a strobing texture, not individual particles. |
| Roar lines (9.97-15.97 s) | 3 emitters of tiny streaks (size 0.8-1.1 studs, life 0.05 s, rates 287-302-102 /s, drag 25) + radial black lines size 10 at 130 /s, speed 75 | Anime-style concentration lines for the whole roar. One layer is additive (LE 1), two are subtractive (LE -1 and -2) so the lines show over both dark and bright parts of the frame. |

Because the rig is a real Part moved to `Camera.CFrame` every RenderStepped, the particles are sized in studs at
1-10 studs from the lens: a 0.8-stud streak covers a few percent of the screen. All emitters are `LockedToPart`,
otherwise they would smear behind a moving camera.

## 4. Mesh VFX

None. Large shapes are Beams (flight sheets) and big flipbook particles (smoke up to 162 studs).

## 5. Particle stack

Palette: the dragon's identity colour is red-orange (`#ff4e18`, `#ff3f18`, `#ff2f0a`); everything else is neutral
grey smoke (`#313131`-`#dfdfdf`) or pure black. The roar is almost entirely black/grey: after 10 s of red, the
loss of colour is the contrast.

### 5a. Storm portal (1.6-3.6 s, looping)

| Emitter | Tex | Rate /s | Life | Size | Notes |
|---|---|---|---|---|---|
| cloud x5 | 92657622289676, 77425847538830, 94067556599145, 76717576309229 | 1-4.5 | 0.5-2 | 14 -> 24, 24 -> 40, 48 -> 80, 59 -> 98 | flat (VelocityPerpendicular), dark `#191919`-`#787878`, Brightness 0-0.1, fade in-out |
| Lightning x2 | 12939163871, 15306114459 (4x4) | 2.5 / 12.5 | 0.11-0.5 | 0 -> 22, 23 -> 67 | Brightness 100 and 10, locked |
| elec1 x2 | 124027613616091, 70680966702592 | 1.5 | 0.1-0.23 | 0 -> 84 (jumps at 50 % life) | size curve holds 0 then snaps to 84: the bolt appears fully formed for the last half of a 0.1-0.2 s life |
| speclighting x2, ez | 126278446906335, 99385265241559 | 7.5-17 | 0.01-0.12 | 8-29 | sub-frame flicker |

Low rates (1-17 /s) with large sizes: the portal is built from 10-20 live particles. The same cloud/lightning set
appears at the top of the lightning-strike module, so the boss's sky language is consistent across moves.

### 5b. Head smoke mass (2.6-6.0 s, looping, follows the head bone)

| Role | Emitter | Rate /s | Life | Size | Speed / drag | Why |
|---|---|---|---|---|---|---|
| Body | Smoke x2 (tex 122757370255193 4x4, 80665320442407 2x2) | 67 / 15 | 0.5-2.25 | 65 -> 162 | 32-200 / 6 | Grey `#5b5b5b`, Brightness 7, LE 0.35. The dragon is still transparent here (fades in from 4.8); the smoke is what the audience looks at, and it is bigger than the dragon so the reveal happens inside it. |
| Inner heat | Smoke (same tex, `#c53f12`) | 55 | 0.5-2.25 | 29 -> 73 | 15-90 | Orange copy at 45 % of the size, transparency from 0.68: glow from inside the cloud without a light. |
| Lightning | Lightning 1-3, tlest x2, la x2 | 12-50 | 0.05-0.8 | 15-51 | up to 666 / 12.5 | ZOffset 25 on the flipbooks pushes them in front of the 160-stud smoke; without it they would be buried. |
| Sparks | specs1-3, Spec, Specs x4 | 5-55 | 0.24-2 | 2.6-18 | 39-758 / 5-6 | upward accel +103 |
| Glow | Glow, Glow1 (9515524899) | 4 | 0.56 | 167 -> 174 | 0 | one huge soft quad behind everything |

Attachment method: a RigidConstraint from the rig's own attachment to the bone attachment. The rig is unanchored
and physically pinned to the bone, so it follows the animation with no per-frame script.

### 5c. Claw sparks (7.167-8.17 s, on the left toe bone)

| Emitter | Tex | Count + rate | Life | Size | Speed / accel | Notes |
|---|---|---|---|---|---|---|
| ForwardsSpark | 127186152406798 | 20 burst | 0.37-0.92 | 0.41 | 37-111, accel +150 on local Z | Brightness 150, locked: tiny, very bright grit thrown along the scrape direction |
| Spec x3, Spec26 | 127186152406798, 86908100590678, 18446116513, 16879806460 | 2-3 + 11-35 /s for 1 s | 0.04-1.4 | 1.8-17 | 9-592, gravity -117 to -279 | Brightness 43-155 |
| white | 92483239339858 (2x2) | 10 + 15 /s | 0.03-0.05 | 0 -> 13 | 4-63 | 2-frame white flashes at the contact |
| Fire | 13261053113 | 2 + 35 /s | 0.03 | 0 -> 19 | | `Ground_Only`, `Use_Ground_Color` |
| Smoke x3 | 81257121138315, 93524601510364 | 1 + 4-11 /s | 0.4-1.1 | 0 -> 30 | 71-111, gravity -30 to -81 | Brightness 0.3, LE -0.2: dull dust behind the sparks |

Sizes here are 0.4-30 studs while the landing uses 100-220. The scrape is a detail beat 0.58 s before the big hit,
kept small on purpose so the landing has somewhere to go.

### 5d. Landing burst (7.75 s, one shot, 58 emitters)

| Role | Examples (tex) | Count | Life | Size | Speed / drag |
|---|---|---|---|---|---|
| Impact frames | Impact165 x2 (7216853032; one white, one black) | 1 each | 0.05 | 0 -> 148 and 0 -> 221 | static; black copy is 1.5x the white one and sits just behind (ZOffset 0.9 vs 1) so the flash has a dark rim |
| Vertical spike | Impact (14524206203) | 1 | 0.09 | 194 -> 0 | speed 748 |
| Ground rings | Burst (138732243539803), shockwave x4 (134323380005873), rings (90529225584124, 127207110667427) | 1 each | 0.2-1.1 | 0 -> 97-133 | flat, grey, several with LE -1 |
| Radial dust | Smoke x8 (140112533856157, 99600387348429, 8527116276) | 3-4 each | 0.17-3.7 | 0 -> 16-59 | 171-428 / 6-11, gravity -28 to -121 |
| Chunks of dust | ParticleEmitter (133894362733937) | 7-10 | 0.34-1.1 | 14 -> 43 | 96-439, gravity up to -1283 |
| Wind sheets | wind, Wind, Windy | 2-6 | 0.1-1 | 0 -> 33-129 | up to 594 / 8.6 |
| Rising column | SmokeUpper (15415212938), up | 2-4 | 1.9-3.7 | 0 -> 45 | 0-77 / 1.3 |
| Scorch | C (93199376039040) | 4 | 2.9 | 59 constant | black, transparency 0.38 -> 1 |

Fully desaturated: no orange at all. The landing is weight, not magic. Speeds of 200-430 with drag 6-11 throw dust
35-60 studs in about 0.2 s and then leave it hanging for up to 3.7 s. Several dust emitters carry `GroundOnly` /
`UseGroundColor` attributes so they take the floor's colour.

### 5e. Roar (10.0-17.05 s, looping)

Mouth rig (welded to the head, offset 2.8 up / 5.5 forward, tilted 17 degrees):

| Role | Emitter | Rate /s | Life | Size | Look |
|---|---|---|---|---|---|
| Pressure rings | Shock x3 (16931546774) | 4-5 | 0.1-0.15 | 0 -> 54-61 | one grey additive, one LE -2 (dark, pink-tinted), one grey -> black: three rings on top of each other give a light ring with a dark edge |
| Black streaks | BlackLines / BlackLines2 (8747784536) | 25 / 125 | 0.2-0.4 | 5 -> 19 | speed 119-151, drag 15, black, locked |
| Black pulses | Erred, Roar, tshock (LE -3), Lines x2 (LE -15 and -1) | 15-55 | 0.03-0.1 | 0 -> 24-71 | 2-6 frame black shapes |
| Light pulses | 1 (12738486019), R1, B12 x2 | 1-5 | 0.05-0.74 | 0 -> 30-75 | white/grey |
| Cone wave | FeatherWave (126463197571813, 4x4) | 5 | 0.15 | 0.5 -> 74 | grey -> black, LE -1 |

Ground rig (attachment under the root, offset 20 forward / 21 down):

| Emitter | Tex | Rate /s | Life | Size | Speed / drag |
|---|---|---|---|---|---|
| Smoke x2 | 15612970009 | 50 each | 0.23-0.75 | 3 -> 47 | 407-973 / 13 |
| Wind | 15269685466 | 58.5 | 0.2-0.3 | 0 -> 276 | flat ring, dark grey |
| Wave x2 | 90694046887199, 84024682401632 | 25-35 | 0.05-0.07 | 0 -> 147 | 3-4 frame rings |
| Rocks | 14305019062 (4x4) | 32 | 0.37-0.47 | ~1.9 | 420-1064 / 21 |

Everything in the roar has a lifetime under 0.75 s and most under 0.2 s, at rates of 25-125 /s. That is a
continuous vibration: nothing lingers, so the effect stops within a quarter second of the emitters being disabled.

## 6. Beams, trails, sound, scripting

### Beams (flight rig, 4.8-6.0 s)

| Layer | Count | Tex | Width 0 -> 1 | Curve | Other |
|---|---|---|---|---|---|
| Wind sheets | 4 | 84381175292722 | 9.9 -> 124 | CurveSize0 +-37.2, CurveSize1 +-11.1 (each beam a different sign pair) | 150 segments, texture length 0.25, speed 2, transparency 0.575 -> 0.86 -> 1, Brightness 0.4, LE 1 |
| Body streaks | 4 | 17889817961, 17844829775, 9216333719 | 1.1-5.3 -> 9-43 | straight | grey `#4a4a4a`, FaceCamera, speeds 0.5-3 |
| Side ribbons | 2 | 18197259905, 17847580384 | 2.7 -> 21.8 | +10.6 / -10.6 | colour black -> white -> black, on two 56-stud arms angled +-30 degrees |

The four wide sheets start from the same base point with mirrored curve signs, so together they form a twisting
funnel 124 studs wide at the tail. Widths grow 8-12x from head to tail on every layer: a cone that points in the
travel direction. 150 segments are needed because curve 37 on a ~110-stud beam shows facets at the default 10.
Three ring/smoke emitters (rate 5-25, size up to 76, flat) add shock rings along the body.

### Trails (lightning orbs)

A 57-stud invisible part with 4 FaceCamera Trails between attachments 6 studs apart: tex 119227948372437,
105572389247986, 92895224628144, 75926023499967; lifetimes 0.4-0.5 s; colours `#ff191a`, `#ff8033`, `#ff657a`;
Brightness 2-12; static texture length 45-100. Moved along a quadratic bezier in 0.21 s with a +-80 stud bend.
The orbs' target is a fixed point captured when each orb spawns (140 studs ahead of the head), unlike the lazer
module where the target is re-read every frame.

### Sound

One sample for the entire sequence, parented to workspace so it is not spatial. Every VFX time is therefore
authored against that audio file and the animation; nothing is triggered by events.

### Scripting technique

- **Parallel timed tracks.** One `task.delay` per beat from a shared t = 0, each owning its clone and cleanup.
  A beat can be retimed by changing one number.
- **Hide, stage, reveal.** Save each part's transparency in a table, set to 1, tween back later. The model can be
  placed and animating before it is shown.
- **Bone attachment via RigidConstraint** for unanchored rigs (smoke, flight); **reparent an Attachment into the
  bone** for pure-emitter rigs (claw sparks); **Weld to a part** for the roar. Three ways, chosen by what the rig is.
- **Camera-locked rig** updated on RenderStepped, emitters LockedToPart.
- **Disable, wait, destroy** for every looping rig (4-10 s grace).
- **Ground snap**: raycast straight down up to 25 studs from an offset CFrame; keep the CFrame's rotation and
  replace only the height.

```lua
--!strict
-- Camera-locked VFX rig: world-space beams/emitters that behave like a screen overlay.
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local function attachToCamera(rigTemplate: BasePart, holdTime: number, fade: number): () -> ()
	local rig = rigTemplate:Clone()
	rig.Anchored = true
	rig.Parent = workspace:FindFirstChild("Debris") or workspace

	local beams: { Beam } = {}
	for _, d in rig:GetDescendants() do
		if d:IsA("Beam") then
			d.Enabled = true
			d.Transparency = NumberSequence.new(1)
			table.insert(beams, d)
		end
	end

	-- NumberSequence cannot be tweened directly; drive it from a NumberValue.
	local function fadeTo(target: number)
		local driver = Instance.new("NumberValue")
		driver.Value = if target < 1 then 1 else 0.55
		driver.Changed:Connect(function(v)
			for _, b in beams do b.Transparency = NumberSequence.new(v) end
		end)
		local tw = TweenService:Create(driver, TweenInfo.new(fade), { Value = target })
		tw.Completed:Once(function() driver:Destroy() end)
		tw:Play()
	end

	local conn = RunService.RenderStepped:Connect(function()
		rig.CFrame = workspace.CurrentCamera.CFrame
	end)

	fadeTo(0.55)
	task.delay(holdTime, fadeTo, 1)

	return function() -- call when the sequence ends
		conn:Disconnect()
		task.delay(4, rig.Destroy, rig)
	end
end
```

```lua
-- Hide a model, then fade it back in over `duration`.
local function stageReveal(model: Model, delayTime: number, duration: number)
	local saved: { [BasePart]: number } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			saved[d] = d.Transparency
			d.Transparency = 1
		end
	end
	task.delay(delayTime, function()
		for part, original in saved do
			if part.Parent then
				TweenService:Create(part, TweenInfo.new(duration), { Transparency = original }):Play()
			end
		end
	end)
end
```

## 7. Why it works / what to steal

1. **Sound first, picture second.** 1.6 s of audio before any VFX; then build sky -> body -> ground -> screen.
2. **Reveal inside something bigger than the subject.** Smoke puffs of 65-162 studs with an orange copy at 45 %
   scale inside; the 2.5 s body fade starts 2.2 s after the smoke, so the dragon is never seen popping in.
3. **Escalate particle size by beat**: claw scrape 0.4-30 studs, landing 100-220, roar ring 276. Keep the small
   beat small so the next one reads as bigger.
4. **Change the palette for the climax**: red lightning through the approach, zero colour on the landing, black
   and grey on the roar. Dark (LightEmission -1 to -15) layers next to additive ones so they read on any background.
5. **Vibration recipe for a sustained roar**: lifetimes 0.03-0.2 s, rates 25-125 /s, sizes 20-75 studs from the
   mouth, plus ground dust at speed 400-970 with drag 13.
6. **Screen overlays from world particles**: a part snapped to the camera each frame, LockedToPart emitters, sizes
   0.8-10 studs, lifetimes 0.02-0.1 s, rates 100-300 /s. Start the overlay 1.25 s before the impact it supports.
7. **Fade camera beams over 1 s to 0.55 transparency**, never to 0: the overlay must not hide the subject.
8. **Wind cones from beams**: width ratio 8-12x head to tail, mirrored CurveSize pairs (+-37 / +-11), 150 segments,
   start transparency above 0.5.
9. **Pin rigs to bones with RigidConstraint** so effects follow the animation without scripts.
10. **Put lightning in front of volumetric smoke with ZOffset 25**, not by making it brighter.
11. **One `task.delay` per beat, all from the same zero**, with cleanup owned by the beat.
12. **Reuse a sky motif across the boss's moves** (same cloud + lightning textures as its strike attack).

### Flaws / anti-patterns

- If the model is destroyed mid-intro, later tracks index missing bones and error; no guards. If the function is
  called and the dragon despawns before 4.8 s, the transparency restore never matters, but the camera rig still runs
  its RenderStepped connection for 17 s.
- The camera rig's RenderStepped connection is only disconnected at 19.97 s, 4 s after its last emitter stops.
- Beam fades go through the generic tween helper on a NumberSequence property (needs a custom interpolator);
  the wrapper is fine but it is created once per beam rather than once per rig.
- Loop count written as a fraction (12.67) relies on the numeric-for truncating; reads like a leftover from
  dividing a duration by an interval. State the count.
- Transparency restore uses only `Transparency`; decals, textures and surface GUIs on the model are not hidden
  and would be visible during the invisible phase (not checked whether the model has any).
- Everything is hard-timed to one animation + one sound. Any animation edit means retiming eight numbers by hand;
  animation events/markers would hold the sync automatically.
- No shake or light on the landing inside this module. If the cutscene system does not add one, the 221-stud impact
  frame lands with a static camera.
- Unused `ScreenEffects` asset ships with the module.

## Gaps

- The dragon animation, cutscene camera and the intro sound asset id (`SharedAssets.Sounds.DragonIntroSFX`) were
  not looked up; timing reasons tied to the animation are inferred.
- Whether shake/FOV/letterbox for this intro is fired by another module was not traced.
- The dispatcher's generic `Tween` handler for NumberSequence properties was not read; the description of the beam
  fade is taken from the arguments passed (duration 1 s, target transparency 0.55 then 1).
- Emitters were sampled (roughly half of the head-smoke and landing sets); counts and ranges above cover the
  sampled rows plus the rate list for all.
- The flight rig also has `A0`/`A1` and two `Ground` attachments whose beams were not mapped one-to-one to the
  attachment pairs.
