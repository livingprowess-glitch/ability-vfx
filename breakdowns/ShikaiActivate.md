# ShikaiActivate — weapon-release transformation pillar

## 1. What the player sees
A faint flickering ring gathers at the character's feet for 1.2 s, then a 48-stud column of tinted light erupts around
them: scrolling beam walls, rising textured cones, expanding ground rings, a storm of rate-driven wind and slash cards,
and a 4-second low rumble. At 4.4 s a hard jolt ends it and everything fades within 0.75 s.

Category: **aura / transform** (stationary, world-anchored pillar; long anticipation, long sustain, sharp end).

## 2. Timeline

Args: `p.Character` (needs a HumanoidRootPart), `p.ReiatsuColor` (Color3). First parameter is the dispatcher context
(`ClientEffects.Fire` is used for tweens). No distance cull.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone `ShikaiEffect`, pivot to root CFrame offset 2 studs down, detach the `Templates` folder, recolour, parent to workspace.Debris | recolour: every emitter/beam -> flat input colour, every PointLight -> input colour, except `DontColor`-tagged |
| 0 | Phase switch A: only emitters under `SlashEffect.Pre` enabled, everything else (emitters and beams) disabled | 5 emitters, rates 5-20 /s |
| 0 | Sound `Idle` (9125443949, vol 1) on the root part | charge bed |
| 0 -> 1.2 | **Anticipation**: ground ring flicker only | PointLight (Range 50, Brightness 0.3) is already on |
| 1.2 | Sounds `Activate1` (2094364896), `Activate2` (6476791205) on the root part; `Idle2` (1085614185, vol 2, pitch 0.85, rolloff 100-1000) on the effect | two stacked hits + a loud far-carrying bed |
| 1.2 | Phase switch B: every emitter and beam flips (`Pre` off, all others on) | ~55 emitters at 2-200 /s, 24 beams |
| 1.2 | Three spawner loops start (section 4) | periods 0.15, 0.10, 0.165 s |
| 1.2 | Screenshake at the pillar | Duration 4, Intensity 10, Range 60 |
| 1.2 -> 4.4 | **Sustain**, 3.2 s | ~21 pillar cones, ~32 small rings, ~19 large rings spawned |
| 4.4 | Loops stop; sound `Transform1` (1841352055, vol 1) at the root position; second shake | Duration 0.2, Intensity 20, Range 60 |
| 4.65 | All emitters disabled; beams Transparency -> 1 (0.5 s); PointLight Brightness and Range -> 0 (0.75 s); decals -> 1 (0.5 s) | default tween Sine InOut |
| 5.15 | Beams gone | |
| 5.4 | Light gone | |
| 12 | Clone destroyed | debris timer (set twice: 20 then 12; the second wins or both fire harmlessly) |

Total: 5.4 s visible (1.2 anticipation, 3.2 sustain, 0.25 beat, 0.75 fade). The 1.2 / 3.2 split is 27 % / 73 %.

## 3. Camera, screen and lighting
| Element | Values | When | Why |
|---|---|---|---|
| Sustain shake | Intensity 10, 4 s, Range 60 | 1.2 | Low, long rumble. 4 s is requested for a 3.2 s sustain so the shake is still decaying under the final hit and never drops to stillness before it (inferred) |
| End shake | Intensity 20, 0.2 s, Range 60 | 4.4 | Twice the amplitude for a twentieth of the time: one jolt that marks "transformation done". Fired 0.25 s before the visuals stop, so the hit lands on a full-brightness frame |
| PointLight | Range 50, Brightness 0.3, input colour, 17.6 studs above the ground | on from t=0, fades over 0.75 s at 4.65 | Dim and wide: tints the surroundings and nearby characters without blowing out. Placed at roughly a third of the pillar height so the floor and the caster both get it. Range tweens to 0 together with Brightness, so the pool shrinks instead of just dimming |

The shake helper is range-gated, not distance-attenuated: the local player gets the full shake if within 60 studs, else
nothing. No FOV, blur, colour correction or highlight here; a 5-second effect with post-processing on every nearby client
would be tiring (inferred).

## 4. Mesh VFX (script-spawned decal meshes)

Three templates sit in a `Templates` folder that is unparented from the clone before anything else, so the recolour and
enable/disable loops never touch them. Each loop clones a template into workspace.Debris, tweens it, and destroys it at the
end of its tween. Parts are fully transparent; only the Decal on a SpecialMesh shows. Heights are relative to the ground
plate of the effect.

| Template | Mesh | Decal | Part size | Height | Rotation | Motion | Period | Alive at once |
|---|---|---|---|---|---|---|---|---|
| PillarUpTemplate | 18739246604, scale (0.03, 0.04, 0.03) | 132618291249051, #e2e2e2, ZIndex 2 | 25.3 x 27.9 x 23.1 | -2.8 (starts below the floor) | none | Position +40 studs in 0.25 s (160 studs/s), decal alpha 0 -> 1 | 0.15 s | 1-2 |
| OutwardsTemplate | 8501563708, scale (1.04, 2.98, 2.91) | 125292877384397, top face | 23.7 x 89.6 x 90.6 | +2.4 | lying flat (yaw 90, roll 90), then random 0-360 spin about its axis | mesh Scale 10 % -> 100 % in 0.25 s, decal -> 1 | 0.10 s | 2-3 |
| OutwardsTemplate2 | same mesh, scale (1.89, 2.09, 2.02) | same | 43.2 x 62.9 x 62.9 | +12.2 | flat, opposite yaw (-90), random spin | mesh Scale 50 % -> 100 % in 0.3 s, decal -> 1 | 0.165 s | 1-2 |

Why these numbers:
- **Position**: the pillar cone starts 2.8 studs under the floor and travels 40 studs, so its base is never seen leaving
  the ground and it exits through the top of the 47-stud beam column. The two ring layers sit at shin height and at
  12 studs: two stacked horizons make the column read as tall volume instead of a floor decal.
- **Size**: ring 1 ends about 90 studs across, ring 2 about 63. The low ring is the widest (ground shock), the higher one
  is narrower, so the silhouette tapers upward like a cone of pressure.
- **Rotation**: each ring gets a random spin about its own axis. The decal texture is the same every time, so without the
  spin a 10 Hz spawn would look like one flickering ring; with it the streaks never line up.
- **Start scale**: 10 % for the low ring (it grows 10x: reads as a shockwave leaving the body), 50 % for the high ring
  (grows 2x: reads as a slower swell). Different growth ratios at similar durations give two speeds from one mesh.
- **Periods 0.10 / 0.15 / 0.165 s** are deliberately not multiples of each other. The three layers drift in and out of
  phase and the combined pattern does not visibly repeat over 3.2 s (inferred). Lifetimes of 0.25-0.3 s against periods
  of 0.10-0.165 s mean 1-3 copies of each overlap at any moment, which is enough for continuity without stacking alpha
  into a solid.
- **Transparency**: linear-ish fade to 1 over the same duration as the motion, so every copy is brightest at spawn and
  gone exactly when it stops. No hold, no pop.
- Decal-on-mesh (not a textured MeshPart) lets the script fade with one `Decal.Transparency` tween and keeps the
  texture's alpha.

```lua
-- Generic repeating mesh spawner: clone, tween, self-destruct, on a fixed period.
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

type Layer = { template: BasePart, period: number, life: number, startScale: number?, rise: number?, randomSpin: boolean? }

local function runLayer(layer: Layer, isActive: () -> boolean)
	task.spawn(function()
		local rng = Random.new()
		local info = TweenInfo.new(layer.life, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		while isActive() do
			local part = layer.template:Clone()
			local mesh = part:FindFirstChildOfClass("SpecialMesh")
			local decal = part:FindFirstChildOfClass("Decal")
			if layer.randomSpin then
				part.CFrame *= CFrame.Angles(math.rad(rng:NextNumber(0, 360)), 0, 0)
			end
			part.Parent = workspace.Debris
			if mesh and layer.startScale then
				local full = mesh.Scale
				mesh.Scale = full * layer.startScale
				TweenService:Create(mesh, info, { Scale = full }):Play()
			end
			if layer.rise then
				TweenService:Create(part, info, { Position = part.Position + Vector3.new(0, layer.rise, 0) }):Play()
			end
			if decal then
				TweenService:Create(decal, info, { Transparency = 1 }):Play()
			end
			Debris:AddItem(part, layer.life)
			task.wait(layer.period)
		end
	end)
end
```

## 5. Particle stack

All emitters are driven by `Enabled` and `Rate`; nothing is burst-emitted (the `@EmitCount` attributes are leftovers).
Authored colour is green (#55ff7f / #48e777) and is overwritten with the caster's colour.

### Phase A, 0-1.2 s (`SlashEffect.Pre`, at foot height)
| Emitter | Texture | Rate | Life | Size | Look | Why |
|---|---|---|---|---|---|---|
| CircleDark / Circle | 9372531580 | 5 / 5 | 0.2 | 61 -> 0 (shrinking) | RotSpeed 600, alpha floor 0.84, one Brightness 0 and one LightEmission 1 | A 61-stud ring collapsing inward five times a second: energy being drawn to the caster. Dark + additive pair stays visible on light and dark floors |
| Flkare_Color | 1075864321 | 12 | 0.35 | 45 | Squash swings 0.75 / -1.09 / 2.59 / -1.39, alpha 0.93 | A glow card that stretches wide then tall: cheap flicker |
| WindFlip | 15710960745, 4x4 | 20 | 0.25-0.75 | 37 +-10 | alpha 0.925, flat on the ground | barely-there ground wind |
| Sta | 17062610071 | 5 | 0.4 | 80 -> 0 | Brightness 0, alpha 1 -> 0.5 (gets more opaque as it shrinks) | dark star pulling in; opacity rising as size falls keeps the perceived energy constant |

Everything in phase A either shrinks or sits near alpha 0.9. Nothing moves outward. That is the whole anticipation
language: inward motion, low opacity, low rate.

### Phase B, 1.2-4.65 s (selection; ~55 emitters)
| Role | Emitters | Texture | Rate | Life | Size | Speed / forces | Notes |
|---|---|---|---|---|---|---|---|
| Column glow | Glow (cylinder), Glow x3 (bottom) | 243660373, 8708637750 | 5-15 | 0.3-1 | 55-102 | ~0, locked | alpha floor 0.94-0.99: huge, nearly invisible cards that add up to a soft halo. ZOffset 3-8 pulls them in front |
| Column body | BigSmoke_Color 13722306832 (4x4) | 30 | 1-1.5 | 23 | 0-128 up, Acceleration +128, Drag 5 | alpha 0.97 constant, FacingCameraWorldUp, Squash 0 -> 1.09: tall faint smoke sheets that stretch as they rise |
| Rising flame | FlameOld 126875441081895, DissolveDots 129225067985793 (4x4) | 35 / 120 | 0.4-0.8 | 12 -> 27 / 7 -> 14 | 33-137 up, Acceleration +55-65, Drag 4-8 | emitted from a 41-stud plate, sphere/disc surface shape, Brightness 10. The densest layer: this is the visible "fire" of the pillar |
| Upward streaks | Ski x2 129170357891162, jagged shard spec 111191563800567, stylized blast232 16997139142, Deflect 1084982817 | 20-200 | 0.05-0.8 | 3.5-17 | 237-640, Drag 15, Acceleration up to +1721 | VelocityParallel, Squash -2 to 7. Fast thin lines that give the column its direction |
| Slash cards | Slashes_Color 14379776569 (4x4, 30 fps), Emit5_Color 13803331652 (8x8) | 20 | 0.2-0.62 | 13-20 | 0 | random rotation inside the tall cylinder part; LightEmission -1 on one for a dark variant |
| Ground rings | Shockwave / Shockwave2 (14837899287, 12043778355), rin 16009567511, rings 80405856413833, Fading Shockwave 127341143600263, necrotic halo 91020081949324, Outward Noise Shockwave 92991665171281, Grey Fading Crescent x2, New169 | 5-35 | 0.04-0.5 | 0 -> 30-97 | 0 | VelocityPerpendicular (flat), random rotation. Ten different ring textures at different sizes so the floor never shows a repeating ring |
| Wind | Wind1 14329791140, Wind crescents 106488490711262, wind stuff 17085222506 | 3-20 | 0.2-1.2 | 0 -> 33-92 | 2-9, RotSpeed 200 | large rotating crescents, alpha floor 0.42-0.9 |
| Dark accents | SpreadBlack x2 13323116797, Start 15333808121 (purple, Brightness 0), Stylized Smoke16 135240404113255 (tint -> black) | 2-12 | 0.2-0.35 | 9 -> 27-71 | 0 | black/dark rings under the bright ones for contrast |
| Sparks | unnamed 12402851670, LInes x2 121467425234906 | 70-140 | 0.05-0.5 | 0.5 / 11 | 3-149, Drag 5-12 | small tinted needles |
| Floor dust | practicles x2, ParticleEmitter x2 (132035136984347, 115170437214409), Cloud Fading, Shock | 6-50 | 0.3-1.2 | 6-22 | 62-321, Drag 7-11, gravity -24 to -141 | grey #e2e2e2, LightInfluence 0.25, carry a `Dust` attribute: the only non-additive layer, grounds the effect |

Size logic: ground rings top out at 90-100 studs, matching the 90-stud mesh ring; column cards are 20-25 wide inside a
15-18 stud cylinder; the glow is 102. Three size bands (20 / 50 / 100) give core, body and falloff.

## 6. Beams, sound, scripting

### Beams (the column walls)
Three sets of 8 beams, each set running from a ring of 8 attachments at foot height to a ring of 8 attachments
42-52 studs up. Ring radii: bottom 7-20 studs, top 4-10 studs, so the walls lean inward (a tapered column, wider at
the base). Attachment positions are irregular on purpose (radius varies 7.4 to 20), so the column is lumpy, not a clean
octagon.

| Set | Texture | Width | TextureSpeed | Look | Role |
|---|---|---|---|---|---|
| Beams_Pulsating_White | 17062856988 | 20.5 | 6 | LightEmission 1, Brightness 0.1, flat alpha 0.8 | faint white inner wall |
| Beams_Pulsating | 623219622 | 20.5 | 8, TextureLength 2.1 | tint, Brightness 5, CurveSize0 6.4, alpha 1 -> 0.59 -> 0.81 -> 1 | main tinted wall, slightly bowed, ends faded |
| Beams_Lines | 17735165323 | 10.2 | 10 | tint, LightEmission 1, alpha peak 0.69 | thin fast streaks, top ring 10 studs higher (52) so lines overshoot the walls |

Three scroll speeds (6, 8, 10) on overlapping walls: the layers slide past each other, which reads as rising flow without
any moving parts. 8 x 20.5-stud-wide beams around a ~15-stud radius overlap their neighbours, closing the wall.

### Sound
| Sound | Id | Settings | t | Role |
|---|---|---|---|---|
| Idle | 9125443949 | vol 1 | 0 | quiet charge bed during anticipation |
| Activate1 + Activate2 | 2094364896, 6476791205 | default | 1.2 | two different one-shots layered on the same frame for a thicker release hit |
| Idle2 | 1085614185 | vol 2, pitch 0.85, rolloff 100-1000 | 1.2 | sustain roar; pitched down 15 % for weight; audible across the map (full volume inside 100 studs) because a transformation is information for every player |
| Transform1 | 1841352055 | vol 1 | 4.4 | end stinger, synchronised with the 0.2 s shake |

`Start` (5694209100, pitch 2) and a `Ball` part exist in the module but are never used.

### Scripting technique
- **Two-phase prefab with one switch**: everything for both phases lives in one model. A single predicate ("is this a
  descendant of `Pre`?") is evaluated for every emitter and beam, once with the result used directly (phase A) and once
  negated (phase B). Adding layers to either phase needs no code.
- **Templates detached first**: the template folder is unparented before the recolour/enable loops so those loops stay
  simple, and clones are made from the detached copies.
- **Shared stop flag**: the three spawner loops read one boolean; the main thread flips it after 3.2 s.
- **World-anchored**: the effect is pivoted once to the root part and never follows. Correct for a transformation where
  the caster is locked in place; it would trail behind if the caster could move.
- **Class-switch fade**: emitters off, beams -> transparent, lights -> 0 brightness and 0 range, decals -> transparent,
  all in one descendant loop.

```lua
-- One predicate, two phases.
local function setPhase(fx: Instance, preFolder: Instance, charging: boolean)
	for _, d in fx:GetDescendants() do
		if d:IsA("ParticleEmitter") or d:IsA("Beam") then
			d.Enabled = d:IsDescendantOf(preFolder) == charging
		end
	end
end
```

## 7. Why it works / what to steal
1. Split a transformation into anticipation / sustain / stinger / fade at roughly 1.2 / 3.2 / 0.25 / 0.75 s. Anticipation
   is about a quarter of the total.
2. Anticipation layers only move inward and stay faint: 61-80 stud rings shrinking to 0 in 0.2-0.4 s at 5 /s, alpha floor
   above 0.8. Release layers only move outward and upward. The direction flip is the cue, more than brightness.
3. Change the sound at the same frame as the phase flip, and layer two one-shots on the release.
4. Build a column from three overlapping beam rings with different TextureSpeed (6 / 8 / 10) and a top ring 40-50 %
   the radius of the bottom ring.
5. Add script-spawned decal meshes on non-harmonic periods (0.10 / 0.15 / 0.165 s) with lifetimes 0.25-0.3 s, random
   axial rotation, and a different start scale per layer (10 % and 50 %).
6. Start rising meshes below the floor (about 10 % of their height) and send them past the top of the column.
7. Use huge cards at alpha 0.94-0.99 for glow instead of a bright light; keep the PointLight dim (0.3) and wide (50).
8. Sustain shake low and long (10 for 4 s), end shake double and short (20 for 0.2 s), placed 0.25 s before the cut-off.
9. Keep one grey, light-influenced dust layer at the base so the additive stack has something solid under it.
10. On exit, shrink light Range with Brightness, and give lights the longest fade (0.75 s versus 0.5 s for beams).

### Flaws and anti-patterns
- The exit loop tweens every Sound's Volume to **1**, not 0. Sounds played on the root part are not descendants of the
  effect anyway, so the loud sustain bed is never faded by this module and must end on its own length; the roar can
  outlast the visuals (inferred from the script; the sound helper's parenting was not fully traced).
- No distance cull and no "is the caster still valid" check: if the caster dies at 0.5 s the pillar still plays in full.
  Compare with the lightning-strike module in this set, which re-checks a status flag before committing.
- ~55 rate emitters for 3.45 s plus about 70 short-lived mesh clones; no reduced path for distant viewers.
- The debris timer is set twice (20 s then 12 s) and the model lives 6.6 s after it is invisible.
- `@EmitCount`/`@EmitDelay`/`@EffectDuration` attributes are present on everything but unused here: this prefab was built
  with an emit-style tool and then driven by Enabled toggles. Rates therefore were never tuned as a set (2 to 200 /s).
- Template decals are not recoloured, so the rising cone and rings stay their authored light grey regardless of the
  caster's colour (may be intended as neutral highlights).

## Gaps
- Model pivot is not in the extract (no PrimaryPart), so heights are given relative to the effect's ground plate, not to
  the root part; the script places the pivot 2 studs under the root.
- `DontColor` tags are CollectionService tags and are not in the instance dump; which layers keep their authored colour
  (probably the black/purple/grey ones) is unconfirmed.
- Shake intensity units belong to the shared camera-shaker module, not studied here.
- Whether the `Idle` / `Idle2` assets loop is not visible in the extract (no Looped flag set on the instances).
