# FlashStepEffect

**What the player sees:** at the instant a character teleport-dashes, their body breaks into a puff of tiny squares in the colours of their own clothes and skin, a dark smear streaks backward along the travel direction, and a flat white ring and a little ground dust kick up at their feet. An electric variant instead crackles cyan lightning over every limb and draws a 20-stud-wide lightning beam from the previous dash point to the current one.

**Category:** dash (instant teleport / afterimage). Script 200 lines, 102 instances: 2 effect models (one is an unused older copy), 1 beam, 1 sound, about 60 emitters, plus per-limb emitter templates.

## Timeline

Arguments: second table `Character`, `Race`. The helper that does the body puff reads `Race`, `Electric`, `ElectricColor` from the FIRST argument (the context table), see Flaws.

### Normal step

| t (s) | what fires | values |
|---|---|---|
| 0 | Raycast 4 studs down from the character pivot (excluding characters and debris) | ground = hit point, else pivot - 2.5 studs |
| 0 | Clone `FlashStepEffect` model at the character pivot; move `Bottom` to ground + 0.35; if root velocity > 0.3 studs/s, aim `Main` along the velocity | model destroyed at 2.0 s |
| 0 | Emit `Main` (smear) | 17 particles, lives 0.06-0.1 s |
| 0 | Emit the foot ring set | lives 0.12-1.15 s |
| 0 (only if the ray hit) | Emit `Dust` set | lives 0.2-1.4 s |
| 0 (Race Quincy) | Emit `Hiren` foot sparks (two attachments 1 stud left/right of centre) | lives 0.05-1.4 s |
| 0 | Body puff: one emitter per visible body part and accessory handle, `Emit(n)` | n = min(40 / partCount, ceil(part size magnitude)); about 2-3 per limb on R6, total capped near 40 |
| 0.14 | all body emitters forced Enabled = false | (they were never enabled in this branch) |
| 2.0 | body emitters and model destroyed | puff particles live 0.1-0.15 s |

Readable length: 0.15 s puff and smear, about 1 s ring and dust tail.

### Electric step (alternates between two behaviours)

| t (s) | call A (no stored anchor) | call B (anchor exists) |
|---|---|---|
| 0 | create `LastElectricAttach` at the root position and store it on the character | move the stored anchor to Terrain; new attachment on the root; `LightningBeam` from the old anchor to the root |
| 0 | `LightningFlashstep` part at the root: sound `Teleport` (9116275751, PlaybackSpeed 1.1, Volume 0.45), emit `Bits` and `BigBits` | same |
| 0 | every visible limb gets `LightningLimb` emitters (Bolts1 60/s, Bolts2 150/s, AuraBack and AuraFront 25/s), Locked to the part | same |
| 0.10 - 0.75 | | beam Width0 and Width1 20 -> 0 over 0.65 s |
| 0.14 | limb emitters disabled (a 0.29 s disable scheduled later is redundant) | |
| 1.0 / 1.1 / 2 / 3 | limb emitters / beam / root attachment / bolt part destroyed | |

## Camera, screen and lighting

None. A dash fires many times per fight; a shake or flash per step would be tiring (inferred). The electric beam (LightEmission 1, Brightness 1.5) is the only light-like element.

## Mesh VFX

None.

## Particle stack

### A. Body puff (`ShunpoParticle`, cloned per body part)

| property | value | why |
|---|---|---|
| texture | 7709167392 (small square) | reads as the body "pixelating" away |
| size | 1.1 constant; 0.75 for head and accessories; x1.25 for the Hollow race | matches limb thickness so the cloud keeps the body's silhouette for a few frames |
| life | 0.1-0.15 s | 6-9 frames: gone before the character reappears |
| speed | 0-5, spread 360, EmissionDirection Right | barely moves: the cloud stays where the body was |
| LockedToPart | false | particles stay in world space while the (invisible) character has already moved |
| ZOffset | 1.1 | |
| colour | legs = pants `MainColor` value, arms/torso = shirt `MainColor`, head = skin colour (sphere shape), accessories = handle colour; Arrancar/Quincy white; Hollow = body colour darkened 55% | the puff is made of the character's own colours, so every player's dash is readable as THEM |
| count | min(40 / partCount, ceil(part size magnitude)) per part | about 40 particles total regardless of how many accessories a character wears |
| tag | `InvisPersist` | keeps these emitters visible when the character is made invisible during the step (inferred from the tag name) |

### B. Smear (`Main`, a 2.1 x 4.1 x 4.2 box aimed along velocity)

| emitter | tex | count | life | speed / drag | size | notes |
|---|---|---|---|---|---|---|
| `Shards` | 12919895706 | 13 | 0.1 | 9.2 / 60 | 0 -> 1.76 -> 1.47 | black, Brightness 12, VelocityParallel, EmissionDirection Back |
| `Color` | 117957165977842 | 4 | 0.06 | 2.6-51 / 37.5 | 6.33 constant | `#757473`, VelocityParallel Back, ZOffset 2 |

EmissionDirection Back on a part aimed along the velocity sends both layers opposite to the travel; VelocityParallel stretches them into streaks. Spawned across the body-sized box, they draw a 3-4 frame motion smear.

### C. Foot ring (`Bottom.Main.Attachment`, at ground + 0.35)

| emitter | tex | life (s) | size | notes |
|---|---|---|---|---|
| `IMPACTFAST` | 17524077902 | 0.12 | 0 -> 10 | opaque until half life, then cut: 4-frame ring |
| `Flat3d` | 14973797453 | 0.12-0.21 | 0 -> 6.8 | `#a8a8a8`, LE 1 |
| `Blue` | 14939399803 | 0.15-0.62 x TS 0.6 | 0 -> 12.4 | Brightness 1.25, LE 0.5 |
| `cres3` | 15021706755 | 0.4-0.5 | 0 -> 9.3 | white ramp, LE 0.25 |
| unnamed | 94587055405172 | 0.7 | 0 -> 6.2 | |
| `WindVFX` | 17613711860 | 0.22-0.53 | 0 -> 7.5 | Brightness 0 (dark) |
| `2`, `smoke4` | 15086677140 | 0.35-1.15 | 0 -> 5 | faint (start transparency 0.52-1) |
| `Specs` | 14962423612 | 0.18-1.07 | 0 -> 1.1 | rising specks (acceleration +2.5) |

All rings are VelocityPerpendicular on an attachment rotated 90 degrees, so they lie flat on the floor. Counts are unset (engine default via `Emit(nil)`) except two at 1.

### D. Dust (only when the ray found ground)

`Dust` (14851677797), `SM1` (136883146268201), `Extra` x2 (84011486103950), `smoke` x2, `rocks_groundcolor` x2 (117426125902934, 3 and default count), colours `#999190` / `#8c8584` / `#f7f7f7`, Brightness 0.75, lives 0.2-1.4 s, sizes 0.3-6.6, Drag 3.2-9.6, Locked. All share a sideways acceleration of -10 to -15.6 on X plus gravity -4 to -50. The dust is skipped in the air so a mid-air dash does not leave floating dirt.

### E. Race and electric extras

| set | emitters | tex | colour | notes |
|---|---|---|---|---|
| Quincy foot sparks (`Hiren`, +-1 stud) | `ShineIn`, `Spec1` (6), `Shockwave1` (3), `Bits_small` (3), `3dHit` (2) | 18494961148, 16878181512 | `#0055ff` / `#2e77ff` | small (1-3 studs) blue flashes under each foot |
| electric burst | `Bits` (Rate 50, life 1.5, Speed 40-60), `BigBits` (25, life 0.3-0.8, Speed 60) | 7216849215 | `#ffff00`, `#55ffff`, or `ElectricColor` | |
| electric limbs | `Bolts1` (Rate 60, life 0.5), `Bolts2` (Rate 150, life 0.3-0.7), `AuraBack`/`AuraFront` (Rate 25, life 0.6, transparency 0.87-0.97) | 8187307323, 9533204395, 1525327413 | `#c0f9ff` or `ElectricColor` | Locked to each limb, streamed 0.14 s: about 50 bolts across the body |

## Beams / trails

`LightningBeam` (electric step B only): texture 7151778302, Width 20 at both ends, FaceCamera, LightEmission 1, Brightness 1.5, TextureLength 0.1 (texture tiles every 0.1 studs, so it reads as dense static noise), TextureSpeed 1.25, colour `#c0f9ff` or `ElectricColor`. Holds 0.1 s, then both widths tween to 0 over 0.65 s. Why: it connects where you were to where you are, showing the path of an instant teleport that otherwise has no travel frames.

## Sound

Only the electric variant plays `Teleport` (9116275751, PlaybackSpeed 1.1, Volume 0.45). The normal step is silent in this module (the movement system likely plays its own sound, inferred).

## Scripting technique

- **Ground probe with a fallback:** a 4-stud ray; if it misses, the foot effects sit 2.5 studs below the pivot and the dust is skipped.
- **Aim by velocity:** only when speed exceeds 0.3 studs/s, `Main` is re-aimed with `CFrame.new(pos, pos + velocity)`; otherwise it keeps the character's facing.
- **Body-derived particles:** iterate the character's direct children, keep BaseParts with Transparency < 0.99 and accessory handles, and clone one emitter into each, coloured from clothing colour values or the part colour. Count is normalised to a budget of 40.
- **Anchor between calls:** the electric variant stores an attachment on the character to remember the previous dash point and draws a beam from it on the next call.

```lua
-- Dissolve a character into particles coloured like its own parts, with a fixed total budget.
local function dissolveBody(character: Model, template: ParticleEmitter, budget: number)
	local parts = {}
	for _, child in character:GetChildren() do
		if child:IsA("BasePart") and child.Transparency < 0.99 then
			table.insert(parts, child)
		elseif child:IsA("Accessory") then
			local handle = child:FindFirstChild("Handle")
			if handle then table.insert(parts, handle) end
		end
	end
	local perPartCap = budget / math.max(#parts, 1)
	for _, part in parts do
		local emitter = template:Clone()
		emitter.Color = ColorSequence.new(part.Color)
		emitter.LockedToPart = false -- stay where the body was
		emitter.Enabled = false
		emitter.Parent = part
		emitter:Emit(math.min(perPartCap, math.ceil(part.Size.Magnitude)))
		task.delay(1, emitter.Destroy, emitter)
	end
end
```

## Why it works / what to steal

1. A teleport needs a departure read: dissolve the body into about 40 small squares (life 0.1-0.15 s, almost no speed, not locked) in the character's own colours.
2. Add a 3-6 frame smear opposite to the velocity: VelocityParallel streaks, EmissionDirection Back on a box aimed along velocity, extreme Drag (37-60).
3. Keep per-use effects small and silent of camera work; a dash is spammed.
4. Probe the ground and drop ground-only layers when airborne.
5. Normalise particle budgets by part count so heavy accessory loadouts do not multiply cost.
6. For instant travel with a special style, draw a beam between stored previous and current positions and shrink its width to 0 over 0.65 s.
7. The newer model cut ground rocks from 12 to 3 and raised smoke start transparency from 0 to 0.59-0.72 compared with the kept older copy: newer effects are lighter at the feet.

## Flaws / anti-patterns

- The body-puff helper reads `Race`, `Electric` and `ElectricColor` from the context table (first argument), while `Fire` reads `Race` from the payload. On the named-event path the context holds only the effects table, so the electric branch and the race-specific puff colours likely never run (inferred from the dispatcher).
- Each electric "call B" moves the old anchor into Terrain and never destroys it: one leaked attachment per two dashes.
- On "call A" the anchor attachment is parented to the character Model, not to a part, so its world position relies on a later client-side position set.
- Limb emitters get two disable timers (0.14 s and 0.29 s); the second never matters.
- The template `ShunpoParticle` has Rate 5000; the clone's Rate is overwritten but would be catastrophic if it were ever enabled.
- Dust acceleration has a fixed world X component (-10 to -15.6), so the dust always drifts the same world direction whatever way the dash goes.
- An entire unused model (`FlashStepEffect_semiold`) ships with the module.

## Gaps

- How the character is hidden during the step (and what the `InvisPersist` tag does) lives outside this module.
