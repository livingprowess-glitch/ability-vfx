# ability-vfx

A Claude skill for building and scripting Roblox front-end ability VFX: particle stacks, mesh VFX, beams and
trails, camera/screen/lighting effects, and the client runtime that fires them.

It is a measured study of one shipped combat game's client effect system (217 ability modules, 14,900 particle
emitters, 549 mesh layers), written in our own words with the numbers and the reasons, plus a catalog of 3,941
textures and 180 VFX meshes with thumbnails that Claude must look at before choosing an asset.

- `SKILL.md`: entry point: workflow, rules, checklist.
- `reference/`: runtime, utilities (distortion bubble, mesh emit), camera/screen/lighting, mesh VFX, particles,
  particle stacks, beams and trails, cross-module findings.
- `breakdowns/`: one breakdown per studied ability; `INDEX.md` lists them by category.
- `catalog/`: `textures.tsv`, `meshes.tsv`, `vfx_assets.xlsx` (with thumbnails), `thumbs/`.
- `tools/`: `pick.py` (asset picker) and the extraction/catalog pipeline (`tools/README.md`).

Install: clone into `~/.claude/skills/ability-vfx`. The picker needs Python 3 with Pillow
(`pip install pillow openpyxl`).

No source code from the studied game is included. Asset ids in the catalog reference other creators' uploads.
