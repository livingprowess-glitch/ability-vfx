# LeichterSturm

## 1. What the player sees
The archer flashes blue at the chest, then holds a sustained muzzle effect 4.5 studs in front of the body (rings, darts and flame tongues streaming forward) while small blue ring-bursts with black-and-white smoke pop at random points in a 16 x 14 x 28 stud box ahead, one per hit, each with its own shot and explosion sound. It is a rapid-fire volley rendered as "muzzle + scattered impacts" with no visible projectiles.

Category: **projectile (rapid-fire volley / channel)**.

Fire params: `character`, `fireDur` (seconds of firing), `hits` (number of bursts), `moveSpeed` (animation speed multiplier for the wind-up), `drawString` (a Beam: the bow string). The burst interval is `fireDur / hits`.

## 2. Timeline
| t (s) | what fires | values |
|---|---|---|
| 0 | Temporary attachment in the root part; `Start` emitter cloned into it and emitted | 1 particle, blue 0055ff, 12.3 studs, 0.28 s; attachment removed at 1 s |
| 0.26 / moveSpeed | Wind-up wait ends. If the character no longer has the `MoveActive` status the effect stops here | cancel check |
| T0 = 0.26 / moveSpeed | Bow-string beam transparency tweened 0 -> 1 over 0.5 s | string "dissolves into the shots" |
| T0 | `RapidFire` part cloned 4.5 studs in front of the root, pitched -90 degrees so its local +Y points forward; recoloured to the player's personal colour; welded to the root | debris timer 10 s |
| T0 | `Start` attachment burst | 6 emitters: 7+7+7+7+1+14 = 43 particles |
| T0 | The 13 stream emitters parented directly to the part are authored enabled, so they begin streaming immediately | (a redundant enable loop runs at T0 + 0.1) |
| T0 + k * fireDur/hits, k = 0..hits-1 | One burst: `Explosion1` attachment cloned to a random local position, each of its 16 emitters emits half its EmitCount (~33 particles); shake; shot sound at the root; explosion sound at the burst | position X -8..8 (side), Y 1.5..30 (forward), Z -7..7 (up/down) |
| T0 + fireDur | Stream emitters disabled; part scheduled for destruction 5 s later | |
| T0 + fireDur + 2 | last smoke gone (lifetime up to 2 s) | |

Total: `0.26/moveSpeed + fireDur`, plus 2 s residue; cleanup at +5 s (or 10 s after T0, whichever comes first).

## 3. Camera, screen and lighting
- Per-burst shake: Duration 0.25, Intensity 15, Range 15, positioned at the burst. Shaker magnitude `15 * 0.05 = 0.75`. It only reaches players within 15 studs of that burst, so the shooter (6-35 studs behind) usually feels little and the target feels each hit. Why so small: the bursts arrive every `fireDur/hits` seconds (typically well under 0.25 s), so shakes overlap; at 0.75 magnitude the stack reads as a rattle instead of throwing the camera.
- No lights, flashes or post effects. Brightness on the sprites does the work: 5-25 on rings and darts, 100 on the `Arrow` streak.

## 4. Mesh VFX
None. The carrier is an invisible part 15.3 x 0.9 x 12.1 studs. Its orientation matters: pitched -90 degrees about X so local +Y is the firing direction and local Z is world up. That lets every emitter use plain Top/Bottom emission for forward/back, makes VelocityPerpendicular discs face down the firing line (they read as rings seen edge-on from the side and as full circles from the target), and makes the random burst position a simple local Vector3 (Y = distance).

## 5. Particle stack
All layers are one hue (356bff / 2e4dff / 4a74ff) before the per-player recolour.

### Wind-up flash (on root)
| tex | n | life | size | notes |
|---|---|---|---|---|
| 13768810492 | 1 | 0.28 | 0 -> 12.3 (7 %) -> 12.2 (41 %) -> 0 | Brightness 25, LE 1, RotSpeed 350, ZOffset 3.5 (drawn in front of the body), LockedToPart, opaque to 78 % |
Why: a single spinning star that snaps to full size in 0.02 s and shrinks. It is the "armed" tell, 0.26 s before the volley, long enough to react to.

### Muzzle burst (`Start` attachment, once at T0)
| name | tex | n | life | size | notes |
|---|---|---|---|---|---|
| GroundMAIN x3 (4x4 flipbook) | 13378639290 | 7 each | 0.3 / 0.1 / 0.1 | 5.2 -> 10; 4.2 -> 6.9 -> 0; 3.9 -> 5.8 -> 0 | disc shape, spread 360, VelocityParallel, Squash up to 1.95, Brightness 10: radial spikes |
| GroundMAIN | 13378909644 | 7 | 0.1 | 0 -> 3.2 -> 0, Squash 2.8 peak | thinner spikes |
| Ring2 | 15314598587 | 1 | 0.3 | 3 -> 10 | LE 0.35 (the solid ring) |
| Ring3 | 15953595361 | 14 | 0.3 | 7.4 -> 12.4 | LE 1, random rotation: 14 overlapped copies make a dense bright ring |

### Sustained muzzle streams (13 emitters on the part, running for fireDur)
| name | tex | Rate /s | life | speed | size | notes |
|---|---|---|---|---|---|---|
| Arrow | 18400567565 | 10 (default) | 0.15 | 0-25 forward | 1.5 -> 11.4, Squash 0.15 -> -3 | **Brightness 100**, alpha 0.56 -> 1, VelocityParallel, disc shape: thin needles that are the "arrows" |
| DOTS | 8511527728 | 10 | 0.1-0.175 | 134-268 | 0 -> 2.8 -> 0 | Brightness 25, spread 20: tracer dots covering 13-47 studs |
| DotBig x2 | 17822565284, 17636090618 | 10 | 0.1-0.15 | 134-325 | 0 -> 1.6 / 2.6 -> 0 | Brightness 20, VelocityInheritance 1, RotSpeed +-400 |
| Flame (4x4, 60 fps) | 17440139949 | 10 | 0.1-0.2 | 37, drag 20 | 1.5 -> 5.5, Squash to 4.3 | ZOffset -3: flame tongues behind the rest |
| GroundMAIN | 13378639290 | 10 | 0.1 | ~0 | 2.1 -> 6.25 -> 0 | radial spikes, continuous |
| AirBreath (4x4, 31 fps) | 17820889111 | 10 | 0.2 | ~0 | 0 -> 7 -> 6.4 | alpha 1 -> 0 -> 1 (fades in and out) |
| Flare1 | 10598374841 | 10 | 0.3-0.5 | ~0 | 0.48 until 43 %, **6.4 at 50 %**, 0 by 56 % | a size spike in the middle of life = a blink |
| RingStar | 17317368055 | 10 | 0.4 | ~0 | 3.4 -> 6.4 -> 5.3 | |
| Ring2 | 15314598587 | 12 | 0.1-0.2 | ~0 | 0.75 -> 3.9 -> 0 | |
| Ring1 (30 fps) | 17783555829 | 12 | 0.1-0.15 | ~0 | 4.2 -> 7.9 | alpha 0.78 min |
| Ring3 | 15953595361 | 10 | 0.4 | ~0 | 5.7 -> 6.2 -> 0 | |
| SmokeRings (4x4, 32 fps) | 16867548275 | 12 | 0.2 | ~0 | 0 -> 8.1 -> 14.8 | Brightness 10 |

About 135 particles per second, all with lifetimes of 0.1-0.5 s, so only 20-30 are alive at once. Why: a channelled muzzle needs to look busy and change every frame, and short lifetimes at 10-12/s give a new ring every ~0.09 s, close to a believable fire rate, without accumulating overdraw.

### Hit burst (`Explosion1`, half counts, once per hit)
| name | tex | emitted | life | size | notes |
|---|---|---|---|---|---|
| Ring2/3/4/5 (4x4) | 15314598587, 18321991718, 18322160737, 15314650876 | 1 each | 0.1-0.2 | 1.3-2.2 -> 6.3-11.2, +-3.3-5.8 | Brightness 5-20, spread 360 so each ring faces a random direction |
| GroundMAIN x4 | 13378639290, 13378909644 | 1 each | 0.1-0.2 | 4 -> 6.5-8.3 -> 0 | spikes |
| Air x4 | 14329791140 (4x4), 10859315454 | 2 each | 0.5-2 | 0 -> 7.6-22 (envelope up to +-18) | **black colour with LightEmission 1**, drag 6, speed 8-47, RotSpeed +-100, alpha 0.79 min |
| AirMain | 14329791140 | 2 | 0.5-1.5 | 0 -> 9.6 | black, LE 0 |
| Smoke x3 | 17574492741, 12441202218 (8x8), 17573019556 | 5 each | 0.6-2 | 2.5-5 -> 6-12 -> 4.5-9 | white, alpha 0.94 min (very faint), speed 4-120, drag 7 |

The bright part of each burst is over in 0.2 s; the faint smoke lingers up to 2 s so that after several hits the firing zone is hazed, showing where the volley landed.

## 6. Beams/trails, sound, scripting
**Beam**: the bow string is an existing Beam passed in by the caller. The dispatcher's beam tween drives a number from 0 to 1 over 0.5 s and writes it as a flat transparency each render frame. Fading the string as the firing starts hides the fact that no arrows leave it.

**Sound**
| id | settings | when | where |
|---|---|---|---|
| 4329398216 (gatling shot) | speed 1.3, volume 0.7 | every hit | at the shooter's root position |
| 18607023975 (explosion) | default | every hit | at the burst position |
Two sounds per hit at two positions gives a stereo "shot here, impact there" pair. The shot is pitched up 30 % to shorten it so repeats do not smear.

**Scripting technique**
- The Fire function itself yields: one wait for the wind-up and one per hit. The burst cadence is data-driven (`fireDur / hits`), so the same module serves any fire rate.
- Cancel check via a status child on the character after the wind-up (not re-checked inside the loop).
- Follows the character with a WeldConstraint from root to the carrier part (part unanchored first).
- Scatter: clone a template attachment, set a random local Position inside the carrier's space; the weld keeps bursts relative to where the character is aiming at that moment.
- Bursts emit `EmitCount / 2`: the rig was authored for a bigger single explosion and is reused at half density for rapid fire.
- Personal colour: the helper recolours the whole carrier to the player's chosen colour.
- Cleanup: the carrier owns everything (burst attachments are parented to it), so one destroy clears all.

Fresh generic snippet: data-driven volley with scattered bursts.
```lua
type VolleyParams = {
	root: BasePart,
	carrierTemplate: BasePart,   -- has stream emitters and a "Burst" attachment template
	duration: number,
	hits: number,
	isActive: () -> boolean,
}

local rng = Random.new()

local function playVolley(p: VolleyParams)
	local carrier = p.carrierTemplate:Clone()
	carrier.CFrame = p.root.CFrame * CFrame.new(0, 0, -4.5) * CFrame.Angles(-math.pi / 2, 0, 0)
	carrier.Anchored = false
	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = p.root, carrier
	weld.Parent = carrier
	carrier.Parent = workspace.Debris

	local function setStreams(on: boolean)
		for _, child in carrier:GetChildren() do
			if child:IsA("ParticleEmitter") then child.Enabled = on end
		end
	end
	setStreams(true)

	local burstTemplate = carrier:FindFirstChild("Burst") :: Attachment
	local interval = p.duration / p.hits
	for _ = 1, p.hits do
		if not p.isActive() then break end
		local burst = burstTemplate:Clone()
		-- local +Y is forward because of the -90 degree pitch
		burst.Position = Vector3.new(rng:NextNumber(-8, 8), rng:NextNumber(1.5, 30), rng:NextNumber(-7, 7))
		burst.Parent = carrier
		for _, e in burst:GetChildren() do
			if e:IsA("ParticleEmitter") then
				e:Emit(math.max(1, math.floor((e:GetAttribute("EmitCount") or 2) / 2)))
			end
		end
		task.wait(interval)
	end

	setStreams(false)
	task.delay(5, carrier.Destroy, carrier)
end
```
(The snippet re-checks the active flag every hit, which the original does not.)

## 7. Why it works / what to steal
- **No projectiles.** At high fire rates, individual arrows are invisible anyway. Muzzle stream + tracer dots at 134-325 studs/s + random impact pops is cheaper and reads better.
- **One hue, wide brightness range** (5 to 100). The Brightness 100 needles are the focal layer; rings at 5-10 are the bed.
- **Black additive smoke** (colour 000000 with LightEmission 1 renders almost invisible, plus a non-additive black twin) gives a dark core that makes the blue rings pop without adding grey.
- **Pitched carrier** turns a 3D scatter problem into a local Vector3.
- Wind-up tell (0.26 s) is scaled by animation speed, firing duration is not.

Flaws
- Cancelling mid-volley does not stop the loop: bursts, sounds and shakes continue for the full `fireDur` because the status is only checked once.
- If the character dies and the root is destroyed, the loop still runs and indexes the carrier.
- `EmitDelay 0.1 / EmitDuration 1` attributes on the stream emitters and `EmitDelay 0.35` on the burst emitters are ignored (the script enables and emits directly), and the 0.1 s "enable" pass is redundant because the emitters are authored enabled.
- Halved odd counts become fractional (5 -> 2.5, 3 -> 1.5); the engine truncates.
- The expression used as a fallback for a missing EmitCount can never apply (a missing attribute would error before the fallback).
- Burst smoke is not ground-aware: bursts can appear in mid-air or inside walls since positions are random in a box, not raycast.
- One emitter (stream `Ring3`) has EmitCount 0 (harmless here).

## Rules
1. For rapid fire, render muzzle stream + scattered impact pops; skip per-shot projectiles.
2. Derive burst interval from `duration / hits` passed by the caller; do not hard-code a fire rate.
3. Pitch the carrier so local +Y is the firing direction; scatter in local space.
4. Keep stream lifetimes at 0.1-0.5 s with Rate 10-12 so alive counts stay under ~30.
5. Per-burst shake: small (15), short (0.25 s), tightly ranged (15 studs) and positioned at the burst.
6. Play the shot sound at the shooter and the impact sound at the burst, shot pitched up ~1.3x.
7. Give a 0.25 s single-sprite tell before any sustained attack, scaled by animation speed.
8. Re-check the cancel condition every iteration of a yielding loop.
9. Parent burst clones to the carrier so one destroy cleans everything.

## Anti-patterns seen
- Cancel flag checked once before a long yielding loop.
- Authoring attributes (EmitDelay, EmitDuration) that the driving script silently ignores.
- Redundant enable pass and unused requires/raycast params.
- Fractional emit counts.

## Gaps
- Whether the carrier template is authored anchored is not in the extract (the script un-anchors it explicitly).
- Typical `fireDur`, `hits` and `moveSpeed` values come from the caller and are not in this module.
- The beam's own look (the bow string) lives on the weapon, not here.
