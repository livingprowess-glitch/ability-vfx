# FinalBreath: charge, vanish, 35-stud dash-cut with a lingering giant slash

## 1. What the player sees

The caster crouches inside curved red wind beams and a rising white tornado, flashes white under a Highlight while black speed lines pour off the torso, then vanishes and reappears up to 35 studs ahead in a tenth of a second. A dark-red screen flash, a desaturated contrast pop, four ground-dragging red trails, a corridor of slash flipbooks and one huge crescent beam that swings 90 degrees mark the cut; grey smoke settles for three seconds.

Category: **dash** ending in a **slash** (teleport dash-cut), with a short aura/charge phase in front.

## 2. Timeline

Args received: `Character`, `Speed` (animation speed `s`). Every sequential wait is `frames/60 / s`. A status flag (`MoveActive`) is checked after each wait; if it is gone the function returns and later beats never fire. Times below are for `s = 1`.

| t (s) | Frame | What fires | Values |
|---|---|---|---|
| 0 | 0 | `Start1` beams on | 11 curved beams around the root, enabled immediately; at +0.35 s widths tween to 0 over 0.25 s (Sine In); model removed at 3 s |
| 0.033 | 2 | `Start2` ground burst | 21 emitters: shock flats, spin winds, dust, rocks; two smoke emitters stay on for 0.5 s, one shock for 0.3 s |
| 0.066 | 4 | `Meshes1` + sound + shake | 10 mesh tweens (0.12-0.8 s); `CutStart` sound; shake Duration 0.4 / Intensity 40 / Range 50 |
| 0.199, 0.299 | 12 | Afterimage pair 1 | Two character fades 0.1 s apart, requested at root * (+10, 0, 0) and root * (-10, 0, 0); each fades to transparent over 0.25 s |
| 0.316 | 19 | Torso lines + Highlight | 7 emitters cloned onto Torso and emitted; re-emitted at +0.233 (0.549) and +0.267 more (0.816). Highlight added: fill tweens to HDR white (2,2,2), outline to (1.2,1.2,1.2) over 0.3 s |
| 0.333, 0.433 | 20 | Afterimage pair 2 | same as pair 1 |
| 0.433 | 26 | `TpEffect` | 3 emitters, black streaks at speed 54-137, on for 0.15 s |
| 0.616 | | Highlight settles | fill back to (1,1,1), outline to black over 0.3 s |
| **0.666** | 40 | **The cut** | Red screen flash if camera within 70 studs; `Meshes2` (9 mesh tweens); forward raycast 38.5 studs; `CutTrail` model tweened to the target over 0.25 s with trails and sparks on for 1 s; `CutFinish` sound; 4 afterimages 0.01 s apart at the start position; **root part CFrame tweened to the target over 0.1 s** |
| 0.716 | 43 | `DashModel` + `EndingSlash` + shake + contrast | Corridor model placed at the path midpoint facing the target: about 110 emitters (40 of them delayed 0.19 s), 6 beams enabled at +0.05 s and shrunk from +0.55 s over 0.25 s. Shake Duration 0.85 / Intensity 75 / Range 70 at the midpoint. Giant slash beams placed at the target, rotated -90 degrees over 0.5 s, fading over 0.5 s. Contrast flash if camera within 100 studs |
| 0.783 | 47 | `DashModelLate` | 20 emitters of smoke, embers and rocks along the corridor; two ember emitters stay on for 1 s |
| 1.366 | | Highlight fade | fill and outline transparency to 1 over 0.5 s (instance is removed at 1.666, 60% through the fade) |
| 1.666 | | Trails and sparks off | trail segments live up to 1 s more |
| about 4.2 | | Last smoke gone | longest lifetimes 3-3.5 s |
| 5.7-6.8 | | Cleanup | models removed 3-6 s after their spawn |

Total: 0.67 s wind-up, 0.1 s travel, about 0.6 s of slash linger, 3 s of smoke. About 1.4 s of action, 4.2 s visible.

Why this pacing:
- **0.67 s of anticipation for 0.1 s of motion.** The dash is too fast to see, so everything that tells the opponent "a dash is coming, in this direction" has to happen before it. The charge is the readable part; the cut is a still image that fades.
- **Effects are split across 3 frames at the cut** (frame 40 flash/trails/teleport, frame 43 corridor/shake/contrast, frame 47 smoke) rather than one. The eye gets flash, then shape, then residue, and the particle spike is spread out.
- The frame counts (2, 4, 12, 19, 20, 26, 40, 43, 47) are animation keyframes; dividing by `s` keeps VFX locked to a sped-up animation.

## 3. Camera, screen and lighting

| Effect | Numbers | When / why |
|---|---|---|
| Shake 1 | Duration 0.4, Intensity 40 (magnitude 2.0 after the x0.05 conversion; roughness 9, fade-in 0.02 s, position influence 0.55, rotation influence 0.18), Range 50 from the root | 0.066, with the tornado and first sound. A low rumble that says "charging", long enough to cover most of the wind-up |
| Shake 2 | Duration 0.85, Intensity 75 (magnitude 3.75), Range 70, centred on the **path midpoint** | 0.716. Nearly double intensity and double length. Centred mid-path so anyone standing along the 35-stud line is inside the 70-stud range |
| Screen flash | Full-screen frame, colour RGB (85, 0, 0) (dark blood red), target transparency 0.65 (35% opaque), fade in 0.1 s, hold 0.1 s, fade out 0.25 s. Only if camera is within 70 studs of the caster | 0.666, the frame the character moves. Dark red, not white: it lowers screen value so the bright red slash that appears 3 frames later has more contrast, and it hides the teleport pop. 35% keeps gameplay visible |
| Contrast flash | ColorCorrection: Brightness 0.1, Contrast 2, Saturation -1, tint RGB (163,163,163) over 0.1 s, reversed from 0.05 s, removed at 0.25 s. Only within 100 studs | 0.716, on the slash. A 3-frame near-monochrome pop is the classic impact frame. It overlaps the red flash's hold, so for a few frames the screen is dark, desaturated and high-contrast with a red crescent on it |
| Highlight | Starts fill white at 0.44 transparency, outline black at 0.44. 0.316: fill to HDR (2,2,2), outline to (1.2,1.2,1.2) over 0.3 s. 0.616: back to white fill / black outline over 0.3 s. 1.366: both transparencies to 1 over 0.5 s | White-out of the character during the charge peak, then a black outline that persists through the dash. The outline keeps a fast character readable against its own VFX; the white-out is the "power gathered" cue |

No lights, no FOV change, no blur. The distance gates (70 for the flash, 100 for the contrast pop, 50/70 for shakes) form tiers: far spectators get the 3D effect only.

## 4. Mesh VFX

Offsets are relative to each model's Root, which sits on the character's root part (forward is -Z, ground about Y = -3). All use the Start/End tween helper; most fade to transparent over their duration.

### `Meshes1`: charge (0.066)

| Layer | Mesh / texture | Start: offset, size | End: offset, size | Rotation | Duration, easing | Start transparency | Read and why |
|---|---|---|---|---|---|---|---|
| `Mesh3` rising funnel | mesh 119539621916735, Neon #989898, double-sided | (-1.5, -0.6, 0); 0.84 x 2.04 x 0.84 | (-0.8, +1.2, +0.2); 10.7 x 16.4 x 10.7 | yaw -32 -> -180 (148-degree spin) | 0.4 s, Cubic Out | 0.85 | Grows 13x in width and 8x in height from the hips: air being pulled up around the body. Grey Neon at 15% opacity gives volume without hiding the character |
| `Mesh4` second funnel | mesh 7183193418, Neon | (-1.6, +3.3, +1.0); 1.5 x 2.9 x 1.8 | (-0.7, +0.2, +0.2); 9.9 x 19.9 x 12.0 | yaw 90 -> 180 | 0.25 s, Cubic Out | 0.8 | Starts above the head and grows *down* to centre: opposite travel to `Mesh3`, faster. Two funnels moving through each other read as turbulence |
| Drop column | mesh 5671930987, Neon #a3a3a3, double-sided | (0, +8.2, +0.2); 5.7 x 5.2 x 5.2 | (-0.8, +1.8, +0.2); 14.6 x 15.3 x 15.3 | fixed (0, 90, 90) | 0.12 s, Cubic Out (mesh Cubic In) | 0.8 | Falls 6.4 studs onto the caster in 7 frames while tripling: energy slamming in from above. Fastest layer, it is the "hit" of the charge |
| Red decal cone | SpecialMesh 15400721273 with negative scale (inside-out), decal tex 13575244871 tinted #ff0000 | (-0.8, +9.2, +0.3); scale -3.4 | (-0.4, -0.8, +0.2); scale -4.3 | yaw 78 -> -43 (121 degrees) | 0.4 s, Cubic Out; mesh Sine Out | part invisible, decal 0 -> 1 | The only coloured mesh in the charge: a red textured shell descending 10 studs. Negative scale shows the texture from inside |
| Spin discs (`Model2`) | SpecialMesh 136867373491158, decal tex 13712011229; two tinted white x39 (HDR), two #55adff | four slabs 3.5 x 0.4-0.9 x 1.7 at Y -2.4, -0.4, +1.4, +3.5 | | yaws 62 to 118 apart | 0.12 s | decal 0 -> 1 | Thin HDR-white swirl slices stacked up the body, 7 frames. Reads as a vertical flicker. The model holds two parts named Start and two named End, so which pair tweens is ambiguous |
| `Shock` | SpecialMesh 8501563708, decal tex 9572542664 tinted white x3529 (extreme HDR) | (-0.5, -0.9, -0.3); 1.1 x 1 x 1 | (+1.0, -3.1, -0.1); 0.6 x 5.7 x 5.7 | yaw 180 -> 144 | 0.25 s, Cubic Out | decal starts at 0.95 | A disc that drops to the ground and grows 5.7x. Decal at 5% opacity with a huge HDR multiplier: a thin additive shimmer |
| `Swirl` tightening tornado | mesh 4936753590, white Neon | (+0.3, -0.4, +0.5); 15.8 x 4.8 x 11.8 | (-0.6, +3.2, +0.5); 5.3 x 12.1 x 4.0 | yaw -3 -> 103 | 0.8 s, Cubic Out | 0.8 | The one layer that *shrinks* in width (15.8 -> 5.3) while growing in height (4.8 -> 12.1) and rising 3.7 studs. Wide and flat to tall and narrow = gathering in. Longest duration, it carries the charge through to the vanish |
| `WindShock` x2 ground rings | mesh 4920625565, Neon #f8f8f8, double-sided | Y -3.3: 3.0 x 0.8 x 2.9; Y -3.7: 5.4 x 1.5 x 5.3 | 13.0 x 1.35 x 12.6; 24.0 x 2.0 x 23.3 | yaw +-50 degrees, opposite directions | 0.65 s, Cubic Out | 0.96 | Two concentric ground rings (13 and 24 studs) counter-rotating at 4% opacity. They set the footprint of the charge |
| `wind` squash | SpecialMesh 8501563708, decal tex 13580353396 white x10 | (-0.3, +0.3, +0.4); 6.8 x 6.2 x 6.3 | Y -1.5; 3.2 x 6.2 x 6.3 | fixed | 0.12 s | decal 0 -> 1 | A ball flattening downward in 7 frames: compression before release |

Ten layers, durations 0.12 / 0.12 / 0.12 / 0.25 / 0.25 / 0.4 / 0.4 / 0.65 / 0.65 / 0.8 s. Three snap layers give the first-frame punch, the long ones keep motion alive until the vanish at 0.43 s.

### `Meshes2`: release (0.666, placed at the start position before the root moves)

| Layer | Mesh / texture | Start: offset, size | End: offset, size | Duration, easing | Start transparency | Read and why |
|---|---|---|---|---|---|---|
| `Wind4` wake | SpecialMesh 70748882767267, decal tex 86131384216074 | (+0.9, -5.8, +2.9) (behind, below ground); 8.9 x 6.0 x 12.0 | (+2.9, -5.5, -13.5); 28.6 x 19.9 x 39.9 | 1.1 s, Cubic Out | decal 0 -> 1 | Travels 16.4 studs forward and grows 3.3x into a 40-stud long shell. The big slow volume that shows the corridor |
| `Wave` | SpecialMesh 15093843406, decal tex 140362134524123 grey | (+1.5, +3.4, -5.0); mesh scale 0.88 | same place; mesh scale 8.78 (10x) | 0.2 s, Cubic Out | decal 0 -> 1 | A 10x pop in 12 frames, 5 studs ahead and above: the sonic-boom puff at the launch point |
| `Ring` blow-back | mesh 5922911496, Neon #848484 | (+1.5, +0.4, -1.3); 3.8 x 2.8 x 4.1 | (+1.3, +0.2, +2.3) (**behind**); 25.7 x 12.7 x 25.7 | 0.4 s, Cubic Out | 0.7 by one attribute, 0 by the other | 6.8x ring that moves 3.6 studs backward and tilts 40 degrees. Things going backward while the character goes forward is what sells launch force |
| `Shockwave` lance | mesh 14656986640, white Neon, double-sided | (+2.5, +3.1, -2.5); 17.3 x 0.7 x 0.7 | (+2.5, +3.2, -18.2); 4.5 x 16.1 x 16.1 | 0.15 s, Cubic Out | 0.6 | A 17-stud needle that shoots 15.6 studs forward and flips into a 16-stud disc, pitching 45 degrees, in 9 frames. Needle-to-disc is the same idea as a speed line hitting a wall |
| `yo4` mid-path ring | SpecialMesh 79805169658691, decal tex 72971395373637 white x27 | (-0.3, +0.2, -15.8); 13.4 x 3.0 x 3.0 | (-0.3, +0.1, -21.3); 5.8 x 18.7 x 18.7 | 0.4 s, Quint Out | decal 0 -> 1 | Same needle-to-disc move, placed 16-21 studs down the path. Quint Out makes it snap harder than the Cubic layers |
| `ehe5` arrival burst | mesh 78165263765331, Neon #fafafa | (+0.4, +0.9, -32.2); 2.3 x 1.6 x 2.2 | (+0.4, +0.9, -30.9); 26.8 x 5.9 x 26.5 | 0.76 s, Sine Out | 0 (opaque) | The only fully opaque mesh, 31-32 studs ahead: where the caster lands. Grows 12x and rolls about 90 degrees. Opaque because it marks the end point, the single most important position for the opponent |
| `WindL` / `WindR` wings | meshes 5697180531 / 5697180112 (mirrored pair), Neon | (-3.5, +0.2, -2.8) / (+4.4, +0.6, -3.2); 8.2 x 4.3 x 1.3 | (-7.2, +1.3, +4.6) / (+7.1, +2.0, +5.1); 20.2 x 7.1 x 1.3 | 0.3 s, Exponential Out; EmitDelay 0.1 | 0.87 | Two blades that sweep 7.5 studs backward and 3-4 outward, pitched +-14 degrees: the V-shaped wake. Delayed 0.1 s so they follow the lance |

Position logic: the nine layers are laid out along the dash line at Z = +5 (behind), 0, -5, -18, -21, -31 studs. The model is one static layout authored for the full 35-stud dash. When the raycast shortens the dash, these meshes still extend the full distance (see flaws).

## 5. Particle stack

### `Start2` charge ground burst (0.033) - 21 emitters

| Role | Texture | EmitCount | Lifetime | Speed / drag / accel | Size | Colour / light | Why |
|---|---|---|---|---|---|---|---|
| Red spin slashes ("4") | tex 14049001942 | 4 | 0.1-0.4 | 0.8-20, drag 4 | 0 -> 11.3 | #ff2121, Brightness 45, LE -2, RotSpeed 300-800, VelocityPerpendicular | Negative LE with high Brightness: saturated red with dark edges. First hint of the ability's colour |
| Spin winds (`spin1`, `spin3`) | tex 15269685466, 84601827512572 | 6 each | 0.22-0.83 | about 0 | 12.5 -> 1.8 (**shrinking**) | white/grey, LE 1, Brightness 0.1, RotSpeed 139-625 | Size 12 -> 2 while spinning: air drawn inward, matching the tightening tornado mesh |
| Shock flats | tex 120678672944827, 134467956749421 | 1-3 | 0.04-0.55 | about 0 | 0 -> 13-15 | grey ramp; one is green #33d977 | 2-7 frame rings. The green one is a leftover |
| Wave / flipbook winds | tex 94277320864505, 110382955168011 (4x4) | 2 | 0.14-1.0 | 0-0.7 | 0 -> 7.5-16.4 | grey #464646, LE 1 | |
| Dust smoke | tex 132824412466043, 90981970439968, 129422473616099, 116344752679792 | 1-10; two run 0.5 s | 0.22-1.39 | 12-55, drag 3.6-5.4, accel Y -4 to -27 | 1.0 -> 2.9 | #7a7b7c, LE 0.2, Brightness 2 | Kicked out and pulled down |
| Rocks (`crouchrocks`) | tex 18281363104 | 10 + 10 | 0.11-0.56 | 23-92, drag 7-14, accel Y -41 and -165 | 0.17 -> 0 | #707070, Brightness 15 | Two gravity values so debris does not fall in one sheet |
| Red burst at chest | tex 72419239106833 (4x4) | 7 | 0.1-0.25 | 0 | 10.2 constant | #ff2e2e -> black, LE -1 | |

### `TorsoEmit` (0.316, again at 0.549 and 0.816) - 7 emitters, all black or dark

| Emitter | Texture | EmitCount | Lifetime | Speed / drag | Size | Notes |
|---|---|---|---|---|---|---|
| `speed` | tex 15312735144 | 15 | 0.07-0.1 | 0 | 2, Squash 0 -> 3.8 | black, ZOffset 0.4 |
| "2" / "4" streaks | tex 12262387727 | 2 / 4 | 0.01-0.3 | 0-22, drag 13 | peak 5.1-11.4 at 5% of life | black, LE 0.6-0.75, FacingCameraWorldUp, LockedToPart |
| "9" spin | tex 8642185170 | 3 | 0.1-0.5 | 0 | 0 -> 10 | RotSpeed 150-500 |
| "1" flare | tex 11037778608 | 1 | 0.1 | 0 | 4.5 -> 6.8 -> 0 | #282828 |
| "22" flipbook | tex 127634172527554 (4x4) | 4, repeated twice 0.06 s apart | 0.05-0.2 | 0-23, drag 20, accel Y +438 | peak 3.3 | ZOffset 3 |
| "13" needles | tex 13958905094 | 17 | 0.04-0.3 | -45 to +45, drag 13 | 0.25 -> 0.16, Squash -1 -> 5 | LE -0.5, VelocityParallel |

Why black: the character is whited-out by the Highlight at this moment. Black ink lines on a white figure is maximum value contrast with zero colour, which holds the red back for the cut.

### `TpEffect` (0.433) - 3 emitters

Black streak textures (tex 117674257773472, 137852104835121), 2 per burst running 0.15 s, speed 54-137 with drag 14-25, lifetime 0.06-0.15, size peak 9-10 at 8% of life. Emitted Front and Left from a part pitched -58 degrees: ink slashes flying off as the body vanishes.

### `DashModel` (0.716) - about 110 emitters in a 60-stud corridor

Emit-delay groups: 0 (most), 0.05, 0.12, 0.18, **0.19 (the whole 29-emitter `Slash1` group)**, 0.22, 0.3, 0.4. The delayed slash group is the "cut lands after the blade passes" beat.

| Role | Textures (sample) | EmitCount | Lifetime | Speed / drag | Size | Colour / light | Why |
|---|---|---|---|---|---|---|---|
| Slash flipbooks x15 (3 sets of 5) | tex 124528317992705, 77965205489008, 125392484648382, 15730883980, 101469925472369 (4x4) | 2-5 | **0.03-0.08** | 0 | 0 -> 10.6-14.2 -> 0 | #c32727 / #ff8585, Brightness 5-15, RotSpeed -6,000 to -15,000 deg/s | 2-5 frame slashes spinning up to 40 rev/s: a different random angle every frame. Three sets at 0, 0.12 and 0.19 s give three flurries along the path |
| Launch shards | tex 9712167340, 12358251370 | 1 | 0.05-0.07 | **1,183-1,577**, drag 24 | 0 -> 27.3 | grey / #ff1414 Brightness 45 | A 27-stud sprite crossing the corridor in 3-4 frames. This is the visible "dash" since the character itself teleports |
| Path shards | tex 18236638593, 83181463922959, 117933917076380 | 1-2 | 0.15-0.24 | 128-369, drag 5-11 | peak 6.9-12.5 at 20%, Squash 3 | black, or #912121 Brightness 45 | Delayed 0.19 s |
| Speed streaks | tex 10176110062, 17420819512, 17613665673 | 3-15 | 0.07-0.34 | 40-319, drag 11-15 | 9.7-12.5 -> 0 | #ff3838, LE -2 to 1, Brightness 5-35 | |
| Black ink lines | tex 14648623863, 13987281640, 15486273563 | 3 each | 0.06-0.12 | 204-409, drag 30 | 1.1-3.7 | black, ZOffset 3 | Black over red for a graphic look |
| Ground cracks and scars | tex 126430540393686, 136848122229016 (4x4), 10448143529, 89406666230084, 88964303720165 | 1 | 0.14-0.4 for flashes; **1.2 and 3-3.5 for scars** | 0 | 10.2-23.2 constant | #ff2323 -> #320707 -> black; scars neutral | VelocityPerpendicular facing down. The scars are the only thing left after 2 s: the ground remembers the cut |
| Impact cores at 3 points | tex 10571800328, 14121731676, 71839642569214, 75944343338612, 92648906578804, 77024587778878 | 1-3 | 0.05-0.2 | about 0 | 13.6-18.6 constant or 0 -> 16-24 | white -> red, Brightness 15-55; one LE -15 | Flagged `CORE` |
| Long-life flares (`bah`) | tex 10150837168 | 3, running 0.25-0.35 s | 0.49-1.73 | 0.1 | 10.7-18.6 -> 0, Squash -2 -> 15 | #ff3434, **Brightness 99**, LE 1 | Tall thin glints that stretch as they die: the gleam along the cut line |
| Arrival fan (`blackOutline` x3, cone) | tex 123244458700694, 79483910221275, 137668069655674, 13975873083 | 1 each; 15 | 0.12-0.14; 0.4-0.8 | 402-447, drag 5; 53-148 with accel Z -179 | 9-11.3 | orange/red, Brightness 25, ZOffset -1 | Drawn behind everything else to rim the arrival burst |
| Sparks and embers | tex 98201476871177, 10213978205, 113188059286421, 122963060240299 | 4-15 | 0.27-2.4 | 18-237, drag 3-7; one accel Y -150 | 0.15-1.8 | #ff1515-#ff4141, Brightness 7-50 | |
| Ground dust | tex 100638401704658, 76391319429758, 72939281433366, 105144298416020, 123977870792698 | 1-12 | 0.31-3.0 | 9-195, drag 2-8 | 0 -> 3.3-8.8 | grey #7c7c7c-#cccccc, LE 0.1-0.4; some carry ground-colour attributes | |
| Wind shock flats | tex 15811890822, 132520323071403, 84385680611076, 85524610490829, 134323380005873 | 1-2 | 0.09-0.5 | -116 to 19 | 0 -> 12.5-26.6 | white/grey | |

### `DashModelLate` (0.783) - 20 emitters over a 21 x 44 stud floor part

| Role | Textures (sample) | EmitCount | Lifetime | Speed / drag / accel | Size | Colour / light |
|---|---|---|---|---|---|---|
| Rolling smoke x8 | tex 101885835391776, 108461569595357, 95636161015924, 119610264801902, 74240793633603, 104791386117109 | 3-12 | 0.2-3.4, TimeScale 0.35-0.8 | 9-124, drag 1.2-5, accel Y -4 to -99 | 0 -> 8.3-19 | #969696, Brightness 0.5, LE 0-0.3; ground-colour attributes |
| Embers (`Color` x2) | tex 10213978205 | 6, running 1 s | 0.71-2.4 | 31-130, drag 2.8-5.6 | 0.8-2.8 -> 0 | one #fe2626, **one #42ccfe (cyan)**, Brightness 10, ZOffset 5 |
| Impact flash | tex 15434990762 (4x4), 82623418759453 | 1-2 | 0.03-0.1 | 0-27 | 39.4 -> 18; 0 -> 24.5 | #ff421c, Brightness 25 |
| Sparks | tex 86089857645106, 81196899901731, 95747341673881, 17652972401 | 4-56 | 0.1-0.8 | 5-167, accel Y -25 to -35 | 0.4-3.8 (one flipbook to 25) | #ff4c2c, Brightness 25-65 |
| Rocks | tex 15319203300 (2x2) | 3 | 1-2 | 18-103, accel Y -44 | peak 0.87 | #eeeeee |

Emitting smoke from a 21 x 44 stud part instead of a point fills the corridor evenly with 60-odd particles.

### `CutTrail` sparks (0.666-1.666, on the two lower trail carriers)

Per carrier: 3 smoke emitters (tex 93524601510364, 81257121138315; rate-driven for 1 s, lifetime 0.4-1.1, speed 25-39 backward, size 0 -> 10.8, LE -0.2) and 6 spark emitters (tex 13261053113, 127186152406798, 86908100590678, 18446116513, 16879806460, 92483239339858; lifetime 0.03-1.43, speed up to 120, accel Y -27 to -56, size 0.95-4.5, #ff2f0a at Brightness 15-155). Because the carriers are moving at 140 studs/s these read as a continuous grinding spark line on the ground.

## 6. Beams, trails, sound, scripting

### Beams

| Set | Count | Texture | Width | Colour / light | Shape | Life |
|---|---|---|---|---|---|---|
| `Start1` red arcs | 4 | tex 91578241031024, TextureLength 0.4, TextureSpeed 5 | 1.1 -> 5.5 | #791212, Brightness 20 | CurveSize +-2.2, 100 segments, about 10 studs long, wrapping the body | on at 0, widths to 0 from 0.35 to 0.6 |
| `Start1` wind arcs | 4 | tex 18457979975, TextureLength 0.88, TextureSpeed -4 | 7.0 -> 9.1 | white, Brightness 45, LE 1, transparency floor 0.57 | holder rolled 40 degrees so they cross the red arcs | same |
| `Start1` circular | 4 (up/left/right/bottom) | tex 17121172366, TextureLength 0.1, TextureSpeed -4 | 11.7 | #ff2929, Brightness 8, LE 0.3; bottom one #78110c -> black | four quarter arcs at radius 3.4 forming a ring, CurveSize +-5 | same |
| `DashModel` corridor walls (`Beam87`) | 4 | tex 117494970359197, TextureLength 0.3, TextureSpeed 2.75 | 35 -> 2.9 | white with black ends, LE 1, Brightness 1.5, transparency floor 0.73 | 4 beams converging forward from a tilted 20.8-stud square | on at 0.766, shrink 1.266-1.516 |
| `DashModel` red wings (`mml2/3`) | 2 | tex 73040642217732, TextureLength 2, TextureSpeed 12 | 0 -> 21 | #ff1c1c -> #c43c3c -> #241414 -> near black, Brightness 25 | CurveSize +-25 mirrored | same |
| `EndingSlash` outer | 2 (flat + FaceCamera) | tex 12991508490, static | 15.2 -> 11.4 and 7.6 | #e52f2f | CurveSize +19.7 / -19.7: an S-bent crescent about 27 studs tip to tip | transparency 0.25 -> 1 over 0.5 s; widths to 0 from +0.25 to +0.75 |
| `EndingSlash` inner | 2 (flat + FaceCamera) | tex 13292221548, TextureLength 0.5 | 22.8 -> 0 | #e52f2f, Brightness 5, LE 1 | same curve | same |
| `EndingSlash` flying | 3 | tex 15433292101, 15433306817 (black backing), 15433507852; Static mode, length 51-101 | 20-25 -> 7-15 | #ff2c30 -> #b90003; backing black | straight, 27 studs | same |

Three techniques worth copying:
- **Every slash beam exists twice, once flat and once FaceCamera.** The flat one has a true 3D orientation, the camera-facing one guarantees it is never edge-on.
- **Black backing beam** (25 wide behind a 20-wide red one) gives the red a dark outline without a shader.
- **Animated slash from a static beam:** the beams are welded to a root that is rotated -90 degrees about Y over 0.5 s while transparency goes 0.25 -> 1 and width goes to 0 from the halfway point. A sweep, a fade and a thinning, all on one object.

Why the charge beams start shrinking at 0.35 s: the vanish is at 0.43 s, and a 0.25 s Sine In shrink (slow start, fast end) means they are still mostly there at the vanish and gone by 0.6 s, just before the cut. The charge visibly "runs out" into the release.

### Trails (`CutTrail`)

Four carrier parts welded to a root at (+-12.7, +2.1, -4.9) and (+11.6 / -9.9, -2.2, +5.1): two high and wide, two low and slightly behind. Each has two trails:

| Trail | Texture | Lifetime | Colour | Brightness | Transparency |
|---|---|---|---|---|---|
| `StartTrail` | tex 76407737801198, TextureLength 0.5 | 0.8 | #705dff -> #8453de -> #ca1622 -> #f80c14 -> #ff0606 | 25 (right side) / 15 (left side) | 0.95 -> 1 |
| `Tip Trail` | tex 90330486585840, TextureLength 1 | 1.0 | same | same | 0.82 -> 1 |

The root is tweened from the start CFrame to the target over 0.25 s (default Quad Out), so four ribbons 25 studs apart streak the full distance behind the character, who arrives in 0.1 s. Trails are enabled for 1 s. The purple-to-red ramp puts the cool colour at the newest end, a hot-to-cold read reversed: newest is the unusual colour, the settled trail is the ability's red. Different brightness left and right (15 versus 25) breaks the symmetry.

Why the trail root takes 0.25 s when the character takes 0.1 s: the trails visibly *chase* the character and arrive late. That 0.15 s lag is the afterimage.

### Sound

| Sound | id | Settings | When |
|---|---|---|---|
| `CutStart` | 109710697070490 | PlaybackSpeed 1.25, Volume 3 | 0.066, on the root |
| `CutFinish` | 105757279280557 | Volume 2 | 0.666, on the root (it travels with the caster) |
| `CutDuring` | 118076537539923 | Volume 1.8 | not played by this module |

Two sounds for the whole move, one per phase. Volume 3 on the start is loud for this codebase (most are 1): the cue is a warning to opponents.

### Scripting technique

1. **Guarded linear script.** After every wait: is the move still active? If not, return. Nothing already spawned is removed; it expires on its own timers. Cheap and safe for short bursts.
2. **Dash target by raycast.** Ray from the root, forward, 38.5 studs (35 + 10% margin), excluding characters and the effects folder. On a hit the target becomes hit position + surface normal x 2.8 (half a character depth off the wall), keeping the original facing. No hit: 35 studs straight ahead.
3. **Client-side root tween.** The root part's CFrame is tweened to the target over 0.1 s on every client that runs the effect.
4. **Midpoint placement.** The corridor model is authored 60 studs long and centred, then placed at `start:Lerp(target, 0.5)` looking at the target.
5. **Afterimages.** A helper clones the character, strips scripts/emitters/sounds/decals/joints, anchors every part, and tweens all transparencies to 1 over 0.25 s. Called 2+2 times during the charge and 4 times in 0.03 s at the start position on the cut.
6. **Beam transparency tween** via a NumberValue tweened 0.25 -> 1 and copied into `Beam.Transparency` each render step, because a NumberSequence cannot be tweened directly.
7. **Emitter windows by attribute:** bursts use `EmitCount`, short streams use `EmitDuration` (0.1-1 s) and late ones `EmitDelay` (0.05-0.4 s), all read by the shared emit helper. Trails and trail sparks are toggled by the script for 1 s.

Fresh generic sketch of the wall-safe dash target and midpoint corridor:

```lua
local DASH_LENGTH = 35
local WALL_GAP = 2.8

local function resolveDashTarget(from: CFrame, params: RaycastParams): CFrame
	local hit = workspace:Raycast(from.Position, from.LookVector * DASH_LENGTH * 1.1, params)
	if hit then
		-- stop short of the wall, keep the original facing
		return from.Rotation + (hit.Position + hit.Normal * WALL_GAP)
	end
	return from * CFrame.new(0, 0, -DASH_LENGTH)
end

local function placeCorridor(template: Model, from: CFrame, target: CFrame): Model
	local corridor = template:Clone()
	local mid = from.Position:Lerp(target.Position, 0.5)
	corridor:PivotTo(CFrame.lookAt(mid, target.Position))
	-- scale to the real distance so a wall-shortened dash does not overshoot
	corridor:ScaleTo((target.Position - from.Position).Magnitude / DASH_LENGTH)
	corridor.Parent = workspace.Debris
	return corridor
end
```

And the beam fade, without a per-frame connection per beam:

```lua
local TweenService = game:GetService("TweenService")

local function fadeBeam(beam: Beam, from: number, to: number, seconds: number)
	local driver = Instance.new("NumberValue")
	driver.Value = from
	driver.Changed:Connect(function(alpha)
		beam.Transparency = NumberSequence.new(alpha)
	end)
	local tween = TweenService:Create(driver, TweenInfo.new(seconds), { Value = to })
	tween.Completed:Once(function() driver:Destroy() end)
	tween:Play()
end
```

## 7. Why it works, what to steal

1. **Spend the time before the hit.** 0.67 s charge, 0.1 s travel. Anything faster than about 0.15 s cannot be read, so make the wind-up carry direction and intent and make the result a still shape that fades over 0.5-1 s.
2. **Gather in, then throw out.** Charge layers shrink or converge (tornado 15.8 -> 5.3 wide, spin winds 12.5 -> 1.8, column dropping 6.4 studs); release layers all expand or travel forward. Opposite motion marks the phase change.
3. **Withhold the signature colour.** Charge is grey and white with small red accents; torso lines are black; full red only arrives at the cut.
4. **Black on white for the peak.** Highlight fill to HDR white (2,2,2) for 0.3 s with black particle lines over it.
5. **Darken before you brighten.** A 35% dark-red screen flash on the teleport frame, then the bright slash 3 frames later, then a 0.15 s desaturated contrast pop.
6. **Split the impact over 3 beats 3-4 frames apart:** flash and trails, then corridor and shake, then smoke.
7. **Delay the cut itself.** The main slash group has EmitDelay 0.19 s: the blade passes, then the cut appears.
8. **Represent the dash with something else.** Sprites at speed 1,200-1,600 with drag 24 and 0.05-0.07 s life, plus four trails that take 0.25 s to cover what the character covered in 0.1 s.
9. **Sub-0.1 s slash flipbooks with extreme RotSpeed** (6,000-15,000 deg/s) for a flurry where every frame is a different angle.
10. **Double every hero beam** (flat + FaceCamera) and add a wider black backing beam.
11. **Sweep a static slash:** rotate its root 90 degrees over 0.5 s while fading 0.25 -> 1 and thinning from the halfway mark.
12. **Things that move backward sell forward force:** blow-back ring (3.6 studs back), V wings (7.5 back, 3-4 out).
13. **Mark the landing point with the most opaque element** (the only mesh at start transparency 0).
14. **Scale shake with the beat:** 40 for 0.4 s at range 50 on charge, 75 for 0.85 s at range 70 on the cut, centred mid-path.
15. **Distance-gate screen effects in tiers:** flash 70, contrast 100, shake 50-70.
16. **Leave something behind:** ground scars at 3-3.5 s lifetime and smoke to about 3.4 s after a 1.4 s move.
17. **Mesh opacity budget:** 4% for 13-24 stud ground rings, 15-20% for body funnels, 40% for the fast lance, 100% for one landmark.
18. **Emit area smoke from a floor-sized part** (21 x 44 studs) rather than many attachments.

### Flaws and anti-patterns

- **Corridor does not respect the raycast.** When a wall shortens the dash, the target moves but `Meshes2`, the 60-stud corridor model and its beams are still full length, so they pass through the wall. Scale the corridor by actual distance / 35.
- **Afterimage offsets appear not to apply.** The fade helper looks up the clone's root under a name with different capitalisation from the standard part name, so as extracted the offset CFrame (the +-10 stud placements) is never used and the clones fade in place `(as extracted; could be a decompile artefact)`.
- **Client tween of the root part** on every observer fights server replication; it is only right for the owning client. Drive the move from the owner and let others interpolate.
- **Highlight is destroyed 0.3 s into a 0.5 s fade** (lifetime 1.35 s, fade starts 1.05 s after creation), so it pops off at about 40% transparency remaining. Tween durations are also not divided by `Speed` while the delays are, so at high speed they overlap.
- **Fixed tween and trail durations ignore `Speed`** (0.35 s beam hold, 0.25 s trail travel, 0.1 s root tween): at `s = 2` the charge beams outlive the charge.
- **Beam fade uses a per-beam RenderStepped connection** plus a NumberValue parented to ReplicatedStorage; 9 beams = 9 connections for 0.5 s. A `Changed` handler on the value does the same with none.
- **Leftover colours:** one green shock flat (#33d977), one cyan ember emitter (#42ccfe), blue-tinted spin decals (#55adff), and attributes named for another game mechanic. They are small but visible in a red move.
- **`Model2` has duplicate Start/End names**, so the helper's choice of pair is undefined.
- **Emitter count:** about 190 emitters and 19 mesh tweens for one cast; `Slash1` alone is 29. Acceptable for an ultimate-tier move with range gates, too heavy for a spammable one.
- Unused `CutDuring` sound and unused RunService/Random references.

Reference quality: 9/10 for staging, layering and beam/trail craft; the best example in this group of anticipation-to-release structure. Lose a point for the wall overshoot and replication shortcut.

## Gaps

- Whether the mesh helper honours `EmitDelay` on a mesh model (the wings carry 0.1) is not covered by the verified helper notes; the delay is reported as authored.
- `Ring` carries conflicting start-transparency attributes (0 and 0.7); which one the helper reads decides whether it starts opaque.
- Beam children of class RayValue named `Transparency` carry `Duration`/`EmitDelay` attributes (0.2 s in, then 0.2-0.6 s out at +0.2). They look like data for an editor plugin's beam animation; this module does not read them and drives the beams with its own tweens.
- The helper's handling of beam `EmitDuration` attributes (0.18-0.3 s on several beams) was not verified; the script enables beams itself.
- The animation is not in the extract; keyframe sync is inferred from the 1/60 s wait values.
