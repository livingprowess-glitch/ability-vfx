# KidoIncantation

**What the player sees.** As a caster chants a spell, each line of the incantation appears as italic white text stacked beside their body, with a soft dark glow behind it and a small bar that flashes white. Lines hold for a second, then fade over 1.25 s.

**Category:** screen effect (world-space UI telegraph attached to a character). Script 95 lines, 2 instances (script and one Sound). The UI template is a shared BillboardGui (`SharedAssets.KidoIncantations`, 9 instances).

## Timeline (per line; Fire is called once per chanted line)

| t (s) | What fires | Values |
|---|---|---|
| 0 | Find or create the BillboardGui on the caster's root part (created once, reused for every later line) | 150x150 px, AlwaysOnTop, MaxDistance 75 studs, SizeOffset (0.75, -0.15), Brightness 0.9 |
| 0 | Clone the hidden row template, set text (wrapped in bold tags when it is the spell title), optional text colour | font Sarpanch italic, size 19, stroke thickness 2, vertical grey-white-grey gradient |
| 0 | Measure the text at wrap width 175 px; set row size to the measured size; glow image = text size + 25 x 18 px | glow never clips, row never wastes space |
| 0 | If more than 5 children are now in the container, destroy the oldest visible row | at most about 3 lines on screen |
| 0 -> 0.1 | Non-title lines: the side bar image is set white and tweened to black | 0.1 s, Sine InOut (dispatcher default) |
| 0 | Chime sound on the caster root (id 9066732918, volume 0.25) | one per line |
| 1.0 -> 2.25 | Glow ImageTransparency -> 1, TextTransparency -> 1, TextStrokeTransparency -> 1 | 1.25 s each, Sine InOut |
| 2.3 | Row destroyed | 0.05 s after the fade completes |

Total per line 2.3 s: 0.1 s accent, 1.0 s fully readable, 1.25 s fade.

## Camera, screen and lighting

None. It is a telegraph: it must inform without obscuring. No shake or tint; the only "flash" is a 0.1 s white-to-black blink on a bar 12% of the row wide.

## Mesh VFX / Particle stack / Beams

None. UI layers instead:

| Layer | Asset | Values | Why |
|---|---|---|---|
| Text | Sarpanch italic 19 px, white, stroke 2 px at 0.5 transparency, gradient `#9c9c9c` -> `#ffffff` -> `#adadad` top to bottom | TextWrapped at 175 px | the stroke and gradient keep white text legible over bright VFX and sky; italic reads as speech |
| Glow | image 11509756389, black, 0.5 transparency, ZIndex -5 | text size + 25 x 18 px | a dark soft plate behind the text guarantees contrast on any background without a hard box |
| Bar | image 16863046178, rotated 90 deg, 0.5 transparency | white -> black in 0.1 s | a 6-frame blink marks "new line added" so the eye catches each line even when lines arrive fast |

Billboard placement: SizeOffset 0.75 to the right and 0.15 down of the root, so the text sits beside the torso and never covers the caster's animation or the charging VFX in their hands. AlwaysOnTop keeps it readable through particles; MaxDistance 75 hides it from players too far to be affected.

## Sound

One soft chime (9066732918) at volume 0.25 per line, parented to the root so it is positional. Low volume because it repeats for every line of a chant; at full volume a 4-line incantation would be louder than the spell.

## Scripting technique

- **Lazy singleton UI per character.** The billboard is created on first use and found by name afterwards; it is never destroyed by this module, only its rows are.
- **Measure, then size.** The row and its glow are sized from the measured text bounds, so one template handles one-word and three-line incantations.
- **Stack by layout, cap by count.** A UIListLayout stacks rows; the script only enforces a child cap and removes the oldest.
- **Fade guarded by existence.** The delayed fade checks the row still exists (it may have been evicted by the cap).
- **Title vs line.** Titles get bold tags and skip the bar blink, so the spell name is visually distinct from the chant.

```lua
-- Add a self-expiring line to a stacked world-space text list.
local function pushLine(container: Frame, template: Frame, text: string, hold: number, fade: number)
	local row = template:Clone()
	local label = row.Label :: TextLabel
	label.Text = text
	local bounds = game:GetService("TextService"):GetTextSize(label.ContentText, label.TextSize, label.Font, Vector2.new(175, 1e4))
	row.Size = UDim2.fromOffset(bounds.X, bounds.Y)
	row.Visible = true
	row.Parent = container

	task.delay(hold, function()
		if row.Parent then
			tweenTo(label, fade, { TextTransparency = 1, TextStrokeTransparency = 1 })
		end
	end)
	task.delay(hold + fade + 0.05, row.Destroy, row)
end
```

## Why it works / what to steal

1. Telegraph text timing: 0.1 s arrival accent, 1.0 s hold, 1.25 s fade. The fade is longer than the hold so older lines are visibly dimmer than newer ones while the stack builds, which gives reading order for free.
2. Offset world-space text to the side of the character (0.75 of the billboard width), never centred on it.
3. Dark soft glow plate sized to the text + padding (25 x 18 px) instead of a background box.
4. Repeating UI sounds at 0.25 volume.
5. Cap visible rows; evict oldest.
6. MaxDistance on the billboard (75 studs) is the cull: no script distance check needed.

## Flaws / anti-patterns

- The row cap counts every child (layout object and hidden template included), so "more than 5" really means more than 3 visible rows; the intent is unclear from the number.
- The billboard is never removed from the character once created.
- Text and stroke are faded as two separate tween requests on the same object; one request with both properties would do.
- The row is renamed to a fixed name ("Old") for every line, so rows cannot be told apart for debugging.
- No fade-in: lines pop in at full opacity. A 0.08-0.1 s fade or a 4 px slide would be smoother.
