# BaseFinisher

**What the player sees.** While the caster holds a grabbed victim, a glint runs along their weapon's blade, then a dark-red thrust spike and ring burst out in front with smoke; a second later a white dome slams down into a ground ring at the victim with a red impact streak, a blood splash and dust, and blood drips from the victim's torso for about 1.7 s.

**Category.** Grab (weapon finisher on a held victim), two-hit.

**Size.** Script 105 lines. 144 instances: 4 sounds, `BladeFx` (weapon glint), `Model` (first hit), `Release` (second hit), `myBlood` (victim bleed). ~95 ParticleEmitters, 7 Start/End mesh pairs (14 mesh parts).

**Arguments.** `Character` (the caster), `Victim`, plus the dispatcher handle. No distance cull. Reads the caster's `Status` folder for a `Gripping` effect and a `WeaponModel` child.

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | Weapon glint attached | finds `WeaponModel`, then a part named `Blade` in it (direct child or any descendant). Clones `BladeFx` (4.05 x 0.33 x 0.17 invisible bar) into the character, welds it to the blade with a near-identity offset and a 90 degree yaw so it lies along the blade; debris 3 s |
| 0 | `Lines` group on the bar emitted | 7 `Shards` along the blade |
| 0 | Cancel watcher | if the caster's status loses `Gripping`, a flag is set and every later step returns |
| 0 | `Lines` sound on the caster root | id 114060318185092 |
| 0.133 | `Shine` group emitted at one end of the bar | 2 stars (+0 and +0.05), a ring and 6 glint lines |
| 0.35 | First hit: `Model` at the root CFrame | emitted through the authoring-library path (mesh pairs, time-scale ramps); debris 4 s |
| 0.35 | `Impact1` sound on the victim | volume 2 |
| 1.45 | Second hit: `Release` at the root CFrame | library path; debris 4 s |
| 1.45 | `Impact2` + `Impact3` on the victim | volumes 0.65 / 1, `Impact3` pitch 0.9 |
| 1.516 | Watcher disconnected; bleed | `myBlood` attachment on the victim's Torso: 2 drops + 2 strands, then strands stream at 14 per second for 1.65 s; debris 4 s |
| ~4.2 | Last blood particle gone | |

The two hits are 1.1 s apart; the glint leads the first hit by 0.22-0.35 s; the bleed follows the second hit by 0.066 s (4 frames).

## Camera, screen and lighting

None. No shake, flash or light in this module; the impacts are carried by sound and by the mesh slams. A finisher on a held victim is a close-up moment and the house modules usually add a shake from the hit-react side (inferred).

## Mesh VFX

Both models are pivoted to the caster's root, which faces the victim; "ahead" = toward the victim. The root is 3 studs above the floor. Mesh pairs are played by the library emitter: unless an attribute says otherwise the duration defaults to 1 s and easing to its default ease-out curve.

### First hit (`Model.MeshEffects_AutoFire`)

| Pair | Mesh / decal | Start | End | Transp. | Read and why |
|---|---|---|---|---|---|
| Thrust spike | mesh 5671930987, Neon, #581616 (dark blood red), DoubleSided | 11.8 x 1.38 x 1.38, long axis pointing at the victim, centre 2.6 ahead | 3.36 x 9.78 x 9.78, 7 ahead | part 0 -> 1 | A 12-stud spear along the thrust line that collapses in length and swells into a 10-stud disc 4.4 studs further out. One mesh tells both "stab" (start) and "burst out the back" (end). Dark red at full opacity on frame one is the impact frame |
| Red ring | SpecialMesh 8501563708, decal 79139419878816, colour #ff1020 at HDR x1.78 | 3.7 cube (scale 0.16, 0.12, 0.12), 3.5 ahead | 0.93 x 7.06 x 7.07 (scale 0.04, 0.24, 0.23), 6.4 ahead | part invisible; decal fades | A decal ring that flattens along the thrust axis and widens to 7 studs: the exit wound flare |
| White ring | same mesh, decal 107422827464447, white at HDR x33 -> x2.6 | 4.7 x 1.8 x 1.8, 2.6 ahead | 5.3 x 9.65 x 9.66, 6.2 ahead | decal fades | Very hot at birth (x33) and cooling to x2.6 while it grows 5x: a white flash that turns into a soft ring. Animating the decal's HDR colour does the flash without any particle |

### Second hit (`Release.MeshEffects_AutoFire`)

| Pair | Mesh / decal | Start | End | Duration | Transp. | Read and why |
|---|---|---|---|---|---|---|
| `S2` | mesh 92402376579619, tex 114596849579469, Neon white | 12.0 x 13.9 x 12.0, 0.9 above root | 21.2 x 3.45 x 21.2, on the floor | 0.1 s, Cubic Out | part 0.8 -> 1, mesh start -1 | A tall dome over the victim that crushes into a 21-stud floor ring in 6 frames: the slam. Start transparency -1 holds it solid for the first part of the tween before fading |
| `S23` | same mesh, tex 130908160381655 | 9.6 x 11.1 x 9.6, 1.1 above root, 1 stud off-centre | 16.9 x 2.75 x 16.9, on the floor | 0.1 s, Cubic Out | same | inner copy, smaller and a different texture: double rim |
| `Impact` | SpecialMesh 8501563708, decal 91739474345530 white at HDR x39 | 5.4 x 6.6 x 6.6 (scale 0.09, 0.36, 0.36), 0.1 above root, rolled 90 | same size (scale 0.34, 0.13, 0.13), 1.2 below root, yaw turned 55 degrees | 0.084 s | decal 0.85 -> 1 | A 5-frame vertical flash disc that drops 1.35 studs and twists: the hit spark |
| `Wind` | same mesh, decal 111412742399906 at HDR x2.18 | 8.3 x 2.3 x 2.3, 1 below root, standing on edge | 3.65 x 14.2 x 14.2, 2 below root, turned 120 degrees | 0.1 s | decal 0.7 -> 1 | A ring that opens from a line to 14 studs near the floor while rotating: ground wind |

All second-hit meshes last 0.084-0.1 s against 1 s for the first hit: the first hit is a thrust you watch, the second is a slam you feel.

## Particle stack

### Weapon glint (`BladeFx`, welded to the blade)

| Emitter | Texture | Count | Delay | Lifetime | Size | Notes | Why |
|---|---|---|---|---|---|---|---|
| `Shards` (at +1.8 along the bar) | 75919569329152 | 7 | 0 | 0.2-0.4 | default (1) | speed 1-25 sideways, LockedToPart | small slivers peeling off the edge |
| `Star`, `Star1` (at -1.8) | 16120333139 | 1 + 1 | 0.133, 0.183 | 0.293 | 0 -> 0.35; squash 0.85 -> -6.7 | brightness 15 | a star that stretches into a line: the classic blade "ting" |
| `1` | 12715142246 | 1 | 0.133 | 0.75 | 0 -> 2.1 | brightness 10, transparency 0.89+ | soft halo |
| `Line1` | 7216979807 | 6 | 0.133 | 0.12-0.22 | 6.9 -> 0, squash 2.9 -> -2.9 | camera-facing world-up, drag 14 | fast glint lines that collapse |

The glint is tiny (0.35-7 studs) and on the weapon, which says "this blade is about to be used" without any world-space noise.

### First hit (`Model`, emitted at 0.35)

| Role | Emitters (texture) | Count | Lifetime | Size | Notes | Why |
|---|---|---|---|---|---|---|
| Thrust jets | `ImpJump` x2 (17627858096) | 3 + 3 | 0.136 | 0 -> 2.6-3.1 -> 0, squash to 2.8 | speed 31-370, drag 184, disc shape, one bright one dark | Fired backward along the thrust at up to 370 studs/s and stopped by drag 184 within a few frames: stretched streaks that read as a pierce |
| Muzzle | `Shoot` group: `1` (13953970873) 3 at #530505 -> #ff1010; `1` (134419733568321) 3 at grey, speed -21 | 6 | 0.075-0.5 | 3.6-17.8 | | a red flash at the tip and grey rings sucked back toward the caster |
| Dash start | `5`, `1`, `6`, `3` (17516429679, 17516401524, 17516436381, 17516414086) | 15, 1, 3, 1 | 0.05-0.3 | 0 -> 5.6-7.9 | #ff2727 / #ad1212, brightness 15-25 | the red thrust wake, 15 cards in 3 frames |
| Blood (on `Side` attachment) | `Emit` (88676678046192) 15 at +0.05, `Emit` (15439360454) 1, `Emit/Enable` x2 (4581839269, 12202368571) 4+6, `BloodRop` (15733361026) 6 + 0.2 s stream, `LiqA` (115729846840872) 2, `newaddkili` (77103347027279) 6 at 47-107 speed with LE -5, `ParticleEmitter` (14712560199), `B` (83265785432908), `Splash1` (74154593356933) 2, `glow`, `iMpshock`, `Wind`, `Slash` | ~65 | 0.025-1.5 | 0.27-9.8 | colours #8b0b0d, #270303 -> #6a0707, #bf1610, #ff091d, #3a0c0c; gravity -12 to -36 | Several blood shapes (droplets, strands, splash flipbooks, mist) at different speeds; mostly delayed 0.05 s after the jets so the spray follows the pierce |
| Floor smoke (`Smoke` part 4.6 x 5.1 on the floor, 2 ahead) | 5 x `Smoke` (95636161015924, 104791386117109, 119610264801902, 101885835391776, 108461569595357) | 3-12 each | 0.25-2.4 | 0.5 -> 2.6-5.1 | grey, speed 2-58, gravity up to -92; one uses ground colour | dust pushed out from under the pair |
| Ground rings (`ground1`) | `shockwave` x2 (134323380005873, 123667589944968), `WindCre` (71539114081580), `ParticleEmitter` (81647741642420), `wind` x3, `shockwave3/4/9` | 1-2 each | 0.15-2.8 | 0 -> 5-10 | mostly 0.8-0.96 transparent | small 5-10 stud floor rings: this is a 1-on-1 move, not an AoE |

### Second hit (`Release`, emitted at 1.45)

| Role | Emitters (texture) | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| Red streak | `Impact` on `Part` 5.9 ahead (129238107177914) | 1 | 0.07 | 0 -> 2 | #ff1818 -> #340505, speed 44, squash flicker |
| Blood (`extralayer.Blood`, 3.7 ahead at chest height) | `Wave5` (13440561704), `Wave7a` (14829063395), `Blood` (108683847219084), `Impact276`, `Impact283`, droplets (4581839269) x2, flipbook (12878027420), grey `2` | 1-9 each, ~30 | 0.2-1.5 | 0.3-5 | #5e0c0c, #310505, #8b0b0d, #1f0505; LE -1 to -0.11 |
| Bursts | `Burst` x2 (95054017405270, 77626129556378), `3` (18143597709), `Blood` x2 | 2-7 | 0.1-1.4 | 1.9-5.3 | #ff3535 flash cards over dark blood |
| Floor (`ground2`) | `WindVFX` (17613711860) 2 at 22-35 speed, `Sprikle` (14842097696, 8x8) 28, `Extra` (125454357295406), `sadasda`, `Crescents_1`, shockwave, ring | ~35 | 0.15-1.9 | 0.3 -> 4-12.6 | dust and sparkle at the victim's feet |
| Afterimage | `Flashstep` (4704486269) | 1 | 0.05-0.1 | 0 -> 4 -> 0.07 | brightness 0, LE -2, squash 1.95 |

### Victim bleed (`myBlood`, on the victim's Torso, at 1.516)

| Emitter | Texture | Count | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| `LiqA` | 115729846840872 | 2 | 0.36-1.07 | 0.24 -> 0 | #ff091d, LE -0.5, gravity -15.6 |
| `BloodRop` | 15733361026 | 2 + 14/s for 1.65 s (~23) | 0.43-1.07 | 0 -> 0.36 -> 0.21 -> 0 | #93110c, speed 17-23, gravity -9.3 |

Blood colours across the module stay between #1f0505 and #ff091d; the dark tones (#310505, #3a0c0c) use negative LightEmission so they read as liquid, not glow.

## Beams and trails

None. The weapon's own trail (if any) belongs to the weapon system; this module adds only a welded emitter bar.

## Sound

| Sound | Id | Pitch | Volume | When | Parent |
|---|---|---|---|---|---|
| `Lines` | 114060318185092 | 1 | 1 | 0 | caster root |
| `Impact1` | 138293953015099 | 1 | 2 | 0.35 | victim |
| `Impact2` | 114764562570650 | 1 | 0.65 | 1.45 | victim |
| `Impact3` | 133858142626848 | 0.9 | 1 | 1.45 | victim |

The second hit layers two impact sounds (one quieter, one pitched down 10 %) where the first uses a single loud one: the closing hit sounds thicker without being louder.

## Scripting technique

- **Grab-state cancel.** The caster's status folder is watched; if the `Gripping` effect disappears (victim escaped or was interrupted), a flag is raised and each of the four later steps checks it and returns. Already-spawned effects are left to their debris timers. The watcher disconnects itself either on cancel or after the last step.
- **Weapon-agnostic attachment.** The script finds a part named `Blade` anywhere in `WeaponModel` and welds a pre-authored emitter bar to it, so one glint asset serves every sword model that follows the naming rule.
- **Mixed emit paths.** The glint, the bleed use the simple emitter; both hits use the authoring-library path (`ForgeEmit`), which also plays the mesh pairs nested in the models, so the script needs no mesh code.
- **Sounds on the victim.** Impacts are parented to the victim's primary part, so they come from where the hit lands.
- **Placement.** Both hit models are pivoted to the caster's root once; the bleed is parented to the victim's Torso so it moves with the ragdoll or knockback.

Generic weapon-glint attach:

```lua
local function findBlade(weapon: Model): BasePart?
	local direct = weapon:FindFirstChild("Blade")
	if direct and direct:IsA("BasePart") then
		return direct
	end
	for _, item in weapon:GetDescendants() do
		if item:IsA("BasePart") and item.Name == "Blade" then
			return item
		end
	end
	return nil
end

local function attachToBlade(character: Model, fxTemplate: BasePart, lifetime: number): BasePart?
	local weapon = character:FindFirstChild("WeaponModel")
	local blade = weapon and findBlade(weapon :: Model)
	if not blade then
		return nil
	end

	local fx = fxTemplate:Clone()
	fx.Anchored = false
	fx.CanCollide = false
	fx.CFrame = blade.CFrame
	fx.Parent = character

	local weld = Instance.new("Weld")
	weld.Part0 = blade
	weld.Part1 = fx
	weld.C0 = CFrame.Angles(0, math.rad(90), 0) -- lay the emitter bar along the blade's long axis
	weld.Parent = fx

	task.delay(lifetime, function()
		fx:Destroy()
	end)
	return fx
end
```

Generic step-wise cancellable sequence:

```lua
local function runCancellable(steps: { { wait: number, run: () -> () } }, isCancelled: () -> boolean)
	for _, step in steps do
		task.wait(step.wait)
		if isCancelled() then
			return false
		end
		step.run()
	end
	return true
end
```

## Why it works / what to steal

1. **Tell on the weapon, hits in the world, aftermath on the victim.** Glint (0.35-7 studs, welded to the blade) -> two world-space hits -> bleed parented to the victim's torso for 1.65 s.
2. **Two hits with different mesh timing:** 1 s shapes for the thrust (watchable), 0.084-0.1 s shapes for the slam (felt). The contrast makes the second hit land harder.
3. **One mesh that changes shape class:** a 12-stud spear that becomes a 10-stud disc tells "pierce" and "burst" in one layer.
4. **Animate decal HDR colour (x33 -> x2.6)** for a flash that cools into a ring.
5. **Dome-to-ring slam:** 12 x 14 x 12 dome collapsing to a 21 x 3.5 x 21 floor ring in 0.1 s, with start transparency -1 to hold it solid first.
6. **Blood: many small shapes, dark tones with negative LightEmission, 0.05 s after the pierce.**
7. **Sounds on the victim; layer two impacts on the final hit.**
8. **Status-based cancel checked between steps**, so a broken grab does not play a finisher.
9. **Name-based weapon lookup** (`WeaponModel` / `Blade`) so the effect is reusable across weapons.

## Flaws / anti-patterns

- No distance cull on ~95 emitters and 7 mesh pairs.
- No `Victim` nil check before the first impact sound (only the bleed checks it).
- The weld offset is a hard-coded matrix with tiny rotation noise baked in from authoring; a clean 90 degree yaw is all it needs.
- On cancel, spawned meshes and particles are not cleaned, and the glint keeps playing on the blade for up to 3 s.
- The victim bleed uses `Torso`, an R6 part name; on an R15 rig it errors (inferred from the part name).
- Emitter names such as `Emit/Enable`, `sadasda`, `newaddkili` and `1` repeated make editing hard.
- No camera response on either hit; the move relies on another system for screen feedback.

## Gaps

- The library's default duration and curve for mesh pairs without a `Duration` attribute (first-hit pairs) are taken as 1 s ease-out from its attribute defaults; not verified frame by frame.
- Whether a shake or flash is fired for this finisher from the server or hit-react side is not visible here.
