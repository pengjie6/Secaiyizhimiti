# -*- coding: utf-8 -*-
"""生成局内「返回主界面」圆形按钮贴图，风格对齐 btn_cebian.png（奶油圆底 + 深咖描边 + 青绿图形）。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from theme_lib import CREAM, COCOA, COCOA_D, TEAL, vgrad, soft_shadow

S = 512


def circle_mask(size, inset, ss=4):
    m = Image.new("L", (size * ss, size * ss), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([inset * ss, inset * ss, (size - inset) * ss - 1, (size - inset) * ss - 1], fill=255)
    return m.resize((size, size), Image.LANCZOS)


def solidify(img):
    """把非零 alpha 全部拉满，避免缩放后出现半透明边。"""
    r, g, b, a = img.split()
    a = a.point(lambda v: 255 if v > 100 else 0)
    return Image.merge("RGBA", (r, g, b, a))


def build():
    face = vgrad((S, S), (255, 251, 242), (246, 231, 208))
    m_face = circle_mask(S, 18)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(face, (0, 0), m_face)

    # 圆内底部一点暖色，做出黏土体积
    band = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(band).ellipse([26, 120, S - 27, S + 60], fill=(238, 214, 182, 70))
    band = band.filter(ImageFilter.GaussianBlur(30))
    out = Image.alpha_composite(out, Image.composite(band, Image.new("RGBA", (S, S), (0, 0, 0, 0)), m_face))

    # 房子：青绿
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    cx = S // 2
    d.polygon([(cx, 166), (cx + 116, 300), (cx - 116, 300)], fill=TEAL + (255,))
    d.rounded_rectangle([cx - 82, 272, cx + 82, 356], radius=13, fill=TEAL + (255,))
    # 门（挖空成奶油色，与底同色系）
    d.rounded_rectangle([cx - 28, 306, cx + 28, 356], radius=8, fill=(253, 244, 229, 255))
    g = g.filter(ImageFilter.GaussianBlur(0.6))
    out = Image.alpha_composite(out, g)

    # 深咖描边
    alpha = out.split()[3].point(lambda v: 255 if v > 40 else 0)
    ring = alpha.filter(ImageFilter.MaxFilter(21))
    ring_img = Image.composite(Image.new("RGBA", (S, S), COCOA + (255,)),
                               Image.new("RGBA", (S, S), (0, 0, 0, 0)), ring)
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    canvas = Image.alpha_composite(canvas, soft_shadow(alpha, offset=(0, 7), blur=9, opacity=85, color=COCOA_D))
    canvas = Image.alpha_composite(canvas, ring_img)
    canvas = Image.alpha_composite(canvas, out)
    return solidify(canvas)


if __name__ == "__main__":
    im = build()
    dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "theme", "out_fix", "btn_home.png")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst)
    im.resize((128, 128), Image.LANCZOS).save(os.path.join(os.path.dirname(dst), "_btn_home_128.png"))
    print("saved", dst, im.size)
