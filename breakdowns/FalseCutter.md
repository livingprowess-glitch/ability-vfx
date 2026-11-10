# FalseCutter

## 1. What the player sees

A sword skill in three beats, each sent as its own `Type`: a ground-level charge swirl with a blue star-glint on the
blade (`Startup`), a forward lunge wrapped in a white wind tunnel with a blue cone flare and a dust landing
(`Normal`), and an alternative wide flipbook-mesh slash that ends with orange sparks where the blade scrapes the
floor (`Slash`). Category: **slash / dash** (melee lunge with a slash variant).

Palette: white/grey wind for volume, saturated blue (#2a7cff to #5a7ce7) for the energy, and one deliberate
complementary accent, orange (#ff4e22), used only for the ground-scrape sparks.

## 2. Timeline

Args: `p.Character` (must have `HumanoidRootPart`), `p.Type` (`"Startup" | "Normal" | "Slash"`), `p.Speed`
(animation speed multiplier; every animation-synced wait is divided by it). Times below are for `Speed = 1`.

### Type = "Startup" (about 4.0 s of instance life, 1.5 s visible)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `Model`, pivot to HRP CFrame, parent to `workspace.Debris` | destroyed at 4.0 |
| 0 | Emit whole model through the curve-driven emitter (`ForgeEmit` option) | 3 meshes (1.0, 1.3, 1.49 s) + about 45 emitters, all `EmitDelay 0` |
| 0 | Sound `swordswing1` on HRP | id 3755634930, PlaybackSpeed 2 |
| 0.5 / Speed | Gate: stop here if the character no longer has status `FalseCutterStart` | cancels the glint when the cast was interrupted |
| 0.5 / Speed | Sound `Fire` on HRP | id 4458741947, PlaybackSpeed 0.9, Volume 1.5 |
| 0.5 / Speed | Clone `BladeFx`, weld to the weapon's `Blade` part, emit | 15 emitters, lifetimes 0.07-0.61 s; two delayed 0.07 and 0.08 s; destroyed 3 s later |

### Type = "Normal" (lunge; 5 s instance life, about 1.5 s visible, landing at 1.117 s)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `Thrust`, pivot to HRP, parent to `workspace.Debris` | destroyed at 5.0 |
| 0 | Emit through the curve-driven emitter | 8 mesh layers (0.1 to 1.4 s), 2 cone beams (0.3 s), about 95 emitters; three delayed 0.17-0.2 s |
| 0 | If the caster is a player: Weld HRP to model root. Otherwise anchor the root | effect travels with the lunge for players, stays in place for NPCs |
| 0 | Sounds `Slash1` + `Slash2` on HRP | ids 6006851551 (speed 1) and 6051772613 (speed 1.7) |
| 0 | Screen shake at HRP position | Duration 0.35, Intensity 50, Range 35 |
| 1.117 / Speed | Clone `Land` at the HRP's new CFrame, emit | about 14 emitters; destroyed 3 s later |
| 1.117 / Speed | Shared sound `Slide` on HRP | id 81399904528249, PlaybackSpeed 1.5, template Volume 0 (see flaws) |

### Type = "Slash" (5.7 s instance life, hit at 0.717 s)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `Highlight` onto the character, fully transparent | blue (0.32, 0.63, 1) fill and outline |
| 0 to 0.25 | Tween highlight in | Fill and Outline transparency 1 -> 0.25, default Quad Out |
| 0.25 to 0.45 | Tween highlight out | -> 1 over 0.2 s; instance destroyed at 0.7 |
| 0.717 / Speed | Clone `AltSlash`, pivot to HRP, emit through the curve-driven emitter | flipbook mesh 0.54 s, about 75 emitters; destroyed 5 s later |
| 0.717 / Speed | Sound `Slash3` on HRP | id 6051772613 at PlaybackSpeed 1.15 (same asset as `Slash2`, pitched lower) |
| 0.717 / Speed | Screen shake | Duration 0.35, Intensity 50, Range 35 |
| 0.717 / Speed + 0.15 | Shared sound `MetalDeflect4` at the model pivot position | id 109110651015276, EQ low -4 dB, mid +2, high +2, rolloff 20-600 |

## 3. Camera, screen and lighting

| Element | Numbers | Why at that moment |
|---|---|---|
| Screen shake (Normal, Slash) | Duration 0.35 s, Intensity 50, Range 35 studs | Fired on the frame the blade commits. The helper only shakes a client whose own character is within Range of the point, so bystanders 36+ studs away get none. 50 is high for this game (helper default is 15) but 0.35 s keeps it a jolt, not a rumble. |
| Highlight (Slash) | 0.25 s in, 0.2 s out, peak 0.25 transparency, blue | A tell: it peaks at 0.25 s and is gone by 0.45 s, 0.27 s before the hit at 0.717 s. The gap is the reaction window; a tell that stays lit until the hit reads as part of the hit instead. Never fully opaque (0.25) so the character stays readable. |
| PointLight `impactpl` (Thrust) | Range 14, Brightness 2, white | Lights the floor under the lunge start (inferred). No tween is applied by this module, see flaws. |
| PointLight (AltSlash spark spot) | Range 10, Brightness 5, #ff7c1e | Orange spill on the ground sells the sparks as hot metal. Same caveat. |

There is no FOV change, blur or colour correction. The skill is a fast neutral tool, so the camera is left alone
apart from the shake (inferred).

## 4. Mesh VFX

All offsets are relative to the model root (which sits on the HRP): `fwd` = along the facing direction,
`up` = vertical, floor is about `up -2.5`. These meshes run through the curve-driven emitter: every channel
(size, CFrame, transparency) is interpolated over `EffectDuration` with the tool's default curve, a strong ease-out
equivalent to cubic-bezier(0.215, 0.61, 0.355, 1), i.e. Cubic Out. The legacy `Duration` attribute on the same model
is ignored when `EffectDuration` exists.

### Startup model

| Layer | Mesh / texture | Start -> End size | Start -> End position, rotation | Dur | Transparency | Read |
|---|---|---|---|---|---|---|
| `ShootMesh` | mesh 4681227436 (flat wind ring), Neon white | (3.29, 1.97, 3.29) -> (16.66, 3.59, 16.66) | up -2.26 -> -1.85; random start yaw, spin starts at 5.36 rad/s and decays to 0 | 1.49 s | 0.85 -> 1 | A floor ring that expands 5x and stops spinning as it fades: energy leaving the feet. Starting at 0.85 keeps it a hint, not a disc. |
| `Shock` | mesh 8501563708 + decal 130316879750562 (HDR white) | part (0.58, 0.54, 0.54) -> (0.7, 3.65, 3.65); mesh scale (0.11, 0.05, 0.05) -> (0.13, 0.36, 0.36) | up -1.42 -> -2.45, yaw 180 -> 144.5 | 1.0 s | decal 0.8 -> 1 | A textured disc that drops 1 stud to the floor while growing 7x: pressure pushing down. |
| `Swirl` | mesh 4936753590 (swirl), Neon white | (9.32, 2.83, 6.99) -> (3.14, 7.18, 2.36) | up -1.25 -> +1.84, yaw -3 -> 103 | 1.3 s | 0.86 -> 1 | The only layer that shrinks in width and grows in height: wide and low to narrow and tall, rising 3 studs with a 106 degree twist. Reads as power being gathered up into the body, the opposite motion to the two expanding layers. |

Why three durations (1.0 / 1.3 / 1.49): the layers finish one after another so the charge has a tail and never
disappears on a single frame.

### Thrust model (lunge)

| Layer | Mesh / texture | Start -> End size | Start -> End position, rotation | Dur | Transparency | Read |
|---|---|---|---|---|---|---|
| `Wind` (decal disc) | mesh 8501563708 + decal 9572542664 | part (0.62, 5.32, 5.32) -> (4.32, 2.06, 2.06) | fwd -2.6 -> +4.8, up -1.2 | 0.1 s | decal 0 -> 1 | Impact frame. A 5.3 stud disc facing the travel direction collapses into a 4.3 stud long spike while jumping 7.4 studs forward in 0.1 s. Fully opaque at t=0 because it only lives 6 frames. |
| `Burst` | same mesh and decal | (0.51, 4.4, 4.4) -> (3.58, 1.71, 1.71) | fwd -2.6 -> +3.4 | 0.2 s | decal 0 -> 1 | Same shape at 83 percent size and double duration: an echo so the 0.1 s frame does not pop. |
| `wind1` | mesh 6351288405 (cone), Neon, double-sided | (18.95, 9.13, 18.88) -> (10.96, 22.68, 10.93) | fwd -1.0 -> +2.9, pitch -75 -> 0 | 0.4 s | 0.82 -> 1 | Wide short cone becomes a narrow long one (length 9 -> 22.7, diameter 19 -> 11) and tips level: air being pulled into a tube along the lunge. |
| `Wind` (ring) | mesh 7430299023, Neon white, double-sided | (7.38, 0.86, 7.18) -> (14.07, 2.78, 14.11) | fwd +7.6 -> -4.3, up -2.3 -> -1.3, flips 180; random yaw around origin | 0.37 s | 0.78 -> 1 | Travels 12 studs backward while doubling: backwash. Moving against the dash is what makes the dash look fast. |
| `Wind2` | mesh 8501563708 + 20-frame decal flipbook | part (4.67, 0.06, 0.1) -> (1.06, 0.22, 0.47) | fwd -9.2 -> +8.4, random roll, follows its anchor (`SyncPosition`) | 0.56 s (flipbook 0.75 s) | decal 0.3 -> 1 | A thin streak that starts 9 studs behind and overtakes the caster. |
| `WindMesh` | mesh 7423457269 + decal 10423614733 (HDR) | mesh scale 0.17 -> (2.49, 5.6, 2.33) | fwd +8.5 -> +3.8, rolls 77 degrees | 0.7 s | decal 0.74 -> 1 | Grows 15-33x while drifting back. Faint (0.74) filler that widens the silhouette late. |
| `CircleMeshes` | mesh 7472640445 (ring), Neon #f8f8f8 | (0.83, 3.23, 0.83) -> (15.9, 0.57, 15.9) | fwd +10.7 -> -5.5, up -1.7 -> -0.1, ring plane faces the travel axis | 1.4 s | 0.9 -> 1 | Thin tube to a 16 stud hoop travelling 16 studs back: the long, barely visible tail. Longest layer, lowest opacity. |
| `windtwirl` | invisible carrier part, 4 beams (section 6) | size constant | fwd +12.3 -> +20.3, rolls 195 degrees | 0.75 s | part stays 1 | A mesh tween used only to move and roll a beam rig. |

Layer logic: durations 0.1, 0.2, 0.37, 0.4, 0.56, 0.7, 0.75, 1.4 s. Start opacity falls as duration rises
(0 -> 0.78 -> 0.82 -> 0.9). Short and opaque for the hit, long and faint for the trail. Roughly half the layers move
forward and half move backward, which gives both the thrust and the wake.

### AltSlash model

| Layer | Mesh / texture | Start -> End | Dur | Transparency | Read |
|---|---|---|---|---|---|
| `Model` | mesh 136867373491158 with a 16-frame decal flipbook (frames 128598236397646 ... 92136719271966, ZIndex 125, Top face) | part (6.28, 10.07, 10.08) -> (12.54, 8.55, 20.13); mesh scale 1.19 uniform -> (2.38, 1.01, 2.38); up +1.4 -> +0.7; yaw -5 -> 87, roll -6 -> 25 | 0.54 s | decal 0.5 -> 1 | The slash arc itself as hand-drawn frames on a curved mesh. It doubles in width, flattens 15 percent and sweeps 92 degrees of yaw, so the drawing follows the blade instead of sitting still. Starts half transparent because particle slashes on top carry the bright core. |

## 5. Particle stack

`N` = EmitCount, `life` in seconds, sizes in studs (start > peak > end), `LE` = LightEmission, `Br` = Brightness,
`Z` = ZOffset, `VPerp`/`VPar` = VelocityPerpendicular/VelocityParallel.

### Startup: floor (`spawn.Floor3`, floor level)

| Role | Emitters | Texture ids | N | life | Speed / drag | Size | Look | Why |
|---|---|---|---|---|---|---|---|---|
| Floor rings | `Impact158`, `Impact283` x2, `Hollow Circular Impact`, `Full Shockwave` x2, `Swirls36`, `Wind20` x2, `Wind Details` | 14005262616, 13911306541, 10365553480, 10529371971, 74174863626781, 74899887803900, 15556415618 | 1-2 each | 0.16-0.9 | speed 0, SpreadAngle 12 | 0 > 5.8-9.2 | VPerp (lies flat), RotSpeed 70-100, transparency 0 -> 1 | Each ring is emitted twice: once additive (LE 1, Br 0.2) and once dark (Br 0, LE 0). The dark copy keeps the ring visible on bright floors, the additive copy on dark ones. Spread 12 tilts each copy slightly so they do not z-fight into one flat decal. |
| Ground smoke | `GoatedSmokes` x5, `smokeeesnotblacked` | 140424072665073, 129479417003210, 118589952908686 | 2-4 | 0.08-1.58 | speed 27-43, drag 4.3-5.1, accel y -5 to -12.6 | 0 > 3.3-3.9 | grey #7b-#87, LE -0.1 to 0.7, Br 0.6-35 | High speed plus drag 5 = a puff that shoots out about 6 studs and stops. Gravity pulls it back to the floor. One carries `UseGroundColor`. |
| Rising smoke | `smoke 17` x3 (locked to part) | 95636161015924, 85059017229425, 13388193136 | 2-4 | 0.34-1.53 | speed 0.1-32, drag 3-5, accel y +2 to +4.8 | 0 > 2.9-3.5 | VPar with Squash 0 -> 0.34 | Upward acceleration: the charge lifts dust. |

### Startup: body and blade

| Role | Emitters | Texture ids | N | life | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| Blue anchor glow | `glow` | 17844277603 | 1 | 0.84 | 11.5 > 13.6 | #2a7cff, LE 1, Z 4.69, Squash 0 -> 0.5 | The single coloured element in a white stack. One large soft sprite is enough to tint everything. Z 4.69 puts it in front of the body. |
| Vertical swirl sprites | `3`, `6`, `1` | 17848837505, 17873804669, 18423510035, 17850034096, 17848614566 | 1-6 | 0.12-2.39 | 0 > 9-16.3 | VPerp, colour #e6e6e6 -> black, LE 1 | With LE 1, fading the colour to black is a second fade channel: the sprite dims before its alpha runs out, giving a softer tail. |
| Charge pop (`Emit`) | `ParticleEmitter1`, `4` x2, `Impact252`, `blackwave`, `ParticleEmitter5` | 97996436088119, 8512404223, 91568908349072, 12385813444, 17721874069, 92850608944439 | 1-4 | 0.03-0.6 | 0 > 7.8-12.3 | Br 15 on the 0.03 s ones, `blackwave` LE -1 | A 2-frame white flash (life 0.03-0.04) plus a subtractive ring for contrast. |
| Blue flare (`Emit...Attachment`) | `ImpactFlare`, `Flash`, `ImpactFlare2` | 15860138158, 12374646972, 15883550458 | 6 / 1 / 3 | 0.06-0.17 | 0 > 9.9 > 0 | #2a6bb1, Br 5-15, VPar, Z 1-3 | Star spikes: size peaks at 15 percent of life then collapses. |
| Blade glint (`BladeFx.Light`, welded to the blade) | `Star1`, `Ray3`, `Ray4`, `Flashes` x3, `Flashlayer1`, `Glow`, `Shine2`, `H`, `Rainbowflow`, `flarerainbow`, `2` x3 | 112336978601260, 105654358508304, 86854159760904, 85273468307244, 103913214210296, 89677099296173, 15601489180, 15289905230, 85917171893376, 80239601053918, 74874291882694, 125086710725926, 130395220843022, 96753220091910 | 1 (rays 3-6) | 0.07-0.61 | 0 > 2-7.3 | #4a88f6 to #254bf5, Br 5-55, all LockedToPart, speed 0, Z 2-3, Squash curves from -3 to +2.6 | Every emitter is locked and has zero speed, so the glint rides the blade through the swing. Squash animated from positive to negative turns a round flash into a horizontal then vertical streak without a flipbook. Staggered 0.07/0.08 s delays on two layers make it a two-stage twinkle. |

### Thrust (lunge)

| Role | Emitters | Texture ids | N | life | Speed / drag | Size | Look | Why |
|---|---|---|---|---|---|---|---|---|
| Core flash | `glow`, `Hit`, `Extra`, `flareimpact`, `starimpact`, `dbz_impact` | 1075864321, 17265977573, 17613731084, 91624553258665, 17448698692, 129311796206745 | 1-3 | 0.04-0.17 | about 0 | 0 > 11.9-18.8 (some 14.4 > 4.7) | blue #2f5de4 / #5a7ce7, Br 10-55, Z 2-4, locked | 1-10 frame sprites larger than the character. The lunge start has to be visible from 35+ studs. |
| Thrust streak | `thrust`, `Shard` x2 | 124185224905718, 112219745385780 | 1 | 0.06-0.2 | speed 62-201, drag 2-21 | 17.7 > 0 and 0 > 4.9 > 0 | VPar, Squash to 4, one blue (Br 10-25), one black (LE -1) | Velocity-parallel sprites stretched along the travel axis. The black twin under the blue one gives the streak an edge. |
| Speed lines | `ishard1/2`, `1`, `Specs`, `Hit` (8) | 18585899166, 100596962856474, 134472947522743, 93070404761491 | 3-8 | 0.08-0.64 | speed 13-206, drag 9-16 | 0 > 2.2-6.7 | VPar, Squash 2-3 | Very high speed with very high drag: they cover their full distance in the first 0.05 s then hang. |
| Shock rings | `shockwave` x5, `InOutShockwave`, `waveishimpact`, `shockwavelines1`, `around_spiky_wave`, `RingFast`, `Fast` x4, `Impact` x3, `BlackImpacto`, `ImpactB` | 134323380005873, 114681073274543, 8214520142, 17721874069, 17832643056, 16892354208, 72281008620195, 99302214966475, 120094513213009, 71503848625809, 74764595506045, 137202350375503 | 1-4 | 0.06-0.58 | speed 0-1 | 0 > 8-19.7 | VPerp, mixed LE 1 / LE -1 / Br 0 | Rings facing the travel axis. Light and dark copies again. |
| Wind sprites | `wind` x4, `Burst` x2, `winds` x2, `WindCre`, `Wind` x2, `WindShockwaves`, `Crescent1`, `BBGun`, `Roar` | 108159585520170, 119303887930651, 139946503438976, 16278603934, 138732243539803, 97642476138458, 71539114081580, 15811890822, 122373709914958, 15837106885, 86660495352440, 10039693328 | 1-3 | 0.13-0.95 | speed 0-30, drag 3-4.6 | 0 > 6-19 | VPerp, RotSpeed 100 to 5242 deg/s, grey #7e7e7e, LE 1 | Spinning crescents. Rotation speed is the main variable: slow (100) for body, extreme (3500+) for 2-frame blur. Two are delayed 0.17 s and one 0.2 s to follow the body. |
| Soft volume | `glowaoe`, `airimpact` | 16407525609, 105278459279323 | 10 / 3 | 0.24-1.55 | speed 0-74, drag 17 | 6.8 / 7.6 > 17.4 | transparency 0.96-0.98 start | Nearly invisible sprites stacked 10 deep: a blue haze. |
| Ground kick-up (`Smoke.ground`) | `Images/dust` x6, `rock`, `specks`, 8 flat wind rings | 13388193136, 113169151493824, 87619630638116, 104441171017200, 1084976679, 12482525722, 13280227271, 13539863591, 13556694436, 13877773941, 78592280941627 | 1-4 | 0.3-2.5 | speed 16-60, drag 1-5, accel y -4 to -60 | dust 0 > 5.3; rock 0 > 0.41 > 0 | dust #aaaaaa unlit, rock #7d7c76 LE -0.1 | Dust lasts the longest of anything (2.5 s): it is the residue that says something heavy left. Rocks are 0.4 stud with gravity 60. |

### Land (at 1.117 s)

Reuses 9 of the Startup floor emitters as exact duplicates (rings 8.1 studs, `GoatedSmokes`, `smoke 17`) plus `rock`
(N 3, speed 13-50, accel y -50, size 0.35). Same recipe at the same scale as the take-off, which bookends the lunge.

### AltSlash

| Role | Emitters | Texture ids | N | life | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| Slash flipbooks (3 attachments rolled -60, +30, +26 degrees) | `SlashImpact`, `SlashMain` x2, `Drawn Slash 2`, `Slash`, `Slash1`, `Slash2` x2, `Slash13`, `Slash31`, `slash1`, `slash3` | 13350500478 (8x8), 93307908514793, 125392484648382, 89721091901462, 97705087114032, 103594373434984, 110870389091469, 121147336281248, 17069521113, 91842381194398, 125599432138211 | 1 each | 0.06-0.91 | 7.2-9.6 constant, or 2.6 > 14.5 | VPerp, speed 0, one-shot 4x4 flipbooks, blue #2f7fff / #5e9cff, Br 5-55, several LE -1 to -5, `Rotation` fixed per layer (15, 140, -45, -95, 155 ...) | A dozen one-particle flipbooks, each rotated to a different fixed angle on the slash plane so their arcs overlap into one thick crescent. Negative LightEmission with high Brightness gives a dark-edged saturated blue instead of additive white. The slash plane comes from the attachment roll, not from code. |
| Crescents / wind | `cres` x4, `crecents2`, `crescents`, `Wind1`, `Wind` x2, `winds` x5, `Flat3d` | 17717027574, 18914193507, 118793145730926, 12900945158, 18542137316, 102750580429031, 101745496722659, 11820076505, 137946489850319, 111472749069032, 114899101898514, 103161208163139 | 1-3 | 0.03-1.21 | 0.7 > 12.5-27 | VPerp, RotSpeed 50-5395 | White follow-through. `Flat3d` is the one continuous emitter (EmitDuration 0.12 s). |
| Tip lines | `Lines` | 112219745385780 | 4 | 0.15-0.2 | 8.4 > 0, Squash to 5 | VPar, Z 5.7, placed 7.18 studs out on the slash radius | Marks the blade tip so the arc has a readable end. |
| Ground sparks (`ExactSparkSpot`: fwd +5.9, 5 studs to the side, floor level) | `WOOLFFF` (24), `idek` (11), `Rock` (10), `Lines1/2/3` (6 each), `Spike` (6), `Cloud1` (5), `Star1` (4), `MainFlash` (4, delay 0.04), `specs orbs`, `Glow` x3, `wave` | 93070404761491, 132700941075426, 121659305061105, 124415548113365, 80722718541686, 112694300264541, 113398526623218, 80178954913773, 71503848625809, 14962423612, 112228486235489, 97996436088119 | see names | 0.02-0.81 | 0 > 1-2 (sparks), 0.9 > 0 (lines) | orange #ff4c13 to #ff7f1c, Br 5-55, VPar, speed 30-247, drag 4-22, accel y -205 to -379 on lines | The only warm colour in the skill, placed at the exact point the animation drags the blade on the floor. Gravity of 250-380 on 0.2-0.5 s sparks makes them arc hard and die, like grinder sparks. |
| Residue smoke at the spark spot | `Smoke` x5, `SmokeUpper`, `smokeeesnotblacked`, `Rise Smoke1` | 129479417003210, 111198654916397, 118589952908686, 105224678084304, 133894362733937 | 1-5 | 0.3-6.1 | 0 > 2.3-5.8 | grey, LI 0.7-0.9, attributes `UseGroundColor`, `GroundOnly`, `GrassColor` | Up to 6 s of lit smoke: the longest element, anchored where the sparks were. |

## 6. Beams, sound, scripting technique

**Cone flare (Thrust).** Two beams between attachments 6.4 studs apart: tex 13291002805 (solid, #3482ff) and tex
73272543235448 (#296dff -> black, soft ends). Width0 36 -> Width1 0, FaceCamera, Brightness 5, LE 0.5,
TextureSpeed 10, 50 segments, EffectDuration 0.3 with fade-in 0.01 and fade-out 0.19. A beam that is six times wider
than it is long and tapers to zero is a cheap camera-facing triangle of scrolling energy: the blue wedge behind the
lunge.

**Wind tunnel (Thrust `windtwirl`).** Four copies of one beam (tex 137171041731390, #b1b1b1 -> black, LE 1,
100 segments, CurveSize 3.5 / -4.66, Width 5.2 -> 76.7, transparency 1 -> 0.6 at 15 percent -> 1) placed at
+/-6.8 studs sideways and +/-7.1 studs vertically around the travel axis, running from 9 to 25 studs ahead. The
carrier part is tweened 8 studs forward and rolled 195 degrees in 0.75 s, so the four ribbons corkscrew. Width0 is
driven 9.09 -> 0 over the same time.

**Sound.** Five module sounds and two shared ones. One whoosh asset (6051772613) is used twice at different pitch
(1.7 on the lunge, 1.15 on the slash): faster and thinner for the thrust, lower and heavier for the big cut. The
startup swing is pitched to 2.0, so it reads as a small flick. The metal scrape is delayed 0.15 s after the slash
sound and played at a world position, not on the character.

**Scripting technique.**

- One module, three phases selected by a string. Each phase is a prefab Model cloned, pivoted to the HRP, parented to
  a debris folder and given a lifetime (3-5 s) before anything is emitted. Cleanup can never be forgotten.
- Follow vs stay: for player casters the effect root is welded to the HRP so the wind travels with the lunge; for
  NPCs the root is anchored. (Inferred reason: player movement is client-predicted and smooth, NPC movement is
  replicated and a welded effect would stutter or fight the network owner.)
- Status gate after the wait: the second half of `Startup` only plays if the status tag still exists.
- Blade attach: find the `Blade` part (direct child, else any descendant BasePart with that name), weld an invisible
  emitter part to it with a fixed offset and a 90 degree yaw so the emitter's long axis matches the blade.
- Landing: the second prefab is placed from the HRP's CFrame read again after the wait, so it lands where the
  character actually ended up.

```lua
-- Phase with an interruptible follow-up and a blade-mounted effect.
local function playStartup(character: Model, speed: number, prefab: Model, bladeFx: BasePart)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return end

	local fx = prefab:Clone()
	fx:PivotTo(root.CFrame)
	fx.Parent = workspace.Debris
	Debris:AddItem(fx, 4)
	emitAll(fx)

	task.wait(0.5 / speed)                       -- animation-synced, scales with playback speed
	local status = character:FindFirstChild("Status")
	if not (status and status:FindFirstChild("CastingTag")) then return end -- cancelled: skip the payoff

	local blade = character:FindFirstChild("Blade", true)
	if blade and blade:IsA("BasePart") then
		local glint = bladeFx:Clone()
		glint.CFrame = blade.CFrame
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1 = blade, glint
		weld.C0 = CFrame.Angles(0, math.pi / 2, 0) -- align emitter length with the blade
		weld.Parent = glint
		glint.Parent = character
		Debris:AddItem(glint, 3)
		emitAll(glint)
	end
end

-- Follow the caster only when it is safe to.
local function attachOrAnchor(fxRoot: BasePart, hrp: BasePart, isPlayer: boolean)
	if isPlayer then
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1 = hrp, fxRoot
		weld.Parent = fxRoot
	else
		fxRoot.Anchored = true
	end
end
```

## 7. Why it works / what to steal

1. Split a skill into phases keyed by a string and give each phase its own prefab. Wind-up, release and landing can
   then be re-timed by the server without touching the art.
2. Divide every animation-synced wait by the speed multiplier. Leave purely visual offsets (the 0.15 s scrape delay,
   the highlight tween) in real seconds.
3. Tell, gap, hit: highlight in 0.25 s, out 0.2 s, then 0.27 s of nothing before the hit at 0.717 s.
4. Mesh layers: stagger durations across roughly a 10x range (0.1 to 1.4 s here) and tie start transparency to
   duration: 0 for 0.1 s layers, about 0.8 for 0.4 s, 0.9 for 1.4 s.
5. In a dash, send about half of the wind layers backward (12-16 studs) and half forward (7-18 studs).
6. Give a charge one contracting, rising layer (wide and low to narrow and tall, +3 studs, 100 degree twist) against
   the expanding ground rings.
7. Emit each flat ground ring twice: additive (LE 1, Br 0.2) and dark (LE 0 or -1, Br 0). It survives any floor colour.
8. Build a slash from 10+ single-particle one-shot flipbooks at fixed different rotations on one rolled attachment,
   plus one flipbook-decal mesh that sweeps about 90 degrees over 0.5 s.
9. Keep the palette to one hue plus white, and spend the complementary colour once, on the smallest, hottest event
   (orange sparks: 0.2-0.5 s life, speed 60-160, gravity 250-380).
10. Blade glints: LockedToPart, speed 0, lifetimes 0.07-0.3 s, animated Squash, ZOffset 2-3.
11. Shake once per committed hit: 0.35 s, intensity 50, gated to clients within 35 studs.
12. Re-read the character's CFrame after a wait before placing the next prefab.

### Flaws / anti-patterns

- The shared `Slide` sound template has Volume 0 and the play helper does not override it, so the landing is silent
  unless something else sets volume. Check volumes on shared assets.
- Two PointLights (Range 14 / Brightness 2, Range 10 / Brightness 5) have no fade in this module. If the emitter
  framework does not handle lights they stay lit for the full 3-5 s debris time, long after the 0.3 s sparks. Tween
  light Brightness to 0 over about 0.2-0.3 s yourself.
- Debris lifetimes (4-5 s) are 3x the visible effect for the Startup and Thrust prefabs. Harmless but wasteful with
  about 100 emitters per clone; only the 6 s smoke in `AltSlash` needs it.
- Models carry stale attributes from three generations of tooling (`Duration`, `EasingStyle`, `StartCFrame`,
  `Part_TweenParams` beside `EffectDuration` and curve blobs). Only the last set is read on this path, e.g.
  `ShootMesh` says `Duration 0.09` but runs 1.49 s. Strip dead attributes or the next editor will tune the wrong one.
- `Startup` and `Normal` have no highlight or light flash, only `Slash` has a tell, so the lunge relies on the
  animation alone for anticipation.
- An unused `Light` attachment (a duplicate of the blade glint) sits at the module root.
- Emitter names such as `2`, `3`, `1`, `idek`, `WOOLFFF` say nothing about role. Name by role (core, ring, streak).

## Gaps

- The curve attributes (`Part_Size_Curve`, `Width0_Curve`, ...) are binary blobs in the extract. The default curve is
  known (Cubic Out equivalent); custom ones on `Wind2` and the beams could not be decoded.
- Whether the curve-driven emitter handles PointLights, and whether the beams inside `windtwirl.End` are used, is not
  provable from the files read (described as inferred above).
- The exact local axes of the `Thrust` plate part (rotated 90 degrees on X) were not resolved, so its attachment
  offsets are given only by role, not as root-relative coordinates.
- The animation itself is not in the extract; 0.5, 0.717 and 1.117 s are taken as animation marker times.
