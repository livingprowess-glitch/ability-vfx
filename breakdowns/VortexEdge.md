# VortexEdge

## 1. What the player sees
The swordsman kicks backward off a puff of ground wind, then blinks through a series of positions leaving a faded body
copy and black speed lines at each one, the blade glints with a long thin star, and a 12-15 stud violet slash disc
snaps out in front. Category: **dash + slash (blink approach, single cut)**.

Fire params: `Character`, `Speed` (divides the choreography waits). The module requires the dispatcher itself for the
afterimage effect; its first argument is ignored.

## 2. Timeline (seconds at Speed = 1)

| t | what fires | values |
|---|---|---|
| 0 | Sound `Startup` at the root's world position (does not follow) | id 1843144224, speed 1.5 |
| 0 | `dashbackward` part at root CFrame; emitters carry EmitDelay 0 / 0.1 / 0.15 | cleanup 4 s |
| 0 | first layer: 2 wind, 2 shocks, 3 rings, 4 crescents, 53 fast discs (attachments +1.25 and -0.45 on Z) | lifetimes 0.05-0.9 |
| 0.1 | ground layer (2.4 below, 2.1 forward of the part): 9 wind discs, 8 + 12 smoke, 8 flat smoke sheets | |
| 0.15 | 6 thin wind rings (life 0.11-0.23) | |
| 0.35 | gate: `MoveActive` effect must exist. Torso burst #1 + afterimage #1 | |
| 0.366 | gate again | |
| 0.383 | loop starts: 5 more torso bursts + afterimages at 0.383, 0.583, 0.783, 0.983, 1.183 | **0.2 s interval is not divided by Speed** |
| 0.583 | `SwordGlint` attachment cloned into every weapon part named `Blade`, 13 particles | cleanup 3 s |
| 0.852 | gate: abort if `AirSlicerDisableEffects` exists | |
| 0.852 | `Slash` part at root CFrame x (yaw 180 deg, roll -90 deg); 55 particles | cleanup 4 s |
| 0.852 | Sound `SlashAudio` on the slash part (id 70547296268335, volume 7); shake Duration 0.35, Intensity 50, Range 35 | |
| 0.852-0.912 | slash part re-snapped to the root 4 times, 0.015 s apart; destroyed early if the disable effect appears | |
| ~1.05 | slash arcs gone (0.01-0.4 s lifetimes); one grey arc lingers to 1.85 | |
| 1.183 | last afterimage (fades by 1.43) | |

Total about 1.9 s. Cleanup done by 4.9 s.

## 3. Camera, screen, lighting
- One shake on the cut: Intensity 50 (x0.05 = magnitude 2.5), 0.35 s, local player within 35 studs. Nothing during the
  dash: the blinks already move the subject, shaking the camera too would lose it.
- Afterimage (`CharacterFade`): the character is cloned, stripped of scripts, emitters, sounds, decals and joints,
  every visible part anchored where it is, then all parts tween to transparent over 0.25 s (Quad Out) and the clone is
  destroyed. Skipped beyond 150 studs. Six in 0.83 s gives a visible trail of poses for a move whose body is otherwise
  too fast to follow.
- No lights, no flash.

## 4. Mesh VFX
None. The slash is entirely flipbook particles on one invisible part.

## 5. Particle stack

### Dash-off (`dashbackward`, t = 0)
Greyscale, mostly `VelocityPerpendicular` discs with speed near 0 that grow in place.
| role | emitters | tex | count | life | size | notes |
|---|---|---|---|---|---|---|
| kick rings (z +1.25) | wind, shocks, rings, rings2, impact1 | 14908937063, 14908854320, 14908841685, 14908912134, 14945131447 | 2, 2, 1, 2, 1 | 0.1-0.9 | 0 -> 6-8 | dark tints #141414-#737373 with LightEmission 1 = faint; ZOffset up to 3.5 |
| crescents | BeanCrescentRed2 | 14915920641 | 4 | 0.2-0.6 | 0 -> 5 | Brightness 10, speed 11-49, drag 12, RotSpeed 100-600 |
| burst discs (z -0.45) | Rings, Wave, `9`, `1`, `5`, `6`, `7`, `8` | 11037291253, 10878727624, 6709561759, 16028030795, 14674845469, 14674573033, 15683692190, 15254060662 | 2, 3, 4, 10, 15, 10, 12, 12 | 0.05-0.9 | 0 -> 5.7-11 | default speed 5, spread 15, alpha 0.41 by 10 percent of life: 60+ thin overlapping rings fan out into a short cone |
| ground wind (+0.1 s) | wind x4 | 95143770508905, 74406026456360, 111453160791180, 95752524558827, 94660750010418 | 2-3 each | 0.16-1.4 | 0 -> 7.5-15.7 | alpha 0.6-0.85 at birth |
| ground smoke (+0.1 s) | smoke, smokeBack x3 (Disc, ShapePartial 15), flat smoke x3 | 74149687949243, 93675353995344, 109202189790588, 79034116104407, 102567538643487, 84251750889260, 91230378159183 | 8, 4, 4, 4, 1, 3, 4 | 0.07-1.15 | 0 -> 1.6-5 (puffs), 0 -> 11-12 (sheets) | speed up to 55-77, drag 6.5-10.5 |
| late rings (+0.15 s) | wind | 85563186076856 | 6 | 0.11-0.23 | 2.2 -> 6.7 | |

The 0 / 0.1 / 0.15 stagger: air ring first, dust reacting a tenth of a second later.

### Torso burst (each blink; `TorsoParticles` on Torso)
Black and white only, lifetimes 0.05-0.5 s.
| emitter | tex | count | life | notes |
|---|---|---|---|---|
| Lines | 137852104835121 | 2 + stream 0.15 s at rate 45 | 0.05-0.08 | black, LightEmission -1, speed 70, drag 14, Squash to 4.3: stretched ink strokes |
| Clone x2 (Left, Front) | 137852104835121, 117674257773472 | 2 + stream 0.15 s at rate 9 | 0.1-0.15 | speed 38-98, drag 25; the size curve has 20 keys jumping between 0.1 and 7.3: the stroke flickers in thickness every frame like hand-drawn smear frames |
| `13` | 13958905094 | 17 | 0.1 | speed -36 to +36, Squash -1 -> 5: thin needles both ways |
| speed | 15312735144 | 15 | 0.07-0.1 | black, Squash 0 -> 3.8 |
| `4`, MiddleEmit `2` | 12262387727 | 4, 2 | 0-0.3 | black, `FacingCameraWorldUp`, size pulses 0 -> 9 -> 0 -> 5 -> 0 |
| `22` | 127634172527554 (4x4) | 4 | 0.05-0.2 | gravity +350, drag 20: pops upward |
| MiddleEmit `9`, `1` | 8642185170, 11037778608 | 3, 1 | 0.1-0.5 / 0.1 | white swirl + one flare whose size flickers 3.6 / 5.4 / 2.7 / 5.4 / 1.4 / 5.4 / 0 |

Why black: the slash is violet and bright; black speed lines read on any background and keep the dash from competing
with the cut for the brightest value.

### Blade glint (t = 0.583, 0.27 s before the cut)
`Star1` / `Star2` (tex 1053548563, 3 each, life 0.7, **Brightness 35**, ZOffset 10, RotSpeed 400 / 700): size spikes to
3 / 6 studs at 4 percent of life then collapses to 0.07 while Squash climbs -1 -> 64, turning the star into a
hair-thin line; alpha cuts to invisible at 63 percent. `Star1b` (4, size 15.3 at 1 percent of life, dim). Plus a ring
flipbook 116452735525212, a soft glow 15601489180 and an inward flare 96304240883767 (0.1 s, 4 -> 0). ZOffset 10 draws
it over the character from any angle. It is the "tell": 0.27 s is enough warning for an opponent to react.

### Slash (t = 0.852)
All `LockedToPart`, `VelocityPerpendicular`, EmitCount 1 unless noted, speed about 0, each with its own fixed Rotation.
| role | emitters | tex | life | size | colour / brightness |
|---|---|---|---|---|---|
| impact frames | Slashes2 (2), Newpart x4, Top, `2` | 15070831876, 106601009593513, 97793708029625, 73169172315561, 16734954586, 94470262052028 | 0.01-0.1 | 9-15 constant or near | violet #8741ff-#894eff, Brightness 14-15, LightEmission -1 to -3 |
| violet body | Slash16 x2, Slash1, Slash13, Imaginary x2 (15 each) | 17069553087, 134390177903786, 12697203738, 17069521113, 122619665539388 | 0.1-0.3 | 0 -> 12-15 or constant 10.4-10.7 | #5535d4-#8238f0, Brightness 14-25 |
| white / dark edge | Slash, Slash31, Newpart (white), 2 unnamed | 77207280746839, 91842381194398, 110685543677898, 75263329354611, 18194764247 | 0.1-0.37 | 4.3 -> 21 | white; two with LightEmission -1 (dark cut line) |
| lingering arcs | Slash31, Simple Unlayered Slash, the Disc-shaped arc, cres, Wind | 91842381194398, 16940401365, 15450560949, 18914193507, 100503997432266 | 0.4-1.0 | 0 -> 15 | grey #7e7e7e, alpha 0.45 by 6 percent of life |
| side puff (`g`, 2.3 studs off-axis) | shock1, wind, ParticleEmitter1 | 101862460790584, 70553384752044, 14101024770 | 0.09-0.3 | 0 -> 8-19 | white |

Value structure in time: 1-6 frames of saturated, non-additive violet (negative LightEmission keeps the hue instead of
blowing to white) -> 0.1-0.3 s additive violet -> up to 1 s of faint grey. `Imaginary` emits 15 copies of one frame
on top of each other, which multiplies opacity rather than adding shapes.

The part is rolled -90 deg and yawed 180 deg relative to the root so the disc plane, authored facing "up", stands in the
swing plane in front of the character.

## 6. Sound
`Startup` at 1.5x pitch at the launch position; `SlashAudio` at volume 7 on the cut. Nothing per blink.

## 7. Scripting technique
- **Clone once, re-emit.** The first torso burst clones the emitter set onto the Torso and stores the clones; later
  bursts just emit the stored clones again. Six bursts cost one clone.
- **Short follow, then release.** The slash is world-space but re-snapped to the root for 4 steps of 0.015 s so it does
  not detach while the character is still sliding, then it stays where the cut happened.
- **Status gates** before each stage, including a dedicated "disable effects" tag that can also delete the slash.

```lua
--!strict
local function makeReemitter(templates: { Instance }, host: BasePart, lifetime: number): () -> ()
	local live: { Instance } = {}
	return function()
		if #live == 0 then
			for _, template in templates do
				local copy = template:Clone()
				copy.Parent = host
				table.insert(live, copy)
				task.delay(lifetime, copy.Destroy, copy)
			end
		end
		for _, fx in live do
			emitAll(fx)
		end
	end
end

local function followBriefly(fx: BasePart, root: BasePart, offset: CFrame, steps: number, interval: number, cancelled: () -> boolean)
	for _ = 1, steps do
		if cancelled() then
			fx:Destroy()
			return
		end
		fx.CFrame = root.CFrame * offset
		task.wait(interval)
	end
end
```

## 8. Why it works / what to steal
- Clear three-act read in 0.85 s: launch puff (grey), travel (black lines + ghosts), cut (violet). One hue, used once.
- A dedicated glint 0.27 s before the hit gives counterplay and anticipation at a cost of 13 particles.
- Sub-0.1 s impact frames with negative LightEmission, then additive body, then grey residue.
- Erratic multi-key size curves give hand-drawn smear energy without flipbooks.

Flaws: the 0.2 s blink interval ignores `Speed`, so at other speeds ghosts drift out of sync and can continue after
the slash; the re-emit list is cleaned after 3 s by a timer while the closure could still be called (safe here only
because the loop ends at 1.2 s); `task.wait(0.015)` cannot run faster than a frame, so the follow lasts 4 frames
(0.067 s at 60 fps), not 0.06 s; the start sound is left at the launch point; several unused requires; volume 7.

## Rules
1. Dash start: air ring at 0, ground dust at +0.1, thin rings at +0.15.
2. During fast travel use afterimages every 0.2 s (0.25 s fade) and black, 0.05-0.15 s speed lines; no shake.
3. Telegraph a blade attack with a 0.7 s glint (Brightness 35, ZOffset 10) about 0.25-0.3 s before the cut.
4. Slash = 1 particle per arc texture, fixed rotations, LockedToPart; 0.01-0.1 s impact frames with LightEmission
   -1 to -3, 0.1-0.3 s additive body, 0.4-1 s grey residue.
5. Re-snap a world-space slash to the character for 3-4 frames, then let go.
6. Clone repeated attachment bursts once and re-emit.
7. Divide every wait, including loop intervals, by the animation speed.

## Anti-patterns seen
- Mixing speed-scaled and unscaled waits in the same choreography.
- Sound played at a fixed world position for a move that travels.
- Timer-based cleanup of objects a live closure still references.

## Gaps
- Emitter `22` carries `RepeatCount=2` / `RepeatDelay=0.06` and one crescent carries `EmitType` / `isHaki`
  attributes; the documented emit helper does not read them, so repeat behaviour is unconfirmed.
- `AirSlicerUpgradeSignal` is queried and discarded: an upgrade variant appears to have been removed.
