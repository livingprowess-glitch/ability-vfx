# Texture quality grading brief

Goal: give every texture in the `ability-vfx` catalog a quality grade so that Claude never, or only rarely,
builds abilities from low-quality textures. You grade by looking. A script has already measured technical
problems; its findings are printed under each thumbnail and in the `.txt` file, and will cap your grade
automatically for severe cases, so you do not need to repeat them. Your job is what a script cannot see.

## Material
`_study/quality_sheets/q_NNN.png` (made by `tools/grade_quality.py sheets`): 30 thumbnails per sheet (6 x 5),
each 210 px on a grey checkerboard, labelled `#number  tech <grade>` and the technical flags.
`q_NNN.txt`: one line per thumbnail: `number, id, name, role, flipbook, classes, uses, tech grade, flags,
eff_res (the smallest resolution the image survives a resample at; low = blurry or upscaled), look`.

Most particle textures are white or grey art on transparency, tinted in-engine. Judge shape and finish, not colour.

## Grades
- **A: excellent.** Crisp where it should be crisp, clean alpha edges, no artifacts, a well-designed shape with
  variation and taper (strokes thin at the ends, rings broken or fibrous rather than perfect circles, smoke with
  internal detail), enough resolution. It would not look out of place in a top front-page game.
- **B: good.** Usable anywhere; minor softness, slightly plain or generic shape, small flaws you would only see
  up close.
- **C: weak, last resort.** Visibly blurry or low resolution for a sharp shape, crude or clip-art looking, stiff
  uniform geometry (a perfect plain circle, a hard-edged polygon, a straight bar), visible compression blocks or
  banding, dirty or haloed edges, art cut off by the frame, baked background, an obviously dated look.
- **D: never use.** Blank or nearly invisible, broken, heavy pixelation or artifacts, square edges that will show
  as a box, wrong content for VFX (photo, UI icon, logo, text, face, meme, screenshot), watermark.

## Rules
- Soft-by-design textures (glow, mist, smoke, gradients, beam and trail fades) are not penalised for softness;
  judge them on smoothness (banding, blotches) and shape.
- Flipbook sheets: judge the frames (consistency between frames, clean cell edges, no frame bleeding into its
  neighbour). The `cut-at-edge` check is skipped for flipbooks, so look for cells whose art touches the cell edge.
- `black-bg` textures (art on solid black) only work additively. Grade the art itself, at most B.
- Beam and trail textures are meant to touch the left and right edges (they tile); that is not a flaw.
- Be calibrated: in a typical sheet expect a spread. Do not give everything B. Roughly, a professional set
  might be 25-35% A, 35-45% B, 15-25% C, under 10% D, but grade what you see, not to a quota.
- When unsure between two grades, choose the lower one only if the flaw would be visible at normal play
  distance.

## Output
Append to `catalog/quality_visual_<your letter>.tsv`, header
`id<TAB>grade<TAB>reason`, one row per thumbnail, after every sheet (so an interruption loses little).
`reason`: a few words naming the deciding quality (e.g. `crisp tapered strokes`, `blurry upscaled spark`,
`plain perfect circle`, `jpeg blocks in smoke`, `frames bleed into each other`). No tabs or newlines inside
fields. On resume, skip ids already in your file. Do not paste rows into chat, do not edit any other file,
no git, no Studio. Finish with counts per grade and the five worst kinds of problem you saw.
