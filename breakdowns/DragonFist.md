# DragonFist - fiery rising uppercut with a recolourable aura

## 1. What the player sees

The caster's body flashes with a tinted overlay and the right arm ignites with trails and flame; a fraction of a
second later a ground ring and rising flame meshes burst at their feet, a spinning orange swirl wraps them, and
an upward stack of over-bright pillars, discs and shock rings erupts around the torso with a hard shake.
**Category: slam / AoE (self-centred rising strike), with a short arm charge.**

Script: 242 lines. Instances: 201 (21 mesh layers' parts, 66 emitters, 6 trails, 1 BodyVelocity, 1
AngularVelocity). `Fire(ctx, params)`: `params.Character`, `params.ReiatsuColor` (a Color3, the player's energy
colour, called `C` below). There is a sibling module `DragonFist_Part2` that is not part of this file.

## 2. Timeline

Odd decimals in the script (0.2322, 0.0957, 0.2391, 0.0287, 0.0304, 0.2522) are all clean keyframe times divided
by 1.15 (0.267, 0.11, 0.275, 0.033, 0.035, 0.29), so the effect was timed against the animation played at speed
1.15 (inferred from the arithmetic).

| t (s from Fire) | What fires | Values |
|---|---|---|
| 0 | Highlight on the character | fill `C`, FillTransparency 0.5 -> 1 over 0.75 s, outline hidden, depth mode Occluded; destroyed at 0.85 s |
| 0 | Listen for a `Stunned` child in the character's status folder | on stun: destroy everything in the cleanup list |
| 0 | Clone 2 arm trails onto the right arm, recolour to `C` | disabled at 1.0 s, destroyed at 3 s |
| 0 | Clone arm fire (1 attachment with 3 emitters + 4 loose emitters) onto the right arm, recolour every emitter named `ColorChange` to `C` | streams until 1.0 s, destroyed at 2 s |
| 0.232 | Clone `StartupModel` at the root CFrame | 3 s; 3 mesh layers via the mesh emitter (one recoloured), burst the `upsmoke` part's 18 emitters |
| 0.328 | Clone `tp` at root * (0, 4, 0); recolour emitters tagged `Color`; burst | 10 s lifetime |
| 0.328 | Clone `SwirlingTrails` at root * (0, 3, 0); recolour its 3 trails; every Heartbeat set its position to root + (0, 6, 0) | trails disabled at 0.567, destroyed at 2.33 |
| 0.328 | Shake at root | Intensity 45, Range 45, Duration 0.35 |
| 0.357 | Clone `jub` at root * (0, 1.25, 0); recolour tagged emitters; burst (8 emitters) | 7 s |
| 0.387 | Clone `HitModel`, pivot to root * (0, 2.35, 0); 11 mesh layers (one recoloured); no loose parts emit | 3 s |
| 0.387 -> 1.09 | Mesh layers play 0.13-0.7 s | section 4 |
| ~1.0 | Arm trails and fire stop | |
| ~3.4 / 3.7 | Last startup smoke (2.5-3.4 s life) and `tp` dots (1.5-3 s) gone | |

**Total: about 1.1 s of action, smoke tail to about 3.7 s.** The final `task.wait(0.252)` in the script has
nothing after it.

The spacing is a tight cascade: ground layer (0.232), then 96 ms later the swirl + shake, then 29 ms and 30 ms
later the two strike layers. Three spawns inside 60 ms read as one impact with internal texture rather than
three separate events.

## 3. Camera, screen and lighting

- **Shake** at 0.328 s: Intensity 45 (camera-shaker magnitude 2.25, roughness 9), Range 45 studs, 0.35 s. Placed
  on the swirl spawn, 60 ms before the brightest mesh layers, so the camera is already moving when the flash
  peaks (inferred intent: shake slightly leads the visual peak to sell weight).
- **Highlight** for the first 0.75 s: half-transparent fill in the player's energy colour, Occluded depth mode
  (does not show through walls), outline off. It is the "powering up" tell and doubles as personalisation.
- No lights, FOV or post effects. Brightness comes from decals with colour multipliers up to x3.5 million (the
  value is stored HDR, so the decal clips to pure white).

## 4. Mesh VFX

All layers are `Model{Start, End}` pairs fired through the mesh emitter: the Start clone tweens to End's size and
CFrame over the model's `Duration`, from `StartTransparency` to 1; a SpecialMesh child tweens its scale with
`Mesh_TweenParams`; a Decal child fades from `Decal_StartTransparency` (default 0) with `Decal_TweenParams`, and
the part itself stays invisible. Several layers carry an `EmitDelay` attribute (0.05-0.35 s), but the mesh
emitter does not read it, so **every layer in a model starts on the same frame**. Offsets below are relative to
the character's root (root is about 3 studs above the floor).

### StartupModel (t = 0.232, at the root)

| Layer | Mesh / look | Start -> End size | Position (y vs root) | Rotation | Duration, easing, transparency | Why |
|---|---|---|---|---|---|---|
| ehe6 | plane mesh 8501563708 with top decal 127876512394561, mesh scale 0.094 -> 0.316 | 2.1 x 2.8 x 2.9 -> 2.2 x 9.3 x 9.8 | +0.3 -> -3.2 | rolled 90 (lies flat), yaw turns about 85 degrees | 0.45 s, part Cubic Out, mesh Cubic Out, decal Quad Out, decal 0 -> 1 | ground decal that expands 3.4x and drops to the floor while twisting: the stomp mark |
| ColorMesh | flame-like mesh 71508918655028, decal 89931356173315 recoloured to `C` | 0.22 x 0.68 x 0.24 -> 1.1 x 1.9 x 1.2 (mesh 0.28 x 0.68 -> 1.39 x 1.86) | -2.4 -> +1.0 | yaw 72 -> -137 (turns 151 degrees) | 1.0 s, Cubic Out part, Sine Out mesh, decal Cubic Out | a small tongue of player-coloured flame rising from the floor to the waist; the longest mesh, it carries the colour |
| AnotherWind | MeshPart 7430299023 (swirl), Neon grey #a2a2a2, double sided | 5.3 x 2.5 x 5.3 -> 17.7 x 2.0 x 17.7 | -2.0 -> -2.2 | upside down (roll 180), yaw 0 -> 180 | 0.5 s, Cubic Out, transparency 0.7 -> 1 | floor wind that widens 3.3x and turns half a revolution: dust being blown out |

### HitModel (t = 0.387, centred 2.35 studs above the root)

| Layer | Mesh / look | Start -> End size | Position (y vs HitModel centre) | Duration, start transparency | Why |
|---|---|---|---|---|---|
| Forward | MeshPart 7183193422 (spike), Neon white | 5.2 x 4.8 x 5.1 -> 0.84 x 9.6 x 0.84 | -4.9 -> +2.9 | 0.22 s, Sine Out, 0.79 | a pillar that shoots up 7.8 studs while thinning 6x: the upward thrust line |
| Model (0.4) | plane 8501563708, decal 9622368924 (HDR white), mesh 0.257 x 0.051 -> 0.074 x 0.372 | 7.7 x 1.0 x 1.0 -> 2.2 x 7.4 x 7.4 | +4.5 -> +1.1 | 0.4 s, Cubic Out, decal 0 | a long thin streak that collapses into a 7-stud disc: line-to-flash morph |
| Model (0.175) | plane, decal 99385499297931 (HDR white), mesh 0.127 -> 0.183 x 0.236 | 1.9 x 3.6 -> 2.7 x 6.6 | -7.4 -> +3.4 | 0.175 s, Sine Out, 0.66 | a flash disc that rockets up 10.7 studs in 0.175 s (61 studs/s): speed read |
| Model (0.13) | plane, decal 138641485155341 (x3.9), mesh 0.26 x 0.027 -> 0.148 x 0.198 | 43.7 x 3.2 x 3.2 -> 24.9 x 23.2 x 23.2 | +2.7 -> +7.0 | 0.13 s, Sine Out, 0.8 | the biggest layer: a 44-stud horizontal slash that folds into a 23-stud burst above the head in 8 frames |
| Shock1 | MeshPart 84070513778170 (ring), Neon #bcbcbc | 2.3 x 1.25 x 2.3 -> 11 x 0.15 x 11 | +0.4 -> -3.5 | 0.25 s, Cubic Out, 0 | ring that flattens 8x and drops to the floor while widening 4.7x: ground shock |
| Wind | MeshPart 4681227436 (swirl), Neon, double sided | 4.4 x 4.5 x 4.2 -> 8.8 x 0.9 x 8.9 | +7.1 -> +3.2 | 0.23 s, Sine Out, 0.8; yaw 0 -> 109 | swirl that comes down from above the head, flattening: air pulled into the strike |
| a (0.4) | plane, decal 73599635411123 (ZIndex 4), mesh 0.127 -> 0.612 | 2.9 x 2.4 -> 14 x 8.7 x 8.8 | -7.4 -> -0.2 | 0.4 s, Cubic Out, decal 0 | wide flash rising from below the floor to the centre |
| a (0.7) | MeshPart 119539621916735, Neon grey #989898, double sided | 0.78 x 1.9 x 0.78 -> 9.9 x 15.2 x 9.9 | +1.4 -> -0.3 | 0.7 s, Cubic Out, 0.85; yaw 90 -> -122 (212 degrees) | a tall faint twister around the body; longest HitModel layer = residue |
| a (0.6) | MeshPart 7430299023 (swirl), grey | 2.9 x 0.7 x 2.9 -> 7.7 x 6.5 x 8.4 | -1.6 -> +2.0 | 0.6 s, Cubic Out, 0.5; yaw 180 -> -83 | swirl that rises and thickens: the upward spiral |
| ColorMesh | flame mesh 71508918655028, decal recoloured to `C` | mesh 0.298 x 0.726 -> 1.62 x 1.70 | -2.0 -> -0.7 | 0.5 s, Sine Out mesh, Cubic Out decal; yaw -18 -> 133 | the coloured flame again, at hit time |
| ehe9 | MeshPart 5697933202 (sphere), ForceField material white | 5.8 cube -> 17.4 x 14.1 x 17.4 | +2.4 -> +0.05 | 0.31 s, Cubic Out, 0.9 | ForceField material gives a refractive-looking energy shell; tripled in 0.31 s it is the blast dome |

Patterns: **lines that collapse into discs** (Model 0.4 and 0.13) and **discs or rings that drop and flatten to
the floor** (Shock1, Wind, ehe6) are the two shape moves. Rising layers last 0.13-0.22 s; widening/residue layers
0.4-1.0 s. Every big layer also rotates on yaw by 85-212 degrees during its tween so nothing reads as a static
scale-up.

## 5. Particle stack

### 5a. Arm fire (right arm, streaming 0-1.0 s; recoloured)

| Emitter | Texture | Rate | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| ColorChange (attachment, 0.54 below arm centre) | 12160798454 | default | 0.3 | 0 -> 2.2 | Brightness 12, Squash 0.225, locked to arm |
| ColorChange / black streak pair | 18759586432 | 25 | 0.1 | 0.76-1.1 -> 0 | VelocityParallel, Speed 33, TimeScale 0.15 (slowed 6.7x: lingering flames), one black #070707 under one Brightness-25 coloured |
| ColorChange x2 | 11794599322 (4x4 one-shot) | 15.6 | 0.25 | 0 -> 1.37 | rotations -90 and +90: mirrored pair |
| ColorChange | 14390491754 (4x4) | 12.5 | 0.25-0.45 | 0 -> 1.18 | Brightness 15 |
| ColorChange | 11799607237 (8x8 at 30 fps) | 55 | 0.4-0.8 | 2.6 -> 1.2 | the main fire flipbook |

All emitters recoloured here use solid colour, so the authored orange (#ea5632) is only the preview colour; the
black streak is not named `ColorChange` and stays black for contrast.

### 5b. Startup ground (`upsmoke`, burst at 0.232)

| Role | Texture | EmitCount | Lifetime | Size | Notes |
|---|---|---|---|---|---|
| dust plume | 80666333023927 | 8 + 2 | 0.45-2.44 | 0.7 -> 4.7 | Speed 1.4-38, SpreadAngle (0, 999), Drag 5-6.5 |
| big flat puffs | 76895835664053, 132094999900965 | 1 + ? | 1-2.3 | 0 -> 17.4 / 8.8 | VelocityPerpendicular, fade 0 -> 0.7 within 5 % of life |
| impact ring | 15351058401 (one-shot) | default | 0.1 | 0.9 -> 18.3 | Disc shape, locked |
| low smoke | 80666333023927 (4x4) | 2 | 2.5-3.4 | 0 -> 3.6 | the long residue |
| shock rings | 134323380005873, 114681073274543 | 1 + 1 | 0.7, 0.125 | 0 -> 6.3-7 | one 0.125 s pop, one 0.7 s slow ring |
| side smokes (6) | 123396583337759, 116535655897049, 132824412466043, 133160817995229 | 2-10 | 0.25-1.4 | 1-4 | LightInfluence 0.8 (lit by the scene, so smoke matches the map) |
| crouch rocks | 18281363104 | 10 + 10 | 0.2-1.0 | 0.19 -> 0 | gravity -57 / -14, Brightness 15 on #3a3a3a |

### 5c. `tp` (4 studs above the root, burst at 0.328)

Disc-shaped emitters firing downward (`EmissionDirection Bottom`, Spread +-65): two Smokey layers (tex
11799607237, 8x8, 4 each, 0.6-1.5 s, one coloured one black), two Fireey layers (13795988483, 1 each, one black),
Fire1 (15680352488, 4) and Fire2 (11499447365, 4), Dot embers (10477188774, 4, 1.5-3 s, Brightness 25). Black
twins of the coloured fire are the contrast trick again: on a light map the black copies give the fire an edge.

### 5d. `jub` (1.25 above the root, burst at 0.357)

| Emitter | Texture | Count | Lifetime | Notes |
|---|---|---|---|---|
| 1 (streaks) | 8708744804 | 5 | 0.07-0.25 | Speed 0.2-82, Squash to 3, VelocityParallel |
| Shockwave | 13341303510 (4x4 at 700 fps) | 1 | 0.11 | size 9.4, Squash -0.5 -> 0.4; a flipbook played at 700 fps finishes in one frame: a random frame per emit |
| Shockwave | 17603762485 | 1 | 0.13 | size 12.3, Speed 87, Brightness 25 |
| Specs x3 | 17709471437, 14841742498 (8x8) | 2, 2, 1 | 0.1-0.24 | Brightness 7-25, Speed up to 113, RotSpeed -1500 |
| 5 | 12865691168 (8x8) | 2 | 0.3-0.5 | Brightness 8, colour #ff5e01 -> #ff0000 |

## 6. Beams and trails

- **Arm trails** (2): Trail2 between attachments 1.06 studs apart along the arm (tex 10895552329, Brightness 4,
  lifetime 0.4, opaque -> clear); Trail1 between attachments 2.9 studs apart across the arm (tex 17867304586,
  Brightness 2, FaceCamera, TextureLength 25 static, WidthScale 0.8 -> 0). Both recoloured to `C`. One thin
  along-arm trail plus one wide across-arm ribbon gives a swept fist without trailing the whole limb.
- **Swirling trails** (3): a 1.8-stud part with three arms (attachments 6.8-9 studs out), each arm carrying a
  trail between two attachments 6.8 studs apart (tex 8746844159, Brightness 5, FaceCamera, lifetime 0.25,
  WidthScale 0 -> 0.17 -> 0, #ff5500 recoloured). The part has an AngularVelocity of 14 rad/s (about 800
  degrees/s) on Y and a BodyVelocity; the script overwrites its position every Heartbeat to root + 6 studs up,
  so physics provides the spin and the script provides the follow. The trails are switched off after 0.239 s:
  about 1.9 revolutions, three ribbons drawing a tight cyclone around the upper body.
- No beams.

## 7. Sound

None in this module (the sound is presumably played by the server or the second part; not in the extract).

## 8. Scripting technique

- **Per-player colour.** One Color3 recolours trails (`ColorSequence.new(C)`), emitters by name (`ColorChange`),
  emitters by CollectionService tag (`Color`), and the decal of any mesh layer named `ColorMesh` (both its Start
  and End decal, so the tween keeps the colour). Contrast layers (black twins, grey meshes, white flashes) are
  left alone, so every recolour keeps the same value structure.
- **Mesh layers batched.** Each model's children are scanned: Models become mesh-emitter requests, collected in
  one table and sent to the dispatcher in one call; loose BaseParts (other than the PrimaryPart) are burst with
  the shared emit helper.
- **Physics spin + scripted follow.** The swirl part keeps its AngularVelocity constraint for spin while a
  Heartbeat loop pins its position; the loop exits when a flag drops, the part is removed or the root leaves
  the living folder.
- **Stun cancel**: a ChildAdded listener on the status folder destroys all spawned items when `Stunned`
  appears. As decompiled, the stage guard is a copy of the flag taken before the listener could change it, so
  later stages still spawn after a stun; only already-spawned items are removed. Treat this as a bug to avoid:
  read the live flag (or the status) at each stage.
- **Animation-locked timing**: delays are keyframe times divided by the animation speed (1.15).

Fresh generic snippet: recolour an effect by names, tags and mesh-layer names, leaving contrast layers alone.

```lua
--!strict
local CollectionService = game:GetService("CollectionService")

local COLOR_NAME = "ColorChange"
local COLOR_TAG = "Color"
local COLOR_MESH = "ColorMesh"

local function recolor(root: Instance, color: Color3)
	local seq = ColorSequence.new(color)
	for _, inst in root:GetDescendants() do
		if inst:IsA("ParticleEmitter") then
			if inst.Name == COLOR_NAME or CollectionService:HasTag(inst, COLOR_TAG) then
				inst.Color = seq
			end
		elseif inst:IsA("Trail") or inst:IsA("Beam") then
			if inst.Name ~= "Black" then
				inst.Color = seq
			end
		elseif inst:IsA("Model") and inst.Name == COLOR_MESH then
			for _, partName in { "Start", "End" } do
				local part = inst:FindFirstChild(partName)
				local decal = part and part:FindFirstChildOfClass("Decal")
				if decal then
					decal.Color3 = color
				end
			end
		end
	end
end
```

## 9. Why it works / what to steal

- A 60 ms cascade of three spawns makes one dense hit.
- Shapes with motion: line-to-disc collapses, floor-dropping rings, rising pillars that thin, every layer turning
  85-212 degrees.
- Colour personalisation that keeps value contrast (only named/tagged layers recolour).
- Highlight overlay for 0.75 s as a cheap whole-body tell.
- ForceField material sphere for an energy dome without a custom texture.

Flaws:
- Stun guard does not stop later stages (see section 8).
- `EmitDelay` on mesh layers is ignored by the mesh emitter, so the authored stagger inside HitModel (0.05-0.35
  s) is lost and every layer starts at once.
- `SpeedLines` and `EffectsPart` (purple flames, 75-dot bursts, two trails, 18 instances) ship in the module but
  are never used.
- No distance culling and no sound.
- The swirl follow loop writes Position on an unanchored part that also has a BodyVelocity: the two fight each
  frame (works, but wasteful).

## 10. Rules

1. Time stages from the animation's keyframes divided by its playback speed.
2. Cluster the impact spawns within about 60 ms; place the shake on the first of them.
3. Recolour by explicit opt-in (name or tag), never everything; keep black and white layers fixed.
4. Give each mesh layer a yaw turn of 90-210 degrees over its life.
5. Strike layers 0.13-0.25 s; residue meshes 0.5-1.0 s.
6. Re-check the live cancel state before every stage.
7. Use the attribute the mesh emitter actually reads for delays, or spawn the layer later from script.

## 11. Anti-patterns seen

- Guard flag copied by value before the cancel listener can update it.
- Unused templates shipped in the module.
- Authoring delay attributes for a player that ignores them.

## Gaps

- Which emitters carry the `Color` tag is not in the dump (tags were not extracted); described by the code path.
- Sound and the follow-up part (`DragonFist_Part2`) are outside this module.
- Mesh shapes are named by inference (spike, swirl, ring, sphere) from size ratios and reuse elsewhere.
