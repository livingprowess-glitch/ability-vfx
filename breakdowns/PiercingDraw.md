# PiercingDraw

**What the player sees.** On startup the caster flashes white through a full-body highlight while 8 thin grey streaks curve in from around a reference part and converge at a point beside it, a translucent tornado shell drops over them and two neon rings spread and flatten onto the floor with a puff of dust. On the strike a compact grey slash of 8-30 stud flat cards appears at the caster with a ground dust kick.

**Category.** Slash (quick-draw: charge-in + strike), monochrome.

**Size.** Script 107 lines. 91 instances: 2 templates (`StartupModel`, `SlashModel`), a `Highlight`, a `Trail` part with 4 Trails. ~65 ParticleEmitters, 3 Start/End mesh pairs (one SpecialMesh+Decal pair).

**Arguments.** `string` (`"Startup"` or `"Slash"`), `model` (the character), `speedMulti`, `part` (a reference part for the converging streaks, used only by Startup; probably the weapon or sheath, inferred). No distance cull, no character check.

## Timeline

### Entry `"Startup"`

| t (s) | What fires | Values |
|---|---|---|
| 0 | `Highlight` cloned onto the character | fill white, `FillTransparency` and `OutlineTransparency` start at 1, tweened to 0.25 / 0.25 over 0.2 s (Quad Out default); DepthMode Occluded; debris 0.9 s |
| 0 to 0.12/m | Converging streaks | 8 `Trail` parts, one every 0.015/m s (`m` = speedMulti). Each flies 0.35 s along a cubic Bezier into a point 1.25 studs right and 1 stud forward of `part`; debris 0.5 s |
| 0.015/m | `StartupModel` at the character's primary part | debris 4 s. The three mesh pairs are fired explicitly through the mesh-emit utility, then all emitters are emitted once (no authored delays, no durations) |
| 0.015/m | Mesh `Tornado` | 0.79 s |
| 0.015/m | Mesh `4` (ground ring) | 1.23 s |
| 0.015/m | Mesh `Wind` | 1.41 s |
| 0.35 | Highlight fades | both transparencies -> 1 over 0.35 s (done 0.7) |
| ~1.43 | Last mesh ends; dust (up to 3 s life) continues | |
| 4 | Model destroyed | |

Visible length about 1.45 s plus up to 3 s of falling rock specks.

### Entry `"Slash"`

| t (s) | What fires | Values |
|---|---|---|
| 0 | `SlashModel` pivoted to the character's primary part, emitted | all bursts at t = 0, lifetimes 0.02-0.9 s, dust up to 2.4 s; debris 4 s |

The strike is a single frame of emits; all the timing is in particle lifetimes (the brightest cards live 0.02-0.16 s, the body 0.3-0.5 s, dust 0.5-2.4 s).

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Highlight | white fill and outline at 0.25 transparency, in 0.2 s, hold 0.15 s, out 0.35 s; Occluded depth mode | A cheap "glint" on the whole body for the quick-draw stance: the silhouette goes 75 % white, which reads as focus or a flash of steel at any distance and on any skin colour. Occluded mode means it does not show through walls, so it is not a wall-hack tell. The asymmetric 0.2 in / 0.35 out keeps the peak short |

No shake, flash, FOV or light. This is a fast poke and the camera work is left to the hit reaction (inferred).

## Mesh VFX

Root part is about 3 studs above the floor. Offsets relative to the root.

| Layer | Mesh / look | Start | End | Duration, easing | Transp. | Why |
|---|---|---|---|---|---|---|
| `Tornado` | SpecialMesh 15551223919 (twister) on an invisible-cored Neon part; decal 138115543262741 white at HDR x392 -> x100 | 10.1 x 6.8 x 10.1 (mesh scale 0.202, 0.136, 0.202), 1 stud above root | 19.8 x 8.6 x 19.8 (scale 0.396, 0.172, 0.396), 2.95 below root (on the floor), yaw +180 | 0.79 s, part Cubic Out, mesh Sine Out, decal Cubic Out | part 0.6 -> 1 | A wind funnel that drops 3.9 studs over the caster, doubles in width and turns half a revolution: the "drawing in" of air. The HDR x392 decal colour is far above white so it stays bright through the fade instead of greying out |
| `4` (ground ring) | mesh 4920625565, Neon, #edeaea, DoubleSided | 9.2 x 2.8 x 9.0, at root height | 23.9 x 0.001 x 23.2, on the floor, yaw -135 | 1.23 s, Cubic Out | 0.95 -> 1 | Starts as a band around the waist and collapses into a paper-thin 24-stud floor disc while turning 135 degrees: the pressure settling outward. Y scale to 0.001 is what flattens it into a decal-like ring |
| `Wind` | mesh 4681227436, Neon, #f8f8f8, DoubleSided | 6.3 x 5.7 x 6.3, 1.4 below root, yaw 51 | 24.8 x 3.6 x 24.8, same height, yaw -85 | 1.41 s, Quint Out | 0.95 -> 1 | The slowest, widest shell: grows 4x and turns 136 degrees. Quint Out puts almost all motion in the first 0.3 s and then a long creep, so it reads as a gust that lingers |

All three turn in the same direction (negative yaw), so together they read as one swirl. Three different durations (0.79, 1.23, 1.41) stagger the exits. All are 95 % transparent except the tornado (60 %): one dominant shape, two supporting.

## Particle stack

Everything is white, grey or black (no hue), LightEmission between -2 and 1.

### Startup burst (`StartupModel.Startup`, at the root)

| Role | Emitters (texture) | Count | Lifetime | Size | Notes | Why |
|---|---|---|---|---|---|---|
| Star glint | `STAR` (127092616905320) | 1 | 0.08 | 16 -> 0 | transparency 1 -> 0 over its life (inverse fade), ZOffset 3.4 | Grows more opaque while shrinking: a 5-frame twinkle that ends on a point |
| Body rings | `shock` (13276318464), `SHOCK` (116550191623840), `buble` (17721874069) | 2, 2, 1 | 0.1-0.5 | 0.5 -> 10.6-13 | `shock` brightness 0 and LE -0.5 (dark copy) | rings around the body, light and dark versions |
| Floor rings | 10 x `shockwave` on an attachment 2.4 below, facing up (134323380005873, 8904012224, 123667589944968, 114681073274543) | 1 each (one 3) | 0.04-0.42 | 0 -> 6.6-15.3 | speed 1-61, drag 12-34; brightness 0-25; LE -2 to 1; one uses `UseCastColor` | Ten rings of slightly different size, speed and lifetime: one ring that "rings" for 0.4 s instead of a single sharp pop |
| Floor blur | `blurrycirlceude` x2 (119469865097672), `waveblackahaha` (17388026649) | 1 each | 0.07-0.4 | 0.8 -> 15-17 | one bright, two at brightness 0 with LE -1 to -1.5 | dark ground shadow under the rings |
| Dust | 4 x `ParticleEmitter` (132035136984347, 115170437214409), `practicles` x2 | 1-2 each | 0.46-2.4 | 0.7-3 -> 2-9.6 | speed up to 96, drag 2-6, gravity -1 to -33 | `Dust` attribute (ground-colour hint, not read by this script). A low skirt of smoke pushed out 10-20 studs |
| Rock specks | `rock` x2 (104366780293196, 2x2) | 3 each | 0.5-3 | 0 -> 0.34 -> 0 | speed 1.5-17.5, gravity -16, VelocityParallel | tiny falling specks that outlive everything else |

### Slash (`SlashModel.Slash`, cards on attachment `slasha` rolled -25 degrees)

| Role | Emitters (texture) | Count | Lifetime | Size | Notes | Why |
|---|---|---|---|---|---|---|
| Flash cut | `Top` x6 (17202494311, 16216750064, 13780268621, 16734954586), `Color` (88849651346300), `1` (12697203738), `big wh` (16121920335) | 1-3 | 0.02-0.3 | 3-6 -> 7.5-28 | brightness 2.5-21, 4x4 flipbooks, colour white -> black on two | Seven stacked flipbook slash cards at the same angle; the shortest live 1-4 frames. A colour ramp to black lets an additive card fade by darkening |
| Air wake | `air1` (93033686703960), `airspikes` (14355738489) | 1 / 2 | 0.05-0.25 | 2.5 -> 24-30 | transparency 0.8 / 0.95, drag 15-28 | big, almost invisible air distortion around the cut |
| Body | `Slash13` (17069521113), `slash3`, `slash1` (137897922754245) | 1 | 0.35-0.9 | 2.2-2.6 -> 8.3-11.5 | slash1 brightness 0 (dark), slash3 0.93 transparent | the lingering crescent |
| Dark rings | `waveblackahaha`, `blackshocklines`, `blurrycirlceude`, `ahhbluromg` x2 | 1 | 0.08-0.78 | 0.4-0.8 -> 9.4-18 | brightness 0, LE -0.5 to -0.8 | value contrast behind the white cards |
| Residue | `C1` (127940423551603), 2 x `ParticleEmitter` (18527700887, 136186507178613) | 2 each | 0.22-0.42 | 0 -> 10-12 | #888888-#ebebeb | |
| Ground | 3 floor blurs 3 studs below; 6 dust emitters 3.8 studs along the slash axis | 1-2 each | 0.06-2.4 | 0.6 -> 7-12.7 (blur), 1-3 -> 3-9.6 (dust) | same recipes as the startup dust | the kick-up at the feet |

About 45 particles for the slash. Sizes stay 8-30 studs: a melee poke, not an AoE.

## Beams and trails

| Item | Values |
|---|---|
| `Trail` part template | 1-stud invisible part with attachments 1.29 above and 1.97 below centre (3.25 studs apart) and 4 Trails |
| Trail 1 | tex 114190856259163, colour #2b2b2b, lifetime 0.148, transparency 0.25, width 1 -> 0, LE 1 |
| Trail 2 | tex 125917196462406, white, lifetime 0.296, transparency 0.933, width 0.37 -> 0 |
| Trail 3 | tex 120345290986133, #9f9f9f, brightness 2, lifetime 0.197, transparency 0.62, width 0.52 -> 0 |
| Trail 4 | tex 135807933924564, #7d7d7d, lifetime 0.197, transparency 0.62, width 0.73 -> 0.06 -> 0 |
| Path | start = random offset inside a box of +-8 (right), +-8 (up), +-3 (forward) studs from `part`; end = 1.25 right, 1 forward of `part`; control points at 25 % and 75 % of the line, pushed 3 and 6 studs sideways (random sign); flight 0.35 s, Quad Out; oriented along the tangent |

Four trails with different lifetimes (0.15-0.3 s) on the same pair of attachments give a streak with a dark, short core and a long faint fringe. The box is wide and tall but shallow (16 x 16 x 6): the streaks come from a disc around the caster, not from in front or behind, so they read as being pulled in from the sides. All 8 are spawned within 0.12 s and live 0.5 s, so the whole convergence is over by about 0.62 s.

## Sound

None in this module. Startup and slash sounds come from another system.

## Scripting technique

- **One module, string-switched entries.** `"Startup"` and `"Slash"` share nothing but the module; the server calls each at the right animation moment. This keeps every entry stateless and short.
- **Explicit mesh firing.** The startup model's mesh pairs are direct children, not inside an auto-fire folder, so the script loops over children with a `Start` part and fires each through the mesh utility before emitting particles.
- **Bezier convergence**, the same house recipe as in LetztStil (`breakdowns/LetztStil.md`): NumberValue tweened 0 -> 1, Changed handler evaluates the cubic and orients along a 0.001 look-ahead. Here the duration is 0.35 s, not 1 s, and the moving object carries trails instead of particles.
- **Highlight pulse** by caching the template's transparencies, starting at 1 and tweening to them.
- **Placement.** Both templates are pivoted once to the character's primary part and do not follow.

Generic highlight pulse:

```lua
local TweenService = game:GetService("TweenService")

local function pulseHighlight(character: Model, template: Highlight, fadeIn: number, hold: number, fadeOut: number)
	local highlight = template:Clone()
	highlight.FillTransparency = 1
	highlight.OutlineTransparency = 1
	highlight.Parent = character

	TweenService:Create(highlight, TweenInfo.new(fadeIn), {
		FillTransparency = template.FillTransparency,
		OutlineTransparency = template.OutlineTransparency,
	}):Play()

	task.delay(fadeIn + hold, function()
		local out = TweenService:Create(highlight, TweenInfo.new(fadeOut), {
			FillTransparency = 1,
			OutlineTransparency = 1,
		})
		out.Completed:Once(function()
			highlight:Destroy()
		end)
		out:Play()
	end)
end

-- pulseHighlight(character, highlightTemplate, 0.2, 0.15, 0.35)
```

## Why it works / what to steal

1. **Monochrome on purpose.** White, grey and black only; contrast comes from dark copies (brightness 0, LE -0.5 to -2) layered under bright ones. A neutral palette fits any weapon or skin and makes the startup highlight the brightest thing on screen.
2. **Charge-in = things converge, release = things expand.** Startup streaks fly inward along curves; the slash cards and rings only expand. The direction of motion tells the player which phase they are in.
3. **Three swirl shells with staggered durations (0.79 / 1.23 / 1.41 s) turning the same way.**
4. **Flatten a ring by scaling Y to 0.001** while it drops to the floor.
5. **HDR decal colour (x100-x392)** on a fading mesh keeps it white instead of grey.
6. **Ten near-identical floor rings** instead of one, for a ring that resonates.
7. **Multiple trails on one attachment pair** with different lifetimes for core + fringe.
8. **Full-body highlight at 0.25 transparency for 0.2 / 0.15 / 0.35 s** as the quick-draw tell; Occluded depth mode.

## Flaws / anti-patterns

- No distance cull, no nil checks on `model` or `part` beyond the `part` guard for streaks.
- One Changed connection per streak with a yield inside it (same as LetztStil); with 8 streaks it is harmless but the pattern does not scale.
- Streak spawn spacing (0.015 s) is below one frame, so all 8 spawn on 1-2 frames at 60 fps; the "stagger" exists only at very low speedMulti.
- The trail parts are destroyed at 0.5 s, only 0.15 s after arrival, while trail lifetimes reach 0.3 s: the longest fringe is cut off.
- `Dust` and `UseCastColor` attributes are authored but nothing in this module applies ground colour; dust is always grey.
- The `Highlight` instance is added to the character, so a second cast within 0.9 s stacks two highlights (Roblox also limits the number of active highlights).

## Gaps

- What `part` is (weapon, sheath, hand) is not visible from the client script.
- The mesh utility's default `Decal_StartTransparency` for the tornado decal is assumed to be 0.
