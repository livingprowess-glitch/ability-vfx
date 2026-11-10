# SpecialSever

**What the player sees.** A finisher dismemberment: one arm is cut with a white-to-red slash flash and flies off as a tumbling physical limb, the other arm follows 0.15 s later, then the head 0.4 s after that, each stump left spraying. Category: **hit-react / execution**. 142 lines, 10 instances, 5 emitters, 3 slice sounds. R6 rig.

Args: `model` (victim), `specialized` (`"head"` = head only; absent = full sequence).

## Timeline (full sequence)

| t (s) | What fires | Values |
|---|---|---|
| 0 | First arm (random side): cut attachment on the torso at the shoulder, slice sound, burst 1 of 3 | offset (+/-1, 0.2, 0); snd 71671315730108 (right) or 128507817883697 (left), Volume 0.6 |
| 0.1, 0.2 | Bursts 2 and 3 of the same 8 particles | |
| 0.15 | Second arm starts the same 0.3 s routine | |
| 0.3 | First arm: stump bleed attachment added; limb clone launched | impulse X,Z +/-25, Y 35-50 (times mass); angular impulse +/-90 per axis |
| 0.45 | Second arm limb launched | |
| 0.55 | Head: cut at (0, 1, 0), streak rotation forced to -10..10 degrees, snd 108098758429912 | |
| 0.85 | Neck joints destroyed: head drops by physics; neck bleed added | |
| +3.0 after each | Stump emitters disabled (attachment removed at 5 s) | |
| +7.0 after each | Flying limb fades | transparency 0 -> 1 over 2 s, Linear |
| +9.0 | Limb clone destroyed | |

Core beat: three cuts in 0.55 s (gaps 0.15 then 0.4). Total about 10 s including debris.

## Why the rhythm

Gaps of 0.15 s and 0.4 s make a "one-two ... three" cadence: the arms read as a single flurry and the head gets its own beat. Within each cut, the flash is fired three times 0.1 s apart instead of once. Each burst is only 8 particles of 0.05-0.25 s life, so three bursts make a 0.3 s strobing slash that still looks crisp, where a single emitter with longer lifetimes would smear. The limb only separates after the third burst (0.3 s), so the flash hides the swap from attached limb to physics clone.

## Particle stack (CutAttachment, per burst)

| Role | Emitter | Texture | Count | Lifetime (s) | Size | Colour / light | Why |
|---|---|---|---|---|---|---|---|
| Cut streak | Cut | 7994629137 (line) | 1 | 0.25 | 0 -> 4.6 @8% -> 9.4 @56% -> 8.1 | white -> red @51% -> dark red; Brightness 15 | Squash 0 -> -1.5 in the second half: the line thins to a hair as it reddens. Rotation 85-95 (vertical, down the shoulder); the head overrides to -10..10 (horizontal, across the neck). |
| Slash arcs | Slash1, Slashes1 | 111372328934818, 13780268621 (4x4 one-shot) | 2 + 2 | 0.15, 0.05-0.12 | 0 -> 10, 5 -> 10 | white -> red; Brightness 5 / 15; rot speed 588 / -184 deg/s | Perpendicular to velocity and counter-rotating, so two crescents sweep in opposite directions through the limb. |
| Pressure wind | winddd, wind | 18914193507, 94660750010418 | 2 + 1 | 0.24-0.6, 0.17-0.79 | 7.8 -> 12.5, 4.1 -> 12.4 | white, 0.93 / 0.37 start transparency | Large (12 stud) and faint: gives the cut a shock without hiding the gore. |

Colour logic: every layer starts white and ends red. The white frame is the blade, the red is the result; the viewer gets "steel, then blood" in 0.15 s without a separate blood emitter in the flash.

Stump bleed attachments come from the shared assets folder (arm and head variants), run for 3 s, then are disabled and removed at 5 s.

## Scripting technique

- **Limb as a stripped clone.** The whole character is cloned (Archivable toggled on and back off), scripts, accessories, tools, folders and every part except the target limb are deleted, physics tags are removed, and the survivor is unanchored, made collidable, placed at the real limb's CFrame and thrown with a mass-scaled impulse. The real limb is made transparent and its decals removed. Cloning the character rather than the part keeps clothing and body colours on the limb.
- **Head uses real joints**: instead of cloning, the neck Motor6D (and its ragdoll socket) is destroyed so the actual head falls.
- **Mass-scaled impulses** (`impulse * GetMass()`) give the same launch speed (35-50 studs/s up) for any limb size.

```luau
local function launchPiece(piece: BasePart, rng: Random)
	piece.Anchored = false
	piece.CanCollide = true
	local mass = piece.AssemblyMass
	piece:ApplyImpulse(Vector3.new(rng:NextNumber(-25, 25), rng:NextNumber(35, 50), rng:NextNumber(-25, 25)) * mass)
	piece:ApplyAngularImpulse(Vector3.new(rng:NextNumber(-90, 90), rng:NextNumber(-90, 90), rng:NextNumber(-90, 90)))
end
```

## What to steal

1. Repeat a short flash 3 times at 0.1 s instead of lengthening it.
2. Swap real geometry for a physics piece on the last flash frame.
3. Multi-hit cadence: short gap for paired hits (0.15 s), long gap (0.4 s) before the final one.
4. White -> saturated colour gradient inside a 0.15-0.25 s life.
5. Orient the streak to the cut plane per target (vertical for a shoulder, horizontal for a neck).
6. Debris pieces: hold 7 s, fade 2 s linear.

**Flaws.** Cloning a full character per limb is expensive (two full clones in 0.15 s); cloning only the limb and its clothing would do. The angular impulse is not mass-scaled, so spin varies by limb. No distance gate. Stump position is hard-coded for an R6 torso.
