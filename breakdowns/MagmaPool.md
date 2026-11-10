# MagmaPool

**What the player sees:** a column of lava drops onto a ground point and flattens into a ~20-stud glowing, steaming pool that sits for 3 s; a 1 s warning ring pulses on it, then the pool erupts in a ~28-stud orange lightning-and-fire blast and the lava cools to dark crust and fades over 4 s.
**Category:** environment hazard / delayed slam-AoE (telegraphed ground zone).
**Size:** script 68 lines; 180 instances (146 emitters, 1 SpecialMesh, 8 sounds). No Beams, Trails or lights.

Arguments: `Position` (Vector3, already on the ground; the module does no raycast of its own) and the dispatcher handle `ClientEffects`. No character, no speed scaling, no distance cull.

## Timeline (single entry point `Fire`)

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Pool model cloned, pivoted to `Position` with random yaw 0-360 deg, parented to the debris folder | random yaw hides the repeated mesh/crack texture when several pools are placed |
| 0.00 | Lava mesh scale snapped to (0.2, 6.5, 0.2), tweened to authored (0.535, 0.247, 0.535) | 0.3 s, default Quad Out. Width x2.7, height /26 |
| 0.00 | Pool ambience emitters already running (all 16 are `Enabled`, low Rate) | see Particle stack A |
| 0.00 | Loop sound on the lava part | id 97892730099386, vol 0.4, looped |
| 3.00 | Warning attachment cloned onto the pool part (2 enabled emitters) + warning sound | sound id 9116276946, pitch 2.0, vol 0.3 |
| 4.00 | Warning attachment destroyed; pool emitters switched off (`SetVFXVisible(false)`); random 1 of 3 strike sounds | ids 96715698936380 / 94245829050956 / 128358274249263, RollOffMinDistance 100 |
| 4.00 | Screen shake | Duration 0.25, Intensity 40, Range 90 |
| 4.00 | Shared `PartBits` debris | Amount 5, Size 4.4, Speed 3, EffectType "Magma", CFrame pitched -90 deg |
| 4.00 | Explosion model cloned at `Position`, `EmitParticles` (130 emitters, ~470 particles) | see Particle stack C. Authored offsets: 3 emitters at +0.05 s; 10 emitters stream for 0.1-0.2 s |
| 4.00 -> 5.00 | Lava mesh VertexColor x0.4: (2, 1.4, 1) -> (0.8, 0.56, 0.4) | 1 s Quad Out; lava "cools" |
| 6.00 -> 8.00 | Lava part Transparency 0 -> 1 | 2 s Quad Out |
| 8.00 | Pool model destroyed (loop sound dies with it) | |
| 9.00 | Explosion model destroyed | debris 5 s; longest particle is a 4 s scorch decal |

Total: 9.0 s (3 s dwell, 1 s telegraph, 5 s aftermath).

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Shake at detonation | 0.25 s, intensity 40, only for players within 90 studs of the point | Short and strong: one hit, not a rumble. Range is 3x the blast radius so bystanders feel it but far players are not disturbed. |

No FOV, blur, colour correction, highlight or PointLight. Glow is carried by the mesh VertexColor above 1 (2, 1.4, 1 overdrives the texture into bloom) and by emitters with Brightness 15-160. That is cheaper than a light and correct for a hazard several players may stack (inferred).

## Mesh VFX

One layer, script-tweened (not MeshEmitModule).

| Property | Value | Why |
|---|---|---|
| Part | Block 19.37 x 1.63 x 20.63, opaque (Transparency 0), origin on the ground point | Footprint = the damage zone, so the visual is the hitbox telegraph |
| SpecialMesh | mesh 121121847676577, tex 131302769730124 (lava surface), FileMesh | |
| VertexColor | (2, 1.4, 1) | >1 multiplies the texture into HDR orange; warm bias (R 2 : G 1.4 : B 1) keeps the hot areas yellow-orange instead of white |
| Spawn scale | (0.2, 6.5, 0.2) -> (0.535, 0.247, 0.535), 0.3 s Quad Out | Starts as a tall thin column and squashes flat: reads as liquid falling and spreading, and gives the pool an arrival frame without a separate projectile |
| Rotation | Random yaw only | The pool must lie flat on the ground; yaw variation is free variety |
| Cool-down | VertexColor x0.4 over 1 s, starting on the explosion frame | The energy visibly leaves the pool into the blast; a dark crust is a clear "safe now" state |
| Fade | Transparency 1 over 2 s, 2 s after the blast | Slow exit so the scorch does not pop |

## Particle stack

Colour family: orange-red `#ff4e18 -> #ff3737` (energy), `#ff421c -> #1d0803 -> #000000` (cracks that burn to black), grey `#5b5b5b`-`#9f9f9f` (smoke). LightEmission 1 on energy, -0.2 to 0.4 on smoke.

### A. Pool ambience (16 emitters, always enabled, attachment 0.82 studs below the part centre, most `LockedToPart`)

| Role | Texture | Rate /s | Lifetime | Size | Speed / forces | Look | Why |
|---|---|---|---|---|---|---|---|
| Ground glow decal x2 | 108673500192533, 102532221698839 | 1 | 1.0 / 0.4 | 0 -> 25.6 / 34.3 | ~0, VelocityPerpendicular (flat) | Brightness 0 and 100, ZOffset 0.6 / 0.2 | Flat sprites larger than the mesh soften the mesh edge into the ground |
| Crack decals x2 | 123708228895141, 140125495254603 | 2 and 4 | 1-2 / 1-1.4 | 8.9 -> 20.7, 5.8 -> 13.6 | static, flat, rotation -55..-25 deg or 0 | Brightness 76-90, LE 0.55-0.65, colour orange -> black by 12-64% of life | Each crack flashes hot then stays as a black scar: the ground looks burnt, not just lit |
| Rising heat sheet (`Dust`) | 16875355806, 8x8 flipbook one-shot, random start | 6 | 1-3 | 0 -> 27 | speed 5-10, accel +20 Y, drag 5, Disc shape | Brightness 0.2, ZOffset -2.66, orange -> near-black | Large dark-red volume behind everything gives depth; negative ZOffset keeps it from covering the lava |
| Flame licks (`Fire`) | 13261053113, 4x4 | 35 | 0.03 | 0 -> 14 (+-9.4) | speed 2.5-16, VelocityParallel, spread 360 | Brightness 15, LE 1 | 0.03 s life at Rate 35 = roughly one single-frame flame per frame: flicker with almost no overdraw |
| Embers (`Spec26`) | 16879806460 | 11 | 0.43-1.43 | 0 -> 4.3 -> 0 | speed 8-155, accel -87 Y, spread 98 | Brightness 43, LE 1 | Wide speed range plus gravity makes spit arcs of mixed height |
| Fire body (`fire1`) | 138311755117172, 8x8 | 2 | 0.8 | 0 -> 22 | static | Brightness 45, never more opaque than 0.39 | Soft filler so the pool never looks empty between flickers |
| Low smoke x2 | 92784624481198 | 4 and 11 | 0.4-0.7 | 0 -> 15 | speed 35-55, accel -40 Y | Brightness 0.3, LE -0.2, LightInfluence 0.9 | Fast-out then pulled down: smoke hugs the rim instead of rising, keeps the silhouette low and wide |
| Spit streaks x2 | 15873103785, 16874241356 | 5 and 6 | 0.3-3.0 / 0.39-0.59 | peak 1.0 / 4.4 | speed 22-95, accel +12 / +95 Y, Disc, VelocityParallel | Brightness 5-10 | Vertical accents break the flat shape |
| Steam x4 | 18411302703 (8x8), 14068586530 (4x4) | 1 each | 1.5-3 | 14.8 -> 20.6 (+-5.8..9.3) | speed 0.26, accel +40 Y, drag 3, TimeScale 0.85 | grey LE 1, orange LE 1, and one pure black LE 0; min transparency 0.65-0.88 | Three colours of the same sprite at very low opacity: additive grey for heat haze, black for soot. Rate 1 with 1.5-3 s life means 2-3 big sprites alive each |

Steady-state cost is roughly 70-90 live particles (sum of Rate x mean lifetime), the single-frame flames contributing only ~1.

### B. Warning (2 emitters, enabled for 1 s, t = 3-4)

| Emitter | Texture | Rate | Lifetime | Size | Look | Why |
|---|---|---|---|---|---|---|
| Inner flash | 136255829679244 | 15 | 0.125 | 0 -> 26.4 | Brightness 25, LE -0.5, VelocityParallel spread 360, ZOffset 2, colour orange -> brown -> black, transparency starts at -1 | Rapid strobing shards; LE below 0 keeps them dark-edged so they read on top of bright lava |
| Outer ring | 78917347267888 (4x4 one-shot) | 20 | 0.2-0.3 | 0 -> 96 | Brightness 20, LE 0.5, flat on ground, ZOffset -3 | A ring that expands past the pool 20 times per second: the area of the coming blast is drawn before it happens |

The telegraph is exactly 1.0 s with its own sound. That is the reaction window; nothing else in the module changes at t = 3, so the change itself is the signal.

### C. Explosion (130 emitters, one `EmitParticles` call, t = 4)

All sizes are large because the source part is 28 x 26 studs. Groups by role, representative values:

| Role | Emitters (count) | Textures | EmitCount | Lifetime (s) | Size (studs) | Motion | Brightness / LE / ZOffset | Why |
|---|---|---|---|---|---|---|---|---|
| Core flash | Flash1, Flash2, Glow1, Glow, flare, inimpact, 2 glows (8) | 12015608187, 11934418999, 9515524899, 16879789169, 15501874945, 18708387837 | 1 each | 0.07-0.56, most under 0.2 | 0 -> 48 -> 19; 71-89 constant for glows | static | B 2-12, LE 1, ZOffset 5-6 | One-particle, sub-0.2 s flashes are the impact frame. High ZOffset puts them in front of all smoke |
| Strike column | 2x `Lightning Strike` at +26 studs, `elec4` at +40 studs | 14917060869, 15079469860, 124027613616091 (4x4 one-shot) | 1 each | 0.4 / 0-0.2 | 41.5 and 59.5 | static, FacingCameraWorldUp | B 5 and 100, LE 1 | The attachment is lifted so a 41-stud upright sprite stands on the ground. It links the blast to the sky and matches the lightning-strike sound |
| Lightning arcs | Lightning x3, speclighting x2, morelighnting x2, lighnting x2, elec1/2/5, LightningInner, Arc Lightning, Li (16) | 98123739622251, 107290544126158, 126278446906335, 16210396279, 112858133581568, 16569089330, 15306114459 ... | 1-15 | 0.01-0.45 | 7-56 | mostly static or VelocityParallel with speed 270-1770 and drag 10-31 | B 8-100; two use LE -3 with B 90 | Very short life and random 2x2/4x4 frames give a flicker. LE -3 with high Brightness prints black-cored bolts that stay readable over the white flash |
| Shock rings | A x2, iMpshock x2, Shocks, wave1, wave2Cresc, Circle, shock, shockwave, Impact559, shockwave5 (12) | 77071479586699, 88712490831441, 96507975999098, 123132013842454, 8048608283, 8904012224 | 1-6 | 0.06-0.5 (grey ones to 1.3) | 0 -> 28-96 | static, flat (VelocityPerpendicular) | orange B 2-15 LE 1; grey LE 0.3 | Orange rings finish in 0.1-0.3 s (speed read); grey rings last 3-4x longer (air displacement). The 96-stud ring is 3.4x the pool, selling scale |
| Ground scorch | 4 `Cracks` decals + outsidecrack + cracksmall | 79992075256136, 93199376039040, 74887324199266, 94469326409661, 127729105580512 | 1 each | 0.5, 1, 4, 4 (and 0.5, 1.5) | 0 -> 41-50; 20-30 constant | flat | B 0 orange, one white with LE -1.01 | The 4 s decals are the reason the model lives 5 s: the ground keeps the mark after the light show ends |
| Fire body | Fire x4, Fire29, Fire36, fire higher x2, Fire43, brst x2, extraimpact x6, Gparticles x6, Space Smoke 1 | 123465402549596, 13261053113, 95043974960996, 12406709969, 110181862245148, 116882606251346 | 1-6 | 0.1-1.9 | 0 -> 15-52 | speed 1-185, drag 2-5; many flat | B 7-65; colour blue `#5378ff` -> orange `#fa3e07` -> red `#ff3c00` | The `Charge` group starts blue for the first ~5% of life and turns orange: a hot-core frame that makes the orange look hotter by contrast |
| Sparks / embers | Spark x2, Spark3, Spec x2, Spec26, specs1/2/3, spec2, specszx, Imps, Sparks, ez (15) | 129831763599539, 124478322824231, 134851363436362, 16879806460, 16879797476 | 2-16 (total ~110) | 0.05-2.4 | 14.7 -> 0, or 0 -> 2-13 -> 0 | speed 20-320 (up to 712), drag 4-12, accel -36..-200 Y | B 8-100, LE 1, ZOffset 2-3 | High launch speed with drag 7-12 and strong gravity: an instant burst that stalls and rains. Three emitters are delayed 0.05 s so sparks appear after the flash frame, not hidden in it |
| Smoke | 10 emitters on an attachment rotated 90 deg, plus Rise Smoke1, Tics bottom1, ParticleEmitter2/5 | 8527116276, 92784624481198, 92314732309853, 78972929888306, 14842097696, 14945509165 | 1-12 | 0.5-3.5 | 0 -> 13-21 | speed 28-207, drag 3.75-16, accel -7..-87 Y | grey `#5b5b5b`, LE 0.3, LightInfluence 0.5, tagged `UseCastColor` | Radial low smoke; drag 16 on the fastest emitter makes a ring that stops abruptly. The attribute exists for ground tinting but this script never applies it (see Flaws) |
| Rocks | Rock | 133048383842937 (2x2) | 8 | 0.26-0.77 | peak 1.56 | speed 25-120, accel -194 Y | LE -1, tagged `GroundColor` | Small dark chips for weight; kept under 1 s |
| Inner jet (`Inner` part, 9 x 8 studs) | 6x `Kokuuritouch` | 11762072190, 17657522953, 72702239946509, 103786906155736, 134556193451511 | 1-3, EmitDuration 0.2 | 0.013-0.54 | 0 -> 7-29 | speed 504-718, drag 48-56, VelocityParallel, LockedToPart | B 8-33, one with LE -2 | Extreme speed and drag on a 0.02-0.06 s life = streak lines that appear already stretched. Streaming 0.2 s gives the blast a short hold instead of a single frame |

## Beams / trails

None. Vertical connection is done with upright one-shot flipbook sprites on raised attachments (+26 and +40 studs).

## Sound

| Sound | Id | Settings | When | Why |
|---|---|---|---|---|
| Idle loop | 97892730099386 | vol 0.4, looped, parented to the lava part | 0-8 s | Positional bubbling so the hazard can be located by ear |
| Pre-explode | 9116276946 | pitch 2.0, vol 0.3 | 3.0 s | Quiet, pitched-up cue; exactly 1 s lead |
| Strike (1 of 3, random) | 96715698936380, 94245829050956, 128358274249263 | RollOffMinDistance 100 | 4.0 s | Random pick avoids repetition when many pools detonate; 100-stud min distance keeps it full volume across the fight |

Three more sounds sit in the module and are never played (ids 698224146, 3518146972, 17823341683).

## Scripting technique

- One delayed thread (`task.delay(3)`) owns the whole second half; inside it plain waits of 1 s and 2 s. Nothing can cancel it: once placed, the pool always detonates on the client.
- The hazard is anchored to a world position, not to a character, so there is no follow logic.
- The spawn animation is done by overwriting the authored scale with a "column" value and tweening back to the authored value. The authored pose stays the source of truth.
- The pool's emitters are never emitted by script; they are left `Enabled` in the template and simply switched off at detonation.
- Cleanup: pool destroyed 2 s after its fade starts, explosion model after 5 s.

Reusable pattern (telegraphed ground hazard):

```lua
local TweenService = game:GetService("TweenService")

type HazardConfig = {
	dwell: number,      -- seconds the zone sits before warning
	warning: number,    -- telegraph length
	coolTime: number,   -- colour cool-down after the blast
	fadeDelay: number,
	fadeTime: number,
}

local function spawnGroundHazard(template: Model, warningFx: Attachment, burstTemplate: Model,
	position: Vector3, config: HazardConfig, emitAll: (Instance) -> ())

	local zone = template:Clone()
	zone:PivotTo(CFrame.new(position) * CFrame.Angles(0, math.rad(math.random(0, 359)), 0))

	local surface = zone:FindFirstChild("Surface") :: BasePart
	local mesh = surface:FindFirstChildOfClass("SpecialMesh") :: SpecialMesh
	local restScale = mesh.Scale
	mesh.Scale = Vector3.new(restScale.X * 0.4, restScale.Y * 25, restScale.Z * 0.4) -- falling column
	zone.Parent = workspace.Debris
	TweenService:Create(mesh, TweenInfo.new(0.3), { Scale = restScale }):Play()

	task.delay(config.dwell, function()
		local warning = warningFx:Clone()
		warning.Parent = surface
		task.wait(config.warning)
		warning:Destroy()

		for _, item in zone:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item.Enabled = false -- let live particles finish
			end
		end

		local burst = burstTemplate:Clone()
		burst:PivotTo(CFrame.new(position))
		burst.Parent = workspace.Debris
		emitAll(burst)
		task.delay(5, burst.Destroy, burst)

		TweenService:Create(mesh, TweenInfo.new(config.coolTime), { VertexColor = mesh.VertexColor * 0.4 }):Play()
		task.wait(config.fadeDelay)
		TweenService:Create(surface, TweenInfo.new(config.fadeTime), { Transparency = 1 }):Play()
		task.delay(config.fadeTime, zone.Destroy, zone)
	end)
end
```

## Why it works / what to steal

1. Three clear states with different motion: idle (slow, low, looping), warning (20 Hz strobing ring, 1.0 s), blast (everything under 0.3 s, then residue). A player can tell the state from a glance.
2. The warning ring grows to 96 studs while the pool is 20: it previews the blast size, not the pool size.
3. Arrival is a scale trick on the one mesh (x26 tall, x0.37 wide -> rest in 0.3 s). No projectile asset needed.
4. Heat is VertexColor above 1 on a textured mesh, then multiplied by 0.4 to cool. One property tween changes the whole material state.
5. Single-frame flames: lifetime 0.03 s at Rate 35 gives flicker at ~1 live particle.
6. Blast layering by duration: flashes 0.07-0.2 s, orange rings 0.1-0.3 s, fire 0.1-1.9 s, sparks to 2.4 s, smoke to 3.5 s, scorch decals 4 s. Every layer outlasts the one in front of it.
7. Sparks delayed 0.05 s so they are not drawn inside the flash frame.
8. Negative LightEmission (-0.5 to -3) with Brightness 25-90 for dark-cored lightning and shards that stay visible over white flashes.
9. Blue first key (`#5378ff`) on the fire colour sequence for a hot-core frame before the orange.
10. Upright 41-60 stud sprites on attachments raised 26-40 studs give vertical scale without a beam.
11. Random yaw on spawn and 1-of-3 random strike sound for free variety.

## Flaws / anti-patterns

- The 2 s volume fade is applied to the sound template inside the module, not to the playing clone. The clone is unaffected and the template is left at volume 0, so every later pool that picks that strike sound plays it silently until the module is reloaded. Always tween the instance returned by the play helper.
- No distance cull and no cancellation: 130 emitters and ~470 particles fire for every pool regardless of camera distance, and the client detonates even if the server removed the hazard.
- `UseCastColor`, `GroundColor`, `Use_Ground_Color`, `Ground_Only`, `Material_Blacklist`, `ChangeColor`, `hakiColor` attributes are present on emitters but this script never reads them: smoke stays `#5b5b5b` on every surface.
- Three unused sounds and many leftover tool attributes (`TimeScale_*`, export GUIDs) ship in the module.
- The script indexes the lava mesh child by a different name than the extract shows (see Gaps).
- Fixed 3 s + 1 s timings are hard-coded; a server-driven duration cannot be passed in.

## Gaps

- The script addresses the mesh child as `Mesh`; the extract lists it as `SpecialMesh`. Either the extract normalised the name or the shipped script errors on spawn. Not verifiable from the extract.
- `SetVFXVisible` is defined outside the files studied; described here as "disable emitters" (inferred from use).
- `PartBits` with `EffectType = "Magma"` belongs to another module; its visuals are not covered here.
