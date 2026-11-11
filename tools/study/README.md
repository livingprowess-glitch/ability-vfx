# Studying a folder of reference effects in Studio

How `reference/particles_stier.md` and `catalog/study_*` were made from `Workspace.study` (2026-11-10).

1. Dump each child of the folder to JSON (results over 100 KB are fetched in 90 KB chunks from `_G.__studyDump`):
   `python tools/studio.py lua tools/study/dump.luau -D IDX=<n>` then `eval "return string.sub(_G.__studyDump, a, b)"`.
   The dump skips `*_Curve` attributes (binary bezier blobs) and replaces non-printable characters.
2. `analyze.py`: aggregates and one-line-per-emitter tables. `sheets.py`: contact sheets per effect (write them to
   different folders per effect: `VFX` and `vfx` collide on Windows). `study_catalog.py`: `catalog/study_textures.tsv`,
   `catalog/study_meshes.tsv`, `catalog/study_sheets/<role>_*.png`.
3. Thumbnails: `python tools/fetch_thumbs.py thumbs --file ids.txt --size 150x150`.
4. One analyst per effect, then a synthesis into `reference/particles_stier.md`.
If Studio answers "Client proxy is out of date", check who listens on 127.0.0.1:13469: it must be StudioMCP.exe.
