# OLDSokatsui (legacy version) - charged blue energy beam

Legacy counterpart of `breakdowns/Sokatsui.md`. The script is nearly identical; the art is the older style. Read
this file for what the old approach looked like and why it was replaced. The point-by-point comparison table is
in `breakdowns/Sokatsui.md` section 9.

## 1. What the player sees

A blue spoked wheel with falling spark bits appears in front of the caster and spins fast while growing 1.5x;
it collapses and a 57-stud beam made only of flat scrolling beam ribbons, soft smoke and ground dust fires for
about 0.65 s. **Category: beam (charged, cancellable).**

Script: 261 lines. Instances: 185 (9 sounds, 1 invisible cone mesh, 29 beams, about 70 emitters, 4 lights).
`Fire(ctx, params)`: `params.Character`, `params.ChargeTime` (`C`).

## 2. Timeline

Same skeleton as the new version; each stage re-checks the status `SokatsuiChargeActive`.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Listen for status removal: destroys everything in the cancel list | |
| 0.2 | `Click` sound; clone `ChargeEffect` at root * (0,0,-4.5), weld to root, emitters forced off (states saved), 10 s lifetime | |
| 0.2 | `Summon1`, `Summon2` sounds on the part; burst `Summon` attachment (6 emitters) | EmitCount 1, 1, 1, 12, 3, 3 |
| 0.6 | Restore emitter states (24 spoke emitters start streaming); `Charging` loop | |
| 0.6 | Dispatcher `Spin` on the `Wheel` attachment | Z = -1000 deg/s, delta-time scaled, runs until the attachment leaves the workspace |
| 0.6 | Shake | Intensity 10, Range 70, Duration C |
| 0.6 -> 0.6+C | Attachments (not `Dust`) Position x1.5; PointLight Range 12 -> 18, Brightness 2 -> 1.5 | duration C, Sine InOut |
| 0.6+C | Disconnect cancel listener; shake Intensity 35, Range 40, 0.25 s; `Disappear` sound | |
| 0.6+C -> 0.775+C | Wheel beams width -> 0 and destroyed, emitters off, sound volume -> 0, light -> 0 | 0.175 s |
| 0.7+C | Aim sampled: root * (0,0,-33.5) (the beam part's centre) | |
| 0.8+C | Shake Intensity 25, Range 80, 1.0 s | |
| 0.8+C | Clone `BeamEffect` part; X size set to 0; placed at aim, 1 stud lower, yawed -90 degrees; 3.5 s lifetime | part is invisible (Transparency 1) |
| 0.8+C -> 1.1+C | Attachment `BA0` Position -> (-28.5, 0, 0) (authored -36.1); `BA1` snapped to (0,0,0) first | 0.3 s |
| 0.8+C -> 1.1+C | `Cone` mesh Size + 6 on X | 0.3 s; the cone has Transparency 1, so nothing is seen |
| 0.8+C | Burst `Start` attachment (12 emitters, EmitCount 1-25); every other emitter in the part gets `Emit(2)` | enabled emitters also keep streaming at their Rate |
| 0.8+C | `Beam1/2/3` sounds at root | |
| 0.8+C -> 1.45+C | Hold 0.65 s (5 x 0.1 + 0.15) | |
| 1.45+C | `Shrink` sound (speed 1.5, vol 1.5) | |
| 1.45+C -> 1.625+C | Cone X -> 0 and destroyed; all beams width -> 0 and destroyed; emitters off; sounds -> 0; Point/SurfaceLights Range and Brightness -> 0 | 0.175 s |
| up to ~3.6+C | Slow smoke fades (DustParticle lifetime 2 s) | |
| 4.3+C / 10.2 | Destroy beam part / charge part | |

**Total visible length: about 1.63 s + C**, with a 2 s smoke tail.

## 3. Camera, screen and lighting

Shakes are identical to the new version (10 for C s at range 70; 35 for 0.25 s at range 40; 25 for 1 s at range
80; magnitude = Intensity x 0.05). No FOV, blur or flash.

Lights (more than the new version has):

| Light | Where | Values | Behaviour |
|---|---|---|---|
| PointLight | charge part | #55aaff, Range 12, Brightness 2 | 12 -> 18 / 2 -> 1.5 over C, then -> 0 in 0.175 s |
| PointLight | beam `Start` attachment (muzzle) | #00aaff, Range 16, Brightness 1 | on for the hold, -> 0 in 0.175 s |
| SurfaceLight x2 | beam part, front and back faces | #00aaff, Range 15, Brightness 0.25 | lights the ground/walls beside the 57-stud part; -> 0 in 0.175 s |

Why: two low-brightness SurfaceLights on the long faces are a cheap way to light the environment along a whole
beam with two instances. This is worth keeping; the new version lost it.

## 4. Mesh VFX

None visible. The only mesh is `Cone` (mesh 10849341506, Neon, size 6 x 48.1 x 6) and it is fully transparent,
as is the 57 x 4.5 x 4.25 Neon block that carries everything. The script still tweens the cone (X + 6 in 0.3 s,
then X -> 0 in 0.175 s), which is dead work. The beam has no volumetric body at all: this is the main reason it
looks dated.

## 5. Particle stack

### Charge part

| Role | Emitter | Texture | Count / Rate | Lifetime | Size | Notes |
|---|---|---|---|---|---|---|
| summon ring | Circle | 17110338511 | Emit 1 | 0.2 | 15 -> 0 | #467dff, RotSpeed 600, transparency 0.86 -> 1 |
| summon shine in | ShineIn | 10753090175 | Emit 1 | 0.25 | 22.5 -> 2.3 | #8accff, converging flash |
| summon shine out | ShineOut | 11352898529 | Emit 1 | 0.2 | 15 -> 0 | RotSpeed 3000 |
| summon bits | Bits | 7216855914 | Emit 12 | 0.6-1 | 0.46 -> 0 | Speed 0-60, Drag 6, Brightness 15 |
| summon outer rings | Outer / Outer2 | 17110279814 / 17110297269 | Emit 3 each | 0.2-0.5 | 25 -> 0, 22 -> 0 | transparency 0.9-0.97 (barely visible) |
| charging rings (stream) | Charging.Outer / Outer2 | same | Rate 15 | 0.3-0.82 | 0 -> 25 | soft expanding discs all charge long |
| ground dust (stream) | Dust.Dust / Bits | 6741906057 / 15740276373 | Rate 30 / 35 | 1.5-2 / 0.3-0.5 | 3.7 -> 10 / 0.25 | attachment 4.95 studs below the wheel, Speed 40-150 backwards, gravity -25 to -35 |
| spoke sparks (stream, x8 spokes) | Bits | 7216855914 | Rate 25 | 0.25-0.5 | 0.46 -> 0 | Speed 0-120, gravity -25, not locked to part: they fall and trail behind |
| spoke streaks (x8) | Deflect | 7216848307 | Rate 60 | 0.1 | 10 -> 0 | #55aaff, Speed 0-150, Squash -> 3 |
| (disabled) | DeflectBlack | 7216848307 | off | | | never plays |

### Beam part

| Role | Attachment (local X; +X is toward the caster) | Emitters | Values |
|---|---|---|---|
| muzzle burst | `Start` at +28 (5.5 studs ahead of root) | Miasma (Emit 12, tex 6741906057, 0 -> 16.6, life 0.3-0.9, transparency 0.9), Miasma2 (2, 0 -> 30, life 1), dark ring "ew" (3, #0d0d0d, 0 -> 22.5, 0.25 s), 2 Circles (0 -> 13.5 and 19 -> 0), DustParticle (25, tex 836060185, 5 -> 14, life 2 s, transparency 0.76), Bits (12, speed 20-95), Outer/Outer2 (6 each, 0 -> 25-32), ShineIn (24 -> 2.3), ShineOut (15 -> 0, RotSpeed 3000) | one soft, wide puff; most layers at transparency 0.73-0.97 |
| muzzle stream | `Continuous` at +30.3 | Miasma Rate 5; DustParticle Rate 50, #20292a, size 10, Speed 50, Acceleration -500 X | dark smoke pulled down the beam |
| back sparks | `Sparks1` at +39.6, `Sparks2` at +33.7 | Deflect/DeflectWhite (Rate 500 / 100, size 9-10, Acceleration 4000 X, TimeScale 0.5), Bits (Rate 200, Acceleration 2000) | streaks sucked forward into the beam |
| ground dust x2 | `DustLeft` at (-26.7, -4.95, +-12.7), yawed 67.5 / 112.5 | Dust (Rate 500, tex 7216852031, size 10, Speed 100-250, Acceleration -700 Z, life 0.3-0.5, transparency 0.925), Bits Rate 35 | two dust fans blown outward on an assumed floor 4.95 studs under the beam |
| far end | `EndEffect` at -26.6 (60 studs ahead) | Miasma2 Rate 50 (0 -> 30), Outer Rate 50 (0 -> 32.5), and a `Star` group: 2 Star12 (size 30 and 90), Spinner (size 90, RotSpeed 600), Flare (size 30), Rate 2-6, life 0.5-1 | huge lens-flare stars (up to 90 studs) at the tip |

Why it looks dated (measured, not opinion):
- Lifetimes 0.25-2 s where the new version uses 0.025-0.3 s: the old beam leaves fog hanging for 2 s.
- Peak opacities are tiny (transparency 0.73-0.97) on 13-32 stud sprites: lots of overdraw for a haze with no
  defined shape.
- No flipbooks except one 2x2 debris sheet; no negative-LightEmission layers; one Brightness value above 6 (15
  on tiny bits). There is no value contrast, only blue-on-blue glow.
- Sprites up to 90 studs wide at the tip are larger than the beam is long in screen terms when viewed end-on.

## 6. Beams and trails

29 beams.

| Group | Count | From -> to | Texture | Width | Other |
|---|---|---|---|---|---|
| wheel petals | 8 | spoke (radius 4.69) -> Center | 10017776684 | 3 -> 1 | CurveSize0 10, FaceCamera, Brightness 5, #55aaff, TextureLength 0.5, TextureSpeed 2 |
| MainPulse | 1 | BA0 -> BA1 | 1274378728 | 20 -> 4 | FaceCamera, Brightness 10, #5acbff, TextureSpeed 8, ZOffset 4 |
| Pulse2 | 1 | BA0 -> BA1 | 1134824633 | 50 -> 20 | FaceCamera, TextureLength 0.1, TextureSpeed 5, ZOffset 4 |
| Pulse3 | 1 | BA0 -> BA1 | 7071778278 | 125 -> 25 | authored disabled, never enabled |
| wrap beams | 2 | WrapBeam1/2 (far end, 9.6 studs off-axis) -> Center (behind the caster) | 10017776684 | 25 -> 0 | CurveSize1 +-10: two big ribbons that spiral in toward the caster |
| outer sheath | 8 | ring radius about 4-8 -> ring radius about 8-9.6, 76 studs apart | 1274378728 | 6 -> 13 | Brightness 5, #2e93ff, TextureLength 0.1, TextureSpeed 5, transparency 0.8-0.88 |
| inner sheath | 8 | half-radius rings | 113329659059441 | 5 -> 10 | TextureLength 2, TextureSpeed 5, opaque from 32 % |

The pulse beams are camera-facing cards 20-50 studs wide. Side-on they fake a thick beam; from the caster's own
over-the-shoulder camera they are a wall. After the script edits the endpoints, BA1 sits at the part centre and
BA0 28.5 studs beyond it, so the pulses only cover the far half of the 57-stud part while the sheath covers all
of it. That reads like a leftover from an earlier layout rather than a design choice (inferred).

## 7. Sound

Identical ids and usage to the new version: Click 7147290635; Summon 3059775245 + 5272307532 (0.65); Charging
7438949078 (loop, 1.25, short reverb); Disappear 155518563; Beam 5822757014 + 1146690130 (0.75) + 577577319;
Shrink 4244073571 at speed 1.5, volume 1.5. Loop is faded by tweening Volume to 0 over 0.175 s.

## 8. Scripting technique

Same as the new version (status-gated stages, cancel list, store/restore emitter Enabled, weld follow, aim
snapshot, attachment-position growth). Differences:

- **Spin** uses the dispatcher's generic spinner: a Heartbeat connection that multiplies the target's CFrame by
  `Angles(rad(X*dt), rad(Y*dt), rad(Z*dt))` and disconnects itself when the target leaves the workspace. It
  accepts a BasePart, Weld (C0), Attachment or Model. This is the better spin: frame-rate independent and
  self-cleaning.
- **Beam extension by sliding an attachment**: tween one endpoint attachment's Position and the beam grows with
  it. Good technique, poorly applied here (see section 6).
- **Blanket `Emit(2)`** on every emitter outside the muzzle group, regardless of its authored EmitCount.
- **Hard-coded offsets**: the beam part is placed by its centre (33.5 studs ahead, 1 stud down, yawed -90
  degrees) because the template was authored along X instead of Z.

Fresh generic snippet: a self-cleaning, frame-rate independent spinner for parts, welds and attachments.

```lua
--!strict
local RunService = game:GetService("RunService")

-- degPerSec: rotation speed per axis in degrees per second.
local function spin(target: Instance, degPerSec: Vector3): RBXScriptConnection
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt: number)
		if not target:IsDescendantOf(workspace) then
			conn:Disconnect()
			return
		end
		local step = CFrame.Angles(
			math.rad(degPerSec.X * dt), math.rad(degPerSec.Y * dt), math.rad(degPerSec.Z * dt))
		if target:IsA("Weld") then
			target.C0 *= step
		elseif target:IsA("Attachment") or target:IsA("BasePart") then
			target.CFrame *= step
		elseif target:IsA("Model") then
			target:PivotTo(target:GetPivot() * step)
		end
	end)
	return conn
end

-- spin(chargePart.Wheel, Vector3.new(0, 0, -1000))
```

## 9. What to keep, what to drop

Keep: the timing skeleton and shake curve; SurfaceLights along the beam; the delta-time spinner; extending a beam
by sliding an endpoint.

Drop: invisible meshes that are still tweened; camera-facing mega-cards as the beam body; 2 s low-opacity fog;
ground dust placed at a fixed drop with no raycast; 90-stud flare sprites; blanket `Emit(2)`.

## 10. Rules

1. A beam needs a body that has volume from every camera angle; FaceCamera cards are a supplement, not the body.
2. Keep beam-hold particles under 0.3 s lifetime; anything that lives 1-2 s must be a deliberate residue layer,
   not the main look.
3. Ground effects need a raycast for height and normal; never assume the floor is N studs below the caster.
4. Author templates along the look axis (-Z) with the pivot at the muzzle so the script needs no yaw or centre
   offsets.
5. Emit each emitter's authored count; never a blanket number.
6. Two faint SurfaceLights on a long invisible part light a whole beam path cheaply.

## 11. Anti-patterns seen

- Tweening and destroying a mesh whose Transparency is 1.
- A disabled beam (`Pulse3`, 125 wide) and disabled emitters (`DeflectBlack` x8) shipped but never used.
- Endpoint edits that leave the main pulse covering only half of the beam.
- Sprite peak transparency above 0.9 on 20-30 stud particles (pure overdraw).
- Unused RaycastParams built at module load.

## Gaps

- Animation and hitbox timing are not in the extract.
- Whether the half-length pulse is intended cannot be verified without rendering.
