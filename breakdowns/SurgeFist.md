# SurgeFist

**What the player sees:** after a short wind-up (with a landing dust puff if started in the air) the character throws a punch that releases a directional blast in the player's energy colour: lances shoot ~12 studs forward while rings, a cone and two ground-skimming wind sheets open backward around the character, inside a four-beam smoke funnel.
**Category:** dash / directional punch blast (melee surge).
**Size:** script 126 lines; 186 instances (94 emitters, 20 mesh instances forming 9 mesh layers, 4 beams, 1 PointLight, 3 sounds).

Arguments: `Character`, `Speed` (animation speed multiplier; both waits are divided by it), `ReiatsuColor` (Color3), `AirVariant` (boolean).

## Timeline

Times shown for `Speed = 1`; divide the first two rows' offsets by `Speed`.

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Only if `AirVariant`: raycast 5 studs down from the root; on hit spawn `Dust` at the hit point, emit 25 chips + 25 puffs, play `Land` | dust colour = 50/50 mix of grey (170,170,170) and the floor part's colour; sound id 268934012 vol 1.6; debris 2 s |
| 0.13 | Abort if the character no longer has the `MoveActive` status. Screen shake | Duration 0.35, Intensity 40, Range 50 |
| 0.80 | Abort check again. Screen shake | Duration 0.4, Intensity 50, Range 60 |
| 0.80 | Sound `Explode`; 3% chance of an extra voice-line sound `Line` | id 5801257793 pitch 2.5 vol 0.7; id 5154775949 vol 1.1 |
| 0.80 | `FireEffect` model cloned, pivoted to the root CFrame, every part / emitter / beam / trail / light not tagged `DontColor` recoloured to `ReiatsuColor` | debris 4 s |
| 0.80 | `EmitParticles`: 92 emitters (~330 particles) and the 9 mesh layers in `MeshEffects_AutoFire` | mesh durations 0.1-1.35 s |
| 0.80 | 4 beams switched on; PointLight already on (Range 10, Brightness 3) | |
| 0.85 / 0.90 | Authored delays: 4 dark shock rings (+0.05), 2 wave rings (+0.10) | second and third beat of the ring sequence |
| 1.05 -> 1.40 | Light Brightness and Range -> 0; beam Width0/Width1 -> 0 | hold 0.25 s, tween 0.35 s |
| ~2.8 | Last particles gone (2 s ember lifetime) | |
| 4.80 | Model destroyed | |

Total: 0.8 s anticipation + ~2 s effect; cleanup at 4.8 s.

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Wind-up shake | 0.35 s, intensity 40, range 50, at 0.13 s | Fires 0.67 s before the hit with nothing visual attached: the camera carries the anticipation (the animation plants the feet here, inferred). Lower intensity than the hit so the hit still tops it |
| Hit shake | 0.4 s, intensity 50, range 60 | 25% stronger, 20% wider range, slightly longer. The two shakes form a small-then-big pair |
| PointLight | Range 10, Brightness 3, player colour; holds 0.25 s then fades to 0 over 0.35 s | Lights the character and floor in the blast colour for 0.6 s total. Range 10 is deliberately small: it colours the puncher, not the room |

No colour correction, FOV or blur: this is a regular skill, not a finisher, and it can be spammed.

## Mesh VFX

Model root is the character root (about 3 studs above the floor); forward is -Z. "Forward 8" means 8 studs in front of the character. All fired by the auto-fire folder through the legacy Start -> End helper. All parts are recoloured to the player colour; decals keep their authored colour.

| Layer | Mesh / texture | Start: position, size | End: position, size | Duration, easing | Transparency | Why |
|---|---|---|---|---|---|---|
| Forward lance x2 (`Shock`) | mesh 8501563708 with decal 9572542664; decal red `#ff3737` (HDR x2.6) on one, white (HDR x2.35) on the other | 5.1-5.3 back, mesh scale (0.54, 0.054, 0.054) and (0.46, 0.045, 0.045): a thin needle, rolled 60 deg about its axis | 7.8 and 5.6 forward, scale (0.044, 0.325, 0.325) and (0.037, 0.275, 0.275): a flat disc | 0.2 s and 0.1 s, part Cubic Out, mesh Sine Out | decal start -2 -> 1 | Travels 13 and 11 studs through the character along the punch line in 0.1-0.2 s while the needle collapses into a disc: the punch line and its end-cap from one mesh. The white one is twice as fast and slightly smaller, so there is a white core frame inside the coloured one. Decal start -2 keeps it solid for most of the flight. The 60 deg roll adds a twist |
| Back ring (`Ring`) | mesh 5370376390, Neon | 2.2 forward, 3.1 wide x 3.8 deep | 5.1 back, 15.7 wide x 0.2 deep | 0.25 s, Quint Out | 0 -> 1 | Fully opaque start, x5 diameter, depth collapses x19, moves 7.3 studs backward. Quint Out puts ~97% of the motion in the first half: a hard recoil ring. The only mesh that starts opaque, so it is the impact frame of the mesh set |
| Sonic cone (`meshModel`) | mesh 121387125059545, Neon white, double-sided | 9.0 forward, 3.7 x 1.7 x 3.1 | 8.5 back, 17.9 x 17.5 x 17.2 | authored 0.82 s | authored 0.89 -> 1 | Sweeps 17.5 studs from the fist tip to behind the player growing x5: the pressure cone of a body moving fast. At 11% opacity it is a volume hint, not a shape |
| Wide ring (`Circle`) | mesh 750305703, Neon white | 8.0 forward, 0.33 wide | 8.3 back, 19.1 wide x 1.05 | 1.35 s, Sine In | 0.83-0.89 -> 1 | The slow layer. Sine In means it starts slow and accelerates, the opposite of every other layer, so it seems to be pushed out by the others and is still moving when they are gone |
| Side sheets x2 (`SideLeft`, `SideRight`) | mesh 5769821635 (thin plate, 0.084 thick), Neon | 7.8 forward, 2.2-3.4 to each side, at floor level; 4.0 x 0.9 | 1.5 forward, 5.4-6.2 to each side, 2.4 higher; 15.0 x 6.6; rolled 18.9 deg outward | 0.8 s, Cubic Out | 0.9 -> 1 | A V-shaped wake: two sheets peel off the floor, spread sideways and lift. They ground the blast (it disturbs the floor) and widen the silhouette to ~12 studs without adding centre brightness |
| Flattening dome | mesh 84070513778170, Neon, double-sided | 1.1 forward, 1.6 below root, 6.25 wide x 2.1 | 3.7 back, 12.8 wide x 0.087 | 0.3 s, Cubic Out | 0.9 -> 1 | x2 width while height collapses x24: a dust dome pressed flat near the floor under the puncher |
| Small flash disc | mesh 8501563708, decal 9622368924, extreme HDR white | at the root, scale (0.018, 0.097, 0.097) | 0.6 forward, scale (0.141, 0.211, 0.211) | 0.34 s, Cubic Out | decal 0.66 -> 1 | A 2 -> 4 stud glare at the body; starts at 34% opacity so it does not hide the character |
| Cross line | mesh 8501563708, decal 8133065785, HDR white x3.9 | 2 back, disc 12 studs wide, zero thickness | lance 12 studs long, 2.7 thick, lying sideways | 0.12 s, mesh Quint Out | decal 0.3 -> 1 | A disc snapping into a horizontal line perpendicular to the punch in 0.12 s: a cross-shaped impact frame with the forward lances |

Duration ladder: 0.1, 0.12, 0.2, 0.25, 0.3, 0.34, 0.8, 0.8, 1.35 s. Five layers finish inside 0.3 s (the hit), two at 0.8 s (the wake), one at 1.35 s (the settle).

Direction logic: only the two lances go forward. Everything else moves backward or sideways. A fast object is drawn by what it leaves behind; the forward read comes from two thin, very fast shapes and the rest of the budget is spent on the wake.

## Particle stack

Authored colours in the blast are mostly greys (they are value placeholders: the script overwrites every emitter colour with a flat `ReiatsuColor` sequence unless tagged `DontColor`). The `launch` group is authored red `#ff2222`-`#ff3d3d`.

### Blast (`BlastFx`, 64 emitters, attachments 1.6-5.5 studs forward of the root)

| Role | Emitters | Textures | EmitCount | Lifetime (s) | Size (studs) | Motion | Brightness / LE / ZOffset | Why |
|---|---|---|---|---|---|---|---|---|
| Impact frames | Impact13, imapct3311, Impact1 x2, impactcircles, flare, star, circle2 | 16892226410, 82623418759453, 16879949189 (4x4), 136173686873233, 78314159936585, 17448698692 | 1-3 | 0.03-0.08 | 0 -> 6.5-10.5, or 9.6 -> 0 | static (star: speed 209, drag 21) | B 7-25, LE 1 | Eight emitters that live 2-5 frames. Three copies with random rotation in the same frame make a star burst without a dedicated texture |
| Fast rings (facing the punch axis) | Full Shockwave x5, Impact15, Impact617 x3, Shock x2, Wave, shockwave2 (6), shock (3) | 10529371971, 10149702982, 13280251453, 99893018273288, 11820076505, 12616129946 | 1-6 | 0.05-0.4 | 0 -> 8-27 | static or speed 9-14 forward | LE 1, B 0-3 | Rings oriented VelocityPerpendicular with EmissionDirection Front/Back stand upright facing the punch direction. Several lifetimes of the same ring (0.05, 0.08, 0.2-0.4, 0.27-0.74 s) give one expanding ring with a persistent ghost |
| Dark rings | blackwave, darkwave, 333131, Full Shockwave (LE -0.3), circle2 (LE -0.7) | 17721874069, 119469865097672 | 1 each | 0.07-0.5 | 0.3 -> 5-8 | static | B 0, LE -0.3 to -1 | Each bright ring has a same-texture copy with Brightness 0 and negative LE: an outline that keeps the ring visible on bright floors |
| Delayed rings | Shock (4, +0.05 s), Wave (2, +0.10 s) | 15410978718, 81363043942728 | 4, 2 | 0.23-0.38, 0.1-0.25 | 0.6 -> 19.7; 0 -> 8.9 | static; speed 55 back | LE 1 | 0.05 s steps: the eye reads three pulses instead of one blob |
| Spinning wind | Wind20 (RotSpeed -600), Impact332 (-400..-100), few1 (300..2000), Wind1 (1700), wind (15, RotSpeed 45-180), `BigWind` group of 11 (up to 2600-5080 deg/s), 4 (4, RotSpeed 500-1200) | 74899887803900, 13877774093, 17717027574, 76109550912270, 17786777740, 94127130628036, 87502307350831, 134884555599758, 138716640079675 | 1-15 | 0.09-1.6 | 0 -> 6-17 | speed 6-17 forward with drag 5.9-8.2 | B 0-25, LE 1, LightInfluence 0.55 | Swirl textures spun at hundreds to thousands of deg/s, drifting ~2 studs forward. Rotation is the motion here, not travel. Min transparency 0.56-0.75 on most: wind stays translucent |
| Streaks | Strike1 (3), Wind x2 (speed 100-125), Smoke (7, speed 88, accel -158 Y) | 8415143764, 73506891738239, 15347951850, 92400226165208 | 1-7 | 0.1-0.2 | 0 -> 4.5-8.6 | speed 71-125, VelocityParallel | B 0.01-7 | Speed lines along the punch; 0.1-0.2 s life limits them to ~10-20 studs |
| Smoke | Smoke (10), Smoke (4) | 110895518751204, 129240015273477 | 10, 4 | 0.33-0.82 | 0 -> 3.7; 0.7 -> 2.7 | speed 13-30, drag 3.7-4, attachment 2 studs below root | B 2-10, LE 0.1-0.25, LightInfluence 0.6-0.7 | Small (under 4 studs) low puffs at foot level; the big volume is left to the meshes and beams |
| Glow | Glow (2), circle1 | 13712004045, 97463521190262 | 2, 1 | 0.1-0.3 | 8.6 constant; 0 -> 5.6 | static | B 3-5, LE 1 | Soft bloom core under the rings |

### Fist charge (`launch`, 28 emitters, at the fist 2.2 studs forward)

| Role | Emitters | Textures | EmitCount | Lifetime (s) | Size | Motion | Brightness / LE | Why |
|---|---|---|---|---|---|---|---|---|
| Core flashes | 7 one-shot flipbooks in `Thrust` | 14762708319, 15416043805, 16382762837, 15155686552, 98380369997356, 15500385775 | 1 each | 0.05-0.77 | 0 -> 9-20.5; one 20 -> 0 | static | B 5-25, LE -0.5 to -4 | Negative LightEmission (down to -4) with Brightness 13-25 gives dense saturated colour with dark edges, readable in daylight. This is the main colour statement of the move |
| Jets | 3 (2 + 4 + 2, black), 8 (5 + 5) | 119049425726439, 18116056206, 129553614573641, 18681801468 | 2-5 | 0.04-0.43 | 4 -> 1.4; 0 -> 4-5.7 | speed 24-75, negative drag (-0.4 to -4): accelerates | black LE 0.2-0.8; colour B 35, LE -1.5 to -2 | Negative drag makes particles speed up after emission: a jet that keeps accelerating out of the fist. Black jets under coloured jets for contrast |
| Sparks / motes | Lightning (35), 2 emitters of 10 (tex 5076152048), Specs (10), 2 x 7 (tex 13712002093), 3 flipbook streak sets of 5 | 13080042470, 5076152048, 11448304274, 13712002093, 17410548229, 15314394993, 14774464220 | 5-35 (total ~110) | 0.17-2.0 | 0.17-1.0 peak for motes; 5.4-6.7 for embers | speed 0-107, drag 1-8.8 | B 20-50, LE -1 to -3 | The 35-count emitter is tiny (peak 0.17 studs) and slow (0.5-1 s): dust-like energy specks that hang after the blast. One uses transparency -50, which pins it fully opaque |
| Energy smoke | Energy (7) | 97130732091369 (8x8) | 7 | 0.63-1.25 | 4.4 -> 6.5 | speed 7-47, accel +11.6 Y | LE 0.6, min transparency 0.82 | Faint rising residue in the player colour |
| Fist rings | 2 x 2 + 5 (tex 15803527444, 17795740957), 3 (tex 16467645316) | | 2-5 | 0.1-0.8 | 0 -> 9.5-13 | static | B 10-55 | Rings centred on the fist, min transparency 0.96: barely-there halos |

### Landing dust (`Dust`, air variant only)

| Emitter | Texture | Count | Lifetime | Size | Motion | Look |
|---|---|---|---|---|---|---|
| Chips | 15740276373 (2x2) | 25 | 0.5-1.0 x TimeScale 0.85 | peak 0.13 | speed 10-100, drag 8, accel -20 Y, spread 90-180 | Brightness 0.9, LE -1, LightInfluence 0.35 |
| Puffs | 15612970009 | 25 | 0.4-1.5 | 2.2 -> 3.4 | speed 5-55, drag 11, accel +5 Y | min transparency 0.43, LE 0.1 |

Only the first emitter's colour is replaced with the floor-tinted grey. Drag 8-11 turns a 100 studs/s launch into a ring that stops within about 5 studs.

## Beams / trails

Four identical beams, 90 deg apart around the punch axis, forming a funnel.

| Property | Value | Why |
|---|---|---|
| Texture | 10240434007 (smoke streak), TextureMode Static, TextureLength 22.9, TextureSpeed 5.06 | Scrolling smoke gives motion to a static shape |
| Geometry | each ~15.4 studs long, wide end 8.7 studs behind the character, narrow end 5.7 studs in front | The funnel converges on the fist: everything points at the hit |
| Width | 35 -> 2.9 | 12:1 taper |
| Curve | CurveSize0 -0.87, CurveSize1 6.98 | Bows the ribbons outward so four flat beams read as a round horn |
| Look | LightEmission 1, Brightness 2, transparency 1 -> 0.94 -> 0.84 -> 1 (never above 16% opacity) | Four overlapping additive ribbons; low opacity each so the overlap is not white |
| Timing | Enabled at the hit, hold 0.25 s, widths tween to 0 over 0.35 s | Width-to-zero is a cleaner exit for a beam than a transparency fade (no flat ghost) |

No trails.

## Sound

| Sound | Id | Settings | When | Why |
|---|---|---|---|---|
| Land | 268934012 | vol 1.6, max distance 200 | t 0, air variant with ground within 5 studs | Loud thud to mark the landing before the wind-up |
| Explode | 5801257793 | pitch 2.5, vol 0.7 | hit | A long explosion sample pitched up 2.5x becomes a short crack that fits a punch |
| Line | 5154775949 | vol 1.1 | hit, 3% chance | Rare voice-line easter egg |

The 0.13 s shake has no sound of its own.

## Scripting technique

- **Animation sync by divided waits.** Both waits are `seconds / Speed`, so the effect tracks the animation when attack speed changes.
- **Cancel checks.** After each wait the module checks a status effect on the character and returns silently if the move was interrupted. Nothing has been spawned yet at that point (apart from the landing dust), so there is nothing to clean up.
- **One recolour pass.** A helper walks the model once and sets colour on parts, emitters, beams, trails and lights, skipping anything tagged `DontColor`. The asset is authored in neutral greys or one reference red.
- **Ground colour sampling.** The landing dust lerps a neutral grey halfway to the hit part's colour.
- **Beam and light exit.** Both hold 0.25 s then tween to zero over 0.35 s through the dispatcher's generic tween.
- **No camera distance cull**; shake is range-gated by the helper.

Reusable snippets:

```lua
local CollectionService = game:GetService("CollectionService")

-- Tint a whole effect model in one pass; opt out with a tag.
local function tintEffect(root: Instance, color: Color3)
	local sequence = ColorSequence.new(color)
	local function apply(item: Instance)
		if CollectionService:HasTag(item, "DontColor") then
			return
		end
		if item:IsA("ParticleEmitter") or item:IsA("Beam") or item:IsA("Trail") then
			item.Color = sequence
		elseif item:IsA("BasePart") or item:IsA("PointLight") then
			item.Color = color
		end
	end
	apply(root)
	for _, item in root:GetDescendants() do
		apply(item)
	end
end

-- Wait in animation time and bail out if the move was cancelled.
local function waitForBeat(seconds: number, speed: number, stillActive: () -> boolean): boolean
	task.wait(seconds / speed)
	return stillActive()
end

-- Dust that matches the floor.
local function floorTint(hit: RaycastResult): ColorSequence
	local neutral = Color3.fromRGB(170, 170, 170)
	return ColorSequence.new(neutral:Lerp(hit.Instance.Color, 0.5))
end
```

## Why it works / what to steal

1. Draw speed with the wake: 2 thin fast shapes forward (0.1-0.2 s, 11-13 studs), 7 shapes opening backward or sideways.
2. Layer mesh durations in three groups: hit (0.1-0.34 s), wake (0.8 s), settle (1.35 s).
3. Give exactly one layer the opposite easing (Sine In among Out curves) so it trails the rest.
4. Only one mesh starts opaque (the 0.25 s Quint Out ring). The others start at 0.83-0.9 transparency.
5. White-core trick: duplicate the coloured lance, make it white, 10-15% smaller and half the duration.
6. Two shakes: 40 at wind-up, 50 at the hit, 0.67 s apart. Anticipation costs nothing visual.
7. Step ring emitters by 0.05 s (0, 0.05, 0.10) for a pulse train.
8. Pair bright rings with Brightness 0 / negative LightEmission copies of the same texture.
9. Use negative Drag for jets that accelerate away from the source.
10. Author in grey, tint at runtime, exempt with a tag; mix floor colour 50% into landing dust.
11. Fade beams by width, lights by Brightness and Range together, both after a 0.25 s hold.
12. Keep the light small (Range 10) for a spammable skill.

## Flaws / anti-patterns

- The mesh models carry attributes from a newer emitter tool (`EffectDuration`, `Part_Transparency_Start`, `Part_RotSpeed_*`, `MaxInitRot`, curves) but are fired through the legacy helper, which reads only `Duration`, `StartTransparency` / `Mesh_StartTransparency`, `Decal_StartTransparency` and the `*_TweenParams` strings. For the sonic cone (`meshModel`) no legacy attribute exists, so per the helper's defaults it would play in 0.1 s from fully opaque instead of the authored 0.82 s at 0.89, and its authored spin (8.5 -> 2.4) and random 0-720 deg start yaw are ignored. The `beam` model's authored spin is ignored the same way. When mixing tool generations, verify each model has the attributes the runtime actually reads.
- The recolour pass flattens every emitter to a single colour, discarding authored gradients and greys; smoke becomes player-coloured unless tagged. Whether smoke is tagged cannot be seen in the extract.
- One emitter has `EmitCount` 0.675, which rounds to nothing in a single burst.
- The recolour helper is declared as a global function.
- `AirVariant` dust uses hard child indexing and emits before any cancel check; the wind-up shake has no accompanying sound or visual.
- No camera-distance cull: 92 emitters, 9 meshes and 4 beams spawn for every client.
- Numeric and placeholder emitter names (`2`, `3`, `8`, `333131`, `waveelol`).

## Gaps

- Tags (`DontColor`) are not in the extract.
- The legacy mesh helper's handling of the newer attributes is taken from its documented behaviour, not re-verified line by line.
- Mesh shapes are inferred from ids, names and size ratios.
- The `MoveActive` status and the animation it syncs to are outside the extract; the meaning of the 0.13 s beat is inferred.
