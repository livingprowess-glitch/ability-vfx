# GeassProjector

**What the player sees.** The whole screen snaps to black-and-white, flickering film grain covers it, and nine full-screen still images flash past like slides in a projector for 1.5 seconds. Colour and the overlay then fade back over half a second.

**Category:** screen effect / cutscene (local-player only, pure UI plus one post effect). Script 109 lines, 9 instances: 2 sounds, a ScreenGui with 3 ImageLabels (`Slide`, `Grain1`, `Grain2`), one unused Decal.

## Timeline

| t (s) | What fires | Values |
|---|---|---|
| 0 | Two 2D sounds start: projector reel (id 127899769273526, volume 1) and a sting (id 81370398022734) | played from the module, not positional |
| 0 | ScreenGui cloned into PlayerGui (ignores screen insets, so it covers the top bar) | destroy at 2.0 |
| 0 | ColorCorrectionEffect with Saturation -1 added to Lighting, instantly | destroy at 2.0 |
| 0 -> 1.5 | Grain loop: every 0.25 s both grain images tween ImageTransparency to a new random value in 0.2-0.6 | Sine InOut, 0.25 s; 6 steps |
| 0 -> 1.5 | Nine slides, one every 0.1667 s (1.5 / 3 groups / 3 images) | see slide envelope |
| per slide | Fade in: transparency 1 -> 0.075 | 0.05 s, Back Out |
| per slide | Hold | 0.0667 s (0.1667 - 0.1) |
| per slide | Fade out: 0.075 -> 1 | 0.1 s, Quad In |
| 1.5 | Saturation tweens -1 -> 0; every ImageLabel tweens to transparency 1; grain loop stops | 0.5 s, default easing (Quad Out) |
| 2.0 | Gui and colour correction destroyed | |

Total 2.0 s: 1.5 s of content, 0.5 s release.

## Camera, screen and lighting

- **Saturation -1, applied in a single frame.** No tween in. The hard cut to greyscale is the "something took over your vision" beat; easing in would read as a filter, a cut reads as an event. The tween is saved for the way out (0.5 s) so control returns gently.
- **Slides never go fully opaque** (0.075 minimum transparency) and sit over a visible world. The player can still see the fight through 7.5% plus the grain gaps, which keeps a 2 s vision takeover fair in PvP `(inferred)`.
- **No shake, no FOV.** The effect is meant to feel like an image projected onto the eye, detached from the camera; shaking the camera would tie it back to the world.

## Mesh VFX

None.

## Particle stack

None. The texture work is UI:

| Layer | Image ids | Behaviour | Why |
|---|---|---|---|
| Slides | 9 images in 3 themed groups of 3 (group 1: 100757983675222, 97877452051969, 133510261305540; group 2: 109735464751040, 84533302739653, 82973491271659; group 3: 104205338035287, 128995375354199, 102801416623946) | order shuffled inside each group, group order fixed | fixed group order keeps the three-act story; shuffled order inside a group stops repeat viewings from being identical |
| Grain x2 | 111182785508924, 134227880253010 | independent random transparency 0.2-0.6 every 0.25 s | two layers with different random targets never pulse in step, so the flicker does not look like a single blinking image |

## Beams / trails

None.

## Sound

- Reel loop/whirr (127899769273526, volume 1) and a sting (81370398022734) start on the same frame as the greyscale cut. Both are played directly from the module's own Sound instances (no clone), which is fine only because the effect is local and cannot overlap itself in normal play.

## Scripting technique

- **Slide cadence from a total budget.** The per-slide period is `total / groups / imagesPerGroup`, and the hold is `period - fadeOutTime`. Changing the number of images keeps the sequence at 1.5 s automatically.
- **One ImageLabel reused for all slides.** The image id is swapped and transparency reset to 1 right before each fade-in. The previous slide's fade-out (0.1 s) finishes exactly as the period ends (0.05 + 0.0667 + 0.1 = 0.2167 s, so the last 0.05 s of the old fade-out overlaps the new fade-in and is overridden: the new image cuts in on a dim frame, which looks like a projector shutter).
- **Fisher-Yates shuffle on a copy** of each group, so the source table is never mutated.
- **Flag-driven loop exit.** The grain loop checks a boolean that the 1.5 s timer sets, and cancels its last tween so it does not fight the fade-out tween.
- **Preloading is not done** (see Flaws).

```lua
-- Flash a list of full-screen images through one ImageLabel inside a fixed time budget.
local TweenService = game:GetService("TweenService")

local FADE_IN = TweenInfo.new(0.05, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local FADE_OUT = TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

local function runSlideshow(label: ImageLabel, images: {string}, totalTime: number)
	local period = totalTime / #images
	for _, image in images do
		label.Image = image
		label.ImageTransparency = 1
		TweenService:Create(label, FADE_IN, { ImageTransparency = 0.075 }):Play()
		task.delay(period - FADE_OUT.Time, function()
			TweenService:Create(label, FADE_OUT, { ImageTransparency = 1 }):Play()
		end)
		task.wait(period)
	end
end
```

## Why it works / what to steal

1. Cut into a screen takeover in one frame; ease out of it over 0.5 s. Asymmetry (0 s in, 0.5 s out) is what makes it feel imposed.
2. Slide rhythm: 0.05 s in (Back Out gives a slight over-bright pop), about 0.07 s hold, 0.1 s out. At 6 images per second each image is seen but cannot be studied, which is the intended "flood of memories" read.
3. Cap full-screen art at about 92% opacity and add moving grain so it reads as projected, and so the world stays faintly visible.
4. Two grain layers with independent random alpha in 0.2-0.6 on a 0.25 s Sine InOut cycle: cheap, never repeats visibly.
5. Derive per-item timing from one total duration constant.
6. Desaturation -1 unifies arbitrary source images and the 3D world into one palette, so mismatched slide art still looks intentional.

## Flaws / anti-patterns

- Images are not preloaded (no ContentProvider preload). On first use, slides that have not downloaded within their 0.17 s window show blank.
- Sounds are played on the module's own instances: a second Fire while the first is running restarts them, and they cannot be stopped if the effect is cancelled.
- Mixes `math.random` (shuffle) and a `Random` object (grain) for no reason.
- The colour correction is not named and is not removed early if the character dies; it always runs its 2 s.
- An unused Decal sits in the module (leftover reference image).
- No cancellation path: nothing checks whether the triggering state still exists.
