# ByakuraiEffect

A pale-blue lightning bolt shoots 35 studs straight forward from a point 4 studs in front of the caster's hand, with
a bright muzzle flash, a spray of sparks and grey smoke plumes at the muzzle, and dozens of flipbook lightning
sprites crackling along the whole length. The bolt grows out in 0.25 s, holds, thins and is gone at 0.75 s, while the
smoke and dust linger for about 2 s. Category: **beam** (instant hitscan bolt).

Args: `p` is a **CFrame** (the aimed fire origin, looking down the shot). Everything is placed as `p * offset`; the
shake uses `p.Position`.

## Timeline

| t (s) | what fires | values |
|---|---|---|
| 0 | screen shake at p.Position | Duration 0.2, Intensity 55 (CameraShaker magnitude 2.75), Range 50 |
| 0 | `FirePart` cloned at p * (0, 0, -4), anchored, invisible | `EmitParticles` on it (105 particles); destroyed at 2.5 s |
| 0 | sound `Fire` on FirePart | id 539649706, PlaybackSpeed 2.5, TimePosition 0.1, RollOffMaxDistance 200 |
| 0 | `ChidoriBeam` part (0.59 x 0.58 x 35) at p * (0, 0, -17.5) | spans the 35-stud shot line; `EmitParticles` (~130 particles); destroyed at 5 s |
| 0 -> 0.25 | beam end attachment `Attachment1` tweened from local (0,0,0) to (0,0,-35) | Sine InOut (dispatcher default): two beams extend from muzzle to 39 studs out |
| 0 -> 0.4 | FirePart PointLight | Brightness 1 -> 0, Range 15 -> 0, Sine InOut |
| 0.5 | emitters on FirePart disabled (they are already disabled, no-op) | |
| 0.5 -> 0.75 | both beams: Width0 0 -> 0, Width1 3 -> 1 | Sine InOut; beams destroyed at 0.75 |
| ~2.6 | last dust particle dies | |

Total: bolt visible 0.75 s, residue to ~2.6 s, cleanup at 5 s. The module blocks for 0.5 s (task.wait) before its
cleanup pass.

## Camera, screen and lighting

| effect | numbers | why |
|---|---|---|
| Shake at the muzzle | Intensity 55 = magnitude 2.75 (the strongest of the three modules in this batch), roughness 9, 0.2 s, players within 50 studs | a hitscan bolt has no travel time, so all the weight has to land on frame 1: very strong but very short |
| PointLight on FirePart | #00aaff, Range 15, Brightness 1, fades to 0 over 0.4 s | blue spill on the caster and floor at the muzzle; fades before the beam does so the light reads as the discharge, not the beam |

## Beams (the bolt itself)

Both beams go from `FirePart.Attachment0` (muzzle) to `FirePart.Attachment1` (animated to 35 studs out).

| beam | tex | width | colour | transp | other |
|---|---|---|---|---|---|
| Beam0 | 10017776684 (lightning strip) | Width0 0 -> Width1 3 | #60b5ff | 0 to 76% of length, fades to 1 at the tip | FaceCamera, LightEmission 1, TextureSpeed 5 |
| Beam1 | 17062552350 (second lightning strip) | 0 -> 3 | #60b5ff | same | Brightness 5, ZOffset 0.25 so it sorts over Beam0 |

Why: Width0 0 makes the bolt come out of a point at the muzzle and widen to 3 studs at range, like a cone of
discharge. The last 24% fades so the tip has no hard end. Two textures on the same attachments, one brighter and
offset in Z, give a hot core over a busier strip (inferred). TextureMode is default (Stretch), so each texture spans the
whole 35 studs once and scrolls at 5. The 0.25 s extend tween turns a static strip into a bolt that visibly travels.
At 0.5 s Width1 drops 3 -> 1 so the bolt collapses toward a thread before being destroyed at 0.75 s.

## Particle stack

### Muzzle (FirePart.FirePoint at p * (0,0,-4); all bursts)

| emitter | tex | count | life | speed | size | transp | other | role |
|---|---|---|---|---|---|---|---|---|
| Circle | 18261786834 (flash disc) | 1 | 0.1 | 1 | 17 -> 0 | 0 | #55aaff, Brightness 10, LightEmission 2, VelocityPerpendicular | 17-stud flash that collapses in 6 frames: the discharge frame |
| Shockwave | 17604029439 (ring) | 3 | 0.18 | 11 | 0 -> 8.1 at 15% -> 15.3 | 0.93 -> 1 | Brightness 6, VelocityPerpendicular | faint fast ring expanding to 15 studs |
| WaveBig | 17771408658 (wave ring) | 1 | 0.25 | 0.1 | 0 -> 11.7 at 37% -> 13.5 | 0.975 | #d1d1d1, Brightness 10 | near-invisible pressure wave (adds to bloom only, inferred) |
| ParticleEmitter | 12923251942 (burst) | 2 | 0.2 | 0 | 0 -> 9.8 +-2.7 | 1 -> 0.94 | VelocityPerpendicular, locked | soft bloom |
| Sparks | 6741905134 (electric spark) | 25 | 0.25 | 25-45 | 5, Squash 1.39 -> 0 | flickers 0/1 five times | #55aaff, Drag 7, VelocityParallel | crackle; the stepped transparency strobes each spark |
| Bits_small | 1084962479 (dot) | 25 | 0.4-1.4 | 10-50 | 0.17 -> 0 | 0 | #2f5cff, Brightness 10, spread 40, Drag 4, accel up 5 | ember spray |
| Bits_smallfwed | 1084962479 | 40 | 0.4-1.4 | 10-80 | 0.17 -> 0 | 0 | spread 10 | tight forward spray along the shot |
| Lightning1 (on part volume 4x1x2) | 11372187376 (bolt flipbook 4x4) | 8 | 0.1-0.4 | 25-100 inward disc | 3 -> 5.5 | 0 -> 1 at 47% -> 0 | Brightness 25, ShapeInOut Inward | bolts snapping into the muzzle |

### Along the shot (ChidoriBeam part volume, 35 studs long)

Part-level emitters use the default Box shape, so bolts spawn anywhere along the 35-stud line: one emitter covers the
whole bolt length without placing attachments.

| emitter | tex | count | life | size | other |
|---|---|---|---|---|---|
| Lightning | 13420962998 (bolt, 4x4) | 25 | 0.1-0.3 | 0 -> 2.0 +-1.2 | Surface style, Speed 20, Brightness 15, #2c5aff, locked |
| Lightning2 | 14771878341 (bolt, 4x4 @16 fps) | 15 | 0.7-1.2 | 0 -> 2.0 | Speed 5-30, Drag 10 |
| Lightning4 | 13773336783 (bolt, 4x4 @16) | 11 | 0.35-1.2 | 0 -> 1.5 | Squash 0.4 |
| ToonLightning | 15648850661 (toon bolt, 4x4 @32) | 12 | 0.15-0.5 | 2.7 | Speed 5.8 |
| lightning | 11862032588 (bolt, 4x4 @30, random start) | 12 | 0.3 | 0 -> 5.2 +-1.6 | Front |

All Brightness 15, LightEmission 1, blues #2566ff-#2c5aff. 75 bolts total. Short-lived (0.1-0.3) ones give the
instant crackle; the 0.7-1.2 s ones with drag keep the line sizzling after the beam is gone.

Mid-shot (centre attachment, 17.5 studs out): two single flipbook bursts, tex 15923017416 (Squash -1.5, tall, 48 fps,
0.4 s) and tex 14917060869 (Squash 1.5, wide, 96 fps, 0.5 s), both size 8, #467dff, Brightness 3.5: a cross-shaped
pulse in the middle of the bolt.

### Muzzle smoke and dust (attachments near the start of ChidoriBeam, 2.9-4.8 studs from origin, emitting forward)

| group | textures | counts | life | speed | size | colour/transp |
|---|---|---|---|---|---|---|
| smoke A (4.8 out) | 84053661399046, 124446745740915, 82994862926708, 132520323071403, 121737107546433, 121316393066121 | 5, 6, 2, 1, 1, 4 | 0.25-1.6 | 0-39 | grow to 4-19 studs | greys #424242-#7e7e7e, start opaque, fall to 0.5-0.9 within the first 10-25% |
| smoke B (2.9 out) | 71917506311942, 96569965999643, 116367474315646, 113648547640078 | 3, 4, 1, 12 | 0.09-1.8 | 6-303 | grow to 8-10 | the 0.092 s one at Speed 76-303, Drag 21.8, Brightness 6 is a one-frame muzzle streak |
| dust (2.5 down, 4.4 out) | 71475594349637 | 8 + 6 | 0.7-2.6 | 20-90, Drag 7 | 0 -> 6.9 | #8a8a8a / #b4b4b4, 0.5 -> 1 |

Why: dark, mostly opaque smoke that drops to near-transparent in its first 10-25% of life reads as a gun-muzzle puff:
heavy on frame 1, gone as a haze. Dust kicked forward 2.5 studs low sells that the blast hit the floor (inferred).

## Sound

`Fire` id 539649706 at PlaybackSpeed 2.5 starting at TimePosition 0.1: speeds up a slower sample and skips its first
0.1 s of lead-in so the crack is on the same frame as the flash. RollOffMaxDistance 200.

## Scripting technique

- **CFrame argument** instead of a character: the caller resolves aim; the module only offsets along -Z.
- **Grow a beam by tweening its end attachment** rather than resizing a part.
- **Volume emitter on a long thin invisible part** to spread sprites along a line.

```lua
-- Hitscan bolt that extends from the muzzle over growTime.
local function fireBolt(beamTemplate: BasePart, origin: CFrame, length: number, growTime: number)
	local holder = beamTemplate:Clone()
	holder.CFrame = origin
	holder.Parent = workspace.Debris
	local tipAttachment = holder:FindFirstChild("Tip") :: Attachment
	tipAttachment.Position = Vector3.zero
	game:GetService("TweenService"):Create(tipAttachment,
		TweenInfo.new(growTime, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
		{ Position = Vector3.new(0, 0, -length) }):Play()
	game:GetService("Debris"):AddItem(holder, growTime + 1)
end
```

## Why it works / what to steal

1. For a hitscan bolt, spend the weight on frame 1: Intensity-55 shake for only 0.2 s, a 17-stud flash that lives 0.1 s.
2. Extend the beam over 0.25 s, hold, thin to 1/3 width over 0.25 s, delete at 0.75 s.
3. Width0 0 at the muzzle widening to 3 studs; fade the last quarter of the length.
4. Stack two beam textures on the same attachments, the top one brighter with a small ZOffset.
5. Fill the shot line with Box-shaped volume emitters on a 35-stud invisible part; mix 0.1-0.3 s bolts with 0.7-1.2 s ones.
6. Muzzle smoke: opaque grey that drops to ~0.6-0.9 transparency within the first 10-25% of life, plus a one-frame
   0.09 s streak at 300 studs/s.
7. Point light fades over 0.4 s, shorter than the bolt.
8. Pitch up a sound (2.5x) and start it at 0.1 s to align the transient with the flash.

Flaws and anti-patterns:
- Two Attachments are created on FirePart and never used (dead code).
- Disabling FirePart emitters at 0.5 s does nothing: they are Enabled = false in the template.
- Beams are destroyed at exactly the end of their 0.25 s thinning tween while still at Width1 1: a 1-stud strip pops out
  instead of reaching 0.
- The bolt length is fixed at 35 studs regardless of what it hits; there is no raycast to stop it at a wall.
- `ChargeEffect`, `ShockParticles`, `Charge` and `Shock` sounds ship in the module but this script never uses them
  (presumably a charge phase handled elsewhere).

## Gaps

- No script in the extract references `ChargeEffect`/`ShockParticles`/`Charge`/`Shock`; the charge-up half of the
  ability (if any) could not be studied.
