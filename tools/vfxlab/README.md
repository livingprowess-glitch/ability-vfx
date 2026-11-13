# VFXLab: see an effect in motion, measure it, compare it

Built 2026-11-12 to fix the builder's blind spots: judging motion from single stills, layers that bury the others
(coverage), random camera angles, and no objective comparison against the user's references.

## Setup (once per place)
```bash
python tools/vfxlab/lab.py install          # harness LocalScript + lab runtime into the open place (Edit)
python tools/vfxlab/lab.py play             # start a playtest and wait for the character
```
Builds must embed the lab-aware runtimes (`runtime/MeshLayers.lua`, `runtime/Emit.lua`) for slow motion and
isolation to reach their layers. Nothing changes for players: the switches are unset outside the lab.

## Commands
| Command | What it gives you |
|---|---|
| `lint ReplicatedStorage.X.Templates` | Rule check before running: additive energy (LE 1, Br > 10, saturated), flipbook timing, static sprites, streams, coverage (size x texture fill x opacity x life), re-emitted opaque meshes, saturated Neon past 0.2 s; plus the build's LE / flipbook / curve-key mix next to the study's. Calibrated on the 967 study emitters: the coverage and additive rules flag under 1 % of them. |
| `record NAME --fire Path.Module:Play --camera behind,22` | Restores and fronts the Studio window, records it at 60 fps (ffmpeg gdigrab), fires the effect. `out/NAME/`: `clip.mp4`, `frames/`, `sheet.png` (viewport frames from the fire marker, labelled in ms with coverage), `coverage.png/.csv`, `info.json` (peak coverage, time above 25 %). |
| `record ... --slowmo 0.25` | Particles and mesh layers at quarter speed (time labels converted back to effect time). Module-scheduled gaps between beats are not slowed: use it per beat. |
| `record ... --isolate "Slash|Hit"` / `"!Charge"` | Only layers whose full name contains a pattern (or excluding one). |
| `groups NAME --fire ... --group charge="VFXDebris.ChargeFeet.|VFXDebris.ChargeFist." --group slashes=VFXDebris.Slash. ...` | One isolated recording per group plus a "shared" run (screen effects, rocks, trails, highlight) subtracted from each; `groups.png` and `groups.txt` flag any group covering > 40 % of the viewport for > 0.15 s as DOMINATES. |
| `record REF --study Workspace.study.vfx` | Plays an authored effect (a study effect) once in place, Forge attributes translated, for comparison. |
| `compare REF BUILD` | Side-by-side frames aligned on the fire marker + both coverage curves. |
| `cmd camera side 20` / `cmd face 90` / `cmd slowmo 0.5` / `cmd clear` | Single harness commands. Camera presets: behind (player view), side, front, top, wide. |
| `measure NAME [--window a,b]` | Numbers from a recording: size in studs and character heights (from the camera's FOV and depth), bright / dark / blown shares of the effect's own pixels, saturation, hue, flicker dropouts, `render_fps` (below 40 the clip is unreliable), `timeline.png`, and `keyframes.png`: six large crops around the effect, not thumbnails. |
| `match BUILD ref__BASE [--window a,b] [--ref-window c,d] [--role R]` | Holds a build to its base reference: PASS/FAIL on size (vs base, or the role target), duration, bright, dark, blown, saturation, flicker, coverage; `side_by_side.png` with large key frames. Mandatory before the user sees a build (PROTOCOL 5.5). |
| `profile [--only a,b]` | Records and measures every reference in `catalog/style_refs.tsv` into `catalog/style_targets.tsv` (per-role size, duration, light targets). |
| `audition ID[,ID] --size S [--like Path.Emitter]` then `verdict ID S ok\|bad "why"` | A texture moving at 0.5x / 1x / 2x the size it will be used at; the verdict goes to `catalog/auditions.tsv`, which lint reads (WARN unseen size, BLOCK a bad one). |

## References in any place
`python tools/vfxlab/restore.py <dump.json> ...` rebuilds study effects from their dumps (`tools/study/dump.luau`) into
`Workspace.study_ref` of whatever place is open: every dumped property and attribute, emitters disabled. `record
--study Workspace.study_ref.X.Y` frames the camera on the effect itself (the `anchor` harness command), so references
and builds are framed and measured the same way.

## Capture
The recorder uses Desktop Duplication (`ddagrab`, ffmpeg 6.1+). gdigrab, the old capture, managed ~12 unique frames
per second on a maximized Studio window: the old sheets were mostly repeated frames. Set `VFXLAB_GDI=1` to fall back.

## How it works
- The harness owns the camera (scripted, re-applied every frame, so the MCP's camera reset cannot move it) and
  flashes two magenta squares (viewport bottom-left and top-right) for ~7 frames on every fire. The recorder takes
  the first frame showing them as t = 0 and their bounding box as the viewport.
- Coverage = share of viewport pixels that differ from the pre-fire frames. It measures how much of the screen the
  effect occupies at each moment; with `groups` it says which layer group does.
- Texture fill (`catalog/texture_fill.tsv`): mean alpha of each thumbnail, so a 20-stud thin ring is not treated
  like a 20-stud solid blob.

## Group patterns
Patterns match anywhere in an instance's full name, so name the template clone, not a word: `VFXDebris.Impact.`,
not `Impact` (study emitters are called things like `Impact6122` and would join the wrong group).

## First result (barrage, 2026-11-12)
`groups` with charge / slashes / impact: during the barrage window (0.6-1.6 s) the charge alone holds ~30 % of the
viewport against ~12 % for the slashes. That is the charge aura burying the slashes, which the user had seen.

## Known limits
- `lint` reads used sizes from `catalog/textures.tsv` only, so study-only textures (in `catalog/study_textures.tsv`,
  e.g. the kit speed line and ground smoke) WARN "never seen moving" even at their exact study size: check their
  `size` column there before auditioning.
- Without a playtest (or in a place without `Workspace.study`) nothing can be recorded or matched; say so in the
  report and verify numerically in Edit (spawned layer sizes, transparencies, cleanup).
- Recording takes over the screen for ~5 s per clip (window maximised and fronted). Don't type during it.
- Studio renders the playtest at ~30 fps in the window, so 60 fps captures show each frame twice.
- Screen effects (contrast flash, flares, highlights) are not template layers: `groups` records them alone (the
  "shared" run) and removes their pixels from every group frame by frame.

## Style targets status (2026-11-12)
`catalog/style_targets.tsv` holds 9 references measured in prowess workshop from restored dumps: claw jab / slash 1 /
slash 2, fire_slash charge / VFX / slash, idfk jump / slam / slash. Not measurable from dumps: the VFX kit and the
vfx_impact set (Part-rooted: their attachment offsets need the root's original position, which the dump lacks, so
they play under the floor) and the MHA M1 hits (emitters on rig parts the dump did not capture). Profile those in
the place that holds `Workspace.study`: add rows to `style_refs.tsv` with `Workspace.study.<...>` paths and run
`lab.py profile --only <names>`. Roles still without targets: projectile, dash, finisher.

## Taste training (`taste.py`)
- `taste.py plan` -> 8 references x 8 dimensions (size, speed, brightness, saturation, dark layers, meshes, smoke,
  restraint) = 64 blind comparisons of the authored effect vs one-dimension variants (`playStudy` variant specs).
- `taste.py record` records, measures (composition included) and keeps each clip; failed or < 40 fps clips are retried
  on the next run. `taste.py manifest` encodes cropped loops and drops comparisons whose variant changed nothing.
- The voting page (Taste Booth artifact) stores picks in its db collection `votes` (one doc per comparison:
  pick, chips, reason). Read them with ArtifactData `list` + `out_dir`, then `taste.py ingest <dir>` ->
  `reference/taste/record.md` (leanings per dimension, every pick with its chosen/rejected frame pair) and
  `leanings.json`. PROTOCOL Phase 0 step 2b reads it before every build.
- Composition (in `measure` and `match`): bright spots + dominance (hierarchy), dark/mid/bright at the hit, dark
  framing vs dark on the core, shapes / elongation / solidity / edge sharpness (shape language), build-up / hold /
  fade (rhythm), hue count (restraint).
