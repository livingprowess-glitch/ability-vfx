# Findings: particles, beams, trails

Scripts: `_study/tmp/particles/` (`load.py`, `classify.py`, `stats_roles.py`, `compact.py`, `stacks.py`,
`worked.py`, `beams.py`, `texture_table.py`). Outputs: `report_roles.txt`, `compact.txt`, `stacks.txt`,
`worked.txt`, `beams.txt`. Reference files: `reference/particles.md`, `reference/particle_stacks.md`,
`reference/beams_trails.md`, `catalog/texture_usage.tsv` (4,353 textures: role guess plus notes).

## Strongest conclusions

1. **Bursts, not loops, built from many small layers.** 91% of 14,788 emitters are disabled and fired with
   `Emit(EmitCount)`; median EmitCount 2, p90 10. A burst is 5 emitters per attachment and 18 per effect group,
   about 14 particles per attachment and 59 per group. Richness comes from 5-9 roles layered, not from counts.

2. **Half the system is flat sprites animated by size, not speed.** 47% of emitters are `VelocityPerpendicular`
   discs (rings, wind, crescents, slashes, ground marks) with speed of 0.001-0.6 (never exactly 0) that grow from
   0 along a baked ease-out curve (33% of peak at t = 0.1, 80% at t = 0.5) and fade from about 0.45 transparency.
   Travelling particles get the same "fast then hang" profile from Drag 5 (median; range 3-9): distance =
   speed / (Drag x 0.69), reached in a third of the life.

3. **Inverse size/lifetime ladder.** Inside a group, big layers are short and small layers long: glow and flash
   are about ring size and live 0.5-0.67x as long as the rings; sparks, debris, smoke and dust are 0.04-0.45x
   ring size and live 2.6-3.3x as long. Hit first, aftermath after.

4. **Value structure: one hue, neutral shapes, dark layers.** Per group the median mix is 15% dark, 42%
   white/grey, 31% saturated. Big shapes are neutral (rings 67%, wind 78% white/grey); the hue sits on sparks,
   lines and glow, pushed with Brightness (saturated median 10, neutral 1) because colours never exceed 1.
   80% of groups have a dark layer, made with negative LightEmission (60% of dark emitters, typically -1 with
   Brightness 10-25), Brightness 0 (31%) or black colour (23%). Dark twins copy the bright layer's texture, size,
   lifetime, count and timing exactly. Groups have one dominant hue (100% of chromatic emitters in the median
   group); second hues are neighbours (red + orange, blue + cyan/purple). The same neutral/dark structure lets
   one template be recoloured at runtime per element.

5. **Small solid particles shrink, big soft ones fade.** Sparks, debris, stars and lines keep transparency 0
   (constant on 54-77%) and shrink to 0 after peaking at t = 0.1-0.2; rings, smoke and glow end at full size and
   fade. Lines add Squash rising to 1.6-3 and lock Rotation to +-90 with VelocityParallel.

Also notable:
- Flipbooks play OneShot (86%) so fps = frames / lifetime: slashes about 80 fps, lightning 70, fire 26, smoke 16.
  Random / StartRandom only on variant sheets (debris 48%, blood 46%).
- Smoke and dust use LightEmission 0.1-0.5 with LightInfluence 0.35-0.7 so they can darken bright backgrounds and
  take scene light; transparency never below about 0.3.
- ZOffset orders the stack: flat 0, smoke 0.7-1, glow 1.4, sparks/lines/flash/star 2, lightning 3.
- EmitDelay is used in only 28% of groups: steps of 0.05 s (contact then spray) and 0.15-0.2 s (echo ring);
  lifetime differences do most of the sequencing.
- Beams: layered 2-13 per attachment pair with differing TextureSpeed (62%), in-out transparency along the length
  (74%) to hide caps, dark backing by Brightness 0 (never negative emission). Attribute animation mostly
  collapses width to 0 over 0.3-2.5 s.
- Trails: lifetime 0.15 on weapons, 0.14 on limbs, 0.38 on projectiles; WidthScale tapers to 0 on 77%; 89% face
  the camera except blade trails.
- Dead attributes: `BaseEmitCount`, `EmitType`, `UseGroundColor`, `UseCastColor`, `Dust` are on hundreds of
  emitters but read by no script; `TimeScale_Start/End` exist on 55% but differ on only four.

## Gaps
- Textures not viewed; 25% of role labels rest on kinematics, and role guesses per texture carry a confidence note.
- Negative LightEmission look inferred, not rendered.
- Script-time overrides (speed multipliers, EmitCount arguments, recolour) are not in the template numbers.
- Bezier curve attributes on beams not decoded beyond the default.
