# -*- coding: utf-8 -*-
"""修复两处可见性问题：
1) btn_jili.png（激励视频按钮）在 UI 里被压成 128x128，原图 512x372 比例不符 + 字号偏小；
   改为 512x512 方形构图，字号放大，保证小尺寸下可读。
2) ima1.png / ima2.png（侧边栏教程里的两张示意截图）恢复为原始内容，
   仅把背景色调成新主题（陶土条 / 奶油纸），并把旧品牌图标与名字换成「乐捏智取闯关」。
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme_lib import (ROOT, CREAM, SAND, COCOA, COCOA_D, TERRA, TERRA_D, TEAL,
                       TEAL_L, MUSTARD, MUSTARD_D, WHITE, FONT_B, text_img,
                       rounded_mask, soft_shadow, vgrad, add_noise, paste_center)  # noqa
import clay_draw as C  # noqa

OUT = os.path.join(ROOT, ".workbuddy", "theme", "out_fix")
os.makedirs(OUT, exist_ok=True)
REC = os.path.join(ROOT, ".workbuddy", "recover")


# ------------------------------------------------------------------ 1. 激励按钮
def make_jili(size=(512, 512)):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card = [26, 42, w - 26, h - 44]
    radius = int((card[2] - card[0]) * 0.20)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(card, radius=radius, fill=255)
    im.alpha_composite(soft_shadow(mask, (0, 12), 16, 110))
    # 描边
    om = Image.new("L", (w, h), 0)
    ImageDraw.Draw(om).rounded_rectangle(card, radius=radius, fill=255)
    im.paste(Image.new("RGBA", (w, h), COCOA + (255,)), (0, 0), om)
    # 卡片本体
    inner = [card[0] + 11, card[1] + 11, card[2] - 11, card[3] - 11]
    body_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(body_mask).rounded_rectangle(inner, radius=radius - 8, fill=255)
    im.paste(vgrad((w, h), (255, 252, 244), (250, 236, 213)), (0, 0), body_mask)
    # 文字：看短片 / 领黏土
    t1 = text_img("看短片", (inner[2] - inner[0] - 140, 106), TERRA, outline=COCOA,
                  ow=6, shadow=(0, 5, (60, 36, 24)))
    t2 = text_img("领黏土", (inner[2] - inner[0] - 140, 106), TEAL, outline=COCOA,
                  ow=6, shadow=(0, 5, (60, 36, 24)))
    gap = 22
    total_h = t1.height + gap + t2.height
    y0 = card[1] + (card[3] - card[1] - total_h) // 2 - 6
    im.alpha_composite(t1, ((w - t1.width) // 2, y0))
    im.alpha_composite(t2, ((w - t2.width) // 2, y0 + t1.height + gap))
    # 顶部黄钉
    d = ImageDraw.Draw(im)
    cx = w // 2
    d.ellipse([cx - 34, 4, cx + 34, 72], fill=MUSTARD_D + (255,))
    d.ellipse([cx - 28, 8, cx + 28, 66], fill=MUSTARD + (255,))
    d.ellipse([cx - 13, 18, cx + 3, 34], fill=(255, 236, 178, 220))
    # 底部金币
    for i, bx in enumerate((-64, 0, 64)):
        cy = card[3] - 4
        r = 26 if i == 1 else 22
        d.ellipse([cx + bx - r, cy - r, cx + bx + r, cy + r], fill=MUSTARD_D + (255,))
        d.ellipse([cx + bx - r + 4, cy - r + 3, cx + bx + r - 4, cy + r - 3], fill=MUSTARD + (255,))
    out = add_noise(im, 3, 81)
    out.putalpha(im.getchannel("A"))
    return out


# ------------------------------------------------------------------ 2. ima1 换底色
def recolor_ima1(src):
    """粉色顶部导航条 -> 陶土色；白色文字/图标/手势保持不变。"""
    im = Image.open(src).convert("RGBA")
    px = im.load()
    w, h = im.size
    bg = vgrad((w, h), TERRA_D, TERRA)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out.load()
    bp = bg.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            mx, mn = max(r, g, b), min(r, g, b)
            sat = 0 if mx == 0 else (mx - mn) / mx
            # 粉色调（有条纹渐变）→ 用主题色替换；白/灰内容保留
            if sat > 0.10 and r >= g and r >= b:
                op[x, y] = tuple(bp[x, y][:3]) + (a,)
            else:
                op[x, y] = (r, g, b, a)
    # 让替换区边缘柔和一点
    return out


# ------------------------------------------------------------------ 3. ima2 换底色 + 换品牌
def recolor_ima2(src, logo):
    im = Image.open(src).convert("RGBA")
    px = im.load()
    w, h = im.size
    # 白色卡片 -> 奶油纸
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            mx, mn = max(r, g, b), min(r, g, b)
            sat = 0 if mx == 0 else (mx - mn) / mx
            if sat < 0.06 and r > 238 and g > 238 and b > 238:
                px[x, y] = CREAM + (a,)
    # 品牌图标：覆盖中间那格
    tile = (104, 33, 161, 90)
    logo_t = logo.resize((tile[2] - tile[0], tile[3] - tile[1]), Image.LANCZOS)
    tm = rounded_mask(logo_t.size, 10)
    im.paste(logo_t, (tile[0], tile[1]), tm)
    # 名字条：只擦掉旧字（深色高饱和），保留手势，再写新名
    d = ImageDraw.Draw(im)
    for y in range(92, 117):
        for x in range(84, 195):
            r, g, b, a = px[x, y]
            mx, mn = max(r, g, b), min(r, g, b)
            sat = 0 if mx == 0 else (mx - mn) / mx
            if mx < 205 and sat > 0.25:
                px[x, y] = CREAM + (255,)
    name = text_img("乐捏智取闯关", (76, 17), (58, 40, 28), ow=0)
    im.alpha_composite(name, (128 - name.width // 2, 95))
    out = add_noise(im, 2, 12)
    out.putalpha(im.getchannel("A"))
    return out


def main():
    jili = make_jili()
    jili.save(os.path.join(OUT, "btn_jili.png"))
    print("btn_jili", jili.size)

    ima1 = recolor_ima1(os.path.join(REC, "ima1.png"))
    ima1.save(os.path.join(OUT, "ima1.png"))
    print("ima1", ima1.size)

    logo = Image.open(os.path.join(ROOT, "Assets", "AdSDK", "Resources", "雪落无声闯关600.png")).convert("RGBA")
    ima2 = recolor_ima2(os.path.join(REC, "ima2.png"), logo)
    ima2.save(os.path.join(OUT, "ima2.png"))
    print("ima2", ima2.size)


if __name__ == "__main__":
    main()
