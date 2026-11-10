# Mesh VFX: strongest conclusions

Sample: 549 Start/End mesh layers, 64 modules, 125 effect groups, 182 mesh ids. Scripts in `_study/tmp/mesh/`.
Full detail: `reference/mesh_vfx.md`. Per-mesh table: `catalog/mesh_usage.tsv` (182 rows, 12 columns; the last
column `family_guess` is extra).

1. **One authoring format, two runtimes.** A mesh layer is a Model holding a `Start` part and an `End` part (first
   and last pose) with timing attributes. A TweenService module plays it (workhorse, 101 modules) and a newer
   render-stepped curve emitter can play the same Model with spin, random roll, follow and looping (313 layers
   carry its attributes, 29 call sites opt in). A container named `MeshEffects_AutoFire` (218 layers) is fired by
   the same call that emits the particles.
2. **The "third system" is dead data.** MeshPart attributes `CFrame/Roation/Size/Transparency/Duration/
   TimeBeforeReset/EmitDelay` are 0 on 183 of 184 parts and nothing reads them; `_EasyMeshEmitData` is saved tool
   state. The 16.6k CFrameValues and 8.7k NumberValues are camera cutscene frames, not mesh keys. The real extra
   systems are keyframe tables baked into one module's code and ordinary hand tweens.
3. **Non-uniform scale is the rule: 83% of layers.** 46% shrink one axis while growing another. Median largest-axis
   growth 4.4x (q1 2.5, q3 7.5). Rings widen 4-5x while their height collapses to 0.05-0.2x.
4. **Stagger by duration, not delay.** Median 4 layers per group, 3 different meshes, 3 different durations,
   longest/shortest 2.3x. `EmitDelay` appears in 11 of 125 groups. Durations: median 0.5 s (q1 0.24, q3 0.8);
   textured shells 0.4 s, neon volumes 0.6 s.
5. **Ease Out on 98%+**, Cubic Out by default (also the curve system's default bezier, used by ~97% of curves).
6. **Rotation is per family.** Rings: 73% do not rotate. Wind swirls: 92% rotate, median 135 degrees about their
   symmetry axis (about 190-300 deg/s). Tween layers cap at 180 degrees (80 layers sit at 175-180); the curve
   system exists to exceed that with decaying spin (6-14 rad/s down to 0-2.4).
7. **Two looks, mixed in 69% of multi-layer groups.** Neon grey/white MeshPart volumes (49%, start transparency
   0.7-0.9, never opaque except one first ring) and HDR decals on an invisible SpecialMesh shell (47%; one shell
   mesh, 8501563708, is used 330 times with 100+ textures). Hue lives in decals (59% HDR, 2-10x) and particles.
8. **Negative start transparency is a technique.** Tweening from -1..-3 to 1 holds the layer fully opaque, then
   fades it in the tail: used on 0.1-0.2 s shock textures.
9. **Every layer moves** (93%): median 3.7 studs, about half its own size. Rings and domes sink into the floor
   (hides the rim and the pop), swirls and pillars rise, directed layers are pushed along the attack line with the
   faster layers going further.
10. **Templates are stored invisible** (all 271 MeshPart layers and 272 of 283 decals at transparency 1); the
    runtime writes the visible start value on the clone.

Gaps: mesh shapes inferred from names/proportions (42 ids unlabelled, thumbnails needed); custom bezier curve
bytes were corrupted in the extract; spikes/rocks/ground-crack motion not measured; per-call script delays not
extracted.
