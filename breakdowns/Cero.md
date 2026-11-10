# Cero — sustained energy beam (scalable, recolourable)

## 1. What the player sees
A thick neon beam snaps out of a point in about 0.19 s, holds for roughly 0.86 s while its cross-section throbs at ~4 Hz and a
shell mesh spins around it, then pinches down to a line and fades over 0.5 s. Along its whole length it tears the ground:
two dust walls, rocks, curved wind beams, lightning and speed-lines inside the beam volume.

Category: **beam** (held, not a projectile). One prefab (`CeroFX`, 69 emitters, 60+ beams, 7 mesh parts) serves every
size and colour of this attack: the script rescales and recolours it at fire time.

## 2. Timeline

Args: `StartCF` (muzzle CFrame, -Z is the beam direction), `ZSize` (length, authored for 110), `XSize` (diameter, authored
for 25), `ReiatsuColor` (Color3), optional `FadeInSpeed` (default 1), `IdleSpeed` (default 1), `Duration` (default
0.857 s = 6/7 s), `FadeOutDuration` (default 0.5), `DisableParticles` (bool), `ClientEffects` (dispatcher, used for tweens).
Skipped entirely if the camera is more than 900 studs from the muzzle.

Derived scales: `L = ZSize/110`, `W = XSize/25`, `avg = (L+W)/2`, beam-width scale `max(0.25, W)`.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone prefab, pivot to StartCF, resize, recolour, compress, parent to workspace.Debris | see section 6; all work is done before parenting so nothing pops |
| 0 | All 69 emitters start emitting (they are authored `Enabled=true`, nothing calls `Emit`) | rates 1-169 /s, see section 5 |
| 0 -> 0.19/F | 3 core cylinders tween from 12.5 % size at the muzzle to full size and final CFrame | default tween = Sine InOut |
| 0 -> 0.20/F | Every attachment that was moved tweens from compressed to final Position | Sine InOut; this is what makes the beams "extend" |
| 0 -> 0.18-0.28/F | 4 shock meshes tween from 35 % size at the muzzle to full size/CFrame | Quad Out, per-mesh `Duration` attr (0.18, 0.28, 0.27, 0.18) |
| 0 -> Duration x 1.425 | Same meshes fade Transparency -> 1 (ColorPart -> 0.5 only) | Quad Out, 0.26-0.40 s |
| 0.19/F | Heartbeat loop starts: core pulse + ColorPart spin | +-5 studs on X and Y at 25 rad/s (3.98 Hz) x IdleSpeed; spin 28 rad/s (4.46 rev/s) about the beam axis |
| 0.19/F + Duration (1.05) | Cores tween X and Y size to 0 (length kept) | 0.19-0.23 s random per core, Sine InOut; pulse flag off |
| same | Every emitter, PointLight, Trail `Enabled=false`; every Beam Transparency -> 1; every visible part -> Transparency 1; ColorPart X size -> 0 | all over FadeOutDuration 0.5 s |
| +0.5 (1.55) | Heartbeat connection disconnected | spin continues through the fade so the shell never freezes |
| 5.0 | Whole clone destroyed | flat 5 s debris timer from spawn |

Visible length with defaults: about 1.55 s plus particle tails (longest lifetimes 3 s).
F = FadeInSpeed. The 0.857 s hold is 6/7 s, i.e. a whole number of animation frames at the game's animation rate (inferred).

## 3. Camera, screen and lighting
None in this module. No shake, flash, FOV or post effect; the caster's skill script is expected to add those (other modules
call a shake helper next to the beam call). The only screen-space trick is a `Highlight` parented to the first shock mesh
(fill black, FillTransparency 0.75, OutlineTransparency 1): it darkens the mesh silhouette through everything for the
0.26 s the mesh is visible, giving a dark-ring impact frame without touching Lighting. PointLights are handled in the
fade-out loop but the shipped prefab contains none.

## 4. Mesh VFX

Offsets are relative to the muzzle (prefab root), +forward = along the beam. Authored for a 110 x 25 beam.

### Core (three coaxial cylinders, mesh 14254104486, no texture)
| Layer | Material | Colour rule | Size (X, Y, Z) | Transparency | Why |
|---|---|---|---|---|---|
| White | Neon | input colour lerped 50 % to white | 0.84 W, 0.84 W, 0.92 ZSize | 0 | Hot centre. Lighter than the hue so the beam has a value gradient even though Neon ignores lighting |
| Red | Neon | input lerped 12.5 % to black | 1.01 W, 1.01 W, 0.98 ZSize | 0.45 | Saturated rim, 20 % wider than the core, see-through so the white reads through it |
| FF | ForceField, DoubleSided | input colour | same as Red | 0 | ForceField gives a fresnel edge and animated surface for free; it is what makes the cylinder look like energy and not a tube |

- Placement: centre at `StartCF * (0, 0, -(length/2) - 2)`, so the beam starts 2 studs in front of the muzzle and never
  clips the caster's hand. Lengths 0.92 and 0.98 of ZSize leave the far tip soft; the end is covered by `Morebeams`.
- Entry: each core starts at 12.5 % of its size, centred on the muzzle, and tweens size + CFrame for 0.19 s. Scaling all
  three axes from the muzzle reads as "balloons out and shoots forward" in one move; a length-only tween looks like a
  sliding rod.
- Hold: X and Y get `+5*sin(25t)` studs added every Heartbeat. On a 25-stud beam that is a +-20 % throb at 4 Hz, fast
  enough to read as vibration, slow enough not to strobe.
- Exit: X and Y -> 0 over 0.19-0.23 s (random per layer so the three shells do not close on the same frame), length kept:
  the beam thins to a line and vanishes. Transparency -> 1 runs in parallel over 0.5 s.

### Burst and shell meshes (folder `Meshes`, all Neon, no texture)
| Name | Mesh id | Colour | Final size | Final offset / rotation | Duration | Fade to | Read |
|---|---|---|---|---|---|---|---|
| Shock | 5922651859 | default grey + black Highlight | 90 x 35 x 35 | 49 forward, 2 up, yaw 90 | 0.18 | 1 at 0.26 s | long sleeve around the beam: the first-frame shock travelling down it |
| Shock | 5946435396 | default grey | 75 x 58 x 75 | 20 forward, 2 up, yaw 90 roll 90 | 0.28 | 1 at 0.40 s | wide ring near the muzzle, 2.3x the beam diameter: muzzle blast |
| Swirl | 6553284529 | #111111 | 27 x 90 x 27 | 49 forward, yaw 90 roll 90 | 0.27 | 1 at 0.38 s | near-black spiral wrapping the core: dark contrast against the neon |
| ColorPart | 5926607506 | input colour | 115 x 35 x 35 | 49 forward, yaw 90 | 0.18 | 0.5 (stays) | persistent shell, 1.4x beam diameter, spun at 4.46 rev/s, collapsed on exit |

- All four start at 35 % size, positioned and oriented exactly on the muzzle CFrame, and tween to the final CFrame. Because
  the start orientation is the unrotated muzzle frame and the targets are rotated 90 degrees, each mesh also twists a
  quarter turn while it expands. That twist is free motion; nobody authored a rotation keyframe.
- Quad Out for the meshes versus Sine InOut for the core: the shock layers lead (fast start), the core follows. The fade
  runs 1.425x longer than the grow so the mesh is still faintly visible after it stops moving, which avoids a hard pop.
- Three of four are one-shot (gone by 0.4 s); only the tinted shell persists. Rule visible here: grey/black burst meshes
  sell the launch, one tinted spinning mesh sells the hold.

## 5. Particle stack

Everything is rate-driven and runs for the full hold (about 1.05 s), then is switched off. At fire time every emitter gets
Speed and Size multiplied by `avg`, and colour replaced by the input colour (or its 50 %-black version when the emitter
name contains `_Dark`) unless tagged `DontColor`. With `DisableParticles` only the in-beam `Particles1` set survives.

### In-beam volume (`Particles1`, a box 1.6 W x 1.09 W x ZSize surrounding the beam)
| Emitter | Texture | Rate | Life | Speed | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| lightning | 15253677411, 2x2 | 90 | 0.02-0.05 | 0.13 | 38 -> 0 flickering 5 times | Brightness 15, LightEmission -1, ZOffset 3 | 1-3 frame arcs anywhere in the box; negative LightEmission keeps them dark-edged against neon |
| lightining | 15507657570 | 169 | 0.05-0.18 | 35-211, Drag 42 | 10.7 spikes down to 0 | VelocityParallel, Squash -0.74 -> 2.1 | highest rate in the prefab: constant crackle |
| lightining | 15058102581, 4x4 | 22.5 | 0.11-0.25 | -5 to -1 | 0.8 -> 7.9 | Locked, VelocityPerpendicular | slow growing arcs |
| ToonLightning / _Dark | 15648850661 / 13873815499, 4x4 @ 45 and 40 fps | 14 / 37 | 0.18 / 0.12 | ~0 | 5.6 / 7.2 | black and dark-tint, LightEmission -1 | drawn-style bolts; the dark copy gives a two-tone pair |
| lines (tint) | 16617585223, 4x4 | 35 | 0.10-0.16 | 10.5 forward | 0 -> 8, Squash 2 | Brightness 15, VelocityParallel | streaks flowing with the beam |
| lines (black) | 4704486269 | 25 | 0.05 | 0.2-4 | 22 -> 1, Squash 2 -> 3 | Brightness 0, LightEmission -2, Disc | black needles for contrast |
| fs x5 | 73555556502783, 118922938180876, 124433484891899, 79225481976854, 91574638693550 | 4 each | 0.10-0.32 | 39-117 backward | 19-31 -> 0.9 | Transparency steps 1/0/1/0 four times | large streak cards that strobe on and off 4 times in their life: reads as flicker without extra emitters |
| Speedlines x2 | 11762072190 | 20 | 0.05 | 0.01 | 0 -> 5 / 7 | Brightness 50 / 500, LightEmission -25 / -15 | single-frame anime lines, one tinted one black |

### Ground sides (`Model`, pivoted 5.45 below and at mid-length; mirrored L and R parts whose length is set to 0.88 ZSize)
| Role | Emitter | Texture | Rate | Life | Speed / forces | Size | Notes |
|---|---|---|---|---|---|---|---|
| Edge lines | Lines, LinesS | 83204722515608, 2x2 | 125, 75 | 0.03-0.05, 0.1-0.3 | 0 / 5-25 | 10+-5 / 1+-1 | black, ZOffset 5, emitted from a 17-stud tall wall tilted 15 degrees outward |
| Dust wall | AV3, Dirt, Adds | 116535655897049, 15181680072 (4x4), 15926081829 (8x8) | 45, 15, 15 | 0.5-3 | 5-75 sideways, Drag 9, gravity -2.6 to -15 | 7-10, Adds 5 -> 35 | grey #9b9b9b, LightInfluence 0.5, ZOffset -5 so it sits behind the beam |
| Ground dust | dust | 10034873151, 8x8 | 9 | 0.5 | 25-44, Drag 9, gravity -31 | 1.6 -> 58 | carries `UseGroundColor` + `GrassColor` attrs: tinted from the floor by a shared helper elsewhere |
| Rocks | Rock x2 | 13386835990, 2x2 random | 25, 2 | 0.9-3 | 64-118 / 30-500, gravity -12 / -75 | 0 -> 0.5 -> 0 | brown-grey, RotSpeed +-100; tiny but long-lived, they are the last thing on screen |
| Smudge (centre strip 0.66 W wide, 0.81 ZSize long) | smoke, Smoke3, spec2, t, dust | 13717823765, 16867356453, 16879797476, 15740276373, 15733521585 | 0-27 | 0.35-2 | 123-640, Drag 6-15 | up to 20 | fast radial smoke and hot specs straight under the beam |

### Muzzle
| Role | Emitters | Rate | Key values |
|---|---|---|---|
| Wind rings (part `Smoke`, 2 behind and 4 below the muzzle) | Top, Wind29, Wind44, WindCre, Windy Crescent, cartoonysmoke1, circleshockwaveyy, winddflip34 | 3-6 each | VelocityPerpendicular rings fired forward at 22-382, Drag 5, size 0 -> 15-26, alpha floor 0.85-0.92 (very faint), life 0.5-2.7 |
| Back wash | Wind x2, Swirl, Shockwaves (15380148205, 15380148703) | 4 each | 0.8-288 backward, Drag 11, size 0 -> 22-27 |
| Sparks | Strike 13080042470 | 50 | Acceleration +2500 up (in a rotated frame), life 0.2-0.5, size 0.22 |
| Ground decals | Ground, Ground2, Ground3, Ring, shards x2 | 5-100 | Speed 0, VelocityPerpendicular, size 0 -> 17, life 0.05-1.2 |
| 45-degree side dust | Dust, AV3, Rock on two attachments yawed +-45 | 25-45 | 55-550 with Drag 9, size 25+-15 |
| Muzzle shock (part `Part`, 9 forward, 4 up) | Stars_Dark 10556525755, Shockwaves_Dark + Shockwaves 9710639706 | 8-15 | rings 0 -> 41 at 0-529 forward, Drag 5, life 0.05-0.58, ZOffset 3.4; one dark-tint, one black |
| Root (`FXPart`) | Shadow, 3 unnamed | 25, 100 | black 1-2 frame cards (life 0.01-0.1) at the origin: hides the beam's start point |

Why rate and not bursts: the beam's length and hold time are inputs, so a burst count could not be right for all of them.
Rate emitters cover any `Duration` automatically, and the box/part sizes are stretched so the density per stud is roughly
kept.

## 6. Beams, trails, sound, scripting

### Beams (all rate-less, visible from t=0; widths and CurveSize scaled by `max(0.25, W)`)
| Group | Count | Textures | Width | Curve | Notes |
|---|---|---|---|---|---|
| Core wrap `White.Beams.B1-B8` | 8 x 4 | 14364671068 (SupportGlow), 12281772313 (Lines), 14744893403 (Glow), 15834519803 (Back) | 50 / 13 / 35 / 5 | 15, -15 | eight attachment pairs rolled 45 degrees apart around the axis, each an S-curve end to end. TextureSpeed 5. Gives the cylinder soft glowing edges from every camera angle |
| `BezierBeams` Thin / Medium / Big | 6 | 13887267128, 15834519803, 13887263028, 13887264609 | 5-35 | 20-25 | FaceCamera, Brightness 35: bright arcs bowing off the surface |
| `AirBeams.Wind` | 1 | 13887267128 | 25 | 75, -25 | very faint (alpha 0.9), large bow, ends 25 studs off-axis |
| Ground side beams (L, R) | 3 + 2 each | 13887267128, 13712010899, 13887263028; front fans 16001877312, 16001866725 | 75 -> 15-45 | 5/-25, 35/-5 | lie along each dust wall, grey and black, widest at the far end |
| `Morebeams` at the far tip | 4 | 15730472775, 15730456222 | 0 -> 88 | 15 | flare back from the tip toward the caster: caps the beam end |
| `wbeam.Dash` at the muzzle | 4 | 16001866725, 16001877312 | 8 -> 35-49 | 0 | white-to-black V of wind on the ground behind the muzzle |

All beam Transparency sequences are `1 -> 0 (mid) -> 1`: both ends fade, so no attachment point is ever a visible seam.

### Sound
None in this module. Audio comes from the skill script.

### Technique: one prefab, any size
Order of operations (matters, because later steps read values set by earlier ones):
1. Pivot the clone to the muzzle. Resize the three cores and the particle box from `XSize`/`ZSize`, then re-CFrame each so
   its near face sits 2 studs ahead of the muzzle.
2. Multiply every Attachment.Position under the beam by `(W, W, L)`. Beams are attachment-driven, so this stretches all
   60+ beams with one loop and no per-beam code.
3. Multiply emitter Speed and Size by `avg`; multiply beam widths and curve sizes by `max(0.25, W)` (floor so thin
   beams do not lose their glow).
4. Recolour: flat ColorSequence of the input colour, darker variant for `_Dark` names, skip `DontColor` tags.
5. Record every attachment's final Position, and every core/mesh final Size and CFrame.
6. Compress: cores to 12.5 %, meshes to 35 %, both moved onto the muzzle, attachments scaled the same.
7. Parent, then tween everything back to the recorded values. The recorded table is the single source of truth for both
   the intro tween and the idle pulse baseline.

```lua
-- Generic "author at full size, compress, tween back" intro for a beam prefab.
local TweenService = game:GetService("TweenService")

local function playExtend(fx: Model, muzzle: CFrame, parts: {BasePart}, startScale: number, t: number)
	local goals = {}
	for _, part in parts do
		goals[part] = { Size = part.Size, CFrame = part.CFrame }
		part.Size *= startScale
		part.CFrame = muzzle
	end
	local attGoals = {}
	for _, d in fx:GetDescendants() do
		if d:IsA("Attachment") then
			attGoals[d] = d.Position
			d.Position *= startScale
		end
	end
	fx.Parent = workspace.Debris
	local info = TweenInfo.new(t, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for part, goal in goals do
		TweenService:Create(part, info, goal):Play()
	end
	for att, pos in attGoals do
		TweenService:Create(att, info, { Position = pos }):Play()
	end
	return goals -- keep: the idle pulse adds to these baselines
end
```

```lua
-- Idle throb + axial spin, driven by one Heartbeat connection.
local function runIdle(core: {BasePart}, base: {[BasePart]: Vector3}, shell: BasePart, shellCF: CFrame, hz: number, amp: number)
	local spin = 0
	return game:GetService("RunService").Heartbeat:Connect(function(dt)
		spin += dt * 28
		local s = math.sin(os.clock() * hz * 2 * math.pi) * amp
		for _, p in core do
			p.Size = base[p] + Vector3.new(s, s, 0)
		end
		shell.CFrame = shellCF * CFrame.Angles(spin, 0, 0)
	end)
end
```

Fade-out is a single class-switch loop over descendants: emitters/lights/trails off, beams tween a NumberSequence to 1,
parts tween Transparency to 1. No per-layer code, so adding a layer to the prefab needs no script change.

## 7. Why it works / what to steal
1. Build the beam at one reference size (here 110 x 25) and drive scale through attachment positions, emitter Speed/Size
   multipliers and beam width multipliers. One prefab then covers every variant.
2. Core = three coaxial shells: light Neon centre (0.84 d), 45 %-transparent saturated Neon (1.0 d), ForceField skin
   (1.0 d). Derive all three colours from one input: +50 % white, -12.5 % black, raw.
3. Start the beam 2 studs in front of the muzzle, and make the shells 92-98 % of the hit length; cap the far end with
   flare beams instead of a hard cylinder end.
4. Intro in 0.19-0.20 s: everything grows from a compressed copy at the muzzle. Shock meshes use Quad Out and finish
   between 0.18 and 0.28 s; their fade lasts 1.425x their grow.
5. Hold: pulse the cross-section about +-20 % at 4 Hz and spin a tinted shell at 4-5 rev/s. A held beam with no motion
   in the core looks like a prop.
6. Exit: collapse the cross-section to 0 in about 0.2 s (stagger layers by 0-40 ms), fade everything else over 0.5 s, keep
   the idle loop alive until the fade ends.
7. Pair every tinted layer with a black or dark copy (`_Dark` naming, black speed-lines, black shockwave ring, dark
   swirl mesh). The dark copies are what keep a neon beam readable against bright maps.
8. Use rate emitters for held effects; use naming (`_Dark`) and a tag (`DontColor`) as the recolour contract so artists
   control tinting without touching code.
9. Give every beam a `1 -> 0 -> 1` transparency so endpoints never show.
10. Put ground interaction in a separate sub-model pivoted to floor height and stretched to 0.88 of the length, so it
    can be dropped or re-raycast independently.

### Flaws and anti-patterns
- The pulse amplitude is a fixed 5 studs. A beam scaled to `XSize` 8 would throb by more than its own radius; it should
  be `0.2 * XSize`.
- During the hold the ForceField shell is written with the White shell's base size, so it silently shrinks from 1.01 d to
  0.84 d when the pulse starts. Looks like a copy-paste slip.
- The burst meshes are scaled `(W, W, L)` in their own local axes, but they are yawed 90 degrees, so their long axis
  receives the width factor. Invisible at the reference size, wrong for any other ratio (inferred from sizes and rotations).
- Ground height is a hard-coded -5.45 from the muzzle; no raycast. Fired from a ledge or while airborne, the dust walls
  float.
- The pulse uses wall-clock time, not elapsed time, so two clients see different phases (harmless, but not syncable).
- 69 rate emitters plus 60+ beams per cast, no distance LOD except the 900-stud cull and the all-or-nothing
  `DisableParticles` flag. A mid tier (drop muzzle rings and ground decals beyond ~150 studs) would be cheap to add.
- Several attribute sets left on parts (`@EmitCount`, `@EmitDelay`, `@Roation`, `forsave` emitter with lifetime 0) are
  dead data from an older emit-based version.

## Gaps
- CollectionService tags (`DontColor`) are not in the instance extract, so which grey/black layers keep their authored
  colour could not be confirmed. Without tags the black and grey dust would be tinted; assume the dust, rock and black
  line emitters are tagged.
- The tween helper is assumed to be the dispatcher's standard one (default Sine InOut, Heartbeat-stepped).
- No sound, shake or light exists in this module; the caller's values were not part of this assignment.
