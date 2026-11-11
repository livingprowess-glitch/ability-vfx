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
