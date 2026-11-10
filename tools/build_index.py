#!/usr/bin/env python
"""Merge breakdowns/_index_*.tsv into breakdowns/INDEX.md (one table per category) and report coverage.

  build_index.py [--modules _study/modules.json]
Rows: module <TAB> category <TAB> total_seconds <TAB> description <TAB> key techniques <TAB> breakdown file
"""
import collections, glob, json, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BD = os.path.join(ROOT, "breakdowns")
rows = {}
for f in sorted(glob.glob(os.path.join(BD, "_index_*.tsv"))):
    for l in open(f, encoding="utf-8"):
        a = [x.strip() for x in l.rstrip("\n").split("\t")]
        if len(a) < 4 or a[0].lower() == "module" or not a[0]:
            continue
        a += [""] * (6 - len(a))
        rows[a[0]] = a
files = {f[:-3] for f in os.listdir(BD) if f.endswith(".md")}
ORDER = ["cutscene", "transform", "aura", "beam", "projectile", "grab", "dash", "teleport", "slam", "slash", "melee",
         "hit-react", "screen", "summon", "environment", "ui", "utility", "system"]
ALIAS = {"transform": "aura / transformation", "aura": "aura / transformation", "screen": "screen effect",
         "melee": "melee strike", "system": "utility", "teleport": "dash / teleport", "dash": "dash / teleport",
         "slam": "slam / AoE", "summon": "environment / summon", "environment": "environment / summon"}


def norm(c):
    c = c.lower()
    first = c.split("+")[0].split("(")[0]
    for k in ORDER:
        if k in first:
            return ALIAS.get(k, k)
    for k in ORDER:
        if k in c:
            return ALIAS.get(k, k)
    return "other"


cats = collections.defaultdict(list)
for a in rows.values():
    cats[norm(a[1])].append(a)
out = ["# Breakdown index", "",
       f"{len(rows)} studied ability modules. `grep -i <word> breakdowns/INDEX.md` to find references by category or technique.", ""]
for c in sorted(cats, key=lambda k: -len(cats[k])):
    out += [f"## {c} ({len(cats[c])})", "", "| module | category as studied | s | what it is | techniques | file |", "|---|---|---|---|---|---|"]
    for a in sorted(cats[c], key=lambda a: a[0].lower()):
        fn = os.path.basename(a[5]) or (a[0] + ".md" if a[0] in files else "")
        out.append(f"| {a[0]} | {a[1]} | {a[2]} | {a[3].replace('|', '/')} | {a[4].replace('|', '/')} | `{fn}` |")
    out.append("")
open(os.path.join(BD, "INDEX.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
print(len(rows), "modules indexed in", len(cats), "categories")
mp = os.path.join(ROOT, "_study", "modules.json")
if os.path.exists(mp):
    miss = [m for m in json.load(open(mp)) if m not in rows]
    print("not indexed:", len(miss), miss)
