# 360Slash

## 1. What the player sees
Air and dust spiral in around the caster for 0.85 s (white swirl meshes sink and widen, a ring of dust puffs kicks out
at 6 studs), then a single gold-white horizontal slash 12-25 studs wide snaps all the way round with a heavy shake.
Category: **spin slash (melee AoE, wind-up then release)**. The best mesh + particle slash reference in this batch.

Fire params: `Character`, `Speed` (animation speed, divides both waits).
Assets: 3 models (`Model` = wind-up, `Wind` = swirl, `Slash` = release), 2 sounds, about 190 emitters, 19 mesh layers.

## 2. Timeline
`s` = `Speed`. Seconds after Fire.

| t | what fires | values |
|---|---|---|
| 0 | `Model` (wind-up) cloned to the root CFrame; all emitters and mesh layers emitted through the advanced emit module | 9 mesh layers (0.6-1.9 s), 28 emitters on the `Spinning` part, 15 floor parts x 2 dust emitters; destroy at 4 s |
| 0 | Shake at root | duration 0.25, intensity 15, range 40 |
| 0.017/s | **Gate** `MoveActive`; then `Wind` model cloned and emitted | 2 swirl mesh layers, 1.0 s each |
| 0.85/s | **Gate** `MoveActive`; `Slash` model pivoted to the root CFrame and emitted | 8 mesh layers (0.167-1.25 s), about 95 emitters |
| 0.85/s | Sounds `Slash1` + `Slash2` on the root | snd 6006851551 (default volume), snd 6051772613 volume 1 at PlaybackSpeed 1.35 |
| 0.85/s | Shake at root | duration 0.35, intensity 50, range 45 |
| 0.85/s + 0.04-0.2 | slash core sprites and the two 0.167 s blade meshes are gone | the impact frame |
| 0.85/s + 1.25 | last mesh layer (slash wind dome) finished | |
| 0.85/s + 2.5 | last dust dies | |
| 4.0 / 4.0 + 0.017/s / 0.85/s + 4 | the three clones destroyed | |

Total at speed 1: 0.85 s anticipation, about 0.3 s of slash, 2 s of residue, cleanup at 4.85 s.

Why 0.017 and 0.833: one 60 fps frame, then 50 frames. They are animation keyframe times. The one-frame wait before
the first gate lets the status marker exist before it is checked while still looking simultaneous (inferred).
Anticipation : release is about 3 : 1 (0.85 s build, 0.3 s hit), the standard ratio for a heavy single hit.

## 3. Camera, screen and lighting
| when | duration | intensity | range | why |
|---|---|---|---|---|
| wind-up start | 0.25 s | 15 | 40 studs | a light bump that tells the caster the move has started; small so it does not spoil the payoff |
| slash | 0.35 s | 50 | 45 studs | 3.3x stronger and 40% longer: the hit. Range is about 2x the 20 stud slash diameter so only nearby players shake |

No lights, no post effects. All brightness comes from HDR decal colours (x2 to x100) and emitter Brightness, so the
effect costs nothing in lighting and looks the same in dark and bright maps.

## 4. Mesh VFX
All mesh layers are `Model {Start, End}` pairs driven by the advanced emit module: the Start part is cloned, moved and
resized to End over `EffectDuration` with an ease-out cubic-like bezier (control points 0.215, 0.61 / 0.355, 1) unless a
tween-params attribute overrides it. Extra attributes used here: `Part_RotSpeed_Start/End` (radians per second,
eased from start to end), `MinInitRot/MaxInitRot` (random initial rotation in degrees per axis), transparency start
and end for the part or its decal. Positions below are relative to the root part centre (floor is about -3).

Two kinds of layer:
- **MeshPart, Neon, white** (the mesh is the visible surface; transparency 0.85-0.9 > 1).
- **Invisible Part + SpecialMesh + Decal** (the decal texture is the visible surface, the mesh only gives it a curved
  shape; decal colour is HDR, x2 to x100, so the texture blooms).

### 4.1 Wind-up (`Model`, t = 0)
| layer | mesh / texture | start size, height | end size, height | rotation | dur | transparency | read |
|---|---|---|---|---|---|---|---|
| `Mesh.Wind` | meshpart 7430299023 (wind cone), Neon #f8f8f8 | 2.7 x 0.8 x 2.7 at -3.0 | 11.4 x 2.4 x 11.4 at -0.3 | yaw 180 > 36 (144 degree turn) | 0.8, Cubic Out | 0.9 > 1 | a low ring that lifts off the floor and widens 4.3x while twisting: the first breath of the spin |
| `ShootMesh` | meshpart 4681227436, Neon white | 4.2 x 2.5 x 4.2 at -2.5 | 21.2 x 7.2 x 21.2 at -0.4 | random start yaw; spin -4.2 > 0 rad/s | 1.9 | 0.85 > 1 | the big slow outer shell (5x growth over 1.9 s); it is still fading when the slash lands, linking the two beats |
| `meshModel` | meshpart 121387125059545, Neon white, double sided | 3.8 x 1.7 x 3.1 at -2.0 | 18 x 2.4 x 17.4 at -1.4 | random yaw 0-720; spin 7 > 2 rad/s (400 > 115 deg/s) | 0.6 | 0.9 > 1 | flat disc racing outward near the floor: speed |
| `meshModel2` | meshpart 117701979506507, Neon white | 9.6 x 3.7 x 9.7 at -2.5 | 4.8 x 9.6 x 4.8 at -1.0 | spin 6 > 2 rad/s | 0.8 | 0.9 > 1 | **shrinks** in width (x0.5) and grows in height (x2.6): air being pulled in and up toward the blade. The only converging layer; it is what makes this a charge, not a burst |
| `DecalMesh` | plane mesh 8501563708 + decal 12318427672, HDR x10 | 2.1 wide at -1.0 | 10.5 wide at -1.4 | random spin axis start 0-720; 6 > 0 rad/s | 1.3 | decal 0.7 > 1 | glowing ring texture expanding 5x at waist height |
| `Kick` | plane mesh 8501563708 + decal 9572542664, **HDR x100** | 0.75 wide at +1.7 | 3.9 wide at -2.2 | none | 1.0, part Sine Out, decal Exponential Out | decal 0.9 > 1 | a small very bright disc that drops 3.9 studs from above the head to the floor while widening 5x: a downbeat marker |
| `Wind` (decal) | mesh 70748882767267 + decal 86131384216074, HDR x10 | 4.5 x 3 x 6 at +0.5 | 14.3 x 12 x 22 at +0.2 | yaw 97 > -80 (177 degree turn) | 0.8, Cubic Out | 0.7 > 1 | half-turn sweep of a streak texture, growing 3.7x: the visible rotation direction |
| flipbook `Model` | mesh 136867373491158 + 16-frame flipbook decal (128598236397646 + 15 frame ids) | 5.1 x 8.3 x 8.3 | 10.3 x 7 x 16.5 | random yaw +-360 | 0.8 | 0.5 > 1 | animated smoke-wind texture on a curved shell |
| `wind` | plane mesh 8501563708 + decal 13580353396 (swirl), HDR x10 | 8 wide at +1.8 | 8 wide at -0.3, thickness halves | spin 8 > 2 rad/s | 1.0 | 0.85 > 1 | a swirl that sinks 2.1 studs without growing: holds the centre while the others expand |

### 4.2 Swirl (`Wind`, t = 0.017/s)
| layer | mesh / texture | start | end | rotation | dur | transparency |
|---|---|---|---|---|---|---|
| `WindSwirl2` | plane mesh 8501563708 with **negative scale** + decal 127716824618955 | 4.7 wide at +1.0 | 29.1 wide at -3.6 | yaw -170 > 60 (230 degrees) | 1.0, Quad Out | decal 0.5 > 1 |
| `WindSwirl1` | same mesh + decal 106128799773339 | 3.6 wide at +0.9 | 21.9 wide at -2.1 | yaw 180 > 60 (120 degrees) | 1.0, Quad Out | decal 0.5 > 1 |

Why: two copies of one idea at different end radii (22 and 29 studs), end heights (-2.1 and -3.6) and turn amounts
(120 and 230 degrees). They start above the waist and sink to the floor while widening 6x. Different turn amounts
make them shear against each other, which reads as a vortex instead of one rotating picture. They reach full size at
about 1.0 s, just after the slash at 0.85 s, so the vortex is at its widest exactly when the blade releases.
Negative scale flips the mesh inside out so the decal is visible from the outside of the curve.

### 4.3 Release (`Slash`, t = 0.85/s)
| layer | mesh / texture | start > end size | rotation | dur | transparency / colour | read |
|---|---|---|---|---|---|---|
| blade A (in `Flip`) | arc mesh 13326056785 + 16-frame flipbook decal 128598236397646 | 4.2 x **44.3** x 6.7 > 4.2 x 42.4 x 6.7 | random start yaw; tiny 15 degree yaw drift | **0.167** | white, HDR x7.84, opaque > 0 hold then cut | the hard white blade line, 44 studs long, 10 frames |
| blade B | same | 4.7 x 39.4 x 7.6 > 4.7 x 37.2 x 7.6 | random start yaw | **0.167** | white HDR x2.26, 0.8 > 1 | soft halo around blade A |
| body gold | same | 4.2 x 11.6 x 6.7 > 4.2 x 12.0 x 6.7 | random start yaw | 0.669 | #ffffa6 HDR x1.78, opaque | the warm after-image that stays 4x longer than the blade |
| body black | same | 4.7 x 13.2 x 7.6 > 4.7 x 13.6 x 7.6 (14% larger than gold) | random start yaw | 0.669 | #000000, 0.35 > 1 | dark rim under the gold: contrast on bright backgrounds |
| streak | mesh 13326056785 + decal 139760115182321, HDR x3.92 | 4.3 x 28.8 x 6.8 > 4.3 x 26.7 x 6.8 | pitch/yaw drift about 10 degrees | 1.0 | 0.85 > 1 | faint long trail |
| flipbook shell | mesh 136867373491158 + flipbook decal | 8.7 x 13.9 x 13.9 > 17.3 x 11.8 x 27.8 | random yaw, 90 degree turn | 0.542 | 0.5 > 1 | wind blown outward by the cut (2x growth) |
| `Wind` dome | mesh 7722530552 + decal 108886089477305 | 11.9 x 14.1 x 11.9 at -0.6 > 17.7 x 11.3 x 17.7 at +1.0 | yaw 180 > 5 (175 degrees) | 1.25, Cubic Out | 0.4 > 1 | the longest layer: a rising, widening, half-turning dome of air |
| `wind3` | mesh 79805169658691 + decal 109567425736652, HDR x3.92 | 10.2 x 2.2 x 2.2 at +2.6 > 9.8 x 27.8 x 30.7 at +1.3 | yaw 7 > -105 (111 degrees) | 0.75, Quint Out | 0.9 > 1 | a thin streak that opens into a 30 stud disc: the shock ring |

Why position, rotation, size:
- **The blade meshes barely change size (under 5%)** and live 0.167 s. They are not tweened shapes, they are a
  2-frame-feel "drawn line" whose motion comes from the 16-frame flipbook on the decal. A mesh that scales during an
  impact frame looks soft; one that pops in at full length and vanishes looks sharp.
- **Random start yaw (0-360) on every blade layer**: each cast shows the crescent at a different angle and the four
  layers are offset from each other, so together they cover the full circle. That is how a 360 slash is drawn with
  arcs that are each well under 360 degrees.
- **Tilt**: the slash parts are pitched 3.5-5.5 degrees and rolled 175-180 (flipped). A few degrees off level gives
  the ring a visible thickness from a third-person camera that looks slightly down.
- **Long axis 37-44 studs for 0.167 s vs 12-14 studs for 0.669 s**: the reach is exaggerated about 3x for the impact
  frame only, then the lasting image is the true hit size. The eye remembers the big flash; the gameplay read stays
  honest.
- **Black twin 14% larger than the gold body**: a dark outline 0.5-1 stud wide all round.
- **Wind layers all turn 110-230 degrees while expanding**: rotation during expansion is what sells "spin". The turn
  direction is the same on all of them (they follow the blade).
- **Durations ladder 0.167 / 0.54 / 0.67 / 0.75 / 1.0 / 1.25 s**: nothing ends on the same frame, so the effect
  dissolves instead of blinking off.

## 5. Particle stack

### 5.1 Wind-up particles (on the `Spinning` part, t = 0)
| role | emitters | tex | N | life | speed / drag | size | look |
|---|---|---|---|---|---|---|---|
| Waist wind rings | `Wind`, `Wind1`, `Haze` | 120094513213009, 83262499682019, 102750580429031 | 7, 2, 1 | 0.26-1.9 | 0.1-8 / 2.4 | 0 > 11-13 | flat, colour grey > black with LE 1 (so it fades by colour), RotSpeed 70-1128 |
| Floor wind (3.1 below) | 5x `wind`, `Haze1`, `Ring`, `Ring1`, `Shockwave` | 83262499682019, 97642476138458, 102750580429031 (4x4), 120094513213009, 101745496722659, 106128799773339 | 1-4 | 0.19-1.28 | 1-43 / 4-7 | 0 > 6-20 | grey #7e7e7e, LE 1, Brightness 0.1-5, RotSpeed -1333 to +200 |
| Floor dust (3.25 below) | 3x `S`, `Shockwave` | 105224678084304, 129479417003210, 80765969260511 | 3-4.5 | 0.3-1.3 | 26-56 / 3 | 0 > 3.4-5.6 | #716e67, LE 0.36-0.5, LightInfluence 0.7, spread 0-360 from Front/Back = a flat radial ring |
| Vertical-plane rings (attachment pitched 90) | `wind`, 2x `shockwave`, 2x `Full Shockwave`, `Hollow Circular Impact`, `Impact158`, 2x `Impact283` | 83262499682019, 134331135780741, 134323380005873, 10529371971, 10365553480, 14005262616, 13911306541 | 1-3 | 0.09-0.72 | about 0-5 | 0 > 5.8-9.4 | light and dark twins (LE 1 B 0.2 vs B 0; one LE -2); one at Brightness 35 |
| Dust ring | 15 floor parts on a 5.9 stud circle, 24 degrees apart, each with `Smoke` (N 1) + `Smoke1` (N 2) | 129479417003210, 105224678084304 | 45 total | 0.25-1.6 | 3.5-41 / 7.4-8 | 0 > 3-3.8 | #949494, VelocityParallel with squash -0.5 > -0.75, emitted Left of each part, locked |

Why: wind at three heights (waist, floor, vertical plane) wraps the character in a volume instead of a disc. The
dust is emitted from 15 separate points on a circle rather than from one point with 360 spread, so every puff starts
at radius 5.9 and travels along its own part's axis: it reads as a ring thrown off by rotation. Colour sequences
that go grey > black under LightEmission 1 fade by losing brightness (additive black is invisible), which is softer
than a transparency fade.

### 5.2 Slash particles (t = 0.85/s)
All flat (`VelocityPerpendicular`), almost all EmitCount 1.

| role | emitters | tex | life | size | spin | look |
|---|---|---|---|---|---|---|
| Blade core | `SlashMain` x3, `Drawn Slash 2` x2, `Top` | 125392484648382, 93307908514793, 89721091901462, 16734954586 (all 4x4 one-shot) | 0.056-0.097 at TimeScale 0.4-0.9 | 0 > 13.2-22.6 (Top 7.5 > 18.2) | -185 to -312 deg/s | #ffbb6b / #fff18a / white, Brightness 3-15 |
| Hot bodies | `SlashImpact` x5, `Slash1`, `Slash2`, `Slash`, `Slash31` | 14121731676 (4x4), 13350500478 (8x8), 103594373434984, 121147336281248, 97705087114032, 91842381194398 | 0.13-0.38 | 8.6 > 11.5; 12-12.5 constant; 4.2 > 20.5 | 300-350 | gold #d49141 / #b28449 > #382a17, **Brightness 40-55 with LE -1 to 0.3** |
| Speed discs | `Flat3d` x5, `crescents` x2, `cres` x5, `Z` x3, `Roar` x2, `Shock` | 103161208163139, 12900945158, 17717027574, 18914193507, 18562662708, 14522579307, 14973797453, 15364124340, 15363915166, 96482388216202 | 0.03-0.3 (two cres up to 1.2) | 0 > 12-25 | **-2000 to -7850 and +3200 to +5400 deg/s** | speed 9-52 with drag 9-35 (an outward pop that stops in 2 frames); orange #ffa13a, blue #257ddd, pale #d8e8f9, greys |
| Flash | `IMPACTFAST` x2 | 10039693328, 17524077902 | 0.067, 0.126 | 0 > 27.2, 0 > 14.5 | none | the first is **black** with Brightness 25: a dark impact frame under the white blade |
| Wind | `Wind1` x2, `Wind` x5, `wind` x2, `BeautifulWind`, `Crescnet` x2, `Cold`, `4`, misc | 18542137316, 100503997432266, 101745496722659, 102750580429031, 123377072448937, 108159585520170, 15525597291, 138330501124805, 83415822432501, 138203222654814, 12018086505, 130587676771801, 122006638565464, 98668612368247 | 0.08-1.07 | 0 > 8.5-23 | -1876 to +874 | whites and greys, one dark teal #0d3f55, several `ShapeInOut = Inward` |
| Soft halo | `slash3`, `slash1`, `Slash13` x2, `ahhbluromg` | 125599432138211, 17069521113, 119469865097672 | 0.16-0.9 | 3.6-4.8 > 11.5-19.6 | none | transparency 0.7-0.97: barely visible long-lived ghosts of the arc |
| Floor dust | `Dust`, `Extra` x2, `ExtraOuw`, `SM1`, 2x `smoke`, 6x `Smoke` (Floor part) | 90981970439968, 125454357295406, 84134303851807, 136883146268201, 105224678084304, 129479417003210, 111198654916397 | 0.2-2.5 | 0 > 5.6-15.5 | +-40 | N 3-7 each, speed 18-95, drag 2-13, gravity -4 to -173, greys #8c8c8c-#bebebe, LightInfluence 0.1-0.8 |
| Rocks | `rocks_groundcolor` | 117426125902934 (2x2) | 0.28-0.84 | 0 > 0.53 > 0 | +-72 | **N 24**, speed 27-137, drag 7.2, gravity -49 |
| Floor wind | 6x `wind`, 2x `shockwave` | 102750580429031, 131121980015337, 83262499682019, 71503848625809, 97642476138458 | 0.23-1.77 | 0 > 8.5-20.6 | -322 to +171 | grey, LE 1, Brightness 0.01-0.8 |

Why:
- **Gold with Brightness 40-55 and negative LightEmission**: opaque, saturated, blooming metal colour. White
  (the meshes) is reserved for the 0.167 s blade line, so the frame order is white line > gold body > grey wind.
- **Rotation speeds of thousands of degrees per second on 0.05-0.15 s discs**: at 6000 deg/s a sprite turns a full
  circle in 0.06 s. On screen that is a motion-smeared ring, the particle equivalent of a speed line. Both spin
  directions are used so the smear does not look like a wheel.
- **The black 27 stud flash for 0.067 s**: a negative impact frame. Dark first, then the HDR white blade on top, gives
  the maximum possible value contrast in 4 frames.
- **Dust count is low (3-7 per emitter, about 60 total) but rocks are 24**: dust sprites are 6-15 studs so few are
  needed; rocks are 0.5 studs so they need numbers to register.
- Emitters in three nested attachment orientations (rolled -90, yawed 118, pitched 19.5) put some discs in tilted
  planes, so the slash is not a single flat sheet from any camera angle.

Dead or unverified data: dust emitters carry `UseGroundColor`, `GrassColor`, `MaterialIgnore = Glass`; rocks carry
`GroundColor`, `Material_Blacklist = Water`; slash layers carry `hakiColor` / `Colorable`. This module does not read
them and no script in the extract references the ground ones.

## 6. Beams / trails
None.

## 7. Sound
| sound | id | volume | pitch | when |
|---|---|---|---|---|
| `Slash1` | 6006851551 | default (0.5) | 1 | 0.85/s on the root |
| `Slash2` | 6051772613 | 1 | PlaybackSpeed 1.35 | same frame |

Two different slash samples layered on one frame, one pitched up 35%: the pitched one gives the sharp "shing" and
the unpitched one the body. The wind-up is silent in this module.

## 8. Scripting technique
- Three clones pivoted to the root CFrame at their own fire time (each re-samples the root, so the release is where
  the character is at 0.85 s, not where the wind-up started). Nothing is welded: each stage is world-fixed.
- Every stage is one call to the emit helper with the advanced-emitter flag. That module walks the model, fires
  particle emitters by `EmitCount`/`EmitDelay`/`EmitDuration`, and treats every `Model {Start, End}` as a mesh layer
  with pooled parts (a cache of 100 parts and 300 decals for texture preloading).
- **As extracted, the `Slash` clone is never parented**: after pivoting it, the script re-parents the *swirl* clone
  instead. The effect still plays because the advanced emit module clones any emitter that is not under workspace
  into a holder under Terrain, and builds mesh layers on its own cached parts. With the plain emit helper this line
  would make the whole release invisible.
- `MoveActive` status gate before the swirl and before the release.
- Folder name `MeshEffects_AutoFire` marks mesh layers that the emit helper fires automatically.

Fresh sketch of a Start/End mesh layer with spin and random start rotation:

```luau
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

type MeshLayer = {
	startPart: BasePart,
	endPart: BasePart,
	duration: number,
	startTransparency: number,
	spinStart: number, -- radians per second around local Y
	spinEnd: number,
	randomYaw: boolean,
}

local function playMeshLayer(layer: MeshLayer, origin: CFrame, templateOrigin: CFrame)
	local part = layer.startPart:Clone()
	local startOffset = templateOrigin:ToObjectSpace(layer.startPart.CFrame)
	local endOffset = templateOrigin:ToObjectSpace(layer.endPart.CFrame)
	local yaw = if layer.randomYaw then math.random() * math.pi * 2 else 0

	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.Transparency = layer.startTransparency
	part.Parent = workspace

	TweenService:Create(part, TweenInfo.new(layer.duration, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out), {
		Size = layer.endPart.Size,
		Transparency = 1,
	}):Play()

	local elapsed = 0
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function(dt)
		elapsed += dt
		local alpha = math.clamp(elapsed / layer.duration, 0, 1)
		local eased = 1 - (1 - alpha) ^ 3
		local spin = layer.spinStart + (layer.spinEnd - layer.spinStart) * eased
		yaw += spin * dt
		part.CFrame = origin * startOffset:Lerp(endOffset, eased) * CFrame.Angles(0, yaw, 0)
		if alpha >= 1 then
			connection:Disconnect()
			part:Destroy()
		end
	end)
end
```

## 9. Why it works / what to steal
- Clear two-act structure with a 3 : 1 time ratio and a 1 : 3.3 shake ratio.
- The wind-up contains one **converging** mesh (wide-flat to narrow-tall) among eight expanding ones.
- The release separates "impact frame" (0.167 s, 40+ studs, white HDR, black flash under it) from "readable hit"
  (0.67 s, 12 studs, gold with black rim).
- Mesh layers carry the big shapes (8-30 studs) at 1 draw each; particles add texture. 19 meshes + roughly 250
  particles total is cheap for an effect this large.
- Every wind layer rotates 110-230 degrees while it grows.
- Random start yaw on every layer: no two casts look identical.

Flaws:
- The parenting slip on the release clone (works only by accident of the emit module).
- Shake uses the wind-up position for both calls' range test but the sounds follow the root; minor.
- Fractional EmitCounts (3.03, 4.545) on the floor dust.
- Ground-colour attributes are authored but not applied; dust is always grey.
- No floor raycast: the floor layers assume the root is 3 studs above flat ground.
- No distance culling before spawning 190 emitters.

## 10. Rules
1. Heavy single hit: about 0.85 s anticipation, 0.15-0.3 s release, 1-2 s residue.
2. Light shake at the start of the wind-up (15), heavy at release (50, 0.35 s); ratio about 1 : 3.
3. In a wind-up, make at least one layer converge (shrink in radius, grow in height) so it reads as gathering.
4. Blade impact frame: full size on frame 1, under 5% size change, 0.15-0.17 s, HDR white, 3x the true reach.
5. Follow it with the true-size body for 0.6-0.7 s in the ability colour plus a black copy 14% larger.
6. Put a black flash (0.067 s) under the white blade.
7. Wind meshes: 110-230 degrees of yaw during the tween, start transparency 0.85-0.9 for neon meshes and 0.4-0.7 for
   decals, ease out.
8. Stagger layer durations (0.17, 0.54, 0.67, 0.75, 1.0, 1.25); never end two big layers on the same frame.
9. Randomise the start yaw of every arc layer; for a 360 effect let four offset arcs cover the circle.
10. Emit ring dust from points on a circle (15 points, radius about 6), not from the centre.
11. Speed discs: life 0.05-0.15 s, RotSpeed 2000-8000 deg/s, both directions.
12. Re-sample the root CFrame at each stage; keep each stage world-fixed.

Anti-patterns seen:
- Parenting the wrong clone (copy-paste variable slip).
- Leaving tool attributes for systems the module never calls.
- Non-integer emit counts.
- Requiring modules that are not used (mesh emitter, RunService, remotes).

## Gaps
- The bezier curve attributes (`Part_Size_Curve`, `Part_CFrame_Curve`, `Mesh_Scale_Curve`, `Transparency_Curve`) are
  binary in the extract; durations and end states are exact, the in-between easing is given as the module default
  (ease-out) where no tween-params attribute exists.
- The 16 flipbook frame texture ids on the blade decals are stored as a binary attribute; only the base decal id
  128598236397646 and the 16 preloaded child decal ids on the shell layer are readable.
- Whether the mesh emitter applies `Flipbook_Change_Duration = 0.4` as total flipbook time was not traced.
- CollectionService tags are not in the dump.
