# BlutVeneHitEffect

**What the player sees.** When a defender with a "hardened veins" guard is struck, glowing cyan vein patterns flash across both arms and fade out over three quarters of a second. Optionally both arms also pulse with a faint cyan outline.

**Category:** hit-react (defensive proc feedback on the target's body). Script 77 lines, 2 instances (script and a Highlight template). The vein shell is a shared template (`SharedAssets.BlutVeins`: one invisible part with 6 Texture objects).

## Timeline

Runs twice in the same frame, once per arm (right, then left).

| t (s) | What fires | Values |
|---|---|---|
| 0 | Vein shell cloned, placed at the arm's CFrame, welded to the arm with a WeldConstraint | part 1.06 x 2.06 x 1.06 studs, destroy at 3.0 |
| 0 | All 6 face textures set to transparency 0 | instant full brightness |
| 0 -> 0.75 | Each texture tweens to transparency 1 | 0.75 s, Sine InOut (dispatcher default) |
| 0 (only if `Highlight` arg) | Highlight cloned onto the arm, starting fully transparent | destroy at 0.8 |
| 0 -> 0.3 | Highlight fill and outline transparency 1 -> 0.8 | 0.3 s, Sine InOut |
| 0.3 -> 0.6 | Highlight fill and outline 0.8 -> 1 | 0.3 s, Sine InOut |
| 0.8 | Highlight destroyed | |
| 3.0 | Vein shell destroyed | 2.25 s after it became invisible |

Total visible 0.75 s.

## Camera, screen and lighting

- No shake, flash or colour correction: this fires on every blocked hit, and the attacker's own hit effect already carries those. The defender's proc must add information ("that was absorbed"), not more impact.
- **Highlight:** fill colour (0, 0.667, 1), outline (0, 1, 1), DepthMode occluded (hidden behind walls), peak opacity only 20% (transparency 0.8), 0.3 s up and 0.3 s down. Why so faint: the veins are the effect; the highlight only lifts the arm silhouette off the background for a third of a second. Occluded depth mode so it cannot be used to see a player through cover.

## Mesh VFX

No animated mesh. The "mesh" layer is a textured shell:

| Property | Value | Why |
|---|---|---|
| Shell size | 1.06 x 2.06 x 1.06 studs on a 1 x 2 x 1 arm | 0.03 studs proud on every side: the minimum that avoids z-fighting with the arm and clothing |
| Texture | id 17286380628 (vein network), on all 6 faces | every camera angle sees veins |
| Tiling | side faces 1.75 studs per tile horizontally; top and bottom 2.3 x 2.2 | sides tile slightly less than once per 2-stud length so the pattern is not centred or symmetrical; caps use a larger tile so the small faces show a fragment, not a shrunken full pattern |
| Colour | cyan `#00ffff` at HDR x10 | a Color3 far above 1 makes the texture bloom like neon while keeping the pattern's alpha; reads as light coming from under the skin |
| Transparency | 0 -> 1 in 0.75 s | full strength on the contact frame, then decay |
| Attachment | WeldConstraint to the arm | follows the block/flinch animation |

Position/rotation why: it is the arm's exact CFrame, so the pattern moves rigidly with the limb. Both arms because guards and blocks present the forearms to the attacker; veins there are what both players are looking at on the hit frame.

## Particle stack

None. A texture decay was chosen over particles so the effect stays glued to the limb during the flinch and costs 2 parts per proc.

## Beams / trails

None.

## Sound

None in this module (the block sound is played by the combat hit path).

## Scripting technique

- **Skin overlay by welded shell.** Clone a slightly oversized invisible part carrying textures, weld it to the limb, fade the textures. Works on any limb mesh without touching the character's own appearance.
- **Peak-first envelope.** Set to full on the frame of the hit, tween only the decay. No fade-in.
- **Two-stage pulse through the shared tween helper**: rise for 0.3 s, then a delayed call for the 0.3 s fall.
- **Argument-gated extra layer** (`Highlight`) so the same module serves a cheap default and an emphasised variant.

```lua
-- Flash a textured overlay shell on a limb and let it decay.
local TweenService = game:GetService("TweenService")

local function flashLimbOverlay(limb: BasePart, shellTemplate: BasePart, decay: number)
	local shell = shellTemplate:Clone()
	shell.CFrame = limb.CFrame
	shell.Parent = workspace.Debris

	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = limb, shell
	weld.Parent = shell -- dies with the shell

	for _, face in shell:GetChildren() do
		if face:IsA("Texture") or face:IsA("Decal") then
			face.Transparency = 0
			TweenService:Create(face, TweenInfo.new(decay), { Transparency = 1 }):Play()
		end
	end
	task.delay(decay + 0.05, shell.Destroy, shell)
end
```

## Why it works / what to steal

1. Hit-reacts that fire on every hit get no screen effects; they get a 0-frame attack and a 0.75 s decay on the body part that took the hit.
2. Overlay shell = limb size + 0.06 studs per axis.
3. HDR colour (x10) on a Texture gives a glowing pattern with real alpha, something Neon material cannot do.
4. Keep any Highlight faint (peak transparency 0.8), short (0.6 s) and occluded.
5. Different tile sizes on long faces and caps so the pattern never looks like a repeated stamp.

## Flaws / anti-patterns

- The WeldConstraint is parented to the character's arm, not to the shell, so one orphan constraint is left on the arm per proc until the shell is destroyed at 3 s (it is cleaned up then only because its Part1 disappears); parent it to the shell.
- The shell lives 3 s for a 0.75 s effect; under rapid hits this stacks up to 8 invisible shells per character. Destroy at about 0.8 s.
- The shell is positioned before the weld is created but after being parented; the order works but is fragile for anchored templates.
- Arm names are hard-coded for one rig type (two-part "Right Arm" / "Left Arm"); the module errors on any other rig.
- Six separate tween requests per arm through the dispatcher; one loop with TweenService directly is cheaper.
