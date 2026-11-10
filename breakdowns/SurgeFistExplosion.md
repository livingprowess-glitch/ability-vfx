# SurgeFistExplosion

67 script lines, 148 instances: 114 emitters, 4 mesh Start/End models, 1 sound. A scalable ground explosion in the
caster's colour.

## 1. What the player sees
A punch into the ground erupts: a red flash 40 studs wide, a force-field dome swelling and sinking, a column of
light collapsing into a 32-stud ground disc, embers flung sideways and smoke rolling out for three seconds.
**Category:** slam / AoE.

Params: `{ CFrame, ReiatsuColor (caster colour), Scale }`.

## 2. Timeline

| t (s) | Fires | Values |
|---|---|---|
| 0 | Rig cloned, pivoted to `CFrame`, `ScaleTo(Scale)`, recoloured flat to the caster colour, emitted | 114 emitters, no delays; destroyed at 4 s |
| 0 | Sound 132578719565271 at volume 2.5 on the floor part | |
| 0 | Shake | Intensity 60, 0.4 s, range 60 |
| 0 | Light loop | enables and fades every PointLight over 0.5 s (the template has none, so nothing happens) |
| 0-0.35 | Pillar -> ground disc mesh | |
| 0-0.44 | Streak -> disc decal mesh | |
| 0-0.56 | Force-field dome | |
| 0-1.2 | Wind decal mesh | |
| 0.03-0.2 | Flash sprites gone | |
| 1.5-3.8 | Smoke and dust die out | |

## 3. Camera, screen, lighting
Shake 60 for 0.4 s within 60 studs: the second-largest shake in group A after the 75 of ColmilloEffect's
detonation, and the largest range. Both duration and range are about 1.6x the house default (0.25 s, 35-40 studs)
because this is a finisher-sized AoE. No light, no colour correction: brightness comes from a 41-stud glow sprite
and a flare at Brightness 150.

## 4. Mesh VFX
Floor part is 22.4 x 0.45 x 22.4 at the bottom of the rig (attribute `Ground = true`); heights below are from the
floor top.

| Model | Mesh / texture | Start | End | Height | Rotation | Time, easing | Transparency | Why |
|---|---|---|---|---|---|---|---|---|
| Pillar | MeshPart 84070513778170, Neon | 1.6 x 6.2 x 1.6 | 32 x 0.33 x 32 | 6.4 -> 0 | none | 0.35 s, Quad Out | 0.5 -> 1 | A thin column of light that pancakes into a 32-stud ground disc: the energy of the punch is shown going *down and out*. The single best layer in the module. |
| Force dome | MeshPart 5697933202, ForceField material | 9.1 cube | 27.4 x 22.3 x 27.4 | 5.5 -> 1.9 | yaw 8 (fixed) | 0.56 s, Cubic Out | 0.5 -> 1 | ForceField material gives an animated shimmering shell for free; growing 3x while sinking 3.6 studs keeps its base buried, so it reads as a dome rising out of the ground, not a floating ball. |
| Streak -> disc | SpecialMesh 8501563708, decal 9572542664 (extreme HDR) | 3.5 x 0.84 x 0.84 | 1.1 x 5.6 x 5.6 | 5.0 -> 0.8 | yaw 137 degrees | 0.44 s, Sine Out | decal 0 -> 1 | A horizontal bar that swings and opens into a disc while falling: the punch's motion line turning into the impact. |
| Wind sheet | SpecialMesh 8501563708, decal 18766556311 | scale 0.43 x 0.15 x 0.14 | 0.24 x 0.59 x 0.57 | 4.7 -> 1.2 | yaw 90 degrees | 1.2 s, mesh Quint Out, decal Quad Out | decal 0 -> 1 | The long tail: Quint Out makes it open almost instantly then drift for a second. |

All four start well above the floor (5-6.4 studs, about the fist height of a jumping character) and end at or near
it. Every layer travels downward.

## 5. Particle stack
Template colours are reds (#e60808-#ff3939) and greys; `applyColoring` overwrites every emitter, beam, trail and
part to one flat caster colour (no light/dark variants, unlike the shared helper). Greys therefore become fully
saturated too.

| Role | Textures | Count | Life | Size | Light | Why |
|---|---|---|---|---|---|---|
| Core flash | 3052949762 ("flare grow"), 10556525755, 14501897518, 125250701410543, 114051800356149 | 1 each | 0.08-0.19 | 24-40 studs, half grow, half shrink | Brightness 2-150, ZOffset 2-4.7 | One sprite at Brightness 150 for 11 frames is the white-out. |
| Giant glows | 18135149428, 17844277603, 15556583761, 116143171251934 | 1-1.35 | 0.14-1.15 | 24-41 | ZOffset up to 11 | ZOffset 11 on a 41-stud sprite pushes it toward the camera so it covers the whole burst. |
| Impact flipbooks | 18143597709 (4x4), 70574682513107, 14005903992 (4x4), 101781375648424 (4x4), 98069296731179 (4x4), 11845281419 (4x4), 7162072137, 15913253480 (4x4) | 3-10 | 0.05-0.5 | 6-35 | Brightness 4-15 | Dark-red (#4d1e1e) variants under bright ones. |
| Rings | 135535427438365, 95444149177305, 138949781338061, 79011503859879, 115277291970389, 15642850379, 75499158209761, 17848614566, 17848837505, 17873804669 | 1-3 | 0.1-0.6 | 0 -> 12-23 | baked TimeScale 0.7 on several | VelocityParallel rings with 25-35 spread: they tilt slightly off the ground plane. |
| Black needles | 8274755886 | 15 | 0.03-0.11 | 2.65, Squash 1.6 -> -0.2 -> 1.4 | LightEmission -50, Disc | Speed 379 with drag 48: 2-6 frame dark slivers. LightEmission -50 makes them read as solid dark even in the flash. |
| Embers | 11448304274 | 15 | 0.66-1.1 | 2 -> 0 | Brightness 44, LightEmission -1 | Acceleration (-67, +39, 0): a sideways "wind" so the embers stream one way instead of a symmetric fountain (the authored transparency is -50, i.e. fully opaque). |
| Sparks | 15287960804, 107652356569635, 10213978205, 13387960381, 13712002093, 13386858482 | 8-23 | 0.26-2.8 | 0.9-6 -> 0 | Brightness 10-25 | Some fall (gravity -29 to -47), some rise (+23): debris and embers in one burst. |
| Dots | 136093705650527, 94738246895662 | 5 each | 0.5-1.0 | 0 -> 1-1.4 | | |
| Smoke | 8527116276, 14961856426, 136271420714390 (4x4), 85929893898790, 102528042435670 | 3-10 | 0.35-3.5 | 0.7 -> 14-25 | Brightness 0.15-1 | Forward attachment pushes smoke at 31-86 studs/s, then drag 5 and gravity -10: a low rolling cloud. |
| Ground disc | 14355738489 (4x4) | 3 | 0.5 | 0 -> 27 | Disc, dark red | Reinforces the pillar-to-disc mesh at the same size. |

Four attachment groups: `hit` (22, centre burst), `Impact` (33, 0.9 studs up, aimed up), `Attachment` (55, main
stack), `forward` (3, smoke aimed sideways).

## 6. Beams, sound, scripting
No beams or trails. One sound at volume 2.5 (loud) on the floor part.

- **`ScaleTo` on the whole rig.** One number resizes the explosion: parts, meshes, attachments and particle sizes
  scale together. This lets the server pass a charge level or a damage radius directly.
- **Local flat recolour** instead of the shared helper: simpler but loses the light/dark accents, so the dark-red
  backing layers become the same colour as the bright ones and the burst loses depth when recoloured.
- **Light loop over an empty set**: the code expects a PointLight in the template; none exists (dead code, or the
  light was removed after authoring).

```lua
--!strict
-- Place, scale and fire a burst rig in one call.
local function burstAt(template: Model, at: CFrame, scale: number, play: (Model) -> ())
	local rig = template:Clone()
	rig:PivotTo(at)
	rig:ScaleTo(scale) -- scales parts, attachments, meshes and emitter sizes together
	rig.Parent = workspace
	play(rig)
	task.delay(4, rig.Destroy, rig)
end
```

## 7. Why it works, flaws, rules
Works: every layer moves down and out, which is the read of a ground punch. The pillar-to-disc mesh is a
transferable trick: any vertical strike can end by collapsing its own column into the ground ring.

Flaws: flat recolour loses value contrast; light loop is dead; no distance culling.

Rules:
1. End a downward strike with a Neon pillar (1.6 x 6 x 1.6) collapsing into a ground disc (32 x 0.33 x 32) in
   0.35 s Quad Out, starting at 50% transparency.
2. Domes: ForceField material, 3x growth while sinking so the base stays below ground.
3. Start every slam layer at fist height (5-6 studs) and end it at the floor.
4. Give embers a sideways acceleration so the plume leans.
5. Use `ScaleTo` for size variants instead of separate templates.
6. Recolour with light/dark variants, not one flat colour, or the dark backing layers vanish.
7. Finisher-size AoE: shake 60 for 0.4 s within 60 studs.
