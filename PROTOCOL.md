# Build protocol (mandatory for every ability-vfx build, review or fix)

You are about to build VFX with the ability-vfx skill. The failure this protocol prevents: reading the skill
partially, forming a general impression, and building from that impression instead of the skill's actual rules
and numbers. A general impression always loses the specific rules that make this user's effects look right. You
may not build from memory, from a summary, or from what "usually" works. Every decision must be traceable to a
line in a skill file that you read in this session.

## Phase 0: Load the source of truth (no design yet)
Read these in full with the Read tool. Do not grep them for a few lines; read the whole file or the whole named
section. If the session was compacted or this is a later turn, read them again: earlier reads do not count.
1. `SKILL.md`
2. `reference/corrections.md`: every entry. These are the user's own reviews; they outrank everything else.
2b. `reference/taste/takeaways.md` (the A/B results as numeric build targets: colour over light, no lingering
   smoke, keep layer richness, lifetimes ~1-1.8 s), `reference/taste/record.md` (every blind pick) and
   `reference/taste/user_verdicts.md` (their verdicts as rejected/accepted frame pairs). Look at the pairs, not only
   the words. Where `record.md` says the user prefers a variant (bigger, faster, brighter, fewer layers...), push
   the build that way past the base reference; where they keep the original, match the base on it.
3. `reference/mesh_first.md`: all sections (property model, rules, recipes, continuity, checklist).
3b. `reference/particles_stier.md` in full before any particle layer, and the closest `breakdowns/study_*.md`.
4. The 1-3 closest abilities: `breakdowns/INDEX.md`, then each chosen breakdown in full.
5. The reference file for every layer type you will use (`particles.md`, `particle_stacks.md`, `beams_trails.md`,
   `camera_screen_lighting.md`, `runtime.md`), at least the sections named in SKILL.md.

## Phase 1: Write the rules ledger (a file, before any design)
Create `_build/<ability>/ledger.md` in the working folder. In it:
- One numbered line per rule that applies to THIS ability, written as a concrete check for this build, with its
  source as `file §section`. Example: `R7 Hot layers (≤ 0.2 s) start at transparency 0 and fade linearly
  (mesh_first §2, StarStruck).` Include every correction that could apply.
- Aim for completeness, not brevity: a hero ability normally has 40+ applicable rules. If you have fewer than 25,
  you skimmed: go back to Phase 0.
- A "conflicts" list: anywhere two sources disagree, and which one wins (corrections > mesh_first > breakdowns >
  other references > the measured game's statistics).

## Phase 1b: Original by default, fork when asked (2026-11-13; fork rule added 2026-11-12)
**Default: an original design** (user, 2026-11-13: "decent enough stage to create your own original vfx without
forking the references", after Riptide Lance and Ember Comet). An original build still:
- designs from the rules with a citation for every value: mesh layers are mesh_first §4 recipes scaled by one k,
  particle values come from a study emitter or a particles_stier rule, INVENTED values are listed (more than three
  in a hero ability = designing from habit);
- tunes the stack as one effect, not a pile of parts: one hue family, one scale factor per beat, a band table, push-pull,
  and dark layers that frame the core;
- picks a **role reference** per beat from `catalog/style_refs.tsv` (by role) and runs the Phase 5.5 match against it
  as a measurement; composition FAILs that come from a deliberate design difference are reported, not flattened;
- checks the misses seen in the first originals before reporting: dark twins on the core or outliving their bright
  layer (coverage), point lights washing the floor, texture sizes outside 0.5-2x of the study's use (1b.5 below).

**Fork when the user asks for it** (or for a recreation of a reference). The failure forking fixes: layers picked one
at a time from notes and rules are each fine and never tuned together, so the result reads as a stack of parts, safe
but generic. A forked build:
1. **Pick ONE base reference per beat** (charge / main / impact / travel) from `catalog/style_refs.tsv`, by role
   first, then look. Record it: `lab.py record ref__X --study <path> --camera side,30` (references are restored into
   any place with `tools/vfxlab/restore.py`) and READ its `keyframes.png`. Write the base per beat in the ledger.
2. **Fork the whole base**, every layer at its authored values (particles via the study generator, mesh layers
   as their full recipe stack), then change it only through **whole-set transforms**: one scale factor k, one time
   factor, one hue shift. These keep the tuning between layers intact.
3. **Fork map** in the ledger, one row per layer: `base layer -> kept | changed (what, why) | removed (why)`, and
   `FOREIGN` for a layer not from the base. At most 2 FOREIGN layers per beat, each with a reason and its own
   source. More than that is assembling again: pick a closer base instead.
4. **Context before numbers** (the Hakai orb was a 13-stud charge-up orb reused as a thrown ball): k comes from the
   role target, not from the base. `catalog/style_targets.tsv` gives the measured size of every reference per
   role; when the base's role differs from the beat's role, scale to the role's median and say so.
5. **Textures** (originals and forks): a texture you add or swap must be used by the study games within 0.5-2x of your size, or pass
   `lab.py audition ID --size S` (read the sheet, then `lab.py verdict ID S ok|bad "why"`). `lint` warns on
   unseen sizes and BLOCKs a texture auditioned bad at that size.

## Phase 2: Design with citations
In the same ledger, write the design before any code:
- Beat sheet with times.
- Mesh stack table, one row per layer: name, recipe it comes from (`mesh_first §4` row + source tag), the scale
  factor k, mesh id, decal id + face + Color3, start → end size/scale, motion, rotation, spin, duration, start
  transparency, curve. A value with no citation must be marked `INVENTED` with the reason. More than three
  INVENTED values in a hero ability means you are designing from habit: replace them with recipe values.
- Particle accent table, same rule: every property value cites a recipe in `particles.md` or a breakdown.
- Camera, screen and light values, each citing the `camera_screen_lighting.md` lookup row.

## Phase 3: Assets by looking
- Every texture, mesh, decal and flipbook frame id goes through `tools/pick.py` (or `pick.py id`) and you Read the
  sheet image. Flipbook frames you cannot find in the catalog: download their thumbnails and look at every frame.
- Record in the ledger per id: sheet path, grade, one-line reason it fits this role at this size. No grade C
  without telling the user; no grade D.

## Phase 4: Build
- Before writing each group of layers, re-read the ledger rows and the source section they cite. Do not write a
  layer from memory of a section you read earlier.
- Use the skill's runtime (`runtime/MeshLayers.lua`) and attribute names; do not invent a simpler runtime that
  drops properties (spin, init rotation, spread, transparency keys, size vs scale curves).

## Phase 5: Audit (one self-audit, one independent audit, no loops)
1. **Self-audit:** go through every ledger rule and mark PASS or FAIL, quoting the line of code or the table row
   that satisfies it. Fix every FAIL. Run the checklist in `SKILL.md` and `mesh_first.md` §5 the same way.
2. **Independent audit, ONE round, new abilities only:** start a fresh subagent with no access to your reasoning.
   Tell it to read `SKILL.md`, `reference/corrections.md`, `reference/mesh_first.md` and the chosen breakdowns itself
   (not your summary), then read your build and report **bugs and rule breaks only**, with file and line, at most
   15 findings, most severe first; nits go in one line each at the end. Fix the bugs and rule breaks, list the nits
   in the report. Do not run a second round. Do not argue the auditor down from memory: check the source.
3. **Revisions after user feedback** (the user has seen it in Studio): self-audit of the changed layers against
   corrections.md and the sections that govern them; no independent audit unless the user asks.

4. **Motion check with VFXLab (when Studio is reachable; `tools/vfxlab/README.md`):**
   - `lab.py lint <Templates>` before the first run; fix every WARN or say why it stays.
   - `lab.py record` from the `behind` camera (the player's view), then READ `sheet.png` frame by frame, not one
     still: does any moment hide the cut, the flash or the character? Does anything pop in or out?
   - `lab.py groups` with one group per beat (charge / main / impact): any group marked DOMINATES is fixed or
     justified before reporting.
   - When a study effect is the reference: `record --study` it and `compare` against the build.
   "Looks energetic" is not a check; a sheet you did not read is not a check.

5. **Match gate (mandatory before the user sees it):** record each beat from the same camera as its base and run
   `lab.py match BUILD ref__BASE --window a,b --ref-window c,d [--role R]`. It checks size (vs the base, or the role
   target), duration, bright / dark / blown shares, saturation, flicker dropouts and coverage. Then READ its
   `side_by_side.png` (large crops, base left, build right) tile by tile and write one line per tile on what differs.
   - Every FAIL is fixed, or reported to the user word for word with the reason it stays.
   - `measure` prints `render_fps`; below 40 the clip is unreliable: re-record before judging anything.
   - Size is judged in studs and character heights (`size_chars_*`), never from how big it looks in a sheet.
   - Show the user the match table with the report.
   - The match also checks composition at the hit frame (hierarchy: number of bright spots and how much the
     biggest dominates; value structure; whether dark layers frame the core or sit on it; shape language:
     elongation, solidity, edge sharpness; rhythm: build-up / hold / fade; restraint: hues). A FAIL there is a
     taste problem, not a bug: fix it toward the base, or toward the user's leaning in `taste/record.md`.
6. **Taste loop:** when the user reviews a build, turn each verdict into a pair in `taste/user_verdicts.md` (the
   rejected frame next to the fixed one, their words under it). For open questions of taste (two credible
   directions), add them to the A/B page (`tools/vfxlab/taste.py`) instead of guessing.

## Time budget
A new hero ability: about 20 minutes to a script the user can run. A revision: about 10. If you are past that,
stop polishing and hand over what you have with the open items listed. The user's review in Studio is worth more
than another audit round: one hour on one ability is unacceptable (user, 2026-11-10).

## Phase 6: Report
Tell the user: which references and recipes the effect is built from, every INVENTED value and why, every rule you
could not meet, what you could not verify (e.g. not run in Studio), and the ledger path.

## Hard bans
- **Writing any build file before Phase 0 is done in this session** (SKILL.md, corrections.md, mesh_first.md,
  particles_stier.md read in full). A grep is not a read. (Dark Tornado, 2026-11-12)
- **Blackening a reference's glow sprites to make an effect "dark"**: recolour by hue only; darkness comes from the
  references' own dark layers.
- **Ending a build with "tell me what to change"**: the match gate and its fixes come first.
- **Assembling instead of designing**: in a fork, a beat with no base reference in the ledger or more than 2 FOREIGN
  layers; in an original, layers with no citation or more than three INVENTED values in a hero ability.
- **Reporting without a match**: showing the user a build whose `lab.py match` was not run, or hiding a FAIL.
- **Recipe numbers out of context**: using a reference's authored size for a different role without checking the
  role target (Hakai orb, 2026-11-12).
- Describing the skill in general terms ("the skill says meshes should be translucent") without the file and
  section. If you cannot cite it, you have not read it.
- Using a number from memory of an earlier build in this session instead of from the source.
- Treating an unreviewed showcase or your own earlier work as a reference.
- Skipping a phase because the change "is small". A fix to one layer still re-reads the corrections and the
  section that governs that layer, and still gets the self-audit.
- **Coverage**: a layer that is opaque (peak transparency < 0.5) and large (more than a third of the effect's
  width) may live no longer than about 0.1 s, or one repeat interval in a barrage. Count copies alive in repeated
  units: lifetime / interval. Anything that stays opaque and big for longer buries the layers meant to read.
- **Recipe out of context**: lifting one layer out of a mesh_first 4 stack (e.g. the [SS] W2 slash decal) and
  using it alone, at its opaque start, with an orientation you invented. A recipe row is a layer of its stack.
- **Dark twins in front**: a dark copy goes behind the bright layer as seen from the player's camera (further from
  the caster, or lower ZOffset), never toward the camera.
- Adding a mesh to every small repeated unit to satisfy "meshes carry hero effects": that rule is for the hero hit.
  Light repeated hits (barrage slashes, rapid jabs) follow the study kit: flipbook crescents + bursts + one thin mesh.
- Building the hero's main shape (the slash, the crescent, the beam body) from beams or sprites borrowed from a
  particle-led breakdown. If `mesh_first.md` §4 has no recipe for that shape, say so in the ledger and pick a catalog
  mesh of that family (`pick.py mesh crescent|slash|blade`), worn the decal-on-mesh way.
- Flipbooks whose *readable motion* is skipped: an 8x8 sheet on < 0.5 s, a sheet with many empty frames on a short
  life, a Loop sheet that shows 3 of 16 frames, a strobe stream of fast flipbooks that should read as one animation
  (Getsuga v2 lightning). Hit flashes are the exception: they run 80-400 fps on purpose and their variety is the point
  (`particles_stier.md` §3; corrected 2026-11-10 after the study, which contradicted the earlier "≥ N / 60 s" ban).
