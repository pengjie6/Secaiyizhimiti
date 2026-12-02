# -*- coding: utf-8 -*-
"""Clay-handcraft theme asset generator for 乐捏智取闯关 (procedural, no credits)."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = r"D:/unitystudy/project/Unity2022_益智色彩谜题/Unity2022_益智色彩谜题"
# Apache-2.0 font shipped with the project (same one the in-game TMP text uses).
FONT_B = os.path.join(ROOT, "Assets", "AdSDK", "Font", "DroidSansFallback.ttf")
FONT_R = FONT_B
BOLD = 3  # synthetic weight (px), keeps menus from looking thin

# ---------------- palette (warm clay handcraft) ----------------
CREAM      = (255, 246, 231)
CREAM_2    = (247, 231, 205)
SAND       = (233, 207, 169)
SAND_2     = (215, 184, 141)
COCOA      = (74, 52, 38)
COCOA_D    = (52, 35, 25)
TERRA      = (212, 104, 74)
TERRA_D    = (176, 76, 52)
CORAL      = (238, 141, 108)
MUSTARD    = (240, 178, 60)
MUSTARD_D  = (206, 143, 33)
OLIVE      = (140, 168, 117)
OLIVE_D    = (104, 132, 84)
TEAL       = (47, 97, 89)
TEAL_L     = (86, 141, 130)
PLUM       = (122, 84, 104)
WHITE      = (255, 253, 247)

def P(p): return os.path.join(ROOT, p)

def load(p):
    im = Image.open(os.path.join(ROOT, "Assets", p))
    return im.convert("RGBA")

def save(rel, im):
    p = P(rel)
    im.save(p)
    print("saved", rel, im.size)

# ---------------- helpers ----------------
def vgrad(size, top, bottom):
    w, h = size
    t = np.linspace(0, 1, h)[:, None]
    arr = np.zeros((h, w, 3), np.float32)
    for i in range(3):
        arr[:, :, i] = (1 - t) * top[i] + t * bottom[i]
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")

def radial(size, inner, outer, power=1.6):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h * 0.32
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (max(w, h) * 0.75)
    r = np.clip(r, 0, 1) ** power
    arr = np.zeros((h, w, 3), np.float32)
    for i in range(3):
        arr[:, :, i] = (1 - r) * inner[i] + r * outer[i]
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")

def noise_img(size, amount=6, blur=1.2, seed=3):
    w, h = size
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (h, w)).astype(np.float32)
    n = np.clip(n, -3 * amount, 3 * amount)
    im = Image.fromarray(((n + 128)).clip(0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(blur))
    return im

def add_noise(im, amount=5, seed=3, blur=1.1):
    n = noise_img(im.size, amount, blur, seed).convert("RGB")
    base = im.convert("RGB")
    out = ImageChops.add(base, n, scale=1, offset=-128)
    out = out.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out

def soft_shadow(mask, offset=(0, 10), blur=16, opacity=110, color=(74, 52, 38)):
    sh = Image.new("RGBA", (mask.width, mask.height), (0, 0, 0, 0))
    a = mask.filter(ImageFilter.GaussianBlur(blur))
    a = a.point(lambda v: int(v * opacity / 255))
    sh.paste(Image.new("RGBA", mask.size, color + (255,)), (0, 0), a)
    sh = ImageChops.offset(sh, offset[0], offset[1])
    return sh

def rounded_mask(size, radius, inset=0):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([inset, inset, size[0] - 1 - inset, size[1] - 1 - inset],
                        radius=max(1, radius), fill=255)
    return m

def clay_surface(size, base, radius, border=10, border_col=COCOA, top_light=True,
                 shadow=True, seed=7, border_alpha=255, inner_line=None):
    """Rounded clay slab with thick outline, top highlight and drop shadow."""
    w, h = size
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    body = radial(size, tuple(min(255, c + 12) for c in base), base, 1.3)
    m = rounded_mask(size, radius, inset=border // 2)
    if shadow:
        canvas.alpha_composite(soft_shadow(m, (0, max(2, border // 2)), max(4, border), 95))
    outline = rounded_mask(size, radius, inset=0)
    canvas.paste(Image.new("RGBA", size, border_col + (border_alpha,)), (0, 0), outline)
    canvas.paste(body, (0, 0), m)
    # inner top highlight
    if top_light:
        hi = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(hi)
        pad = border + max(3, radius // 6)
        d.rounded_rectangle([pad, pad, w - pad, h * 0.55], radius=max(2, radius - border),
                            fill=(255, 255, 255, 46))
        hi = hi.filter(ImageFilter.GaussianBlur(max(2, border * 0.7)))
        hi.putalpha(ImageChops.multiply(hi.getchannel("A"), m))
        canvas.alpha_composite(hi)
    if inner_line:
        d = ImageDraw.Draw(canvas)
        pad = border + 4
        d.rounded_rectangle([pad, pad, w - pad, h - pad], radius=max(2, radius - border - 3),
                            outline=inner_line + (90,), width=2)
    out = add_noise(canvas, 4, seed)
    out.putalpha(canvas.getchannel("A"))
    return out

def fit_font(text, box_w, box_h, font_path=FONT_B, max_size=400, spacing=1.0):
    size = max_size
    while size > 6:
        f = ImageFont.truetype(font_path, size)
        bb = f.getbbox(text)
        tw = (bb[2] - bb[0]) * spacing
        th = bb[3] - bb[1]
        if tw <= box_w and th <= box_h:
            return f
        size -= 2
    return ImageFont.truetype(font_path, 8)

def text_img(text, size, fill, font_path=FONT_B, outline=None, ow=0, shadow=None,
             grad=None, spacing=0, stroke_soft=None, weight=None):
    weight = BOLD if weight is None else weight
    w, h = size
    f = fit_font(text, w * 0.94, h * 0.94, font_path)
    weight = int(max(0, min(weight, round(f.size * 0.030))))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=ow)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (w - tw) / 2 - bb[0]
    y = (h - th) / 2 - bb[1]
    if shadow:
        d.text((x + shadow[0], y + shadow[1]), text, font=f, fill=shadow[2] + (200,),
               stroke_width=ow, stroke_fill=shadow[2] + (200,))
    if stroke_soft:
        d.text((x, y), text, font=f, fill=stroke_soft + (255,), stroke_width=ow + 6,
               stroke_fill=stroke_soft + (255,))
    if outline:
        d.text((x, y), text, font=f, fill=fill + (255,), stroke_width=ow + weight,
               stroke_fill=outline + (255,))
        d.text((x, y), text, font=f, fill=fill + (255,), stroke_width=weight,
               stroke_fill=fill + (255,))
    else:
        d.text((x, y), text, font=f, fill=fill + (255,), stroke_width=weight,
               stroke_fill=fill + (255,))
    if grad:
        gm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gm)
        gd.text((x, y), text, font=f, fill=(255, 255, 255, 255), stroke_width=ow,
                stroke_fill=(255, 255, 255, 255))
        g = vgrad((w, h), grad[0], grad[1])
        g.putalpha(gm.getchannel("A"))
        layer = g
        if outline:
            o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            od = ImageDraw.Draw(o)
            od.text((x, y), text, font=f, fill=outline + (255,), stroke_width=ow,
                    stroke_fill=outline + (255,))
            o.alpha_composite(layer)
            layer = o
    return layer

def paste_center(canvas, im):
    canvas.alpha_composite(im, ((canvas.width - im.width) // 2, (canvas.height - im.height) // 2))

def star_polygon(cx, cy, r_out, r_in, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def draw_star(size, color, outline=COCOA, ow=6, shadow=True):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    r = min(w, h) / 2 - ow
    pts = star_polygon(cx, cy, r, r * 0.47)
    if shadow:
        im.alpha_composite(soft_shadow(Image.new("L", size, 0)))
    d.polygon(pts, fill=color + (255,), outline=outline + (255,), width=ow)
    # gloss
    gl = Image.new("RGBA", size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.polygon(star_polygon(cx, cy * 0.92, r * 0.55, r * 0.26), fill=(255, 255, 255, 60))
    gl = gl.filter(ImageFilter.GaussianBlur(3))
    im.alpha_composite(gl)
    return add_noise(im, 3, 5)

def hsv_shift(im, dh=0.0, ds=1.0, dv=1.0, tint=None, mix=0.0):
    import colorsys
    arr = np.array(im.convert("RGBA")).astype(np.float32) / 255.0
    a = arr[:, :, 3:4]
    rgb = arr[:, :, :3]
    mx = rgb.max(2); mn = rgb.min(2)
    v = mx
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    # hue
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    hh = np.zeros_like(mx)
    d = mx - mn + 1e-6
    idx = (mx == r); hh[idx] = ((g[idx] - b[idx]) / d[idx]) % 6
    idx = (mx == g) & (mx != r); hh[idx] = ((b[idx] - r[idx]) / d[idx]) + 2
    idx = (mx == b) & (mx != r) & (mx != g); hh[idx] = ((r[idx] - g[idx]) / d[idx]) + 4
    hh = (hh / 6.0 + dh) % 1.0
    s = np.clip(s * ds, 0, 1) * (mn < mx)
    v = np.clip(v * dv, 0, 1)
    i = np.floor(hh * 6).astype(int) % 6
    f = hh * 6 - np.floor(hh * 6)
    p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    out = np.zeros_like(rgb)
    for k, (rr, gg, bb) in enumerate([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]):
        m = (i == k)
        out[:, :, 0][m] = rr[m]; out[:, :, 1][m] = gg[m]; out[:, :, 2][m] = bb[m]
    if tint is not None and mix > 0:
        tcol = np.array(tint, np.float32) / 255.0
        out = out * (1 - mix) + tcol * mix
    res = np.concatenate([np.clip(out, 0, 1) * 255, a * 255], axis=2).astype(np.uint8)
    return Image.fromarray(res, "RGBA")

def matte(im, strength=0.22, tint=(255, 240, 220)):
    """reduce specular gloss, add warm matte feel"""
    arr = np.array(im.convert("RGBA")).astype(np.float32)
    rgb = arr[:, :, :3]
    lum = rgb.mean(2, keepdims=True)
    hi = np.clip((lum - 200) / 55, 0, 1) * strength
    rgb = rgb * (1 - hi) + np.array(tint, np.float32) * hi
    arr[:, :, :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")

def add_outline(im, color=COCOA, width=4, alpha=255):
    a = im.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    grown = a.filter(ImageFilter.MaxFilter(width * 2 + 1))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", im.size, color + (alpha,)), (0, 0), grown)
    out.alpha_composite(im)
    return out

def sprite_like(im, pad_ratio=0.0):
    return im
