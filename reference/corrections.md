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
