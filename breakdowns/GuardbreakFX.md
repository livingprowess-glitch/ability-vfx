# GuardbreakFX

**What the player sees:** a red "shattered glass" burst at chest height on the character whose block was broken, with red electric flickers that keep crackling for 1.2-1.7 s, while a grey dust ring, wind rings and pebbles kick out at the feet. With the `Overwhelming` flag a dark-red blood spray is added on top.

**Category:** hit-react (guard break). Script 41 lines, 138 instances (all ParticleEmitters on 4 invisible carrier parts; no meshes, beams, lights or sounds). Only `BreakModel` (59 emitters) and `BloodGB` (6 emitters) are referenced by the script; `BluntBlock` (5 emitters) and `gbFx` (about 57 emitters) are unused leftovers of an earlier version kept in the module.

## Timeline

Arguments: `Position` (Vector3, the victim's root position), `Overwhelming` (bool).

| t (s) | what fires | values |
|---|---|---|
| 0 | Clone `BreakModel`, pivot to `Position` (no rotation), parent to the debris folder | destroyed at 3.0 s |
| 0 | `EmitParticles` on the model | every emitter has EmitDelay 0: the whole stack lands on one frame |
| 0 - 0.3 | `Slash` shard flipbook stays Enabled | EmitDuration 0.3 |
| 0 - 0.4 | `spyral` spinning swirl stays Enabled | EmitDuration 0.4 |
| 0 - 1.2 | `L2` lightning flicker A stays Enabled | EmitDuration 1.2, particle life 0.02-0.05 s |
| 0 - 1.7 | `L2` lightning flicker B stays Enabled | EmitDuration 1.7 |
| 0 (Overwhelming) | Clone `BloodGB.Attachment` into Terrain at `Position`, emit | destroyed at 3.0 s |
| 0, 0.05, 0.10, 0.15 (Overwhelming) | 4 calls of the shared `Blood` effect | Amount 4 each, at `Position`, 0.05 s apart |
| 3.0 | cleanup | longest particle life is 3.71 s x TimeScale 0.8, so the faint ground ring is cut slightly early (it is at transparency 1 by then) |

Total readable length: 0.35 s for the flash, 1.7 s for the electric residue, about 2.5 s for dust.

## Camera, screen and lighting

None. No shake, flash, FOV or light is fired here; the guard-break state itself is announced elsewhere (stun, sound). The effect relies on Brightness 20-155 red sprites for its "light". Why (inferred): guard break is a state change that both players must read on the victim's body, not a camera event, and the attacker's hit effect already carries the shake.

## Mesh VFX

None. Rings that would be meshes elsewhere are VelocityPerpendicular sprites lying on the floor.

## Particle stack

Layout of `BreakModel`: an invisible 1x1x1 part `BBreak` whose pivot sits 0.9 studs above the model root (chest), with

- two attachments at y = -3.24 / -3.25 (the floor under an R6 character whose root is 3 studs up) holding dust, wind rings and pebbles,
- `BlockbreakFx` at y = -0.71 (stomach/chest) holding the red break burst,
- two `L2` emitters parented directly to the part (emit from the part volume).

### A. Red break burst (`BlockbreakFx`, 21 emitters, all Speed 0 unless stated)

Colour is either flat `#961e1e` (dark red) or a ramp `#e22727 -> #320a0a` (bright red dying to near-black). LightEmission is only 0.3 on most layers, with Brightness 12-25: the red stays saturated instead of blowing out to white, and the dark end of the ramp gives a value contrast against bright maps.

| role | emitter | tex | count | life (s) | size | transparency | Brightness / LE | ZOffset | notes |
|---|---|---|---|---|---|---|---|---|---|
| core flash | `Flares1` | 102627867105014 | 1 | 0.23 | 6.54 const | 1 -> 0 at 0.5 -> 1 | 12 / 0.3 | 1.5 | Locked; fades in then out, a soft bloom behind shards |
| core flash | `1` | 11037528577 | 1 | 0.15 | 0 -> 9.07 | 0 until 0.15, 0.69 at 0.4, 1 | 10 / 1 | 2.5 | additive pop, the only LE 1 layer with `Texture` |
| core flash | `1` | 11037485195 | 1 | 0.36 | 0 -> 3.19 at 0.1 -> 5.04 | 0 -> 0.38 at 0.11 -> 1 | 10 / 0.3 | 2.5 | slower twin, RotSpeed +-19 |
| core flash | `2` | 130395220843022 | 1 | 0.31 | 0 -> 9.15 at 0.36 -> 3.28 -> 4.92 -> 0 | 1 -> 0.16 -> 0.01 at 0.31 -> 1 | 10 / 0.3 | 2.5 | size overshoot then bounce, RotSpeed 259 |
| core flash | `Texture` | 79833077393005 | 1 | 0.1 | 0 -> 6.29 at 0.1 -> 7.43 | 1 -> 0.32 at 0.04 -> 1 | 8 / 1 | 0.1 | 0.1 s impact frame |
| shards | `Slash` | 75023279402257 (2x2 flipbook) | 2 + stream 0.3 s | 0.1 x TimeScale 0.65 | 6.71 const, Squash -0.2 | 1 -> 0 at 0.12-0.24 -> 0.76 -> 1 | 25 / 0.3 | - | VelocityParallel with random 360 spread: each particle is a crack at a random angle |
| shards | `breakingglass` | 13190013375 (8x8, PingPong, random start, 52-155 fps) | 6 | 1.19-2.38 | 1.51 -> 0 | 0 -> 0.4 at 0.34 -> 1 | 155 / -3 | 2 | Speed 12-18, Drag 3.5, spread 360, Locked: glass fragments that drift 3-5 studs and twinkle |
| shards | `Sqaure` | 12064714631 | 15 | 0.47-1.83 | 0.86 -> 0.11 at 0.27 -> 0 | 0 | 25 / 0.3 | 2 | Speed 22-58, Drag 11.3: fast pixels that stop within about 3 studs |
| rings | `circle` x5 | 19004729441, 17569572023, 138480280652675, 119430733695366, (4x4) | 1-2 each | 0.08-0.68 | 1.6-3 -> 3-6.1 | 0 | 20-25 / 0-0.3 | 2 | five ring flipbooks of different life so the ring edge does not vanish in one frame |
| rings | `Wave`, `Wave1` | 11646725448, 15519525627 | 2, 2 | 0.16, 0.35 | 1.1 -> 3.57, 0.92 -> 5.25 | 0 -> 0.72 at 0.3 -> 1 | 25 / 0.3 | 2 | Locked |
| rings | `circlein` | 15206892268 (4x4) | 1 | 1.0 | 7.71 -> 5.14 (shrinks) | 1 -> 0.94 at 0.48 -> 1 | 12 / 0.3 | - | barely visible inward ring: implosion cue under the outward pop |
| rays | `Rays` | 17110934285 | 2 | 0.16 | 3.8 -> 12.36 | 0 -> 1 | 25 / 0.3 | 2 | largest element (12 studs), gone in 0.16 s |
| rays | `star` | 17448698692 | 2 | 0.02-0.03 | 19.7 -> 3.8 | 0 | 20 / 0 | 0.3 | 1-2 frame, 20-stud star: the impact frame |
| swirl | `spyral` | 96793444669610 (4x4) | 1 + stream 0.4 s | 0.28 | 6.33 -> 1.26 | 0 | 25 / 0.3 | 0.3 | RotSpeed 1395 deg/s: a collapsing spiral |
| texture | `Texture` x2 | 85637900139015, 139067900413719 (45 fps) | 2, 1 | 0.84 | 0 -> 5.3-6.3 (90% by t 0.1) | 1 -> 0.74-0.81 at 0.06 -> 1 | 2 / 0 | 0.4-1 | low-alpha crack texture that lingers 0.84 s behind everything |
| ink | `Ink` | 136349391557746 (3x3) | 1 | 0.7 | 0.04 -> 6.5 | 0.49 -> 0 at 0.12 -> 0.18 -> 1 | 25 / 0.2 | 2 | splat |
| residue | `L2` x2 (on the part) | 79160109510571, 13973467824 (4x4 random frame) | 10 + stream 1.2 s / 1.7 s | 0.02-0.05 x TimeScale 0.75 | 2.7 / 3.4 (+-80%) | 0 | 15 / 35, LE 0 | 7 | Locked, VelocityParallel + random spread: random-angle lightning flickers, each alive 1-3 frames |

Why ZOffset 2-2.5 on the core and 7 on the lightning: the burst is spawned inside the victim's torso, so every layer is pushed toward the camera to clear the character mesh; the lightning must also clear the burst itself.

Why two `L2` durations (1.2 and 1.7 s): the residue thins out instead of stopping on one frame, and it spans the guard-break stun so the victim stays tagged as "broken" (inferred).

### B. Ground reaction (two floor attachments, 38 emitters)

All greyscale (`#5a5a5a` to `#f5f5f5`), most with `Use_Ground_Color` / `UseGroundColor` attributes so the shared emitter helper can tint them to the floor material.

| role | emitter | tex | count | life (s) | speed / drag / accel | size | transparency | notes |
|---|---|---|---|---|---|---|---|---|
| dust body | `Smoke` (VelocityParallel) | 119610264801902 | 1 | 0.35-0.87 | 1.6-4.8 / 1.14 | 0 -> 5.97 (+-3) | 1 -> 0.36 at 0.1 -> 0.93 at 0.48 -> 1 | Squash -0.6 -> 0; `GroundOnly` attribute |
| dust body | `Smoke` | 108461569595357 (2x2) | 3 | 0.35-0.53 x TS 0.5 | 23-45 / 6.7 / (0,-50.7,0) | 0 -> 2.8 at 0.02 -> 5.8 | 0.42 -> 0.83 -> 1 | spread 70: a low skirt that is pulled back down |
| dust body | `Smoke` (VelocityParallel) | 95636161015924 | 6 | 0.71-2.4 x TS 0.35 | 12-28 / 3.4 / (0,-14.5,0) | 0 -> 2.6 at 0.07 -> 3.4 | 0.64 -> 1 | Squash -0.79 -> +1.1: starts flat, stretches along travel |
| dust body | `Smoke` | 101885835391776 | 12 | 0.43-2.6 x TS 0.8 | 9.6-13.8 / 2.9 | 0.59 -> 5.27 | peak 0.67 at 0.12, never below | colour `#9e9e9e -> #474747`, Brightness 5: the main puff |
| lingering | `smoke` | 104791386117109 | 4 | 1.73-3.46 | 8.5-17 / 2.9 | 2.9 -> 4.0 | 1 -> 0.61 at 0.15 -> 1 | Brightness 15, LE 0.1 |
| lingering | `smoke 17` x4 | 88947187173730, 98777441080441 | 1-3 | 0.9-2.8 | 14-32 / 1.85-3.7 | 0 -> 3.08 | 0 -> 0.64 at 0.4 -> 1 | OneShot flipbook wisps |
| debris | `rock` x2 | 104366780293196 (2x2) | 9, 9 | 0.23-1.37 | 2-22 / 0.34 / (0,-45.6,0) | 0 -> 0.2 -> 0 | 0 | VelocityParallel, ZOffset 0.12 |
| debris | `pebble` | 104366780293196 | 25 | 0.07-0.44 | 5-41 / 1.05 / (0,-48,0) | 0 -> 0.07 -> 0 | 0 | Disc shape, spread 55-85: a ring of grit |
| ground ring | `Impact285` | 10358014393 | 1 | 2.2-3.7 x TS 0.8 | 0 | 4.1 -> 12.4 | 0.9 -> 0.99 at 0.4 | VelocityPerpendicular, a 12-stud scorch that is 90-99% transparent |
| ground ring | `Impact28` | 16892272385 | 1 | 0.18-0.92 | 0 | 2.8 -> 8.3 | 0 -> 0.79 at 0.2 -> 1 | the visible ring |
| ground ring | `Shockwave` x2, `circle` x2 | 116637535979249, 94981238613394, 103772438016908, 116707975792204 | 1-2 | 0.11-0.51 | 0 | 0-3 -> 5.6-9.7 | 0.5-0.6 -> 1 | one copy Brightness 0 (dark), one Brightness 25 (bright) |
| wind | `wind` x4, `windpressure` | 134451276344348, 119303887930651 (4x4), 100709569608839 | 1-4 | 0.09-0.81 | 1-3 / 5.7-14.7 | 0 -> 5.9-9.2 | 1 -> 0.37 at 0.06 -> 1 | one copy coloured `#030303` with Brightness 0 and life 0.81: a dark trailing copy under the bright 0.13 s one |
| upright ring | `shockwave` x5 (attachment `og`, rotated 90 on X) | 134323380005873 | 1 each | 0.06-0.30 | 1.4-5.2 / 16.3 | 0 -> 7.3-13.7 | 1 -> 0 or 0.57 at 0.05-0.08 -> 1 | LE 1, one copy LE -2 with Brightness 0 (dark twin) |
| flash on floor | `42413` + `333131` | 119469865097672 | 1 + 1 | 0.07-0.26 | 0 | 0.33 -> 7.13 | 0 until 0.12 -> 0.74 -> 1 | identical emitters, one Brightness 2 / LE 0 at ZOffset 0.4, one Brightness 0 / LE -1 at ZOffset 0.39: light sprite with a dark copy 0.01 behind it for an outline |

### C. Overwhelming blood (`BloodGB.Attachment`, rotated 15 degrees up, EmissionDirection Front)

| emitter | tex | count | life | speed / drag / accel | size | colour | notes |
|---|---|---|---|---|---|---|---|
| `Bits` | 7216854591 | 9 | 0.4-1 | 20-50 / 10 / (0,-2,0) | 1 -> 0 | `#420202` | spread 60, ZOffset 1.2 |
| `BloodParticle2` | 8073306083 (8x8, 48 fps) | 5 | 0.6-1.2 | 50-80 / 13 / (0,-15,0) | 3.77 -> 1.91 -> 0 | `#cb1111` | transparency starts at 0.85: a mist |
| `1` | 14713931927 (4x4) | 8 | 0.15-0.9 | 10-50 / 3 / (0,-5,0) | 2 const, Squash 0.5 -> 0.01 -> 1.46 | `#5d0000` | VelocityParallel streaks |
| `7` | 14756600263 (4x4) | 1 | 0.1-0.65 | 0 | 0 -> 5.5 | `#7f0000` | central splat |
| `5` | 14608690842 | 4 | 0.1-0.2 | 0 | 0 -> 4.33 at 0.01 -> 0 | `#ff0000` | 0.1 s bright pop |
| `Blood1` | 7270183040 | no EmitCount attribute (helper calls `Emit(nil)`, engine default count, 16 (inferred)) | 0.25-0.4 | 20-60 / 5 / (0,-90,0) | 0 -> 1.81 -> 0 | `#ff0000 -> #aa0000` | the heaviest layer by accident: unauthored count |

### D. Unused templates (not fired; recorded as a recipe source)

`gbFx` is a compact red hit flash: `Center` holds `Blurred Flare` (tex 105427977618886, life 0.16, 0 -> 5.5, Brightness 15), `1` (tex 11037485195, Brightness 155), 2 `glow` (tex 1075864321, life 0.1 and 0.3), 3 `iMpshock` (tex 102252812451827 / 119179274237811 / 84853368882512, life 0.1-0.15, ZOffset 4.2 / 3 / 1), 5 `RING` (tex 131811029570995, 126982940951474, 118472799477300, 12099390065; life 0.3-0.7, Drag 7.4, two of them Brightness 0 as dark twins), 18 radial `10` streaks (tex 7016382152, Speed 5-59, Drag 6.9, VelocityParallel), sparks (`12`, tex 114606219066118, 7 at Speed 19-62 with gravity -55), and a `Dust` attachment 2.94 studs down with 55 black `smoke` (tex 13464599286, Speed 25, life 0.47-0.94 x TS 0.75) plus 5 `shockwave1..9` floor rings (life 0.2-0.84, start transparency 0.8-0.88). The same `RING` / `iMpshock` / `glow` / `Blurred Flare` kit reappears recoloured in two other modules of this batch, so it is a house hit kit.

## Beams / trails

None.

## Sound

None in this module (the block-break sound is played by the combat code).

## Scripting technique

- One authored Model, cloned, pivoted to a world position, emitted once, destroyed after 3 s. All timing is in the `EmitDelay` / `EmitDuration` attributes (here every delay is 0; the only timing is the 0.3 / 0.4 / 1.2 / 1.7 s streams).
- The model is placed at a position with identity rotation, so the burst never depends on which way the victim faces. Every directional layer therefore uses 360 spread or VelocityPerpendicular.
- It is anchored in the world, not welded: the victim is stunned in place during a guard break, so a world-space effect cannot be left behind (inferred).
- The optional gore is a separate attachment parented to Terrain plus four calls into the shared blood module spaced 0.05 s apart, which turns one spray into a 0.2 s spurt.
- No distance cull and no raycast: the floor layers assume the root is 3 studs above the ground.

```lua
-- Fire a pre-authored burst model at a point, with an optional staggered add-on.
local function playBurst(template: Model, position: Vector3, lifetime: number)
	local burst = template:Clone()
	burst:PivotTo(CFrame.new(position))
	burst.Parent = workspace.Debris
	task.delay(lifetime, burst.Destroy, burst)
	emitAll(burst) -- reads EmitCount / EmitDelay / EmitDuration attributes per emitter
end

local function spurt(count: number, interval: number, fireOne: () -> ())
	task.spawn(function()
		for _ = 1, count do
			fireOne()
			task.wait(interval)
		end
	end)
end
```

## Why it works / what to steal

1. Split one hit into two zones with different palettes: a saturated coloured burst at chest height (the message) and a greyscale ground reaction 3.25 studs below (the weight). The eye reads colour first, then the dust confirms force.
2. Give the flash a 1-2 frame giant element (20-stud star, life 0.02-0.03 s) plus a 0.1 s texture, then let 0.84 s low-alpha layers hold the shape. Impact frame, then readable hold.
3. Use sustained 1-3 frame flickers (life 0.02-0.05 s, EmitDuration 1.2 and 1.7 s, random flipbook frame, ZOffset 7) to mark a lasting state without a looping emitter that needs cleanup.
4. Keep coloured layers at LightEmission 0.3 with Brightness 12-25 and a ramp to near-black; reserve LightEmission 1 for one or two pops. The colour survives on bright maps.
5. Pair bright sprites with a dark twin (Brightness 0, LightEmission -1 to -2, ZOffset 0.01 lower or a longer life) to get an outline and a trailing shadow.
6. Use several ring textures with staggered lives (0.08 to 0.68 s) rather than one ring.
7. Counts stay tiny on large sprites (1-2) and go up only on specks (15 squares, 25 pebbles).
8. Push in-body layers forward with ZOffset 2-2.5 so the character mesh does not clip them.

## Flaws / anti-patterns

- About 62 of 138 instances (`gbFx`, `BluntBlock`) are dead weight that still replicates and loads.
- `Blood1` has no `EmitCount` attribute, so the helper calls `Emit(nil)` and the engine default count applies: the count is not authored.
- The floor layers sit at a fixed -3.25 studs with no raycast; on slopes or in the air the dust ring floats.
- Cleanup at 3.0 s is shorter than the longest authored lifetime (3.71 s x 0.8).
- No distance cull: 59 emitters fire for every client regardless of range.
- Two attribute spellings for the same feature (`UseGroundColor`, `Use_Ground_Color`), and one emitter carries both, one of them empty.

## Gaps

- How the ground-colour attributes are consumed (which helper tints the emitters) was not traced.
- The sound and any camera response for guard break live outside this module.
