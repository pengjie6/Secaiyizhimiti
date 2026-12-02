# -*- coding: utf-8 -*-
"""
Rebuild every bonus-level CSV (the picture the player paints) from the original
pixel cast, and re-render the matching thumbnails from the very same grid.
Keeps each level's exact grid size and the original PNG dimensions.
"""
import os
import re
import sys
import glob
import math
import zipfile

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel_cast import CAST, build, WHITE, BLACK

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CSV_DIR = os.path.join(ROOT, "Assets", "_Game", "Resources")
THUMB_DIR = os.path.join(ROOT, "Assets", "_Game", "BonusLevel", "LevelDesign")
BACKUP = os.path.join(ROOT, ".workbuddy", "backup", "before_ip_cleanup.zip")


def p(*a):
    return os.path.join(ROOT, *a)


def read_csv(path):
    with open(path, "rb") as f:
        raw = f.read().decode("utf-8-sig")
    lines = [l for l in raw.replace("\r\n", "\n").split("\n") if l.strip()]
    grid = []
    for line in lines:
        cells = re.findall(r'"\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*"', line)
        grid.append([(int(r), int(g), int(b)) for (r, g, b) in cells])
    widths = set(len(r) for r in grid)
    assert len(widths) == 1, ("ragged csv", path, widths)
    return grid


def write_csv(path, grid):
    lines = []
    for row in grid:
        lines.append(",".join('"%d, %d, %d"' % c for c in row))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def level_number(path):
    m = re.search(r"BonusLevel_(\d+)", os.path.basename(path))
    return int(m.group(1)) if m else None


def grid_to_image(g, size, pad_ratio=0.03):
    w, h = size
    cols, rows = g.w, g.h
    pad = int(min(w, h) * pad_ratio)
    cell = min((w - pad * 2) / float(cols), (h - pad * 2) / float(rows))
    cw = ch = cell
    ox = (w - cols * cw) / 2.0
    oy = (h - rows * ch) / 2.0
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # soft cream plate so the beads read on any panel colour
    plate = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    r = max(6, int(min(w, h) * 0.09))
    pd.rounded_rectangle([1, 1, w - 2, h - 2], radius=r, fill=(255, 249, 238, 120))
    im.alpha_composite(plate)

    gap = max(0.7, cell * 0.13)
    rad = max(0.6, cell * 0.30)

    # figure shadow
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for y in range(rows):
        for x in range(cols):
            c = g.d[y][x]
            if c == WHITE:
                continue
            x0 = ox + x * cw + gap / 2
            y0 = oy + y * ch + gap / 2
            sd.rounded_rectangle([x0, y0 + cell * 0.10, x0 + cw - gap, y0 + ch - gap + cell * 0.10],
                                 radius=rad, fill=(70, 46, 30, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1, cell * 0.09))))

    d = ImageDraw.Draw(im)
    for y in range(rows):
        for x in range(cols):
            c = g.d[y][x]
            if c == WHITE:
                continue
            x0 = ox + x * cw + gap / 2
            y0 = oy + y * ch + gap / 2
            x1 = x0 + cw - gap
            y1 = y0 + ch - gap
            col = c if c != BLACK else (58, 38, 26)
            d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=col + (255,))
            if cell >= 6:
                hi = tuple(min(255, int(v + (255 - v) * 0.42)) for v in col)
                d.rounded_rectangle([x0 + (x1 - x0) * 0.14, y0 + (y1 - y0) * 0.12,
                                     x1 - (x1 - x0) * 0.14, y0 + (y1 - y0) * 0.44],
                                    radius=rad * 0.6, fill=hi + (95,))
    return im


def main():
    csvs = sorted(glob.glob(os.path.join(CSV_DIR, "BonusLevel_*.csv")), key=level_number)
    thumbs = sorted([f for f in glob.glob(os.path.join(THUMB_DIR, "*")) if not f.endswith(".meta")])
    assert csvs, "no csv found"

    # ---- backup ----
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):   # never overwrite the pre-change backup
        with zipfile.ZipFile(BACKUP, "w", zipfile.ZIP_DEFLATED) as z:
            for f in csvs + thumbs:
                z.write(f, os.path.relpath(f, ROOT).replace("\\", "/"))
        print("backup ->", os.path.relpath(BACKUP, ROOT))
    else:
        print("backup exists, kept as is")

    # ---- csv rewrite ----
    info = {}
    for i, path in enumerate(csvs):
        old = read_csv(path)
        rows, cols = len(old), len(old[0])
        g = build(i + 1, cols, rows)
        write_csv(path, g.d)
        info[level_number(path)] = (g, cols, rows)
        print("csv %-24s %2dx%-2d colors=%d" % (os.path.basename(path), cols, rows, len(g.colors())))

    # ---- thumbnails ----
    for f in thumbs:
        name = os.path.basename(f)
        m = re.match(r"(\d+)", name)
        num = int(m.group(1)) if m else 1
        if num not in info:
            # e.g. 0+.png -> use the first level's art
            num = sorted(info.keys())[0]
        g = info[num][0]
        im_old = Image.open(f)
        size = im_old.size
        grid_to_image(g, size).save(f)
        print("thumb", name, size)


if __name__ == "__main__":
    main()
