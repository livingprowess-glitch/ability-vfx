# HeiligVerbegun

128-line script, 325 instances: 173 ParticleEmitters, 16 mesh layers (11 "auto" + 3 "manual" + 2 beam carriers),
9 beams, 1 highlight, 5 sounds, no lights. Everything visual is emitted through the attribute-driven emitter
library (`ForgeEmit` path of `EmitParticles`), so the script itself is only a 3-stage timer.

## 1. What the player sees

The caster draws a bow: a blue flicker pops on the bow tip, a glowing string beam stretches from the tip to the left
hand while lightning crackles on the tip for 2.2 s, then a ~220-stud-long, ~200-stud-wide blue-white blast fires
straight ahead with a contrast flash. Category: **charged beam / giant projectile blast (cast-locked, world-anchored)**.

## 2. Timeline

`Speed` (param) divides every script wait. Times below are for Speed = 1. All emitters in the module have
EmitDelay 0, so each stage is a single frame burst; sequencing inside a stage comes from lifetimes, `TimeScale`
and mesh durations only.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Distance sample | Camera-to-caster distance is stored once (used at 3.05 for the flash/shake gate). |
| 0 | `Flicker` on bow tip | Attachment with 15 emitters cloned under `WeaponModel.Blade.FirePoint`, recoloured to the player's form colour if that form is active, emitted once, destroyed at 2.0. |
| 0 | Sound `Initial` | id 9116197044, speed 1.5, vol 2, on root part, RollOff 100-1000. |
| 0.85 | Status gate 1 | If the caster no longer has the `MoveActive` status, stop (nothing to clean: Flicker self-destroys). |
| 0.85 | Charge visuals | Fires the shared bow-charge module on the tip (orbiting motes that bezier into the tip every 0.075 s, each 0.25 s flight; it stops itself when the charge status ends). |
| 0.85 | `BigLightning` | 1 emitter parented to the tip, runs at its own Rate 15 /s; `Enabled = false` at 0.85 + 2.2 = 3.05; destroyed at 0.85 + 2.6 = 3.45. |
| 0.85 | Sounds `PullSound` + `Holding` | ids 2698157893 (speed 2) and 9087859353 (speed 1.15), vol 1, on root. |
| 0.85 | `String` beam | Attachment on the tip, attachment on `Left Arm` at (0, -0.85, 0) (the hand), beam between them, parented to the character. All three destroyed at 0.85 + 3 = 3.85. |
| 2.45 | String fade | 0.85 + 1.6: beam transparency tweened 0 -> 1 over 0.5 s (not speed-scaled), finishing at 2.95, 0.1 s before release. |
| 3.05 | Status gate 2 | 0.85 + 2.2. Stop if `MoveActive` is gone. |
| 3.05 | **Release** | `BlastModel` cloned, pivoted to the root part CFrame (taken at this instant), parented to `workspace.Debris`, recoloured, everything emitted in one call. Sounds `Shoot` (7432069391, on root) and `Boom` (907579214, speed 1.15, vol 0.8, at the blast origin). |
| 3.05 | Shake + flash | Only if the distance sampled at t=0 was <= 80: shake Intensity 80, Duration 0.4, Range 80 from the blast origin, plus `ContrastFlash`. |
| 3.05-3.2 | Core frames | Opaque blue ellipsoid mesh 0.124 s, shockwave mesh 0.15 s, spark/flash particles 0.03-0.14 s. |
| 3.2-4.4 | Body and residue | Wind/ring meshes 0.23-1.35 s, wind cards 0.4-1.6 s, debris up to 2.26 s. |
| 8.05 | Cleanup | BlastModel destroyed 5 s after release. |

Total: 3.05 s of windup, ~2.3 s of visible blast, 8.05 s to last destroy.

Why 0.85 then 2.2: the first wait covers the animation raising the bow (inferred); the flicker at t=0 tells
opponents a long cast has begun. 2.2 s of hold is long for a combat move, which is why it gets three separate
readable tells (string, lightning, converging motes) and a holding loop sound.

## 3. Camera, screen and lighting

- **Shake at release**: `ScreenshakeAtPoint(origin, {Intensity 80, Duration 0.4, Range 80})`. The shared shaker
  maps this to a camera shake of magnitude 80 x 0.05 = 4, roughness 9, fade-in 0.02 s, position influence 0.55 studs
  and rotation influence 0.18 per axis, with fade-out started after 0.4 s. Applied only to clients whose character
  is within 80 studs of the blast origin.
- **ContrastFlash at release**: a ColorCorrectionEffect in Lighting tweened over 0.1 s toward Brightness 0.1,
  Contrast 2, Saturation -1, Tint (163,163,163); after 0.05 s it is tweened back over 0.1 s; destroyed at 0.25 s.
  This is a 2-3 frame greyscale high-contrast "impact frame". It is the only screen effect and it is spent on the
  release, not on the charge, so the single biggest value change coincides with the damage frame.
- **Highlight inside the core mesh**: the first "manual" mesh carries a Highlight (fill 0.341, 0.659, 1; outline
  off) whose FillTransparency is driven 0 -> 1 over 0.11 s by a tween-property child and reset afterwards. It makes
  the opaque core read as a flat blue shape through other geometry for its first 0.11 s (silhouette first, detail
  after).
- No PointLights anywhere. With effects 100-300 studs wide a point light could not cover them; brightness comes
  from Neon parts, HDR decal colours (x2 to x11.8) and LightEmission 1.
- Flaw: the distance for the gate is measured from the *camera* at t=0, 3 s before use, while the shaker measures
  from the *character* at release. A player who walks in during the charge gets no shake or flash.

## 4. Mesh VFX

Offsets are relative to the caster root CFrame at release: `fwd` = studs along the look vector, `up` = studs above
root. The emitter library clones each `Start` part, lerps Size/CFrame/Transparency/mesh Scale to the `End` part
over `EffectDuration` (random inside the range) along per-property bezier curves, and can add an initial random
rotation (`MinInitRot..MaxInitRot`, degrees) and a spin (`Part_RotSpeed_Start -> End`, radians per second about the
randomised axes). The curve shapes are stored as binary and are not readable (see Gaps); layers that still carry
the older attributes say Cubic Out for the part and Sine Out for the mesh scale.

### Core ("Manual" folder, plain coloured Neon)

| Layer | Shape | Colour | Start (fwd / size) | End (fwd / size) | Dur | Transp |
|---|---|---|---|---|---|---|
| Core flash | Sphere mesh, scale 1.02 | #2154b9 | 31 / 210.9 x 210.9 x 15.0 | 132.6 / 34.1 x 34.1 x 176.6 | 0.124 | 0 -> 0 (opaque, then deleted) |
| Core beam | Sphere mesh, scale 0.89 | #396eff -> #2154b9 | 110.9 / 43.8 x 43.8 x 166.4 | 125.7 / 0.017 x 0.017 x 166.4 | 0.467 | 0 -> 1 |
| Black core | mesh 11067917371 | #000000 | 120.5 / 30.6 x 30.6 x 93.6 | 130.9 / 0.017 x 0.017 x 69.8 | 0.521 | 0 -> 1 |

All three sit 1.1 studs above root and are axis-aligned with the look vector.

- Core flash: starts as a 211-stud disc only 15 studs deep, 31 studs in front of the caster, and in 0.124 s becomes
  a 34-stud-thick, 177-stud-long rod centred 133 studs out. The volume is squeezed from "wall" to "lance": frame 1
  is a screen-filling blue disc (the flash), frame 7 is the beam. Staying fully opaque and then vanishing gives a
  hard cut instead of a fade, which reads as an impact frame.
- Core beam: appears already 166 studs long and only its thickness collapses (43.8 -> 0) while sliding 15 studs
  forward. Length constant + thickness to zero = a beam that "thins out" rather than shrinks back to the caster.
- Black core: same collapse in black Neon, 0.05 s longer than the blue one, so the last thing left on the axis is
  a dark line: value contrast against the bright wind layers around it.

### Auto layers (`MeshEffects_AutoFire`, 11 models)

| Layer | Mesh / texture | Start: fwd, up, size | End: fwd, up, size | Dur (s) | Transparency | Notes |
|---|---|---|---|---|---|---|
| DecalMesh A | mesh 8501563708, decal tex 108147850844276 flipbook (frame change 0.133 s), colour #00c8ff HDR x7.84 | 88.5, +1.2, 35.8 x 1.8 x 3.2 | 137.6, +1.4, 14.4 x 3.8 x 8.9 | 0.113-0.226 | decal 0 -> 1 | init roll 0-360 deg about X, spin -13.0 -> -2.2 rad/s, mesh scale (0.96, 2.89, 2.89) -> (8.94, 1.84, 1.59) |
| DecalMesh B | same mesh, tex 89138627412831, #00ffff HDR x11.76 | 131.1, +1.2, same | 180.2, +1.4, same | 0.0565 | decal 0 -> 1 | same motion, 43 studs further out |
| DecalMesh C | same mesh, tex 85500673967396, white | 108.2, +1.5, 22.4 x 1.15 x 2.0 | 105.9, +1.6, 16.8 x 2.4 x 5.6 | 0.113-0.565 | decal 0 -> 1 | mesh scale (5.6, 1.15, 1.0) -> (4.2, 2.4, 2.8) |
| meshModel | MeshPart 121387125059545, Neon white, double sided | 145.7, -0.4, 40.8 x 18.5 x 33.8 | 17.1, -0.4, 196 x 192 x 189 | 0.82 | 0.89 -> 1 | init spin 0-720 deg, 8.5 -> 2.4 rad/s; travels **backwards** 128 studs while growing 5x |
| Wind | mesh 8501563708, decal tex 125982167696096 on Top face, HDR x3.92 | 38.8, -10.8, 4.4 x 44.7 x 44.7 | 102.0, -10.8, 216 x 96 x 96 | 0.6 | decal 0.95 -> 1 | re-orients 90 deg during the move; ghost-thin |
| Up2 | same mesh, tex 110291038997374, HDR x3.92 | 44.3, -1.6, 96 x 14.9 x 14.9 | 93.9, -4.0, 54.6 x 76 x 78 | 0.233 | decal 0 -> 1 | pitch -16 -> -51 deg |
| Shockwave | mesh 489415286 (ring), tex 18857903685, HDR x5.88, Ice | 14.5, -1.5, 59.7 x 23.2 x 53.3 | 79.8, -1.5, 153 x 2.3 x 149 | 0.15 | decal 0 -> 1 | ring facing down the lane; thick -> paper thin |
| Model | mesh 1668442348, tex 14974940502, HDR x1.96 | 60.3, -10.0, 12.7 cube | 79.7, -0.8, 34.9 x 76.7 x 34.9 | 0.6 | decal 0.7 -> 1 | tilts ~70 deg while rising 9 studs |
| FlashSpin | MeshPart 4920625565, Neon #edeaea, double sided | 47.5, -1.6, 58 x 13.4 x 56.8 | 89.5, -1.6, 150 x 27 x 146 | 0.6 | 0.9 -> 1 | twists 45 deg |
| EmitMesh | mesh 17700114556, tex 125982167696096 | 16.9, -4.9, 4.9 x 1.2 x 2.4 | 78.0, +4.0, 150.6 x 9.4 x 71.4 | 1.0 | decal 0.8 -> 1 | 30x growth, slowest "wake" |
| Circle | MeshPart 750305703 (ring), Neon white | 138.4, -6.3, 2.9 x 2.2 x 2.9 | 19.0, -0.5, 168.5 x 9.3 x 168.5 | 1.349 | 0.89 -> 1 | Sine In; flies back toward the caster, tilted 18 deg |

Why these positions, rotations, sizes:

- **Two directions of travel.** Most layers start near the caster (fwd 14-60) and end at fwd 80-100: they sell
  the push. Two layers (`meshModel`, `Circle`) start far out (fwd 138-146) small and end near the caster huge: they
  are the back-pressure rings, and because they are nearly transparent (0.89) they read as air, not as a second
  projectile. Opposed motion keeps the lane busy for 1.3 s after a core that lasted 0.12 s.
- **Duration ladder.** 0.057, 0.124, 0.15, 0.11-0.23, 0.233, 0.47, 0.52, 0.6, 0.6, 0.6, 0.82, 1.0, 1.35 s.
  Brightest and most opaque layers are the shortest; the more transparent a layer starts (0.7, 0.8, 0.89, 0.95) the
  longer it lives. Rule of thumb from this table: start transparency >= 0.8 for anything over 0.6 s.
- **Shockwave ring** starts 23 studs thick and ends 2.3 thick while its diameter goes 60 -> 153: thinning in the
  travel axis as it widens keeps the apparent "energy" constant and stops it looking like an inflating balloon.
- **Random initial roll** (0-360 about the travel axis, 0-720 on the spin layers) plus spin that decays to ~1/4
  (13 -> 2.2, 8.5 -> 2.4, 16 -> 4 rad/s): the textures never line up the same way twice and the fast start / slow
  end matches the ease-out of the size.
- **Slightly low** (up -1.5 to -10.8 for the wind layers): the ground-side of the blast is where wind and dust
  should be; the core stays at +1.1 (bow height).
- HDR decal colours (x2 to x11.8) on invisible parts: the part is Transparency 1 and only the decal renders, so the
  texture blooms without a solid Neon silhouette.

## 5. Particle stack

173 emitters, all burst-only. Counts are deliberately tiny (92 emitters emit 1, 46 emit 2, 18 emit 3; only six
emit 10 or more) because each particle is 60-300 studs wide. Greys are placeholders: the recolour pass only runs
when the caster's form is active; otherwise the authored blues and greys are used as-is.

### 5a. Bow-tip `Flicker` (t = 0, 15 emitters, all LockedToPart, speed ~0)

| Role | Texture | Count | Life | Size | Colour / Brightness | Notes |
|---|---|---|---|---|---|---|
| Shockwave haze | 10316078099 | 14 | 0.2-0.5 | 6 -> 13.2 | #0055ff, B 15, LE 1 | transparency 0.97 -> 1: 14 stacked near-invisible cards make a soft glow; VelocityPerpendicular, Drag 8.5, ZOffset 2.4 |
| Bits | 7216849215 | 24 | 1.5 | 0.25 -> 0 | #00aaff, LE 1 | speed 40-80, Drag 15, gravity -6, 360 spread: sparks that stop within ~4 studs |
| Flicker ("RGB") | 74218971195811 | 1 | 0.18-0.25 | 0 -> 9.9 | #5280ff, B 5 | transparency toggles 0/1 seven times over the life: a strobe built into one particle |
| Ray | 86854159760904 | 6 | 0.24-0.6 | 0 -> 15.5 (+-6.5) | #3068d9, B 5 | TimeScale 0.9 |
| Sphere x2 | 90373061389328, 103511118726660 (4x4 one-shot) | 1 each | 0.3 | 5.8 -> 9.7 | #458fff, B 7 / 1 | ZOffset -2 (behind) |
| Star x2 | 92851540916904, 111207574960794 | 1, 2 | 0.2 | 0 -> 23 -> 0 -> 32 / 0 -> 3 -> 0 -> 8 -> 0 | B 10 / 24 | size curve pulses twice = double glint |
| Wave x7 | 101697937379717, 112183634792924 (x2), 82247956323653, 122793042083463, 127837059486249, 77024587778878 | 1-2, EmitDuration 0.01 | 0.75-1.0 | 0 -> 8.5..15.4 | #5592ff, B 15 / 3 / 3 / 0.5 / 0.5 / 0.5 / 1 | same curve at 7 sizes and brightnesses: a layered ring, bright small ones inside dim large ones |

`BigLightning` (charge, 0.85-3.05): tex 11372187376 (4x4, one-shot, random start), Rate 15, life 0.17-0.24, size
5 +-2, Squash 0.2, #0055ff, Brightness 13, LE 1, VelocityParallel, ZOffset 3. 15 bolts per second each lasting
~0.2 s = about 3 on screen at any time, never the same frame.

### 5b. Release, at the caster (muzzle, fwd -3 to +34)

| Group (attachment, fwd) | Emitters | Role | Typical values |
|---|---|---|---|
| `Init` (4.5) | 4 | Implosion frame | sizes 96-254 -> 0 over 0.05-0.29 s, #2b5ce2..#008cd0, B 0-5; a 254-stud flash card lasting 0.048 s. Shrinking-to-zero = the "suck in" before the push. |
| `shot` (-2.4) | 20 | Muzzle flash + speed lines | `fast1/2`: 25 each, life 0.034-0.056, speed 2466-3699, spread 50 deg, VelocityParallel, size 22-49; `fast4/5`: 15 each, life 0.056-0.079, speed 1139-13671, size 116-193 -> 0, Squash 3 -> 0; `flare1`: 3, size 304 -> 0 in 0.14 s, B 15; `shot2`: 3, 278 -> 0; glows 58-131 studs, 0.2-0.53 s; crescents `cres1-4`/`front1-3` 70-154 studs, 0.04-0.36 s. All LockedToPart, #4367e2. |
| `shot` child A | 15 | Wind cards | VelocityPerpendicular rings 59-158 studs, life 0.14-2.26 s, B 0.03-15, greys #d9d9d9/#888/#404040 and two black (#000000, LE 1 = invisible-additive placeholders for recolour); `Impact` 61 studs, 0.056 s, B 43. |
| `shot` child B (fwd 20, 12 below, pitched -20 deg) | 6 | Ground debris | tex 132035136984347 / 115170437214409, 1 each, size 9-93, life 0.07-1.6, speed up to 1188, gravity -28 to -478, LE 0, #bdbdbd: the only non-emissive, lit layer = dust kicked off the floor. |
| `Impacts` (fwd 16, facing down) | 6 | Ground hit | `Impact2` 4x, 225 -> 15, B 77; `impact` 6x speed 183-555; `wtf` 3x speed 1252; `yestripes` 2x speed 995; #2855e1, LE 0.5. |
| `2` | 2 | Sparks | `Flash1` 5x 181 -> 0, 0.08-0.13 s; `Sparks3` 15x, speed 531-1594, Drag 20.7, size 7 -> 23 -> 0, 0.19-0.39 s. |
| `Main1/2/3` (2.4, 15, 19.5) | 11 | Ring stack along the lane | 1-4 each, VelocityPerpendicular, size 0 -> 98..288, life 0.1-0.74, TimeScale 0.44-0.7 on several (stretches a 0.1 s life to 0.2 s without editing curves), LE -0.5 on one (dark ring). |
| `Explode` (34) | 3 | Burst | 4 + 4 + 6; rings to 227-310 studs in 0.1-0.3 s; 6 black streaks speed 2610, Drag 20. |
| `hit/Strike` | 4 | Stylised streaks | speed 428-1202, Drag 9-11, sizes 78-177, `bloxfruittypelines` 116 -> 8 with Squash -0.34 -> 3, B 15. |
| `hit` flat set | 19 | Impact frame stack | life 0.03-0.5; `star` 199 -> 23, speed 3420, Drag 21; `flare` 89 -> 0, B 25; several LE -1 dark twins (`blackwave`, `darkwave`, `333131`) of bright cards. |
| `Hit` + `WindsAndStuff` | 6 + 28 | Flash + wind | flashes with life 0.03-0.09 (2-5 frames) at 44-250 studs, B 5-35, LE -2.5 on two (ink-black impact shapes); winds 0.06-1.67 s, 80-250 studs, colour ramps white -> #0d0d0d or #417fff -> #112348 -> #22220e. |
| Loose `Orb`, `Reishi`, `Spec`, `Stars` | 10 | Sparks/energy motes | counts 1.75-11.5, speed 100-2257, Drag 6-33, size 3-37, life 0.02-1.5, B 10-90, gravity -212 to -1472 on three, +276 on one. Colour ramp #93b5ff -> #2751eb -> #0a2154 -> #00062f (light to near-black over life). |

### 5c. Release, far end (`thrustinitial` attachment at fwd 96.5, facing back toward the caster)

16 emitters: `Shock` x2 (size 0 -> 198 / 316 in 0.11-0.13 s, speed 121-163), `Wind`/`Wave` rings (0 -> 139..217,
life 0.12-0.85), `BigWind` x11 (0 -> 72..115, life 0.09-1.62, Drag 5.9-8.2, RotSpeed up to 5082 deg/s on the
shortest one). All EmissionDirection Front with spread 5-25 deg and VelocityPerpendicular: rings travelling down
the lane face-on. This gives the blast an end cap so it does not just fade out at its far limit.

### Recurring parameter choices and why

- **Lifetime tiers**: 0.03-0.09 s (flash frames), 0.1-0.3 s (shock rings, streaks), 0.4-1.6 s (wind, debris).
  Every group contains all three tiers.
- **Dark twins**: about 15 emitters have LightEmission -0.3 to -3 or Brightness 0 with LE 0, usually a copy of a
  bright emitter at slightly different size/ZOffset. Negative LightEmission renders dark ink shapes under the
  additive blues; this is what keeps a 200-stud blue flash from becoming a blank white screen.
- **Speed ~0 + size curve** for anything that should stay centred (flashes, rings): the growth is in Size
  (0 -> 100-300), not in velocity. High speed (1000-13000) + Drag 17-44 + life < 0.1 s for speed lines: they cover
  60-300 studs in 2-4 frames and stop.
- **Squash** 3 -> 0 or -1.4 -> 1.6 on VelocityParallel streaks: long thin at birth, round at death.
- **ZOffset 2-5** on flashes, -0.5 to -2 on soft glows: ordering without relying on distance sorting.
- **TimeScale attributes** (0.44-0.9) per emitter: authored slow-motion per layer.

## 6. Beams, sound, scripting

**String beam**: tex 1134824633, #0055ff, Brightness 2.5, LE 1, FaceCamera, ZOffset 0.5, transparency 0, default
width. Attachment0 on the bow tip, Attachment1 at the left hand, so the animation alone bends the "string".
Faded by replacing the Transparency sequence every frame from a tweened number (0 -> 1 in 0.5 s).

**Beam carriers** (2 models, each 4 beams on a spinning disc part):

| Set | Disc start -> end | Dur | Beam | Width | Beam life |
|---|---|---|---|---|---|
| A | 90.4 wide at fwd 42.5 -> 49 wide at fwd 101.6, spin 16 -> 4 rad/s | 0.154-0.18 | tex 125202928365447, white with black ends, B 1.5, TextureSpeed 5, TextureLength 0.3, CurveSize -3.8 / 30.5 | 27.6 -> 0.12 and 14.4 -> 0.12 | 0.513 |
| B | 137 wide at fwd -3.9 -> 74.3 wide at fwd 98.8, spin 8.3 -> 2.1 rad/s | 0.3-0.35 | tex 79882396353549, #4b4b4b, B 2.5, CurveSize -5.8 / 46.2 | same | 1.0 |

Four curved beams 90 degrees apart on a disc that shrinks, spins and moves forward = a spiral drill around the
core. Base transparency 0.73 at mid, 1 at both ends.

**Sound**: 5 one-shots (ids in the timeline). Pitch tricks: start cue at 1.5x, pull at 2x, hold loop and boom at
1.15x. The two release sounds are split: the "shoot" follows the caster, the "boom" is positioned in the world at
the blast origin with a 100-stud min rolloff so it is full volume across the whole blast lane.

**Technique**:

- Fire params: `Character`, `Speed`. The module gets the dispatcher in its first argument.
- Bow tip is found by name (`WeaponModel.Blade.FirePoint`); every tip effect is skipped if it is missing, the
  blast still fires.
- Interrupt safety: before each stage it re-checks the caster's `MoveActive` status. Charge props are on debris
  timers (2, 2.6, 3 s), so an interrupted cast just lets them expire; the lightning emitter is the only one that
  can keep running up to 2.6 s after an interrupt (flaw).
- World lock: the blast model is pivoted once to the root CFrame at release and never follows.
- Distance culling only for the screen effects (80 studs), not for the 173-emitter burst.

Generic version of the staged, speed-scaled, interruptible cast:

```luau
type CastStage = { at: number, run: () -> () }

local function runStagedCast(isStillCasting: () -> boolean, speed: number, stages: { CastStage })
	local elapsed = 0
	for _, stage in stages do
		local waitTime = (stage.at - elapsed) / speed
		if waitTime > 0 then
			task.wait(waitTime)
		end
		elapsed = stage.at
		if not isStillCasting() then
			return false
		end
		stage.run()
	end
	return true
end

-- String between weapon tip and hand: the animation moves both ends.
local function attachString(template: Beam, tip: Attachment, hand: BasePart, life: number): Beam
	local handPoint = Instance.new("Attachment")
	handPoint.Position = Vector3.new(0, -0.85, 0)
	handPoint.Parent = hand
	local beam = template:Clone()
	beam.Attachment0 = tip
	beam.Attachment1 = handPoint
	beam.Parent = hand
	task.delay(life, function()
		beam:Destroy()
		handPoint:Destroy()
	end)
	return beam
end
```

## 7. Why it works / what to steal

- One opaque, hard-cut core (0.124 s) inside a cloud of very transparent long layers: the hit reads in 7 frames and
  the scale is sold for the next 1.3 s.
- Opposed mesh motion (push layers forward, pressure rings backward).
- Three independent charge tells on one small point (string, lightning, motes) plus audio, for a 2.2 s hold.
- Per-layer duration is tied to start transparency.
- The muzzle gets an implosion frame (sizes shrinking to 0 in 0.05 s) before anything expands.

Flaws: flash/shake gate uses a stale camera distance; the lightning is not stopped on interrupt; the helper
attachment is scheduled for destruction twice; the form recolour flattens every emitter to a single colour
(colour ramps and dark twins lose their hue contrast, only negative LightEmission survives); 173 emitters and 16
tweened meshes spawn in one frame with no distance culling.

### Rules

1. Scale every scripted wait by the cast speed, but leave short cosmetic tweens (0.5 s fade) unscaled.
2. Re-check the "still casting" status before every stage; put every charge prop on its own debris timer.
3. For a long hold, show at least three tells on the weapon and finish the last one ~0.1 s before release.
4. Core mesh: opaque, <= 0.15 s, no fade. Everything longer than 0.6 s starts at transparency >= 0.8.
5. Order layer durations as a ladder (0.06, 0.12, 0.15, 0.23, 0.47, 0.6, 0.8, 1.0, 1.35) rather than equal lengths.
6. Thin a shockwave ring along its travel axis (23 -> 2.3) while widening it (60 -> 153).
7. Give meshes a random initial roll and a spin that decays to about a quarter of its start speed.
8. Emit 1-3 particles per emitter when particles are larger than ~50 studs; get density from more textures.
9. Pair bright additive cards with a dark (negative LightEmission) twin.
10. Put an end cap burst at the far end of a long blast.
11. Screen effects only at release, gated by distance (80 studs) measured at release.

### Anti-patterns seen

- Sampling the cull distance seconds before it is used, and from the camera while the shaker uses the character.
- A continuously emitting charge emitter with no cancel path.
- Emitters authored with a default Rate and a fractional EmitCount (1.75, 4.5, 9.75): the count is truncated by
  the engine, so the fraction does nothing.
- Black particles with LightEmission 1 (invisible until recoloured) left in the burst: paid for, not seen, unless
  the recolour path runs.

## Gaps

- All bezier curve attributes (`Part_Size_Curve`, `Part_CFrame_Curve`, `Transparency_Curve`, `Mesh_Scale_Curve`,
  `Easing_Curve`, beam `CurveSize*_Start/End`) are binary in the extract: easing shapes are unknown beyond the
  legacy `Cubic,Out` / `Sine,Out` / `Sine,In` labels. The library default is an ease-out bezier.
- Instance tags are not in the extract. The three `DecalMesh` layers and both beam carriers have `Enabled = false`
  and a `Rate` (3.4-22 /s); if they are tagged as constant emitters they would be toggled for `EmitDuration`
  (unset = 0 s) instead of emitting once, so whether they show in a one-shot burst cannot be confirmed.
- Flipbook frame lists on the decal meshes are binary; frame counts unknown.
- The shared bow-charge module is a separate effect module, only summarised here.
- Camera shaker fade-out time and the animation the waits are synced to are not in this module.
