# ThrustFX

71 script lines, 122 instances: 63 emitters, 5 mesh Start/End models (10 mesh parts), 4 sounds, no lights. A
three-beat charged sword thrust whose beats scale with an animation speed parameter.

## 1. What the player sees
The swordsman crouches into a swirl of grey wind with a dust ring at the feet and a tall updraft column, the blade
flashes orange at full charge, then the character lunges forward with a burst of air rings and sprint streaks.
**Category:** dash (charged thrust).

Params: `{ Character, Speed }`. `Speed` is the animation playback multiplier; every wait is divided by it.

## 2. Timeline (Speed = 1)

| t (s) | Fires | Values |
|---|---|---|
| 0 | Wind-up rig pivoted to the root CFrame, emitted (also auto-fires its 5 mesh models) | 26 emitters (delays 0, 0.068, 0.076, 0.09, 0.2); destroyed at 4 s |
| 0 | Sound 6465230950 on the root (charge) | |
| 0 | Torso rig: each child of a template folder cloned onto the torso and emitted | swirls stream for 1 s (`EmitDuration` 1, start delay 0.15) and 0.4 s; destroyed at 3 s |
| 0-0.1 | Mesh "Wind" | streak becomes a disc, 0.1 s |
| 0-0.4 | Mesh "Impact" | 0.4 s |
| 0.15-0.55 | Mesh "Wind1" updraft column | 0.4 s, delayed 0.15 |
| 0-0.8 | Mesh "Wind3" ground ring | 0.8 s |
| 0-1.1 | Mesh "Wind4" swirl shell | 1.1 s |
| 1.084 | Guard: thrust status still on, else stop | |
| 1.084 | Blade glint rig parented to the weapon blade, emitted; sound 133279139203131 on the blade | orange #f6944a, life 0.07-0.1 s; destroyed at 2 s |
| 1.417 | Guard again | |
| 1.417 | Dispatcher `SprintEffect` State = true on the character | (never set back to false here) |
| 1.417 | Hit rig at the root CFrame, emitted | ~30 emitters; destroyed at 5 s |
| 1.417 | Shake | Intensity 25, 0.25 s, range 40 |
| 1.417 | Sounds: dash 96219424282816 at pitch 1.4, swing 3755634930 (roll-off max 200) | |

Wind-up 1.084 s (65 frames), glint-to-lunge 0.333 s (20 frames), visible to ~2.5 s.

## 3. Camera, screen, lighting
Only the lunge shakes: 25 for 0.25 s within 40 studs. The 1.1 s wind-up has no camera effect, which keeps the
release crisp. No lights: the orange glint is the only warm colour in a grey effect, and it is placed on the blade
1.4 studs from its origin, i.e. at the tip.

## 4. Mesh VFX
Positions are relative to the rig root (the character root at fire time); the ground is 2.5 studs below it.
Easing comes from the model attributes: part Cubic Out, SpecialMesh scale Sine Out, decal Cubic Out.

| Model | Mesh / texture | Start | End | Position | Rotation | Time | Why |
|---|---|---|---|---|---|---|---|
| Wind | SpecialMesh 8501563708, decal 111412742399906 (HDR x3.1) | part 9.9 x 2.8 x 2.8 (long thin streak) | 4.4 x 17 x 17 (wide disc) | 1.3 above root -> 0.9 below | yaw 120 degrees | 0.1 s | A horizontal streak flips into a 17-stud disc in 6 frames: the first thing seen is a "snap" of air. |
| Impact | SpecialMesh 8501563708, decal 91739474345530 (grey #b5b5b5) | scale 0.08 x 0.32 x 0.32 | 0.3 x 0.11 x 0.11 | +0.6 -> -1.1 | yaw 55 degrees | 0.4 s | Opposite of Wind: a disc that thins into a bar while dropping. Two inverse shapes together read as a compression. |
| Wind1 updraft | SpecialMesh 7722530552, decal 7639015692 (HDR x5.9) | 2.4 x 0.001 x 2.4 (flat disc on the ground) | 5 x 10.3 x 5 (column, mesh scale Y 30.8) | -2.4 -> -1.0 | yaw 175 degrees | 0.4 s after 0.15 delay | Grows from zero height straight up from the feet while spinning half a turn: air drawn up into the charge. Delayed so it starts after the snap. |
| Wind3 ground ring | SpecialMesh 7423457269, decal 18280512172 (HDR x3.9) | scale 0.16 x 2.56 x 0.16 | 2.28 x 3.81 x 2.28 | -3.8 -> -5.1 (sinks into the floor) | yaw 90 degrees | 0.8 s | 14x wider, 1.5x taller, sinking: a ground shock that settles. |
| Wind4 swirl shell | MeshId 70748882767267, decal 127104276637924 | scale 0.9 x 2.45 x 2.45 | 2.9 x 8.1 x 8.1 (3.2x) | +1.0 -> -1.1 | ~180 degree yaw and roll flip | 1.1 s | The slowest layer, matching the whole wind-up; it is the body of the charge. |

Pattern: five layers with durations 0.1 / 0.4 / 0.4 / 0.8 / 1.1 s, so something ends roughly every 0.25 s and the
wind-up keeps changing until the glint at 1.084.

## 5. Particle stack

Wind-up rig (26):
| Role | Textures | Count | Life | Size | Notes |
|---|---|---|---|---|---|
| Crescents | 12713735498, 17409991165, 11820076505, 10149702982, 10859315454, 84894639086412 | 1-2 each | 0.08-0.76 | 0 -> 7-15 | RotSpeed 57-488 both ways; mostly 80-81% transparent white, one dark #555555 at baked TimeScale 0.4 |
| Shock rings | 96507975999098, 120262619866741, 74406026456360, 126415992922420, 16892233716, 130169879143278 | 1-2 | 0.08-1.0 | 0 -> 6.5-20 | 70-95% transparent |
| Smoke wind | 123202167367389, 119144948088455 | 1-2 | 0.19-1.2 | 0 -> 9-14 | grey, Brightness 0.1-0.15 |
| Dark streak | 14680194852 | 1 | 0.1 | 4.3 -> 2.3 | black, speed 112, Squash to 3: a forward dart |
| Dark glow | 77024587778878 | 1 | 0.52 | 0 -> 9.3 | #222222, Brightness 55, 80% transparent |
| Ground dust | 120842767801956 (2x2), 129636738423942, 81237603568484 (2x2) | 2-3 | 0.2-2.0 | 0.3 -> 2.6-3.6 | gravity -44 on chips |
| Updraft | 78089592556228 | 1 | 0.16-0.41 | 0 -> 4.7 | acceleration +300 up with drag 110: shoots up ~3 studs and stops |
| Black-rim layer | 72711876614999 | 1 | 0.43-0.98 | 0 -> 12.5 | white -> black gradient, Brightness 15 |

Torso rig: two big perpendicular swirls (70860571966235 at 26 -> 1.9 studs streaming for 1 s; 14620496138 at
19.7 -> 4.6 streaming 0.4 s) with RotSpeed 230-744: inward-shrinking spirals around the body = gathering power
(compare CritStartupEffect in `_small_A.md`). Plus crescents 15426684133 (white -> black, RotSpeed 184-410) and
two wind layers.

Blade glint (4): three star sprites 130395220843022, 125086710725926, 96753220091910 and shine 15289905230, orange,
Brightness 7.5-15, life 0.07-0.1 s, RotSpeed 229-804, `LockedToPart`, ZOffset 2.

Lunge rig (~30): the same base recipe as the katana crit (wave rings 17604029439, 17771408658, 8214517543 at 85-98%
transparency and Brightness 1-10; dust 6741906057 pushed backward by acceleration -11; wind 10859315454; crescents
15380148205 up to 1.2 s) plus shock flipbooks 12923251942 / 12043778355 and 12 speed lines 7216853032 (Disc
shape, VelocityParallel, speed 25-100, Squash 4, life 0.07-0.12).

## 6. Beams, sound, scripting
No beams or trails (the sprint streaks come from the dispatcher's `SprintEffect`).

Sound plan: charge sound at 0 on the root, a bright "shine" on the blade at the glint, then two layered sounds on
the lunge (a dash whoosh raised to pitch 1.4 to make it snappier, plus a swing with a 200-stud audible range so
spectators hear the attack land).

Scripting:
- **Speed-scaled beats.** Both waits are divided by `Speed`; particle and mesh durations are not. A faster
  animation therefore shortens the wind-up gap but every layer keeps its authored look.
- **Status guard before each beat** (the thrust status), so a stunned or cancelled thrust drops the glint and lunge.
- **Torso rig from a folder of children**: each child is cloned and parented separately to the torso, so the
  template can hold any number of attachments without code changes.

```lua
--!strict
-- Wait a number of animation frames at the current playback speed.
local function waitFrames(frames: number, speed: number, fps: number?)
	task.wait(frames / (fps or 60) / math.max(speed, 0.01))
end
```

## 7. Why it works, flaws, rules
Works: anticipation is long (1.08 s) and busy, release is short (one frame of burst + 0.25 s shake). The orange
glint 0.33 s before the lunge is the "now" cue players learn to read.

Flaws:
1. `SprintEffect` is switched on but never off in this module (it relies on some other code to stop it).
2. The wind-up rig is placed once at the root and does not follow if the character moves during the 1.1 s charge.
3. The lunge rig spawns at the start position, not where the lunge ends.

Rules:
1. Wind-up layers with staggered durations (0.1 / 0.4 / 0.8 / 1.1 s) so the charge evolves.
2. Pair inverse mesh shapes (streak -> disc with disc -> bar) in the same beat for a compression read.
3. Updraft: a flat disc at the feet growing to a 10-stud column in 0.4 s with a half-turn of yaw.
4. One warm accent on the weapon 0.3 s before release; no other warm colour in the effect.
5. Divide beat waits by the animation speed; never divide VFX lifetimes.
6. No shake on charge; shake (25, 0.25 s) only on release.
