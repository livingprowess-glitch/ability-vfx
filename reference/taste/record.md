# Taste record

Built from the user's blind A/B picks between their A+/S references and one-dimension variants of them
(`tools/vfxlab/taste.py`). Read before every build (PROTOCOL Phase 1b). A dimension where the user keeps
the original means: match the references on it (`lab.py match`). A dimension where they pick a variant
means: push builds that way past the references.

## Leanings

- **brightness** (7 picks): leans **half brightness**. original 2, variants 5 (double brightness 1, half brightness 4), same 0, neither 0
- **dark** (8 picks): keeps the authored version. original 4, variants 3 (dark layers removed 3), same 1, neither 0
- **meshes** (5 picks): keeps the authored version. original 2, variants 2 (mesh layers removed 2), same 1, neither 0
- **residue** (6 picks): leans **lingering smoke removed**. original 0, variants 5 (lingering smoke removed 5), same 1, neither 0
- **restraint** (8 picks): keeps the authored version. original 5, variants 2 (weaker half of the particle layers removed 2), same 1, neither 0
- **saturation** (8 picks): leans **1.5x saturation**. original 2, variants 6 (1.5x saturation 6), same 0, neither 0
- **size** (8 picks): no consistent lean: depends on the effect (see takeaways.md). original 3, variants 4 (40% bigger 2, 30% smaller 2), same 1, neither 0
- **speed** (7 picks): leans **35% faster**. original 1, variants 5 (25% slower 2, 35% faster 3), same 1, neither 0

## Every pick (chosen vs rejected at the hit frame)

- `claw_jab__brightness` (light_hit, brightness): chose **as authored** over double brightness, half brightness ![](pairs/claw_jab__brightness.png)
- `claw_jab__dark` (light_hit, dark): chose **as authored** over dark layers removed ![](pairs/claw_jab__dark.png)
- `claw_jab__meshes` (light_hit, meshes): chose **as authored** over mesh layers removed ![](pairs/claw_jab__meshes.png)
- `claw_jab__residue` (light_hit, residue): chose **lingering smoke removed** over as authored ![](pairs/claw_jab__residue.png)
- `claw_jab__restraint` (light_hit, restraint): chose **as authored** over weaker half of the particle layers removed ![](pairs/claw_jab__restraint.png)
- `claw_jab__saturation` (light_hit, saturation): chose **as authored** over half saturation, 1.5x saturation ![](pairs/claw_jab__saturation.png)
- `claw_jab__size` (light_hit, size): chose **as authored** over 40% bigger, 30% smaller ![](pairs/claw_jab__size.png)
- `claw_jab__speed` (light_hit, speed): chose **25% slower** over 35% faster, as authored ![](pairs/claw_jab__speed.png)
- `claw_slash1__brightness` (slash, brightness): chose **double brightness** over half brightness, as authored ![](pairs/claw_slash1__brightness.png)
- `claw_slash1__meshes` (slash, meshes): chose **mesh layers removed** over as authored ![](pairs/claw_slash1__meshes.png)
- `claw_slash1__restraint` (slash, restraint): chose **as authored** over weaker half of the particle layers removed ![](pairs/claw_slash1__restraint.png)
- `claw_slash1__saturation` (slash, saturation): chose **as authored** over 1.5x saturation, half saturation ![](pairs/claw_slash1__saturation.png)
- `claw_slash1__size` (slash, size): chose **40% bigger** over 30% smaller, as authored ![](pairs/claw_slash1__size.png)
- `claw_slash1__speed` (slash, speed): chose **as authored** over 25% slower, 35% faster ![](pairs/claw_slash1__speed.png)
- `claw_slash2__brightness` (slash, brightness): chose **half brightness** over double brightness, as authored ![](pairs/claw_slash2__brightness.png)
- `claw_slash2__dark` (slash, dark): chose **dark layers removed** over as authored ![](pairs/claw_slash2__dark.png)
- `claw_slash2__meshes` (slash, meshes): chose **mesh layers removed** over as authored ![](pairs/claw_slash2__meshes.png)
- `claw_slash2__residue` (slash, residue): chose **lingering smoke removed** over as authored ![](pairs/claw_slash2__residue.png)
- `claw_slash2__restraint` (slash, restraint): chose **as authored** over weaker half of the particle layers removed ![](pairs/claw_slash2__restraint.png)
- `claw_slash2__saturation` (slash, saturation): chose **1.5x saturation** over half saturation, as authored ![](pairs/claw_slash2__saturation.png)
- `claw_slash2__size` (slash, size): chose **as authored** over 30% smaller, 40% bigger ![](pairs/claw_slash2__size.png)
- `claw_slash2__speed` (slash, speed): chose **25% slower** over 35% faster, as authored ![](pairs/claw_slash2__speed.png)
- `fire_charge__brightness` (charge, brightness): chose **as authored** over double brightness, half brightness ![](pairs/fire_charge__brightness.png)
- `fire_charge__dark` (charge, dark): chose **as authored** over dark layers removed ![](pairs/fire_charge__dark.png)
- `fire_charge__residue` (charge, residue): chose **lingering smoke removed** over as authored ![](pairs/fire_charge__residue.png)
- `fire_charge__restraint` (charge, restraint): chose **as authored** over weaker half of the particle layers removed ![](pairs/fire_charge__restraint.png)
- `fire_charge__saturation` (charge, saturation): chose **1.5x saturation** over half saturation, as authored ![](pairs/fire_charge__saturation.png)
- `fire_charge__size` (charge, size): chose **as authored** over 40% bigger, 30% smaller ![](pairs/fire_charge__size.png)
- `fire_charge__speed` (charge, speed): chose **35% faster** over as authored, 25% slower ![](pairs/fire_charge__speed.png)
- `fire_slash__brightness` (slash, brightness): chose **half brightness** over double brightness, as authored ![](pairs/fire_slash__brightness.png)
- `fire_slash__dark` (slash, dark): chose **dark layers removed** over as authored ![](pairs/fire_slash__dark.png)
- `fire_slash__residue` (slash, residue): chose **lingering smoke removed** over as authored ![](pairs/fire_slash__residue.png)
- `fire_slash__restraint` (slash, restraint): chose **weaker half of the particle layers removed** over as authored ![](pairs/fire_slash__restraint.png)
- `fire_slash__saturation` (slash, saturation): chose **1.5x saturation** over half saturation, as authored ![](pairs/fire_slash__saturation.png)
- `fire_slash__size` (slash, size): chose **30% smaller** over as authored, 40% bigger ![](pairs/fire_slash__size.png)
- `fire_slash__speed` (slash, speed): chose **35% faster** over 25% slower, as authored ![](pairs/fire_slash__speed.png)
- `idfk_jump__brightness` (ground, brightness): chose **half brightness** over as authored, double brightness ![](pairs/idfk_jump__brightness.png)
- `idfk_jump__dark` (ground, dark): chose **as authored** over dark layers removed ![](pairs/idfk_jump__dark.png)
- `idfk_jump__meshes` (ground, meshes): chose **as authored** over mesh layers removed ![](pairs/idfk_jump__meshes.png)
- `idfk_jump__residue` (ground, residue): chose **lingering smoke removed** over as authored ![](pairs/idfk_jump__residue.png)
- `idfk_jump__restraint` (ground, restraint): chose **as authored** over weaker half of the particle layers removed ![](pairs/idfk_jump__restraint.png)
- `idfk_jump__saturation` (ground, saturation): chose **1.5x saturation** over as authored, half saturation ![](pairs/idfk_jump__saturation.png)
- `idfk_jump__speed` (ground, speed): chose **35% faster** over as authored, 25% slower ![](pairs/idfk_jump__speed.png)
- `idfk_slam__brightness` (heavy_impact, brightness): chose **half brightness** over as authored, double brightness ![](pairs/idfk_slam__brightness.png)
- `idfk_slam__dark` (heavy_impact, dark): chose **dark layers removed** over as authored ![](pairs/idfk_slam__dark.png)
- `idfk_slam__saturation` (heavy_impact, saturation): chose **1.5x saturation** over half saturation, as authored ![](pairs/idfk_slam__saturation.png)
- `idfk_slam__size` (heavy_impact, size): chose **40% bigger** over as authored, 30% smaller ![](pairs/idfk_slam__size.png)
- `idfk_slash__dark` (slash, dark): chose **as authored** over dark layers removed ![](pairs/idfk_slash__dark.png)
- `idfk_slash__restraint` (slash, restraint): chose **weaker half of the particle layers removed** over as authored ![](pairs/idfk_slash__restraint.png)
- `idfk_slash__saturation` (slash, saturation): chose **1.5x saturation** over as authored, half saturation ![](pairs/idfk_slash__saturation.png)
- `idfk_slash__size` (slash, size): chose **30% smaller** over 40% bigger, as authored ![](pairs/idfk_slash__size.png)
