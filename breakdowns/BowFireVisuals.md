# BowFireVisuals

**What the player sees.** A spirit bow is drawn: a small blue ring-and-flash "nock" pops at the bow hand, then after the draw time a huge muzzle burst of blue streaks, crescents and a dark-cored flare fires forward with a hard shake. If the draw is interrupted, only the nock ever shows.

**Category:** projectile (muzzle / release visuals only; the arrow itself is another module). Script 73 lines, 1 instance (the script); the art is a shared template of 105 instances / ~95 emitters (`SharedAssets.BowEffects.FireEffect1`).

## Timeline

`D` = `FireDelay` argument (the draw time chosen by the server, so the same module serves quick and charged shots).

| t (s) | What fires | Values |
|---|---|---|
| 0 | Clone the template part, place it 3 studs in front of the root (or on an attachment 0.35 studs down the left arm when `UseBladePoint`), parent to `workspace.Debris` | destroy at 2.0 |
| 0 | Every emitter's Size sequence multiplied by `SizeMultiplier` | one template, many bow sizes |
| 0 | Recolour to the player's personal energy colour | per-player palette helper |
| 0 | Emit the `Init` attachment (4 emitters, 8 particles total) | lifetimes 0.05-0.29 s |
| 0 | Sound `Initial` on the effect part | draw/charge tick |
| D | Gate: only continue if the character still has the `MoveActive` status | cancels cleanly on interrupt |
| D | Re-snap the part to the root/arm (the character moved during the draw) | same offsets as t=0 |
| D | Shake at the muzzle | Duration 0.25, Intensity 45, Range 60 |
| D | Sound `QuincyFire` on the root | release crack |
| D | Emit every attachment except `Init` (`shot`, `Hit`, loose `Attachment`): ~90 emitters, all EmitDelay 0 | longest particle 2.26 s, 95% dead by 0.7 s |
| 2.0 | Template destroyed (timer started at t=0, not at D) | see Flaws |

Total: D + ~0.7 s readable, hard cap 2.0 s from Fire.

## Camera, screen and lighting

- One positional shake at release: intensity 45 for 0.25 s, heard only within 60 studs. The house default is 15 / 0.25 s / 35 studs, so a bow release is 3x a sword swing and reaches almost twice as far. Why: a ranged release has no body contact to sell weight; the shake is the only "kick" the shooter feels, and bystanders within mid range should register a shot being fired.
- No FOV, blur, colour correction or light. The muzzle supplies its own value contrast with negative-LightEmission "black" particles (below), so no screen flash is needed. `(inferred)` screen-wide effects are reserved for hits, not for firing.

## Mesh VFX

None. Everything is camera-facing or velocity-aligned particles on one invisible 4x1x2 part.

## Particle stack

All emitters: `Enabled=false`, `@EmitCount` 1-25, `@EmitDelay 0`, `@EmitDuration 0`. One uniform blue (`#4367e2` family, range `#2855e1`-`#4e88ff`) plus grey/white (`#d9d9d9`, `#bdbdbd`) for air and near-black for contrast. The recolour helper swaps the blue for the player's colour.

**Init (the nock, t=0)** - 4 emitters, tiny and fast so it reads as a cue, not an attack:

| Emitter | Texture | Count | Life (s) | Size | Light / Bright | Why |
|---|---|---|---|---|---|---|
| CircleBlack | 18251966320 | 3 | 0.19-0.29 | 10 -> 0 | Brightness 0, ZOffset 1.25 | dark disc shrinking to a point: the energy "gathers"; black makes the next bright frame pop |
| Wave1 | 1084965356 | 2 | 0.29 | 12 -> 0 | LE 1, B 4 | ring collapsing inward = charge-in read |
| wind | 10278362571 | 2 | 0.077 | 10 -> 0 | LE 1, B 5 | 2-frame streak |
| Flash | 15292526242 | 1 | 0.048 | 26 -> 0 | LE 0.75, B 5 | 3-frame impact flash, the largest element, gone before the eye resolves its shape |

Everything in Init shrinks (start big, end 0). Shrinking = intake, growing = release; the release layer below does the opposite.

**Release, grouped by role (t=D):**

| Role | Emitters (examples) | Count | Life (s) | Speed | Size curve | Rendering | Why |
|---|---|---|---|---|---|---|---|
| Core flash | `flare1` (tex 119141303167945, 2x2 flipbook), `Impact2` (5755091589), `Flash1`, `flareFlash`, `star` | 1-5 | 0.03-0.18 | ~0 | 20-31 -> 0 in the first 40% | Brightness 15-77, ZOffset 2-5 | 2-10 frame white-out at the muzzle; high ZOffset keeps it in front of the bow and hands |
| Black contrast | `impact` (101514010796161), `star`, `impactthinggyy`, `fast5`, `wave2` | 1-15 | 0.04-0.11 | 0 or 118-1415 | 13-31 -> 0 | **LightEmission -1 to -3**, Brightness 15-25 | negative LightEmission subtracts from the frame: a black star/streak drawn for 2-6 frames under the blue. This is the impact-frame trick done in particles instead of post-processing |
| Forward streaks | `fast1`-`fast5`, `shot1`, `wtf`, `yestripes`, `Sparks3` | 3-25 | 0.03-0.53 (most 0.03-0.08) | 100-380, up to 1415 | 5-20 -> 0 | VelocityParallel, Brightness 5-25 | speed x life = 8-30 studs of travel in 2-5 frames: a line that appears to already be where the arrow will go. Reads as "instant" projectile launch |
| Crescents / shock rings | `cres1`-`cres4`, `front1`-`front3`, `quicksw`, `ring1`, `shockwavecolor`, `wave` | 1-3 | 0.04-0.36 | 0 (static) or 40-103 (travelling) | 0 -> 4-17 | VelocityPerpendicular (rings face along the shot), 4x4 flipbooks | static set marks the muzzle; the `front*` set moves forward at 40-103 studs/s so rings peel off along the arrow path, giving depth |
| Glow | `glow` (1075864321), `glow2`, `glow3`, `glow1+` | 1-3 | 0.2-0.53 | 0 | 6 -> 11-13 (grow) | LE 1, ZOffset 2 | the only slow-growing bright layer; holds colour for ~0.3 s after the flashes die so the release has a tail |
| Air displacement | `Wind`, `TestWind`, `wind-1`, `flareWind*`, `crescentType*` | 1-3 | 0.14-1.7 | 0-35 | 0 -> 5-14 | grey/dark colour, **Brightness 0.03-0.2** with LE 1 | very dim additive wisps: you see air being pushed, not light. Longest-lived layer (up to 1.7 s) |
| Ground dust | 6 emitters on an attachment 2.7 studs down, 5.3 back, pitched -20 deg (tex 132035136984347, 115170437214409) | 1 each | 0.07-1.6 | 0-123 | 1-3 -> 3-10 | no LightEmission, grey `#bdbdbd`, ZOffset about 0 | recoil kick-up behind and below the shooter; unlit so it sits in the world instead of glowing |

Count discipline: about 95 emitters but roughly 250 particles total, because most emit 1-3. The look comes from many different textures drawn once, not many copies of one.

## Beams / trails

None.

## Sound

- `Initial` at t=0, parented to the effect part (positional at the bow).
- `QuincyFire` at t=D, parented to the root part so it follows the shooter.
- No pitch randomisation. Two sounds only: draw, release.

## Scripting technique

- **Two-phase template.** One cloned part holds a "wind-up" attachment and "release" attachments. Phase 1 emits only the named wind-up child; phase 2 emits every other child. Adding a new release layer in Studio needs no script change.
- **Status gate after the wait.** The module yields for the draw time, then checks a status object on the character before firing phase 2. An interrupted draw produces no release burst and no shake.
- **Re-snap after the wait.** The effect part is anchored in the world, so it is re-positioned from the character's current CFrame right before the release burst.
- **Runtime scale and recolour** of every emitter so one template serves all bow sizes and player colours.

```lua
-- Two-phase one-shot: wind-up now, release after a server-chosen delay, only if still casting.
type Args = { Character: Model, FireDelay: number, SizeMultiplier: number }

local function playDrawAndRelease(template: BasePart, args: Args)
	local root = args.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return end

	local fx = template:Clone()
	fx.CFrame = root.CFrame * CFrame.new(0, 0, -3)
	fx.Parent = workspace.Debris
	task.delay(args.FireDelay + 2, fx.Destroy, fx) -- budget from release, not from start

	for _, d in fx:GetDescendants() do
		if d:IsA("ParticleEmitter") then scaleEmitter(d, args.SizeMultiplier) end
	end

	emitAll(fx.Init)
	task.wait(args.FireDelay)
	if not isStillCasting(args.Character) then return end

	fx.CFrame = root.CFrame * CFrame.new(0, 0, -3) -- character moved while drawing
	for _, child in fx:GetChildren() do
		if child.Name ~= "Init" then emitAll(child) end
	end
end
```

## Why it works / what to steal

1. Wind-up shrinks, release grows. Init sizes go 10-26 -> 0; release rings go 0 -> 4-17. The direction of the size curve tells the player intake vs output without any colour change.
2. Put 2-6 frame black particles (LightEmission -1 to -3, Brightness 15-25) under the brightest frame. It gives impact-frame contrast locally, at any distance, for every viewer, with no Lighting changes.
3. Make the "projectile left" read with streaks at 100-400 studs/s living 0.03-0.08 s, VelocityParallel, 15-25 of them.
4. Keep one long layer: dim grey air wisps (Brightness under 0.2) for 0.5-1.7 s so the effect has a tail after a 0.1 s peak.
5. Gate phase 2 on a status check and re-snap position after any yield.
6. Shake 45 / 0.25 s / 60 studs for a ranged release, 3x the melee default.

## Flaws / anti-patterns

- The 2.0 s destroy timer starts at Fire. With a draw longer than about 1.3 s the release particles are cut, and at 2 s or more the clone is gone before the release: the emit call then hits a destroyed instance. Budget cleanup from the release moment (snippet does this).
- When `UseBladePoint` is set the part is positioned but its rotation is left at the template's, so the forward-streak direction can disagree with where the character faces.
- The temporary arm attachment is created even if the move is cancelled; harmless (2 s debris) but wasteful.
- Several emitters have leftover test names (`wtf`, `TestWind`, `impactthinggyy`), and a few have Brightness 0 with no negative LightEmission, which draw nothing useful.
