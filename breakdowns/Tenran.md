# Tenran

**What the player sees.** For 0.9 s grey wind swirls gather on the caster's torso and thin rings pulse on the floor under them. Then a colourless wind blast fires forward: six translucent neon mesh shells stretch 10-20 studs ahead, a faint spiral funnel of 16 beams hangs for almost 3 s, and smoke and wind cards stream for 1 s with a 1 s shake.

**Category.** Projectile-less blast / cone AoE (directional wind), with a cancellable charge.

**Size.** Script 151 lines. 132 instances: ~66 ParticleEmitters, 16 Beams, 7 Start/End mesh pairs (14 mesh parts), 3 sounds.

**Arguments.** `Character`, `Speed`, plus the dispatcher handle. No distance cull. Reads the character's `Status` folder for a `TenranActive` marker.

Templates:

| Template | Contents | Role |
|---|---|---|
| `Attachment` | 4 emitters, enabled by default | charge swirl, parented to Torso |
| `FloorPulse` (Model) | `Root`, `CircleMeshes` mesh pair, `FloorPulse` part with 3 emitters | floor pulse during charge |
| `Wind` (Model) | `Root`, `MeshEffects_AutoFire` (6 mesh pairs), `FullFX` part (~55 emitters), `Beam` part (16 beams) | the blast |
| `Startup`, `Blast`, `Tornado` | sounds | |

## Timeline

`S` = Speed.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Cancel watcher armed | listens for children leaving the `Status` folder; if `TenranActive` is gone, destroys everything spawned so far and blocks the blast |
| 0 | `FloorPulse` at root CFrame | debris 4 s; emitted through the authoring-library path; re-pivoted to the root every frame until 0.9/S |
| 0 | Floor emitters | 3 emitters: burst of 2 each, then `EmitDuration` 2 s at 2.3, 4.6 and 12.6 per second |
| 0 | Floor ring mesh | thin post (0.76 x 3.32 x 0.76) -> flat ring (12.03 x 0.55 x 12.03), transparency 0.875 -> 1 |
| 0 | Torso swirl | `Attachment` cloned onto Torso, 4 emitters already enabled (15, 20, 25, 45 per second); debris 4 s |
| 0 | `Startup` sound | pitch 12 |
| 0.9/S | Charge ends | follow loop stops, watcher disconnected, torso emitters disabled |
| 0.9/S | `Wind` at root CFrame | debris 4 s; every child except `Beam` emitted through the library path; re-pivoted to the root every frame for 0.75/S |
| 0.9/S | Mesh shells | 6 pairs fire once: 5 over 1 s, 1 (`wind1`) over 0.17 s |
| 0.9/S | Blast emitters | ~55 emitters: burst of 1-5, then `EmitDuration` 1 s at 2-55 per second (5 typical) |
| 0.9/S | Sounds | `Blast` (pitch 2) on root; `Tornado` on the blast part, volume 1.25 -> 0 over 1.5 s |
| 0.9/S | Screen shake | Duration 1, Intensity 40, Range 40 |
| 0.9/S | Funnel beams | 16 beams cloned and enabled; every transparency keypoint tweened to 1 and TextureSpeed 2.638 -> 0.5 over 2.85 s, Quad Out, applied each render frame |
| 0.9/S + 0.75/S | Blast stops following | stays where the caster was |
| 0.9/S + 1 | Blast emitters stop | residue smoke lives up to 2.5 s more |
| 0.9/S + 2.95 | Beam clones destroyed | |
| 4 / 0.9/S + 4 | Cleanup | floor pulse, torso attachment / blast model |

Total about 3.85 s at S = 1 (0.9 charge, 1 s blast, 2 s of fading funnel and smoke).

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Screen shake at blast | 1 s, intensity 40 (shaker magnitude 2.0, roughness 9, fade-in 0.02 s), clients within 40 studs | Matches the 1 s the emitters stream, so shake and visible force end together. Intensity 40 is below the 50-60 used for impacts in sibling modules because wind is a push, not a hit (inferred) |

No flash, colour correction or light. The whole effect is greyscale with LightEmission 1 at low brightness, so it relies on motion and shape instead of value contrast; a flash would overpower it.

## Mesh VFX

All shells are Neon, DoubleSided, white or light grey (#f8f8f8, #a3a2a5, #9fa1ac), and start at 90-96 % transparency. They are never more than a faint refraction-like layer. Offsets are relative to the root part; "ahead" is the caster's look direction; ground is 3 studs below the root.

| Pair | Mesh | Start (size; position) | End (size; position) | Duration | Transp. | Read and why |
|---|---|---|---|---|---|---|
| `CircleMeshes` (charge) | 7472640445 (ring) | 0.76 x 3.32 x 0.76; 2.75 below root | 12.03 x 0.55 x 12.03; same place | authored `Duration` 7, `Lifetime` 0.8, `Rate` 3 (see Gaps) | 0.875 -> 1 | A tall thin tube that flattens into a 12-stud ring: the pulse seems to drop out of the caster and spread on the floor. 12 studs is a personal-space radius, not the attack range, so it reads as "charging here" |
| `FloorWind` | 7183193419 | 3.1 x 0.62 x 3.07; 0.75 ahead, 2.0 below; yaw -115 | 16.7 x 3.35 x 16.5; 2.3 below; yaw 0, roll -3.5 | 1 s | 0.9 -> 1 | Ground ring growing 5.4x while turning 115 degrees: the kick-off ring under the blast. The turn makes a symmetric mesh look like it is unwinding |
| `BackWind2` | 7471918216 | 9.67 x 1.63 x 2.05; 2.7 ahead, 2.3 below | 20.0 x 1.63 x 10.9; 4.0 **behind**, 2.3 below | 1 s | 0.9 -> 1 | Flat sheet sliding 6.7 studs backward and widening 5x: recoil wash along the floor. A backward layer makes the forward layers feel like thrust |
| `JetBack` | 3641410933 (cone, laid on its side) | radius ~5.3, length 2.3; 5.1 ahead, 0.8 above | radius ~18.8, length 25.6; 14.2 ahead | 1 s | 0.9 -> 1 | The main jet: travels 9.1 studs forward while its length grows 11x and its radius 3.5x. This is the shape that defines the hit volume (about 27 studs reach, 19 radius) |
| `Windy` | 12626696970 (on its side) | diameter ~23, length 6.5; 4.1 ahead | diameter ~9, length 18.3; 15.9 ahead | 1 s | 0.96 -> 1 | The opposite motion: a wide ring that **narrows** into a tube as it flies 11.8 studs. Paired with `JetBack` (which widens) it gives converging and diverging flow in the same second, so the blast does not look like a uniformly scaling cone |
| `wind1` | 6351288405 | 24.1 x 11.6 x 24.0; 4.5 ahead; rotated (-75, -180, -90) | 13.9 x 28.8 x 13.9; 9.4 ahead; rotated (0, 0, 90) | 0.17 s, Cubic Out | 0.9 -> 1 | The only fast layer: a 10-frame shell that twists ~75 degrees and stretches 2.5x. It is the "snap" on the release frame; everything else takes a second |
| `Windo` | SpecialMesh 8501563708 with decal 18766556311 (decal colour white at HDR x7.84); part itself invisible | 3.5 x 1.1 x 1.1; 2.3 ahead; rotated (-10, 180, 180) | 15.4 x 11.3 x 11.3; 19.7 ahead | 1 s | decal 0.8 -> 1 | A textured shell that travels the farthest (17.4 studs) and carries streak detail the plain neon shells lack |

Why six shells: each one is nearly invisible (at most 10 % opaque), but they overlap along the axis at different speeds (travel 0, 4.9, 6.7, 9.1, 11.8, 17.4 studs) so the cone has parallax and an internal sense of flow. Easing is ease-out, so most travel happens in the first third of a second and the rest is a slow settle while fading.

## Particle stack

Everything is grey to black (#000000 to #ededed) with LightEmission 1 and brightness mostly 0-5, i.e. soft additive wind on dark backgrounds and dark smoke on bright ones (the stack includes brightness-0 and LE -0.5 copies of the same textures).

### Charge (torso `Attachment`, continuous for 0.9/S)

| Emitter | Texture | Rate | Lifetime | Size | Notes | Why |
|---|---|---|---|---|---|---|
| `Absorb` | 71503848625809 | 45/s | 0.3-0.7 | 0 -> 4.45 -> 0, squash 1.25 | LockedToPart, transparency 1 until 28 % of life, 0.16 at 68 %, brightness 0.05 | Invisible at birth, visible late and shrinking: reads as wind being pulled **in**. The inverse transparency curve is the whole trick |
| `Swirls` | 13920654791 | 15/s | 0.1-1.5 | 0 -> 2.4 -> 5.5 | flat cards, drag 14, locked | body swirl |
| `Swirls3` | 98347785625414 | 25/s | 0.1-0.8 | 0 -> 5.0 | speed -6.7 to 6.7, spread 20 | |
| `WindFlip` | 15710960745 (4x4) | 20/s (default) | 0.25-0.75 | 4.86 constant | brightness 0.02, transparency 0.5 | barely visible flipbook shimmer |

### Floor pulse (`FloorPulse.Dash`, burst + 2 s stream)

| Emitter | Texture | Count / rate | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `Wind` | 10149702982 | 2 + 2.3/s | 0.18-0.54 | 0 -> 8.0 | #b3b3b3 -> #434343, flat on ground |
| `cresc` | 10859315454 | 2 + 12.6/s | 0.26-0.53 (TimeScale 0.4) | 0 -> 7.5 | #555555 |
| `Wind` | 17409991165 | 2 + 4.6/s | 0.22-0.27 | 0 -> 8.4 | transparency from 0.8 |

8-stud ground discs under a 12-stud ring: the floor effect stays inside the mesh ring.

### Blast (`Wind.FullFX`, 5 studs ahead of the root; every emitter `EmitDuration` 1)

| Role | Emitters (textures) | Burst + rate | Lifetime | Size | Motion | Why |
|---|---|---|---|---|---|---|
| Release rings | 8 x `shockwave` (130316879750562, 114681073274543, 134323380005873, 75626826621495, 76067629611984, 123667589944968) | 1 + 5/s | 0.05-0.9 | 0 -> 8-19 | flat, speed 1-36, drag 8-10 | Rings facing along the axis; black, mid-grey and light copies of the same shapes so one of them always contrasts with the background |
| Big wind cards | `bigwind` x3, `wind` (103594373434984, 83262499682019, 106128799773339, 98347785625414) | 3-5 + 25-55/s | 0.1-0.98 | 0 -> 8-25 | speed 1.5-62, spread 11-15 | The highest-rate layer (up to 55/s): the body of the stream |
| Forward waves | `Wave`, `Shock` x2, `Wind` x2 (83840274526878, 99893018273288, 11820076505, 71539114081580, 81348561347595) | 1-2 + 5/s | 0.11-0.85 | 0 -> 12-30 | speed 9-29 forward | thin 0.1-0.2 s rings that travel 2-3 studs: pressure fronts |
| `BigWind` group | `SW2` x2, `2` x5, `Circle13` (102133554299530, 134884555599758, 16877947889, 119035166260918) | 1-2 + 5/s | 0.17-1.28 | 0 -> 8-13.5 | speed 10-27, drag 5.9 | Same card at five speeds and lifetimes: a train of rings spreading along the cone |
| Back-facing rings | `Smokey Shockwave`, `Impact446`, `Impact158` (12318427672, 71503848625809, 14005262616) | 1-2 + 4/s | 0.3-1.1 | 0 -> 9.5-17.8 | negative speed -17 to -26 | Negative speed sends them toward the caster: suction behind the nozzle |
| Side tears | `twea` x2, `Shocky` x2 (91656041225932, 133776388425736) on four attachments tilted about (-32, +-27, +-15) | 1 + 4-5/s | 0.3-0.66 | 0 -> 4.9-8.3, squash -0.43 / -1 | drag 24-36, locked | Squashed slivers at the cone's edge, angled outward: they outline the silhouette |
| Smoke | 5 x `Smoke` (111198654916397, 78812417752389, 78267260240530; 5x4 flipbook) | 1-2 + 2-8/s | 0.43-2.5 | 0 -> 2.7-7.5 | speed 0-75, drag 3-4, spread 32, gravity -5.7 to +4.3 | LE 0.08-0.2 (one at -0.5), brightness 5-55. The only non-additive layer and the only long-lived one: it is what remains after the 1 s stream |

Count check: bursts total about 80 particles; the 1 s stream adds roughly 300-350 more, most living under 0.5 s, so the live count stays near 100-150.

## Beams and trails

16 beams on the `Beam` part, which sits 19.4 studs ahead of the root. Each beam runs from an attachment at the part (0.1-0.5 studs off axis) to one 23-31 studs back toward the caster and 2.6-4.8 studs off axis; the far attachments are rolled in 60 degree steps (0, 60, 120, 180, -120, -60), so the set forms a six-armed spiral.

| Property | Value |
|---|---|
| Textures | 76830121902026 (TextureLength 0.2) and 137171041731390 (TextureLength 0.3), 8 beams each |
| Width | 1.5 at the far tip, 45.3 at the caster end |
| Curve | `CurveSize0` 7.5, 30 segments |
| Look | Brightness 15, LightEmission 1, transparency 1 for the first third of the length then 0.96 or higher (see Gaps) |
| Scroll | TextureSpeed 2.638 -> 0.5 over 2.85 s |
| Fade | every transparency keypoint -> 1 over 2.85 s, Quad Out |

Two textures with different tiling at the same positions give a moving interference pattern for free. Brightness 15 with about 4 % opacity is the house way to get a visible but see-through additive beam. The scroll slows as it fades, which reads as the wind losing speed. Three of the 16 beams have no second attachment in the template and never draw.

No trails.

## Sound

| Sound | Id | Pitch | Volume | When | Note |
|---|---|---|---|---|---|
| `Startup` | 1836245851 | 12 | 1 | 0 | The same asset as `Blast`, played 12x faster: it becomes a short rising chirp for the charge |
| `Blast` | 1836245851 | 2 | default | 0.9/S | 2x pitch for a tight burst |
| `Tornado` | 4552886981 | 1 | 1.25 -> 0 over 1.5 s | 0.9/S | wind bed, parented to the blast part so it pans with it; the fade is driven by the dispatcher's tween, so the loop tail never cuts |

One source asset at two pitches (12 and 2) ties charge and release together acoustically.

## Scripting technique

- **Cancellable charge.** The server marks the move with a child in the character's `Status` folder. The client listens for children being removed; if the marker is gone before release it destroys every instance it created (kept in a list) and sets a flag that the release checks. After the release the watcher is disconnected: the blast cannot be cancelled.
- **Follow, then let go.** Both models are re-pivoted to the root part every frame, the floor pulse during the charge (0.9/S) and the blast for 0.75/S. After that the blast stays in the world. The caster can turn during the first 0.75 s and the cone turns with them; the lingering funnel and smoke do not get dragged around afterwards.
- **Selective emit.** The blast model's children are emitted one by one, skipping the `Beam` part, so the script can run its own beam animation.
- **Animating a NumberSequence.** Sequences cannot be tweened. The script makes one NumberValue per keypoint, tweens each to 1, and rebuilds the sequence every render frame from the current values, keeping each keypoint's time and envelope. The clone is animated, never the template.
- **Cleanup.** Debris timers of 4 s on all three clones; beam clones and their render connections are released at 2.95 s.

Generic keypoint fade:

```lua
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local function fadeBeamOut(beam: Beam, duration: number, endScrollSpeed: number)
	local keypoints = beam.Transparency.Keypoints
	local startSpeed = beam.TextureSpeed
	local progress = Instance.new("NumberValue")
	local tween = TweenService:Create(
		progress,
		TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Value = 1 }
	)

	local connection = RunService.PreRender:Connect(function()
		local alpha = progress.Value
		local faded = table.create(#keypoints)
		for index, keypoint in keypoints do
			local value = keypoint.Value + (1 - keypoint.Value) * alpha
			faded[index] = NumberSequenceKeypoint.new(keypoint.Time, value, keypoint.Envelope)
		end
		beam.Transparency = NumberSequence.new(faded)
		beam.TextureSpeed = startSpeed + (endScrollSpeed - startSpeed) * alpha
	end)

	tween.Completed:Once(function()
		connection:Disconnect()
		progress:Destroy()
		beam:Destroy()
	end)
	tween:Play()
end
```

(One driver value instead of one per keypoint gives the same result with a single tween.)

Generic cancellable charge:

```lua
local function runCharge(statusFolder: Folder, markerName: string, chargeTime: number, spawned: { Instance }): boolean
	local cancelled = false
	local connection = statusFolder.ChildRemoved:Connect(function()
		if not statusFolder:FindFirstChild(markerName) then
			cancelled = true
			for _, item in spawned do
				item:Destroy()
			end
		end
	end)
	task.wait(chargeTime)
	connection:Disconnect()
	return not cancelled
end
```

## Why it works / what to steal

1. **Wind is drawn with shape and motion, not brightness.** Neon shells at 90-96 % transparency, grey additive cards at brightness 0-5, black copies for bright backgrounds. No colour, no flash.
2. **Six mesh shells with different travel (0-17 studs) and opposite scaling** (one widens 3.5x, one narrows 2.5x, one slides backward). Mixed directions inside one cone are what make it look like flow.
3. **One fast layer among slow ones:** a 0.17 s shell marks the release; the 1 s shells carry the body.
4. **`EmitDuration` 1 s at 5/s on every blast emitter** turns a burst stack into a 1 s stream with no loop code, and the shake lasts the same 1 s.
5. **Inverse transparency (invisible at birth, visible late, shrinking) for gathering energy.**
6. **Follow the caster only while the animation commits (0.75/S), then detach.**
7. **Charge is cheap and cancellable:** 4 emitters, 3 floor emitters, one mesh ring, all destroyed if the status marker disappears.
8. **Long faint tail:** beams fade over 2.85 s with slowing scroll, smoke lives 1.8-2.5 s. The tail is three times longer than the blast.
9. **One sound asset at pitch 12 and pitch 2** for charge and release.

## Flaws / anti-patterns

- No distance cull on a ~130-instance effect.
- The beam fade creates one NumberValue and one tween **per keypoint per beam** (16 beams x several keypoints) plus a render connection per beam; one driver value per beam, or one for all, is enough.
- Three beams lack a second attachment and are dead weight; they are still cloned, tweened and connected.
- Two follow loops poll with a bare `task.wait()` instead of a render-step connection, so the effect trails the character by a frame at high speed.
- If the character is removed mid-charge the watcher connection is only released by the 0.9/S timeout.
- The cancel path destroys visuals but leaves the `Startup` sound playing.
- The floor mesh pair carries two conflicting authoring schemas (`Duration` 7 next to `Lifetime` 0.8 / `Rate` 3 / `EmitDuration` 2).
- Emitter names (`2` five times, `shockwave` nine times) hide which layer is which.

## Gaps

- `CircleMeshes`: the library path would play one Start -> End clone over the authored `Duration` (7 s, cut off by the 4 s debris timer), while the older attributes describe 3 rings per second, 0.8 s each, for 2 s. Which behaviour ships was not confirmed from the library's mesh code.
- Beam direction (thin tip ahead, wide mouth at the caster) is derived from attachment offsets in the dump; the beams' authored transparency is close to 1 everywhere, so their real visibility could not be judged without rendering.
- The exact easing curve the library applies to mesh pairs without `Part_TweenParams` (its default bezier) was not decoded; it is treated as ease-out.
