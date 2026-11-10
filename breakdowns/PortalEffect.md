# PortalEffect

## 1. What the player sees
A vertical, 8-14 stud ink-and-energy rift tears open on the character for about a third of a second (blue by default,
pink-red in variant 2099): black ink lines and swirls frame a bright flipbook portal, with dots and sparks spilling out.
If the caster is the local player, electric flecks also crawl across their screen edge for 0.5 s.
Category: **teleport / blink portal (screen effect for the owner)**.

Fire params: `Character`, `AbilityVariant` (selects a prefab folder by name; falls back to `Default`).

## 2. Timeline

| t (s) | what fires | values |
|---|---|---|
| 0 | `DimensionPortal` part (invisible 7.5 x 7.1 x 2.8 box) cloned at root CFrame into the debris folder | cleanup 4 s |
| 0 | all 52 emitters burst (about 140 particles) + timed streams on emitters with EmitDuration | |
| 0 | Sound `Dimensional_PortalOpen` (shared asset, id 7043927139, RollOffMinDistance 50) on the portal part | |
| 0 | owner only: screen overlay `Dimensional` for 0.5 s | |
| 0.05 | `Slash1` (EmitDelay 0.05): 5 one-to-three-frame spark slivers, plus a 0.14 s stream at rate 45 | |
| 0.1-0.4 | timed streams end: ink lines (0.1-0.19 s), Lines (0.12), Ink1 (0.15), portal2 (0.2), Stones (0.23), RAura (0.3), Bezier / lightbackground (0.4) | |
| ~0.3 | core portal flipbooks done (lifetimes 0.02-0.3) | |
| ~1.0 | swirls and background discs gone (life 0.4-1.0); Bits dots to 1.25, Dots to 1.45 | |
| 4 | part destroyed | |

Readable length about 1 s, with the hard read in the first 0.3 s.

## 3. Camera, screen, lighting
- **Screen particles, owner only.** The dispatcher's overlay module parents a holder 2.5 studs in front of the camera
  each render step, copies the effect's emitters into it, forces them to stream with a Box shape emitting from the
  surface inward, and disables them after `dur` (0.5 s). The `Dimensional` set: `Elec` (tex 94361772526834, rate 25,
  life 0.025-0.05, size 2.5 +- 1.5, blue to violet), `ElecB` (tex 96449523889851, rate 5, size 5 +- 3) and `Stones`
  (tex 124747908605233, rate 4). Why owner only: the caster is the one being "transported", and other players would
  find edge-of-screen noise from someone else's move confusing.
- No shake, flash, light or FOV here; a separate long-form dimensional screen effect in the dispatcher (colour
  correction, FOV tween) is not used by this module.

## 4. Mesh VFX
None. All shape comes from flipbook particles on one box part.

## 5. Particle stack (Default variant; 2099 is identical except colours)
Every portal emitter faces the part's front (`EmissionDirection Front`, `VelocityPerpendicular`) and most are
`LockedToPart`, so the rift is a flat card standing upright facing the character's look direction. Near-zero speeds:
the portal does not move, it plays frames in place.

| role | emitters | tex | count / stream | life | size | colour, brightness, LightEmission | why |
|---|---|---|---|---|---|---|---|
| core portal frames | portal, portal2, 9 x3, ParticleEmitter (Brightness 200), background removed, glowemit, a2 | 88181929184056, 94826415688603, 81655014502409, 126042023384099, 120030809715334, 14050611407, 12159555294, 110055109298896 | 1 each (+ 0.2 s stream for portal2) | 0.08-0.67 | 7.4-13.8, constant size | Brightness 15-25 (one at 200), LightEmission -3, -1, 0, 0.5, 1 mixed; TimeScale 0.2-0.5 | flipbooks played in slow motion (TimeScale 0.3) at 30-75 fps framerates give a 0.1-0.2 s animated tear. Mixing negative and positive LightEmission layers on the same card keeps a saturated body with a hot rim |
| ink framing | outline, Ink1, ParticleEmitter2, B_LineM (black), B_LineMS, CEDots | 137710412554130, 82187985523942, 128459376848699, 73467924267020 | 1-6 + 0.1-0.19 s streams | 0.02-0.6 | 2-7 | black (#000000; #011000 in 2099), LightEmission -1 or 0 | black ink around a bright core gives the comic "rip in space" look and keeps the effect readable on bright maps. `ParticleEmitter2` squash wobbles -1.1 / 1.1 / -0.5 / 0.9 / -0.9 over its life: jittering ink blobs |
| edge lines | Lines x2 | 80836176369295, 92442438606596 | 5 and 1 + 0.12 s stream | 0.14-0.29 | 9.2 | gradient #46b5ff -> #4231ff, B 15-25, alpha invisible until 45 percent then on | appear only in the second half of their life, so they arrive after the flash: a two-beat read |
| rings / flash | Shockwave, Shockwave1, Shockwave3, Flash, ParticleEmitter (speed 20.7) | 15314587909, 15314598587, 15292526242, 80637891776443 | 2-4 | 0.05-0.3 | 0 -> 5.5-12.3; Flash 23 -> 0 | #0055ff, B 5 | 23 stud flash that shrinks to 0 in under 0.18 s: a pop, not a glow |
| big swirl | Mainswirl x2, Stylized Fire Slash, layereddarkness, Layered Dark Slash | 82033827591449, 124528317992705, 115928095136993, 96498622333709 | 1-2 | 0.41-0.93 | 4.9-10.8 constant | colour sequence blue -> dark violet (#331f47) at 48 percent -> black | lingers after the tear; colour sequences that end in black make sprites darken as they fade instead of washing out |
| background winds | Bezier, Detailed winds, Background swirling winds 2, Atmospheric winds, Darkbackground, lightbackground | 94875820454732, 14620496138, 70860571966235, 109688996304498, 101019843288994 | 1-5 (+0.1-0.4 s streams) | 0.17-1.0 | **shrinking**: 12 -> 3, 16 -> 3.8, 38.5 -> 2.7, 21.7 -> 0; backgrounds 8 -> 15 | alpha 0.95-0.98 at start, RotSpeed 120-584 | winds that shrink while spinning read as being sucked into the rift. Dark (LightEmission -1.3) and light background discs at the same size give a vignette behind the portal |
| sparks / dots | Bits (Sphere shape), Dots, Slash1, RAura, RAura2, Stones x2, Distortion layer, L3, spec moving, SparkFire | 1084976679, 133207320133174, 120932177605718, 15559767913, 15559769588, 124747908605233, 97740691882108, 131591580008225, 91743806400545, 101781375648424 | 1-6 + streams up to 0.3 s | 0.01-1.45 | 1-8 | B 5-125; Distortion layer cycles a 7-key colour gradient | 0.01-0.03 s slivers (Slash1, RAura) streamed at rate 45 for 0.14-0.3 s give electric crackle; Bits/Dots with drag 7-8 drift out for about a second as residue |

Variant 2099 swaps every colour: #0055ff -> #ff106f, the dark violet midpoint #331f47 -> brown #763300, black ->
#011000, the portal gradient ends in green #70ff67. Same textures, counts and timings: a colour-only variant is a
duplicated folder, not a recolour pass.

## 6. Sound
One shared portal-open sound with a 50 stud roll-off minimum, so it is heard at full volume across a typical fight.

## 7. Scripting technique
- Variant selection by folder name with a default fallback.
- Owner-only screen layer by comparing the character's player with the local player.

```lua
--!strict
local Players = game:GetService("Players")

local function pickVariant(variants: Folder, key: string?, child: string): Instance
	local folder = (key and variants:FindFirstChild(key)) or variants:FindFirstChild("Default")
	assert(folder, "missing Default variant")
	return folder:FindFirstChild(child) :: Instance
end

local function isLocalCharacter(character: Model): boolean
	return Players:GetPlayerFromCharacter(character) == Players.LocalPlayer
end

-- usage
-- local portal = pickVariant(script.Variants, params.AbilityVariant, "DimensionPortal"):Clone() :: BasePart
-- portal.CFrame = root.CFrame; portal.Parent = workspace.Debris; emitAll(portal); task.delay(4, portal.Destroy, portal)
-- if isLocalCharacter(character) then playScreenOverlay("Dimensional", 0.5) end
```

## 8. Why it works / what to steal
- A whole teleport tear from one part and 52 emitters: no meshes, no tweens, 39 lines of script.
- Three value layers: black ink (LightEmission -1/0), saturated body (negative LightEmission, Brightness 15-25), hot
  additive rim (LightEmission 1, up to Brightness 200 on a single sprite).
- Shrinking spinning winds imply inward pull without any motion.
- Slow TimeScale (0.2-0.5) on flipbooks with high framerates: control flipbook speed per emitter while keeping
  lifetimes short.

Flaws: colour variants are full duplicate prefabs (two 52-emitter copies to maintain) where a recolour pass would do;
`UseGroundColor`, `GrassColor` and `MaterialIgnore` attributes are present but nothing here samples the ground; the
part is destroyed at 4 s though nothing lives past 1.45 s; no distance check before emitting.

## Rules
1. Build portals as an upright card: Front emission, VelocityPerpendicular, LockedToPart, speed about 0.
2. Frame the bright core with black ink sprites for value contrast.
3. Core tear: 0.08-0.3 s flipbooks at TimeScale 0.2-0.5; residue swirls 0.4-1.0 s.
4. Fade-to-black colour sequences on lingering sprites.
5. Inward pull = spinning wind sprites whose size shrinks to 0-25 percent over life.
6. Delay secondary slivers by 0.05 s and stream them 0.1-0.3 s for crackle.
7. Screen-space particles only for the local caster, 0.5 s.

## Anti-patterns seen
- Duplicating a whole prefab per colour variant.
- Dead authoring attributes (ground colour flags) with no consumer.
- Cleanup timers far longer than the longest particle.

## Gaps
- The camera overlay's exact holder size and emitter rates during the 0.5 s window are partly set by the overlay module
  (Box surface, inward); the holder part's size was not inspected.
- Whether the character becomes invisible or moves during the portal is handled outside this module.
