# Corrections

The user's feedback on effects built with this skill. **Read before every build**; append after every review.
Format: date, ability, what the user said, the cause, the rule from now on.

## 2026-11-10 · Big Bang Impact v1 · "are you using the meshes like how the repo stated?"
- **Cause:** mesh rules were taken from a summary and from the vfx-artist Crimson Eclipse showcase, which the repo
  marks as never reviewed. Result: tinted Neon meshes, hot layers starting at 0.2-0.35, no Part_RotSpeed spin, decals
  stamped on five faces, mesh 8501563708 treated as a dome.
- **Rule:** mesh layers come from the breakdown recipes in `mesh_first.md` §4 on the property model in §2, with the
  source tag next to every layer. Never from the showcase, never from memory of a summary.

## 2026-11-10 · Big Bang Impact v2 · "the gold and black particles that go in look choppy, same with the little circle effect on the character"
- **What was built:** gathering = sprite streaks (11762072190) emitted from random points on a 14-stud sphere at
  Rate 40 × 0.2-0.28 s, plus a cloned black "twin" emitter; fist = a 2-4 stud sphere with a 16-frame decal flipbook.
- **Causes (all confirmed by viewing the assets):**
  1. The streak texture is a blurry clump of lines, not one clean line, so each sprite reads as a smudge.
  2. The black twin was a clone of a random-position emitter: its particles never sit under their gold partners,
     so it scattered black dashes. "Every bright layer has a dark twin" was applied mechanically to a stream.
  3. The orb flipbook frames are tiling black diagonal-noise textures meant to wrap a 13-stud sphere (MeshFlip).
     On a 2-4 stud orb, projected on two faces and stepping at ~21 fps, they flicker as a striped blob. The frames
     were used without being looked at (breaks hard rule 1).
  4. The wind-up defaulted to the particle-led "converging streaks + dark twin" template from the measured game,
     instead of how the vfx-artist references build a charge (trails on bezier paths, imploding mesh rings,
     continuous orbs at their authored scale).
- **Fix (v3):** gathering lines are trails flown along mirrored bezier paths into the fist with an accelerating
  ease, colour gold → orange → near-black along the trail ([Ar] ChargeBezier). The fist is continuous mesh layers:
  rings imploding 8/s with a fade-in, a faint imploding plate, a swirl spinning up, a steady core glow
  (Rate × Lifetime ≈ 10 alive). Re-emitted feet rings fade in.
- **Rules from now on:** the continuity rules in `mesh_first.md` §6 (stream density, trails for gathering lines,
  no twins on random-position streams, fade-in on pulses, flipbooks only at their authored scale and only after
  viewing every frame).

## 2026-11-10 · Getsuga Tensho v2 · "the starting flipbooks look completely janky", "the streaks the slash leaves are mediocre-bad", "the slash itself looks like a cluster of slash particles put together", "one hour on a singular skill is unacceptable"
- **What was built:** the crescent = 9 FaceCamera beams (3 textures x 3 widths) + a black backing beam, from
  MaskedWarriorBlast (a particle-led game); hollow lightning strobes = 4x4 OneShot flipbooks living 0.1-0.14 s;
  ground "needles" = a 100/s stream of 0.06 s shard sprites; black shard sprites thrown sideways at the release;
  charge rings at the hand re-emitted 8/s.
- **Causes:**
  1. The main shape was taken from the measured particle game's beam recipe because mesh_first has no crescent
     recipe. Nine textured beams on one pair of endpoints read as a pile of slash sprites, not one blade.
  2. The strobe flipbooks run 16 frames in 0.12 s (133 fps): at 60 fps half the frames are skipped and the rest
     step unevenly. They come from MaskedWarriorBlast §5 (Lightning / Dark lightning streams); the ledger allowed
     them as an "intentional strobe".
  3. The trail behind the slash was a stream of 0.06 s sprite shards (MaskedWarriorBlast "Ground lines"): sprite
     streaks used as a continuous line, which mesh_first §6.3 already forbids for gathering lines.
  4. The process: three audit rounds of about 240k tokens each, mostly nits, took about an hour.
- **Fix (v3):** the crescent is one mesh (86127234895616, catalog crescent/slash) worn the [SS] W2 way (decal
  9581481497 Face Top, one-channel HDR) with a black x1.15 copy behind it, lit from black over 0.2 s, killed by
  thinning X to 0. Strobes, needles, sideways sprite streaks and the 8/s charge rings removed. The scar the slash
  leaves is one trail dragged flat along the floor (ink-plume texture, dark edges built in).
- **Rules from now on:** PROTOCOL hard bans (hero shape never from beams/sprites; flipbook Lifetime >= frames/60);
  PROTOCOL Phase 5 (one independent audit, bugs and rule breaks only, no loops) and the time budget.

## 2026-11-10 · Blue slash barrage · "this effect dulls the rest of the effects, takes up a lot of space, doesn't look good and makes others hard to see"
- **The layer:** each of the 8 slashes carried the [SS] W2 blue slash-streak decal mesh (8501563708 + 9581481497,
  one-channel blue HDR) plus a black copy x1.1. Confirmed by measurement: every particle in a slash lives
  0.05-0.35 s at moderate size; the decal starts fully opaque on a mesh ~14 studs wide and lives 0.5 s.
- **Why it was chosen (causes):**
  1. A rule applied as a quota: "meshes carry hero effects", so every slash "needed" a mesh layer, and W2 was the
     only slash recipe in mesh_first 4. It was lifted out of its stack: in StarStruck it is one body layer among 16 on
     a 40-stud pentagram stroke, seen once. Alone, with its opaque start and invented orientation, it became a slab.
  2. Repetition was not counted: 0.5 s life at a 0.13 s interval = ~4 copies alive, so the slab covered the target
     the whole barrage.
  3. The dark twin was applied mechanically and placed wrong: the black copy sat 0.6 studs toward the caster, i.e.
     in FRONT of the blue from the player's camera, so it greyed out everything behind it.
  4. The first playtest screenshot showed the blue smears and they were judged "energetic" instead of being checked
     for dominance.
- **Fix:** both layers removed; the slash is carried by the kit's crescent flipbooks, star/shard burst and hit set,
  as in the study kit. (Seen in the same review shot: the charge glow still alive at 0.85 s also washes the first
  slashes; flagged to the user.)
- **Rules from now on:** PROTOCOL hard bans "coverage" and "recipe out of context", and the Phase 5 screenshot check.

## 2026-11-12 · Ink Brawler (first build of original particle design) · user review
User: M1 "cone mesh looks backwards", "the splatter in front looks very tacky", "the splatter on the ground isn't
levelled and floats"; Dash "feels entirely naked", "the kick-off crown goes unseen", "hoops too thin", "repetitive",
"splatter would fit 2020-2024 Roblox, not the pinnacle of modern VFX"; Seal Slam "tacky, lacking", "smoke out of
place", "a rotating slice stretched beyond its means", "the seal doesn't fit", "air splatter loose and naked";
Final Stroke "the stroke is one of the more innovative pieces", "shards subpar", "the rotated impact mesh doesn't
fit", "the slash ring stretched beyond its intended use".
- **Causes (measured against catalog/textures.tsv size_peak_med, the size each texture is used at in the games):**
  1. Textures stretched 2-5x past their proven size: ink ring 86412025622401 used at ~17 studs, built at 30 and 44;
     splatter sheet 107890696006145 used at ~2, built at 4-7; paint drops 14198059051 used at ~2, built at 9-11;
     smoke puff 132035136984347 used at ~3.2, built at 7. Stretched texels read as blurry, cheap, "tacky".
  2. A dated motif chosen as a main element: decal-style splatter. Nothing in the A+/S study set uses splatter as a
     lead layer; modern ink reads come from brush crescents, ink slits, hollow black rings and black meshes.
  3. Orientation never checked from the side (the dome pair), and ground marks placed at a fixed offset instead of
     raycast to the floor (floating ink).
  4. Too few mesh layers on the hero moves (Seal Slam lost its only big mesh to a coverage fix; Dash had a crown and
     a thin hoop), so particles carried them alone ("naked"); style elements (grey lit smoke, a seal) that do not
     belong to the ink palette.
  5. Kick-off placed where the camera never sees it: a world-anchored crown behind a character moving 80 studs/s.
  6. A rotated needle mesh at the stroke's impact added without a reason the shape needs.
- **Rules from now on:** detailed or ragged textures (splatter, smoke puffs, inked rings) stay near their catalog
  `size_peak_med`; the study stretches ~10 % of its layers past 2x, but only soft or clean-edged shapes (glows,
  plain rings) survive it, so the lint warns at 2x and the builder must justify each one;
  no splatter sheets as a main element; check every mesh's facing in a side-camera recording; raycast every
  ground layer; hero moves keep their mesh count (SKILL rule 2) even after a coverage fix (replace, don't remove);
  every layer must belong to the palette and the motif; kick-offs go where the camera is when they fire.

## Hakai Ball one-off + "why can't you replicate the reference style on your own work" (2026-11-12)
- **User:** "use less of your own particle work and build off references better"; then "the black is wayy too
  thick"; "should be alot smaller, the purple is taking up too much space"; and asked why independent work misses
  the reference style.
- **Causes (the builder's own diagnosis, accepted by the user as the list to fix):**
  1. Values copied without the decisions behind them: layers picked one at a time from notes and rules, never tuned
     together, so the result reads as a stack of parts.
  2. Feedback slow and coarse: small frame sheets after the fact. Measured on 2026-11-12: the gdigrab recorder
     captured only ~11-14 unique frames per second, so the "60 fps" sheets were mostly repeats.
  3. Rules stop mistakes but do not define a good result: safe, generic output.
  4. A reference's numbers used outside its context: the [MF] charge orb at its authored ~13 studs (a charge-up
     that fires a sky beam) reused as a thrown ball; opaque flipbook frames over a black shell flipped the whole
     ball between pink and black; the authored HDR colour and 5000-brightness light blew it out white.
  5. Textures chosen by id and thumbnail, never seen moving at the size used.
- **Fixes (tools + PROTOCOL Phase 1b and the match gate):** fork one base reference per beat and change it only by
  whole-set transforms with a fork map (max 2 FOREIGN layers); `restore.py` brings the study into any place;
  `lab.py measure` (studs, character heights, bright/dark/blown shares, flicker dropouts, render fps, large key
  frames); `lab.py match` against the base (PASS/FAIL, mandatory before showing the user); `lab.py profile` ->
  `catalog/style_targets.tsv` role size targets; `lab.py audition` + `verdict` for textures, enforced by lint;
  recorder switched to Desktop Duplication (ddagrab).

## Dark Tornado (2026-11-12): built without reading the skill
- **User:** "where has a charge ever been fucking black"; "random black square bullshit"; "in the earlier version
  you make the mesh the entirety of the tornado"; "the mesh effects ... are supposed to supplement the particle
  effects not be the entire effect and if the mesh is the forefront of the effect then it should be textured";
  "you ask me to 'tell you what to change'".
- **Causes:**
  1. PROTOCOL Phase 0 skipped: SKILL.md, corrections.md, mesh_first.md, particles_stier.md were not read; the build
     started from a grep for "tornado" and one breakdown table.
  2. An invented recolour rule mapped every white/grey sprite to near-black ("dark body"). The references' white
     charge and windup glows became black sprites showing their square texture backgrounds. No reference has a
     black charge.
  3. Untextured black Neon wrap meshes at 0.3 transparency were the whole tornado, against study_fire_slash rule 22
     (meshes are faint outer silhouettes, 0.6-0.96 transparency, 1.5-3x the particles; particles carry the value)
     and mesh_first (solid only a handful of frames; a hero mesh is textured: decal-on-mesh with HDR Color3, or
     MeshPart TextureID).
  4. The match gate was never run; the user was asked to review instead.
- **Rules from now on:**
  - Phase 0 is a hard gate: no build file is written before those four files are read in full in this session.
  - "Dark" is never made by blackening a reference's glows. Dark = the reference's own dark layers (black rings,
    dark partners behind the bright ones) kept or strengthened; glows stay glows, recoloured by hue only.
  - A mesh that leads the effect is textured (decal + HDR or TextureID) and still sits behind particles that carry
    the value; an untextured Neon mesh is only ever a faint silhouette or a <= 0.2 s hot layer.
  - Never end a build by asking the user what to change: run `lab.py match`, fix the FAILs, report the table.

## Mesh texturing (2026-11-13): "the mesh has to be textured with a flipbook"
- **User:** "When you are making VFX where the mesh is at the forefront or is meant to assist the particles without
  serving as background, the mesh has to be textured with a flipbook effect", using a SurfaceAppearance with
  AlphaMode Transparency so the transparent parts of the texture are cut out of the mesh.
- **Cause of the earlier solid violet cone:** an untested texture path; plain Neon or a TextureID on Neon shows no
  cutout, and a texture id that is not an image id never loads.
- **Rule:** mesh_first §2 "Textured lead meshes": SurfaceAppearance flipbook (one SA per frame in `SAFrames`,
  AlphaMode Transparency, Color tint), stepped by MeshLayers; only frames with real alpha; verify in Play.

## 2026-11-13 · Nenxiety fists M1 hit / hit slash · "HIT EFFECTS ... I DONT NEED SWING EFFECTS LIKE M1 COMBO"; "DONT USE A REFERENCE FOR ANY OF THESE MAKE THEM ORIGINAL"; "do you know how hit effects are supposed to be done? check blunt and slash particle_effects"
- **What happened:** for an "M1 hit effect" the builder restored the MHA M1 combo package as the fork base. That package is
  a swing (lunge domes crossing the body, speedline rig, swing air), not the impact on the victim. After the redirect the
  next build was original but still hero-scale: decal domes, a 14-16 stud Neon shock band, a residue swirl, a target
  highlight and a camera shake on every M1.
- **Causes:** (1) the base was picked by role label ("light_hit / M1") instead of by what the brief asked to show (the
  victim's impact); (2) the project already had hit effects (`storage.particle_effects.blunt` / `slash`) defining the
  format and scale, and they were not read before designing; (3) mesh_first's hero-hit habits were applied to a hit
  that the game renders as a small particle burst.
- **Rules from now on:**
  - "Hit effect" = the impact on the target at the contact point. Never fork a swing / combo package for it.
  - Before designing any effect for a project, list the project's existing effects of the same kind (its particle
    template folder) and read one: match its format (container, attachments, how it is emitted) and its scale
    (sizes, lifetimes, whether it uses meshes or camera work). The project's existing format outranks the house style.
  - When the user says to make it original, the Phase 1b fork is waived: design from the rules and cite them.
  - Hit effects in a combo get no camera shake or highlight from the effect module unless the project's hit effects
    already do that; the combat system owns those.
