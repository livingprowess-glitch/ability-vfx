# SecondBurnerFinger

Family: Second / Third / Fourth BurnerFinger are three tiers of one fire kit (same variant-colour key, same caster-anchored
placement, same flash + contrast + shake punctuation). See "Family" at the bottom for what is shared and how it escalates.

## 1. What the player sees

The caster snaps a "finger gun" forward: a red-orange muzzle burst 3.5 studs in front of the chest, a 15-stud column of
spinning crescents and rings down the lane, wind sheets peeling back along both sides, and a strip of ground fire that
burns for 0.8 s where the shot passed. Category: **short-range beam / muzzle blast with ground residue** (instant, no
travelling projectile; the "shot" is one frame of layered bursts spread along a line).

## 2. Timeline

Args: `p.Character`, `p.AbilityVariant` (recolour key), `p.Speed` (animation speed multiplier; only the one wait is
divided by it), `p.SpawnCF` (read, unused). `S` below = `p.Speed`.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `Start` (invisible 3.7 x 1.5 x 4.2 part) into workspace.Debris | CFrame = HRP * (0, 0, -3.5) * Angles(0, -90, -90 deg). Lifetime 4 s |
| 0 | Variant recolour of `Start` and every descendant | all emitters/lights/part colour replaced by the variant colour or sequence |
| 0 | `EmitParticles(Start)` | ~170 emitters across 13 attachments + welded column part, all `EmitDelay = 0`, counts 1-75 |
| 0 | Sounds `Burn` + `Gunshot`, parented to `Start` | see Sound |
| 0 | Screen flash | to transparency 0.65, in 0.015 s, hold 0.005 s, out 0.015 s (0.035 s total), colour = `Start.Color` after recolour |
| 0 | ContrastFlash | colour-correction spike, 0.1 s in, starts returning at 0.05 s, gone by 0.25 s |
| 0 | Camera shake at `Start.Position` | Duration 0.4, Intensity 50, Range 60 |
| 0.083 / S | Clone `fallback` (back-blast at feet) | HRP * (0, -2.7, 0.25); 9 emitters, 22 particles total; lifetime 4 s |
| 0.083 / S | Clone `beams` part, enable 6 wind beams | HRP * (0, 1.33, -15). Each beam: Brightness 0 -> 0.5 over 0.25 s, then -> 0 over 0.3 s. Lifetime 4 s |
| 0.083 / S | Raycast down 8 studs from HRP * (0, 0, -15) | excludes workspace.Living and workspace.Debris |
| 0.083 / S (if hit) | Clone `fire` strip (8.1 x 0.3 x 19.3) | rotation = HRP, position = hit + (0, 0.35, 0). 12 emitters set `Enabled = true` (rates 4.8-63.6/s). `loop` sound, cut at +0.8 s. Lifetime 3 s |
| 0.883 / S* | Fire strip shutdown | emitters `Enabled = false`; PointLight Brightness 5 -> 0 and Range 10 -> 0 over 0.35 s |
| ~2.9 | Last fire/ember particle dies | longest lifetime in the strip is 2.0 s |
| 3.08 / 4.0 / 4.08 | Destroy `fire` / `Start` / `fallback` + `beams` | |

*The 0.8 s burn and the 0.25/0.3 s beam tweens are not divided by Speed; only the 0.083 wind-up is.

Total: about 0.9 s of active effect, 2.9 s until the last particle, 4.1 s to full cleanup.

Why 0.083 s: it is 5 frames at 60 fps. The muzzle burst lands on the animation's snap frame, and the recoil wind,
the lane beams and the fire arrive 5 frames later so the eye reads "flash, then consequence" instead of one blob
(inferred; the wait is the only thing separating the two groups).

## 3. Camera, screen and lighting

| Effect | Numbers | Why at this moment |
|---|---|---|
| Screen flash | full-screen frame tinted the variant colour, peaks at 35 % opacity (transparency 0.65), 0.015 in / 0.005 hold / 0.015 out | A 2-frame tint is the impact frame. 35 % keeps the world visible so it does not blind a third player nearby. Tinted with the ability colour so the flash belongs to the fire, not a generic white |
| ContrastFlash | ColorCorrection tweened to Brightness +0.1, Contrast +2, Saturation -1, tint RGB 163; 0.1 s linear in, reversed from 0.05 s, instance destroyed at 0.25 s | Desaturated high-contrast frame gives the manga "ink" impact frame. Fired by every client that runs the module, with no range check (see flaws) |
| Shake | Intensity 50 -> shaker magnitude 2.5 (intensity x 0.05), roughness 9, fade-in 0.02 s, position influence 0.55, rotation influence 0.18, held 0.4 s then fades. Only if the local character is within 60 studs of `Start` | Longest shake in the tier relative to how small the move is: it sells recoil. Distance gate means spectators far away keep a steady camera |
| PointLight on fire strip | colour #ff4b27, Brightness 5, Range 10, tweened to 0/0 over 0.35 s starting at 0.8 s | The only dynamic light. It sits on the ground strip, not the muzzle, because the muzzle is a 0.1-0.3 s event that the screen flash already covers; the light is for the lingering burn where it can actually be seen on the floor |

No FOV change, no blur, no highlight.

## 4. Mesh VFX

None. This tier is 100 % particles + beams. The Third and Fourth tiers add Start/End mesh tweens; see Family.

## 5. Particle stack

All on the `Start` part unless noted. The part is rotated so its local -Y points down the lane (forward) and the
attachments are rotated +-90 deg about X so that `VelocityPerpendicular` discs face the lane direction (rings you look
*through*, like a gun barrel) while `VelocityParallel` streaks fly outward. Default colour before recolour is a
saturated red-orange (#ff2a00 to #ff3e03); neutrals are grey #747474 or black.

### 5a. Core flash (2-8 frames)

| Emitter | Texture | Count | Life (s) | Size | Notes / why |
|---|---|---|---|---|---|
| Flash1 | 15446757636 (star flare) | 5 | 0.10-0.17 | 22.8 -> 0, front-loaded | Starts at max size and collapses: the brightest, biggest thing exists for 1-2 frames then gets out of the way. Brightness 5, ZOffset 2 |
| Flash | 10861714452 (flare) | 1 | 0.05 | 14.6 -> 0 | 3-frame flash, Brightness 12 |
| flash (x2) | 138354400511840, 18118762332 | 1, 2 | 0.07, 0.13 | 6.9 -> 0, 12.9 -> 0 | ZOffset 10.9 and 5 pull them in front of everything. The second uses LightEmission -2 (dark-edged) under a bright Brightness 15 so it reads on bright maps too |
| glow (x2) | 14045123768 (soft glow) | 1 each | 0.08-0.16, 0.15-0.29 | 0 -> 40, 0 -> 23 | Transparency starts at 0.69: a wide faint bloom, ZOffset negative so it sits behind the core |
| Hers / His | 17576286921 (4x4 flipbook burst) | 1 each | 0.4, 0.2 | 11.3, 7.5 constant | Brightness 40. One lane-facing, one camera-facing copy of the same flipbook so the burst has a shape from any angle |
| impact (x2) | 110121077668891, 117030977127874 | 1 each | 0.06 | 0 -> 5.7 -> 2 -> 11.2 -> 1.1 | Size curve pulses twice in 4 frames: a strobe. LightEmission -2 with Brightness 25 |

### 5b. Lane rings and crescents (the "barrel" read)

| Emitter group | Textures | Count | Life (s) | Size | Notes / why |
|---|---|---|---|---|---|
| shock / shock1-3 (about 14 emitters) | 126755071876766, 70839003017395, 86909596823538, 140362134524123, 74406026456360, 87860081484419, 91317851614358, 79011503859879 | 1-2 each | 0.11-0.56 (two to 1.5) | 0 -> 11-17.6, ease-out | Grey #747474, start transparency 0.475 -> 0.84 by 29 % of life. Speed 0, `VelocityPerpendicular`, SpreadAngle 40 so each ring tilts a little. Mix of LightEmission +1, 0 and -1 on the same curve: additive, normal and dark copies stacked gives a ring with a bright rim and a dark rim, which reads on both light and dark backgrounds |
| cresc | 99188828191044 | 2, 4 | 0.19-0.46 | 0 -> 8.8-15 | Opaque at birth, 0.57 by 23 % |
| crescent / swirl / BeanCrescent | 12775379815, 15467217590, 14915920641, 13634052022 | 1-7 | 0.3-1.6 | 0 -> 9-13 | RotSpeed -705 on the big one: spin is what makes a still texture read as rotating gas |
| impactwave 1-3 | 13634052022, 14000237845 | 5 each | 0.13-0.38 | 0 -> 2.8-6.6 | Red, Brightness 16-25, negative Speed (-5 to -19) so they drift back toward the caster: recoil |
| Welded column `Start.Part` (0.5 x 0.5 x 14.6, centred 8.7 studs ahead of `Start`) | 14519345632, 14519314269, 12362620159, 12544256293, 13759144942, 14519333454, 15224707320, 11037291778, 13427527750, 14378494575, 15811890822, 14406786713, 11895195022, 9572238730 | 1-8 each, 19 emitters, about 70 particles | 0.15-3.6 | 0 -> 5.5-20.6 | Emitters on a part emit from random points in its volume, so one burst scatters rings along 14.6 studs of lane with zero scripting. That is the whole "beam". RotSpeed up to +-1022 deg/s, mostly `LockedToPart`, half red (#c12405 to #db2905), half grey/black |

### 5c. Sparks, streaks, speed lines

| Emitter | Texture | Count | Life | Speed / Drag | Size | Why |
|---|---|---|---|---|---|---|
| Specs | 10954163697 | 25 | 0.35-1 | 91-113 / 15 | 0 -> 1.2 -> 0 | `VelocityParallel`, spread 360: radial needle sparks. Drag 15 stops them within ~7 studs, so they pop out fast then hang |
| Starspop, Stars8765Q | 8187306179, 14565299450 | 17, 13 | 0.2-1 | 27-130 / 10, accel y -12 | 0.5 -> 0 with a second bump at 70 % | Twinkle (size dips to 0 at 43 % and returns). ZOffset 7 and 3.5 to stay in front |
| Stripe / Stripes | 6763679282 | 25, 10 | 0.13-0.3 | 9-92 / 0-4 | 0 -> 5.1 or 2.7 -> 0 | Short radial lines, size envelope +-100 % for varied lengths |
| Sparks, Sparks2, Sparks3 | 15526320791, 11349678373 | 8, 8, 15 | 0.25-0.49 | 22-134 / 16.2 | 1.3-1.5 -> 0 | Squash 2-3 stretches them along velocity |
| speedlines | 17657522953 | 4 | 0.06-0.11 | 292 / 16 | 0 -> 18 -> 0 | Black, 4-6 frames, Squash to -3. The fastest element in the effect: pure directional cue |
| "3" (x3, direct children) | 119049425726439, 18116056206, 75912174763396 | 2, 4, 2 | 0.23-0.34 | 30-55 | 4.5-5 -> 1.7-1.9 | Black streaks, SpreadAngle 2, Squash up to 3 |
| "8" (x2, direct children) | 129553614573641, 18681801468 | 5, 5 | 0.04-0.43 | 92 | 0 -> 4-7 -> 0 | Red, Brightness 35 with LightEmission -8/-10: hard-edged saturated darts |
| "25" | 10111094276 | 25 | 0.1-0.3 | 12-175 / 10 | 0 -> 1 -> 0 | Colour ramps orange #ff6923 -> black |

### 5d. Fire body

| Emitter | Texture | Count | Life | Notes |
|---|---|---|---|---|
| Realistic | 14867391641 (4x4 flame, 32 fps) | 1 | 0.6 | Size 0 -> 7.4, Brightness 25, colour #ff5703 -> #ff0000 |
| AmbienceSmoke2 | 14931066686 (4x4) | 1 | 0.7 | 0 -> 12.8, Squash 1.5, Speed 42 |
| Fire / Fire3 / Blast / smokex | 16589634030, 15467188159, 11845281419, 11197617950 | 7, 5, 12, 8 | 0.15-0.6 | Size 1.7-4.3, Speed 9-94 with Drag 6-14, Brightness 8-25 |
| Glow | 14675811592 | 1 | 0.6 | 0 -> 18.7, LightEmission 0.85, linear fade |

Only about 35 fire-textured particles: the fire read comes from colour and the ground strip, not from a wall of flame.

### 5e. Smoke and dust

| Emitter | Texture | Count | Life | Speed / Drag | Notes |
|---|---|---|---|---|---|
| Dust, Dust2x | 16177865281, 16177865104 | 75 each | 0.5-1.0 | 56-88 / 15.7, accel y +25 | Black, transparency 0.7-0.81 at birth. High count is safe because each puff is nearly invisible; together they give a dark halo that makes the red core look brighter by contrast |
| Dust3 | 10034873151 (8x8) | 70 | 0.26-0.36 | 17-31 / 11.8 | Black, starts fully transparent, peaks 0.77 |
| WhiteDust x3 / BlackDust x3 | 11822996479, 11871320339 | 8-12 each | 0.7-1.24 | 14-41 / 5.7 | Same emitter duplicated in white and black: paired light/dark puffs give volume without lighting |
| airSmoke | 11702414578 | 15 | 1.2-1.9 | 18-55 / 7.8 | Longest-lived smoke in the burst, peak opacity only 15 % |
| Smoke1-4 (`Fx`) | 10032760411, 14850591400, 15574235597, 13123716816 | 12 each | 0.2-1.0 | 0.5-90 / 5.6 | Grey rings blown down the lane, SpreadAngle 5 |
| smoke (x2) | 112139255789515 | 4, 12 | 0.09-0.52 | up to 264-489 / 28-53 | Extreme speed with extreme drag = a puff that teleports ~9 studs then freezes. Cheap way to get a "shot out" shape |

### 5f. Back-blast (`fallback`, t = 0.083)

9 emitters, 22 particles, at the caster's feet 0.25 studs behind: grey/white wind rings (tex 95143770508905,
74406026456360, 111453160791180, 95752524558827, 94660750010418, 85563186076856) sized 0 -> 8-13.7 over 0.15-1.4 s at
60-85 % transparency, plus small smoke puffs on a Disc shape (tex 93675353995344, 109202189790588, 79034116104407,
speed 6-84, drag 6.5-10.6). Not recoloured: it is neutral dust. Why: every forward force gets an equal backward one;
a low-opacity ring at the feet anchors the caster to the ground and sells recoil without covering the character.

### 5g. Ground fire strip (`fire`, 0.083 -> 0.883, continuous)

| Emitter | Texture | Rate (/s) | Life | Size | Notes |
|---|---|---|---|---|---|
| Flame (x2) | 133691891926583 (4x4 one-shot) | 14.5, 4.8 | 0.61 | 0 -> 2.3 (+-2.3) | Brightness 25. One Disc/Surface shaped, one `VelocityParallel` with ZOffset 4.1 |
| afterfire embers | 10205180639 | 12.1 | 0.45-1.94 | 0 -> 1.05 -> 0 | Accel y +7.75, drag 9.7, Brightness 35, LightEmission -1 |
| afterfire tongues (x3) | 16192772255, 14774464220, 17410548229 | 13.3, 18.9, 13.8 | 0.15-0.98 | 0 -> 1.3-2.4 | Squash up to 2.2, Brightness 15-50 |
| afterfire heat haze (x3) | 11841348746, 11871320339 | 38.8, 63.6, 24.2 | 0.07-0.5 | 0 -> 4-4.9 | Brightness 0 with LightEmission 0.4-0.6, accel y +22 to +43, peak opacity ~50 %: dark rising licks |
| Black smoke (x3) | 71746990601828, 133691891926583 | 8.8, 6.6, 6.6 | 0.95-2.0 | 2.2-3 -> 5.5-7.6 | Speed under 5; transparency 0.93 -> 1 (two of them) |

About 240 particles/s over an 8 x 19 stud footprint for 0.8 s (~190 total). Low per-emitter rates on a large part is
why it looks like scattered patches of burning ground rather than a carpet.

## 6. Beams, sound, scripting

### Beams (`beams` part, 6 beams, 3 per side, mirrored)

Attachment0 sits 3.45 studs to the side and ~27 studs ahead of the caster; Attachment1 sits 8.2 studs to the side and
~1.5 studs behind the caster (15 deg roll outward). So each side is one long curved sheet from the far end of the lane
back past the caster, narrow far away and wide near.

| Beam | Texture | Width0 -> Width1 | CurveSize0 / 1 | Colour | Transparency | Other |
|---|---|---|---|---|---|---|
| Beam1 | 9421376345 (wind streaks) | 4.8 -> 30 | +-2 / 1.44 or -4.32 | #bfbfbf -> black | 1, 0.5 mid, 1 | TextureLength 0.35, 30 segments |
| Beam | 81826322087196 | 4.8 -> 13 | +-2 / -4.32 or 1.44 | white -> black | 1, 0.5 mid, 1 | TextureLength 0.7 |
| 2 | 16154240736 (thin lines) | 0.56 -> 25 | +-2 / -+2 | #363636 | opaque only from 20 % to 43 % of length | TextureLength 0.2, 40 segments, ZOffset 1 |

All LightEmission 1 and authored at Brightness 0 (invisible when additive). The script only animates Brightness:
0 -> 0.5 in 0.25 s, then 0.5 -> 0 in 0.3 s. Why Brightness instead of Transparency: with LightEmission 1 a beam's
contribution scales with Brightness, so one number fades the whole beam and the hand-authored transparency sequence
(soft ends) is left untouched. The `TextureSpeed = 1` goal in both tweens equals the authored value, so the scroll
speed never actually changes.

Why this shape: the widening toward the caster is perspective forcing. From the usual behind-the-shoulder camera the
sheets look like air being pushed out of the lane, and the white-to-black colour ramp on an additive beam is a free
second fade along the length.

### Sound

| Sound | Id | Speed | Volume | When | Role |
|---|---|---|---|---|---|
| Gunshot | 801129539 | 1.5 | 1.35 | t = 0 | Transient. Pitched up 50 % so a stock gunshot becomes a short crack |
| Burn | 698224146 | 1.35 | 1.0 | t = 0 | Fire whoosh body under the crack |
| loop | 7978653185 | 1.5 | 0.4 | 0.083 -> 0.883 | Crackle bed on the ground strip, destroyed after 0.8 s with the emitters (hard cut, no fade) |

Two layered one-shots (click + body) on the same frame, both parented to the muzzle part for 3D falloff. The helper
clones each Sound, plays it and destroys the clone on `Ended`.

### Scripting technique

- **Everything is anchored to the caster's root CFrame at fire time.** Nothing is welded or followed; the muzzle,
  back-blast, beams and fire are world-space clones. Fine for a 0.1 s move.
- **One invisible part = one burst.** All emitters under `Start` fire through the generic emit walker
  (`EmitCount`/`EmitDelay` attributes). A second part welded 8.7 studs ahead turns a point burst into a line burst.
- **Ground snap by raycast.** 8 studs straight down from a point 15 studs ahead, excluding characters and debris.
  If there is no ground (ledge, air) the fire is skipped and the rest still plays. The strip keeps the caster's
  rotation; it does not align to the surface normal.
- **Variant recolour.** One call recolours every emitter, beam, trail, light, decal and part colour under the clone
  from an ability/variant table. Instances tagged `DontColor` are skipped, `AltColor` gets a secondary colour. This
  is why the neutral dust lives in a separate, un-recoloured part (`fallback`) and why the grey shock rings (which do
  get recoloured here) are authored grey: under a variant they become that colour's rings.

Generic version of the line-burst + ground-residue pattern:

```lua
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Exclude

local function emitAll(root: Instance)
	for _, d in root:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			local count = d:GetAttribute("EmitCount") or 1
			task.delay(d:GetAttribute("EmitDelay") or 0, function()
				d:Emit(count)
			end)
		end
	end
end

local function muzzleBlast(rootCF: CFrame, assets: Folder, ignore: { Instance })
	local muzzle = assets.Muzzle:Clone()
	muzzle.CFrame = rootCF * CFrame.new(0, 0, -3.5)
	muzzle.Parent = workspace
	Debris:AddItem(muzzle, 4)
	emitAll(muzzle)

	task.wait(5 / 60) -- consequence lands five frames after the flash

	groundParams.FilterDescendantsInstances = ignore
	local probe = (rootCF * CFrame.new(0, 0, -15)).Position
	local hit = workspace:Raycast(probe, Vector3.new(0, -8, 0), groundParams)
	if not hit then
		return
	end

	local residue = assets.GroundFire:Clone()
	residue.CFrame = rootCF.Rotation + hit.Position + Vector3.new(0, 0.35, 0)
	residue.Parent = workspace
	Debris:AddItem(residue, 3)
	for _, d in residue:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d.Enabled = true
		end
	end

	task.delay(0.8, function()
		for _, d in residue:GetDescendants() do
			if d:IsA("ParticleEmitter") then
				d.Enabled = false
			elseif d:IsA("PointLight") then
				TweenService:Create(d, TweenInfo.new(0.35), { Brightness = 0, Range = 0 }):Play()
			end
		end
	end)
end
```

## 7. Why it works / what to steal

1. Put the whole impact on frame 0: burst, two sounds, tinted flash, contrast spike and shake are all issued before
   the first yield. Then delay the consequences (recoil dust, lane wind, ground fire) by 5 frames (0.083 s).
2. Build a "beam" without a beam: weld a thin part of the lane's length (14.6 studs) to the muzzle and give it ring
   and crescent emitters with Speed 0, `VelocityPerpendicular`, `LockedToPart`. One `Emit` scatters 70 rings down the lane.
3. Stack each ring three ways on one size/transparency curve: LightEmission +1, 0 and -1. Bright rim + dark rim reads
   on any background.
4. Flash sprites start at maximum size and shrink to 0 in 0.05-0.17 s. Everything else starts at 0 and eases out to
   full size within the first 20-30 % of life.
5. High speed with high drag (speed 90-490, drag 15-53) for anything that should "pop out then hang".
6. Dark dust at 70-80 % transparency in large counts (75 per emitter) around a saturated core raises perceived
   brightness without adding more bright particles.
7. Fade additive beams with Brightness (0 -> 0.5 -> 0, 0.25 s up, 0.3 s down), leaving the transparency sequence for
   the spatial falloff.
8. Residue is cheap and long: 0.8 s of low-rate emitters (5-64/s each) over a big footprint, plus one PointLight
   (Brightness 5, Range 10) that fades over 0.35 s when the emitters stop.
9. Keep neutral dust in a separate part that is not passed to the recolour call.
10. Short screen flash numbers to reuse: 0.015 in, 0.005 hold, 0.015 out, peak opacity 35 %, tinted with the ability colour.

### Flaws / anti-patterns

- ContrastFlash and the screen flash have no distance or ownership check; every client that receives the effect gets
  a full-screen flash even if the caster is off-screen but in replication range. Only the shake is range-gated (60).
- About 170 emitters and roughly 900 particles in one frame for a basic move. The 3 x 75-count dust emitters are
  mostly invisible; halving them would not change the look.
- The `burnMark` asset (6 ground decal-style emitters: scorch tex 2828069358, cracks 99197004872210 / 17137667240,
  floor 138241506642100 / 99911247720869, life up to 3.2 s) is in the module and never spawned. Dead content, and the
  move loses its scorch mark.
- `Speed` only scales the 0.083 wait; the 0.8 s burn does not shorten with a faster animation.
- Leftover names from other kits (`BlueCrescent`, `BlueDust2`, `isHaki` attributes) on red fire emitters: the stack was
  assembled by copy-paste. Harmless at runtime, confusing to maintain.
- The loop sound is cut hard at 0.8 s rather than faded.
- The fire strip ignores the surface normal, so on slopes it floats or clips.

## Family: what the three tiers share and how they escalate

Shared: variant recolour under one ability key; all placement relative to the root part at fire time; cleanup by
timed destroy (2-10 s); the punctuation trio (tinted screen flash 0.015/0.005/0.015 at 35 %, ContrastFlash, ranged
shake); the same shock-ring stack (tex 126755071876766 / 70839003017395 / 86909596823538 / 140362134524123 /
99188828191044); the same 6-beam wind rig (Second and Fourth; Fourth's is scaled 2.6x); PointLight #ff4b27 range 10.

| | Second | Third | Fourth |
|---|---|---|---|
| Shape | 15-stud lane shot | two 360-degree slashes around the caster | clap, 1.2 s charge, 90-stud flame beam |
| Length to last hit | 0.08 s | 0.55 s | 1.37 s |
| Beats | 1 | 2 (+ a 0.2 s hand flourish between) | 3 (clap, charge, release) |
| Shake (intensity / duration / range) | 50 / 0.4 / 60 | 50 / 0.25 / 60, twice | 60 / 0.4 / 60 then 75 / 0.5 / 80 |
| Mesh layers | 0 | 4 + 4 (wind rings, 0.35-1.2 s) | 6 + 12 (rings to 35 studs, cones to 63 studs) |
| Beams | 6 wind | 0 | 5 flame (width 50) + 6 wind + 10 hand |
| Follows character | no | hand flourish only | hand flames parented to the character |
| Residue | 0.8 s ground strip + light | none | 1.0 s floor ring during the charge |

The escalation rule: each tier adds one more beat of anticipation and one more class of geometry, and raises reach
(15 -> ~12 radius -> 90 studs) and shake, rather than just adding particles to the same shape.

## Gaps

- The dispatcher's generic `Tween` effect type was not located in the extract; easing for the beam and light tweens
  is assumed to be the TweenInfo default (Quad Out).
- Whether `Start.Part` is anchored is not in the dump; the lane column following `Start` when its CFrame is set
  relies on the WeldConstraint with unanchored parts (inferred).
- Texture contents are described from emitter names and settings; the images themselves were not viewed.
