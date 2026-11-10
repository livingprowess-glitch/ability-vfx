# Group D: small modules

Compact breakdowns of the group D effect modules too small for their own file (under ~60 script lines and ~40 instances, or thin wrappers around a dispatcher effect). Each section: what the player sees and category, timeline, values, technique, rule. Module paths are `ReplicatedStorage.SharedModules.ClientEffects.EffectModules.<Name>`.

Modules: BlacksmithHit, BlockFX, DimensionalScreen2, DropKick, Dragonlash, HakudaSwingEffect, MedallionSummon, MenosM1, ReishiGunShot, RifleM1, WispTrack.

## BlacksmithHit

**What / category**: anvil strike on an NPC or prop: a hammer-on-anvil hit with sparks and a short light pulse.
Category: environment (ambient prop loop). 35 lines, 1 instance (the sound).

**Fire(ctx, model)**: receives a model directly (not a table). Returns unless the model has a `BlacksmithProp` child.

| t (s) | what | values |
|---|---|---|
| 0 | Sound `AnvilHit` on the model's HumanoidRootPart | snd 9125361557, Volume 1, RollOffMaxDistance 300 |
| 0 | Emit every emitter under `BlacksmithProp` (EmitCount attributes) | emitters live on the prop, not in this module |
| 0 | Tween `BlacksmithProp.DeflectParticles.Light` | Brightness -> 1, Range -> 8 over 0.1 s (Sine InOut, Heartbeat-stepped tween helper) |
| 0.1 | Tween the same light back | Brightness -> 0, Range -> 0 over 0.125 s |

Total 0.225 s of light; sparks last as long as the prop's emitters.

**Technique**: the effect assets stay on the world prop; the module only triggers them. Light pulse as two tweens:
fast rise (0.1 s), slightly slower fall (0.125 s), range 8 studs so it lights the anvil and the smith only. Brightness
1 is low on purpose: an ambient loop must not flash like a combat hit (inferred).

**Rule**: for repeating ambient props, keep emitters and lights on the prop, fire them from a tiny module, pulse the
light with a 0.1 s up / 0.125 s down pair, Range under 10, Brightness about 1, and set a 3D roll-off (300 studs).

**Gaps**: the `BlacksmithProp` model and its emitters are not under this module and were not found in the
extract under that name, so particle values are unknown.

## BlockFX

**What / category**: weapon block / parry spark at the contact point; two tiers by posture damage. Category:
hit-react. 56 lines, no own instances; templates in `ReplicatedStorage.SharedAssets` (`BlockParticles`,
`BlockParticlesBig`, both 0.1 stud invisible parts with one attachment and a PointLight).

**Fire(ctx, {Position, PostureDamage, Color?})**: `big = PostureDamage >= 35`.

| t | small block (< 35) | big block (>= 35) |
|---|---|---|
| 0 | clone `BlockParticles`, light zeroed (Range 0, Brightness 0), placed at Position, destroy at 3 s | clone `BlockParticlesBig`, same |
| 0 | random of 3 metal block sounds: snd 4840035902 / 4840036224 / 4840037084, Volume 0.65 | `HighPostureHit` snd 8591143313, Volume 0.165, RollOffMin 100, RollOffMax 1000 (heard across the map) |
| 0 | no shake | shake Intensity 40, 0.3 s, Range 70 + `PhysicsSparks` at the position |
| 0 | if Color given: every emitter's Color set to that single colour | same |
| 0 | emit all | emit all |

Particle values (all orange-red `#ff1d08`-`#ff4b0f`, LightEmission 1, Brightness 6-10):

| emitter | tex | small N | big N | life | size | notes |
|---|---|---|---|---|---|---|
| Hit2 | 1021559161 | 3 | 10 | 0.2 | 0 -> 6.1 | core flash, transparency 0 -> 1 |
| Sparks | 134531274 | 15 | 15 | 0.5 | 0.19 -> 0 | speed 10-17, gravity -50, LightEmission 10 |
| Circle | 7216847656 | 2 | 2 | 0.15 | 0 -> 3.9 (small) / 5.0 (big) | RotSpeed 1200 |
| Deflect | 7216848307 (big) | streaks | streaks | 0.15-0.5 | 0.15 (small) / 5.0 (big) -> 0 | speed 20-60, drag 5, VelocityParallel, Squash 2.5 |
| Shockwave | 17110338511 | 1 | - | 0.15 | 0 -> 4.1 | small only |
| DeflectSmall, Bits, CircleBig, CirclesWhite x2, Wind3 | 7216848307, 7216855914, 9372531580, wind flipbook | - | 12 bits, 2-4 rings | 0.2-1.25 | rings 6.4-10, wind to 15 | big only; Wind3 is a cream smoke puff lasting up to 1.25 s |

The PointLight (`#ffb685`, big Range 14) is zeroed by the script and never turned on: dead asset.

**Technique**: tier the same hit by a gameplay number (posture damage 35): the big tier swaps the template (more
layers, bigger rings), swaps a cheap random metal clink for a single loud far-carrying sound, and adds shake and
physics sparks. Optional recolour per weapon/element by overwriting emitter colours.

**Rule**: two tiers of block feedback, chosen by a damage threshold: small = 3 core flashes + 15 sparks + 2 rings,
random 1-of-3 clink, no shake; big = 10 core flashes, extra rings to 10 studs, smoke puff, shake 40 / 0.3 s / 70,
loud sound with 100 stud minimum roll-off. Random-pick small sounds to avoid repetition.

**Anti-patterns**: overwriting gradients with a flat colour (`ColorSequence.new(color)`) loses any colour ramp;
a light template that is zeroed and never used.

## DimensionalScreen2

**What / category**: a repeated cyan screen flash (screen effect). No instances; 26-line wrapper around a dispatcher
effect.

**Params**: `Repeats` (count), `DelayBetween` (seconds).

**Timeline**: loop `Repeats` times: fire the dispatcher's dimensional screen effect with sub-type `CorrectionGlow`,
then wait `DelayBetween`. Total = Repeats x DelayBetween.

**What one pulse does** (dispatcher): creates a ColorCorrectionEffect on the camera with TintColor (0, 170, 255) cyan
(no colour is passed by this wrapper, so always cyan), tweens over **0.075 s** to Brightness 2, Contrast **-5**,
Saturation -2, then over **0.1 s** back to 0, 0, 0; destroyed at 0.3 s. So each pulse is a 0.175 s washed-out,
desaturated, cyan-tinted blink. Contrast -5 flattens the image almost to a flat tint for about 4 frames: it reads as
a dimension tear or teleport flicker rather than a light flash.

**Technique**: a tiny effect module that only sequences another registered effect, so a "glitch" rhythm can be
requested from the server with two numbers.

**Rule**: for teleport / rift flickers use very short (0.05-0.1 s in, 0.1 s out) colour-correction pulses with negative
contrast and saturation and a tint, repeated at a set interval; never hold them (camera comfort).
Flaw: no guard on Repeats or DelayBetween, and the yielding loop blocks the caller's thread if it was not spawned.

## DropKick

**What / category**: kick impact burst (hit-react / melee impact). A dust, wind and shock burst 6.25 studs in front of a
given CFrame, with four decal-mesh shapes that pop open. No sound, no shake, no light.

**Params**: the second argument is a **CFrame** (the kicker's or hit CFrame), not a table.

**Timeline** (s after Fire):

| t | what | values |
|---|---|---|
| 0 | clone placed at CFrame * (0, 0, -6.25); particles under `HitEffect` burst | |
| 0 | 4 decal-mesh layers grow from scale 0 to their authored scale, Quad Out | parts named `Start`: 0.35 s; others (`End`, `Start2`): 0.5 s |
| 0 | their decals fade to 1 (dispatcher tween, default easing) | `Start`: 0.3 s; others: 0.64 s |
| 0.08 | black streak flash gone | |
| 0.2-0.3 | shock and wind cores gone | |
| 1.5 | lingering forward shock rings gone | |
| 3 | clone destroyed | |

**Mesh layers** (all invisible parts with SpecialMesh + Decal, spread along about 15 studs of the kick line):
mesh 8501563708 (plane) + decal 125292877384397; mesh 18739246604 Neon + decal 132618291249051 #c3c3c3 (tall
24-stud spike rotated 90 degrees: the kick line); mesh 7628060784 + decal 107730493714449 at 0.5 transparency (cone);
mesh 8501563708 + decal 10269759573 at 0.6. Each grows from nothing in place (no Start to End travel): a scale pop,
and the decal fades slightly slower than the shape grows for the long layers (0.5 s grow, 0.64 s fade) but faster
for the short ones (0.35 s grow, 0.3 s fade, so they vanish while still growing: a snap).

**Particles** (`HitEffect`, all burst by EmitCount):

| role | emitter | tex | N | life | speed / drag | size | look |
|---|---|---|---|---|---|---|---|
| Shock | `Shockwave` | 17604029439 | 3 | 0.18 | 10, spread 360 | 0 > 13.7 | flat, Brightness 6, transparency 0.96 > 1 |
| Black streaks | `Flasher` | 4704486269 | 3 | 0.08 (TimeScale 0.7) | **180** | 5 > 0 | black, disc shape, VelocityParallel: dark speed lines on the impact frame |
| Wind cores | `Wind3`, `Wind1`, `Wind360` | 14329791140, 10859315454 | 6, 6, 3 | 0.1-1 | 1.5-7 / 6 | 0 > 7.5-15 | cream #fff4db and white, LE 1; transparency 0 > 0.86 in 3% of life: a one-frame bright pop then a faint tail |
| Forward wind | `Wind1`, `Wind3` (ShootFwd) | same | 5, 3 | 0.55-1.6 | **20-75** / 5, spread 5 | 0 > 10-13 | the kick direction carried forward |
| Lingering rings | `ShockwaveLinger_1/2` | 18232148440, 18232168878 | 4 each | 1-1.5 | 15-40 / 5 | 0 > 10.9 | transparency 0.94 > 1, ZOffset 1.3, RotSpeed 5 and 50 |
| Dust | `DustUp` | 6741906057 | 10 | 0.7-1.1 | 0-50 / 6, accel (0,0,-10) | 0 > 5 | grey, 3 studs below the hit point |
| Bits | `Bits` | 15740276373 (2x2 random) | 10 | 0.4-0.6 | 0-80 / 6 | 0.25 | debris, LE -1 |

**Technique**: mesh tweens are not run locally; the module builds a list of tween descriptors (object, duration,
easing, goal) and hands them to the dispatcher in one call, so tweening is centralised. Scale-from-zero is done by
caching the authored scale, zeroing it, and tweening back.

**Rule**: for a quick melee impact, pop decal meshes from scale 0 in 0.35-0.5 s with Quad Out, fade the short ones
faster than they grow (snap) and the long ones slightly slower (linger); add 3 black speed streaks at 180 studs/s for
0.08 s and a forward-only wind stream (spread 5 degrees) to show direction.
Flaws: two children named `Start` (relies on name for duration choice, fragile); no sound, shake or culling; cleanup 3 s
for a 1.6 s effect.

## Dragonlash

**What / category.** A whip-like strike flash placed 9 studs in front of a given CFrame: three decal-textured
meshes pop from zero scale while their decals fade, over a small stack of pale wind rings and shock discs.
Category: slash / hit-react (one-shot, no camera work, no sound). Script 66 lines, 32 instances.
`Fire(ctx, originCFrame)`: the only argument is a CFrame (no character), so the effect is fully world-anchored.

**Mini timeline (s from Fire).**

| t | What | Values |
|---|---|---|
| 0 | Clone `MeshEffects` model, pivot to origin * (0, 0, -9), parent to the debris folder | 3 s lifetime (engine Debris service) |
| 0 | Each mesh: remember authored SpecialMesh Scale, set Scale to (0,0,0), tween back | mesh named `Start`: 0.35 s; the other two: 0.5 s; Quad Out |
| 0 | Each mesh decal Transparency -> 1 | `Start`: 0.3 s; others: 0.64 s; Sine InOut (tween default) |
| 0 | Burst `HitEffect` (13 emitters) | EmitCount 1-7, all EmitDelay 0 |
| 0 -> 0.3 | PointLight Brightness 0.3 -> 0, Range 11 -> 0 | 0.3 s |
| ~0.64 | Last mesh decal gone; longest particle (Wind1) up to 1.0 s | |
| 3 | Destroy | |

Total visible: about 0.65 s (faint wind to 1 s).

**Meshes (all three parts invisible, Transparency 1; only the Decal draws on the SpecialMesh).** They are three
independent layers, not a Start/End pair, despite the names.

| Part | Mesh id | Decal tex | Part size | Final mesh Scale | Rotation (deg) | Scale time / fade time |
|---|---|---|---|---|---|---|
| Start | 18739246604 | 132618291249051 (ZIndex 2) | 2.3 x 9.8 x 2.3 | (0.003, 0.014, 0.003) | (12.3, 59.1, -70.4) | 0.35 / 0.30 |
| Start2 | 7628060784 | 107730493714449 (starts at 0.5 transparency) | 4.8 x 9.7 x 4.8 | (1.73, 9.69, 1.73) | (43.9, -143.4, 62.9) | 0.5 / 0.64 |
| End | 8501563708 | 125292877384397 (Top face) | 4.4 x 4.7 x 4.8 | (0.19, 0.16, 0.15) | (12.3, 59.1, 19.6) | 0.5 / 0.64 |

Why: the long thin mesh (`Start`, 9.8 studs on its long axis, rolled -70 degrees so it lies diagonally across the
view) is the lash itself and finishes first (0.35 s); the two wider meshes are the wake and outlive it (0.5 s
grow, 0.64 s fade), so the eye gets a fast line then a slower bloom. Growing scale from 0 with Quad Out puts most
of the growth in the first third of the tween: the mesh looks like it snaps out and then drifts. The fade on the
lash (0.3 s) is shorter than its growth (0.35 s), so it is already invisible when it reaches full size: the
viewer never sees the final, static pose. The 90-degree roll difference between `Start` and `End` (same pitch
and yaw) makes a cross of two planes, which hides the flatness of each.

**Particles (`HitEffect`, 0.4-stud part 1.4 studs ahead and 1.7 up from the model base).** All
`VelocityPerpendicular` discs facing along the strike unless noted, LightEmission 1, Speed under 6.

| Role | Emitter | Texture | EmitCount | Lifetime | Size | Notes |
|---|---|---|---|---|---|---|
| wind swirls | Wind3, Wind1 | 14329791140 (4x4), 10859315454 | 6, 6 | 0.2-0.3, 0.4-1 | 0 -> 3.1, 0 -> 6.1 | transparency jumps 0 -> 0.86 in the first 3 % then fades: a one-frame solid flash, then ghost |
| dark wind | Wind360 | 10859315454 | 3 | 0.1-0.15 | 0 -> 4.1 | #00aaff, Brightness 0, no LightEmission: non-additive contrast layer |
| shock rings | Shockwave x2, MainWave, WaveBig, Circle | 17604029439, 17820043242, 17771408658, 7216856402 | 3, 3, 1, 1, 2 | 0.18-0.37 | 0 -> 4.8-9.1 | Brightness 6-10 but transparency 0.93-0.98: bright yet thin |
| squashed shock | Shockwaves x2, Shockwave2 | 12923251942, 12043778355 | 2, 2, 6 | 0.1-0.2 | 0 -> 2.3-6 | Squash 0.19 / -0.25, flipbook 32 fps |
| centre puff | Middle1 | 8214517543 | 2 | 0.2 | 0.13 -> 4.2 | Drag 25, ZOffset 2 |
| speed lines | Lines | 7216853032 | 7 | 0.07-0.12 | 0.48 | VelocityParallel, Squash 4 (long needles), Speed 9-36, SpreadAngle 3, #ffff7f, Disc shape |

**Light.** PointLight Range 11, Brightness 0.3 fading to 0 in 0.3 s: a faint local kiss of light, not a flash.

**Technique.** Zero-then-restore: the script reads each mesh's authored scale, zeroes it, and tweens back, so the
artist authors the final pose and the code derives the start. All tweens are collected in one table and sent to
the dispatcher in a single batch call. Timing is chosen by part name (`Start` gets the fast pair).

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Pop a decal-on-mesh layer: grow from zero to its authored scale while the decal fades out.
local function popDecalMesh(part: BasePart, growTime: number, fadeTime: number)
	local mesh = part:FindFirstChildOfClass("SpecialMesh")
	local decal = part:FindFirstChildOfClass("Decal")
	if not mesh or not decal then
		return
	end
	local fullScale = mesh.Scale
	mesh.Scale = Vector3.zero
	TweenService:Create(mesh, TweenInfo.new(growTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Scale = fullScale }):Play()
	TweenService:Create(decal, TweenInfo.new(fadeTime, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
		{ Transparency = 1 }):Play()
end
```

**Flaws.** No sound, no shake, no distance cull; uses the engine Debris service where the rest of the codebase
uses its own helper; mesh parts named Start/End/Start2 look like a mesh-emit pair but are not; an unused
RaycastParams is built at load; `Glow` attachment is empty.

**Rules.** (1) Author the final mesh pose and let code derive the zero start. (2) Make the fade shorter than or
equal to the growth on the leading layer so the static end pose is never seen; let wake layers fade 25-30 %
longer than they grow. (3) Cross two decal planes 90 degrees apart to hide flatness. (4) Stagger by duration
(0.35 vs 0.5 s), not by delay, when layers must start on the same frame.

## HakudaSwingEffect
**What / category**: a faint air puff in front of the fist on an unarmed swing. Hit-react / swing accent (melee).
**Timeline**: t0 `PunchEffect` part cloned 3 studs in front of the root (`RootPart` param), held there by a Weld (C0 = 0, 0, -3), all emitters burst. t0.5 weld destroyed, part anchored where it is (the puff stops following the body so lingering particles do not slide with the next step). t2 destroyed.
**Values** (attachment at part centre, all LockedToPart, ZOffset 1-2):
| name | tex | n | life | size | alpha | notes |
|---|---|---|---|---|---|---|
| Dust | 7216851225 | 4 | 0.3 | 0 -> 4.5 (most growth in the first 12 %) | 0.99 -> 1 | speed 20 backward, spread 50, Brightness 6 |
| Circle | 18281246664 | 1 | 0.1 | 0 -> 3.8 | 0.97 -> 1 | flat, Brightness 6 |
| ring | 991687067 | 1 | 0.2 | 1.1 -> 8.7 | 0.93 -> 1 | flat |
All three layers are 93-99 % transparent: it is an air distortion hint, not a flash. Total visible ~0.3 s.
**Technique**: Weld-follow for the active frames, then un-weld and anchor. No sound, no shake.
**Rule**: For high-frequency swings keep the accent nearly invisible (alpha 0.93-0.99) and under 0.3 s; detach from the body after ~0.5 s so residue stays in world space.
**Flaw**: Brightness 6 on 99 % transparent sprites is wasted; the effect may be invisible on bright maps.

## MedallionSummon
**What / category**: the spirit weapon materialises in the hand with a small blue burst of rays, specks and rings; an "evolved" variant adds a bigger lightning/shockwave burst and a delayed spark crackle. Aura/transform (weapon summon).
**Params**: `Character`, `ToParent` (the part the weapon appears on), `SizeMultiplier`, `EvolvedWeapon` (bool).
**Timeline**: t0 equip sound on `ToParent` (201858045, authored speed 1.5, volume 0.65; the evolved path forces speed 1.3, a lower, heavier variant). t0 every child of the template (`MedallionSummon` or `MedallionSummonEvolved` from the shared assets) is cloned into `ToParent`, recoloured to the player colour, emitted; each clone removed at 3 s. Evolved only: t0.25 sparks sound 9116278356 on the same part if it still exists.
**Values**: base template = 3 attachments + 3 loose emitters, 25 emitters, ~110 particles; evolved adds a `Summoning` attachment with 19 more emitters (~30 particles). Sizes are weapon scale, 0.5-3.7 studs at multiplier 1. Key layers: `Specs` tex 8030760338 x 5 + 20 (life 0.35-0.55, speed 8-12, Brightness 10); `Rays` tex 136655763414544 x 7 at speed 188-438 (life 0.2-0.5, a radial burst); `Star` tex 13853120945 x 2 at Brightness 25; dark-core layers `Impact` tex 120642051941385 / 85814758142614 with LightEmission -2 and Brightness 15-55; evolved `Impact2` tex 5755091589 Brightness 77, `Wave` tex 124073863770655 Brightness 55, 0.05-0.1 s flashes. Colours 0055ff-4fa1ff before recolour.
**Technique**: template-children-into-target: the effect is authored as attachments on a dummy part, and the attachments are re-parented to whatever part the weapon is on, so offsets stay relative to the weapon. Variant selection by swapping the template and adding a delayed second sound.
**Rule**: Author summon bursts as attachments, clone them into the weapon part, and pick variants by template, not by code branches per emitter.
**Flaws**: the size multiplier is only applied to children that are themselves emitters (3 loose ones); emitters inside the attachments (the other 22, or 41 evolved) are never scaled, so `SizeMultiplier` barely works. No null check on `ToParent` for the base sound. Debris per clone instead of one container.

## MenosM1
**What / category**: a giant creature's basic attack lands on the ground off to one side: a thick dust explosion, sparks, a 40 stud ring and rubble, a heavy wide shake and a sound audible across the map. Slam / AoE (boss M1).
**Params**: `Position` (attack point), `RootCFrame` (boss root), `CurrentAttack` (combo index).
**Timeline (all t0)**: sound 187137517 at `Position` (volume 0.7, RollOffMin 200, RollOffMax 2000 studs); shake Duration 0.3, Intensity 30, Range 400 (magnitude 1.5); impact point = root CFrame offset (+12 studs right if CurrentAttack is 1, else -12 left; 17 studs forward), flattened to `Position.Y`, raycast 50 studs down; if it hits: dispatcher GroundSmash (which only spawns 6 rubble bits) and `MenosEffect` placed 0.1 studs above the hit, emitted, removed at 6 s.
**Values** (`MenosEffect`, all LockedToPart):
| name | tex | n | life | speed | size | notes |
|---|---|---|---|---|---|---|
| DustUp | 6741906057 | 25 | 1-2 | 60-200, drag 6, gravity -30 | 20 -> 17.5 | grey aaaaaa, spread 90, alpha 0.55 peak |
| BitsLast | 7216848307 | 16 | 0.3-0.6 | 80-200, drag 9 | default | Brightness 10, spread 180 |
| Movin | 7216847656 | 3 | 0.85-1.2 | ~0 | 0 -> 39.7 by 25 % | flat ring, RotSpeed +-300, alpha 0.88 |
| Bits | 7216855914 | 32 | 0.9-1.4 | 60-300, drag 9, gravity -60 | 0 -> 0.82 -> 0 | Brightness 15, spread 360 |
**Technique**: hand alternation from the combo index (left/right) so successive swipes land on alternating sides of the boss; the server sends only the root CFrame and index, the client derives the spot. Huge rolloff and 400 stud shake range because the boss is a landmark everyone should feel.
**Rule**: For bosses, derive impact points on the client from root CFrame + combo index, and set sound min rolloff ~200 and shake range ~400 so the whole arena reacts.
**Flaws**: sound and shake play even if the raycast misses; Y uses `Position.Y` (not the root), so a bad `Position` puts the ray far off; old-style low-texture-id kit (7.2 billion ids) compared with the layered stacks in newer modules.

## ReishiGunShot
**What / category**: a blue energy pistol shot: a fan of mesh cones and rings that collapses into a forward needle 4.5 studs ahead of the muzzle, with lightning crackle, red-orange sparks and white dust. Projectile (muzzle flash only).
**Params**: `CFrame` (muzzle), `Color`.
**Timeline (t0)**: shared template `ReishiGunShot` pivoted to CFrame * (0, 0, -4.5), recoloured with the shared recolour helper, emitted (including its `MeshEffects_AutoFire` mesh layers); shake 0.2 s, Intensity 10, Range 40 at the muzzle; sound 139645966636602 (volume 0.75) at the muzzle; removed at 4 s.
**Mesh layers** (each Start -> End, transparency 0 -> 1, Quad Out, 0.1-0.2 s):
| layer | mesh | material / colour | start size | end size | dur | read |
|---|---|---|---|---|---|---|
| White | 14254104486 (cone) | Neon 7ebcff | 9 x 9 x 3.4 | 1.1 x 1.1 x 6.7 | ~0.15 | wide fan collapsing to a needle, end 3 studs forward |
| Red | 14254104486 | Neon 347dbd | 10 x 10 x 3.4 | 0.001 x 0.1 x 7.1 | 0.15 | second colour, collapses to a line |
| FF | 14254104486 | ForceField 3b7ebd | 11 x 11 x 3.4 | 1.2 x 1.4 x 8.3 | 0.2 | shimmering outer shell, longest |
| ColorPart | 5926607506 | Neon 2382ff | 4 x 10.1 x 10.1 | 7.9 x 2.5 x 2.5 | 0.1 | disc that stretches into a rod |
| Shock | 6553284529 | Neon 111111 (black) | 9 x 2.2 x 9 | 1.6 x 6.6 x 1.6 | 0.135 | dark ring -> spike: contrast core |
| Shock | 5922651859 + black Highlight fill 0.75 | Neon | 1.6 x 8.3 x 8.3 | 6.6 x 2 x 2 | 0.1 | |
| SlashWind | 5946435396 | Neon | 2.75 x 3.56 | 5.3 x 6.9 | 0.15 | expanding wind wrap |
Particles: ~60 emitters, mostly 0.02-0.3 s; very high Brightness on the red sparks (150, `ForwardsSpark` tex 134531274 x 8 at 90 studs/s; `FlutterSparks` tex 12486978769 x 25) and speed-line layers at Brightness 50-500 with LightEmission -15/-25 (dark lines), lightning flipbooks tex 15507657570 x 14, 15058102581 x 6 at Brightness 15; white dust tex 7216855238 x 18 + 18, 15612970009 x 15 (life 0.8-1.4) as residue.
**Technique**: everything lives in one shared template fired by the generic emit helper, so the module is 15 lines; mesh layers are authored as Start/End pairs and played automatically. Blue/red complementary accents; black negative-LightEmission layers for the dark core.
**Rule**: For muzzle flashes, start meshes wide (9-11 studs) and end long and thin (1-2 x 7-8 studs) 3 studs forward in 0.1-0.2 s: the fan-to-needle shape points the eye down the barrel.
**Flaws**: the recolour helper tints every layer to the player colour, which flattens the authored red/blue contrast unless layers carry the opt-out tag (none seen on the sparks); one `lines` emitter has EmitCount 0.

## RifleM1
**What / category**: a blue rifle shot impact/muzzle burst: three forward flash streaks, a cluster of flat blue rings, sparks, a small point light and smoke. Projectile (hit/muzzle burst).
**Params**: `CFrame`.
**Timeline**: t0 `GunshotEffect` part at CFrame, sound 727280278 (volume 0.6) on it; every emitter emitted at t0 except ones named exactly "Smoke", which are delayed 0.25 s; t0.25 PointLight (Range 9, colour 0586ff) tweened Brightness and Range to 0 over 0.5 s (dispatcher tween, Sine InOut); t3.8 destroyed.
**Values**:
| role | tex | n | life | notes |
|---|---|---|---|---|
| forward streaks x3 | 18681801468 (2x2), 129553614573641 | 2, 7, 7 | 0.03-0.27 | speed 100, drag 35 (stops within ~3 studs), Brightness 3-30, LightEmission -4 / -2.5 on the bright pair, one black underlay |
| flat rings "ColorChange" x13 | 14045123768, 14355738489, 16030531648, 15642850379, ... | 1-6 each | 0.06-0.54 | 1.1-5 studs, Brightness 2-25, mostly flipbooks, TimeScale 0.7 on four |
| smoke x2, wind x6 | 74149687949243, 91230378159183, 85563186076856, ... | 1-2 each | 0.06-0.89 | 2.5-4.8 studs, alpha 0.58-0.86 minimum |
| Sparks3 | 15526320791 | 15 | 0.17-0.34 | speed 22-66, drag 23, spread 180 |
| Flash1 | 15446757636 | 5 | 0.07-0.12 | 8.1 studs, Brightness 5 |
| Splash2 | 17077942641 | 2 | 0.12-0.2 | flat splash |
**Technique**: per-name delay in the script (smoke after the flash) and a delayed light fade so the light holds through the flash.
**Rule**: Hold the muzzle/impact light for ~0.25 s, then fade it over ~0.5 s; delay smoke ~0.25 s behind the flash.
**Flaws**: the delay checks the name "Smoke" but the emitters are named "smoke" (lowercase), so the delay never applies and all smoke fires at t0. No distance culling, no shake.

## WispTrack
**What / category**: a small winged spirit (tutorial guide) spawns 40 studs ahead of the player, flies to hover 6 studs in front of them and follows smoothly; when told to go away it pops in a blue burst. Environment / guide companion.
**Params**: `CFrame` (optional spawn), `Destroy` (bool: remove the current wisp).
**Timeline**: t0 `WeirdSpirit` model (ForceField outer shell mesh 18702604858, Neon inner core mesh 18702604871 colour 66aedb, two 80 % transparent double-sided wing meshes on Motor6Ds, PointLight Range 7 Brightness 0.5, `Bits` emitter tex 11663046141) spawned at CFrame or 40 studs in front of the character; a looping flap animation is played on its AnimationController. Every Heartbeat: target = character pivot turned 180 degrees, moved 6 studs (lands 6 studs in front of the character, facing them), then re-oriented; the model is lerped toward it by `dt * 2`. On `Destroy`: the model is destroyed; the next Heartbeat sees it gone, spawns `SphereAppear` (2 emitters x 5, tex 16151326058 and 15442057794, 3e95ff, life 0.12-0.2, size 2.2 / 5 -> 0) on a Terrain attachment at the last position, removed at 4 s, and disconnects.
**Technique**: frame-rate-independent-ish smoothing with `Lerp(target, dt * k)`, k = 2 (time constant ~0.5 s): the wisp trails the player with a soft lag. Death detection by polling `Parent == nil` inside the same loop, so the dissipate burst always plays at the real last position.
**Rule**: For companions, lerp toward a target offset each frame with alpha `dt * 2` (or `1 - exp(-2 dt)` for strict frame-rate independence) and play the despawn burst from the follow loop when the model disappears.
**Flaws**: a single module-level reference: a second spawn orphans the first (it keeps following until manually destroyed). `dt * 2` is not exactly frame-rate independent and exceeds 1 on a 0.5 s hitch (snaps). No check that the template's animation loads.
