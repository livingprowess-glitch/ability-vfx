# Group B: small modules

Compact breakdowns of the group B modules that are under about 60 script lines or 40 instances, or that only drive shared effects. Same structure as the full files: what it is, timeline, camera and light, layers, technique, rules, flaws. The helpers mentioned work as follows: `EmitParticles` bursts each emitter's `EmitCount` after its `EmitDelay`, `ScreenshakeAtPoint` shakes only clients near a point, and a decal mesh is an invisible part whose texture is a Decal on a SpecialMesh.

Modules: BrushStrikeStartup, Concussion, DeathBleed, FlyingCycloneProjectile, FrozenWind, HeavyKick, HeavyKnockbackEffect, HighPostureHit, HolyLightning, LasNochesSkyDestroy, RushdownEffect.

---

## BrushStrikeStartup

**What it is.** In the startup of a sword technique, four blood-red comet streaks spawn at random points around the user and curve into the blade tip one after another, as if the blade were drawing blood out of the air. Category: **aura / charge-up**. 50 lines, 11 instances, 6 emitters + 1 trail.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Distance gate (default range) | |
| 0, 0.15, 0.30, 0.45 | Comet n spawns at the blade tip, anchored | start point: root CFrame offset by X, Z in -15..15 and Y in -1..10 |
| each + 0..0.21 | Comet flies along a quadratic bezier into the live blade tip | progress += dt x 4.75, so each flight takes 0.21 s; on arrival emitters and light are disabled |
| each + 5 | Part destroyed | |

The whole charge-in takes 0.66 s (last comet arrives at 0.45 + 0.21).

**Bezier control point.** Take a frame at the start point looking at the blade tip, then offset it by X in -28..28, Y in 10..16 and Z = 40% of the distance toward the tip. The control point sits up and to one side of the line, so every comet arcs over and in rather than flying straight, and the random X makes the four arcs fan out. The end point is re-read from the blade tip attachment every frame, so comets home onto a moving sword.

**Layers (`FuryTrail` part).** A Trail between attachments 1.7 studs apart: tex 83108983635987, FaceCamera, Lifetime 0.5, width 0.39 -> 0, colour #860002 -> #540001, solid until 87% of its length then cut. That trail is the comet body. Emitters keep running during flight and leave a wake: red smoke sw (tex 14851677797, 8x8 flipbook, colour #5a0000, drag 10), red sparks (tex 14842097696, falling at -6.9), red speed lines (tex 13920637365, velocity-parallel), blood strings (tex 15864584100), and two blood blobs (tex 11891936366 and 15568742053, ZOffset 1.5 and 5). Every layer has Brightness 0 and no LightEmission, so the red stays dark and wet instead of glowing.

**Rules.** (1) Homing streaks: a quadratic bezier with a random side-and-up control point, the end point re-read each frame, a flight of about 0.2 s. (2) Stagger spawns by 0.15 s so the eye counts them. (3) For blood, use Brightness 0 and dark reds (#540001-#860002); leaving them unlit is what separates blood from fire.

**Flaws.** The `Rate` emitters stay enabled for the whole flight, so particle count scales with frame time. The emitter-off loop also looks for PointLights the template does not have. The four comets are sequential `task.wait` calls inside `Fire`, so the call blocks for 0.45 s.

```luau
local function quadBezier(t: number, a: Vector3, c: Vector3, b: Vector3): Vector3
	local u = 1 - t
	return a * (u * u) + c * (2 * u * t) + b * (t * t)
end
```

---

## Concussion

**What it is.** A flashbang on the local player: the screen goes pure white, the game's sound mutes and then swells back, and the white fades over about 3 s. Category: **screen effect**. 41 lines, a white full-screen ImageLabel at DisplayOrder 20, and snd 111050438392103 (flashbang).

| t (s) | What fires | Values |
|---|---|---|
| 0 | Flashbang sound (not in the muted group, so it is heard) | Volume 1 |
| 0 | Main SoundGroup volume set to 0; the per-player volume updater is suspended | |
| 0 -> 2.61 | Main group volume tweens back to its old value | linear |
| 1.74 | Volume updater re-enabled | |
| 0.2 | White overlay at full opacity | |
| 0.29 -> 3.33 | Overlay fades to transparent | 3.04 s, linear |
| 4.55 | Overlay destroyed | |

**Why these numbers.** Every duration is a round value divided by 2.3 (4/2.3, 6/2.3, 0.2/2.3, 7/2.3, 10/2.3, 1.6/2.3). The effect was evidently tuned at one length and compressed by a constant factor, folded into literals at build time. The 0.2 s before the white lets the bang sound first, so the sound plays as the cause of the white. The 0.09 s hold at full white before fading makes the blindness register. Muting the world mix while the bang plays at full volume reads as tinnitus without needing a ring sample.

**Rules.** (1) Duck the world mix, not the effect sound. (2) Hold full white for about 0.1 s, then use a long linear fade (3 s). (3) Scale a whole timing set with one factor so it stays coherent.

**Flaws.** An unused `Screenshot` ScreenGui and an unused capture service hint at a planned freeze-frame. The `for 1, 1` loop with a trailing 0.7 s wait is dead structure.

---

## DeathBleed

**What it is.** A dying character periodically drips blood. Category: **hit-react / residue**. 30 lines, no instances: it only calls the shared `Blood` effect.

Arguments: Duration (default 10 s), MinAmount 4, MaxAmount 6, WaitTime 0.6, and a direction. Every 0.6 s, while the character is still in the living folder and inside the duration, it fires `Blood` at the torso (or primary part) position with 4-6 drops. That gives about 16 bursts over 10 s, roughly 80 drops.

**Rules.** Make lingering states a loop of short bursts gated by "still alive and in time". Do not use a long-lived emitter: the loop stops itself when the body is cleaned up.

**Flaws.** The loop condition is evaluated after the wait, so the first burst comes 0.6 s late. The direction is fixed at call time, so a ragdoll that rolls still bleeds in the original direction.

---

## FlyingCycloneProjectile

**What it is.** It keeps a flying projectile's mesh effects pulsing. Category: **projectile (sustain loop)**. 23 lines, no instances.

Every 0.196 s, while the projectile exists and lacks a `Disabled` attribute, it re-emits the projectile's `Meshes` folder through the curve-driven `ForgeEmit` path. That is 5.1 pulses per second; the projectile model itself owns the visuals.

**Rules.** Drive projectile VFX with a pulse loop that stops on an attribute flag. The server marks `Disabled` on impact, and every client stops without a message.

**Flaws.** If the projectile is never flagged and never destroyed, the loop runs forever. There is no distance gate.

---

## FrozenWind

**What it is.** A blizzard event: a 12 s storm with sound and soundtrack, a wall of snow and fog blown past the camera, and hundreds of thin cyan streaks shooting across the sky. Category: **environment (weather)**. 59 lines, 17 instances, 6 emitters + 1 trail template.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Blizzard loop (snd 8114441138, inverse-tapered roll-off) and soundtrack (snd 9041786039, Volume 1.5) | |
| 0 | `SnowPart` (61 x 32 x 6 stud emitter wall) parented to the workspace | |
| each 1/60 s step | Wall snapped 50 studs in front of the camera, facing back along the wind direction (100, 0, 15) | |
| each 1/60 s step | 6 streak parts spawned in a 280 x 280 stud window, 250-400 studs upwind of the player, each tweened 1000 studs downwind in 0.5 s, destroyed at 1 s | 360 streaks per second |
| 12 | Soundtrack fades over 7 s, blizzard over 3.4 s | |
| 13 | Wall emitters off, loop disconnected, wall removed 3 s later | |
| 19 | Sounds destroyed | |

**Layers.** The wall emits forward (toward the camera): Smoky (tex 10180479311, size 15, 40 per burst) and ParticleSmoke (tex 13049182941, 4x4, size 25), both speed 100-200 at 95-96% transparency. Snow (tex 7216849215, speed 200-300, life 0.3) is mid-grey #535353 with LightEmission 1, so it adds a little light without whiting out. Bits_small (tex 1084962479, Brightness 10, cyan #74fff6) is the sparkle. Lines and Lines_Black (tex 1084982817, speed 300-500, Squash 4-4.5, spread 2 degrees) give speed. Their transparency curve has hard on/off steps (visible 16-50%, hidden 50-65%, visible again), so each line strobes. The streaks are a Neon cyan part with a white trail (tex 6091474388, Brightness 10, Lifetime 0.15, MaxLength 0.1) whose width tapers from 0.84 to 0.

**Why it works.** Moving the emitter wall with the camera means a 61-stud box covers the whole view wherever the player looks or runs, and the cost does not depend on map size. Streaks travel 2000 studs per second, far faster than anything else, which makes the wind read as violent. Spawning them relative to the player, not the camera, keeps them in world space, so they parallax correctly.

**Rules.** (1) Screen-filling weather is a camera-locked emitter slab about 50 studs ahead plus world-space streaks around the player. (2) Fade the music out over twice the ambient's fade (7 s vs 3.4 s). (3) Use stepped transparency on speed lines for a strobe.

**Flaws.** 360 tweened parts per second, each with a trail, is heavy; a pool of 180 reused parts would cover the 0.5 s lifetime. The wall is parented to the workspace rather than the debris folder. `Blizzard_old` is left in the module.

---

## HeavyKick

**What it is.** The heavy variant of the sweep kick: a burst of white shock rings, wind and floor dust 5.75 studs ahead, with a miss whoosh and a short shake. Category: **melee hit**. 27 lines, 26 instances, 20 emitters.

| t (s) | What fires | Values |
|---|---|---|
| 0 | `HitEffect` placed at CFrame x (0, 0, -5.75), all emitters burst | cleanup 5 s |
| 0 | Weapon-miss sound at the origin | shared asset |
| 0 | Shake at the hit | Duration 0.15 s, Intensity 12, Range 40 |
| ~1.2 | Last particle (crescent ring, life up to 1.2 s) gone | |

**Layers.** These are the SweepKick ring set (same textures 17604029439, 17771408658, 8214517543, 7216856402, 12923251942, 12043778355, 14329791140, 10859315454) at about 2.2x the size: rings reach 9-20 studs instead of 4-9. On top it adds a 16-stud crescent ring (tex 15380148205, life 0.1-1.2, tagged DontColor) and a floor dust group 2.83 studs below: DustUp (tex 6741906057, accel -9 along Z, so it trails backwards), Bits (tex 15740276373, LightEmission -1), and three dark puff layers (tex 86674561720572, 73727063672670). There are no meshes and no light.

**Rules.** (1) Make the heavy tier by scaling the light tier's emitter sizes about 2x and adding a ground layer, rather than authoring a new look. (2) Heavy-but-missable attacks get a small shake (12) with a wide range (40), whereas a landed sweep gets 60 at range 30.

**Flaws.** The miss sound plays even when the kick connects (the caller decides; the name suggests misuse).

---

## HeavyKnockbackEffect

**What it is.** A knockback launch marker: a white ring burst plus a flat decal shock disc that triples in size and tilts as it fades. Category: **hit-react**. 56 lines; the particle template is shared (12 emitters), the module owns one decal mesh.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Shared `HeavyKnockbackEffect` part at the hit CFrame, all emitters burst | cleanup 5 s |
| 0 | Decal disc at CFrame x 90 degrees yaw; mesh scale divided by 1.6 | flat card mesh 8501563708 with decal 9581481497 at 0.8 transparency |
| 0 -> 0.25 | Disc scale x3, pitched 15 degrees, decal fades to 1 | dispatcher tweens, default easing |
| 0.75 | Disc destroyed | |

**Why.** Shrinking the authored disc to 1/1.6 and tweening to 3x the shrunken size gives a growth of 1.9x the authored size. The 15 degree tilt during the fade makes the disc read as being pushed along the knockback direction instead of hanging as a flat sticker. Particles (shared template): two shock rings (tex 17604029439, speed 8-10, so they travel with the knockback), WaveBig and Circle (13.5 and 10 studs, #d1d1d1), rising smoke (tex 18463728040, accel +14 up), grey impact puffs (tex 10859315454, and impact texture 11037538087 at LightInfluence 0.4-0.55), and three crescent smears Cre1/Cre2 (tex 12318427204, speed 7-97, drag 12.6-18, life 0.33-0.48) that shoot forward and brake hard.

**Rules.** For a decal disc: 0.25 s, about 2x growth, a small 15 degree tilt toward the motion, linear fade. Shock rings for a knockback get a forward speed of 8-10 so they lead the victim.

---

## HighPostureHit

**What it is.** The mesh half of a perfect-posture parry: two flat shock discs and a ring tube flatten outward from the contact point in a third of a second. It is called by `DeflectParticles`. Category: **hit-react (parry)**. 51 lines, 13 instances, 3 decal meshes, no particles.

| Mesh | Mesh id / decal | Scale change | Duration (Quad Out) | Decal fade |
|---|---|---|---|---|
| `Start` (vertical disc) | 8501563708 / 10269759573, starts 0.5 transparent | x (0.2, 3, 3): squashed thin, 3x wide | 0.15 s | 0.16 s |
| `End` (vertical disc, rotated 180 from Start) | 8501563708 / 125292877384397 | x (0.2, 3, 3) | 0.11 s | 0.12 s |
| `Start2` (ring tube) | 7628060784 / 107730493714449, 0.5 transparent | x (3, 0.2, 3): 3x wide, flattened in height | 0.11 s | 0.12 s |
| | | | cleanup 0.3 s | |

**Why.** Every mesh grows 3x on two axes while being crushed to 20% on the third, so each one becomes a thin sheet expanding outward: a flat pressure front, not a ball. The 0.11-0.16 s durations are among the shortest in the codebase; a parry is a one-frame event, and the sparks in `DeflectParticles` carry the aftermath. Each decal fade is 0.01 s longer than its scale, so the mesh never sits visible after it stops moving.

**Rules.** For a parry or clash shock: about 0.12 s, Quad Out, scale (3, 0.2, 3) on a disc or tube, fade just longer than the growth.

---

## HolyLightning

**What it is.** A blue lightning bolt strikes a point: a vertical bolt column, a ground flash and sparks, recoloured to the caster's chosen colour. Category: **projectile impact / AoE**. 32 lines; the template is a shared asset (10 emitters).

| t (s) | What fires | Values |
|---|---|---|
| 0 | Shared bolt part placed at CFrame, recoloured to the caster's colour, all emitters burst | cleanup 3 s |
| 0 | Strike sound at the pivot | shared asset |
| 0 | Shake at the point | Duration 0.2 s, Intensity 20, Range 40 |

**Layers (template).** Bolt column at `Rod`, 10.7 studs up and turned to face along the axis: three bolt sprites (tex 10920836592, 10920837919, 10920838579, sizes 6/8/10, Brightness 7, #43d3ff). Each has a transparency curve that switches fully on and off three to four times in 0.25 s, and a squash that goes to -1.8..-2.4, so the bolts stutter and thin like real lightning. Ground flash: two big flat glows (tex 12923251942 and 12209096020, size 10-14, Brightness 15, #0055ff), opaque for 60% of their 0.2 s. Toon lightning crawlers (tex 13778464872 + contrast copy 13778471930, 4x4 at 32 fps, accel +60 up). Sparks: 35 streaks (tex 4510290214, speed 60-200, accel -135, Brightness 30) with transparency hidden for the first 20% of life, so they appear already away from the centre. A spinning disc at 1500 deg/s (tex 10371127986). A camera-facing flicker flare (tex 4704486269, on/off steps).

**Rules.** (1) For lightning, use hard 0/1 transparency steps (3-4 toggles per 0.25 s) and a squash that collapses at the end. (2) Hide sparks for the first 20% of their life so the centre stays clean for the flash. (3) Use a shake of 20 for 0.2 s for a strike.

---

## LasNochesSkyDestroy

**What it is.** The sky shatters: 275 glittering shards rain from a 700 x 700 stud plane above the camera, with a shatter sound. Category: **environment (world event)**. 18 lines, 1 emitter.

The plane is placed at the camera CFrame plus 20 studs up. Specs: tex 15706775800 (8x8 one-shot flipbook), 275 particles, disc shape, emitting downward at speed 1-300, accel -30, drag 5, size 0-30 (14 +/- 16.3) shrinking to 0, Brightness 25, LightEmission 1, rot speed up to 200. The shards stay fully opaque until 81% of life, then fade over the last 19%. The shatter sound (snd 92129584524114) has a 200 stud min roll-off, so it is full volume everywhere. Cleanup 3 s.

**Why.** Anchoring to the camera guarantees every player sees it overhead no matter where they are. A 0-300 speed range spreads 275 shards through depth instantly, and a huge size variance (up to 30 studs) gives near-and-far parallax from one emitter.

**Rules.** For a one-shot world event, use a single camera-relative emitter with big count, big size variance and huge speed variance, plus a non-attenuating sound.

---

## RushdownEffect

**What it is.** During a 0.15 s rush, the character leaves jittered afterimages. Category: **dash**. 48 lines, no instances.

The loop advances `progress += dt / 0.15` until it reaches 1 or a `ClashActive` status appears. Every 1/3 of progress (3 times over 0.15 s, one per 0.05 s) it captures the root CFrame. Then, in a coroutine, it fires two `CharacterFade` clones 0.1 s apart, each offset by -4..4 studs in X and Y. That makes 6 ghosts. They are anchored at the captured CFrame, so they stay behind as the character moves on.

**Why.** Random 4-stud offsets make the ghosts look like the user is vibrating at speed rather than leaving a neat trail. Firing two per capture, 0.1 s apart, doubles the density without more captures. Stopping on `ClashActive` lets a clash cleanly interrupt the dash visuals.

**Rules.** Afterimage dashes: capture the pose at fixed fractions of the dash, jitter the ghosts, and stop on an interrupt status.

**Flaws.** A nil check on the character happens inside the loop after it was already used. There is no limit on how many ghosts exist if the call repeats.
