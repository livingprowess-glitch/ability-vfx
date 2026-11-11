#!/usr/bin/env python
"""Build the texture and mesh catalog from an rbxlx_extract.py output.

  build_catalog.py usage  [--raw _study/raw] [--root ReplicatedStorage.SharedModules.ClientEffects]
        -> catalog/_usage_tex.tsv, catalog/_usage_mesh.tsv   (measured from the instances: how each asset is used)
  build_catalog.py sheets [--per 48]
        -> catalog/sheets/tex_NNN.png + .txt, mesh_NNN.png + .txt  (numbered contact sheets for visual tagging)
  build_catalog.py merge
        -> catalog/textures.tsv, catalog/meshes.tsv   (usage + visual tags from catalog/tags_tex*.tsv, tags_mesh*.tsv
           + role notes from catalog/texture_usage.tsv, mesh_usage.tsv when present)
  build_catalog.py xlsx
        -> catalog/vfx_assets.xlsx   (Textures and Meshes sheets with embedded thumbnails, filterable)

Run in that order. `usage` needs the raw extract; the other steps only need catalog/.
"""
import argparse, collections, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vfxcat
from vfxcat import CAT, ROOT, read_tsv, write_tsv

LAYOUT = ["None", "Grid2x2", "Grid4x4", "Grid8x8", "Custom"]
FMODE = ["Loop", "OneShot", "PingPong", "Random"]
ORIENT = ["FacingCamera", "FacingCameraWorldUp", "VelocityParallel", "VelocityPerpendicular"]
MATERIAL = {256: "Plastic", 272: "SmoothPlastic", 288: "Neon", 1568: "Glass", 1584: "ForceField", 1280: "Metal",
            800: "Slate", 816: "Concrete", 832: "Marble", 1088: "Fabric", 1536: "Ice", 512: "Wood", 848: "Granite"}
TEXKEYS = {("ParticleEmitter", "Texture"): "PE", ("Beam", "Texture"): "Beam", ("Trail", "Texture"): "Trail",
           ("Decal", "Texture"): "Decal", ("Texture", "Texture"): "Decal", ("MeshPart", "TextureID"): "MeshTex",
           ("SpecialMesh", "TextureId"): "MeshTex"}
TEX_COLS = ["id", "name", "grade", "quality", "dup_of", "look", "tags", "role", "uses", "classes", "flipbook", "flip_mode", "fps", "orientation",
            "life_med", "size_peak_med", "speed_med", "light_emission", "colours", "emit_count_med", "names", "modules",
            "notes", "thumb"]
MESH_COLS = ["id", "name", "look", "tags", "family", "source", "native_size", "uses", "classes", "size_med", "materials", "colours",
             "transparency_med", "textures", "decal_textures", "drive", "names", "modules", "notes", "thumb"]


def en(table, v):
    return table[v] if isinstance(v, int) and 0 <= v < len(table) else str(v)


def aid(s):
    m = re.search(r"(\d{5,})", s or "")
    return m.group(1) if m else None


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(x * 255))) for x in c[:3])


def med(xs, nd=2):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), nd) if xs else ""


def top(counter, n, sep=", "):
    return sep.join(str(k) for k, _ in counter.most_common(n))


def module_of(path, root):
    rest = path[len(root) + 1:].split(".")
    if rest and rest[0] == "EffectModules" and len(rest) > 1:
        return rest[1]
    return ".".join(rest[:2]) if rest else ""


def cmd_usage(o):
    root = o.root
    T = collections.defaultdict(lambda: collections.defaultdict(list))
    M = collections.defaultdict(lambda: collections.defaultdict(list))
    recs, allrecs = {}, []
    with open(os.path.join(o.raw, "instances.jsonl"), encoding="utf-8") as f:
        for l in f:
            if root not in l:
                continue
            r = json.loads(l)
            if r["path"].startswith(root):
                recs[r["path"]] = r      # parent lookup (same-named siblings collapse; fine for parents)
                allrecs.append(r)        # every instance, duplicates kept
    for r in allrecs:
        path = r["path"]
        c, p, a = r["class"], r["props"], r.get("attrs", {})
        name = path.rsplit(".", 1)[-1]
        mod = module_of(path, root)
        for k, v in p.items():
            if isinstance(v, str) and (c, k) in TEXKEYS:
                i = aid(v)
                if not i:
                    continue
                d = T[i]
                d["cls"].append(TEXKEYS[(c, k)]); d["names"].append(name); d["mods"].append(mod)
                if c == "ParticleEmitter":
                    d["layout"].append(en(LAYOUT, p.get("FlipbookLayout", 0)))
                    d["mode"].append(en(FMODE, p.get("FlipbookMode", 0)))
                    fr = p.get("FlipbookFramerate")
                    if isinstance(fr, list) and fr:
                        d["fps"].append(max(fr))
                    d["orient"].append(en(ORIENT, p.get("Orientation", 0)))
                    lt = p.get("Lifetime")
                    if isinstance(lt, list) and lt:
                        d["life"].append(sum(lt) / len(lt))
                    sz = p.get("Size")
                    if isinstance(sz, list) and sz:
                        d["size"].append(max(k_[1] for k_ in sz))
                    sp = p.get("Speed")
                    if isinstance(sp, list) and sp:
                        d["speed"].append(max(sp))
                    d["le"].append(p.get("LightEmission", 0))
                    if "EmitCount" in a and isinstance(a["EmitCount"], (int, float)):
                        d["ec"].append(a["EmitCount"])
                col = p.get("Color") or p.get("Color3")
                if isinstance(col, list) and col:
                    d["col"].append(hexc(col[0][1:4]) if isinstance(col[0], list) else hexc(col))
            elif k in ("MeshId", "MeshID") and c in ("MeshPart", "SpecialMesh") and isinstance(v, str):
                i = aid(v)
                if not i:
                    continue
                d = M[i]
                part = r if c == "MeshPart" else recs.get(path.rsplit(".", 1)[0], {"props": {}, "class": ""})
                pp = part["props"]
                d["cls"].append(c); d["mods"].append(mod)
                d["names"].append(name if c == "MeshPart" else path.split(".")[-2])
                sz = pp.get("size") or pp.get("Size")
                if c == "SpecialMesh" and isinstance(p.get("Scale"), list):
                    sz = p["Scale"]
                ns = pp.get("InitialSize") if c == "MeshPart" else None
                if isinstance(ns, list) and len(ns) == 3 and any(ns):
                    d["native"].append(tuple(round(x, 2) for x in ns))
                if isinstance(sz, list) and len(sz) == 3:
                    d["sx"].append(abs(sz[0])); d["sy"].append(abs(sz[1])); d["sz"].append(abs(sz[2]))
                if "Material" in pp:
                    d["mat"].append(MATERIAL.get(pp["Material"], str(pp["Material"])))
                cc = pp.get("Color3uint8") or pp.get("Color")
                if isinstance(cc, list):
                    d["col"].append(hexc(cc))
                if isinstance(pp.get("Transparency"), (int, float)):
                    d["tr"].append(pp["Transparency"])
                t = aid(p.get("TextureID") or p.get("TextureId") or "")
                if t:
                    d["tex"].append(t)
                parent = path.rsplit(".", 1)[0]
                pa = recs.get(parent, {}).get("attrs", {})
                gpa = recs.get(parent.rsplit(".", 1)[0], {}).get("attrs", {})
                own = part.get("attrs", {})
                if "_EasyMeshEmitData" in pa or "Part_CFrame_Curve" in pa or "_EasyMeshEmitData" in gpa:
                    d["drive"].append("curve-emit")
                elif "Part_TweenParams" in pa or "Duration" in pa or "Part_TweenParams" in gpa:
                    d["drive"].append("start-end tween")
                elif "TimeBeforeReset" in own or "Roation" in own:
                    d["drive"].append("attr tween")
                else:
                    d["drive"].append("script")
    # decals sitting on mesh parts
    smesh = {cp.rsplit(".", 1)[0]: cr for cp, cr in recs.items() if cr["class"] == "SpecialMesh"}
    for r in allrecs:
        path = r["path"]
        if r["class"] == "Decal":
            par = recs.get(path.rsplit(".", 1)[0])
            if not par:
                continue
            mid = None
            if par["class"] == "MeshPart":
                mid = aid(par["props"].get("MeshId", ""))
            else:
                cr = smesh.get(par["path"])
                if cr:
                    mid = aid(cr["props"].get("MeshId", ""))
            t = aid(r["props"].get("Texture", ""))
            if mid and t and mid in M:
                M[mid]["decal"].append(t)
    C = collections.Counter
    trows = []
    for i, d in T.items():
        trows.append({"id": i, "uses": len(d["cls"]), "classes": top(C(d["cls"]), 4, "+"),
                      "flipbook": top(C(d["layout"]), 1), "flip_mode": top(C(d["mode"]), 1), "fps": med(d["fps"], 0),
                      "orientation": top(C(d["orient"]), 1), "life_med": med(d["life"]), "size_peak_med": med(d["size"], 1),
                      "speed_med": med(d["speed"], 1), "light_emission": med(d["le"]), "colours": top(C(d["col"]), 3, " "),
                      "emit_count_med": med(d["ec"], 0), "names": top(C(d["names"]), 6), "modules": top(C(d["mods"]), 8)})
    trows.sort(key=lambda r: -r["uses"])
    write_tsv(os.path.join(CAT, "_usage_tex.tsv"), trows, [c for c in TEX_COLS if c not in ("name", "grade", "quality", "dup_of", "look", "tags", "role", "notes", "thumb")])
    mrows = []
    for i, d in M.items():
        mrows.append({"id": i, "uses": len(d["cls"]), "classes": top(C(d["cls"]), 2, "+"),
                      "size_med": f"{med(d['sx'], 1)} x {med(d['sy'], 1)} x {med(d['sz'], 1)}",
                      "native_size": ("x".join(str(v) for v in C(d["native"]).most_common(1)[0][0]) if d["native"] else ""),
                      "source": "reference game", "materials": top(C(d["mat"]), 3),
                      "colours": top(C(d["col"]), 3, " "), "transparency_med": med(d["tr"]), "textures": top(C(d["tex"]), 3, " "),
                      "decal_textures": top(C(d["decal"]), 3, " "), "drive": top(C(d["drive"]), 3),
                      "names": top(C(d["names"]), 6), "modules": top(C(d["mods"]), 8)})
    mrows.sort(key=lambda r: -r["uses"])
    write_tsv(os.path.join(CAT, "_usage_mesh.tsv"), mrows, [c for c in MESH_COLS if c not in ("name", "look", "tags", "family", "notes", "thumb")])
    print(f"{len(trows)} textures, {len(mrows)} meshes measured")


def cmd_sheets(o):
    sd = os.path.join(CAT, "sheets")
    os.makedirs(sd, exist_ok=True)
    for kind, src in (("tex", "_usage_tex.tsv"), ("mesh", "_usage_mesh.tsv")):
        rows = read_tsv(os.path.join(CAT, src))
        for s in range(0, len(rows), o.per):
            chunk = rows[s:s + o.per]
            n = s // o.per + 1
            items, lines = [], []
            for k, r in enumerate(chunk):
                num = s + k + 1
                l2 = f"{r['classes']} x{r['uses']} {r.get('flipbook', '') if r.get('flipbook') not in ('None', None) else ''}"
                items.append((r["id"], f"#{num}", l2))
                lines.append(f"{num}\t{r['id']}\t" + "\t".join(f"{c}={r[c]}" for c in r if c not in ("id",) and r[c] != ""))
            vfxcat.contact_sheet(items, os.path.join(sd, f"{kind}_{n:03d}.png"), cols=8, kind=kind)
            with open(os.path.join(sd, f"{kind}_{n:03d}.txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines) + "\n")
        print(kind, len(rows), "assets ->", (len(rows) + o.per - 1) // o.per, "sheets")


def cmd_merge(o):
    for kind, usage, cols, extra, tagglob in (("tex", "_usage_tex.tsv", TEX_COLS, "texture_usage.tsv", "tags_tex"),
                                              ("mesh", "_usage_mesh.tsv", MESH_COLS, "mesh_usage.tsv", "tags_mesh")):
        rows = read_tsv(os.path.join(CAT, usage))
        tags = {}
        for fn in sorted(os.listdir(CAT)):
            if fn.startswith(tagglob) and fn.endswith(".tsv"):
                for t in read_tsv(os.path.join(CAT, fn)):
                    if t.get("id"):
                        tags[t["id"].strip()] = t
        notes = {}
        for t in read_tsv(os.path.join(CAT, extra)):
            key = (t.get("texture_id") or t.get("mesh_id") or t.get("id") or "").strip()
            if key:
                notes[key] = t
        quality = {}
        if kind == "tex":
            for q in read_tsv(os.path.join(CAT, "quality.tsv")):
                quality[q["id"]] = q
        names = collections.Counter()
        for r in rows:
            t = tags.get(r["id"], {})
            nm = (t.get("name") or "").strip()
            if nm:
                names[nm] += 1
                if names[nm] > 1:
                    nm = f"{nm}_{names[nm]}"
            r["name"] = nm
            r["look"] = t.get("look", "")
            r["tags"] = t.get("tags", "")
            n = notes.get(r["id"], {})
            if kind == "tex":
                q = quality.get(r["id"], {})
                r["grade"] = q.get("grade", "")
                r["quality"] = "; ".join(x for x in (q.get("reason", ""), q.get("flags", ""), q.get("notes", "")) if x)
                r["dup_of"] = q.get("dup_of", "")
                r["role"] = t.get("role") or n.get("your role guess") or n.get("role") or n.get("role_guess") or ""
            else:
                r["family"] = t.get("family") or ""
                r["notes"] = n.get("typical scale behaviour (e.g. \"x,z grow 6x, y flat\")") or n.get("typical scale behaviour") or n.get("typical_scale_behaviour") or n.get("scale_behaviour") or ""
            st = os.path.exists(vfxcat.thumb_path(kind, r["id"]))
            r["thumb"] = f"thumbs/{'tex' if kind == 'tex' else 'mesh'}/{r['id']}.png" if st else ""
        # assets studied in the vfx-artist skill (github.com/livingprowess-glitch/vfx-artist), added as a second source
        extra_file = "vfx_artist_decals.tsv" if kind == "tex" else "vfx_artist_meshes.tsv"
        have = {r["id"]: r for r in rows}
        for e in read_tsv(os.path.join(CAT, extra_file)):
            words = e["name"].split("_", 1)[-1].replace("_", " ")
            if e["id"] in have:
                r = have[e["id"]]
                if kind == "mesh":
                    r["source"] = "reference game + vfx-artist"
                    r["native_size"] = r.get("native_size") or e.get("native_size", "")
                continue
            r = {c: "" for c in cols}
            t = tags.get(e["id"], {})
            r.update(id=e["id"], name=t.get("name") or e["name"], look=t.get("look") or words, tags=t.get("tags") or words.replace(" ", ","),
                     uses=0, modules="vfx-artist: " + e.get("seen_in", ""), names=e["name"])
            if kind == "mesh":
                r.update(family=t.get("family") or e.get("family", ""), source="vfx-artist", native_size=e.get("native_size", ""), classes="Mesh")
            else:
                q = quality.get(e["id"], {})
                r.update(role=t.get("role") or "mesh texture", classes="Decal", grade=q.get("grade", ""),
                         quality="; ".join(x for x in (q.get("reason", ""), q.get("flags", "")) if x))
            st = os.path.exists(vfxcat.thumb_path(kind, r["id"]))
            r["thumb"] = f"thumbs/{'tex' if kind == 'tex' else 'mesh'}/{r['id']}.png" if st else ""
            rows.append(r)
        out = "textures.tsv" if kind == "tex" else "meshes.tsv"
        write_tsv(os.path.join(CAT, out), rows, cols)
        print(out, len(rows), "rows,", sum(1 for r in rows if r["name"]), "named,", sum(1 for r in rows if r["thumb"]), "with thumbnail")


def cmd_xlsx(o):
    from openpyxl import Workbook
    from openpyxl.drawing.image import Image as XI
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from PIL import Image
    import io
    wb = Workbook()
    wb.remove(wb.active)
    px = o.thumb
    for kind, src, cols, title in (("tex", "textures.tsv", TEX_COLS, "Textures"), ("mesh", "meshes.tsv", MESH_COLS, "Meshes")):
        rows = read_tsv(os.path.join(CAT, src))
        ws = wb.create_sheet(title)
        head = ["thumbnail"] + [c for c in cols if c != "thumb"] + ["asset_url"]
        ws.append(head)
        for c in range(1, len(head) + 1):
            cell = ws.cell(1, c)
            cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="30343C")
        ws.freeze_panes = "C2"
        ws.column_dimensions["A"].width = px / 7 + 1
        widths = {"id": 18, "name": 28, "grade": 7, "quality": 34, "dup_of": 18, "look": 46, "tags": 34, "role": 20, "family": 18, "names": 40, "modules": 44,
                  "colours": 24, "notes": 40, "size_med": 20, "materials": 20, "asset_url": 34, "textures": 24,
                  "decal_textures": 24, "drive": 22}
        for c, h in enumerate(head, 1):
            if h != "thumbnail":
                ws.column_dimensions[get_column_letter(c)].width = widths.get(h, 12)
        for n, r in enumerate(rows, 2):
            vals = [""] + [r.get(c, "") for c in cols if c != "thumb"]
            for j, v in enumerate(vals):
                if head[j] in ("uses", "fps", "life_med", "size_peak_med", "speed_med", "light_emission", "emit_count_med", "transparency_med"):
                    try:
                        vals[j] = float(v) if v != "" else ""
                    except ValueError:
                        pass
            vals.append(f"rbxassetid://{r['id']}")
            ws.append(vals)
            ws.row_dimensions[n].height = px * 0.75 + 3
            for c in range(2, len(head) + 1):
                ws.cell(n, c).alignment = Alignment(vertical="center", wrap_text=True)
            p = vfxcat.thumb_path(kind, r["id"])
            if os.path.exists(p):
                try:
                    im = Image.open(p).convert("RGBA").resize((px, px), Image.LANCZOS)
                    bg = Image.new("RGBA", (px, px), (84, 84, 92, 255))
                    bg.alpha_composite(im)
                    buf = io.BytesIO()
                    bg.convert("P", palette=Image.ADAPTIVE, colors=64).save(buf, format="PNG", optimize=True)
                    buf.seek(0)
                    xi = XI(buf); xi.width = px; xi.height = px
                    ws.add_image(xi, f"A{n}")
                except Exception as e:  # noqa
                    ws.cell(n, 1).value = "bad image"
        if "grade" in head:
            gcol = head.index("grade") + 1
            fills = {"A": "2E7D32", "B": "558B2F", "C": "EF8F00", "D": "C62828"}
            for n in range(2, len(rows) + 2):
                cell = ws.cell(n, gcol)
                if cell.value in fills:
                    cell.fill = PatternFill("solid", fgColor=fills[cell.value])
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.auto_filter.ref = f"A1:{get_column_letter(len(head))}{len(rows) + 1}"
    out = os.path.join(CAT, "vfx_assets.xlsx")
    wb.save(out)
    print(out, round(os.path.getsize(out) / 1e6, 1), "MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["usage", "sheets", "merge", "xlsx"])
    ap.add_argument("--raw", default=os.path.join(ROOT, "_study", "raw"))
    ap.add_argument("--root", default="ReplicatedStorage.SharedModules.ClientEffects")
    ap.add_argument("--per", type=int, default=48)
    ap.add_argument("--thumb", type=int, default=72)
    o = ap.parse_args()
    os.makedirs(CAT, exist_ok=True)
    {"usage": cmd_usage, "sheets": cmd_sheets, "merge": cmd_merge, "xlsx": cmd_xlsx}[o.cmd](o)


if __name__ == "__main__":
    main()
