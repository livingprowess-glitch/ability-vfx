# Particles: roles, every property and why

Measured from 14,788 textured ParticleEmitters in 147 effect modules of one shipped combat game's client effect
system. All numbers come from the scripts in `_study/tmp/particles/` (`classify.py`, `stats_roles.py`, `compact.py`).
Triples written `a / b / c` are 25th percentile / median / 75th percentile. `(inferred)` marks a reason the data
suggests but does not prove.

How roles were assigned: 67% by instance name keywords, 8% by the majority role of other emitters sharing the
texture, 25% by kinematics (orientation, speed, size, lifetime). Treat role numbers as accurate to about one
quartile, not to the decimal.

## 1. The system in one paragraph

Almost nothing loops. 91% of emitters are `Enabled = false` and are fired once with `:Emit(n)` where `n` is read
from an `EmitCount` attribute (present on 99%). Median `EmitCount` is 2, median lifetime 0.43 s. A burst is not
one clever emitter; it is a stack of 5 (median per attachment) to 18 (median per effect group) simple emitters,
each doing one job: a flat ring, a glow, streaks, sparks, chunks, smoke. 47% of all emitters are flat sprites
(`VelocityPerpendicular`) that do not travel at all and only scale up and fade. Motion comes from the size curve,
not from speed: 48% of emitters have |Speed| <= 1.

The three numbers to remember: **lifetime 0.2-0.6 s for anything that reads as impact, 1-2 s for anything that
lingers (smoke, debris, sparks); Drag 5 on everything that moves; size grows from 0 on 65% of emitters.**

## 2. Roles

| Role | Count | What it is | Orientation | Texture type |
|---|---|---|---|---|
| ring (flat) | 3,558 | shockwave / wave disc lying on a plane, scales out | VelocityPerpendicular 100% | single frame 77%, 4x4 20% |
| ring (camera) | 490 | the same ring textures billboarded, used as a round pulse | FacingCamera 88% | single 76% |
| wind | 1,835 | swirl / spiral streak textures laid flat and spun | VelocityPerpendicular 95% | single 73%, 4x4 23% |
| crescent | 384 | arc-shaped wind slice, flat, spins fast | VelocityPerpendicular 92% | single 81% |
| slash | 380 | blade arc, flat, fixed rotation, flipbook | VelocityPerpendicular 89% | 4x4 73% |
| glow / flash | 1,294 | soft radial blob, core light of the hit | FacingCamera 68% | single 87% |
| impact flash | 151 | hard burst sprite at the contact point | FacingCamera 100% | single 60%, 4x4 34% |
| star | 189 | 4-point / cross flare, squashed into a spike | FacingCamera 54%, VelocityParallel 29% | single 93% |
| lines | 1,447 | speed lines, streaks, rays | VelocityParallel 90% | single 56%, 4x4 34% |
| sparks / specs | 1,130 | small bright dots that scatter | FacingCamera 65%, VelocityParallel 29% | single 65%, 4x4 28% |
| debris | 521 | rocks, shards, chunks | FacingCamera 55%, VelocityParallel 40% | 2x2 34%, 4x4 17%, 8x8 9% |
| smoke (flipbook) | 664 | animated smoke puff | FacingCamera 70% | 4x4 72%, 8x8 19% |
| smoke (single frame) | 1,003 | soft cloud sprite | FacingCamera 70%, WorldUp 14% | single |
| dust | 220 | ground kick-up | FacingCamera 72% | single 53%, flipbook 47% |
| fire | 315 | flame flipbook | VelocityParallel 49%, FacingCamera 44% | 4x4 76%, 8x8 14% |
| lightning | 260 | bolt flipbook | VelocityParallel 57% | 4x4 81% |
| blood / liquid | 291 | droplets, splashes | FacingCamera 63% | mixed, Random mode 38% |
| aura | 184 | charge / hold loop | mixed | single 61% |
| ground mark | 208 | crack / scorch laid on the floor | VelocityPerpendicular 100% | 4x4 58% |

Cross-cutting class, not a role: **dark layers**, 3,072 emitters (21%). See section 5.

How often each role appears in an effect group of 4 or more emitters (351 groups): ring 83%, wind 70%, lines 66%,
glow 62%, smoke 62%, sparks 53%, debris 49%, crescent 33%, dust 24%, star 23%, fire 19%, slash 19%, lightning 15%.

## 3. Property by property

### Lifetime

| Role | Lifetime max (s) | min/max ratio |
|---|---|---|
| impact flash | 0.09 / 0.15 / 0.35 | 1.0 (fixed) |
| slash | 0.10 / 0.20 / 0.36 | 1.0 |
| glow, star, lightning | 0.11 / 0.23 / 0.40 | 1.0 |
| lines | 0.11 / 0.25 / 0.55 | 0.5 |
| ring (flat or camera) | 0.16 / 0.30 / 0.63 | 0.62 flat, 1.0 camera |
| wind, crescent | 0.25 / 0.54 / 1.00 | 0.5 |
| fire | 0.50 / 0.68 / 1.00 | 0.5 |
| sparks | 0.36 / 0.89 / 1.43 | 0.44 |
| debris | 0.48 / 1.00 / 1.49 | 0.33 |
| smoke, dust | 0.75 / 1.15 / 2.0 | 0.4-0.5 |

Why:
- **Three tiers of duration.** The flash tier (0.1-0.25 s) is the impact frame: at 60 fps it is 6-15 frames, long
  enough to register and short enough that the next hit in a combo is not buried. The shape tier (rings, wind,
  0.3-0.55 s) carries the read of direction and scale. The residue tier (smoke, debris, sparks, 0.9-1.2 s) tells
  the player something heavy happened after the hit is over. Inside a group, smoke and dust live 3.1-3.3x as long
  as the group's rings, sparks and debris 2.6x, glow 0.67x, impact flash 0.49x.
- **Fixed vs ranged lifetime.** One-off layers (flash, slash, camera ring, glow, ground mark) have min = max: there
  is a single particle and it must end on a known frame. Anything emitted as many particles uses min about 0.33-0.5
  of max so the cloud does not vanish in one frame. Debris has the widest range (0.33) because rocks that all
  disappear together read as a sprite sheet, not as rubble.
- 32% of all emitters have a fixed lifetime; 16% use exactly half.

### Speed

| Role | Speed max (studs/s) | min/max ratio (where max > 1) |
|---|---|---|
| ring, slash, glow, flash, ground mark | 0 / 0 / 0.6 | fixed |
| wind, crescent | 0 / 2 / 16 | 0.58 wind, 0.05 crescent |
| fire | 11 / 25 / 80 | 0.33 |
| smoke, dust | 20 / 40-52 / 100 | 0.33-0.38 |
| lines | 5 / 60 / 154 | 0.43 |
| sparks | 25 / 60 / 143 | 0.26 |
| debris | 35 / 74 / 128 | 0.31 |

Why:
- **Flat sprites use a tiny non-zero speed, not zero.** For flat rings exactly 0 is used by 0% but |Speed| <= 1 by
  77% (typical values 0.001-0.6). `VelocityPerpendicular` and `VelocityParallel` take their facing from the
  velocity vector; with a true zero the sprite has no direction to align to. A speed of 0.01 fixes the facing
  to the emission direction while moving the sprite a few thousandths of a stud.
- **Moving particles launch fast and are stopped by Drag** (next section). Median launch speed for sparks, debris,
  lines and smoke is 47-74 studs/s but the median distance actually travelled is only 8-18 studs.
- **Wide speed range on scattered particles.** Sparks use min = 26% of max, debris 31%, smoke 33-38%: the slow ones
  stay near the origin and the fast ones form the edge, so one emitter fills the whole volume instead of making a
  hollow shell. Crescents use min about 5% of max for the same reason at a smaller scale.
- Negative speed (2% overall, 5-6% of wind and sparks) with `ShapeInOut = Inward` or a wide shape pulls particles
  into the origin: used for charge-ups.

### Drag

| Role | Has Drag | Drag value |
|---|---|---|
| smoke, dust, debris, sparks | 89-96% | 3.6 / 5-6 / 9 |
| fire | 82% | 2 / 4 / 6.7 |
| lines | 70% | 5 / 8.7 / 15 |
| lightning | 53% | 5.4 / 10 / 16 |
| wind, crescent | 57-61% | 3.5 / 5.5 / 8 |
| ring, glow, slash, flash | 19-38% | 5 (irrelevant at speed ~0) |

Most common values overall: 5 (14%), 4 (10%), 6 (10%), 3 (9%), 2 (9%), 7 (7%).

Why: Drag makes speed decay exponentially; velocity halves every `1/Drag` seconds. With Drag 5 a particle has
lost half its speed after 0.2 s and 97% after 1 s, and the total distance it can ever cover is
`speed / (Drag * 0.693)`. So:

| Launch speed | Drag | Distance covered | Time to cover 90% of it |
|---|---|---|---|
| 50 | 5 | 14 studs | 0.66 s |
| 75 | 5.5 | 20 studs | 0.60 s |
| 150 | 9 | 24 studs | 0.37 s |
| 60 | 15 | 5.8 studs | 0.22 s |

This is the signature of the whole system: **a burst that is at full extent in the first third of its life and then
hangs**. It reads as an explosion (energy released at t = 0) instead of a fountain (constant motion). It also makes
the effect radius a designed number: pick the radius you want, pick Drag 5, and launch speed is radius x 3.5.
Lines use higher Drag (8.7 median, 15 at p75) because a streak must stop inside its own short life (0.25 s).
Negative Drag appears on fewer than 0.5% of emitters; do not use it.

### Acceleration

Only 18% of emitters use it. Gravity (Y < 0) on debris 59%, blood 57%, single-frame smoke 49%, dust 32%, sparks
25%. Rise (Y > 0) on fire 22%, sparks 17%, smoke 12-14%.

| Role | Y when falling | Y when rising |
|---|---|---|
| debris | -100 / -39 / -20 | rare |
| blood | -54 / -23 / -17 | none |
| sparks | -55 / -15 / -6 | 9 / 28 / 48 |
| smoke / dust | -42 / -15 / -5 | 2-4 / 5-14 / 10-40 |
| fire | rare | 2 / 7 / 34 |

Why:
- Debris falls at 39 studs/s2, about a fifth of workspace gravity (196). Combined with Drag 5.5 it gives a short
  hop then a slow sink: readable arcs inside a 1 s life. Real gravity would have chunks out of frame in 0.3 s.
- Smoke with a small negative Y (-5 to -15) settles back to the ground after being thrown up, which makes ground
  dust feel heavy. Smoke with positive Y is the hot variant (fire, steam).
- Sparks split: falling embers (-15) for physical hits, rising motes (+28) for energy and magic.
- Flat and flash layers never use acceleration: 0-1%.
- XZ acceleration is used by 2%; wind direction is done by rotating the attachment instead.

### SpreadAngle

Most common values overall: 360 (29%), 0 (25%), 15 (6%), 25 (4%), 5 (3%), 180 (2%).

| Role | Spread |
|---|---|
| slash, ground mark | 0 (66-76%) |
| glow, camera ring, star | 0 (46-48%) or 360 (26-35%) |
| flat ring | 0 / 15 / 360 |
| wind, crescent | 8 / 17-23 / 36-360 |
| lines | 0 / 25 / 360 |
| fire | 11 / 32 / 360 |
| sparks, debris | 33 / 100-111 / 360 |
| smoke, dust | 25 / 180 / 360 |

Why:
- On a flat sprite the spread is not about travel; it **tilts the plane of the disc**. Spread 0 puts every ring in
  exactly the same plane (a clean ground shockwave). Spread 15-25 wobbles each ring a few degrees so three stacked
  rings look like a volume. Spread 360 gives a ball of randomly oriented discs: the standard "energy sphere" look.
- On travelling particles spread sets the cone: 360 for an omnidirectional pop, 100-110 for a hemisphere thrown
  off a surface, 25 for a directed jet of lines.
- X and Y differ on only 11% of emitters overall but on 53% of smoke and dust and 27% of debris: a wide X with a
  narrow Y makes a fan that hugs the floor instead of a dome.

### Rotation

| Role | Full random (-360..360 or -180..180) | Fixed 0 | Fixed non-zero |
|---|---|---|---|
| ring, wind, crescent, impact flash, blood | 77-90% | 3-8% | 1-11% |
| smoke, dust, debris, sparks | 59-71% | 11-27% | 6-26% |
| glow | 58% | 30% | 11% |
| slash | 24% | 3% | 72% |
| lines | 22% | 22% | 56% (90: 30%, -90: 20%) |
| star | 25% | 42% | 33% (45: 14%) |

Why:
- Random rotation hides texture repetition. Two rings from the same texture at different angles read as two
  different rings. It is the default (66% of all emitters).
- **Lines are locked to 90 or -90.** With `VelocityParallel` the sprite's local up follows velocity; streak
  textures are authored horizontally, so 90 turns the streak to point along its travel. Check which way your
  texture runs and lock it; random rotation on a velocity-aligned streak produces sideways dashes.
- Slashes are fixed (72%) because the arc must match the swing in the animation. The angle is authored per attack.
- Stars are fixed at 0 or 45 so the cross sits upright or as an X; a randomly rotated star reads as noise.
- Symmetric radial glows do not need rotation (30% fixed at 0).

### RotSpeed

| Role | Uses it | Typical magnitude (deg/s) |
|---|---|---|
| crescent | 76% | 94 / 268 / 615 |
| wind | 63% | 70 / 200 / 600 |
| slash | 52% | 240 / 451 / 921 |
| star | 49% | 125 / 329 / 500 |
| ring (flat) | 39% | 50 / 117 / 500 |
| smoke, dust | 29-44% | 11 / 15-27 / 42 |
| debris | 34% | 16 / 70 / 100 |
| lines | 11% | 65 |
| lightning | 8% | 5 |

Why:
- A flat swirl texture that only scales looks like a decal growing. Spinning it 200-600 deg/s (roughly a third to
  one and a half turns over a 0.5 s life) turns it into moving air. Crescents and slashes spin fastest because the
  arc sweeping around is the whole effect.
- Wind, crescent and slash mostly spin **one way** (only 5-20% use a symmetric +- range): the spin direction must
  agree with the motion that caused it. Smoke, sparks and debris use symmetric ranges (25-41%) so individual puffs
  turn either way.
- Smoke turns slowly, 15-27 deg/s: enough to stop a puff looking frozen, not enough to see it rotate.
- Lines and lightning do not spin; their direction is the information.

### Size

Curve shapes: grow 70%, hump 13%, constant 9%, shrink 8%. Size starts at exactly 0 on 63% of emitters.

| Role | Peak size (studs) | Shape | Notes |
|---|---|---|---|
| ring (flat) | 8.4 / 13.5 / 24.6 | grow 89% | ends at peak |
| wind, crescent | 8.3 / 14.5 / 27 | grow 93-96% | ends at peak |
| slash | 9.5 / 11.7 / 15.7 | grow 56%, constant 35% | starts at 31% of peak |
| glow | 6 / 12 / 26 | grow 60%, shrink 18% | |
| impact flash | 5.7 / 12.2 / 29.7 | grow 50%, hump 27% | |
| star | 4.2 / 9.9 / 20.3 | hump 47% | peak at t = 0.2, ends 0 |
| lines | 2.0 / 5.7 / 12.8 | grow 36%, hump 35% | peak at t = 0.12 |
| smoke (flipbook) | 4.7 / 9.4 / 19.8 | grow 87% | |
| smoke (single) | 3.4 / 6.4 / 13.7 | grow 94% | |
| dust | 3.2 / 5.2 / 8.0 | grow 77% | |
| fire | 3.2 / 6.5 / 18.2 | grow 81% | |
| blood | 1.6 / 2.1 / 4.0 | grow 70% | |
| sparks | 0.7 / 1.6 / 7.0 | hump 46%, shrink 22% | peak at t = 0.21, ends 0 |
| debris | 0.4 / 0.9 / 2.9 | hump 54%, shrink 25% | peak at t = 0.2, ends 0 |
| lightning | 3.8 / 8.8 / 20.8 | constant 44% | starts at 94% of peak |

The median growth curve of every "grow" role is the same ease-out, measured as value / peak:

| t | 0 | 0.1 | 0.25 | 0.5 | 1 |
|---|---|---|---|---|---|
| rings, wind, crescent | 0 | 0.32-0.36 | 0.57-0.60 | 0.78 | 1.00 |
| smoke, dust, fire | 0 | 0.42-0.46 | 0.66-0.69 | 0.81-0.86 | 1.00 |
| glow, impact flash | 0 | 0.50-0.55 | 0.63-0.68 | 0.75 | 1.00 |

Why:
- **Ease-out growth is the motion.** A flat ring has no velocity, so the size curve is its animation. A third of
  final size in the first 10% of life and 80% by the midpoint means the ring bursts outward and then drifts: the
  same "fast then hang" profile that Drag gives travelling particles, so the stack moves as one thing. A linear
  2-key grow looks like a balloon inflating.
- **12 keypoints.** 29% of all emitters, and 43% of rings and wind, have exactly 11 or 12 size keypoints: an easing
  curve sampled into the sequence by an authoring plugin. Hand-made 2-key curves (17%) are the minority and mostly
  on glows, slashes and lightning. If you cannot bake an easing curve, a 4-key approximation is
  `0:0, 0.1:0.33p, 0.5:0.8p, 1:p`.
- **Grow roles end at peak size, and transparency does the ending.** 79% of emitters end at their peak; only 18%
  end at 0. Shrinking a smoke puff or a ring makes it look like it is being sucked back in.
- **Hump roles are the small solid ones.** Sparks, debris, stars and lines pop to full size by t = 0.1-0.2 and then
  shrink to 0. They keep Transparency at 0 the whole time (constant on 68-69% of sparks and debris). A bright dot
  that fades looks dim and muddy; a bright dot that shrinks stays bright until it is gone.
- **Size hierarchy inside a group**, relative to the group's median ring: wind 1.0, glow 0.97, crescent 0.94, star
  0.92, slash 0.87, lightning 0.52, fire 0.47, smoke and dust 0.45, lines 0.41, blood 0.38, sparks 0.16, debris
  0.04. Big soft flat shapes define the footprint; particles 6-25x smaller give it detail. That 25:1 spread is
  what makes a stack read as rich instead of blobby.
- Size envelope (random variation per particle) is used by 62% of emitters: 76-81% of wind, smoke, sparks, debris,
  blood; 31-36% of glows and flashes. One-off layers do not need it, multi-particle layers always do.
- Slashes start at about a third of peak, not 0: the blade arc exists on frame one because it has to line up with
  the weapon. Lightning is constant size for the same reason: a bolt does not grow.

### Transparency

Shapes overall: fade-out (visible at start, gone at end) 45%, constant 30%, in-out (invisible, visible, invisible)
22%.

Median transparency over life:

| Role | t=0 | 0.1 | 0.25 | 0.5 | 0.75 | 1 | Shape |
|---|---|---|---|---|---|---|---|
| ring (flat) | 0.47 | 0.49 | 0.67 | 0.87 | 0.94 | 1 | fade-out 56%, in-out 26% |
| wind | 0.82 | 0.58 | 0.69 | 0.86 | 0.94 | 1 | fade-out 52%, in-out 32% |
| crescent | 0 | 0.26 | 0.59 | 0.84 | 0.94 | 1 | fade-out 67% |
| glow | 0 | 0.11 | 0.50 | 0.75 | 0.91 | 1 | fade-out 53% |
| slash | 0 | 0 | 0 | 0.13 | 0.43 | 1 | fade-out 46%, constant 38% |
| impact flash | 0 | 0 | 0 | 0 | 0.47 | 1 | fade-out 42%, constant 42% |
| fire | 0 | 0.03 | 0.10 | 0.21 | 0.59 | 1 | fade-out 44% |
| smoke (single) | 0.76 | 0.44 | 0.58 | 0.77 | 0.90 | 1 | fade-out 53%, in-out 44% |
| smoke (flipbook) | 0.80 | 0.67 | 0.66 | 0.80 | 0.92 | 1 | fade-out 54%, in-out 28% |
| dust | 0.72 | 0.64 | 0.66 | 0.77 | 0.90 | 1 | fade-out 50%, in-out 35% |
| sparks, debris, star, lightning | 0 | 0 | 0 | 0 | 0 | 0 | constant 54-77% |

Why:
- **Rings and wind are never fully opaque.** Their minimum transparency is 0 / 0 / 0.64 for rings and
  0 / 0.36 / 0.74 for wind, and they are already at 0.67-0.69 a quarter of the way through life. They are big
  (13-14 studs), they overlap, and most are additive (section 5), so several half-transparent layers build up
  intensity where they overlap instead of one layer clipping to white. Their fade-out starts at t = 0.06: they
  begin dying almost immediately, while still expanding, which is what makes a shockwave feel like it dissipates.
- **Smoke and dust never go below about 0.3-0.5 transparency** (minimum 0.28-0.52 median). Opaque smoke hides the
  characters and the hit. It fades in over the first 10% (0.76 down to 0.44) so a puff does not pop on at full
  size zero, then fades out over the remaining 90%.
- **Impact flash and slash hold fully visible for half their life, then cut.** The flash holds at 0 until t = 0.5
  and is gone by 1. With a 0.15 s lifetime that is 4-5 fully lit frames then 4-5 frames of fade: a held impact
  frame.
- **Glow drops fast**: half gone at t = 0.25. A glow that lingers washes out everything under it.
- **Solid small things do not fade** (see Size). Lightning holds until t = 0.77 then cuts: a bolt is on or off.
- In-out is used where a sprite would otherwise pop on at a large size: wind (32%), single-frame smoke (44%),
  dust (35%), rings that start above size 0 (26%).
- Keypoint count: 2 keys 34%, 3 keys 23%, 4 keys 14%. Transparency curves are hand-drawn and simple, unlike size.

### Squash

Used by 23% overall: lines 69%, star 51%, lightning 49%, fire 43%, single-frame smoke 40%, sparks 35%; rings,
wind, crescents and slashes 1-9%.

- **Lines: squash rises from 0 to 0.8-3 over life** (end value 0 / 0.83 / 2.48, most common end value 3, max
  magnitude 0.9 / 1.65 / 3). Positive squash stretches the sprite along its length and thins it. A streak that gets
  longer and thinner as it slows looks like it is being pulled apart by speed, and it ends as a hairline instead
  of fading as a fat bar.
- **Star: extreme squash** (values to 64 in 13%, typical magnitude 0.3 / 1.4 / 6.7). A round flare texture with
  squash 3-64 becomes a needle of light: this is how the system makes the horizontal anamorphic glint without a
  dedicated texture.
- **Smoke and fire: squash ends at 0.34-0.77**, a gentle vertical stretch as the puff ages, so smoke appears to rise
  even when its velocity has been killed by Drag.
- **Lightning: negative end values (-0.45 median)**, widening the bolt as it dies.
- Sparks: start at 1 (18%) or end at 1 (22%), making short dashes out of dots.
- Flat shapes almost never use squash: a ring must stay round.

### Orientation

VelocityPerpendicular 47%, FacingCamera 32%, VelocityParallel 19%, FacingCameraWorldUp 2%.

- **VelocityPerpendicular** (rings, wind, crescents, slashes, ground marks): the sprite is a disc whose normal is
  the emission direction. This is the only way to get a particle that lies on the ground or stands as a hoop in
  front of a punch. It is why the flat half of the system exists: it gives real 3D placement without meshes.
- **FacingCamera** (glow, flash, smoke, sparks, blood): volume stuff that should look the same from any angle.
- **VelocityParallel** (lines 90%, lightning 57%, fire 49%, debris 40%, sparks 29%): the sprite stretches along its
  own motion. Used whenever direction of travel is the message.
- **FacingCameraWorldUp** appears on 14% of single-frame smoke: the puff keeps its top up, so a texture drawn with a
  flat bottom sits on the ground.

### EmissionDirection

Top 55%, Front 24%, Back 7%, Left 5%, Bottom 5%, Right 4%.

For flat sprites this decides the plane. Top (58% of flat rings): disc is horizontal, lying on the ground when the
attachment is upright. Front (25%): disc stands vertical, facing along the attachment's look direction: a hoop
around a thrust or projectile. Ground marks split Top 45% / Right 43%, which only reflects how their parts were
rotated. Rule: rotate the attachment for the placement and keep Top or Front, rather than mixing six directions.
Single-frame smoke favours Front (45%): it is thrown forward out of an impact.

### Shape, ShapeStyle, ShapeInOut, ShapePartial

Box 94%, Disc 5%, Sphere and Cylinder under 1%. Volume 99%. Outward 92%, Inward 4%, InAndOut 4%.

The emitter shape is almost never used: emitters sit on Attachments (82% of parents), which are points, so the
shape has no size. Disc appears on lightning (22%), lines (13%), debris (13%), sparks (8%): rings of streaks or
chunks thrown outward from a circle on a Part. Inward is used on slashes (15%), debris (13%), sparks (11%):
converging charge effects. InAndOut on blood (26%). `ShapePartial` differs from 1 on 6%.

### ZOffset

Non-zero on 60%; negative on 7%. Values where non-zero: 0.5 / 1.0 / 2.0. Most common: 0 (43%), 1 (13%), 2 (9%).

| Role | Non-zero | Typical |
|---|---|---|
| star | 90% | 1 / 2 / 3.4 |
| blood | 88% | 1 |
| fire, lightning | 83-84% | 1-3 (lightning most common 3) |
| impact flash | 81% | 1 / 2 / 4 |
| sparks, lines, glow | 75-78% | 1 / 2 / 3 |
| smoke | 64-68% | 0.2 / 0.7-1 / 2, negative on 11-14% |
| rings, wind, crescent | 33-41% | 1 |
| ground mark | 73% | -0.02 / 0.03 / 0.1, negative on 32% |

Why: ZOffset moves the sprite toward the camera for sorting only. The stack is ordered front to back as: stars,
flashes, sparks and lines (+2 to +3) over glow (+1.4) over smoke (+0.7) over flat shapes (0 to +1), with ground
marks nudged by 0.03-0.1 just to stop z-fighting with the floor. Small bright details must draw over smoke or
the smoke eats them. Negative ZOffset on smoke (11-16%) and aura (24%) pushes it behind the character so the
silhouette stays readable. Values above 5 are rare (sparks 8% at 5) and risk drawing through walls.

### LightEmission

| Value | Share | Meaning |
|---|---|---|
| below 0 | 12% | darkening blend (section 5) |
| 0 | 25% | plain alpha blend |
| 0 to 0.5 | 15% | mostly alpha, slight glow |
| 0.5 to 1 | 5% | |
| 1 | 42% | fully additive |

By role, share at 1: crescent 67%, wind 61%, star 58%, camera ring 57%, impact flash 55%, glow 54%, flat ring 52%,
lightning 47%, sparks 37%, lines 32%, debris 28%, slash 24%, flipbook smoke 23%, fire 21%, dust 13%, single-frame
smoke 9%, blood 3%.

Why:
- Additive (1) sprites can only brighten. Use it for everything that is light or energy: overlap adds up, edges
  disappear into the background, and dark texture areas become transparent for free.
- **Smoke and dust sit at 0.1-0.5** (49% of single-frame smoke, 45% of dust). They must be able to darken a bright
  background, or they vanish against sky and snow. A little emission (0.3 is the most common mid value) keeps them
  from looking like grey paint.
- **Blood is 0 or negative** (89%): it is a pigment, not a light.
- Debris is 0 on 37%: rocks are solid objects.
- Slash and lines have the highest share of negative values (18-19%): the dark outline version of the stroke.

### LightInfluence

1 on 86%, between 0 and 1 on 14%, never exactly 0. Lower values are concentrated in single-frame smoke (58% below
1, values 0.2 / 0.5 / 0.75), dust (41%, 0.1 / 0.35 / 0.5), debris (23%), blood (23%, 0.5), wind (21%, 0.45).

Why: LightInfluence is how much scene lighting tints the sprite. Additive layers do not care (their LightEmission
already ignores most of it), so they are left at 1. The alpha-blended layers are the ones tuned: smoke at 0.5 takes
half its shade from the environment so it sits in the scene in daylight and does not go black at night or in
caves. Fully lit smoke (1) turns into black blobs in dark maps; fully unlit (0) glows like a sticker.

### Brightness

1 on 28%, 0 on 17%, above 1 on 56%, 5 or more on 44%, 15 or more on 23%, 50 or more on 4%.

| Role | Brightness |
|---|---|
| lightning | 10 / 15 / 25 |
| impact flash, fire | 3 / 12 / 15-23 |
| sparks, star | 5 / 10 / 20-25 |
| slash, lines | 1-2 / 8-9.5 / 15 |
| glow, camera ring | 1 / 4-5 / 12-15 |
| debris | 1 / 3 / 10 |
| ring, wind, crescent, smoke, dust, blood | 1 (0.4-1 / 1 / 2-6) |

Why:
- ColorSequence values are clamped to 0-1 in this data (no emitter has a channel above 1), so **Brightness is the
  only overdrive**. A saturated red at Brightness 1 is a dull red; at 10-15 its core clips to near white with a
  saturated rim, which is the "hot" look and what the bloom post-effect picks up.
- Brightness scales with how small and how central the layer is: tiny sparks and the contact flash get 10-25, big
  rings and smoke stay at 1. If the big layers were also at 15 the whole screen would clip.
- Saturated emitters have median Brightness 10 (most common 15, 5, 1, 10); neutral white and grey ones have median
  1. White already reads as bright; colour needs the push.
- Brightness 0 (17%) is a deliberate black layer: see section 5.

### Color

Constant on 87%; 92% of sequences have just two keys. Start hue of all emitters: white 26%, grey 22%, red 20%,
blue 15%, orange 5%, black 5%, magenta 3%, purple 2%.

- **Neutral shapes, coloured light.** Rings are 67% white or grey, wind 78%, crescents 74%, smoke 56-83%, dust 69%,
  debris 50%. The saturated colour lives in sparks (7% neutral), lines (19%), glow (27%), fire, lightning and
  blood. Big neutral shapes give value contrast and work for any element; the small bright layers carry the hue.
  This also means one neutral ring texture set is reused across every ability.
- **Gradients (13%) mostly end in black**: red to black 19% of gradients, blue to black 10%, white to black 9%,
  grey to black 4%, orange to black 3%. On an additive emitter, fading the colour to black is the same as fading
  out, but the hue darkens through deep saturated tones on the way instead of going pale. Fire uses gradients
  most (31% not constant), then ground marks (25%), slashes (22%), blood (21%), lightning (20%).
- Same-hue gradients (red to red 22%, blue to blue 5%) shift toward a darker, more saturated end.
- White to colour gradients are under 1%: the white-hot core is done with Brightness, not with the gradient.
- Saturated starts: median saturation 0.8-0.9 with value 1.0. Colours are picked at full value and pushed with
  Brightness, never dimmed in the colour itself (dimming is what the dark layers are for).

### Flipbook

None 65%, 4x4 27%, 2x2 5%, 8x8 3%. Mode where used: OneShot 86%, Loop 9%, Random 4%, PingPong 1%.
`FlipbookStartRandom` 16%.

| Role | Layout | Mode | Effective fps |
|---|---|---|---|
| slash | 4x4 73% | OneShot 93% | 52 / 80 / 137 |
| lightning | 4x4 81% | OneShot 79%, Loop 16% | 34 / 69 / 100 |
| fire | 4x4 76%, 8x8 14% | OneShot 94% | 20 / 26 / 42 |
| smoke | 4x4 72%, 8x8 19% | OneShot 89% | 11 / 16 / 32 |
| ring, wind (when animated) | 4x4 | OneShot 94-98% | 26 / 53 / 92 rings, 14 / 27 / 65 wind |
| debris | 2x2 34%, 4x4 17% | OneShot 58%, Loop 22%, Random 12% | StartRandom 48% |
| blood | 4x4 35%, 2x2 20% | OneShot 58%, Random 38% | StartRandom 46% |

Why:
- **OneShot ties the animation to lifetime**, so framerate is `frames / lifetime` and never needs setting. A 16
  frame slash over 0.2 s plays at 80 fps: every rendered frame shows a new drawing, which is why slashes look
  hand-animated. Smoke at 16 fps (16 frames over 1.1 s) reads as billowing. Pick the lifetime from the fps you
  want: fast and snappy 50-100 fps, organic 12-30 fps.
- **Random and StartRandom are for variety, not animation.** Debris and blood use 2x2 or 4x4 sheets as a set of
  different chunk or droplet shapes: Random mode or OneShot with StartRandom picks a different one per particle.
  48% of debris flipbooks start random.
- 8x8 is reserved for smoke and fire, where 64 frames over 1+ s are needed for smooth motion.
- Loop is rare (9%) and mostly on continuous emitters.

### TimeScale

Not 1 on 19%. Where changed: 0.5 / 0.7 / 0.8. Most common: 0.5 (14% of changed), 0.9 (12%), 0.7 (11%), 0.75 (9%).
Smoke 29-30%, debris 26%, fire 25%, slash and lines 23%.

Why: TimeScale slows the whole simulation of one emitter: motion, curves and flipbook. Setting 0.7 stretches a
0.5 s effect to 0.71 s without touching lifetime, speed, drag or the flipbook. It is the tuning knob used after
everything else is right: "this layer should hang a bit longer". It is also how a OneShot flipbook is slowed
without changing the lifetime that other curves depend on. Blood (0.9 on 77% of changed) and ground marks (0.9 on
76%) use it as a small global nudge.

`TimeScale_Start`, `TimeScale_End` and `TimeScale_Duration` attributes exist on 55% of emitters but start equals
end on all but four, and only the newer curve-driven emit helper reads them (it tweens TimeScale from start to end
over the duration, default 0.1 s, along a bezier). The four that differ: 0.5 to 1 over 0.1 s (starts in slow
motion then releases), 0.1 to 0.4, and 1 to 0.05 over 0.067 s (freezes the particles in place right after the
burst). The freeze is the interesting one: it produces a held impact frame out of particles.

### LockedToPart and VelocityInheritance

LockedToPart 24% overall: star 51%, lightning 40%, lines 39%, dust 37%, glow 36%, slash 35%; smoke 14-18%, wind 18%.
VelocityInheritance non-zero on 3% (blood 29%, fire 18%).

Why: locked particles move with the attachment. Layers that mark "where the hit is" on a moving body (glow, star,
slash on a weapon, lightning wrapped on a limb) are locked so they do not slide off during the animation. Layers
that must be left behind in the world (smoke, wind, debris) are not. Blood and fire inherit velocity instead: the
droplets fly with the swing that threw them.

### Rate, Enabled, EmitCount, EmitDelay, EmitDuration

- `Enabled` true on 9%: fire 21%, lightning 26%, aura 18%, dust 16%. These are loops on persistent effects.
- `EmitCount` attribute (99% present): 1 / 2 / 4, 90th percentile 10.

| Role | EmitCount | p90 |
|---|---|---|
| camera ring, glow, slash, impact flash, ground mark | 1 / 1 / 2 | 3-5 |
| flat ring, wind, crescent, star | 1 / 2 / 3 | 4-8 |
| lines, lightning | 1 / 3 / 5-6 | 12-15 |
| smoke | 2 / 3-4 / 6-8 | 10-15 |
| sparks | 3 / 5 / 10 | 20 |
| debris, dust | 3-4 / 8 / 14-15 | 25 |

  Why: large shapes at 1-3 because each covers 13+ studs and overlapping more just clips to white; small particles
  at 5-15. Nothing needs 50. Median total per attachment is 14 particles and per whole effect group 59. The
  richness comes from the number of different layers, not the number of particles, and that keeps the system
  cheap: most groups put fewer than 200 particles on screen.
- `EmitDelay` attribute above 0 on 5% (0.10 / 0.17 / 0.24 s; most common 0.05, 0.2, 0.1). See
  `particle_stacks.md` for what gets delayed.
- `EmitDuration` above 0 on 10% (0.25 / 1.0 / 1.65 s): after the burst the emitter is switched on for that long at
  its `Rate` (5 / 15 / 32 per second) and then off. Used for lightning (38%), fire (19%), camera rings (18%):
  a sustained crackle or burn after the initial pop. A value of 0.01 (6% of those) is a trick to emit one extra
  frame of Rate particles.
- `Rate` only matters for those and for the 9% that stay enabled; median 15.

How the attributes are consumed (two helpers exist):

1. The older helper walks every ParticleEmitter under the instance. If `EmitDelay` is set it waits that long, then
   calls `Emit(EmitCount)`; if `EmitDuration` > 0 it also sets `Enabled = true` and schedules `Enabled = false`.
2. The newer curve-driven helper does the same and additionally tweens `TimeScale` from `TimeScale_Start` to
   `TimeScale_End`, and keeps a timer for `Lifetime.Max` scaled by TimeScale so the caller knows when the emitter
   is finished and can be cleaned up.

When run on the server the helper does not emit: it fires a remote to clients within 400 studs of the effect and
each client emits locally.

```lua
-- Generic burst helper honouring the attribute conventions above.
local function emitStack(root: Instance)
	for _, d in root:GetDescendants() do
		if not d:IsA("ParticleEmitter") then continue end
		local count = d:GetAttribute("EmitCount") or 1
		local delay = d:GetAttribute("EmitDelay") or 0
		local duration = d:GetAttribute("EmitDuration") or 0
		task.delay(delay, function()
			d:Emit(count)
			if duration > 0 then
				d.Enabled = true
				task.delay(duration, function() d.Enabled = false end)
			end
		end)
	end
end
```

Attributes that are present in the data but read by no script in the extract: `BaseEmitCount` (827),
`EmitType` (314), `UseGroundColor` / `Use_Ground_Color` / `GroundColor` (about 300), `UseCastColor` (171), `Dust`
(173), `GrassColor`, `Ground_Only`, `MaterialIgnore`. They are leftovers of authoring tools or of an older
ground-tinting system; the dispatcher tints ground dust itself by blending the emitter colour 50% toward the
floor material colour. `BaseRate` is written and read by one module that scales `Rate` by a stack counter
(rate = base x (1 + stacks / max)). `FX_ValueMultiplier`, `Light`, `Dark` and `BlackGradient` are read by the
recolour helper (see `particle_stacks.md`).

## 4. Recipes: one per role

Each is the median configuration for that role, rounded to values the data actually uses. `p` = peak size. Start
from these, then scale Size and Speed together by the effect radius (the reference ring is 13.5 studs).

### Flat shockwave ring
| Property | Value | Why |
|---|---|---|
| Texture | ring / wave, single frame | scale is the animation |
| EmitCount | 2 | two random rotations hide the texture |
| Lifetime | 0.2-0.3 | shape tier; variation so the two rings separate |
| Speed | 0.01 | gives the plane a direction without moving |
| SpreadAngle | 0 (clean ground ring) or 15 (wobble) | tilts the plane |
| Orientation / EmissionDirection | VelocityPerpendicular / Top | lies on the ground |
| Rotation / RotSpeed | -360..360 / 0 or 50-120 | hide repeats; slow drift |
| Size | 0 to 13.5, ease-out (0.1: 4.5, 0.25: 7.7, 0.5: 10.7, 1: 13.5) | burst then drift |
| Transparency | 0:0.45, 0.25:0.67, 0.5:0.87, 1:1 | never opaque; dies while expanding |
| Color | white or light grey | neutral shape |
| LightEmission / Brightness | 1 / 1 | additive, big, so not overdriven |
| ZOffset | 0 | bottom of the sort order |
| Drag / Acceleration / Squash | 0 / 0 / 0 | must stay round and still |

### Wind swirl
Same as the ring except: EmitCount 2-3; Lifetime 0.27-0.54; SpreadAngle 17; RotSpeed 200 one direction (matching
the motion); Size 0 to 14.3 ease-out with envelope; Transparency in-out 0:0.82, 0.1:0.58, 0.5:0.86, 1:1 (never
more visible than about 0.4-0.6); LightInfluence 0.45 if not additive.
Why: softer and longer than the ring; it is the air the ring pushed.

### Crescent
As wind, but SpreadAngle 23, Speed 0.1-1.7 (min 5% of max), RotSpeed 270, Transparency fade-out from 0
(0.1:0.26, 0.25:0.59, 0.5:0.84), LightEmission 1. Why: a sharper, brighter arc that sweeps.

### Slash arc
| Property | Value | Why |
|---|---|---|
| Texture | 4x4 flipbook, OneShot | 16 drawn frames |
| EmitCount | 1 | one stroke |
| Lifetime | 0.2 fixed | 80 fps playback |
| Speed / Spread | 0.01 / 0 | exact plane |
| Orientation | VelocityPerpendicular | the plane of the swing |
| Rotation / RotSpeed | fixed, authored per attack / 0 or 450 one way | must match the animation |
| Size | 3.6 to 11.7 (starts at 31% of peak) | exists on frame one |
| Transparency | 0 until 0.4, then 0.5:0.13, 0.75:0.43, 1:1 | hold then cut |
| Color | element colour, optional gradient to black | |
| LightEmission / Brightness | 1 / 9.5 (or 0 / 15) | hot core |
| ZOffset | 0.1 | just above its dark twin |
| LockedToPart | true if on the weapon | follows the swing |

### Glow
EmitCount 1; Lifetime 0.23 fixed; Speed 0; FacingCamera; Rotation 0 or random; Size 0 to 12 (0.1: 6.6, 0.5: 9.2);
Transparency 0:0, 0.1:0.11, 0.25:0.5, 0.5:0.75, 1:1; element colour; LightEmission 1; Brightness 5; ZOffset 1.4;
LockedToPart on moving bodies. Why: a fast soft bloom of colour under everything else.

### Impact flash
EmitCount 1; Lifetime 0.15 fixed; Speed 0; FacingCamera; Rotation -360..360; Size 0 to 12.2 reaching 50% at t = 0.1;
Transparency 0 until 0.5, 0.75:0.47, 1:1; element colour or white; LightEmission 1; Brightness 12-15; ZOffset 2.
Why: 4-5 fully lit frames at the contact point: the impact frame.

### Star / glint
EmitCount 1-2; Lifetime 0.23 fixed; Speed 0; FacingCamera; Rotation 0 or 45; RotSpeed 0 or 330; Size hump
0:0, 0.2:9.9, 1:0; Transparency 0 constant; Squash 0 to 1.4 (up to 6+ for a needle); white or pale element colour;
LightEmission 1; Brightness 10; ZOffset 2; LockedToPart true. Why: the sharpest, brightest, shortest layer; it
shrinks instead of fading so it stays crisp.

### Speed lines
| Property | Value | Why |
|---|---|---|
| EmitCount | 3 (up to 15) | |
| Lifetime | 0.12-0.25 | flash tier |
| Speed | 26-60 (to 150 for long throws) | |
| Drag | 8.7 | stops inside its life: 60 / (8.7 x 0.69) = 10 studs |
| SpreadAngle | 25 (jet) or 360 (burst) | |
| Orientation | VelocityParallel | stretch along travel |
| Rotation | 90 or -90 fixed | align the texture with travel |
| Size | 0, 0.12:5.7, 1:2.8 with envelope | pop then thin |
| Squash | 0 to 1.65-3 | longer and thinner as it slows |
| Transparency | 0 until 0.75, 1:0.2-1 | solid streak |
| Color | element colour | carries the hue |
| LightEmission / Brightness | 1 / 8 | |
| ZOffset | 2 | over smoke |

### Sparks
EmitCount 5; Lifetime 0.4-0.9; Speed 16-60; Drag 6; SpreadAngle 110 or 360; Acceleration (0, -15, 0) for embers or
(0, 28, 0) for magic motes; FacingCamera; Rotation -360..360; RotSpeed -190..190; Size 0, 0.2:1.6, 1:0 with
envelope; Transparency 0 constant; element colour at full saturation; LightEmission 1; Brightness 10; ZOffset 2.
Travel about 11 studs.

### Debris
EmitCount 8; Lifetime 0.33-1.0; Speed 23-74; Drag 5.5; SpreadAngle 100 (X wider than Y for a floor fan);
Acceleration (0, -39, 0); FacingCamera or VelocityParallel; Rotation -360..360; RotSpeed -70..70; flipbook 2x2
with StartRandom (or Random mode); Size 0, 0.2:0.9, 1:0 with envelope; Transparency 0 constant; grey (or floor
colour); LightEmission 0; LightInfluence 0.35-1; Brightness 1-3; ZOffset 0.1-1; TimeScale 0.8. Travel about 18
studs. Why: solid, lit by the scene, small, numerous, falls.

### Smoke puff (flipbook)
| Property | Value | Why |
|---|---|---|
| Texture | 4x4 OneShot (8x8 for long lives) | 16 frames / 1.1 s = 15 fps billow |
| EmitCount | 4 | |
| Lifetime | 0.5-1.13 | residue tier |
| Speed | 17-52 | |
| Drag | 5.2 | 52 / (5.2 x 0.69) = 14 studs then hangs |
| SpreadAngle | 180 or 360; X wide, Y narrow for ground | |
| Acceleration | 0, or (0, -14, 0) settle, or (0, 14, 0) hot | |
| Rotation / RotSpeed | -360..360 / -23..23 | |
| Size | 0 to 9.4 ease-out (0.1: 4, 0.25: 6.2, 0.5: 8.1), envelope | |
| Transparency | 0:0.8, 0.1:0.67, 0.25:0.66, 0.5:0.8, 1:1 | never below about 0.4 |
| Color | grey #7e7e7e-#a7a7a7 | |
| LightEmission | 0-0.3 | must be able to darken |
| LightInfluence | 0.7 | takes scene light |
| Brightness | 1 | |
| ZOffset | 1 (or -1 behind the character) | |
| TimeScale | 0.75 | hang longer |

### Soft smoke (single frame)
As above but: EmitCount 3; Lifetime 0.5-1.23; Speed 18-47; Drag 5; Acceleration (0, -16, 0) on half; Size to 6.4;
Transparency 0:0.76, 0.1:0.44, 0.25:0.58, 0.5:0.77, 1:1; Squash 0 to 0.34; LightEmission 0.3; LightInfluence 0.5;
EmissionDirection Front; RotSpeed -27..27.

### Ground dust
EmitCount 8-15; Lifetime 0.58-1.15; Speed 12-40; Drag 6; SpreadAngle 180 with X much wider than Y; Acceleration
(0, -9, 0); Size 0 to 5.2 ease-out; Transparency 0:0.72, 0.1:0.64, 0.5:0.77, 1:1; grey blended 50% toward the
floor colour; LightEmission 0.3; LightInfluence 0.35; Brightness 1; ZOffset 1. Smaller and more numerous than
smoke: it is the grain around the base.

### Fire
4x4 OneShot; EmitCount 4; Lifetime 0.34-0.68 (24-47 fps); Speed 8-25; Drag 4; SpreadAngle 11-32; Acceleration
(0, 7, 0) on rising flames; VelocityParallel with Rotation -90 or 90, or FacingCamera with random rotation;
Size 0 to 6.5 ease-out; Squash 0 to 0.77; Transparency 0:0, 0.25:0.1, 0.5:0.21, 0.75:0.59, 1:1; Color orange-red
#ff4e18 to black; LightEmission 0.3-1; Brightness 12; ZOffset 1-2; VelocityInheritance on moving sources.

### Lightning
4x4 OneShot; EmitCount 3; Lifetime 0.12-0.22 (70 fps); Speed 0.4; Drag 10; SpreadAngle 360; VelocityParallel;
Shape Disc on a Part for a ring of bolts; Rotation -360..360; RotSpeed 0; Size constant 8.8; Squash 0 to -0.45;
Transparency 0 until 0.77, then 1; element colour; LightEmission 1; Brightness 15-25; ZOffset 3; LockedToPart
when on a body; optional EmitDuration 0.2-0.7 with Rate 15 for a crackle.

### Blood / droplets
2x2 or 4x4 with Random mode or StartRandom; EmitCount 2-5; Lifetime 0.23-0.54; Speed 5-17; Drag 2.9; SpreadAngle
35; Acceleration (0, -23, 0); FacingCamera; Rotation -360..360; Size 0 to 2.1; Transparency linear 0 to 1; dark
red #ff3930 over a #3a0c0c twin; LightEmission 0; LightInfluence 0.5-1; Brightness 1-2; ZOffset 1; TimeScale 0.9;
VelocityInheritance on swings. Low Drag and real gravity: liquid keeps moving.

### Ground mark
4x4 OneShot or single; EmitCount 1; Lifetime 0.26 (flash) or 1+ (scorch); Speed 0.01; SpreadAngle 0;
VelocityPerpendicular; EmissionDirection Top; Size 5.3 to 15.4; Transparency 0:0.5, 0.5:0.67, 1:1; Color white to
black gradient; LightEmission 0-0.5; Brightness 5; ZOffset 0.03-0.1.

### Dark twin (any role)
Duplicate the bright emitter in the same parent: same texture, same size (ratio 1.0, quartiles 0.86-1.15), same
lifetime (1.0, 0.82-1.2), same EmitCount, same delay, same ZOffset. Then either set Brightness 0 with
LightEmission 0, or LightEmission -1 with Brightness 10-25 and the element colour. See section 5.

## 5. Dark layers (21% of all emitters)

Three mechanisms, which overlap:

| Mechanism | Share of dark emitters | Typical settings |
|---|---|---|
| LightEmission below 0 | 60% | -1 (38%), -2 (11%), -0.5 (10%), -0.1 (10%); Brightness 1 / 10 / 25; colour red 34%, blue 17%, neutral 28% |
| Brightness 0 | 31% | LightEmission 0 (51%); colour left white or grey (64%) |
| Black colour (#000 to value 0.12) | 23% | |

- **Brightness 0** multiplies the colour to black whatever the Color is: the quickest way to make a black copy of a
  layer without touching its ColorSequence, which is why those emitters still carry white.
- **Negative LightEmission** is outside the documented 0-1 range. At 1 a sprite only adds light; below 0 it removes
  more background than plain alpha blending does, so soft edges darken what is behind them while a high Brightness
  (10-25) keeps the opaque core saturated. The result is a coloured stroke with a dark halo: built-in outline
  (inferred from the settings; rendering was not tested here). Most used on blood (34%), lightning (27%), fire
  (22%), sparks, debris, lines and impact flash (19-20%), slashes (18%).
- **Why dark at all.** 42% of emitters are additive and additive light disappears on bright backgrounds: sky, snow,
  white floors, other effects. A dark layer underneath guarantees contrast everywhere and gives the effect a
  graphic, inked look. 80% of groups with 4+ emitters contain at least one dark layer; in those the dark share is
  12% / 20% / 32% of the emitters.
- Roles of dark emitters: ring 28%, lines 15%, smoke 9%, sparks 9%, wind 7%, glow 5%.
- 17% of dark emitters are exact twins (same parent, same texture as a bright emitter). The rest are dark layers in
  their own right with their own texture.

## 6. Rules

1. Fire bursts with `Emit(EmitCount)`; keep `Enabled` false. Loops are for persistent states only (9%).
2. One emitter, one job. Reach richness with 5-18 layers, not with particle count. Budget about 14 particles per
   attachment and 60 per effect.
3. Lifetimes: flash 0.1-0.25 s, shapes 0.3-0.55 s, residue 0.9-1.2 s. Residue lives about 3x the shapes.
4. Every moving particle gets Drag 5 (range 3-9). Launch speed = desired radius x 0.69 x Drag.
5. Flat sprites: `VelocityPerpendicular`, Speed 0.01, direction Top or Front, plane chosen by rotating the
   attachment, SpreadAngle 0 for a clean plane, 15-25 for wobble, 360 for a sphere of discs.
6. Grow from 0 with an ease-out size curve (33% at t = 0.1, 80% at t = 0.5) and end at peak size; let transparency
   end the particle. Exception: small solid particles (sparks, debris, stars, lines) keep transparency 0 and
   shrink to 0.
7. Large shapes are never fully opaque (start 0.45-0.8) and are neutral white or grey. Colour goes on the small
   bright layers.
8. Size ladder relative to the main ring: glow 1.0, smoke 0.45, lines 0.4, sparks 0.16, debris 0.04.
9. Additive (LightEmission 1) for light and energy. 0-0.3 with LightInfluence 0.35-0.7 for smoke, dust and debris.
   0 or negative for blood.
10. Overdrive with Brightness, not colour: 10-25 on sparks, flash, lightning; 5 on glow; 1 on rings and smoke.
11. Sort with ZOffset: flat 0, smoke 1, glow 1.4, lines/sparks/flash/star 2, lightning 3.
12. Lines: `VelocityParallel`, Rotation locked at 90 or -90, Squash rising to 1.6-3, Drag 9-15.
13. Flipbooks play OneShot; choose lifetime to set fps (slash 80, lightning 70, fire 26, smoke 16). Use Random or
    StartRandom only for sheets of variants (debris, droplets).
14. Give every multi-particle emitter a lifetime range (min about 0.4 x max), a speed range (min about 0.3 x max)
    and a size envelope. Give one-off layers fixed lifetime.
15. Add a dark layer to any effect that must read on bright backgrounds: Brightness 0 twin, or LightEmission -1
    with Brightness 10-25.
16. Tune hang time with TimeScale 0.5-0.9 last, instead of reworking lifetime and curves.
17. Lock to the part what marks a moving body (glow, star, slash, lightning); leave smoke, wind and debris in the
    world.
18. Spin flat wind and crescents 200-600 deg/s in one direction; spin smoke at 15-27 deg/s either way.

## 7. Anti-patterns

- **Speed exactly 0 on a velocity-oriented sprite.** Facing becomes undefined. Use 0.01.
- **Linear 2-key size growth on rings.** Reads as inflation. Only 17% of emitters use 2 keys and they are the
  glows and slashes.
- **Fading small bright particles.** Sparks that fade go grey; shrink them.
- **Shrinking smoke or rings to 0.** Looks like suction. 79% end at peak size.
- **Opaque smoke** (transparency below 0.3): hides the fight.
- **Additive smoke** (LightEmission 1 on a grey cloud): invisible in daylight, glows at night. Only 9% of
  single-frame smoke does this.
- **Random rotation on velocity-aligned streaks.** Streaks turn sideways.
- **Colour in the big shapes and white in the details.** Inverts the value structure; the effect loses its hue as
  soon as the sparks die.
- **High EmitCount as a substitute for layers.** The 90th percentile is 10. Emitters above 50 are outliers.
- **Brightness 15+ on rings and smoke.** Clips the whole frame; these sit at 1.
- **Extreme outlier values present in the data and not to be copied:** Speed up to 15,305, Size up to 2,687,
  Brightness up to 1,500, RotSpeed up to 111,215, SpreadAngle 720-3,690 (same as 360), LightEmission 40,
  Transparency below 0 or above 1, negative Size. These are slips or exporter artefacts.
- **Legacy modules** (names containing OLD, 85 emitters in 2 modules): fewer layers, no dark layer structure
  (7% dark against 19% in the reworked version of the same ability), more enabled-by-default emitters. The rework
  added the dark twins and the delay staggering.
- **Leaving `Enabled = true` on burst emitters.** They emit at Rate from the moment the effect is cloned, before
  the script fires them.
- **Dead attributes.** `BaseEmitCount`, `EmitType`, `UseGroundColor`, `UseCastColor`, `Dust` do nothing; do not rely
  on them.

## Gaps

- Textures were not viewed. Roles for 25% of emitters rest on kinematics alone; texture-level role guesses are in
  `catalog/texture_usage.tsv` with a confidence note.
- Negative LightEmission and Brightness 0 were not rendered; the described look is inferred from the blend maths
  and from how consistently they are paired with bright twins.
- Many modules set emitter properties from script at runtime (speed multipliers, recolouring, EmitCount passed as
  an argument). Those overrides are not in these numbers; the instance data is the authored default.
- `VelocityPerpendicular` facing for Speed = 0 was not tested in the engine; the claim rests on 0% of flat rings
  using exactly 0 while 77% use a value at or below 1.
- The easing function behind the 11-12 key size curves is not recoverable from the samples; it is close to a
  cubic ease-out.
- ParticleEmitters under `ReplicatedStorage.SharedAssets` (2,291) are only covered by the texture table, not by
  these distributions.
