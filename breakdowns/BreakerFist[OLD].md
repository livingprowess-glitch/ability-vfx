# BreakerFist[OLD] (legacy module)

## 1. What the player sees
The caster's right fist gathers a faint white shimmer of rings and spinning wind for about two thirds of a second,
then a pale-yellow air blast erupts 9 studs in front of them: a long forward cone, a wider wind tunnel, a ring,
stacked shockwave sprites, speed lines and a puff of grey dust.

Category: **slam / AoE punch blast** (charge then release). 120 script lines, 53 instances, 25 emitters, 3 mesh
layers, 1 light. This is the *old* version; a newer module with the base name exists. Use this file mostly as a
record of what to avoid (see "Why it is old").

## 2. Timeline
All times are hardcoded; there is no speed parameter.

| t (s) | what fires | values |
|---|---|---|
| 0 | Cancel listener | watches the character's status folder; if the "move active" marker is removed, destroy the charge attachment and block the release |
| 0.05 | Sounds | inhale `snd 7048829330` (speed 0.9, vol 1) + charge `snd 933420012` (speed 1.2, vol 0.525), parented to the root part |
| 0.05 | Charge attachment | cloned onto the **Right Arm**; 4 emitters are authored Enabled so they stream at their Rate, plus one burst each (see 5a). Safety destroy at 3.05 |
| 0.5 | Gate | if cancelled, stop here; otherwise wait another 0.225 |
| 0.725 | Charge off | every charge emitter disabled (remaining particles die within 0.2-0.75 s) |
| 0.725 | Camera shake | intensity 60, range 50 studs, 0.25 s |
| 0.725 | Blast model | cloned and pivoted to root CFrame * (0, 0, -9), so the centre is 9 studs ahead |
| 0.725 | 3 mesh layers | SpecialMesh scale 0 -> authored: 0.35 s (cone) or 0.5 s (ring, tunnel), Quad Out; decal fade to 1: 0.3 s (cone) or 0.64 s (others) |
| 0.725 | Particle burst | 21 emitters on the blast part, all at once (no EmitDelay staggering) |
| 0.725 | PointLight | Brightness 0.5 / Range 18 -> 0 over 0.3 s |
| 0.725 | Sound | explosion `snd 3802269741` (speed 1.4, vol 0.65) at the root position |
| ~1.1 | Flash layers gone | sprite lifetimes 0.07-0.4 s |
| ~1.8 | Dust gone | dust lifetime 0.7-1.1 s |
| 3.725 | Cleanup | blast model destroyed |

Total: about **1.8 s visible** (0.675 s charge + about 1.1 s release), 3.7 s to cleanup.

## 3. Camera, screen and lighting
- **Shake** at release only: intensity 60 (the shake helper turns that into magnitude 3.0, roughness 9, 0.02 s fade
  in), applied only to players within 50 studs, held 0.25 s then faded. Why: one shake on the frame the fist
  connects sells weight; the charge is left clean so the release contrasts (inferred).
- **PointLight** white, Brightness 0.5, Range 18, tweened to 0 in 0.3 s. Why: a brief local light makes nearby
  surfaces flash with the blast. At 0.5 it is too dim to notice in daylight; newer modules in this batch do not
  rely on it and add a screen flash and contrast flash instead.
- No screen flash, colour correction, FOV or blur. Compared with the newer heavy hits in this batch (which pair
  shake with a 0.03-0.45 s tinted screen flash and a 0.15 s contrast flash) the release feels flatter.

## 4. Mesh VFX
All three are invisible Parts with a file SpecialMesh and a Decal that textures it. They are siblings in one
folder and are **not** start/end pairs despite the names. Offsets below are relative to the blast centre (9 studs
ahead of the caster); forward = -Z.

| layer (template name) | mesh id | decal texture / colour | part size | orientation | offset | grow | fade |
|---|---|---|---|---|---|---|---|
| Forward cone ("Start") | mesh 18739246604 | tex 132618291249051, `#c3c096` (khaki white) | 6.2 x 27.0 x 6.2 | (0, -90, -90): the 27 stud long axis lies along the punch direction | 3.1 ahead | scale 0 -> (0.007, 0.039, 0.007) in 0.35 s Quad Out | 0 -> 1 in 0.3 s |
| Wind tunnel ("Start2") | mesh 7628060784 | tex 107730493714449, `#fffcd0` (cream), starts at 0.5 transparency | 13.2 x 26.6 x 13.2 | (59.8, 91.7, 90.5): same forward axis with a 60 degree roll | 1.8 ahead, 0.3 up | scale 0 -> (4.76, 26.6, 4.76) in 0.5 s Quad Out | 0.5 -> 1 in 0.64 s |
| Ring ("End") | mesh 8501563708 (shockwave ring, reused by other modules) | tex 125292877384397, white, Top face | 12.0 x 12.9 x 13.1 | (0, -90, 0) | 1.5 behind centre | scale 0 -> (0.53, 0.43, 0.42) in 0.5 s Quad Out | 0 -> 1 in 0.64 s |

Why these choices:
- **Position**: cone and tunnel sit ahead of the centre and the ring slightly behind it, so the blast reads as
  travelling away from the fist, not as a sphere around a point.
- **Rotation**: the long axes are aligned to the caster's look vector; the tunnel's extra roll just desynchronises
  its texture seam from the cone's (inferred).
- **Size**: 27 studs long by 6-13 wide matches a forward hitbox; the narrow fast cone (0.35 s) inside a wider slow
  tunnel (0.5 s) gives a bright core with a softer envelope.
- **Timing**: decal fade (0.3 / 0.64 s) is close to the scale time (0.35 / 0.5 s). The cone is invisible before it
  finishes growing and the other two linger 0.14 s after they stop; the mesh is mostly seen at partial size.
- Growing every axis from zero is the weak point: the shape "inflates" from a dot. The newer Start/End system grows
  from a real starting size and can scale axes differently (thin and tall -> wide and flat), which reads as a wave.

## 5. Particle stack

### 5a. Charge (attachment on the right arm, t = 0.05 to 0.725)
All four are authored Enabled (streaming) and LockedToPart or near-zero speed so they stick to the moving fist.

| role | texture | burst / rate | lifetime | size | transparency | other |
|---|---|---|---|---|---|---|
| Shine | tex 9849940502 | 2 / 8.5 per s | 0.35 | 4.4 -> 0 | 0.93 -> 1 | LE 1, Brightness 2, ZOffset 0.7 |
| Spinning ring | tex 10371127986 | no count / 35 per s | 0.2 (TimeScale 0.45) | 3.5 -> 3.9 -> 0 | about 0.89 at best | RotSpeed 1500, Brightness 6, ZOffset -1, velocity-perpendicular |
| Converging shock rings | tex 10316078099 | 15 / 25 per s | 0.2-0.5 | 6 -> 0 | 0.97 -> 1 | Brightness 15, RotSpeed +-150, spread 360, ZOffset 2.4 |
| Wind flipbook | tex 15710960745 (4x4, one-shot) | 6 / 20 per s | 0.25-0.75 | 5 constant | 1 -> 0.925 -> 1 | spread 360 |

Why: every charge sprite **shrinks to zero**, the standard "energy being drawn in" read, the opposite of the
release where everything grows. Transparencies of 0.89-0.97 look invisible on paper, but with LightEmission 1,
Brightness up to 15 and 25-35 overlapping particles per second they add up to a soft glow. That is a fragile way to
get brightness (it collapses on bright backgrounds).

### 5b. Release (21 emitters on the blast part, t = 0.725)

| role | emitters | texture ids | count | lifetime | size (studs) | speed / drag | look |
|---|---|---|---|---|---|---|---|
| Core glow | Center, Glow | tex 1084975295, tex 1075864321 | 1 each | 0.4, 0.35 | 8.9 -> 15.6; 6.2 -> 10 | about 0 | LE 1, transparency 0.86-0.96, ZOffset 1.2 / 0.5 |
| Stacked shockwave sprites | 2x Shockwave, WaveBig, MainWave, Circle, Middle1 | tex 17604029439, 17771408658, 17820043242, 7216856402, 8214517543 | 1-3 each | 0.18-0.37 | 0 -> 13-25 | 0.1-11, velocity-perpendicular | white and `#ffff7f`, Brightness 6-10, transparency 0.88-0.98, ZOffset 0.9-2 |
| Forward ring train | 4 unnamed + Shockwave2 | tex 12923251942, tex 12043778355 | 2 each (6 for the flipbook one) | 0.1-0.2 | 0 -> 6.4, 9.8, 16.6, 16.6, 15 | 0-17, spread 14-15 (two) and 360 | `#ffff7f`, Squash 0 -> 0.19 |
| Wind spirals | Wind1, Wind3, Wind360 | tex 10859315454, tex 14329791140 (4x4) | 6, 6, 3 | 0.1-1.0 | 0 -> 8.4 / 16.8 / 11.2 | 1.7-7.8, drag 6, spread 24-28 (360 for one) | LockedToPart, RotSpeed -15 to -21; one is tinted `#00aaff` with Brightness 0 (stray blue) |
| Speed lines | Lines | tex 7216853032 | 12 | 0.07-0.12 | 0-2.65 with Squash 4 (long thin) | 25-100, spread 3, disc shape | velocity-parallel, `#ffff7f`, Brightness 5, ZOffset 2 |
| Dust | DustUp | tex 6741906057 | 10 | 0.7-1.1 | 0 -> 5.6 | 0-56, drag 6, accel (0, 0, -11.2), spread 25 | grey `#aaaaaa`, LE 0.45, LightInfluence 0.35, from an attachment 3.5 studs below centre |
| Debris bits | Bits | tex 15740276373 (2x2 random frame) | 10 | 0.4-0.6 | peak 0.28 | 0-89, drag 6 | LE -1 (dark), TimeScale 0.85 |

Why it reads: yellow-white additive rings at three sizes (6, 10, 17 studs) emitted along the forward axis fake a
cone of concentric shock rings; a 0.07-0.12 s burst of 12 speed lines gives the snap; dust at ground height and
dark bits give the only non-additive values so the effect has some contrast.

## 6. Beams, trails, sound, scripting
- No beams or trails.
- **Sound**: inhale pitched down (0.9) and charge pitched up (1.2) layered at the start; explosion pitched up 1.4
  (shorter, punchier) at release. A fourth sound (a smash, `snd 9118613444`) sits in the module and is never played.
- **Params**: only `Character`.
- **Cancel handling**: the charge can be interrupted; a ChildRemoved listener on the status folder destroys the
  charge attachment and sets a flag so the release never plays. This is the one idea worth keeping, in cleaner form:

```lua
--!strict
-- Charge that is cancelled the moment the server-side "move active" marker disappears.
local function runChargeThenRelease(character: Model, chargeTime: number, onRelease: () -> ())
	local status = character:FindFirstChild("Status")
	local arm = character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")
	if not status or not arm then return end

	local charge = script.Charge:Clone() :: Attachment
	charge.Parent = arm

	local cancelled = false
	local conn: RBXScriptConnection
	conn = status.ChildRemoved:Connect(function(child)
		if child.Name == "MoveActive" then
			cancelled = true
			conn:Disconnect()
			charge:Destroy()
		end
	end)

	task.delay(chargeTime, function()
		conn:Disconnect()
		if cancelled then return end
		for _, emitter in charge:GetChildren() do
			if emitter:IsA("ParticleEmitter") then emitter.Enabled = false end
		end
		task.delay(1, charge.Destroy, charge) -- let live particles finish
		onRelease()
	end)
end
```

## 7. Why it is old (contrast with the newer modules in this batch)

| topic | this legacy module | newer modules (beam nuke, burner pillar, blade snap) |
|---|---|---|
| Mesh animation | script loops over mesh parts, zeroes the SpecialMesh scale and tweens back; durations chosen by `if name == "Start"` | Model{Start, End} pairs with attributes (Duration, easing per channel, start transparency) fired by one shared mesh-emit helper; artists tune without touching code |
| Mesh motion | uniform inflate from zero, no travel, no rotation | Start and End differ in size per axis, position and rotation, so a layer flattens, rises or spins while fading |
| Timing | literals 0.05, 0.5 + 0.225; a `task.wait` nested inside a `task.delay` | beats divided by a `Speed` param so VFX stays in sync when the animation is sped up |
| Staggering | everything fires on one frame | `EmitDelay` / `EmitDuration` attributes sequence layers inside one burst |
| Screen | shake only | shake + tinted screen flash + contrast flash on the impact frame |
| Colour | fixed yellow-white | variant recolouring helper applied to every clone |
| Ground | none; dust floats at a fixed offset | raycast to the floor, effects aligned to the surface normal |
| Rig | `Right Arm` hardcoded (R6 only) | root part / pivot based |
| Brightness | sprites at 0.86-0.98 transparency relying on additive stacking | lower transparency, HDR colours and Brightness 10-25 with deliberate dark layers for contrast |
| Hygiene | unused dust part (2 emitters), unused sound, stray blue emitter with Brightness 0, an emitter with no EmitCount | mostly consistent attribute sets |
| Scale | 25 emitters, 3 meshes | 110-400 instances per effect |

What still holds up: the charge/release contrast (shrinking sprites then growing ones), the forward layout of the
blast (9 studs ahead, long axis on the look vector), the single shake on release, pitch-shifted layered sounds.

## Rules
1. Charge sprites shrink (size -> 0, lifetimes 0.2-0.5 s), release sprites grow (0 -> 13-25 studs in 0.18-0.4 s).
2. Put a forward blast's centre about 9 studs ahead of the root and align long meshes to the look vector.
3. Nest a narrow fast layer (0.35 s) inside a wide slower layer (0.5 s).
4. Stop charge emitters at release; do not destroy them until their particles are gone.
5. Always handle cancellation of a charge.
6. Keep one dust/debris layer in non-additive greys so the additive stack has something to contrast with.
7. Mesh fade should outlast mesh growth by 10-30 percent, never end before it.

## Anti-patterns seen
- Mesh timing chosen by instance name inside the script.
- Layers named Start/End that are not a start/end pair.
- Uniform scale-from-zero mesh pops.
- Fixed wall-clock delays that ignore animation speed.
- Near-invisible particles (transparency above 0.9) compensated by Brightness and count.
- Rig-specific limb names.
- Dead assets left in the module (unused part, sound, zero-brightness emitter).
- No impact flash on a heavy hit.

## Gaps
- The burst size used for the one charge emitter without an `EmitCount` attribute depends on how the emit helper
  treats a missing value; not determinable from the extract.
- Mesh and texture appearance is inferred from names, sizes and usage; the images were not viewed.
- The newer same-named module was not part of this batch and is not compared line by line.
