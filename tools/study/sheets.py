"""Contact sheets per study effect: textures (emitters/beams/trails/decals) and meshes, labelled."""
import json, re, os, collections
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "sheets"), exist_ok=True)
font = ImageFont.load_default()

def tid(s):
    m = re.search(r"(\d{5,})", str(s or ""))
    return m.group(1) if m else None

def checker(w, h, c=12):
    im = Image.new("RGB", (w, h), (40, 40, 44))
    d = ImageDraw.Draw(im)
    for y in range(0, h, c):
        for x in range(0, w, c):
            if (x // c + y // c) % 2:
                d.rectangle([x, y, x + c - 1, y + c - 1], fill=(62, 62, 66))
    return im

def sheet(entries, out, cols=8, cell=150):
    rows = (len(entries) + cols - 1) // cols
    W, H = cols * cell, rows * (cell + 34)
    im = Image.new("RGB", (W, H), (24, 24, 28))
    d = ImageDraw.Draw(im)
    for i, (id_, l1, l2) in enumerate(entries):
        x, y = (i % cols) * cell, (i // cols) * (cell + 34)
        im.paste(checker(cell - 4, cell - 4), (x + 2, y + 2))
        p = os.path.join(HERE, "thumbs", f"{id_}.png")
        if os.path.exists(p):
            t = Image.open(p).convert("RGBA").resize((cell - 4, cell - 4))
            im.paste(t, (x + 2, y + 2), t)
        d.text((x + 3, y + cell), l1[:24], fill=(255, 220, 90), font=font)
        d.text((x + 3, y + cell + 13), l2[:24], fill=(200, 200, 200), font=font)
    im.save(out)

for i in (1, 2, 3, 5, 6):
    d = json.load(open(os.path.join(HERE, f"study_{i}.json"), encoding="utf-8"))
    tex = collections.OrderedDict()
    mesh = collections.OrderedDict()
    for it in d["items"]:
        p = it["p"] if isinstance(it["p"], dict) else {}
        leaf = it["path"].split(".")[-1]
        if it["class"] in ("ParticleEmitter", "Beam", "Trail", "Decal"):
            t = tid(p.get("Texture"))
            if t:
                e = tex.setdefault(t, {"n": 0, "names": [], "cls": set(), "le": set(), "fl": set()})
                e["n"] += 1
                e["names"].append(leaf)
                e["cls"].add(it["class"][0])
                if "LightEmission" in p:
                    e["le"].add(p["LightEmission"])
                fl = p.get("FlipbookLayout")
                if fl and fl != "None":
                    e["fl"].add(fl.replace("Grid", ""))
        if it["class"] in ("MeshPart", "SpecialMesh"):
            t = tid(p.get("MeshId"))
            if t:
                e = mesh.setdefault(t, {"n": 0, "names": []})
                e["n"] += 1
                e["names"].append(it["path"].split(".")[-2] if it["class"] == "SpecialMesh" else leaf)
    entries = []
    for t, e in tex.items():
        le = ",".join(f"{x:g}" for x in sorted(e["le"]))[:8]
        entries.append((t, f"{t} x{e['n']} {''.join(sorted(e['cls']))}{' ' + '/'.join(e['fl']) if e['fl'] else ''}",
                        f"{e['names'][0]} LE{le}"))
    for k in range(0, len(entries), 48):
        sheet(entries[k:k + 48], os.path.join(HERE, "sheets", f"{d['name']}_tex_{k // 48 + 1}.png"))
    m_entries = [(t, f"{t} x{e['n']}", e["names"][0]) for t, e in mesh.items()]
    if m_entries:
        sheet(m_entries, os.path.join(HERE, "sheets", f"{d['name']}_mesh.png"))
    print(d["name"], len(entries), "tex,", len(m_entries), "meshes")
