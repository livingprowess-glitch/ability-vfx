# PsychoCrash

**What the player sees:** a three-beat weapon combo: a heavy swing kicks dust off the ground behind the character, a coloured punch impact pops in front of them, the weapon blade ignites with energy, and finally the blade is slammed down into a ~20-stud ground burst with rising energy streaks, rings, smoke and flying rocks.
**Category:** slam / AoE (three-beat melee combo ending in a ground slam).
**Size:** script 176 lines; 223 instances (175 emitters, 5 sounds, no meshes, no beams). One PointLight per blade is created at runtime.

Arguments: `Character`, `Speed` (animation speed multiplier; every wait is divided by it), `ReiatsuColor` (player colour). The character must carry a `WeaponModel` with child parts named `Blade`.

## Timeline

Times for `Speed = 1`. Each beat first checks that the character still has the `MoveActiveCrash` status and stops silently otherwise.

| t (s) | What fires | Values |
|---|---|---|
| 0.000 | `PunchWind` on the left arm | dispatcher puts a wind emitter on the arm, emits 6, disables it after dur x 0.5 = 0.15 s; only if the camera is within 175 studs |
| 0.000 | Swing sound on the root | id 6776044661, pitch 1.4, vol 0.7 |
| 0.000 | `DustBack` part placed 2.8 studs below the root (on the floor) | 70 dust puffs + 14 black bits, both emitted backward; debris 2 s |
| 0.260 | Beat 1 (punch): `PunchModel` at the root CFrame, emitters tinted (unless tagged `DontColor`), emitted (27 emitters, ~55 particles) | debris 2 s |
| 0.260 | Punch sound at the root position; shake | id 136620949940404 pitch 1.2; shake 0.2 s, intensity 20, range 30 |
| 0.615 | Beat 2 (charge): charge sound on the root | id 7790499106, pitch 6.0 |
| 0.615 | On every `Blade` part: 5 ring sprites, 3 swirl sprites, 9 sustained emitters (scaled to the blade, tinted) enabled for 0.5 s; one PointLight per blade | light Brightness 2, Range 10, player colour; at +0.5 s tweens to 0 over 0.5 s; destroyed at 1.25 s. Sustained emitters destroyed at 3.5 s |
| 1.050 | Beat 3 (slam): slash sound; `SlamModel` at the root CFrame, tinted, emitted (~135 emitters, ~610 particles) | id 6051772613 pitch 1.35; debris 4 s |
| 1.050 | Explode sound at the slam point; big shake | id 633129949 pitch 2.0; shake 0.25 s, intensity 50, range 90 |
| 1.050 | Shared ground rocks and part bits | GroundRocks Size 2.5, Distance 17, at the slam part + 0.5 Y; PartBits at the slam part |
| 1.215 | Authored delay: 64 energy streaks (32 emitters x 2) rise from two rings of 8 attachments | EmitDelay 0.165 |
| ~5.0 | Slam model destroyed | longest smoke 4.2 s |

Total: 1.05 s of build, ~3 s of slam aftermath, cleanup at 5.05 s.

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Punch shake | 0.2 s, intensity 20, range 30 | Light confirmation of the first hit; a third of the slam's strength so it does not spend the finale |
| Slam shake | 0.25 s, intensity 50, range 90 | 2.5x stronger, 3x the range: the slam is the payoff and is felt across the area |
| Blade light | Brightness 2, Range 10, hold 0.5 s, fade 0.5 s | Colours the character and weapon during the charge beat, the only beat with no impact. It finishes fading at 1.115 s, just after the slam lands, so the slam's own flash takes over (inferred) |

The script also tweens any PointLight inside the slam model to 0 over 0.4 s, but the template contains none. No colour correction, FOV or blur.

## Mesh VFX

None. Rings, crescents and shockwaves are all flat particle sprites (VelocityPerpendicular), and rocks come from the shared `GroundRocks` and `PartBits` modules.

## Particle stack

Authored colours are reds `#ff2827`, `#e22c2c`, greys and blacks; the script overwrites every emitter's colour with a flat `ReiatsuColor` sequence unless tagged `DontColor`, so gradients such as `#e24545 -> #ff4a4a -> #752929 -> #000000` are lost on untagged emitters (tags are not in the extract).

### Swing dust (`DustBack`, t = 0)

| Emitter | Texture | Count | Lifetime | Size | Motion | Look | Why |
|---|---|---|---|---|---|---|---|
| DustUp3D | 6741906057 | 70 | 0.5-1.3 | 0 -> 3.3 -> 2.8 | speed 15-30, drag 9, spread 15-50 deg, emitted backward, LockedToPart | grey `#cccccc`, LE 0.1, LightInfluence 0.35, max opacity 17% | Many faint puffs make a soft dust fan; drag 9 stops it within ~3 studs. Kicked backward = the push-off of the swing |
| Bits | 972187391 | 14 | 0.5-1.4 | 0.125 -> 0 | speed 10-30, drag 5, accel -5 Y | black | Grit for weight |

### Punch (`PunchModel`, t = 0.26, 27 emitters, ~55 particles, all within 0.5 s)

| Role | Emitters | Textures | Count | Lifetime (s) | Size | Notes | Why |
|---|---|---|---|---|---|---|---|
| Flash | Flare134New, Flare205New, Blank White 2x2, 2 `impact` (one LE -5, one B 55), Star-like 4-5 count sprites on `Hit4` (RotSpeed -3400..-4200) | 90246218106752, 12159555294, 13801373992, 87688117126990, 79612833322877, 81534545064169, 118003600920155 | 1-5 | 0.055-0.24 | 6-14 studs; impact sprites 10 -> 0 in half their life | One of the two `impact` sprites is LE -5 with B 15 (dark-cored), the other B 55 LE 0.25, peaking a few frames apart | A bright and a dark version of the same impact in sequence give a flicker with contrast |
| Push streaks | Push (11), wind (2, speed 94) | 128766877523695, 99682046009356 | 11, 2 | 0.12-0.24 | 1.5-2.7 | speed 24-94, drag 10-14, B 75, LE -0.5 | Radial streaks that stop within 2 studs: a compact pop, not a blast |
| Rings | Impact6, blackwave, Impact252, waveelol, circle1/2, 2 swirl rings (one B 0 LE -1) | 129168684324286, 17721874069, 12385813444, 139301047238085, 97463521190262, 119469865097672 | 1 each | 0.05-0.52 | 0.3 -> 5-11 | Same ring set used in the newer punch modules: each bright ring has a dark twin | Value contrast on any floor |
| Shards | shard (5), tr x3 | 139854046205465, 1084970835, 17473099919, 1084996536 | 2-5 | 0.05-0.18 | 1.3-7.8 | black shards; tr uses old 1084... textures | Small dark fragments for crunch |

### Blade charge (t = 0.615, per blade)

| Emitter | Texture | Emission | Lifetime | Size | Look | Why |
|---|---|---|---|---|---|---|
| Rings | 1084952073 | Emit(5) | 0.25 | 4 -> 0 | B 15, LE 1, LockedToPart | Five rings snap onto the blade: "it just powered up" |
| Swirls | 1084976679 | Emit(3) | 0.25-0.33 | 3.4 -> 5.9 -> 1.0 | B 2, LE 1 | Spinning wrap around the blade |
| Sustained aura (9 emitters, enabled 0.5 s) | 13008261100, 15423959208, 15072761142, 133691891926583, 7216854921, 13365068138, 84011486103950, 11755027734, 78274161156458, 16846986401 | Rate 4-50 /s | 0.25-2.2 | 0.1-1.8 base, multiplied by blade size magnitude / 4.15 | LE 0.45-1, B 0.5-15, all LockedToPart, authored blue `#2241cc`-`#00aaff` (overwritten by tint) | The size multiplier lets one template fit any blade length: 4.15 studs is the reference blade. 0.5 s of streaming covers the charge beat exactly; particles then live out up to 2.2 s |

### Slam (`SlamModel`, t = 1.05, ~135 emitters, ~610 particles)

The emitter part is a 7.3 x 7.1 flat plate 1.26 studs below the root (floor level).

| Role | Emitters | Textures | Count | Lifetime (s) | Size (studs) | Motion | Brightness / LE / ZOffset | Why |
|---|---|---|---|---|---|---|---|---|
| Ground impact frame | ParticleEmitter (6, 24.9 -> 5 in 0.09 s), imp3 (black, 5), Star10 x2 (0.023 s), Spec20, Flare147New, impact x2 (30.8 -> 0, 0 -> 20.9) | 17496866163, 116219164133423, 17062451932, 16879792868, 9509570418, 87688117126990, 79612833322877 | 1-6 | 0.02-0.6 | 5-31 | static | B 3-45, ZOffset 1-5 | Several 1-3 frame sprites: one white Star and one black Star (same texture) in the same frame = high-contrast burst |
| Bright burst | 13 `Color` emitters on a flat attachment | 13386858482, 13387960381, 13751934467, 15687178002, 13712002093, 14005903992, 12780347743, 15206786301 | 3-26 (~180 total) | 0.05-1.6 | 1.3-14 | speed 16-220, drag 6.8-20, mostly VelocityParallel | B 10-15, LE 0.5-0.85, ZOffset 2 to 173 | Very high ZOffsets (26-174) on some flat sprites force them in front of everything; heavy drag turns 100-200 studs/s launches into a tight 5-10 stud starburst |
| Rising streak crown | Lines1/Lines2 on 2 rings of 8 attachments (heights +2.06 and +6.35, radius ~1.8-2.5, each tilted 10-25 deg outward) | 137236768020095 (4x4) | 2 each, 64 total | 0.17-1.33 | 0 -> 0.4 -> 0 | speed -14..109 upward, drag 5.2, sideways accel +-46 to +-79 X, TimeScale 0.5 | B 55, LE -1, delay 0.165 s | The delayed second beat. Sideways acceleration bends each streak, alternating sign per attachment, so the crown curls instead of going straight up. TimeScale 0.5 slows them to read as residual energy |
| Rings | RingsFade, RingsFade2 (+4.8 studs), 13 shockwave sprites, Crescent15 x2, cres/cres s x5, circle1/2, blurrycircle x2, waveblackahaha | 12999552602, 12540960765, 134323380005873, 123667589944968, 114681073274543, 17388366135, 18914193507, 17717027574, 17721874069, 119469865097672, 17388026649 | 1-11 | 0.05-1.5 | 0 -> 10-23 | static or slow, flat; cres RotSpeed up to 3600 | bright ones LE 1, dark twins B 0 LE -1 or -2 | Rings at two heights (floor and +4.8) give the burst a vertical extent. Durations range 0.05-1.5 s so rings keep appearing to expand after the hit |
| Wind / crescents | Wind28 x4, `2` x3, 5 x4 (black, 12444217105 / 7153311499), cresc (11) | 78592280941627, 10859315454, 12444217105, 108294410021582 | 1-11 | 0.08-3.0 | 11-31 | slow, RotSpeed 13-513 | grey `#a7a7a7`, LightInfluence 0.5-0.7 | Spinning translucent air that fills the 1-3 s tail |
| Embers | GUH (8), specs2 (20), Spike x2 (12 + 12), spark x2 (10 + 10), Bluey (28), good asf spec (4), dark glowing leaf (7), images x2 (9 + 9) | 81857545525438, 13712002093, 112694300264541, 13745079473, 71686657301420, 137236768020095, 101464739455642 | 4-28 (~130) | 0.06-2.2 | 0.5-21 peak | speed 13-220, drag 3-20, accel +25..+29 Y on the long ones | B 25-75, LE -1 to -2 | Upward acceleration on the long-lived embers: energy floats up after the slam instead of falling like rock |
| Smoke | 8 Smoke emitters, Smoke moku 1 | 79939392172048, 72898490899294, 95668971685508 | 3-8 (~35) | 0.2-4.2 | 6.6-13 | speed 1-75, drag 3-6.7, accel -21..-41 Y | B 1.5, LE -0.1, LightInfluence 0.1-0.7, grey `#d4d4d4` | Low, heavy smoke that rolls out and sinks; LightInfluence 0.1 keeps it from going black at night (inferred) |
| Pebbles | pebble | 104366780293196 (2x2) | 25 | 0.18-1.05 | 0.39 peak | speed 13-58, accel -70 Y, Disc | grey | Small debris layered under the shared rock module |
| Glow | Glow (3, ZOffset 7), Glow1 (35 studs, 0.75 s), Dots, abstract spec x2 (3 -> 25) | 77024587778878, 9515524899, 113458364605810, 15556583761 | 1-3 | 0.28-0.76 | 10-37 | static | B 5-8 | A 35-stud soft glow behind the burst for 0.75 s: the light that the model lacks |

## Beams / trails

None.

## Sound

| Beat | Sound | Id | Settings | Why |
|---|---|---|---|---|
| 0 | Swing | 6776044661 | pitch 1.4, vol 0.7, on root | Whoosh pitched up for a lighter, faster swing |
| 0.26 | Punch | 136620949940404 | pitch 1.2, at root position | Short hit |
| 0.615 | Charge | 7790499106 | pitch 6.0, on root | A long charge sample at 6x becomes a quick rising whine that fits a 0.43 s beat |
| 1.05 | Slash | 6051772613 | pitch 1.35, on root | Blade swish for the downswing |
| 1.05 | Explode | 633129949 | pitch 2.0, vol 1, at slam point | Pitched-up explosion: shorter crack, keeps the 3-layer slam tight |

Five sounds in 1.05 s, one per beat plus a layered pair on the finisher.

## Scripting technique

- **Beat structure:** `wait(base / Speed)` -> status check -> spawn. Offsets 0.26, 0.355, 0.435 (cumulative 0.26, 0.615, 1.05) are the animation's key frames.
- **Placement:** both models pivot to the character root's CFrame at spawn time and stay world-anchored; nothing follows the character after spawning.
- **Per-blade loop:** iterates the weapon model for parts named `Blade`, so dual or multi-blade weapons get the charge on each blade.
- **Size-normalised attachment effects:** a shared helper multiplies particle size by `blade.Size.Magnitude / 4.15`.
- **Runtime light** created per blade with its own delayed fade through the dispatcher's tween type.
- **Delegation:** ground rocks and part bits come from shared modules, keeping this module about its own sprites.

Reusable snippet (scale an attachment effect to the part it rides on):

```lua
local REFERENCE_SIZE = 4.15 -- size magnitude of the part the effect was authored on

local function scaleSequence(sequence: NumberSequence, factor: number): NumberSequence
	local keys = {}
	for index, key in sequence.Keypoints do
		keys[index] = NumberSequenceKeypoint.new(key.Time, key.Value * factor, key.Envelope * factor)
	end
	return NumberSequence.new(keys)
end

local function attachScaledAura(part: BasePart, templates: { ParticleEmitter }, color: Color3, duration: number)
	local factor = part.Size.Magnitude / REFERENCE_SIZE
	for _, template in templates do
		local emitter = template:Clone()
		emitter.Size = scaleSequence(emitter.Size, factor)
		emitter.Color = ColorSequence.new(color)
		emitter.Parent = part
		emitter.Enabled = true
		task.delay(duration, function()
			emitter.Enabled = false
		end)
		task.delay(duration + emitter.Lifetime.Max, emitter.Destroy, emitter)
	end
end
```

## Why it works / what to steal

1. Three beats with escalating cost: dust (84 particles) -> punch (55) -> charge (sustained, small) -> slam (~610). Shake 20 then 50.
2. Give the non-impact beat (the charge) a light and a sound so the rhythm never drops.
3. Stagger the finisher: main burst at 0, rising streak crown at +0.165 s.
4. Bend rising streaks with sideways acceleration that alternates sign per emitter position; it reads as curling energy rather than a fountain.
5. Use two ring heights (floor and +4.8 studs) for vertical volume without meshes.
6. Floating embers (positive Y acceleration) plus sinking smoke (negative Y): energy rises, matter falls.
7. Scale attached auras by the host part's size against a reference size.
8. Pitch long samples hard (charge at 6x, explosion at 2x) to fit sub-0.5 s beats.

## Flaws / anti-patterns

- `WeaponModel` is assumed to exist; a character without it errors at beat 2 (the punch effects have already played).
- Tinting with a flat `ColorSequence.new(color)` erases authored gradients (red -> dark red -> black fades, the blue aura) on every untagged emitter.
- The PointLight tween loop in the slam targets lights the template does not have (dead code), and the slam has no light of its own.
- Swirls emitter has no EmitCount attribute and Rings has 3 while the script hard-codes 5 and 3: timing data split between script and asset.
- ~610 particles in one frame with no camera-distance cull.
- Old texture ids (1084952073, 1084976679, 1084970835, 972187391, 6741906057) mixed with 2023-2024 ids: parts of the asset were carried over from an older version of the move.
- 32 copies of the same two streak emitters, differing only in sign of acceleration, could be generated in code.

## Gaps

- `DontColor` tags are not in the extract, so which emitters keep authored colour is unknown.
- The `MoveActiveCrash` status and the animation key frames are outside the extract.
- `GroundRocks` and `PartBits` visuals are documented elsewhere.
