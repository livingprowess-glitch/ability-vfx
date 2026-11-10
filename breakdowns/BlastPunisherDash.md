# BlastPunisherDash

Sibling of `BlastPunisher`. It reuses that module's charge attachment and blast model unchanged (instance-for-
instance identical), and wraps them in a gap-closing dash. Read `BlastPunisher.md` for the full mesh and particle
tables of the shared assets; this file covers everything the dash adds and lists every difference.

## 1. What the player sees

The caster blinks toward a target with a red ribbon trailing from the fist and four lilac afterimages left along
the path, arrives 4.5 studs in front of the enemy and releases one blast plus a larger secondary explosion with a
screen contrast pop. Category: **dash / gap-closer into melee burst**.

Fire receives `{ Character, Speed, ReiatsuColor, Enemy }`. `Enemy` must be a model with a root part (no nil
check: a missing target errors).

## 2. Timeline (Speed = 1)

| t (s) | What fires | Values |
|---|---|---|
| 0.00 | Teleport sound | snd 8676890643, Volume 1.4, on the caster's root |
| 0.00 | Charge on Right Arm | same attachment as the sibling, left at its authored (0, -0.55, 0): the glow sits on the fist (1.08 studs below arm centre) instead of 1 stud past it. Light 1.4 -> 0 over 0.35 s. Charge snd 8634774193 (2x pitch, flanger). Destroyed at +3 s |
| 0.00 | **Dash tween** | root part CFrame tweened over **0.4 s** (not Speed-scaled) to a point 4.5 studs short of the enemy on the caster-to-enemy line, facing the enemy |
| 0.00 | Fist ribbon | invisible 4x1x2 part welded to the Right Arm, 0.75 studs below centre, carrying 5 trails between two attachments 4 studs apart. Recoloured. Destroyed at +3 s |
| 0.0, 0.1, 0.2, 0.3 | Afterimages | 4 character clones, 0.1 s apart (not Speed-scaled). Each lives 0.25 s: ForceField material, colour RGB (218, 155, 255), held 0.125 s then linear fade over 0.125 s |
| 0.50 | Charge off | emitters disabled, charge PointLight destroyed, all trails disabled (existing ribbon fades over its lifetime, 0.39-1.48 s) |
| 0.50 | **Blast** (once) | shared `FireEffect` at root * (0.75, 0.5, -0.5); light Range 10 / Brightness 3 -> 0 in 0.35 s; snd 134338756460577; shake 0.35 s, Intensity 40, Range 50. Destroyed at +4 s |
| 0.50 | Contrast flash | only if the camera is within 20 studs of the caster |
| 0.50 | Secondary explosion | separate effect module (`SurgeFistExplosion`) at root * (0.75, -1, -2.5), Scale 0.75, tinted |
| ~0.5-2.5 | Decay | blast particles up to 2 s, mesh ring up to 1.35 s |
| 3.0 | Charge + ribbon destroyed | |
| 4.5 | Blast model destroyed | |

Action length 0.5 s; visible about 2.5 s; last cleanup at 4.5 s.

Why 0.4 s travel inside a 0.5 s window (inferred): the dash finishes 0.1 s (6 frames) before the blast, so the
caster is visibly planted in front of the target on the impact frame rather than still sliding.

## 3. Camera, screen and lighting

- **Shake**: identical to the sibling (magnitude 2.0, roughness 9, 0.35 s, local player within 50 studs).
- **Contrast flash**: a temporary ColorCorrection tweened in 0.1 s toward Brightness +0.1, Contrast 2,
  Saturation -1, tint grey (163, 163, 163); after 0.05 s it is tweened back over 0.1 s and removed at 0.25 s.
  Net: a ~3 frame desaturated high-contrast punch. Gated to cameras within 20 studs so distant spectators do not
  get a full-screen flash from someone else's fight.
- **Lights**: charge light fades from spawn (0.35 s) and is destroyed at 0.5 s; blast light as in the sibling.
- **Afterimage colour** is hard-coded lilac and ignores the energy colour: a neutral, cool ghost against the
  warm tinted trail keeps the two layers separable (inferred), but it also breaks colour theming.

## 4. Mesh VFX

Same 10 blast layers as the sibling (durations 0.1-1.35 s, see `BlastPunisher.md` section 4). The dash adds no
mesh of its own; the afterimages are character clones, not VFX meshes.

## 5. Particle stack

Charge and blast emitters are identical to the sibling. The charge runs for 0.5 s here instead of 0.22 s, so the
converging swirls (Rate 36-150, lifetimes 0.06-0.3 s) are visible through the whole dash and act as the "loaded
fist" indicator.

## 6. Trails (new in this variant)

All five share the same two attachments at Z = +2 and Z = -2 on the welded part (a 4 stud wide ribbon), all
`FaceCamera`, all tinted flat by the recolour.

| Trail | Texture | Lifetime | Width scale | Transparency | Brightness / LE | Role |
|---|---|---|---|---|---|---|
| Beam116 | 86702035192688 (static, length 7.7) | 0.508 | 1 -> 0.8 -> 0.48 -> 0 | 0 until 44%, then -> 1 | 15 | main hot streak |
| Beam116x | 135648138924396 (static, 7.7) | 0.385 | 0.75 -> 0 | 0 until 44%, -> 1 | 15 | narrower core, dies sooner so the tail tapers |
| Trail | 96882034728592 (length 0.5) | 0.472 | 1 -> 0 | 1 until 15%, -> 0.73 | 0.1, LE 0.7 | faint repeating texture detail |
| Trailx | 115729846840872 (static, 28.2) | 1.476 | 0.69 -> 0.98 -> 0.73 | 1 -> 0.9 -> 1 | 100, LE 1 | long, barely visible (90% transparent) afterglow that outlasts the others by 1 s |
| gaz | 72423532765238 (static, 7.7) | 0.985 | constant 5 (20 studs wide) | 1 -> 0.885 -> 1 | 0 | very wide, very faint haze around the path |

Why: two short opaque ribbons (0.39 / 0.51 s) give the sharp line of motion; one 1.5 s ghost and one 5x-wide haze
at 88-90% transparency give the path a soft memory without clutter. Disabling the trails at 0.5 s (rather than
destroying the part) lets every ribbon finish its own lifetime, so the tail shortens toward the fist.

## 7. Sound and scripting technique

- Sounds: teleport whoosh at t=0 (louder than default, 1.4), charge loop-like rise on the arm, blast at 0.5 s.
- **Approach point**: `target - unit(target - origin) * 4.5`, oriented to look at the target. The client tweens
  the root part's CFrame; the dispatcher's generic tween is given only a time (0.4 s).
- **Weld a trail carrier** instead of parenting trails to the limb: the carrier is an invisible part with two
  attachments, welded with an offset, so the ribbon width and position are independent of the rig.
- **Afterimage loop** in its own thread so the main thread can keep its Speed-scaled wait.
- **Chained effect**: the bigger explosion is not duplicated here; another effect module is invoked through the
  dispatcher with a Scale and CFrame.
- **Distance-gated screen effect**: camera-to-caster distance check before the colour correction.

```luau
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local function approachCFrame(from: Vector3, target: Vector3, standOff: number): CFrame
	local direction = (target - from).Unit
	return CFrame.lookAt(target - direction * standOff, target)
end

local function attachRibbon(template: BasePart, limb: BasePart, offset: CFrame, lifetime: number): BasePart
	local carrier = template:Clone()
	carrier.CFrame = limb.CFrame * offset
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1, weld.C0 = limb, carrier, offset
	weld.Parent = carrier
	carrier.Parent = workspace
	Debris:AddItem(carrier, lifetime)
	return carrier
end

local function dashTo(root: BasePart, enemyRoot: BasePart, spawnGhost: () -> ())
	local goal = approachCFrame(root.Position, enemyRoot.Position, 4.5)
	TweenService:Create(root, TweenInfo.new(0.4), { CFrame = goal }):Play()
	task.spawn(function()
		for _ = 1, 4 do
			spawnGhost() -- 0.25 s clone: hold half, fade half
			task.wait(0.1)
		end
	end)
end

local function isCameraNear(position: Vector3, range: number): boolean
	return (workspace.CurrentCamera.CFrame.Position - position).Magnitude <= range
end
```

## 8. Exactly what differs from BlastPunisher

| Aspect | BlastPunisher | BlastPunisherDash |
|---|---|---|
| Params | Character, Speed, ReiatsuColor | adds **Enemy** (required) |
| Movement | none | root CFrame tween, 0.4 s, to 4.5 studs from the enemy |
| Number of blasts | 2 (right at 0.22 s, left at 0.62 s) | **1** (right only, at 0.5 s) |
| Charge window | 0.22 s right, 0.34 s left | 0.5 s right only |
| Charge attachment position | overridden to (0, -1.5, 0): beyond the fist | authored (0, -0.55, 0): on the fist |
| Cancel gate (`MoveActive` status) | yes, before the first blast | **none** |
| Trails | none | 5-trail ribbon welded to the Right Arm |
| Afterimages | none | 4 clones, 0.1 s apart, 0.25 s each, lilac |
| Contrast flash | none | yes, camera within 20 studs |
| Secondary effect | none | `SurgeFistExplosion`, Scale 0.75, 2.5 studs ahead and 1 below |
| Charge light at release | tweened to 0 (again) | destroyed |
| Sounds stored | Explode (unused), Charge, Fire | **Tp**, Charge, Fire (no Explode) |
| Instances | 194 | 202 (+ Tp sound, + BodyTrail part with 2 attachments and 5 trails, - Explode sound) |
| Shared assets | `Attachment` (charge) and `FireEffect` (blast) | byte-for-byte the same property values |
| Shake, blast light, blast sound, blast offset, cleanup times | same | same |

The shared recolour function and both asset trees are copy-pasted between the two modules rather than shared.

## 9. Why it works / what to steal, flaws

Steal:
- Layer a dash from four cheap parts: tween, limb ribbon, 4 ghosts at 0.1 s spacing, one sound.
- End the travel 0.1 s before the hit.
- One short opaque ribbon pair plus one long near-invisible ghost trail.
- Gate full-screen colour effects by camera distance (20 studs here); keep shake on a wider radius (50).
- Compose: call an existing explosion module with a Scale instead of authoring a new one.

Flaws:
- The 0.4 s tween and the 0.1 s ghost spacing ignore `Speed` while the blast wait uses it, so at Speed 2 the blast
  (0.25 s) fires while the caster is still mid-dash and only 3 ghosts exist.
- The carrier's initial CFrame is taken from the Left Arm while the weld is to the Right Arm: a one-frame pop.
- No cancel gate, no nil check on `Enemy`, no distance culling.
- The client tweens the root CFrame directly (inferred risk: fights server position if not owned/expected).
- Afterimage colour ignores the energy colour.
- Whole asset tree duplicated from the sibling (including the dead `beam` model).

### Rules
1. Dash = position tween + limb trail + 3-5 afterimages + whoosh; keep travel at or under 0.4 s.
2. Stand-off distance 4-5 studs for a punch finisher; compute it on the origin-to-target line and face the target.
3. Finish moving ~0.1 s before the impact frame.
4. Afterimages: lifetime 0.25 s, spacing 0.1 s, hold half then fade half.
5. Disable trails at the end of travel; destroy their carrier later (3 s).
6. Use at least one trail with a lifetime 3x the main one at 90% transparency for a soft path memory.
7. Screen colour effects: camera within 20 studs only.
8. Scale all timers by the same speed value or none of them.

### Anti-patterns
- Mixing speed-scaled and unscaled timers in one sequence.
- Copy-pasting an asset tree and helper between sibling modules.
- Indexing a required parameter without a guard.
- Hard-coded accent colour next to a themed colour parameter.

## Gaps
- `SurgeFistExplosion` is a separate module, not studied here.
- Easing style of the dispatcher's generic tween (given only a 0.4 s time) was not read.
- `DontColor` tags are not in the extract, so which trails/emitters keep authored colours is unknown.
