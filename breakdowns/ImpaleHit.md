# ImpaleHit

**What the player sees:** a white-and-red impact flash on the impaled character with a short screen shake and a grey contrast flash, then, 0.17 s later, blood that pours out of the torso for 1.65 s. The first frame says "hit", the stream says "pierced and still bleeding".

**Category:** hit-react (grab / impale). Script 48 lines, 95 instances: 91 emitters, 2 sounds, no meshes.

## Timeline

Arguments: `Character` (the victim), `Speed` (read but unused).

| t (s) | what fires | values |
|---|---|---|
| 0 | Clone `InitialHit` (part with 8 attachments, 63 emitters), pivot to the victim's root CFrame, parent to debris folder | destroyed at 3.0 s |
| 0 | `EmitParticles(InitialHit)` | all EmitDelay 0 except `Slash` at 0.05 s; `Outer2` streams for 0.2 s |
| 0 | Sounds `Hit` (3847885772) and `Throw` (9125619967) on the root part | both at authored pitch/volume, same frame |
| 0 | `ScreenshakeAtPoint` at the root | Duration 0.25, Intensity 30 (shaker magnitude 1.5), Range 45 studs, ContrastFlash on |
| 0 | Shared `Blood` effect | Amount 2, at torso + 1 stud up, Direction = torso back vector (exit side) |
| 0.05 | `Slash` (5 particles, 6.94 studs, life 0.02) | the delayed dark cut line |
| 0.17 | Clone `AfterHit1` and `AfterHit2` attachments into the victim's Torso, emit | every emitter has EmitDuration 1.65: bursts, then stays Enabled until 1.82 s |
| 1.82 | bleed stream stops | last particles (life up to 1.5 s) fade by about 3.2 s |
| 3.0 / 3.17 | `InitialHit` / `AfterHit` destroyed | bleed tail is cut at 3.17 s |

Total: 0.25 s impact, 1.82 s bleed, 3.2 s to clean.

## Camera, screen and lighting

- **Shake:** Intensity 30 for 0.25 s, only for players within 45 studs. The shaker receives magnitude 30 x 0.05 = 1.5, roughness 9, fade-in 0.02 s, positional influence 0.55 studs per axis, rotational 0.18 degrees. A mid-strength hit value in this batch (the range here is 25 to 100).
- **ContrastFlash:** a ColorCorrection tweened over 0.1 s to Brightness +0.1, Contrast 2, Saturation -1, tint RGB 163; after 0.05 s it tweens back over 0.1 s and is removed at 0.25 s. So about 0.05 s of near-monochrome high contrast, peaking as the red flash is at full size. Why: desaturating the world for 3 frames makes the only saturated thing (the red burst and blood) the focal point, and it is the cheap stand-in for a hand-drawn impact frame.
- No lights, FOV or highlight.

## Mesh VFX

None. Rings are VelocityPerpendicular sprites on an attachment rotated (90, -180, 0), so they face along the root's look axis.

## Particle stack

### A. `InitialHit` (t = 0, world-anchored at the root CFrame)

| role | emitters | tex | count | life (s) | size | Brightness / LE | ZOffset | why |
|---|---|---|---|---|---|---|---|---|
| white core flash | `Flare`, `ImpactFlare`, `ImpactFlare2`, `Burst` | 94196328033941, 15860138158, 15883550458, 83704447421249 | 2, 2, 2, 1 | 0.05-0.15 | 0 -> 5.1-7.4, most of the growth after t 0.3-0.5 | 0.1-5 / 1 | 1-2 | VelocityParallel with Squash +-0.25/0.3: thin, random-angle spikes; white because the weapon's contact is the brightest value in the frame |
| red core flash | `Emit` x2 | 15439360454 | 1, 1 | 0.12, 0.16 | 2.5 -> 10.8 / 2.9 -> 12.5 | 25 and 3 / 1 and 0.5 | 3.5 | colour ramp `#ffb0b0 -> #ff3535 -> #ff0000`; Squash -0.5 -> 0.45 at 0.03 -> -1: flashes round, ends as a thin line; the biggest element, 12.5 studs |
| red glow | `Blurred Flare` | 105427977618886 (4x4) | 1 | 0.16 | 0 -> 4.2 | 15 / 1 | - | Locked soft halo |
| impact-frame bar | `Glow1` | 76821546700165 | 1 | 0.05 | 13.1 (+-5.2) const | default | - | 3-frame red bar 13 studs wide, VelocityPerpendicular |
| slash cut | `Slash` | 97676719837723 (2x2) | 5, delay 0.05 | 0.02 | 6.94 | 15 / 1, colour `#280303` | 5 | 1-frame diagonal cut (Rotation 25) |
| radial streaks | `newaddkili` x4 | 16010204912, 91132963511226 | 6, 3, 6, 3 | 0.08 | 1.59 -> 0 / 0.65 -> 1.26 with Squash -1.6 -> 4.2 | 55 / -3 and 0.25 / 0 | 2-2.2 | Speed 42-95 with Drag 47 (stops in about 1.5 studs): two opposed fans (default direction and Bottom) forming the "through" line of the impale |
| lines | `Lines` | 14355840103 (2x2) | 6 | 0.2-0.5 x TS 0.65 | 0 -> 3.4 | 10 / 1 | -0.1 | Speed 20-25, Drag 10, starts at transparency 0.73 |
| sparks | `12` | 114606219066118 | 7 | 0.03-0.78 | 0 -> 0.62 -> 0 | 25 / 1 | 2.3 | Speed 17-58, Drag 7.2, gravity -51, Squash -3 -> +0.45 |
| rings (facing axis) | `Impact6`, `Impact252`, `waveelol`, `42413`/`333131`, `circle1`/`circle2`, `blackwave` | 129168684324286, 12385813444, 139301047238085 (4x4), 119469865097672, 97463521190262, 17721874069 | 1 each | 0.03-0.51 | 0.3-2.6 -> 6.6-13.8 | 0-3 / -1 to 1 | 0.1-1.4 | bright ring plus dark twin (`333131` LE -1 at ZOffset 1.39 behind `42413` at 1.4; `circle2` LE -0.7 behind `circle1`) |
| shock sprites | `shock`, `shockwave`, `Wave`, `Impact` x2, `2`, `ga`, `hold2`, `hold6`, `3`, `Burst` x2 | 8048608283, 8904012224, 73014404969018, 107952360237462, 16880037488, 10859315454, 118174545279505, 74682825679124, 115333221294793, 18143597709, 95054017405270, 77626129556378 | 1-4 | 0.06-0.9 | 0 -> 4-9 | 0.03-15 / 1 | 0-5 | filler variety; `ga`/`hold2` run at TimeScale 0.15 with Brightness 0.03 (almost invisible, long ghost) |
| wind | `Wind` | 15883763954 | 3 | 0.1-0.2 | 0.2 -> 5.5 | 0.75 / 1 | 0.5 | Speed 9-36 backwards, Drag 10 |
| blood, first frame | `B3`, `blood2`, `BloodRop`, `water7`, `Energy Esque`, `Outer2`, `ParticleEmitter` (2x4 flipbook 114980560540706) | 16509877465, 11748869083, 15733361026, 131883746430900, 74439364108559, 15539803911 | 1-2 | 0.12-1.77 | up to 7.2 | 0-15 | 1-3.3 | dark `#310000 -> #8c0000` splat behind the bright flash |
| blood jet (attachment `MyThingy/Side`, rotated so it points up-and-sideways 60 degrees) | same 9 emitters as `AfterHit1` at about 1.25x size and speed, single burst | see B | 1-6 | 0.12-1.5 | see B | | 1-2 | the first gush, before the sustained stream starts |
| torso splash (`real`) | `Images/Splash1` x5, `slash splash`, `Circle73`, `Images/1 (1)` | 85239189459475, 74154593356933, 17408628827, 92249993750864, 79597545966318 | 2-4 | 0.2-1.6 | 0.3 -> 2.4-9.6 | 0.1-5 / 0 to -0.4 | 0-2 | Locked, colour `#ff4040`, Brightness 0.1: unlit-looking flat red, reads as liquid not light |

### B. `AfterHit1` (bleed stream; attachment rotated (70, 180, 180), in the Torso; EmitDuration 1.65 on all)

| emitter | tex | count + stream | life (s) | speed / drag / gravity | size | colour | notes |
|---|---|---|---|---|---|---|---|
| `Emit/Enable` | 12202368571 (4x4) | 6 | 0.12-0.5 | 9.4-28 / 10 / 0 | 1.21 -> 0.83, Squash -0.03 -> 0.67 | `#270303 -> #6a0707` | VelocityParallel, spread 8: the tight jet core |
| `Emit/Enable` | 107890696006145 (2x2) | 2 | 0.4-1.4 x TS 0.9 | 7.9-10.5 / 2 / -8.3 | 0.13 -> 1.05 -> 1.7 -> 1.31 | `#560409` | blobs that arc and fall |
| `BloodMist2` x2 | 71846295247902, 75737145293655 | 1, 1 | 0.25-0.5 | 2-5 / 5 | 0 -> 1.6 | `#430000`, `#8f0000 -> #390000` | EmissionDirection Back, spread 3: mist at the wound |
| `Liq`, `Liq2` | 107890696006145 (2x2 random frame), 135430052658408 (4x4 random) | 2, 5 | 0.15-0.5, 0.12-0.23 | 2.4-18.5 / 1 / -12 to -13 | 0.25 -> 1.5 | `#370206`, `#9b0512` (LE -1) | random flipbook frame at 0 fps = shape variety from one texture |
| `LiqA` | 115729846840872 | 2 | 0.5-1.5 | 5.8-17.5 / 1 / -9.7 | 0.29 -> 0 | `#ff091d`, LE -0.5 | the only bright-red droplets, VelocityParallel |
| `BloodRop` | 15733361026 | 2 | 0.6-1.5 | 15-20 / 2 / -5.8 | 0 -> 0.44 at 0.02 -> 0.26 -> 0 | `#93110c` | long droplets, spread 15 |

All ZOffset 1-2 so the stream draws in front of the torso. VelocityInheritance -0.04 on the liquid emitters. Negative LightEmission (-0.5, -1) keeps blood darker than its surroundings.

### C. `AfterHit2` (splash at the wound, identity rotation, EmitDuration 1.65)

Seven emitters, all `#ff4040` at Brightness 0.1-0.2, Locked: `slash splash` (74154593356933, 2, life 0.44-0.74, 0.16 -> 4.9, VelocityPerpendicular), three `Images/Splash1` (85239189459475 and 17408628827; 2-3 each, life 0.14-0.51, one with Acceleration (-21.5, 0, 0) so it drifts sideways), `Images/1 (1)` (79597545966318, 2, life 0.14-0.29), `Circle73` (92249993750864, 2, life 0.22-0.29, colour `#ff4040 -> #000000`, LE -0.4, Brightness 5), and a fast 4x4 flipbook (14712560199, 56-112 fps, 2, gravity -36.8, TS 0.5).

## Beams / trails

None.

## Sound

| name | id | when | note |
|---|---|---|---|
| `Hit` | 3847885772 | t 0 | impact |
| `Throw` | 9125619967 | t 0 | whoosh layered on the same frame, so the hit has a body and an air component |

No sound for the bleed stream.

## Scripting technique

- **Two anchors for two jobs.** The impact burst is cloned to the debris folder at the root CFrame (world space, keeps its shape even if the victim is yanked away). The bleed attachments are parented into the Torso, so the stream follows the victim for its 1.65 s while they are carried or thrown.
- **The 0.17 s gap** separates "hit" from "bleeding" by 10 frames: the flash (lives 0.05-0.16 s) has finished, so the dark blood is not drawn under an additive white sprite.
- **Sustained stream through attributes:** every bleed emitter has EmitCount 1-6 plus EmitDuration 1.65, so the helper bursts it and leaves it Enabled at its authored Rate for 1.65 s. No per-frame code.
- The directional blood call passes the torso's back vector so the shared blood module sprays out of the exit side.
- No distance cull beyond the shake's 45-stud gate. The function yields 0.17 s (it is expected to be spawned by the dispatcher).

```lua
-- Impact in world space, residue welded to the victim.
local function impale(victim: Model, impactTemplate: BasePart, bleedTemplates: {Attachment})
	local root = victim:FindFirstChild("HumanoidRootPart") :: BasePart?
	local torso = victim:FindFirstChild("Torso") :: BasePart?
	if not (root and torso) then return end

	local impact = impactTemplate:Clone()
	impact:PivotTo(root.CFrame)
	impact.Parent = workspace.Debris
	task.delay(3, impact.Destroy, impact)
	emitAll(impact)

	task.wait(0.17) -- let the 0.05-0.16 s flash clear before the dark stream starts
	if not torso.Parent then return end
	for _, template in bleedTemplates do
		local bleed = template:Clone()
		bleed.Parent = torso -- follows the body
		task.delay(3, bleed.Destroy, bleed)
		emitAll(bleed) -- EmitDuration attribute keeps it streaming
	end
end
```

## Why it works / what to steal

1. Three beats: 0-0.05 s white/red flash with a 13-stud bar and ContrastFlash; 0.05 s delayed 1-frame cut line; 0.17 s onward a 1.65 s stream. Each beat owns the screen alone.
2. White for contact, red for consequence. White layers live 0.05-0.15 s, red liquid lives 0.25-1.5 s.
3. Blood is dark and non-emissive: colours `#270303` to `#9b0512`, LightEmission 0 or negative, Brightness 0.1-0.5 on the splash sprites; only 2 droplets per burst are bright `#ff091d`. Light effects are emissive, liquids are not.
4. A jet needs a tight core (spread 8, Drag 10, Speed 9-28) plus gravity-driven blobs (gravity -8 to -13, Drag 1-2) plus a mist at the source (Speed 2-5, EmissionDirection Back).
5. Extreme speed with extreme drag (Speed 42-95, Drag 47, life 0.08) draws a streak that stops dead within 1.5 studs: a hard, short spike without long trails.
6. Random flipbook frame at framerate 0 gives 4-16 droplet shapes from one texture.
7. Shake 30 / 0.25 s / 45 studs with a contrast flash is the "heavy single hit" preset.

## Flaws / anti-patterns

- The script indexes `HumanoidRootPart` on the character before checking the character for nil, and indexes `Torso` without a guard (R6 only; errors on other rigs).
- `Speed` is read and ignored, so the 0.17 s gap does not scale with animation speed.
- 63 emitters in the first frame, many of them Brightness 0.03-0.1 layers that contribute almost nothing.
- Emitter names like `Emit/Enable`, `newaddkili`, `2`, `3` carry no meaning; roles had to be inferred from properties.
- Blood stream has no sound.

## Gaps

- The shared `Blood` module's internals (decals, droplet physics) are documented elsewhere; only its arguments are known here.
