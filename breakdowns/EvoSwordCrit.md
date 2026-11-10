# EvoSwordCrit

## 1. What the player sees
Two blue sword arcs sweep around the caster 0.38 s apart (the second one 2 studs further forward and about 14% bigger),
then 1.1 s later the blade comes down and a small orange-sparked ground impact with dust lands 6.8 studs in front.
Category: **slash combo ending in a slam** (melee critical attack). Pure particles: 85 emitters, no meshes, beams,
trails or lights.

Fire params: `Character`, `Speed` (animation speed; divides both waits).

## 2. Timeline
`s` = `Speed`. Seconds after Fire.

| t | what fires | values |
|---|---|---|
| 0 | `SlashModel1` cloned, pivoted to the root CFrame, emitted | 20 emitters, all EmitCount 1-5, no delays; destroyed after 2 s |
| 0.383/s | **Gate**: status `CritActive` must still exist, else stop | |
| 0.383/s | `SlashModel2` cloned, pivoted to root CFrame * (0,0,-2), emitted | 20 emitters, same recipe, sizes x1.14; destroyed after 2 s |
| 1.483/s | **Gate** `CritActive` again | |
| 1.483/s | `slam` part cloned to root CFrame * (0.35, -2.8, -6.8), emitted | about 45 emitters; destroyed after 5 s |
| 1.483/s | Shake at the slam position | duration 0.25, intensity 30, range 50 studs |
| 1.483/s | Sound `ReboundHit` on the slam part | snd 4307215980, volume 1.1 |
| 1.603/s-ish (+0.12) | 4 emitters under `HIT` (EmitDelay 0.12) | late white impact rings 1 stud above the ground |
| 1.483/s + 5 | slam destroyed | longest particle life is 4 s (ground smoke) |

Total at speed 1: 1.48 s of action, residue until about 5.5 s, last cleanup at 6.5 s.

Why these times: 0.383 and 1.1 are keyframe times of the swing animation (two cuts, then the overhead blow). The
slash models are fired on the frame the blade passes, so no anticipation effect is needed; the long 1.1 s gap is the
animation's own wind-up and stays visually empty so the slam reads as a separate, heavier beat.

## 3. Camera, screen and lighting
- One shake only, on the slam: duration 0.25 s, intensity 30, range 50. The two slashes have **no shake**. Reserving
  the shake for the last beat makes the combo escalate; intensity 30 is the "medium ground hit" value in this batch
  (15 = wind-up, 30-40 = slam, 50 = finisher or blast).
- No light, FOV, blur or colour effect. A crit that happens every few seconds stays cheap and does not fatigue the
  camera (inferred).

## 4. Mesh VFX
None. Each arc is a stack of flat flipbook sprites.

## 5. Particle stack

### 5.1 The slash arc (SlashModel1 / SlashModel2)
Layout: a `Root` part (0.1 stud cube, the PrimaryPart, yawed -90 so the model's forward matches the character's) and
one invisible 4x1x2 part 0.6 studs in front of the root at root height. The part is rolled about 177 degrees and
pitched 1.2, and its three attachments add a 10.5-13 degree roll (the third adds a 28.6 degree yaw and -168.6 roll).
Result: a nearly horizontal disc around the torso, tipped about 10-13 degrees so it is not a perfect flat ring.

Every emitter uses `Orientation = VelocityPerpendicular` with speed 0-5 studs/s, so each particle is a flat sprite
lying in the attachment's plane; the arc shape comes entirely from the **texture** (a 4x4 one-shot flipbook of a
crescent sweeping round) plus the fixed `Rotation` value that aims the crescent, and `RotSpeed` that sweeps it.

| role | emitters | tex | N | life (s) | size start > end | Rotation / RotSpeed | colour, LE, Brightness |
|---|---|---|---|---|---|---|---|
| Hard core arc (the blade edge) | `SlashMain` x2 | 13780268621, 93307908514793 | 1 | 0.051-0.065, TimeScale 0.4 (so about 0.13-0.16 real) | 0 > 8.1-9.2 | 135 / -465; 15 / -275 | #2c42c3 LE -1 B15; #3352ff > #1b2744 LE 0.5 B15; locked |
| Bright arc bodies | `Slash` (5), `slash`, `slash3`, `slash4`, `slash5`, `Top`, `Ring` | 17069521113, 119657557464393, 130066848223967, 85708109446340, 73169172315561, 73427908483012, 106601009593513, 86527289910023 (model 2: 128185347750232, 97793708029625), 77207280746839, 16734954586, 18494143421 (2x2) | 1 (2 and 5 on two layers) | 0.08-0.48 | 0 or 3-7 > 7.4-10.6 | fixed rotations -100, -65, -15, 20, 75, 90, 105, 130, 160, 165, 180; RotSpeed -565 to +1446 | blues #2b6bff, #406dff, #3e71ff, #4677ff, #4aa8ff, #3e95ff, #346cd4, #2d6bad; LE -1 on most with Brightness 4-55; LE 1 with Brightness 2-5 on three |
| Black arc (shadow twin) | `Slash` | 97024378147759 | 1 | 0.342 | 0 > 10.6 | 70 / 0 | #000000, LE -1, Brightness 0 |
| White wind trails | `Wind` x2, `wind` x2 | 94481555998611, 88258165836295, 102711098260047, 106482329762607 (model 2 adds 90778623200945, 114387060312503) | 1-3 | 0.12-0.67 (model 2 up to 1.83) | 0 > 9.3-12 | RotSpeed -870 to +198 | white, LE 1 (one at 0.1), transparency starts 0.94, dips to 0.52 at 10% |
| Dark wind | `BeautifulWind` | 101158525183138 | 1 | 0.3-0.9 | 0 > 7.5 | RotSpeed 296-692, shape Inward | #313131, LE 0.5, Brightness 0 |

Sizes in SlashModel2 are the same list multiplied by about 1.14 (9.475 > 10.8, 10.147 > 11.565, 8.107 > 9.24).

Why each choice:
- **VelocityPerpendicular + speed about 0**: the sprite is pinned in a world plane instead of billboarding, so the arc
  has real perspective: from the side it is a thin line, from above a ring. A billboarded slash always faces the
  camera and looks pasted on.
- **Fixed `Rotation` per layer, 11 different angles**: each layer shows the crescent at a different phase of the
  sweep, so one frame already shows a 200-300 degree fan. `RotSpeed` of 150-1450 deg/s then rotates each layer during
  its 0.1-0.3 s life (15-150 degrees of sweep), which is the motion of the cut. Layers spin in both directions
  (negative and positive RotSpeed), giving a shearing look rather than one rigid spinning disc.
- **Lifetime ladder**: core 0.05-0.07 s (2-4 frames) > bright bodies 0.1-0.3 s > wind 0.4-0.7 s (up to 1.8 in the
  second slash). The eye gets a hard blade line first, then colour, then air. This is the cheapest way to get an
  "impact frame then decay" feel from a single Emit call.
- **Size 0 > 8-12 studs over life**: the arc expands outward from the body as it fades, which reads as the cut
  travelling outward. Radius 4-6 studs is about one sword length beyond arm reach.
- **Negative LightEmission with Brightness 15-55** on the blue bodies: alpha-blended (they occlude the background) but
  multiplied bright, so the blue stays blue. The three LE 1 layers add the white-hot highlight on top. The black
  twin (LE -1, Brightness 0) sits underneath and gives the arc a dark edge so it is visible on a bright sky or snow.
- **TimeScale 0.4 on the core**: the flipbook and RotSpeed of that emitter run at 40% speed so a 0.05 s authored life
  lasts about 0.13 s and the -465 deg/s spin is really -186 deg/s. It is a way to retime a layer without re-authoring
  every curve.
- **ZOffset 0.003 / -0.002 / -0.04 / 0.4 / 0.5 / 1 / 2**: tiny offsets only fix draw order between co-planar sprites
  (they would z-fight in sort order otherwise); wind gets +1 to +2 so it draws over the colour.
- **Second slash 2 studs forward and 14% bigger**: escalation inside the combo, and it matches the step forward in
  the animation (inferred).

### 5.2 The slam (root * (0.35, -2.8, -6.8))
-2.8 Y puts the part 0.2 studs above the floor for a standard character (root centre is 3 studs up); -6.8 Z is the
blade tip reach; +0.35 X follows the right-hand swing. The part is yawed 90 degrees.

| role | emitters | tex | N | life | speed / drag / accel | size | look |
|---|---|---|---|---|---|---|---|
| Hot core | `A` | 71699981224354 (4x4) | 1 | 0.2 | 0 | 2.4 > 5.3 | #ff3c0b, LE 1, Brightness 25 |
| | `Circle` | 92650855096680 | 3 | 0.06-0.11 (TimeScale 0.75) | about 0 | 0 > 13.4 | #ff4c2c, B15, RotSpeed -700 to -1050, flat |
| | `Spec` | 17826438728 (4x4) | 1 | 0.2 | 3-4.6 | 3.7 > 7.4 | #ff3f26, B15, RotSpeed -1709 |
| | `marrimpact` | 131296472639181 | 1 | 0.15 | 0.1 | 15.2 > 4.7 | white, VelocityParallel, rot -90, squash 0 > 1.98: a vertical spike that collapses |
| | orange glow | 76262910127349 | 1 | 0.415 | 0.13 | 0 > 14.5 | #ef6b28, LE 1, B2, locked |
| | `Lines` (3 studs up) | 84981568636086 (4x4) | 1 | 0.16-0.24 | 5.3 / 3 | 0 > 8 at 17% > 0 | #406dff > near black, LE -5, Brightness 125, VelocityParallel, rot -90 |
| Delayed impact rings (`HIT`, +0.12 s, 1 stud up) | 4 emitters | 128235210724656, 73531104568739, 126921413186417, 88052435473689 | 1-3 | 0.085-0.2 (one 1.3-1.7) | about 0 | 0 > 10-13; flash 3.2 > 9.1 at 29% > 0 with ZOffset 10 | white, flat |
| Sparks | `Spark` x2 | 108441872075772, 129831763599539 | 2, 8 | 0.2-0.4 | 35-62 / 7 / -26 and -52 | 3.8 > 0 | #ff3c0b, LE 1, B 7-15, VelocityParallel, emitted from Bottom with 360 spread |
| | `Spark3` | 124478322824231 | 15 | 0.2-0.4 | 41-82 / 7 / -37 | 0 > 1.3 at 10% > 0 | #ff8258 > #ff8b3d, B10, Front, spread 90 |
| | orange embers | 125004050174845 | 10 | 0.3-0.8 | 6-40 / 6 / -29 | 0 > 4.3 | #ff4c2c, **Brightness 65** |
| | `C1`, `C2` blue chips | 10213978205 | 14, 8 | 0.36-1.27 | 20-98 / 6.4 | 0.5-0.9 > 0 | #3e7bff, LE -0.5, B12 |
| Ground rings / wind | `coloredblruwave`, `cres s`, `cres`, `blurrycirlceude`, `Impact405`, `Impact435`, `cartoonsmoke`, `shockwave5`, 3x `Wind`, grey ring, 2 under the low attachment | 119469865097672, 17717027574, 115919260600406, 13276318464, 14049993216, 85481342477675 (4x4), 15268080306, 97686541749281, 78640699743223, 73884539912486, 73236450625992, 85674344815751, 116494857437710 | 1-3 | 0.11-2.1 | 0-10 / 0.7-5 | 0.3-5 > 6-26 | greys #8c8c8c-#c8c8c8, flat (VelocityPerpendicular), RotSpeed up to 336 |
| Debris | `Rock` x2 | 117426125902934, 13747235665 (2x2 flipbook) | 8 each | 0.26-0.77 and 1-3 | 10-47 / 2-3 / -50 and -11 | 0 > 0.35-0.4 > 0 | grey, LE -1 on one, transparency 0.32 > 0.15 |
| Dust / smoke | 4x `Smoke` under an attachment, 2 loose `Smoke`, `ahahhahasmoke`, small dark puff, `specs` | 129636738423942, 140112533856157, 8527116276, 125269739475073, 140624716594147, 104565188420017, 109706700091445, 10077113527, 104907823265954 | 1-13 | 0.4-4 | 0.4-45 / 2-5.25 / -2.7 to -32 | 0 > 2.4-6.2 | greys #5b5b5b-#8c8c8c, LE 0.3-0.4, LightInfluence 0.5, TimeScale 0.5-0.8, squash 0 > 0.4-1.5, some `FacingCameraWorldUp` |
| Forward wind (attachment pitched 6.7 degrees) | 3x `wind` | 88258165836295 (4x4), 125414668553476 | 1 | 0.8-2.9 | 10-34 / 6-11 | 0 > 5.9-8 | #464646, LE 1, flat |

Why:
- **Colour switch from blue (slashes) to orange (slam)** with a few blue chips (`C1`/`C2`) left in: the orange says
  "metal hit ground, sparks", the blue chips tie it back to the weapon. A third colour would break the identity.
- **Sparks with gravity -26 to -52 and drag 7**: they leave at 35-80 studs/s, stop within about 5-10 studs and fall.
  Short life (0.2-0.4 s) keeps them as a flash of streaks, not a fountain. Size 3.8 > 0 linear on a parallel-stretched
  sprite makes each spark a tapering line.
- **Brightness 65 on 10 embers, 125 on one `Lines` sprite**: a few very hot pixels create bloom highlights; they are
  small (under 4.3 studs) or single-count so the screen does not clip.
- **Dust**: slow (TimeScale 0.5-0.8), LightInfluence 0.5 so it picks up scene lighting, squash rising to 1.3-1.5 so
  puffs stretch vertically as they rise, negative Y acceleration so they arc back down. Life 2-4 s on the loose
  `Smoke` (13 particles) is the lingering residue; the 5 s cleanup is sized for it.
- **+0.12 s delayed white rings**: a second, softer pulse after the first frame. Two pulses 0.12 s apart read as
  "hit, then the ground answers" and stop the impact from being a single-frame pop.
- **`FacingCameraWorldUp`** on three dust layers keeps tall puffs upright from any camera angle.

Dead data: the dust emitters carry `UseCastColor`, the rocks `GroundColor` and `Material_Blacklist = Water`, and every
emitter carries `TimeScale_Start/End/Duration`. Nothing in this module (or the plain emit helper it uses) reads them,
so dust is always the authored grey, even on grass, sand or water. These attributes come from a ground-sampling emit
pipeline that this module does not call.

## 6. Beams / trails
None.

## 7. Sound
One sound: `ReboundHit` snd 4307215980, volume 1.1, parented to the slam part at the impact frame. The two slashes
are silent in this module (the swing sounds are played by the weapon/animation code elsewhere) (inferred).

## 8. Scripting technique
- One local `createSlash(isSecond)` function clones the model, pivots it to the root CFrame (second: 2 studs
  forward), parents it to the debris folder, schedules a 2 s destroy and bursts every emitter by its `EmitCount`.
- The models are placed once and not welded: a 0.1-0.3 s arc does not need to follow the character, and a
  world-fixed arc makes the character's own motion visible against it.
- The script yields with `task.wait(time / Speed)` between beats and re-checks the `CritActive` status marker after
  each wait, so a stagger or cancel removes the remaining beats.
- The slam uses a fixed local offset from the root, no floor raycast.

```luau
--!strict
type Beat = { at: number, play: (root: BasePart) -> () }

-- Runs animation-synced beats; `at` values are keyframe times at animation speed 1.
local function runBeats(character: Model, speed: number, statusName: string, beats: { Beat })
	local rootPart = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local status = character:FindFirstChild("Status")
	if not rootPart or not status then
		return
	end
	local elapsed = 0
	for index, beat in beats do
		local waitTime = (beat.at - elapsed) / speed
		if waitTime > 0 then
			task.wait(waitTime)
		end
		elapsed = beat.at
		if index > 1 and not status:FindFirstChild(statusName) then
			return -- move was cancelled between beats
		end
		beat.play(rootPart)
	end
end
```

## 9. Why it works / what to steal
- The arc recipe: about 20 single-count flat sprites, 11 fixed rotation phases, counter-rotating RotSpeeds, lifetime
  ladder 0.05 > 0.3 > 0.7 s, blue alpha-blended bodies + 3 additive highlights + 1 black twin + white wind.
- Escalation by numbers: slash 1 (size 1.0, no shake) > slash 2 (size 1.14, 2 studs forward) > slam (new colour,
  shake 30, sound, 5 s residue).
- Count discipline: nothing above 15 particles per emitter; most are 1. Total burst for a slash is about 30 particles.

Flaws:
- Slam position ignores terrain height and walls (fixed -2.8 Y, -6.8 Z).
- Ground-colour and cast-colour attributes are authored but dead here; dust never matches the floor.
- Second slash clone is parented then pivoted a second time (harmless double placement).
- Mixed cleanup helpers (project helper for slashes, engine Debris service for the slam).
- No distance culling: every client plays all 85 emitters regardless of range.

## 10. Rules
1. Build melee arcs from flat (`VelocityPerpendicular`, speed about 0) one-shot flipbook sprites, EmitCount 1, and give
   each layer its own fixed Rotation so one frame shows the whole fan.
2. Spin layers 150-1500 deg/s in both directions; never one direction only.
3. Lifetime ladder: core 0.05-0.15 s, colour 0.1-0.3 s, wind 0.4-0.8 s.
4. Add one black, non-emissive copy of the arc under the coloured ones.
5. Tip the arc plane 10-15 degrees off horizontal; a perfectly level ring looks mechanical.
6. Escalate repeated beats by 10-15% size and a small forward offset; keep shake for the last beat only.
7. Ground hit after a blade: orange sparks (speed 35-80, drag 7, gravity -25 to -50, life 0.2-0.4), grey dust 2-4 s,
   a second ring pulse at +0.12 s.
8. Cleanup = longest particle life + about 1 s (2 s for arcs, 5 s for the slam).
9. Gate each later beat on a status marker so cancelled moves stop cleanly.

Anti-patterns seen:
- Authoring pipeline attributes (`GroundColor`, `UseCastColor`, `TimeScale_*`) left on emitters that are fired through
  a helper which ignores them: the next builder will assume they work.
- Fixed floor offset without a raycast.
- Unused requires and a RaycastParams that is never cast.

## Gaps
- The swing sounds and the blade trail are not in this module.
- The precise world orientation of the arc plane depends on how the 177-degree roll and the attachment rolls combine
  with each emitter's `EmissionDirection` (Top or Bottom); it is described here as "near horizontal, tipped 10-13
  degrees" from the CFrames, not from a render.
