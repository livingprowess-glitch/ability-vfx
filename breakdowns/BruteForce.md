# BruteForce

**What the player sees:** black pressure streaks rise off the user while they wind up; if the move connects to its active state the body flashes white, a lens-flare glint pops in front of the face with a short shake, and 0.55 s later a large red-and-white slash ring tears around the user with a heavier shake. If the move is cancelled at 0.15 s only the black streaks and the swing whoosh happen.

**Category:** slash (charged, with a gated release). Script 92 lines, 75 instances: 4 sounds, 1 Highlight, 2 carrier parts, 1 attachment template, 67 emitters. No meshes.

## Timeline

Arguments: `Character`, `SlashSpeed` (animation speed multiplier, divides the two later waits). Times below at SlashSpeed 1.

| t (s) | what fires | values |
|---|---|---|
| 0 | Sound `Swing` on the root | id 7171591581, PlaybackSpeed 1.2, Volume 0.8 |
| 0 | Clone `IntensityParticles` (7 x 5.7 x 3.8 invisible box) to the root CFrame, unanchor, massless, weld to the root | destroyed at 4.0 s; its 8 emitters are authored Enabled, so they stream at their Rate from the moment they are parented |
| 0.15 | Gate: is the `MoveActive` status present on the character? | if not: destroy the streak box, stop |
| 0.15 | Sound `Gust` | id 7123907538, PlaybackSpeed 1.44, Volume 1.3 |
| 0.15 - 0.50 | Clone `Highlight` (white fill, Occluded, template transparencies 1/1) into the character, tween Fill 1 -> 0.5 over 0.35 s | Outline stays 1; tween through the shared Tween effect (default Sine InOut) |
| 0.40 (0.15 + 0.25/S) | Clone `Start` attachment into the Head, emit; Sound `shine` | id 5855424694, PlaybackSpeed 1.1, Volume 0.8 |
| 0.40 | `ScreenshakeAtPoint` at root | Duration 0.15, Intensity 25 (magnitude 1.25), Range 45 |
| 0.95 (0.40 + 0.55/S) | Highlight Fill 0.5 -> 1 over 0.4 s | gone at 1.35 s |
| 0.95 | Disable every streak emitter | existing streaks finish within 0.1 s (lives 0.02-0.5) |
| 0.95 | Sound `Slash1` on the root | id 6051772613, PlaybackSpeed 1.2, Volume 1 |
| 0.95 | Clone `SlashEffect` at root CFrame rotated 180 degrees yaw and -90 degrees roll, emit | destroyed at 4.95 s |
| 0.95 | `ScreenshakeAtPoint` at the slash | Duration 0.35, Intensity 45 (magnitude 2.25), Range 45 |
| about 2.5 | last slash particle gone | longest life 1.58 s (`cres`) |

Total: 0.95 s wind-up, about 1.6 s release tail, cleanup at 4 s / 4.95 s.

## Camera, screen and lighting

| moment | effect | numbers | why |
|---|---|---|---|
| 0.15-1.35 s | white Highlight | Fill 1 -> 0.5 in 0.35 s, hold 0.45 s, back to 1 in 0.4 s; Outline hidden | marks the charged state on the whole body without an outline, so it reads as "glowing" rather than "selected" |
| 0.40 s | small shake | 25 for 0.15 s, 45 studs | punctuates the glint: the "ready" beat |
| 0.95 s | big shake | 45 for 0.35 s, 45 studs | the release; 1.8x the intensity and 2.3x the duration of the ready shake, so the two beats are ranked |

No colour correction, FOV or light. The escalation is carried by shake ratio and sound order (whoosh, gust, shine, slash).

## Mesh VFX

None. The slash ring is built from VelocityPerpendicular sprites.

## Particle stack

### A. Pressure streaks (`IntensityParticles`, welded box around the body, streaming 0 - 0.95 s)

All black `#000000` / `#343434` / `#545454`, LightEmission 0 to 0.25: subtractive-looking dark marks rather than glow. Particles spawn throughout the 7 x 5.7 x 3.8 box.

| emitter | tex | Rate (/s) | life (s) | speed | size | ZOffset | notes |
|---|---|---|---|---|---|---|---|
| `StripesUp`, `StripesUp3` | 100273122167227, 110607187566325 | 27.5, 27.5 | 0.05 | 92 / -4 to 89 | 0 -> 3 -> 1.5 -> 0, Squash up to 3 | 1, 6 | VelocityParallel, Rotation -90: vertical stripes that flash upward 4-5 studs in 3 frames |
| `Pressure` | 12270584922 | 27.5 | 0.05 | -14 to 14 | 1.6 -> 1.3, Squash 0.5 | 11 | the highest ZOffset of the batch: always on top of the body |
| `l1`, `l3` | 71498388158941, 97449122529607 (4x4) | 25, 25 | 0.05-0.1 | 33, 27.6 | 0 -> 2.3-2.7 -> 1 | 3 | thin lines, spread 5 |
| `Lines` | 77985811381306 (2x2, 171 fps) | 45 | 0.02-0.04 | 28-63, Drag 8.9 | 2.75 const, Squash 0.5 | 4.5 | Disc shape, 1-2 frame streaks |
| `15` | 16010204912 | 7.5 | 0.035-0.1 | 3.4-17 | Squash 0 -> 0.8 | 1 | sparse spikes |
| `2` | 14505776454 | 1 | 0.2-0.5 | 2 | 0 -> 2.2 -> 3.2 | 1 | rare soft swirl, RotSpeed 100 |

About 180 particles per second, each alive 1-6 frames, so at any moment roughly 6-10 are on screen: flicker, not fog.

### B. Glint (`Start` attachment in the Head, offset (-0.24, 0.12, -0.5): half a stud in front of the face, at eye level)

| emitter | tex | count | life (s) | size | Squash | transparency | Brightness / LE | notes |
|---|---|---|---|---|---|---|---|---|
| `Inward` | 96304240883767 | 1 | 0.1 | 6.48 -> 0 | - | 0 | 55 / 1 | converging flash: energy collapses to a point |
| `Circular Star` | 116452735525212 (4x4) | 1 | 0.2 | 3 | - | 0 | 10 / 1 | |
| `Star1`, `Star2` | 1053548563 | 3, 3 | 0.7 | 0 -> 1.5 / 3.1 at 0.13 -> 0.3-0.6 | -1 -> 4 -> 21.8 -> 64 | 1 -> 0 at 0.63, then 1 at 0.64 | 35 / 1 | RotSpeed 400 / 700; the sprite squashes to a hair-thin horizontal line while fading in, then cuts off: an anamorphic lens streak |
| `Star1b` | 1053548563 | 4 | 0.7 | 0 -> 9.6 at 0.1 -> 1.9 | -2 -> 1.85 -> 9.4 -> 28 | 1 -> 0 at 0.71 -> 1 at 0.84 | 0.1 / 1 | VelocityParallel, the long faint streak |
| `eye` | 122460572393631 | 1 | 0.56 | 4.84 -> 1.68 at 0.07 -> 1.3 | 0.47 -> -1.82 -> 0.14 -> -2.06 | 0 -> 0 at 0.38 -> 0.65 | 6 / 1 | a squashing eye-shine shape |
| `Glow` x2, `FLARE` | 15601489180, 99736705471090, 14827671171 | 1 each | 0.35-0.75 | 0 -> 2-7.3 | - | fade | 2-10 / 1 | soft halo; one at TimeScale 0.3 |

All Locked, ZOffset 1.55-3. Colours `#8a8a8a` / `#787878` (grey at LightEmission 1 = white core with soft edge).

### C. Slash (`SlashEffect`, 47 emitters on 5 attachments)

Orientation (inferred from the CFrames): the part is rolled -90 degrees, and four of its attachments are rolled back by about 90 degrees, so their emission axis points along the root's up axis; VelocityPerpendicular sprites on those attachments lie flat in the horizontal plane around the user. The `Swing` attachment keeps the part's rolled axis, so its sprites stand in a vertical plane. The result is a horizontal slash ring plus a vertical slash sheet crossing it.

| role | emitters | tex | count | life (s) | size | Brightness / LE | notes |
|---|---|---|---|---|---|---|---|
| slash arcs, red | `Slash1`, `Slash16` x2, `Slash13`, `Newpart` x3, `Imaginary` x2, `Slashes2` | 12697203738, 17069553087, 134390177903786, 17069521113, 106601009593513, 97793708029625, 122619665539388, 15070831876 | 1 (Imaginary 15 each) | 0.01-0.3 | 8.9-15.3 | 14-25 / -3 to 1 | colours `#e71010` to `#ff383c`; many at LE -1 with Brightness 14-15 = solid saturated red that does not wash out; fixed Rotation values (-85, -35, 60, 145, 180) give arcs at chosen angles; `Newpart` RotSpeed 1250 with Speed 16.6 |
| slash arcs, white | `Slash`, `Slash31` x2, `Newpart`, `2`, `ParticleEmitter`, `ParticleEmitter3`, `Top` | 77207280746839, 91842381194398, 110685543677898, 94470262052028, 75263329354611, 71419726439913, 16734954586 | 1 | 0.05-1.0 | 6.3-21 | 0.1-15 / -1 to 1 | `#f2f2f2`; the white arcs outlive the red ones (0.2-1.0 s vs 0.01-0.3 s), so the slash ends white |
| dark arc | `Newpart` (`#282828`), `Wind` (`#111111`) | 73169172315561, 100503997432266 | 1 | 0.04-0.78 | 4.6-9.8 / 0.7-8.4 | 14 / 0, 0 / 0.7 | value contrast under the red |
| ring burst | `Impact6`, `Impact252`, `42413`/`333131`, `extra`, `darkwave`, `more` x2 | 129168684324286, 12385813444, 119469865097672 | 1 | 0.03-0.6 | up to 28 (Impact6), 14-20 others | 0-2 / -1 to 0.6 | the same ring textures as ImpaleHit at about 2x size; bright and dark twins |
| spinning crescents | `cres` x4, `few1` | 17717027574, 18914193507 | 2-3 | 0.02-1.58 | 1 -> 17.8-19.3 | 0-15 | RotSpeed 300-5395 deg/s with Speed up to 94 and Drag 4-27: fragments flung around the ring |
| impact sheets | `Impact332` x3, `Impact158` | 13877774093, 13280251453, 18350947061 | 1-2 | 0.12-0.76 | 0 -> 15-17 | 0-0.3 / 0.75-1 | RotSpeed -400 to -100 |
| flash rings | `shock1`, `wind`, `ParticleEmitter1` | 101862460790584, 70553384752044, 14101024770 | 1 | 0.09-0.3 | 0 -> 6.7-11.6 | 0-1.5 / 0.5-1 | |
| swing sheet (vertical) | `Slash31`, `Simple Unlayered Slash`, `Slash16` x2, `cross-country fentanyl`, unnamed | 91842381194398, 16940401365, 17069553087, 134390177903786, 15450560949, 18194764247 | 1 | 0.17-1.0 | 0 -> 11-16.5 | 0.1-25 | EmissionDirection Left / Right for the two sides |

## Beams / trails

None.

## Sound

| t (s) | sound | id | PlaybackSpeed / Volume | role |
|---|---|---|---|---|
| 0 | `Swing` | 7171591581 | 1.2 / 0.8 | wind-up whoosh, plays even if the move is cancelled |
| 0.15 | `Gust` | 7123907538 | 1.44 / 1.3 | loudest sound, starts the charged state |
| 0.40 | `shine` | 5855424694 | 1.1 / 0.8 | glint |
| 0.95 | `Slash1` | 6051772613 | 1.2 / 1 | release |

All pitched up 1.1-1.44: a shorter, brighter attack (inferred).

## Scripting technique

- **Server-state gate after a short delay.** The effect commits only the cheap part (whoosh and streaks) before checking a status flag at 0.15 s. A cancelled or blocked move therefore never shows the glint or slash, and the streak box is destroyed immediately.
- **Welded streaming box.** An invisible box roughly the size of the body is welded to the root (unanchored, massless), and its emitters are authored Enabled, so streaks stream around the moving body without any per-frame code. Stopping them = setting `Enabled = false` on each, letting live particles finish.
- **Attachment into the head** for the glint: it follows head animation exactly.
- **Speed scaling** on the two animation-locked waits only (0.25/S and 0.55/S); the 0.15 s gate is fixed.
- The Highlight is tweened through the shared Tween effect, so the curve is Sine InOut by default.

```lua
-- Commit cheap visuals first, check the move is still live, then commit the rest.
local function chargedRelease(character: Model, speed: number, assets)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return end

	local streaks = assets.Streaks:Clone() :: BasePart
	streaks.CFrame = root.CFrame
	streaks.Anchored = false
	streaks.Massless = true
	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = root, streaks
	weld.Parent = streaks
	streaks.Parent = workspace.Debris -- emitters are authored Enabled: they stream now
	task.delay(4, streaks.Destroy, streaks)

	task.wait(0.15)
	if not isMoveActive(character) then
		streaks:Destroy()
		return
	end
	-- glint at +0.25/speed, release at +0.55/speed ...
	task.wait(0.8 / speed)
	for _, emitter in streaks:GetDescendants() do
		if emitter:IsA("ParticleEmitter") then
			emitter.Enabled = false
		end
	end
end
```

## Why it works / what to steal

1. Four-beat charge: whoosh (0), state glow (0.15), glint with a light shake (0.40), release with a heavy shake (0.95). Shake 25/0.15 s then 45/0.35 s ranks the beats.
2. Pressure streaks as dark, 1-6 frame, vertically stretched sprites at high Rate (25-45/s each) around the body: menacing without hiding the character. Black at LightEmission 0 reads on bright and dark maps.
3. Lens-flare glint: one sprite with Squash ramping -1 -> 64 while fading in over 0.44 s, then cut. Put it 0.5 studs in front of the face.
4. A slash built from fixed-rotation sprites (each arc authored at a chosen angle) plus random-rotation rings, in two crossing planes.
5. Red arcs short (0.01-0.3 s) and at LightEmission -1 for solid colour; white arcs longer (0.2-1.0 s) so the slash ends on white.
6. Gate on server state before showing the payoff.

## Flaws / anti-patterns

- `HumanoidRootPart` is searched on the character before the nil check, and `Head` is indexed without a guard.
- The glint and release use fixed offsets from the time the module was called; a long network delay shifts them against the animation.
- 47 emitters for the slash, several faint duplicates (`Impact332` x3, `more` x2) and Brightness-0 copies.
- One emitter is named with drug slang; names do not describe roles.
- The template box streams as soon as it is parented, so the template itself must never be placed in Workspace.

## Gaps

- `MoveActive` is a server status; when the server sets it relative to the animation is not in the extract.
