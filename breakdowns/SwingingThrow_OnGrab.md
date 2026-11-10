# SwingingThrow_OnGrab

**What the player sees:** while a grappler swings a grabbed opponent around, three white whirlwind pulses spin up around the pair, each one bigger than the last (1.0x, 1.2x, 1.3x), with spinning textured wind meshes rising and flattening and a ring of dust thrown along the ground. The pulses land on the three rotations of the swing animation.

**Category:** grab (spin wind-up). Script 34 lines, 86 instances: 18 mesh parts in 9 Start/End pairs, 19 emitters, 14 decals, 14 SpecialMeshes. No sound, shake or light.

## Timeline

Arguments: `Character` (the grappler), `Speed` (animation speed multiplier, required).

Pulse marks are 1.33, 1.733 and 2.33 s of the animation, each divided by `Speed` (the script waits the difference between consecutive marks).

| t (s, Speed 1) | what fires | values |
|---|---|---|
| 1.33 | Pulse 1: clone `SpinModels`, pivot to the root CFrame at that instant, scale 1.0, `EmitParticles` (which also fires the 9 mesh layers in `MeshEffects_AutoFire`) | clone destroyed 3 s later |
| 1.733 | Pulse 2, model `ScaleTo(1.2)` | 0.40 s after pulse 1 |
| 2.33 | Pulse 3, model `ScaleTo(1.3)` | 0.60 s after pulse 2 |
| pulse + 0.18 | one delayed ground swirl (EmitDelay 0.18) | 0 -> 11.4 studs, life 0.8 x TS 0.8 |
| pulse + 0 to 0.6 | `Spin` and `Spinm2` stay Enabled | EmitDuration 0.6 |
| pulse + 0.5 to 1.0 | mesh layers finish | durations 0.5, 0.5, 0.5, 0.53, 0.55, 0.67, 0.7, 1.0, 1.0 |
| pulse + 3 | clone destroyed | dust life up to 3 s |

Total: 2.33 s of wind-up plus about 1 s of mesh tail; last cleanup at 5.33 s. Because each pulse lasts 0.5-1.0 s and the gaps are 0.4 and 0.6 s, the pulses overlap into one continuous, growing whirl.

## Camera, screen and lighting

None. Why (inferred): this is the build-up; the throw / landing module owns the shake, so the camera stays steady while the player tracks the spinning victim.

## Mesh VFX

All layers are fired by the mesh-emit helper: Start is cloned, its transparency set to `StartTransparency`, then Size and CFrame tween to End (Cubic Out) while transparency goes to 1 over `Duration`; SpecialMesh scale tweens Sine Out. Offsets below are relative to the model root (which is placed at the grappler's root CFrame). The whole stack is centred about 1.7 studs in front of the root (toward -Z), i.e. between grappler and victim, the axis the swing rotates around (inferred).

| layer | mesh / texture | material, colour | size start -> end (studs) | height offset start -> end | yaw start -> end | duration | transparency | read |
|---|---|---|---|---|---|---|---|---|
| `wind3` | MeshPart 4681227436 (wind ring), no texture | Neon, `#f8f8f8` | (7.68, 2.12, 7.44) -> (25.76, 7.68, 25.25): 3.4x | -1.79 -> +0.43 | -105 -> +120 (135 degrees by the short way) | 0.53 | 0.86 -> 1 | the big faint outer whirl; starts at 86% transparent so it is a hint of volume, not a solid donut |
| `spinmesh` x2 | SpecialMesh 71480905683012, decal 18653673741 | invisible part, decal only | part (7.97, 2.82, 7.97) -> (6.2, 2.2, 6.2); mesh scale 8.05 -> 6.27 (shrinks 22%) | +1.94 -> +5.02 (rises 3.1) | -5.8 -> -49.9 and 157.7 -> 113.5 (both turn 44 degrees; the pair is offset 163 degrees) | 0.5 | 0 -> 1 | two opaque streak bands that lift off and tighten above head height: the air being wound upward. Two copies half a turn apart hide the texture seam |
| `smesh` | MeshPart 7430299023, DoubleSided | Neon, `#a2a2a2` | (6.48, 6.69, 6.48) constant | +1.21 -> -1.78 (sinks 3.0) | 61 -> -107 (168 degrees), rolled 180 (upside down) | 0.67 | 0.8 -> 1 | a counter-moving faint shell going down while `spinmesh` goes up, so the column reads as shearing |
| `gig` A | SpecialMesh 104200487677378, decal 99376117551803 | decal only | part (3.38, 4.73, 3.38) -> (5.11, 7.14, 5.11); scale (-0.66, -1.12, -0.66) -> (-0.99, -1.7, -0.99) | -1.56 -> +1.03 | -150 -> -0.6 (149 degrees) | 1.0 | 0 -> 1 | tall narrow twister growing 1.5x; negative scale turns the mesh inside-out so the decal shows on the inner face |
| `gig` B | same | decal only | same start -> part (16.14, 3.4, 16.3); scale -> (-3.14, -0.81, -3.18) | -1.56 -> -2.25 | -150 -> -0.6 | 1.0 | 0 -> 1 | same start, but flattens into a 16-stud disc at ground level: the twister "splashing" outward |
| `fast` | SpecialMesh 8501563708, decal 18766556311 on Top face, decal colour HDR 1.96 -> 3.92 | decal only | part (8.13, 3.68, 3.69) -> (4.59, 14.71, 14.72); scale (0.35, 0.12, 0.11) -> (0.20, 0.48, 0.47) | +1.68 -> -1.28 | rolled 90 on Z; yaw 0 -> 90 | 0.5 | 0 -> 1 | a bright disc that drops 3 studs, widens 4x and thins; the decal brightens (HDR doubles) while it fades, so it flares instead of dimming |
| `ehe9` | SpecialMesh 16018479316, decal 8114032502 on Bottom face, HDR x10 | decal only | (0.63, 1.46, 0.63) -> (8.85, 3.52, 8.85): 14x wide | -2.35 -> -2.20 | 34 -> -21.5 | 0.55 | 0.8 -> 1 | ground-level ring bursting from a point to 8.9 studs; HDR x10 compensates for the 0.8 start transparency |
| `Spin` | SpecialMesh 136867373491158, decal 107138475066304 on Top (HDR 2.57 at start) | decal only | (0.17, 0.21, 0.08) -> (4.64, 0.02, 2.32); scale (-0.65, -1.61, -0.65) -> (-2.35, -0.88, -2.35) | -0.48 -> -1.96 | -160 -> +15.6 (176 degrees), rolled 180 | 0.7 (mesh easing Cubic Out) | 0 -> 1 | a small cone that opens into a flat swirl while turning half a circle; also carries a `Flipbook` attribute (list of texture ids 17737429399, 17737429263, ...) that this helper does not animate |

Why these choices:

- **Rotation:** every layer turns 44 to 176 degrees during its life with Cubic Out, so it spins fast at spawn and coasts: the same deceleration a real gust has. Layers turn in both directions (wind3 and `Spin` positive, the rest negative), which prevents the stack from looking like one rigid object.
- **Position:** layers are spread over 7 studs of height (-2.35 to +5.02) and move in opposite vertical directions (two rise 2.6-3.1, three sink 1.5-3.0). The result is a column that fills the characters' full height from one pivot.
- **Size:** widths start near the pair's footprint (6-8 studs) and end at 16-26 studs for the outer layers; the tight inner layers shrink instead. Opaque layers are small, faint layers (0.8-0.86 start transparency) are large.
- **Pulse scaling:** `ScaleTo` 1.0 / 1.2 / 1.3 enlarges meshes and particle sizes together, giving escalation without three authored variants.

## Particle stack

All white/grey, LightEmission 1 on wind, 0.25-0.4 on dust.

| role | emitter (carrier) | tex | count | life (s) | size | speed / drag | transparency | notes |
|---|---|---|---|---|---|---|---|---|
| spinning rings | `SpinOutterSustain` (`lea1`) | 11236466031 | 6 | 0.4-1 | 5.65 -> about 12 | 0 | 0 -> 0.53 at 0.2 -> 1 | VelocityPerpendicular, RotSpeed 300-600, Brightness 0.2 |
| spinning rings | `Spin`, `Spinm2` | 8681315537, 110119932167752 | 4.72 and 2, then stream 0.6 s | 0.3-0.6 | 0 -> 12 (+-4.4) / 0 -> 9.8 | 0 | same curve | Brightness 0.14: additive at very low brightness so overlapping copies build up instead of clipping |
| wind sheets | `Wind` x2 | 14882713197 (4x4), 16649529882 | 2, 2 | 0.25-1.1 | 0.6 -> 8.3 / 0 -> 5.8 | 0 / 3.9-7.9 down | 0 -> 0.6-0.7 -> 1 | Brightness 7 and 2 |
| column rings | `spin` x3 (`party`, a 1.2 x 6.5 x 1.4 column part) | 96530119492903, 127940423551603 (4x4), 97372289782059 | 2 each | 0.75-1.41 | 0 -> 8-10 | 0, EmissionDirection Bottom | 0-0.7 -> 1 | RotSpeed -300 to -150 (opposite to the `lea1` rings); spawned through the 6.5-stud column so rings stack vertically |
| base ring | `C1` (3.91 studs below) | 127940423551603 | 4 | 1.21 | 0 -> about 17 (+-3.5) | 5.9-17.7 / 2.6 | 0.5 -> 0.7 -> 1 | the widest sprite, at the feet |
| flash ring | unnamed (`attachmentsd`) | 97372289782059 | 1 | 0.2-0.5 | 3.9 -> 9.2 (+-5.3) | 0 | 0 -> 1 | RotSpeed 400-1200, colour ramps white -> `#767676` at 0.14 -> black: with LE 1, black = invisible, so the ramp is the fade |
| ground shock | `shockwave` x2 (`ground`, y -2.72) | 134323380005873, 123667589944968 | 2, 1 | 0.15, 0.2 | 0 -> 11.4 / 0 -> 8.1 | 0.09 | 1 -> 0.55-0.89 -> 1 | same two ring textures as the guard-break and slam modules |
| delayed swirl | unnamed | 81647741642420 | 1, EmitDelay 0.18 | 0.8 x TS 0.8 | 0 -> 11.4 | 0 | 0 -> 0.7 at 0.33 -> 1 | the only offset: a second beat inside each pulse |
| dust | unnamed x2, `s2`, `s3` | 72939281433366, 133861825046365 | 7, 3, 6, 1.5 | 0.31-3 | 1.2 -> 4.1-4.35 | 7-50 / 2.2-5 | 0 -> 0.65 at 0.05 -> 0.84 -> 1 | spread (0, 999): flat radial throw along the ground |
| dust | `Smoke`, `Smoke1` | 127900103415485, 105144298416020 | 2, 12 | 0.43-1.85 | 0 -> 4.3 / 0 -> 0.93 -> 0 | 10-41 / 2-5.7, gravity -15 | - | `Smoke1` carries the ground-colour attributes: floor-tinted grit |

## Beams / trails

None.

## Sound

None in the module.

## Scripting technique

- **Animation marks as a table.** Absolute marker times are listed once; the loop waits `(mark - previousMark) / Speed`. Adding a pulse is adding a number.
- **Re-sample the position per pulse.** Each clone is pivoted to the root CFrame at its own fire time, so the whirl follows a moving grappler in steps without welding (a welded mesh would spin with the character and fight the authored rotation).
- **Escalation by `ScaleTo`.** Pulse index n gets scale 1 + 0.1 n for n > 1.
- **One call fires both systems.** The emit helper finds the `MeshEffects_AutoFire` folder in the model and fires each Start/End pair, so the script contains no mesh code.
- No cancel path: if the grab is interrupted after the function starts, remaining pulses still fire.

```lua
-- Fire an authored pulse at animation marks, growing each time.
local function pulseAtMarks(template: Model, root: BasePart, marks: {number}, speed: number)
	local previous = 0
	for index, mark in marks do
		task.wait((mark - previous) / speed)
		previous = mark
		if not root.Parent then return end -- stop if the character is gone

		local pulse = template:Clone()
		pulse.Parent = workspace.Debris
		pulse:PivotTo(root.CFrame)
		if index > 1 then
			pulse:ScaleTo(1 + 0.1 * index)
		end
		task.delay(3, pulse.Destroy, pulse)
		emitAll(pulse) -- particles + MeshEffects_AutoFire Start/End pairs
	end
end
```

## Why it works / what to steal

1. A wind column is 5-9 mesh layers from one pivot: opaque textured bands that are small and tighten, plus 0.8-0.86 transparent Neon shells that are large and expand 3-4x.
2. Give layers opposing motion: some rise 3 studs, some sink 3 studs; some turn clockwise, some counter-clockwise; turn 45-180 degrees per 0.5-1.0 s with Cubic Out.
3. Duplicate a textured band half a turn apart (163 degrees here) to hide the seam and double density.
4. Two layers can share a Start and diverge at End (tall twister vs flat 16-stud disc): one origin, two reads.
5. Negative SpecialMesh scale shows a one-sided decal from the inside; an HDR decal colour (x2 to x10) keeps a mostly-transparent mesh readable, and raising HDR toward End makes it flare as it fades.
6. Escalate repeats with scale 1.0 / 1.2 / 1.3 and shrinking-then-growing gaps (0.4 s, 0.6 s) taken from the animation, not a fixed interval.
7. Spinning sprites: RotSpeed 300-600, Brightness 0.14-0.2 at LightEmission 1, size to 10-12 studs, EmitDuration 0.6 to bridge pulses.

## Flaws / anti-patterns

- No interruption check: pulses 2 and 3 fire even if the grab ended (the snippet above adds one).
- Fractional EmitCounts (4.72, 1.5) are truncated by `Emit`.
- `Spin` carries an unused `Flipbook` attribute and several parts carry stale editor attributes (`Roation`, `TimeBeforeReset`, `_EasyMeshEmitData`).
- No sound and no distance cull; 9 tweened mesh clones x 3 pulses for every client.
- Requires `Speed`; a nil value errors on the first wait.

## Gaps

- The mesh-emit helper's handling of the `Flipbook` and `Dist` attributes was not checked; they appear unused.
- Mesh 4681227436 and 7430299023 shapes are inferred from names and proportions (ring / shell).
