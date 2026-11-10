# Particle stacks: composition, staggering, colour and value

How emitters combine into one effect. Measured over 2,133 emitter parents (82% Attachments, 15% Parts) and 414
top-level effect groups (children of an effect module) holding 14,788 emitters. Numbers from
`_study/tmp/particles/stacks.py` (`stacks.txt`) and `worked.py` (`worked.txt`). Role names follow
`particles.md`. Triples are p25 / median / p75.

## 1. Size of a stack

| Unit | Emitters | Total particles per burst (sum of EmitCount) | Distinct roles |
|---|---|---|---|
| One attachment or part | 2 / 5 / 9 (p90 14) | 5 / 14 / 32 (p90 64) | 1 / 2 / 4 |
| One effect group (e.g. "Impact", "Explosion") | 6 / 18 / 44 (p90 91) | 22 / 59 / 162 (p90 354) | 3 / 5 / 9 |
| One module (whole ability) | 28 / 69 / 140 | | |

An effect group spreads its emitters over 1 / 3 / 7 attachments: typically one attachment at the contact point
with the burst, one on the ground for flat rings and dust, and one or two on the body or weapon for glows and
lines.

Why so few particles: the look comes from 5-9 distinct roles layered, each with 1-15 particles. Doubling
EmitCount adds noise and cost; adding a missing role (a dark layer, a ground ring) adds readability.

## 2. Which roles go together

Presence of each role in groups of 4+ emitters (351 groups): ring 83%, wind 70%, lines 66%, glow 62%, smoke 62%,
sparks 53%, debris 49%, crescent 33%, dust 24%, star 23%, aura 22%, fire 19%, impact flash 19%, slash 19%,
ground mark 16%, lightning 15%, blood 11%.

Share of the emitters in those groups: ring 27%, wind 13%, smoke 12%, lines 10%, glow 9%, sparks 7%, then
2-3% each for debris, crescent, slash, fire, blood, lightning.

Most frequent pairs (share of groups): ring + wind 64%, lines + ring 57%, ring + smoke 55%, glow + ring 54%,
smoke + wind 51%, lines + wind 49%.

Family combinations are spread out (the top one covers only 7%): flat shapes + flash + lines + sparks + debris +
smoke is the canonical full impact; dropping debris gives an energy hit, dropping sparks and debris gives a wind
or dash hit, adding fire or lightning gives the elemental version. **Flat shapes (rings, wind, crescents) are in
almost every stack; everything else is optional.**

The standard impact, as roles:

| Layer | Role | Count | Job |
|---|---|---|---|
| 1 | flat rings 2-4 (one or two dark) | 1-3 each | footprint, scale, direction of the hit plane |
| 2 | wind / crescent 1-3 | 1-3 each | the air pushed out, spin |
| 3 | glow 1-2 + impact flash or star | 1 each | the impact frame, colour bloom |
| 4 | lines 1-2 | 3-15 | speed and direction |
| 5 | sparks | 5-10 | energy scatter, colour |
| 6 | debris | 8-15 | physical weight |
| 7 | smoke + dust 1-3 | 2-15 | residue, aftermath |

## 3. Size and lifetime ladders inside a group

Relative to the median peak size and lifetime of the group's own rings:

| Role | Size vs rings | Lifetime vs rings |
|---|---|---|
| ring | 1.00 (0.80-1.25) | 1.00 (0.60-1.66) |
| wind | 1.00 | 1.66 |
| glow | 0.97 | 0.67 |
| crescent | 0.94 | 1.43 |
| impact flash | 0.94 | 0.49 |
| star | 0.92 | 0.71 |
| slash | 0.87 | 0.77 |
| ground mark | 0.86 | 0.89 |
| lightning | 0.52 | 0.94 |
| fire | 0.47 | 1.71 |
| smoke, dust | 0.45 | 3.1-3.3 |
| lines | 0.41 | 0.80 |
| blood | 0.38 | 1.25 |
| sparks | 0.16 | 2.64 |
| debris | 0.04 | 2.61 |

Reading it: the **big things are short** (flash, glow at about ring size, gone in half to two-thirds of the ring
time) and **the small things are long** (sparks, debris and smoke live 2.6-3.3x as long as the rings). Big and
brief gives the hit; small and lingering gives the aftermath. This inverse relation is the most consistent
structural rule in the data.

## 4. Staggering with EmitDelay

- 107 of 380 groups with 2+ emitters (28%, in 70 modules) use EmitDelay at all. Most stacks fire everything on
  the same frame and let lifetimes and curve timing do the sequencing.
- Where it is used, 4.5% / 10.5% / 24% of the group's emitters are delayed, in 2 distinct steps (53%) or 3 (24%).
- Smallest step: 0.05 / 0.08 / 0.18 s (most common 0.05, then 0.2, 0.1, 0.03-0.04). Largest delay in the group:
  0.08 / 0.15 / 0.2 s.
- Delay as a fraction of the lifetime of the layer that fires at 0: 0.16 / 0.39 / 0.93. The second wave fires
  when the first is about 40% through its life: as the flash fades, not after it.

What gets delayed (in staggered groups, share firing at 0 and median delay of the rest):

| Role | Fires at 0 | Delay when delayed |
|---|---|---|
| ring | 89% | 0.20 s |
| wind, crescent | 89-92% | 0.15-0.17 s |
| lines | 88% | 0.17 s |
| debris | 89% | 0.19 s |
| glow, smoke, slash | 81-90% | 0.10 s |
| sparks, dust, blood | 89-99% | 0.05-0.08 s |
| impact flash, star | 79-89% | 0.5-0.73 s (second hit of a multi-hit) |
| aura | 85% | 1.7-2.5 s (charge then release) |

Patterns:
1. **Echo ring**: a second, usually larger, ring at +0.2 s. The shockwave appears to travel outward in two beats.
2. **Contact then spray**: the flash fires at 0 and its lines, sparks and blood at +0.05 s. 0.05 s is three frames
   at 60 fps: the eye reads the contact first, then the spray, but they still feel like one hit.
3. **Multi-hit**: whole sub-stacks repeated at 0.4-1.0 s offsets for second and third hits.
4. **Wind-up sync**: whole groups delayed 0.1-1.15 s to land on an animation keyframe (a laser stack of 12 beams
   all delayed 1.15 s; a sustained flurry where everything waits 0.1 s and then runs `EmitDuration` 1 s).

Dark layers are delayed as often as bright ones (20% vs 23%): twins fire together.

## 5. Dark layers and value structure

- 80% of groups with 4+ emitters contain at least one dark layer; in those, dark emitters are 12% / 20% / 32%.
- Per-group value mix (median share of emitters): dark 15%, neutral white/grey 42%, saturated 31%.
- 84% of groups contain a neutral layer.
- Twins: 17% of dark emitters sit next to a bright emitter with the same texture in the same parent. Twin pairs
  match on size (dark/bright 1.0, quartiles 0.86-1.15), lifetime (1.0, 0.82-1.2), EmitCount (1.0 on 79%), delay
  (0 difference on 100%) and ZOffset (0 difference on 76%). The bright twin is additive (LE 1 on 52%, 0 on 32%)
  at Brightness 1-8.
- Dark roles: rings 28%, lines 15%, smoke 9%, sparks 9%, wind 7%.

How to read a twin pair (inferred, consistent with every pair checked): the bright additive copy brightens the
background; the dark copy, at the same size and the same moment, darkens it. Where both overlap, a soft edge
darkens while the texture's bright core still punches through, which gives an inked outline and keeps the shape
visible on white backgrounds. Slightly larger dark copies (ratio 1.15-1.5, about a quarter of pairs) make a
visible dark rim.

## 6. Colour

### Hue structure per group
- Chromatic hues per group: 0 (29%), 1 (43%), 2 (21%), 3+ (6%).
- Within the chromatic emitters, the dominant hue holds 87% / 100% / 100%.
- Dominant hue: red 30%, neutral-only 29%, blue 23%, orange 8%, yellow 3%, cyan, purple 2% each.
- Accent pairs where a second hue exists: red + orange (most common by far), blue + cyan, purple + blue,
  yellow + orange, red + blue.

So a stack is **one hue plus neutrals plus dark**. A second hue is a neighbour on the colour wheel (red with
orange, blue with cyan or purple), used on 1-3 small layers (sparks or core). Complementary pairs are rare.

### Where the colour goes
- Big shapes are neutral: rings 67%, wind 78%, crescents 74% white or grey.
- Small layers carry hue: sparks 93%, lines 81%, glow 73%, fire and blood near 100% chromatic.
- Saturated emitters run Brightness 4 / 10 / 15; neutral ones 1 / 1 / 2.

### Gradients
13% of emitters have a colour gradient. Transitions: red to deeper red 22%, red to black 19%, blue to black 10%,
white to black 9%, grey to grey 8%, blue to blue 5%, grey to black 4%, orange to black 3%. Gradients appear on
rings 21%, lines 13%, glow 10%, smoke 10%, sparks 9%.

### Element palettes (start colours of non-dark emitters in modules of that element)

| Element | Core hues (hex) | Neutral / dark partners | Notes |
|---|---|---|---|
| Fire | #ff3c1a, #ff421c, #ff4e18, #ff2a00, #ff5a19 | grey #35373a smoke, #3a0c0c / #670e00 dark ends | gradients orange to #670e00 or black; Brightness 15-45 on sparks and fire |
| Golden fire / star | #ffa33a, #ff8428, #ffaa41, #ffc343 | white rings | orange dominant 55% |
| Blood | #ff3930, #ff3535, #ff4040, #ff0000 | #3a0c0c, #280101, #370206 | 88% red; dark twins at LE -0.5 to -5 |
| Ice | #73abff, #639aff, #5a9cff, #4174ff | white, #000000 accents | blue 71-79% of the module |
| Lightning, blue | #5ba5ff, #55aaff, #7ceeff, #3770ff | white | cyan accent 8-29% |
| Lightning, gold | #f59f42, #ffa131, #b78444 | grey, white | |
| Dark / void | #5939ff, #5f38ad, #874bff, #792bff, #4e13ff | 28-48% dark emitters | purple dominant, blue accent |
| Holy / light | #ffaa33, #ffcc4b, #ffdd53, #4367e2 | white | warm gold or clean royal blue; few dark layers (7%) |
| Toxic / green | #177837, #33ff6d, #26bd35, #48e777 | 41% dark in one module | |
| Earth / ground | #463520, #483a21, #423b35, #988d7e | grey dominant 50%+ | low saturation, LightEmission 0-0.3 |
| Pink / dimension | #ff529f, #ff40ff, #e730ff, #ff58d8 | #011000 near-black | magenta + blue |

Most used exact colours overall: white #ffffff (2,469 emitters), greys #7e7e7e, #747474, #a7a7a7, reds #ff2827,
#ff4e18, #ff4040, blues #2b36ff, #73abff, #5939ff.

### Runtime recolouring
A shared helper recolours a whole effect to a chosen colour by walking its descendants:
- default: every emitter, beam and trail gets the new colour as a constant;
- `FX_ValueMultiplier` (165 emitters; values 1.0 on 57%, 0.58, 0.97, 0.55, 0.39): keep hue and saturation, multiply
  the HSV value, so an authored darker layer stays darker after recolour;
- `BlackGradient` (84): gradient from the colour at 0, a half-black version at 0.8, black at 1;
- `Light` / `Dark` (7): the colour blended 50% toward white or black;
- the `DontColor` tag excludes an instance (used on dark backing layers and neutral smoke).

This is why so many layers are neutral or black: they survive recolouring unchanged, and the coloured layers are
marked so one template serves every element and every player colour.

```lua
-- Recolour an effect template while keeping its value structure.
local function recolor(root: Instance, color: Color3)
	local h, s, v = color:ToHSV()
	for _, d in root:GetDescendants() do
		if d:HasTag("DontColor") then continue end
		if d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") then
			local mult = d:GetAttribute("FX_ValueMultiplier")
			if mult then
				d.Color = ColorSequence.new(Color3.fromHSV(h, s, v * mult))
			elseif d:GetAttribute("BlackGradient") then
				d.Color = ColorSequence.new({
					ColorSequenceKeypoint.new(0, color),
					ColorSequenceKeypoint.new(0.8, color:Lerp(Color3.new(), 0.5)),
					ColorSequenceKeypoint.new(1, Color3.new()),
				})
			else
				d.Color = ColorSequence.new(color)
			end
		end
	end
end
```

Ground-tinted dust: the dispatcher blends dust colour 50% toward the floor material colour at the impact point, so
dust picks up grass, sand or stone without separate templates.

## 7. Worked stacks

Each is one real emitter parent, listed in firing order. Format per layer: role, count, lifetime (s), speed,
size start > peak > end (studs), transparency start > min > end, colour, LightEmission, Brightness, then notable
settings. Values rounded.

### 7.1 Sword clash spark (DefaultBladeSnap, one attachment, 13 emitters, 27 particles)
All fire at 0; the whole attachment stays enabled for 1.2 s (`EmitDuration`).
| Layer | n | Life | Speed | Size | Transp | Colour | LE / B | Notes |
|---|---|---|---|---|---|---|---|---|
| dark ring | 3 | 0.05-0.10 | 0.04 | 0>16.7 | 1>0.82>1 | white | 0 / 0 | Brightness 0 = black; flat |
| wind | 1 | 0.07-0.17 | 2.3 | 0>11.8 | 1>0.87>1 | #a7a7a7 | 1 / 1 | Drag 18.7, LI 0.5, TimeScale 0.67 |
| ring | 1 | 0.10-0.18 | 0.36 | 0>10.5 | 1>0.87>1 | white | 0 / 2 | LI 0.3 |
| impact flash | 1 | 0.05 | 0 | 0>9.9 | 0>0>1 | #ff4415 | 1 / 15 | ZOffset 4, locked |
| line burst | 1 | 0.03 | 0.28 | 0>9.9 | 0>0>1 | #ff4415 | 1 / 15 | VelocityParallel, ZOffset 4 |
| wind 2 | 1 | 0.07-0.3 | 2.3 | 0>9.5 | 1>0.76>1 | #a7a7a7 | 1 / 3 | RotSpeed 296-859 |
| star | 1 | 0.025 | 0 | 9.1>9.1>0 | 0 | #ff7627 > #7c0707 | 0.5 / 10 | RotSpeed 1,210 |
| glows | 2 | 0.12-0.2 | 0.05 | 0>8.5 | 0>0>1 | #ff4415 | 1 / 1 | ZOffset 3 |
| crescents | 4 | 0.1-0.35 | 0.15-1.5 | 0>8.4 | 1>0.87>1 | #a7a7a7 | 1 / 1 | RotSpeed 649, LI 0.5 |
| star sparks | 5 | 0.15-0.25 | 69-161 | 0>2.1>0 | 0>0>1 | #ff4727 | 0 / 30 | Drag 30, gravity -370 |
| sparks | 7 | 0.25-0.5 | 69-161 | 0.17>0.95>0 | 0>0>1 | #ffcf40 > #510d09 | 0 / 20 | Drag 10, gravity -370, VelocityParallel |

Why it works: everything is at most 0.35 s except the sparks (0.5 s): a clash is instantaneous. Neutral grey air
(rings, wind, crescents at 8-17 studs, mostly transparent) is cut by an orange core at Brightness 15 and sparks
at 20-30 that shrink while falling under heavy gravity (-370) and very high drag (10-30): short, hot, metallic.
The Brightness-0 ring at 16.7 studs (largest layer) darkens the background behind the flash for 0.05-0.1 s:
a one-frame black flash under the bright one.

### 7.2 Blood slash spray (BaseFinisher, 11 emitters, 33 particles)
| Layer | n | Life | Speed | Size | Colour | LE / B | Notes |
|---|---|---|---|---|---|---|---|
| splash flipbook | 2 | 0.44-0.7 | 0 | 0.25>9 | #ff4040 | 0 / 0.1 | 4x4, locked |
| ring | 1 | 0.15 | 0 | 0>7.4 | #ff151e | 1 / 1 | camera-facing pulse |
| glow | 1 | 0.18 | 0 | 0>5.9 | #ff151e | 0 / 1 | starts 0.67 transparent, ZOffset 3 |
| dark wind | 1 | 0.33-0.99 | 0.4-13 | 0>5.5 | #ff1e1e | -1 / 0.5 | spins -609..-244 |
| dark puff | 1 | 0.2-0.5 | 0-5 | 2.4>3.7 | #3a0c0c | 0.1 / 2 | |
| dark lines | 6 | 0.09 | 47-107 | 1.8>1.8>0 | #ff1c1c > #2c0505 | -5 / 3 | Drag 47: 1-2 stud flick |
| droplets | 2 | 0.5-1.5 | 7-21 | 0.35>0 | #ff091d | -0.5 / 1 | gravity -11.6, LI 0.5 |
| +0.05 s: line burst | 1 | 0.16 | 0 | 2.3>9.8>0 | #ffb0b0 > #ff0000 | 1 / 5 | ZOffset 3.5 |
| +0.05 s: blood mist | 2 | 0.13-0.27 | 0-8 | 1>5.1 | #ff0000 | 0 / 0.1 | gravity -36, TimeScale 0.5 |
| +0.05 s: dark slash | 1 | 0.025 | 0 | 4.8 | #280101 | 0 / 5 | ZOffset 5, one frame |
| +0.05 s: lines | 15 | 0.15-0.35 | 13-39 | 1>0 | #ffb0b0 > #ff0000 | 0 / 15 | Drag 5 |

Why: two beats 0.05 s apart. Beat one is the cut (ring, glow, dark wind, dark flick lines); beat two is the
spray (pale pink to red lines, mist, a one-frame dark slash on top at ZOffset 5). Blood is LightEmission 0 or
negative everywhere: it must read as pigment, never glow.

### 7.3 Rapid-fire arrow volley, blue (LeichterSturm, 13 emitters, 71 particles)
Everything delayed 0.1 s, then left emitting for 1 s (`EmitDuration` 1) at its Rate: a sustained barrage made of
one-frame layers. Arrows (15, Brightness 100, VelocityParallel, 1.5 > 11.4 studs, 0.15 s), muzzle rings and
wind (0.1-0.4 s), a flare, ring-star, flames with ZOffset -3 (behind), and dot sparks at 134-325 studs/s for
0.1-0.15 s. One hue (#356bff) on every layer; the variety is all in shape and timing.
Why: the volley reads as continuous because every layer is shorter than the gap between emissions; nothing
accumulates into a blob.

### 7.4 Void shatter (Kurohitsugi, 10 emitters, 94 particles)
| Layer | n | Life | Speed | Size | Colour | LE / B | Notes |
|---|---|---|---|---|---|---|---|
| glow | 1 | 0.5 | 0.1 | 8.5>34 | #6427cc | 1 / 3 | ZOffset 2.5 |
| smoke | 1 | 0.54-0.88 | 48-143 | 0>33 | #6427cc | 1 / 0.1 | Drag 11.8, rises +21.6 |
| dark shocks | 3 | 0.3-0.4 | 0.3-15 | 0>30.5 | #6427cc | -1 / 22 | flat, locked |
| dark specs | 11 | 0.3-0.4 | 0-59 | 10>20 | #6427cc | -1 / 1 | ZOffset 5 |
| mist | 2 | 0.33-1.58 | 40-74 | 13 | #7053ff | 1 / 2.5 | |
| crack shards | 25 | 0.4-0.5 | 72-176 | 0>6.9>0 | #3e48ff | 0 / 15 | gravity -154, Drag 6 |
| glitch | 24 + 4 dark | 0.05-0.3 | 150-185 | 0>6.7>0 | #5120a5 / #9b20ff | 0.25 / 3 and -3 / 8 | flat, TimeScale 0.7 |
| glass | 6 | 0.09-2.2 | 118 | 0>5.2>0 | #7053ff | -1 / 10 | 8x8 variants |
| ice lines | 17 | 0.53-1.48 | 12-52 | 1>0 | #7053ff | 1 / 30 | ZOffset 15.9, locked |

Why: a dark element uses darkening (LightEmission -1 to -3) on the biggest and most numerous layers (shocks at
30 studs, specs, glass), and keeps additive light only for the glow, smoke and thin lines. The result is a
purple-black burst with bright cracks, the inverse of a holy blast. 4 glitch layers are exact dark twins of
24 bright ones.

### 7.5 Fire floor eruption (FlameShikaiFX, 10 emitters, 24 particles)
| Layer | n | Life | Speed | Size | Colour | LE / B | Notes |
|---|---|---|---|---|---|---|---|
| flare | 1 | 0.2-0.3 | 0.5 | 0>31 | #ff6030 | 1 / 45 | ZOffset 3 |
| impact lines | 1 | 0.1 | 17 | 25>11 | #ff421c > #000000 | 1 / 25 | 4x4 |
| wind | 1 | 0.25-0.43 | 0 | 0>20 | white | 1 / 2 | spins 122-486 |
| dark smoke | 5 + 3 | 0.45-1.75 | 110-141 | 0>17 | #35373a | 0 / 0.5-5 | Drag 13-16.5, gravity -12..-20, LI 0.1, ZOffset -0.002 |
| fire smoke | 2 | 0.5-1.5 | 235 | 0>15.5 | #ff5b29 | 1 / 25 | Drag 30.5, gravity -62 |
| dark ring | 2 | 0.03-0.04 | 0 | 0>15.5 | #ff472f | -0.25 / 25 | flat, two frames |
| dark impact | 1 | 0.05-0.06 | 3 | 0>10.8>0 | #e83d26 | -1 / 44 | ZOffset 4 |
| sparks | 2 + 6 | 0.42-1.8 | 107-232 | 3.2-4.6>0 | #ff4e13 | 0.5 / 15 | Drag 9, rising +18..+25 |

Why: charcoal smoke (#35373a, LightInfluence 0.1, not additive) is the value backbone; the fire colour sits on a
31-stud flare at Brightness 45 and on sparks that rise (positive acceleration) while the smoke settles. Smoke is
thrown at 110-235 studs/s and stopped dead by Drag 13-30: a 4-8 stud ring of smoke that appears instantly.

### 7.6 Burning ground pool (FourthBurnerFinger, 9 emitters)
A persistent effect: three fire flipbooks and a flat fire ring are `Enabled` loops (EmitCount 0) with
#ff926e > #670e00 gradients, LightEmission 0.2 and Brightness 18-35; two black crack decals as flat particles
(1.88 s, ground plane); black smoke loop (15 per burst, 4-8 s life, LightEmission 0.1); a flat glow spinning 648
deg/s at 0.75 transparency; and wisps delayed 0.2 s at Speed 5-200 with Drag 50 and +242 rise (sparks that leap
and stop). Why: loops for the sustained state, bursts only for the ignition.

### 7.7 Green explosion and its recolour (BalaBlaster / WaypointExplode, 12 emitters, 43 particles)
The two modules contain the same stack with only the colour (#177837 green vs #ffaa7f peach) and a 0.88 size
scale changed. Five glows from 20 to 36 studs (one Brightness 20), white wind at 0.91-0.95 transparency, a white
ring living 0.9 s, two dark smoke layers (Brightness 0, #111111), a dark spec layer (LightEmission -1.3) and dark
shards (LightEmission -1, Brightness 35). EmitCounts are fractional (2.1, 1.4, 0.7, 3.5, 11.3) because the
template was scaled by 0.7 after authoring (inferred).
Why: proof that the structure is colour-independent: neutral wind and ring, dark smoke and shards, and only the
glows carry the hue.

### 7.8 Ice slam (360Gelum, 13 emitters, 30 particles)
Dark flat ring 85 studs (Brightness 0, 0.05-0.1 s, TimeScale 0.55); bright fast ring 66 studs (LE 1, B 10,
0.15 s, ZOffset 4.2); flash 54 > 8 studs (Brightness 16); breaking tower wind 9 > 54 studs (0.2-1 s); two flat
crack layers 33-53 studs living 1-1.5 s; chromatic shards flipbook to 49 studs; sparks at Brightness 100; specs
rising at +20; rocks at 81-269 studs/s with gravity -119. Single hue #4174ff throughout.
Why: an ice impact is mostly ground: big flat cracks that stay 1-1.5 s, a black ring for one or two frames under
the bright ring, and small rocks with real weight.

### 7.9 Holy thrust blast (HeiligVerbegun, 13 emitters, 21 particles)
Every layer is huge (76-304 studs) and short (0.03-0.36 s), with SpreadAngle 511 (a full random sphere) and
VelocityPerpendicular: a ball of flat discs. Star at 304 studs with LightEmission -3; rings at 132-164 studs;
paired wave layers "wave2" (#152f65, LE -1, B 15) and "wave2b" (white, LE -1, B 0) at 76.6 studs; flares
Brightness 25. Only 21 particles in total.
Why: a screen-filling hit made of one or two particles per layer; size, not count, makes it big. The darkened
copies stop 13 additive layers from turning the screen white.

### 7.10 Heavy punch dust (NotMyType, 12 emitters, 120 particles)
Grey ring with #bababa > #252525 gradient (LightEmission 0.35, LightInfluence 0.85); six smoke emitters, all
LightEmission 0.1-0.55, LightInfluence 0.6-0.9, Brightness 0.9, colours #868686 / #313131 / #cccccc, Drag 5.5-10,
SpreadAngle 0 x 180 (a flat fan); dust #b6a8a1 with gravity -6.7; rubble with Brightness 150; dark sparks
(LE -5, B 50); 35 orange lines (#ff4d17, B 30, Drag 11, gravity -63, ZOffset -1).
Why: a physical hit is mostly scene-lit smoke (LightInfluence 0.6-0.9) so it sits in the environment, with one
hot accent (orange lines and sparks) to say "impact".

### 7.11 Giant energy release (GranReyCero, 13 emitters, 47 particles)
Four camera-facing shock rings at 165-271 studs, LightEmission 0-0.35, Brightness 25, lifetimes staggered by
value (0.26, 0.37 dark copy, 0.52, 0.65-0.75): the rings appear to expand in sequence without any EmitDelay. A
dark copy at LightEmission -2 / Brightness 0. Vortex at 203 studs spinning -2,100 deg/s for 0.21 s. Wind streaks
thrown at 794-992 studs/s with Drag 8.8 (about 140 studs travel). Ground smoke at 160 studs. Smoke chunks at up to
1,050 studs/s that shrink to 0. Sparks at 147-383 studs/s with drag 1.8 living 1.3-4.5 s.
Why: lifetime staggering replaces delay staggering: rings launched together but living 0.26-0.75 s fade out one
after another.

### 7.12 Lava crack (MagmaPool, 10 emitters, 15 particles)
Flat ground rings at 26-34 studs, one with #ff651d > #000000 gradient at Brightness 100 and TimeScale 0.5; a black
copy (Brightness 0); flat cracks 14-21 studs with orange-to-black gradients (LightEmission 0.55-0.65, Brightness
76-90) living 1-2 s; dust 8x8 rising at +20 over 1-3 s; grey smoke with LightEmission -0.2 and gravity -40; fire
flipbook for 0.03 s; sparks with gravity -87.
Why: colour-to-black gradients at very high Brightness make glowing cracks that cool as they age, a heat cue no
transparency fade gives.

### 7.13 Arm charge, electric (Schlagen, 11 emitters, locked to the arm)
All layers `LockedToPart` and tiny (1.9-6.2 studs): a blue background glow, black backing glow (#000000,
ZOffset -2) and two black ink flipbooks at ZOffset -1 behind three purple lightning flipbooks (Brightness 10-25,
0.05 s each, `EmitDuration` 0.4: they keep flickering), and two white glows delayed 0.1 s.
Why: a charged limb is the black-backed stack at hand scale; the black ink behind the bolts keeps them readable
against the character's own colours.

## 8. Rules

1. Build a burst from 5-9 roles across 2-4 attachments: contact point, ground, body/weapon.
2. Keep a stack to one hue plus neutrals plus dark. Add a second hue only as an adjacent accent on 1-3 small layers.
3. Put the hue on the small layers (sparks, lines, core glow) and keep the big flat shapes white or grey.
4. Big layers short, small layers long: flash 0.5x and glow 0.67x the ring lifetime; sparks, debris and smoke
   2.6-3.3x.
5. Give 80% of stacks a dark layer and make about a fifth of the emitters dark. Twins must match the bright layer's
   size, lifetime, count and delay exactly.
6. Stagger in 0.05 s steps for "contact then spray", 0.15-0.2 s for an echo ring; otherwise fire all at 0 and let
   different lifetimes sequence the fade-out.
7. For multi-hit moves, repeat the sub-stack at the animation's hit times (0.4-1.0 s), not with extra particles.
8. For sustained effects (beams of fire, barrages), use `EmitDuration` with short lifetimes rather than long-lived
   particles.
9. Author colourable templates: neutral and dark layers tagged to skip recolour, coloured layers with an optional
   value multiplier so darker accents stay darker.
10. Ground dust takes the floor colour (blend 50% toward the material colour).
11. Scale an effect by size and speed together, keep counts; huge effects (100+ studs) use 1-2 particles per layer.

## 9. Anti-patterns

- **One emitter doing everything** (a single "Explosion" emitter at EmitCount 50): no hierarchy, no timing.
- **Equal lifetimes across roles**: everything fades together and the hit has no aftermath.
- **Rainbow stacks**: 3+ hues appear in only 6% of groups.
- **Coloured rings and white sparks**: the hue disappears with the sparks and the rings tint the whole screen.
- **All-additive stacks on bright maps**: 94% of groups have additive layers, but 80% also have a dark one.
- **Delays longer than the first layer's life** for one hit: the median delay is 0.39 of the first layer's life;
  past 1.0 it reads as a second, unrelated event.
- **Legacy stacks** (OLD modules): the older version of a blue palm blast has 60 emitters, 58% enabled loops, 7%
  dark, no delays and no baked easing curves (0% with 11-12 size keys); its replacement has 133 emitters, 19%
  dark, 20% with baked easing curves, median Brightness 5 instead of 2 and median lifetime 0.12 s instead of
  0.43 s. The rework is darker, shorter, hotter and built from bursts instead of loops.

## Gaps

- Group boundaries are taken from the instance tree (direct children of a module). Some modules assemble stacks at
  runtime from several templates; those combinations are not visible here.
- Timing set in scripts (task.wait between Emit calls, animation markers) is covered by the dispatcher study, not
  here; this file only covers EmitDelay, EmitDuration and lifetime staggering.
- Role assignment is about 75% name-based; small roles inside a stack may be mislabelled.
- Dark twin rendering (negative LightEmission) was not visually verified.
