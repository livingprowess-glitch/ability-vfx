#!/usr/bin/env python
"""Taste training: controlled A/B variants of the user's A+/S references, a voting page, and the taste record.

  taste.py plan                        -> out/taste/plan.json (refs x dimensions -> comparisons, clips needed)
  taste.py record [--only REF,REF]     record every clip the plan needs (skips clips already encoded), measure it,
                                       encode a cropped loop, delete its frames
  taste.py manifest                    -> out/taste/page/comparisons.json + clips/ (what the voting page shows)
  taste.py ingest VOTES.json           votes (exported from the page's db) -> reference/taste/record.md + pairs/

Why variants of references: the user rated these effects A+/S, so each comparison changes ONE dimension of an
effect they already like (size, speed, brightness, saturation, dark layers, meshes, residue smoke, layer count).
Which version they pick, and why, shows which way their taste leans on that dimension; the measured composition
numbers of each clip say what the pick means in numbers (bright spots, dark share, shapes, rhythm, hues).
"""
import argparse, csv, glob, json, os, random, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
SKILL = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "out")
T = os.path.join(OUT, "taste")
PAGE = os.path.join(T, "page")
CLIPS = os.path.join(PAGE, "clips")
RECORD_DIR = os.path.join(SKILL, "reference", "taste")

REFS = ["claw_jab", "claw_slash1", "claw_slash2", "fire_charge", "fire_slash", "idfk_jump", "idfk_slam", "idfk_slash"]

# variant id -> (spec, plain label shown after voting)
VARIANTS = {
    "ctrl": ({}, "as authored"),
    "small": ({"scale": 0.7}, "30% smaller"),
    "big": ({"scale": 1.4}, "40% bigger"),
    "slow": ({"speed": 0.75}, "25% slower"),
    "fast": ({"speed": 1.35}, "35% faster"),
    "dim": ({"bright": 0.5}, "half brightness"),
    "hot": ({"bright": 2.0}, "double brightness"),
    "muted": ({"sat": 0.5}, "half saturation"),
    "vivid": ({"sat": 1.5}, "1.5x saturation"),
    "nodark": ({"noDark": True}, "dark layers removed"),
    "nomesh": ({"noMeshes": True}, "mesh layers removed"),
    "noresidue": ({"noResidue": True}, "lingering smoke removed"),
    "restraint": ({"restraint": True}, "weaker half of the particle layers removed"),
}
DIMENSIONS = [
    ("size", "Which size reads best?", ["ctrl", "small", "big"]),
    ("speed", "Which timing feels best?", ["ctrl", "slow", "fast"]),
    ("brightness", "Which brightness is best?", ["ctrl", "dim", "hot"]),
    ("saturation", "Which colour intensity is best?", ["ctrl", "muted", "vivid"]),
    ("dark", "Which reads better?", ["ctrl", "nodark"]),
    ("meshes", "Which reads better?", ["ctrl", "nomesh"]),
    ("residue", "Which reads better?", ["ctrl", "noresidue"]),
    ("restraint", "Which reads better?", ["ctrl", "restraint"]),
]


def refs_table():
    return {r["name"]: r for r in csv.DictReader(open(os.path.join(SKILL, "catalog", "style_refs.tsv"),
                                                      encoding="utf-8"), delimiter="\t")}


def plan():
    os.makedirs(T, exist_ok=True)
    refs = refs_table()
    rng = random.Random(1112)
    comps = []
    for ref in REFS:
        for dim, question, vids in DIMENSIONS:
            order = vids[:]
            rng.shuffle(order)  # the original is not always first: blind
            comps.append({"id": f"{ref}__{dim}", "ref": ref, "role": refs[ref]["role"], "dimension": dim,
                          "question": question, "options": order})
    rng.shuffle(comps)  # interleave references so no effect gets judged eight times in a row
    clips = sorted({f"{c['ref']}__{v}" for c in comps for v in c["options"]})
    json.dump({"comparisons": comps, "clips": clips}, open(os.path.join(T, "plan.json"), "w"), indent=1)
    return f"{len(comps)} comparisons, {len(clips)} clips"


def encode(rec, box_half, start, dur, dst):
    """crop the recording to the reference's shared box, 640 px wide, from the fire marker, as a small mp4 loop"""
    import measure as M
    info = json.load(open(os.path.join(OUT, rec, "info.json")))
    cx0, cy0, cx1, cy1 = info["crop"]
    x0, y0, x1, y1 = (v * 2 for v in box_half)
    w, h = x1 - x0, y1 - y0
    # 16:10-ish frame around the box, padded, inside the viewport
    pad = 0.18
    w2, h2 = w * (1 + 2 * pad), h * (1 + 2 * pad)
    if w2 / max(h2, 1) < 1.6:
        w2 = h2 * 1.6
    else:
        h2 = w2 / 1.6
    vw, vh = cx1 - cx0, cy1 - cy0
    w2, h2 = min(w2, vw), min(h2, vh)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    X = int(max(0, min(vw - w2, cx - w2 / 2))) + cx0
    Y = int(max(0, min(vh - h2, cy - h2 / 2))) + cy0
    W, H = int(w2) // 2 * 2, int(h2) // 2 * 2
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.3f}", "-i",
                    os.path.join(OUT, rec, "clip.mp4"), "-t", f"{dur:.3f}", "-vf",
                    f"crop={W}:{H}:{X}:{Y},scale=640:-2,fps=60", "-an", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst], check=True)


def record_all(only=None, seconds=3.0):
    import lab as L
    import measure as M
    p = json.load(open(os.path.join(T, "plan.json")))
    refs = refs_table()
    os.makedirs(CLIPS, exist_ok=True)
    metrics_path = os.path.join(T, "metrics.json")
    metrics = json.load(open(metrics_path)) if os.path.exists(metrics_path) else {}
    lab = L.Lab()
    todo = [c for c in p["clips"] if not only or c.split("__")[0] in only.split(",")]
    for clip in todo:
        ref, vid = clip.split("__")
        rec = "taste__" + clip
        if clip in metrics and metrics[clip].get("ok") is not None:
            continue
        spec = VARIANTS[vid][0]
        try:
            info = L.record(lab, rec, study=refs[ref]["path"], camera="side,30", seconds=seconds,
                            variant=spec or None)
            m = M.measure(rec)
        except (Exception, SystemExit) as e:
            print(clip, "FAILED", e)
            metrics[clip] = {"ok": False, "error": str(e)}
            json.dump(metrics, open(metrics_path, "w"), indent=1)
            continue
        fired = info.get("fired", "")
        touched = None
        if "touched=" in fired:
            touched = int(fired.split("touched=")[1].split()[0])
        m["touched"] = touched
        m["t0_s"] = info["t0_frame"] / 60.0
        m["ok"] = bool(m.get("active")) and (m.get("render_fps") or 0) >= 40
        metrics[clip] = {k: v for k, v in m.items() if k not in ("flicker_at",)}
        json.dump(metrics, open(metrics_path, "w"), indent=1)
        # frames are only needed for measuring: drop them (clip.mp4 keeps the recording)
        shutil.rmtree(os.path.join(OUT, rec, "frames"), ignore_errors=True)
        print(clip, "ok" if m["ok"] else "UNRELIABLE", f"touched={touched}", f"fps={m.get('render_fps')}",
              f"spots={m.get('bright_spots')} shapes={m.get('shapes')} dark={m.get('hit_dark')}")
        time.sleep(0.3)
    return metrics_path


def manifest():
    """encode the clips with one shared crop per reference, drop comparisons that would show identical clips"""
    p = json.load(open(os.path.join(T, "plan.json")))
    metrics = json.load(open(os.path.join(T, "metrics.json")))
    os.makedirs(CLIPS, exist_ok=True)
    boxes, durs = {}, {}
    for clip, m in metrics.items():
        if not m.get("ok") or "union_box" not in m:
            continue
        ref = clip.split("__")[0]
        b = m["union_box"]
        o = boxes.get(ref)
        boxes[ref] = b if not o else [min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3])]
        durs[ref] = max(durs.get(ref, 0), m.get("t_last", 1.0) + 0.35)
    keep = []
    for c in p["comparisons"]:
        opts = c["options"]
        ms = [metrics.get(f"{c['ref']}__{v}", {}) for v in opts]
        if not all(m.get("ok") for m in ms):
            continue
        if any(v != "ctrl" and (m.get("touched") == 0) for v, m in zip(opts, ms)):
            continue  # the variant changed nothing on this effect (no dark layers, no meshes...)
        keep.append(c)
    need = sorted({f"{c['ref']}__{v}" for c in keep for v in c["options"]})
    for clip in need:
        ref = clip.split("__")[0]
        dst = os.path.join(CLIPS, clip + ".mp4")
        if os.path.exists(dst):
            continue
        m = metrics[clip]
        dur = min(max(durs[ref], 0.8), 3.0)
        encode("taste__" + clip, boxes[ref], max(0.0, m["t0_s"] - 0.05), dur, dst)
    labels = {k: v[1] for k, v in VARIANTS.items()}
    page = {"generated": time.strftime("%Y-%m-%d %H:%M"), "labels": labels,
            "comparisons": [{**c, "clips": {v: f"clips/{c['ref']}__{v}.mp4" for v in c["options"]}} for c in keep]}
    json.dump(page, open(os.path.join(PAGE, "comparisons.json"), "w"), indent=1)
    size = sum(os.path.getsize(f) for f in glob.glob(os.path.join(CLIPS, "*.mp4")))
    return f"{len(keep)} comparisons kept of {len(p['comparisons'])}, {len(need)} clips, {size / 1e6:.1f} MB"


# ---------------------------------------------------------------- the taste record
def _poster(clip_mp4, t, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", clip_mp4, "-frames:v", "1", dst],
                   check=True)


def ingest(votes_path):
    """votes: [{id, pick (variant id | "same" | "neither"), reason}] -> record.md, pairs/*.png, leanings.json"""
    from PIL import Image, ImageDraw
    import measure as M
    page = json.load(open(os.path.join(PAGE, "comparisons.json")))
    metrics = json.load(open(os.path.join(T, "metrics.json")))
    comps = {c["id"]: c for c in page["comparisons"]}
    votes = json.load(open(votes_path))
    if isinstance(votes, dict):
        votes = list(votes.values())
    os.makedirs(os.path.join(RECORD_DIR, "pairs"), exist_ok=True)
    lean = {}
    lines = []
    for v in votes:
        c = comps.get(v.get("id"))
        if not c:
            continue
        pick = v.get("pick")
        dim = c["dimension"]
        lean.setdefault(dim, {"ctrl": 0, "variant": 0, "same": 0, "neither": 0, "by_variant": {}, "reasons": []})
        L = lean[dim]
        if pick in ("same", "neither"):
            L[pick] += 1
        elif pick == "ctrl":
            L["ctrl"] += 1
        else:
            L["variant"] += 1
            L["by_variant"][pick] = L["by_variant"].get(pick, 0) + 1
        if v.get("reason"):
            L["reasons"].append(f"{c['ref']}: picked {page['labels'].get(pick, pick)}: {v['reason']}")
        # a frame pair: chosen vs the strongest rejected option, at the chosen clip's hit frame
        if pick in c["options"]:
            rejected = [o for o in c["options"] if o != pick]
            tiles = []
            for o, tag in [(pick, "CHOSEN"), (rejected[0], "REJECTED")]:
                mm = metrics[f"{c['ref']}__{o}"]
                png = os.path.join(T, f"_poster_{c['ref']}__{o}.png")
                _poster(os.path.join(CLIPS, f"{c['ref']}__{o}.mp4"), max(0.0, mm.get("t_hit", 0.2)), png)
                im = Image.open(png).convert("RGB")
                d = ImageDraw.Draw(im)
                d.rectangle((0, 0, im.width, 18), fill=(0, 0, 0))
                d.text((4, 3), f"{tag}: {page['labels'][o]}  spots {mm.get('bright_spots')} shapes {mm.get('shapes')} "
                               f"dark {mm.get('hit_dark')} hues {mm.get('hue_count')}", fill=(255, 220, 90))
                tiles.append(im)
            pair = Image.new("RGB", (sum(t.width for t in tiles) + 6, max(t.height for t in tiles)), (18, 18, 22))
            pair.paste(tiles[0], (0, 0))
            pair.paste(tiles[1], (tiles[0].width + 6, 0))
            pair.save(os.path.join(RECORD_DIR, "pairs", f"{c['id']}.png"))
            lines.append(f"- `{c['id']}` ({c['role']}, {dim}): chose **{page['labels'][pick]}** over "
                         f"{', '.join(page['labels'][o] for o in rejected)}"
                         + (f": \"{v['reason']}\"" if v.get("reason") else "") + f" ![](pairs/{c['id']}.png)")
    json.dump(lean, open(os.path.join(RECORD_DIR, "leanings.json"), "w"), indent=1)
    # the record: per dimension, which way the user leans relative to their own A+/S references
    out = ["# Taste record", "",
           "Built from the user's blind A/B picks between their A+/S references and one-dimension variants of them",
           "(`tools/vfxlab/taste.py`). Read before every build (PROTOCOL Phase 1b). A dimension where the user keeps",
           "the original means: match the references on it (`lab.py match`). A dimension where they pick a variant",
           "means: push builds that way past the references.", "", "## Leanings", ""]
    for dim, L in lean.items():
        n = L["ctrl"] + L["variant"] + L["same"] + L["neither"]
        if not n:
            continue
        top = max(L["by_variant"].items(), key=lambda kv: kv[1])[0] if L["by_variant"] else None
        verdict = ("keeps the authored version" if L["ctrl"] > L["variant"] else
                   f"prefers a variant, mostly **{page['labels'][top]}**" if top else "no lean")
        out.append(f"- **{dim}** ({n} picks): {verdict}. original {L['ctrl']}, variants {L['variant']} "
                   f"({', '.join(f'{page['labels'][k]} {v}' for k, v in L['by_variant'].items()) or '-'}), "
                   f"same {L['same']}, neither {L['neither']}")
        for r in L["reasons"][:12]:
            out.append(f"  - {r}")
    out += ["", "## Every pick (chosen vs rejected at the hit frame)", ""] + lines
    open(os.path.join(RECORD_DIR, "record.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    return os.path.join(RECORD_DIR, "record.md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("op", choices=["plan", "record", "manifest", "ingest"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--only")
    ap.add_argument("--seconds", type=float, default=3.0)
    o = ap.parse_args()
    if o.op == "plan":
        print(plan())
    elif o.op == "record":
        print(record_all(o.only, o.seconds))
    elif o.op == "manifest":
        print(manifest())
    else:
        print(ingest(o.args[0]))


if __name__ == "__main__":
    main()
