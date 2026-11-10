# DefaultBladeSnap

## 1. What the player sees
The caster takes two dust-kicking steps, then a blue hit-spark cracks 2.4 studs in front of them and the blade
locks in place for 1.5 s, grinding out a fountain of orange-red sparks, slash glints and smoke while long curved
grey wind beams whip around it. Then the blade snaps: a blue-white explosion with stacked wind shells, a 46 stud
ground ring, electric arcs, a blue screen flash, a black-and-white contrast frame and the hardest shake in this
batch.

Category: **slash / grab finisher (wind-up, sustained clash, burst)**. 98 script lines, 394 instances, about 196
emitters, 13 mesh layers, 10 beams, 3 lights, 3 sounds. Two of its three stages are fired through the newer
curve-driven emitter system (called "the curve emitter" below) instead of the plain emit helper.

## 2. Timeline
All waits are hardcoded (no speed param). Anchor A = caster root CFrame * (0, 0, -2.4) (2.4 studs ahead).

| t (s) | what fires | values |
|---|---|---|
| 0 | Step dust 1 | footstep plate under the root: 13 particles (smoke 3+3, haze 4, pebbles 3) |
| 0.267 | Step dust 2 | second plate, same mix, 9 pebbles |
| 1.217 | **First impact** at A | blue hit spark: about 45 emitters, single frame (5a); sound `snd 8591143313` (default volume) at the root |
| 1.333 | **Clash stage** at A, through the curve emitter | sword-contact sparks stream for 0.34-1.35 s; 4 spinning curved beams (1.4 s); 4 side wind beams (1.1 s, width 0 -> 5); delayed shockwave mesh train (EmitDelay 0.15, 3 per emit, rate 5 for 1 s); ring mesh at EmitDelay 0.6 for 0.44 s |
| 1.333 | Sound | bass hit `snd 1837829231`, vol 1, with reverb (decay 0.2, density 0.2, dry -3 dB) |
| 1.333 | Rumble shake | intensity 15, 1.0 s, range 45 |
| 2.833 | **Snap / explosion** at A, through the curve emitter | 8 mesh layers (0.1-1.35 s), about 90 emitters, lightning arcs |
| 2.833 | Sound | break `snd 6339560679`, vol 1, at the root |
| 2.833 | Big shake | intensity 100, 0.4 s, range 100 |
| 2.833 | Screen flash (camera within 100 studs) | blue (34, 152, 225), 50 percent opaque, in 0.2 / hold 0.05 / out 0.2 s |
| 2.833 | Contrast flash (same gate) | contrast 2, saturation -1, brightness 0.1 over 0.1 s, back from 0.05 s, removed 0.25 s |
| 2.833 | Clash light off | every PointLight in the sword-contact part: Brightness and Range -> 0 over 0.35 s |
| ~3.2 | Wind beams finish | 1.1-1.4 s after 1.333 |
| ~4.2 | Explosion residue gone | longest meshes 1.35 s, smoke and bits up to 2-3 s |
| 4.217 / 6.833 / 7.333 | Cleanup | first impact, explosion and clash models destroyed (3, 4, 6 s after spawn) |

Total: about **4.3 s** of visible effect (1.2 s approach, 1.6 s clash, 1.4 s explosion tail).

## 3. Camera, screen and lighting
- **Shake 15 for 1.0 s** during the clash. Low intensity (magnitude 0.75) but long: the grinding feel of two blades
  pressing. Range 45.
- **Shake 100 for 0.4 s** on the snap, range 100 studs. 100 is the top of this game's scale (light hits 15,
  heavy 45-60). The clash keeps the camera at 15 for a full second first, so the 6.7x jump reads as release of
  stored tension.
- **Screen flash**: 50 percent blue for 0.45 s total (0.2 in, 0.05 hold, 0.2 out). Much longer and stronger than
  the 0.035 s flash of a regular ground hit; here it marks the end of a cinematic beat rather than one impact frame.
  It is distance-gated (100 studs from the caster) so far-away players are not flashed.
- **Contrast flash** on the same frame: about 0.15 s of desaturated high contrast, an impact-frame look.
- **Lights**: the contact point has an orange PointLight (`#ff531e`, Brightness 5) through the clash, tweened out
  over 0.35 s exactly when the blade breaks, so the warm light dies as the cold blue explosion takes over. The
  explosion has its own blue PointLight (`#0055ff`, Brightness 4, Range 16). The first-impact part has a default
  white PointLight.
- **Colour story**: blue spark on contact, orange-red heat during the clash, blue on the snap. Temperature change
  tells the player the state changed even without watching the blade (inferred).

## 4. Mesh VFX
The clash and explosion meshes are curve-emitter layers: Start/End part pairs plus attributes. Effective life is the
`EffectDuration` attribute; size, CFrame, transparency and decal colour follow stored curves (binary, not readable
from the extract). Sizes below are the part sizes (SpecialMesh scale in brackets where it carries the shape);
offsets are relative to anchor A.

### Clash stage
| layer | mesh / texture | start -> end | life, delay | why |
|---|---|---|---|---|
| Ring "Model" | mesh 8501563708 (ring), decal tex 87310425513534 at extreme HDR white | 3.4 x 0.8 x 0.8 [0.54, 0.1, 0.1] edge-on, 1.7 studs above the ground -> 1.1 x 5.4 x 5.4 [0.17, 0.65, 0.65], dropped 4 studs and yawed 137 deg | 0.44 s, delay 0.6, Sine Out, decal 0.9 -> 1 | a thin edge-on ring opening to face the camera reads as a pulse of pressure halfway through the clash |
| Shockwave train | mesh 84247499246332, flipbook decal tex 91371025265797, yellow `#fff921` -> orange `#ff7d10` | scale 0 -> -5.9 uniform, moving 2.5 studs up-back, random yaw 0-360 | 0.1 s each, delay 0.15, 3 per emit, rate 5 for 1 s (about 15 total) | repeated small bursts at the contact point = continuous grinding impacts |

### Explosion
| layer | mesh / texture | start size -> end size | motion | life | why |
|---|---|---|---|---|---|
| RingMesh | mesh 7472640445 (Neon, double-sided) | 1.8 x 9.2 x 1.8 -> 46.1 x 0.9 x 46.1 | none, offset 7 up | 0.1 s, then lifetime 0.25 | a column that flattens into a 46 stud disc in one tenth of a second: the ground shock |
| SwirlHitFinal | mesh 7183193418 (Neon) | 11.2 x 5.2 x 11.2 -> 9.7 x 16.5 x 9.7 | drops 12 studs, yaws 175 deg | 0.1 s (lifetime 1.12) | a swirl that stretches downward: energy driven into the ground |
| WindMeshFinal | mesh 8501563708, decal tex 116988455101018 `#dedede` | scale [0.9, 0.12, 0.12] -> [0.016, 0.65, 0.65] | drops 6.4, rolls about 108 deg | 0.1 s (lifetime 1.4) | edge-on ring flipping flat |
| WindDecal2 | mesh 8501563708, decal tex 111412742399906 | 16.2 x 4.5 x 4.5 -> 7.1 x 27.8 x 27.8 | drops 5, yaws 120 deg | 0.25 s | second, larger ring flip |
| WindS | mesh 7628060784 (tunnel), decal tex 123411397238768 | 0 x 25.4 x 0 (a vertical line) -> 16 x 10.6 x 16 | drops 10.8, yaws 175 deg | 0.24 s, start transparency 0.85 | a pillar collapsing outward |
| wind3 | mesh 79805169658691, decal tex 109567425736652 | 11.1 x 2.4 x 2.4 -> 10.7 x 30.1 x 33.3 | yaws 111 deg | 1.0 s, Quint Out | slow, wide wind sheet that lingers |
| Wind | mesh 7722530552, decal tex 108886089477305 | 12.9 x 15.3 x 12.9 -> 19.2 x 12.2 x 19.2 | rises 1.7, yaws 175 deg | 1.25-1.35 s, decal starts 0.4 | the long swirling body |
| WindMesh22 (x2) | mesh 17700114556, decal tex 10423614733 | about 19 x 30-41 x 19 -> 26-29 x 10-11 x 28-31 | drops 3-7, yaws 93 deg | 0.2 s and 1.02 s, decal starts 0.7-0.8 | a fast and a slow copy of the same dome: snap then settle |
| Ring1 | mesh 84070513778170 (Neon `#c8c8c8`) | 4.2 x 2.4 x 4.2 -> 24.2 x 0.5 x 24.2 | drops 13.5 | 0.5 s, Cubic Out | the slower ground ring after RingMesh |

Why the explosion meshes work: nearly every layer **flattens while it grows** (tall/narrow -> wide/short) and
**drops** 5-13 studs, so the whole stack reads as force slamming down and spreading along the floor. Lives are
bimodal: 0.1-0.25 s for the impact (5 layers) and 1.0-1.35 s for the wind that remains (4 layers). Paired copies
with the same shape and different durations (WindMesh22 0.2 / 1.02 s) give a crisp edge plus a soft echo for the
cost of one extra mesh. Yaw sweeps of 93-175 degrees on almost every layer make it read as a vortex, consistent
with a "wind" blade.

## 5. Particle stack
Counts are burst EmitCounts; "stream" means EmitDuration > 0 (the emitter is also enabled for that long at its
Rate).

### 5a. First impact (single frame, 1.217 s)
| role | n | textures | count | lifetime | size | look |
|---|---|---|---|---|---|---|
| Core flash | 4 | tex 122116965488196, 99112674085090, 94904604488550, Flash | 1-3 | 0.025-0.26 (core 0.058-0.116) | 0 -> 7-12 | blue `#3a7fff` / `#226fff`, Brightness 15-45, ZOffset 2-3; one squashes +-3 for a stretched star |
| Star glint | 1 | Star134 | 3 | 0.025 | 9 -> 0 | orange -> deep red, Brightness 10 |
| Shock rings | about 20 | many ring textures | 1-5 | 0.05-0.7, a few to 1.7 | 0 -> 4-17.6 | flat, white / grey `#747474` / black triplets, transparency floors 0.35-0.87 |
| Wind puffs | 2 | Wind1, Wind3 (4x4) | 3, 5 | 0.7-2.1 | 0 -> 10-14 | cream, drag 4.6 |
| Dust | 2 | Dust1, Dust2 | 13, 13 | 0.78-1.29 | 3-4.5 | cream `#ffedd4`, speed 4-31, spread 25-180, slight fall |
| Embers | 3 | white, Spec, Spec26 | 10 (streamed 0.3 s), 3, 2 | 0.03-1.4 | peak 1-2.3 | `#ff2f0a` at Brightness 43-155, fall -20 to -49 |

### 5b. Clash (from 1.333)
| role | n | stream time | lifetime | size | look / motion |
|---|---|---|---|---|---|
| Spark fountain ("sparks" attachment) | 10 | 0.6-1.23 s | 0.015-0.35 | peak 0.13-10 | `#ae3d17`-`#ff6139`, Brightness 15; speed 32-403; one with -11 682 gravity (falls instantly, a hard streak), two with +-1079 sideways acceleration to curl left and right |
| Slash glints | 7 (Slashes, Slash1, Slash2, IFs, IF1, Ink2, zagaga) | 0.34-1.3 s, with EmitDelays 0.03-0.16 | 0.008-0.075 | 0.5-7.5 | orange `#ff4213`-`#ff7f43`, Brightness 10-35, flipbook 4x4: one-to-three-frame flicker |
| Contact flare | 3 (horizontal x2, Star134, Impact183/156) | 1-1.25 s | 0.013-0.05 | 7-10 | yellow -> dark red, squash +-1.9 (anamorphic streak) |
| Pressure rings | 9 | 1.1-1.2 s | 0.05-0.35 | 0 -> 8-17 | grey `#5b5b5b`/`#a7a7a7`, flat |
| Ground smoke | 6 | 1.1 s | 0.14-0.8 | 0 -> 4-8.5 | `#5b5b5b`, LE 0.3, speed up to 178, gravity -60 to -279 |
| Wind sheets | 2 | 1.25 s | 0.17-0.53 | 0 -> 21-26 | `#2d2d2d`, Brightness 0.78 |
| Hot dust | 1 | 1.0 s | 0.24-1.19 | 0.4 -> 2.9 | `#e14212` -> `#e16817`, Brightness 25, 15 burst |
| Step-back plate | 9 | 0.35-1.0 s | 0.01-1.34 | 1-8.8 | under the caster: black speed lines (speed 125, squash 3), red shock with LE -7, grey smoke; sells the caster digging in |
| Side smoke (two beam plates) | 2 | 0.9 s | 0.06-0.38 | 2.8 -> 7 | grey, speed 22-308 with drag 42 (a fast puff that stops dead) |

### 5c. Explosion (2.833)
| role | n | key values |
|---|---|---|
| Core flashes | about 10 | 0.025-0.3 s, 6-48 studs, blue `#469fff`/`#479aff` Brightness 10, orange `#ff490c` Brightness 15 at EmitDelay 0.024-0.045 (two-beat flash), one black 48 stud ring for 0.095 s, one black LE -10 disc at ZOffset 9 |
| Blue streak spray | 9 | speed 16-626 with drag 19-43 (fast and stops), 0.05-0.64 s, Brightness 4-11, LE down to -11 on some for dark streaks |
| Orange line sparks | 9 (LineSpecs, specs1, C1, Imps) | 6-15 each, squash -8 (needle-thin), speed 9-167, accelerations of +-94 to +-300 on paired copies so the sparks fan into symmetric arcs |
| Electric | 6 (Lightning, Stones x2, ElecB, IFs, RAura) | streams of 0.12-0.8 s, 0.016-0.15 s lifetimes, 4x4 flipbooks, blue `#4791ff`, Brightness 15-25 |
| Wind rings | 12 | 0.04-0.56 s, 0 -> 19-45 studs, blue `#5381cf` and greys, flat; two "gradient" discs 3.4 -> 45.5 on the ground |
| Wind / smoke trails | 3 (Wind3, Wind_Bottom, Smoke) | 6 / 3 / 2, 0.55-2.5 s, 0 -> 11-18 |
| Debris | 3 | blue bits (5, 2-3 s, upward 5), forward sparks (16, 0.4-1 s, LE 10), Color burst (15, 0.3-0.9 s) |
| Lightning arcs | 1 curve-emitter lightning object | 3 bolts per emit, 0.067-0.1 s each, `#7d99ff`, between two points about 23 studs either side, plus a blue highlight outline at 0.95 transparency |

### Patterns worth copying
- Lifetimes under 0.06 s with 4x4 flipbooks and streams at Rate 15-70 make **flicker**, the read of metal-on-metal
  contact. A sustained clash needs flicker, not a long-lived sprite.
- Paired emitters with mirrored accelerations (+X/-X, +Z/-Z, about 94-1079 studs/s^2) give symmetric spark curls.
- Negative LightEmission (-1 to -15) with high Brightness: dark, saturated rings and streaks that cut through the
  additive white.

## 6. Beams, sound, scripting

### Beams
| set | count | texture | widths | curve | transparency | life | why |
|---|---|---|---|---|---|---|---|
| Spinning arcs (Beams6) | 4, one per 90 deg yaw copy | tex 130902577312035 | 3.4 -> 27.3 along the beam | CurveSize0 14.7, 125 segments | 1 at both ends, 0.57 at the middle | 1.4 s; the group spins for 1.35 s; end attachments animate 1.0-1.5 s (Sine InOut / Cubic Out) to points about 40-50 studs away | four huge curved wind blades sweeping around the contact point; very faint (Brightness 0.1, LE 1) so they read as moving air, not light |
| Side wind (beamleft / beamright) | 4 | same | 0 -> 5 at both ends | CurveSize +-2.4, 7 segments | 0.58 at best | 1.1 s, TextureSpeed 7 | short curls on both sides of the caster |

The beams are configured, not scripted: width, speed and transparency ramps are attributes; attachment motion
comes from CFrameValue children with tween info folders.

### Sound
Three layers, each on a different stage: a light metallic hit for the first contact, a bass hit with a short reverb
tail (0.2 s decay) for the clash so it feels like it resonates, and the break for the snap. Sounds play at the
caster's root, not at the blade.

### Scripting technique
- **Params**: `Character` and `Target` (the target only gates the effect; nothing is positioned on it).
- **Staged models**: four templates (steps, first impact, clash, explosion) cloned at fixed times, each pivoted to
  the same anchor. Each has its own cleanup time (3, 3, 6, 4 s).
- **Two emit back-ends**: the steps and first impact use the plain emit helper; clash and explosion pass a flag
  that routes them to the curve emitter, which also drives meshes, beams, spins and lightning from attributes.
- **Distance gate for screen effects** computed inline (camera to caster under 100 studs).
- **Light hand-off**: on the snap, any PointLight under the clash's contact part is tweened out, so lights of a
  previous stage never overlap the next one.

```lua
--!strict
-- Staged ability effect: each stage is a template + delay + its own cleanup.
type Stage = { template: Model, at: number, life: number, offset: CFrame, onFire: ((Model) -> ())? }

local function runStages(root: BasePart, stages: { Stage }, emit: (Instance) -> ())
	local t0 = os.clock()
	for _, stage in stages do
		local waitFor = stage.at - (os.clock() - t0)
		if waitFor > 0 then task.wait(waitFor) end
		if not root.Parent then return end -- caster gone: stop the sequence

		local model = stage.template:Clone()
		model:PivotTo(root.CFrame * stage.offset)
		model.Parent = workspace.Debris
		emit(model)
		if stage.onFire then stage.onFire(model) end
		task.delay(stage.life, model.Destroy, model)
	end
end

-- usage sketch
-- runStages(root, {
--   { template = Steps,   at = 0,     life = 3, offset = CFrame.identity },
--   { template = Contact, at = 1.217, life = 3, offset = CFrame.new(0, 0, -2.4) },
--   { template = Clash,   at = 1.333, life = 6, offset = CFrame.new(0, 0, -2.4), onFire = startRumble },
--   { template = Snap,    at = 2.833, life = 4, offset = CFrame.new(0, 0, -2.4), onFire = bigShakeAndFlash },
-- }, emitAll)
```

## 7. Why it works / what to steal
- **Three-act structure**: contact (1 frame) -> sustained clash (1.5 s) -> release. Tension is built by the long low
  shake and flickering sparks, then paid off by the 100-intensity shake and flash.
- **Colour temperature shift** (blue, orange, blue) marks each act.
- **Explosion meshes flatten and drop** so force goes into the ground.
- **Fast/slow mesh pairs** and bimodal lives (0.1-0.25 s vs 1-1.35 s).
- **Flicker sparks** (lifetimes under 0.06 s, streamed) for a grinding contact.
- **Gated full-screen flash** and a light hand-off between stages.

Flaws:
- Hardcoded waits (0.267, 0.95, 0.116, 1.5) with no speed scaling and no cancellation check: if the move is
  interrupted, the snap still plays 2.8 s later.
- `Target` is required but unused for placement; the clash happens at a fixed 2.4 studs even if the target is
  elsewhere.
- Sounds are placed at the root instead of the contact point.
- 196 emitters for one move, many duplicated (identical ring emitters copied between stages).
- The first impact's light is a default PointLight and is never faded.

## Rules
1. Structure big finishers as contact -> hold -> release, with the hold at low shake (about 15, 1 s) and the release
   at 4-7x that (here 100, 0.4 s).
2. Change colour temperature between acts.
3. For grinding contact, stream sparks with lifetimes of 0.01-0.06 s and 4x4 flipbooks at Rate 15-70.
4. Release meshes should flatten (height shrinks, width grows 2-25x) and drop 5-13 studs within 0.1-0.25 s; add a
   1-1.35 s wind layer for the tail.
5. Duplicate a mesh layer with a short and a long duration for a crisp edge plus an echo.
6. Gate screen flashes by distance (100 studs here); keep cinematic flashes at 0.4-0.5 s and 50 percent at most.
7. Fade the previous stage's lights (0.35 s) on the frame the next stage starts.
8. Mirror spark accelerations in pairs for symmetric curls.
9. Give each stage its own cleanup time sized to its longest particle.

## Anti-patterns seen
- Fixed waits without speed scaling or cancellation on a multi-second sequence.
- Required params that are not used.
- Sounds anchored away from the visual source.
- Large numbers of copy-pasted emitters across stages.

## Gaps
- The curve emitter stores size, CFrame, transparency and colour curves as binary attributes; their shapes are not
  readable from the extract, so mesh easing for the clash and explosion layers is given only where a tween
  attribute is also present. `EffectDuration` is assumed to be the mesh life.
- How the curve emitter treats the lightning object, the blue PointLights and the CFrameValue animations was not
  read in full.
- Texture and mesh appearance is inferred from names, sizes and motion.
