# Tools

All Python 3, standard library only except `build_catalog.py`/`pick.py` (Pillow, and openpyxl for `xlsx`).

| Tool | Does |
|---|---|
| `pick.py` | Search the catalog and write a pick sheet image. The only sanctioned way to choose a texture or mesh. |
| `rbxlx_extract.py <place.rbxlx> <outdir> <Root.Path>...` | Place file → `scripts/*.luau`, `instances.jsonl` (decoded properties and attributes), `tree.txt`, `index.tsv`. No Studio needed. |
| `vfxdump.py <Dotted.Path>` | Compact one-line-per-instance dump of a subtree from an extract, engine defaults omitted. |
| `build_catalog.py usage` | Measure how each texture and mesh is used → `catalog/_usage_*.tsv`. Needs the extract. |
| `fetch_thumbs.py <outdir> --file ids.txt` | Download asset thumbnails (public API, ids only). |
| `build_catalog.py sheets` | Numbered contact sheets for visual tagging → `catalog/sheets/`. |
| `build_catalog.py merge` | usage + `catalog/tags_*.tsv` (name, look, tags, role/family) → `catalog/textures.tsv`, `meshes.tsv`. |
| `build_catalog.py xlsx` | `catalog/vfx_assets.xlsx` with embedded thumbnails. |
| `build_index.py` | `breakdowns/_index_*.tsv` → `breakdowns/INDEX.md`. |
| `studio.py list / state / eval / lua / read / call` | Command-line client for the official Roblox Studio MCP (`%LOCALAPPDATA%\Roblox\mcp.bat`), for sessions where it is not registered. If it answers "Client proxy is out of date", restart Studio's MCP / the Claude app. |

The raw extract and study scratch live in `_study/` and are git-ignored: they contain another game's source.
