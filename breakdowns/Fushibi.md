# Fushibi: linked ember chain that detonates node by node

## 1. What the player sees

Over about a third of a second a string of glowing orange orbs pops into the air in front of the caster, each one joined to the previous by a camera-facing fire beam that starts at the caster's left hand. At 1.13 s every orb detonates in spawn order, a rolling ripple of small orange explosions with a few short lightning arcs crackling afterwards.

Category: **slam/AoE** (delayed area denial; a telegraph phase followed by a staggered multi-point detonation).

## 2. Timeline

Args received: `Character`, `PointsNum` (node count N), `CFrame` (zone origin and facing), `XSize`, `ZSize` (zone width and depth). No `Speed` arg: timings are fixed.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Cancel listener armed | Watches the caster's status folder; if a `Stunned` entry appears, all nodes and the hand attachment are destroyed and the detonation is skipped |
| 0 | Node 1 spawned | Invisible 1x1x1 part at `CFrame * (rand(-X/2, X/2), rand(-2.75, 10), rand(-Z, -3))`; hand anchor attachment cloned onto Left Arm at (0, -1, 0); beam runs hand -> node 1 |
| every frame (about 0.017 s) | Node k spawned | Same random box; beam runs node k-1 -> node k; beam transparency stepped 1 -> 0 in 0.1 steps, one per frame (11 frames, about 0.18 s) |
| every 3rd node | `Link` sound | id 131209264 at PlaybackSpeed 10, parented to the node (3D positioned) |
| about N/60 | Loop ends | The last beam's Attachment0 is re-pointed at node 1 |
| 1.13 | Detonation start | Listener disconnected, hand attachment destroyed, shake Duration 0.25 / Intensity 40 / Range 45 at the zone origin, `ExplodeSound` id 162271116 at PlaybackSpeed 2 on the root part |
| 1.13 + stagger | Per node, in spawn order | Explosion part placed at the node, its attachment emitted (33 emitters, about 120 particles), size tween to 18 studs over 0.35 s, node destroyed 0.1 s later; wait rand(0.005, 0.025) before the next node (in practice one frame each) |
| +0.15 after each explosion | Lightning flicker | 35% chance per node; one procedural bolt living 0.18-0.35 s |
| +3 after each explosion | Cleanup | Explosion part removed |

Total length: 1.13 s telegraph, then N frames of detonation ripple, then about 1 s of particle tail (longest emitter lifetime about 1.7 s after time scaling). For N = 20 that is roughly 2.6 s of visible effect; last instance removed about 4.5 s after Fire.

Why 1.13 s: it is far longer than the 0.2-0.4 s wind-ups of the melee modules because the telegraph *is* the gameplay; opponents must see the zone and leave it `(inferred)`. The 0.33 s spawn leaves about 0.8 s where the full chain just hangs there readable.

## 3. Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Screen shake | One call at detonation start. Duration 0.25, Intensity 40, Range 45, centred on the zone origin (not the caster). The shared shake module converts Intensity to magnitude x0.05 (so 2.0), roughness 9, fade-in 0.02 s, position influence 0.55, rotation influence 0.18 | One shake for the whole ripple rather than one per node: N overlapping shakes would sum to an unusable camera. Centred on the zone so players standing in it feel it and the caster 45+ studs away does not |

No FOV change, no colour correction, no flash, no lights, no Highlight. The brightness comes entirely from particle `Brightness` (5-25) with `LightEmission` 1. For a zone effect that can cover a wide area this is the right call: a full-screen flash would punish players who are not even in the zone `(inferred)`.

## 4. Mesh VFX

There is no visible mesh layer. The only "mesh" is the explosion's host part: a ForceField-material ball, size (0,0,0), Transparency 1.

- It is tweened to Size (18,18,18) and Transparency 1 over 0.35 s (Sine InOut, the generic tween helper's default). Because it starts and ends at Transparency 1 it never renders.
- It still does a job: the lightning helper reads the part's current average size 0.15 s later as its radius. Sine InOut at 0.15/0.35 is about 39% progress, so the radius is about 7 studs at that moment. The invisible part is a **radius clock**.
- This is a leftover from a version where the ball was visible (see the legacy templates in section 7). If you want a real shockwave shell, start Transparency at 0.6-0.9 instead of 1.

## 5. Particle stack

### 5a. The node orb (template `Effect`, alive from spawn until 0.1 s after its detonation)

These emitters are never fired by script. They carry `EmitCount` 0 or 1 but no `Enabled=false`, so they run on their default rate while the node exists `(inferred: the dump omits default-valued properties)`.

| Role | Texture | Count / rate | Lifetime | Size | Transparency | Colour / light | Other | Why |
|---|---|---|---|---|---|---|---|---|
| Soft glow body ("7") | tex 8079219224 (soft glow) | continuous | 0.31-1.53 | 4.1 -> 2.9 -> 0 | 1 -> 0.8 -> 0 (fades *in*) | #713a13, LE 1, Brightness 12 | Speed about 0, LockedToPart, TimeScale 0.75 | Dark colour x high Brightness gives a saturated ember without blowing out to white |
| Core ("3") | tex 7216856402 (hot core) | continuous | 0.46-0.61 | 2.7 -> 0.18, fast falloff | 1 -> 0 by 27% -> 1 | #903f1b, Brightness 6 | ZOffset -0.1 | Small hot centre under the glow; gives the orb a readable point |
| Flipbook flames ("BurstBlue" x3) | tex 91588250349621, 76967835186845, 120355652094420 (4x4 flipbooks, one-shot at 66 fps) | continuous | 0.48-0.96 | 0 -> 0.95-1.67 | 1 -> 0 at 18% -> 1 | #ff641d, Brightness 8 | ZOffset 2, RotSpeed +-10 | Three different sheets so no two orbs flicker alike. The name shows it was recoloured from a blue original |
| Flare | tex 917186750 (classic flare) | continuous | 0.5 | default | 0.67 -> 0.86 -> 1 | #ff6803, LE 1 | RotSpeed 25 | Cheap rotating halo; the only emitter the legacy node had |

### 5b. The explosion (template `Explode`, 33 emitters, one burst each, no delays)

Every emitter has `EmitDelay` 0 and `EmitDuration` 0: the whole stack lands in a single frame. Sequencing comes from lifetimes (0.03 s flashes under 0.5-1 s winds) and from the node-to-node stagger, not from per-emitter delays.

| Role | Emitters | Texture ids (sample) | EmitCount | Lifetime | Speed / drag | Size curve | Colour, LE, Brightness | Orientation | Why |
|---|---|---|---|---|---|---|---|---|---|
| Core flash | 3 "Texture" flipbooks + `flareFlash` + `flares1` | 113678477929743, 79833077393005, 136335577300415, 103225240796839, 17572267168 | 1-6 | 0.03-0.4 | 0 | 0 -> 2.9-5.3 (flipbooks), 0 -> 15-19 (flares) | #ff772b / white, LE 1, Brightness 2-8 | Facing camera / VelocityPerpendicular | The 0.03-0.04 s flares are 2-frame impact frames at 15-19 studs: the biggest thing on screen, gone before it can obscure anything |
| Glow | `flare1Glow`, `ImpactFast`, soft glow | 16746843422, 12402875536, 77024587778878 | 10 / 2 / 1 | 0.04-0.48 | 0 | 0 -> 7.9; 4.5 -> 0; constant 7.2 | #ff7010 -> #1d0708 -> black, Brightness 5-25 | LockedToPart | Colour ramps to near-black instead of fading alpha, so with LE below 1 it reads as cooling fire |
| Rays | `rays` | 18281681296 | 8 | 0.13-0.36 | 0, RotSpeed +-346 | 0 -> 16.8, Squash -3 -> 3 | same ramp, LE 0.7, Brightness 25 | VelocityPerpendicular, emits from Right face | Squash sweep makes each ray stretch through its life: cheap starburst |
| Wind crescents and swirls | 12 emitters (`wind`, `wind-1`, `wind1`, `flareWind*`, `flareType*`, `windDarkType1`, `flaresWind3`) | 10859315454, 18781673034, 83729294067012, 121827314644815, 109612635415162, 116298366082478, 95795309194039, 18781784628, 140686870635416, 99783496985585, 16638875175 | 1-3 each | 0.1-1.7, TimeScale 0.4-0.8 | 0-28, drag 3-11 | 0 -> 5-16 (+-30-50% envelope) | grey #393939 -> #090909 or white, LE 0.3-1, Brightness 0.1-2 | VelocityPerpendicular, spread 360, RotSpeed up to +-450 | Dark grey with LE 1 adds only a faint additive haze: it is the *shape* of the air moving, not more glow. Wide size envelopes stop the repeated explosions looking stamped |
| Rings | `ring`, `ring1` | 17077680210, 16477162837 (4x4 flipbooks) | 1 / 2 | 0.07-0.34 | 0 | 0 -> 4-6.7 | `ring` is #2885ff (blue), `ring1` white Brightness 5 | VelocityPerpendicular | The single blue ring is the complementary accent against orange. One cold element makes the warm ones look hotter |
| Ground-plane flares | `flaresB`, `Cre` x2, glow | 15422304881, 109474863702604, 135758579145574 | 2-3 | 0.03-0.89 | 0 | 0 -> 3.9-15 | white / orange | VelocityPerpendicular | Fill the silhouette between rays |
| Sparks | 2 small emitters + 2 "ZerphSpecy" | 10213978205 (spark dot), 16878181512 | 2-6 each | 0.23-0.93 | 12-35, drag 2.6, accel (0, -14.5, 0) on two | 0.8-1.0 -> 0 | #ff7345 / #ff922b, Brightness 8-12, ZOffset 2 | VelocityParallel on the streak pair | Gravity on half the sparks only: some fall, some float. One of the two parallel emitters has LE -0.5 so it draws as a dark streak for contrast |
| Fast debris spray ("Extra") | 2 | 14316341188; 84011486103950 (4x4) | 32 / 5 | 0.09-0.54; 0.09-0.17 | 13-118 with drag 12-21 | 1.9 -> 0.7 -> 0; 0 -> 2.4 | #eb7139, Brightness 15-20 | spread 75-120 from an attachment offset (0.18, -0.31, 0) | High speed x high drag = particles shoot out and stop within about 3-6 studs: a pop, not a fountain. The flipbook one carries `UseGroundColor` attributes |

Per-node particle total: about 120. With N = 20 nodes that is about 2,400 particles over a third of a second, mostly living under 0.5 s.

## 6. Beams, sound, scripting

### Beams

| Item | Values |
|---|---|
| Chain link | tex 12781800668 (fire streak), Width0 = Width1 = 2, TextureLength 0.5, FaceCamera, LightEmission 1, colour #ff6d0b |
| Fade-in | Uniform transparency 1 -> 0 over 11 frames, set by a stepped loop |
| Lightning | Procedural bolt module, not a Beam instance (below) |

Why FaceCamera: links run in random 3D directions between nodes; a flat beam would vanish edge-on. Width 2 against 4-stud orbs keeps the orbs dominant.

### Lightning flicker (35% of nodes, 0.15 s after the node's explosion)

Two temporary attachments are parented to Terrain at random points around the explosion and joined by a segmented bolt.

| Parameter | Value |
|---|---|
| Mode | 70%: endpoints offset along directions perpendicular to a random vector, radius 0.35-1.0 x R. 30%: fully random directions, radius 0.1-0.5 x R. R is the host part's average size at that moment (about 7 studs) |
| Segments | 30-55 |
| Colour | RGB (255, 109, 11) |
| Thickness | 0.1-0.2 |
| AnimationSpeed 8-16, Frequency 1.2-2.5, PulseLength 0.25-0.6, PulseSpeed 10-18, FadeLength 0.18-0.3 | |
| CurveSize0/1 | +-12 (70% mode) or +-28 (30% mode) |
| MinRadius / MaxRadius | 1 / 6 or 2 / 10 |
| Lifetime | 0.18-0.35 s; attachments removed at 0.4 s |

Why 35% and delayed 0.15 s: the arc is an after-crackle. If every node arced on the impact frame it would be hidden under the flash and cost N bolts; a third of them, late, reads as residual energy.

### Sound

| Sound | id | Trick |
|---|---|---|
| Link tick | 131209264 | PlaybackSpeed 10 turns an ordinary sample into a short high blip; played on every 3rd node only, so 20 nodes give 6-7 ticks, a rising rattle rather than a buzz |
| Explosion | 162271116 | PlaybackSpeed 2, Volume 1, played **once** on the caster's root, not per node |

One explosion sound for N visual explosions is deliberate: N copies in under 0.4 s would phase and clip.

### Scripting technique

1. **Chain building with a moving "previous" pointer.** Each clone's beam gets Attachment1 = its own attachment and Attachment0 = the previous node's attachment; the first uses a hand attachment. One node per frame makes the chain draw itself outward from the hand.
2. **Cancel token.** A status-folder `ChildAdded` connection flips a boolean, destroys everything tracked in an array and blocks the delayed detonation. The spawn loop checks the boolean each iteration.
3. **Stagger by tiny random waits.** `rand(0.005, 0.025)` is below one frame, so each wait resolves to the next heartbeat: one explosion per frame, in order.
4. **Staged tween as a data source** (the radius clock, section 4).

Fresh generic sketch of the chain-and-detonate pattern:

```lua
local RunService = game:GetService("RunService")

type ChainConfig = {
	origin: CFrame, count: number, width: number, depth: number,
	anchor: Attachment, nodeTemplate: BasePart, fuse: number,
}

local function buildChain(cfg: ChainConfig, isCancelled: () -> boolean): { BasePart }
	local nodes, previous = {}, cfg.anchor
	local rng = Random.new()
	for _ = 1, cfg.count do
		if isCancelled() then break end
		local node = cfg.nodeTemplate:Clone()
		node.CFrame = cfg.origin * CFrame.new(
			rng:NextNumber(-cfg.width / 2, cfg.width / 2),
			rng:NextNumber(-2.75, 10),
			rng:NextNumber(-cfg.depth, -3))
		local link = node:FindFirstChildOfClass("Beam") :: Beam
		link.Attachment0, link.Attachment1 = previous, node:FindFirstChildOfClass("Attachment")
		node.Parent = workspace.Debris
		previous = link.Attachment1
		table.insert(nodes, node)
		RunService.Heartbeat:Wait() -- one node per frame: the chain draws itself
	end
	return nodes
end

local function detonate(nodes: { BasePart }, burst: (Vector3) -> ())
	for _, node in nodes do
		burst(node.Position)
		task.delay(0.1, node.Destroy, node) -- orb overlaps its own flash for 0.1 s
		RunService.Heartbeat:Wait()         -- ripple, never all on one frame
	end
end
```

## 7. Why it works, what to steal

1. **Telegraph and payoff use the same positions.** The orbs you watched appear are exactly where the explosions happen, in the same order. Store the node list and iterate it again.
2. **Ripple, do not stack.** One explosion per frame turns N identical bursts into a travelling wave and spreads the particle spike over N frames.
3. **One shake, one sound, N visuals.** Shake 0.25 s / 40 / range 45 and a single pitched-up sample cover the whole detonation.
4. **Put the impact frame in the particles.** 15-19 stud flares living 0.03-0.04 s, with 0.3-1.7 s winds underneath. No delays needed inside the burst.
5. **High speed with high drag** (speed up to 118, drag 12-27) for sparks that pop and stop inside the hit radius.
6. **Ramp colour to black instead of only fading alpha** (#ff7010 -> #1d0708 -> #000000) for fire that cools.
7. **One complementary accent** (a single blue ring in an orange stack).
8. **Keep the orb for 0.1 s after its explosion starts** so there is no empty frame between telegraph and burst.
9. **Random after-effects at partial probability** (35% lightning at +0.15 s) give variation for a fraction of the cost.
10. **Three flipbook variants per orb** so repeated instances do not sync.

### Old versus new (both are in the module)

| | Legacy (`Effect[old]`, `Explode[unoptimized]`) | Current (`Effect`, `Explode`) |
|---|---|---|
| Node | 1 flare emitter | flare + glow body + core + 3 flipbook flames |
| Link beam | tex 446111271, width 5, default texture length | tex 12781800668, width 2, TextureLength 0.5 |
| Explosion emitters | 54 | 33 (39% fewer) |
| Removed | `star` group: 6 spinning 4-point stars at Brightness 25-150, RotSpeed 400-980, size up to 21.7; a `Flash`/`Black`/`Shock` group with LightEmission down to -50 and speeds of 92-161; 10 of the 29 wind layers | |

The direction of travel: thinner beam, richer orb, cheaper explosion. The dropped star group was the most expensive overdraw (20+ stud quads at Brightness 150) on an effect that fires N times; the wind layers that survived carry the shape. When a burst is instanced many times, cut the big bright quads first.

### Flaws and anti-patterns

- The "close the loop" line re-points the last beam's Attachment0 from node N-1 to node 1. That removes the N-1 -> N link instead of adding a closing link. A closing link needs its own beam.
- If the chain is cancelled mid-build, the same line indexes a node that was never created and errors inside the coroutine.
- The explosion host part is tweened to Transparency 1 from Transparency 1: dead visual work kept only for its side effect on lightning radius.
- Node orbs rely on default-enabled emitters; cleanup of a cancelled chain destroys parts with live particles (they vanish instantly rather than fading).
- The emitter named "BurstBlue" is orange and one ring is still blue: recolour leftovers. Rename on recolour.
- Per-frame `Instance.new`/Clone of N nodes with 6 emitters each, no pooling. Fine at N of 20; a pooled set would be needed for N of 100.

## Gaps

- `PointsNum`, `XSize`, `ZSize` come from the server; typical values are not in the extract, so total length is given as a function of N.
- Whether node emitters are enabled and their `Rate` is inferred from omitted defaults.
- The bolt module's rendering internals (part-based segments) were not studied beyond its parameter list.
