# NotMyType

## 1. What the player sees
The character's weapon vanishes and a small animated centipede creature appears welded on the shoulder, spits green
liquid, and music starts; the weapon fades back in, then the ground at the feet churns for a full second (dust, grey
smoke, red-hot sparks and streaking red line specks) under a rapid camera rattle, and the sequence ends with a blue
glass-shard burst and a heavier shake at 2.4 s. Category: **summon / showcase (pet spawn with ground eruption), a
taunt-style self-centred effect** (inferred: no hit logic or projectile in the module).

Fire params: `Character` only. Uses the dispatcher's generic `Tween` effect and shared helpers.

## 2. Timeline (seconds from Fire)

| t | what fires | values |
|---|---|---|
| 0 | every visible part of the character's `WeaponModel` set to transparency 1; original values stored | |
| 0 | `CentipedeHollow` model cloned, pivoted to Torso, parented to the character, welded to Torso with offset (-0.65, +1, 0) and -60 deg yaw | destroyed at 3.917 |
| 0 | pet animation `NotMyTypePet` played on its AnimationController | asset in shared animations (content not extracted) |
| 0 | Sound `Music` on root (id 106150352580665, vol 1) | |
| 0 | two `slashNew` emitters parented to the Right Arm, streaming | disabled at 3.417, destroyed at 5 |
| 0.65 | Sound `Worm` on root (id 124277180088599); `Spillage` burst 25 from the pet's mask | |
| 0.65 -> 1.0 | weapon parts tween back to their stored transparency over 0.35 s (Sine InOut), then snapped exactly | |
| 0.9 -> 1.25 | parts named `Blade` do the same 0.25 s later | |
| 1.183 | `temp` part at root CFrame in the debris folder; **all its emitters Enabled = true** (stream at their Rate) | cleanup 5 s |
| 1.183 -> 2.183 | shake loop: 10 shakes, each Duration 0.1, Intensity 75, Range 10, 0.1 s apart | |
| 2.183 | `temp` emitters disabled | |
| 2.4 | shake Duration 0.4, Intensity 75, Range 10 | |
| 2.4 | `Glah` part at root CFrame, all emitters burst | cleanup 5 s |
| 3.417 | music volume tweened to 0 over 0.75 s; every pet part tweened to transparency 1 over 0.5 s; `slashNew` off | |
| 3.917 | pet destroyed | |
| ~4.2 | music silent | |
| up to 5.6 | last Glah crack shards (life to 3.2 s) | |

Total about 4.2 s readable. All waits are fixed seconds: they are hand-matched to the music and the character's
animation (0.65, 1.183, 2.4, 3.417 are not round numbers) (inferred).

## 3. Camera, screen, lighting
- **Rumble:** ten back-to-back 0.1 s shakes at Intensity 75 (shake magnitude 75 x 0.05 = 3.75, roughness 9, 0.02 s
  fade-in) for 1 s while the ground churns, then one 0.4 s shake at the same intensity on the final burst. Range 10:
  only a local player within 10 studs of the caster (in practice the caster) feels it. Restarting short shakes every
  0.1 s produces a buzzing rumble rather than one long sway, and each restart adds a small kick (inferred from the
  shake helper). The high intensity is tolerable because only the owner gets it.
- No flash, colour correction, lights or FOV.

## 4. Mesh VFX
No Start/End mesh layers. The "mesh" content is a rigged creature:
- `CentipedeHollow`: an invisible root (1.2 x 0.36 x 1.2), 13 MeshParts chained by Motor6Ds (head, two antennae,
  upper/lower jaw meshes 14025642983 / 14025642829 with a SurfaceAppearance colour map 14025632985, neon eye mesh
  14076147659 #da8541, body segments and tail 14356646454-14356646609 in #aa00aa), about 4.3 studs long.
- Welded to the Torso 1 stud up and 0.65 studs left, turned 60 deg: it sits on the shoulder facing slightly forward,
  visible from behind the caster in third person.
- Exit: every direct child BasePart fades to 1 over 0.5 s, destroyed 0.5 s later. Note the fade loop only touches
  direct children, so the neon `Eyes` part (a grandchild) stays visible until destroy.

## 5. Particle stack

### Pet and arm
| emitter | tex | count / mode | life | values | why |
|---|---|---|---|---|---|
| Spillage (pet mask) | 16972459124 (4x4 flipbook) | burst 25 | 0.16-0.5 | dark green #005500, speed 6-50, drag 10, gravity -25, size 0.5 -> 2.6 -> 0.5, VelocityParallel | a drooling spit: fast out, braked, falls |
| slashNew x2 (Right Arm) | 93406095831379 | stream, rate 24.5 each, for 3.4 s | 0.05-0.11 | black, Brightness 55, speed -24 to +30, LockedToPart, size 0 -> 0.9 -> 0 | tiny black flickers on the arm during the whole showcase (inferred: an energy-crackle accent) |

### Ground churn (`temp`, streamed 1 s, attachments 2-3.4 studs below root = at the feet)
All rates are per second while enabled, so 1 s of streaming emits roughly the Rate value.
| role | emitters | tex | rate | life | values |
|---|---|---|---|---|---|
| ground wind | Wind x2, Wind/Shockwaves/Wind1 (attachment rotated 90 deg, flat) | 15516389398, 15516392140, 15380148205, 15380148703 | default 0 or 4 | 0.3-1.6 | sizes 0 -> 7-11 studs, alpha 0.8+ |
| grey smoke | Smoke, Smoke2 x3, Smoke3, smoke, Smoke x2, Dust x2, Linger, Smoke2 | 113742813325973, 16867356453, 96591270925023, 13717823765, 116686317011720, 116535655897049, 113119385993909, 14945509165 | 8-25 | 0.15-1.43 | speed 8-67 sideways (EmissionDirection Left, spread 0-180), drag 3-10, sizes 1 -> 3-5 |
| hot sparks | rubble sparks 2, MainLines2, spark sprite | 14703705841, 11037518097, 16879797476 | 15, 135, 25 | 0.1-1.25 | Brightness 30-150, #64190d / #ff4d17 / #ff4f23; MainLines2 speed 27-109 with gravity -63; one with LightEmission -5 |
| line specks | LineSpecs x6, 2 hit flashes | 95747341673881, 94202090294356, 104365744464209 | 15 each | 0-0.2 | speed 228, drag 14-68, accelerations of +-290 to +-920 studs/s^2 on different axes: each emitter bends its streaks a different way, so straight-launched sparks curl like grinding metal |
| crescents / rings | cresc x3, sma, wind x2, gs, cresce1 | 17409991165, 17440856011, 17410127065, 17440867886, 17454377530, 17554978199 | 2-12 | 0.06-0.84 | grey #7f7f7f, size up to 6-10 |
| soft swirls | spn, smooth, trans, extra, wind, shard sockwave | 14850595833, 14902601560, 9163249315, 139474473857712, 15254061120, 14378454717 | 3-36 | 0.3-1.6 | alpha 0.66-0.87 at birth |
| debris | Rocks x2, rocks_groundcolor, Shard2 x2 | 15319203300, 117426125902934, 16090738601 | 0-255 | 0.01-2 | brown-grey #4c4642 / #665c54 / #988d83, gravity -16 to -22; Shard2 rate 255 = a dense spray of 0.14 s chips |
| blue crescents | cres2, Crescent x2 (EmitDelay 0.48 has no effect here), cres3 x2, Slash, Spec | 15525564711, 15081702105, 15520052279, 14789777643, 16879575363 | 4-75 | 0.05-2 | #5e8ce2 / #3856ff, Brightness 5-25 |
| dust | SM1, WREVAMP, Extra x2, smoke x2, Specs, spec2 | 136883146268201, 115708632823754, 84011486103950, 124323460160144, 14795103410 | 3-55 | 0.24-2.07 | warm greys |

Because the part is enabled rather than burst, `EmitCount`, `EmitDelay` and `EmitDuration` attributes on these
emitters are ignored; only `Rate` matters.

### Final burst (`Glah`, 11.7 x 9.3 x 8.7 volume at the root, burst at 2.4)
| role | emitters | tex | count | life | values |
|---|---|---|---|---|---|
| glass shards | Glass1 x3, glass, crack, rcarck | 17849514750 (8x8), 13413826512, 13897027155, 15706775800 | 5, 5, 15, 8, 19, 18 | 0.15-3.2 | light blue #5cc6ff -> #c9efff, speed 12-58, gravity -132 / -263 (they fall fast), Brightness 6-55 |
| flash | Flash x2, Impact, cres1 | 9710916533, 10556525755, 16151326058, 15380148205 | 2, 2, 15, 6 | 0.05-1.2 | #457dff, one with Brightness 70 and LightEmission -1 (saturated, not white), size 0 -> 7.3 -> 0 in 0.1 s |
| implosion | inwards x3, `2`, `1`, Glow x2, Extra | 138855167249705, 137435337869930, 87268663993053, 14185397491, 14185392863, 16924687261, 14316341188 | 1-15 | 0.05-0.93 | #1c60ff; inwards sprites shrink 14 -> 1.3 and 13 -> 0 in 0.1-0.17 s, `2` shrinks 23.6 -> 0: the burst is drawn as a collapse |
| vortex core | Vortex4 x4 (black ones LightEmission -2.5), BlackShock, Specs, Spec, C1 x3, Color x2, Flat3d, Rays, Spinny | 12396278345, 12920347077, 14962423612, 10672228547, 17826438728, 17702861925, 10213978205, 14973797453, 87056908496999, 86764617424461 | 1-8 | 0.09-0.83 | negative speeds (-24 to -5.5) pull sprites inward; C1/Color sparks at 27-250 studs/s with drag 10-42, Brightness 27.5 |
| outer glow and waves | Flare, Glow x2, Wave, Wind1, Circle | 17478678301, 6736814308, 6679618752, 11646725448, 15380148205, 867619398 | 1-7 | 0.05-0.58 | #5392ff; a 22 stud glow for 0.14-0.21 s |
| shrapnel | Triangles, RoughAura x2, DotsRotating, Spike, Shards2, 25 | 13897027155, 13751934467, 12473103355, 119476231895934, 12780347743, 7216854591 | 10-25 | 0.06-1.42 | speed up to 130; Spike drag 399 (stops instantly) |
| smoke and dust | Smoke, Dust, Dust2 x2, wind x5 | 18118931443, 115708632823754, 95752524558827, 74406026456360, 94660750010418, 85563186076856, 111453160791180, 95143770508905 | 1-6 | 0.05-1.6 | grey, ground attachment 4.8 below with the attachment flipped |

About 300 particles in one frame, mostly blue, after a second of red-orange-grey streaming: the colour change itself
marks the end beat.

## 6. Sound
`Music` starts at 0 and is faded out over 0.75 s at 3.417, which ends the move audibly; `Worm` adds the creature's
cue at 0.65 with the spit. No dedicated sound for the 2.4 s burst inside this module.

## 7. Scripting technique
- **Hide-and-restore the weapon.** Store each visible part's transparency in a table, set to 1, then tween back to the
  stored value and snap it exactly after the tween (guards against interrupted tweens). Blades restore 0.25 s later
  so the hilt reappears first.
- **Attached creature.** Clone a rigged model, play an animation on its AnimationController, weld its root to a body
  part with an authored offset, schedule its own fade and destroy.
- **Enable-for-duration vs burst.** The ground churn is turned on and off (a 1 s stream), the finish is burst.
- **Shake loop** as repeated short shakes.

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function hideModel(model: Instance): { [BasePart]: number }
	local saved: { [BasePart]: number } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			saved[d] = d.Transparency
			d.Transparency = 1
		end
	end
	return saved
end

local function restoreModel(saved: { [BasePart]: number }, duration: number, lateNames: { [string]: number })
	for part, value in saved do
		task.delay(lateNames[part.Name] or 0, function()
			if not part.Parent then
				return
			end
			TweenService:Create(part, TweenInfo.new(duration), { Transparency = value }):Play()
			task.delay(duration, function()
				part.Transparency = value -- exact final value even if the tween was overridden
			end)
		end)
	end
end

local function attachCompanion(template: Model, bodyPart: BasePart, offset: CFrame, anim: Animation, life: number): Model
	local pet = template:Clone()
	pet:PivotTo(bodyPart.CFrame * offset)
	local weld = Instance.new("Weld")
	weld.Part0 = bodyPart
	weld.Part1 = pet.PrimaryPart
	weld.C0 = offset
	weld.Parent = pet.PrimaryPart
	pet.Parent = bodyPart.Parent
	local controller = pet:FindFirstChildOfClass("AnimationController")
	if controller then
		local animator = controller:FindFirstChildOfClass("Animator") or Instance.new("Animator", controller)
		animator:LoadAnimation(anim):Play()
	end
	task.delay(life, pet.Destroy, pet)
	return pet
end

local function rumble(shake: (number, number) -> (), pulses: number, interval: number, intensity: number)
	task.spawn(function()
		for _ = 1, pulses do
			shake(interval, intensity)
			task.wait(interval)
		end
	end)
end
```

## 8. Why it works / what to steal
- Clear three-beat structure on a music bed: reveal (0-1.2 s), build (1.2-2.2 s churn + rumble), payoff (2.4 s blue
  burst), outro (3.4-4.2 s fades).
- Colour script: green spit -> red/orange/grey ground -> blue glass. Each beat owns a hue.
- The burst is drawn as an implosion (shrinking sprites, negative speeds) plus falling glass: unusual and readable.
- Hiding the weapon while the companion is on screen avoids clutter at the shoulder.

Flaws: no cancellation (if the move is interrupted the pet, music and churn still play); no distance culling for a
~1,000-particle effect; weapon restore uses parts captured at Fire time and can fight other effects that change
weapon transparency; the pet's eyes (grandchild) are not faded; the churn emitters' burst attributes are dead data;
the top-level `Spillage` and `slashNew` templates also exist as dead copies; music is a plain world sound with no
roll-off settings in the template.

## Rules
1. Put long showcase moves on a music bed and end them with a volume fade (0.75 s), not a cut.
2. Hide props that would clash with a summoned companion; restore with a tween plus an exact snap, sub-parts staggered.
3. Weld companions to a body part with an authored offset, play their own animation, fade then destroy 0.5 s later.
4. Use a 1 s enabled stream for a "build" beat and a single burst for the payoff.
5. Rumble = repeated 0.1 s shakes; finish with one longer (0.4 s) shake at the payoff.
6. Change the dominant hue at each beat.
7. Give heavy owner-only camera effects a small range (10 studs).

## Anti-patterns seen
- No interrupt handling on a 4 s sequence.
- Fading only direct children of a model.
- Burst-style attributes on emitters that are only ever enabled.

## Gaps
- The pet animation's keyframes and the music content are not in the extract; the reason for the exact beat times
  (0.65, 1.183, 2.4, 3.417) cannot be confirmed beyond being authored to them.
- Whether the server applies any gameplay at 2.4 s is not visible here.
