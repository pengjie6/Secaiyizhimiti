# -*- coding: utf-8 -*-
"""Procedural re-skin for 乐捏智取闯关 - clay handcraft theme."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from theme_lib import *
import numpy as np

random.seed(11)


def paper_base(size, top=(255, 251, 242), bot=(250, 236, 214)):
    w, h = size
    im = vgrad(size, top, bot)
    # fine dot grid
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    step = max(18, min(w, h) // 26)
    for y in range(step, h, step):
        for x in range(step, w, step):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(196, 168, 132, 34))
    im.alpha_composite(lay)
    return add_noise(im, 3, 17)

def sticker_block(im, cx, cy, s, color, rot=0, alpha=255, outline=4, shadow=True):
    pad = int(s * 0.9)
    box = Image.new("RGBA", (int(s * 2 + pad), int(s * 2 + pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    b = pad / 2
    if shadow:
        sh = Image.new("RGBA", box.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle([b, b + s * 0.10, b + s * 2, b + s * 2 + s * 0.10], radius=s * 0.34,
                             fill=(90, 60, 40, 70))
        sh = sh.filter(ImageFilter.GaussianBlur(max(2, s * 0.09)))
        box.alpha_composite(sh)
    d.rounded_rectangle([b, b, b + s * 2, b + s * 2], radius=s * 0.34, fill=color + (alpha,),
                        outline=COCOA + (min(255, alpha),), width=outline)
    gl = Image.new("RGBA", box.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.rounded_rectangle([b + s * 0.30, b + s * 0.20, b + s * 1.70, b + s * 0.60], radius=s * 0.20,
                         fill=(255, 255, 255, int(alpha * 0.18)))
    gl = gl.filter(ImageFilter.GaussianBlur(max(2, s * 0.10)))
    box.alpha_composite(gl)
    if rot:
        box = box.rotate(rot, resample=Image.BICUBIC, expand=False)
    im.alpha_composite(box, (int(cx - box.width / 2), int(cy - box.height / 2)))

def sticker_star(im, cx, cy, s, color, rot=0, alpha=255):
    pad = int(s * 1.4)
    box = Image.new("RGBA", (int(s * 2 + pad), int(s * 2 + pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    c = box.width / 2
    pts = star_polygon(c, c, s, s * 0.46, 5, -90 + rot)
    d.polygon([(x, y + s * 0.08) for x, y in pts], fill=(90, 60, 40, 60))
    d.polygon(pts, fill=color + (alpha,), outline=COCOA + (min(255, alpha),), width=max(3, int(s * 0.10)))
    im.alpha_composite(box, (int(cx - c), int(cy - c)))

def clay_tree(im, cx, base_y, s, leaf=(140, 168, 117), trunk=(150, 108, 74)):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([cx - s * 0.10, base_y - s * 0.55, cx + s * 0.10, base_y], radius=s * 0.06,
                        fill=trunk + (255,), outline=COCOA + (255,), width=max(2, int(s * 0.05)))
    for (dx, dy, r) in [(0, -0.85, 0.42), (-0.30, -0.62, 0.32), (0.30, -0.62, 0.32)]:
        d.ellipse([cx + s * dx - s * r, base_y + s * dy - s * r,
                   cx + s * dx + s * r, base_y + s * dy + s * r],
                  fill=leaf + (255,), outline=COCOA + (255,), width=max(2, int(s * 0.05)))

# ---------------------------------------------------------------- backgrounds
def clay_wall(size, base=CREAM_2, dark=SAND, accent=(TERRA, TEAL_L, MUSTARD, OLIVE), density=1.0):
    w, h = size
    im = paper_base(size, tuple(min(255, c + 8) for c in base), base)
    # big arch top
    arch = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(arch)
    d.pieslice([-w * 0.35, -h * 0.22, w * 0.65, h * 0.30], start=180, end=360, fill=SAND + (60,))
    d.pieslice([w * 0.42, -h * 0.16, w * 1.30, h * 0.26], start=180, end=360, fill=TERRA + (26,))
    im.alpha_composite(arch)
    rng = random.Random(5)
    n = int(9 * density)
    for i in range(n):
        edge = i % 4
        if edge == 0: cx, cy = rng.uniform(0, w), rng.uniform(0.02, 0.12) * h
        elif edge == 1: cx, cy = rng.uniform(0.88, 1.0) * w, rng.uniform(0.05, 0.9) * h
        elif edge == 2: cx, cy = rng.uniform(0, w), rng.uniform(0.88, 0.98) * h
        else: cx, cy = rng.uniform(0.0, 0.10) * w, rng.uniform(0.10, 0.9) * h
        s = rng.uniform(w * 0.035, w * 0.06)
        col = rng.choice(accent)
        if rng.random() < 0.3:
            sticker_star(im, cx, cy, s * 1.1, col, rng.uniform(-20, 20), alpha=170)
        else:
            sticker_block(im, cx, cy, s, col, rng.uniform(-16, 16), alpha=170)
    return add_noise(im, 3, 21)

def loading_bg(size=(1080, 1920)):
    w, h = size
    im = paper_base(size, (255, 250, 240), (248, 228, 200))
    # bottom clay hills (solid, clipped)
    for col, ypos, rad in [(SAND, 0.82, 1.4), (TERRA, 0.92, 1.2)]:
        hills = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(hills)
        d.ellipse([-w * 0.35, h * ypos, w * 1.15, h * (ypos + rad)], fill=col + (255,))
        d.ellipse([-w * 0.35, h * ypos, w * 1.15, h * (ypos + rad)], outline=COCOA + (255,), width=8)
        im.alpha_composite(hills)

    # dotted ring
    ring = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    for i in range(40):
        a = i / 40 * math.tau
        cx, cy = w / 2 + math.cos(a) * w * 0.42, h * 0.37 + math.sin(a) * w * 0.42
        rr = 8 if i % 3 == 0 else 4
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=MUSTARD + (140,))
    im.alpha_composite(ring)
    # floating stickers around edges
    for (fx, fy, sc, col, isstar) in [(0.13, 0.10, 0.055, TERRA, False), (0.86, 0.13, 0.048, TEAL_L, True),
                                      (0.08, 0.30, 0.040, MUSTARD, True), (0.92, 0.33, 0.042, OLIVE, False),
                                      (0.18, 0.66, 0.045, MUSTARD, False), (0.82, 0.70, 0.040, CORAL, True),
                                      (0.50, 0.075, 0.038, CORAL, False)]:
        if isstar:
            sticker_star(im, w * fx, h * fy, w * sc, col, 12)
        else:
            sticker_block(im, w * fx, h * fy, w * sc, col, 10)
    return add_noise(im, 3, 33)

def scenic_bg(size, sky_top=(255, 245, 226), sky_bot=(250, 224, 192), hills=((OLIVE, 0.62), (TEAL_L, 0.72), (TEAL, 0.84)),
              hillsize=1.0, blocks=True):
    w, h = size
    im = paper_base(size, sky_top, sky_bot)
    # sun
    sx, sy, sr = w * 0.72, h * 0.14, w * 0.10
    d = ImageDraw.Draw(im)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=MUSTARD + (255,), outline=COCOA + (255,), width=max(3, int(w * 0.006)))
    # clouds (single blob with outline)
    rng = random.Random(3)
    for i in range(3):
        cx, cy = rng.uniform(w * 0.14, w * 0.62), rng.uniform(h * 0.07, h * 0.20)
        s = w * rng.uniform(0.055, 0.080)
        cw, ch = int(s * 4.2), int(s * 2.2)
        cloud = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(cloud)
        for dx, dy, rr in [(-1.15, 0.30, 0.72), (-0.30, -0.10, 1.0), (0.75, 0.22, 0.78)]:
            d2.ellipse([cw/2 + dx*s - s*rr, ch*0.62 + dy*s - s*rr,
                        cw/2 + dx*s + s*rr, ch*0.62 + dy*s + s*rr], fill=(255, 253, 246, 255))
        alpha = cloud.getchannel("A").point(lambda v: 255 if v > 30 else 0)
        edge = alpha.filter(ImageFilter.MaxFilter(7))
        edge = ImageChops.subtract(edge, alpha)
        cloud.paste(Image.new("RGBA", cloud.size, COCOA + (90,)), (0, 0), edge)
        im.alpha_composite(cloud, (int(cx - cw/2), int(cy - ch/2)))
    # hills
    for col, ypos in hills:
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        d2 = ImageDraw.Draw(layer)
        base_y = h * ypos
        pts = [(0, h + 10)]
        for i in range(0, w + 40, 30):
            y = base_y + math.sin(i / (w * 0.24) + ypos * 11) * h * 0.035 * hillsize                 + math.sin(i / (w * 0.09) + 2) * h * 0.010 * hillsize
            pts.append((i, y))
        pts.append((w, h + 10))
        d2.polygon(pts, fill=col + (255,))
        d2.line([(x, y) for x, y in pts[1:-1]], fill=COCOA + (170,), width=max(3, int(w * 0.005)))
        im.alpha_composite(layer)
    if blocks:
        rng = random.Random(7)
        for i in range(4):
            cx = w * (0.10 + 0.26 * i) + rng.uniform(-w * 0.02, w * 0.02)
            cy = h * (0.74 + 0.03 * math.sin(i * 1.7))
            s = w * rng.uniform(0.020, 0.030)
            sticker_block(im, cx, cy, s, rng.choice([TERRA, MUSTARD, CORAL, PLUM]), rng.uniform(-14, 14))
        for i in range(2):
            clay_tree(im, w * rng.uniform(0.12, 0.88), h * rng.uniform(0.86, 0.90), w * 0.075)
    return add_noise(im, 3, 44)

# ---------------------------------------------------------------- panels
def panel(size, radius=46, body=(252, 240, 220), border=10, header=None, header_h=0,
          header_color=TEAL, title=None, title_col=CREAM, inner=None, border_col=COCOA,
          shadow=True, dots=True):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = rounded_mask((w, h), radius)
    if shadow:
        im.alpha_composite(soft_shadow(mask, (0, max(4, h // 90)), max(8, h // 40), 100))
    # outline
    im.paste(Image.new("RGBA", (w, h), border_col + (255,)), (0, 0), mask)
    # body
    inner_r = max(2, radius - border)
    body_mask = rounded_mask((w, h), inner_r, inset=border)
    body_img = radial((w, h), tuple(min(255, c + 8) for c in body), body, 1.15)
    im.paste(body_img, (0, 0), body_mask)
    if header and header_h:
        hh = header_h
        hm = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(hm)
        d.rounded_rectangle([border, border, w - 1 - border, border + hh], radius=inner_r, fill=255)
        d.rectangle([border, border + hh - inner_r, w - 1 - border, border + hh], fill=255)
        himg = vgrad((w, h), tuple(min(255, c + 22) for c in header_color), header_color)
        im.paste(himg, (0, 0), hm)
        # header highlight line
        d = ImageDraw.Draw(im)
        d.line([(border + inner_r, border + hh), (w - border - inner_r, border + hh)],
               fill=border_col + (60,), width=2)
        if title:
            t = text_img(title, (w - 60, hh - 10), title_col, outline=border_col, ow=2,
                         shadow=(2, 3, (40, 26, 18)))
            im.alpha_composite(t, (30, border + 4))
    if inner:
        pad = int(w * 0.045)
        im.alpha_composite(inner, (pad, pad))
    if dots:
        d = ImageDraw.Draw(im)
        step = max(18, w // 42)
        for x in range(border + inner_r + 6, w - border - inner_r - 6, step):
            d.ellipse([x, h - border - 15, x + 5, h - border - 10], fill=border_col + (26,))
    out = add_noise(im, 4, 55)
    out.putalpha(im.getchannel("A"))
    return out

def button(size, color, radius=None, label=None, label_col=CREAM, outline_col=COCOA,
           text_size=0.52, dark_edge=True, gloss=True):
    w, h = size
    radius = radius if radius is not None else min(w, h) * 0.28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pad = max(3, int(min(w, h) * 0.045))
    mask = rounded_mask((w, h), radius, inset=pad)
    im.alpha_composite(soft_shadow(mask, (0, max(3, int(h * 0.05))), max(6, int(h * 0.16)), 95))
    om = rounded_mask((w, h), radius)
    im.paste(Image.new("RGBA", (w, h), outline_col + (255,)), (0, 0), om)
    top = tuple(min(255, c + 26) for c in color)
    body = vgrad((w, h), top, color)
    im.paste(body, (0, 0), mask)
    if dark_edge:
        de = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(de)
        d.rounded_rectangle([pad, h * 0.74, w - pad, h - pad], radius=radius * 0.85,
                            fill=tuple(max(0, int(c * 0.72)) for c in color) + (255,))
        de.putalpha(ImageChops.multiply(de.getchannel("A"), mask))
        im.alpha_composite(de.filter(ImageFilter.GaussianBlur(1.2)))
    if gloss:
        gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(gl)
        d.rounded_rectangle([pad + w * 0.05, pad + h * 0.12, w - pad - w * 0.05, h * 0.38],
                            radius=radius * 0.8, fill=(255, 255, 255, 46))
        gl = gl.filter(ImageFilter.GaussianBlur(max(3, h * 0.09)))
        gl.putalpha(ImageChops.multiply(gl.getchannel("A"), mask))
        im.alpha_composite(gl)
    if label:
        t = text_img(label, (int(w * 0.86), int(h * text_size)), label_col,
                     outline=outline_col, ow=max(1, int(h * 0.02)), shadow=(1, 2, (40, 26, 18)))
        paste_center(im, t)
    out = add_noise(im, 4, 66)
    out.putalpha(im.getchannel("A"))
    return out

def flat(size, color, radius=0, noise_seed=3):
    w, h = size
    im = Image.new("RGBA", (w, h), color + (255,))
    if radius:
        m = rounded_mask((w, h), radius)
        im.putalpha(m)
    im = add_noise(im, 3, noise_seed)
    return im

# ---------------------------------------------------------------- icons
def icon_badge(size, color, glyph_fn, glyph_col=CREAM, radius=None, border=COCOA, ow=None):
    w, h = size
    im = button(size, color, radius=radius, outline_col=border or color, dark_edge=False, gloss=True)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    glyph_fn(ImageDraw.Draw(layer), w, h, glyph_col, ow or max(2, int(min(w, h) * 0.06)))
    im.alpha_composite(layer)
    return im

def g_gear(d, w, h, col, ow):
    cx, cy = w / 2, h / 2
    r = min(w, h) * 0.30
    for i in range(8):
        a = i * math.tau / 8
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        d.rounded_rectangle([x - r * 0.20, y - r * 0.20, x + r * 0.20, y + r * 0.20], radius=r * 0.06, fill=col + (255,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    d.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42], fill=(0, 0, 0, 0))

def g_x(d, w, h, col, ow):
    m = min(w, h)
    a, b = w / 2 - m * 0.22, h / 2 - m * 0.22
    c, e = w / 2 + m * 0.22, h / 2 + m * 0.22
    d.line([a, b, c, e], fill=col + (255,), width=int(ow * 2))
    d.line([c, b, a, e], fill=col + (255,), width=int(ow * 2))

def g_play(d, w, h, col, ow):
    m = min(w, h)
    d.polygon([(w * 0.38, h * 0.28), (w * 0.38, h * 0.72), (w * 0.74, h * 0.5)], fill=col + (255,))

def g_arrow(d, w, h, col, ow):
    d.polygon([(w * 0.30, h * 0.28), (w * 0.70, h * 0.5), (w * 0.30, h * 0.72)], fill=col + (255,))

def g_replay(d, w, h, col, ow):
    m = min(w, h); r = m * 0.28; cx, cy = w / 2, h / 2
    d.arc([cx - r, cy - r, cx + r, cy + r], start=40, end=330, fill=col + (255,), width=int(ow * 2))
    d.polygon([(cx + r * 0.55, cy - r * 0.95), (cx + r * 1.05, cy - r * 0.35), (cx + r * 0.15, cy - r * 0.30)],
              fill=col + (255,))

def g_sound(d, w, h, col, ow, on=True):
    d.polygon([(w * 0.18, h * 0.38), (w * 0.34, h * 0.38), (w * 0.50, h * 0.24), (w * 0.50, h * 0.76),
               (w * 0.34, h * 0.62), (w * 0.18, h * 0.62)], fill=col + (255,))
    if on:
        d.arc([w * 0.46, h * 0.30, w * 0.80, h * 0.70], start=-60, end=60, fill=col + (255,), width=int(ow * 1.6))
        d.arc([w * 0.42, h * 0.20, w * 0.94, h * 0.80], start=-60, end=60, fill=col + (255,), width=int(ow * 1.6))
    else:
        d.line([w * 0.58, h * 0.38, w * 0.82, h * 0.62], fill=col + (255,), width=int(ow * 1.8))
        d.line([w * 0.82, h * 0.38, w * 0.58, h * 0.62], fill=col + (255,), width=int(ow * 1.8))

def g_music(d, w, h, col, ow, on=True):
    d.ellipse([w * 0.24, h * 0.58, w * 0.44, h * 0.74], fill=col + (255,))
    d.ellipse([w * 0.58, h * 0.48, w * 0.78, h * 0.64], fill=col + (255,))
    d.rectangle([w * 0.40, h * 0.28, w * 0.44, h * 0.68], fill=col + (255,))
    d.rectangle([w * 0.74, h * 0.18, w * 0.78, h * 0.58], fill=col + (255,))
    d.rectangle([w * 0.40, h * 0.28, w * 0.78, h * 0.36], fill=col + (255,))
    if not on:
        d.line([w * 0.22, h * 0.20, w * 0.80, h * 0.84], fill=(212, 104, 74, 255), width=int(ow * 1.6))

def g_vibrate(d, w, h, col, ow, on=True):
    d.rounded_rectangle([w * 0.36, h * 0.18, w * 0.64, h * 0.82], radius=w * 0.07,
                        outline=col + (255,), width=int(ow * 1.5))
    d.rectangle([w * 0.45, h * 0.72, w * 0.55, h * 0.77], fill=col + (255,))
    for s in (-1, 1):
        for k in range(2):
            x = w * 0.5 + s * (w * 0.20 + k * w * 0.08)
            d.arc([x - w * 0.06, h * 0.36, x + w * 0.06, h * 0.64], start=-70 if s > 0 else 110,
                  end=70 if s > 0 else 250, fill=col + (255,), width=int(ow * 1.4))
    if not on:
        d.line([w * 0.22, h * 0.20, w * 0.80, h * 0.84], fill=(212, 104, 74, 255), width=int(ow * 1.6))

def g_bulb(d, w, h, col, ow):
    cx, cy = w / 2, h * 0.42
    r = min(w, h) * 0.22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    d.rounded_rectangle([cx - r * 0.45, cy + r * 0.75, cx + r * 0.45, cy + r * 1.45], radius=r * 0.15, fill=col + (255,))
    for i in range(8):
        a = i * math.tau / 8
        x1, y1 = cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45
        x2, y2 = cx + math.cos(a) * r * 1.85, cy + math.sin(a) * r * 1.85
        d.line([x1, y1, x2, y2], fill=col + (255,), width=int(ow))

def g_hand(d, w, h, col, ow):
    m = min(w, h)
    d.ellipse([w * 0.40, h * 0.46, w * 0.62, h * 0.74], fill=col + (255,))
    d.rounded_rectangle([w * 0.44, h * 0.22, w * 0.52, h * 0.60], radius=m * 0.04, fill=col + (255,))
    d.rounded_rectangle([w * 0.52, h * 0.30, w * 0.58, h * 0.62], radius=m * 0.03, fill=col + (255,))
    d.rounded_rectangle([w * 0.34, h * 0.50, w * 0.44, h * 0.70], radius=m * 0.05, fill=col + (255,))
    for i in range(3):
        cx = w * 0.50 + i * w * 0.05
        d.arc([cx - m * 0.10, h * 0.10, cx + m * 0.10, h * 0.34], start=200, end=340,
              fill=(255, 255, 255, 110), width=max(2, ow // 2))

def g_cube(d, w, h, col, ow):
    m = min(w, h)
    cx, cy, s = w / 2, h / 2, m * 0.24
    top = [(cx, cy - s * 1.3), (cx + s * 1.15, cy - s * 0.65), (cx, cy), (cx - s * 1.15, cy - s * 0.65)]
    left = [(cx - s * 1.15, cy - s * 0.65), (cx, cy), (cx, cy + s * 1.3), (cx - s * 1.15, cy + s * 0.65)]
    right = [(cx + s * 1.15, cy - s * 0.65), (cx, cy), (cx, cy + s * 1.3), (cx + s * 1.15, cy + s * 0.65)]
    d.polygon(left, fill=tuple(max(0, int(c * 0.82)) for c in col) + (255,))
    d.polygon(right, fill=tuple(max(0, int(c * 0.92)) for c in col) + (255,))
    d.polygon(top, fill=tuple(min(255, int(c * 1.12)) for c in col) + (255,))

def g_hammer(d, w, h, col, ow):
    m = int(min(w, h) * 1.05)
    sq = Image.new("RGBA", (m, m), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sq)
    sd.rounded_rectangle([m * 0.455, m * 0.34, m * 0.545, m * 0.90], radius=m * 0.025,
                         fill=(176, 132, 92, 255), outline=COCOA + (255,), width=max(2, int(m * 0.045)))
    sd.rounded_rectangle([m * 0.24, m * 0.14, m * 0.76, m * 0.36], radius=m * 0.05,
                         fill=col + (255,), outline=COCOA + (255,), width=max(2, int(m * 0.045)))
    sd.rounded_rectangle([m * 0.30, m * 0.18, m * 0.70, m * 0.24], radius=m * 0.02, fill=(255, 255, 255, 80))
    sq = sq.rotate(-35, resample=Image.BICUBIC)
    d._image.paste(sq, (int((w - m) / 2), int((h - m) / 2)), sq)

def g_star(d, w, h, col, ow):
    d.polygon(star_polygon(w / 2, h / 2, min(w, h) * 0.34, min(w, h) * 0.16), fill=col + (255,))

def g_trophy(d, w, h, col, ow):
    d.rounded_rectangle([w * 0.32, h * 0.22, w * 0.68, h * 0.52], radius=w * 0.06, fill=col + (255,))
    d.rectangle([w * 0.46, h * 0.52, w * 0.54, h * 0.66], fill=col + (255,))
    d.rounded_rectangle([w * 0.34, h * 0.66, w * 0.66, h * 0.76], radius=h * 0.03, fill=col + (255,))


# ---------------------------------------------------------------- misc draws
def star_rating(size, color=MUSTARD, empty=False):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    c = color if not empty else SAND_2
    st = draw_star(size, c, COCOA, max(3, size[0] // 26))
    im.alpha_composite(st)
    return im

def progress_bar(size, fill_col=MUSTARD, track_col=(226, 205, 176), radius=None, ratio=1.0):
    w, h = size
    r = h / 2
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    im.alpha_composite(soft_shadow(rounded_mask(size, r), (0, 2), 4, 70))
    om = rounded_mask(size, r)
    im.paste(Image.new("RGBA", size, COCOA + (255,)), (0, 0), om)
    ins = max(2, int(h * 0.10))
    tm = rounded_mask(size, r, inset=ins)
    im.paste(Image.new("RGBA", size, track_col + (255,)), (0, 0), tm)
    if ratio > 0:
        fw = max(int(w * ratio), int(h * 1.2))
        fm = rounded_mask((fw, h), r, inset=ins)
        fimg = vgrad((fw, h), tuple(min(255, c + 30) for c in fill_col), fill_col)
        im.paste(fimg, (0, 0), fm)
        gl = Image.new("RGBA", (fw, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(gl)
        d.rounded_rectangle([ins + 2, ins + 1, fw - ins - 2, h * 0.45], radius=r * 0.6, fill=(255, 255, 255, 60))
        gl = gl.filter(ImageFilter.GaussianBlur(max(1, h * 0.04)))
        gl.putalpha(ImageChops.multiply(gl.getchannel("A"), fm))
        im.alpha_composite(gl)
    return add_noise(im, 3, 9)


def g_skip(d, w, h, col, ow):
    d.polygon([(w*0.26, h*0.32), (w*0.26, h*0.68), (w*0.55, h*0.5)], fill=col+(255,))
    d.rounded_rectangle([w*0.60, h*0.30, w*0.71, h*0.70], radius=w*0.02, fill=col+(255,))

def g_play_big(d, w, h, col, ow):
    m = min(w, h)
    d.ellipse([w*0.5-m*0.34, h*0.5-m*0.34, w*0.5+m*0.34, h*0.5+m*0.34], fill=(255,255,255,45))
    d.polygon([(w*0.42, h*0.34), (w*0.42, h*0.66), (w*0.68, h*0.5)], fill=col+(255,))

def g_hamburger(d, w, h, col, ow):
    for i, y in enumerate([0.34, 0.48, 0.62]):
        d.rounded_rectangle([w * 0.28, h * y, w * 0.72, h * (y + 0.055)], radius=h * 0.03, fill=col + (255,))
