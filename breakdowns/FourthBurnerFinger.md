# FourthBurnerFinger

Family: Second / Third / Fourth BurnerFinger are three tiers of one fire kit (one variant-colour key, caster-anchored
placement, the same shock-ring set). This is the top tier: the only one with a charge phase and a long-range beam.
See "Family" at the bottom. (A `FirstBurnerFinger` also exists; it is a ground eruption and is covered separately.)

## 1. What the player sees

The caster claps: a small burst of fire, smoke and grey shock rings at the hands, a thin pillar mesh slamming down
into a waist-high flare, and three wind rings spinning out to 30-35 studs, then both hands burn and the floor under
the caster smoulders for 1.2 s. On release a 90-stud flame beam shoots forward from 3 studs in front of the chest,
with a huge muzzle blast 6 studs out, forward-travelling wind cones up to 63 studs long, a back-blast behind the caster
and two 74-stud wind sheets fanning past both sides. Category: **beam (charged, long-range) with a clap wind-up**.

## 2. Timeline

Args: `p.Character` (R6: uses `Left Arm` / `Right Arm`), `p.AbilityVariant` (recolour key), `p.Speed` (`S`; divides
the waits and two of the delays, nothing else). Waits are 0.033, 0.017, 1.2 and 0.117 s: 2, 1, 72 and 7 frames at
60 fps, so they are almost certainly animation-marker times (inferred).

| t (s, S = 1) | What fires | Values |
|---|---|---|
| 0 | Clone `Meshes`, `PivotTo(HRP)`, destroy at 5 s | 6 mesh models -> Start/End tween (durations 0.1-1.0 s, see 4) |
| 0 | `clap` part: recolour, then every emitter `Emit(@EmitCount)` after `@EmitDelay` (all 0) | 72 emitters, 595 particles, 2 studs in front, 1 left, 0.7 below HRP |
| 0 | Sound `Clap`; shake at caster | Duration 0.4, Intensity 60, Range 60 |
| 0.033 / S | `handflame1` at Left Arm * (0, -0.6, 0), `handflame2` at Right Arm * (0, -0.6, 0), both parented to the character, recoloured | 11 emitters each set `Enabled = true`. Only the right one is welded. Destroy at 10 s |
| 0.05 / S | Sound `FireRaise`; `FireFloor` clone at HRP * (0, -2.85, 0), recoloured | 9 emitters authored Enabled, burning now. Destroy at 4.05 s |
| 1.05 / S | FireFloor emitters disabled | 1.0 s of floor fire |
| 1.233 / S | Hand flame emitters disabled | 1.2 s of hand fire |
| 1.25 / S | **Release.** Sounds `Gunshot` + `flameslash1`; clone `FireMeshes`, `PivotTo(HRP)`, destroy at +5 s | 11 children: 10 mesh models + the `fugablast` part |
| 1.25 / S | ContrastFlash; shake at caster | Duration 0.5, Intensity 75, Range 80 |
| 1.25 / S | Decals in FireMeshes recoloured; mesh models tweened; `fugablast` recoloured and emitted | 123 emitters, 925 particles |
| 1.25 / S | `fireStartPart` at HRP * (0, 0, -3), recoloured; `Attachment1` tweened (0,0,0) -> (0,0,-90) over 0.5 / S | 5 beams: width 0.1 -> 50 (`Flame02`) or 10 (others) over 0.15 s. Destroy at +4 s |
| 1.25 + 0.25 / S | Beam widths -> 0 over 0.5 s | Beam fully gone at about 2.0 s |
| 1.367 / S | Clone `BeamsModel` at HRP * (0, 4, 0), 6 wind beams enabled | Brightness 0 -> 0.5 over 0.8 s; at +0.3 s (not / S) a second tween -> 0 over 0.8 s. Destroy at +2 s |
| about 2.5 | Last mesh (`ehe7`, 1.25 s) and wind sheets (to 2.47 s) end | |
| up to 6.25 | Last embers (`Specs3/4`, life 2-5 s) die; FireMeshes destroyed | |
| 10.03 | Hand parts destroyed | |

Total: 1.25 s charge, release readable for about 1.25 s (to 2.5 s), last particle 6.25 s, last cleanup 10 s.

Why 1.25 s: the clap is the commit, the 1.2 s of burning hands and floor is the charge, and every release layer is
bigger and longer than its clap counterpart. The charge holds no growth or build-up layer, though: the hand and floor
emitters run at a constant rate, so the tension comes from the animation, not from the VFX (inferred).

## 3. Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Shake 1 (clap) | Intensity 60 (magnitude 3.0 under the family's x0.05 mapping), Duration 0.4, Range 60 | Already above Second/Third's 50: the clap alone hits as hard as a lower tier's whole move |
| Shake 2 (release) | Intensity 75 (magnitude 3.75), Duration 0.5, Range 80 | Highest in the family on all three numbers. Range 80 roughly matches the 90-stud beam, so anyone near the line feels it |
| ContrastFlash (release only) | Family values: Brightness +0.1, Contrast +2, Saturation -1, 0.1 s in, reversed from 0.05 s, gone by 0.25 s | One ink-frame, saved for the release so the clap stays the lesser beat |

No tinted screen flash (Second and Third have one), no PointLight (the other tiers have #ff4b27 range 10), no FOV,
blur or highlight. With 925 particles at Brightness 10-50 plus a width-50 beam the screen is already saturated; a
light would add little (inferred). It is still a gap against the tier ladder: the strongest tier lights the world least.

## 4. Mesh VFX

Offsets are relative to each model's `Root` (= HRP after `PivotTo`); forward is -Z, +Y up, the floor is about -3.
All tweened by the Start/End helper. Rings and cones are grey Neon and never recoloured; only decals are.

### 4a. Clap set (`Meshes`, t = 0)

| Model | Mesh / look | Size start -> end | Offset start -> end | Rot start -> end (deg) | Dur / ease | Start transp. |
|---|---|---|---|---|---|---|
| Mesh3 | SpecialMesh 8501563708 + decal 16892258895 (HDR white x6.1) | 15.1 x 1.5 x 1.5 -> 9.6 x 13.8 x 12.3 | (0, 16.6, -1) -> (0, 2.4, -1) | (0,-90,90) -> (0,-89,90) | 0.1 Cubic Out | 0 |
| Mesh1 | same mesh + decal, HDR x6.1 | 24.9 x 2.4 x 2.4 -> 5.2 x 27 x 27.2 | (0, 12.6, -1) -> (0, -0.8, -1) | same | 0.3 Cubic Out | 0.3 |
| Mesh2 | same mesh, decal 18863726865 (no HDR) | 10.3 x 2.4 x 2.4 -> 12.5 x 26.5 x 26.7 | (0, 5.1, -1) -> (0, 2.6, -1) | (0,25,90) -> (0,151,90) | 0.6 Cubic Out | 0.8 |
| spin1 | 7430299023 ring, #a2a2a2 | 10.3 x 4.2 x 10.3 -> 34.4 x 3.6 x 34.4 | (0, 0, -0.3) -> (0, -0.5, -0.3) | yaw -90 -> 90, roll 180 | 1.0 Cubic Out | 0.6 |
| spin2 | 1851169338 flat ring | 4.2 x 0.4 x 4.2 -> 34.7 x 1.4 x 34.7 | (0, -2.0, -0.3) -> (0, -2.8, -0.3) | yaw -15 fixed | 0.65 Cubic Out | 0.5 |
| spin3 | 4681227436 swirl, Neon | 8.8 x 2.4 x 8.5 -> 29.5 x 8.8 x 28.9 | (0, -1.6, -0.3) -> (0.8, 0.9, -0.1) | yaw -90 -> 135 | 0.65 Cubic Out | 0.6 |

Why:
- **Mesh1/3, the down-slam.** Roll 90 turns the long X axis vertical, so Start is a pillar 15-25 studs tall
  hovering above the caster. End swaps the axes: X shrinks to 5-10 and Y/Z grow to 14-27. In 0.1-0.3 s the pillar
  drops and flattens into a waist-high disc. It reads as a bolt hitting the clap point. Mesh3 is the 0.1 s snap at full
  opacity; Mesh1 is the 0.3 s body at 0.3; Mesh2 is a faint 0.6 s afterglow that also turns 126 degrees of yaw.
  The HDR x6.1 decal tint is the glow. A decal inside a SpecialMesh part maps onto the mesh (inferred trick).
- **Rings.** End diameters are 29-35 studs, 1.4x Third's 20-25: the clap claims a wider zone than a lower tier's
  whole slash. spin1 turns 180 degrees and spin3 225 degrees of yaw while growing, so the rotation comes free with
  the size tween. spin2 lies flat on the floor (Y -2.8) as the ground contact; spin1 sits at waist height; spin3 rises
  2.5 studs. That gives three heights of ring and avoids one flat decal look.
- **Durations 0.1 -> 1.0 s** stagger the ending: the bright core is gone after 6 frames, the faint rings linger a
  full second. Bright = short, faint = long.

### 4b. Release set (`FireMeshes`, t = 1.25)

Note: this model's `Root` is authored 3.03 studs higher than the clap set's, so everything here lands 3 studs lower
relative to the caster than the matching clap layers.

| Model | Mesh / look | Size start -> end | Offset start -> end | Rot start -> end (deg) | Dur / ease | Start transp. |
|---|---|---|---|---|---|---|
| Mesh3 | 8501563708 + decal 16892258895 HDR x6.1 | 12.6 x 1.2 x 1.2 -> 8 x 11.5 x 10.2 | (0, 11.5, -1) -> (0, -0.3, -1) | (0,-90,90) -> (0,-89,90) | 0.1 Cubic Out | 0 |
| Mesh1 | same | 20.7 x 2 x 2 -> 4.3 x 22.5 x 22.7 | (0, 8.7, -1) -> (0, -2.6, -1) | same | 0.3 Cubic Out | 0.3 |
| `2` | 8501563708 + decal 10357952493 HDR x3.9 | 4.2 x 4.9 x 4.7 -> 30.5 x 25.1 x 22.8 | (0.7, -4.5, -6.7) -> (0.7, -4.5, -35.2) | (30,90,-180) -> (-90,0,0) | 0.6 Cubic Out | 0 |
| `1` | 15751865424 tex 15752000979, VertexColor 2, negative Scale | 0.28 -> 2.3 x 3.6 x 2.3 (mesh scale -0.01 -> -0.1 / -0.22) | (0.7, -4.1, -4.5) -> (0.7, -4.4, -33.2) | (-90,180,0) fixed | 0.6 Cubic Out | 0 |
| Wind | 7183193418 cone | 2.4 x 4.6 x 2.9 -> 25 x 63.4 x 25.6 | (1.4, -2.8, -13.6) -> (-0.7, -1.4, -35.7) | (-90,180,180) -> (0,-90,-90) | 1.0 Cubic Out | 0.5 |
| Wind1 | 93715862823147 | 3.2 x 2.8 x 3.2 -> 30.3 x 52.3 x 30.3 | (-0.5, -4.7, -10.9) -> (-0.5, -4.7, -32.7) | (-40,-90,-90) -> (90,0,0) | 1.2 Quint Out | 0.65 |
| Wind3 | 76778499745845 disc | 11.9 x 3.9 x 11.9 -> 41.3 x 0.1 x 41.3 | (0.7, -4.1, -13.9) -> (0.4, -2.9, -40.4) | (-51,-90,90) fixed | 1.1 Quad Out | 0.85 |
| ehe7 | 4681227436 swirl | 3.8 x 2 x 3.8 -> 34.5 x 46.8 x 36 | (-1.4, -2.6, -18) -> (-1.4, -2.6, -37.8) | (12.7,90,-90) -> (19.1,-90,90) | 1.25 Quad Out | 0.85 |
| spin1 / spin2 / spin3 | as clap set | 7.5 -> 25 / 3.1 -> 25.2 / 6.4 -> 21.4 wide | Y -4.0, -4.8, -5.1 (below floor) | as clap set | 1.0 / 0.65 / 0.65 | 0.8 / 0.7 / 0.8 |

Why:
- **Forward travel.** Every release cone moves 20-28 studs down -Z while growing 10-20x and stretching its length
  axis to 47-63 studs: rotations of +-90 lay the mesh's long Y axis along the beam. The meshes are the air pushed
  ahead of the beam. The beam itself is a flat ribbon, and these cones give it volume.
- **Pitch flips** (Wind1 -40 -> 90, ehe7 roll -90 -> 90, Wind -90 -> 0) make the cones unfurl as they travel
  instead of sliding rigidly.
- **Durations 1.0-1.25 s at 0.5-0.85 start transparency.** They are long and faint, as in Third's finisher set, so
  the 0.75 s beam stays the brightest thing.
- **`1` with negative mesh scale** renders the mesh inside out, which shows the inner faces of a tube (inferred);
  VertexColor 2 brightens its texture 2x.
- **Ground rings** repeat the clap rings smaller (21-25 vs 29-35). Because of the 3-stud root offset, their end
  heights are 1-2.5 studs under the floor. On flat ground spin2 (1 stud thick) is hidden, and the other two show only
  as a sliver (see flaws).

## 5. Particle stack

House colour #ff1a01-#ff3c1a (red-orange). Dark layers #000000 / #303030, wind greys #707070-#bfbfbf. The clap, hand,
floor and hand-beam gradients carry a short #0055ff key at 10-45 % of life or length: a blue-hot flicker inside the
orange (inferred as the tier's colour signature; the variant recolour may replace it). `fugablast` has none.

### 5a. Clap (`clap`, 72 emitters, 595 particles): the release core at 0.2x

The four attachment groups `Attachment`, `Attachment1`, `Impact` and `flash` are copies of the same groups on
`fugablast`, with every size and speed multiplied by exactly 0.2 (Dust 4.5 -> 0.9 studs, speed 103-163 -> 21-33) and
the attachments rotated 90 degrees to face up. One prefab authored once and scaled 5x down gives the charge and the
release the same shapes, so the release reads as "the clap, grown" (inferred intent, proven scale). Extra layer
`Attachment` (7 emitters): Impact/Impact2 (tex 16151520120, 20 + 10, life 0.05-0.15 s, size 0 -> 6.6-8 -> 0,
Brightness 15-20), Glow2 / Glow (13348146849 / 12160798454, 1.5 s / 1 s, about 8 / 4.7 studs, transparency 0.75-0.96),
and three small fire flipbooks (16694126717, 11843276133, 15467188159; 8 + 8 + 2, life 0.3-1.2 s, about 2 studs).

### 5b. Muzzle blast (`fugablast`, 15 x 12.5 x 5.9 invisible part 6.3 studs ahead at HRP height; 123 emitters, 925 particles)

| Role (attachment) | Key emitters (tex) | Count | Life (s) | Speed / Drag | Size | Look and why |
|---|---|---|---|---|---|---|
| Core flash (`2`, `Attachment`) | Flash1 15446757636; Flash 10861714452 | 5; 1 | 0.05-0.14 | ~0 | 60 -> 0; 27 -> 0 | Starts at full size and shrinks: a 3-8 frame white-out at the muzzle |
| Crescent body (`2`) | BeanCrescent x2 14915920641 | 4 + 7 | 0.7-1.3 | 0, Drag 3 | 0 -> 24-26 (+-7) | LockedToPart, VelocityPerpendicular, opaque until 11-31 % of life, gone by 30-51 %: hard cut, no fade |
| Forward flares (`1`) | Flare1/12 15883763954; 1A/1B/3/6/10A/B/D/15B; ImpactFlare2/3/4 | 2-12 each | 0.05-1 | 0-195, Drag 1-10, spread +-10-20 | 0 -> 16-47 | Discs facing down the beam. 10A Brightness 50, 15B RotSpeed 700-1500; ImpactFlare2 Brightness 25 with LightEmission -1 = saturated, not white |
| Hyper streaks (on part) | `8` x3 18681801468 (2x2) / 129553614573641 | 5 + 3 + 5 | 0.03-0.29 | up to 971-1269, Drag 68 | 0 -> 8-14 -> 0 | LightEmission -10 / -8 at Brightness 25: deep red, unwashed. Drag 68 stops them dead within ~0.1 s |
| Sparks (`2`, `Attachment1`) | Sparks1-3 15526320791, 11349678373; Specs 10954163697; Stripe(s) 6763679282; SlashShards 12077561720 | 8-25 each | 0.13-1 | 57-719, Drag 15-20 | 1-11 -> 0 | VelocityParallel streaks, Squash 0.04-3 |
| Star pops (`Attachment1`) | This / That 17576286921; Shed 137847309658431; Hoshi x2 | 1-12 | 0.05-1 | ~0 | 14-29 | Brightness 40: one-frame star glints on top (ZOffset 2.2-2.4) |
| Smoke / dust (`2`, `Attachment`) | Dust/Dust2x 16177865281/104 (4x4); Dust3 10034873151 (8x8); Black/WhiteDust 11871320339 / 11822996479; airSmoke 11702414578 | 75 + 75 + 70; 8-12; 15 | 0.26-1.94 | 44-163, Drag 7-16, accel y +47 | 4.5-6.8 | Black, 70-90 % transparent: the 225-particle haze that reads as volume |
| Shock rings (`flash`) | family ring set 140362134524123, 70839003017395, 126755071876766, 86909596823538, 95143770508905, 79011503859879, 74406026456360, 87860081484419, 91317851614358; flash 18118762332; impact 110121077668891 / 117030977127874 | 1-2 each | 0.06-1.5 | 0 | 0 -> 17-35 | Grey #747474 and black discs from 0.475 transparency; the two `impact` frames at Brightness 25 / LE -2 last 0.06 s |
| Pierce shocks (`Pierce`, `QuickShockwaves`, `Shockwaves`) | Thing 17496393760; SW1-4 172964..., 16878134274; 18116211473 etc. | 1-6 | 0.06-0.65 | 0-198, Drag 12-58 | 12-30 | EmissionDirection Left on a -90 yaw attachment = rings stacked down the beam axis |
| Ground kick (`Ground`) | `10` x4 16867354344 / 16867389591 / 14148906175 / 16867387523 | 12 each | 0.78-3.1 | 0-247, Drag 6.4, accel y +3.4 | 0 -> 10-15.5 | Grey dust rolled out backwards along the floor, the longest-lived smoke |
| Embers (`Impact`) | Specs3 / Specs4 12921156530 | 25 + 25 | 2-5 | 19-56, Drag 4, accel y -3.6 | 1.1 -> 0 | Brightness 25, LE -1; one forward, one back: slow falling sparks that outlive everything |
| Back-blast (`z`, 3 studs behind) | Shockwaves 15380148703; Smoke1/2 9589705126, 15574235597 | 7; 12 + 12 | 0.3-1.97 | 8-354, Drag 15 | to 10-26 (+-16.5) | Recoil puff blown backwards past the caster |
| Muzzle rings (`shoot`, 3.9 ahead) | Wave 15811890822, Wave3 14406786713, Wave42 11895195022, rotating 9572238730 | 3-8 | 0.09-0.64 | 0-5 | 12-18 | Grey, 0.72-0.94 transparent, RotSpeed up to +-822: heat ripple at the barrel |

Timing: every `@EmitDelay` is 0 or missing (22 emitters have none and get `task.delay(nil, ...)`, which evidently
behaves as 0 since the code after the loop runs). The whole 925-particle burst lands on one frame. Third staggers
its tip group by 0.05 s; Fourth relies on lifetime spread (0.03 s to 5 s) instead.

### 5c. Charge layers (`Enabled` for 1.0-1.2 s)

| Part | Emitters (tex) | Rate /s | Life (s) | Size | Notes |
|---|---|---|---|---|---|
| Hands (x2) | fx3/fx4/fx5-7 flames 133691891926583, 15072761142, 15924239314 | 1.2-4.8 | 0.32-0.85 | 0.5-1 | accel y +5-8: flames lick upward. Brightness 10-25 |
| | fx1/fx8/fx9/fx0 black smoke 8187305477, 101863757169282, 71746990601828 | 2.5-15 | 0.58-1.38 | 0.8 -> 2 | Dark wisps behind the flame |
| | fx2 2286297003; Trailparticle4 10953167939 | 15; 45 | 0.4-1.7 | 0.1-0.3 | Tiny embers, RotSpeed 624 |
| FireFloor (17 x 18 flat carrier) | ParticleEmitter/2/3/4 133691891926583, 71746990601828 | 18-50 | 0.48-0.74 | 2-3 -> 5-7.7 | Disc shape, flames over the floor, gradient #ff926e -> blue -> #ff4520 -> #670e00 |
| | Crack / Crack2 75831298477102, 115543094683718 | 30 / 15 | 1.88 | 3.6-4.5 | Black scorch, transparency 0.75+ |
| | Glow 14045123768 | 9 | 0.94 | 17.8 | Brown #7c3b06, RotSpeed 648: a dim heat pool |
| | Smoke 11829036801 | 6 | 4-8 | 3.7 | Cut off when the part is destroyed at 4.05 s |
| | wisp 16056965573 | 6561 (authored) | 0.2-0.3 | 0.64 -> 0.32 | Brightness 45, accel y +242, Drag 50: rising spark streaks |

The hands, at about 107 particles/s each, tell everyone which body part holds the charge. The floor fire turns the
caster's spot into a hazard read for the 1 s wind-up (inferred).

## 6. Beams, trails, sound, scripting

**Flame beam (`fireStartPart`, 5 beams, Attachment0 fixed, Attachment1 tweened 0 -> 90 studs forward over 0.5 s, Sine InOut via the dispatcher's tween):**

| Beam | Texture | Target width | Brightness / LE | Colour | ZOffset |
|---|---|---|---|---|---|
| Flame02 | 110097283034409, length 0.35, speed 0.5 | **50** | 2 / 0.65 | #ff5703 -> #ff0000 | 0.51 |
| Beam | 16771141372, Static, TextureLength 555 | 10 | 15 / 1 | same | 0.51 |
| Beam3 | 17526220042, speed 2 | 10 | 15 / 0.5 | same | 0.51 |
| LinesBlue | 13331248095, speed 2 | 10 | 3 / 0.5 | orange with #0055ff at 44 % | 0.51 |
| BlackMain2 | 13715265777, speed 0.5 | 10 | 0 / 0.35, black | | 0.05 |

All `FaceCamera`, 50 segments, transparency 1 at both ends and opaque only in the middle 40-60 %. A width-50 soft
flame wraps a width-10 bright core and a width-10 black core sits behind on ZOffset 0.05, the same bright-over-dark
pairing the particles use. Widths open in 0.15 s (fixed, not / S) and close over 0.5 s from 0.25 s. The beam is
thick for about 0.1 s while its tip is still travelling, then thins as it reaches 90 studs: a shot, not a laser.
`TextureLength 555` with Static mode stretches one texture over 555 studs, so the core shows a smooth slice and does
not tile (inferred).

**Wind sheets (`BeamsModel`, 6 beams, at HRP + 4 up):** per side three beams from about 66 studs ahead at floor level
(+-9 lateral) to 8 studs behind the caster at chest height (+-21 lateral), rolled 15 degrees outward. Width 12.5 -> 78
(Beam1, tex 9421376345), 12.5 -> 34 (Beam, 81826322087196), 1.45 -> 65 (`2`, 16154240736, dark #363636, ZOffset 1);
CurveSize +-5.2 / -11.2 bends them. Brightness drives visibility (0 at rest, transparency fixed 1 -> 0.5 -> 1). The
two tweens overlap from 0.3 to 0.8 s and both write Brightness every Heartbeat. The second starts from about 0.15, so
the peak is about 0.15 rather than the 0.5 target (inferred from Sine InOut). The `TextureSpeed = 1` goal equals the
default, so that tween does nothing. Same rig as Second's at 2.6x scale.

**Hand beams:** five beams under `handflame1.Attachment0` (widths 0.1-0.2 -> 1.2-2, blue-keyed) have no Attachment1
and the script never sets one, so they do not render (inferred). The `Trails` folder (3 trails), the `Trail1/Trail2`
attachments and sound `LightFlame` (3518167306) are never used.

**Sound:** `Clap` 2704706975 (speed 0.93, vol 1.15) at 0; `FireRaise` 9114462915 at 0.05; `Gunshot` 801207872
(0.95, vol 2, shared with Second) and `flameslash1` 6455691350 (0.93, vol 1.8) together at release, all on the HRP.
flameslash1 is pitched down from Third's 1.15 and nearly doubled in volume: the top tier uses the same sample
heavier. Layering a gun crack on a whoosh gives the release both transient and body.

**Scripting technique:**
- Five templates, each placed once relative to the HRP at its beat (`PivotTo` for models, `CFrame =` for parts).
  Nothing tracks the caster afterwards except the hand parts (parented to the character, right one welded).
- Charge is `Enabled` on/off on templates with authored rates; bursts are per-emitter `Emit(@EmitCount)`.
- The beam's travel is an Attachment position tween, and its width is a separate fixed-time tween, chosen by name
  (`Flame` -> 50).
- Recolour is per template, not per instance, and is skipped on grey wind meshes and wind beams on purpose.

Generic charged-beam release:

```lua
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local function growBeam(origin: CFrame, template: BasePart, range: number, speed: number)
	local holder = template:Clone()
	holder.CFrame = origin
	holder.Parent = workspace
	Debris:AddItem(holder, 4)

	local tip = holder:FindFirstChild("Attachment1") :: Attachment
	TweenService:Create(tip, TweenInfo.new(0.5 / speed, Enum.EasingStyle.Sine), {
		Position = Vector3.new(0, 0, -range),
	}):Play()

	for _, beam in holder:GetDescendants() do
		if beam:IsA("Beam") then
			local w = beam:GetAttribute("PeakWidth") or 10
			TweenService:Create(beam, TweenInfo.new(0.15), { Width0 = w, Width1 = w }):Play()
			task.delay(0.25 / speed, function()
				TweenService:Create(beam, TweenInfo.new(0.5), { Width0 = 0, Width1 = 0 }):Play()
			end)
		end
	end
end

-- Fade one beam in and out with a single tween chain instead of two overlapping tweens.
local function pulseBrightness(beam: Beam, peak: number, upTime: number, downTime: number)
	local up = TweenService:Create(beam, TweenInfo.new(upTime, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), { Brightness = peak })
	up.Completed:Once(function()
		TweenService:Create(beam, TweenInfo.new(downTime, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Brightness = 0 }):Play()
	end)
	up:Play()
end
```

## 7. Why it works / what to steal

1. Charge with the same prefab as the release at 0.2x size and speed. The audience learns the shape at the clap and
   recognises it grown at the release.
2. Structure a charged move as commit (clap burst + shake 60) -> 1.2 s of constant hand/floor fire -> release
   (shake 75 / 0.5 s / range 80 + contrast flash). Hold the ink-frame back for the release.
3. Down-slam read: a 15-25-stud vertical pillar mesh that tweens into a 14-27-stud flat disc in 0.1-0.3 s at
   start transparency 0-0.3, with an HDR x4-6 decal tint for glow.
4. Beam = Attachment1 tweened 90 studs in 0.5 s + width 0.1 -> 50 / 10 in 0.15 s + width -> 0 over 0.5 s from
   0.25 s. Layer one wide soft flame, two bright cores, and one black core on a lower ZOffset.
5. Give a beam volume with 3-4 grey cone meshes that travel 20-28 studs forward while their length grows to 47-63,
   over 1.0-1.25 s from 0.5-0.85 transparency.
6. Add a back-blast emitter group 3 studs behind the caster and wind sheets wide at the caster's end: the force
   goes both ways.
7. Bright layers use LightEmission -1 to -10 at Brightness 25 for saturated red that does not wash to white.
8. Leave a slow tail: 50 embers with 2-5 s life and gentle gravity after a burst whose core lasts 0.05-0.3 s.
9. Time waits in 60 fps frames from the animation (2, 1, 72, 7 frames) and divide them by animation speed.

### Flaws / anti-patterns

- `FireMeshes.Root` sits 3.03 studs above the clap set's root, so the release's ground rings end 1-2.5 studs under
  the floor and the forward cones run about 1.5 studs low.
- `handflame1` is parented to the character but never welded (only `handflame2` is), so the left-hand fire stays
  where it spawned, or falls if the template is unanchored.
- The five hand beams lack Attachment1 and never render; three trails, two attachments and one sound are dead weight.
- Overlapping Brightness tweens on the wind sheets (0.3 s delay inside a 0.8 s tween) fight for 0.5 s and cap the
  peak near 0.15. The 0.3 delay and all tween durations ignore `Speed`.
- FireFloor smoke has a 4-8 s life on a part destroyed at 4.05 s, so it pops off mid-fade. `wisp` is authored at
  6561 particles/s.
- 226 emitters; 925 + 595 particles in two single frames with no stagger; many `fugablast` emitters keep large
  `Rate` values that are never used.
- No screen flash or light, unlike the lower tiers. Shake and contrast are not owner-gated beyond the shake range.

## Family: what the three tiers share and how they escalate

Shared: variant recolour under one ability key (`The Heat`); all placement relative to the HRP at fire time; timed
destroy cleanup (2-10 s); ranged camera shake plus ContrastFlash; the grey shock-ring texture set (140362134524123 /
70839003017395 / 126755071876766 / 86909596823538 / 99188828191044); grey untinted Neon wind meshes (7430299023 and
93715862823147 in Third and Fourth); the 6-beam wind rig (Second and Fourth); `flameslash1` (Third and Fourth) and
`Gunshot` (Second and Fourth).

| | Second | Third | Fourth |
|---|---|---|---|
| Shape | 15-stud lane shot | two slashes, radius 10-12 | clap, 1.2 s charge, 90-stud flame beam |
| Beats | 1 | 2 + hand flourish | 3 (clap, charge, release) |
| Time to hit | 0.08 s | 0.55 s | 1.25 s (wind sheets 1.37 s) |
| Shake (intensity / duration / range) | 50 / 0.4 / 60 | 50 / 0.25 / 60 x2 | 60 / 0.4 / 60, then 75 / 0.5 / 80 |
| Screen flash / light | yes / yes | yes / yes | no / no (contrast flash only) |
| Mesh layers | 0 | 8 (rings to 25 studs) | 6 + 11 (rings to 35, cones to 63 studs) |
| Mesh durations | - | 0.35-0.5, then 0.7-1.2 | 0.1-1.0, then 0.1-1.25 |
| Beams | 6 wind | 0 | 5 flame (width 50) + 6 wind (5 hand beams do not render) |
| Emitters / burst particles | ~170 | ~184 | 226 / 595 clap + 925 release |
| Follows character | nothing | one hand attachment | hand flame parts (right hand only welded) |

Fourth's step up the ladder is anticipation and reach. It adds a charge beat built from a scaled-down copy of its
own release, and it moves the hit from around the caster to 90 studs ahead. Every number on the tier axis rises:
shake, ring size (25 -> 35), mesh length (63), beam width (50).

## Gaps

- Mesh offsets use the dump's world coordinates minus each model's `Root`; whether the 3-stud root mismatch is
  intended cannot be checked without a view.
- Texture images and mesh shapes were not viewed; "pillar", "cone", "swirl" come from sizes, rotations and names.
- Whether `task.delay(nil, f)` runs at 0 is inferred (the module's later code would not run if it threw).
- The anchoring of the `handflame` templates and the Part0 of the `Offset` welds inside both `spin3.Start` parts are
  not in the extract.
- The effective emission cap for `Rate = 6561` is not known from the extract.
