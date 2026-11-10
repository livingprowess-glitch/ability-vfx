# SplittingStandstill_FX

## 1. What the player sees

The caster hops in a small updraft, cuts a 29 stud wide blue arc that fades at once, then cuts a second arc that
freezes in mid-air for about 1.75 s (beam, sparks and wind all stop moving) before it releases and thins out; the
skill ends with star glints on the blade, a ground burst and a small dust puff as the sword comes to rest.
Category: **slash** (large arc with a time-freeze hold; the hold is the signature).

Palette: white and grey wind and dust, blue arcs (#5e98ff, #6caaff, with a dark #0a2951 under-layer).

## 2. Timeline

Args: `p.string` (`"Jump" | "Slash" | "Slash2" | "Glow" | "Rest"`), `p.model` (the caster; `PrimaryPart` is the
anchor), `p.speedMulti` (default 1; used only in `Rest`). Each stage is a separate call.

### Jump (4 s instance life, about 1 s visible)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `JumpModel` at the caster's root CFrame, parent to `workspace.Debris` | destroyed at 4.0 |
| 0 | Emit particles | 11 emitters at the feet (up -2.4) |
| 0 | Start/End mesh tween for each child model | 4 meshes: 0.45, 0.55, 0.75, 0.8 s |

### Slash (first cut, no hold)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `SlashModel` at root CFrame lowered 2 studs | destroyed at 4.0 |
| 0 | Emit particles | 22 arc emitters + 9 ground emitters |
| 0 | Enable the 4 arc beams and tween both widths to 0 | 0.22 s, from authored widths 14.6-34.1 / 0-10.5 |

### Slash2 (the standstill)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `SlashModel2` at root CFrame lowered 2.8 studs | destroyed at 4.0 |
| 0 | Emit every emitter by its `EmitCount` (direct call, emit delays ignored) | same emitter set as `Slash`, re-angled |
| 0 | Enable beams, TextureSpeed 1, tween Width0 to 35 percent of `Width0_Start` and Width1 to 35 percent of `Width1_End` | 0.2 s; Width0 lands at 10.6-17.6 studs, Width1 at 0 |
| 0.1 | Freeze: every beam's TextureSpeed -> 0.02 (original stored), every emitter's TimeScale -> 0.02 | particles are 0.1 s into their lives and now age 50x slower |
| 1.85 | Release: tween TextureSpeed back to the stored value, TimeScale -> 1, beam widths -> `Width0_End` / `Width1_End` (0) | all 0.2 s |
| 2.05 | Arc gone; unfrozen particles finish their remaining lifetimes | up to about 2.5 s more for dust |

Hold length: 1.75 s (0.1 to 1.85).

### Glow (blade twinkle)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone the `Shards` emitter into the blade's `Base`, emit | 15 particles; destroyed at 0.5 |
| 0.2 | Clone `VFXLines` into the blade's `Tip`, emit | 6 emitters, 13 particles, lifetimes 0.1-0.7 s; destroyed 1 s later |

### Rest (sheathe and settle; about 1.8 s at speed 1, instances live to about 4.8 s)

| t (s) | What fires | Values |
|---|---|---|
| 0 | `Shards` on blade `Base` | 15 particles; destroyed at 0.7 |
| 0.4 | `VFXLines` on blade `Tip` | destroyed 1 s later |
| 2.1 - 1.267 / speed (0.833 at speed 1) | Clone `Ground` attachment onto the caster's root part, emit; clone `VFXLines2` onto blade `Base`, emit | every `Ground` emitter has `EmitDelay 0.2`, so the burst lands at 1.033; destroyed after 3 s and 1 s |
| + 0.933 / speed (1.766 at speed 1) | Clone `ending` part at root CFrame lowered 2.75 studs, emit | 12 emitters, small dust; destroyed 3 s later |

## 3. Camera, screen and lighting

Nothing. No shake, FOV, blur, colour correction, highlight or light is driven from this module, and its two Sound
children (`whoosh` id 9119749145 at PlaybackSpeed 1.2, rolloff 30-500; `DustSettle` id 122717665885060) are never
played by it. The weight of the skill is carried by the freeze alone. This is the main thing to improve when
copying it: the freeze frame at 0.1 s and the release at 1.85 s are the two obvious places for a 0.15-0.25 s shake
and a short desaturation (inferred recommendation, not in the source).

## 4. Mesh VFX

`JumpModel` only. Offsets relative to the model root (on the caster's root part); the floor is about `up -2.4`.
Driven by the Start/End tween helper (`Duration`, `Part_TweenParams`, `StartTransparency`).

| Layer | Mesh | Start -> End size | Start -> End position, rotation | Dur, easing | Transparency | Read and why |
|---|---|---|---|---|---|---|
| `wind3` | mesh 4681227436 (wind ring), #f8f8f8, Neon | (4.53, 1.25, 4.38) -> (15.17, 4.52, 14.87) | up -2.23 -> -0.93, yaw -105 -> 120 | 0.45 s, Cubic Out | 0.8 -> 1 | Foot-level ring that grows 3.4x and lifts 1.3 studs with a 135 degree turn: the push-off. |
| `spin3` | same mesh | (5.1, 1.41, 4.94) -> (15.98, 5.1, 15.98) | up -2.15 -> -0.99, yaw -135 -> 90 | 0.55 s, Cubic Out | 0.85 -> 1 | A second copy 12 percent larger, 0.1 s longer, starting 30 degrees off. Two offset copies of a ring read as thickness and motion blur. |
| `wind` | mesh 7430299023, Neon #a2a2a2, double-sided, upside down | (4.37, 1.75, 4.37) -> (14.54, 1.52, 14.54) | up -1.92 -> -2.12, yaw -90 -> 90 | 0.75 s, Cubic Out | 0.9 -> 1 | Stays on the floor and only widens with half a turn: marks where the jump started after the caster has left. Faintest and darkest layer. |
| `SlashWind3` | mesh 5423346840, Neon | (12.55, 1.34, 12.05) -> (2.25, 4.01, 2.16) | up -2.26 -> +0.47, yaw -5 -> 180 | 0.8 s, part Quad Out (mesh Quint Out) | 0.7 -> 1 | The inverse layer: wide flat disc contracts to a 2 stud column while rising 2.7 studs. It follows the body upward and makes the jump look pulled, not pushed. Quad Out (softer than the others' Cubic Out) keeps it moving longer. |

All four end at 14.5-16 studs or contract inside that footprint: a jump is a small event, so the layer set is about
60 percent of the diameter of the bigger "pop" recipes that use the same meshes at 22-27 studs.

Unused: `MeshSlash` (mesh 10248063848 with negative scale and three stacked HDR decals 10291478297, 10291336427,
10248571943) is never referenced by the script.

## 5. Particle stack

`N` = EmitCount, `life` in seconds, sizes in studs (start > peak > end), `LE` = LightEmission, `Br` = Brightness,
`Z` = ZOffset, `VPerp`/`VPar` = VelocityPerpendicular/VelocityParallel.

### Jump (feet)

| Role | Emitters | Texture ids | N | life | Speed / drag | Size | Look | Why |
|---|---|---|---|---|---|---|---|---|
| Floor rings | `Impact252`, `333131`, `333131l`, `42413`, `cres`, `cres s` x2 | 12385813444, 119469865097672, 18914193507, 17717027574 | 1 | 0.15-2.04 | about 0, drag 0.6-5 | 0.4-1.1 > 8.6-23 | VPerp; each texture appears once normal (Br 2) and once subtractive (LE -1, Br 0) | Light and dark twin of each ring so it reads on any floor. |
| Smoke | `Smoke` x2 | 139878739860882, 124752080511673 | 4 / 6 | 0.43-1.0 | speed 13-47, drag 3.4-6 | 0 > 3.8-6.6 | peak opacity 0.2-0.37, Disc shape, emitted backward | Low, quick ground skirt. |
| Rocks | `rock` x2 | 104366780293196 (2x2 sheet) | 5 | 0.45-2.65 | speed 0-48, accel y -29, drag 0.18 | 0 > 0.48 > 0 | VPar, #b1b1b1 | Gravity only 29 and almost no drag: floaty pebbles to match a light hop. |

### Slash and Slash2 (shared set; `Slash2` re-rotates the arc attachment and each layer's `Rotation`)

| Role | Emitters | Texture ids | N | life | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| Arc flipbooks | `Top` x6, `1`, `Color`, `big wh`, `Slash13`, `slash1`, `slash3` | 17202494311, 13780268621, 16734954586, 16216750064, 12697203738, 88849651346300, 16121920335, 17069521113, 137897922754245 | 1-3 | 0.02-0.91 | 4.3-11.9 > 15-23; one layer 0 > 57 | VPerp, speed 0, one-shot 4x4 flipbooks, fixed `Rotation` per layer, blue #73a8ff / #6289d1 at Br 5-21 and LE 0.25-0.5, others white | 1.6-1.8x the size of the same textures in the smaller projectile slash elsewhere (20 vs 12 studs): the recipe scales by size alone. The 57 stud soft layer (transparency 0.57) is the afterimage. |
| Air distortion | `air1`, `airspikes`, `ahhbluromg` x2 | 93033686703960, 14355738489, 116550191623840 | 1-2 | 0.04-0.78 | 5 > 48-60 | transparency 0.8-0.97 held, drag 15-28 | 50-60 stud sprites that are almost invisible. They lift the brightness of the whole screen area for a few frames, a cheap flash without a screen effect. |
| Dark contrast | `waveblackahaha`, `blackshocklines`, `blurrycirlceude` x3 | 17388026649, 13276318464, 119469865097672 | 1 | 0.06-0.34 | 0.4-1.7 > 8-36 | LE -0.5 to -1.5, Br 0 | Subtractive rings under the blue arc. |
| Spin wind | `C1`, `ParticleEmitter` x2 | 127940423551603, 18527700887, 136186507178613 | 2 | 0.22-0.42 | 0 > 24.5-29.4 | VPerp, RotSpeed -508 to -1016 | White rotation blur on the arc plane. |
| Ground dust (attachment 3 studs down, 3.8 studs forward in `Slash`) | `practicles` x2, `ParticleEmitter` x4 | 115170437214409, 132035136984347 | 1-2 | 0.5-2.6 | 1.2-4 > 3.9-12.7 | #e2e2e2 (`Slash`) / #c9c9c9 (`Slash2`), LightInfluence 0.25, speed 0-115, drag 1.6-4.2, accel y -1.4 to -36 | Big soft dust thrown in a forward 85 degree cone. In `Slash2` this dust is also frozen, which is what sells the stopped time: a hanging dust cloud. |

How the freeze changes these: at 0.1 s a 0.15 s flipbook is 67 percent through its frames and stays there; a
0.3 s layer is 33 percent through; a 0.04 s flash is already dead. So the hold automatically shows a later, thinner
drawing of the arc with only the longer layers left, and no bright impact flash stuck on screen.

### Blade (Glow and Rest)

| Role | Emitters | Texture ids | N | life | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| Shards | `Shards` | 75919569329152 | 15 | 0.2-0.4 | 0 > 1.2 | VPar, locked, speed 0, acceleration (0, 0, 80), drag 5, LE 1 | Zero start speed plus 80 studs/s2 along one local axis: sparks that start still and run along the blade. |
| Star glints (`VFXLines`, blade tip) | `Star1`, `Star2`, `Star1b` | 1053548563 | 3 / 3 / 4 | 0.7 | 0 > 5.3-26.5 > 0 | locked, Br 35 (one at 0.1), Z 10, RotSpeed 200-700, Squash rising from -1 to +64 | Extreme Squash turns a star sprite into a needle-thin line that spins: the "shing". Z 10 keeps it in front of the sword. |
| Glint support | `Circular Star`, `Glow`, `Inward` | 116452735525212, 15601489180, 96304240883767 | 1 | 0.1-0.35 | 2.5; 0 > 6.4; 7 > 0 | locked | A growing glow and a shrinking ring on the same frame. |
| Final glint (`VFXLines2`, blade base) | `Star1`, `Star2`, `Star1b`, `Glow` | same | 3 / 3 / 4 / 1 | 0.35-0.85 | up to 30.7 | RotSpeed negative (opposite spin), 16 percent larger and 0.15 s longer than the tip glint | The closing glint is bigger, slower and reversed, so it reads as the last beat. |

### Rest ground burst (`Ground`, on the root part, 2.75 studs down, every emitter delayed 0.2 s)

| Role | Emitters | Texture ids | N | life | Size | Look |
|---|---|---|---|---|---|---|
| Shock rings | `shockwave` x8, `punch18`, `Round Spikey Impact`, `circle1`, `impactcirlceb`, `Quick circular explosion`, `3`, `2`, `2x`, `2xx`, `5xx` | 134323380005873, 114681073274543, 17584900046, 18350947061, 17721874069, 119469865097672, 8048608283, 10859315454, 8904012224, 10149702982, 12404181199 | 1-2 | 0.05-0.8 | 0 > 9.3-35 | VPerp, white and grey, light and LE -2 twins |
| Crescents | `cres s` (12), `cres` (5), `cs` x2, `cs1a`, `cs1b` | 17717027574, 86695331342517, 131771800545061 | 1-12 | 0.06-1.54 | 0 > 11-29 | RotSpeed 44-2755, grey -> black |
| Upward jets | `jump1`, `jump2`, `jump3` | 18284511383, 18284125999, 18284687223 | 1-2 | 0.16-0.81 | 0-6 > 16-24 | speed 0-42 |
| Debris and smoke | `pebble` (25), `rock` x2 (5), `Smoke` x2, `Wind` x3 | 104366780293196, 124752080511673, 139878739860882, 15811890822, 139438232152559, 133793860760571 | 2-25 | 0.09-1.95 | pebble 0 > 0.48 > 0; smoke 0 > 8.1 | pebble speed 26-117, accel y -227 |
| Spark | `spark2`, `aasdimp5`, `cs1a` | 84331160157448, 89146164388812, 85894449044673 | 1 | 0.05-0.09 | 0 > 7.3-14.4 | Br 24-45, Z 4-5 |

The `ending` puff is the same recipe at about 55 percent scale (rings 6-21 studs, pebbles 0.27, smoke 2.6-4.6) plus
one ground-coloured smoke (tex 84908087206219, N 9, `UseGroundColor`).

## 6. Beams, sound, scripting technique

**Arc beam rig.** One invisible part holds attachments `A0` and `A1` 29.2 studs apart (x +14.31 and -14.91), yawed
+90 and -90 degrees so their tangents point the same way, with `CurveSize0 = CurveSize1 = 20.02`. That gives a
half-ellipse bulging about 15 studs forward (0.75 x 20). Four beams share the two attachments, 40 segments each,
TextureLength 0.9, TextureSpeed 0, transparency near 0 along the whole length with a 0.13 fade at one end:

| Beam | Texture | Colour | Brightness | Authored Width0 / Width1 | `Width0_Start` / `Width1_Start` |
|---|---|---|---|---|---|
| main | 73718879688232 | #5e98ff | 8 | 14.63 / 10.51 | 33.58 / 30 |
| body | 99412826816784 | #5b78ff | 1 | 17.07 / 10.51 | 50.37 / 30 |
| light | 113943982555969 | #6caaff | 5 | 34.14 / 0 | 30.22 / 30 |
| dark under-layer | 113943982555969 | #0a2951 | 5 | 28 / 0 (CurveSize 19.41, ZOffset -0.02) | 32.13 / 30 |

Why four: a bright core, a mid body, a light edge and a dark navy copy of the edge texture pushed 0.6 stud inside
(smaller curve) and behind. The dark copy is the outline that keeps a blue arc readable against sky. Width0 and
Width1 differ, so the arc tapers from one end to the other like a brush stroke. In `Slash` the part sits 0.9 stud
above the root and is rolled 10 degrees; in `Slash2` it is yawed 25 degrees and the attachments are flipped, so the
second cut comes from the other side.

**Sound.** None played here (two unused Sound children, see section 3).

**Scripting technique: the standstill.** The freeze is not a pause of the whole game; it is three property writes on
the effect's own instances:

1. Emit and enable everything normally at t = 0 and start the beam at 35 percent of its design width.
2. At 0.1 s set `ParticleEmitter.TimeScale` to 0.02 on every emitter and `Beam.TextureSpeed` to 0.02, remembering
   each beam's speed. Existing particles keep their position, size, flipbook frame and alpha, and age at 2 percent.
   0.02 instead of 0 keeps a barely perceptible creep (1.75 s of hold = 0.035 s of particle time), which looks
   alive rather than like a rendering bug (inferred).
3. At 1.85 s tween TimeScale back to 1 and TextureSpeed back to the stored value over 0.2 s, and tween the beam
   widths to their end values (0). Because the ramp is a tween, motion resumes with an ease instead of a snap.

The 0.1 s head start is the important number: it lets the 1-3 frame flashes burn out and the arc flipbooks reach a
good frame before the hold begins.

Other techniques: stage-per-call sequencing; vertical offsets per stage to hit the floor (-2, -2.8, -2.75 studs
from the root); blade effects parented into named attachments (`Base`, `Tip`) on the weapon so they inherit its
motion; a ground burst authored with a built-in 0.2 s `EmitDelay` on every emitter so it can be spawned together
with the blade glint and still land one beat later.

```lua
-- Freeze an already-emitted effect in place, then release it.
local function holdEffect(root: Instance, freezeAt: number, releaseAt: number)
	local beamSpeed: { [Beam]: number } = {}
	local ramp = TweenInfo.new(0.2)

	task.delay(freezeAt, function()
		for _, item in root:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item.TimeScale = 0.02                 -- near-zero, not zero: a slow creep reads as "held"
			elseif item:IsA("Beam") then
				beamSpeed[item] = item.TextureSpeed
				item.TextureSpeed = 0.02
			end
		end
	end)

	task.delay(releaseAt, function()
		for _, item in root:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				TweenService:Create(item, ramp, { TimeScale = 1 }):Play()
			elseif item:IsA("Beam") then
				TweenService:Create(item, ramp, {
					TextureSpeed = beamSpeed[item] or 1,
					Width0 = item:GetAttribute("WidthEnd0") or 0,
					Width1 = item:GetAttribute("WidthEnd1") or 0,
				}):Play()
			end
		end
	end)
end

-- Curved slash from one beam pair: half-ellipse of a given width.
local function buildArc(part: BasePart, width: number, bulge: number): (Attachment, Attachment)
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.CFrame = CFrame.new(width / 2, 0, 0) * CFrame.Angles(0, math.rad(90), 0)
	a1.CFrame = CFrame.new(-width / 2, 0, 0) * CFrame.Angles(0, math.rad(-90), 0)
	a0.Parent, a1.Parent = part, part
	-- every beam on this pair: CurveSize0 = CurveSize1 = bulge / 0.75
	return a0, a1
end
```

## 7. Why it works / what to steal

1. A time-freeze is `TimeScale = 0.02` on the emitters and `TextureSpeed = 0.02` on the beams, applied 0.1 s after
   the emit, held about 1.75 s, released with a 0.2 s tween.
2. Always give the effect a head start (about 0.1 s, 6 frames) before freezing so short flashes are gone and
   flipbooks are mid-animation.
3. Freeze the dust too. Hanging ground dust (lifetimes 0.5-2.6 s, so still young at 0.1 s) sells stopped time
   better than the arc does.
4. Play the same cut once without the hold first (`Slash`: beam widths to 0 in 0.22 s). The audience learns the
   normal speed, then the second cut breaks it.
5. Hold the beam at 35 percent of its design width, then thin to 0 over 0.2 s on release.
6. Arc beam: two attachments yawed +90 and -90 degrees, equal CurveSize of about 0.69 x the span (20 for 29 studs),
   40 segments, four stacked beams: core Br 8, body Br 1, light edge Br 5, dark navy edge on a 3 percent smaller
   curve with ZOffset -0.02.
7. Make Width0 and Width1 different so the arc tapers.
8. Jump: three expanding rings (4.4-5.1 -> 14.5-16 studs, 0.45 / 0.55 / 0.75 s, start transparency 0.8 / 0.85 / 0.9)
   plus one contracting rising column (12.5 -> 2.25 wide, +2.7 studs, 0.8 s, Quad Out).
9. Scale the mesh recipe to the event: 15 studs for a hop, 22-27 for a power pop, same meshes.
10. Blade glint: locked star sprites with Squash up to +64 and RotSpeed 200-700, Z 10, 0.7 s; the closing glint is
    16 percent larger, 0.15 s longer and spins the other way.
11. Blade sparks: speed 0 with a local acceleration of 80 along the blade, drag 5, 0.2-0.4 s.
12. Author a fixed `EmitDelay` (0.2 s) into a prefab when it must always trail another effect spawned on the same
    frame.
13. Add 50-60 stud sprites at 0.8-0.97 transparency for 0.04-0.25 s to brighten the screen around a big slash
    without a post effect.

### Flaws / anti-patterns

- The `Rest` wait is `2.1 - 1.267 / speed`: as speed rises the wait gets longer (0.83 s at 1x, 1.47 s at 2x), and
  below 0.6x it goes negative. The next wait (`0.933 / speed`) scales correctly. The intended form is almost
  certainly `(2.1 - 1.267) / speed`. Divide the whole animation offset, never one term.
- The freeze has no camera, sound or screen support: no shake, no audio duck, no desaturation, and two Sound
  children are left unused. The effect works but the hold has no start or end accent.
- `Glow` and `Rest` index `WeaponModel` without a nil check (the sibling sword module checks). A caster without the
  weapon model errors. `Glow` and the first half of `Rest` are also copy-pasted with only two numbers changed
  (0.5 / 0.2 vs 0.7 / 0.4); it should be one function with parameters.
- `Slash2` bypasses the shared emit helper and calls `Emit` directly, so `EmitDelay` and `EmitDuration` attributes
  on that prefab are ignored without warning.
- `Slash2`'s start-width expression mixes `Width0_Start` with `Width1_End` (so Width1 is always driven to 0 at the
  start). It looks like a typo that happened to look fine.
- The mesh loop in `Slash` finds nothing (that model has no Start/End children): dead code.
- Two attachments named `VFXLines` exist; the script can only ever reach the first. The second (rotated 90 degrees)
  and the whole `MeshSlash` model are unused weight in the module.
- Debris lifetime 4 s for a 0.22 s effect (`Slash`).
- Emitter names such as `ahhbluromg`, `waveblackahaha`, `practicles`, `333131` hide their role.

## Gaps

- Tags, the animation, and the server timings between the five stage calls are not in the extract, so the real gap
  between `Slash` and `Slash2` and the total skill length are unknown (the module-side sum is roughly 0.8 + 0.25 +
  2.05 + 1.8 s).
- Whether the beams are authored `Enabled = false` cannot be confirmed from the dump (the script enabling them
  implies it).
- This module's `Fire` takes the data table as its first parameter while its siblings take it as the second; the
  dispatcher call convention was not checked here.
- The blade's `Base` and `Tip` instances belong to the weapon model, which is outside this module.
