# BloodTax

**What the player sees.** The caster cuts their own hand (red-black flicker frames and a blood burst around the body, blade outlined dark), winds up for ~0.8 s while a wide blood trail follows the blade, then releases one very large horizontal crescent of red-to-black slash sprites with a fan of blood splashes, ink pools on the floor and grey ground dust. About 1.3 s later the whole sequence repeats with a diagonal second slash.

**Category.** Slash (two-hit melee AoE with self-buff wind-up). Follows the caster; no projectile.

**Size.** Script 302 lines, 506 instances: 384 ParticleEmitters (233 unique after removing exact duplicates), 6 mesh layers (12 Start/End parts), 8 Trails, 1 Highlight, 1 PointLight, 5 Sounds. No Beams.

**Arguments.** `Character`, `Speed` (animation speed multiplier; every wait is divided by it), plus the dispatcher handle. The weapon must contain a part `Blade` with attachments `Base` and `Tip`, otherwise the module exits silently.

---

## Timeline

All script waits are `seconds / Speed`. Times below are for Speed = 1. "Gate" = the module checks that the caster still has the status `BloodTaxActive` and aborts the rest if not (interrupt support). Gates exist only in the first half.

### Hit 1

| t (s) | What fires | Values |
|---|---|---|
| 0.000 | `Startup` model cloned to root CFrame, emitted | 13 emitters, all EmitDelay 0; one (`Shockwave1`) streams for 0.3 s. Model destroyed at +3 s |
| 0.000 | Screen shake | Duration 0.5, Intensity 50, Range 50 studs |
| 0.000 | Sounds `HandSlice` 9067237166 + `Absorb` 8128405702 | parented to root part, default pitch/volume |
| 0.000 | Blade Highlight | fill black 0.471, outline (58,1,1) 0.384, both tweened to 1 over 1.0 s (Sine InOut), destroyed at 1.0 s |
| 0.050 | Gate. `StartFrames` model cloned, welded to root part, all emitters `Enabled = true` | 12 emitters at Rate (continuous), lifetimes 0.01-0.1 s = per-frame flicker |
| 0.533 | Blade trails on | 8 trails, enabled for 0.417 s (off at 0.950) |
| 0.800 | `StartFrames` emitters disabled | 0.75 s after enabling; model destroyed at 4.05 |
| 0.833 | Gate. `MiniImpact` emitted, 10.5 studs in front, 1.5 up | 2 flicker emitters, EmitDuration 0.35 s |
| 0.850 | Gate. `InitialSlash` (3 mesh layers via MeshEffects_AutoFire) | durations 0.34, 0.38, 0.70 s |
| 0.866 | Gate. `SlashModel` emitted: slash stack, shockwaves, ground dust, 6 droplet fans, 3 floor-ink planes, spec burst | ~245 emitters; delayed ones: floor splash +0.12, ink ring +0.293 and +0.465, droplet streak +0.042, wind disc +0.1 |
| 0.866 | Sounds `Slash1` 6006851551, `Slash2` 6051772613 (pitch 1.35, vol 1), `FireSlash` 6455691350 (vol 1) | at world position (temporary attachment) |
| 0.866 | Screen shake | Duration 0.6, Intensity 70, Range 70 |
| 0.866 | `SlashLight` PointLight on slash root | Range 5, Brightness 0.2 -> both 0 over 0.75 s |
| 0.866 | `ContrastFlash` | only if camera was < 100 studs from caster at t=0 |
| 0.999 | Gate | |
| 2.199 | Gate. Start of hit 2 | 1.2 s rest |
| 4.866 | `SlashModel` destroyed | +4 s; longest residue (floor `spec3`, life 2.4-7.5 s) is cut off here |

### Hit 2 (no gates after 2.199)

| t (s) | What fires | Values |
|---|---|---|
| 2.199 | `Startup` again + shake 0.5/50/50 + `HandSlice` + `Absorb` + blade Highlight 1 s fade | identical to t=0 |
| 2.249 | `StartFrames` again (welded, on for 0.75 s) + a second shake 0.5/50/50 | shake repeated 0.05 s after the first one |
| 2.782 | `impactbefore` attachment parented to the caster `Torso`, emitted | 3 emitters, life 0.12-0.7 s; destroyed +3 s |
| 2.782 | Blade trails on for 0.817 s (off at 3.599) | twice as long as hit 1: trail persists through the release |
| 3.082 | `MiniImpact` | as before |
| 3.166 | `initialslash2` meshes + `SlashModel2` particles + 3 slash sounds + shake 0.6/70/70 + light + ContrastFlash | wind-up is 0.967 s vs 0.866 s for hit 1 |
| 7.166 | `SlashModel2` destroyed | |

**Total.** 3.17 s of scripted beats, ~7.2 s until the last clone is destroyed. Wind-up to release ratio: 0.87 s anticipation, release sprites live 0.07-0.5 s, residue 1-5 s.

Why the beat spacing: the 16-17 ms steps between `MiniImpact`, mesh slash and particle slash (0.833 / 0.850 / 0.866) are one frame each at 60 fps. The pre-flash appears one to two frames before the body of the slash, so the eye is already at the hit point when the large sprites appear (inferred; the numbers are consistent with animation keyframe times at 60 fps: 0.05 = frame 3, 0.533 = frame 32, 0.833 = frame 50, 0.866 = frame 52).

---

## Camera, screen and lighting

| Effect | Numbers | When / why |
|---|---|---|
| Shake (hand cut) | Intensity 50 -> shaker magnitude 2.5 (intensity x 0.05), roughness 9, fade-in 0.02 s, position influence 0.55 studs, rotation influence 0.18, held 0.5 s then faded out; only if the local character is within 50 studs | Marks the self-damage cost as a hit on the caster. Half a second covers the whole flicker-frame burst |
| Shake (slash) | Intensity 70 -> magnitude 3.5, 0.6 s, range 70 | 40% stronger and 20 studs wider than the wind-up shake so the release ranks above the anticipation |
| ContrastFlash | A ColorCorrection tweened in 0.1 s toward Brightness +0.1, Contrast +2, Saturation -1, Tint (163,163,163); after 0.05 s tweened back over 0.1 s; removed at 0.25 s | A 3-frame desaturated high-contrast pop on the release frame. Because the slash sprites are saturated red at Brightness 25-55 and the frame is desaturated, the sprites lose colour for 50 ms and return, which reads as an impact frame. Gated to camera distance < 100 studs for comfort of bystanders |
| Highlight on blade | fill black 0.471, outline dark red 0.384 -> 1 over 1 s | Darkens the blade silhouette against the bright blood sprites exactly while the wind-up flicker plays (value contrast). Cheap: one Highlight, auto-removed |
| PointLight | Range 5, Brightness 0.2 -> 0 over 0.75 s, default white | Effectively invisible at these values (see Flaws) |

No FOV change, no blur, no Lighting edits. The module stays readable by other players because nothing global except the 0.25 s flash is touched.

---

## Mesh VFX

Three layers per hit, fired by the auto-fire folder convention. All three are **invisible parts carrying a Decal on a SpecialMesh**: the part stays at Transparency 1, the decal starts at 0 and tweens to 1, and only the CFrame rotates (Start and End have identical size, position and mesh scale). So each layer is "a textured mesh that spins a fixed angle while fading".

| Layer | Mesh / texture | Part size, mesh scale | Colour | Rotation Start -> End (hit 1) | Duration, easing | Read |
|---|---|---|---|---|---|---|
| `Slash` | mesh 13977609871 (crescent), decal 13977582544 on Back face | 22.9 x 5.7 x 11.5; scale (-14.5, -7.2, -14.5) (negative = mesh flipped inside-out so the decal shows on the inner face) | decal #ff5500, part Neon #111111 (hidden) | yaw -103.7 -> -145.0 (41 deg), pitch ~11, roll -4.7 -> -8.4 | 0.34 s, Cubic Out for part and decal | The fast orange-red core arc. 41 deg in 0.34 s with Cubic Out means ~30 deg in the first 0.1 s: reads as blade speed, then hangs |
| `maorwoa` | mesh 6582567291, decal 15797026410 | 24.2 x 12.7 x 23.1; scale (17.0, 88.8, 16.2) | decal #3e0606 (very dark red) | yaw 60.9 -> -84.1 (145 deg), pitch -5.9 -> 18.2 | 0.38 s, part Sine In, decal Quad In | Dark wide swirl that *accelerates* (ease In) and fades late (Quad In keeps it opaque for the first half). It is the shadow layer under the bright sprites: gives the arc a dark edge so it reads on bright maps |
| `thing` | mesh 15499321195, decal 13575244746 | 1.18 x 3.68 x 1.18; scale -16.9 uniform | decal #340707 | yaw -176.3 -> 110.1 (73.6 deg the short way), tilt 9 deg | 0.7 s, Cubic Out | Slow dark follow-through ring, twice as long as the others; fills the 0.3 s after the bright sprites die so the slash does not vanish abruptly |

Position: all three are centred 1.2-1.3 studs to the side and 0.6-1.8 studs above the root (chest to shoulder height), not at the blade. Why: a horizontal slash around the body reads best as a disc centred on the torso; the blade trail already marks the weapon.

Size: the visible diameter is ~23-24 studs, the same as the main slash sprites (18-24 studs). Mesh and sprites share one radius so they overlap into one arc.

Hit 2 (`initialslash2`) reuses the same three layers with the rotations re-authored for the diagonal cut: `Slash` pitch -18.5 -> -7.1 and roll 2.6 -> 16.3 (yaw 40 deg sweep again), `maorwoa` pitch 20.6 -> -12.1, `thing` roll 21.2. Sweep angle and durations are unchanged; only the plane tilts ~20 deg.

---

## Particle stack

All emitters are `Enabled = false` and fired by attribute (`EmitCount`, `EmitDelay`, `EmitDuration`). Colour sets: bright stack uses the ramp **#ff3930 -> #8b201b -> #601410 -> #0e0303 -> #000000** (red to black within the particle's life); liquid uses flat dark reds (#3a0c0c, #370206, #73050b, #9b0512); ground dust is neutral grey (#9d9d9d, #535353).

### A. Startup (hand cut, t=0 and 2.199): 13 emitters, on/near the body

| Role | Emitter | Texture | Count | Life (s) | Size | Speed / forces | Look |
|---|---|---|---|---|---|---|---|
| Core puff | `26`, `Smokey Shockwave` | 12402862092, 12318427672 | 1 each | 0.4 | 1.7 -> 8.5 | speed 0.001 | transparency 1 -> 0.33 at 16% -> 1; ZOffset 2; pure #ff0000, Brightness 0-0.3 |
| Energy | `Energy Esque` | 113398526623218 | 2 | 0.2-0.4 | 3.9 -> 7.0 | 3.9, spread 360 | opaque -> 1 |
| Wind ring | `wind` | 92170390675939 | 2 | 0.4-0.8 | 3.0 -> 9.6 | still, RotSpeed -200, VelocityPerpendicular | LightEmission -1 (subtractive, darkens), transparency 0.6 -> 1 |
| Shock stream | `Shockwave1` | 72419239106833 (4x4) | 2 + stream 0.3 s at Rate 7 | 0.1-0.25 | 9.4 constant | locked, VelocityParallel | #ff2e2e -> black, LE -0.5 |
| Slash discs | `Slash` x3 | 121282538198418, 90891720768899, 137004574413616 | 3 / 1 / 1 | 0.43-1.2, 0.4, 0.1 | 0 -> 9.9 (eased) | 2-7, drag 2.4, Disc shape | one additive (LE 1), one black LE -5, one #510000 Brightness 15 LE -5 with 0.1 s life: a white-ish layer, a black layer and a 6-frame dark flash stacked |
| Blood splash | `Images/Splash1`, `Images/1 (1)` | 85239189459475, 71193573839739 (4x4) | 3 each | 0.6-1.2 | 0 -> 5 | speed 18 / 35.5, drag 6, gravity -30 / -72 | #ff4040, Squash 0 -> 0.375 (stretches while falling), ZOffset 2 |
| Rising streak | `Energ` | 95352904391913 (4x4) | 3 | 0.7-0.9 | 0 -> 9.2 | speed 15.8, accel +30 up, drag 5, spread 67 | starts 2.8 studs below centre; Brightness 12, ZOffset 3.2, VelocityParallel |
| Edge glint | `Edge2` | 118309286626076 | 1 | 0.3 | 4.65 | RotSpeed 900 | Brightness 25, black -> red -> black colour, ZOffset 1.5 |

Why: nothing travels more than ~3 studs except the two gravity splashes. The cost of the move (self-damage) is shown as a tight burst on the body with blood falling, so it cannot be confused with an attack on someone else.

### B. StartFrames (0.05-0.80 s, welded to the caster): flicker frames

12 emitters left on at their authored Rate, each particle living **0.01-0.1 s** with speed 0:

| Emitter | Texture | Life (s) | Size | Notes |
|---|---|---|---|---|
| `IF1`..`IF4` | 117082277271663, 71259871286383, 88833424041408, 86971965674147 | 0.01-0.1 | 4.2 +-1.3 / 3.4 +-3.4 | pure black, random rotation; hand-drawn "impact frame" scribbles |
| `IF5` | 124816156033653 (4x2 flipbook, random start) | 0.025-0.075 | 3.4 +-3.4 | black, ZOffset 5 (in front of the character) |
| `Dust` | 97816166059136 | 0.025-0.05 | 4.2 +-2.1 | #a80404 -> black, Squash +-1 |
| `Ink1` x2 | 82187985523942 (4x4 random) | 0.05-0.1 | 3.2 / 1.4 | ZOffset -2 (behind the character); one stretched with Squash 2 |
| `aura` | 92442438606596 (4x4) | 0.5 | 3.25 | Brightness 15, locked, ZOffset -3, Disc shape 15% |
| `Lines` x2 | 80836176369295 (4x4, 24 fps) | 0.6-1.25 | 7.1 / 4.3 | FacingCameraWorldUp, ZOffset 5-6, transparent for the first 45-54% of life then opaque: delayed vertical streaks |

Why it works: 1-6 frame lifetimes with random rotation and random flipbook start give a different black/red drawing every frame around the body, i.e. a 2D-animation "smear frame" look without any screen-space effect. Black sprites at ZOffset 5 in front and ink at ZOffset -2/-3 behind sandwich the character. Welding the model to the root part keeps it on the body while the animation moves.

### C. MiniImpact (0.833 s): pre-flash

`IF4` and `IF5` again (textures 86971965674147, 124816156033653) at size 6.5 +-6.5, colour #c51414 -> black, Brightness 0.4, streamed for 0.35 s. Placed 10.5 studs in front of the root: tells the eye where the arc will pass one frame before it does.

### D. SlashModel main arc (0.866 s): part `Slash2`, 4 attachments, 71 emitters

All sprite layers are `VelocityPerpendicular` with speed ~0 and lifetime 0.07-0.5 s: a flat disc stack lying in the slash plane (the part is rotated (0,-90,-90) for hit 1 and tilted a further -20 deg for hit 2).

| Role | Emitters (examples) | Textures | Count | Life (s) | Size (studs) | Brightness / LE | Notes |
|---|---|---|---|---|---|---|---|
| Body arc | `Main2` x2 | 14121731676 (4x4, 36 fps) | 12 + 12 | 0.265 | 23.8 and 22.1 constant | 40 / 0 | RotSpeed +313 deg/s, locked. 24 overlapped copies build density; two radii 7% apart thicken the edge |
| Arc variants | `slash` x6, `Slash` x4, `___1` x2, `4`, `CirclingX1/2` | 96061184678308, 139204209896688, 98146505413282, 14789777643, 111042738169658, 13805841956, 72746470707236, 113275480918606, 80324667044251, 16009151649, 79011503859879, 16709589914, 80503520024584 | 1-4 each | 0.075-0.86 | 15.5-24 | 10-55; LE from -2 to +0.5 | Each has a fixed start Rotation (-180 to 130 deg) and RotSpeed from -558 to +1227 deg/s, so the copies are offset around the circle and counter-rotate. ZOffsets -0.1 to 1 only order the layers |
| Flash frames | `Slash14`, `Slash31`, `1`, `Slash1`, `Top` (#ff4618) | 17069522501, 91842381194398, 12697203738, 111372328934818, 16734954586 | 1-5 | 0.068-0.25 | 0 -> 24 or 9 -> 22 | 45 | Brightest and shortest layer (4-15 frames). Transparency 1 -> 0 by 8% -> hold to 33% -> 1 |
| Dark counter-layer | `White Slash` (black), `slash` black x2, `Black` x2, `Alpha` | 13712001094, 81574759803255, 13580357521, 138307887351883, 17069520876 | 1-4 | 0.1-0.95 | 17-29 | 0-5, LE -1 to 0.4 | Black or #40100e sprites of the same shape. One black pair spins at 1537 deg/s for 0.1-0.18 s, the other flies outward at 11-78 studs/s with drag 8 |
| White expansion | `Top` x4 | 17202494311, 16216750064, 13780268621 | 1-3 | 0.016-0.25 | 0 -> 40 and 0 -> 75 | 2.5-5, LE 1 | 1-4 frame white disc that expands to 40-75 studs: the widest element in the module, visible for ~60 ms |
| Shockwaves | `shockwave` x4 | 134331135780741, 123667589944968, 103517272574292, 134323380005873 | 1-2 | 0.24-2.1 | 0 -> 30-46 | LE 1, grey #7e7e7e / mint #a9e5c4 | Minimum transparency 0.57-0.96: faint. Drag 3 |
| Wind | `wind` x5, `Wind`, `Newpart`, 2 unnamed, `air1`, `airspikes` | 125422171811940, 110382955168011, 135850838410962, 123377072448937, 108159585520170, 100503997432266, 114460341920909, 18527700887, 136186507178613, 93033686703960, 14355738489 | 1-4 | 0.19-5.9 | 0 -> 23-45 | mostly LE 1, grey or black | The 3 black `wind` discs live 1.2-6 s and grow to 23-45 studs: slow dark residue rings in the slash plane |
| Impact spark | `Impact` | 91222348590056 (2x2) | 2 | 0.091 | 0 -> 18.6 at 14% -> 0 | 43, LE 1, ZOffset 5 | 5-frame white star on top of everything |

### E. Ground dust (attachment `Smoke`, 3.8 studs to the side): 11 emitters, grey

| Emitter | Texture | Count | Life (s) | Speed | Accel Y | Drag | Size peak |
|---|---|---|---|---|---|---|---|
| `rocks_groundcolor` | 117426125902934 (2x2) | 24 | 0.25-0.75 | 53-263 | -105 | 8.1 | 0.91 |
| `SM1` | 136883146268201 (4x4) | 5 | 0.18-0.39 | 60-181 | -371 | 15 | 26 |
| `smoke` x2 | 101799626262607, 89897879434523 | 4 + 4 | 1.0-1.5 | 55-142 | -43 / -113 | 6.9 | 9.6 |
| `Extra` x2 | 125454357295406, 84134303851807 | 5 + 7 | 0.3-1.7 | 23-124 | -13 / -17 | 4.4 | 6-12 |
| `Dust` x2 | 90981970439968, 115681617784392 | 5 + 5 | 0.67-1.96 | 12-40 | -8 | 2.3 | 18-20 |
| `WindVFX` | 17613711860 | 4 | 0.24-0.55 | 42-66 | 0 | 15.9 | 29, RotSpeed 3185-3981 deg/s |
| `IMPACTFAST` x2 | 10039693328, 17524077902 | 1 + 1 | 0.06 / 0.11 | 0 | | | 0 -> 46 (black, Brightness 25) and 25 (white) |

Pattern: very high launch speed with very high drag (speed 60-260, drag 7-16) so particles reach their final radius in ~0.1 s and then hang. Grey, LE -0.1, Brightness 1.5: deliberately not red, so the ground reaction is separated from the blood by hue.

### F. Droplet fans (6 parts `Bloodparts`, 13 emitters each = 78)

Six invisible plates (8-15 x 3.7-5 x 1.7 studs) placed in an arc 10-16 studs from the root, at heights from 0.3 to 10 studs, each rotated a further 30-45 deg around the slash axis (roll 25.9, 55.9, 100.9, 145.9, 175.9, -169.1). Each plate emits the same 13-emitter kit along its local +X (the outward direction):

| Emitter | Texture | Count | Life (s) | Speed | Accel | Size | Notes |
|---|---|---|---|---|---|---|---|
| `Lines1` | 92739127994935 (4x4) | 2 | 0.11-0.37 | 29-68 | +85 local X | 0 -> 6.9 | VelocityParallel, Brightness 10, LE 0.5, red -> black |
| `Lines2` x2 | 126890051112534, 126986688735060 | 1 + 1 | 0.25-1.04 | 15-48 | +43 / +52 X | 0 -> 6.5 / 7.8 | spread 15 |
| `Specs` | 86803938979691 (4x4) | 3 | 0.32-0.64 | 17-38 | +31 Y | 0 -> 6.9 | Brightness 55 with LE -5: hot core, dark edge |
| `B` x3 | 84050605709216 (8x8), 123323384976032, 83265785432908 | 8 / 4 / 2 | 0.1-1.3 | 0-49 | +23 X | 0 -> 5.4-9.6 | flat dark #3a0c0c blood sheets |
| `Liq`, `Liq2`, `LiqA` | 107890696006145 (2x2), 135430052658408 (4x4), 115729846840872 | 4 / 5 / 2 | 0.1-1.25 | 3-28 | -19 to -21 Y | 0.3 -> 1.8, or 0.39 -> 0 | small drops under gravity, spread 35, LightInfluence 0.5 |
| `Emit/Enable` | 4581839269 | 2 | 0.33-1.17 | 5.7-11.3 | | 0.2 -> 0.6 -> 0 | Squash -0.07 -> -1.5: thins into a thread |
| `Images/Splash1` | 85239189459475 (4x4) | 4 | 0.25-0.58 | 4.9 | -19.7 X | 0.2 -> 3.4 | locked |
| `Slash` | 97676719837723 (2x2) | 2 at +0.042 s | 0.021 | 0 | | 5.3 | 1-frame dark tick, ZOffset 5 |

Why six plates instead of one wide emitter: each plate has its own orientation, so streak sprites (`VelocityParallel`) are aimed tangentially along the arc and the fan follows the curve of the cut. One emitter with a wide spread would give a cone from a point. 38 particles per plate x 6 = 228 particles for the whole fan.

### G. Floor ink (`FirstSlashFloor`, 3 thin planes at ground level)

Planes 28 x 15 (11.8 studs ahead) and two 17 x 9.4 (13-15 studs to each side, yawed 48 and 138 deg). Emitters are `VelocityPerpendicular`, speed ~0, so sprites lie flat on the plane:

| Emitter | Texture | Count | Life (s) | Size | Colour / look |
|---|---|---|---|---|---|
| `ink111`, `ink2` | 86416426159474 | 3-6 | 0.7-3.3 | 0 -> 1.9 at 16% -> 3.0-3.6 | #e70707 -> #390909 -> black, Brightness 3 |
| `SMOKEINKFASTT` | 126986688735060 | 3 | 1.6-3.2 | 0 -> 2.5 -> 2.7 | LE -1 |
| `smoke` | 97882896302924 | 3 | 1.5-4.8 | 0 -> 6.6 -> 10.7 | transparency 0.85 -> 1, LE -1 |
| `spec3` | 124677085097287 | 2 | 2.4-7.5 | 0 -> 6.2 -> 11.2 | near-white -> black |
| `kiliblood` x2, `Lost3`, `LostB` | 120935868201345, 132665558312295 (or 93074294319468), 133150260352899, 112887315325706 | 1-3 | 0.5-2.5 | 2.2-7.5 (+-100%) | static decals: opaque for 50% of life then fade; ZOffset 0.1-1 |
| `B` x2 | 75300268133380 at +0.465 s, 119528699075620 at +0.293 s | 2 / 3 | 3.3-7.0 / 0.1 | 2.8 / 4.2 | Disc shape 70%; delayed pool appearing after the drops would land |
| `needstobeblooddroplets` | 117379625742905 | 16 | 0.6-3.5 | 0 -> 0.21 -> 0 | speed 6-21, gravity -20.6: small drops bouncing up from the pool |
| `swirlspec2` | 116291645089590 (4x4) | 6 | 0.2-1.7 | 4.9 -> 9.5 | Brightness 30, ZOffset 3.2 |
| `Images/1 (1)` | 86395858128604 (4x4) | 2 at +0.12 s | 0.6-1.0 | 0 -> 6.2 | upward splash |

Why: this is the residue layer. Everything bright is gone by 0.5 s; the floor pools hold for 2-5 s and are the only thing left on screen between the two hits, which keeps the area of effect readable during the 1.3 s rest.

### H. Spec burst (`PartRotate`, 3.6 studs ahead, tilted 57 deg): 10 emitters

`spec1` x2 (131603191487754, 114093177547202; 14 each, life 0.4-1.3, speed 24-75, drag 4.3, size 0 -> 3.2, **Brightness 100 with LE -1**), `spec2` (114528796951522; 6, speed 69-120, drag 11), `shard` (105074507222459; 4, size 11 -> 0, speed 40-160, Brightness 30), `smoke` (97882896302924; size 0 -> 22.7, life 1-3 s), `SMOKEINKFAST`/`SMOKEINKFAS2T`/`dropletbig` (78683437280789, 77669078050852, 107969073179776; gravity -24 to -40). This is the directional throw of debris along the follow-through.

### I. impactbefore (hit 2 only, on the Torso, 2.782 s)

`hit` (10598374841; 1 particle, 0.12 s, size 11.4 -> 2.5 at 25% -> 0, Brightness 55, LE -2, ZOffset 4, RotSpeed 500) plus two `Images/Splash1` (85239189459475, 74154593356933; 3-4 particles, 0.3-0.7 s, size 0 -> 6.7-10). A shrinking star on the chest 0.38 s before the second release: the second cut costs blood again.

### Hit 2 scaling

`SlashModel2` is `SlashModel` duplicated and scaled: arc sprites x1.017, floor ink x1.31, droplet fans x1.2, spec burst x0.89-1.08, floor planes reduced from 3 to 2, droplet plates mirrored (high side on the left). Same textures and counts.

---

## Beams / trails

No Beams. Eight Trails live in a `Trails` folder and are cloned onto the blade for each wind-up. Two fresh attachments are created at 7 and 13 studs along the blade's `Base` attachment Z axis (a 6-stud span that starts beyond a normal blade length, so the trail is drawn outside the weapon), kept 5 s.

| Trail | Texture | Lifetime (s) | WidthScale | Colour | Transparency | Brightness / LE | Role |
|---|---|---|---|---|---|---|---|
| `trail2` | 92045623692639 (TextureLength 2.3) | 1.4 | 25 | #ff1313 -> #0d0101 at 27% -> black | 0 -> 1 linear | LE 0.2 | wide red body |
| `trail22` | 95441017076616 (TextureLength 3) | 0.7 | 15 | #510000 | 0.5 -> 1 | | dark under-layer |
| `paintpart2` | 104895384453603 | 3 | 2 | #881212 -> #bc1818 -> black | opaque to 20%, gone at 31% | 1.4 | paint stroke |
| `trail66` | 130010577725965 | 2.5 | 2 | #ff2121 | opaque to 20%, gone at 31% | 0.01 | |
| `trail44` | 128629272858675 | 2.5 | 0.7 | #900002 | opaque to 20%, gone at 27% | 0.01 | thin line |
| `trail55`, `trail77`, `trail88` | 121479689816690, 95441017076616, 115430467252178 | 2.5 | 0.5 | #460505 -> black | opaque to 14-16%, gone at 20-23% | 6, 7, 8 | bright thin edge lines |

All are FaceCamera, MaxLength 50, MinLength 0.017. The six narrow ones use a long Lifetime (2.5-3 s) but a transparency curve that reaches 1 at 20-31%, so the visible length is 0.5-0.9 s with a hard cut-off instead of a soft taper: a painted stroke with a defined end. Enabled for 0.417 s (hit 1) and 0.817 s (hit 2), then only disabled, not destroyed; the trail finishes fading on its own.

---

## Sound

| Sound | Id | When | Settings |
|---|---|---|---|
| `HandSlice` | 9067237166 | 0.000, 2.199 | on root part (follows) |
| `Absorb` | 8128405702 | 0.000, 2.199 | on root part |
| `Slash1` | 6006851551 | 0.866, 3.166 | at world position |
| `Slash2` | 6051772613 | 0.866, 3.166 | PlaybackSpeed 1.35, Volume 1 |
| `FireSlash` | 6455691350 | 0.866, 3.166 | Volume 1 |

Three sounds are layered on the release (a base swing, the same family pitched up 35% for the sharp transient, and a whoosh/fire tail). Wind-up sounds are parented to the character so they move with it; release sounds are dropped at a fixed point so the hit stays where it happened.

---

## Scripting technique

- **One linear coroutine with status gates.** The module is a straight sequence of waits. Before each beat of hit 1 it re-checks a status marker on the character and returns if the server removed it. This is how a stun or cancel stops the VFX without any cancel message.
- **Speed scaling.** Every wait and both trail durations are divided by the `Speed` argument, so the VFX stays in sync when the animation is played faster. Emitter lifetimes and mesh durations are not scaled.
- **Clone, pivot, emit, debris.** Each beat is: clone a Model whose PrimaryPart is a 0.1-stud `Root`, parent to the debris folder, `PivotTo(root.CFrame)`, schedule destroy (3-4 s), call the emit helper. Layout is authored in Studio relative to `Root` standing 3 studs above the floor, so the script never positions individual parts and the ground planes land on the floor without a raycast (assumes flat ground at standing height).
- **Follow vs lock.** `StartFrames` is welded to the root part (follows during the wind-up). Slash models are only pivoted once (locked to where the swing happened). `impactbefore` is parented to the Torso.
- **Camera-distance gate** computed once at t=0 and reused for both flashes.
- A RaycastParams object is built and never used; no ground sampling takes place even though some emitters are named or tagged for ground colour.

Generic version of the gated, speed-scaled sequence:

```lua
--!strict
type Beat = { at: number, run: () -> () }

local function playSequence(beats: { Beat }, speed: number, stillActive: () -> boolean)
	local elapsed = 0
	for _, beat in beats do
		local waitFor = (beat.at - elapsed) / speed
		if waitFor > 0 then
			task.wait(waitFor)
		end
		elapsed = beat.at
		if not stillActive() then
			return -- interrupted: later beats never spawn
		end
		beat.run()
	end
end

local function spawnBurst(template: Model, at: CFrame, lifetime: number, emit: (Instance) -> ()): Model
	local burst = template:Clone()
	burst:PivotTo(at)
	burst.Parent = workspace:FindFirstChild("Debris") or workspace
	task.delay(lifetime, burst.Destroy, burst)
	emit(burst)
	return burst
end
```

Timed trail on a weapon:

```lua
local function flashTrails(blade: BasePart, base: Attachment, templates: { Trail }, nearOffset: number, farOffset: number, seconds: number)
	local near, far = Instance.new("Attachment"), Instance.new("Attachment")
	near.Parent, far.Parent = blade, blade
	near.WorldCFrame = base.WorldCFrame * CFrame.new(0, 0, nearOffset)
	far.WorldCFrame = base.WorldCFrame * CFrame.new(0, 0, farOffset)

	local live = {}
	for _, template in templates do
		local trail = template:Clone()
		trail.Attachment0, trail.Attachment1 = near, far
		trail.Enabled = true
		trail.Parent = blade
		table.insert(live, trail)
	end

	task.delay(seconds, function()
		for _, trail in live do
			trail.Enabled = false
		end
		-- destroy after the longest trail Lifetime so the tail can finish fading
		task.delay(3.5, function()
			for _, trail in live do trail:Destroy() end
			near:Destroy(); far:Destroy()
		end)
	end)
end
```

---

## Why it works / what to steal

1. **Three-frame release ladder.** Pre-flash at T-2 frames (0.833), meshes at T-1 (0.850), sprite stack + sound + shake + flash at T (0.866). Stagger the cheapest cue first.
2. **Lifetime tiers.** Flash 0.016-0.1 s (1-6 frames), arc body 0.2-0.3 s, wind/dark residue 1-6 s, floor ink 2-5 s. Each tier is 3-10x the previous one. The effect never ends on a single frame.
3. **Every bright layer has a dark twin.** For each red sprite at Brightness 25-55 there is a black or #40100e sprite of the same shape (LE -1 to -5, or plain black). The dark copy gives the edge; without it the arc washes out on bright maps.
4. **Brightness with negative LightEmission** (55 with -5, 100 with -1) gives a saturated hot core that still occludes the background. Use it for blood, ink, paint: anything that should look opaque but vivid.
5. **Build an arc from many still discs, not moving particles.** 60+ `VelocityPerpendicular` sprites with speed ~0, fixed start rotations spread over 360 deg and RotSpeed between -558 and +1227 deg/s. Motion comes from flipbook playback and spin; position is exact.
6. **Flicker frames for anticipation.** Continuous emitters with 0.01-0.1 s lifetimes, random rotation, black + one accent colour, ZOffset +5 and -2/-3 around a welded character. 0.75 s of it sells a "drawn" wind-up.
7. **Fans from oriented plates.** 6 plates x 13 emitters aimed tangentially beats one emitter with a wide spread: streaks follow the curve.
8. **Fast launch, heavy drag** for dust and specs (speed 50-260, drag 7-16): shape is established in 0.1 s then hangs.
9. **Hue-separate the ground reaction** (grey dust) from the element (red), so both read.
10. **Trails with hard cut-offs.** Long Lifetime, transparency reaching 1 at 20-30%: a stroke with a defined tail.
11. **Rank the shakes.** Wind-up 50 / 0.5 s / 50 studs, release 70 / 0.6 s / 70 studs. Second hit is re-authored (tilted 20 deg, floor ink x1.31), not replayed.
12. **Global screen effects are distance-gated** (flash < 100 studs from camera, shake by range), everything else is world-space.

## Flaws / anti-patterns

- **Dead PointLight.** Range 5, Brightness 0.2, white, on a 24-stud red slash: invisible. Should be Range ~25-30, Brightness 3-5, colour #ff3930, 0.15-0.25 s.
- **Hit 2 has no interrupt gates** after its first one, and the trail/attachment clones are never destroyed explicitly (attachments 5 s, trails only disabled): cancelled casts still play the full second slash and trails accumulate on the blade until the weapon is removed.
- **Double shake** at 2.199 and 2.249 with identical values; the second is redundant.
- **Copy-paste structure.** Hit 2 is the hit-1 code duplicated with changed numbers and 8 levels of nested conditionals. A beat table (see snippet) removes both problems.
- **Emitter count.** ~245 emitters fired in one frame per slash (384 in the module), many with EmitCount 1 and near-identical settings; several pairs differ only by 7% size. Half the arc variants could be merged with a size envelope.
- **Unused work.** RaycastParams built and never used; `UseGroundColor` attributes and `rocks_groundcolor` naming imply ground-colour sampling that this module never performs, so rocks stay #f7f7f7 on every surface.
- **Flat-ground assumption.** Floor ink planes are authored 3 studs under the root; on slopes or in the air they float or clip.
- **Durations not speed-scaled.** Waits scale with `Speed` but emitter lifetimes, mesh durations and the 0.75 s flicker window's emitter content do not, so at high Speed the layers overlap differently.
- Residue with lifetimes up to 7.5 s is destroyed at +4 s with the model (pops if still visible; most are near-transparent by then).

## Gaps

- The dump does not show where `UseGroundColor` is consumed; no script in the standard emit path reads it (possibly an alternative emitter module handles it). Treated as unused here.
- Textures were not viewed; roles are inferred from names, sizes and curves.
- Trail width: nominal width = 6-stud attachment span x WidthScale, which gives 150 studs for `trail2` (scale 25). That is what the data says; it could not be verified visually and the texture is probably mostly transparent.
- `Speed` default and the animation it syncs with are not in the extract.
