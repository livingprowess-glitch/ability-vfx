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
- Recording takes over the screen for ~5 s per clip (window maximised and fronted). Don't type during it.
- Studio renders the playtest at ~30 fps in the window, so 60 fps captures show each frame twice.
- Screen effects (contrast flash, flares, highlights) are not template layers: `groups` records them alone (the
  "shared" run) and removes their pixels from every group frame by frame.
