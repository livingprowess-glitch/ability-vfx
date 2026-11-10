# WaypointTarget

**What the player sees:** an orange crackling spark knot sits on a placed waypoint (a teleport anchor) for as long as it exists, with a portal-open sound when it appears. The caster alone also sees a translucent force-field sphere grow out of the marker to show the teleport range; when the waypoint expires or is consumed, the sparks stop and the sphere shrinks away in 0.5 s.

**Category:** environment (persistent ability marker / range indicator). Script 86 lines, 27 instances: 1 sound, 1 marker part, 2 attachments, 21 emitters. Companion module `WaypointMarker` supplies the range sphere.

## Timeline

Arguments: `Character` (caster), `Target` (the waypoint Model, must have a PrimaryPart), `Duration` (s), `Range` (studs), `AbilityVariant` (colour variant key).

| t (s) | what fires | values |
|---|---|---|
| 0 | Clone `Marker` (1-stud invisible Neon ball) to the target's PrimaryPart CFrame, parent into the target, weld to the PrimaryPart | scheduled destroy at Duration + 3 |
| 0 | Its 21 emitters are authored Enabled: they start streaming on parent | Rates 3-8/s, one at 275/s |
| 0 | Sound `portal open` on the marker | id 134847459602515, PlaybackSpeed 1.05, Volume 1.15 |
| 0 | Variant colouring applied to the marker tree | recolours the orange `#ff8337` emitters per skin |
| 0 (caster only) | `CreateRange`: ForceField-material ball welded to the PrimaryPart, size 0 -> 2 x Range and transparency 1 -> 0 over 0.35 s (default Quad Out), coloured with the marker colour, variant-coloured | destroyed at Duration |
| Duration, or when the caster's `WaypointMarker` status is removed (first wins) | cleanUp: disable all emitters, tween marker Size -> 0 over 0.5 s, destroy marker 2 s later | idempotent via a flag |
| same (caster only) | range sphere Size -> 0 and Transparency -> 1 over 0.5 s, destroyed at 0.5 s | |

Total: Duration (set by the server) + 0.5 s shrink + up to 0.9 s particle tail.

## Camera, screen and lighting

None. The force-field sphere is the lighting element: the ForceField material renders as an animated, additive-looking shell whose density shows the radius from inside and outside. Why it is caster-only: range is information for the decision-maker; for everyone else a 2 x Range sphere would be clutter and leak nothing useful (inferred).

## Mesh VFX

| layer | shape | material / colour | size | transparency | timing | why |
|---|---|---|---|---|---|---|
| range sphere | Part Ball (no mesh id) | ForceField, marker colour (`#ffaa7f` base, then variant) | 0 -> 2R diameter in 0.35 s, back to 0 in 0.5 s on cleanup | 1 -> 0 in, 0 -> 1 out | grows at spawn, shrinks at end | ForceField material is already mostly transparent with a bright rim, so Transparency 0 still shows the world through it; growing from 0 tells the eye where the centre is |
| marker ball | Part Ball 1 stud | Neon `#ffaa7f`, Transparency 1 | 1 -> 0 on cleanup | never visible | | only an emitter carrier and colour source; the size tween does nothing visible (attachments sit at its centre) |

## Particle stack

All emitters are Locked to the marker, coloured `#ff8337` (orange), and stream at Rate instead of bursting; `EmitCount` attributes exist but the script never calls the emit helper.

| role | emitters | tex | Rate (/s) | life (s) | size | speed / drag | Brightness / LE | notes |
|---|---|---|---|---|---|---|---|---|
| crackle core | `Shard2` | 16090738601 (4x4, 4.3 fps) | 275 | 0.01-0.13 x TS 0.65 | 0 -> 1.29 -> 0.72, Squash 0.15 -> 3 | 49-80 / 10.8 | 15 / 1 | VelocityParallel, random spread, EmissionDirection Left; about 15-20 alive at once: a constant sizzling ball about 1.5 studs across |
| crackle core | `Shard2` (twin) | 16090738601 | 3.24 | same | 0 -> 1.41 -> 0 | same | 15 / 0.4 | |
| pulses | `Aura32` x3 | 117657940661936 (2x2, 22 fps), 138155301871774 (4x4) | 3 each | 0.11-0.17 | 0 -> 3.9 (+-1) | 0.03-0.74 / 6.7 | 35 / 0.4-1 | VelocityPerpendicular, opaque until 0.26 then cut to 0.9: a 2-frame pulse 3 times per second |
| flashes | `Imps` x4 | 87154945076020, 89556028133835, 87213431126269, 103380308213829 | 3 each | 0.05-0.65 | 0.3-5.7 | 0-65 / 4-6.7 | 0-36 / 0-1 | one shrinking 5.7 -> 1.3 star (0.05-0.07 s), one radial spark fan (11 per burst, Speed 26-65) |
| rings | `shockwave` x5, `shockwave_out_2` | 114681073274543, 11820076505 | 3-6 | 0.08-1.0 x TS 0.55 | 0 -> 2.5-4.5 | 0-0.23 | 0-25 / -2 to 1 | `shockwave_out_2` is a dark twin (LE -2, Brightness 0) |
| wind | `wind` x4 | 111887319306165, 117393586941131, 119917415602217 | 3 each | 0.14-0.91 | 0 -> 3.1-5.6 | 0.5-19.5 / 4-6.7 | 5-35 / 0.5-1 | two spin at RotSpeed -785 to -4228 deg/s: a whirling core |
| accents | `Dusty Impact`, `Spiked Right Impact 2`, `Star31` | 10198439352 (4x4), 14379746490 (4x4), 8905832887 | 8.1, 6, 6 | 0.07-0.76 | 1.5-5.4 | 0-16 | 11-15 / 0.3-1 | `Star31` RotSpeed 433, ZOffset 2 |

Every emitter except `Star31` has ZOffset -1 to -1.1, pushing the stream slightly behind whatever it is attached to so the waypoint model stays in front (inferred).

## Beams / trails

None.

## Sound

`portal open` id 134847459602515, PlaybackSpeed 1.05, Volume 1.15, once at spawn. No loop and no end sound.

## Scripting technique

- **Persistent effect = Enabled emitters + weld + two exit paths.** The marker is welded into the target model, so it moves and is destroyed with it. Exit is whichever comes first: the `Duration` timer or the removal of the caster's status entry (`Status.ChildRemoved` and a status check). A `cleanedUp` flag makes the cleanup idempotent.
- **Graceful stop:** disable emitters (live particles finish their 0.01-1 s lives), shrink, destroy 2 s later.
- **Local-only information layer:** the range sphere is created only when the local player is the caster.
- **Variant colouring** is a shared call that recolours a tree for a cosmetic variant; the range sphere copies the marker's colour after recolouring.

```lua
local TweenService = game:GetService("TweenService")

-- A persistent marker with an owner-only range sphere and a single idempotent cleanup.
local function showWaypoint(owner: Player, anchor: BasePart, template: BasePart, duration: number, range: number,
	endedSignal: RBXScriptSignal)
	local marker = template:Clone() -- emitters authored Enabled
	marker.CFrame = anchor.CFrame
	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = anchor, marker
	weld.Parent = marker
	marker.Parent = anchor

	local sphere: Part? = nil
	if owner == game.Players.LocalPlayer then
		sphere = makeRangeSphere(anchor, range, marker.Color) -- ForceField ball, 0 -> 2R in 0.35 s
	end

	local done = false
	local connection: RBXScriptConnection
	local function cleanUp()
		if done then return end
		done = true
		connection:Disconnect()
		for _, item in marker:GetDescendants() do
			if item:IsA("ParticleEmitter") then item.Enabled = false end
		end
		task.delay(2, marker.Destroy, marker)
		if sphere and sphere.Parent then
			TweenService:Create(sphere, TweenInfo.new(0.5), { Size = Vector3.zero, Transparency = 1 }):Play()
			task.delay(0.5, sphere.Destroy, sphere)
		end
	end
	connection = endedSignal:Connect(cleanUp)
	task.delay(duration, cleanUp)
end
```

## Why it works / what to steal

1. A long-lived marker should be a low-rate stream (3-6 particles/s per layer, lives 0.05-1 s) with one high-rate tiny crackle layer (275/s, life under 0.13 s): it stays alive-looking at low cost and never builds into fog.
2. Opaque-then-cut transparency (0 until 26% of life, then 0.9) on pulse sprites gives a hard 2-frame blink 3 times per second: reads as energy, not smoke.
3. Show range with a ForceField sphere that grows from 0 to 2R in 0.35 s, only for the owner.
4. Two exit paths (timer and server status) behind one idempotent cleanup.
5. Stop by disabling emitters, not destroying, so the effect fades over its particle lives.

## Flaws / anti-patterns

- The `Status.ChildRemoved` connection is only disconnected on the status path; when the timer path fires first it stays connected until the character is destroyed.
- The marker's size tween to 0 has no visible effect (the part is invisible and attachments do not move): wasted tween.
- `EmitCount` attributes on emitters that are never emitted (leftover authoring data).
- The range sphere is destroyed at exactly `Duration` by the debris timer while the cleanup tween also starts at `Duration`, so on the timer path the 0.5 s shrink can be cut off.
- No distance cull; a marker streams for its full duration on every client.

## Gaps

- `ApplyVariantColoring` internals (which properties it rewrites) were not read.
- The waypoint `Target` model itself is created elsewhere.
