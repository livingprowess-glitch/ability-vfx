# FlashStrike - afterimage dash into a kick

## 1. What the player sees

The caster kicks off the ground in a ring of grey dust, blinks forward for about a second leaving a fading
afterimage of their own body every 0.18 s while black and white slash lines whip around them, then ends in a
wide grey-white wind burst and shock rings from the finishing kick. **Category: dash (with finisher).**
Monochrome on purpose: every colour in the module is a grey between #030303 and #f5f5f5.

Script: 83 lines. Instances: 217 (3 sounds, 3 template models, 7 mesh layers, 4 beams, 112 emitters).
`Fire(ctx, params)`: `params.Character`, `params.Speed` (animation speed multiplier, called `s`).

## 2. Timeline

Durations between stages are divided by `s`, so the effect stays locked to a sped-up or slowed animation.
Stages after the first are gated on the caster still having the status `MoveActive`.

| t (s from Fire, at s = 1) | What fires | Values |
|---|---|---|
| 0 | Clone `startfade` model, pivot to root CFrame, world-anchored | 2 s lifetime |
| 0 | Burst its emitters (16) and auto-fire its 1 mesh layer | take-off dust, section 5a |
| 0 | `start` sound on the model's root part | snd 130845581077634, vol 0.6 |
| 0.183 / s | Status check. Clone `Model` (dash kit), pivot to root, 4 s lifetime; emit (22 emitters) and auto-fire 2 mesh layers | |
| 0.183 / s | Player casters: weld the kit's root to the character root. NPC casters: anchor every part instead | |
| 0.183 / s, then every 0.18 s | Afterimage: dispatcher `CharacterFade` of the character + `dash` sound | snd 140549385369754, speed 1.35, vol 0.6; about 6 images at s = 1 (0.95 / 0.18) |
| 0.183 -> 0.63 | Smoke streams run | EmitDuration 0.448 s (Rate 16-20) |
| 0.183 -> 0.88 | Slash-line and shock streams run | EmitDuration 0.66-0.7 s (Rate 7-27) |
| (0.183 + 0.95) / s = 1.133 | Afterimage loop stops. Status check | |
| 1.133 | Clone `Kick` model at root, 3 s lifetime; emit (68 + 16 emitters), auto-fire 4 mesh layers | finisher, section 5c |
| 1.133 | `swing` sound | snd 132382422330053 |
| 1.133 | Shake at root | Intensity 50, Range 50, Duration 0.35 |
| 1.23 | Mesh layers gone (0.1 s each, see section 4) | |
| ~1.7 | Main finisher sprites gone (0.04-0.6 s lifetimes) | |
| ~4.7 | Last ground smoke fades (2.2-3.6 s lifetime, one ring 2.8-4.7 s) | |

**Total: 1.13 s / s of action + about 0.6 s of finisher, with a thin smoke tail to about 4.7 s.**

The afterimage interval (0.18 s) is not divided by `s`, so a faster animation simply gets fewer images. That
keeps the image spacing in time constant, which is what the eye reads (inferred).

## 3. Camera, screen and lighting

One shake, at the kick: Intensity 50 (camera-shaker magnitude 2.5, roughness 9, 0.02 s fade-in), Range 50 studs,
0.35 s. It is the strongest value in this batch (the beam uses 35 at most) and it is the only one in the module:
the dash itself is deliberately shake-free so the afterimages stay readable, and all the weight is saved for the
single contact frame. No FOV, blur, colour correction, flash, highlight or lights.

## 4. Mesh VFX

Seven layers, each a Model with `Start` and `End` parts inside a `MeshEffects_AutoFire` folder, fired
automatically by the shared emit helper. **Important:** these layers were authored with the newer attribute set
(`EffectDuration`, `Part_Transparency_Start/End`, `MinInitRot/MaxInitRot`, `Part_RotSpeed_Start/End`,
`Mesh_Scale_Curve`, `Part_CFrame_Curve`, decal `Transparency_Start/End`), but the auto-fire path sends them to
the legacy mesh emitter, which only reads `Duration`, `StartTransparency` and `*_TweenParams`. None of those
exist here, so **every layer plays with the legacy defaults: 0.1 s, Cubic Out, starting at transparency 0**.
The table gives both what is authored and what actually runs.

| Model.layer | Mesh / texture | Start size -> End size | Motion (relative to caster, +forward) | Authored (ignored) | What runs |
|---|---|---|---|---|---|
| startfade.Mesh2 | mesh 7423457269, decal 12318427672 (smoky shockwave) | 7.5 x 8.9 x 8.7 -> 14.9 x 18.8 x 14.9 | drops 3.8 studs, yaw 180 | 0.6 s | 0.1 s, decal 0 -> 1 |
| Model.waha | mesh 136867373491158, decal 98413457229793 (colour x3.9 over-bright) | 0.001 x 2.9 x 0.001 -> 28.5 x 7.1 x 27.7 | from a vertical line to a 28-stud disc, yaw about 180 | 0.65 s, decal starts 0.9 | 0.1 s, decal 0 -> 1 |
| Model.Mesh2 | MeshPart 4681227436 (wind swirl), Neon white, double sided | 0.9 x 2.8 x 0.9 -> 24.8 x 6.0 x 23.5 | rises 0.45, yaw about 180 | 0.5 s, part transparency 0.8 -> 1, random start yaw 0-360, rot speed -5 -> 0 | 0.1 s, opaque -> 1 |
| Kick.wind5 | plane mesh 8501563708, decal 13276318464 (colour x100) | 28.4 x 29.5 x 27.6 -> 34.2 x 22.6 x 21.8 | 0 -> 5.9 studs forward, rotation (90,90,-90) -> (52,0,-180) | 0.2 s, decal starts 0.4, random roll 0-720 | 0.1 s |
| Kick.wind2 | same mesh, decal 12318427672 (x100) | 23.5 x 24.4 x 22.8 -> 28.3 x 18.6 x 18.0 | 1.1 -> 6.0 forward | 0.45 s, decal starts 0.76 | 0.1 s |
| Kick.imp | same mesh, decal 17230437889 flare (x100) | 13.1 x 14.9 x 14.4 -> 25.8 x 26.2 x 25.0 | starts 10 studs ahead, moves back to 3 ahead while doubling | 0.2 s, decal starts 0.8, rot speed 12 -> 1 | 0.1 s |
| Kick.end | flat 8.3 x 0.08 x 8.3 part carrying 4 beams | same size | 3.3 -> 5.6 forward | 0.4 s, random yaw 0-720, rot speed 12 -> 3 | 0.1 s; the beams are authored disabled and nothing enables them, so this layer draws nothing |

Why these shapes and moves (the design intent is clear even though the timing is lost):
- **Line to disc** (`waha`, 0.001 -> 28 studs wide while the height stays about 2.9-7): a ground-hugging ring
  that explodes outward from the caster's axis at launch. Starting at 0.001 instead of 0 avoids a degenerate
  size.
- **Tall swirl that widens 27x** (`Mesh2`): the classic wind-up cone; random start yaw so repeated casts never
  show the same texture seam.
- **Forward-moving planes that get wider but shorter** (`wind5`, `wind2`: 28 -> 34 wide, 29 -> 22 tall, 6 studs
  forward): a pressure front leaving the foot; flattening while travelling reads as speed.
- **Backward-moving flare that doubles** (`imp`: 10 studs ahead -> 3 ahead, 13 -> 26): the air rushing back
  toward the kicker after the front leaves; opposite motion to the wind planes creates a push-pull in two
  frames.
- Decal colours are set far above 1 (x3.9 and x100) so the decal clips to pure white regardless of lighting.

## 5. Particle stack

All emitters are burst via the shared helper: `Emit(EmitCount)`, plus, where `EmitDuration` > 0, the emitter is
enabled for that long at its Rate. `EmitDelay` is 0 everywhere, so sequencing is done by the three model spawns,
not by attribute delays.

### 5a. Take-off dust (`startfade.Root.floor`, 3 studs under the root = ground level; also cloned into `Kick`)

| Role | Texture | EmitCount | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| ground shock rings | 10529371971, 13280251453, 13276318464 | 2, 2+1+1, 2 | 0.2-0.92 | 0.5 -> 7.2-9.6 | VelocityPerpendicular flat rings, grey #969696, transparency 1 -> 0 -> 1, locked to part |
| cartoon shard burst | 131725470525741 (4x4) | 2 | 0.24-0.45 | 0.5 -> 6 | Brightness 0.4 |
| vertical streak cards | 8120278361, 77189927291566 | 1 each | 0.1 | 0.4 -> 6 | FacingCameraWorldUp, Squash 0.4, Brightness 0: two dark upright flicks 2.7 studs up |
| dust puffs | 132035136984347, 115170437214409 | 2 x 4 | 0.3-1.6 | 0.7 -> 2.3-5.3 | Speed 0-49, Drag 3-6, gravity -2.4 to -12.5, LightEmission 0.1 (lit, not glowing) |
| rocks | 104366780293196 (2x2) | 9 + 9 | 0.25-1.5 | 0 -> 0.19 -> 0 | gravity -36.6, VelocityParallel, Speed 2-19 |

### 5b. Dash kit (`Model.crossfadeblitz`, a 2.3 x 0.66 x 20.6 part = emission volume 20 studs long)

| Role | Emitter | Texture | Emit / stream | Lifetime | Size | Key properties |
|---|---|---|---|---|---|---|
| black slash lines | Slb, Slc | 109939570909864, 99275177434597 (4x4) | 0 burst, Rate 23 for 0.7 s | 0.05-0.08 | 0 -> 5.6 / 11.1 -> 0 | colour black, Speed -450..450, VelocityParallel, Squash to -3 / 1.55 |
| white slash lines | Slw | 122524281634414 | Rate 9 for 0.7 s | 0.05-0.08 | 0 -> 3.5 -> 0 | Brightness 100, Speed -366..366 |
| dark impact lines | impactlines | 128620618296138 (8x8) | Rate 27 for 0.7 s | 0.02-0.16 | 0 -> 6.2 -> 0 | LightEmission -0.5, black |
| shock flickers | Shocks, Uh | 12205682355 (4x4), 73244101743558 | Rate 7 / 10 for 0.7 / 0.66 s | 0.06-0.12 | 2 -> 5, 0 -> 15 | Uh Brightness 55 |
| smoke trail | SmokeSp1-3, unnamed | 124752016555481, 104583432723976, 88947187173730, 98777441080441 | Rate 8-20 for 0.42-0.45 s | 0.19-2.5 | 0 -> 4-4.8 | Speed 11-127, greys #797979-#bdbdbd |
| launch flash stack | `Emit` attachment (15 emitters) | 111702891925641, 97996436088119, 92850608944439, 12385813444, 17721874069 (dark, LE -1), 8512404223, 91568908349072, 14506396096, 12374646972, 15860138158, 15883550458 | 1-6 each, burst only | 0.026-0.6, most under 0.23 | 0 -> 12-28 | Brightness 5-15 for the bright ones; one black wave at LightEmission -1 |

Why: the slash lines have lifetime 0.05-0.08 s (3-5 frames) and signed speeds of +-450 studs/s, so each one is a
streak that appears on either side of the body for a few frames: the eye reads "too fast to see" motion. Black
(Slb/Slc/impactlines) and Brightness-100 white (Slw) lines alternate at 23 + 23 + 27 vs 9 per second, about 8:1
black to white, which gives the comic-ink look and stays visible on bright maps where an all-white dash would
vanish. The smoke stops at 0.45 s while the lines continue to 0.7 s: dust belongs to the push-off, lines to the
whole run.

### 5c. Finisher (`Kick.fadefinal`, 68 emitters, burst only, plus the 16-emitter ground set from 5a)

Grouped by attachment:

| Group | Count | Textures (sample) | EmitCount | Lifetime | Size | Notes |
|---|---|---|---|---|---|---|
| core hit stack (centre) | 9 | 10529371971, 16892231149, 74899887803900, 13280251453, 91924863141962, 18350947061 | 0-2 | 0.06-0.69 | 0 -> 8-16 | one LightEmission -0.3 ring under the bright ones |
| floor smoke (2.8 down, 2.1 back; and 5.4 further) | 6 | 98777441080441, 88947187173730 | 1-3 | 1.2-3.6 | 0 -> 3.4-4.5 | Speed 12-28, the long residue |
| floor shock rings (`og`, rotated flat) | 5 | 134323380005873 | 1 each | 0.08-0.39 | 0 -> 8-15 | five copies of one ring at different lifetimes, one dark (LE -2), one TimeScale 0.35 |
| pebbles and rocks | 6 | 104366780293196 (2x2) | 25, 25, 9, 9, 5, 5 | 0.1-1.8 | 0 -> 0.08-0.45 -> 0 | gravity -31 to -180; the -180 pebbles drop almost instantly (spray), the -31 rocks arc |
| ground wind (`DissipatingFacing`) | 11 | 134451276344348, 119303887930651, 16892272385, 10358014393, 100709569608839 | 1-4 | 0.12-1.2, one 2.8-4.7 | 0 -> 6-13.6 | one near-black copy (#030303, Brightness 0) lasting 1.04 s |
| forward shock (4.3 ahead) | 5 | 99893018273288, 11820076505, 81348561347595, 83840274526878, 71539114081580 | 1-4 | 0.11-0.85 | 0 -> 12-26.5 | discs facing the kick direction |
| big wind (same place) | 11 | 94127130628036, 87502307350831, 134884555599758, 16877947889, 102133554299530 | 1-2 | 0.09-1.6 | 0 -> 6-9.7 | Brightness pairs of 15-25 and 0-0.1 on the same texture |
| near impact (1.7 ahead) | 14 | 10149702982, 16892226410, 82623418759453, 16879949189, 103416690981327 | 1-3 | 0.04-1.05 | 0 -> 8-14 | 3 fast flipbook flashes (0.04-0.07 s, Brightness 7-8) over 5 slow rings |

Recurring recipe: **the same ring texture is used 3-5 times with different lifetime, brightness and TimeScale**
(0.07 s at Brightness 15-25; 0.2-0.4 s at 1; 0.85-1 s at 0.1; plus one with Brightness 0 or negative
LightEmission). One texture, four time scales gives a flash, a body, a residue and an outline without the
texture mismatch that different rings would bring. EmitCount stays 1-4 for discs (they overlap exactly) and
5-25 for debris (they scatter).

## 6. Beams and trails

Four beams sit inside `Kick.end.Start` (tex 117494970359197, width 14.1 -> 1.2, Brightness 1.2, LightEmission 1,
TextureSpeed 4, black-white-white-black colour so the ends fade). They are authored `Enabled = false` with
curve attributes meant for the attribute-driven emitter; on the path this script uses nothing enables them, so
they never show. No trails: the "trail" of this dash is the afterimages plus streaks.

## 7. Sound

| Sound | Id | When | Trick |
|---|---|---|---|
| start | 130845581077634, vol 0.6 | 0 | parented to the take-off model so it stays where the dash began |
| dash | 140549385369754, speed 1.35, vol 0.6 | every 0.18 s during the run | one whoosh per afterimage, pitched up 35 %: the repeat rate itself becomes the rhythm of the move |
| swing | 132382422330053, vol 0.5 (default) | kick | parented to the kick model |

## 8. Scripting technique

- **Afterimages.** Every 0.18 s the dispatcher clones the whole character (temporarily setting it archivable),
  strips scripts, sounds, emitters, GUIs, highlights, face decals and invisible parts, anchors every part,
  removes joints, makes parts massless and non-colliding, parents the clone to the debris folder and tweens
  every part's Transparency to 1 over 0.25 s before destroying it. It refuses to run when the camera is more
  than 150 studs away. At 0.18 s spacing and 0.25 s fade there are 1-2 ghosts visible at any time.
- **Follow for players, anchor for NPCs.** For a player-owned character the dash kit is welded to the root (the
  client owns that physics, so the weld is smooth). For an NPC every part is anchored at the spawn pose instead
  (inferred reason: a welded unanchored part on a server-owned assembly would fight network ownership).
- **Speed-scaled waits** (`0.183 / s`, `0.95 / s`) keep the three spawns on the animation's keyframes.
- **Status gate** before the dash kit and before the kick: if the move is interrupted, the finisher never plays.
- **Three self-contained models** (`startfade`, `Model`, `Kick`), each pivoted to the root at its own moment and
  each with its own debris time (2, 4, 3 s). Sequencing lives in the script; the models hold no delays.

Fresh generic snippet: fading afterimage of a character.

```lua
--!strict
local TweenService = game:GetService("TweenService")

local REMOVE = { "Script", "LocalScript", "Sound", "ParticleEmitter", "BillboardGui", "Highlight", "Decal",
	"Motor6D", "Weld" }

local function spawnAfterimage(character: Model, fadeTime: number, parent: Instance): Model?
	local wasArchivable = character.Archivable
	character.Archivable = true
	local ghost = character:Clone()
	character.Archivable = wasArchivable
	if not ghost then
		return nil
	end

	local fade = TweenInfo.new(fadeTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, inst in ghost:GetDescendants() do
		if inst:IsA("BasePart") then
			if inst.Transparency >= 1 then
				inst:Destroy()
			else
				inst.Anchored = true
				inst.CanCollide = false
				inst.CanQuery = false
				inst.CanTouch = false
				inst.Massless = true
				TweenService:Create(inst, fade, { Transparency = 1 }):Play()
			end
		else
			for _, className in REMOVE do
				if inst:IsA(className) then
					inst:Destroy()
					break
				end
			end
		end
	end

	local humanoid = ghost:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	end
	ghost.Name = "Afterimage"
	ghost.Parent = parent
	task.delay(fadeTime, ghost.Destroy, ghost)
	return ghost
end

-- Run afterimages while a predicate holds, at a fixed interval.
local function afterimageLoop(character: Model, interval: number, isActive: () -> boolean, parent: Instance)
	task.spawn(function()
		while isActive() do
			spawnAfterimage(character, 0.25, parent)
			task.wait(interval)
		end
	end)
end
```

## 9. Why it works / what to steal

- One idea per phase: dust (push-off), ghosts + ink lines (travel), wind front + rings (contact).
- Value contrast instead of colour: black lines, Brightness-100 white lines, mid-grey smoke.
- Zero shake until the one frame that matters, then the strongest shake in the kit for 0.35 s.
- Timed streams (`EmitCount 0` + `EmitDuration`) let one emit call start effects that end on their own at
  different times (0.45 s smoke, 0.7 s lines).
- The same ring at 3-5 time scales.

Flaws:
- All seven mesh layers run at 0.1 s instead of their authored 0.2-0.65 s, start opaque instead of at their
  authored 0.4-0.9 transparency, and lose random rotation and spin, because they are fired through the legacy
  mesh path. The fix is one option on the emit call (route to the attribute-driven emitter) or adding a
  `Duration` attribute per layer.
- `Kick.end` and its 4 beams never render.
- Cloning a full character 6 times per second is expensive for accessory-heavy avatars; there is a 150-stud
  cull but no pooling.
- The dash kit is pivoted to the root once; for NPCs it stays at the start point for the whole 0.95 s dash.
- The afterimage call passes a target CFrame that the dispatcher never applies (it looks up the root part by a
  misspelled name), which is harmless only because the clone is already in place.

## 10. Rules

1. Divide stage waits by the animation speed; do not scale visual intervals that the eye reads directly
   (afterimage spacing).
2. Afterimage spacing 0.18 s with 0.25 s fade: 1-2 ghosts visible. Strip everything but visible parts and
   anchor them.
3. Dash streaks: lifetime 0.05-0.08 s, signed speed of several hundred studs/s, VelocityParallel with Squash,
   mostly black with about 1 in 8 over-bright white.
4. Keep the travel phase shake-free; put one strong, short shake (0.35 s) on the contact.
5. Use `EmitCount 0` + `EmitDuration` for timed streams; use the model spawn time, not per-emitter delays, to
   sequence phases.
6. Reuse one ring texture at several lifetimes and brightness levels, including one dark copy.
7. Weld follow-effects only to assemblies the local client simulates; anchor otherwise.
8. When meshes are authored for one emitter system, fire them through that system. Check the duration that
   actually runs.

## 11. Anti-patterns seen

- Attribute sets authored for one emit pipeline but played by another (silent fallback to 0.1 s defaults).
- A mesh layer whose only content is disabled beams.
- Unused RaycastParams and an unused require at module load.
- Passing parameters to a helper that ignores them because of a name typo.

## Gaps

- Whether mesh parts are anchored is not visible in the dump; `Model` mesh parts carry WeldConstraints to the
  kit root, so their cloned copies may stay attached to the moving character while tweening. Not verifiable
  without running.
- The animation, hitbox and the server call that supplies `Speed` are outside the extract.
- The texture look of each id is not known; roles are taken from emitter names and properties.
