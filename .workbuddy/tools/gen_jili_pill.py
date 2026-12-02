# -*- coding: utf-8 -*-
"""激励广告按钮（横版药丸）：「看广告领奖励」
纹理 800x200（4:1），用于 400x100 的 RectTransform；PreserveAspect 下不会变形。
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme_lib import (ROOT, CREAM, COCOA, COCOA_D, TERRA, TERRA_D, MUSTARD,
                       MUSTARD_D, WHITE, text_img, soft_shadow, vgrad, add_noise)  # noqa

OUT = os.path.join(ROOT, ".workbuddy", "theme", "out_fix")
os.makedirs(OUT, exist_ok=True)


def make_pill(size=(800, 200)):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card = [12, 14, w - 12, h - 14]
    radius = 42

    # 卡片投影
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(card, radius=radius, fill=255)
    im.alpha_composite(soft_shadow(mask, (0, 10), 14, 120))

    # 深咖描边
    om = Image.new("L", (w, h), 0)
    ImageDraw.Draw(om).rounded_rectangle(card, radius=radius, fill=255)
    im.paste(Image.new("RGBA", (w, h), COCOA + (255,)), (0, 0), om)

    # 奶油纸本体
    inner = [card[0] + 10, card[1] + 10, card[2] - 10, card[3] - 10]
    body = Image.new("L", (w, h), 0)
    ImageDraw.Draw(body).rounded_rectangle(inner, radius=radius - 8, fill=255)
    im.paste(vgrad((w, h), (255, 252, 243), (250, 234, 209)), (0, 0), body)

    # 左侧播放图标：陶土圆 + 白色三角
    d = ImageDraw.Draw(im)
    cx, cy, r = inner[0] + 72, h // 2, 52
    d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=TERRA_D + (255,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TERRA + (255,))
    d.polygon([(cx - 17, cy - 27), (cx - 17, cy + 27), (cx + 27, cy)], fill=WHITE + (255,))

    # 右侧金币
    gx, gy, gr = inner[2] - 58, h // 2, 34
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=MUSTARD_D + (255,))
    d.ellipse([gx - gr + 6, gy - gr + 5, gx + gr - 6, gy + gr - 5], fill=MUSTARD + (255,))
    d.ellipse([gx - gr + 6, gy - gr + 5, gx + gr - 6, gy + gr - 5], outline=(255, 240, 200, 255), width=4)
    d.ellipse([gx - 10, gy - 16, gx + 2, gy - 4], fill=(255, 246, 214, 210))

    # 主文字：深咖，最大对比度
    tx0, tx1 = cx + r + 34, gx - gr - 30
    t = text_img("看广告领奖励", (tx1 - tx0, int(h * 0.92)), COCOA,
                 outline=(255, 250, 236), ow=5, shadow=(0, 4, (60, 40, 28)))
    im.alpha_composite(t, (tx0 + (tx1 - tx0 - t.width) // 2, (h - t.height) // 2))

    out = add_noise(im, 3, 81)
    out.putalpha(im.getchannel("A"))
    return out


if __name__ == "__main__":
    im = make_pill()
    p = os.path.join(OUT, "btn_jili.png")
    im.save(p)
    print("saved", p, im.size)
    # 实机尺寸预览
    im.resize((400, 100), Image.LANCZOS).save(os.path.join(OUT, "btn_jili_400x100.png"))
