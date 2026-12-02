# -*- coding: utf-8 -*-
"""局内激励按钮（横版药丸）：「看广告跳过本关」
奖励已改为「看完广告跳过当前关卡」，所以去掉金币，换成前进（双箭头）图标。
纹理 800x200（4:1），用于 380x96 的 RectTransform；PreserveAspect 下不会变形。
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme_lib import (ROOT, COCOA, TERRA, TERRA_D, WHITE, text_img,
                       soft_shadow, vgrad, add_noise)  # noqa

OUT = os.path.join(ROOT, "Assets", "_Game", "Export", "UI")
PREVIEW = os.path.join(ROOT, ".workbuddy", "theme")


def make_pill(size=(800, 200)):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card = [12, 14, w - 12, h - 14]
    radius = 42

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(card, radius=radius, fill=255)
    im.alpha_composite(soft_shadow(mask, (0, 10), 14, 120))

    om = Image.new("L", (w, h), 0)
    ImageDraw.Draw(om).rounded_rectangle(card, radius=radius, fill=255)
    im.paste(Image.new("RGBA", (w, h), COCOA + (255,)), (0, 0), om)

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

    # 右侧「下一关」图标：陶土圆 + 奶白双箭头
    gx, gy, gr = inner[2] - 62, h // 2, 34
    d.ellipse([gx - gr - 5, gy - gr - 5, gx + gr + 5, gy + gr + 5], fill=TERRA_D + (255,))
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=TERRA + (255,))
    for off in (-20, 2):
        d.line([(gx + off, gy - 19), (gx + off + 17, gy), (gx + off, gy + 19)],
               fill=WHITE + (255,), width=9, joint="curve")

    # 主文字：深咖，最大对比度
    tx0, tx1 = cx + r + 46, gx - gr - 26
    t = text_img("看广告跳过本关", (tx1 - tx0, int(h * 0.92)), COCOA,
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

    prev = im.resize((400, 100), Image.LANCZOS)
    prev.save(os.path.join(PREVIEW, "btn_jili_skip_400x100.png"))
    # 100% 下的 380x96 实际大小示意（贴在深色与浅色底上，检查对比度）
    shown = im.resize((380, 95), Image.LANCZOS)
    canvas = Image.new("RGBA", (420, 300), (34, 34, 34, 255))
    canvas.alpha_composite(shown, (20, 20))
    light = Image.new("RGBA", (420, 140), (255, 246, 226, 255))
    canvas.paste(light, (0, 160))
    canvas.alpha_composite(shown, (20, 182))
    canvas.convert("RGB").save(os.path.join(PREVIEW, "_jili_skip_check.png"))
    print("preview ok")
