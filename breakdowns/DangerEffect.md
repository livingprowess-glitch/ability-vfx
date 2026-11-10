# DangerEffect

A red warning symbol pops above an attacker's head with a squash-and-stretch snap, a hard flash, small rings and a red
bloom, then pinches out vertically about 0.6 s later, with a short high-pitched alert sound. It warns other players that
an unblockable or critical attack is coming. Category: **telegraph / warning indicator** (closest listed category:
hit-react; it is a pre-attack tell, not an ability visual).

Args: `p.Character`, `p.PartName` (default `"Head"`), `p.Part` (overrides the part), `p.DangerType` (only
`"Unavoidable"` is defined: recolours to yellow 255, 248, 37), `p.Size` (particle size multiplier), `p.Offset`
(Vector3 replacing the default attachment position), `p.PlaySound` (false mutes).

Callers in the extract: rifle and minigun heavy/crit attacks (fired right before a 2.34 s Attacking + Immobile window
on the rifle crit) and the boss zone indicators.

## Timeline

| t (s) | what fires | values |
|---|---|---|
| 0 | template attachment cloned, renamed `DangerEffect`, parented to Head | default local (0, 3, 0): 3 studs above head centre, about 2.5 above the top of an R6 head |
| 0 | every emitter tagged `InvisPersist`; optional size multiply and recolour | see Scripting |
| 0 | `EmitParticles` on the attachment | 32 particles, all `@EmitDelay 0`, `@EmitDuration 0` = one burst |
| 0 | `SharedAssets.Sounds.DangerSound` on the part, tagged `InvisPersist` | id 6424574135, PlaybackSpeed 3.15, Volume 0.35 |
| 0.08-0.3 | flash, impact and ring layers die | |
| 0.6 | symbol gone | |
| 0.7 | last ring gone | |
| 2.5 | attachment destroyed (Debris) | |

Total visible length 0.6-0.7 s. No camera shake, no light, no post effect: it is information, not impact, so it must not
shake the screen of the person being warned (inferred).

## Particle stack (all at the attachment, all one burst)

### The symbol (the information carrier)

| emitter | tex | count | life | size | squash | transp | colour | other |
|---|---|---|---|---|---|---|---|---|
| Symbol | 102178544916489 (danger icon) | 1 | 0.6 | 1.57 -> 1.47 at 84% -> 0 | 3 at 0 -> 1.27 at 3% -> 0.30 at 11% -> 0.01 at 19%, hold, -> -3 at end | 0 until 81%, then 1 | red #ff0000, orange #ffaa00 at 50%, red | LightEmission -1, Brightness 2, ZOffset 2, locked to head |
| Inner | same icon | 1 | 0.58 | 0 -> 0.77 at 5% -> 1.93 | none | 1 -> 0.39 at 39% -> 1 at 82% | #ff3434 | ZOffset 1.5, locked |

Why: Squash 3 on frame 1 makes the icon spawn squashed flat and wide, then it springs to its true shape within ~0.07 s:
a pop-in that grabs the eye. At the end Squash goes to -3 while size goes to 0, so it pinches out tall and thin rather
than fading, a clean exit. The icon stays fully opaque for 81% of its life so it is readable for ~0.49 s. LightEmission -1
(clamped to normal alpha blending, inferred) keeps it solid against bright skies; every other layer is additive. The
mid-life orange step is a single colour pulse. `Inner` is a larger ghost copy that swells behind the icon and peaks at
0.39 transparency mid-life: an echo that makes the icon seem to throb.

### Flash and glow (frame 1 attention grab)

| emitter | tex | count | life | size | transp | notes |
|---|---|---|---|---|---|---|
| Cr (x3) | 107620808130817, 7185003058, 86530048445971 (star/crack flares) | 3, 2, 2 | 0.3, 0.2, 0.43-0.64 | 0 -> 2.4 / 2.4 / 4.0 | 0.5 -> 0.04 at 4% -> 0.94 at 7% | Brightness 25, ZOffset 5.09 (always in front), Rotation +-50: visible for ~1-2 frames |
| Mainimpact (x5) | 101462147327348, 11037528577, 128070284453775, 96753220091910, 75611303418697 | 1 each | 0.08-0.24 | e.g. 6.1 -> 1.2 (shrinking), 0 -> 4.3, 0 -> 3.0 -> 1.1 -> 1.6 -> 0 | mostly opaque, fast fade | Brightness 0.5-15, RotSpeed up to 340 |
| Glare (x2) | 120257036806450, 128546984036721 | 1, 1 | 0.15, 0.1 | 0 -> 3.5, 0 -> 2.6 | 0 -> 1 | Brightness 12 |
| Blurred Flare | 105427977618886 | 2 | 0.163 | 0 -> 2.8 | 0 -> 0.53 at 13% -> 1 | Brightness 15 |
| Circle2 | 16877839414 (ring flipbook) | 1 | 0.127 | 0 -> 2.3 | 0 until 33% | Brightness 10 |
| glow (x2) | 1075864321 (soft glow) | 1, 1 | 0.305, 0.102 | 0 -> 4.0, 0 -> 3.8 | 0.67 -> 1, 0 -> 0.82 -> 1 | |
| Glow1 | 6679618752 (big bloom) | 1 | 0.29-0.45 | 9.4 flat | 0.74 -> 1 | Brightness 1.25: a 9.4-stud red haze around the head |

### Rings and crackle

| emitter | tex | count | life | size | notes |
|---|---|---|---|---|---|
| iring (x5) | 98211646700557, 84191643145925, 111177405387600, 118472799477300, 12099390065 | 1 each | 0.3-0.7 | 0 -> 1.5-3.6 | transp 0 -> 0.75 at 15%; two have Brightness 0 (render as dark rings for contrast, inferred), three Brightness 15-25 |
| Shockwave3 | 14934174111 | 3 | 0.3-0.4 | 0 -> 2.2 +-0.6 | RotSpeed -22, opaque to 40% |
| Lightning3 | 14934040881 (4x4 bolt flipbook) | 2 | 0.25-0.41 | 1.74 | TimeScale 0.75, red/orange gradient |

Everything sits within 2-4 studs except the 9.4-stud bloom: the tell is compact so it reads as a symbol, not an
explosion. 22 of 32 particles live under 0.3 s; only the icon and a few rings carry past that.

Unused data: `@TimeScale_Start/End/Duration` and `@BaseEmitCount/@BaseRate` are export metadata from a separate emit
tool (consumed only by another emitter module), ignored by `EmitParticles` here.

## Sound

DangerSound id 6424574135 at PlaybackSpeed 3.15, Volume 0.35: a sample pitched up ~3x into a short bright ping. Low
volume because it fires often in combat and is a cue, not an impact (inferred). Parented to the head part so it is 3D.

## Scripting technique

- **Attachment clone onto a body part** rather than a separate welded part: zero physics, follows the head for free
  through `LockedToPart` on the icon layers. Unlocked flash layers are so short that drift does not matter.
- **Data-driven variants**: a small table maps danger types to a colour; recolour is a flat `ColorSequence` per emitter.
- **Size scaling via a shared helper** for big monsters or bosses (`p.Size`).
- **Visibility tagging**: emitters and the sound get a CollectionService tag (`InvisPersist`) so, presumably, an
  invisibility system that hides a character's effects leaves the warning visible (inferred; the consumer is not in
  the extract).

```lua
local DANGER_COLORS = { Unavoidable = Color3.fromRGB(255, 248, 37) }

local function showDanger(template: Attachment, host: BasePart, dangerType: string?, scale: number?)
	local fx = template:Clone()
	local tint = dangerType and DANGER_COLORS[dangerType]
	for _, d in fx:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			if tint then d.Color = ColorSequence.new(tint) end
			if scale and scale ~= 1 then
				local keys = {}
				for _, k in d.Size.Keypoints do
					table.insert(keys, NumberSequenceKeypoint.new(k.Time, k.Value * scale, k.Envelope * scale))
				end
				d.Size = NumberSequence.new(keys)
			end
			d:Emit(d:GetAttribute("EmitCount") or 1)
		end
	end
	fx.Parent = host
	game:GetService("Debris"):AddItem(fx, 2.5)
end
```

## Why it works / what to steal

1. A telegraph is a symbol, not an explosion: keep it within ~2-4 studs, 3 studs above the head, under 0.7 s.
2. Pop the icon in with Squash 3 -> ~0 over ~0.07 s and exit with Squash -> -3 while size -> 0.
3. Keep the icon opaque for ~80% of its life and alpha-blended, not additive, so it reads on any background.
4. Surround it with a 1-2 frame Brightness-25 flare at a high ZOffset (5) and a faint 9-stud bloom.
5. Use one hue family (red) for a warning; a distinct hue (yellow) for a stronger class like unavoidable.
6. No shake or light for a warning: the receiver needs to read it, not feel it.
7. Tag tell effects so stealth/invisibility systems do not hide them.

Flaws and anti-patterns:
- Recolouring replaces the authored red -> orange -> red gradient with a flat colour, so the yellow variant loses the
  mid-life pulse; tinting each keypoint would keep it.
- Boss zone indicators pass `Color`, but the module only reads `DangerType`; that colour is silently ignored.
- Five Mainimpact and five iring emitters, each emitting a single particle, for a 0.3 s flash: heavy authoring for
  little visible difference (likely an exported preset).
- `FlipbookFramerate` 820 on the rings is an export artifact; with random start it only randomises the frame.

## Gaps

- `ParticleMultiplier.MultiplyParticleSize` source is not in the extract (assumed to scale Size keypoints).
- The system that reads the `InvisPersist` tag is not in the extract.
- The server-side `DangerEffect(character)` wrapper used by weapon scripts is not in the extract, so default args sent
  by those callers are unknown.
