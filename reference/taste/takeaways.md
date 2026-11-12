# Taste takeaways (first Taste Booth round, 2026-11-12)

57 blind picks by the user: 8 of their A+/S references x 8 one-dimension variants (`record.md` has every pick and
its frame pair). Each takeaway below is set against the measured original (`tools/vfxlab/out/taste/metrics.json`), so
it is a target in numbers, not a mood. Use them in Phase 1b (fork transforms) and when reading a `lab.py match`.

## Strong (act on these)
1. **Colour over light.** Saturation x1.5 won 6 of 8; half brightness won 4 of 7 (double brightness 1 of 7). The two
   references kept at their own saturation already measured `sat` >= 0.53; every one pushed up measured 0.20-0.49
   (idfk slash, 0.70, was pushed further still). Target: measured `sat` >= 0.5 over the effect, and colour carried by
   saturated mid values, not by white-hot cores. Never raise Brightness / HDR to make a layer "pop"; raise its
   saturation and contrast against a darker neighbour instead (agrees with the Hakai white blowout, and
   particles_stier LE 0 + Brightness).
2. **No lingering smoke.** Removing long, unlit smoke (lifetime > 0.8 s, LE < 0.5) won 5 of 6 (the 6th: "same").
   Smoke that hangs after the hit reads as clutter to this user. Residue may stay only if it is short (< 0.8 s life)
   or lit and coloured as part of the palette.
3. **Keep the layer richness.** Removing the weaker half of the particle layers lost 5 of 8. Restraint for this user
   is not "fewer layers"; it is fewer competing *bright* elements and no lingering clutter (1, 2). Do not thin a stack
   to make it read; dim or desaturate the weak layers' competitors instead.
4. **Lifetimes converge to about 1-1.8 s.** Faster won on the long effects (fire charge 3.2 s, fire slash 2.5 s, idfk
   jump 1.5 s); slower won on the short hits (claw jab 0.75 s, claw slash 2 0.78 s); claw slash 1 (0.8 s) and idfk
   slash (0.37 s, "same") stayed. Target: a hit or slash lives ~0.9-1.2 s including its fade (not a 0.4-0.7 s blip);
   a charge or big slash finishes within ~1.8-2.3 s. When forking a long reference, time factor ~1.35.

## Depends on the effect (no single direction)
- **Size:** bigger for the small claw slash 1 (18 studs) and the idfk slam (heavy impact); smaller for fire slash (83
  studs) and idfk slash (51); originals kept for the others. Reads as: slashes land around 25-50 studs of measured
  extent, heavy impacts may go bigger. Use the role range in `style_targets.tsv`, not a global push.
- **Dark layers:** kept on the jab, charge, jump and idfk slash; removed on claw slash 2, fire slash and slam. The
  removed ones were where dark sat inside an already busy hit. Keep dark layers that frame the core (match's "dark
  role"), cut dark layers that sit on the core.
- **Mesh layers:** 2 kept, 2 removed (both claw slashes, whose meshes are thin trails), 1 same. No rule yet.

## Not answered yet (no typed reasons this round)
The picks carry no reasons, so these are directions, not explanations. Next round: fewer, harder comparisons on the
open questions (dark role, mesh layers, size per role), each asking for one reason chip.
