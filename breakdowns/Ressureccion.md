# Ressureccion

## 1. What the player sees

The caster's weapon dissolves into a glowing ghost blade, a ring of anime speed lines flashes on the ground, a
streak falls onto them, and on the roar a screen flash fires and a ~100 stud pillar of curved beams, lightning
beams and ground shockwaves erupts around them. The body turns into a solid black silhouette with an aura,
then the pillar collapses into a 90+ stud ground-wide smoke ring as the transformation "pops" off.
Category: **aura/transform (cutscene-scale)**, about 5.3 s of authored action.

Fire receives `{ Character, Speed, ReiatsuColor }`. Every wait is divided by `Speed`, so the sequence can be
synced to a faster or slower transform animation.

## 2. Timeline (Speed = 1)

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Character aura | every child of the `CharacterAura` folder is cloned into **each** body part whose name is in the standard rig list (Head, Torso, arms, legs...). Fired through the module's own emit helper: EmitCount 0 (no burst), EmitDelay 2.5, EmitDuration 4 (a few 7.6), so the aura streams from 2.5 to 6.5 s (to 10.1 s for the long ones). Destroyed at 10 s |
| 0.00 | Ring summon sound | snd 5497891911, PlaybackSpeed 2, RollOffMinDistance 100 |
| 0.00 | Transform loop | snd 972919590, looped, Volume 2, RollOff 100-1250; removed at 7 s |
| 0.00 | Ghost blade | `Fake_Blade` (mesh 6192559867, invisible SmoothPlastic, Reflectance 0.25) placed on the weapon's `Blade` part and welded with a WeldConstraint; carries 4 trails and 8 emitters. Trails switch on for 1.3 s; emitters stream 2.5-6.5 s. Destroyed at 10 s |
| 0.00 | **Long shake** | Duration 2.533, Intensity 35, Range 100 |
| 0.15 | Thematic music sting | snd 104640467278928, starts at Volume 0, tweened to 2 over 0.25 s |
| 0.25 | Weapon dissolve | every weapon part except the sheath: Material set to Neon, texture cleared, tween over 0.383 s to Transparency 1 and Color = energy colour |
| 0.633 | Ground speed lines | `Start_Enable` disc (28 x 0.12 x 28 studs, invisible) placed 2.95 below the root; one emitter at Rate 1300 for 0.9 s (about 1,170 particles) |
| 2.00 | Falling streak | `FallModel` at the root: 1 decal mesh layer + 28 smoke/shock emitters burst |
| 2.517 | Weapon forced invisible | Transparency 1 (safety set, the tween already did it) |
| 2.50-6.50 | Aura and blade emitters stream | from the 2.5 s delay set at t=0 |
| **2.683** | **Transformation frame** | Transform snd 6869983703 (Volume 1.25, RollOff 100-1250) + shared roar sound; screen flash in energy colour (0.1 in, 0 hold, 0.1 out, fully opaque); `ResBeam` spawned at the root: beams grow from width 0 to authored width over 0.35 s, PointLights on, emitters stream 2.5 s. Destroyed at +8 s |
| 5.00 | Beams close | width tween to 0 over 0.35 s plus a 1 s transparency ramp; lights Brightness/Range -> 0 over 0.35 s. Beams are also switched off by their own 2.5 s EmitDuration at 5.18-5.28 s |
| 3.50 | Black silhouette | Highlight (fill black) cloned into the character, fill tweened from transparency 1 to 0 over 0.5 s, outline stays hidden. Destroyed at 6.5 s |
| 5.65 | Music sting fades | Volume -> 0 over 0.5 s (not Speed-scaled) |
| 4.917 | Ghost blade re-welded | old weld destroyed; the ghost blade is snapped and welded to the weapon's current `Blade` (the weapon model may have been replaced by the transformed one) |
| 6.00 | Transform loop fades | Volume -> 0 over 1 s |
| **5.317** | **Pop / release** | Smoke-off snd 108027013482326; `PopModel` at the root: 5 mesh layers (0.57-2.37 s) + ~57 emitters burst. Destroyed at +8 s |
| 13.317 | Last cleanup | |

Authored action 5.32 s, visible to about 7.7 s (longest mesh 2.37 s after the pop, smoke to 4.2 s), last
instance removed at 13.3 s.

Why this pacing (inferred): 2.7 s of build (dissolve, ground lines, falling streak, long rumble) before a single
loud frame (flash + roar + pillar); the pillar holds 2.3 s, the silhouette lands in the middle of the hold, and
the pop at 5.3 s gives a second, smaller release that closes the sequence instead of letting it fade out.

## 3. Camera, screen and lighting

- **One long shake** from frame 0: 2.533 s at Intensity 35 (shaker magnitude 1.75, roughness 9), range 100
  studs. It ends at 2.53 s, 0.15 s before the transformation frame, so the flash lands on a still camera
  (inferred: the contrast between rumble and stillness makes the flash read as the hit). Range 100 is twice a
  normal move: everyone nearby feels the build-up.
- **Screen flash** at 2.683 s: full-screen frame in the energy colour, fade in 0.1 s to opaque, fade out 0.1 s.
  About 12 frames of solid colour; it masks the pillar popping in at full width.
- **Highlight** at 3.5 s: black fill, 0.5 s fade in, held to 6.5 s. The character becomes a flat black shape in
  front of the bright red pillar: maximum value contrast for the transformed silhouette.
- **Lights**: `ResBeam` carries a PointLight Range 25 (red, attribute marks it for recolour), on for 2.3 s and
  tweened to 0 over 0.35 s. `Start_Enable`'s copy has a green Range 25 light that is not in the active tree (see
  Gaps). No FOV, blur or colour correction.

## 4. Mesh VFX

All fired through the shared mesh helper, which reads only `Duration` (default 0.1 s), start transparency and
`*_TweenParams` (default Cubic Out). These layers were authored with `EasingStyle`/`EasingDirection`/`Lifetime`
attributes from another tool; those are ignored (see Flaws). Positions are relative to the root.

### FallModel (t = 2.0)

| Layer | Asset | Start -> End | Motion | Dur / ease (as played) | Start alpha | Read |
|---|---|---|---|---|---|---|
| WindImpact | decal tex 84602260638023 (white HDR x6.1) on mesh 8501563708 | mesh scale (0.639, 0.069, 0.069) -> (0.117, 0.373, 0.373): a 12 stud needle becomes a 15 stud disc | falls 7.4 studs to ground level, flips 190 deg in yaw | 0.1 s Cubic Out (authored 0.23 s Circular Out) | decal 0.8 | something slams down onto the speed-line ring |

### PopModel (t = 5.317), all centred about 5 studs in front of the root, all fall toward the ground

| Layer | Asset | Start size -> End size | Vertical | Dur (as played) | Start alpha | Read |
|---|---|---|---|---|---|---|
| wind2 | mesh 4316118084 | (16.8, 68.6, 16.8) -> (92.7, 8.3, 92.7) | centre 30.2 -> -2.1 | 0.565 s Cubic Out | 0 (opaque) | the 69 stud column slumps into a 93 stud ground disc: the main "collapse" |
| wind1 | mesh 76778499745845 | (24.2, 9.2, 24.2) -> (92.5, 0.002, 92.5) | 5.5 -> -1.3 | 0.972 s | 0.64 | flat ground shock ring |
| wind4 | mesh 7430299023 | (69.9, 33.4, 69.9) -> (95.7, 0.002, 95.7), flipped 153 deg in yaw | 17.7 -> 1.0 | 1.13 s | 0.62 | dome pressed flat while spinning |
| wind5 | decal tex 109567425736652 (HDR x3.92) | (40.3, 9.5, 9.5) -> (18.0, 36.6, 36.6), yaw -39 -> +72 deg | 31.6 -> 9.1 | 1.243 s | decal 0.3 | swirl that drops and rotates 110 deg |
| wind6 | decal tex 73070588325551 (HDR x1.18) | (23.6, 15.9, 16.0) -> (24.7, 69.1, 69.1), yaw -127 -> +106 deg | 7.9 -> -5.7 | 2.374 s | decal 0.41 | the slow outer smoke swirl, 69 studs across |

Why:
- **Everything falls and flattens**: every layer ends lower and flatter (Y to 0.002 on two of them). The pillar
  is visibly collapsing, which reads as "power released and settled".
- **Opaque-short, faint-long** again: the only opaque layer is the shortest (0.565 s); the 0.97-1.24 s layers start
  at 0.62-0.64, the 2.37 s swirl at 0.41 on a soft decal.
- **Rotations of 110-230 degrees** on the decal swirls during the fall turn a flat scale into a vortex without
  any particle spin.
- **Scale**: 90-96 stud end sizes are arena-scale. This is a transformation meant to be seen across the map
  (sounds roll off from 100 to 1250 studs to match).

## 5. Particle stack

Authored colours: aura green #30c228 (character and blade), pillar reds #ff2726 / #f62f2f / #ff5d6a with
black-red gradients (#ff6e66 -> #522321 -> black), greys #7e7e7e-#b1b1b1 for smoke. The module recolours only
items tagged `Color` (opt-in; the opposite of the batch's other modules, which recolour everything unless
tagged `DontColor`).

### Character / blade aura (streams 2.5-6.5 s, cloned into every limb)

16 emitters per limb, plus 8 on the ghost blade. All EmitCount 0 with Rate 3-28.

| Emitter type | Textures | Rate | Lifetime | Speed / accel | Size | Notes |
|---|---|---|---|---|---|---|
| Flame flipbook | 117466406275029 (8x8) | 5.6 | 0.19-0.34 | 2.4-5.9, up 9.8 | 0.68 | LE -2, Brightness 15, locked |
| Rising sparks | 10213978205, 14316341188 | 5-10 | 0.1-0.9 | 5-79, up 55-134 | 0.35-1.2 -> 0 | Brightness 25, spread 150-720 |
| Electric flicker | 70747372020951, 107323628979141 (4x4) | 3.4 / 28 | 0.04-0.13 | 0 / 42 | ~1.5 | Brightness 35-55, negative LE |
| Dark wisps | 100773876251570, 115500372225299 (4x4) | 7 | 0.345 | 5-15, up 29 | 1.0 | colour #222222, 25% transparent: dark core under the glow |
| Soft glow | 15347951850, 15878619597 | 3-4 | 0.23-0.53 | ~0 | 2.7 | RotSpeed up to +-1977 |

Why: tiny sizes (0.35-2.7 studs) at low rates on every limb outline the body instead of hiding it; strong upward
acceleration (29-134 studs/s2) makes the aura rise like heat; the dark wisps keep it readable against bright
backgrounds. The 2.5 s delay is set on the emitters themselves, so the aura appears in sync with the pillar
without the script tracking it.

### Ground speed lines (`Start_Enable`, t = 0.633, 0.9 s)

One emitter, tex 109939570909864 (4x4), black, Rate 1300 for 0.9 s, Disc shape, Speed **-1410 to +1410**,
lifetime 0.036-0.072 s, size 10 constant, Squash -2. Particles are born on a 28 stud disc and fly in or out at
1400 studs/s for 2-4 frames: a ring of manga focus lines on the floor. Black, not glowing, so it reads as ink.

### Fall burst (t = 2.0): 28 emitters, 73 particles

Grey shock cards (tex 134323380005873, 12385813444) life 0.07-0.66 s, size 0 -> 11-22 studs; smoke and debris
streams up to Speed 94 with life 0.23-1.5 s. Small (under 22 studs) compared with what follows: a setup beat.

### Pillar (`ResBeam`, t = 2.683, streams 2.5 s; some delayed 0.1 s)

| Role | Count | Values | Textures |
|---|---|---|---|
| Ground flash rings | 6 | Rate 11.7-50, life 0.04-0.31, size up to 98 (ground ring 3.9 -> 97.6), Brightness up to 66, perpendicular | 15315925771, 115257157082446 / 16879949189 (80 stud constant "Smock") |
| Radial streaks | 4 | Speed 90-1658, life 0.03-0.1, Brightness 15-35 | 18998610341 (0 -> 71 studs), 109939570909864 |
| Impact spikes | ~14 | EmitCount 1-11, life 0.05-0.2, size 0 -> 61-69, red to black gradient | 18350947061 (2x2), 14980324829 |
| Big column wind | 3 | life 0.2-0.4, size 0 -> **71-143 studs**, ZOffset **60**, transparency 0.84 | 71570654111653, 16879962690, 102374151967894 |
| Side smoke jets | 8 | two attachments yawed +-22 deg, Speed 210-318, life 0.4, size to 12, Brightness 0.15, grey #6d6d6d | |
| Rising smoke | 1 | 10 per burst, Speed 190-286, life 0.5-1, size 0 -> 35 | 99560621209157 |
| Lingering wind | ~7 | life 0.13-0.85, size up to 98 | |

ZOffset 60 pushes the huge column cards toward the camera so they render over the character and nearby geometry
(inferred: keeps the pillar from being clipped by the ground and walls at this size).

### Pop (`PopModel`, t = 5.317): ~57 emitters, ~200 particles

| Role | Values | Textures |
|---|---|---|
| Impact frame | 3 cards, life 0.056, size **98 -> 0**, LE -2, red gradient | 83623736264519, 16892226410, 15267978808 |
| Shock rings | life 0.15, size 0 -> 105-126 studs, Speed 6-13 | 12906276200, 134323380005873, 17204673664 |
| Slow wind | life 0.6-1.8, size 0 -> 100-126, faint (0.84-0.97) | 114418880069928, 131121980015337 |
| Smoke and debris | EmitCount up to 25, Speed up to 620, life to 4.2 s | |

Why: the pop mirrors the pillar's scale (100-126 stud rings) but at 0.03-0.15 s lifetimes for the bright parts:
the release is a single huge frame with slow faint wind afterwards.

## 6. Beams

`ResBeam` is mostly beams: 38 total, all authored `Enabled=false` with a width-from-zero script reveal.

| Group | Count | Geometry | Values | Read |
|---|---|---|---|---|
| Inner ring | 8 + 8 | attachments on an 8-point circle of radius 5.76 at ground, paired to a circle at height 87.5 | Beam3 tex 82491966155708, width 11.2, Brightness 4.47, ZOffset -2; Beam4 tex 79736975209040, width 8, **Brightness 25**; CurveSize1 19.2, 100 segments, TextureSpeed 3-5 | 16 curved ribbons twisting up into an 88 stud column |
| Dark outer ring | 8 | radius 7.19 at 7 studs below ground to radius 7.19 at 101 up | tex 130675085265285, colour #280f0f, width 14.3, Brightness 4.23, ZOffset 5, CurveSize 24 | dark band around the bright ring: value contrast and depth |
| Main lightning | 5 | from 3 below ground to 98-107 up | tex 103531447193686 / 79391307577356, width 4-7.5 -> 37-70, Brightness 6.5-10, curves +-28 to -75, **TextureSpeed 11796** | texture scrolls ~200x per frame-equivalent: a flickering strobe, reads as lightning |
| Side lightning | 4 | 20 below to 31-61 up, offset 15-25 studs | width 0 -> 26, Brightness 6.5, same strobe | |
| Wide arcs | 4 | ground to ~40 up, 15-25 studs out | tex 84381175292722, width 4.3 -> 54, Brightness 0.75, TextureSpeed 10, 150 segments | faint wide sweeps that enlarge the silhouette |
| Camera-facing core | 4 | | widths 19-53, ZOffset -10 to 8, colours red, pink, near-black #100000, dark red #871d1d | layered core: black behind (ZOffset -10), bright in front (8) |

Reveal: the script stores each beam's widths, sets both to 0, enables it and tweens back to the stored widths in
0.35 s. Close at +2.317 s: widths back to 0 in 0.35 s, transparency driven by a frame loop from 0.25 to 0 then
up to 0.75 over 1 s.

Ghost blade trails (on for 1.3 s from t=0): tex 11744201766 (Brightness 15, life 0.2 and Brightness 0.5, life
0.125), tex 12823611043 (static, length 30, life 0.15), tex 12278581364 (life 0.1). Very short lifetimes (0.1-0.2
s) so the trail only appears when the blade moves fast during the draw animation.

## 7. Sound

| t | Sound | Notes |
|---|---|---|
| 0 | snd 5497891911 ring summon | 2x pitch |
| 0 -> 7 | snd 972919590 loop | Volume 2, faded over 1 s from 6 s, removed at 7 s |
| 0.15 -> 6.15 | snd 104640467278928 music sting | faded in 0 -> 2 over 0.25 s, out over 0.5 s from 5.65 s; removed at 7 s |
| 2.683 | snd 6869983703 + shared roar | the transformation frame |
| 5.317 | snd 108027013482326 | the pop |

RollOffMinDistance 100 and MaxDistance 1250 on the big sounds: full volume within 100 studs, audible across the
map. `SwordFade` (snd 130780020) is stored and unused. Fading looped/music sounds by tweening Volume before the
timed destroy avoids a hard cut (the boss module in this batch does not do this).

## 8. Scripting technique

- **Own emit helper with opt-in recolour**: walks the clone; for emitters, beams, trails and lights it reads
  `EmitDelay`, `EmitCount`, `EmitDuration` attributes; recolours only items tagged `Color`; emits after the delay
  (emitters only) and, when `EmitDuration` > 0, enables the item for that long (works for beams, trails and
  lights too, which the shared helper does not do).
- **Grass-aware emitters**: any emitter whose name contains "grass" fires a 5 stud down-ray from its attachment
  and destroys itself unless the hit material is Grass or LeafyGrass. (No emitter in this extract matches; the
  helper is generic.)
- **Per-limb aura**: one folder of template emitters, cloned into each rig part by name.
- **Weapon dissolve**: tween the real weapon to transparent while switching it to Neon and the energy colour; a
  separate invisible ghost blade carries the trails/emitters and is re-welded later to whatever weapon model now
  exists.
- **Width-from-zero beam reveal** with stored widths.
- **Speed-scaled timeline**: every wait and most tweens divided by Speed.

```luau
local TweenService = game:GetService("TweenService")

-- Generic attribute-driven emit that also handles beams, trails and lights.
local function emitByAttributes(root: Instance, tint: Color3?)
	local function handle(item: Instance)
		if not (item:IsA("ParticleEmitter") or item:IsA("Beam") or item:IsA("Trail") or item:IsA("PointLight")) then
			return
		end
		if tint and item:HasTag("Tintable") then
			if item:IsA("PointLight") then
				item.Color = tint
			else
				(item :: any).Color = ColorSequence.new(tint)
			end
		end
		local delayTime = item:GetAttribute("EmitDelay") or 0
		local count = item:GetAttribute("EmitCount") or 1
		local duration = item:GetAttribute("EmitDuration") or 0
		task.delay(delayTime, function()
			if item:IsA("ParticleEmitter") and count > 0 then
				item:Emit(count)
			end
			if duration > 0 then
				(item :: any).Enabled = true
				task.wait(duration)
				(item :: any).Enabled = false
			end
		end)
	end
	handle(root)
	for _, item in root:GetDescendants() do
		handle(item)
	end
end

-- Reveal beams from zero width.
local function revealBeams(root: Instance, seconds: number)
	for _, beam in root:GetDescendants() do
		if beam:IsA("Beam") then
			local w0, w1 = beam.Width0, beam.Width1
			beam.Width0, beam.Width1 = 0, 0
			beam.Enabled = true
			TweenService:Create(beam, TweenInfo.new(seconds), { Width0 = w0, Width1 = w1 }):Play()
		end
	end
end

-- Clone an aura template into every standard limb.
local function applyLimbAura(character: Model, auraFolder: Folder, limbNames: { [string]: boolean }): { Instance }
	local clones = {}
	for _, template in auraFolder:GetChildren() do
		for _, part in character:GetChildren() do
			if part:IsA("BasePart") and limbNames[part.Name] then
				local copy = template:Clone()
				copy.Parent = part
				table.insert(clones, copy)
			end
		end
	end
	return clones
end
```

## 9. Why it works / what to steal

- **Build, one loud frame, hold, second release**: 2.7 s rumble -> flash + roar + pillar -> 2.3 s hold with a
  silhouette change -> pop at 5.3 s.
- **Stop the shake just before the big frame** (0.15 s gap).
- **Black silhouette highlight** in front of a bright effect.
- **Bright ring + dark outer ring of beams** for depth; ZOffset layering (-10 dark, +8 bright) on camera-facing
  cores.
- **Strobe lightning** from an absurd TextureSpeed instead of scripted flicker.
- **Collapse to ground** for the release meshes (column -> 93 stud disc in 0.57 s).
- **Delays live on the emitters** (EmitDelay 2.5, EmitDuration 4) so the script only spawns.
- **Fade music and loops before destroying them.**

Flaws:
- Mesh layers authored with another tool's attributes (`EasingStyle`, `Lifetime`) play at the helper defaults
  (Cubic Out, and 0.1 s for the fall streak instead of 0.23 s).
- Beam close is fought by two systems: the script tweens widths from 5.0 to 5.35 s, but the emit helper disables
  the beams at 5.18-5.28 s, cutting the close short. The transparency loop is not Speed-scaled.
- Sound timings mix Speed-scaled and fixed durations (fades of 1 s and 0.5 s).
- A duplicate top-level `GroundLevel` part (with its own emitters and a green light) and the `DecalMesh` models in
  `PopModel` are never fired; `SwordFade` sound is never played.
- No distance culling for ~140 emitters and 38 beams; acceptable for a rare transformation, not for a spammable
  move.
- The weapon is forced invisible at 2.517 s with no restore in this module (presumably handled by the
  transformed weapon replacing it).

### Rules
1. A transformation needs a build of 2-3 s, a single flash frame, a 2 s hold and a smaller release.
2. End camera shake 0.1-0.2 s before the flash frame.
3. Screen flash for a transform: energy colour, 0.1 s in, 0.1 s out, fully opaque.
4. Change the character's silhouette (black highlight fill, 0.5 s fade) during the hold.
5. Reveal beams from width 0 over ~0.35 s and close the same way; let one system own the close.
6. Pair every bright beam ring with a darker, wider ring just outside it.
7. Use extreme TextureSpeed on short-texture beams for lightning flicker.
8. Put streaming delays on the emitters as attributes; spawn once from script.
9. Aura on limbs: 0.35-2.7 stud particles, strong upward acceleration, a dark wisp layer.
10. Release meshes: fall and flatten to ground discs 1.5-2x the pillar diameter; opaque only on the shortest one.
11. Sound roll-off 100-1250 studs for set-piece transforms; fade loops and music before destroying.

### Anti-patterns
- Authoring mesh attributes for a different emitter tool than the one that fires them.
- Two timers (EmitDuration and a scripted tween) controlling the same beam.
- Mixing Speed-scaled and unscaled durations in one sequence.
- Leaving unused duplicate assets (GroundLevel copy, DecalMesh models, unused sounds) in the template.

## Gaps
- Collection tags are not in the extract, so which items carry the `Color` tag (and get the energy colour) is
  unknown; the `@Color=true` attributes on some beams and lights are not what the helper checks.
- The standard rig list (`BaseModel`) used to choose aura limbs was not inspected.
- The shared roar sound lives in shared assets (not dumped here).
- Where the weapon model is restored after the dissolve is outside this module.
- Emitter counts for the aura are per limb; the total depends on the rig (about 6 limbs for R6).
