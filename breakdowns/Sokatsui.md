# Sokatsui (new version) - charged blue energy beam

Companion file: `breakdowns/OLDSokatsui.md` (legacy version of the same ability). Section 9 compares them.

## 1. What the player sees

A spinning blue spoked wheel of lightning snaps into existence 4.5 studs in front of the caster, grows 1.5x while
it charges, collapses, and 0.2 s later a 65-stud neon blue cylinder wrapped in 56 scrolling beams and a muzzle
flash fires forward for about 0.65 s, then pinches shut. **Category: beam (charged, cancellable).**

Script: 274 lines. Instances: 377 (9 sounds, 1 mesh, 72 beams, 99+ emitters, 2 point lights).
`Fire(ctx, params)` receives `params.Character` and `params.ChargeTime` (seconds, called `C` below).

## 2. Timeline

`C` = ChargeTime passed by the server. Every stage is gated on the caster still having the status effect
`SokatsuiChargeActive`; if the status is gone the function returns and nothing else spawns.

| t (s from Fire) | What fires | Values |
|---|---|---|
| 0 | Subscribe to "status removed" for the caster | if the charge status is removed, every instance in the cancel list is destroyed |
| 0.2 | Status check, then `Click` sound at root position | snd 7147290635 |
| 0.2 | Clone `ChargeEffect` (0.7 stud invisible part) at root * (0,0,-4.5), unanchor, weld to root with C0 (0,0,-4.5) | all emitters force-disabled first, their original Enabled state stored in a table; lifetime 10 s; added to cancel list |
| 0.2 | `Summon1` + `Summon2` sounds parented to the part | snd 3059775245 vol 1, snd 5272307532 vol 0.65 |
| 0.2 | Burst `ChargeEffect.Summon` (15 emitters, EmitCount 0-20) | the "pop-in" flash, section 5 |
| 0.6 | Status check; restore stored Enabled states (wheel sparks start streaming) | 16 continuous emitters on the 8 wheel spokes |
| 0.6 | `Charging` loop sound on the part | snd 7438949078, vol 1.25, looped, reverb (decay 0.2, density 0.2, dry -3 dB) |
| 0.6 | Spin loop starts: weld C0 roll += 5 degrees every frame | about 300 deg/s at 60 fps (frame-rate dependent) |
| 0.6 | Shake at root | Intensity 10, Range 70, Duration C |
| 0.6 -> 0.6+C | Every Attachment except `Dust` tweens Position to 1.5x; PointLight Range 12 -> 18, Brightness 2 -> 1.5 | Sine InOut (dispatcher tween default), duration C |
| 0.6+C | Status check; disconnect cancel listener (past this point it cannot be cancelled) | |
| 0.6+C | Shake | Intensity 35, Range 40, Duration 0.25 |
| 0.6+C | `Disappear` sound at part position | snd 155518563 |
| 0.6+C -> 0.775+C | Wheel collapse: beams Width0/1 -> 0 and destroyed, emitters disabled, sound Volume -> 0, light Range/Brightness -> 0 | 0.175 s each |
| 0.7+C | Aim is sampled: root CFrame * (0,0,-5) | 0.1 s after collapse starts |
| 0.8+C | Clone `ChargeEffect2` (muzzle kit, 19 enabled emitters) at aim * (0,0,1) | lifetime 3.5 s |
| 0.8+C | Shake | Intensity 25, Range 80, Duration 1.0 |
| 0.8+C | Clone `Beam` model, pivot to aim | lifetime 7 s |
| 0.8+C -> 1.05+C | Mesh cylinder Size (0, 0, 12.84) -> (12.84, 12.84, 65.06) | 0.25 s, Sine InOut |
| 0.8+C -> 1.05+C | All 56 beams: width 0 -> authored width, Enabled = true; all 49 emitters Enabled = true | 0.25 s |
| 0.8+C | `Beam1`, `Beam2`, `Beam3` sounds at root position | snd 5822757014, 1146690130 (vol 0.75), 577577319 (vol 1) |
| 0.8+C -> 1.45+C | Hold: 5 x 0.1 s + 0.15 s | 0.65 s of full beam |
| 1.45+C | `Shrink` sound at beam pivot | snd 4244073571, PlaybackSpeed 1.5, vol 1.5 |
| 1.45+C -> 1.7+C | Mesh Size back to (0, 0, 12.84); beams width -> 0 then Enabled = false; emitters of beam and muzzle kit disabled; lights -> 0 | 0.25 s |
| ~2.0+C | Last particles die (longest beam-emitter lifetime 0.8 s, most under 0.4 s) | |
| 4.3+C / 7.8+C / 10.2 | Destroy muzzle kit / beam model / charge part | 3.5 s, 7 s, 10 s debris timers |

**Total visible length: about 1.7 s + C** (0.2 pre-delay, 0.4 summon, C charge, 0.2 collapse gap, 0.9 beam).

Why these gaps (inferred): 0.2 s pre-delay lines the summon up with the cast animation's hand pose; 0.4 s summon
gives the pop-in burst time to finish before continuous sparks start so the two do not smear together; the 0.2 s
dark gap between wheel collapse and beam is an anticipation frame (the brightest thing on screen goes out just
before the biggest thing appears); the beam is held only 0.65 s so it reads as a shot, not a channel.

## 3. Camera, screen and lighting

Shake calls go through the shared "shake at point" helper: it only plays for the local player when their
character is within `Range` studs of the point. Intensity maps to a camera-shaker magnitude of `Intensity * 0.05`
with roughness 9, fade-in 0.02 s, position influence 0.55 and rotation influence 0.18 per axis.

| When | Intensity | Range | Duration | Why |
|---|---|---|---|---|
| charge start | 10 (mag 0.5) | 70 | C | low rumble that lasts exactly as long as the charge: tension without hiding the wheel |
| charge end | 35 (mag 1.75) | 40 | 0.25 | short hard jolt on the collapse; small range because it is a "caster" cue |
| beam start | 25 (mag 1.25) | 80 | 1.0 | weaker than the jolt but longer and wider: covers the whole 0.9 s beam for everyone along its path |

No FOV, blur, colour correction or flash is used. Lighting is one PointLight on the charge part: colour #55aaff,
Range 12 -> 18 and Brightness 2 -> 1.5 during the charge (the pool of light widens while its peak drops, so the
ground glow grows without blowing out the character), then both -> 0 in 0.175 s. The beam itself has no light;
its brightness is all Neon material plus additive beams.

## 4. Mesh VFX

One mesh layer, the beam core.

| Property | Value |
|---|---|
| Mesh | 72586399956368 (cylinder-like beam body), no texture |
| Material / colour | Neon, #61a6c6 (desaturated light blue), Transparency 0 |
| Authored size | (12.84, 12.84, 65.06) |
| Start size | (0, 0, 12.84): zero thickness, 12.84 studs long |
| End size | authored size, 0.25 s, Sine InOut |
| Exit | back to (0, 0, 12.84) in 0.25 s (no transparency fade, it thins to nothing) |
| Position | Model pivot (invisible 1-stud `Primary` at the muzzle end) is placed 5 studs in front of the root; the mesh centre sits 31.7 studs ahead of the pivot so the body spans roughly 0 to 64 studs ahead of the muzzle |
| Rotation | long axis = model look direction; rolled 179 degrees (irrelevant for a round mesh) |

Why: a pale, low-saturation neon core is the "white-hot" centre; all the saturated blue comes from the additive
beams wrapped around it, so the silhouette reads as bright core + coloured sheath. Thickness goes 0 -> 12.84
rather than fading transparency because Neon parts fade poorly (they stay glowing until nearly invisible), while
a thickness tween reads as the beam "opening" and "pinching".

Note: the start length reuses the Y size (12.84) as the Z value. That looks like an authoring slip (the intent was
probably "keep Z, zero X and Y"), but the result is useful: the body also extends from 12.84 to 65 studs in
0.25 s, growing from its centre both ways. If you want a beam that grows from the muzzle, move the part while
sizing it (see snippet in section 8).

## 5. Particle stack

### 5a. Charge part, `Summon` attachment (burst once at t = 0.2)

15 emitters, all `LockedToPart`, `VelocityPerpendicular` facing back along the look axis (flat discs facing the
target), colour #5ba5ff, Speed about 0 (they are stamped sprites, not moving particles).

| Role | Texture | EmitCount | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| white-hot core flash | 114191544484506 | 1 | 0.1 | 10.6 -> 0 | Brightness 1200, LightEmission 1, transparency 1 -> 0 (pops in while shrinking: implosion read) |
| thin ring sliver | 127813332715264 | 2 | 0.025 | 3.9 | Brightness 200, one-frame glint, ZOffset 3.1 |
| star/spike | 13290155409 (4x4 flipbook) | 1 + 1 | 0-0.05 | 12 -> 0 and 6 -> 0 | Brightness 100 and a Brightness 0 dark twin under it |
| swirl sparks | 13321873235 (4x4) | 20 | 0.08-0.19 | 4.4 -> 0 | RotSpeed 600-4000, the "crackle" |
| impact flipbook | 113033284414670 (4x4 one-shot) | 1.5 + 1.5 | 0.122 | 7.9 and 9.5 | LightEmission -1 (dark variant for contrast), Brightness 20 and 2 |
| soft glow | 75817968753077 | 1 | 0.338 | 0 -> 20 | Brightness 0.3, the longest layer: residue |
| ring flashes | 17305848103, 9589780927, 121097639837191 | 1, 3, 1 | 0.05-0.115 | 5-11 -> 0 | one with LightEmission -10 (hard dark ring) |
| background glows | 1847258023, 110172028403181, 118981546443022 | 0 | 0.15 | 13-35 | EmitCount 0: authored but silent in the burst |

Why: nearly every layer lives 0.025-0.2 s. The summon is a 6-12 frame flash: one extreme-brightness core, one or
two dark (negative LightEmission) twins so the flash has an outline on bright maps, and 20 fast-spinning sparks
for texture. EmitCount 1-3 on the flat layers because stacked additive discs just clip to white.

### 5b. Charge part, wheel spokes (stream for the whole charge)

`Wheel` attachment has 8 child attachments at radius 4.69 (45 degree spacing, alternately named `1` and `2`), each
with a `Sparks` attachment holding two enabled emitters:

| Emitter | Texture | Rate | Lifetime | Speed | Size | Colour | Notes |
|---|---|---|---|---|---|---|---|
| Deflect | 77495526140693 | 15 | 0.1 | 0-75, Drag 15 | 5 -> 0 | #4284ff, Brightness 5, LE 1 | VelocityParallel, Squash 0 -> 3 (stretches into a streak), SpreadAngle (20,15), transparency hidden until 30 % then 0.2 |
| DeflectBlack | 87104825074461 | 25 | 0.1 | 0-113, Drag 12 | 3.8 -> 0 | white, Brightness 0.1 | TimeScale 0.5, same curve; faint under-layer |

Because the spokes are moved outward 1.5x by the tween, the spark ring radius grows 4.69 -> 7.04 during the
charge. Growth of the emitter positions, not of particle size, is what sells "power building".

### 5c. Muzzle kit `ChargeEffect2` (stream for 0.65 s during the beam)

The same 15 summon emitters plus 4 more (19 total), but authored `Enabled` so they run at their Rate (4-200 per
second, default 20) while the beam is on, then get disabled at shrink time. Extra layers: a big soft glow
(tex 14447188478, size 19 -> 25, Rate 33), a 4x4 flipbook burst (tex 16694060721, size 18 -> 0, Rate 24.5), a
streak fan (tex 1075864321, 0 -> 24, Rate 200, TimeScale 0.25). Reusing the summon kit for the muzzle keeps one
visual language for "this ability's flash".

### 5d. Beam model emitters (49, all enabled for the beam hold)

All were authored with burst attributes (`EmitCount`, `EmitDelay`, `EmitDuration = 0.7`), but this script
ignores them and simply sets `Enabled = true`, so each runs at its `Rate` for about 0.65 s.

| Role | Where | Texture(s) | Rate | Lifetime | Size | Key properties |
|---|---|---|---|---|---|---|
| streak lines along the body | mesh part | 86699166168613, 18465146997 | 10-15 | 0.04-0.085 | 10-27 -> 4-10 | Squash 0 -> 2.4-3.7, Drag 14-21, LE 1, #3888ff |
| lightning arcs | mesh part | 16210396279, 15948630725, 15948635700 (4x4 one-shot) | 20-25 | 0.1-0.4 | 5.2-10.4 | Speed 65-130, SpreadAngle 360, VelocityParallel, Brightness 5-15 |
| lightning ring | mesh part | 12848554034 | 22 | 0.1-0.2 | 13.7 | VelocityPerpendicular, locked, Brightness 15 |
| dash/shock sprites | mesh part | 13778319879, 13528080351 | 89-177 | 0.015-0.1 | 0 -> 4-18 -> 0 | Disc shape, LightEmission -4 to -10 (dark cut-outs), Brightness 20 |
| forward spark cone | mesh part | 17062454177, 17450657969 | 36 | 0.065-0.31 | spiky 0-12 | Speed 147-734, Spread 60, Drag 31-46 |
| muzzle glow discs | `Start` attachment (muzzle end) | 77024587778878 | 10.8 | 0.335 | 0 -> 41 and 0 -> 52 | Brightness 0.4, transparency 0.9 -> 0.62 -> 1 (very faint, very big) |
| muzzle shock waves | `Start` | 72104568878410 | 8-30 | 0.08-0.21 | 0 -> 28-37 | one dark #2c2c2c, one light #73d6ff, TimeScale 0.4 |
| muzzle side jets (4, one per side) | `Start` | 82444847387520 | 26 | 0.1-0.28 | 0 -> 6.8 -> 0 | Acceleration +-1229 on X or Z plus 314 up, Speed 18-235, LE -0.5 |
| far-end impact fan | attachment 31 studs past centre | 14677140208, 16010204912, 123090411781050 | 80 | 0.07-0.14 | 1-5.8 | Acceleration 2600-2770 on Y (local), colour sequence alternating #3e80c3 / #0b1e2f |
| far-end flipbook bursts | same | 15884425014, 14522579307, 18562662708, 12900945158 | 10-250 | 0.005-0.14 | 0 -> 6.5-16 | RotSpeed up to 5000 |
| wind rings | far end and mid | 138066417551570 | 11.7 | 0.171 | 0 -> 6.9 and 0 -> 21.7 | TimeScale 0.2, LE 1, Brightness 0.2 |
| travelling rings | far small part | 10558425570 (blue + white), 10269309720 | 65, 65, 4.2 | 0.4-0.8 | 0 -> 22 | Speed 40-75 backwards, transparency never below 0.856 |
| body sparks/specks | far small part | 8970920735 | 75-100 | 0.28-0.65 | 0 -> 3-6.5 | Acceleration 221 along the beam, Spread 0-180 |
| aura sheet | mid attachment | 73068559367612 (8x8) | 15 | 0.071 | 35.3 | Brightness 0.1, transparency 0.4 |
| muzzle inflow | muzzle small part | 7451697448, 4510290214 | 300 | 0.3-0.56 | 0 -> 6.8 -> 0, 0 -> 1.15 | Acceleration 332-710, Spread 160-360 |

Recurring choices and why:
- **Lifetime 0.015-0.3 s with Rate 10-300**: a beam is a continuous event, so each sprite is a single flicker
  frame; high rate plus tiny lifetime gives a boiling surface instead of drifting particles.
- **Negative LightEmission twins** (-0.5 to -10) at Brightness 10-20: dark cut-outs layered under additive
  sprites keep contrast inside an all-blue, all-bright effect.
- **Striped ColorSequence** (#3e80c3 / #0b1e2f alternating 7 times) on far-end sprites: the particle flickers
  light/dark over its life, a cheap strobe.
- **Squash > 0 on VelocityParallel sprites**: stretches them along the travel axis so 10 particles read as lines.
- **ZOffset 1-5**: dash sprites 1, lines 2, lightning 3, sparks 4, core burst 5; ordered so thin bright details
  draw in front of big soft ones.

## 6. Beams and trails

**Charge wheel (16 beams):** each of the 8 spoke attachments connects to `Center` (rotated 90 degrees on X so the
curve tangent leaves the wheel plane). Two beams per spoke: a solid one (tex 94706740613946, #4696ff,
transparency 1 -> 0 -> 0 -> 0.85 -> 1) and a ghost (tex 97729793247322, #549eff, transparency 0.9). Both:
Width0 3, Width1 1, CurveSize0 10, 25 segments, FaceCamera, Brightness 5, LightEmission 1, TextureLength 0.5,
TextureSpeed 2. CurveSize0 10 on a 4.69 radius makes every spoke bow out into a petal; because all the endpoints
are attachments on one welded part, spinning the weld spins the whole flower for free.

**Beam sheath (56 beams in the `Beam` model):**

| Group | Count | Texture | Width | Curve | Colour / brightness | Scroll |
|---|---|---|---|---|---|---|
| outer sheath A | 8 | 1084969783 | 9.47 both ends | CurveSize0 -10.4, CurveSize1 6.2 | #1336ff, Brightness 4, LE 1 | TextureLength 2-5, TextureSpeed 3-9 (every beam different) |
| outer sheath B | 8 | 623219622 | 9.47 | -5.7 / 4.3 | same | TextureLength 3, TextureSpeed 5 |
| inner core | 8 | 1277456789 | 16.6 -> 14.2 | -9.5 / 6.2 | #297fff, Brightness 2.5 | TextureSpeed 2.7 |
| muzzle drag smoke | 4 | 10240434007, 105185967968678 | 0.76 -> 11.4 | CurveSize0 3.5, 30 segments | black-grey-grey-black, Brightness 0.2-0.3, transparency about 0.66 | TextureSpeed 3.2 / 6.4 |
| wind streaks | 28 | 85997434362152, 90032850541023, 75145936198301 | 5.3-11.4 -> 0 | CurveSize0 -6.3 to -8.4, 25 segments | light/dark striped blue, Brightness 8-15 | TextureSpeed -55 (fast, reversed) and 3 |

Sheath construction: two invisible parts 63 studs apart, each with 8 attachments on a ring (radius about 3.5-4.5
at the far end, 3-3.9 at the muzzle, each attachment rotated by its angle so the curve handles point outward).
Each beam joins matching ring points, so 8 flat ribbons form a tube. With CurveSize of opposite sign at the two
ends each ribbon bulges then necks, giving the tube a living profile. Different TextureSpeed per ribbon (3 to 9)
stops the tube reading as one scrolling texture. All have transparency 1 at both ends (0.035 and 0.9) so the tube
has soft caps.

No Trails are used.

## 7. Sound

| Sound | Id | When | Trick |
|---|---|---|---|
| Click | 7147290635 | 0.2 | dry UI-like tick marks the start |
| Summon1 / Summon2 | 3059775245 / 5272307532 (vol 0.65) | 0.2 | two layered one-shots, parented to the part so they follow the caster |
| Charging | 7438949078 (vol 1.25, looped) | 0.6 -> 0.6+C | short reverb (decay 0.2); Volume tweened to 0 over 0.175 s rather than stopped, no click |
| Disappear | 155518563 | 0.6+C | played at a world position (temporary attachment) because its part is about to vanish |
| Beam1/2/3 | 5822757014 / 1146690130 (0.75) / 577577319 | 0.8+C | three layers at once: body, crack, tail |
| Shrink | 4244073571 (speed 1.5, vol 1.5) | 1.45+C | pitched up 50 % so the close is snappier than the open |

## 8. Scripting technique

- **Status-gated stages.** The effect is a single delayed thread that re-checks the charge status before each
  stage (0.2, 0.6, 0.6+C). A separate listener destroys the charge part the moment the status is removed
  (stun/cancel). The listener is disconnected once the charge completes, so the committed beam can no longer be
  cancelled.
- **Store-and-restore Enabled.** Before parenting the clone, every emitter is switched off and its authored state
  remembered; after the 0.4 s summon burst the states are restored. This lets one template hold both burst-only
  emitters (authored disabled) and stream emitters (authored enabled) without the stream leaking into the pop-in.
- **Follow by weld, aim by snapshot.** The charge part is unanchored and welded to the root, so it follows the
  character with no per-frame code. The beam is anchored at a CFrame sampled once, 0.1 s before it appears: the
  caster can turn during the charge, but the beam does not sweep.
- **Spin by rewriting the weld C0** each frame (fixed 5 degrees per frame, so speed depends on frame rate; scale
  by delta time instead).
- **Grow by tweening attachment positions** (x1.5) instead of scaling a model: beams and emitters ride the
  attachments, so the entire wheel grows with one tween per attachment.
- **Reveal by width.** Beams are stored at full width, set to 0, enabled, and tweened back; exit is the reverse.
- No raycast is done (a RaycastParams object is created but unused), so the beam always draws its full 65 studs
  even through walls.

Fresh generic snippet: status-gated charge that follows the caster, then a snapshot-aimed beam revealed by width.

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

type Cancel = () -> ()

local function setEmitters(root: Instance, on: boolean)
	for _, d in root:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d.Enabled = on
		end
	end
end

-- Spin a welded effect part at a fixed angular speed, independent of frame rate.
local function spinWeld(weld: Weld, offset: CFrame, degPerSec: number): RBXScriptConnection
	local angle = 0
	return RunService.Heartbeat:Connect(function(dt)
		angle += math.rad(degPerSec) * dt
		weld.C0 = offset * CFrame.Angles(0, 0, angle)
	end)
end

-- Reveal or hide every Beam under root by tweening its widths.
local function tweenBeamWidths(root: Instance, show: boolean, seconds: number)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for _, d in root:GetDescendants() do
		if d:IsA("Beam") then
			local w0 = d:GetAttribute("FullWidth0") or d.Width0
			local w1 = d:GetAttribute("FullWidth1") or d.Width1
			d:SetAttribute("FullWidth0", w0)
			d:SetAttribute("FullWidth1", w1)
			if show then
				d.Width0, d.Width1 = 0, 0
				d.Enabled = true
			end
			TweenService:Create(d, info, {
				Width0 = if show then w0 else 0,
				Width1 = if show then w1 else 0,
			}):Play()
		end
	end
end

-- Grow a beam body from the muzzle: the near end stays fixed while length and thickness tween.
local function growFromMuzzle(body: BasePart, muzzle: CFrame, fullSize: Vector3, seconds: number)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
	body.Size = Vector3.new(0, 0, 0.5)
	body.CFrame = muzzle * CFrame.new(0, 0, -0.25)
	TweenService:Create(body, info, {
		Size = fullSize,
		CFrame = muzzle * CFrame.new(0, 0, -fullSize.Z / 2),
	}):Play()
end

local function playChargedBeam(root: BasePart, chargeTemplate: BasePart, beamTemplate: Model,
	chargeTime: number, isStillCharging: () -> boolean)

	local charge = chargeTemplate:Clone()
	charge.Anchored = false
	charge.CFrame = root.CFrame * CFrame.new(0, 0, -4.5)
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = root, charge, CFrame.new(0, 0, -4.5)
	weld.Parent = charge
	charge.Parent = workspace
	local spin = spinWeld(weld, CFrame.new(0, 0, -4.5), 300)

	task.wait(chargeTime)
	spin:Disconnect()
	if not isStillCharging() then
		charge:Destroy()
		return
	end
	tweenBeamWidths(charge, false, 0.175)
	setEmitters(charge, false)
	task.wait(0.1)
	local muzzle = root.CFrame * CFrame.new(0, 0, -5) -- snapshot: the beam will not follow turns
	task.wait(0.1)

	local beam = beamTemplate:Clone()
	beam:PivotTo(muzzle)
	beam.Parent = workspace
	tweenBeamWidths(beam, true, 0.25)
	setEmitters(beam, true)
	task.wait(0.65)
	tweenBeamWidths(beam, false, 0.25)
	setEmitters(beam, false)
	task.delay(2, function()
		beam:Destroy()
		charge:Destroy()
	end)
end
```

## 9. New vs legacy, point by point

| Point | Legacy (`OLDSokatsui`) | New (`Sokatsui`) | Why the new one is better |
|---|---|---|---|
| Beam body | Invisible neon block 57 x 4.5 x 4.25 plus an invisible cone mesh (10849341506) scaled on X; the visible body is 2 "wrap" beams 25 wide plus 3 camera-facing pulse beams (20-125 wide) | Visible neon mesh cylinder (72586399956368) 12.84 thick, 65 long, sized 0 -> full | A real mesh has volume from every angle. Camera-facing beams 50-125 wide are flat cards: they look right side-on and wrong end-on or from above |
| Sheath | 16 beams in two 8-point rings (outer width 6 -> 13, inner 5 -> 10), all TextureSpeed 5 | 56 beams: 24 in three 8-point rings with per-beam TextureSpeed 3-9 and opposite-sign curves, 28 tapered wind streaks, 4 smoke drags | More layers at different scroll speeds remove the "one texture sliding" look; tapered wind streaks add direction |
| Beam reveal | Pulse-beam endpoint BA0 slides to -28.5 studs in 0.3 s, an invisible cone grows on X; beams simply appear at full width; every non-muzzle emitter gets a blanket `Emit(2)` on top of its authored stream | Width 0 -> full on every beam in 0.25 s, mesh opens, all emitters switched on together | One consistent reveal (everything opens in the same 0.25 s). The blanket `Emit(2)` ignores each emitter's authored count, and beams popping in at full width have no attack |
| Beam length / origin | Centred 33.5 studs ahead, lowered 1 stud, 57 long | Pivot 5 studs ahead (at the wheel), 65 long | Pivot at the muzzle means the template is authored relative to where the caster's hands are, no magic 33.5 offset |
| Muzzle | `Start` attachment with 13 soft smoke/circle emitters (lifetime 0.2-2 s, sizes 13-32, "Miasma" at transparency 0.77-0.9) | Dedicated `ChargeEffect2` kit: 19 emitters, lifetime 0.025-0.34 s, Brightness up to 1200, flipbooks, dark twins | Short, sharp, high-contrast flash instead of long soft fog; fog hides the beam start and lingers after the shot |
| Summon burst | 6 emitters: circle, 2 shines, 12 bits, 2 outer rings (lifetime 0.2-1 s) | 15 emitters, mostly 0.025-0.2 s, one 1200-brightness core, flipbook impacts, negative-LightEmission rings | Faster and more layered; the old burst is 3 soft rings and some dots |
| Wheel sparks | per spoke: Bits (speed 0-120, life 0.25-0.5, gravity) + Deflect (size 10, speed 0-150) + disabled DeflectBlack; generic textures 7216848307 / 7216855914 | per spoke: Deflect (size 5, speed 0-75, tex 77495526140693) + faint DeflectBlack; no falling bits | Smaller, tighter sparks keep the wheel silhouette clean; falling bits blurred the ring |
| Wheel beams | 8 beams, tex 10017776684 | 16 beams: 8 solid + 8 ghost (transparency 0.9) with newer textures | Ghost copy gives a soft halo at no script cost |
| Spin | Dispatcher `Spin` on the `Wheel` attachment only, -1000 deg/s, delta-time scaled | Whole part spun by rewriting weld C0, 5 degrees per frame | Mixed: spinning the whole part also spins the summon/sparks, but the new loop is frame-rate dependent and slower (about 300 deg/s at 60 fps). Legacy spin maths is the more correct one |
| Lights | Charge PointLight plus 2 SurfaceLights (range 15, brightness 0.25) and a PointLight (range 16) on the beam | Charge PointLight only | Legacy lit the ground along the beam; the new version dropped it. This is the one place the old one does more |
| Ground dust | 2 `DustLeft` attachments beside the beam: dust Rate 500 with Acceleration -700, bits | none | Legacy assumed flat ground 4.95 studs below with no raycast, so dust floated in air on slopes; removing it is safer than faking it |
| End | Cone and beams shrink in 0.175 s, lights fade | Mesh and beams shrink in 0.25 s | Slightly longer pinch reads better at 12.8 thickness |
| Cancel list | Charge part and beam part are both in the cancel list (but the listener is already disconnected by then) | Only the charge part | Equivalent in practice |
| Cleanup | Beam part 3.5 s | Beam model 7 s, muzzle 3.5 s | Both generous; nothing lives past 0.8 s after shrink |
| Authoring data | plain emitters with `EmitCount` | emitters carry `EmitCount/EmitDelay/EmitDuration/TimeScale_*`, beams carry `EffectDuration/Width0_Start...` | The new asset was authored with the attribute-driven emit plugin (see `breakdowns/ForgeEmit.md`) and then driven by hand; the attributes are unused here |

Script-wise the two files are almost line-for-line the same; the upgrade is nearly all art. That is the lesson:
the timing skeleton (0.2 / 0.4 / C / 0.2 / 0.9) was already right, and quality came from replacing soft, long,
camera-facing layers with a volumetric core, many short high-contrast layers and streaming emitters.

## 10. Why it works / what to steal

- A complete anticipation -> gap -> release -> pinch arc, with the shake curve following it (10 long, 35 short,
  25 long).
- Growth during the charge is done by moving emitters and beam endpoints outward 1.5x, not by enlarging sprites.
- Pale core mesh + saturated additive sheath + dark cut-out sprites: three value levels inside one hue.
- One flash kit used twice (summon burst, muzzle stream).
- Everything rides attachments on one welded part, so following the caster costs nothing.

Flaws:
- Spin speed depends on frame rate.
- No raycast: the beam clips through walls at full length, and nothing happens at the far end beyond the fixed
  impact fan 63 studs out.
- The mesh start size mixes up Y and Z (works by accident).
- Authored `EmitCount`/`EmitDelay`/`EmitDuration` and beam `EffectDuration` attributes are ignored; BlueRing and
  WhiteRing were authored with a 0.2 s delay that never happens.
- No light on the beam.
- An unused `OldChargeEffect` template (the legacy wheel) is still shipped inside the module.

## 11. Rules

1. Gate every stage of a charged ability on the server-owned status; destroy the charge visuals from a
   status-removed listener, and disconnect that listener when the release is committed.
2. Weld charge visuals to the root; snapshot the aim CFrame once for the release.
3. Leave a 0.15-0.25 s dark gap between the charge collapsing and the release.
4. Shake three times: low for the whole charge (10), hard and short at commit (35 for 0.25 s), medium and long
   for the release (25 for 1 s), with the widest range on the release.
5. Give a beam a real mesh core in a pale tint of the hue; put saturation in additive beams around it.
6. Build a beam sheath from 8 ribbons between two attachment rings; vary TextureSpeed per ribbon and fade both
   ends.
7. Reveal and hide beams by width (0.25 s) and neon meshes by thickness, not transparency.
8. During a held beam use streaming emitters with lifetime under 0.3 s; do not rely on one burst.
9. Pair bright additive sprites with negative-LightEmission twins.
10. Grow a charge by tweening attachment positions outward.

## 12. Anti-patterns seen

- Per-frame fixed-angle spin without delta time.
- Leaving a dead legacy template (`OldChargeEffect`, 60 instances) in the shipped module.
- Authoring burst attributes on emitters that the script then drives a different way.
- Fixed-length beam with no obstruction test.

## Gaps

- The cast animation and the server-side hitbox timing are not in the extract; the reasons given for 0.2 / 0.4 s
  offsets are inferred.
- The exact shape of mesh 72586399956368 cannot be seen from data (described as a cylinder from its 1:1:5 size).
