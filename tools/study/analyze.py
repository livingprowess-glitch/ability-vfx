"""Aggregate particle statistics across workspace.study and write per-effect emitter tables."""
import json, re, csv, statistics as st, collections, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CAT = r"C:\Users\osaya\.claude\skills\ability-vfx\catalog"
files = [f"study_{i}.json" for i in (1, 2, 3, 5, 6)]

def tid(t):
    m = re.search(r"(\d{5,})", str(t or ""))
    return m.group(1) if m else ""

# catalog
cat = {}
with open(os.path.join(CAT, "textures.tsv"), encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        cat[r.get("id") or r.get("asset_id") or ""] = r
qual = {}
qp = os.path.join(CAT, "quality.tsv")
if os.path.exists(qp):
    with open(qp, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            qual[r.get("id") or ""] = r.get("grade") or r.get("quality") or ""

def seqs(s):
    return s if isinstance(s, list) else []

def fmt_ns(s):
    s = seqs(s)
    if not s:
        return "-"
    return " ".join(f"{k[0]:g}:{k[1]:g}" + (f"±{k[2]:g}" if len(k) > 2 and k[2] else "") for k in s)

def fmt_cs(s):
    s = seqs(s)
    if not s:
        return "-"
    out = []
    for k in s:
        out.append(f"{k[0]:g}{k[1]}")
    # compress identical colours
    if len({k[1] for k in s}) == 1:
        return s[0][1]
    return " ".join(out)

def r(v):
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return f"{v[0]:g}" if v[0] == v[1] else f"{v[0]:g}-{v[1]:g}"
    return str(v)

agg = collections.defaultdict(list)
tex_use = collections.Counter()
tex_ctx = collections.defaultdict(list)
md = []
for fn in files:
    d = json.load(open(os.path.join(HERE, fn), encoding="utf-8"))
    name = d["name"]
    ems = [i for i in d["items"] if i["class"] == "ParticleEmitter"]
    md.append(f"\n## {name} ({len(ems)} emitters)\n")
    md.append("| path | tex | flip | LE | Br | life | count/rate | size | transp | speed/drag | orient | Z | colour | attrs |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for e in ems:
        p, a = e["p"], e.get("a") or {}
        t = tid(p.get("Texture"))
        tex_use[t] += 1
        g = qual.get(t, "?" if t not in cat else "")
        tex_ctx[t].append(e["path"].split(".")[-1])
        fl = p.get("FlipbookLayout", "None")
        flip = "" if fl == "None" else f"{fl.replace('Grid','')}/{p.get('FlipbookMode','')[:4]}@{r(p.get('FlipbookFramerate'))}"
        life = p.get("Lifetime")
        cnt = a.get("EmitCount", "")
        rate = p.get("Rate")
        cr = f"n{cnt}" if cnt != "" else ""
        if a.get("EmitDuration"):
            cr += f" r{rate}x{a.get('EmitDuration')}s"
        if a.get("EmitDelay"):
            cr += f" d{a.get('EmitDelay')}"
        attrs = ",".join(f"{k}={v}" for k, v in a.items() if k not in ("EmitCount", "EmitDelay", "EmitDuration"))[:60]
        md.append("| " + " | ".join([
            e["path"].replace(name + ".", "", 1), f"{t}{('['+g+']') if g else ''}", flip,
            str(p.get("LightEmission")), str(p.get("Brightness")), r(life), cr,
            fmt_ns(p.get("Size")), fmt_ns(p.get("Transparency")), f"{r(p.get('Speed'))}/{p.get('Drag')}",
            str(p.get("Orientation", ""))[:6], str(p.get("ZOffset")), fmt_cs(p.get("Color")), attrs]) + " |")
        # aggregates
        for k in ("LightEmission", "Brightness", "ZOffset", "Drag", "LightInfluence"):
            if isinstance(p.get(k), (int, float)):
                agg[k].append(p[k])
        if isinstance(life, list):
            agg["life_max"].append(life[1])
        ts = seqs(p.get("Transparency"))
        if ts:
            agg["transp_start"].append(ts[0][1])
            agg["transp_min"].append(min(k[1] for k in ts))
            agg["transp_keys"].append(len(ts))
        ss = seqs(p.get("Size"))
        if ss:
            mx = max(k[1] for k in ss)
            agg["size_peak"].append(mx)
            agg["size_keys"].append(len(ss))
            if mx > 0:
                agg["size_start_ratio"].append(ss[0][1] / mx)
                agg["size_end_ratio"].append(ss[-1][1] / mx)
        agg["orient_" + str(p.get("Orientation"))].append(1)
        agg["flip_" + str(fl)].append(1)
        if isinstance(cnt, (int, float)):
            agg["emitcount"].append(cnt)
        agg["lockedtopart_" + str(p.get("LockedToPart"))].append(1)
        if p.get("Squash") and any(abs(k[1]) > 0.01 for k in seqs(p.get("Squash"))):
            agg["squash_used"].append(1)

def q(xs):
    xs = sorted(xs)
    if not xs:
        return "-"
    n = len(xs)
    return f"n={n} p10={xs[n//10]:g} p50={xs[n//2]:g} p90={xs[(9*n)//10]:g} min={xs[0]:g} max={xs[-1]:g}"

summ = ["# Workspace.study particle aggregates\n"]
for k in sorted(agg):
    v = agg[k]
    if k.startswith(("orient_", "flip_", "lockedtopart_")) or k == "squash_used":
        summ.append(f"- {k}: {len(v)}")
    else:
        summ.append(f"- {k}: {q(v)}")
le = collections.Counter(round(x, 1) for x in agg["LightEmission"])
summ.append("- LightEmission values: " + ", ".join(f"{k:g}x{c}" for k, c in le.most_common(15)))
summ.append(f"\n## Textures: {len(tex_use)} distinct; in catalog: {sum(1 for t in tex_use if t in cat)}\n")
summ.append("| tex | uses | grade | catalog name | names in study |")
summ.append("|---|---|---|---|---|")
for t, c in tex_use.most_common():
    row = cat.get(t, {})
    nm = row.get("name") or row.get("visual_name") or ""
    summ.append(f"| {t} | {c} | {qual.get(t,'')} | {nm} | {', '.join(sorted(set(tex_ctx[t])))[:80]} |")
open(os.path.join(HERE, "aggregates.md"), "w", encoding="utf-8").write("\n".join(summ))
open(os.path.join(HERE, "emitter_tables.md"), "w", encoding="utf-8").write("\n".join(md))
print("\n".join(summ[:40]))
print("... textures:", len(tex_use), "not in catalog:", [t for t in tex_use if t not in cat][:80])
