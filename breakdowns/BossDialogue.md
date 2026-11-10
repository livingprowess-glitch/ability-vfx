# BossDialogue

**What the player sees.** A boss portrait and a dialogue box appear at the top of the screen and the line types itself out with a tick per character, then the whole panel fades away. Category: **screen effect (UI)**. 106 lines, 20 UI instances, no particles.

Args: `BossName`, `Dialogue`, `Expression` (key into a per-boss icon table held in a child `Icons` module; the table can also give an `AppearAs` display name).

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | If a `BossUI` is already on screen: queue and wait | polled every Heartbeat; gives up after 12 s |
| 0 | Any old panel destroyed, new `BossUI` cloned into PlayerGui | portrait image = icon for the expression; text cleared; hard cleanup 15 s |
| 0 -> N*0.03 | Typewriter | one grapheme per 0.03 s (33 chars/s); a full stop waits 0.09 s (3x); snd 110969462696032 (talk tick, Volume 0.6) on every character |
| end + 1.0 | Panel renamed `OldBossUI` | releases the queue so the next line can start |
| end + 1.75 | Fade out | every Frame/Text/Image/UIStroke transparency -> 1 over 0.5 s, Quad In |
| end + 2.25 | Invisible; destroyed by the 15 s debris timer or by the next line | |

Total for a 40 character line: 1.2 s typing + 1.75 s hold + 0.5 s fade = about 3.5 s.

## Layout (why it reads)

| Element | Value | Why |
|---|---|---|
| Frame | 646 x 182 px, anchored (0.5, 0) at 10% from the top | top-centre is clear of the combat HUD and of the character (inferred) |
| Portrait | 165 x 165 px, black at 0.5 transparency | square face on the left gives the speaker before the text is read |
| Name label | 25 px bold serif, vertical grey-white-grey gradient, stroke 2.75 px #222222 | metallic gradient separates the name from body text |
| Body text | 25 px, white, stroke 3 px #191919 at 0.25, text stroke 0.5 | double stroke keeps text legible over any scene |
| Border | 9-slice image 132490223511513 tinted 40% grey, 12 px outside the box | |
| Pattern | tiled image 75938071285690 at 0.8 transparency with a vertical fade gradient | texture so the half-transparent black is not flat |
| Glow | image 11509756389, dark, 0.5 transparency, behind portrait | drop shadow |

## Scripting technique

- **Typewriter by grapheme.** Iterating `utf8.graphemes` and taking the substring up to each grapheme end keeps multi-byte characters intact. Punctuation pause is a 3x multiplier on the base delay.
- **Queue by polling.** Requests are pushed into a module-level list; each waiting call spins on Heartbeat until no `BossUI` exists and it is first in the list, with a 12 s timeout. Renaming the live panel to `OldBossUI` one second after typing ends is the "release" signal: the next line may start while the old one is still visible, and it destroys the old one first.
- **Blanket fade.** One TweenInfo (0.5 s Quad In) is applied to every descendant by class: BackgroundTransparency for frames, plus TextTransparency, ImageTransparency or UIStroke.Transparency.

```luau
local function typewrite(label: TextLabel, text: string, tick: Sound, cps: number)
	label.Text = ""
	for _, last in utf8.graphemes(text) do
		label.Text = string.sub(text, 1, last)
		tick:Play()
		local pause = 1 / cps
		if string.sub(text, last, last) == "." then pause *= 3 end
		task.wait(pause)
	end
end
```

## What to steal

1. 0.03 s per character with a 3x pause on sentence ends; a tick sound per character at 0.6 volume.
2. Hold a finished line 1.75 s, fade 0.5 s with an ease-in (slow start, so the fade does not compete with reading).
3. Let the next line pre-empt after 1 s rather than waiting for the fade.
4. Always set a hard cleanup (15 s) on UI you parent to PlayerGui.

**Flaws.** The queue is a busy-wait on Heartbeat instead of a signal. `Sound:Play()` on a single shared Sound restarts it each character, so fast lines sound clipped (a per-character clone or `PlayLocalSound` would overlap cleanly). Fading by walking all descendants ignores each element's starting transparency, so the 0.5 and 0.8 transparency layers fade at different perceived rates. `MaxVisibleGraphemes` on a pre-filled label would avoid re-laying out wrapped text every character.
