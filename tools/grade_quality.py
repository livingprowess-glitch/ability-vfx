#!/usr/bin/env python
"""Technical quality metrics for every catalog texture, measured from its 420x420 thumbnail.

  grade_quality.py metrics [--thumbs _study/thumbs420]   -> catalog/quality_metrics.tsv
  grade_quality.py sheets  [--per 30]                     -> _study/quality_sheets/q_NNN.png + .txt (for visual grading)
  grade_quality.py merge                                  -> catalog/quality.tsv (tech + visual -> final grade)
  grade_quality.py report                                 -> grade counts by role

Grades: A excellent, B good, C usable only when nothing better fits, D never use.
The tech score only catches what pixels can prove (blank, baked background, art cut at the frame edge,
dark halo from a bad cut-out, speckled alpha, faint, tiny art, too little resolution for a sharp shape).
Taste (crude shapes, compression, off-style, wrong content) comes from the visual grade in
catalog/quality_visual*.tsv. Final grade = visual grade, capped by severe technical flags.
"""
import argparse, csv, glob, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vfxcat import CAT, ROOT, read_tsv, write_tsv  # noqa: E402

SHARP_ROLES = {"sparks", "slash arc", "crescent arc", "impact star", "debris", "lightning", "ground crack",
               "speed lines", "shockwave ring", "impact flash", "blood/liquid", "fire"}
SOFT_ROLES = {"glow", "smoke", "ground dust", "aura", "noise/gradient"}
TILE_ROLES = {"beam texture", "trail texture", "noise/gradient", "mesh texture", "decal image"}
GRADES = "ABCD"
METRIC_COLS = ["id", "role", "classes", "flipbook", "tech_score", "tech_grade", "flags", "notes", "dup_of", "dup_count",
               "eff_res", "coverage", "alpha_p99", "border", "corner_alpha", "corner_lum", "halo", "speckle"]


def load_rgba(path):
    im = Image.open(path).convert("RGBA")
    if im.size != (420, 420):
        im = im.resize((420, 420), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32) / 255.0
    return a[..., :3], a[..., 3]


def lum(rgb):
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def effective_res(rgb, alpha):
    """Smallest square size the image survives a down-then-up resample at (premultiplied RMSE < 0.015).
    Low for blurry or upscaled art; also low for soft-by-design art, so only judged on sharp roles."""
    pm = np.dstack([rgb * alpha[..., None], alpha])
    src = Image.fromarray((pm * 255).astype(np.uint8), "RGBA")
    for s in (32, 48, 64, 96, 128, 192, 256):
        back = src.resize((s, s), Image.BILINEAR).resize((420, 420), Image.BILINEAR)
        err = np.sqrt(np.mean((np.asarray(back, np.float32) / 255.0 - pm) ** 2))
        if err < 0.015:
            return s
    return 420


def measure(path, row):
    rgb, alpha = load_rgba(path)
    role = row.get("role", "")
    classes = row.get("classes", "")
    flip = row.get("flipbook", "None") or "None"
    m = {"id": row["id"], "role": role, "classes": classes, "flipbook": flip}
    flags, score = [], 100
    if alpha.max() < 0.02:
        m.update(tech_score=0, tech_grade="D", flags="blank", eff_res="", coverage=0, alpha_p99=0, border=0,
                 corner_alpha=0, corner_lum=0, halo=0, speckle=0)
        return m
    l = lum(rgb)
    on = alpha > 0.05
    ys, xs = np.nonzero(on)
    coverage = (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1) / (420 * 420)
    p99 = float(np.percentile(alpha[on], 99)) if on.any() else 0.0
    c = 24
    corners = np.concatenate([alpha[:c, :c].ravel(), alpha[:c, -c:].ravel(), alpha[-c:, :c].ravel(), alpha[-c:, -c:].ravel()])
    clum = np.concatenate([l[:c, :c].ravel(), l[:c, -c:].ravel(), l[-c:, :c].ravel(), l[-c:, -c:].ravel()])
    corner_alpha = float(corners.mean())
    corner_lum = float((clum * corners).sum() / max(corners.sum(), 1e-6))
    b = 3
    ring = np.concatenate([alpha[:b].ravel(), alpha[-b:].ravel(), alpha[:, :b].ravel(), alpha[:, -b:].ravel()])
    border = float((ring > 0.3).mean())
    # dark halo: soft edge pixels much darker than the solid interior (bad cut-out of a dark background)
    interior = alpha > 0.9
    edge = (alpha > 0.1) & (alpha < 0.6)
    halo = 0.0
    if interior.sum() > 200 and edge.sum() > 200:
        halo = float(l[interior].mean() - l[edge].mean())
    # speckle: faint stray pixels far from the main shape (dirty background removal)
    from scipy import ndimage
    main = ndimage.binary_dilation(alpha > 0.25, iterations=6)
    stray = (alpha > 0.03) & (alpha < 0.25) & ~main
    speckle = float(stray.sum() / max(on.sum(), 1))
    eff = effective_res(rgb, alpha)

    # Only failures pixels can prove change the grade. Calibrated on sample sheets: the halo and speckle
    # measures fired on legitimate shaded or wispy art, and low resolution fired on small soft dots, so those
    # are recorded as notes for the visual grader, never as penalties.
    notes = []
    opaque_bg = corner_alpha > 0.85
    is_tile = role in TILE_ROLES or "Beam" in classes or "Trail" in classes
    is_flip = flip not in ("None", "")
    if opaque_bg and not is_tile:
        if corner_lum > 0.85:
            flags.append("unavailable"); score = 0      # Roblox placeholder: moderated, deleted or private asset
        elif corner_lum < 0.06:
            flags.append("black-bg"); score -= 20       # only works additively (LightEmission 1)
        else:
            flags.append("baked-bg"); score -= 45       # a visible square in the effect
    if border > 0.12 and not is_tile and not is_flip and not opaque_bg:
        flags.append("cut-at-edge"); score -= 45
    if p99 < 0.25:
        notes.append("faint")
    if coverage < 0.04 and not is_flip:
        notes.append("tiny-art")
    if role in SHARP_ROLES and not is_flip and coverage > 0.15 and eff <= 48:
        notes.append("soft-for-a-sharp-shape")
    if halo > 0.5 and l[interior].mean() > 0.6:
        notes.append("dark-edged")
    score = max(score, 0)
    grade = "A" if score >= 85 else "B" if score >= 70 else "C" if score >= 50 else "D"
    m["notes"] = ",".join(notes)
    m.update(tech_score=score, tech_grade=grade, flags=",".join(flags), eff_res=eff, coverage=round(coverage, 3),
             alpha_p99=round(p99, 2), border=round(border, 3), corner_alpha=round(corner_alpha, 2),
             corner_lum=round(corner_lum, 2), halo=round(halo, 2), speckle=round(speckle, 3))
    return m


def cmd_metrics(o):
    rows = read_tsv(os.path.join(CAT, "textures.tsv"))
    out = []
    for n, r in enumerate(rows):
        p = os.path.join(o.thumbs, r["id"] + ".png")
        if not os.path.exists(p):
            p = os.path.join(CAT, "thumbs", "tex", r["id"] + ".png")
        if not os.path.exists(p):
            out.append({"id": r["id"], "role": r.get("role", ""), "classes": r.get("classes", ""),
                        "flipbook": r.get("flipbook", ""), "tech_score": 0, "tech_grade": "D", "flags": "no-thumbnail"})
            continue
        try:
            out.append(measure(p, r))
        except Exception as e:  # noqa
            out.append({"id": r["id"], "tech_score": 0, "tech_grade": "D", "flags": f"unreadable:{e}"})
        if n % 500 == 0:
            print(f"  {n}/{len(rows)}", flush=True)
    # identical art uploaded under several ids: point every copy at the most-used one
    import hashlib
    from collections import defaultdict
    uses = {r["id"]: float(r.get("uses") or 0) for r in rows}
    groups = defaultdict(list)
    for m in out:
        p = os.path.join(o.thumbs, m["id"] + ".png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGBA").resize((64, 64))
            groups[hashlib.md5(im.tobytes()).hexdigest()].append(m["id"])
    byid = {m["id"]: m for m in out}
    for ids in groups.values():
        # a placeholder image is the same picture for every id, so one flagged copy marks the whole group
        if any("unavailable" in str(byid[i].get("flags", "")) for i in ids):
            for i in ids:
                byid[i].update(flags="unavailable", tech_score=0, tech_grade="D", dup_of="")
            continue
        if len(ids) > 1:
            canon = max(ids, key=lambda i: uses.get(i, 0))
            for i in ids:
                byid[i]["dup_count"] = len(ids)
                if i != canon:
                    byid[i]["dup_of"] = canon
    write_tsv(os.path.join(CAT, "quality_metrics.tsv"), out, METRIC_COLS)
    print("duplicate copies:", sum(1 for m in out if m.get("dup_of")))
    from collections import Counter
    print("tech grades:", dict(Counter(r["tech_grade"] for r in out)))
    fc = Counter(f for r in out for f in str(r.get("flags", "")).split(",") if f)
    print("flags:", dict(fc.most_common()))


def cmd_sheets(o):
    from PIL import ImageDraw, ImageFont
    met = {r["id"]: r for r in read_tsv(os.path.join(CAT, "quality_metrics.tsv"))}
    rows = [r for r in read_tsv(os.path.join(CAT, "textures.tsv"))
            if not met.get(r["id"], {}).get("dup_of") and met.get(r["id"], {}).get("tech_grade") != "D"]
    sd = os.path.join(ROOT, "_study", "quality_sheets")
    os.makedirs(sd, exist_ok=True)
    cell, pad, lab, cols = 210, 6, 30, 6
    try:
        font = ImageFont.truetype("arial.ttf", 12); fb = ImageFont.truetype("arialbd.ttf", 14)
    except OSError:
        font = fb = ImageFont.load_default()
    chk = Image.new("RGB", (cell, cell), (60, 60, 66))
    cd = ImageDraw.Draw(chk)
    q = cell // 7
    for y in range(7):
        for x in range(7):
            if (x + y) % 2:
                cd.rectangle([x * q, y * q, x * q + q - 1, y * q + q - 1], fill=(92, 92, 100))
    for s in range(0, len(rows), o.per):
        chunk = rows[s:s + o.per]
        nr = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (cell + pad) + pad, nr * (cell + lab + pad) + pad), (20, 20, 24))
        dr = ImageDraw.Draw(sheet)
        lines = []
        for k, r in enumerate(chunk):
            num = s + k + 1
            x = pad + (k % cols) * (cell + pad); y = pad + (k // cols) * (cell + lab + pad)
            sheet.paste(chk, (x, y))
            p = os.path.join(o.thumbs, r["id"] + ".png")
            if not os.path.exists(p):
                p = os.path.join(CAT, "thumbs", "tex", r["id"] + ".png")
            if os.path.exists(p):
                im = Image.open(p).convert("RGBA").resize((cell, cell), Image.LANCZOS)
                sheet.paste(im, (x, y), im)
            else:
                dr.text((x + 6, y + 6), "no thumbnail", fill=(255, 150, 90), font=font)
            m = met.get(r["id"], {})
            dr.text((x + 2, y + cell + 1), f"#{num}  tech {m.get('tech_grade', '?')}", fill=(255, 235, 140), font=fb)
            dr.text((x + 2, y + cell + 16), ",".join(v for v in (m.get("flags"), m.get("notes")) if v)[:32] or "-", fill=(255, 140, 140) if m.get("flags") else (170, 170, 180), font=font)
            lines.append(f"{num}\t{r['id']}\t{r.get('name', '')}\trole={r.get('role', '')}\tflipbook={r.get('flipbook', '')}"
                         f"\tclasses={r.get('classes', '')}\tuses={r.get('uses', '')}\ttech={m.get('tech_grade', '')}"
                         f"\tflags={m.get('flags', '')} notes={m.get('notes', '')}\teff_res={m.get('eff_res', '')}\tlook={r.get('look', '')}")
        n = s // o.per + 1
        sheet.save(os.path.join(sd, f"q_{n:03d}.png"), optimize=True)
        with open(os.path.join(sd, f"q_{n:03d}.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    print(len(rows), "textures ->", (len(rows) + o.per - 1) // o.per, "sheets in", sd)


def worse(a, b):
    return a if GRADES.index(a) >= GRADES.index(b) else b


def cmd_merge(o):
    met = {r["id"]: r for r in read_tsv(os.path.join(CAT, "quality_metrics.tsv"))}
    vis = {}
    for fn in sorted(glob.glob(os.path.join(CAT, "quality_visual*.tsv"))):
        for r in read_tsv(fn):
            if r.get("id") and (r.get("grade") or "").strip().upper()[:1] in GRADES:
                vis[r["id"].strip()] = r
    out = []
    for i in vis:  # graded by eye but never measured (assets added after the metrics run)
        if i not in met:
            met[i] = {"id": i, "tech_grade": "", "tech_score": "", "flags": ""}
    for i, m in met.items():
        v = vis.get(i, {})
        vg = (v.get("grade") or "").strip().upper()[:1]
        flags = [f for f in (m.get("flags") or "").split(",") if f]
        cap = "A"
        if any(f in flags for f in ("blank", "no-thumbnail", "unavailable")) or any(f.startswith("unreadable") for f in flags):
            cap = "D"
        elif "baked-bg" in flags or "cut-at-edge" in flags:
            cap = "C"
        elif "black-bg" in flags:
            cap = "B"
        if not v and m.get("dup_of"):
            v = vis.get(m["dup_of"], {})
            vg = (v.get("grade") or "").strip().upper()[:1]
        if vg:
            final = worse(vg, cap)
            source = "visual" + ("+capped" if final != vg else "")
        else:
            final = worse(m.get("tech_grade") or "C", cap)
            source = "tech-only"
        out.append({"id": i, "grade": final, "visual_grade": vg, "tech_grade": m.get("tech_grade", ""),
                    "tech_score": m.get("tech_score", ""), "flags": ",".join(flags), "notes": m.get("notes", ""),
                    "dup_of": m.get("dup_of", ""),
                    "reason": (v.get("reason") or "").strip(), "source": source})
    write_tsv(os.path.join(CAT, "quality.tsv"), out,
              ["id", "grade", "visual_grade", "tech_grade", "tech_score", "flags", "notes", "dup_of", "reason", "source"])
    from collections import Counter
    print("final:", dict(sorted(Counter(r["grade"] for r in out).items())), "| visual graded:", sum(1 for r in out if r["visual_grade"]),
          "| capped:", sum(1 for r in out if r["source"] == "visual+capped"))


def cmd_report(o):
    from collections import Counter, defaultdict
    q = {r["id"]: r for r in read_tsv(os.path.join(CAT, "quality.tsv"))}
    by = defaultdict(Counter)
    for r in read_tsv(os.path.join(CAT, "textures.tsv")):
        by[r.get("role") or "?"][q.get(r["id"], {}).get("grade", "?")] += 1
    for role, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
        print(f"{role:<18} " + "  ".join(f"{g}={c.get(g, 0):>4}" for g in "ABCD"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["metrics", "sheets", "merge", "report"])
    ap.add_argument("--thumbs", default=os.path.join(ROOT, "_study", "thumbs420"))
    ap.add_argument("--per", type=int, default=30)
    o = ap.parse_args()
    {"metrics": cmd_metrics, "sheets": cmd_sheets, "merge": cmd_merge, "report": cmd_report}[o.cmd](o)


if __name__ == "__main__":
    main()
