# BladeFlow

**What the player sees.** A small blue star glint flashes 2.5 studs in front of the caster's face with a sharp shake. 0.35 s later, if the move is still active, the space in front of the caster fills with a flickering cloud of blue slash marks, black ink cuts, red sparks and ground dust for as long as the barrage lasts, with a white screen flash and a contrast flash for nearby viewers.

**Category.** Slash (multi-hit barrage / flurry), sustained.

**Size.** Script 80 lines. 74 instances: 1 sound, `GlareModel` (glint), `SlashModel` (barrage volumes). ~55 ParticleEmitters, no meshes, beams or trails.

**Arguments.** `Character`, `Speed`, `Duration` (barrage length in seconds, supplied by the server). Uses the shared `HasEffect(character, "MoveActive")` check and the camera distance to the character.

## Timeline

`S` = Speed, `D` = Duration.

| t (s) | What fires | Values |
|---|---|---|
| 0 | Camera distance measured | distance from camera to character pivot, used for the flash gate |
| 0 | `GlareModel` at the root CFrame, emitted | debris 3 s. Glint part 2.5 studs ahead, 0.5 up (face/blade height). Authored delays 0, +0.069 (`OuterHighlight`), +0.1 (`GlowGlare`) |
| 0 | `glare` sound on the root | id 852135845 |
| 0 | Screen shake | 0.35 s, intensity 50, range 35 studs |
| 0.35/S | Gate | if the character no longer has the `MoveActive` effect (hit, stunned, cancelled) nothing else plays |
| 0.35/S | `SlashModel` at root CFrame | debris 3 s |
| 0.35/S | Screen shake | duration D, intensity 35, range 45 |
| 0.35/S | Screen flash (camera within 40 studs) | white frame to 0.65 transparency in 0.071 s, hold 0.01, out 0.071 s (total 0.15 s) |
| 0.35/S | Contrast flash (camera within 40 studs) | colour correction to Brightness 0.1, Contrast 2, Saturation -1, tint #a3a3a3 in 0.1 s; back to neutral from 0.05 s over 0.1 s; removed at 0.25 s |
| 0.35/S | Barrage on | every emitter in `SlashModel` set `Enabled = true` (no burst; `EmitCount` attributes are ignored) |
| 0.35/S + D | Barrage off | all emitters disabled; particles finish their 0.01-0.72 s lives |
| 0.35/S + 3 | Model destroyed | |

Total: 0.35 s glint + D of barrage + about 0.7 s tail. Note the 3 s debris timer: a barrage longer than about 2.6 s is cut off by its own cleanup.

## Camera, screen and lighting

| Effect | Numbers | Why |
|---|---|---|
| Glint shake | 0.35 s, intensity 50, 35 studs | A short, hard shake on the tell. It lasts exactly the gap before the barrage, so the camera is still settling when the flurry starts (inferred) |
| Barrage shake | D s, intensity 35, 45 studs | Lower and longer: a rumble for the whole flurry. Range 45 > 35 because the barrage volume reaches 10-20 studs ahead |
| Screen flash | white, peak 0.65 transparency (35 % white), 0.071 + 0.01 + 0.071 s, only within 40 studs of the camera | About 9 frames. Marks the barrage start for the people in it without blinding spectators |
| Contrast flash | contrast 2, saturation -1, brightness +0.1, grey tint, ~0.25 s | Desaturate and crush values for a quarter second: a monochrome impact frame on top of the white flash. Both use the same distance gate |

Gating both flashes by camera distance (not by character distance) is the right test: a spectator camera far from its own character is still flashed if it is looking from close by.

## Mesh VFX

None. The barrage is built from rate-driven particles spread over part volumes instead of meshes, because a sustained effect of variable length is easier to drive with `Enabled` than with timed mesh tweens.

## Particle stack

### Glint (`GlareModel.glare`, 2.5 studs ahead, burst only)

| Role | Emitters (texture) | Count | Delay | Lifetime | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| Core flare | `flare` (75291700184033), `Rainbow` (73452279854915) | 1 / 2 | 0 | 0.12-0.13 | 0 -> 4-4.7, squash -0.1 | white, `Rainbow` brightness 55 and white -> black ramp | an 8-frame point of light |
| Cross streaks | 3 x `2` (130395220843022, 125086710725926, 96753220091910) | 1 each | 0 | 0.12-0.24 | 2-6.5 | grey #8f8f8f, brightness 15 | the star arms; one starts at 6.5 and shrinks |
| Blue pops | 2 x `2` (134489007665600, 125086710725926), `1` (104060115206472) | 1-3 | 0 | 0.01-0.05 | 3.6-16.7 | #5294ff -> white, brightness 5-15 | 1-3 frame flashes, one 16.7 studs wide: the "ting" |
| Halo | `GlowGlare` (15878619597), `OuterHighlight` (85917171893376) | 3 / 1 | 0.1 / 0.069 | 0.2-0.3 | 2.5 -> 4.9 | faint (0.76-0.93 transparency) | soft afterglow after the flash |
| Eye rays | 4 x `Ray` (7216847958, 91475603059812, 124309018296318, 101433731330702), `Star` x2 (118835857936175, 124832323437509), `RGB` (74218971195811), `Flare` (122220302868692), 3 x `Rainbow` (80239601053918, 74874291882694) | 1-3 | 0 | 0.1-0.6 | 0.4-4 | blue #338fff-#6fadff, one orange #ff772a accent, brightness 0.5-25 | Squashed (-4 to +3) thin rays; two of them pulse twice through their size curve (0 -> 3.6 -> 0 -> 3.6 -> 0) so the glint sparkles. The single orange layer is a complementary accent in a blue star |

The glint is 1-17 studs, with most layers under 5: a small, bright, high-contrast tell. Total about 25 particles.

### Barrage (`SlashModel`, `Enabled` for D seconds; rates are particles per second)

Particles from an emitter on a Part spawn anywhere inside the part, so the part size is the barrage volume.

| Volume | Position (from root) | Emitters (texture) | Rate | Lifetime | Size | Look | Why |
|---|---|---|---|---|---|---|---|
| `Barrage` part, 3.9 stud cube | 6.5 ahead, 1.3 up | `slash1`, `slash2` (124528317992705, 77965205489008), `Crescent` x2 (15081702105) | 5, 13.5, 3, 13.5 | 0.06-0.13 | 0 -> 12.7 -> 0; crescents 4.2-4.7 -> 15-17 | #3d8bff / #5e8ce2, brightness 15, random rotation 360 | The main cuts: 4-8 frame flipbook slashes at random angles. ~35 per second, so 2-4 on screen at a time |
| (same, `IFs` attachment) | | `Slashes2` (136698256855661), `SlashesM` (13804726357), `Slashes` x2 (15161944600, 80324667044251), `Ink`/`Ink2` (14971496090, 92229449931200), `Alpha` (17069520876) | 200, 9, 35, 15, 68, 68, 25 | 0.011-0.056 | 4-9.8 constant | Slashes2 brightness 200 with LE -1 (saturated blue, no white-out); Ink pure black | 1-3 frame cuts at 200 per second: a strobe of slash marks. The black ink cuts at the same rate give the "impact frame" look continuously |
| (same, `Slashes` attachment) | | `bah` (97793708029625), `a` (16065948385), `ParticleEmitter` (15124481454), `slash` (103161208163139), 3 x `Imaginary` (122619665539388) | 7, 35, 8, 4, 2, 13.5, 6 | 0.01-0.067 | 5.6-15 | blues #2b6fd4-#4c6cd4, LE -1 | velocity-parallel and perpendicular copies so some cuts face the camera and some lie along their motion |
| (same) | | `slash3` (125392484648382) | 22.6 | 0.05-0.09 | 0 -> 5.7 -> 0 | #112b47 (dark navy) | darker undertone |
| (same) | | `IFs` (14971496090) | 15 | 0.03-0.06 | 1.6 | #4073ff | tiny ink specks |
| `Smoke` attachment, 3.8 below the cube (floor) | | `a` (95668971685508, 2x2), `smoke` (104565188420017) | 40.5, 20.3 | 0.16-0.45 | 0 -> 4-6.4 | white -> #3a3836 / #6a6a6a | speed 44-118 with gravity -95 / -182: dust thrown up and slammed back within half a second |
| `Aura` part, 22.8 x 9.1 x 22.8 | 10.5 ahead, 2.3 up | `IFs` black (14971496090) | 18 | 0.03-0.06 | 2 | black, brightness 5 | black specks scattered over a wide area so the flurry looks bigger than the cube |
| Ground `Part`, 19.8 x 0.18 x 15.2 | 9.8 ahead, on the floor | `Sparks` (94202090294356), `SparksA` x2 (14971496090) | 31.5, 67.6, 67.6 | 0.03-0.11 | 2.4-10.5 | #a11e0a -> black, #ff2d1e, brightness 45 | red ground sparks over a 20 x 15 stud floor patch: the cuts are hitting the ground |
| (ground part) | | `Debris` (115315956354138), `Dust` (125030301540217), `ParticleEmitter3` (135422733280181, 8x8) | 40.5, 12, 4.5 | 0.11-0.72 | 0.27 / 0 -> 7.3 / 12 | #a79d90 / #8c8c8c / #aaaaaa | stones (gravity -36), dust and a wind card |
| (ground part) | | `LNWave` (103161208163139), `specsss` (86322717520910) | 12, 25 | 0.025 / 0.1 | 0.3-1.6 / 0 -> 10.4 | #358ffe brightness 125 LE -5; #ff2a00 | |

Combined spawn rate is about 900 particles per second, but most lifetimes are 0.01-0.1 s, so the live count stays near 60-100. That is the core idea: a barrage looks dense because of **rate x short life**, not because of many live particles.

Colour plan: blue cuts (#2b6fd4-#5e8ce2, LE -1 to -5 so they stay saturated), black ink at the same rate, red-orange ground sparks (#ff2d1e, #a11e0a) as the complementary accent, grey dust.

## Beams and trails

None. Trails would need the weapon to move through every cut; random billboard cuts at 200/s are independent of the animation.

## Sound

| Sound | Id | When | Note |
|---|---|---|---|
| `glare` | 852135845 | 0, on the root | default pitch and volume; the barrage audio is not in this module |

## Scripting technique

- **Two-stage with a server-state gate.** The tell plays unconditionally. After 0.35/S the script checks the shared status `MoveActive` on the caster; if the move was cancelled the barrage never appears. The tell is cheap enough to show even on failed casts.
- **Duration from the server.** The barrage length is an argument; the client enables emitters, starts a shake of the same length and disables everything at D. Visuals and hits stay in lockstep without per-hit messages.
- **Sustained effect by `Enabled`, not by emits.** The barrage model is never passed to the emit helper; its emitters are simply switched on and off, so only `Rate` matters.
- **Volume emitters.** Rate-driven emitters on invisible parts sized to the hit area (4-stud cube for cuts, 20 x 15 floor patch for sparks, 23-stud box for specks).
- **Camera-distance gate** for full-screen effects (40 studs).
- Placement: both models pivoted once to the root; the barrage does not follow the caster (the move is assumed to root them, inferred).

Generic sustained barrage driver:

```lua
local function runBarrage(template: Model, at: CFrame, duration: number, isStillActive: () -> boolean)
	local barrage = template:Clone()
	barrage:PivotTo(at)
	barrage.Parent = workspace

	local emitters = {}
	for _, item in barrage:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Enabled = true
			table.insert(emitters, item)
		end
	end

	local elapsed = 0
	while elapsed < duration and isStillActive() do
		elapsed += task.wait(0.1)
	end

	local longestLife = 0
	for _, emitter in emitters do
		emitter.Enabled = false
		longestLife = math.max(longestLife, emitter.Lifetime.Max)
	end
	task.delay(longestLife, function()
		barrage:Destroy()
	end)
end
```

(Unlike the module, this stops early when the move ends and sizes the cleanup to the longest particle life instead of a fixed 3 s.)

## Why it works / what to steal

1. **Tell, gap, payoff:** a 25-particle, 1-17 stud glint with a hard 0.35 s shake, then the barrage exactly when that shake ends.
2. **Density from rate x short lifetime.** 200/s at 0.011-0.022 s life = 2-4 cuts visible, a fresh layout every frame. Strobing reads as speed.
3. **Black ink cuts at the same rate as the coloured cuts** for a constant impact-frame feel without screen effects.
4. **Spawn volume = hit volume.** Invisible parts sized to the area (4, 20 x 15, 23 studs) place particles without any script math.
5. **Negative LightEmission (-1 to -5) with brightness 125-200** keeps dense additive blues saturated.
6. **Complementary accent:** red ground sparks under blue cuts; one orange layer inside the blue glint.
7. **Server-supplied duration drives shake and emitters together.**
8. **Gate full-screen flashes by camera distance (40 studs).**

## Flaws / anti-patterns

- The barrage is only stopped at D, not when `MoveActive` ends; if the caster is interrupted mid-flurry the cuts keep going.
- Fixed 3 s debris on the barrage model cuts off any barrage longer than about 2.6 s.
- `EmitCount` and `EmitDuration` attributes on barrage emitters are dead data in this path.
- One glint emitter has `Rate` 7154 and attributes (`Position`, `SizeFade`, `TransparencyFade`) from another tool that nothing here reads.
- No distance cull for the particles themselves (only the flashes are gated); ~900 spawns per second for every barrage in view.
- The barrage ignores the caster's later movement; if the move allows walking, the cuts stay behind.

## Gaps

- Typical values of `Duration` are set by the server and not in the extract.
- The barrage's own sounds are not in this module.
