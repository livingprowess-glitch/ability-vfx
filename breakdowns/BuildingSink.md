# BuildingSink

## 1. What the player sees
A destroyed building does not vanish: it slides straight down into the ground, slowly at first and accelerating,
while a wall of brown-grey dust, smoke and rubble boils out of its footprint and the camera rumbles. Just before
the roof disappears there is a second, harder jolt with a flat ground shockwave, a white flash, rocks and a large
smoke ring.

Category: **environment / destruction**. 116 script lines, 56 instances, 53 emitters in two templates (a streaming
"Dust" volume with 20 emitters and a one-shot "Final" burst with 33), no meshes, beams or lights. Everything is
authored for a reference building about 83 studs across the diagonal and rescaled at run time.

## 2. Timeline
`H` = bounding-box height of the object. Sink depth follows `depth(t) = 8t + 1.3t^2` studs (speed 8 studs/s,
multiplied by a factor that starts at 1 and grows 0.325 per second), clamped at `1.05 * H`.

| t | what fires | values |
|---|---|---|
| 0 | Object's own emitters disabled | so chimneys, lamps etc. stop emitting while it sinks |
| 0 | Dust volume placed | resized to footprint + 10 studs on X and Z, height scaled by H / 83, bottom face aligned to the building base; 20 emitters enabled, each with Rate, size and speed multiplied by `k` (see 6) |
| 0 | Continuous shake | intensity 16, no duration (runs until stopped); only if the camera is within 250 studs at this moment |
| 0 | Sound | shared rumble `snd 5875117301` (speed 0.88, vol 1.2, roll-off min 50) at the dust position |
| every render frame | Building moved | pivot = original position lowered by `depth`, original rotation kept |
| when depth >= H - 5 | Finish sound | `snd 106304295319571` (speed 0.88, vol 1.2, roll-off min 50) |
| same | Dust streams off | every emitter in the dust volume disabled; live particles finish (up to 3 s) |
| same | Impact shake | intensity 45 for 0.35 s (within 250 studs) |
| same | Final burst | 33 emitters, EmitCount, size and speed multiplied by `k`; one layer delayed 0.02 s, one 0.18 s; destroyed 5 s later |
| when depth >= 1.05 H | Loop ends | render connection dropped, continuous shake faded out |
| 10 | Timeout | if still sinking: stop, destroy dust volume and the object |

Worked durations: H = 30 -> finish burst at 2.3 s, done at 2.7 s. H = 83 -> 5.3 s and 5.7 s. The 10 s timeout
corresponds to H of about 200 studs. Residual smoke lives up to 3 s after the burst, so total is roughly
**(time to sink) + 3 s**: about 6 s for a small house, 9 s for the reference building.

## 3. Camera, screen and lighting
- **Continuous shake, intensity 16** (helper maps it to magnitude 0.8, roughness 9, 0.02 s fade in; position
  influence 0.55 studs, rotation influence 0.18) for the whole descent. Why: a low constant rumble says "something
  huge is moving" without making the screen unreadable for several seconds. It is about a third of the intensity
  the same game uses for hit impacts (45-100).
- **Impact shake, intensity 45 for 0.35 s** layered on top when the roof is 5 studs from gone. Why: gives the long
  event an ending. Triggering it 5 studs early means the jolt lands while there is still something visible to
  attribute it to.
- **Range gate 250 studs**, checked from the camera to the building. Both shakes and the whole final burst are
  skipped beyond it; the streaming dust and sounds always play. Why: a building is visible from far away, but
  shaking a camera 300 studs off is noise, and 33 extra emitters are wasted at that distance.
- No flash, colour correction or lights. The burst contains its own white flash sprites instead of a screen
  flash, which keeps the event in the world, appropriate for something the player may only be watching (inferred).

## 4. Mesh VFX
None. The "mesh" is the building itself, moved by the script.

## 5. Particle stack
All numbers are as authored (k = 1, an 83 stud reference). Sizes are in studs and are enormous by ability
standards: 25-185.

### 5a. Dust volume (streams during the sink)
The emitters are direct children of one invisible box part, so particles spawn **throughout the footprint
volume**; a few sit on attachments at the box bottom (about 11-13 studs below centre) for ground-level layers.

| role | n | textures | rate /s | lifetime | size | speed, drag, accel Y | look | why |
|---|---|---|---|---|---|---|---|---|
| Thrown dirt sheets | 1 | tex 136685689720240 | 5 | 0.7-1.2 (TimeScale 0.6) | 26 -> 73 | 201-604, drag 7, -873 | dark brown `#423b35` -> `#5a5048`, LE 0.5, ZOffset 3.2 | flung up fast, yanked down hard: reads as heavy earth, not smoke |
| Billowing smoke | 2 | tex 103672747859271, tex 130176459223491 | 6, 10 | 1-2.4, 1-1.5 (TimeScale 0.7) | 3 -> 60, 2.5 -> 45 | 65-332, drag 8, -232 to -310, spread 45 | grey `#767676`, LE 0.3, ZOffset 3.5-4.1 | main body; 20x growth over life gives the rolling-cloud read |
| Dark flipbook smoke | 2 | tex 121944251607016, tex 118350692098778 (one-shot flipbooks) | 2, 9 | 0.5-1.9, 0.25-1.25 | 0 -> 29, 0 -> 34 | up to 192 / 131, -47 / -173 | `#71655e` / grey, LE -0.35 and -1 (darkening), camera-facing world-up | negative LightEmission layers give the cloud shadowed pockets so it has volume |
| Rubble chunks | 2 | tex 86470789443452 (4x4 one-shot), tex 7250560778 | 9, 10 | 1.4, 0.5-1.2 | 12.6 -> 17.7, 2.4 -> 6 | 90-270 / 24-63, drag 4-5.5, -192 / -14 | grey, opaque until 76 percent of life | solid pieces for scale reference |
| Ground wind rings | 6 | tex 101781819388545, 106884939369147, 139257608802602, 124141936143566, 80490322358213, 138417899527423 | 1-10 | 0.1-0.8 | 0 -> 70-127 | 0-18, velocity-perpendicular (flat) | grey `#6b6b6b`-`#7e7e7e`, LE 0.3-1, low Brightness 0.1-0.78 | expanding flat rings at the base show air being pushed out along the ground |
| Ground skirt smoke | 3 | tex 130176459223491, 133861825046365, 72939281433366 | 8-10 | 0.3-3.0 | 9 -> 27-33 | 56-388, drag 2.2-5, spread up to all directions | light grey, LE 0.25-0.4 | spreads outward along the floor past the footprint, hides the seam where the walls meet the ground |
| Base rings / glow | 4 | tex 103720347789341, 79981964028057, 81647741642420, 100215125866990 | 1-8 | 0.2-1.5 | 0 -> 80-114 | about 0 | white, mostly transparent (0.5-0.94) | soft pulses under the cloud |

### 5b. Final burst (one shot when the roof is 5 studs from gone)

| role | n | textures | count | lifetime | size | speed, drag, accel | look |
|---|---|---|---|---|---|---|---|
| Impact flash | 3 | tex 70587853177079, 118273025805267, 82154391051228 (4x4) | 1 each | 0.1, 0.14, 0.16 | 130 -> 0; 0 -> 184; 0 -> 75 | 0 | white, Brightness 23 / 4 / 23, ZOffset 3-5 |
| Ground shockwaves | 6 | tex 104805013801304, 114507996969768, 132351778522818, 99216293620576, 79658886018867, 100215125866990 | 1-3 | 0.16, 0.25, 1.0, 1.2-2.0, 0.5, 0.3-1.2 | 0 -> 57-99 | 0-13 | flat (velocity-perpendicular), white to grey |
| Dark ring | 1 | tex 101574925795548 | 3 | 0.07-0.11 | 0 -> 50 | 0 | black, LE -1: a 0.1 s dark frame against the flash |
| Ground decals | 3 | tex 128592324662938 (scorch, `#141414`, life 3 s, delay 0.02), tex 129407922571154 (cracks, `#4b4b4b`, 1.6-2 s), tex 137839452664466 (1.4 s) | 1 each | 1.4-3 | 31-55, constant or growing | 0 | flat on the ground; residue that outlives everything else |
| Outward smoke | 5 | tex 130176459223491, 132637796987350 (x2), 108730534745762, 75663714942086 | 3-10 | 0.5-3.0 | 0 -> 25-43 (one constant 36) | 20-495, drag 4.4-14 | grey `#767676`-`#9a9a9a`, LE 0-0.3 |
| Rocks | 3 | tex 85351862103626, tex 119697553416629 (2x2 random frame), tex 7250560778 | 8, 8, 5 | 0.1-1.23; 0.03-0.33; 1.0 | 2.8 -> 0; 7.8 -> 11 | 91-237 with accel -213; 334-872 with accel -2891; 72-146 with -52 | light grey `#c6c6c6`, Brightness 2 |
| Streaks | 2 | tex 108441872075772, tex 96618071457727 | 7, 5 | 0.07-0.165; 0.07-0.25 | 24 -> 0; 0 -> 35 -> 19 | 200-481 / up to 873, drag 1 / 15, velocity-parallel | Brightness 13 / 2 |
| Late ring | 1 | tex 81647741642420 (in dust template) | 1 | 0.2 | 0 -> 99 | 0 | EmitDelay 0.18 |

Why the burst is built this way: three 0.1-0.16 s flashes at ZOffset 3-5 are the impact frame; a black ring for
0.1 s gives value contrast inside the flash; six flat shockwaves with lifetimes from 0.16 s to 2 s make the wave
appear to keep travelling; long-lived ground decals (1.4-3 s) leave a mark where the building was.

## 6. Beams, trails, sound, scripting
- No beams or trails.
- **Sound**: one long rumble at the start and one finish hit, both pitched down to 0.88 for mass and given a 50
  stud minimum roll-off so they stay loud across a large area.
- **Params**: `Object` (the model to sink). The module is given the context table directly.

### Technique 1: scale one authored effect to any object
- Dust box size = (footprint X + 10, authoredHeight * H / 83, footprint Z + 10).
- `k = magnitude(newBoxSize) / 83` (83 is the authored box diagonal, so k = 1 for the reference building).
- Streaming emitters: Rate, size sequence and speed range each multiplied by k. Burst emitters: EmitCount, size and
  speed multiplied by k.
- Not scaled: Acceleration, Drag, Lifetime. For small k the authored gravity (-873, -2891) dominates and particles
  hug the ground; for large k they fly further before falling. Scaling acceleration by k as well would keep the
  arcs geometrically similar.

### Technique 2: frame-driven accelerating move with a mid-way event
```lua
--!strict
local RunService = game:GetService("RunService")

local BASE_SPEED = 8        -- studs per second
local RAMP_PER_SECOND = 0.325
local OVERSHOOT = 1.05      -- sink 5 percent past the height so nothing pokes out
local EARLY_FINISH = 5      -- studs before the top disappears

local function sinkModel(model: Model, onNearlyGone: () -> (), onDone: () -> ())
	local origin = model:GetPivot()
	local _, size = model:GetBoundingBox()
	local target = size.Y * OVERSHOOT
	local depth, ramp, fired = 0, 1, false

	local conn: RBXScriptConnection
	conn = RunService.RenderStepped:Connect(function(dt)
		depth = math.min(depth + dt * BASE_SPEED * ramp, target)
		ramp += dt * RAMP_PER_SECOND
		model:PivotTo(origin - Vector3.yAxis * depth)

		if not fired and depth >= size.Y - EARLY_FINISH then
			fired = true
			onNearlyGone()
		end
		if depth >= target then
			conn:Disconnect()
			onDone()
		end
	end)
	return function() conn:Disconnect() end
end
```
```lua
-- Scaling a template to the object (fresh sketch)
local function scaleEmitters(root: Instance, k: number, burst: boolean)
	for _, e in root:GetDescendants() do
		if e:IsA("ParticleEmitter") then
			local keys = table.create(#e.Size.Keypoints)
			for i, kp in e.Size.Keypoints do
				keys[i] = NumberSequenceKeypoint.new(kp.Time, kp.Value * k, kp.Envelope * k)
			end
			e.Size = NumberSequence.new(keys)
			e.Speed = NumberRange.new(e.Speed.Min * k, e.Speed.Max * k)
			e.Acceleration *= k -- the studied module skips this
			if burst then
				e:SetAttribute("EmitCount", math.ceil((e:GetAttribute("EmitCount") or 1) * k))
			else
				e.Rate *= k
			end
		end
	end
end
```

### Other points
- The continuous shake call returns a stop function; the module keeps it and calls it when the sink ends.
- Distance gating is done per event (start and finish), not once.

## 7. Why it works / what to steal
- **The object itself is the hero**: moving the real building and hiding the seam with dust is far cheaper and more
  convincing than swapping in a destruction mesh.
- **Slow start, accelerating finish** (8 studs/s growing 32.5 percent per second): reads as mass overcoming
  resistance.
- **Emit from a box the size of the footprint** so dust rises from under every wall.
- **Dust palette is desaturated brown-grey with LE at most 0.5 and two negative-LE layers**: it stays readable in
  daylight and does not glow like an ability. Additive is reserved for the 0.1-0.16 s flash.
- **Two-stage shake** (16 continuous, then 45 for 0.35 s) gives a long event a beginning, a body and an end.
- **Finish fires early** (5 studs before the top disappears) so the burst covers the last, least convincing
  moment of the slide.
- **Residue**: scorch and crack decals of 31-55 studs last 1.4-3 s.

Flaws:
- On a normal finish neither the dust box nor the sunk building is destroyed by this module (only the 10 s timeout
  does it). The dust part stays in the debris folder unless something else clears it.
- The timeout calls the stop-shake function unconditionally; when the camera was out of range at the start there
  is no function and the call errors.
- A player who starts beyond 250 studs and walks in never gets the rumble; one who starts inside and leaves keeps
  it until the end.
- Acceleration is not scaled with k (see technique 1).
- Rate scaling by k while size also scales by k: screen coverage per second grows roughly with k cubed, so a very
  large building costs far more overdraw than a small one. Cap k (for example at 2) or scale Rate by sqrt(k).
- The "use ground colour" attribute on two smoke emitters is not read by this module, so the dust is always grey.

## Rules
1. For large props, animate the real model and cover the contact line with particles.
2. Sink speed: start about 8 studs/s and ramp about 30 percent per second; overshoot the height by 5 percent.
3. Size the emitter volume to footprint + 5 studs per side and align its bottom to the base.
4. Author once at a reference size (here an 83 stud diagonal) and multiply Rate or EmitCount, size, speed (and
   acceleration) by `actual / reference`.
5. Environmental dust: greys and browns, LightEmission 0.3-0.5, plus at least one negative-LE layer; sizes grow
   10-20x over life; strong downward acceleration (-170 to -870 at 83 stud scale) with drag 5-8.
6. Long events get a low continuous shake (about 16) and a short strong one (about 45, 0.35 s) at the end.
7. Gate shakes and heavy bursts by camera distance (250 studs for building-scale events).
8. Fire the finishing burst slightly before the motion completes.
9. Leave ground residue for 1.5-3 s.
10. Always pair a frame connection with a timeout and one cleanup path that runs in both cases.

## Anti-patterns seen
- Cleanup only on the timeout path.
- Calling a possibly-nil stop function.
- One-time range check for a multi-second continuous effect.
- Scaling velocity but not acceleration.
- Authoring an attribute (ground colour) that the driving script never reads.

## Gaps
- The helper that multiplies particle size was not read line by line; it is assumed to scale every size keypoint
  and envelope by the factor.
- Who calls this module and who destroys the building afterwards is outside the extract studied here.
- Texture images were not viewed; roles are inferred from names, orientation and motion values.
