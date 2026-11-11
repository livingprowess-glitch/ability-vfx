#!/usr/bin/env python
"""Pick textures and meshes from the catalog by looking at them, not by guessing.

  pick.py tex  <words...> [filters] [--top 24] [--sheet out.png]
  pick.py mesh <words...> [filters] [--top 24] [--sheet out.png]
  pick.py id   <asset_id> [...]          # full catalog row(s) for known ids
  pick.py stats                          # what the catalog holds (roles, families, counts)

Words are matched against name, look, tags, role/family, instance names and modules (all words must hit;
--not word excludes; "a|b" means either: quote it, the shell eats a bare |). Results are ranked by match quality, then by how
often the reference game uses the asset.

Texture filters:  --class PE|Beam|Trail|Decal|MeshTex   --flipbook none|2x2|4x4|8x8|any
                  --orient camera|worldup|parallel|perp  --min-uses N  --module Name
                  --min-grade A|B|C|D   (default B: textures graded C or D are hidden)

Quality grades (catalog/quality.tsv): A excellent, B good, C weak (last resort), D never use.
Duplicate uploads of the same image are collapsed onto the most-used copy (--with-copies lists them).
Textures are ranked with A above B at equal relevance. C textures appear only when fewer than 4 A/B
textures match, marked LAST RESORT; D textures never appear unless you pass --min-grade D.
Mesh filters:     --family ring|sphere|...  --material Neon|ForceField|Glass  --min-uses N  --module Name

It always writes a contact sheet PNG of the candidates (default: catalog/_picks/<kind>_<words>.png) and prints
its path. READ THAT IMAGE before choosing: the rule of this skill is that no texture or mesh id goes into an
effect unless you have looked at its thumbnail in a pick sheet and can say why it fits.
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vfxcat
from vfxcat import CAT, read_tsv

TEXT_COLS = {"tex": ["name", "look", "tags", "role", "names", "modules", "notes"],
             "mesh": ["name", "look", "tags", "family", "names", "modules", "notes", "drive"]}
WEIGHT = {"name": 6, "tags": 5, "role": 5, "family": 5, "look": 4, "names": 2, "notes": 2, "modules": 1, "drive": 1}
FLIP = {"none": "None", "2x2": "Grid2x2", "4x4": "Grid4x4", "8x8": "Grid8x8"}
ORI = {"camera": "FacingCamera", "worldup": "FacingCameraWorldUp", "parallel": "VelocityParallel", "perp": "VelocityPerpendicular"}


def load(kind):
    rows = read_tsv(os.path.join(CAT, "textures.tsv" if kind == "tex" else "meshes.tsv"))
    if not rows:
        sys.exit("catalog is empty: run tools/build_catalog.py usage / merge first")
    return rows


def score(row, kind, words):
    total = 0
    for w in words:
        neg = w.startswith("-")
        alts = [a.lower() for a in w.lstrip("-").split("|") if a]
        best = 0
        for col in TEXT_COLS[kind]:
            v = (row.get(col) or "").lower()
            for a in alts:
                if a in v:
                    exact = re.search(r"(^|[^a-z0-9])" + re.escape(a) + r"([^a-z0-9]|$)", v) is not None
                    best = max(best, WEIGHT[col] * (2 if exact else 1))
        if neg:
            if best:
                return 0
        elif not best:
            return 0
        else:
            total += best
    return total or 1


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


GRADE_BONUS = {"A": 4, "B": 0, "C": -6, "D": -20, "": -3}


def grade_of(r):
    return (r.get("grade") or "").strip().upper()[:1]


def show(kind, rows):
    for r in rows:
        if kind == "tex":
            fb = "" if r.get("flipbook") in ("None", "", None) else f" {r['flipbook']}/{r.get('flip_mode', '')}" + (f"@{r['fps']}fps" if r.get("fps") else "")
            print(f"{r['id']:>16}  {r.get('name') or '(unnamed)':<30} x{r['uses']:<4} {r['classes']:<8}{fb}"
                  f"  role={r.get('role', '')}"
                  + (f"  life~{r['life_med']}s size~{r.get('size_peak_med', '')} LE={r.get('light_emission', '')} {r.get('orientation', '')}" if r.get("life_med") else ""))
            print(f"{'':>18}look: {r.get('look', '')}  | tags: {r.get('tags', '')}")
            print(f"{'':>18}seen as: {r.get('names', '')}  | in: {r.get('modules', '')}  | colours: {r.get('colours', '')}")
            g = grade_of(r) or "?"
            tag = {"C": "  ** LAST RESORT (grade C) **", "D": "  ** DO NOT USE (grade D) **"}.get(g, "")
            print(f"{'':>18}quality {g}: {r.get('quality', '') or '-'}{tag}")
        else:
            print(f"{r['id']:>16}  {r.get('name') or '(unnamed)':<30} x{r['uses']:<4} {r['classes']:<20} family={r.get('family', '')}"
                  f"  native={r.get('native_size') or '?'}  used~{r.get('size_med', '')}  {r.get('materials', '')}"
                  f"  T~{r.get('transparency_med', '')}  source={r.get('source', '')}")
            print(f"{'':>18}look: {r.get('look', '')}  | tags: {r.get('tags', '')}  | {r.get('notes', '')}")
            print(f"{'':>18}seen as: {r.get('names', '')}  | in: {r.get('modules', '')}  | drive: {r.get('drive', '')}"
                  f"  | decal tex: {r.get('decal_textures', '')}  mesh tex: {r.get('textures', '')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["tex", "mesh", "id", "stats"])
    ap.add_argument("words", nargs="*")
    ap.add_argument("--class", dest="cls")
    ap.add_argument("--flipbook")
    ap.add_argument("--orient")
    ap.add_argument("--family")
    ap.add_argument("--material")
    ap.add_argument("--module")
    ap.add_argument("--not", dest="exclude", action="append", default=[], help="exclude assets matching this word (repeatable)")
    ap.add_argument("--min-uses", type=int, default=0)
    ap.add_argument("--with-copies", action="store_true", help="also list duplicate uploads of the same image")
    ap.add_argument("--min-grade", default="B", choices=list("ABCD"), help="lowest texture grade to show (default B)")
    ap.add_argument("--top", type=int, default=24)
    ap.add_argument("--sheet")
    o = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if o.kind == "stats":
        import collections
        for kind, col in (("tex", "role"), ("mesh", "family")):
            rows = load(kind)
            c = collections.Counter((r.get(col) or "(untagged)") for r in rows)
            print(f"{kind}: {len(rows)} assets, {sum(1 for r in rows if r.get('name'))} named")
            if kind == "tex":
                gc = collections.Counter(grade_of(r) or "?" for r in rows)
                print("  quality grades: " + ", ".join(f"{g}={gc.get(g, 0)}" for g in "ABCD?"))
            print("  " + ", ".join(f"{k}={v}" for k, v in c.most_common(40)))
        return
    if o.kind == "id":
        for kind in ("tex", "mesh"):
            hit = [r for r in load(kind) if r["id"] in o.words]
            if hit:
                show(kind, hit)
                pd = os.path.join(CAT, "_picks")
                os.makedirs(pd, exist_ok=True)
                path = os.path.join(pd, f"{kind}_id_{'_'.join(r['id'] for r in hit)[:80]}.png")
                if o.sheet:  # one file per kind, so a mixed id list cannot overwrite itself
                    root, ext = os.path.splitext(o.sheet)
                    path = f"{root}_{kind}{ext or '.png'}"
                lab = lambda r: (((grade_of(r) or "?") + " ") if kind == "tex" else "") + re.sub(r"^(pe|flip|beam|trail|decal|mesh)_", "", r.get("name") or "")
                vfxcat.contact_sheet([(r["id"], r["id"], lab(r)[:24]) for r in hit], path, cols=6, cell=170, kind=kind)
                print("\nPICK SHEET (Read this image before choosing): " + os.path.normpath(path))
        return

    kind = o.kind
    rows = load(kind)
    out = []
    for r in rows:
        if fnum(r.get("uses")) < o.min_uses:
            continue
        if o.module and o.module.lower() not in (r.get("modules") or "").lower():
            continue
        if kind == "tex":
            if o.cls and o.cls.lower() not in (r.get("classes") or "").lower():
                continue
            if o.flipbook:
                fb = r.get("flipbook") or "None"
                if o.flipbook == "any":
                    if fb == "None":
                        continue
                elif fb != FLIP.get(o.flipbook, o.flipbook):
                    continue
            if o.orient and r.get("orientation") != ORI.get(o.orient, o.orient):
                continue
            if grade_of(r) == "D" and o.min_grade != "D":
                continue
            if r.get("dup_of") and not o.with_copies:
                continue  # the same image under another id; the most-used copy is listed instead
        else:
            if o.family and o.family.lower() not in (r.get("family") or "").lower():
                continue
            if o.material and o.material.lower() not in (r.get("materials") or "").lower():
                continue
        words = o.words + ["-" + x for x in o.exclude]
        s = score(r, kind, words) if words else 1
        if s:
            bonus = GRADE_BONUS.get(grade_of(r), -3) if kind == "tex" else 0
            out.append((s + bonus, fnum(r.get("uses")), r))
    out.sort(key=lambda t: (-t[0], -t[1]))
    note = ""
    if kind == "tex":
        allowed = "ABCD"[: "ABCD".index(o.min_grade) + 1]
        good = [t for t in out if grade_of(t[2]) in allowed and grade_of(t[2]) in "AB"]
        weak = [t for t in out if grade_of(t[2]) in allowed and grade_of(t[2]) not in "AB"]
        hidden = len(out) - len(good) - len(weak)
        if o.min_grade in "AB" and len(good) < 4:
            weak = [t for t in out if grade_of(t[2]) == "C"]
            note = f" (fewer than 4 A/B matches: {len(weak)} grade-C textures added as LAST RESORT)"
            hidden = len(out) - len(good) - len(weak)
        out = good + weak
        if hidden:
            note += f"; {hidden} lower-grade matches hidden (--min-grade C or D to see them)"
    picks = [t[2] for t in out[:o.top]]
    print(f"{len(out)} match, showing {len(picks)}{note}")
    show(kind, picks)
    if picks:
        pd = os.path.join(CAT, "_picks")
        os.makedirs(pd, exist_ok=True)
        filt = [str(v) for v in (o.cls, o.flipbook, o.orient, o.family, o.material, o.module, o.min_uses or None, o.top if o.top != 24 else None) if v]
        slug = re.sub(r"[^a-z0-9]+", "_", " ".join(o.words + filt).lower()).strip("_")[:90] or "all"
        path = o.sheet or os.path.join(pd, f"{kind}_{slug}.png")
        def label(r):
            nm = re.sub(r"^(pe|flip|beam|trail|decal|mesh)_", "", r.get("name") or r.get("names") or "")
            return ((grade_of(r) or "?") + " " + nm if kind == "tex" else nm)[:24]
        items = [(r["id"], r["id"], label(r)) for r in picks]
        vfxcat.contact_sheet(items, path, cols=6, cell=170, kind=kind)
        print(f"\nPICK SHEET (Read this image before choosing): {os.path.normpath(path)}")


if __name__ == "__main__":
    main()
