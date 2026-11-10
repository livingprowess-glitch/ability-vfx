# Incinerator: jump, knee strike, flaming-leg triple air spin, finishing knee

## 1. What the player sees

The caster kicks off the ground in a puff of dust, drives a knee forward with a tilted shock disc and a fire burst, then the right leg ignites and three expanding spin rings mark three mid-air rotations before a second, harder knee burst. The whole thing is orange fire over white wind, with no screen flash for onlookers.

Category: **melee multi-hit (slam/AoE family) with a limb aura**. Structurally it is a five-beat animation-synced combo.

## 2. Timeline

Args received: `Character`, `Speed` (animation speed multiplier `s`). Every wait is written as `frames/60 / speed`, and the module **overwrites the speed mid-way** (to 1.5, then 1.25) to follow speed changes baked into the animation.

Times below assume `s = 1`.

| t (s) | Segment speed | What fires | Values |
|---|---|---|---|
| 0 | s | `FlameActive` sound at the root *position* | id 3518146972, PlaybackSpeed 1.5, played on a world-space attachment so it stays where the move began |
| 0 | | Cancel listener armed | On any status removal: if `IncineratorActive` is gone, set the stop flag |
| 0.400 | s | `JumpUp` burst | Part placed at root * (0, -2.8, 0) (feet), 33 emitters emitted; `ShootJump` sound id 3511883477 at PlaybackSpeed 3 |
| 0.567 | s | Knee 1 | Cancel listener disconnected; `KneeMeshes` model pivoted to root: 3 mesh tweens + 125 emitters; shake Duration 0.25 / Intensity 30 / Range 40 |
| 0.856 | 1.5 | Ignite | Only if status still active: `FlameActive` sound again (on the root this time); `Pop` burst at root, 83 emitters; **local caster only**: screen-space fire overlay `FireMany`, 0.1 s, colour RGB (255, 82, 2) |
| 0.867 | 1.5 | Leg fire on | 11 looping emitters cloned onto Right Leg, enabled for 1.5 / 1.5 = 1.0 s, removed at 3 s |
| 1.140 | 1.25 | Spin ring 1 | `AirspinMeshes` pivoted to current root CFrame: 3 mesh tweens, 0.5 s each |
| 1.260 | 1.25 | Spin ring 2 | same model again |
| 1.393 | 1.25 | Spin ring 3 | same model again |
| 1.487 | 1.25 | Knee 2 (finisher) | `KneeMeshes` reused; shake Duration 0.25 / Intensity 45 / Range 40 |
| 1.867 | | Leg fire off | emitters disabled; residual particles live up to 1.07 s more |
| 3.4-4.5 | | Cleanup | each clone removed 3 s after its spawn |

Total: 1.49 s of beats, about 2.9 s until the last particle is gone, last instance removed at 4.49 s.

Beat spacing: 0.40, 0.17, 0.29, 0.28 (to ring 1), 0.12, 0.13, 0.09. The gaps shrink toward the end: a wind-up, two separated hits, then an accelerating triple and a finisher only 0.09 s after ring 3. Accelerating rhythm is what makes a multi-hit feel like it is building `(inferred)`.

The waits in source frames: 24, 10, 26, 1, 21, 3, 9, 10, 7 frames at 60 fps. They are keyframe times read off the animation.

## 3. Camera, screen and lighting

| Effect | Numbers | When and why |
|---|---|---|
| Shake 1 | Duration 0.25, Intensity 30 (magnitude 1.5 after the x0.05 conversion), roughness 9, fade-in 0.02 s, Range 40 from the root | Knee 1 at 0.567. First contact, medium |
| Shake 2 | Duration 0.25, Intensity 45 (magnitude 2.25), Range 40 | Finisher at 1.487. Same template, 50% stronger: the same visual reads as a bigger hit because the camera says so |
| Screen fire overlay | `FireMany` screen-particle preset (5 emitters in camera space), duration 0.1 s, tinted RGB (255, 82, 2), **only if the caster is the local player** | At ignition (0.856). The caster gets heat in the face; opponents and bystanders keep a clean screen. This is the correct split for anything that covers the viewport |

No spin-ring shakes: three shakes 0.12 s apart would merge into mush and bury the finisher. No FOV, blur, colour correction, Highlight or light instances. All glow is particle Brightness (10-50) and Neon meshes.

## 4. Mesh VFX

All offsets are relative to the model's Root part, which is pivoted onto the character's root part. Forward is -Z, ground is about Y = -3. Every layer is Neon, starts mostly transparent and fades to 1 over its duration.

### `KneeMeshes` (fired twice: 0.567 and 1.487)

| Layer | Mesh / texture | Start: offset, size, rot | End: offset, size, rot | Duration, easing | Transparency | Read and why |
|---|---|---|---|---|---|---|
| `mesh1` shock disc | mesh 84070513778170 (ring/disc), colour #cecece | (0, +0.67, -2.56); 0.82 x 1.91 x 0.82; pitch -76 | (0, +0.13, -0.19); 7.65 x 0.14 x 7.65; pitch -76 | 0.4 s, Cubic Out | 0.6 -> 1 | Starts as a small tall plug at the knee point 2.6 studs ahead and becomes a 7.6-stud flat disc that slides **back** to the body. Tilted 76 degrees so the disc faces the direction of travel: it is the pressure wall the knee punched through. Sliding backward leaves it behind the moving character, which sells forward speed |
| `Thickwind2` thrust streak | SpecialMesh 8501563708 with decal tex 10847090006 (wind streak) on one face, decal colour white x3.9 (HDR), Reflectance 1 part | (0, -0.06, +0.42); mesh scale (0.07, 0.14, 0.13); yaw -90, roll -15 | (+0.12, +0.78, -2.54); mesh scale (0.26, 0.02, 0.02) | 0.2 s; part Exponential Out, mesh Circular Out, decal Cubic Out | 0.8 -> 1 | 3.7x longer and 7x thinner while travelling 3 studs forward and 0.8 up along the knee's path, in half the time of the disc. A fat blob that becomes a needle is a speed line with volume. Fastest layer, so it leads the eye to the contact point |
| `AnotherWind` ground ring | mesh 7430299023 (wind ring), colour #a2a2a2, double-sided | (0, -2.13, +0.12); 3.1 x 1.47 x 3.1; yaw 180 | (0, -2.27, +0.12); 10.3 x 1.2 x 10.3; yaw 0 | 0.7 s, Cubic Out | 0.96 -> 1 | 3.3x wider with a 180-degree spin, almost invisible (4% opaque at best). It is the slowest and faintest layer: ground-level air being dragged, there to make the faster layers look faster |

Three layers, three durations (0.2 / 0.4 / 0.7) and three start opacities (20% / 40% / 4%): fast-bright-small, medium, slow-faint-large.

### `AirspinMeshes` (fired three times: 1.140, 1.260, 1.393)

| Layer | Mesh | Start size, yaw | End size, yaw | Offset change | Duration, easing | Transparency |
|---|---|---|---|---|---|---|
| `SpinFire` | mesh 4681227436 (spin slash ring), white, double-sided | 1.68 x 1.74 x 1.71, yaw -155 | 8.96 x 1.63 x 8.58, yaw +30 | Y -0.28 -> +0.61 | 0.5 s, Cubic Out | 0.89 -> 1 |
| `SlashWind1` | mesh 4681227436, white, double-sided | 1.49 x 1.64 x 1.49, yaw +30 | 8.22 x 2.24 x 8.22, yaw -145 | Y -0.02 -> -0.29 | 0.5 s, Cubic Out | 0.89 -> 1 |
| `SlashWind` | mesh 5423346840 (wind slash ring), #f8f8f8 | 1.13 x 2.25 x 1.05, yaw +30, tilt +6.8 | 8.89 x 2.54 x 8.72, yaw -144, tilt -6.9 | Y -0.26 -> +0.35 | 0.5 s, Cubic Out | 0.89 -> 1 |

Why these numbers:
- **Rotation.** Each ring turns about 175-185 degrees over its life. Two turn one way and one the other. Counter-rotation stops the stack reading as one rigid object and gives a shearing look where they cross.
- **Size.** XZ grows about 5.5x (1.5 -> 8.5 studs) while Y stays near 1.6-2.5: a flat disc at leg height. 8.5 studs across is roughly a leg's reach on each side, so the ring shows the hit radius of the kick.
- **Position.** Centred on the root within 0.3 studs, with one drifting up 0.9, one down 0.3, one tilting 14 degrees through the tween. Small divergences separate the three so they do not z-fight.
- **Transparency.** 0.89 start (11% opaque) on white Neon. Three rings x three firings = nine overlapping rings in 0.25 s; each has to be faint or the character disappears.
- **Easing.** Cubic Out: most of the expansion in the first 0.15 s, then a long faint linger that overlaps the next ring. With 0.12-0.13 s between firings and 0.5 s life, 3-4 firings' worth of rings are alive together, producing a continuous spin from discrete stamps.

Reusing one template three times (and the knee template twice) is the main economy: five beats from two mesh models.

## 5. Particle stack

No emitter in this module uses `EmitDelay` or `EmitDuration`; every burst lands on its beat frame and sequencing is done by the script.

### `JumpUp` (0.400, at the feet) - 33 emitters, wind and dust only, no fire

| Role | Count | Textures (sample) | EmitCount | Lifetime | Speed / drag | Size | Transparency floor | Colour / light | Orientation |
|---|---|---|---|---|---|---|---|---|---|
| Ground rings and shock flats | 13 | 17296106345, 17309629279, 17309616230, 18143383373, 14378454717, 18791624432 (8x8) | 1-7 | 0.06-0.57 | 0-10, drag up to 22 | 0 -> 5.4-8.4 | 0.6-0.97 | grey #949494-#bdbdbd or white, LE 1 | VelocityPerpendicular, attachment flipped 180 so the flats lie on the ground |
| Wind swirls | 8 | 95143770508905, 74406026456360, 111453160791180, 95752524558827 (4x4), 94660750010418 | 1-3 | 0.06-1.05 | 0-0.7 | 0 -> 7.5-12.4 | 0.37-0.83 | white/grey | VelocityPerpendicular |
| Rising smoke puffs | 7 | 74149687949243 (4x4), 93675353995344, 79034116104407 (4x4), 102567538643487 | 1-4 | 0.06-0.86 | up to 73-102, drag 8-14 | 0 -> 1.6-5 (puffs), 0 -> 8.8-11.7 (flats) | 0.1-0.84 | default white, Brightness 0.5 | mixed |
| Kick-up dust | 4 | 16867354344 (4x4), 15751693964, 14148906175, 14398614668 | 5-10 | 0.08-0.61 | 38-226, drag 20-55, one with accel (0, +226, 0) | 0.4 -> 2.3-2.8 | 0-0.85 | #868686 -> black, LE 1 | emits Front/Right |

Why no fire here: the jump is anticipation. Keeping it neutral grey saves the orange for the knee, so colour itself becomes a beat.

### `KneeMeshes.kneefx` (0.567 and 1.487, at the knee point (-0.5, +0.8, -2.3)) - 125 emitters

| Role | Count | Textures (sample) | EmitCount | Lifetime | Speed / drag | Size | Colour / light | Notes |
|---|---|---|---|---|---|---|---|---|
| Directional shock flats (attachment rotated to face forward) | 8 | 15380148703, 92232979811632, 134414996752534, 99188828191044, 126755071876766 | 1-10 | 0.03-0.79 | 0, drag 2-27 | 0 -> 4.1-5.8 | near-white #f9f8f8 at Brightness 0.04, or #897272 | VelocityPerpendicular, LockedToPart. Brightness 0.04 with LE 1 is a barely-there additive ring |
| Core shocks | 5 | 124692159307028 (4x4), 70395408679231, 74406026456360 | 1-2 | 0.1-0.79 | 0 | 0 -> 3.3-5.6 | black #0a0a0a at Brightness 15, and whites | One black flipbook under the whites for value contrast |
| Fire and ember body | 79 | 16192772255, 15485275962, 10205180639, 16382762837, 11845281419, 14931066686, 5076152048, 13712004045 (mostly 4x4 flipbooks) | 1-16 (most 1-3) | 0.03-2.1 | 0-20 typical, a few 73-117 with drag 37 | 0 -> 1.2-5.5; one 10.4 -> 0 implosion | #fe8379 -> #0a0909 (salmon to black), Brightness 10-44, LE from -4 to +1 | Many near-duplicates at slightly different sizes and lifetimes |
| Wind and fire fan (attachment rotated 180) | 16 | 14688304148, 14897910514, 12738486019, 15502813143, 15502818840, 15526320791, 14364640501 | 1-15 | 0.08-1.14 | 0-42, drag 5-11 | 0 -> 2.5-4.9 | #f85520 -> #e61907, Brightness 50, LE -1 | |
| `Burst` fire pop | 17 | 14327437980, 13778319879, 16125661955, 8511527728, 15718952644, 13220984848, 16028033353, 16725145012, 14442131728 | 1-18 | 0.07-1.5 | 3-46, drag 4-55 | flames 0 -> 1.8-2.8; dots peak 0.34; rings 0 -> 3.4-5.7 | #ff5c2a -> #ff1100, Brightness 25-50, LE -1 | Includes `BlackIn` (tex 11198241185, 3.8 -> 0 in 0.07 s): a 4-frame inward dark pulse on contact |

### `Pop` (0.856, at the root) - 83 emitters

| Role | Count | Textures (sample) | EmitCount | Lifetime | Size | Colour / light |
|---|---|---|---|---|---|---|
| Impact flipbooks | 4 | 131918057982275, 82473136093916, 88146287569612, 97905058601812 | 1-2 | 0.04-0.1 | up to 6.4-13.2 | #ff3813, Brightness 4-5, LE 1 |
| Shockwave flats (two heights: -1.4 and -2.1) | 16 | 91485173614603, 106324357388744, 128859179370323, 13280251453, 9841260857, 15056677063 | 1-4 | 0.03-0.52 | 0 -> 6.8-16 | white or #ff3a15, most with transparency floor 0.54-0.89 |
| Fire fan (attachment pitched -90: straight down the leg) | 15 | 13386858482, 13387960381, 13751934467, 15687178002, 14005903992, 13712000835 (8x8), 11793797420 (2x2), 12780347743 | 3-26 | 0.07-2.0 | 0 -> 3.2-8.9 | #ff3300 flat, Brightness 10, LE 1 |
| Dark-edged fire (attachment rotated 180) | 29 | 15502813143, 16192772255, 14961113153, 11871320339, 8030760338 | 1-15 | 0.05-0.84 | 0 -> 1.2-10.5 | #ff9182 -> #0e0e0e and #ff5c2a -> #ff1100, Brightness 10-60, LE -2 to +1 |
| Ground smoke and wind | 19 | 13464599286, 16871608254, 14945509165, 95752524558827, 84248727325765 | 1-17 | 0.06-1.09 | 0 -> 3.8-14.6 | grey, LE 0.1-1 |

### Leg fire (0.867-1.867, 11 looping emitters parented to Right Leg)

| Emitter | Texture | Rate | Lifetime | Speed / drag | Size | Colour / light |
|---|---|---|---|---|---|---|
| Flame tongues x3 | 14327437980, 13778319879 (4x4) | default | 0.41-0.58 | 1.5-8.5, drag 5 | 0 -> 1.3-2.1 | #ff5c2a -> #ff1100, Brightness 25, LE -1, ZOffset 2 |
| `Blast` x2 | 16125661955 (4x4) | 35.1 | 0.49 | 5-27, drag 11-15 | 0.15-0.29 -> 0.73-1.45 | Brightness 50, VelocityInheritance 1 |
| `Dots` | 8511527728 | 32.4 | 0.58-1.07 | 3.6-20.6, drag 12 | peak 0.26 | Brightness 50 |
| `Lines` x2 | 15718952644 | 21.6 | 0.33-0.73 | 5.6-18, drag 10 | peak 0.39 | Brightness 50, VelocityParallel |
| Embers x3 | 12010063499, 13136714025, 12062501141 | default | 0.33-0.99 | 0.7-15.5, drag 6-9 | 0.09-0.59 | Brightness 35 |

Why this works on a spinning limb: all emit from the Back face with low speed (under 27) and drag 5-15, and the two `Blast` emitters inherit 100% of the leg's velocity. Particles are left behind along the leg's arc, so the kick draws its own fire trail with no Trail instance. Sizes stay under 2.1 studs so the leg silhouette survives.

House fire recipe seen across all four fire groups: colour #ff5c2a -> #ff1100 (or #ff9182 -> near-black), **Brightness 25-50 with LightEmission -1**. Negative LightEmission keeps the sprite's dark alpha edges while Brightness overdrives the hue: saturated, outlined, anime-style flame rather than a washed additive blob. Additive (LE 1) is reserved for the thin `#ff3300` fan and the white shock flats.

## 6. Beams, trails, sound, scripting

**Beams/trails:** none. Motion trails are done with velocity-inheriting particles (above) and counter-rotating ring meshes.

**Sound**

| Sound | id | Pitch / volume | Timing | Why |
|---|---|---|---|---|
| `FlameActive` | 3518146972 | PlaybackSpeed 1.5 | t = 0 at a fixed world position; again at 0.856 on the root part | Same sample as wind-up cue and as ignition. The first copy stays at the launch point, the second follows the character |
| `ShootJump` | 3511883477 | PlaybackSpeed 3, Volume 1 | 0.400 | Tripled pitch turns a launch whoosh into a short snap that fits a 0.17 s jump |
| `Swing` | 102467795158298 | PlaybackSpeed 0.9, Volume 0.8 | never played by this module | Present but unused here (server or animation event may play it) |

There are no sounds on the knee hits or the spin rings in this module; hit sounds belong to the hit-confirm path, so whiffed moves stay quieter `(inferred)`.

**Scripting technique**

1. **Piecewise speed.** The elapsed-time script mirrors an animation whose playback speed changes: segment 1 at the passed speed, segment 2 at 1.5, segment 3 at 1.25. Each wait divides by the current segment's speed. Simple, but the numbers are duplicated from the animation by hand.
2. **Spawn at the live CFrame, do not weld.** Every beat clones a template and pivots it to the root's CFrame *at that instant*. The effect stays where the beat happened while the character moves on, which leaves a breadcrumb trail of three spin rings along the jump arc. Only the leg fire is parented to the character.
3. **Two-stage cancel.** Before the first knee: a flag set by a status-removal listener. After it the listener is disconnected and only one more status check gates the ignition; the spins and finisher then run unconditionally.
4. **Local-only screen effect** gated on `LocalPlayer == GetPlayerFromCharacter(character)`.

Fresh generic sketch of a beat table with piecewise speed and spawn-in-place:

```lua
type Beat = { frame: number, speed: number?, run: (root: BasePart) -> () }

local function playBeats(root: BasePart, baseSpeed: number, beats: { Beat }, stillActive: () -> boolean)
	local speed, lastFrame = baseSpeed, 0
	for _, beat in beats do
		task.wait((beat.frame - lastFrame) / 60 / speed)
		lastFrame = beat.frame
		if not root.Parent or not stillActive() then
			return -- check on EVERY beat, not just the first two
		end
		beat.run(root)
		speed = beat.speed or speed -- animation changes pace after this beat
	end
end

local function stampAt(template: Model, where: CFrame, lifetime: number): Model
	local fx = template:Clone()
	fx:PivotTo(where)           -- world-anchored: stays where the beat happened
	fx.Parent = workspace.Debris
	task.delay(lifetime, fx.Destroy, fx)
	return fx
end
```

## 7. Why it works, what to steal

1. **Colour as a beat.** Grey dust for the jump, fire from the first contact onward. Hold your signature colour back until the first hit.
2. **Reuse templates across beats and change only the camera.** Knee 1 and knee 2 are the same model; shake intensity 30 versus 45 makes the second the finisher.
3. **Three mesh layers at three speeds:** 0.2 s needle (20% opaque), 0.4 s disc (40%), 0.7 s ground ring (4%). Fast-bright-small leads, slow-faint-large fills.
4. **Spin = stamped rings, not a spinning object.** 0.5 s Cubic Out rings fired every 0.12-0.13 s, each rotating about 180 degrees, two clockwise and one counter. Overlap does the animation.
5. **Keep stacked meshes faint:** 0.89 start transparency when nine rings overlap; 0.6-0.8 for single hero layers.
6. **Ring diameter = hit reach** (8.5 studs for a kick), so the VFX is also the hitbox readout.
7. **Limb trails from particles:** emit from the back face, speed under 27, drag 5-15, VelocityInheritance 1 on the body layer, rates 20-35, on for 1.0 s.
8. **Outlined fire:** Brightness 25-50 with LightEmission -1 and a two-stop orange-to-red ramp.
9. **Screen-space effects only for the local caster,** and short (0.1 s trigger).
10. **Accelerating rhythm:** 0.40, 0.17, 0.29, 0.28, 0.12, 0.13, 0.09 s between beats.
11. **Shake only the contacts** (2 of 7 beats), 0.25 s each, range 40.
12. **Tilt contact discs to face the motion** (76 degrees here) and slide them backward relative to the mover.

### Flaws and anti-patterns

- The cleanup list the cancel listener iterates is never filled, so cancelling destroys nothing that is already spawned; it only stops later beats, and only before 0.567 s (plus one check at 0.856). A caster stunned at 1.0 s still gets three spin rings and a finisher.
- No nil check on the root after the long waits; a character removed mid-move errors on `HumanoidRootPart`.
- Speed constants 1.5 and 1.25 are hard-coded copies of animation data. Animation marker signals would not drift.
- The knee burst has 125 emitters, 79 of them unnamed `ParticleEmitter`s in one attachment with many near-duplicates. It is fired twice. This is the "paste three packs together" look: it works, but about half could go with no visible loss, and nothing can be tuned by name.
- `Blueshockwaves`, `BlackFireShards`, `isHaki` attributes and ZOffsets of 47-55 on two flipbooks are leftovers from other effects.
- The first sound is played at a fixed position and the second on the root: inconsistent, although it happens to work.

Reference quality: 7/10. Excellent for beat structure, template reuse, layered mesh timing and limb fire; weak on cancellation and emitter hygiene.

## Gaps

- The animation itself is not in the extract, so the claim that the frame counts match keyframes is inferred from their 1/60 s granularity.
- The `FireMany` screen preset (5 emitters) and the camera-overlay module that hosts it were not dumped in detail.
- Whether the mesh tween helper applies the default easing to rotation the short way round (yaw -155 -> +30 is 185 degrees) was not verified; direction of spin is as authored in the Start/End parts.
