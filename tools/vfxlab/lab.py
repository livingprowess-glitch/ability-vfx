#!/usr/bin/env python
"""VFXLab: see an effect in motion, measure how much of the screen each layer takes, compare against a reference.

  lab.py install  [--studio ID]                       put the harness + lab runtime into the open place (Edit)
  lab.py play | stop                                   start / stop a playtest
  lab.py cmd camera behind 18                          send one harness command (camera/slowmo/isolate/face/clear/fire)
  lab.py record NAME --fire ReplicatedStorage.BarrageVFX.Barrage:Play [--camera behind,18] [--slowmo 0.25]
                [--isolate "SlashStreak|Hit"] [--seconds 3] [--every 2] [--study Workspace.study.vfx]
        -> out/NAME/clip.mp4, frames/, sheet.png (frames from the fire marker, labelled in ms), coverage.png/.csv
  lab.py groups NAME --fire ... --group charge="ChargeFeet|ChargeFist" --group slash=Slash --group impact=Impact
        -> one recording per group (isolated), coverage of each over time, dominance report (who buries whom)
  lab.py compare NAME_A NAME_B                         side-by-side sheet aligned on the fire marker + coverage overlay
  lab.py lint ReplicatedStorage.BarrageVFX.Templates   rule lint of templates (see lint.luau)
  lab.py measure NAME [--window 0,1.3]                 numbers from a recording: size in studs/characters, bright/dark/
                                                       blown shares, saturation, flicker dropouts; keyframes.png (large)
  lab.py match BUILD BASE [--window a,b] [--ref-window c,d] [--role charge]
                                                       hold a build to its base reference: PASS/FAIL per check +
                                                       side_by_side.png (large key frames)
  lab.py profile [--only kit_slash,claw_jab]           record + measure catalog/style_refs.tsv -> style_targets.tsv
  lab.py audition ID[,ID] --size 6 [--like Path.To.Emitter] [--color #hex --le 0 --brightness 5 --layout Grid4]
                                                       a texture moving at 0.5x/1x/2x the size it will be used at
  lab.py verdict ID SIZE ok|bad "why"                  log the audition result (catalog/auditions.tsv, read by lint)

Recording: ffmpeg gdigrab of the Roblox Studio window at 60 fps. The window is restored and brought to the front for
the duration of the clip. The harness flashes a magenta square in the viewport's top-right corner on every fire; t=0
of every sheet and curve is the first frame that shows it. Requires ffmpeg on PATH and the Studio MCP (studio.py).
"""
import argparse, ctypes, ctypes.wintypes as wt, glob, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import studio  # noqa: E402

OUT = os.path.join(HERE, "out")
SKILL = os.path.dirname(os.path.dirname(HERE))

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass
U = ctypes.windll.user32


# ---------------------------------------------------------------- Studio access
class Lab:
    def __init__(self, sid=None):
        self.c = studio.Client(120)
        self.sid = studio.pick_studio(self.c, sid)

    def lua(self, code, dm="Client"):
        return self.c.call("execute_luau", {"code": code, "datamodel_type": dm, "studio_id": self.sid})

    def cmd(self, *args):
        lit = ", ".join(lua_lit(a) for a in args)
        return self.lua(f'return game:GetService("ReplicatedStorage"):WaitForChild("VFXLabCall", 10):Invoke({lit})')

    def play(self, on=True):
        r = self.c.call("start_stop_play", {"is_start": on, "studio_id": self.sid})
        if on:  # wait for the character and the harness
            for _ in range(60):
                time.sleep(1)
                try:
                    ok = self.lua('local p = game.Players.LocalPlayer return tostring(p and p.Character ~= nil and '
                                  'p.Character:FindFirstChild("HumanoidRootPart") ~= nil and '
                                  'game.ReplicatedStorage:FindFirstChild("VFXLabCall") ~= nil)')
                    if "true" in ok:
                        time.sleep(1.5)
                        break
                except SystemExit:
                    pass
        return r


def lua_lit(a):
    if isinstance(a, (int, float)):
        return repr(a)
    s = str(a)
    try:
        return repr(float(s)) if s.replace(".", "", 1).lstrip("-").isdigit() else json.dumps(s)
    except ValueError:
        return json.dumps(s)


def install(lab):
    def src(p):
        return open(p, encoding="utf-8").read()
    ml = src(os.path.join(SKILL, "runtime", "MeshLayers.lua"))
    em = src(os.path.join(SKILL, "runtime", "Emit.lua"))
    hs = src(os.path.join(HERE, "harness.client.lua"))
    for s in (ml, em, hs):
        assert "]==]" not in s
    code = f'''
local RS = game:GetService("ReplicatedStorage")
local SP = game:GetService("StarterPlayer").StarterPlayerScripts
local old = RS:FindFirstChild("VFXLabRuntime") if old then old:Destroy() end
local oldH = SP:FindFirstChild("VFXLab") if oldH then oldH:Destroy() end
local f = Instance.new("Folder") f.Name = "VFXLabRuntime"
local a = Instance.new("ModuleScript") a.Name = "MeshLayers" a.Source = [==[{ml}]==] a.Parent = f
local b = Instance.new("ModuleScript") b.Name = "Emit" b.Source = [==[{em}]==] b.Parent = f
f.Parent = RS
local h = Instance.new("LocalScript") h.Name = "VFXLab" h.Source = [==[{hs}]==] h.Parent = SP
return "installed VFXLab harness + runtime"
'''
    return lab.lua(code, "Edit")


# ---------------------------------------------------------------- window + recording
def studio_window():
    found = []

    def cb(h, _):
        if U.IsWindowVisible(h):
            n = U.GetWindowTextLengthW(h)
            if n:
                b = ctypes.create_unicode_buffer(n + 1)
                U.GetWindowTextW(h, b, n + 1)
                if "Roblox Studio" in b.value:
                    found.append(h)
        return True
    U.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)(cb), 0)
    if not found:
        raise SystemExit("no Roblox Studio window")
    return found[0]


def bring_front(h):
    U.ShowWindow(h, 3)  # maximize: the same framing every time
    U.keybd_event(0x12, 0, 0, 0)  # an Alt tap lets SetForegroundWindow succeed
    U.SetForegroundWindow(h)
    U.keybd_event(0x12, 0, 2, 0)
    time.sleep(0.6)
    r = wt.RECT()
    U.GetWindowRect(h, ctypes.byref(r))
    sw, sh = U.GetSystemMetrics(0), U.GetSystemMetrics(1)
    x, y = max(r.left, 0), max(r.top, 0)
    w, hh = min(r.right, sw) - x, min(r.bottom, sh) - y
    return x, y, w - w % 2, hh - hh % 2


def record(lab, name, fire=None, study=None, camera="behind,18", slowmo=1.0, isolate=None, seconds=3.0,
           every=2, face=None, audition=None, variant=None, lean=False):
    out = os.path.join(OUT, name)
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "frames", "*.png")) + glob.glob(os.path.join(out, "frames", "*.bmp")):
        os.remove(f)
    if face is not None:
        lab.cmd("face", float(face))
    # references are framed around the effect itself, builds around the character: the same preset either way
    lab.cmd("anchor", study or "")
    cam = camera.split(",")
    print(lab.cmd("camera", cam[0], *(float(v) for v in cam[1:])))
    time.sleep(0.4)  # the scripted camera is applied on the next render step
    try:
        caminfo = json.loads(lab.cmd("info").strip().splitlines()[-1])
    except Exception:
        caminfo = None
    lab.cmd("slowmo", float(slowmo))
    lab.cmd("isolate", isolate or "")
    lab.cmd("clear")
    x, y, w, h = bring_front(studio_window())
    clip = os.path.join(out, "clip.mp4")
    # Desktop Duplication (ddagrab) captures every rendered frame; gdigrab managed ~12 unique fps on a maximized
    # Studio window (measured 2026-11-12), which hid flicker and made timings coarse. gdigrab stays as a fallback.
    if os.environ.get("VFXLAB_GDI"):
        src = ["-f", "gdigrab", "-framerate", "60", "-offset_x", str(x), "-offset_y", str(y), "-video_size",
               f"{w}x{h}", "-draw_mouse", "0", "-i", "desktop"]
    else:
        src = ["-f", "lavfi", "-i", f"ddagrab=output_idx=0:framerate=60:draw_mouse=0:offset_x={x}:offset_y={y}:"
                                    f"video_size={w}x{h},hwdownload,format=bgra"]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", *src, "-fps_mode", "cfr", "-r", "60", "-c:v",
                           "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", clip],
                          stdin=subprocess.PIPE)
    # fire only once ffmpeg is really writing frames (a busy machine can take a few seconds to start it)
    t_start = time.time()
    while time.time() - t_start < 15 and (not os.path.exists(clip) or os.path.getsize(clip) < 2000):
        time.sleep(0.1)
    time.sleep(0.8)
    if audition:
        fired = lab.cmd("audition", json.dumps(audition))
    elif study:
        fired = lab.cmd("playStudy", study, "", json.dumps(variant) if variant else "")
    else:
        mod, _, fn = fire.partition(":")
        fired = lab.cmd("fire", mod, fn or "Play")
    print(fired)
    time.sleep(seconds)
    ff.communicate(b"q", timeout=30)
    lab.cmd("slowmo", 1.0)
    lab.cmd("isolate", "")
    lab.cmd("anchor", "")
    frames(out, tail=seconds + 0.6)
    info = analyse(out, every=every, slowmo=float(slowmo), lean=lean)
    info.update({"fire": fire, "study": study, "camera": camera, "slowmo": slowmo, "isolate": isolate,
                 "caminfo": caminfo, "audition": audition, "variant": variant, "fired": str(fired).strip()})
    json.dump(info, open(os.path.join(out, "info.json"), "w"), indent=1)
    return info


def frame_files(out):
    """recorded frames, BMP (fast to decode) for new recordings, PNG for older ones"""
    d = os.path.join(out, "frames")
    return sorted(glob.glob(os.path.join(d, "*.bmp"))) or sorted(glob.glob(os.path.join(d, "*.png")))


def frames(out, tail=None):
    """extract frames; with `tail` (seconds), only the last `tail` seconds plus 1.2 s before them: the capture
    starts several seconds before the fire (ffmpeg warm-up), and decoding that pre-roll was most of the cost"""
    d = os.path.join(out, "frames")
    os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, "*.png")) + glob.glob(os.path.join(d, "*.bmp")):
        os.remove(f)
    clip = os.path.join(out, "clip.mp4")
    pre = []
    if tail:
        try:
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                        "default=nw=1:nk=1", clip], capture_output=True, text=True).stdout.strip())
            pre = ["-ss", f"{max(0.0, dur - tail - 1.2):.3f}"]
        except ValueError:
            pre = []
    json.dump({"offset_s": float(pre[1]) if pre else 0.0}, open(os.path.join(out, "frames_offset.json"), "w"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *pre, "-i", clip, 
                    os.path.join(d, "%04d.bmp")], check=True)


# ---------------------------------------------------------------- analysis
def _np():
    import numpy as np
    from PIL import Image
    return np, Image


def load(p, scale=0.5):
    np, Image = _np()
    im = Image.open(p).convert("RGB")
    if scale == 0.5:
        im = im.reduce(2)  # box filter: several times faster than resize and enough for masks and colour stats
    elif scale != 1:
        im = im.resize((int(im.width * scale), int(im.height * scale)))
    return np.asarray(im).astype(np.int16)


def marker_frame(files):
    """first frame showing the magenta sync markers; returns (index, viewport box in half-res pixels)"""
    np, _ = _np()
    for i, f in enumerate(files):
        a = load(f)
        m = (a[:, :, 0] > 170) & (a[:, :, 2] > 170) & (a[:, :, 1] < 110)
        if m.sum() > 60:
            ys, xs = np.nonzero(m)
            # markers: 32 px squares 8 px in from the bottom-left and right edges, the top-right one 60 px down
            box = (max(0, xs.min() - 4), max(0, ys.min() - 30), xs.max() + 4, ys.max() + 4)
            return i, box, m
    return None, None, None


def analyse(out, every=2, slowmo=1.0, span=None, lean=False):
    np, Image = _np()
    files = frame_files(out)
    i0, box, mmask = marker_frame(files)
    if i0 is None:
        raise SystemExit("fire marker not found: is the harness running and the viewport visible?")
    if lean:  # only what `measure` needs: t = 0 and the viewport (skips the coverage pass and the sheet)
        vx0, vy0, vx1, vy1 = box
        return {"frames": len(files) - i0, "t0_frame": i0, "crop": [int(vx0 * 2), int(vy0 * 2), int(vx1 * 2), int(vy1 * 2)]}
    base = np.median(np.stack([load(f) for f in files[max(0, i0 - 8):max(1, i0 - 2)]]), axis=0)
    vx0, vy0, vx1, vy1 = box
    seq = files[i0:]
    if span:
        seq = seq[:int(span * 60)]
    cov = []
    changed_any = None
    masks = []
    for k, f in enumerate(seq):
        a = load(f)
        diff = np.abs(a - base).sum(axis=2) > 60
        if k < 10:  # the markers themselves are not the effect
            diff &= ~np.pad(mmask, 0)
            m2 = (a[:, :, 0] > 170) & (a[:, :, 2] > 170) & (a[:, :, 1] < 110)
            diff &= ~m2
        view = diff[vy0:vy1, vx0:vx1]
        masks.append(view[::2, ::2])  # quarter-res masks for pixel-wise group subtraction
        cov.append(float(view.mean()))
        changed_any = view if changed_any is None else (changed_any | view)
    np.save(os.path.join(out, "masks.npy"), np.packbits(np.stack(masks), axis=-1))
    np.save(os.path.join(out, "masks_shape.npy"), np.array(np.stack(masks).shape))
    t = [i / 60.0 * slowmo for i in range(len(cov))]  # effect time (slow motion converted back)
    with open(os.path.join(out, "coverage.csv"), "w") as fh:
        fh.write("t_effect_s,coverage\n")
        for ti, c in zip(t, cov):
            fh.write(f"{ti:.4f},{c:.4f}\n")
    # contact sheet: the viewport, every Nth frame
    x0, y0, x1, y1 = vx0 * 2, vy0 * 2, vx1 * 2, vy1 * 2
    limit = len(seq) if slowmo >= 1 else min(len(seq), int(2.4 * 60 / max(slowmo, 1e-3)))
    picks = list(range(0, limit, every))[:48]
    sheet(out, [seq[i] for i in picks], [t[i] for i in picks], (x0, y0, x1, y1), [cov[i] for i in picks])
    plot(out, {"coverage": (t, cov)})
    peak = max(cov) if cov else 0
    above = sum(1 for c in cov if c > 0.25) / 60.0 * slowmo
    return {"frames": len(seq), "t0_frame": i0, "peak_coverage": round(peak, 3),
            "t_peak": round(t[cov.index(peak)], 3) if cov else 0, "seconds_above_25pct": round(above, 3),
            "crop": [int(x0), int(y0), int(x1), int(y1)]}


def sheet(out, files, times, crop, covs, cols=8, w=300, name="sheet.png"):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = crop
    ar = (y1 - y0) / max(1, (x1 - x0))
    h = int(w * ar)
    rows = (len(files) + cols - 1) // cols
    im = Image.new("RGB", (cols * w, rows * (h + 16)), (18, 18, 22))
    d = ImageDraw.Draw(im)
    for k, (f, t, c) in enumerate(zip(files, times, covs)):
        fr = Image.open(f).convert("RGB").crop((x0, y0, x1, y1)).resize((w, h))
        x, y = (k % cols) * w, (k // cols) * (h + 16)
        im.paste(fr, (x, y))
        d.text((x + 4, y + h + 2), f"{t * 1000:5.0f} ms  cov {c * 100:4.1f}%", fill=(255, 220, 90))
    im.save(os.path.join(out, name))


def plot(out, curves, name="coverage.png", title="screen coverage (share of viewport pixels changed)"):
    from PIL import Image, ImageDraw
    W, H, P = 900, 320, 40
    im = Image.new("RGB", (W, H), (18, 18, 22))
    d = ImageDraw.Draw(im)
    tmax = max((max(t) if t else 0) for t, _ in curves.values()) or 1
    d.text((P, 8), title, fill=(220, 220, 220))
    for frac in (0.25, 0.5, 0.75, 1.0):
        y = H - P - frac * (H - 2 * P)
        d.line([(P, y), (W - P, y)], fill=(50, 50, 56))
        d.text((4, y - 6), f"{int(frac * 100)}%", fill=(140, 140, 140))
    palette = [(255, 200, 80), (90, 170, 255), (255, 110, 110), (120, 230, 140), (220, 130, 255), (240, 240, 240)]
    for k, (label, (t, c)) in enumerate(curves.items()):
        col = palette[k % len(palette)]
        pts = [(P + ti / tmax * (W - 2 * P), H - P - ci * (H - 2 * P)) for ti, ci in zip(t, c)]
        if len(pts) > 1:
            d.line(pts, fill=col, width=2)
        d.text((W - P - 160, P + 14 * k), label, fill=col)
    d.text((W - P - 60, H - P + 8), f"{tmax:.2f} s", fill=(140, 140, 140))
    im.save(os.path.join(out, name))


def groups(lab, name, groups_, **kw):
    """record each group alone; a "shared" run with no template layers (screen effects, rocks, trails, highlight)
    is recorded too and subtracted, so effects every group triggers are not charged to any layer"""
    curves, report = {}, {}
    groups_ = [("shared", "__no_layer_matches_this__")] + list(groups_)
    for label, pattern in groups_:
        info = record(lab, f"{name}__{label}", isolate=pattern, **kw)
        rows = [l.split(",") for l in open(os.path.join(OUT, f"{name}__{label}", "coverage.csv")).read().split()[1:]]
        curves[label] = ([float(a) for a, _ in rows], [float(b) for _, b in rows])
        report[label] = info
        time.sleep(1.0)
    np, _ = _np()

    def masks_of(label):
        d = os.path.join(OUT, f"{name}__{label}")
        shape = tuple(np.load(os.path.join(d, "masks_shape.npy")))
        return np.unpackbits(np.load(os.path.join(d, "masks.npy")), axis=-1, count=shape[-1]).astype(bool)
    shared = masks_of("shared")
    for label, _ in groups_:
        if label == "shared":
            continue
        g = masks_of(label)
        n = min(len(g), len(shared))
        h, w = min(g.shape[1], shared.shape[1]), min(g.shape[2], shared.shape[2])
        # a group only owns the pixels the shared screen effects did not change in the same frame
        own = [float((g[i, :h, :w] & ~shared[i, :h, :w]).mean()) for i in range(n)]
        t = curves[label][0][:n]
        curves[label] = (t, own)
    out = os.path.join(OUT, name)
    os.makedirs(out, exist_ok=True)
    plot(out, curves, name="groups.png", title="coverage per isolated group (pixels not changed by the shared screen effects)")
    # dominance: a group that alone covers > 40 % of the viewport for > 0.15 s buries the others
    lines = []
    for label, (t, c) in curves.items():
        long = sum(1 for v in c if v > 0.40) / 60.0 * (kw.get("slowmo") or 1)
        lines.append(f"{label}: peak {max(c) * 100:.0f}% at {t[c.index(max(c))] * 1000:.0f} ms, "
                     f"> 25% for {sum(1 for v in c if v > 0.25) / 60.0 * (kw.get('slowmo') or 1):.2f} s, "
                     f"> 40% for {long:.2f} s" + ("  <-- DOMINATES" if long > 0.15 and label != "shared" else ""))
    open(os.path.join(out, "groups.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(report, open(os.path.join(out, "groups.json"), "w"), indent=1)
    return lines


def compare(a, b, every=2):
    np, Image = _np()
    outs = [os.path.join(OUT, n) for n in (a, b)]
    infos = [json.load(open(os.path.join(o, "info.json"))) for o in outs]
    seqs = []
    for o, inf in zip(outs, infos):
        files = frame_files(o)[inf["t0_frame"]:]
        seqs.append(files)
    n = min(len(s) for s in seqs)
    picks = list(range(0, n, every))[:24]
    from PIL import ImageDraw
    w = 360
    rows = []
    for i in picks:
        pair = []
        for s, inf in zip(seqs, infos):
            x0, y0, x1, y1 = inf["crop"]
            fr = Image.open(s[i]).convert("RGB").crop((x0, y0, x1, y1))
            pair.append(fr.resize((w, int(w * fr.height / max(1, fr.width)))))
        h = max(p.height for p in pair)
        row = Image.new("RGB", (2 * w + 90, h), (18, 18, 22))
        row.paste(pair[0], (90, 0))
        row.paste(pair[1], (90 + w, 0))
        ImageDraw.Draw(row).text((6, h // 2), f"{i / 60 * 1000:.0f} ms", fill=(255, 220, 90))
        rows.append(row)
    H = sum(r.height for r in rows) + 24
    im = Image.new("RGB", (2 * w + 90, H), (18, 18, 22))
    d = ImageDraw.Draw(im)
    d.text((90, 4), a, fill=(255, 200, 80))
    d.text((90 + w, 4), b, fill=(90, 170, 255))
    y = 24
    for r in rows:
        im.paste(r, (0, y))
        y += r.height
    out = os.path.join(OUT, f"compare__{a}__{b}")
    os.makedirs(out, exist_ok=True)
    im.save(os.path.join(out, "side_by_side.png"))
    curves = {}
    for o, nm in zip(outs, (a, b)):
        rows_ = [l.split(",") for l in open(os.path.join(o, "coverage.csv")).read().split()[1:]]
        curves[nm] = ([float(x) for x, _ in rows_], [float(y_) for _, y_ in rows_])
    plot(out, curves, name="coverage_compare.png", title="coverage: reference vs build")
    return out


def lint(lab, path):
    import csv
    fill = {r["id"]: float(r["mean_alpha"]) for r in csv.DictReader(
        open(os.path.join(SKILL, "catalog", "texture_fill.tsv")), delimiter="	")}
    table = "{" + ",".join(f"[{k}]={v:.3f}" for k, v in fill.items()) + "}"
    used = {}
    for r in csv.DictReader(open(os.path.join(SKILL, "catalog", "textures.tsv"), encoding="utf-8"), delimiter="	"):
        try:
            if int(r.get("uses") or 0) >= 3 and float(r.get("size_peak_med") or 0) > 0:
                used[r["id"]] = float(r["size_peak_med"])
        except ValueError:
            pass
    utable = "{" + ",".join(f"[{k}]={v:.2f}" for k, v in used.items()) + "}"
    aud = {}
    if os.path.exists(AUD):
        for r in csv.DictReader(open(AUD, encoding="utf-8"), delimiter="	"):
            try:
                aud.setdefault(int(r["id"]), []).append((float(r["size"]), r["verdict"].strip().lower()))
            except ValueError:
                pass
    atable = "{" + ",".join(f"[{k}]={{" + ",".join(f'{{{s:g},"{v}"}}' for s, v in rows) + "}" for k, rows in aud.items()) + "}"
    code = open(os.path.join(HERE, "lint.luau"), encoding="utf-8").read().replace("__PATH__", path).replace(
        "__FILL__", table).replace("__USED__", utable).replace("__AUD__", atable)
    return lab.lua(code, "Edit")


# ---------------------------------------------------------------- style targets, auditions
def profile(lab, only=None, camera="side,40", seconds=3.0):
    """record + measure every reference in catalog/style_refs.tsv -> catalog/style_targets.tsv (per-role targets)"""
    import csv
    import measure as M
    refs = list(csv.DictReader(open(os.path.join(SKILL, "catalog", "style_refs.tsv"), encoding="utf-8"),
                               delimiter="	"))
    if only:
        refs = [r for r in refs if r["name"] in only.split(",")]
    path = os.path.join(SKILL, "catalog", "style_targets.tsv")
    have = {}
    if os.path.exists(path):
        have = {r["name"]: r for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="	")}
    cols = ["name", "role", "path", "duration", "size_studs_max", "size_studs_med", "peak_cov", "bright", "dark",
            "blown", "sat", "hue", "flicker_events", "bright_spots", "bright_dominance", "hit_dark", "hit_mid",
            "hit_bright", "dark_framing", "dark_on_core", "shapes", "elongation", "solidity", "edge_sharpness",
            "buildup_share", "hold_s", "fade_share", "hue_count"]
    def save():
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, cols, delimiter="	")
            w.writeheader()
            for v in have.values():
                w.writerow({k: v.get(k, "") for k in cols})
    for r in refs:
        rec = "ref__" + r["name"]
        try:
            record(lab, rec, study=r["path"], camera=camera, seconds=seconds)
            m = M.measure(rec)
        except (Exception, SystemExit) as e:  # one bad reference must not lose the others
            print(r["name"], "FAILED:", e)
            continue
        if not m.get("active"):
            print(r["name"], "nothing measurable (check the path / anchor):", rec)
            continue
        if (m.get("render_fps") or 0) < 40 or (m.get("duration") or 0) < 0.05:
            print(r["name"], f"unreliable (render {m.get('render_fps')} fps, {m.get('duration')} s): not kept", rec)
            continue
        have[r["name"]] = {"name": r["name"], "role": r["role"], "path": r["path"],
                           **{k: m.get(k, "") for k in cols[3:]}}
        save()
        print(r["name"], r["role"], {k: m.get(k) for k in ("duration", "size_studs_max", "bright", "dark", "blown",
                                                          "flicker_events", "render_fps")})
        time.sleep(0.5)
    return path


AUD = os.path.join(SKILL, "catalog", "auditions.tsv")


def audition(lab, ids, size, sizes=None, life=0.6, color=None, le=0, brightness=1, layout="None", like=None,
             count=2):
    sizes = sizes or [round(size * 0.5, 2), size, round(size * 2, 2)]
    spec = {"ids": [int(i) for i in ids], "sizes": sizes, "life": life, "count": count, "le": le,
            "brightness": brightness, "layout": layout}
    if color:
        spec["color"] = color
    if like:
        spec["like"] = like
    name = "aud__" + "_".join(str(i) for i in ids)[:60] + f"__{size:g}"
    dist = max(14.0, max(sizes) * 3.2)
    info = record(lab, name, camera=f"behind,{dist}", seconds=max(1.5, life + 0.8), every=2, audition=spec)
    return name, info


def verdict(tex, size, ok, note=""):
    """after READING an audition sheet: record whether this texture holds up at this size"""
    import datetime
    new = not os.path.exists(AUD)
    with open(AUD, "a", encoding="utf-8") as fh:
        if new:
            fh.write("id\tsize\tverdict\tdate\tnote\n")
        fh.write(f"{tex}\t{size}\t{ok}\t{datetime.date.today()}\t{note}\n")
    return f"{tex} @ {size} studs: {ok}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("op", choices=["install", "play", "stop", "cmd", "record", "groups", "compare", "lint", "analyse",
                                   "measure", "match", "profile", "audition", "verdict"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--studio")
    ap.add_argument("--fire")
    ap.add_argument("--study")
    ap.add_argument("--camera", default="behind,18")
    ap.add_argument("--slowmo", type=float, default=1.0)
    ap.add_argument("--isolate")
    ap.add_argument("--seconds", type=float, default=3.0)
    ap.add_argument("--every", type=int, default=2)
    ap.add_argument("--face", type=float)
    ap.add_argument("--group", action="append", default=[])
    ap.add_argument("--window", help="measure/match: t0,t1 seconds of the build (or the recording)")
    ap.add_argument("--ref-window", help="match: t0,t1 seconds of the base reference")
    ap.add_argument("--role", help="match: size target from catalog/style_targets.tsv for this role")
    ap.add_argument("--only", help="profile: comma list of style_refs names")
    ap.add_argument("--size", type=float, help="audition: the size (studs) the texture will be used at")
    ap.add_argument("--sizes", help="audition: explicit comma list of sizes")
    ap.add_argument("--life", type=float, default=0.6)
    ap.add_argument("--color")
    ap.add_argument("--le", type=float, default=0)
    ap.add_argument("--brightness", type=float, default=1)
    ap.add_argument("--layout", default="None")
    ap.add_argument("--like", help="audition: path of an emitter to copy (its curves), texture and size swapped")
    o = ap.parse_args()

    def win(v):
        return tuple(float(x) for x in v.split(",")) if v else None
    if o.op in ("measure", "match", "verdict"):
        import measure as M
        if o.op == "measure":
            print(json.dumps(M.measure(o.args[0], win(o.window)), indent=1))
        elif o.op == "match":
            print(M.match(o.args[0], o.args[1], win(o.window), win(o.ref_window), o.role))
        else:
            print(verdict(o.args[0], o.args[1], o.args[2], " ".join(o.args[3:])))
        return
    if o.op == "compare":
        print(compare(o.args[0], o.args[1], o.every))
        return
    if o.op == "analyse":
        print(json.dumps(analyse(os.path.join(OUT, o.args[0]), every=o.every, slowmo=o.slowmo), indent=1))
        return
    lab = Lab(o.studio)
    if o.op == "install":
        print(install(lab))
    elif o.op == "play":
        print(lab.play(True))
    elif o.op == "stop":
        print(lab.play(False))
    elif o.op == "cmd":
        print(lab.cmd(*o.args))
    elif o.op == "lint":
        print(lint(lab, o.args[0]))
    elif o.op == "profile":
        print(profile(lab, o.only, o.camera if o.camera != "behind,18" else "side,40", o.seconds))
    elif o.op == "audition":
        sizes = [float(x) for x in o.sizes.split(",")] if o.sizes else None
        name, info = audition(lab, o.args[0].split(","), o.size or 4.0, sizes, o.life, o.color, o.le, o.brightness,
                              o.layout, o.like)
        print(f"read out/{name}/sheet.png, then: lab.py verdict ID SIZE ok|bad \"why\"")
    else:
        kw = dict(fire=o.fire, study=o.study, camera=o.camera, slowmo=o.slowmo, seconds=o.seconds, every=o.every,
                  face=o.face)
        if o.op == "record":
            print(json.dumps(record(lab, o.args[0], isolate=o.isolate, **kw), indent=1))
        else:
            gs = [g.split("=", 1) for g in o.group]
            print("\n".join(groups(lab, o.args[0], gs, **kw)))


if __name__ == "__main__":
    main()
