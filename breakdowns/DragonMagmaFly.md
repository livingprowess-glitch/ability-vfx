# DragonMagmaFly

**What the player sees:** a boss dragon roars, sprays a 1.1 s sweep of fire that scorches the ground, gathers energy (fire orbs fly into its head along curved paths), then fires a 2.2 s breath stream that leaves burning patches across the arena; at its upgraded stage the charge is punctuated by a black-and-orange impact frame, a colour grade and bloom pulse, and the main breath opens with a giant shockwave at the mouth.
**Category:** beam (boss breath attack with charge phase and ground hazards).
**Size:** script 260 lines; 180 instances in the module (98 emitters, 10 mesh instances forming 5 mesh layers, 8 trails, 5 sounds), plus 4 templates from the shared dragon asset folder (charge auras, lightning orb, burn patch).

Arguments: `Character` (the dragon model; needs `HumanoidRootPart` and a `HeadBox` part whose look vector is the mouth direction), `ClientEffects`, `NPCStage` (1 = base, 2+ = upgraded). No distance cull; sounds and shakes are given very large ranges because the whole arena is the audience.

## Timeline

Stage-dependent rows are marked S1 (stage below 2) and S2 (stage 2 or more).

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Roar / start sound on the root | id 139152618503489, RollOffMinDistance 200, RollOffMode InverseTapered |
| 1.50 | Mouth puff on `HeadBox` | 10 smoke + 40 fire particles streamed 0.1 s; debris 4 s |
| 2.10 | Breath 1 starts (fire version; lightning-tinted version at S2): breath part welded to `HeadBox`, emitters stream | per-frame ground probe (see Scripting); burn patches spawn |
| 2.10 | Long low shake | 1.3 s, intensity 6, range 200 |
| 3.20 | Breath 1 stops: probe disconnected, emitters hidden, part destroyed 3 s later | sweep length 1.1 s |
| 3.20 | S1: charge aura welded to `HeadBox` (debris 6 s) | 24 always-on emitters |
| 3.40 -> 4.00 | S1: 4 waves x 2 fire orbs every 0.2 s fly into the head along quadratic Bezier curves | travel 0.21 s each |
| 3.20 -> 3.50 | S2: 4 waves x 2 lightning orbs every 0.1 s | |
| 3.40 | S2: `ContrastFlash` (0.1 s desaturate, contrast 2) and character impact frame: whole scene highlighted black, dragon highlighted orange (255, 53, 12) for 0.042 s | |
| 3.40 | S2: shake 0.35 s, intensity 60, range 700; second charge burst emitted; lightning sound | sound id 18650085033, vol 0.75, RollOffMinDistance 600 |
| 3.40 -> 3.70 | S2: ColorCorrection to Brightness -0.1, Contrast +0.25, Saturation +0.1, Tint (190,190,190); Bloom Intensity 0 -> 1.5, Size 0 -> 30, Threshold 1 | linear 0.3 s |
| 3.70 -> 4.15 | S2: both back to neutral | 0.45 s, removed at 4.4 |
| 4.40 | Charge aura hidden | charge lasts 1.2 s |
| 4.73 | Fire sound | id 121918293848935, RollOffMinDistance 200 |
| 4.73 | S2: `ShootVFX` 17 studs in front of the head: 5 mesh layers + 33 emitters; shake 0.25 s, intensity 70, range 700 | debris 3 s |
| 4.73 | Breath 2 starts; long shake with blur | 2.77 s, intensity 15 (S1) or 20 (S2), range 700, blur on |
| 6.95 | Breath 2 stops | stream length 2.22 s |
| 7.80 | Tail shake | 0.25 s, intensity 30, range 500 |
| 11.95 | Module returns | |
| up to ~26 | Burn patches: each lives 12 s, then hides and is destroyed 7 s later | |

Total: 7.8 s of action; hazards linger up to 19 s after their spawn.

## Camera, screen and lighting

| Moment | Effect | Numbers | Why |
|---|---|---|---|
| Breath 1 | shake | 1.3 s, intensity 6, range 200 | A low rumble for the warning sweep; 0.2 s longer than the breath so it does not cut out abruptly |
| S2 charge peak | ContrastFlash + impact frame | 0.042 s: world black, dragon orange; then 0.1-0.15 s grey high-contrast | The upgraded stage announces itself with a one-frame silhouette of the dragon. A full-scene black highlight is the cheapest way to isolate one model |
| S2 charge peak | shake | 0.35 s, intensity 60, range 700 | Range 700 = everyone in the arena |
| S2 charge | ColorCorrection + Bloom | in 0.3 s, out 0.45 s; Brightness -0.1, Contrast +0.25, Sat +0.1, grey tint 190; Bloom 1.5 / size 30 / threshold 1 | Darkens and greys the scene while bloom makes the HDR fire glow: the charge reads as drawing light in. Threshold 1 means only overbright pixels bloom, so UI and normal scenery are untouched |
| S2 shot | shake | 0.25 s, intensity 70, range 700 | The strongest single shake in this batch, on the release frame |
| Breath 2 | shake with blur | 2.77 s, intensity 15-20, range 700 | Sustained shake for the whole stream (0.55 s longer than the stream). Blur adds motion feel without more amplitude |
| Tail | shake | 0.25 s, intensity 30, range 500, 0.85 s after the stream ends | A late thump: the last burn patches landing (inferred) |

Lights: each burn patch carries a PointLight (Range 15, Brightness 2, `#ff722c`). No other lights.

## Mesh VFX (S2 `ShootVFX` only)

Five Start -> End layers fired by the auto-fire folder. Positions are along the pivot's look axis; the pivot is 17 studs in front of the head. Sizes are enormous because the dragon is large.

| Layer | Mesh / texture | Start | End | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|---|
| Mouth shockwave disc | mesh 1726537151, Neon white | 20 x 6.7 x 20 at the head, slight tilt | 111 x 0.7 x 111, tilt changed ~145 deg yaw | 0.4 s, Cubic Out | 0.9 -> 1 | A 111-stud flat disc at the mouth: the release pressure wave, readable from across the arena |
| Twisting cone | mesh 4681227436, Neon `#f8f8f8`, double-sided | 24.6 x 7.3 x 23.8 | 66 x 28.8 x 63.9, rotated ~90 deg on two axes | 0.3 s, Quad Out, delay 0.06 s | 0.89 -> 1 | Second beat 0.06 s after the disc; large rotation gives a spiral swirl around the breath line |
| Fast wind | mesh 5697180926, Neon `#c8c8c8` | 19.8 x 6 x 25.1 | 49.5 x 26.8 x 48.2, moves ~28 studs, yaw +51 deg | 0.15 s, Sine Out | 0.76 -> 1 | The shortest, most opaque layer: the snap |
| Lance | mesh 8501563708, decal 119902961527895, extreme HDR white | scale (0.24, 0.40, 0.40) | scale (1.84, 1.24, 1.24), travels 46 studs along the axis | 0.31 s, Sine Out | 0.8 -> 1 | A white-hot core that runs the length of the breath's first 46 studs |
| Flipbook burst | mesh 17700114556 (negative scale, inside-out), decal 89458847117516 (HDR x3.9) plus an authored `Flipbook` list of ~10 decal ids | 6.3 x 13 x 6.3, scale (-0.048, -0.277, -0.048): a tall thin tube | 23.4 x 2.7 x 23.4: a flat wide disc, 46 studs along the axis | 0.2 s, Sine Out | 0.7 -> 1 | Tube collapsing into a disc while it travels: the end-cap of the shot. The flipbook list is for a newer tool; the legacy helper ignores it (see Flaws) |

## Particle stack

### Breath part (two variants, ~36 always-on emitters each, part 10 x 7.7 x 62 welded to the head)

All emitters are `Enabled` in the template, so the breath streams for exactly as long as the part is visible. Emission is along the breath (EmissionDirection Back on a part rotated 180 deg).

| Role | Emitters | Textures | Rate /s | Lifetime (s) | Size (studs) | Speed / forces | Look | Why |
|---|---|---|---|---|---|---|---|---|
| Fire core | Flame (100/s), FlameA (15/s), FlameA2 (40/s), FlameC (25/s) | 118580246332848, 91783948251510, 86416894761655, 91200240213518 | 15-100 | 0.3-1.0 | 5.5 -> 33-51 | speed 33-293, drag 1-3, accel -40..-89 Y | B 10-25, LE -0.5 to -1, colour orange -> dark red -> near-black | Sprites grow x6 along the stream so it widens with distance like a real jet. Negative LE gives a dense, saturated flame instead of white |
| Black smoke sheath | ash x4, dark x2 | 14066311352 (8x8), 11917388916 (4x4) | 4-20 | 0.5-2.0 | 24-55 | speed 25-581, drag 10, accel +27..+48 Y (one -49) | `#181818`, max opacity ~38% | A huge, fast, dark envelope around the fire; drag 10 kills the 580 studs/s launch quickly so smoke piles up downstream and rises |
| Embers / dots | Dots x2 (20/s), Specs x2, test?, 5 (35/s), fire2 | 15423959208, 18198549229, 76182805072112, 127020181721734, 121916301089388, 16860267787, 15314394993 | 6-35 | 0.23-1.7 | 6-50 | speed 160-733 with drag 9 and +200 Y accel (Dots); others 30-220 | B 4-25, ZOffset up to 25 | Dots are launched at 500-730 studs/s and rise; ZOffset 25 keeps them over the smoke |
| Mouth wind | Wind x2 (34-40/s) | 82704478244812, 15811890822 | 34-40 | 0.15-0.5 | 0 -> 14-18 | speed 40-73, RotSpeed 125-1255 | LE -2 dark ring and a faint additive ring | Spinning rings at the mouth sell pressure |
| Mouth flash | flame (45/s, accel +983 Y, TimeScale 0.15), flame (60/s, TimeScale 0.4) | 133011341892029, 120380825509032 | 45-60 | 0.15-0.34 | 15-35 | | B 25-86, ZOffset 2-12 | Very low TimeScale makes the flipbooks crawl: a heavy, slow-burning mouth glow |
| Lightning (S2 variant extra, ~19 emitters) | lightning x5, BigLightning, Lightning x2 (LE -1 B 90), Lightning1/2/3, elec2/3, shard1 (speed 1300, drag 24) | 15977012668, 16832921393, 16811118396, 98123739622251, 107290544126158, 90341097784754, 87001775302930, 128822997278221, 77494410525489 | 3-51 | 0.03-1.0 | 2.4-40 | mostly LockedToPart | B 5-155, some colours drifting to pink `#ff3ec2` | Upgraded stage adds crackling arcs inside the stream and a pink tint; same silhouette, different texture: stage is readable without changing the shape |

### Burn patch (shared `BurnPart`, 23 x 23 studs, one per 17.5 studs of sweep, at most every 0.1 s)

| Emitter | Texture | Rate / count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| Scorch decal | 133269519579916 | 2.1/s | 1.5 x TimeScale 0.5 | 12 -> 29 | flat, dark grey `#2b2b2b`: the burn mark is renewed continuously while the patch lives |
| Wisps | 16056965573 | 140/s, streamed 0.26 s on start | 0.13-0.2 | 2.4 -> 1.2 | speed up to 1160, drag 76, accel +2135 Y: vertical flicks that snap upward |
| Flames | 133691891926583, 81454798257036, 7216855030, 11163763158 | 10-17.5/s (+ bursts of 66 and 150 on arrival) | 0.3-0.7 | 6-37 | accel +780..+877 Y: tall fast flame tongues |
| Smoke / debris | 7250560778, 133691891926583 | 1.4-5.6/s | 0.3-1.2 | 4-37 | grey and dark brown |
| PointLight | | Range 15, Brightness 2, `#ff722c` | | | Each patch lights the floor around it |

### Charge auras (shared `DragonChargeVFX_Lightning` / `FireballCharge_Lightning`, 8-stud ball welded to the head)

24-28 always-on emitters per aura, mostly LockedToPart: rays (RotSpeed -50..-500), 4 one-frame black/dark flickers (0.05 s, 50-75/s), shock rings (LE -2), swirl, symbol sprite (49.8 studs, B 25), auras that shrink 20 -> 2.8 (pulling inward), spin flipbooks (S2 only). The shrinking AURA sprites are what reads as "gathering". Rates 3-75/s, lifetimes 0.05-1.8 s.

### Orbs (`BezierCharge`, 18.8-stud invisible ball)

Seven trails between two attachments 2 studs apart (FaceCamera, lifetimes 0.05-0.55 s, Brightness 0-100, textures 90005435621636, 121958197503903, 82916118448327, 121314477623157, 111054806410228, 6091474388, 11547159458, colour orange -> dark red -> black over the trail). Three very short (0.05-0.14 s) bright trails make the hot head of the streak; four longer (0.15-0.55 s) darker trails make the tail. WidthScale tapers to 0 at the end.

### S2 shot burst (`ShootVFX`, 33 emitters)

| Role | Emitters | Textures | Count | Notes |
|---|---|---|---|---|
| Speed streaks | Impact x3 | 129238107177914, 89336281498216 | 1-2 | speed 450-950, lifetime 0.07-0.14, size 47-57: drawn as one long streak along the breath |
| Spinning wind | 8 wind sprites + White Slash + Slash14 | 139946503438976, 72044701323550, 123609695630744, 108159585520170, 127670412975280, 13712001094, 17069522501 | 1-3, five delayed 0.05 s | sizes ~99 studs, RotSpeed up to 2333 |
| Shock | shockwave (LE -3), Wind x2 (speed 240-270) | 123667589944968, 15347951850, 73506891738239 | 1 | |
| Ground blast 13 studs below | rocks (24), smoke x2, Dust (7), IMPACTFAST x2 (black 0 -> 96 in 0.065 s) | 117426125902934, 99627047356058, 92314732309853, 92784624481198, 10039693328, 17524077902 | 1-24 | rocks speed 100-500, accel -182 Y |

## Beams / trails

No beams. Trails only on the orbs (above). The breath is a particle stream on a welded part, not a beam.

## Sound

| Sound | Id | Settings | When | Why |
|---|---|---|---|---|
| Start | 139152618503489 | RollOffMinDistance 200, InverseTapered | 0 s | Full volume within 200 studs: a boss cue for the whole arena |
| Lightning start | 18650085033 | vol 0.75, RollOffMinDistance 600 | S2 charge, 3.4 s | |
| Fire | 121918293848935 | RollOffMinDistance 200, InverseTapered | 4.73 s | Main shot |
| Stormbringer lightning (+ child sound) | 77466238060375, 136936729151176 | | unused by this script | |

No sound is attached to the breath itself beyond these; the mouth puff and burn patches are silent.

## Scripting technique

- **Welded breath with a per-frame ground probe.** The breath part is welded to the head (rotated 180 deg and offset so its 62-stud length extends forward of the mouth). A Heartbeat connection casts a 92-stud ray from the head along its look vector jittered by +-5 deg pitch, +-12 deg yaw, +-5 deg roll each frame. On a hit, a burn patch spawns only if at least 0.1 s has passed and the hit is more than 17.5 studs from the previous patch. This gives an evenly spaced trail of hazards along wherever the dragon actually aims.
- **Start/stop closure.** The breath starter returns a stop function that disconnects the probe, hides the emitters and schedules destruction 3 s later so live particles finish.
- **Bezier charge orbs.** Each orb starts at a random point inside a 120-stud cube around the head. The control point is placed 40% of the way to the target with a random +-35 stud lateral offset in the start-to-target frame. Progress advances 4.75 per second (0.21 s flight) and the target position is re-read every frame, so orbs still hit a moving head.
- **Stage variants** swap templates (fire vs lightning) rather than parameters, and the S2 branch adds the screen grade, impact frame and shot burst.
- **Screen grade** is built from new ColorCorrection and Bloom instances tweened in and out, then destroyed.

Reusable snippet (homing Bezier orb):

```lua
local RunService = game:GetService("RunService")

local function quadBezier(t: number, a: Vector3, b: Vector3, c: Vector3): Vector3
	local ab = a:Lerp(b, t)
	local bc = b:Lerp(c, t)
	return ab:Lerp(bc, t)
end

local function launchHomingOrb(orb: BasePart, from: Vector3, target: BasePart, flightTime: number, spread: number)
	local rng = Random.new()
	local toTarget = target.Position - from
	local frame = CFrame.lookAt(from, target.Position)
	local control = (frame * CFrame.new(
		rng:NextNumber(-spread, spread),
		rng:NextNumber(-spread, spread),
		-toTarget.Magnitude * 0.4
	)).Position

	orb.Anchored = true
	orb.CFrame = CFrame.new(from)
	orb.Parent = workspace.Debris

	local progress = 0
	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt)
		progress = math.min(progress + dt / flightTime, 1)
		local position = quadBezier(progress, from, control, target.Position) -- re-read target each frame
		orb.CFrame = CFrame.lookAt(position, position + (position - orb.Position)) -- face travel so trails align
		if progress >= 1 then
			connection:Disconnect()
			task.delay(0.6, orb.Destroy, orb) -- let trails finish
		end
	end)
end
```

Spaced hazard placement along a sweeping ray:

```lua
local function makeHazardSpacer(minInterval: number, minSpacing: number)
	local lastTime = -math.huge
	local lastPosition: Vector3? = nil
	return function(hitPosition: Vector3): boolean
		local now = os.clock()
		if now - lastTime < minInterval then
			return false
		end
		if lastPosition and (lastPosition - hitPosition).Magnitude <= minSpacing then
			return false
		end
		lastTime, lastPosition = now, hitPosition
		return true
	end
end
```

## Why it works / what to steal

1. Two-breath structure: a short 1.1 s warning sweep with a 6-intensity shake, then 1.2 s charge, then the real 2.2 s stream. Players learn the attack's reach from the first sweep.
2. Hazards placed by raycast with both time (0.1 s) and distance (17.5 studs) spacing: even coverage regardless of sweep speed, bounded patch count.
3. Charge = things flowing in: orbs on curved paths into the head plus aura sprites that shrink 20 -> 2.8 studs.
4. Stage upgrade adds screen language (impact frame, grade, bloom) and swaps textures, but keeps timings identical so learned dodges still apply.
5. Bloom with Threshold 1 for a 0.75 s pulse: only HDR fire glows.
6. Sustained shake with blur for the duration of a channelled attack, range set to the arena (700 studs).
7. Dark smoke sheath (`#181818`, ~38% max opacity) around bright fire for contrast at a distance.
8. Low TimeScale (0.15-0.4) on mouth flipbooks for a heavy, slow burn.
9. Short bright trails plus longer dark trails on one moving part give a hot-head, cooling-tail streak.
10. Emitters left Enabled in the template, so showing or hiding the part is the on/off switch for the whole stream.

## Flaws / anti-patterns

- No camera distance cull and very wide shake ranges: correct for a boss, but every client pays for ~36 streaming emitters, up to 8 orbs and many 23-stud burn patches.
- The impact frame highlights the entire workspace black by parenting a Highlight there for 0.042 s; heavy on low-end devices (inferred) and blinds anyone not looking at the dragon.
- The S1 charge parents the aura to the head before creating the weld; S2 parents it to the debris folder. Inconsistent but harmless.
- Asset naming is inverted: the lower stage uses templates named `_Lightning` and the upper stage both lightning and non-lightning names.
- The `Flipbook` attribute list and newer-tool attributes on `ShootVFX` and the Bezier template (`Duration` range, `Easing_Curve`, `EmitOnFinish`) are not read by the legacy helper or by this script.
- Two sounds in the module are never played.
- The module yields 5 s at the end for no reason; callers that wait on it are held until 11.95 s.
- Orbs and breath reference `HeadBox` every frame without checking it still exists (dragon death mid-attack errors in the Heartbeat).

## Gaps

- `SetVFXVisible` is not in the files studied; treated as "toggle all emitters/trails off" from use.
- The orientation of mesh layers in `ShootVFX` relative to the mouth depends on `HeadBox`'s facing, which is not in the extract; the breath raycast implies it faces the breath direction. Several Start/End layers then sit between the mouth and the neck rather than in front of the mouth; this could not be verified.
- `ImpactFrameCorrection` (the colour correction template used by the impact frame) values are not shown in the dispatcher.
