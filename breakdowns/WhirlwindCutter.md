# WhirlwindCutter

**What the player sees:** the caster spins with a sword three times; each spin throws a wide, flat, grey/black crescent ring around the body with a dark-red mesh slash under it, each ring slightly bigger and higher than the last. The second and third spins also kick a burst of orange-red sparks, smoke and dirt off the ground about 10.5 studs in front, and the third lands with a louder finishing sound.

**Category:** slash (3-hit spin combo, character-anchored).
**Size:** script 96 lines; 406 instances; 170 ParticleEmitters; 30 mesh parts (15 Start/End pairs); 2 Trails; 3 own Sounds (+27 junk Sounds); 3 PointLights.

Arguments: `Character`, `Speed` (animation speed multiplier; every script wait is divided by it).

## Timeline

`s` = Speed. Column 2 shows seconds at s = 1.

| t (s from Fire) | at s=1 | what fires | values |
|---|---|---|---|
| 0 | 0 | 3 attachments cloned: `End` onto the weapon model, `End2` and `Start` onto the root part. Two trails cloned and wired between them, enabled immediately | debris 3 s on `End` and `End2` |
| 0.233/s | 0.233 | gate: caster must still hold status `MoveActive`. Blade glint: 5 emitters on the blade at local (1.9, 0.04, 0.07) | 1+1+1+5+1 particles, lifetimes 0.10-0.23 s; debris 3 s |
| 0.400/s | 0.400 | gate again. **Slash1** model cloned, pivoted to root CFrame, particles + 5 mesh layers fired. Sound `swordswing1` at root position | 22 emitters, all EmitDelay 0; meshes 0.3-0.5 s; debris 3 s |
| 0.400/s + 0.06/s + 0.49/(1.275 s) | 0.844 | gate again. **Slash2**: same slash stack 3.2 % larger and 1.6 studs higher, plus the ground spark/smoke/dirt set. `swordswing1` again | 73 emitters; meshes 0.3-0.5 s; debris 5 s |
| previous + 0.8/(1.275 s) | 1.472 | **Slash3** (no gate): stack 13.9 % larger than Slash1, mesh durations stretched to 0.45-0.7 s, ground set + 4 extra spark emitters. Sounds `FinalSlash` and `Impact` together | 77 emitters; debris 5 s |
| 2.0/s | 2.0 | both trails `Enabled = false` | trail lifetimes 0.1 / 0.15 s so they vanish within 0.15 s |
| 3.4 / 5.84 / 6.47 | | Slash1 / Slash2 / Slash3 models destroyed | longest particle (dirt) lives up to 5.2 s, so the 5 s debris clips its tail (already at transparency 0.98) |

Total: 1.47 s of action, about 6.5 s until the last instance is gone.

Beat spacing 0.40 -> 0.44 -> 0.63 s: the first two swings are close together, the third is held 0.19 s longer. Why: the longer gap is the wind-up for the finisher, and the finisher's meshes are 50 % longer (0.6 vs 0.4 s) so it also lingers. The odd `1.275` factor means the later swings were retimed against a sped-up animation section without re-authoring the wait literals (inferred).

## Camera, screen and lighting

None. No shake, FOV, flash or post effect is fired by this module; hit feedback (shake, hit-stop) belongs to the hit-react modules triggered by the server on a successful hit. Why: this is the swing visual, played for everyone in range whether or not it connects, so camera effects here would shake the screen on whiffs.

Lighting is one PointLight per slash model on the invisible root part: Range 5, Brightness 0.2. It is too weak to register next to Brightness 50 particles; treat it as leftover.

## Mesh VFX

Every slash model has a `MeshEffects_AutoFire` folder with 5 Start/End pairs, fired automatically when the model is passed to the emit helper. All 5 share: part Transparency 1 (the mesh surface itself is never shown; a part that has a Decal is forced invisible by the mesh helper), the texture is a Decal on the mesh, Decal transparency 0 -> 1, part tween Cubic Out, SpecialMesh scale tween Sine Out, decal tween Cubic Out. Position does not change except on layer D. So **the motion is almost pure rotation**: the mesh is a static ring that spins about its own axis while fading.

Slash model root is the caster's root part. All mesh centres sit 2.78 studs in front of the root (local Z -2.78), heights relative to the root: Slash1 +1.02, Slash2 +2.64, Slash3 +1.88 studs.

| Layer | Mesh / first decal | Part size (studs), Slash1 | Start rot -> End rot (deg) | Duration S1 / S2 / S3 | Why |
|---|---|---|---|---|---|
| A wide ring | mesh 10248063848, decal tex 10248578339 (ring streak) on Face Back. Part Neon #f83e3e but invisible | 23.3 x 1.28 x 22.3 (mesh scale 0.461, 0.186, 0.461) | (-3.2, 79.5, 170.1) -> (-8.1, -52.4, -169): 132 deg of yaw, 5-20 deg tilt drift | 0.3 / 0.3 / 0.45 | 11.6-stud radius is the hit radius read. Thin (1.28 high) and nearly flat because the spin is horizontal. The 5-20 deg tilt keeps it from looking like a perfect disc on the floor. Shortest duration of the five: it is the leading edge |
| B inner core | mesh 14251493221 with negative scale (-0.104, -0.146, -0.105), decal tex 14251744066 | 1.12 cube (mesh extends past the part) | (-10.8, -21.9, -177.3) -> (8.7, -118.7, -171.2): 97 deg yaw and 19.5 deg tilt flip | 0.5 / 0.5 / 0.7 | Negative scale turns the mesh inside out so the texture is seen on the inner wall (inferred). Tilts the opposite way to A, so the two rings cross and read as volume. Longest duration: it is the afterimage |
| C disc x2 | mesh 8501563708, decal tex 125292877384397 on Face Top; second copy decal colour #888888 | 1.0 x 11.75 x 11.76 and 0.8 x 9.31 x 9.32 | yaw -108.4 -> 133.9 and -68.8 -> 174.3 (118 deg the short way), roll 100 -> 80/87 | 0.4 / 0.4 / 0.6 | Two radii (5.9 and 4.7 studs) at two start angles 40 deg apart and two brightness levels (100 % and 53 %) give a layered swirl between core and outer ring instead of one clean circle |
| D mesh slash | mesh 11326621393, scale (-1.60, 0.95, -1.60) -> (-1.60, 1.16, -1.60); first decal tex 11325585309, colour #000000 -> #b40101 | 7.69 x 1.89 x 7.69 -> 7.69 x 2.31 x 7.69 | (14.7, -149.8, 9.9) -> (10.2, 118.9, -6.3): 91 deg yaw; drops 0.68 studs | 0.4 / 0.4 / 0.6 | The only layer that changes shape: 22 % taller and sinking while it rotates, with the decal going from black to dark red as it fades. Black-first gives a hard silhouette on frame 1; the red arrives as it thins so the colour reads as heat left behind |

Scale progression of the whole stack: Slash1 1.00, Slash2 1.032, Slash3 1.139 (ring diameter 23.3 -> 24.0 -> 26.5 studs). Why: escalation across the combo with the biggest jump on the finisher.

The "EffectDuration" attribute (0.45-1.0 s) and the curve attributes (`Part_CFrame_Curve`, `Mesh_Scale_Curve`, `Part_Size_Curve`, `_EasyMeshEmitData`) are authoring-plugin data. The simple mesh helper used here reads only `Duration`, the start-transparency attributes and the `*_TweenParams` strings.

## Particle stack

All emitters are `Enabled = false` and fired by attributes. Every emitter in this module has `EmitDelay = 0` except one flash at 0.036 s; sequencing is done by the script waits and by particle lifetime, not by delays.

### Blade glint (t = 0.233/s, attachment on the blade, 5 emitters)

| Emitter | Texture | Count | Lifetime | Size | Other | Why |
|---|---|---|---|---|---|---|
| star | 109822280703070 | 1 | 0.104 | 18.3 -> 0 (half gone by 10 % of life) | Brightness 14, ZOffset 3, Squash -0.89 -> -0.5, locked to part | A 18-stud squashed star that collapses in 0.1 s: a one-frame glint that tells the eye where the blade is before the swing |
| circle | 128831061089927 (4x4 one-shot) | 1 | 0.136 | 0.26 -> 2.47 | Brightness 13, locked | Small expanding ring under the star |
| impact | 83753109286236 | 1 | 0.23 | 5.2 -> 0 | Brightness 13, RotSpeed -360, ZOffset 1, locked | Rotating shrink flare, outlasts the star by 0.13 s |
| specs | 97761318895097 | 5 | 0.08-0.23 | 0.56 -> 0 | Speed 2.5-9.7, Spread 360, Accel +7.2 Y, Drag 1, Brightness 17 | A few flecks drifting up |
| flare | 75291700184033 | 1 | 0.137 | 0 -> 3.5 | LightEmission 1, transparency 0 -> 0.815 at 50 % -> 1, locked | Soft additive bloom so the glint has a falloff |

### Slash body (each slash; values from Slash1, others scale with the model)

Two attachments on an invisible 5.2-stud part placed 1.8-4.0 studs above the root and rotated (-17, 0.7, 87.7), so "Right/Left" emission lies in the swing plane. Almost every emitter is `Orientation = VelocityPerpendicular` with Speed 0.001-0.02: the speed is only there to define a facing direction, so the sprite lies flat in the swing plane like a decal on an invisible disc.

| Role | Emitters | Textures | Count | Lifetime (s) | Size (studs) | Colour / light | Rotation | Why |
|---|---|---|---|---|---|---|---|---|
| Dark crescents (silhouette) | whirlwind, crecents2, crescents, "White Slash", "6" | 9701650174, 118793145730926, 114900895218270, 13712001094, 8811061868 | 1 each (3 for "6") | 0.04-0.22 | 6.6 -> 9.9, 2.5 -> 8.3, 0 -> 12.2, 0 -> 14.7 | Colour #000000 or #1f1f1f, LightInfluence 0.15, LightEmission 0-1 | fixed start 80 / 70 / 55 / -45 deg, RotSpeed 237-592 and -1893 deg/s | Black shapes give the slash a readable edge against any background. Fixed start angles spaced 10-25 deg apart stack several crescents into one thick arc; opposite-sign spin speeds make the arc smear both ways |
| Grey/white crescents (body) | Flat3d, crescents (4x4), Wind1 (4x4), SlashMain (4x4), "Drawn Slash 2" (4x4), crescents1, Slash14, Slash31, "1", Top x3 | 103161208163139, 12900945158, 18542137316, 93307908514793, 89721091901462, 131229457533799, 17069522501, 91842381194398, 12697203738, 17202494311, 16734954586 | 1 each | 0.04-0.16 | 0 -> 11.7-16.1 with most of the growth in the first 20-30 % | Colour #909090-#e6e6e6, Brightness 2.5-11, LightEmission -0.5 to 0.5 | fixed starts 225, 240, 315, 20, -380, 15, -80, -65, -45, -60; RotSpeed -312 to -324 on the flipbooks, 862 on "1", -7857 on Flat3d | Size curves are ease-out (reach 60-70 % of final size by 20 % of life), so the arc snaps open then drifts. Flipbook sheets are one-shot at 4x4 so the 16 frames play across 0.06-0.16 s, i.e. the "animation" is 100+ fps and reads as a smear, not a sequence |
| Additive wisps | ParticleEmitter x2 | 18527700887, 136186507178613 | 2 each | 0.12-0.22 | 0 -> 16.9 (+-3.8) | #888888, LightEmission 1; second starts at transparency 0.7 | random start -495..225, RotSpeed -971..-1943 | Random rotation is allowed only on the faint additive layer; it breaks the symmetry of the fixed-angle layers |
| Additive hit ring | SlashImpact | 13350500478 (8x8 one-shot) | 1 | 0.128 | 7.2 -> 9.6 | Brightness 10, LightEmission 1, ZOffset 1, tagged `Colorable` | RotSpeed 350 | The single bright element in an otherwise grey/black stack |
| Root flash | Hit3 | 1084970835 | 1 | 0.4 | 0 -> 3.2 at 45 % -> 0 | LightEmission 1, ZOffset 1.1, RotSpeed 500 | random | Delayed bloom: size is 0 until 35 % of life (0.14 s), so it peaks at 0.18 s after the swing, when the dark crescents are already gone |

Per-emitter `TimeScale` 0.25-0.9 is used on about half of these to stretch a 0.04-0.08 s lifetime to the real duration (0.06-0.3 s) without re-authoring curves.

Drag on the few moving emitters is scaled per slash (Flat3d 34.9 -> 26.9 -> 20.7; crescents 10.5 -> 8.0 -> 6.2): lower drag on the later, larger slashes lets the same speed carry further, which matches the bigger mesh ring.

### Ground set (Slash2 and Slash3 only; flat part 3 studs below the root, 10.5 studs ahead)

The spot is authored at a fixed offset; no raycast. Slash2's spot is yawed -82 deg and Slash3's -172 deg, so the two bursts spray in directions 90 deg apart.

| Role | Emitters (examples) | Texture | Count | Lifetime (s) | Speed / forces | Size | Colour / light | Why |
|---|---|---|---|---|---|---|---|---|
| Core flash | Impact2, Flash/Flash1/Flash2, glow x3, GlowGlare x2, 7Light, Flares3, Flare170New | 17266965575 (4x4), 13634052022 (4x4), 14045123768, 89499126269426, 1075864321, 15878619597, 95298937860245, 96806560443322, 12105193694 | 1-3 each | 0.07-0.33 (soft glows 0.6-1.1) | Speed ~0 | 0 -> 16.3 (Impact2), 7.0 flat (Flash), 6-12 (glows) | #ff2a00-#ff6b21, Brightness 11-50, LightEmission 1, ZOffset 1.5-2; soft glows start at transparency 0.57-0.73 | One opaque 0.1 s hit shape, then 5-6 mostly transparent glows that hold 0.3-1.1 s. The glows start at 57-73 % transparent on purpose: with Brightness 25-50 an opaque glow would white out the smoke |
| Streak sparks | "INT curve sparks" x4, LineSpecs x7, "12" | 17582247573 (2x2 random), 95747341673881 (2x2 random), 114606219066118 | 6-20 each (about 100 total) | 0-1.5 (random from zero) | Speed 7-55, Drag 4.3-4.4, gravity -5.6 to -16.4, VelocityParallel, Squash -6..-8 -> 0 | 0.13-0.28 wide | #ff5411, Brightness 12-50, LightEmission 1 | Squash -8 at birth makes each spark a long needle that relaxes to a dot as it slows. Lifetime min 0 means the burst thins out continuously instead of all dying at once. Four of the LineSpecs have Acceleration +-38 to +-198 on two axes with SpreadAngle 55: they throw directional fans along the cut line in four directions |
| Fat sparks / embers | spark x5, C1 x3, zalutal x2, specszx, Specs, bottom ParticleEmitter | 17652972401 (4x4), 117921879394350 (4x4), 17702861925 (4x4), 9760500840, 13712002093, 14962423612, 125004050174845 | 4-12 each | 0.1-2.5 | Speed 0-55, Drag 5-10.7 | 0 -> 5-14 (flipbook bursts), 0.85-4 (embers) | #ff1d08-#ff654a, Brightness 15-65 | Flipbook spark bursts with `ShapeInOut = Inward` and Squash 0 -> 1: they stretch along their travel as they grow. Embers (specszx, Specs) live 0.4-2.5 s and are the residue |
| Smoke | "Rise Smoke1", Smoke x2, SmokeUpper, "up", Cloud1, "4" x3, "1" | 14945509165 (4x4), 133894362733937, 15415212938 (4x4), 14961913577, 113398526623218, 15642850379 (4x4) | 2-12 each | 0.3-4.2 | Speed 3-56 with Drag 1.2-12.5, SpreadAngle 6-15 | 0 -> 4.8-5.6 | #7d7d7d-#eeeeee, Brightness 0.2-2, LightEmission -0.2 to 0.35, starts at transparency 0.37-0.5 | Narrow 15 deg cone with speed up to 56 and drag up to 12.5: a jet that stalls within 0.2 s and hangs. `FacingCameraWorldUp` keeps the columns upright |
| Dirt | Dirt | 120481559306849 | 6 | 1.0-5.2 | Speed 1.5-36, Drag 2.8, gravity -4.2 | 0 -> 5.0 | #665f5a, Brightness 0.2, peak opacity 35 % | Longest-lived layer (up to 5.2 s) at very low opacity: the lingering haze that says the ground was hit |

Colour logic of the whole effect: slash = black + grey (value contrast only), ground = saturated orange-red at Brightness 25-65, smoke = unlit grey. Why: the hue appears only where something is struck, so the ground burst reads as the impact and the swing itself never competes with it.

## Beams / trails

| Trail | Between | Texture | Lifetime | Brightness | Transparency | Why |
|---|---|---|---|---|---|---|
| StartTrail | root-part attachment at X -2.16 <-> weapon attachment at (1.98, 0.06, 0.04) | 76407737801198, TextureLength 0.5 | 0.1 s | 25, LightEmission 1 | 0.95 -> 1 | A wide ribbon from the far side of the body to the blade tip. At 95 % transparent it is a faint additive sheet that fills the spin disc between particle bursts |
| TipTrail | weapon attachment <-> root-part attachment at X +0.91 | 90330486585840, TextureLength 1 | 0.15 s | 15, LightEmission 1 | 0.82 -> 1 | Narrower, more visible blade ribbon |

Both have `MinLength = 0` so they draw from the first frame. Both are disabled at 2.0/s, 0.53 s after the last slash at s = 1.

One end of each trail is on the weapon and the other on the root part, so the ribbon's width is the body-to-blade distance (2-4 studs) and changes as the arm moves. That is cheaper than two attachments on the blade and gives a broad swept surface instead of a thin line.

## Sound

| Sound | Id | When | Pitch | Volume | Notes |
|---|---|---|---|---|---|
| swordswing1 | 3755634930 | Slash1 and Slash2 | 1.12 | 0.7 | RollOffMaxDistance 200. Played at a world position (temporary attachment), so it does not follow the caster |
| FinalSlash | 8680211166 | Slash3 | 1.4 | 10 | Volume 10 is the engine maximum: the finisher is roughly 14x the swing volume setting |
| Impact | 8591143313 | Slash3, same frame | 3.0 | 0.385 | A low-volume impact pitched up 3x: shortens it to a third of its length and turns a thud into a click layered under the slash |

Same swing sample twice then a different, louder pair on the third: the ear gets the "1, 2, THREE" pattern even without looking.

The script does not divide sound pitch by Speed, so at Speed 2 the sounds are the same length while the gaps halve.

## Scripting technique

- **Status gate between beats.** Before the glint, Slash1 and Slash2 the script checks that the caster still has the `MoveActive` status and returns if not. A stun or cancel therefore stops the remaining swings. Slash3 is not gated, so a cancel between swing 2 and 3 still plays the finisher (flaw).
- **Speed scaling.** One multiplier from the server divides every wait so the VFX stays in sync when the animation is sped up by a stat or buff.
- **Pivot at fire time, not follow.** Each slash model is pivoted to the root CFrame at its own beat and left in the world. The swing therefore stays where it was thrown if the caster keeps moving, which is correct for a hit volume that was evaluated at that moment.
- **No culling, no raycast.** No distance check and no ground probe: ground sparks appear 3 studs below the root even when the caster is airborne.
- **Model = unit of authoring.** Script only clones, pivots and calls one emit function; all counts, delays and mesh tweens live in attributes.

Fresh sketch of the gated, speed-scaled combo:

```lua
type Beat = { delay: number, template: Model, lifetime: number, sound: Sound? }

local function playCombo(character: Model, speed: number, beats: { Beat }, isStillActive: (Model) -> boolean)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	for _, beat in beats do
		task.wait(beat.delay / speed)
		if not root.Parent or not isStillActive(character) then
			return -- cancelled: skip every remaining beat, including the last
		end
		local slash = beat.template:Clone()
		slash:PivotTo(root.CFrame) -- stamped in the world, does not follow
		slash.Parent = workspace.Debris
		task.delay(beat.lifetime, slash.Destroy, slash)
		emitAll(slash) -- particles + Start/End mesh pairs, driven by attributes
		if beat.sound then
			playSoundAt(beat.sound, root.Position)
		end
	end
end
```

## Why it works / what to steal

1. Build a spin slash from 5 static ring meshes that only rotate (90-130 deg in 0.3-0.7 s, Cubic Out) while their decal fades 0 -> 1. No scaling is needed; rotation plus fade is the motion.
2. Give each ring a different duration (0.3, 0.4, 0.4, 0.4, 0.5 s) and a different tilt (5-20 deg off flat, some tilting the opposite way) so they separate into leading edge, body and afterimage.
3. Size the outer ring to the hit radius (11.6 studs here) and keep it thin (height 5 % of diameter).
4. Flat sprite slashes: `VelocityPerpendicular`, Speed ~0.002, an emission direction lying in the swing plane, fixed start rotations 10-25 deg apart, 1 particle per emitter, 12-16 emitters. Use random rotation only on faint additive layers.
5. Size curves ease out hard: 60-70 % of final size by 20 % of life. Lifetimes 0.04-0.22 s.
6. Black (LightInfluence 0.15) + mid-grey + one additive ring. Keep hue out of the swing and spend it on the ground impact (orange-red, Brightness 25-65).
7. Escalate across a combo with one uniform model scale (1.00, 1.03, 1.14), longer mesh durations on the last hit (x1.5) and a longer gap before it (+0.19 s).
8. Soft glows on bright impacts start 57-73 % transparent; only one 0.1 s shape is opaque.
9. Sparks: Squash -6 to -8 at birth -> 0, VelocityParallel, lifetime range starting at 0, Drag about 4.4, gravity 5-16.
10. Smoke jet: SpreadAngle 15, speed up to 56, Drag up to 12.5, starts at 37-50 % transparent, lives 1-4 s.
11. Sound pattern A, A, B+C with the last at maximum volume and a pitched-up impact layered in.
12. Re-check the caster's active status before every beat.

## Flaws / anti-patterns

- The `Start` attachment on the root part and the two trails under it are never scheduled for destruction (the second attachment is scheduled twice instead). They stay on the character until it respawns; each cast adds one attachment and two disabled trails.
- Slash3 is not gated by the status check.
- Every slash model's root part carries 9 default character sounds (footsteps, jump, splash and so on) copied from a rig: 27 dead instances cloned on every cast.
- Mesh layers hold 3-4 decals each, but the mesh helper only fades the first decal it finds; the others stay at their authored transparency 1 and never show. The extra decals (and the red Neon colour of ring A) are invisible work.
- Ground burst position is a fixed offset, not a raycast: wrong on slopes, in the air or near ledges.
- Dirt lifetime (5.2 s) exceeds the 5 s debris time.
- No distance cull although 73-77 emitters fire per late slash.
- Sounds are not pitched or retimed with Speed.

## Gaps

- Trail Color, WidthScale and FaceCamera are at engine defaults in the dump (white, width 1, not camera-facing); if the extract dropped them the ribbons may be tinted differently.
- Mesh 11326621393's part material is dumped as numeric id 820 (unresolved enum).
- What the status check does on other clients (whether statuses replicate) is outside this module.
