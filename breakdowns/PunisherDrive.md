# PunisherDrive

The caster kicks off with a ground-level dust fan, a spinning neon wind ring and speed lines rushing past them, then a
star glint flashes on them and the target is engulfed in a ~0.8 s flurry of black-and-white slash streaks while light
spikes erupt from the ground under the caster. Category: **dash** (dash-strike that resolves as a multi-hit slash on
the target).

Args: `p.Character` (caster model), `p.Target` (victim model, optional), `p.Speed` (animation speed multiplier; every
wait after the opening is divided by it, so the VFX stays locked to a sped-up or slowed animation).

## Timeline (S = p.Speed; values at S = 1)

| t (s) | what fires | values |
|---|---|---|
| 0 | `Effect2` part cloned at HRP * (0, -2.5, -1.5) | feet level, 1.5 studs ahead; `EmitParticles` on all children; destroyed at 3 s |
| 0 | sound `start` on Effect2 | id 1843028225, PlaybackSpeed 5.5, Volume 1 |
| 0 | `Wind` mesh at HRP * (0, -2, 0) | tween 0.25 s Sine InOut (dispatcher default): Transparency 0.5 -> 1, Size x1.3, yaw +200 deg; destroyed at 1 s |
| 0 | screen shake at HRP | Duration 0.2, Intensity 20 (CameraShaker magnitude 1.0), Range 20 studs |
| 0.8/S | gate: caster alive and `Status.MoveActive` still present, else stop | cancels the hit half if the move was interrupted |
| 0.8/S | `Start` part at HRP CFrame, `Star:Emit(1)` | star glint, 0.4 s life; part destroyed at 3 s; caster CFrame cached |
| 0.925/S | gate: Target exists and has HRP | no target = effect ends after the glint |
| 0.925/S | `SlashEffects` part at target HRP, looking at the cached caster position | its emitters are Enabled in the template, so they run continuously; destroyed after 5 s |
| 0.925/S | screen shake at target | Intensity 45 (magnitude 2.25), Range 35, Duration 0.75/S |
| 0.925/S | sound `Finish` on caster HRP | id 3774192672, Volume 3.25, RollOffMaxDistance 500 |
| 0.925/S | `Explode` part at caster HRP * (0, -3, 0) | 3 beams; Width0 and Width1 tween to 0 over 0.15 s; destroyed at 1 s |
| 1.725/S | every emitter in SlashEffects set Enabled = false | flurry lasts 0.8/S; last particles die by ~2.1 s |

Total readable length about 2.1 s at S = 1; debris lingers to 5.9 s.

The two halves are split by 0.8 s: the first half is the wind-up/launch read, the second the impact. The extra
0.125 s between the glint on the caster and the flurry on the target is the travel/teleport beat: the glint says
"now", the flurry answers one beat later (inferred).

## Camera, screen and lighting

| moment | effect | numbers | why |
|---|---|---|---|
| launch | ScreenshakeAtPoint at caster | Intensity 20 -> magnitude 1.0, roughness 9, 0.2 s, only players within 20 studs | small kick so the push-off is felt by the caster and anyone right next to them, not across the arena |
| flurry | ScreenshakeAtPoint at target | Intensity 45 -> magnitude 2.25, 0.75 s (scaled by S), range 35 | 2.25x stronger and nearly as long as the flurry itself: a sustained rumble that sells repeated hits, not a single pop |

No lights, no colour correction, no FOV. Brightness comes from LightEmission 1 particles and the Brightness 6 beam.

## Mesh VFX

| layer | mesh | material/colour | start -> end | duration/easing | why |
|---|---|---|---|---|---|
| Wind | mesh 4681227436 (flat swirl ring, inferred from 8.5 x 1.3 x 8.5 size) | Neon, #f8f8f8 | size (8.47, 1.31, 8.50) -> (11.01, 1.71, 11.06); Transparency 0.5 -> 1; yaw 0 -> +200 deg | 0.25 s, Sine InOut | placed 2 studs below HRP center (about hip/knee height on R6), so the ring wraps the legs like a gust kicked up by the push-off. 200 deg in 0.25 s = 800 deg/s, enough spin to read as wind, below a full turn so the texture does not visibly loop. 1.3x growth keeps it hugging the body |

Template CFrame is ignored; the script places everything relative to the HRP each time.

## Particle stack

### Launch (Effect2, part at feet, all bursts via @EmitCount)

Two attachments at yaw +140 and -140 carry identical sets, so dust fans out backward-left and backward-right: a mirrored
V behind the caster, the classic "pushed off the ground" read.

| emitter | tex | count | life | speed | size curve | transp | other | role |
|---|---|---|---|---|---|---|---|---|
| Dust1 (x2) | 7216851474 (soft puff) | 15 | 0.5-0.9 | 0-40 | 0 -> 3.2 at 35% -> 0.44 | 1 -> 0.91 -> 1 | LightEmission 0.75, accel (0,0,25), spread 15, locked | brighter core of the fan |
| Dust2 (x2) | 292289455 (smoke) | 15 | 0.6-1.0 | 20-40 | 0.06 -> 5.8 monotonic | 0.93 -> 1 | grey #adadad, VelocityParallel, accel (0,2.5,-50), unlocked | long faint streaks that keep growing: the wake |
| Dust1Alt (x2) | 292289455 | 15 | 0.3-0.5 | 15-40 | 0 -> 3.2 -> 0.44 | 1 -> 0.79 -> 1 | accel (50,0,-50), spread (50,25), VelocityParallel | wider, faster sideways puffs |
| DustParticle | 394144370 (dust) | 25 | 0.5-1.25 | 0-35 | 0.5 -> 0.25 | 1 -> 0 at 18% -> 0.95 | grey #aaaaaa, Back, spread 90, Drag 4, LightInfluence 0.35 | grit flung behind; only opaque layer |
| Circle | 7216847656 (ring) | 1 | 0.3 | 0.01 | 0 -> 4.65 (fast first 10%) | 1 -> 0.21 at 51% -> 1 | RotSpeed 1200, LightEmission 1, ZOffset 2, at HRP center | one spinning shock ring around the body; peaks mid-life so it reads after the dust starts |
| Deflect | 7216848307 (streak) | 35 | 0.2-0.4 | 20-125 | 3.06 -> 0 | invisible to 30% then 0.2 | Back (toward caster), Drag 9, Brightness 10, Squash 0.5, VelocityParallel, 3.1 studs ahead at chest | speed lines rushing past the caster. Hidden for the first 30% so they appear already stretched out instead of popping from one point (inferred) |
| Bits | 7216855914 (spark) | 15 | 0.9-1.5 | 15-50 | 0.16 -> 0 | 0 | Drag 6, spread 120 | small long-lived sparks; the only thing still visible at ~1 s |

Total launch burst: 117 particles, all low opacity except the grit and the streaks.

### Flurry (SlashEffects at target, continuous Rate until 0.8/S)

The part's -Z faces the caster. Each layer comes in a **black/white pair** with identical curves: one Color #000000
without LightEmission, one white with LightEmission 1. Random rotations mean the pair never overlaps, so the flurry
reads as interleaved dark ink and bright light cuts, legible on bright and dark backgrounds alike (inferred).

| layer | tex | rate | life | size | transp | other |
|---|---|---|---|---|---|---|
| slash (black + white) | 8047533775 (slash arc) | 20 each (default) | 0.25-0.4 | 7.6 +-2.4, flat | 1 -> 0.85, gap fully invisible 50-68%, back to 0.94 | VelocityPerpendicular, RotSpeed 2000, Brightness 2.5; 4.1 studs toward the caster from target center |
| wind (black 5.1, white 9.1, extra 5.1) | 10278362571 (wind arc) | 25 / 18 / 25 | 0.18-0.3 | 5.1 or 9.1 | 1 -> 0.78-0.94 -> 1 | RotSpeed 2000, Drag 2, speed 1-12 |
| impact lines (black + white) | 12108302327 (line burst) | 40 each | 0.05-0.15 at TimeScale 0.5 (0.1-0.3 s real) | 2.8 -> 0 | three on/off blinks (on 20-30%, 50-65%, 76-100%) | Disc shape, Speed 70, Squash -0.86, Brightness 15/20 |
| exit flash (black + white) | 3301508981 (flash ring) | 30 each | 0.145 | 0 -> 3.3 | 0 between 20-50%, fades by 100% | on a welded sub-part 1.9 studs behind the target (away from caster), Disc, Brightness 3/6 |

Everything is very transparent (0.78-0.95) except the impact lines and exit flash; density, not opacity, builds the
mass. RotSpeed 2000 deg/s on 0.3 s particles means each arc turns ~600 deg: a blur of cuts rather than a readable
single slash. The authored `@EmitDelay 0.7` / `@EmitCount 3` on the wind layers are never read because the script
does not call EmitParticles on this part.

## Beams

`Explode` at ground under the caster: three FaceCamera beams from a ground attachment (`Dust`, 0.1 up) to b1
(-3.6, 12.9, 7.0), b2 (1.2, 9.0, -4.7), b3 (9.6, 8.4, 5.5): lengths 14.9 / 10.3 / 13.9 studs, elevations 58 / 61 / 37
deg, spread around the caster. tex 9541055154 (light streak), TextureLength 0.5, TextureSpeed 5, LightEmission 1,
b3 Brightness 6, ZOffset 2. Width0 25 -> Width1 0 gives tapered spikes; both widths tween to 0 in 0.15 s Sine InOut,
so the spikes exist for about 9 frames: a burst flash marking where the caster left from or landed (inferred).
`CurveLeft`/`CurveRight` attachments are unused.

## Sound

| sound | id | when | tricks |
|---|---|---|---|
| start | 1843028225 | t 0 | PlaybackSpeed 5.5: a long sample squeezed into a very short, high whoosh/click |
| Finish | 3774192672 | t 0.925/S, on caster HRP | Volume 3.25 and RollOffMaxDistance 500: the hit is heard across the map |

## Scripting technique

- **Speed-scaled timing**: every post-launch wait and the shake duration are divided by `p.Speed`. Reusable pattern:
  author timings at speed 1 and divide.
- **Move-still-active gate**: before the hit half it checks a `MoveActive` status child, so an interrupted dash shows
  only the launch.
- **Face-the-attacker orientation**: the hit part is built at the victim and pointed at the caster's cached position,
  so directional layers (offset slash attachment, exit flash behind) always line up with the attack direction.
- **Continuous emitters + timed disable** instead of bursts for a flurry; destroy delay (5 s) is far beyond the
  disable time so the last particles finish naturally.

```lua
-- Orient a hit effect at the victim so its -Z points back at the attacker.
local function placeHitFacing(template: BasePart, victimRoot: BasePart, attackerPos: Vector3, activeTime: number)
	local fx = template:Clone()
	fx.CFrame = CFrame.lookAt(victimRoot.Position, attackerPos)
	fx.Parent = workspace.Debris
	task.delay(activeTime, function()
		for _, d in fx:GetDescendants() do
			if d:IsA("ParticleEmitter") then d.Enabled = false end
		end
	end)
	game:GetService("Debris"):AddItem(fx, activeTime + 3)
	return fx
end
```

## Why it works / what to steal

1. Split a dash-strike into launch (at caster, small shake, range 20) and hit (at target, 2.25x shake, range 35).
2. Put launch dust at ground level (HRP -2.5 to -3 on R6) and fan it backward in a mirrored V (yaw +-140).
3. Speed lines emitted toward the caster from 3 studs ahead, hidden for their first 30% of life.
4. One short glint (0.4 s star, hold then collapse) on the caster right before the hit as the "now" cue.
5. Build a flurry from black + white pairs of high-RotSpeed, high-transparency arcs, run for 0.8 s at 18-40/s each.
6. Strobe impact lines with on/off steps in the transparency curve instead of a smooth fade.
7. Ground spike beams that live 0.15 s: Width0 25 -> Width1 0, tween both widths to 0.
8. Divide all waits by the animation speed argument.

Flaws and anti-patterns:
- Authored attributes on SlashEffects (`@EmitDelay`, `@EmitCount`) are dead; the effect only works because the template
  emitters are left Enabled. Fragile if someone disables them in the template.
- The flurry runs on Rate: about 248 particles/s across 10 emitters, ~200 over its 0.8 s. Nothing scales it down for
  distance or quality settings.
- Target without HRP silently skips the impact, but the caster still got the glint; no fallback position.
- `CurveLeft`/`CurveRight` and the template rotations of every part are unused leftovers.
