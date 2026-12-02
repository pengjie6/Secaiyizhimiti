# -*- coding: utf-8 -*-
"""Rebuild AdSDK artwork: kill third-party game logos/screenshots, match the clay theme."""
import os
import sys
import math
import zipfile
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme_lib import (ROOT, P, CREAM, CREAM_2, SAND, COCOA, COCOA_D, TERRA, TERRA_D,
                       CORAL, MUSTARD, MUSTARD_D, OLIVE, TEAL, TEAL_L, PLUM, WHITE,
                       FONT_B, FONT_R, add_noise, text_img, rounded_mask, vgrad, radial,
                       soft_shadow, paste_center)
import clay_draw as cd
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

D = os.path.join(ROOT, "Assets", "AdSDK", "Resources")
BACKUP = os.path.join(ROOT, ".workbuddy", "backup", "before_adsdk_theme.zip")

FILES = ["logo.png", "雪落无声闯关600.png", "ima1.png", "ima2.png", "侧边栏底板.png",
         "按钮.png", "领取按钮.png", "ui_coin.png", "×.png", "close (2).png",
         "vd (2).png", "+.png", "Tip_NoAd.png", "ui_button_blue.png",
         "ui_button_brown.png", "ui_upgrades_frame.png", "侧边栏 (2).png"]


def out(name, im):
    im.save(os.path.join(D, name))
    print("saved", name, im.size)


def clay_card(size, radius, body=CREAM_2, edge=COCOA, border=8, seed=7):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = rounded_mask(size, radius)
    im.alpha_composite(soft_shadow(m, (0, max(2, h // 40)), max(4, h // 22), 90))
    im.paste(Image.new("RGBA", size, edge + (255,)), (0, 0), m)
    inner = rounded_mask(size, max(2, radius - border), inset=border)
    im.paste(radial(size, tuple(min(255, c + 10) for c in body), body, 1.2), (0, 0), inner)
    im = add_noise(im, 3, seed)
    im.putalpha(im.getchannel("A"))
    return im


def app_icon(size, bg, title1, title2, accent):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = rounded_mask(size, int(w * 0.20))
    im.paste(vgrad(size, tuple(min(255, c + 26) for c in bg), bg), (0, 0), m)
    # inner plate
    plate = rounded_mask(size, int(w * 0.15), inset=int(w * 0.065))
    im.paste(Image.new("RGBA", size, CREAM + (250,)), (0, 0), plate)
    d = ImageDraw.Draw(im)
    # bead row
    for i in range(5):
        cx = w * (0.24 + i * 0.13)
        col = [TERRA, MUSTARD, OLIVE, TEAL_L, CORAL][i]
        d.ellipse([cx - w * 0.026, h * 0.155 - w * 0.026, cx + w * 0.026, h * 0.155 + w * 0.026],
                  fill=col + (255,), outline=COCOA + (255,), width=max(2, int(w * 0.006)))
    t1 = text_img(title1, (int(w * 0.76), int(h * 0.20)), COCOA, outline=None, ow=0)
    im.alpha_composite(t1, ((w - t1.width) // 2, int(h * 0.24)))
    t2 = text_img(title2, (int(w * 0.60), int(h * 0.26)), accent, outline=COCOA,
                  ow=max(2, int(w * 0.012)), shadow=(0, 3, (60, 40, 28)))
    im.alpha_composite(t2, ((w - t2.width) // 2, int(h * 0.46)))
    # small mascot dots bottom
    for i, col in enumerate([TEAL_L, MUSTARD, CORAL]):
        cx = w * (0.36 + i * 0.14)
        d.ellipse([cx - w * 0.05, h * 0.79 - w * 0.05, cx + w * 0.05, h * 0.79 + w * 0.05],
                  fill=col + (255,), outline=COCOA + (255,), width=max(3, int(w * 0.009)))
    # outer border on top
    ring = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(ring).rounded_rectangle([int(w * 0.012), int(w * 0.012), w - int(w * 0.012),
                                            h - int(w * 0.012)], radius=int(w * 0.19),
                                           outline=COCOA + (255,), width=max(6, int(w * 0.022)))
    im.alpha_composite(ring)
    return add_noise(im, 3, 21)


def strip(size, body, txt_col, sub, accent):
    """small promo bar (used inside the sidebar guide)"""
    w, h = size
    im = clay_card(size, int(h * 0.42), body=body, border=max(3, int(h * 0.045)), seed=5)
    d = ImageDraw.Draw(im)
    # left bead icon
    cx, cy, r = h * 0.46, h * 0.5, h * 0.24
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent + (255,), outline=COCOA + (255,),
              width=max(2, int(h * 0.03)))
    d.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42], fill=CREAM + (255,))
    t = text_img("乐捏智取闯关", (int(w * 0.58), int(h * 0.36)), txt_col, outline=COCOA,
                 ow=max(1, int(h * 0.018)))
    im.alpha_composite(t, (int(h * 0.82), int(h * 0.14)))
    if sub:
        s2 = text_img(sub, (int(w * 0.50), int(h * 0.20)), txt_col, outline=None, ow=0)
        s2.putalpha(s2.getchannel("A").point(lambda v: int(v * 0.85)))
        im.alpha_composite(s2, (int(h * 0.84), int(h * 0.58)))
    return add_noise(im, 3, 33)


def main():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    with zipfile.ZipFile(BACKUP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in FILES:
            p = os.path.join(D, f)
            if os.path.exists(p):
                z.write(p, os.path.relpath(p, ROOT).replace("\\", "/"))
    print("backup ->", os.path.relpath(BACKUP, ROOT))

    # ---- brand ----
    out("logo.png", app_icon((600, 600), TERRA, "乐捏智取", "闯关", MUSTARD))
    out("雪落无声闯关600.png", app_icon((600, 600), TEAL, "乐捏智取", "闯关", CORAL))

    # ---- sidebar guide illustrations (was screenshots of other games) ----
    w, h = 330, 118
    for name, body, tcol, sub, accent in [("ima1.png", TERRA, CREAM, "手作黏土闯关", MUSTARD),
                                          ("ima2.png", TEAL, CREAM, "捏出你的关卡", MUSTARD)]:
        im = strip((w, h), body, tcol, sub, accent)
        out(name, im)

    # ---- generic UI, clay restyle ----
    plate = clay_card((312, 283), 34, body=CREAM_2, border=9, seed=11)
    dd = ImageDraw.Draw(plate)
    for i in range(9):
        cx = 30 + i * 32
        dd.ellipse([cx, 24, cx + 6, 30], fill=COCOA + (34,))
    for i in range(12):
        cx, cy = 26 + (i % 4) * 74, 250 + (i // 4) * 12
        dd.ellipse([cx, cy, cx + 5, cy + 5], fill=COCOA + (26,))
    out("侧边栏底板.png", plate)
    out("按钮.png", cd.button((217, 75), TERRA, radius=34))
    out("领取按钮.png", cd.button((952, 211), MUSTARD, radius=100))
    out("Tip_NoAd.png", None) if False else None
    tip = clay_card((200, 200), 30, body=CREAM, border=9, seed=13)
    t = text_img("暂无广告", (150, 54), COCOA, outline=None, ow=0)
    tip.alpha_composite(t, ((200 - t.width) // 2, (200 - t.height) // 2))
    out("Tip_NoAd.png", tip)

    coin = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(coin)
    d.ellipse([8, 8, 120, 120], fill=MUSTARD + (255,), outline=COCOA + (255,), width=7)
    d.ellipse([26, 26, 102, 102], fill=tuple(min(255, c + 18) for c in MUSTARD) + (255,))
    cd.g_star(d, 128, 128, CREAM, 5)
    out("ui_coin.png", add_noise(coin, 3, 17))

    out("侧边栏 (2).png", cd.icon_badge((54, 58), TEAL_L, cd.g_hamburger, radius=26))
    out("vd (2).png", cd.icon_badge((40, 31), TEAL, cd.g_play, radius=15, glyph_col=CREAM))
    out("+.png", cd.icon_badge((61, 65), TERRA, lambda d, w, h, c, o: (
        d.rounded_rectangle([w * 0.46, h * 0.24, w * 0.56, h * 0.78], radius=w * 0.03, fill=c + (255,)),
        d.rounded_rectangle([w * 0.26, h * 0.44, w * 0.76, h * 0.54], radius=w * 0.03, fill=c + (255,))),
        radius=30))
    out("×.png", cd.icon_badge((122, 124), CREAM, cd.g_x, radius=60, glyph_col=COCOA))
    out("close (2).png", cd.icon_badge((42, 43), TERRA, cd.g_x, radius=20))

    # 9-sliced fills: keep the body uniform so slicing stays clean
    for name, col in [("ui_button_blue.png", TEAL_L), ("ui_button_brown.png", TERRA_D)]:
        im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        m = rounded_mask((256, 256), 26)
        im.paste(vgrad((256, 256), tuple(min(255, c + 18) for c in col), col), (0, 0), m)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([3, 3, 252, 252], radius=24, outline=COCOA + (255,), width=6)
        out(name, add_noise(im, 3, 19))

    frame = clay_card((512, 512), 60, body=CREAM, border=14, seed=23)
    out("ui_upgrades_frame.png", frame)


if __name__ == "__main__":
    main()
