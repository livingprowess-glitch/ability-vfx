"""catalog/study_textures.tsv + catalog/study_meshes.tsv + per-role sheets from the Workspace.study dumps."""
import json, re, os, csv, collections, shutil, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
SK = r"C:\Users\osaya\.claude\skills\ability-vfx"
CAT = os.path.join(SK, "catalog")
grades = {}
with open(os.path.join(CAT, "quality.tsv"), encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        grades[r["id"]] = r["grade"]
names = {}
with open(os.path.join(CAT, "textures.tsv"), encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        names[r["id"]] = r["name"]

def tid(s):
    m = re.search(r"(\d{5,})", str(s or ""))
    return m.group(1) if m else None

ROLES = [("slash", r"slash|crescent|crsac|arc"), ("wind", r"wind|swirl|gust"), ("smoke", r"smok|dust|cloud|billow"),
         ("fire", r"fire|flame|candle"), ("ring", r"ring|shock|circle|wave"), ("spark", r"spec|spark|ember|fleck|dot"),
         ("flash", r"impact|hit|flash|star|smack|burst|shard|glint|flare"), ("line", r"line|stab|streak|speed|spike"),
         ("glow", r"glow|bloom|light|gradient"), ("ground", r"ground|crack|floor|scar|scorch"),
         ("debris", r"rock|debris|pebble"), ("lightning", r"lightning|bolt|electr")]

def role(names_):
    t = " ".join(names_).lower()
    hits = [r for r, rx in ROLES if re.search(rx, t)]
    return "/".join(hits[:2]) or "?"

tex = collections.OrderedDict()
mesh = collections.OrderedDict()
for i in (1, 2, 3, 5, 6):
    d = json.load(open(os.path.join(HERE, f"study_{i}.json"), encoding="utf-8"))
    eff = d["name"] + ("(lower)" if d["name"] == "vfx" else "")
    for it in d["items"]:
        p = it["p"] if isinstance(it["p"], dict) else {}
        leaf = it["path"].split(".")[-1]
        if it["class"] in ("ParticleEmitter", "Beam", "Trail", "Decal"):
            t = tid(p.get("Texture"))
            if not t:
                continue
            e = tex.setdefault(t, {"effects": set(), "names": [], "cls": collections.Counter(), "le": [], "br": [],
                                   "flip": set(), "life": [], "size": [], "n": 0})
            e["n"] += 1
            e["effects"].add(eff)
            e["names"].append(leaf)
            e["cls"][it["class"]] += 1
            if isinstance(p.get("LightEmission"), (int, float)):
                e["le"].append(p["LightEmission"])
            if isinstance(p.get("Brightness"), (int, float)):
                e["br"].append(p["Brightness"])
            fl = p.get("FlipbookLayout")
            if fl and fl != "None":
                e["flip"].add(f"{fl.replace('Grid', '')}/{str(p.get('FlipbookMode', ''))}")
            if isinstance(p.get("Lifetime"), list):
                e["life"].append(p["Lifetime"][1])
            s = p.get("Size")
            if isinstance(s, list) and s:
                e["size"].append(max(k[1] for k in s))
        if it["class"] in ("MeshPart", "SpecialMesh"):
            t = tid(p.get("MeshId"))
            if t:
                e = mesh.setdefault(t, {"effects": set(), "names": [], "n": 0, "mat": set(), "tex": set()})
                e["n"] += 1
                e["effects"].add(eff)
                e["names"].append(it["path"].split(".")[-2] if it["class"] == "SpecialMesh" else leaf)
                if p.get("Material"):
                    e["mat"].add(p["Material"])

def med(xs):
    return f"{st.median(xs):g}" if xs else ""

with open(os.path.join(CAT, "study_textures.tsv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["id", "uses", "effects", "role_guess", "classes", "flipbook", "LE_values", "Br_median", "life_median",
                "size_peak_median", "emitter_names", "catalog_name", "catalog_grade"])
    for t, e in sorted(tex.items(), key=lambda kv: -kv[1]["n"]):
        les = ",".join(f"{x:g}" for x in sorted(set(e["le"])))
        w.writerow([t, e["n"], ",".join(sorted(e["effects"])), role(e["names"]),
                    ",".join(f"{k}x{v}" for k, v in e["cls"].items()), ",".join(sorted(e["flip"])), les,
                    med(e["br"]), med(e["life"]), med(e["size"]), "; ".join(sorted(set(e["names"])))[:160],
                    names.get(t, ""), grades.get(t, "")])
with open(os.path.join(CAT, "study_meshes.tsv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["id", "uses", "effects", "materials", "layer_names"])
    for t, e in sorted(mesh.items(), key=lambda kv: -kv[1]["n"]):
        w.writerow([t, e["n"], ",".join(sorted(e["effects"])), ",".join(sorted(e["mat"])),
                    "; ".join(sorted(set(e["names"])))[:160]])

# role sheets (one per role guess) and thumbnails copied into the skill
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.load_default()
out = os.path.join(CAT, "study_sheets")
os.makedirs(out, exist_ok=True)
byrole = collections.defaultdict(list)
for t, e in tex.items():
    byrole[role(e["names"]).split("/")[0]].append((t, e))

def checker(w_, h_, c=12):
    im = Image.new("RGB", (w_, h_), (40, 40, 44))
    d = ImageDraw.Draw(im)
    for y in range(0, h_, c):
        for x in range(0, w_, c):
            if (x // c + y // c) % 2:
                d.rectangle([x, y, x + c - 1, y + c - 1], fill=(62, 62, 66))
    return im

for r_, items in byrole.items():
    items.sort(key=lambda kv: -kv[1]["n"])
    for k in range(0, len(items), 40):
        chunk = items[k:k + 40]
        cols, cell = 8, 140
        rows = (len(chunk) + cols - 1) // cols
        im = Image.new("RGB", (cols * cell, rows * (cell + 30)), (24, 24, 28))
        d = ImageDraw.Draw(im)
        for j, (t, e) in enumerate(chunk):
            x, y = (j % cols) * cell, (j // cols) * (cell + 30)
            im.paste(checker(cell - 4, cell - 4), (x + 2, y + 2))
            pth = os.path.join(HERE, "thumbs", f"{t}.png")
            if os.path.exists(pth):
                th = Image.open(pth).convert("RGBA").resize((cell - 4, cell - 4))
                im.paste(th, (x + 2, y + 2), th)
            fl = next(iter(e["flip"]), "").split("/")[0]
            d.text((x + 3, y + cell - 2), f"{t} x{e['n']} {fl}"[:23], fill=(255, 220, 90), font=font)
            d.text((x + 3, y + cell + 11), e["names"][0][:22], fill=(200, 200, 200), font=font)
        im.save(os.path.join(out, f"{r_.replace('?', 'other')}_{k // 40 + 1}.png"))
print(len(tex), "textures,", len(mesh), "meshes; roles:", {k: len(v) for k, v in byrole.items()})
