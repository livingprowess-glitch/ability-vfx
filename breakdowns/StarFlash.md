# StarFlash

## 1. What the player sees
The caster flashes warm yellow with a whoosh, a golden burst of sparkles and ground shock rings, then crouches
into a short charge (sparks and wind sucked in around the feet, a strong shake) and fires a 28 stud orange beam
straight ahead: a dozen layered beams, a twisting bundle of thin curved strands, two huge wind wakes and a splash of
shards at the far end, with star particles over the caster's screen. When it stops, the beams shrink to nothing,
the head flashes yellow again with an explosion sound and the whole beam path pops into a cloud of orange stars,
fire and sparks.

Category: **beam** (with charge and release stages). 213 script lines, 419 instances: about 290 emitters, 6 mesh
layers, about 33 beams, 2 highlights, 4 sounds. Driven by a `Speed` param and checkpointed against the server's
"move active" marker.

## 2. Timeline
`s` = `Speed`. Times below are for s = 1; every entry marked "/s" divides by s. The move aborts at the 0.416 and
0.666 checkpoints if the marker is gone.

| t (s) | what fires | values |
|---|---|---|
| 0 | Sound | whoosh `snd 8120249833` at PlaybackSpeed 3 (a short high swish), on the root |
| 0 | Start burst at the root | 5 mesh layers (0.2-1.2 s) + about 106 emitters, about 420 particles (5c); cleanup 3 s |
| 0 | Body highlight | warm yellow highlight on the whole character, fill 1 -> 0.45 and outline 1 -> 0 over 0.125/s |
| 0.275 | Highlight out | back to 1 over 0.3/s; removed at 0.6 |
| 0.416 /s | Checkpoint 1, charge | charge sound `snd 106297710998857` (vol 1.2); charge rig at the feet (root * (0, -2.8, 0)) enabled for 0.5/s and moved to the feet every Heartbeat |
| 0.416 /s | Sphere pulses | pulse mesh at the root re-fired every 0.15/s while charging (about 4-5 pulses); see the flaw in 4 |
| 0.416 /s | Shake | intensity 45, range 40, 0.25/s |
| 0.666 /s | Checkpoint 2, fire | beam model pivoted to the root and **welded** to it; every beam and emitter enabled; burst emit; firing sound `snd 127296940737154` (vol 2) on the beam root |
| 0.666 /s | Shake | intensity 45, range 40, 0.6/s |
| 0.666 /s | Caster's screen only | star overlay particles ("StarsYellow") for 0.6/s |
| 0.916 /s | Charge rig off | emitters disabled, pulse loop stops |
| 1.266 /s | Release | head-only yellow highlight in over 0.125/s; explosion sound `snd 133934358998380` (vol 3); shake 45, range 60, 0.4 s (not speed-scaled) |
| 1.266 /s | Beam shutdown | every beam's Width0 and Width1 -> 0 over 0.6/s (Sine InOut); emitters disabled |
| 1.266 + 0.96 = 2.226 (approx, see note) | Path burst | 46 emitters on a 4 x 3.8 x 28 stud volume covering the beam path, 415 particles, lifetime up to 4.3 s |
| 1.741 /s | Head highlight out | over 0.3/s |
| 1.866 /s | Beams gone | width 0 |
| 3.166 /s | Cleanup | beam model destroyed (2.5/s after spawn), cutting off the longest path particles |

Note: the path burst's 0.96 s delay is an attribute, not speed-scaled, and is counted from the beam spawn
(0.666), so at s = 1 it lands at **1.626 s**, 0.36 s after the release. At higher speeds it drifts later relative
to the release.

Total at s = 1: about **3.2 s** (0.42 startup, 0.25 charge, 0.6 beam, 0.6 shutdown, residue to 3.17).

## 3. Camera, screen and lighting
- **Three shakes at intensity 45** (magnitude 2.25): 0.25 s at charge, 0.6 s across the whole beam, 0.4 s at
  release. Same intensity all through, so the beam feels like one sustained push rather than a build to a hit
  (inferred). Range 40 for the first two, 60 for the release.
- **Highlights as a flash**: a warm yellow (`#ffe373`) highlight, depth mode "occluded", fill 0.45. It flashes the
  whole body at the start (0.125 in, 0.15 hold, 0.3 out) and only the head at the release. Why: a highlight is a
  character-space flash; it brightens the caster without a full-screen flash, so other players still see the
  field. Head-only on release keeps the second flash smaller than the first (inferred).
- **Screen-space stars** only on the caster's own screen for the 0.6 s of beam: self-feedback that does not
  clutter anyone else's view.
- No PointLights, flash frame or colour correction. The beam's own LightEmission and Brightness (up to 25) carry
  the glow.

## 4. Mesh VFX
All are Start/End pairs in the start burst, placed at the root (root is about 3 studs above the floor). Offsets are
relative to the root.

| layer | mesh / texture | start -> end size | position | duration, easing | transparency | read |
|---|---|---|---|---|---|---|
| Shock2 | mesh 8501563708 (ring), decal tex 9572542664, white at 11.8x HDR | 2.05 x 1.44 x 1.44 -> 0.2 x 8.4 x 8.4 (thickness / 10, diameter x 5.9) | +0.4 -> -1.3, yaw 20 deg | 0.2 s, Cubic Out (mesh Sine Out) | decal 0 -> 1 | the fastest, brightest ring: the pop |
| Shock | mesh 132076825196721, Neon `#f8f8f8` | 1.9 x 5.3 x 1.9 -> 25.8 x 0.39 x 25.8 | +1.1 -> -2.2 (to the floor) | 0.5 s, Quint Out | 0.9 -> 1 | a column collapsing into a 26 stud ground disc |
| GShock | mesh 4849911853, Neon `#f8f8f8` | 2.9 x 4.1 x 3.0 -> 24.0 x 1.25 x 24.8 | -0.7 -> -2.2 | 0.8 s, Cubic Out | 0.9 -> 1 | slower second ground ring |
| Smth | mesh 17700114556 (inverted dome, negative scale), decal tex 18560112342 at 7.8x HDR | scale (0.019, 0.086, 0.019) -> (0.087, 0.039, 0.087): 4.6x wider, 0.45x as tall | sinks about 5 studs to the floor | 1.0 s, Cubic Out (mesh Quad Out) | decal 0 -> 1 | a dome flattening onto the ground |
| ShockR | mesh 8501563708 (ring), decal tex 9572542664 | 0.82 x 0.95 x 0.95 -> 1.36 x 6.1 x 6.1, standing on edge | +0.6 rise, yaw 75 deg | 1.2 s, Cubic Out (mesh Sine Out) | decal 0 -> 1 | a vertical ring around the waist, slowly turning |
| Sphere pulse | mesh 12205636999 (sphere), Glass -> Neon, white | 0.1 -> 10 uniform | at the root | 0.1 s, Cubic Out | start attribute is 50 | intended as a charge pulse, see flaw |

Why: the start burst puts three rings on the floor at increasing durations (0.2 / 0.5 / 0.8 s) and widths
(8.4 / 26 / 24 studs), all collapsing from tall to flat, so the ground "takes" the power-up. Only one ring stands
vertical (ShockR) and it lasts longest (1.2 s), framing the character during the charge.

Flaw: the sphere pulse's start transparency attribute is 50, and the mesh helper sets the clone's Transparency to
that value and tweens it to 1, so it never drops below 1 and is never visible. Its Highlight child is also fully
transparent. The repeated pulse loop therefore spends work on an invisible part. Use 0.5, not 50.

## 5. Particle stack

### 5a. Charge rig at the feet (enabled 0.5 s, follows the root)
| group | n | key values | why |
|---|---|---|---|
| Converging rings and sparks | 24 | rates 25-308/s, lifetimes 0.07-0.76; "WavesIn" 10 -> 0 studs (shrinking ring, Brightness 35); sparks 0.5-3 -> 0 with speed 14-124 and drag 11-23; orange `#ff9a44` / white / dark greys; one dark spark layer at LE -4 | shrinking = gathering energy |
| Wind rings | 21 | 35 burst, lifetimes 0.02-0.31, 0 -> 6-17.6 studs, white LE 1 and grey LE 0 | air pushed out by the stance |
| Tension lines | 4 | 6-25 burst, rates 59-300, lifetimes 0.025-0.2, speed 56-308, white and near-black, one LE -3 | fast streaks around the feet |
| Smoke | 3 | white, 0.04-0.44 s | |

### 5b. Beam (enabled 0.666 -> 1.266, then path burst)
| part | n | key values |
|---|---|---|
| Muzzle (beam start) | 15 "colour change" flipbook flashes + 1 line stream | 57 burst; lifetimes 0.07-0.63; sizes 3.6-14; `#ffaa41`, Brightness 2-25; LE 0-1. Line stream: rate 32, speed 500 with drag 20, Squash 4.7 -> 1, velocity-parallel, LE -2 / Brightness 12: speed lines inside the beam |
| Impact end (beam end, 5 attachments) | 55 | streaming at 10-300/s while enabled; lifetimes 0.02-1.5; rings 0 -> 14-15 (orange and a black twin), glares 11.7, shards at speed 77-309 with drag 44 and sideways accelerations of 930-6 609 studs/s^2 (they spray out and curl hard), dust, crescents, a black speed-line pair; colours `#ffab45`, `#ff8321`, white, black |
| Path burst (28 stud volume, delay 0.96) | 46 | 415 particles; stars (20, 0.5-1.4 s), specks (23, 1.5-4.3 s, slow rise), shards, fire flipbooks (12 + 9), electric bits (14, 19 -> 0), rings (8, 1 -> 17.6), cartoon impact flashes with ZOffsets up to 147 (forced on top); orange `#ff8428` / `#ffa33a`, Brightness 10-25, LE 0.55-1 |

### 5c. Start burst at the root (t = 0)
About 106 emitters, about 420 particles: gold sparkle dots and flashes (`#ffc949`, LE 1), 12 white shockwave rings
(paired, 0 -> up to 22.8 studs, 0.05-0.5 s), wind and crescent sprites, white smoke at LE 0 (1.2-2.1 s) and a few
dark accents (LE -0.6 to -1). Same gold-white palette as the beam so the star "theme" is set before the beam
appears.

## 6. Beams
All between the Start part (about 2.2 studs ahead of the root) and the End part (about 31 studs ahead), so the beam
is about 28.7 studs long. All start disabled and are enabled together; all carry an EmitDuration of 1 (unused by
this script, which enables and shuts them itself).

| set | n | textures | widths | colour / light | texture motion | role |
|---|---|---|---|---|---|---|
| Core stack | 12 | tex 13633360758, 13622546112 (x2), 15238345467, 12332402754, 5306904613, 9885001483, 77756468282216, 12943466547, 10213115522, 6578829503 | 1.4 to 9.6; flares 4.97 -> 11.6 and 21.5 -> 34.7 | `#ff843c` / `#ff7b2f`, LE 1 on most, Brightness 4-25 | TextureSpeed 1.5-9 forward, two at -4 (backward, wrap, length 18.5-19.4) | layered widths make a soft-edged beam with a hot centre; opposite scroll directions make the surface churn |
| Black core | 1 | tex 13633360758 | 6.3 | black, no light emission | speed 8 | darkens the middle of the stack so it does not read as flat white (value contrast) |
| Spiral strands | 8 (4 pairs) | tex 17789643758 (Brightness 12, length 2), 17789665197 (Brightness 3, camera-facing) | 1.8-1.9 | `#ffb845` | speed 5 | strands from 4 start attachments rolled 0/45/90/-45 deg to 8 end points 1-2 studs off-axis, with CurveSize +-1.6 to +-2.5 and only 6 segments: a twisted bundle around the core |
| Wind wakes | 4 | tex 16001866725 (width 0 -> 39.4), tex 16001877312 (0 -> 11.8) | wedge, 0 at the near end | Brightness 0.15, LE 1, Static texture | | two huge, faint V-shaped wakes rolled +-28.8 deg left and right, the air the beam pushes aside |

Fade-out: the script tweens both widths of every beam to 0 over 0.6/s. Shrinking widths, not transparency, keeps
the beam bright until it is gone; the beam thins to a line and vanishes.

### Sound
Whoosh at 3x pitch (start), a 1.2 volume charge, the firing sound at volume 2 on the beam and an explosion at
volume 3 on release: loudness rises through the move.

### Scripting technique
- **Params**: `Character`, `Speed`.
- **Server-authoritative checkpoints**: before the charge and before the beam it checks that the status folder
  still holds the "move active" marker and returns if not. The pulse loop also checks it every frame.
- **Weld to the root**: the beam model is welded to the HumanoidRootPart so it turns with the caster for the
  0.6 s it is live. The charge rig is instead re-positioned every Heartbeat (cheaper to author, same result).
- **Throttled repeat** with os.clock: re-fire a pulse every 0.15/s inside a Heartbeat loop.
- **Speed scaling** on every wait and tween except the release shake and the path burst's attribute delay.
- **Local-only screen effect** for the caster.

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

-- Fire a beam rig that follows the caster, with a server-driven cancel.
local function fireFollowBeam(character: Model, rig: Model, liveTime: number, speed: number)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local status = character:FindFirstChild("Status")
	if not root or not status or not status:FindFirstChild("MoveActive") then return end

	rig:PivotTo(root.CFrame)
	rig.Parent = workspace.Debris
	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = root, rig.PrimaryPart
	weld.Parent = rig.PrimaryPart

	local beams = {}
	for _, d in rig:GetDescendants() do
		if d:IsA("Beam") then
			d.Enabled = true
			table.insert(beams, d)
		elseif d:IsA("ParticleEmitter") then
			d.Enabled = true
		end
	end

	local stopAt = os.clock() + liveTime / speed
	while os.clock() < stopAt and status:FindFirstChild("MoveActive") do
		RunService.Heartbeat:Wait()
	end

	-- shrink widths instead of fading: stays bright until it is a line
	local shrink = TweenInfo.new(0.6 / speed, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for _, beam in beams do
		TweenService:Create(beam, shrink, { Width0 = 0, Width1 = 0 }):Play()
	end
	for _, d in rig:GetDescendants() do
		if d:IsA("ParticleEmitter") then d.Enabled = false end
	end
	task.delay(math.max(0.6 / speed, 4.5), rig.Destroy, rig) -- outlive the longest residue particle
end
```

## 7. Why it works / what to steal
- **Beam = stack, not one quad**: 12 core beams of different widths, textures and scroll speeds (two reversed),
  a black core for contrast, a twisted strand bundle and two wide faint wakes. Each layer is simple; the stack
  reads as a volumetric energy beam.
- **Width-to-zero shutdown** (0.6 s) instead of a transparency fade.
- **Character highlight as the flash** (0.125 s in, 0.3 s out) instead of a full-screen flash.
- **Path burst** along the beam's volume after it ends: the beam leaves a trail of stars and sparks in the exact
  shape it occupied, so the release has a payoff even though the beam itself just thins out.
- **Cancel checkpoints** against the server marker at each stage.
- **Own-screen stars** for the caster only.

Flaws:
- Invisible sphere pulses (transparency attribute 50).
- The beam model is destroyed at 2.5/s after spawn while path particles live up to 4.3 s, so the slowest residue
  pops out (and at high speeds the 0.96 s attribute delay can push the burst past the cleanup entirely).
- The release shake ignores `Speed`.
- The path burst delay is a fixed attribute, so it is only in sync at s = 1.
- Spiral beams named "darkpurple" are actually gold: leftovers of a recolour without renaming.
- About 290 emitters: heavy for a 0.6 s beam.

## Rules
1. Build a beam from 10-15 stacked Beams sharing two attachments: widths 1.4-10 for the body, 1-2 wide flares
   up to 35, one black low-emission layer in the middle, at least two layers scrolling the opposite way.
2. Add 4-8 thin curved strands (CurveSize +-1.5 to +-2.5, 6 segments) around the core for twist.
3. End a beam by tweening both widths to 0 over about 0.6 s.
4. Weld the beam rig to the caster's root while it is live.
5. Fire a residue burst over the beam's volume when it ends, and keep the rig alive longer than that burst's
   longest lifetime.
6. Use a 0.125 s in / 0.3 s out character highlight (fill 0.45) as the cast flash.
7. Check the server's "move active" marker before each stage and inside every loop.
8. Divide every wait, tween and attribute delay by the animation speed, or none of them.
9. Show self-only screen particles to the caster during a channel.

## Anti-patterns seen
- Transparency attribute out of range (50), making a layer invisible.
- Rig destroyed before its particles finish.
- Partial speed scaling (shake and attribute delays left fixed).
- Misleading names left after recolouring.
- Several hundred emitters for one move.

## Gaps
- The screen star overlay ("StarsYellow") belongs to a shared overlay module and was not broken down.
- Emitters on the beam end carry no EmitCount; their contribution comes from streaming at their Rate while
  enabled (0.6 s), which is what the table assumes.
- The beam root's easy-mesh attribute blob (truncated) was not used by this script and is not described.
- Texture appearance is inferred from names, widths and motion.
