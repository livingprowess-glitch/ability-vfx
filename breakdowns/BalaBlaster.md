# BalaBlaster

## 1. What the player sees
Both forearms smoulder with a small tinted mist for about 0.6 s, then a 20-45 stud wide energy burst detonates 7.4 studs
in front of the caster in the caster's energy colour, with a forward dust kick at the feet. Category: **charge-up into a
point-blank blast (short-range AoE / muzzle explosion)**, 111 emitters, one light, no meshes, no beams.

Fire params: `character`, `speed` (animation speed multiplier; divides the wind-up wait), `reiColor` (Color3 used to
tint everything).

## 2. Timeline
`s` = the `speed` param. All times are seconds after Fire.

| t | what fires | values |
|---|---|---|
| 0 | Charge mist attachment cloned onto each arm (2 clones) | emitter `Miasma` already Enabled, Rate 100, colour set to flat `reiColor`; attachment offset (0,-1,0) = the hand end of the arm |
| 0 | Sound `Fire` on root part | snd 5523896413, volume 2.6 |
| 0.603/s | Charge mist `Enabled=false` (scheduled per clone) | last particles die 0.4 s later |
| 0.603/s | **Gate**: continue only if the character still has the status `MoveActive` | cancels the blast if the move was interrupted |
| 0.603/s | `ExplodeEffect` part cloned to root CFrame * (0,0,-7.4), parented to the debris folder | all emitters recoloured, then one EmitParticles call (every emitter has EmitDelay 0 or none: a single-frame burst) |
| 0.603/s | Sound `Explode` on the blast part | snd 633129949, volume 1 |
| 0.603/s | PointLight Brightness 5 -> 0 | 0.5 s, Sine Out; Range 32 stays |
| 0.603/s | Screen shake at the blast position | duration 0.25, intensity 50, only for players within 90 studs |
| 0.603/s | Foot dust part welded to the root | Emit(10) + 0.2 s of Rate 200 stream (about 40 more) |
| 0.803/s-ish (+0.2) | Foot dust `Enabled=false` | |
| 3.0 | Charge attachments destroyed | |
| 0.603/s + 3 | Blast part destroyed | clips anything living past 3 s (only the floor scorch, life 3, and one wind ring, life up to 3.16) |
| 0.603/s + 4 | Dust part destroyed | |

Total: 0.6 s wind-up + roughly 2 s of readable blast + 1 s of fading residue. At speed 1 everything is gone by 4.6 s.

Why 0.603: it is an animation keyframe time (the frame the arms thrust). Dividing by `speed` keeps the blast on that
keyframe when the animation is sped up by buffs. The same wait is used twice (mist stop and blast) so the charge mist
visibly cuts at the moment of release: the charge "is spent".

## 3. Camera, screen and lighting
- **Shake**: one call, duration 0.25 s, intensity 50, range 90 studs. In this batch 50 is the "heavy hit" value (the
  final 360 slash uses 50, a ground slam 30-40, a wind-up 15). 0.25 s is the house duration: long enough to feel, short
  enough not to blur the following frames. Range 90 is about 3x the blast radius so bystanders feel it too.
- **PointLight**: Range 32, Brightness 5, colour set to `reiColor`, tweened to 0 over 0.5 s Sine Out. It is at full
  brightness on the first frame (no fade-in): the light is the impact frame for the environment, and the 0.5 s tail
  matches the life of the bright core particles (0.1-0.77 s) so the floor stops glowing when the flash is gone.
  Only Brightness is tweened; Range stays 32 so the lit area does not shrink (a shrinking range reads as a pulsing
  lamp, a dimming one reads as an explosion cooling) (inferred).
- No FOV, blur, colour correction or highlight.

## 4. Mesh VFX
None. Every ring, shock and wind shape is a flat particle (`VelocityPerpendicular` with speed near 0).

## 5. Particle stack
Blast part: 4x1x2 invisible part, attachments mostly 1.5-3.3 studs **below** the part centre, so the burst sits near the
ground even though the part is at chest height (the root's height). EmitCounts in this pack are fractions (0.7, 1.4,
2.1, 2.8, 3.5 ... multiples of 0.7; some carry `BaseEmitCount`/`BaseRate` attributes): the pack was scaled down to 70%
density by a tool after authoring. See Gaps for what a 0.7 count does.

Everything is authored green (#177837 dark green, #2aff8a / #33ff6d bright green) and replaced at runtime by a flat
`reiColor` sequence. The authored colours below tell you the intended value structure (dark saturated base colour +
very high Brightness, see "why").

### 5.1 Core flash (the impact frame), life 0.04-0.2 s
| emitter | tex | N | life | size (start > peak > end) | look |
|---|---|---|---|---|---|
| `Flash` | 10556525755 | 0.7 | 0.1 | 26 > 0 linear | LE 1, Brightness 10, ZOffset -2, squash 1.05 > -3, locked to part |
| `Flash1` | 9710916533 | 2.1 | 0.042-0.085 | 0 > 26.4 at 15% > 0 | LE 1, Brightness 10, ZOffset -2 |
| `flash` (www) | 13853120945 | 0.7 | 0.15 | 17 > 4.7 > 0.36 | LE -1, Brightness 25 |
| unnamed spinner | 88294356550483 | 0.7 | 0.06 | 28.5 > 0 | LE -5, Brightness 25, RotSpeed -1500 deg/s, ZOffset 4 |
| muzzle flash | 12363833757 | 0.7 | 0.085 | 0 > 11.5 at 6% > 0 | VelocityParallel, speed 23, drag 20, squash spike to 1.7 |
| `smack` x3 | 18140248952, 13801373992 | 1.4-2.1 | 0.1-0.2 | 47.6 > 0.9 (the 2x2 one), 0 > 21-26 | ground-flat (VelocityPerpendicular) impact discs |
| `impac2` x3 | 16892268625, 16892228336 | 1.4-2.1 | 0.1-0.15 | 38 > 1.7 and 0 > 19 | ZOffset 3-5, flat discs, one shrinking and one growing |

Why: a 26-47 stud sprite that exists for 3-9 frames is the single brightest, largest thing in the effect. It is what
sells the hit; everything after it is decay. Two opposite motions are layered (one disc collapsing 38 > 1.7 while
another grows 0 > 19) so the eye reads both "implosion flash" and "expanding shock" in the same 0.15 s. ZOffset -2
pushes the big flashes behind the body sprites so they act as a backlight instead of whiting out the detail.

### 5.2 Fire / energy body, life 0.3-2 s
| emitter | tex (4x4 one-shot flipbook unless noted) | N | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| `fire0`, `fire2` | 78984271102038, 133878014409173 | 1.4 | 0.54-1.2 | 97-161 / 15 | 0 > 22.6 | colour bright > dark (#33ff6d > #184b2f), TimeScale 0.8 / 0.65 |
| `fire3`, `fire5`, `fire6` | 92090023424124, 118581536253593, 121870028648303 | 1.4 | 0.54-1.4 | 32-135 / 6 | 0 > 14.8-21.9 | Front emission, spread 360, TimeScale 0.5-0.65 |
| `fire1` | 13743820968 | 1.4 (+2.8 in `explosion`) | 1 | 0 | 0 > 42 (and 0 > 33.6) | VelocityParallel, rot -90, transparency starts 0.907: a huge faint column |
| `Fire24` | 13712000835 (8x8) | 7 | 0.6-2.1 | 14-33 / 1.7, accel +0.57 | 0 > 24.6 | the long-lived rolling fireball |
| `Fire3` | 11841348746 | 6.3 | 0.28-0.98 | 74-108 / 5 | 0 > 9.6 | fast small licks, ZOffset 2.76 |
| `p1` (first) | 16867490141 | 12.6 | 1.3-2.9 | 14-31 / 1.9, accel +4.3 | 0 > 12.9 | constant transparency 0.79, shape in-and-out: lingering haze |
| `flame`, `flames` x4 | 11858203067, 16847138652, 16850891267, 16860267787 | 0.7-3.5 | 0.2-0.76 | 2-56 / 2-7 | 0 > 5-9.5 | Brightness 16-25, LE about -0.1, TimeScale 0.76 |

Why: high start speed with high drag (97-161 studs/s with drag 15; 32-135 with drag 6) makes the fire jump out to full
radius in the first 2-3 frames and then hang. That is the explosion motion curve: instant expansion, slow settle. Size
curves all grow 0 > max over the whole life with transparency rising to 1 so each puff expands while it thins: volume
without a hard edge. TimeScale 0.5-0.8 slows the flipbook and motion of the big layers relative to the sparks so the
mass feels heavy.

Why the dark colour with Brightness 15-25: the base colour is a dark, saturated tone and Brightness multiplies it into
bloom. A dark hue times a big multiplier keeps saturation in the glow; a light hue times the same multiplier clips to
white. LightEmission is often negative (-0.1 to -2) on these, which keeps them alpha-blended (they occlude instead of
adding) so the core does not wash out when 30 sprites overlap.

### 5.3 Shock rings and wind (ground-flat), life 0.2-3.2 s
- `shockwave1-9`, `shockwave0`, `shockwave33`: 11 emitters, N 0.7-2.8, speed about 0.002 (stationary),
  VelocityPerpendicular, size 0 > 20-28 linear, transparency starting 0.8-0.9 > 1, life 0.18-0.75, LE 1,
  Brightness 0.1-3, squash 0 > 0.21 on three of them. Textures: 76134858400570, 91805742607453, 89499126269426,
  128859179370323, 89987616093488, 91485173614603, 106324357388744, 138889574626806, 119175605555395 (black, LE 0.3,
  size 14 > 24.7), 16353111554.
- 6 `wind` emitters under the same attachment: size up to 24-44 studs, life 0.3-3.2, transparency start 0.37-0.83,
  no light emission on half of them (grey air), ZOffset 0.5-0.8. Tex 95752524558827, 74406026456360, 85563186076856,
  95143770508905, 94660750010418, 111453160791180.
- `wind` attachment group: 14 emitters (`goodwindflip` x6, `Top`, `Wind29`, `Wind44`, `WindCre`, `Windy Crescent`,
  `cartoonysmoke1`, `circleshockwaveyy`, `winddflip34`), all N 0.7, life 0.4-1.32, drag 5, size 0 > 27, transparency
  1 > 0.73-0.92 at 3-8% > 1, colour grey #848484, half with Brightness 0 (dark) and half with LE 1 (light). Tex
  98612397494241, 116835503729996, 107694353577834, 13280227271, 109474863702604, 79454007816524, 108230275425176,
  15011468690, 98926735681695, 140717343980870.

Why: the rings start nearly transparent (0.8-0.9). Ten faint rings with different textures, random 0-360 rotation and
lifetimes from 0.18 to 3.2 s stack into one soft, non-repeating shock that keeps expanding after the flash is gone.
One ring at transparency 0 would read as a decal. Pairing a dark (Brightness 0) and a light (LE 1) copy of the same
wind texture gives the swirl contrast against both bright and dark floors.

### 5.4 Smoke and dust, life 0.4-2.2 s
| emitter | tex | N | life | speed / drag | size | colour, look |
|---|---|---|---|---|---|---|
| `Dust`, `Dust2` | 16871608254, 14945509165 | 2.1 | 0.6-2.2 | 30-121 / 6-7 | 0 > 10.8-13.2 | grey #7c7c7c / #a1a1a1, LightInfluence 0.015, locked |
| `smoke` (ring) | 13464599286 | 10.5 | 0.4-0.8 | 64 / 3.8 | 1 > 10.8 | #737274, LE 0.1, LightInfluence 0.75, transparency min 0.825 |
| `smoke` (Center) | 17789739351 | 11.34 | 0.25-1.36 | 55 / 12 | 0 > 10.1 | #5b5b5b, Brightness 0, VelocityParallel, squash 0 > -0.4 |
| `smoke355` | 11866744589 | 4.9 | 0.6-1.25 | 47-128 / 9 | 10 constant | #111111, squash 0.26 > -0.79 |
| `Smoke` (impact) | 11799607237 (8x8) | 9.8 | 0.7-1.78 | 17-39 / 3 | 0 > 12.1 | black, LE -1 |
| `fading smoke` | 16552948025 | 2.8 (+0.1 s stream via EmitDuration 0.1) | 0.9-2 | 8-25 / 5 | 1.6 > 13.2 | black, offset 6 studs below the part |

Why: dark, non-emissive smoke under an emissive core is the value contrast that makes the glow readable; without it
additive fire on a bright map disappears. Smoke lives 2-3x longer than fire so the last thing on screen is the residue.

### 5.5 Sparks, shards, specks, life 0.2-2.3 s
| emitter | tex | N | life | speed / drag / accel | size | look |
|---|---|---|---|---|---|---|
| `shards` | 15316530495 | 10.5 | 0.4-0.7 | 34-103 / 5 | 0 > 1.08 at 12% > 0 | VelocityParallel, Brightness 35, LE -1 |
| `Sparks3Black` | 14364640501 (4x4) | 7 | 0.2-0.4 | 43-150 / 10 | 0 > 2.4 at 24% > 0 | VelocityParallel, squash -0.2 > 1.05 |
| `pac` (streaks) | 10716873196 | 16.8 | 0.15-0.21 | 134-248 / 17 | 8.2 > 0.4 | VelocityParallel, squash 0.7 > 1.05: radial speed lines |
| `Spec27` | 16879808635 | 5.6 | 0.2-0.65 | 38-112 / 6 | 0 > 2.8 at 12% > 0 | |
| `Spec25` x2 | 16879804431 | 7.7 each | 0.5-2.3 | 5-74 / 3, accel -8.6 | 0 > 2.8 > 0 | one Brightness 15, one Brightness 0 (dark twin) |
| `specs2` | 13712002093 | 3.5 | 0.6-2.1 | 0.7-143 / 8.4, accel **+38.6** | 6.4 > 0 | embers that rise |
| last `p1` | 8511527728 | 4.2 | 0.6-1.1 | 20-115 / 7.8 | 0 > 1.5 at 18% > 0 | Brightness 25, ZOffset 6 |

Why: the streaks (`pac`) are the fastest and shortest layer (248 studs/s, 0.15 s): they draw the direction of the
force on the first frames. Embers get gravity in both directions (-8.6 falling, +38.6 rising) so the tail of the
effect has vertical spread instead of one flat disc.

### 5.6 Glow fill and residue
- `glow` (17844277603, size 19.7 > 23.3, life 0.77, ZOffset 4.2), `glow3` (11751891032, 0 > 35.6, transparency min
  0.967), `fxRainbow-ishLight2` (96288653875185, 24.7 > 34.2, transparency min 0.978, Brightness 20), `glowFill1`
  (2286345527, 0 > 22.6), `rb-flare` (13417142950, 22 constant, life 0.215). These are almost invisible individually
  (transparency 0.9-0.98); with Brightness 4-20 they tint the air around the blast like a fake volumetric light.
- `Burn` (tex 2828069358): black floor scorch, N 0.7, size 0 > 18.7 in the first 1% of life then constant, life 3 s,
  transparency 0.7 > 1, emitted downward, VelocityPerpendicular, attachment 6 studs below the part. It is clipped by
  the 3 s destroy (already near transparent by then).

### 5.7 Charge and foot dust
| emitter | tex | emission | life | speed / drag | size | look |
|---|---|---|---|---|---|---|
| `Miasma` (per arm) | 6741906004 | Rate 100 for 0.603/s | 0.4 | 10 / 3 | 1.5 > 0.89 at 79% > 0 | LE 1, transparency 0.81 > 1, ZOffset 1, LockedToPart |
| `Dust` (feet) | 292289455 | Emit 10, then Rate 200 for 0.2 s | 0.3 | 40 | 0 > 4.3 at 30% > 0.44 | grey #c3c3c3, spread 50, transparency min 0.7 |

Why: the charge is deliberately weak (1.5 stud puffs at 81% transparency). Its job is to tell the player *where* the
energy is gathering and in what colour without competing with the release. LockedToPart keeps the mist glued to the
moving arms. The foot dust is welded to the root, yawed to the character's facing and emitted along the part's Front:
a recoil skid under the caster that sells the push-back of the blast.

## 6. Beams / trails
None.

## 7. Sound
| sound | id | volume | when | where |
|---|---|---|---|---|
| `Fire` | 5523896413 | 2.6 | t = 0 | root part (follows the caster) |
| `Explode` | 633129949 | 1 | 0.603/s | blast part (stays at the blast point) |

No pitch randomisation, and the wind-up sound is not sped up with `speed` (flaw: at high speed the audio lags the
blast).

## 8. Scripting technique
- **Animation-synced wait divided by speed**, then a **status gate** before the payoff. The server (or the animation)
  owns the truth about whether the move is still active; the client effect checks a marker under the character's
  status folder right before spawning the expensive part.
- **World-locked payoff, character-locked charge.** The charge attachments are parented into the arm parts; the blast
  part is positioned once from the root CFrame and left anchored, so the explosion does not slide if the caster moves.
- **Runtime recolour** of every emitter and light to one Color3 (opt-out by tag), so one green template serves every
  player colour.
- **Welded dust**: an unanchored part with a WeldConstraint to the root keeps the dust source under the feet for its
  0.2 s stream.
- A RaycastParams excluding the living and debris folders is built at module load but never used here (boilerplate).

Generic version of the pattern:

```luau
--!strict
local TweenService = game:GetService("TweenService")

type BlastParams = { character: Model, speed: number, tint: Color3 }

local WINDUP = 0.6 -- seconds at animation speed 1 (keyframe time of the release pose)
local FORWARD_OFFSET = CFrame.new(0, 0, -7.4)

local function burst(root: Instance)
	for _, inst in root:GetDescendants() do
		if inst:IsA("ParticleEmitter") then
			local count = inst:GetAttribute("EmitCount") or 1
			local delaySeconds = inst:GetAttribute("EmitDelay") or 0
			task.delay(delaySeconds, function()
				inst:Emit(math.max(1, math.round(count)))
			end)
		end
	end
end

local function tint(root: Instance, color: Color3)
	for _, inst in root:GetDescendants() do
		if inst:HasTag("KeepColor") then
			continue
		end
		if inst:IsA("ParticleEmitter") then
			inst.Color = ColorSequence.new(color)
		elseif inst:IsA("Light") then
			inst.Color = color
		end
	end
end

local function playBlast(template: BasePart, params: BlastParams, isStillCasting: (Model) -> boolean)
	local rootPart = params.character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not rootPart then
		return
	end

	task.wait(WINDUP / params.speed)
	if not isStillCasting(params.character) then
		return -- interrupted: never show the payoff
	end

	local blast = template:Clone()
	blast.CFrame = rootPart.CFrame * FORWARD_OFFSET -- sampled once: the blast stays where it was fired
	tint(blast, params.tint)
	blast.Parent = workspace
	burst(blast)

	local light = blast:FindFirstChildOfClass("PointLight")
	if light then
		TweenService:Create(light, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
	end
	task.delay(3, blast.Destroy, blast)
end
```

## 9. Why it works / what to steal
- Three clear beats with a strong size ratio: 1.5 stud charge puffs > 26-47 stud flash for under 0.15 s > 10-25 stud
  body for 0.5-2 s > 13-19 stud dark residue for 2-3 s. Roughly 1 : 30 : 15 in size and 1 : 0.2 : 3 in duration.
- High speed + high drag for explosion motion (speed/drag about 6-20 seconds of travel compressed into the first 0.1 s).
- Stationary ground-flat rings at 0.8-0.9 start transparency, many textures, staggered lifetimes.
- Dark smoke and black scorch under the emissive core for value contrast.
- Light is on from frame 0 and fades with the core (0.5 s).

Flaws:
- The recolour flattens every colour sequence, including the grey smoke, black scorch and black shock ring (unless
  those carry the opt-out tag, which the extract cannot confirm). Flat single-colour sequences also lose the
  bright > dark cooling gradient authored on the fire layers.
- 111 emitters for a point-blank blast that lasts 2 s is heavy; about 40 of them are near-duplicate wind and ring
  layers at 0.7 count.
- Fractional EmitCounts make density unpredictable.
- Explosion offset (7.4 studs forward, at root height) is not raycast to the floor or to a wall, so the scorch can
  float on slopes or the blast can appear inside a wall.
- The wind-up sound ignores `speed`.

## 10. Rules
1. Sync the payoff to the animation keyframe time and divide every wait by the animation speed.
2. Re-check that the move is still active immediately before the payoff; never before the charge.
3. Charge effects: small (1-2 studs), mostly transparent (0.8), locked to the limb, stopped on the release frame.
4. Give a blast one 0.05-0.15 s flash layer at 1.5-2x the body radius, placed behind the body with a negative ZOffset.
5. Fire body: start speed 30-160 with drag 6-15, size 0 > max over life, transparency to 1, flipbook one-shot.
6. Ground rings: speed about 0, VelocityPerpendicular, start transparency 0.8-0.9, 5+ textures, lifetimes spread 0.2-3 s.
7. Always add dark non-emissive smoke that outlives the fire by 2-3x, and a floor scorch that outlives everything.
8. Tint with a dark saturated colour and Brightness 10-25 instead of a pale colour.
9. PointLight: full brightness on frame 0, fade 0.5 s Sine Out, keep Range fixed (about the blast diameter: 32 studs).
10. Shake 0.25 s; intensity 50 for the heavy beat; range about 3x the effect radius.

Anti-patterns seen:
- Recolouring smoke and scorch with the energy colour (flat ColorSequence over everything).
- Non-integer emit counts left by a density-scaling tool.
- Positioning a ground effect from the root part without a floor raycast.
- Unused boilerplate (RaycastParams, unused requires) in every module.

## Gaps
- CollectionService tags are not present in the dump, so which emitters are tagged `DontColor` (and keep their grey or
  black) is unknown.
- How the engine rounds `Emit(0.7)` / `Emit(1.4)` is not provable from the extract; if it truncates, every 0.7 layer
  emits nothing and the real stack is about half the listed one.
- The shake intensity unit is defined in the dispatcher's delta-time shake (studied elsewhere).
