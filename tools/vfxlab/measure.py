"""VFXLab measurements: turn a recording into numbers a build can be held to, and hold a build to a reference.

measure(name)  -> out/NAME/metrics.json, timeline.png, keyframes.png (large crops around the effect, not thumbnails)
match(build, ref, ...) -> out/match__BUILD__REF/match.txt (PASS/FAIL per check) + side_by_side.png (large key frames)

Units: sizes in studs at the anchor's depth (the character for builds, the effect for references), and in
character heights. Shares (bright/dark/blown) are fractions of the effect's own pixels, so they do not depend on
how big the effect is on screen.
"""
import csv, glob, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SKILL = os.path.dirname(os.path.dirname(HERE))
TARGETS = os.path.join(SKILL, "catalog", "style_targets.tsv")


def _np():
    import numpy as np
    from PIL import Image
    return np, Image


def _load(p, scale=0.5):
    np, Image = _np()
    im = Image.open(p).convert("RGB")
    if scale == 0.5:
        im = im.reduce(2)  # box filter: several times faster than resize and enough for masks and colour stats
    elif scale != 1:
        im = im.resize((int(im.width * scale), int(im.height * scale)))
    return np.asarray(im).astype(np.int16)


def _studs_per_half_px(info):
    """studs per half-res pixel at the anchor's depth; markers sit 8 px in from both viewport sides"""
    ci = info.get("caminfo")
    if not ci or not ci.get("anchor") or not ci.get("cam"):
        return None, 5.0
    x0, _, x1, _ = info["crop"]
    span_half = (x1 / 2 - 4) - (x0 / 2 + 4)
    half_per_vp = span_half / max(1.0, ci["vw"] - 16)
    depth = math.dist(ci["cam"], ci["anchor"])
    studs_per_vp = 2 * depth * math.tan(math.radians(ci["fov"]) / 2) / ci["vh"]
    return studs_per_vp / half_per_vp, float(ci.get("characterHeight") or 5.0)


def series(name, window=None):
    """per-frame measurements of one recording (frames from the fire marker), optionally within (t0, t1) seconds"""
    np, _ = _np()
    d = os.path.join(OUT, name)
    info = json.load(open(os.path.join(d, "info.json")))
    files = (sorted(glob.glob(os.path.join(d, "frames", "*.bmp"))) or sorted(glob.glob(os.path.join(d, "frames", "*.png"))))
    i0 = info["t0_frame"]
    slowmo = float(info.get("slowmo") or 1.0)
    base = np.median(np.stack([_load(f) for f in files[max(0, i0 - 8):max(1, i0 - 2)]]), axis=0)
    x0, y0, x1, y1 = (v // 2 for v in info["crop"])
    spp, char_h = _studs_per_half_px(info)
    rows = []
    seq = files[i0:]
    picks = [k for k in range(len(seq)) if not window or window[0] <= k / 60.0 * slowmo <= window[1]]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:  # decoding dominates; PIL releases the GIL while decoding
        loaded = dict(zip(picks, ex.map(lambda k: _load(seq[k])[y0:y1, x0:x1], picks)))
    for k, f in enumerate(seq):
        t = k / 60.0 * slowmo
        if k not in loaded:
            continue
        a = loaded.pop(k)
        b = base[y0:y1, x0:x1]
        m = np.abs(a - b).sum(axis=2) > 60
        if k < 20:  # the sync markers are not the effect
            m &= ~((a[:, :, 0] > 170) & (a[:, :, 2] > 170) & (a[:, :, 1] < 110))
        n = int(m.sum())
        r = {"t": t, "file": f, "cov": n / m.size, "n": n}
        if n > 40:
            px = a[m].astype(np.float32)
            y = 0.299 * px[:, 0] + 0.587 * px[:, 1] + 0.114 * px[:, 2]
            mx, mn = px.max(axis=1), px.min(axis=1)
            sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
            lit = y > 45
            ys, xs = np.nonzero(m)
            w = np.percentile(xs, 98) - np.percentile(xs, 2)
            h = np.percentile(ys, 98) - np.percentile(ys, 2)
            colourful = lit & (sat > 0.35)
            hue = None
            if colourful.sum() > 20:
                p = px[colourful]
                R, G, B = p[:, 0], p[:, 1], p[:, 2]
                ang = np.arctan2(np.sqrt(3) * (G - B), 2 * R - G - B)
                hue = (math.degrees(math.atan2(np.sin(ang).mean(), np.cos(ang).mean())) + 360) % 360
            r.update({
                "blown": float(((px > 235).all(axis=1)).mean()),
                # value (strongest channel), not luma: a saturated purple glow at full value is bright
                "dark": float((mx < 50).mean()),
                "bright": float((mx > 220).mean()),
                "sat": float(sat[lit].mean()) if lit.any() else 0.0,
                "hue": hue,
                "mass": float(y.sum() / m.size),
                "w_px": float(w), "h_px": float(h),
                "box": [int(np.percentile(xs, 2)), int(np.percentile(ys, 2)), int(np.percentile(xs, 98)),
                        int(np.percentile(ys, 98))],
            })
            if spp:
                r["w_studs"], r["h_studs"] = w * spp, h * spp
        rows.append(r)
    return info, rows, spp, char_h


def composition(name, rows, spp):
    """taste measurements at the hit frame (the frame with the most light) and over the whole effect:
    hierarchy (separate bright spots, how much the biggest dominates), value structure (dark / mid / bright and
    whether the dark frames the bright or sits on it), shape language (distinct shapes, how thin, how sharp the
    edges), rhythm (build-up / hold / fade) and restraint (distinct hues)"""
    np, _ = _np()
    from scipy import ndimage as ndi
    act = [r for r in rows if r["cov"] > 0.004 and "mass" in r]
    if not act:
        return {}
    d = os.path.join(OUT, name)
    info = json.load(open(os.path.join(d, "info.json")))
    files = (sorted(glob.glob(os.path.join(d, "frames", "*.bmp"))) or sorted(glob.glob(os.path.join(d, "frames", "*.png"))))
    i0 = info["t0_frame"]
    base = np.median(np.stack([_load(f) for f in files[max(0, i0 - 8):max(1, i0 - 2)]]), axis=0)
    x0, y0, x1, y1 = (v // 2 for v in info["crop"])
    hit = max(act, key=lambda r: r["mass"])
    a = _load(hit["file"])[y0:y1, x0:x1].astype(np.float32)
    b = base[y0:y1, x0:x1].astype(np.float32)
    m = np.abs(a - b).sum(axis=2) > 60
    m &= ~((a[:, :, 0] > 170) & (a[:, :, 2] > 170) & (a[:, :, 1] < 110))  # the sync markers are not the effect
    mx = a.max(axis=2)
    out = {"t_hit": round(hit["t"], 3)}
    boxes = [r["box"] for r in act if "box" in r]
    if boxes:
        out["union_box"] = [min(q[0] for q in boxes), min(q[1] for q in boxes), max(q[2] for q in boxes),
                            max(q[3] for q in boxes)]
    eff = int(m.sum())
    if eff < 40:
        return out
    # hierarchy: bright = the top of the effect's value range (within 12 % of its brightest, and above 200)
    top = np.percentile(mx[m], 99)
    bright = m & (mx >= max(200, top * 0.88))
    lab, n = ndi.label(ndi.binary_opening(bright, iterations=1))
    sizes = np.bincount(lab.ravel())[1:] if n else np.array([])
    keep = sizes[sizes >= max(6, eff * 0.002)] if n else sizes
    out["bright_spots"] = int(len(keep))
    out["bright_dominance"] = round(float(keep.max() / keep.sum()), 3) if len(keep) else 0.0
    # value structure at the hit
    dark = m & (mx < 60)
    hi = m & (mx > 220)
    out["hit_dark"] = round(float(dark.sum() / eff), 3)
    out["hit_bright"] = round(float(hi.sum() / eff), 3)
    out["hit_mid"] = round(1 - out["hit_dark"] - out["hit_bright"], 3)
    # dark role: dark pixels in a band around the bright core (framing it) vs on the core's own area
    core = ndi.binary_fill_holes(ndi.binary_closing(m & (mx > 160), iterations=3))
    ring = ndi.binary_dilation(core, iterations=max(4, int(0.04 * max(m.shape)))) & ~core
    if dark.sum() > 20:
        out["dark_framing"] = round(float((dark & ring).sum() / dark.sum()), 3)
        out["dark_on_core"] = round(float((dark & core).sum() / dark.sum()), 3)
    # shape language over the effect mask at the hit
    # (on the readable shapes: value above 120, so faint haze does not merge everything into one blob)
    lab2, _n2 = ndi.label(ndi.binary_opening(m & (mx > 120), iterations=1))
    shapes, thin, solid = 0, [], []
    for i, sl in enumerate(ndi.find_objects(lab2), start=1):
        if sl is None:
            continue
        comp = lab2[sl] == i
        area = int(comp.sum())
        if area < max(10, eff * 0.003):
            continue
        shapes += 1
        ys, xs = np.nonzero(comp)
        if len(xs) > 5:
            ev = np.linalg.eigvalsh(np.cov(np.vstack([xs, ys])))
            thin.append(float(np.sqrt(max(ev[1], 1e-6) / max(ev[0], 1e-6))))
        solid.append(float(area / comp.size))
    out["shapes"] = shapes
    out["elongation"] = round(float(np.median(thin)), 2) if thin else 0.0  # 1 = round blob, 5+ = streak / sliver
    out["solidity"] = round(float(np.median(solid)), 2) if solid else 0.0  # low = spiky / ragged, high = fat
    # edge sharpness: luminance gradient across the effect's outline (high = crisp cut shapes, low = soft glow)
    lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    gy, gx = np.gradient(lum)
    edge = ndi.binary_dilation(m) & ~ndi.binary_erosion(m)
    out["edge_sharpness"] = round(float(np.hypot(gx, gy)[edge].mean()), 1) if edge.any() else 0.0
    # rhythm from the light curve
    mass = np.array([r["mass"] for r in act])
    t = np.array([r["t"] for r in act])
    pk = mass.max()
    hold = t[mass >= 0.8 * pk]
    t0, t1, tp = t[0], t[-1], t[int(mass.argmax())]
    total = max(t1 - t0, 1e-3)
    out["buildup_share"] = round(float((tp - t0) / total), 3)
    out["hold_s"] = round(float(hold[-1] - hold[0]), 3) if len(hold) else 0.0
    out["fade_share"] = round(float((t1 - tp) / total), 3)
    # restraint: distinct hues (30-degree bins holding >= 6 % of the coloured pixels) at the hit
    px = a[m]
    R, G, B = px[:, 0], px[:, 1], px[:, 2]
    mxp, mnp = px.max(axis=1), px.min(axis=1)
    col = (mxp > 60) & ((mxp - mnp) / np.maximum(mxp, 1) > 0.3)
    if col.sum() > 20:
        ang = (np.degrees(np.arctan2(np.sqrt(3) * (G - B), 2 * R - G - B)) + 360) % 360
        hist = np.bincount((ang[col] // 30).astype(int) % 12, minlength=12) / col.sum()
        out["hue_count"] = int((hist >= 0.06).sum())
    else:
        out["hue_count"] = 0
    return out


COMP_KEYS = ("t_hit", "bright_spots", "bright_dominance", "hit_dark", "hit_mid", "hit_bright", "dark_framing",
             "dark_on_core", "shapes", "elongation", "solidity", "edge_sharpness", "buildup_share", "hold_s",
             "fade_share", "hue_count")


def composition_checks(B, R, row):
    if not ("bright_spots" in B and "bright_spots" in R):
        return
    row("hierarchy", B["bright_spots"] <= R["bright_spots"] + 1 and B["bright_dominance"] >= R["bright_dominance"] - 0.2,
        f"build {B['bright_spots']} bright spots, the biggest holds {B['bright_dominance'] * 100:.0f}% of the bright "
        f"area vs base {R['bright_spots']} / {R['bright_dominance'] * 100:.0f}% (one clear brightest element)")
    row("value@hit", abs(B["hit_dark"] - R["hit_dark"]) <= 0.15 and abs(B["hit_bright"] - R["hit_bright"]) <= 0.15,
        f"build dark/mid/bright {B['hit_dark'] * 100:.0f}/{B['hit_mid'] * 100:.0f}/{B['hit_bright'] * 100:.0f}% vs base "
        f"{R['hit_dark'] * 100:.0f}/{R['hit_mid'] * 100:.0f}/{R['hit_bright'] * 100:.0f}%")
    if "dark_on_core" in B:
        base_core = R.get("dark_on_core", 0.0)
        row("dark role", B["dark_on_core"] <= base_core + 0.2,
            f"build dark on the bright core {B['dark_on_core'] * 100:.0f}% (framing it {B.get('dark_framing', 0) * 100:.0f}%) "
            f"vs base {base_core * 100:.0f}% (framing {R.get('dark_framing', 0) * 100:.0f}%)")
    row("shapes", abs(B["elongation"] - R["elongation"]) <= max(1.0, R["elongation"] * 0.4)
        and abs(B["solidity"] - R["solidity"]) <= 0.2,
        f"build {B['shapes']} shapes, elongation {B['elongation']}, solidity {B['solidity']} vs base {R['shapes']}, "
        f"{R['elongation']}, {R['solidity']} (elongation 1 = round, 5+ = streak; low solidity = spiky)")
    row("edges", B["edge_sharpness"] >= R["edge_sharpness"] * 0.6,
        f"build edge sharpness {B['edge_sharpness']} vs base {R['edge_sharpness']} (crisp cut vs soft glow)")
    row("rhythm", abs(B["buildup_share"] - R["buildup_share"]) <= 0.2 and abs(B["fade_share"] - R["fade_share"]) <= 0.2,
        f"build build-up/fade {B['buildup_share'] * 100:.0f}/{B['fade_share'] * 100:.0f}% of its life, hold {B['hold_s']} s "
        f"vs base {R['buildup_share'] * 100:.0f}/{R['fade_share'] * 100:.0f}%, hold {R['hold_s']} s")
    row("restraint", B.get("hue_count", 0) <= R.get("hue_count", 0) + 1,
        f"build {B.get('hue_count')} hues at the hit vs base {R.get('hue_count')}")


def summarise(rows, spp, char_h):
    act = [r for r in rows if r["cov"] > 0.004 and "blown" in r]
    if not act:
        return {"active": False}
    wsum = sum(r["n"] for r in act)

    def wmean(key):
        return sum(r[key] * r["n"] for r in act) / wsum
    t_first, t_last = act[0]["t"], act[-1]["t"]
    peak = max(rows, key=lambda r: r["cov"])
    out = {
        "active": True,
        "t_first": round(t_first, 3), "t_last": round(t_last, 3), "duration": round(t_last - t_first, 3),
        "peak_cov": round(peak["cov"], 3), "t_peak_cov": round(peak["t"], 3),
        "bright": round(wmean("bright"), 3), "dark": round(wmean("dark"), 3), "blown": round(wmean("blown"), 3),
        "sat": round(wmean("sat"), 3),
        "blown_seconds": round(sum(1 for r in act if r["blown"] * r["cov"] > 0.03) / 60.0, 3),
    }
    hues = [(r["hue"], r["n"]) for r in act if r.get("hue") is not None]
    if hues:
        s = sum(math.sin(math.radians(h)) * n for h, n in hues)
        c = sum(math.cos(math.radians(h)) * n for h, n in hues)
        out["hue"] = round((math.degrees(math.atan2(s, c)) + 360) % 360, 1)
    if spp:
        sizes = sorted(max(r["w_studs"], r["h_studs"]) for r in act)
        out["size_studs_max"] = round(sizes[int(len(sizes) * 0.95) - 1 if len(sizes) > 1 else 0], 2)
        out["size_studs_med"] = round(sizes[len(sizes) // 2], 2)
        out["size_chars_max"] = round(out["size_studs_max"] / char_h, 2)
        out["size_chars_med"] = round(out["size_studs_med"] / char_h, 2)
    # flicker: the effect's light drops below 45 % of its recent level and comes back within 8 frames (133 ms):
    # a strobe nobody authored (an unloaded flipbook frame, an opaque dark frame, a mesh blinking)
    mass = [r.get("mass", 0.0) for r in rows]
    top = max(mass) or 1
    events, i = [], 4
    while i < len(mass) - 1:
        ref = sorted(mass[i - 4:i])[2]
        if ref > 0.2 * top and mass[i] < 0.45 * ref:
            back = [j for j in range(i + 1, min(len(mass), i + 9)) if mass[j] > 0.8 * ref]
            if back:
                events.append(round(rows[i]["t"], 3))
                i = back[0] + 1
                continue
        i += 1
    # Studio's real frame rate during the clip: repeated identical frames mean it rendered slower than 60 fps, and
    # every timing and flicker number above is then unreliable
    live = [r for r in rows if act[0]["t"] <= r["t"] <= act[-1]["t"]]
    same = sum(1 for a, b in zip(live, live[1:]) if a.get("mass") == b.get("mass") and a["cov"] == b["cov"])
    out["render_fps"] = round(60 * (1 - same / max(1, len(live) - 1)), 1)
    if out["render_fps"] < 40:
        out["WARNING"] = f"Studio rendered ~{out['render_fps']} fps: close other work and re-record"
    out["flicker_events"] = len(events)
    out["flicker_at"] = events[:12]
    return out


def keyframes(name, rows, out_path, label, w=560, picks=(0.04, 0.16, 0.3, 0.45, 0.62, 0.8)):
    """large crops around the effect (its union box over the active window) at fractions of its active time"""
    from PIL import Image, ImageDraw
    act = [r for r in rows if r["cov"] > 0.004 and "box" in r]
    if not act:
        return []
    bx0 = min(r["box"][0] for r in act) * 2
    by0 = min(r["box"][1] for r in act) * 2
    bx1 = max(r["box"][2] for r in act) * 2
    by1 = max(r["box"][3] for r in act) * 2
    info = json.load(open(os.path.join(OUT, name, "info.json")))
    cx0, cy0, cx1, cy1 = info["crop"]
    pw, ph = (bx1 - bx0) * 0.15 + 20, (by1 - by0) * 0.15 + 20
    x0, y0 = max(0, bx0 - pw), max(0, by0 - ph)
    x1, y1 = min(cx1 - cx0, bx1 + pw), min(cy1 - cy0, by1 + ph)
    # never tighter than a quarter of the viewport: the character and floor must stay in the shot for scale
    minw, minh = (cx1 - cx0) / 4, (cy1 - cy0) / 4
    if x1 - x0 < minw:
        c = (x0 + x1) / 2
        x0, x1 = max(0, c - minw / 2), min(cx1 - cx0, c + minw / 2)
    if y1 - y0 < minh:
        c = (y0 + y1) / 2
        y0, y1 = max(0, c - minh / 2), min(cy1 - cy0, c + minh / 2)
    t0, t1 = act[0]["t"], act[-1]["t"]
    tiles = []
    for f in picks:
        tt = t0 + (t1 - t0) * f
        r = min(act, key=lambda q: abs(q["t"] - tt))
        im = Image.open(r["file"]).convert("RGB").crop((cx0 + x0, cy0 + y0, cx0 + x1, cy0 + y1))
        im = im.resize((w, int(w * im.height / max(1, im.width))))
        d = ImageDraw.Draw(im)
        txt = f"{label}  {r['t'] * 1000:.0f} ms"
        if "w_studs" in r:
            txt += f"  {max(r['w_studs'], r['h_studs']):.1f} st"
        txt += f"  bright {r['bright'] * 100:.0f}% dark {r['dark'] * 100:.0f}% blown {r['blown'] * 100:.0f}%"
        d.rectangle((0, 0, w, 16), fill=(0, 0, 0))
        d.text((4, 2), txt, fill=(255, 220, 90))
        tiles.append(im)
    if out_path:
        H = sum(t.height for t in tiles[:3])
        sheet = Image.new("RGB", (w * 2, max(H, sum(t.height for t in tiles[3:]))), (18, 18, 22))
        y = 0
        for t in tiles[:3]:
            sheet.paste(t, (0, y))
            y += t.height
        y = 0
        for t in tiles[3:]:
            sheet.paste(t, (w, y))
            y += t.height
        sheet.save(out_path)
    return tiles


def timeline(rows, out_path, title):
    from PIL import Image, ImageDraw
    W, H, P = 900, 340, 40
    im = Image.new("RGB", (W, H), (18, 18, 22))
    d = ImageDraw.Draw(im)
    d.text((P, 8), title, fill=(220, 220, 220))
    tmax = max((r["t"] for r in rows), default=1) or 1
    mmax = max((r.get("mass", 0) for r in rows), default=1) or 1
    smax = max((max(r.get("w_studs", 0), r.get("h_studs", 0)) for r in rows), default=1) or 1
    lines = {"coverage": ([r["cov"] for r in rows], 1.0, (255, 200, 80)),
             "light (mass)": ([r.get("mass", 0) / mmax for r in rows], 1.0, (240, 240, 240)),
             "dark share": ([r.get("dark", 0) for r in rows], 1.0, (150, 90, 255)),
             "blown share": ([r.get("blown", 0) for r in rows], 1.0, (255, 90, 90)),
             f"size (max {smax:.0f} st)": ([max(r.get("w_studs", 0), r.get("h_studs", 0)) / smax for r in rows], 1.0,
                                           (90, 200, 255))}
    for k, (label, (vals, _, col)) in enumerate(lines.items()):
        pts = [(P + r["t"] / tmax * (W - 2 * P), H - P - v * (H - 2 * P)) for r, v in zip(rows, vals)]
        if len(pts) > 1:
            d.line(pts, fill=col, width=2)
        d.text((W - P - 190, P + 14 * k), label, fill=col)
    d.text((W - P - 60, H - P + 8), f"{tmax:.2f} s", fill=(140, 140, 140))
    im.save(out_path)


def measure(name, window=None):
    info, rows, spp, char_h = series(name, window)
    s = summarise(rows, spp, char_h)
    if s.get("active"):
        s.update(composition(name, rows, spp))
    s["name"] = name
    s["camera"] = info.get("camera")
    s["study"] = info.get("study")
    s["window"] = window
    d = os.path.join(OUT, name)
    json.dump(s, open(os.path.join(d, "metrics.json"), "w"), indent=1)
    timeline(rows, os.path.join(d, "timeline.png"), f"{name}: coverage, light, dark, blown, size")
    keyframes(name, rows, os.path.join(d, "keyframes.png"), name)
    return s


def role_target(role):
    if not os.path.exists(TARGETS):
        return None
    rows = [r for r in csv.DictReader(open(TARGETS, encoding="utf-8"), delimiter="\t") if r["role"] == role]
    vals = sorted(float(r["size_studs_max"]) for r in rows if r.get("size_studs_max"))
    if not vals:
        return None
    return {"role": role, "n": len(vals), "median": vals[len(vals) // 2], "lo": vals[0], "hi": vals[-1]}


# tolerances: how far a build may sit from its base reference before the check fails
TOL = {"size": (0.7, 1.4), "duration": (0.6, 1.6), "bright": 0.15, "dark": 0.15, "blown_over": 0.04, "sat": 0.15,
       "flicker_over": 1, "cov": (0.5, 1.7)}


def match(build, ref, build_win=None, ref_win=None, role=None):
    from PIL import Image, ImageDraw
    bi, brows, bspp, bch = series(build, build_win)
    ri, rrows, rspp, rch = series(ref, ref_win)
    B, R = summarise(brows, bspp, bch), summarise(rrows, rspp, rch)
    lines, fails = [], 0

    def row(check, ok, detail):
        nonlocal fails
        fails += 0 if ok else 1
        lines.append(f"{'PASS' if ok else 'FAIL'}  {check:<10} {detail}")
    if not (B.get("active") and R.get("active")):
        return "nothing measurable in one of the recordings (no effect pixels)"
    # size: against the role's target when the base comes from another role (context), else against the base
    tgt = role_target(role) if role else None
    if "size_studs_max" in B and (tgt or "size_studs_max" in R):
        if tgt:
            # a role spans a range in the references: inside it (with a little margin) passes
            lo, hi = tgt["lo"] * 0.8, tgt["hi"] * 1.25
            ok = lo <= B["size_studs_max"] <= hi
            row("size", ok, f"build {B['size_studs_max']:.1f} st ({B['size_chars_max']:.1f} chars) vs role '{role}' "
                            f"range {tgt['lo']:.1f}-{tgt['hi']:.1f} st over {tgt['n']} refs" +
                            ("" if tgt["n"] >= 3 else "  (few refs: also compare to the base by eye)"))
        else:
            goal = R["size_studs_max"]
            ratio = B["size_studs_max"] / max(goal, 1e-3)
            row("size", TOL["size"][0] <= ratio <= TOL["size"][1],
                f"build {B['size_studs_max']:.1f} st ({B['size_chars_max']:.1f} chars) vs base {goal:.1f} st: x{ratio:.2f}")
    else:
        lines.append("SKIP  size       no camera info (re-record with the current lab.py)")
    ratio = B["duration"] / max(R["duration"], 1e-3)
    row("duration", TOL["duration"][0] <= ratio <= TOL["duration"][1],
        f"build {B['duration']:.2f} s vs base {R['duration']:.2f} s: x{ratio:.2f}")
    for k in ("bright", "dark", "sat"):
        diff = B[k] - R[k]
        row(k, abs(diff) <= TOL[k], f"build {B[k] * 100:.0f}% vs base {R[k] * 100:.0f}% ({diff * 100:+.0f} pts)")
    row("blown", B["blown"] <= R["blown"] + TOL["blown_over"],
        f"build {B['blown'] * 100:.0f}% of its pixels clip to white vs base {R['blown'] * 100:.0f}%")
    row("flicker", B["flicker_events"] <= R["flicker_events"] + TOL["flicker_over"],
        f"build {B['flicker_events']} dropouts {B['flicker_at']} vs base {R['flicker_events']}")
    if bi.get("camera", "").split(",")[0] == ri.get("camera", "").split(",")[0]:
        ratio = B["peak_cov"] / max(R["peak_cov"], 1e-3)
        row("coverage", TOL["cov"][0] <= ratio <= TOL["cov"][1],
            f"build peak {B['peak_cov'] * 100:.0f}% vs base {R['peak_cov'] * 100:.0f}% of the screen: x{ratio:.2f}")
    B.update(composition(build, brows, bspp))
    R.update(composition(ref, rrows, rspp))
    composition_checks(B, R, row)
    if "hue" in B and "hue" in R:
        lines.append(f"INFO  hue        build {B['hue']:.0f} deg vs base {R['hue']:.0f} deg (a recolour is allowed)")
    verdict = "MATCH" if fails == 0 else f"{fails} FAIL"
    out = os.path.join(OUT, f"match__{build}__{ref}")
    os.makedirs(out, exist_ok=True)
    text = f"{verdict}: {build} (build) vs {ref} (base)\n" + "\n".join(lines) + "\n"
    open(os.path.join(out, "match.txt"), "w").write(text)
    json.dump({"build": B, "base": R, "verdict": verdict}, open(os.path.join(out, "match.json"), "w"), indent=1)
    lt = keyframes(ref, rrows, None, "BASE " + ref)
    bt = keyframes(build, brows, None, "BUILD " + build)
    if lt and bt:
        w = 560
        H = sum(max(a.height, b.height) for a, b in zip(lt, bt))
        im = Image.new("RGB", (w * 2 + 6, H), (18, 18, 22))
        y = 0
        for a, b in zip(lt, bt):
            im.paste(a, (0, y))
            im.paste(b, (w + 6, y))
            y += max(a.height, b.height)
        im.save(os.path.join(out, "side_by_side.png"))
    return text + f"-> {out}"
