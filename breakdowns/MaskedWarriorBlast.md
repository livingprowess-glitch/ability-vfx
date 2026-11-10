# MaskedWarriorBlast

80 script lines, 343 instances: 204 emitters, 41 beams, no meshes, no lights, no sounds. A red-and-black
**ground-travelling sword wave**: one launch frame, then a 28-stud strip of cracks, lightning and beam arcs ahead
of the caster. The reference for building a long directional blast out of **beams on a row of anchor parts**
instead of a travelling projectile.

## 1. What the player sees
The caster's feet kick up a dust ring; the blade flares red with sparks and wisps; 0.7 s later a red slash
cuts the air in front of them and a wave of curved red-black beam arcs, ground cracks, red lightning and flying
rocks erupts along a 28-stud line ahead, with a 20-stud crescent of arcs standing up at the far end.
**Category:** slash + ground wave (directional AoE).

Params: `{ Character, Speed }`. `Speed` divides both waits (animation-speed sync). The server-side status
`MoveActive` gates the blade and blast beats.

## 2. Timeline
`S` = Speed.

| t (s) | Fires | Values |
|---|---|---|
| 0 | `start` part at root * (0, -2.75, 0) (the feet), `EmitParticles` | ground kick-off preset (29 emitters, see 5a); destroyed at 3 |
| 0.033/S | gate | stop unless `Status.MoveActive` exists |
| 0.033/S | `BladeFx` welded to `WeaponModel.Blade` (offset rotated 90 deg about Y) | 7 emitters; `@EmitDuration` 3 s so they burst then stream 3 s (rates 12-94/s); destroyed at 3 s |
| 0.716/S | `BlastModel` pivoted to root CFrame | 168 emitters (8 with `@EmitDelay` 0.1); destroyed at 8 |
| 0.716/S | 41 beams `Enabled = true` | |
| 0.716/S | Shake at root | 0.4 s, intensity 65, range 40, `ContrastFlash` on |
| 0.716/S + 0.1 | ground debris layer | rocks and smoke (`@EmitDelay` 0.1) |
| 0.716/S + 0.35 | every beam: dispatcher `Tween` Width0/Width1 -> 0 in 0.35 s | default easing (Quad Out) |
| 0.716/S + 0.7 | beams disabled | |
| 0.716/S + 0.6-1.17 | stream emitters stop | `@EmitDuration` 0.6 (aura lines), 0.7 (dark lightning), 1.0 (ground lines), 1.17 (stars) |
| ~0.716/S + 4.2 | last smoke particle gone | longest lifetime 3.3-4.2 s |

At Speed 1: wind-up 0.716 s (43 frames), blast readable 0.7 s, residue to ~5 s.

## 3. Camera, screen and lighting
- One shake on the release: intensity 65 (magnitude 3.25), 0.4 s, only within 40 studs of the caster, plus
  `ContrastFlash` (desaturated, contrast +2 for ~0.25 s). The small 40-stud range keeps a long-range wave from
  shaking people 30 studs downrange who are not near the caster (the wave reaches 28 studs; inferred).
- No light, flash colour, FOV or blur. The red is carried by Brightness 20-90 emitters and Brightness 10-29 beams.

## 4. Mesh VFX
None. The "solid" shapes are beams (section 6).

Layout of the blast rig in caster space (forward = -Z, ground = y -3):

| Part | Position | Size | Role |
|---|---|---|---|
| `reislash` | (0.6, 0.2, -1.8), rolled 60 deg | 4 x 1 x 2 | slash sprites and the launch burst at the blade |
| `Ground` x3 (flat) | z -11.4, -18.7, -28.4 at y -2.75 | 7.1 x 0 x 8.5 | crack decals, lightning, lines, rocks |
| `Ground` x3 (volumes) | z -10.7, -19.2, -28.4 | heights 9.6, 14.0, 19.9 | the same emitters spread through a rising volume: the wave gets taller with distance |
| `Part` (flat) | z -20, y -3 | 12.9 x 0 x 24 | dust and rocks along the whole strip (0.1 s delayed) |
| `Aura` | z -21, y +6.5 | 7 x 18.3 x 27.9 | streaming red lines and dark lightning filling the wave's volume |
| `Getsuga` | z -21, y +7.1 | 9.8 x 19.6 x 8.4 | anchor for 3 sets of 9 beam arcs; arc origins on the ground at z -3.6, -9.0, -14.7 |

Why: three emitter volumes that grow from 9.6 to 20 studs high, plus beam arcs whose biggest set is the farthest,
make the wave **grow as it travels** even though everything spawns on the same frame. Perspective from the caster's
camera would shrink the far end; the authored growth cancels that so the far end still reads big (inferred).

## 5. Particle stack
204 emitters; sampled every container (all of `reislash`, `Ground`, `Aura`, `Part`, `start`, `BladeFx`).

### 5a. Launch at the feet (`start/ground`, 29 emitters)
This is a shared **ground kick-off preset**: the same names, textures and values appear (scaled) in BreakerFist's
`startfloor` and Reishigriff's `Pop/ground`.

| Role | Textures | Count | Life | Size | Motion | Why |
|---|---|---|---|---|---|---|
| Pebbles | 104366780293196 (2x2) | 9 + 5 + 25 | 0.09-1.5 | 0 -> 0.22-0.45 -> 0 | speed 2-99, gravity -43 / -85 / **-251**, 85 deg cone or disc | three gravity classes: 25 snap down in < 0.5 s, 14 arc longer |
| Crescents | 18914193507, 17717027574 | 1-3 | 0.02-0.66 | 0.5-0.9 -> 8.7-12.2 | RotSpeed 60 to 8,400 deg/s | ground swirl |
| Ground rings | 12385813444, 119469865097672, 134323380005873 (x4 on `og`) | 1 | 0.07-1.15 | 0 -> 7.8-24.5 | static, drag 8-15 | flat rings around the feet |
| Dust | 124752080511673, 115170437214409, 132035136984347 | 1-6 | 0.19-1.46 | 0.8-2.5 -> 2.4-8 | speed up to 105, gravity -3 to -74 | |
| Wind | 15811890822, 139438232152559, 133793860760571 | 2-6 | 0.07-0.53 | 0.5-1.4 -> 7-9.8 | spin -190 to -1,524 deg/s | |

### 5b. Blade (`BladeFx`, welded to the sword, 3 s)
| Role | Textures | Count / rate | Life | Size | Look |
|---|---|---|---|---|---|
| Wisps | 16034453852 | stream 94/s | 0.127 | 0 -> 0.32 | red, speed 0-90 with **drag 40**, rise +6: flicker that stays on the blade |
| Sparks | 134714323365308 (4x4) | 6.75 burst + 47.7/s | 0.2-0.3 | 0 -> 0.69 | red #ff4343, rise +15 |
| Black sparks | 79701542878239 (4x4) | 9 + 45/s | 0.2-0.3 | 0 -> 0.5 -> 0 | black, rise +46: dark embers among red ones |
| Drip | 123849322315885 | 1 | 0.3 | 0 -> 1 -> 0 | black, speed 15.7, Squash 0.8 |
| Lightning | flipbooks, red | 3 + 12/s | | | crackle along the edge |

### 5c. Slash and impact at the blade (`reislash`, ~95 emitters)
| Role | Textures | Count | Life | Size | Light | Why |
|---|---|---|---|---|---|---|
| Slash sprites | 13805841956 (4x4), 17069520876 (4x4), 113271177845877, 117910074020553 | 1-5 | 0.04-0.52 | 10-20.5 | red #ff1e1e, **LE -2**, Brightness 12-45, ZOffset 3-5, LockedToPart | negative LightEmission with high Brightness = saturated red that stays dark-edged instead of blowing out to pink |
| Air cut | 93033686703960 (4x4), 14355738489 (4x4), 116550191623840, 13276318464, 119469865097672 | 1-2 | 0.05-0.78 | 0.4-2.4 -> 8.7-27.6 | grey, transparency 0.53-0.97 | big faint veils |
| Black accents | 140362134524123, 86909596823538, 12697203738 (4x4), 17069521113 (4x4) | 1-2 | 0.04-0.23 | 8-18.7 | black, LE 0 | dark half of the red-black palette |
| Shoot (forward) | 12192493538 (4x4), 134714323365308 (4x4), 8527116276, 12192472364 | 1-3 | 0.25-4.2 | 1.3 -> 5-7.7 | red sparks speed 18-223 forward, smoke 3.3-4.2 s | sparks thrown down the wave line; smoke is the long residue |
| Hit core | 6679618752, 15292526242, 4728868369, 15606777441 (4x4), 14506387041, 13603608421 (8x8), 16030531862 (4x4), 15314587909 | 1-3 | 0.015-0.18 | 2-52 | Glow 52 studs at transparency 0.74; Flash 49 -> 0 in 0.045 s at Brightness 55; ChangeColor LE **-5** Brightness 100 | 1-3 frame flashes; the 52-stud glow is the frame-one bloom |
| Red flares | 15860138158, 15883550458, 17090521281 (4x4), 17300439900 (4x4), 17281985565 (4x4) | 1.35-6 | 0.1-0.34 | 13-17.8 | Brightness 15-55 | `@EmitCount` 1.35 is rounded by `Emit` (fractional counts do nothing extra) |
| Shock rings | 95143770508905, 12911962998, 114592278634521 (4x4), 91317851614358 (4x4), 79011503859879 (4x4), 74406026456360, 87860081484419, 92949373282527, 70395408679231, 124692159307028 (4x4), 97090591725724 | 1-2 | 0.03-0.54 | 0 -> 9.9-33 | mostly grey #4a4a4a / #d5d5d5, transparency 0.47-0.81 | 11 different ring textures at 1-2 each: no repetition |
| Lightning | 101864038723314 (4x4), 98123739622251 (4x4), 107290544126158 (4x4) | 1-3 | 0.01-0.22 | 7.4-16.7 | red -> dark red, LE -1/-3, **Brightness 90** | speed up to 359 then drag 28: bolts that shoot out and stop |
| Red shockwaves | 89499126269426, 100168611174059 (4x4), 110902722360768, 91485173614603, 138698095349887 (4x4), 18786056829 (4x4) | 1-3 | 0.2-0.88 | 14-25 | red #ff2f2f and black | the slower 0.9 s rings that outlast the flash |

### 5d. The wave (`Ground`, `Aura`, `Part`)
| Role | Textures | Burst / stream | Life | Size | Notes |
|---|---|---|---|---|---|
| Ground crack | 90590209420988, 85225330366204 | 3 + stream 0.05-0.2 s | 1.0-2.7 | 8-10.8 constant | red #e62020, LE 0.8-0.9, Squash 0.5-0.7, flat (velocity-perpendicular, speed 0) | the burn mark; lasts longest of the red layers |
| Ground lines | 13528080351, 123331711329790 (4x4) | 10 + 50/s for 1 s | 0.015-0.1 | 0 -> 4-18.4 -> 0 | speed up to 1,032, drag 57-125, disc shape, LE -4/-5 | needles that fly out of the ground and stop within 2-6 frames |
| Rocks | 132059607447623 (8x8) | 15 + 16.9/s for 0.45 s | 0.16-0.94 | 1.14 -> 0 | speed 5-185, gravity -149, spin +-1,150 |
| Star | 17703072771 | 2 + 50/s for 1.17 s | 0.025 | 7.1 -> 0 | speed 104-163, red | 1-2 frame glints along the line |
| Dark lightning | 12362535518 (4x4), 88804381732159 (4x4), 16034511387 (4x4) | stream 25-55/s for 0.7 s | 0.03-0.15 | 6.8-8.8 | LE -1 to -5, Brightness 10-25 | continuous crackle for 0.7 s = the wave's "alive" time |
| Aura lines | 80727092057711 | stream 15 and 55/s for 0.6 s | 0.03-0.04 | 0 -> 21-23.7 -> 0 | speed 56, LE **-15**, ZOffset 6 | red streaks drawn in front of everything |
| Dust strip (`Part`, +0.1 s) | 104366780293196 (2x2), 124752080511673, 115170437214409 | 14 + 6 + 2 + 2 | 0.17-1.8 | 0.6-10.6 | gravity -10 to -80 | **three of its seven emitters have EmitCount 0 and Rate 0 and never emit** |

## 6. Beams, sound, scripting

### Beams (41)
| Set | Count | Texture | Colour | Brightness | Width | Curve | Transparency | Read |
|---|---|---|---|---|---|---|---|---|
| Crescent arcs (`Getsuga`), 3 groups | 9 per group (3 textures x 3 sizes) | 75697811762087 (TextureSpeed 12.8), 104038402269768 (6.4), 99672079048888 (18.1) | black -> red #df2121 at 34% -> black | 29 / 20 / 10 | Width0 12-45 -> Width1 0 | CurveSize0 5-20, CurveSize1 7-30 | first 20% invisible, ramps to opaque at 50%, opaque to the end | tapered crescents rising from the ground; the far group 1.4x wider (45 vs 32 studs) |
| Ground drag (grey) | 3 + 2 | 70652701353017, 86174286563984 | #6a6a6a / #e6e6e6 / #444444 | 0.1-0.5, LE 1 | 2.8-15 -> 35-65 | +-10 to +-18 | peak opacity 0.5-0.95 mid-beam | huge soft smears along the ground, 1,000 segments |
| Ground streak (red) | 2 | 116339994941741 (TextureSpeed 3.1) | red #e60000 -> black | 6 | 0 -> 21 | +-25 | peak opaque at 30% | the red core of the wave, 55 studs long |
| Vertical shards | 2 | 99672079048888 | grey | 0.1 | 0 -> 37 | +-14.9 | | |

All beams appear on the blast frame and are pinched to zero width over 0.35-0.7 s by the dispatcher `Tween`.
Width going to 0 instead of transparency going to 1 makes the arcs **collapse into thin lines** before vanishing, a
slicing read that a fade does not give.

`BladeFx` also holds 4 beams (red, black, Width 0.5-4, TextureSpeed +-4). Plain `EmitParticles` never enables beams
and the script only enables the beams of `BlastModel`, so the blade beams never show.

### Sound
None in the module. The slash and wave sounds are played elsewhere (server or animation events).

### Scripting
- Two `task.wait` calls divided by `Speed`, a status gate between them, a fire-and-forget `task.delay` per beam.
- The beam fade goes through the dispatcher (`ClientEffects.Fire{Type="Tween"}`) instead of TweenService directly:
  one code path for all generic tweens (inferred reason: lets the dispatcher handle cleanup).
- The blade rig is attached with a manual `Weld` from the weapon's `Blade` part, with a hard-coded C0 that is almost
  identity plus a 90 deg turn about Y: it lines the rig's long axis up with the blade.
- Most of the wave relies on `@EmitDuration` (burst + 0.05-1.17 s stream) instead of scripted loops.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Show every beam in a rig, hold, then pinch it shut (width -> 0) and hide it.
local function flashBeams(rig: Instance, hold: number, close: number)
	for _, beam in rig:GetDescendants() do
		if beam:IsA("Beam") then
			beam.Enabled = true
			task.delay(hold, function()
				local tween = TweenService:Create(beam, TweenInfo.new(close, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
					{ Width0 = 0, Width1 = 0 })
				tween:Play()
				tween.Completed:Wait()
				beam.Enabled = false
			end)
		end
	end
end

-- Values used: flashBeams(blastRig, 0.35, 0.35)
```

## 7. Why it works, flaws, rules
Works:
- **Strict two-colour palette**: saturated red only on cores, cracks, sparks and arc centres; everything else black
  or grey. Red sprites use LightEmission -1 to -5 with Brightness 20-100 so red stays red instead of blooming to
  pink-white.
- **Distance through layout, not time**: emitter volumes from 10 to 28 studs, growing in height, all fired on one
  frame, read as a wave that rolled out.
- **Three lifetimes**: 1-6 frame flashes and lines, 0.6-0.7 s streams and beams (the wave's life), 1-4 s cracks and
  smoke (the aftermath).
- Width-pinch beams.

Flaws:
- 4 blade beams and 3 dust emitters are authored but can never appear.
- `@EmitCount` 1.35 / 2.7 / 6.75 values come from scaling a rig in the plugin; `Emit` truncates them.
- The 8 s cleanup is twice the longest particle life.
- No sound in the effect module; timing of audio relative to the 0.716 s release cannot be checked here.

Rules:
1. For a ground wave, place 3-4 emitter volumes along the line at even spacing (~8-9 studs) and grow their height
   1.5x per step toward the far end.
2. Fire the whole wave on one frame; sell travel with layout, a 0.1 s delayed dust layer and 0.6-0.7 s streams.
3. Build crescents from 3 beam textures x 3 widths (12-45 studs), TextureSpeed 6-18, a transparency ramp that hides
   the first 20-35% of the beam, then pinch Width -> 0 over 0.35 s after a 0.35 s hold.
4. Saturated colour sprites: LightEmission -1 to -5, Brightness 15-90; keep at least half the layers black or grey.
5. Divide every wind-up wait by the animation speed and re-check the move status before the release.
6. Gate shake range to roughly the caster's own space (40 studs) for a long-reach attack.

Anti-patterns seen: beams in a rig that the emit path never enables; zero-count, zero-rate emitters; fractional
EmitCount values.

## Gaps
- All `Getsuga` beams reference attachments named `B`; six sibling attachments share that name, so the exact
  endpoint pair of each arc cannot be resolved from the extract (arc lengths of 5-25 studs are estimated from the
  attachment spread).
- Forge `*_Curve` attributes on beams are binary and unused on this path.
- Sounds for this move are not in the module.
