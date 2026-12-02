# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from theme_lib import *

LOGO_TEXT = "乐捏智取闯关"
CH_COLORS = [TERRA, CORAL, MUSTARD, OLIVE, TEAL_L, TEAL]
CH_DY = [2, -5, 3, -3, 4, -2]
PAD = 8

def draw_char(ch, color, font):
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    bb = tmp.textbbox((0, 0), ch, font=font, stroke_width=10)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    layer = Image.new("RGBA", (w + PAD * 2, h + PAD * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = PAD - bb[0], PAD - bb[1]
    d.text((ox + 2, oy + 5), ch, font=font, fill=(70, 45, 30, 105), stroke_width=10,
           stroke_fill=(70, 45, 30, 105))
    d.text((ox, oy), ch, font=font, fill=COCOA + (255,), stroke_width=10, stroke_fill=COCOA + (255,))
    light = tuple(min(255, int(c + (255 - c) * 0.30)) for c in color)
    fill = vgrad(layer.size, light, color)
    m = Image.new("L", layer.size, 0)
    ImageDraw.Draw(m).text((ox, oy), ch, font=font, fill=255, stroke_width=3, stroke_fill=255)
    fill.putalpha(m)
    layer.alpha_composite(fill)
    gl = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    gm = Image.new("L", layer.size, 0)
    ImageDraw.Draw(gm).text((ox, oy - 2), ch, font=font, fill=255, stroke_width=3, stroke_fill=255)
    band = Image.new("L", layer.size, 0)
    ImageDraw.Draw(band).rectangle([0, 0, layer.width, oy + h * 0.36], fill=45)
    gm = ImageChops.multiply(gm, band.filter(ImageFilter.GaussianBlur(6)))
    gl.paste(Image.new("RGBA", layer.size, (255, 255, 255, 255)), (0, 0), gm)
    layer.alpha_composite(gl)
    return layer

def make_logo(size=(1000, 300)):
    w, h = size
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    fsize = 200
    while fsize > 20:
        f = ImageFont.truetype(FONT_B, fsize)
        ink = 0
        for c in LOGO_TEXT:
            bb = tmp.textbbox((0, 0), c, font=f, stroke_width=10)
            ink += bb[2] - bb[0]
        if ink + PAD * 2 * len(LOGO_TEXT) <= w * 0.96 and fsize <= h * 0.68:
            break
        fsize -= 2
    layers = [draw_char(c, CH_COLORS[i % len(CH_COLORS)], f) for i, c in enumerate(LOGO_TEXT)]
    total = sum(l.width for l in layers)
    x = (w - total) / 2
    base_y = h / 2
    for l, dy in zip(layers, CH_DY):
        canvas.alpha_composite(l, (int(x), int(base_y - l.height / 2 + dy)))
        x += l.width
    deco = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    for (dx, dy, r, c) in [(w*0.022, h*0.24, 12, MUSTARD), (w*0.978, h*0.28, 10, CORAL),
                           (w*0.055, h*0.84, 7, OLIVE), (w*0.952, h*0.84, 8, MUSTARD)]:
        dd.ellipse([dx-r, dy-r, dx+r, dy+r], fill=c + (255,), outline=COCOA + (255,), width=3)
    canvas.alpha_composite(deco)
    canvas = add_noise(canvas, 3, 11)
    bb = canvas.getbbox()
    ink = canvas.crop(bb)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if ink.width <= w - 16 and ink.height <= h - 16:
        out.alpha_composite(ink, ((w - ink.width) // 2, (h - ink.height) // 2))
    else:
        r = min((w - 16) / ink.width, (h - 16) / ink.height)
        ink = ink.resize((max(1, int(ink.width * r)), max(1, int(ink.height * r))), Image.LANCZOS)
        out.alpha_composite(ink, ((w - ink.width) // 2, (h - ink.height) // 2))
    return out

if __name__ == "__main__":
    im = make_logo()
    im.save(os.path.join(ROOT, ".workbuddy/theme/logo_preview.png"))
    for bgc, name in [((255, 246, 231), "logo_check"), ((47, 97, 89), "logo_check_dark")]:
        bg = Image.new("RGB", (1000, 340), bgc)
        bg.paste(im, (0, 20), im)
        bg.save(os.path.join(ROOT, f".workbuddy/theme/{name}.png"))
    print("ok")
