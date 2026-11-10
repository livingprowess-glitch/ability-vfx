# Beams and trails

Measured from 768 Beams (50 modules) and 233 Trails (42 modules) under the client effect modules, plus the beam
emit helper that reads the `*_Start / *_End` attributes. Numbers come from `_study/tmp/particles/beams.py`
(output in `beams.txt`). Triples are p25 / median / p75. `(inferred)` marks reasons the data does not prove.

## 1. Beams: what they are used for

Beams here are not lasers only. Names and settings fall into four uses:

| Use | Typical setup |
|---|---|
| Energy blast column / laser (Cero-type, DragonLazer, GranReyCero) | 4-13 beams on one attachment pair, widths 2-80 studs, scrolling textures, one black backing beam |
| Curved slash / swing arc | CurveSize 13-20 on one or both ends, Segments 40-100, width collapses to 0 over 0.3-0.8 s |
| Wind / speed streaks around a dash or kick | thin wrap textures, curve 5-15, scrolling fast |
| Ground or body glow strips | short wide beams, Static texture mode, FaceCamera off |

Parents: Attachment 60%, Part 21%, Folder 19% (folders hold templates that a script clones and wires).
97% have both attachments already set in the template.

## 2. Beam properties

| Property | Values | Why |
|---|---|---|
| `Enabled` | true 47%, false 53% | The emit helper enables a beam after `EmitDelay`; templates that are shown as a whole are left enabled and parented in at the right time. |
| `FaceCamera` | 34% | Straight lasers and streaks face the camera so they never go edge-on. Curved slashes and ground strips keep it off (66%) because their plane is the information. |
| `LightEmission` | 1 on 57%, 0 on 34%, never negative | Additive for energy; 0 for the backing, smoke and solid-colour layers. Unlike particles, beams never use negative emission: darkening is done with Brightness 0. |
| `LightInfluence` | 1 on 97% | Beams are lit by their own colour only in practice; leave it. |
| `Brightness` | 1 / 3 / 6.5, p90 15; top values 5, 1, 0, 15 | Inner core beams 10-25, outer glows 1-5, backing 0. Outliers to 555 exist on wrap textures that are almost fully transparent. |
| `Width0` / `Width1` | 3 / 9.5 / 20.5 and 2 / 11.7 / 30.5 | Ratio Width1/Width0: equal on 37%, median 1, quartiles 0.5-2. Beams that taper to 0 at one end (11% have Width1 = 0) make a point or a comet. |
| `CurveSize0` / `CurveSize1` | non-zero on 61% / 54%; typical +5..+15 and -5..-15 | Opposite signs (e.g. 15 / -15) bow both ends the same way into a C; same sign makes an S. Curves turn a straight connection into an arc without extra attachments. |
| `Segments` | 10 / 25 / 50, top 10 (26%), 25, 50, 20, 100 | 10 is enough for straight beams. Curved beams need 40-100 or the arc shows facets. |
| `TextureMode` | Stretch 83%, Static 13%, Wrap 4% | Stretch maps the texture once along the beam whatever its length, so a fading streak texture always fits. Static and Wrap tile by studs and keep texel density constant on long lasers (TextureLength 17-1,044 studs). |
| `TextureLength` | 0.5 / 1 / 2.5 under Stretch | Under Stretch values below 1 repeat the texture (0.5 = twice). Used for lines and lightning that should repeat 2-4 times. |
| `TextureSpeed` | 1 / 2.7 / 5; 0 on 5%; negative on 13% | Scroll speed is the beam's motion. 2-5 reads as energy flowing; 8-12 on the thin inner layer reads as fast; negative values run the flow back toward Attachment0 (slashes use -5 to -17 so the texture sweeps with the swing). |
| `Transparency` (along length) | in-out on 74%: start 1, middle 0, end 1; 3-6 keys | Fading both ends hides the hard rectangular caps where the beam meets the attachments. Constant on 12%, fade toward the far end on 8%. |
| `ZOffset` | 0 on 57%; otherwise 0.01-1 | Separates layers that share exact geometry. Values of 0.01 are enough to stop flicker between co-planar beams. |
| Colour | constant 76%; blue 28%, white 20%, red 18%, black 14% | White and colour beams over a black one; gradients are rare. |

## 3. Layering

- 455 attachment pairs carry beams: one beam on 66%, two on 19%, three on 9%, up to 13.
- In pairs with 2+ beams: 2 distinct textures (63%) or 3 (20%); texture speed differs between layers in 62%
  (so the layers slide against each other and the beam looks alive); widths differ by 1.25x median, up to 2.25x
  at p75 and 8.6x at p90 (thin hot core inside a wide soft glow).
- 31% of layered pairs include a dark beam. Dark beams are made with Brightness 0 (75%) or black colour (31%),
  never with negative LightEmission. The dark beam is about as wide as the bright layer (ratio 0.9 median,
  quartiles 0.57-1.0) or much thinner (0.1, 23% of cases: a dark centre line).

Typical laser / blast stack, from the layered pairs (median values):

| Layer | Width | Texture mode | Speed | LE | Brightness | Colour |
|---|---|---|---|---|---|---|
| Black backing | about the core width | Stretch 0.5-2 | 0.5-8 | 0 | 0-5 | #000000 |
| Wide glow | 3-8x core | Stretch 1 | 2-5 | 1 | 1-4 | element |
| Core | 1 | Stretch 1 or Static | 3-9 | 1 | 10-25 | element, pale |
| Lines / streak | 0.5-1x core | Wrap or Stretch 2 | 4-10, opposite sign allowed | 0-1 | 3-12 | element or darker shade |
| Smoke / wind sheath | 5-10x core | Static, long length | 0.6-2 | 0.5-1 | 0.5-2 | grey or element |

Why this works (inferred): the black layer gives value contrast on any background, the wide glow gives the
silhouette and bloom, the narrow bright core gives the hot centre, and layers scrolling at different speeds
remove the "texture sliding on a quad" look.

Real examples (numbers from the data):
- **Charged blast, red** (one attachment pair, CurveSize 15 / -15 on all four so they bow together):
  SupportGlow width 50, LE 0, Brightness 7, #ff2a2a, speed 5; Glow width 35, LE 1, Brightness 10, #ff0000, speed 5;
  Lines_Dark width 13.3, Stretch 2, LE 0, Brightness 3, #5e1c1c, ZOffset 2; Back width 5, #000000, speed 0.5.
- **Fire finger beam**: five beams all width 0.1 (scaled up at runtime): core LE 1 Brightness 15 Static/555,
  flame Stretch 0.35, lines Stretch 0.5 speed 2, a second core Brightness 15, and BlackMain #000000 Brightness 0
  with ZOffset 0.05 under cores at 0.51.
- **Laser, orange** (12 beams, all delayed 1.15 s to sync with the wind-up): Static texture lengths 67-384 studs,
  widths 1.4-41, two black backing beams (Brightness 0, width 16.5), inner lasers LE 0 Brightness 4, glows LE 1.
- **Curved slash** (four beams, EffectDuration 0.34 s): CurveSize 20 on both ends, Segments 40, Width 14-34
  collapsing to 0, Stretch 0.9, transparency 0 to 0.13 along the length, one dark navy #0a2951 layer at
  ZOffset -0.024 under three lighter blues.

## 4. Attribute-driven beam animation

53% of beams (408, in 28 modules) carry the attribute set read by the curve-driven beam helper:

| Attribute | Meaning | Values seen |
|---|---|---|
| `Width0_Start/_End`, `Width1_Start/_End` | width tween over the effect | start 4.5 / 14.3 / 27.8; end 0 on 27% (W0) and 33% (W1); else equal to start |
| `Width0_Curve`, `Width1_Curve` | serialized bezier path for the tween | present on 46%; default is a fast-in, slow-out curve |
| `Transparency_Scale_Start/_End` | scales the whole transparency sequence: 1 = as authored, 2 = fully transparent, values below 1 push toward opaque | start 1 on 99%; end 1 on 95%, 2 on 5% |
| `Speed_Start/_End` (+ `Speed_Duration`, default 0.1 s) | multiplier on TextureSpeed, and it also scales the playback rate of every other tween | 1 on 96%; 0.7 end on 4% |
| `EffectDuration` | NumberRange; a random duration in the range drives all tweens | 1 (43%), 2.5 (16%), 2, 0.91, 1.33; 0.3-0.77 on slashes |
| `EmitDelay` | wait before enabling | 0 on 94%; 0.1 or 1.15 otherwise |
| `EmitDuration` | how long it stays on | 0.3 / 1 / 2.5 |
| `CurveSize0/1_Start/_End`, `Length_Scale_*`, `Length_Texture_*`, `Speed_Texture_*` | extended set on 40 beams in 5 modules | mostly start = end |

What actually animates: in 134 of the 408, something changes. The dominant pattern is **width collapse to 0 over
the effect duration**: 26% of animated beams end Width0 at 0 (for example 17.5 to 0 and 15.8 to 0 with
transparency held). The rest keep width and only fade (Transparency_Scale 1 to 2). Width never grows (2%).

Why collapse rather than fade: a beam that thins to a line keeps its full brightness until it is gone, the same
reason particles shrink sparks instead of fading them. A fading beam turns into a grey ghost of itself.

The older helper used `Duration` (2.5 s on 56%) and `StartWidth0/1` plus a plain fade of the first transparency
key toward a target value; it is kept for compatibility.

Generic beam tween, same idea in fresh code:

```lua
local TweenService = game:GetService("TweenService")

-- Collapse a beam's width and fade it over `duration`, then disable it.
local function playBeam(beam: Beam, duration: number, delay: number?)
	task.delay(delay or 0, function()
		beam.Enabled = true
		local info = TweenInfo.new(duration, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
		TweenService:Create(beam, info, {
			Width0 = beam:GetAttribute("Width0_End") or 0,
			Width1 = beam:GetAttribute("Width1_End") or 0,
		}):Play()
		task.delay(duration, function() beam.Enabled = false end)
	end)
end
```

Transparency on a Beam is a NumberSequence and cannot be tweened directly; to fade, step a number value each frame
and rebuild the sequence with every key moved toward 1 by that fraction (what the scale attributes do).

## 5. Trails

| Property | Values | Why |
|---|---|---|
| `Lifetime` | 0.15 / 0.29 / 0.51; p90 1.0 | Short: the trail is a smear of the last 0.1-0.3 s of motion, not a path. |
| by context | weapon 0.12 / 0.15 / 0.20; limb 0.10 / 0.14 / 0.33; projectile 0.14 / 0.38 / 0.51 | Swing trails must vanish before the next swing; projectiles keep a longer tail so speed reads. |
| `FaceCamera` | 89% (weapon trails only 23%) | Limb and projectile trails face the camera so they stay visible from the side. Weapon trails between two blade attachments keep their true plane: the swept area of the blade. |
| `WidthScale` | set on 89%; ends at 0 on 77%; 4-5 keys common | Taper to a point at the old end so the trail reads as a comet, not a ribbon. 24% also start at about 0 (a spindle, thickest in the middle). |
| `Transparency` | fade toward the old end 49%, constant 31%, in-out 17% | |
| `LightEmission` | 0 on 40%, 1 on 35%, 0.2-0.5 on 15% | Weapon trails 85% additive; limb trails 50%. |
| `Brightness` | 1 / 8 / 25; top 15, 1, 25, 100 | Thin trails need high Brightness to register (inferred). |
| `TextureMode` | Stretch 52%, Static 48% (TextureLength 5-62 studs) | Static keeps streak detail at a fixed size so fast swings do not stretch it into a smear. |
| `MinLength` | 0 / 0.06 / 0.1 | 37% at 0 so even tiny motions draw. |
| `MaxLength` | 0 on 95% | Length is bounded by lifetime instead. |
| `Enabled` | true on 63% | Trails are toggled by enabling at swing start and disabling at swing end; the template is often left enabled because it only draws while moving. |
| `ZOffset` | 0 on 100% | |
| Colour | red 33%, blue 23%, white 10%; gradient on 40% | Gradients usually run from the element colour to black at the old end, the same fade-to-black trick as particles. |

Trails per parent: 1 on 51%, 2-6 on the rest (layered like beams: a white core, a coloured body, sometimes a
black or #1a1a1a backing). 5% have no texture (solid colour ribbon).

## 6. Rules

1. Build a laser or blast column from 3-5 beams on the same attachment pair: black backing, wide glow, bright core,
   scrolling lines. Give each layer a different TextureSpeed.
2. Fade both ends of every beam (transparency 1, 0, 1 along the length) unless the end is hidden inside something.
3. Curved arcs: CurveSize 5-20 with Segments 40-100. Straight beams: Segments 10.
4. Use Stretch with TextureLength 1 for streaks that must fit the beam; Static with a stud length for long lasers.
5. Animate beams by collapsing width to 0 over 0.3-1 s with an ease-out; fade only as a secondary channel.
6. Dark beams: Brightness 0 or black colour, about as wide as the layer they back, ZOffset slightly below it.
7. Delay beams with the wind-up (EmitDelay) instead of creating them late; keep the template wired.
8. Trails: lifetime 0.12-0.2 on weapons, 0.1-0.33 on limbs, 0.4-0.5 on projectiles; WidthScale tapering to 0; most
   face the camera, blade trails do not.
9. Additive (LE 1) and Brightness 8-25 on thin trails; 0-0.3 emission for smoke trails.
10. Use a colour-to-black gradient on trails and beams instead of a transparency fade where you want the tail
    to darken.

## 7. Anti-patterns

- **Flat single beam as a laser.** Reads as a textured plank. Every laser in this system is 3+ layers.
- **Hard caps**: transparency 0 at both ends shows the rectangle edges.
- **Low segment count on curved beams**: a CurveSize 15 beam with 10 segments shows corners.
- **Negative LightEmission on beams**: never used here; use Brightness 0.
- **Long trails on melee** (lifetime above 0.4): the previous swing is still on screen when the next starts.
- **MaxLength as the main length control**: 95% leave it at 0 and let lifetime set length.
- **Huge Brightness to compensate for a mostly transparent texture** (values of 555 appear): brittle; any change
  to the texture blows it out.

## Gaps

- The bezier `*_Curve` attributes are serialized binary strings; the shape of individual custom curves was not
  decoded. The default curve is a fast-start ease (control points about 0.215, -0.61 and -0.645, 0 in the path
  space), similar to a cubic ease-out.
- Runtime code that re-parents beams to character attachments or sets widths from ability scale is not reflected
  in the template values; widths of 0.1 on some beams are placeholders scaled at runtime.
- Trail context (weapon, limb, projectile) was guessed from path keywords; 114 trails fell into "other".
- Textures were not viewed; layer roles inside beam stacks come from names and settings.
