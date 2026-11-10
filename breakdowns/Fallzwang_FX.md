# Fallzwang_FX

**What the player sees:** the caster's whole body flashes with a blue see-through highlight for about 0.65 s while a small blue-and-white spark burst pops at the right hand and blue embers drift up from the arm. It is a startup tell: "this hand is charged".

**Category:** aura / startup tell. Script 47 lines, 68 instances: 1 Highlight, 64 emitters, 2 attachments, 1 folder. No sound, mesh, beam or shake.

## Timeline

Arguments (a single table, no context argument): `string` (state name; only `"Startup"` is handled), `model` (the caster's character), `speedMulti` (default 1).

| t (s) | what fires | values |
|---|---|---|
| 0 | Clone `Highlight` into the character with fill and outline transparency forced to 1 | scheduled destroy at 0.85 s |
| 0 - 0.2 | Tween highlight in | Fill 1 -> 0.4, Outline 1 -> 0.4, 0.2 s, default Quad Out |
| 0.066 / speedMulti | Clone every child of `ArmEffects` into `Right Arm`, emit | each clone destroyed 3 s later |
| 0.066 | all bursts (EmitDelay 0) | 39 emitters in `ChargeFinish`, 27 in the second attachment, 3 loose on the arm |
| 0.066 - 0.076 | second attachment's emitters stay Enabled | EmitDuration 0.01 on all 27 (one extra frame of rate emission) |
| 0.35 - 0.65 | Tween highlight out | both transparencies -> 1 over 0.3 s |
| 0.85 | Highlight destroyed | 0.2 s after it became invisible |
| about 1.1 | last ember gone | `Orb` / `Embers` life 0.44-1.04 s |
| 3.07 | emitter clones destroyed | |

Total: 0.65 s highlight, 0.4 s hand burst, 1.1 s embers.

Only the hand burst scales with `speedMulti` (0.066 s is 4 frames at 60 fps, the animation frame where the arm is in position, inferred). The highlight timings are fixed.

## Camera, screen and lighting

- **Highlight** (the only "lighting"): FillColor RGB (0.32, 0.59, 1.0) at transparency 0.4, OutlineColor (0.74, 0.85, 1.0) at 0.4, DepthMode Occluded. In 0.2 s, hold 0.15 s, out 0.3 s. Why: a whole-body tint is the largest possible silhouette cue and costs one instance; Occluded depth keeps it from showing through walls, so it cannot leak position. Fast in / slower out makes the onset the readable event. Fill never goes below 0.4, so the character's own shading stays visible.
- No shake, FOV, blur or light: this is anticipation, the payoff effect carries the camera work.

## Mesh VFX

None.

## Particle stack

Palette: saturated blue `#2b65ff` for the charge, lighter `#5c86fd` / `#75a2fe` / `#7e9bff` for embers, neutral greys `#808080`-`#979797` at LightEmission 1 for the white pop. Sprites are small (1.4 to 5 studs) because the effect lives on a 1x2x1 arm.

### A. Embers on the arm (3 emitters parented to the arm part itself, so they spawn across its volume)

| emitter | tex | count | life (s) | speed / drag / accel | size | Brightness / LE | notes |
|---|---|---|---|---|---|---|---|
| `Orb` | 87961455027511 (8x8 OneShot) | 15 | 0.44-1.04 | 2.4-31.8 / 6.7 / (0, +8.8, 0) | 0 -> 0.25 at 0.05 -> 0.28 -> 0 | 22 / 0.15 | RotSpeed +-535; opaque to 0.59 then fades |
| `Embers` | 87961455027511 (8x8) | 15 | 0.44-1.04 | same | 0 -> 0.26 at 0.06 -> 0 | 15 / 0.25 | |
| `Embers1` | 128104697583733 | 15 | 0.28-0.46 | 2.9-38 / 8 / (0, +6.3, 0) | 0 -> 1.25 at 0.11 -> 0, Squash 0.5 -> 0 | 50 / -3 | VelocityParallel streaks; LE -3 with Brightness 50 = hard saturated colour, not glow |

Wide speed range (2 to 38) with Drag 6.7-8 spreads the 45 specks from 0.3 to about 5 studs, and upward acceleration 6-9 makes them rise after they stop: energy that leaks off the arm.

### B. `ChargeFinish` (attachment at y = -1.15, just past the fist; 39 emitters)

| role | emitters | tex | count | life (s) | size | Brightness / LE | notes |
|---|---|---|---|---|---|---|---|
| blue pop | `ColorChange` x3 | 18143597709 (4x4), 70574682513107, 79011503859879 (4x4) | 3, 3, 2 | 0.10-0.26 | 1.4 -> 2.03 / 1.86 -> 0.44 -> 2.21 | 10-25 / 1 | Locked; one with Squash 3 -> -1.8 -> 0.37 -> -3 (flickers between tall and wide) |
| blue flipbook rings | `ColorChange` x6 | 15642850379 (50 fps), 75499158209761 (33 fps), 138949781338061, 95444149177305, 79011503859879 | 1-3 | 0.19-0.63 x TS 0.7 | 0 -> 1.75-2.8 | 15 / 1 | VelocityPerpendicular with EmissionDirection Left: discs facing along the arm's side axis; RotSpeed -47 to -235 |
| soft rings | `ColorChange` x2 | 135535427438365, 115277291970389 | 1, 2 | 0.34-0.52 | 0 -> 1.97-3.0 | 2 / 1 | ZOffset -0.5, start transparency 0.76-0.84: a faint backing |
| specks | `ColorChange` | 8511527728 | 25 | 0.28-0.37 | 0 -> 0.29 at 0.01 -> 0 | 15 / 0.5 | Speed 8.5-14.9, Drag 9.6, spread 360: a 1-stud spark ball |
| starburst | `ColorChange` | 14355738489 (4x4) | 6 | 0.28 | 0 -> 4.81 | 15 / 0.5 | ZOffset 5: the largest blue element |
| spin flash | `ColorChange` | 16030531648 (4x4) | 2 | 0.07-0.09 | 1.06 -> 1.41 | 15 / 1 | RotSpeed 320-854, transparency 1 -> 0 (fades IN over 5 frames then dies) |
| white wind | `Wind`, `Splash2`, `cresc`, 6 `wind`, 2 `smoke` | 15602659755, 17077942641, 17433812238, 95752524558827, 111453160791180, 95143770508905, 74406026456360, 94660750010418, 85563186076856, 91230378159183, 74149687949243 | 1-6 | 0.07-1.05 | 0 -> 2-3.8 | 0.3-3.6 / 0-1 | all start at transparency 0.58-0.9: barely-there air disturbance |
| shock rings | `shock` x5, `shockwave5` | 124692159307028 (black, Brightness 15), 92949373282527, 74406026456360, 87860081484419, 70395408679231, 15056677063 | 1-3 | 0.24-1.87 | 0 -> 1.9-6.0 | default / 1 | grey and one black ring; `shockwave5` is the widest at 6 studs, start transparency 0.65 |

### C. White pop (attachment at y = -0.6, forearm; 27 emitters, all Locked, all EmitDuration 0.01)

The house hit kit recoloured grey: `Blurred Flare` (105427977618886, life 0.23, 0 -> 4.7, ZOffset 5), 2 `glow` (1075864321, life 0.14 and 0.44, 0 -> 2.5), 5 `RING` (131811029570995 x2, 126982940951474, 118472799477300, 12099390065; life 0.22-0.51, 0 -> 1.6-3.5, Drag 10, two with Brightness 0 as dark twins), 2 `iMpshock` (84853368882512, 102252812451827; life 0.07-0.11), 3 `circle2` (7185003058, 86530048445971, 107620808130817; ZOffset 6.08; transparency 0.5 -> 0.04 at 0.04 -> 0.94 at 0.06: visible for 2% of life, a 1-frame ring), `Star` (112336978601260, life 0.19 x TS 0.8, 0 -> 5, Rotation 45, RotSpeed 365), spinning flares `2` x5 (125086710725926, 130395220843022, 96753220091910, 86281698946849; life 0.05-0.17, 4.3 -> 1.3 or 0 -> 2.8 -> 1.5, RotSpeed 131-459), `3` / `4` / `5` (11037291253, 10149702982 black, 8512404223), `Circle2` (16877839414), `flare` (75291700184033).

Sizes are 1.3 to 5 studs, lives 0.05 to 0.5 s, Brightness 5-25, ZOffset 1-6. Why grey not white: at LightEmission 1 and Brightness 15-25 a `#8f8f8f` sprite already clips to white at its centre while its edges stay translucent, so the blue layers underneath tint the rim.

## Beams / trails

None.

## Sound

None in the module.

## Scripting technique

- **Fade-in highlight from a template:** the template stores the target transparencies; the clone is set to 1/1, tweened to the template's values, and a delayed second tween returns it to 1/1. The values are authored on the instance, the script only owns timing.
- **Cloning emitters straight into a limb:** children of the `ArmEffects` folder are either loose emitters (they inherit the arm as emission volume) or attachments (their offset is in arm space: -1.15 = fist, -0.6 = forearm). Parenting to the limb makes the burst follow the arm through the animation; `Locked` on the pop layers keeps them glued while the embers are left free to trail.
- State switch by string argument, single state implemented.

```lua
local TweenService = game:GetService("TweenService")

-- Flash a Highlight in and out using the template's own transparencies as the target.
local function flashHighlight(template: Highlight, character: Model, fadeIn: number, hold: number, fadeOut: number)
	local highlight = template:Clone()
	highlight.FillTransparency = 1
	highlight.OutlineTransparency = 1
	highlight.Parent = character
	TweenService:Create(highlight, TweenInfo.new(fadeIn), {
		FillTransparency = template.FillTransparency,
		OutlineTransparency = template.OutlineTransparency,
	}):Play()
	task.delay(fadeIn + hold, function()
		TweenService:Create(highlight, TweenInfo.new(fadeOut), {
			FillTransparency = 1,
			OutlineTransparency = 1,
		}):Play()
	end)
	task.delay(fadeIn + hold + fadeOut + 0.2, highlight.Destroy, highlight)
end
```

## Why it works / what to steal

1. A startup tell needs one large cheap cue (full-body highlight, 0.2 in / 0.15 hold / 0.3 out) and one precise cue (hand burst under 5 studs). The first is seen from 100 studs, the second tells which limb.
2. Delay the precise cue by 4 frames (0.066 s) so it lands when the pose is reached, and scale only that delay with animation speed.
3. Layer by colour temperature: neutral grey-white pop (lives 0.05-0.23 s) over saturated blue rings (0.2-0.6 s) over light-blue embers (0.4-1.0 s). Shortest is brightest.
4. Embers: 15 per emitter, size 0.25-0.28, Speed 2-32, Drag 6.7, upward acceleration 8.8, life 0.44-1.04. They carry the effect for the second after the flash.
5. Scale the house hit kit down (rings 1.6-3.5 studs instead of 3.7-6.8) rather than authoring a new kit for a small effect.
6. Occluded highlight for anything that tags a player.

## Flaws / anti-patterns

- 64 emitters for a sub-5-stud, sub-second burst; roughly a third start at transparency 0.6-0.9 and add little.
- Emitters are all named `ColorChange`, `2`, `shock`, `wind`: no role in the name.
- The highlight timings ignore `speedMulti`.
- `Right Arm` is indexed without a guard (R6 only).
- A new Highlight per cast: more than 31 simultaneous highlights stop rendering, so many casters at once can drop each other's tell.
- No distance cull.

## Gaps

- Only `"Startup"` exists; the hit / release visuals of this ability live in other modules not in this batch.
