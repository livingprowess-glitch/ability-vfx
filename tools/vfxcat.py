"""Shared helpers for the asset catalog: TSV io and labelled contact sheets."""
import csv, os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CAT = os.path.join(ROOT, "catalog")


def read_tsv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def write_tsv(path, rows, cols):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(str(r.get(c, "")).replace("\t", " ").replace("\n", " ") for c in cols) + "\n")


def thumb_path(kind, asset_id):
    return os.path.join(CAT, "thumbs", "tex" if kind.startswith("tex") else "mesh", f"{asset_id}.png")


def contact_sheet(items, out_path, cols=8, cell=150, kind="tex"):
    """items: list of (asset_id, label_line1, label_line2). Draws thumbnails on a mid-grey checkerboard
    (white and black art both stay visible) with two label lines under each. Returns out_path."""
    from PIL import Image, ImageDraw, ImageFont
    pad, lab = 6, 30
    rows = (len(items) + cols - 1) // cols
    W, H = cols * (cell + pad) + pad, rows * (cell + lab + pad) + pad
    sheet = Image.new("RGB", (W, H), (24, 24, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 12)
        fb = ImageFont.truetype("arialbd.ttf", 13)
    except OSError:
        font = fb = ImageFont.load_default()
    chk = Image.new("RGB", (cell, cell), (74, 74, 80))
    cd = ImageDraw.Draw(chk)
    q = cell // 6
    for y in range(6):
        for x in range(6):
            if (x + y) % 2:
                cd.rectangle([x * q, y * q, x * q + q - 1, y * q + q - 1], fill=(104, 104, 112))
    for n, (aid, l1, l2) in enumerate(items):
        x = pad + (n % cols) * (cell + pad)
        y = pad + (n // cols) * (cell + lab + pad)
        sheet.paste(chk, (x, y))
        p = thumb_path(kind, aid)
        if os.path.exists(p):
            try:
                im = Image.open(p).convert("RGBA").resize((cell, cell), Image.LANCZOS)
                sheet.paste(im, (x, y), im)
            except Exception:
                dr.text((x + 4, y + 4), "bad image", fill=(255, 90, 90), font=font)
        else:
            dr.text((x + 4, y + 4), "no thumbnail", fill=(255, 160, 90), font=font)
        dr.text((x + 1, y + cell + 1), str(l1)[:22], fill=(255, 235, 140), font=fb)
        dr.text((x + 1, y + cell + 15), str(l2)[:24], fill=(200, 200, 210), font=font)
    sheet.save(out_path, optimize=True)
    return out_path
