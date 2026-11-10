# RockCharm

**What the player sees.** The character's whole body takes on a translucent stone skin while 14 small rocks orbit the torso in two tilted, counter-rotating rings. When the buff ends the rocks shrink to nothing.

**Category:** aura / transform (sustained buff visual, fully procedural). Script 144 lines, 2 instances: the script and one rock MeshPart. No particles, no sound.

## Timeline

`D` = `duration` argument.

| t (s) | What fires | Values |
|---|---|---|
| 0 | 14 rocks cloned (two groups of 7), parented to the character, size 0, transparency 1 | each destroyed at D + 10 as a safety net |
| 0 -> 0.75 | Each rock tweens to a random size 0.4-0.6 studs per axis and transparency 0 | Linear, 0.75 s |
| 0 | Every visible body part and every accessory handle is cloned as a "coat" shell | Slate, colour RGB 103,91,74, scale x1.015, welded to its source |
| 0 -> 0.35 | Coat shells fade from transparency 1 to 0.35 | Linear, 0.35 s |
| every frame | Orbit update on RenderStepped | radius 2.2 studs, 2.5 rad/s, see below |
| every frame | Early exit check: if the character no longer has the `RockArmor` status, run the end sequence | buff removed early (dispel, death) |
| D | End sequence: disconnect the orbit, tween every rock and coat to size 0 | Linear 0.35 s, destroy at +0.35 |

Total: D + 0.35 s. Fade-in 0.75 s (rocks) / 0.35 s (coat), fade-out 0.35 s.

## Camera, screen and lighting

None. A sustained buff must not shake or tint the screen for its whole duration; the read is carried entirely by the silhouette change (coat) and constant motion (orbit).

## Mesh VFX

| Layer | Mesh / material | Colour | Size | Motion | Why |
|---|---|---|---|---|---|
| Orbit rocks x14 | mesh 5644846238 (rock chunk), Slate | RGB 103,91,74 | 0 -> random 0.4-0.6 per axis, independently per axis | orbit + tumble, below | per-axis random size gives 14 different lumps from one mesh; 0.5 studs is about a quarter of a limb width, big enough to see at 40 studs, small enough not to hide the character |
| Coat shells (one per visible part / accessory) | clone of the part itself, Slate | same brown | source x1.015 | welded, follows animation | 1.5% bigger is the smallest offset that avoids z-fighting with the body; transparency 0.35 lets clothing colour show through so the player still recognises their character |

**Orbit maths (why these numbers).**

- Two rings of 7. Rock `i` sits at phase `i/7 * 2pi`, so the 7 are evenly spaced 51.4 degrees apart.
- Ring A angle = phase + 2.5t. Ring B angle = phase - 2.5t + pi. Opposite directions with a half-turn offset: the rings never line up, and counter-rotation reads as "contained energy" rather than a simple spin.
- Position = root + (cos a * 2.2, height, sin a * 2.2). Radius 2.2 studs clears the arms (about 1.5 studs from centre) so rocks never clip the body in idle.
- Height: ring A = 0.2 + 0.5 * x-offset, ring B = 0.2 - 0.5 * x-offset. Tying height to the x coordinate tilts each ring by atan(0.5) = 26.6 degrees, in opposite senses. Two crossed tilted rings give a 3D "atom" silhouette from every camera angle; a flat ring would collapse to a line when viewed side-on.
- One revolution takes 2pi / 2.5 = 2.5 s: slow enough to track individual rocks, fast enough to always be visibly moving.
- Tumble: ring A rotates about X at 2 rad/s and Y at 2.6 rad/s, ring B about X at 2.4 and Z at 2. Unequal axis rates avoid a visible repeating spin.
- Uses the world position of the root only (not its rotation), so the rings stay level while the character turns or flips.

## Particle stack

None. The module is 100% procedural meshes. A dust puff on start and a crumble burst at the end would improve it (see Flaws).

## Beams / trails

None.

## Sound

None in this module (the server-side skill plays its own).

## Scripting technique

- **Body coat by cloning parts.** For each visible BasePart (transparency exactly 0) and each accessory handle: clone it, set material and colour, scale 1.015, parent to the character and weld to the source. MeshParts and parts holding a SpecialMesh get a WeldConstraint; plain blocks get a Weld. No Highlight is used: a real shell takes world lighting and material texture, which a Highlight cannot.
- **One list for cleanup.** Every created rock and shell goes into one array; the end function iterates it. The same function serves the timer and the early-exit path.
- **Closed-form orbit from a clock.** Positions come from the time value directly, not accumulated per frame, so frame drops never desync the two rings.
- **Double exit.** Timer at D, plus a per-frame status check, plus a D + 10 s destroy on each rock as a last resort.

```lua
-- Two counter-rotating tilted rings of anchored parts around a root.
local RADIUS, SPEED, TILT, LIFT = 2.2, 2.5, 0.5, 0.2

local function updateRings(root: BasePart, ringA: {BasePart}, ringB: {BasePart}, now: number)
	local n = #ringA
	for i = 1, n do
		local phase = i / n * math.pi * 2

		local a = phase + now * SPEED
		local ax, az = math.cos(a) * RADIUS, math.sin(a) * RADIUS
		ringA[i].CFrame = CFrame.new(root.Position + Vector3.new(ax, LIFT + ax * TILT, az))
			* CFrame.Angles(now * 2, now * 2.6, 0)

		local b = phase - now * SPEED + math.pi
		local bx, bz = math.cos(b) * RADIUS, math.sin(b) * RADIUS
		ringB[i].CFrame = CFrame.new(root.Position + Vector3.new(bx, LIFT - bx * TILT, bz))
			* CFrame.Angles(now * 2.4, 0, now * 2)
	end
end
```

## Why it works / what to steal

1. A sustained buff needs two reads: a silhouette/material change on the body (coat at 0.35 transparency) and a constant low-amplitude motion around it (orbit). No screen effects for anything that lasts longer than about 1 s.
2. Tilt orbit rings (here 26.6 degrees, opposite senses) and counter-rotate them; a flat single ring disappears edge-on.
3. Orbit radius = body half-width + about 0.7 studs (2.2 for a standard character).
4. Coat shell scale 1.015: enough to beat z-fighting, not enough to look inflated.
5. Fade-out (0.35 s) shorter than fade-in (0.75 s): buffs arrive with some ceremony and leave quickly so the state change is unambiguous.
6. Route timer expiry and early removal through one cleanup function.

## Flaws / anti-patterns

- If the early-exit branch runs, the delayed timer still calls the end function a second time: it disconnects an already-disconnected connection and re-tweens destroyed parts. Guard with a `finished` flag.
- When the character is removed, the frame callback only disconnects; the coat shells are never shrunk or destroyed (they die only because they are parented to the character). The rocks rely on the D + 10 s fallback.
- The frame callback runs the end function every frame once the status is missing until the disconnect takes effect on the next frame; harmless but sloppy.
- Coat is built once at Fire: parts that become visible later (a drawn weapon) are never coated, and parts with transparency other than exactly 0 are skipped.
- Shrinking welded coat shells to size 0 moves nothing for MeshParts with a SpecialMesh (the mesh scale is not tweened), so some shells pop instead of shrinking.
- No particles or sound on start or end; the 0.75 s linear grow-in has no accent. Add a 10-15 particle dust burst and a rock-crack sound at t=0 and at the end.
- Linear easing on everything; Quad or Back Out on the rock grow-in would read better.
