# HollowInnerWorldRise

## 1. What the player sees
A whole building (a map-scale model) pushes up out of the floor at a steady 24 studs per second while two block-sized volumes of dust, flying rubble and 300-560 stud wind rings boil around its base and the camera rumbles continuously. About 0.8 s before it locks into place the dust shuts off and a "settle" sound plays; the rumble stops when it arrives.

Category: **environment** (map set-piece, driven per frame on the client).

Fire params: `Object` (the model to lift), `YOffset` (a negative number: how far below its final pose the object currently sits), plus the dispatcher handle.

## 2. Timeline
Let `D = |YOffset| / 24` seconds (rise duration).

| t (s) | what fires | values |
|---|---|---|
| 0 | Final pose computed: current pivot shifted up by `|YOffset|` | the object is assumed to be pre-sunk |
| 0 | `BuildingRise` dust rig cloned and placed at the object's X/Z on the arena baseplate | 2 identical dust volumes, 20 emitters each, all authored Enabled=true so they stream from the moment they are parented |
| 0 | Continuous screen shake starts | Intensity 16, no duration, no range |
| 0 | Rumble sound at the rig position | 5875117301, speed 0.88, volume 1.2, min rolloff 50 |
| 0 .. D | Every render frame: offset += dt * 24 (clamped at 0); object pivoted to final position + offset, keeping final rotation | linear, frame-rate independent |
| D - 0.83 | Offset reaches -20 studs: settle sound, every emitter/light/beam/trail in the rig disabled | 106304295319571, speed 0.88, volume 1.2 |
| D - 0.83 .. D + ~2.5 | Existing particles live out (longest lifetime 3 s) | dust clears as the top arrives |
| D | Connection dropped, shake fade-out called | |

Total: `D` seconds + ~2.5 s of settling dust. Example: a 120 stud lift = 5.0 s rise, dust off at 4.17 s.

## 3. Camera, screen and lighting
- **Continuous shake, Intensity 16.** Through the shared shaker this is magnitude `16 * 0.05 = 0.8`, roughness 9, fade-in 0.02 s, position influence 0.55 studs, rotation influence 0.18. `Continuous = true` skips the timed stop and returns a stop function, which the module calls when the offset reaches 0. Why this number: impacts in the same project use 30-60 for 0.25-0.4 s; a sustained shake has to be 2-4x weaker than a hit or it becomes nauseating and hides the motion. 0.8 magnitude is a rumble, not a jolt.
- No position or range is passed, so every client that receives the effect shakes regardless of distance. For a map-wide set-piece that is acceptable (inferred: only players inside this arena receive it).
- No light, FOV, blur or colour correction. Scale is carried entirely by sprite size.

## 4. Mesh VFX
None spawned. The "mesh" is the real map object. Its motion:
- Start: final pose minus `|YOffset|` on Y. End: final pose. Linear at 24 studs/s (the source expresses it as 8 * 3 per second).
- Rotation is preserved by splitting the final CFrame into position and rotation and re-composing each frame, so only Y changes.
- Why linear: a rigid, massive object rising at constant speed reads as machinery or geology; an eased tween would read as a UI animation. Why 24 studs/s: about 1.5x walk speed, slow enough to watch, fast enough that a 100+ stud building finishes in 4-6 s.
- Why the -20 stud threshold: 20 studs at 24 studs/s = 0.83 s. Shutting emitters off there means the 0.7-1.2 s lifetime dust is thinning exactly as the building stops, so the stop is visible rather than hidden.

## 5. Particle stack
Rig: `BuildingRise` model with two child models, each one invisible `Dust` part 235.5 x 116.8 x 267.1 studs, centres 255.5 studs apart on X (so the two volumes sit side by side, covering ~490 x 267 studs of floor), part bottom at floor level. Emitters on the part itself emit from the whole box volume; three attachments sit at the floor (51-58 studs below the part centre).

Everything is authored at building scale: sizes 80-560 studs, speeds 250-2700 studs/s, gravity down to -3895. These are a normal character-scale dust kit multiplied by roughly 20x.

All emitters stream (Enabled=true) at their Rate; the EmitCount attributes are present but never used by this module.

| role | name | tex | Rate /s | lifetime | speed / drag / accel | size (studs) | look |
|---|---|---|---|---|---|---|---|
| dirt fountain | ParticleEmitter | 136685689720240 | 6 | 0.7-1.2 (TimeScale 0.6) | 899-2697 / 7 / -3895 | 117 -> 328, Squash 0 -> 2.2 | brown 423b35 -> 5a5048, Brightness 0.3, ZOffset 3.2 |
| dark smoke | ksmoke | 121944251607016 | 2 | 0.5-1.9 | -171..857 / 5 / -212 | 0 -> 130 | LightEmission **-0.35** (subtractive), FacingCameraWorldUp, alpha 0.74 min |
| debris flipbook 4x4 | debris1 | 86470789443452 | 12 | 1.5 | 402-1205 / 5.5 / -857 | 56 -> 79, Squash to 3 | LockedToPart, opaque until 76 % |
| specks | zspec | 118350692098778 | 14 | 0.25-1.25 | 2-585 / - / -773 | 0 -> 151 | LightEmission -1, alpha 0.72-0.79 |
| smoke A | Smoke | 103672747859271 | 6 | 1-2.4 (TimeScale 0.7) | 386-1483 / 8 / -1386 | 15 -> 266 | spread 45, takes ground colour, ZOffset 4.1 |
| smoke B | Smoke | 130176459223491 | 25 | 1-3 (TimeScale 0.7) | 288-1108 / 8 / -1035 | 11 -> 199 | alpha 0.76-0.92 (thin veil), ZOffset 3.5 |
| rocks | Rock | 7250560778 | 25 | 0.5-1.2 (TimeScale 0.67) | 108-283 / 4 / -61 | 10.7 -> 26.6 | LightEmission -0.5, Brightness 15 |
| floor wave | wave | 103720347789341 | 1 | 0.3-1 | ~0 | 0 -> 508 +-127 | flat, RotSpeed 100-350, LockedToPart |
| floor disc | C | 79981964028057 | 1 | 0.4 | ~0 | 182 -> 424 | TimeScale 0 (frozen: effectively a static decal), alpha 0.93 |
| impact wind | Wind | 138417899527423 | 6.7 | 0.1 | 13 | 0 -> 566 | flat disc, alpha 0.86 min: one-frame pressure ring |
| wind rings (a3, 5 emitters) | wind / 10 / Wind | 101781819388545, 106884939369147, 139257608802602, 124141936143566, 80490322358213 | 25, 3, 7, 4, 2 | 0.1-0.83 | 0.2-80 | 0 -> 316-560 | flat, RotSpeed up to 1000, LightEmission 0.3-1 |
| ground spray (5 emitters) | ParticleEmitter / s3 / s2 / Wind | 130176459223491, 133861825046365, 72939281433366, 81647741642420, 100215125866990 | default 10, 25.7, 25.7, 3, 8 | 0.2-3 | 250-1730 radial | 40 -> 150, rings to 442 | radial dust skirts along the floor |

Why these choices
- **Negative LightEmission** on three layers. Subtractive particles darken what is behind them, which gives dust body against a bright skybox where normal alpha smoke would wash out.
- **Gravity of -770 to -3895** with drag 5-8 and launch speeds of 400-2700: particles shoot up tens of studs in the first 0.1 s and fall back hard. Scaled dust must also have scaled gravity or it floats like fog and destroys the sense of mass.
- **Box-volume emission** over a 235 x 267 stud footprint rather than a point: the dust appears everywhere along the building's perimeter with no script work to trace the outline.
- **Low rates (1-25/s) with huge sprites**: about 200 particles alive per volume. Overdraw is the cost at this scale, not count.
- TimeScale 0.6-0.7 on the heavy layers slows them ~1.5x: big things move slowly on screen.

## 6. Beams/trails, sound, scripting
No beams or trails.

Sound
| when | id | settings | why |
|---|---|---|---|
| 0 | 5875117301 (stone grinding / rumble) | speed 0.88, volume 1.2, RollOffMinDistance 50 | pitched down 12 % for size; 50 stud min distance keeps it full volume across the plaza |
| offset = -20 | 106304295319571 (settle / thud) | same | the audio stop cue leads the visual stop by 0.83 s, covering sound travel and reaction time |

Both play from a temporary attachment at the rig position, not on the moving object.

Scripting technique
- Per-frame driver on RenderStepped with `dt` accumulation and a clamp, instead of a tween. That makes threshold events (the -20 mark) trivial to test in the same loop and keeps it exact at any frame rate.
- One-shot latch (boolean) for the threshold event.
- The continuous shake is owned through a returned stop function, called at completion.
- The dust rig is positioned at the object's X/Z and the baseplate's Y (the source then adds half the baseplate Y again, which only makes sense if the baseplate is near Y = 0).

Fresh generic snippet: constant-speed lift with a pre-arrival cue.
```lua
local RunService = game:GetService("RunService")

type LiftOptions = {
	speed: number,          -- studs per second
	cueDistance: number,    -- studs before arrival at which onCue fires
	onCue: (() -> ())?,
	onDone: (() -> ())?,
}

local function liftModel(model: Model, depth: number, options: LiftOptions)
	local final = model:GetPivot() + Vector3.new(0, depth, 0)
	local rotation = final.Rotation
	local remaining = depth
	local cued = false
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function(dt)
		remaining = math.max(remaining - dt * options.speed, 0)
		model:PivotTo(CFrame.new(final.Position - Vector3.new(0, remaining, 0)) * rotation)
		if not cued and remaining <= options.cueDistance then
			cued = true
			if options.onCue then options.onCue() end
		end
		if remaining <= 0 then
			connection:Disconnect()
			if options.onDone then options.onDone() end
		end
	end)
	return connection
end
```
Use: start the rumble and enable the dust before calling; in `onCue` disable emitters and play the settle sound; in `onDone` stop the shake and schedule the dust rig for destruction.

## 7. Why it works / what to steal
- Scale is sold by three things together: sprite size (100-560 studs), heavy gravity, and a weak but sustained shake. Any one alone looks like a normal effect enlarged.
- The effect ends before the motion ends. Cutting emitters 0.83 s early gives a clean reveal.
- Audio is pitched down 12 % and uses a large min-rolloff so it feels environmental, not positional.

Flaws
- The dust rig is never destroyed. It is parented to the debris folder with emitters disabled and stays there for the session; repeated use leaks instances.
- No guard if the object or the connection outlives the map (no check that the object still exists each frame).
- Debug prints left in.
- Shake has no range or position.
- The two dust volumes are fixed in size and spacing; they do not adapt to the object's bounding box.
- EmitCount attributes on every emitter are dead data here (streaming only).

## Rules
1. Move map-scale objects with a per-frame `dt` integrator at constant speed; reserve easing for character-scale props.
2. Keep sustained shakes at a quarter to a half of your hit-shake intensity (here 16 vs 30-60) and always hold a stop handle.
3. Stop emitters one particle-lifetime before the motion ends (here 20 studs = 0.83 s).
4. When scaling a dust kit up N times, scale size, speed and gravity together; lower Rate, do not raise it.
5. Use negative LightEmission layers for dust that must read against bright backgrounds.
6. Emit from a box the size of the footprint instead of scripting many emit points.
7. Pitch environmental sounds down ~10 % and give them a min rolloff of ~50 studs.
8. Destroy the rig a few seconds after disabling it (missing here).

## Anti-patterns seen
- Leaked effect clone (disabled, never destroyed).
- Global, un-ranged continuous shake.
- Hard-coded dependency on a named map folder and baseplate with an infinite wait.
- Debug prints in shipped effect code.

## Gaps
- `YOffset` sign and typical magnitude come from the caller, which is not in this module; negative is implied by the clamp to 0 and the `>= -20` test.
- Whether the dispatcher returns the shake's stop function for a single-table call is assumed from how the module uses the result.
- The pivot of the dust rig (no PrimaryPart) is its bounding-box centre; exact placement relative to the building depends on that.
