# UpwardsKick

**What the player sees.** The caster flashes white with a short shake, a grey wind aura spins on the torso, and a ground burst throws up rocks, dust and a collapsing ring as they plant; a spin follows with swirl meshes and decal slashes, and about 1 s in an upward kick fires a tall stack of spike, ring and swirl meshes with a black-and-white contrast flash and a heavy shake.
**Category.** Slash/strike (rising launcher kick) with ground plant.
**Size.** Script 156 lines. 220 instances: 108 ParticleEmitters, 20 MeshParts + 10 Parts with SpecialMesh+Decal (16 mesh layers across 3 models), 3 Trails, 2 ring-debris spawners, 1 Highlight, 0 beams, 0 lights, 0 sounds.

Arguments: `Character`, `Speed` (animation speed multiplier). All three world models are emitted through the newer attribute-driven emitter (`ForgeEmit` option), not the older Start/End MeshEmitModule loop. Camera-distance cull only on the final flash and shake (50 studs).

## Timeline

`s` = Speed. Values at s = 1 in brackets.

| t (s from Fire) | What fires | Values |
|---|---|---|
| 0 | Screenshake at root | 0.35 s, intensity 50, range 35 |
| 0 | `Highlight` (white fill, fill 0.25 / outline 0.25) cloned on the character from transparency 1 | in 0.15 s; at 0.15 s fades out over 0.15 s; destroyed at 0.5 s. Not speed-scaled |
| 0.15/s [0.15] | gate `MoveActive`; torso `Attachment` (5 looping emitters) parented to the Torso; trail attachment pair + 3 trails added to every visible body part | aura streams until cleanup; both destroyed at +3 s |
| 0.417/s [0.417] | gate; screenshake | 0.15 s, intensity 15, range 45 |
| 0.417/s | `StartModel` pivoted to root, emitted: 5 auto-fire mesh layers, ~25 emitters, 2 raycast ring-debris spawners | meshes 0.2-1.49 s; particles 0.01-3.7 s |
| 0.417/s | dispatcher `GroundRocks` (size 1.5, distance 7.5, at root + 0.25 up) and `PartBits` (at root CFrame) | GroundRocks: 8 positions x 2 rock layers, ground-coloured, held 5 s then 1 s Quad InOut fade. PartBits: 6 bits of 0.4 studs flung at 25-55 studs/s, fade after 1 s over ~3 s |
| 0.45/s [0.45] | gate; `SpinModel` emitted: 5 mesh layers, ~15 emitters | meshes 0.1-1.4 s |
| 0.45/s + (0.5 - 0.417/s) [0.533] | gate | (mixed scaled/unscaled wait, see Flaws) |
| + 0.517/s [1.05] | `UpKick` emitted: 6 mesh layers, ~45 emitters | meshes 0.1-1.35 s; particles 0.03-2.3 s |
| 1.05 | if camera within 50 studs: ContrastFlash + screenshake | flash 0.25 s; shake 0.5 s, intensity 60, range 50 |
| 1.05 | cleanup: all added trails and the torso aura emitters disabled | |
| 0.417/s + 3, 1.05 + 3 | models destroyed | |
| ~6.4 | last ground rocks faded | |

Main action 0 to 2.4 s; ground debris lingers to ~6.4 s.

Why: three beats (plant at 0.417, spin at 0.45, kick at 1.05) mirror the animation's keyframes. The shake ramps 50 (wind-up) -> 15 (plant) -> 60 (kick): a strong opening tell, a small tap so the spin does not blur, then the largest shake with the flash on the kick so the launch is the clear peak.

## Camera, screen and lighting

| When | Effect | Numbers | Why |
|---|---|---|---|
| 0 | Shake | 0.35 s, 50, range 35 | Startup tell; short range so only nearby players feel the wind-up |
| 0 | White highlight | fill and outline 0.25, 0.15 in / 0.15 out | 0.3 s white flash on the body = "this move cannot be ignored" anticipation; white keeps it colour-neutral |
| 0.417 | Shake | 0.15 s, 15, range 45 | Foot plant; weak so it does not compete with the kick |
| 1.05 | ContrastFlash | ColorCorrection 0.1 s to Brightness 0.1, Contrast 2, Saturation -1, tint (163,163,163), back over 0.1 s, removed at 0.25 s | Monochrome impact frame on the launch |
| 1.05 | Shake | 0.5 s, 60, range 50 | Peak; same intensity as the StarLariat take-off |

The final flash and shake are culled when the camera is more than 50 studs from the caster, so distant players are not flashed. The flash here is shown to everyone near, not only to the caster (StarLariat limits it to the caster).

## Mesh VFX

All layers are emitted through the attribute-driven mesh emitter: each layer Model holds `Start` and `End` parts; its lifetime is the `EffectDuration` attribute (fixed ranges here), and transparency goes from `Part_Transparency_Start` to `Part_Transparency_End` (decal layers fade the decal from `Decal_StartTransparency` 0 to 1 while the part stays invisible). Easing curves are stored as encoded bezier attributes (not readable in the extract); where a `Part_TweenParams` string exists it is listed. Positions are relative to each model's invisible `Root` (which sits at the caster root); "along" is the horizontal axis the kick is authored on, "y" is up (ground is y -3.6).

### StartModel (foot plant)

| Layer | Mesh / texture | Colour | Start size -> End size | Start -> End position | Rotation | Life | Transparency | Why |
|---|---|---|---|---|---|---|---|---|
| Circle | 18651634841 (ring), double-sided | #8c8c8c Neon | (18.04, 1.40, 18.05) -> (3.91, 4.38, 3.91) | y -2.8 -> y +5.9 | none | 0.35 | 0.5 -> 1 | A wide ground ring that implodes and shoots up 8.7 studs: air sucked up into the kick |
| FlashSpin | 4920625565, double-sided | white Neon | (4.24, 4.71, 4.12) -> (16.26, 0.69, 15.81) | y -1.2 -> y -3.6 | yaw -90 -> +90 | 0.36 | 0.8 -> 1, Cubic Out | Opposite of Circle: a tall puff that flattens onto the ground while spinning 180 deg. Down-and-out vs up-and-in in the same 0.35 s |
| ShootMesh | 4681227436 (swirl) | white Neon | (3.29, 1.97, 3.29) -> (16.66, 3.59, 16.66) | y -3.0 -> -2.6 | random 0-360 deg start yaw, spins | 1.49 | 0.85 -> 1, Cubic Out | Long-lived ground swirl: a 1.5 s ground read under the next two beats |
| Swirl | 4936753590 | white Neon | (11.24, 3.41, 8.44) -> (3.79, 8.66, 2.84) | y -1.9 -> +2.3 | yaw -3 -> 103 | 1.3 | 0.86 -> 1, Cubic Out | Narrowing, rising cone: a vortex that pre-draws the upward line |
| Wave | Part + SpecialMesh 7225571664, Decal 17495697964 on bottom face, HDR x2.57 | decal white | mesh scale (5.86, 16.86, 5.86) -> (10.80, 9.59, 10.80) | y +1.1 -> y -4.8 | yaw +90 -> -164 | 0.2 | decal 0 -> 1, Cubic Out (mesh Sine Out) | A tall bright column slams into the ground and widens in 0.2 s: the plant's impact frame |

### SpinModel (pivot)

| Layer | Mesh / texture | Start size -> End size | Start -> End position | Life | Transparency | Why |
|---|---|---|---|---|---|---|
| CircleMeshes | 7472640445, double-sided, #f8f8f8 | (0.73, 2.88, 0.73) -> (14.17, 0.50, 14.17) | along +7.5, y +6.3 -> along -4.5, y -1.8 | 1.4 | 0.9 -> 1 | A needle falling 8 studs and opening into a 14-stud disc tilted ~40 deg: the swing arc of the spin |
| Model (swirl) | 96424733832109, double-sided, #e7e7ec | (5.36, 5.59, 4.96) -> (15.77, 19.93, 14.61) | along -3.9, y -2.3 -> along +1.2, y +2.8 | 0.7 | 0.9 -> 1, Cubic Out | Grows into a 20-stud tall shell and rolls ~45-100 deg on two axes: body of the spin |
| Model x2 (decal slash) | Part + SpecialMesh 8501563708, Decal 9572542664, colour HDR x3529 | mesh scale (0.07-0.08, 0.32-0.39, 0.32-0.39) -> (0.49-0.6, 0.12-0.15, 0.12-0.15) | along -0.4 -> +3.0 / +3.8, y 0.1 -> 2.9 / 3.5 | 0.2 and 0.1 | decal 0 -> 1, Quad Out | Two thin rings flip from flat-wide to long-thin in 0.1-0.2 s: a hard white slash streak. The extreme HDR multiplier forces pure white bloom |
| wind1 | 6351288405, double-sided | (12.15, 5.85, 12.11) -> (7.03, 14.55, 7.00) | along +0.8, y +0.7 -> along +2.7, y +2.3 | 0.4 | 0.82 -> 1, Cubic Out (transparency Quint Out) | Bowl that narrows and stretches upward, turned from lying (-85 deg) to standing (50 deg): turns the spin's horizontal energy vertical |

### UpKick (launch)

| Layer | Mesh / texture | Colour | Start size -> End size | Start -> End position | Life | Transparency | Why |
|---|---|---|---|---|---|---|---|
| Shockwave (mesh) | 5671930987, double-sided | #8c8c8c Neon | (11.41, 1.38, 1.38) -> (4.43, 17.94, 17.94) | along -1.8, y -2.3 -> along +4.3, y +2.0 | 0.1 | -3 -> 1 | A long rod snaps into an 18-stud ring tilted ~55 deg in 6 frames. Start transparency -3 keeps it fully solid for ~75% of its life: a solid impact shape, then gone |
| Shockwave (decal) | Ice Part + SpecialMesh 489415286 (spike), Decal 18857903685, HDR x5.88 | white | mesh scale (2.09, 42.68, 1.87) -> (5.38, 4.27, 5.25) | along -8.1, y -1.6 -> along 0, y +0.6 | 0.15 | decal 0 -> 1, Cubic Out | A 43-unit-long spike collapses into a short burst at the foot: a "spear" of light drawn along the kick line in 9 frames |
| Up2 | Part + SpecialMesh 8501563708, Decal 110291038997374, HDR x3.92 | white | scale (0.45, 0.05, 0.05) -> (0.25, 0.27, 0.27) | along -4.4 -> +1.9, y -0.6 -> +0.8; tilt -16 -> -50 deg | 0.23 | decal 0 -> 1, Cubic Out | Flat streak curls into a small ring while the tilt steepens: the foot's upward arc |
| CircleJump | 7472102456, double-sided | #8c8c8c Neon | (5.19, 8.95, 5.19) -> (20.20, 0.39, 20.20) | along +1.4, y +1.2 -> along -6.3, y -2.9 | 0.2 | 0.3 -> 1 | Tall column flattens into a 20-stud disc tilted ~61 deg in 0.2 s: the main shock ring of the launch, relatively opaque |
| meshModel | 121387125059545, double-sided | white Neon | (3.28, 1.49, 2.72) -> (13.12, 12.82, 12.65) | along +7.0, y +2.7 -> along -4.6, y -1.6 | 0.82 | 0.89 -> 1 | Random 0-720 deg starting spin, spin speed 8.5 -> 2.4 (decelerating): a tumbling wind shell that varies every cast |
| Circle | 750305703 | white Neon | (0.31, 0.23, 0.31) -> (18.27, 1.00, 18.27) | along +7.6, y +2.0 -> along -7.6, y -1.3 | 1.35 | 0.89 -> 1, Sine In | Slow faint 18-stud ring standing ~77 deg; Sine In keeps it near full haze to the end: the residue that lingers after the snap |

Why the mesh plan works:
- **Time scale per beat.** Plant layers 0.2-1.5 s, spin 0.1-1.4 s, kick snaps at 0.1-0.23 s with only two slow layers (0.82, 1.35). The launch reads as instant because its brightest layers last 6-14 frames.
- **Opacity vs speed.** The fastest layers are the most opaque (start -3, 0, 0.3); the long ones start at 0.82-0.9. Solid shapes only exist for a few frames, so they read as impact, not as geometry.
- **Every beat pairs an imploding layer with an expanding one** (Circle vs FlashSpin, wind1 vs swirl, spike vs ring), giving the "pull then push" in each.
- **Tilt.** Ground beat layers are flat (0 deg), spin layers ~40-45 deg, kick layers 55-77 deg: the rings literally stand up as the move rises.
- **Diameters stay at 14-20 studs** across all three beats; growth comes from height and tilt rather than bigger rings.

## Particle stack

All emitters are single bursts unless noted (EmitCount 1-9). The attribute emitter also reads per-emitter TimeScale ramps (`TimeScale_Start/End/Duration`), here mostly constant 1 or slowed to 0.44-0.9 for chosen layers.

| Group | Where | Emitters | Textures | Count | Life (s) | Speed / drag / acc | Size (studs) | Transparency | Colour | LE / Brightness | Notes / why |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Torso aura (looping) | Torso attachment | 5 | 140058548276980 (x2), 102750580429031, 80644482834683, 93427989724147 | Rate 6-16.7 /s | 0.07-1.04 | 0-8, drag 7.6 | 0 -> 4.4-6.7 | 0-1 -> 1 | white | 0-1 / 0-5 | RotSpeed -1500 and -2150 deg/s on two LockedToPart layers: a tight spinning vortex on the body from 0.15 to 1.05 s |
| Plant flash | StartModel Flash attachment (rotated 90 deg, faces up) | 12 | 17496866163, 13540199020, 16278603934 (4x4), 134323380005873, 114681073274543, 11820076505, 116219164133423, 12444217105, 9509570418 | 1-2 | 0.01-0.6 | 0-28 | 0 -> 4.8-13.9; one 9.4 -> 1.9 | mostly 1 -> 0 dip -> 1 | white, #7e7e7e, one black (imp3) | 0-1 / 2-45; one LE -2 | Brightness-45 shrink flash + black "imp3" sprite with Squash +-3 (a black spiky stamp for 2-4 frames) |
| Plant wind | wind attachment | 13 | 78592280941627, 11820076505, 10859315454, 12444217105, 13911306541, 7153311499 | 1-4 | 0.02-0.68 | 2-90, drag 11-26 | 0 -> 5-11.5 | 1 -> 0.6-0.9 -> 1 | #a7a7a7, #424242, black | 0-1 / 0-6 | Black layers with RotSpeed 1500-2200 at TimeScale 0.75: dark swirl contrast inside grey wind |
| Plant dust | Start part and child attachment | 9 | 97086074255338, 108461569595357 (2x2), 104565188420017, 8527116276, 99600387348429, 127111184688645 | 1-4 | 0.37-3.68 | 10-33, drag 3-10, acc y -2.6 to -34 | 0 -> 3.4-8.6 | 1 -> 0.54-0.79 -> 1 | #717171, #969696, #383838 | 0-0.3 | `UseCastColor`: tinted to the surface under the raycast, so dust matches grass, sand or stone |
| Plant rocks | Start part | 2 + rock rings | 79725913296598 (2x2) | 3-9 | 0.34-1.99 | 4-41, drag 0.24, acc y -13 to -68 | 0 -> 0.5-1.2 -> 0 | 0 | #b1b1b1 | 0 | `Dust` flag; plus 2 ring spawners: radius 6 with 6 parts and radius 5 with 4 parts, parts 1.05-3.16 wide, life 0.83-2.08 s, ray 50 studs down: a rubble crown |
| Spin | Jump part, impact attachments | ~16 | 129479417003210, 95201740689377, 12713735498, 119469865097672, 125733158394662, 139301047238085, 129168684324286, 18914193507, 17717027574, 18350947061, 71503848625809 | 1-7 | 0.04-2.27 | 0-66, drag 2-25 | 0 -> 6-16.7 | 0.7-0.93 -> 1 | white, #adadad, #555555 | 0-1 / 0-12; one LE -1 | `cres` crescents (RotSpeed 140-3761) curling around the pivot; one dark (LE -1) "more" layer behind a bright one |
| Spin streaks | Part (tilted -37 deg) | 2 | 117947957151757 (4x4) | 2 white + 6 black | 0.15-0.6 | 10-40, drag 5 | 0.8 -> 2.9 -> 0, Squash -1.9 -> 1.15 | 1 -> 0.16 -> 1 | white / black | 1 B14 / 0 | VelocityParallel, Spread 1: thin flying lines, 3 black to every white |
| Kick core | UpKick Main1 / Main | 5 | 97996436088119, 130067519428574, 10149702982, 14505776454, 13584871267 | 1-3 | 0.07-0.44 | -13 to 10 | 0 -> 10-22.7 | 0 -> 1 | #f3f3f3, #404040, grey ramp | 0-1 / 0-15 | 22.7-stud burst in 0.07 s at TimeScale 0.55: the slowed playback stretches 4 frames into 7 |
| Kick shock rings | Shockwave + Wind attachments | 23 | 134323380005873, 134331135780741, 80216495702435, 123667589944968, 103517272574292 (4x4), 115448351999376, 127670412975280, 108159585520170, 119303887930651 (4x4), 139946503438976, 16278603934 | 1-4 | 0.03-0.79 | ~0.1, drag 8.3 | 0 -> 7-15.5 | 1 -> 0.57-0.96 -> 1 | #7e7e7e, #cacaca, white | 1 (two LE 0, B 0) / 0-43 | All share RotSpeed +-75 and Spread 360: a dense, consistent ring cloud, sizes 7-15 so they sit inside the mesh rings |
| Kick impacts | Impacts attachment | 3 | 116287218899961 (2x2), 16278603934, 108020794210441 (2x2) | 1-4 | 0.06-0.12 | 0.5-2.5 | 0 -> 8-12 | 0 until 64% | white | 0 B15 / LE -1 B9 | Paired bright + dark (LE -1) dusty impact |
| Kick slash | Slash part (attachments rolled 31-35 deg) | 13 | 17069521113, 125599432138211, 91842381194398, 17717027574 (all 4x4 except one), 137946489850319, 11820076505, 111472749069032, 114899101898514, 102750580429031, 101745496722659, 97705087114032 | 1-2 | 0.03-1.0 | 0 (cres 25, RotSpeed up to 5400) | 2.1-2.4 -> 7.3-11.5 (slashes), 0 -> 9-21.6 (winds) | 0.36-0.93 -> 1 | white; `Slash` #696969 -> black | 0-1 / 0-15; Slash31 LE -1 | Flipbook slash sprites fixed at rotations 130, -175, 175 deg: three overlapping arcs. `Slash` carries a `hakiColor` attribute, so another system can recolour it (inferred) |

Why the stack works: the module is almost entirely greyscale (white, #7e7e7e, #a7a7a7, black). Contrast comes from pairing LightEmission 1 layers with LightEmission -1/-2 or black layers in the same burst, not from hue. That makes the move palette-neutral so the dust tint (`UseCastColor`) and any recolour attribute can carry identity.

## Beams/trails

No beams. Three trails are cloned onto every visible body part between attachments ~4.2 studs apart: `Trail1` (tex 137161851077808, #414141 -> black, life 0.25, width 2), `TrailA` (tex 107790591953353, black -> white -> black, life 0.32, width 0.45), `Trail` (tex 133048669608558, white -> black, life 1.25, Brightness 6, width 0.2 -> 0). The template trails are disabled and the script never enables them; it only disables them at cleanup. Unless something outside the module enables them, they never draw (see Flaws).

## Sound

None in this module (the kick sound is presumably played by the server or animation, inferred).

## Scripting technique

- **Attribute-driven emitter (`ForgeEmit`).** All three models are fired with one call that walks the model: emitters read `EmitDelay`, `EmitCount`, `EmitDuration` and optional TimeScale ramps; child Models in `MeshEffects_AutoFire` with Start/End parts are mesh layers whose life, transparency range, spin and curves are attributes on the layer Model; attachments tagged as shockwave sources spawn raycast ring debris. The effect script only places and fires.
- **Ground awareness.** `UseCastColor` on dust emitters and the ring debris raycast 50 studs down; `GroundRocks` samples the surface colour (Terrain material colour or part colour) under each of 8 points on a 7.5-stud circle.
- **Status re-check after every wait** (`MoveActive`), and a single `cleanTrails` closure called on every exit path so the torso aura never leaks.
- **Camera cull** for the final flash: compare character pivot to camera position, 50 studs.
- **Per-limb trail rig:** for every BasePart child of the character with Transparency below 1, clone an attachment pair and bind the trails, collecting them in a list for cleanup.

Fresh generic version of the per-limb trail rig with guaranteed cleanup:

```lua
-- Adds trails to every visible limb and returns a function that stops and removes them.
local function attachLimbTrails(character: Model, attachmentA: Attachment, attachmentB: Attachment): () -> ()
	local created: { Instance } = {}
	local trails: { Trail } = {}

	for _, limb in character:GetChildren() do
		if limb:IsA("BasePart") and limb.Transparency < 1 then
			local a0 = attachmentA:Clone()
			local a1 = attachmentB:Clone()
			a0.Parent, a1.Parent = limb, limb
			table.insert(created, a0)
			table.insert(created, a1)
			for _, trail in a1:GetChildren() do
				if trail:IsA("Trail") then
					trail.Attachment0, trail.Attachment1 = a0, a1
					trail.Enabled = true
					table.insert(trails, trail)
				end
			end
		end
	end

	return function()
		for _, trail in trails do
			trail.Enabled = false
		end
		-- let the longest trail lifetime finish drawing before removal
		task.delay(1.5, function()
			for _, instance in created do
				instance:Destroy()
			end
		end)
	end
end
```

## Why it works / what to steal

1. Three beats with a shake ramp 50 -> 15 -> 60: strong tell, quiet middle, biggest on the payoff.
2. Make the payoff meshes the shortest (0.1-0.23 s) and the most opaque (start transparency -3 to 0.3); give support meshes 0.8-1.5 s at 0.82-0.9.
3. Tilt ring meshes progressively (0 -> 40 -> 55-77 deg) to show a rising motion without moving the camera.
4. In each beat pair an implode-and-rise layer with an expand-and-flatten layer.
5. Use a starting transparency below 0 (here -3) to hold a mesh fully solid for most of a very short life.
6. Randomise the start rotation of tumbling shells (0-720 deg) and decelerate their spin (8.5 -> 2.4) so repeats do not look identical.
7. Keep the particle palette greyscale and get contrast from LightEmission -1/-2 or black layers next to bright ones; tint ground dust from the surface.
8. Ring debris and ground rocks from a raycast give weight on any floor; hold rocks ~5 s then fade over 1 s.
9. Cull screen flashes by camera distance (50 studs).
10. Call one cleanup function on every exit path.

## Flaws / anti-patterns

- The trails are never enabled (template `Enabled=false`, script only disables): ~3 trails x every limb are created for nothing. Either enable them on attach or delete them.
- One wait mixes scaled and unscaled time (`0.5 - 0.417/s`): at speed 2 it is 0.29 s instead of 0.042 s, so the kick drifts off the animation at non-default speeds.
- The highlight timings are not speed-scaled.
- The torso aura is parented to `Torso` (R6 only); an R15 rig would error.
- The decal colour multiplier of 3529x on the spin slashes is far beyond what is needed (2.5-6x is used elsewhere for full bloom); it suggests an accident.
- The ContrastFlash plays for every nearby viewer rather than only for the caster and target.
- No sound in the module.

## Gaps

- The encoded bezier curve attributes (`Part_Size_Curve`, `Part_CFrame_Curve`, `Part_Transparency_Curve`) are binary and unreadable in the extract, so exact easing for most ForgeEmit mesh layers is unknown; `Part_TweenParams` strings were reported where present but it is not confirmed the ForgeEmit path uses them.
- The direction of the kick relative to the character's facing could not be confirmed from the template (layers travel ~15 studs along the root's horizontal axis); "along" values are signed in template space.
- Units of `Part_RotSpeed_Start/End` (8.54 -> 2.44) were not confirmed (likely radians per second).
