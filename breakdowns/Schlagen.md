# Schlagen

111-line script, 246 instances: 142 ParticleEmitters, 6 mesh layers, 2 beams, 1 procedural-lightning attachment,
1 highlight, 3 sounds, no lights. Three templates: `ArmFX` (5 attachments for the caster's left arm), `Pre`
(target-marker part) and `Strike` (the bolt, fired through the attribute-driven emitter library).

## 1. What the player sees

The caster's left arm crackles with blue electricity while a blue telegraph circle with rising sparks and dust
sits on the target spot for 1.1 s; then a vertical lightning bolt slams onto that spot with a blue screen flash,
a very hard shake, a ground shockwave and a rising storm cloud. Category: **slam/AoE (telegraphed lightning strike
at a target position)**.

## 2. Timeline

Fire params: `Character`, `Speed`, `CFrame` (the target spot, chosen by the server). Times for Speed = 1.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Cancel listener | Connects to the caster's `Status` folder `ChildRemoved`; when `MoveActive` disappears it destroys everything in a tracking list (sound, arm attachments, `Pre`) and disconnects. |
| 0 | Sound `Electric` | id 9116278304, speed 1.1, vol 0.825, on the root part; tracked for cancel. |
| 0 | `ArmFX` | 5 attachments cloned into `Left Arm` at 1.18-1.35 studs below the arm centre (the hand), recoloured to the player's form colour if active, emitted, destroyed at 3.0, tracked. |
| 0-0.8 | Arm crackle | Emitter streams with EmitDuration 0.4-0.8 (see 5a); a second pulse at **0.5** (5 emitters with EmitDelay 0.5) and small glows at 0.1. |
| 0 | `Pre` telegraph | Thin 3 x 0.1 x 3 part placed at the target CFrame in `workspace.Debris`, recoloured, destroyed at 7.0, tracked. Its ~22 emitters are authored `Enabled` and stream from the moment it is parented (Rates 1-60). |
| 0 | Sound `StrikeActivation` | id 6994934244, speed 1.2, vol 2, parented to `Pre` (so it is heard at the target, not at the caster). |
| 1.117 | Strike gate | Listener disconnected. Intended: stop if cancelled (see flaw). |
| 1.117 | Telegraph off | Every emitter in `Pre` `Enabled = false` (live particles finish naturally, 0.03-3 s). Every PointLight in `Pre` would fade Brightness and Range to 0 over 0.4 s after a 1 s delay, but the template has none. |
| 1.117 | Screen flash | Only if the local character is within 80 studs of the caster: full-screen frame colour (3, 146, 255), to transparency 0.125 in 0.085 s, hold 0.0125 s, back to 1 in 0.085 s (0.18 s total). |
| 1.117 | `Strike` | Cloned, pivoted to the target CFrame, recoloured, emitted through the library, destroyed at 9.117. |
| 1.117 | Sound `Lightning` | id 8068501155, vol 2, at the strike position. |
| 1.117 | Shake + contrast | `ScreenshakeAtPoint(strike, {Intensity 200, Duration 0.42, Range 90, ContrastFlash = true})`. |
| 1.117-1.47 | Bolt | Beam widths 10 -> 0 over 0.35 s; textured beam 35 -> 0 over 0.095 s; flashes 0.02-0.13 s. |
| 1.237 | Late flares | `FLARE2` / `PREFLARE` at +0.12. |
| 1.357-1.917 | Lightning flicker tail | `L3` (+0.24) and `L3Linger` (+0.3) streams for 0.5 s each. |
| ~2.7-3.7 | Residue | Ground glow 1.4-1.6 s, clouds 1.2-1.6 s, rocks and dust up to 2.7 s, wind 3.25 s. |
| 9.117 | Cleanup | Strike model destroyed. |

Total: 1.117 s telegraph, ~0.5 s bolt, ~2.6 s residue, 9.1 s to last destroy.

Why 1.117 s: a telegraph must be long enough for the target to react (a 1.1 s ground marker is a dodge window,
inferred) and the arm-pulse at 0.5 s is the halfway tell. The strike frame stacks all four screen tools (flash,
contrast, shake, sound) on one frame so the hit reads even off-screen.

## 3. Camera, screen and lighting

- **Shake** Intensity 200 = camera magnitude 10 (shaker multiplies by 0.05), roughness 9, position influence 0.55,
  rotation 0.18, fade-in 0.02 s, fade-out starting at 0.42 s; only for characters within 90 studs of the strike.
  This is 2.5x the large beam blast in this batch (80) and 4.4x a transformation (45): reserved for a
  sky-to-ground impact.
- **ContrastFlash** (via the shake option): ColorCorrection to Brightness 0.1, Contrast 2, Saturation -1, Tint grey
  163 over 0.1 s, back after 0.05 s over 0.1 s, removed at 0.25 s.
- **ScreenFlash** blue at 0.125 transparency for ~0.18 s. Combined with the desaturating contrast flash on the same
  frame it produces a blue-tinted greyscale frame (inferred from both running together), the classic "lightning
  lit the world" look. Gated by the distance from the *caster*, not the strike; the shake is gated by the strike.
- **Highlight** inside the lightning attachment's part (fill 0.294, 0.6, 1, fill transparency 1, outline 0.95): set
  up for the procedural lightning tool; effectively invisible as authored.
- No lights (the script fades PointLights that the template does not contain).

## 4. Mesh VFX

All offsets relative to the strike CFrame (`up` = studs above it). Durations are `EffectDuration`.

| Layer | Mesh / texture | Start: offset, size | End: offset, size | Dur | Transparency | Notes |
|---|---|---|---|---|---|---|
| ehe5 (burst shell) | MeshPart 78165263765331, Neon #fafafa | up 0.1, 2.6 x 1.8 x 2.6 | up 9.0, 31 x 14.9 x 32.5 | 1.0 | part 0.8 -> 1 | rotates ~140 deg yaw; grows 12x while lifting 9 studs: the dome of air pushed up and out |
| Wind A | mesh 70748882767267, decal tex 86131384216074 HDR x10 (Right face) | up 0.8, 6.3 x 4.25 x 8.5 | up 0.4, 20.2 x 16.9 x 31 | 1.4 | decal 0.7 -> 1 | yaw flips 180 deg; ground-level swirl |
| Wind B | mesh 7722530552, decal tex 108886089477305 | up 0, 14.4 x 14 x 14.4 | up 1.0, 21.4 x 6.9 x 21.4 | 0.6 | decal 0.4 -> 1 | height halves while width grows 1.5x: a column squashing into a ring |
| Flipbook column | mesh 136867373491158, 16-frame decal flipbook (frame textures 81074786662104 ... 80388208890497), first tex 128598236397646 | up 4.1, 9.6 x 15.5 x 15.5 | up 5.2, 19.3 x 17.7 x 30.9 | 1.3 | decal 0.5 -> 1 | random yaw -360..360; authored as a constant emitter (Rate 4) |
| Streak | mesh 8501563708, decal tex 9572542664, colour HDR x3529 | up 6.5, 4.3 x 0.7 x 0.7, tilted | up 2.3, 0.9 x 4.6 x 4.6, flat | 0.883 | decal 0.8 -> 1 | a horizontal slash that drops 4 studs and turns into a disc; absurd HDR value = clipped pure white |
| Riser | mesh 8501563708, flipbook decal #0cffff HDR x3.72 | up -0.4, 1.2 x 0.3 x 0.6 | up 13.9, 2.3 x 0.6 x 1.2 | 0.3 | decal **-5** -> 1 | climbs 14 studs in 0.3 s; opaque for about the first half, then fades (hold-then-fade trick) |

Why:

- **Everything goes up**: shell +9, riser +14, flipbook +1.1, a spinning part model +15.5 (0.28 s). A strike from
  above is sold by what bounces *up* off the ground: the eye follows the debris back toward the sky the bolt came
  from.
- **Ground-level layers grow wide, not tall** (wind A 31 studs, wind B 21 studs, height 7-17): the footprint tells
  the AoE size; matches the 21-stud ground part `schla` that carries the impact emitters.
- **Durations** 0.28, 0.3, 0.6, 0.88, 1.0, 1.3, 1.4 s: brightest/smallest shortest, widest longest. Start
  transparencies 0.4-0.8 except the riser (-5) and the opaque flipbook frames.

## 5. Particle stack

### 5a. `ArmFX` (5 attachments, 34 emitters, on the hand)

| Group | Role | Values |
|---|---|---|
| `thebrightstuf` | Charge motes | `Dotted2` 55 dots, life 1.6-2.0, speed 2-11, Drag 2, size 0.18-0.23 -> 0, B 9, LE 0; `SmallweirdDo` 15, speed 14-24, Drag 6.5, B 25; `rotblues` 35, life 0.9-1.4, RotSpeed +-300; one 6.4-stud flare 0.17 s (Drag 25, Squash -0.7) and one 4.3-stud flarepack 0.4 s. Total ~107 motes drifting off the hand. |
| `TimeIt` (EmitDelay 0.5) | Mid-charge pulse | `GLOWRING` 3x 4.3 -> 0.5 in 0.12 s (EmitDuration 0.2), colour #83a0ff -> #1a3fb6; `IMPACTO` 3.6 studs with **LE -3**, B 25; second `IMPACTO` 0.5 -> 5.5, B 125, LE -1, RotSpeed -2358; `WAW` 3-stud card 0.6 s, LE -1. A dark-cored flash at the hand at 0.5 s. |
| `Attachment` x3 | Electric streams | Life 0.025-0.1 s, EmitDuration 0.45-0.8, sizes 0.5-4.2: `RAura` 15, `Elec`/`ElecT` 5 / 4 with SpreadAngle 1000 and Squash 2 (thin arcs), `ElecB` 4, `mainlightnin` 1, `Electricity` 1 (B 9). Black ink cards `B`, `BInk`, `BInk2`, `BBack`, `B_LineM(S)` (#000000, 0.04-0.1 s, B 15, ZOffset -1 / -2) behind the blue arcs. `Background` glow 6.1 studs, 0.3 s. |

Very short lives (25-100 ms) at continuous rates give flicker; each arc is visible for 1-6 frames. Black ink
cards sit *behind* (negative ZOffset) the blue additive arcs so the electricity reads against bright skies.

### 5b. `Pre` telegraph (~22 emitters, streaming 0-1.117 s, on the ground at the target)

| Role | Emitter (tex) | Values |
|---|---|---|
| Ground ring | `cres1` (18251966320) Rate 33, 0 -> 13.1, life 0.23-0.45, RotSpeed 264, B 0.1; `Wind` (17771408658) Rate 9, 0 -> 28.4, life 0.5-1.2, RotSpeed 150-250, ZOffset 4; `Cir` (18562662708) 0 -> 16.3, B 25 | The circle that marks the AoE: ~28 studs, roughly matching the 21-31 stud impact meshes. |
| Glow flashes | `Flashes` x3 (Rate 1-9), 7.5-15.6 studs, life 0.55-0.91, dark blues #0e2898 / #1d5898 at B 12-25 | Slow throbbing floor glow. |
| Flicker | `RAura` Rate 35, life 0.03; two small emitters Rate 50 / 3, life 0.05-0.1, one LE -1 | Electric fizz on the marker. |
| Rising sparks | `Bits_small` (1084962479) Rate 25, life 2-3, speed 8-29, accel +4.2, B 10 | Floating up = "something will come from above". |
| Dust | `DustUp` Rate 3, 7.6 studs, life 1-2; `Bits` debris #e1e1e1 -> #989898, gravity -3.7 | Grounds the marker. |
| Lightning crackle | `Lightning2_Linger` (11372187376, 4x4) Rate 25, life 0.2-0.4, B 13; `L3` Rate 60, life 0.006-0.028 (1-2 frames), B 20-45 | Single-frame bolt flicker on the marker. |

### 5c. `Strike` impact (`schla` 21-stud ground part + `Beam` part, ~85 emitters)

| Group | Role | Values |
|---|---|---|
| `Beam/Main` (up 23.4) | Bolt body | 3 vertical flipbook cards 15.6-21.7 studs, FacingCameraWorldUp (stay vertical while facing the camera), life 0.055-0.09, EmitDuration 0.2, one LE -3. |
| `Beam/Cloud` (up 34.5) | Storm cloud | `Cloud` 0 -> 47.9 and `CloudMain` 0.08 -> 23, life 0.92, LE 0, #d2d2d2, Drag 8.9; `Glow` 0 -> 92.8 in 0.068 s (sky flash); 5 cards 14-17 studs, life 0.2-0.76. |
| `Beam/Attachment` (up 19.7), `Beam/Glow` (up 0.3) | Down-streak + chroma ring | `CoolThingy` 0 -> 21 -> 0, speed 62, Drag 32, LE -2; `chroma` 0 -> 51.8, speed 88, LE -2. |
| `schla` top level | Ground flicker and debris | `L3` / `L3Linger` (single-frame bolts, +0.24 / +0.3 s, 0.5 s streams); `Dust` 25, life 0.5-2.5, gravity -20, LE -1; `Rocks1` 7, speed 15-77, gravity -108, LE -1, #aaaaaa; `stars` 9; `SmokeB` 2, life 0.5-2.5; `speedlines` x4 speed 348-496, Drag 48-56, life 0.02-0.07. |
| Impact attachment (up 0) | Impact frame | `circlearound` x2 0 -> 17..22, B 100, LE -2, RotSpeed +-5854, Drag 32.5; `BLACKED glow` 0 -> 61.4, LE -2.5, black; `DARKFLARE` 25 -> 0 in 0.37 s; `PREFLARE` 12.6 / 30.3 -> 0; `FLARE2` 3x at +0.12 s, TimeScale 0.3; `Glowcircles` RotSpeed 3379. |
| Ground (`Wind`, `New`) | Shockwave and ground glow | `wind` 4x 33.6 studs, life 0.3-3.25; `Impact` 2x 0 -> 24.7, B 21, LE -1; `GROUND` x2 0 -> 8.3 / 14.1 with colour to black, life 1.4-1.6; `CircleWhite` 0 -> 22.9; `glow` 0 -> 45.4, B 15; `star` 41.5 -> 0 in 0.07 s, RotSpeed 1000; `Specs` sparks speed 36-178, gravity +9.8; smoke 3 + 5 + 3 with gravity -88 on one. |
| `Attachment` (up 3.7), (up 37.5) | High smoke | `cloud` x4 at up 37.5, 2.8 -> 25.6 studs, life 0.4-1.6, B 0, LE 0.6 (dim, grey #484848-#545454); `Realistic`/`Stylized` smoke 0 -> 39.6 / 19.8. |
| `Attachment` (up 0) | Lightning sparks | `lightning st` 5 + 5, speed 41-426, Drag 22-48, life 0.02-0.9; `lightningggu` **B 455**, 21.8-23.8 studs, life 0.13-0.33; `elec1` 5x 28 studs, life 0.03. |

Key values: bolt-frame lives are 0.006-0.1 s (1-6 frames); residue 0.5-3.25 s. Brightness spans 0 (smoke, LE 0)
to 455 (one bolt card): the extreme Brightness is used on a single card so the bolt clips to white while
everything else keeps its colour.

## 6. Beams, sound, scripting

**Beams** (both on the `Beam` attachment 11.4 studs *below* the ground, pitched 88.7 deg so Attachment1 at 51.9
studs along its axis ends ~40 studs above the ground; FaceCamera, colour #384cff, LE 0.5):

| Beam | Texture | Brightness | Width start -> end | Duration |
|---|---|---|---|---|
| core | none (solid) | 25 | 10 / 9 -> 0 | 0.35 |
| textured bolt | 123729088029604, TextureLength 5, TextureSpeed 0.58 | 0 (colour only) | 35 / 35 -> 0 | 0.095 |

Starting the bolt below ground hides its end inside the floor, so it reads as hitting the ground rather than
stopping on it. The wide textured beam lives 6 frames, the solid core thins for 21 frames: flash then afterimage.

**Procedural lightning attachment** `LightningM1`: authored for a segment-lightning tool (7 segments, jaggedness
10, Rate 15, EmitDuration 0.24, segment life 0.067-0.1 s, width curve to 0.517, length 4 -> 1, colour #7daaff,
mirrored paths, sphere spread, two target points 53 studs apart). The emitter library in this extract has no
handler for it (see Gaps).

**Sound**: three one-shots. Charge sound on the caster, activation sound on the telegraph part (positional at the
target so the victim hears it from where the danger is), strike sound at the impact position.

**Technique**:

- Telegraph at the server-given CFrame, impact at the same CFrame: the client never raycasts; the server owns the
  target.
- Cancel-by-status listener that destroys a tracked list, plus a gate before the strike.
- Flaw as decompiled: the gate tests a local copy of the "still active" flag taken *before* the wait, so it is
  always true; the strike fires even after a cancel (the telegraph and arm effects are destroyed, though).
- Screen flash gate dereferences the local character without a nil check.
- Telegraph emitters are just enabled on parent and disabled on strike: no per-emitter scheduling.

```luau
-- Telegraph-then-strike with a cancel that also stops the strike.
type StrikeTemplates = { telegraph: BasePart, strike: Model }

local function telegraphStrike(statusFolder: Folder, target: CFrame, templates: StrikeTemplates, windup: number,
	onStrike: (Model) -> ())
	local cancelled = false
	local telegraph = templates.telegraph:Clone()
	telegraph.CFrame = target
	telegraph.Parent = workspace

	local connection = statusFolder.ChildRemoved:Connect(function()
		if not statusFolder:FindFirstChild("MoveActive") then
			cancelled = true
			telegraph:Destroy()
		end
	end)

	task.delay(windup, function()
		connection:Disconnect()
		if cancelled then
			return -- read the live flag, never a copy taken before the wait
		end
		for _, item in telegraph:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item.Enabled = false -- let live particles finish
			end
		end
		task.delay(6, function()
			telegraph:Destroy()
		end)

		local strike = templates.strike:Clone()
		strike:PivotTo(target)
		strike.Parent = workspace
		onStrike(strike)
	end)
end
```

## 7. Why it works / what to steal

- A ground telegraph that is the same size as the impact (28-stud ring vs 21-31-stud impact meshes) and whose
  particles rise, then a bolt that starts below the floor.
- Strike frame = screen flash (blue) + contrast flash + shake 200 + positional boom on the same frame.
- Electricity built from 1-6-frame particles at continuous rates over black ink cards placed behind them.
- Mesh layers all moving upward from an impact that came from above.
- A single super-bright card (B 455) to clip the bolt to white while the rest keeps its hue.

Flaws: cancel gate checks a stale copy; PointLight fade code with no lights; the flash gate can error with no
character and uses caster distance; the procedural lightning attachment may never render; a mesh decal colour of
HDR x3529 (any value above ~x10 is already clipped); `Pre` carries EmitCount/EmitDelay attributes that nothing
reads.

### Rules

1. Telegraph at the exact server target for 1.0-1.2 s; size the telegraph ring to the damage area.
2. Put the activation sound on the telegraph, not on the caster.
3. Give a long charge a mid-point pulse (here at 0.5 s of 1.117 s).
4. On release disable telegraph emitters instead of destroying the part, so particles finish.
5. Sky-to-ground strikes: start the bolt beam below the floor; make the textured beam ~0.1 s and a thinner core
   ~0.35 s.
6. Stack screen flash, contrast flash, shake and sound on the strike frame; scale shake to the hit (200 for a
   lightning strike vs 45-80 for blasts).
7. Make impact meshes travel upward and the ground layers grow wide.
8. Electricity: life 0.025-0.1 s, continuous Rate, dark ink copies behind (ZOffset -1 to -2).
9. Re-read the live cancel flag after every wait.

### Anti-patterns seen

- Copying a mutable flag into a local before a wait and testing the copy.
- Script logic for instances that do not exist in the template (PointLights).
- HDR colour multipliers in the thousands.
- Authoring attributes for a tool that the runtime does not support.

## Gaps

- No handler for the procedural lightning attachment (`LightningM1`, attributes `Segments`, `Jaggedness`,
  `ProjectileSpeed`, ...) exists in the extracted emitter library; whether it renders is unknown.
- Bezier curve attributes are binary; mesh easing beyond the `Sine,Out` / `Cubic,Out` labels is unknown.
- Tags are not in the extract: the flipbook column and the spinning `1` model are authored as constant emitters
  (`Enabled = false`, Rate 1-4) and may not show in a one-shot emit.
- The animation the 1.117 s wait syncs to is not in this module.
