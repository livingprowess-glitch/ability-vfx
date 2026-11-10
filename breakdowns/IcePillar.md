# IcePillar

**What the player sees:** a faint white disc gathers under the caster for 0.85 s, then a 56-stud ice column slams up out of the ground in 0.15 s with a blue flash, a light sheet sweeping up its height and a ring of frost, mist and falling glass. The pillar stands for 2 s, glows from inside for 0.5 s, then bursts into five huge tumbling shards that fade, with a harder shake.

**Category:** slam / AoE (ground eruption with a timed shatter). Script 219 lines, 131 instances: 3 sounds, 9 mesh parts (pillar, flash shell, startup disc, 5 broken chunks, plus the decal sweep part), 98 emitters in two particle models.

## Timeline

Arguments: `Character` (caster), `AbilityVariant` (colour skin), `StartPos` (pillar base), `ResultPos` (where the eruption particles go; normally the same spot on the ground, inferred).

| t (s) | what fires | values |
|---|---|---|
| 0 | `IcePillarStartup` disc at the caster's pivot - 2.6 studs (feet), variant colour lerped 50% to white | flat (23.6, 0, 23.9) pillar mesh; Transparency 1 -> 0.93 over 1.0 s (Sine InOut) |
| 0.85 | (task.delay 0.5 + wait 0.35) `IcePillar` mesh placed at StartPos, size (24.1, 0.1, 24.1), variant coloured | startup disc destroyed |
| 0.85 - 1.00 | Pillar grows to (24.1, 55.8, 24.1) and moves up 26 studs | 0.15 s, Sine InOut (shared Tween default) |
| 0.85 - 1.00 | Flash shell `IcePillarBig` (Neon, pillar colour, Transparency 0) grows with it to (24.2, 55.9, 24.2) | same 0.15 s |
| 0.85 - 1.30 | Flash shell Transparency 0 -> 1 | 0.45 s; destroyed at 1.60 |
| 0.85 - 1.15 | `MeshImage` decal sheet rises from StartPos to +27.5 studs, decal Transparency 0.5 -> 1 | 0.3 s; destroyed at 1.60 |
| 0.85 | `IcePillarEffect` particle model at ResultPos + 0.12, variant coloured, emitted | destroyed 5 s later |
| 0.85 | Sound `IceFreeze` on the pillar | id 6860710840, PlaybackSpeed 1.4, Volume 0.8, RollOffMinDistance 50 |
| 0.85 | Shake at StartPos | Duration 0.2, Intensity 35, Range 50 |
| 2.35 | Inner glow: a second `IcePillarBig` (Neon, full size, Transparency 1) inside the pillar tweens to Transparency 0 | 0.5 s; destroyed at 3.10 |
| 2.85 | `IcePillarEffect_Break` particles at ResultPos | destroyed 5 s later |
| 2.85 | `IcePillar_Broken` (5 chunk MeshParts) at the pillar's raised CFrame, unanchored, random velocity X and Z +-35, Y -5 to +25 studs/s | destroyed at 5.85 |
| 2.85 | Pillar hidden (Transparency 1, CanCollide off) | destroyed at 6.85 |
| 2.85 | Sounds: shared `IceFreezeShatter` and `Break1` | Break1 id 6339560679, PlaybackSpeed 1.25, Volume 0.32 |
| 2.85 | Shake at StartPos | Duration 0.25, Intensity 50, Range 50 |
| 3.45 - 4.35 | Chunks Transparency -> 1 | 0.9 s (shared Tween, Quad Out for object lists) |

Total: 0.85 s cast, 2.0 s standing pillar, 1.5 s shatter; last instance gone at 7.85 s.

## Camera, screen and lighting

| t | effect | numbers | why |
|---|---|---|---|
| 0.85 | shake | 35 for 0.2 s within 50 studs (magnitude 1.75) | the eruption is a short sharp jolt that matches a 0.15 s growth |
| 2.85 | shake | 50 for 0.25 s within 50 studs (magnitude 2.5) | the shatter is the bigger beat: 1.43x the intensity |
| 0.85 / 2.35 | Neon shells | flash shell 0 -> 1 in 0.45 s; inner glow 1 -> 0 in 0.5 s | the Neon shell is the "light": it blooms the whole pillar silhouette on spawn and warns of the break by filling it with light |

No colour correction, FOV or point light. The pillar itself is Neon at 0.2 transparency, so it reads as glowing ice in any lighting.

## Mesh VFX

| layer | mesh / texture | material / colour | start -> end | duration / easing | transparency | why |
|---|---|---|---|---|---|---|
| startup disc | MeshPart 95495228642245 (pillar mesh) | Neon, variant colour lerped 50% to white | size (23.6, 0, 23.9), yaw 15.7, at the caster's feet | 1.0 s Sine InOut | 1 -> 0.93 | a footprint of the pillar at 7% opacity: anticipation without giving away timing (the pillar is not at this spot; it is the cast tell) |
| pillar | MeshPart 95495228642245, DoubleSided | Neon `#799dff` (then variant), Transparency 0.2 | size Y 0.1 -> 55.8, centre +26 studs (base stays about 2 studs below StartPos) | 0.15 s Sine InOut | 0.2 constant | growing size and position together keeps the base planted while the top shoots up 56 studs in 9 frames: the "slam up" read |
| flash shell | MeshPart 18264658702 | template Glass `#b7fffd` 0.22, script forces Neon + pillar colour + Transparency 0, size +0.1 per axis | grows with the pillar | 0.15 s growth, 0.45 s fade | 0 -> 1 | +0.1 studs larger than the pillar so it wraps it without z-fighting; full-opacity Neon for 2-3 frames is the impact frame |
| light sweep | SpecialMesh 8501563708 with decal 9581481497 on Top, part (26.7, 25.3, 25.3) rotated (0, -90, -90) | decal Transparency 0.5 | position StartPos -> +27.5 studs | 0.3 s | decal 0.5 -> 1 | a streak sheet that rides up the pillar's length after the growth, like frost travelling up; 0.3 s is twice the growth time so it trails the top |
| inner glow | MeshPart 18264658702 | Neon, pillar colour | full size, static | 0.5 s | 1 -> 0 | pre-shatter warning: the pillar fills with light for 0.5 s (30 frames), long enough to read as "about to break" |
| broken chunks x5 | MeshParts 87365706955067, 79244754730187, 72314089817203, 127824204528401, 133914059679750 | Neon `#799dff` 0.2, copied from the pillar | each 12.6-22.8 wide, 36-51 tall, laid out to rebuild the pillar | physics: velocity X/Z +-35, Y -5 to 25; fade starts at +0.6 s for 0.9 s | 0.2 -> 1 | five big pieces, not dozens: the silhouette of the column is still recognisable as it falls apart; 0.6 s of opaque tumble before fading lets the eye follow them |

Physics setup for the chunks: CanCollide and CanTouch off, collision group `Intangible`, unanchored, so they fall through the floor instead of piling and never interact with players.

## Particle stack

Palette: icy blues `#73abff` (main), `#5a9cff`, `#639aff`, `#3787ff`, `#2e89ff -> #63a9ff`, deep `#2c6ec5` for the subtractive layer, and a white end on some smoke (`#5496ff -> #ffffff`). Recoloured per variant.

`IcePillarEffect` hierarchy: `Bottom1` (28 x 0.4 x 28 ground plate, the pivot), `iceerupt` (33.7 x 55.9 x 33.7 box whose centre is 26.4 studs above the ground, i.e. the pillar's own volume), `extra` (19.6 x 39.9 x 21.4 inner volume). Attachments on `iceerupt` sit at -26.8 (ground: `a1`, `a2`, `C`), -21.2 (5 studs up, `a5`), and -2.1 to -2.8 (about 24 studs up, mid-pillar: `Attachment`, `Smokes`, `a6`).

### Eruption (t 0.85)

| role | location | emitters | tex | count | life (s) | size | motion | notes |
|---|---|---|---|---|---|---|---|---|
| flash | mid-pillar | `Flare` | 1075864321 | 1 | 0.45 x TS 0.75 | 43 constant | - | Brightness 15, transparency 1 -> 0.8: a 43-stud soft bloom over the column |
| flash | mid-pillar | `Flash` x4 | 9710916533, 10556525755, 6482354405 | 2-3 | 0.1-0.15 | 15.9 -> 7.3; 0 -> 30.2 -> 0; 0 -> 49.8 -> 0; 22 -> 3.6 | static | Brightness 25-70; the 49.8-stud one is LE -1 FacingCameraWorldUp; ZOffset -5 (pushed behind the pillar so it frames it) |
| vertical bursts | ground, attachment rolled -90 (Left = up) | `Main1-3`, `Wave1`, `Wave1V`, `Wave2`, `Wave3`, `Remain1-2`, `Glow` | 10672228547, 13143918039, 13548602759, 13144054040, 12097850159, 16339378408, 16885714624 | 1 each | 0.15-0.6 | up to 7-30 tall | VelocityParallel upward | colour ramps from black to blue; 1-particle vertical streaks up to 30 studs that sell "upward force" |
| rising streaks | pillar volume, mid | `uwards1`, `uwards2`, `Color`, `c2` | 16218824635, 13408763957, 15706775800 | 2-7 | 0.3-1.6 | up to 9.6-11.5 | VelocityParallel, upward acceleration +119 / +154 on `Color`/`c2` | streaks accelerate up the column |
| ground rings | ground | `cresce1` x2, `wind` x4, `g`, `gs`, `h`, `sma`, `shard sockwave` | 17409991165, 94660750010418, 95752524558827, 111453160791180, 17554978199, 17440867886, 14378454717 | 1 each (default count where unset) | 0.11-2.35 | 0 -> 24-92 studs | VelocityPerpendicular, lying flat | the biggest rings of the batch (up to 92 studs) at 0.65-0.88 start transparency: a frost wave across the arena |
| ground dust | ground | `Dust` | 113119385993909 | 12 | 0.5-1.2 | 6.3 -> 14.9 | gravity -36 | Brightness 35, fades IN (1 -> 0.07 at 0.29) |
| mist | mid and ground | `Mist` x2 | 14919880888 | 45 | 0.25-1.4 | starts at -24.8 (+-12.4), so most particles are invisible until mid-life, up to 11.7-19 | Drag 10 | negative start size = staggered appearance from one burst |
| volume smoke | `extra` volume | `Smoke` | 10180479311 | 25 | 0.3-2.1 x TS 0.78 | 0 -> 15.75 | Drag 12 | `#5496ff -> #ffffff`: cold vapour that whitens as it thins |
| ground fog | `Bottom1` plate | `IceSmoke_Bottom` | 10180479311 | 25 | 1-3 | 0 -> 11.5 | VelocityPerpendicular | dark teal `#45636a`, LE 1: the longest layer, frost haze on the floor |
| debris | pillar volume | `shards` | 13008210057 | 25 | 0.5-1 x TS 0.6 | 1.1 -> 0 | gravity -42.6, Drag 5 | ice chips raining from the whole height |
| glass | pillar volume | `Glass1` x3 | 17849514750 | 5 each | 0.15-0.47 x TS 0.7 | 0.6-1.15 | gravity -190 / -380 | falls 20-40 studs in a fraction of a second: sharp glints |
| crystals | 5 studs up | `ice8` | 11858203067 | 36 | 0.7-2.15 | 6.4 -> 12.2 | gravity -10.5 | Brightness 0.03, LE 1: almost invisible large crystals that only add texture where they overlap |
| crystals | mid | `Debree`, `morespsecs`, `Spec`, `specsmore`, `flipice`, `SNOWFLAKE`, `Dots1`, `Diamonds` | 15423959208, 10213978205, 13711999895, 18125013004, 14207768826, 8511527728, 13259426133 | 6-45 | 0.25-1.36 | 1-10 | Drag 4-50 | `specsmore` stays transparent until 58% of life then pops fully opaque at Brightness 30 / LE -5 (a delayed sparkle) |
| ice drops | mid | `Ice` | 12620679055 | 10 | 0.07-0.15 | 0 -> 4.4 -> 0 | gravity -1326 | vertical streak that falls 10+ studs in 5 frames |
| dark core | mid | GUID-named emitter | 16879797476 | 8 | 0.35-1.25 x TS 0.65 | 9.5 -> 1.8 -> 0 | Drag 15 | `#2c6ec5`, Brightness 50, LE -1: solid deep blue that gives the white flashes a value floor |

### Shatter (`IcePillarEffect_Break`, t 2.85)

Reuses the mid-pillar set (`a6` copy), `Mist` 45, `Dust` 12, `Glass1` x3, `Smoke` 25, plus:

| emitter | tex | count | life (s) | size | notes |
|---|---|---|---|---|---|
| `crack`, `rcarck` | 10180479311, 13897027155 | 19, 23 | 1-3.2 | 0 -> 3.3 -> 0 | gravity -48 / -75 from the pillar's volume: the rain of ice after the break |
| `shards` | 13008210057 | 13 | 3 x TS 0.4 | 0.7 -> 0 | slow-motion chips |
| `WindFlip` | 15710960745 | 6 | 0.32-0.45 | 49.6 constant | VelocityPerpendicular, transparency 0.91: a faint 50-stud ground ring |
| `cres1` | 15380148205 | 8 | 0.5-1.5 | 0 -> 40 | ground crescents |
| `Impact` | 16151326058 | 15 | 0.05-0.12 | 0 -> 30.5 | Brightness 8.8, ZOffset 6, `#69d2ff`: the shatter flash |

## Beams / trails

None.

## Sound

| t | sound | id | settings | role |
|---|---|---|---|---|
| 0.85 | `IceFreeze` | 6860710840 | PlaybackSpeed 1.4, Volume 0.8, RollOffMin 50 | eruption |
| 2.85 | shared `IceFreezeShatter` | (shared asset) | | shatter body |
| 2.85 | `Break1` | 6339560679 | PlaybackSpeed 1.25, Volume 0.32 | crack layer under the shatter |
| - | `Ice` | 747238556 | unused | |

## Scripting technique

- **Grow from the base:** tween Size Y from 0.1 to H and CFrame up by H/2 in the same 0.15 s tween so the base stays put. With a bottom-pivoted mesh you would only tween Size.
- **Duplicate the main mesh as an overlay shell** (Neon, +0.1 studs) for both the spawn flash (fade out) and the pre-break warning (fade in), instead of tweening the pillar's own material.
- **Shatter by swapping:** the solid pillar is hidden and a pre-cut model of 5 chunks is placed at the same CFrame, given the pillar's colour and transparency, unanchored with random velocities and moved to a no-collision group. Physics does the animation; one batch tween fades them.
- **Variant colouring** is applied to every cloned piece; the startup disc is then lerped 50% toward white so the tell is paler than the attack.
- **Fixed schedule** with `task.delay` chains; nothing is gated on server state after the first call, so the server must time the call to the cast.
- Dead code: a raycast and CFrame are computed at the shatter and never used.

```lua
local TweenService = game:GetService("TweenService")

-- Erupt a column from the ground, then shatter it into pre-cut chunks.
local function eruptColumn(template: BasePart, base: Vector3, height: number, riseTime: number)
	local column = template:Clone()
	column.Size = Vector3.new(template.Size.X, 0.1, template.Size.Z)
	column.CFrame = CFrame.new(base)
	column.Parent = workspace.Debris
	TweenService:Create(column, TweenInfo.new(riseTime, Enum.EasingStyle.Sine), {
		Size = Vector3.new(template.Size.X, height, template.Size.Z),
		CFrame = CFrame.new(base + Vector3.yAxis * (height / 2)),
	}):Play()
	return column
end

local function shatter(column: BasePart, chunksTemplate: Model, rng: Random)
	local chunks = chunksTemplate:Clone()
	chunks:PivotTo(column.CFrame)
	local pieces = {}
	for _, piece in chunks:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.Color, piece.Transparency = column.Color, column.Transparency
			piece.CanCollide, piece.CanTouch, piece.Anchored = false, false, false
			piece.CollisionGroup = "Intangible"
			piece.AssemblyLinearVelocity = Vector3.new(rng:NextNumber(-35, 35), rng:NextNumber(-5, 25), rng:NextNumber(-35, 35))
			table.insert(pieces, piece)
		end
	end
	chunks.Parent = workspace.Debris
	column.Transparency = 1
	task.delay(0.6, function()
		for _, piece in pieces do
			TweenService:Create(piece, TweenInfo.new(0.9), { Transparency = 1 }):Play()
		end
	end)
	task.delay(3, chunks.Destroy, chunks)
end
```

## Why it works / what to steal

1. Anticipation 0.85 s with a 7%-opacity footprint disc, eruption in 0.15 s, hold 2.0 s, warning glow 0.5 s, shatter. Each phase has its own visual and the two violent ones get shakes ranked 35 then 50.
2. A Neon overlay shell at +0.1 studs, opaque for 2-3 frames then fading over 0.45 s, is the impact frame for any spawning mesh.
3. A decal sheet that travels the length of the new object in 2x the spawn time sells material and direction.
4. Shatter with 5 large pre-cut chunks, not many small ones; let them tumble opaque for 0.6 s before a 0.9 s fade.
5. Huge faint ground rings (24-92 studs at 0.65-0.88 start transparency) carry the AoE size without hiding players.
6. Negative start size (-24.8 +-12.4) staggers when particles from a single burst become visible.
7. A deep-blue LE -1 layer under the white flashes keeps the ice from blowing out to pure white.
8. Fill the object's own volume with emitters on a part sized like the object (33.7 x 55.9 x 33.7) to rain debris from its whole height.

## Flaws / anti-patterns

- Dead raycast and CFrame math in the shatter callback; an unused `Ice` sound.
- The flash and glow shells are the template Glass mesh forced to Neon at runtime; the template's own material and colour are never used.
- Several emitters have no `EmitCount`, so the engine default count is used rather than an authored one.
- No distance cull: about 98 emitters, 6 tweened meshes and 5 physics chunks on every client.
- The pillar has no collision on the client (it is a visual), so any blocking must be server-side.
- The schedule cannot be cancelled: if the caster dies during the 0.85 s cast the pillar still erupts.

## Gaps

- Exact meaning of `StartPos` vs `ResultPos` is not shown; they are assumed to coincide on flat ground.
- `IceFreezeShatter` is a shared sound asset not dumped here.
