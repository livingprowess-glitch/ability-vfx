# Shinten

**What the player sees.** Cyan sparks flicker across a 28-stud disc on the floor under the fighter and a blue light comes up for a third of a second; then the disc detonates in strobing blue lightning, a giant blue flash above the head, ground shock rings out to 40 studs, a black scorch, smoke that shoots out flat along the floor and blue motes that drift up. Category: **slam / AoE (ground burst centred on the caster)**. 76 script lines, 1 part, 108 emitters, no meshes, no beams, 1 PointLight, about 400 particles in the burst plus about 80 from short streams.

Args: `Fire(dispatcher, { Character })`. The effect part is placed 2.65 studs below the HumanoidRootPart (HRP), i.e. on the floor for a standard rig, and is not moved afterwards. The script measures the camera's distance to the character at t=0 for the screen flash gate.

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | `ShintenEffect` (28 x 0.8 x 28 part) cloned at HRP * (0, -2.65, 0) | cleanup 4.35 s |
| 0 | Sound `Idle` on the effect part | 9116272212, default volume |
| 0 -> 0.35 | idle telegraph: `H3` already enabled (Rate 25), PointLight lit | about 9 cyan sparks over the disc, light Brightness 1.3, Range 25 |
| 0.35 | gate: continue only if the character has status `MoveActive` | otherwise the telegraph just plays out and is removed at 4.35 |
| 0.35 | `EmitParticles` on the whole part | about 400 particles from 107 emitters |
| 0.35 | Sound `Fire` | 6348945391, Volume 2 |
| 0.35 | `ContrastFlash` if the camera was within 100 studs at t=0 | dispatcher preset: 0.1 s to desaturated / contrast +2, back over 0.1 s, about 0.25 s total |
| 0.35 | Screen shake at the part | Duration 0.175 s, Intensity 20, Range 40 studs |
| 0.35 -> 0.95 | PointLight tween | Range 25 -> 33, Brightness 1.3 -> 0, 0.6 s (dispatcher default easing) |
| 0.35 -> 0.70 | short streams | 4 lightning emitters for 0.15-0.2 s, 11 overhead emitters for 0.35 s |
| 1.35 | every emitter disabled; every sound tweened to Volume 0 over 0.6 s | stops `H3` and any stream still running |
| ~2.4 | last smoke, scorch and motes gone | scorch 2 s, motes 1-2 s, linger lightning 1.4-2 s |
| 4.35 | part destroyed | |

Total: 0.35 s telegraph, about 2 s of visible effect after the burst, 4.35 s to cleanup.

## Camera, screen and lighting

- **Telegraph light (t=0 to 0.35):** PointLight 8 studs above the floor, `#54a1ff`, Brightness 1.3, Range 25. Low and blue: it tints the floor of the danger zone during the wind-up without flashing (inferred: this is the warning, not the hit).
- **Detonation light:** Brightness 1.3 -> 0 while Range 25 -> 33 over 0.6 s. The light gets wider as it dies, so the blue pool on the floor spreads outward with the shock rings instead of just switching off. Cheap way to make a fade look like an expansion.
- **ContrastFlash on the burst frame**, gated to cameras within 100 studs. Desaturating the scene for about 0.1 s makes the saturated blue sprites the only colour on screen for those frames (inferred from the preset). Far spectators are spared.
- **Shake 0.175 s, intensity 20, range 40.** Short and moderate: a sharp single jolt. The range (40) matches the outer shock ring (40 studs wide, 20 radius) plus a margin, so anyone inside the visual blast feels it (inferred).
- **Fade-out discipline:** at 1.35 s the script disables all emitters and fades all sounds over 0.6 s rather than letting the part's removal cut them. Short-lived sprites finish naturally; nothing pops.

## Mesh VFX

None. All shapes are particles. The ground reads come from very large flat sprites (VelocityPerpendicular, 20-42 studs) instead of mesh rings.

## Particle stack

Placement: emitters that are direct children of the 28 x 28 part spawn anywhere on the part's area (box or disc shape), so the lightning covers the whole zone. Attachments at the centre hold the radial layers. One attachment sits 5.3 studs up (about 2.6 above the HRP, over the head), rotated -90 on X. One `Wind` attachment sits 2.6 studs forward on the floor.

### Telegraph

| Emitter | Texture | Emission | Lifetime | Size | Colour | Why |
|---|---|---|---|---|---|---|
| H3 | 2887142504 | enabled at clone, Rate 25, plus 25 burst at 0.35 | 0.15-0.2 | 0.06 -> 0.9 -> **3.9 at 51%** -> 0.8 -> 0.1 | `#55ffff`, Brightness 5, Cylinder shape over the part | Tiny sparks over the whole zone. Size spikes for one moment mid-life and the transparency curve is a hard on / off / on step, so each spark crackles instead of fading. This is the only emitter running before the gate. |

### Lightning over the zone (part children)

| Emitter | Texture | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| Lightning0_1 / 0_2 | 123862340153880 (4x4) | 2 each + 0.15 s stream | 0.38 | strobes 0 <-> 29.3 eight times | Rotation +90 / -90, Brightness 25, LightEmission -3. The size curve itself is the flicker: huge bolt, nothing, huge bolt, every 0.05 s |
| Lightning1 / 2 / 3 | 135532521286496 (4x4, random start frame) | 5 each, 3 also streams 0.2 s at Rate 10 | 0.16-0.5 | 8 constant | Disc shape, locked, Brightness 25, LightEmission -1, Lightning3 squashes to -2.1 |
| Lightning2_Linger | same | 4 | 1.4-2.0 | 8 | The only bolts that stay: residual crackle after the blast |
| Lightning4 | 82733843915182 (4x4) | 3 + 0.2 s at Rate 15 | 0.4-0.65 | 10.8 -> 15.5 | Speed 50, drag 20: bolts that jump outward then stop |

Colour for all bolts: `#417dff`. Negative LightEmission (-1 to -3) with Brightness 25-30 keeps the bolts saturated and solid against bright skies instead of washing out to white like additive sprites (see the same trick in other lightning modules).

### Burst core (centre attachments)

| Role | Emitters | Texture | Count | Lifetime | Size | Light | Why |
|---|---|---|---|---|---|---|---|
| Frame-1 flash | ssssssss | 103225240796839 | 3 | 0.03-0.06 | 22 -> 0 | `#2b7cff`, Brightness 25 | Two to four frames of a 22-stud blue star |
| Shrinking flares | Impact2, Flare241New x2, Impact13, coolbeam | 5755091589, 15267978808, 16892226410, 83623736264519 | 4, 1, 1, 1, 1 | 0.06-0.08 | 23-31 -> 0 | Brightness 15-35, LightEmission -2, ZOffset 5-8 | Start at full size and shrink: the impact frame is the biggest frame |
| Expanding pop | impacto | 82623418759453 | 2 | 0.03 at TimeScale 0.7 | 0 -> 34 | Brightness 21 | Counterpart that grows while the flares shrink |
| Radial streaks | impact, impactblack, Lines [38] | 18226771810 (4x4), 10439119562 | 6, 6, 15 | 0.1-0.45 | 7.3-8.9 | `impact` LightEmission -3; `impactblack` Brightness 0 | Speed 65-201, drag 8-15: streaks that shoot out and brake. The black duplicate adds dark edges (inferred) |
| Ground flares | ImpactFlare, ImpactFlare2 | 15860138158, 15883550458 | 6, 5 | 0.1-0.3 | 0 -> 25.6, 0 -> 29 | `#4294ff`, Brightness 15 | VelocityParallel flares hugging the floor |
| Glow | glowing spec, Glow (x2 places) | 15556583761, 14045123768, 1075864321 | 2, 1, 2+2 | 0.2-0.89 | 3 -> 24.5, 0 -> 37 | Brightness 3-10 | Soft blue volume that outlives the flash |
| Flash cluster | Flash x3, explflash2 x2, E1, `2`, `4`, Fire | 12374646972, 10556525755, 9710916533, 13528961733, 14675807332, 94904604488550, 115437911481256, 14379758359 | 1-5 each | 0.09-0.5 | varies | `4` at **Brightness 125**, explflash2 25 | A purple-to-black Flash layer (`#8742ff -> #000000`) gives one off-hue accent |
| Ink fire | flame, atlas flame x2 | 13712000835 (8x8), 97130732091369 (8x8), 94879614562613 (4x4) | 3, 1, 1 | 0.68-1.58 | | **black** `#000000`, Brightness 3-25 | Black licks around the core for contrast; `@FX_ValueMultiplier` suggests the dispatcher can recolour them |
| Motes | Specs | 8681336770 | 37 | 1-2 | small | `#4294ff`, accel +10 up, speed 2-151, drag 9 | Fast spray that brakes then floats up, with a wobbling squash curve: the after-sparkle |

### Overhead burst (attachment 5.3 studs up, all with 0.35 s streams)

| Emitter | Texture | Burst + stream rate | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| Flare147New | 9509570418 | 1 + 8.75/s | 0.12 | 33 -> 0 | 0.5 transparent start |
| Lightning x2 | 131209311381618 (4x4) | 1 + 8.75/s | 0.38 | 20.7 | squash 0.25 |
| Lightning7 | 17005492589 (4x4) | 1 + 8.75/s | 0.13 | 0 -> 9.4 | speed 69-241, drag 11 |
| Flash sheets x2 | 71693127823079 (4x4) | 1 + 6.25/s | 0.11 | 14.5, 7.4 | |
| Rising sparks x2 | 130213948053005, 117469924026816 | 1 + 31 / 9.7 per s | 0.28-0.41 | 7.4-7.9 | accel +62 up on one |
| SpeedLines | 18465146997 | 1 + 10/s | 0.06-0.09 | 15 -> 5.7 | `#090909` near black, squash to 3.7 |
| AOE Slash 3 | 13603608421 (8x8) | 1 + 3.75/s | 0.35-0.6 | 9.5 | RotSpeed +-275 |
| Glow | 16879789169 | 1 + 5/s | 0.38 | 0 -> 42.5 | the widest sprite in the module |

Keeping these running for 0.35 s at low rates (4-31 per second) produces a short flicker of re-flashes after the first frame instead of one pop (inferred).

### Ground rings and dust (`Wind` attachment, 2.6 forward, and centre)

| Role | Emitters | Texture | Count | Lifetime | Max size | Notes |
|---|---|---|---|---|---|---|
| Thin shock | Thin realistic shockwave, fake wind | 12906276200, 114418880069928 (4x4) | 2, 2 | 0.15, 0.9-1.65 | 40 | colour `#669fff -> #213352 -> #000000`, Brightness 35 / 3 |
| Shock rings | Fading Shockwave, Finished fade, White Outline Version, Images/Png (17), tuff asf3 | 127341143600263, 13781849388, 13736993818, 12318428842, 17204673664 | 2-4 each | 0.12-0.3 | 22-38 | `#5dafff -> #204961`, Brightness 15-35 |
| Grey rings | wind x5, Round Spikey Impact, Impact599, Impact550, Impact158, grey ParticleEmitter x3 | 131121980015337, 139946503438976, 72044701323550, 86412025622401, 18350947061, 15311971152, 12939193247, 14005262616, 116287643957800, 82994862926708, 103104734266793 | 1-6 each | 0.1-2.76 | 10-37 | `#7e7e7e`, `#e8e8e8`, `#989898`; neutral rings under the blue ones |
| Scorch | Crack_Burn x2 | 95157055457291, 101584944450885 | 1 + 1 | 2.0 | 37.9, 25.5 (constant) | black, 0.75-0.84 transparent, flat on the floor |
| Rocks | rock | 104441171017200 | 25 | 0.3-1.76 at TimeScale 0.76 | 0.4 | speed 5-122, accel -131, `#757d6e` |
| Flat smoke | Smoke x6, Windy, Wind (disc) | 101885835391776, 119610264801902, 76719524962789, 11799607237 (8x8), 70406282944999, 125085407527682, 119354911434411, 15347951850 | 4-14 each (about 60) | 0-1.5 at TimeScale 0.3-0.5 | | speed 100-372 with drag 4-13: the smoke is fired out fast and stops within a few studs; TimeScale 0.3-0.5 then slows the whole puff into a hang |
| Air waves | Wave x3, w, Wind x5, Shock, Glow x2, Billowing | 101697937379717, 107010242593227, 93598549245941, 72558801694475, 73797719822860, 15811890822, 104218984555791, 71539114081580, 82704478244812, 96081124815628, 77024587778878, 15415212938 | 1-6 each | 0.1-1.6 | | grey and dark blue (`#163b67`) wisps 0.8 studs up |

Size hierarchy: core flash 22-34, overhead glow 42, ground rings 20-40, scorch 25-38, all against a 28-stud zone. The visible blast matches the zone size, so the telegraph honestly shows the hit area (inferred).

Value structure: bright blue `#417dff`-`#5dafff` for energy, black for fire licks and scorch, neutral grey for dust and air. Black and grey keep a saturated blue effect from turning into a uniform blue blob.

Dead attributes: `GroundOnly` / `UseGroundColor` on smoke, `@EmitType`, `@BaseRate`, `@DoDisableOnImpact`, `@TimeScale_*`. The particle helper does not read them. `ShapePartial` 1.9 on several disc emitters is outside the engine's 0-1 range and acts as a full disc (inferred).

## Sound

| Sound | Id | Volume | When |
|---|---|---|---|
| Idle | 9116272212 | 0.5 default | t=0, on the effect part, faded from 1.35 s |
| Fire | 6348945391 | 2 | 0.35, burst |
| lightning appear (child of Fire) | 5868617418 | 2 | cloned along with Fire but never played (the helper only plays the sound it was given) |

The idle sound covers the telegraph so the zone is audible before it is visible at a distance. Volume 2 on the burst is loud on purpose; the fade over 0.6 s at 1.35 s prevents a hard cut.

## Scripting technique

- **Telegraph then gate.** Spawn the zone first with only its idle layers running, wait the telegraph time, then check that the move is still active before firing the burst. A cancelled move leaves only a harmless flicker.
- **Distance-gated screen effects.** Measure camera-to-caster distance once and only run the screen flash within 100 studs.
- **Light that widens while fading.** Tween Range up and Brightness down together.
- **Graceful stop.** Disable all emitters and fade sounds well before destroying the container.

```luau
local TweenService = game:GetService("TweenService")

local TELEGRAPH = 0.35
local FLASH_RANGE = 100

local function groundBurst(character: Model, template: BasePart, isActive: () -> boolean, screenFlash: () -> ())
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart
	if not root then return end
	local camDistance = (character:GetPivot().Position - workspace.CurrentCamera.CFrame.Position).Magnitude

	local zone = template:Clone()
	zone.CFrame = root.CFrame * CFrame.new(0, -2.65, 0) -- floor under a standard rig
	zone.Parent = workspace.Debris
	task.delay(TELEGRAPH + 4, zone.Destroy, zone)

	task.wait(TELEGRAPH)
	if not isActive() then return end -- cancelled: the telegraph just times out

	for _, d in zone:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d:Emit(d:GetAttribute("EmitCount") or 1)
		elseif d:IsA("PointLight") then
			TweenService:Create(d, TweenInfo.new(0.6), { Range = d.Range * 1.3, Brightness = 0 }):Play()
		end
	end
	if camDistance < FLASH_RANGE then
		screenFlash()
	end

	task.wait(1)
	for _, d in zone:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d.Enabled = false
		elseif d:IsA("Sound") then
			TweenService:Create(d, TweenInfo.new(0.6), { Volume = 0 }):Play()
		end
	end
end
```

## Why it works / what to steal

1. **0.35 s telegraph with one cheap stream** (Rate 25 sparks over the zone) and a dim light (Brightness 1.3, Range 25) before an AoE.
2. **Gate the burst on the move still being active.**
3. **Flicker with the size curve:** 0 -> 29 -> 0 eight times over 0.38 s reads as strobing lightning without any script.
4. **Impact frame = largest frame:** flares that start at 23-31 studs and shrink to 0 in 0.06-0.08 s, paired with a pop that grows 0 -> 34 in 0.03 s.
5. **Negative LightEmission (-1 to -3) at Brightness 15-35** for saturated energy that holds against bright scenes.
6. **Fast-then-frozen ground smoke:** speed 100-372, drag 4-13, TimeScale 0.3-0.5.
7. **Light fade that grows:** Range +32% while Brightness -> 0 over 0.6 s.
8. **Shake range about the blast diameter** (40 studs for a 28-40 stud blast), 0.175 s at 20 for a sharp, single jolt.
9. **Stop streams and fade audio 1 s after the burst,** destroy 3 s later.
10. **Keep blacks and greys in a coloured AoE** (scorch, black flame licks, grey dust) for value contrast.

**Flaws and anti-patterns.**
- 108 emitters and about 480 particles, several of them near duplicates (five grey `wind` rings, two `Glow`s at different ZOffsets, `Wave` and a Brightness 0 copy). Many layers could merge with no visible loss.
- One sprite at Brightness 125 next to layers at 15-35: hard to tune, likely to clip to white.
- `lightning appear` is never heard; ground-only and ground-colour attributes are never applied, so smoke stays grey in the air or on coloured floors.
- The 2.65-stud floor offset assumes a standard rig on flat ground; there is no raycast, so on stairs or slopes the zone floats or sinks.
- Camera distance is measured at t=0, not at the burst (0.35 s later).

## Gaps

- The exact `ContrastFlash` and `Tween` default easing live in the dispatcher; values here come from other breakdowns that read the preset.
- The Lightning0 emitters have no Rate stored (engine default), so their 0.15 s stream adds roughly one particle each; not verified.
- Whether ShapePartial above 1 is clamped was not tested in engine.
