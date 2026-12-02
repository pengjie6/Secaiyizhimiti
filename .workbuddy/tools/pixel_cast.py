# -*- coding: utf-8 -*-
"""
Original pixel-art cast for bonus levels.
Draws directly on the CSV grid (one cell = one brick), so the painted result
and the thumbnail are guaranteed to match and contain no third-party characters.
"""
import math

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

CREAM = (255, 246, 231)
SAND = (233, 207, 169)
TERRA = (212, 104, 74)
CORAL = (238, 141, 108)
MUSTARD = (240, 178, 60)
OLIVE = (140, 168, 117)
TEAL = (47, 97, 89)
TEAL_L = (86, 141, 130)
PLUM = (122, 84, 104)
BROWN = (122, 86, 60)
NIGHT = (74, 52, 38)

PALETTE = [WHITE, BLACK, CREAM, SAND, TERRA, CORAL, MUSTARD, OLIVE, TEAL, TEAL_L, PLUM, BROWN]


class Grid(object):
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.d = [[WHITE] * w for _ in range(h)]

    # ---------------- primitives ----------------
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.d[y][x] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.d[y][x]
        return None

    def cell(self, fx, fy, c):
        """fill the cell containing fractional coordinate"""
        self.set(int(math.floor(fx)), int(math.floor(fy)), c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(round(y0)), int(round(y1))):
            for x in range(int(round(x0)), int(round(x1))):
                self.set(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c, ymin=None, ymax=None, xmin=None, xmax=None):
        if rx <= 0 or ry <= 0:
            return
        for y in range(self.h):
            yc = y + 0.5
            if ymin is not None and yc < ymin:
                continue
            if ymax is not None and yc > ymax:
                continue
            for x in range(self.w):
                xc = x + 0.5
                if xmin is not None and xc < xmin:
                    continue
                if xmax is not None and xc > xmax:
                    continue
                if ((xc - cx) / rx) ** 2 + ((yc - cy) / ry) ** 2 <= 1.0:
                    self.d[y][x] = c

    def disc(self, cx, cy, r, c, **kw):
        self.ellipse(cx, cy, r, r, c, **kw)

    def band(self, cx, cy, r_in, r_out, c, ymin=None, ymax=None):
        for y in range(self.h):
            yc = y + 0.5
            if ymin is not None and yc < ymin:
                continue
            if ymax is not None and yc > ymax:
                continue
            for x in range(self.w):
                xc = x + 0.5
                d = math.hypot(xc - cx, yc - cy)
                if r_in <= d <= r_out:
                    self.d[y][x] = c

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h, int(math.ceil(max(ys))) + 1)
        n = len(pts)
        for y in range(y0, y1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1_ = pts[i]
                x2, y2_ = pts[(i + 1) % n]
                if (y1_ <= yc < y2_) or (y2_ <= yc < y1_):
                    xs.append(x1 + (yc - y1_) * (x2 - x1) / (y2_ - y1_))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                a, b = xs[i], xs[i + 1]
                for x in range(self.w):
                    xc = x + 0.5
                    if a <= xc <= b:
                        self.d[y][x] = c

    def stroke(self, pts, r, c):
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            steps = max(2, int(max(abs(x2 - x1), abs(y2 - y1)) * 3))
            for s in range(steps + 1):
                t = s / float(steps)
                self.disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)

    def star(self, cx, cy, r1, r2, c, n=5, rot=-90):
        pts = []
        for i in range(n * 2):
            a = math.radians(rot + i * 180.0 / n)
            r = r1 if i % 2 == 0 else r2
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        self.poly(pts, c)

    def heart(self, cx, cy, s, c):
        for x in range(self.w):
            for y in range(self.h):
                xc, yc = x + 0.5, y + 0.5
                nx = (xc - cx) / s
                ny = (cy - yc) / s
                if (nx * nx + ny * ny - 1) ** 3 - nx * nx * ny ** 3 <= 0:
                    self.d[y][x] = c

    # ---------------- finishing ----------------
    def outline(self, col=BLACK):
        src = [row[:] for row in self.d]
        for y in range(self.h):
            for x in range(self.w):
                if src[y][x] != WHITE:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and src[ny][nx] != WHITE:
                        self.d[y][x] = col
                        break

    def colors(self):
        out = []
        for row in self.d:
            for c in row:
                if c == WHITE:
                    continue
                if c not in out:
                    out.append(c)
        return out

    def to_pixels(self, scale=8):
        from PIL import Image
        im = Image.new("RGB", (self.w, self.h))
        im.putdata([self.d[y][x] for y in range(self.h) for x in range(self.w)])
        return im.resize((self.w * scale, self.h * scale), Image.NEAREST)


# ---------------- face helpers ----------------
def eyes(g, cx, cy, m, spread=0.16, size=1, col=NIGHT, glint=True):
    """Solid block eyes: always readable on any body colour."""
    dx = max(2, int(round(m * spread)))
    ey = int(round(cy))
    for k in (-1, 1):
        ex = int(round(cx)) + k * dx
        g.rect(ex - size, ey - size, ex + size + (1 if size == 1 else 0),
               ey + size + (1 if size == 1 else 0), col)
        if glint:
            g.set(ex - size, ey - size, WHITE)


def face(g, cx, cy, m, spread=0.16, size=1, mouth=True, blush=True, col=NIGHT):
    eyes(g, cx, cy, m, spread, size, col)
    if mouth:
        my = int(round(cy)) + size + 2
        g.rect(int(round(cx)) - 1, my, int(round(cx)) + 2, my + 1, col)
    if blush:
        for k in (-1, 1):
            g.disc(cx + k * m * (spread + 0.09), cy + m * 0.06, max(0.5, m * 0.032), CORAL)


def eye_pair(g, cx, cy, m, spread=0.16, r=None, col=NIGHT):
    r = r if r is not None else max(0.7, m * 0.045)
    dx = max(2, int(round(m * spread)))
    for k in (-1, 1):
        g.disc(cx + k * dx, cy, r, col)


# ---------------- the cast ----------------
def c_cat(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.56
    g.stroke([(cx + m * 0.28, cy + m * 0.20), (cx + m * 0.46, cy + m * 0.02),
              (cx + m * 0.42, cy - m * 0.22)], max(0.7, m * 0.045), TEAL_L)
    g.poly([(cx - m * 0.31, cy - m * 0.22), (cx - m * 0.35, cy - m * 0.50),
            (cx - m * 0.09, cy - m * 0.28)], TEAL_L)
    g.poly([(cx + m * 0.31, cy - m * 0.22), (cx + m * 0.35, cy - m * 0.50),
            (cx + m * 0.09, cy - m * 0.28)], TEAL_L)
    g.ellipse(cx, cy, m * 0.37, m * 0.31, TEAL_L)
    g.ellipse(cx, cy + m * 0.20, m * 0.19, m * 0.10, CREAM)
    ex = max(2, int(round(m * 0.15)))
    ey = int(round(cy - m * 0.08))
    for k in (-1, 1):
        g.rect(int(cx) + k * ex - 1, ey - 1, int(cx) + k * ex + 1, ey + 2, NIGHT)
        g.set(int(cx) + k * ex - 1, ey - 1, WHITE)
    g.rect(int(cx) - 1, int(cy + m * 0.10), int(cx) + 1, int(cy + m * 0.10) + 1, CORAL)
    for k in (-1, 1):
        for j in (0, 2):
            g.set(int(cx) + k * int(round(m * 0.34)), int(cy + m * 0.10) + j, CREAM)

def c_mushroom(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H / 2.0
    g.rect(cx - m * 0.21, cy + m * 0.00, cx + m * 0.21, cy + m * 0.42, CREAM)
    g.ellipse(cx, cy - m * 0.14, m * 0.47, m * 0.25, TERRA)
    g.rect(cx - m * 0.47, cy - m * 0.18, cx + m * 0.47, cy - m * 0.07, TERRA)
    for (ox, oy, r) in [(-0.27, -0.20, 0.038), (0.25, -0.22, 0.030), (0.00, -0.06, 0.024)]:
        g.disc(cx + m * ox, cy + m * oy, max(0.55, m * r), CREAM)
    ey = int(round(cy + m * 0.15))
    for k in (-1, 1):
        ex = int(round(cx)) + k * 2
        g.rect(ex - 1, ey, ex + 1, ey + 2, NIGHT)
    g.rect(int(round(cx)) - 1, ey + 3, int(round(cx)) + 1, ey + 4, CORAL)

def c_star(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.52
    g.star(cx, cy, m * 0.48, m * 0.21, MUSTARD)
    face(g, cx, cy + m * 0.06, m, 0.14, max(1, int(round(m * 0.05))))


def c_cloud(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.54
    for (ox, oy, r) in [(-0.24, 0.06, 0.19), (0.0, -0.08, 0.25), (0.24, 0.05, 0.18)]:
        g.disc(cx + m * ox, cy + m * oy, m * r, CREAM)
    g.rect(cx - m * 0.33, cy + m * 0.10, cx + m * 0.33, cy + m * 0.26, CREAM)
    face(g, cx, cy + m * 0.06, m, 0.15, max(1, int(round(m * 0.05))))
    for k in (-1, 1):
        g.disc(cx + k * m * 0.30, cy + m * 0.42, max(0.6, m * 0.035), TEAL_L)


def c_fish(g, W, H):
    m = min(W, H)
    cx, cy = W * 0.45, H * 0.55
    g.poly([(cx - m * 0.26, cy), (cx - m * 0.50, cy - m * 0.22),
            (cx - m * 0.48, cy + m * 0.20)], CORAL)
    g.ellipse(cx, cy, m * 0.36, m * 0.25, TEAL_L)
    g.ellipse(cx + m * 0.03, cy + m * 0.13, m * 0.22, m * 0.09, CREAM)
    g.poly([(cx - m * 0.04, cy - m * 0.22), (cx + m * 0.08, cy - m * 0.36),
            (cx + m * 0.16, cy - m * 0.20)], TEAL)
    g.disc(cx + m * 0.20, cy - m * 0.05, max(0.85, m * 0.052), WHITE)
    g.disc(cx + m * 0.21, cy - m * 0.05, max(0.45, m * 0.026), NIGHT)
    g.rect(int(cx + m * 0.33) - 1, int(cy + m * 0.04), int(cx + m * 0.33) + 1,
           int(cy + m * 0.04) + 1, NIGHT)
    g.disc(cx + m * 0.40, cy - m * 0.26, max(0.5, m * 0.026), MUSTARD)
    g.disc(cx + m * 0.46, cy - m * 0.38, max(0.4, m * 0.02), MUSTARD)

def c_snail(g, W, H):
    m = min(W, H)
    cx, cy = W * 0.52, H * 0.56
    g.ellipse(cx - m * 0.04, cy + m * 0.28, m * 0.38, m * 0.10, OLIVE)
    g.disc(cx - m * 0.34, cy + m * 0.22, m * 0.13, OLIVE)
    g.stroke([(cx - m * 0.36, cy + m * 0.16), (cx - m * 0.40, cy - m * 0.02)], max(0.4, m * 0.022), OLIVE)
    g.stroke([(cx - m * 0.28, cy + m * 0.14), (cx - m * 0.26, cy - m * 0.06)], max(0.4, m * 0.022), OLIVE)
    g.disc(cx - m * 0.41, cy - m * 0.06, max(0.55, m * 0.03), NIGHT)
    g.disc(cx - m * 0.25, cy - m * 0.10, max(0.55, m * 0.03), NIGHT)
    g.disc(cx + m * 0.10, cy - m * 0.04, m * 0.32, TERRA)
    g.band(cx + m * 0.10, cy - m * 0.04, m * 0.17, m * 0.24, CREAM)
    g.disc(cx + m * 0.10, cy - m * 0.04, m * 0.08, TERRA)

def c_bird(g, W, H):
    m = min(W, H)
    cx, cy = W * 0.50, H * 0.54
    g.poly([(cx - m * 0.22, cy - m * 0.06), (cx - m * 0.48, cy - m * 0.18),
            (cx - m * 0.44, cy + m * 0.10)], MUSTARD)
    g.ellipse(cx, cy, m * 0.31, m * 0.27, MUSTARD)
    g.ellipse(cx - m * 0.10, cy + m * 0.10, m * 0.18, m * 0.12, CREAM)
    g.poly([(cx + m * 0.26, cy - m * 0.02), (cx + m * 0.46, cy + m * 0.05),
            (cx + m * 0.26, cy + m * 0.11)], CORAL)
    g.stroke([(cx + m * 0.02, cy - m * 0.24), (cx + m * 0.08, cy - m * 0.38)], max(0.4, m * 0.025), MUSTARD)
    g.disc(cx + m * 0.09, cy - m * 0.40, max(0.5, m * 0.028), TERRA)
    eyes(g, cx + m * 0.09, cy - m * 0.08, m, 0.11, 0)
    for k in (-1, 1):
        g.stroke([(cx + k * m * 0.10, cy + m * 0.25), (cx + k * m * 0.12, cy + m * 0.39)],
                 max(0.4, m * 0.018), CORAL)

def c_bear(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.54
    g.disc(cx - m * 0.27, cy - m * 0.28, m * 0.14, BROWN)
    g.disc(cx + m * 0.27, cy - m * 0.28, m * 0.14, BROWN)
    g.ellipse(cx, cy, m * 0.37, m * 0.33, BROWN)
    g.ellipse(cx, cy + m * 0.16, m * 0.19, m * 0.13, SAND)
    g.rect(int(cx) - 1, int(cy + m * 0.10), int(cx) + 1, int(cy + m * 0.10) + 1, NIGHT)
    eye_pair(g, cx, cy - m * 0.08, m, 0.15, max(0.7, m * 0.045))


def c_cactus(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.48
    g.rect(cx - m * 0.15, cy - m * 0.32, cx + m * 0.15, cy + m * 0.24, OLIVE)
    g.disc(cx, cy - m * 0.32, m * 0.15, OLIVE)
    g.rect(cx - m * 0.38, cy - m * 0.10, cx - m * 0.22, cy + m * 0.08, OLIVE)
    g.rect(cx + m * 0.22, cy - m * 0.18, cx + m * 0.38, cy + m * 0.02, OLIVE)
    g.rect(cx - m * 0.30, cy + m * 0.24, cx + m * 0.30, cy + m * 0.44, TERRA)
    face(g, cx, cy - m * 0.02, m, 0.11, max(1, int(round(m * 0.04))))
    for (ox, oy) in [(-0.10, 0.14), (0.10, 0.14), (-0.10, -0.20), (0.11, -0.26)]:
        g.disc(cx + m * ox, cy + m * oy, max(0.4, m * 0.018), CREAM)


def c_rocket(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.48
    g.rect(cx - m * 0.16, cy - m * 0.16, cx + m * 0.16, cy + m * 0.26, CREAM)
    g.poly([(cx - m * 0.16, cy - m * 0.16), (cx, cy - m * 0.48),
            (cx + m * 0.16, cy - m * 0.16)], TERRA)
    g.poly([(cx - m * 0.16, cy + m * 0.02), (cx - m * 0.36, cy + m * 0.28),
            (cx - m * 0.16, cy + m * 0.26)], TEAL)
    g.poly([(cx + m * 0.16, cy + m * 0.02), (cx + m * 0.36, cy + m * 0.28),
            (cx + m * 0.16, cy + m * 0.26)], TEAL)
    g.disc(cx, cy - m * 0.02, m * 0.10, TEAL_L)
    g.disc(cx, cy - m * 0.02, m * 0.055, CREAM)
    g.poly([(cx - m * 0.07, cy + m * 0.26), (cx + m * 0.07, cy + m * 0.26),
            (cx, cy + m * 0.42)], MUSTARD)


def c_cupcake(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.56
    g.poly([(cx - m * 0.26, cy - m * 0.06), (cx + m * 0.26, cy - m * 0.06),
            (cx + m * 0.18, cy + m * 0.38), (cx - m * 0.18, cy + m * 0.38)], CORAL)
    for k in (-1, 1):
        g.rect(cx + k * m * 0.13 - m * 0.014, cy - m * 0.04,
               cx + k * m * 0.13 + m * 0.014, cy + m * 0.38, CREAM)
    for (ox, oy, r) in [(-0.17, -0.14, 0.12), (0.0, -0.20, 0.14), (0.17, -0.14, 0.12)]:
        g.disc(cx + m * ox, cy + m * oy, m * r, CREAM)
    g.disc(cx, cy - m * 0.34, m * 0.055, TERRA)
    for k in (-1, 1):
        g.rect(int(round(cx + k * m * 0.10)) - 1, int(cy + m * 0.10),
               int(round(cx + k * m * 0.10)) + 1, int(cy + m * 0.10) + 2, NIGHT)
    g.rect(int(cx) - 1, int(cy + m * 0.22), int(cx) + 1, int(cy + m * 0.22) + 1, CREAM)

def c_flower(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.40
    g.stroke([(cx, cy + m * 0.14), (cx, cy + m * 0.50)], max(0.5, m * 0.03), OLIVE)
    g.ellipse(cx + m * 0.16, cy + m * 0.38, m * 0.13, m * 0.06, OLIVE)
    for i in range(6):
        a = math.radians(i * 60 - 90)
        g.disc(cx + math.cos(a) * m * 0.27, cy + math.sin(a) * m * 0.25, m * 0.115, CORAL)
    g.disc(cx, cy, m * 0.15, MUSTARD)
    for k in (-1, 1):
        g.disc(cx + k * m * 0.055, cy - m * 0.01, max(0.5, m * 0.028), NIGHT)

def c_gem(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.52
    g.poly([(cx - m * 0.34, cy - m * 0.06), (cx - m * 0.16, cy - m * 0.36),
            (cx + m * 0.16, cy - m * 0.36), (cx + m * 0.34, cy - m * 0.06),
            (cx + m * 0.16, cy + m * 0.36), (cx - m * 0.16, cy + m * 0.36)], TEAL_L)
    g.poly([(cx - m * 0.16, cy - m * 0.36), (cx - m * 0.02, cy - m * 0.06),
            (cx - m * 0.34, cy - m * 0.06)], CREAM)
    g.poly([(cx - m * 0.02, cy - m * 0.06), (cx + m * 0.16, cy - m * 0.36),
            (cx + m * 0.34, cy - m * 0.06)], TEAL)
    g.poly([(cx - m * 0.02, cy - m * 0.06), (cx + m * 0.34, cy - m * 0.06),
            (cx + m * 0.16, cy + m * 0.36)], TEAL)
    g.star(cx + m * 0.16, cy + m * 0.10, m * 0.08, m * 0.032, CREAM, 4, -90)

def c_teapot(g, W, H):
    m = min(W, H)
    cx, cy = W * 0.52, H * 0.58
    g.band(cx + m * 0.30, cy - m * 0.06, m * 0.09, m * 0.16, TERRA)
    g.poly([(cx - m * 0.28, cy - m * 0.04), (cx - m * 0.46, cy - m * 0.24),
            (cx - m * 0.32, cy - m * 0.26), (cx - m * 0.20, cy + m * 0.02)], TERRA)
    g.ellipse(cx, cy + m * 0.04, m * 0.30, m * 0.23, TERRA)
    g.rect(cx - m * 0.20, cy - m * 0.22, cx + m * 0.20, cy - m * 0.12, MUSTARD)
    g.disc(cx, cy - m * 0.24, m * 0.055, MUSTARD)
    g.ellipse(cx, cy + m * 0.10, m * 0.13, m * 0.07, CREAM)
    eye_pair(g, cx, cy + m * 0.02, m, 0.10, max(0.6, m * 0.032))


def c_balloon(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.40
    g.ellipse(cx, cy, m * 0.34, m * 0.30, CORAL)
    g.ellipse(cx, cy, m * 0.19, m * 0.30, MUSTARD)
    g.ellipse(cx, cy, m * 0.065, m * 0.30, CREAM)
    g.stroke([(cx - m * 0.15, cy + m * 0.24), (cx - m * 0.09, cy + m * 0.36)], max(0.4, m * 0.02), BROWN)
    g.stroke([(cx + m * 0.15, cy + m * 0.24), (cx + m * 0.09, cy + m * 0.36)], max(0.4, m * 0.02), BROWN)
    g.rect(cx - m * 0.11, cy + m * 0.34, cx + m * 0.11, cy + m * 0.46, BROWN)


def c_whale(g, W, H):
    m = min(W, H)
    cx, cy = W * 0.48, H * 0.58
    g.poly([(cx - m * 0.32, cy), (cx - m * 0.52, cy - m * 0.22),
            (cx - m * 0.52, cy + m * 0.18)], TEAL)
    g.ellipse(cx, cy, m * 0.36, m * 0.23, TEAL)
    g.ellipse(cx, cy + m * 0.12, m * 0.28, m * 0.09, CREAM)
    g.disc(cx + m * 0.18, cy - m * 0.05, max(0.8, m * 0.048), WHITE)
    g.disc(cx + m * 0.19, cy - m * 0.05, max(0.4, m * 0.024), NIGHT)
    g.stroke([(cx - m * 0.04, cy - m * 0.20), (cx - m * 0.10, cy - m * 0.36)], max(0.4, m * 0.018), TEAL_L)
    g.disc(cx - m * 0.12, cy - m * 0.40, max(0.45, m * 0.022), TEAL_L)
    g.disc(cx - m * 0.02, cy - m * 0.42, max(0.45, m * 0.022), TEAL_L)


def c_ladybug(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.58
    g.ellipse(cx, cy + m * 0.05, m * 0.34, m * 0.28, TERRA)
    g.disc(cx, cy - m * 0.27, m * 0.16, NIGHT)
    g.rect(cx - m * 0.018, cy - m * 0.14, cx + m * 0.018, cy + m * 0.31, NIGHT)
    for (ox, oy) in [(-0.20, 0.00), (0.20, 0.00), (-0.18, 0.19), (0.18, 0.19)]:
        g.disc(cx + m * ox, cy + m * oy, max(0.7, m * 0.042), NIGHT)
    for k in (-1, 1):
        g.disc(cx + k * m * 0.08, cy - m * 0.28, max(0.55, m * 0.032), CREAM)

def c_panda(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.54
    g.disc(cx - m * 0.29, cy - m * 0.30, m * 0.12, NIGHT)
    g.disc(cx + m * 0.29, cy - m * 0.30, m * 0.12, NIGHT)
    g.ellipse(cx, cy, m * 0.35, m * 0.31, CREAM)
    for k in (-1, 1):
        g.ellipse(cx + k * m * 0.15, cy - m * 0.05, m * 0.085, m * 0.10, NIGHT)
        g.set(int(cx + k * m * 0.15) - 1, int(cy - m * 0.09), WHITE)
        g.set(int(cx + k * m * 0.15), int(cy - m * 0.09), WHITE)
    g.rect(int(cx) - 1, int(cy + m * 0.11), int(cx) + 1, int(cy + m * 0.11) + 1, NIGHT)


def c_octopus(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.44
    for (ox, hgt) in [(-0.26, 0.40), (-0.09, 0.45), (0.09, 0.45), (0.26, 0.40)]:
        g.rect(cx + m * ox - m * 0.048, cy + m * 0.10, cx + m * ox + m * 0.048, cy + m * hgt, PLUM)
        g.disc(cx + m * ox, cy + m * hgt, m * 0.048, PLUM)
    g.ellipse(cx, cy, m * 0.32, m * 0.27, PLUM)
    ex = max(2, int(round(m * 0.13)))
    ey = int(round(cy - m * 0.04))
    for k in (-1, 1):
        g.rect(int(cx) + k * ex - 1, ey - 1, int(cx) + k * ex + 1, ey + 1, WHITE)
        g.rect(int(cx) + k * ex - 0, ey, int(cx) + k * ex + 1, ey + 1, NIGHT)
    g.rect(int(cx) - 1, int(cy + m * 0.10), int(cx) + 1, int(cy + m * 0.10) + 1, NIGHT)

def c_watermelon(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.58
    g.ellipse(cx, cy, m * 0.44, m * 0.38, OLIVE, ymax=cy)
    g.ellipse(cx, cy, m * 0.36, m * 0.31, CREAM, ymax=cy)
    g.ellipse(cx, cy, m * 0.30, m * 0.26, TERRA, ymax=cy)
    for (ox, oy) in [(-0.17, -0.14), (0.09, -0.17), (-0.02, -0.07), (0.20, -0.06), (-0.20, -0.03)]:
        g.disc(cx + m * ox, cy + m * oy, max(0.45, m * 0.02), NIGHT)
    for k in (-1, 1):
        g.disc(cx + k * m * 0.11, cy - m * 0.02, max(0.45, m * 0.022), NIGHT)


def c_rainbow(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.66
    for (r, c) in [(0.46, TERRA), (0.38, MUSTARD), (0.30, OLIVE), (0.22, TEAL_L)]:
        g.band(cx, cy, m * (r - 0.07), m * r, c, ymax=cy)
    for k in (-1, 1):
        g.disc(cx + k * m * 0.40, cy + m * 0.02, m * 0.10, CREAM)
        g.disc(cx + k * m * 0.52, cy + m * 0.04, m * 0.08, CREAM)


def c_gift(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.56
    g.rect(cx - m * 0.32, cy - m * 0.08, cx + m * 0.32, cy + m * 0.34, TERRA)
    g.rect(cx - m * 0.38, cy - m * 0.22, cx + m * 0.38, cy - m * 0.06, TERRA)
    g.rect(cx - m * 0.055, cy - m * 0.22, cx + m * 0.055, cy + m * 0.34, MUSTARD)
    g.disc(cx - m * 0.14, cy - m * 0.30, m * 0.095, MUSTARD)
    g.disc(cx + m * 0.14, cy - m * 0.30, m * 0.095, MUSTARD)


def c_snowman(g, W, H):
    m = min(W, H)
    cx = W / 2.0
    g.disc(cx, H * 0.78, m * 0.25, CREAM)
    g.disc(cx, H * 0.50, m * 0.18, CREAM)
    g.rect(cx - m * 0.18, H * 0.30, cx + m * 0.18, H * 0.34, NIGHT)
    g.rect(cx - m * 0.10, H * 0.15, cx + m * 0.10, H * 0.31, NIGHT)
    for k in (-1, 1):
        g.rect(int(cx) + k * 2 - 0, int(H * 0.44), int(cx) + k * 2 + 1, int(H * 0.44) + 2, NIGHT)
    g.poly([(cx, H * 0.48), (cx + m * 0.15, H * 0.52), (cx, H * 0.54)], CORAL)
    for k in (-1, 1):
        g.disc(cx + k * m * 0.30, H * 0.56, m * 0.05, CREAM)
    for y in (0.73, 0.81):
        g.disc(cx, H * y, max(0.45, m * 0.022), TEAL_L)

def c_bulb(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.42
    g.disc(cx, cy, m * 0.30, MUSTARD)
    g.rect(cx - m * 0.14, cy + m * 0.22, cx + m * 0.14, cy + m * 0.38, SAND)
    g.rect(cx - m * 0.09, cy + m * 0.36, cx + m * 0.09, cy + m * 0.48, BROWN)
    g.stroke([(cx - m * 0.06, cy + m * 0.06), (cx - m * 0.02, cy - m * 0.08),
              (cx + m * 0.02, cy + m * 0.06), (cx + m * 0.06, cy - m * 0.08)],
             max(0.4, m * 0.016), TERRA)
    for k in (-1, 1):
        g.stroke([(cx + k * m * 0.40, cy - m * 0.26), (cx + k * m * 0.46, cy - m * 0.38)],
                 max(0.45, m * 0.022), MUSTARD)

def c_icecream(g, W, H):
    m = min(W, H)
    cx = W / 2.0
    g.poly([(cx - m * 0.24, H * 0.50), (cx + m * 0.24, H * 0.50), (cx, H * 0.86)], SAND)
    g.rect(cx - m * 0.09, H * 0.58, cx + m * 0.09, H * 0.61, BROWN)
    g.rect(cx - m * 0.05, H * 0.67, cx + m * 0.05, H * 0.70, BROWN)
    g.disc(cx - m * 0.11, H * 0.45, m * 0.15, CORAL)
    g.disc(cx + m * 0.13, H * 0.46, m * 0.14, CREAM)
    g.disc(cx, H * 0.32, m * 0.16, TEAL_L)
    g.disc(cx, H * 0.18, m * 0.05, TERRA)

def c_clock(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.54
    g.disc(cx, cy - m * 0.40, m * 0.07, TERRA)
    g.rect(cx - m * 0.05, cy - m * 0.40, cx + m * 0.05, cy - m * 0.34, TERRA)
    g.disc(cx, cy, m * 0.34, TERRA)
    g.disc(cx, cy, m * 0.25, CREAM)
    for k in (-1, 1):
        g.rect(int(cx) - 1, int(cy + k * m * 0.20) - 1, int(cx) + 1, int(cy + k * m * 0.20) + 1, NIGHT)
        g.rect(int(cx + k * m * 0.20) - 1, int(cy) - 1, int(cx + k * m * 0.20) + 1, int(cy) + 1, NIGHT)
    g.stroke([(cx, cy), (cx, cy - m * 0.17)], max(0.6, m * 0.032), NIGHT)
    g.stroke([(cx, cy), (cx + m * 0.13, cy + m * 0.04)], max(0.6, m * 0.032), NIGHT)

def c_pencil(g, W, H):
    m = min(W, H)
    cx = W / 2.0
    g.rect(cx - m * 0.14, H * 0.18, cx + m * 0.14, H * 0.62, MUSTARD)
    g.rect(cx - m * 0.14, H * 0.18, cx - m * 0.03, H * 0.62, CREAM)
    g.rect(cx - m * 0.14, H * 0.11, cx + m * 0.14, H * 0.19, CORAL)
    g.poly([(cx - m * 0.14, H * 0.62), (cx + m * 0.14, H * 0.62), (cx, H * 0.83)], SAND)
    g.poly([(cx - m * 0.05, H * 0.75), (cx + m * 0.05, H * 0.75), (cx, H * 0.83)], NIGHT)


def c_moon(g, W, H):
    m = min(W, H)
    cx, cy = W * 0.46, H * 0.50
    g.disc(cx, cy, m * 0.40, MUSTARD)
    g.disc(cx + m * 0.22, cy - m * 0.08, m * 0.34, WHITE)
    g.disc(cx - m * 0.10, cy - m * 0.04, max(0.7, m * 0.035), NIGHT)
    g.disc(cx - m * 0.06, cy + m * 0.10, max(0.5, m * 0.022), CORAL)
    g.stroke([(cx - m * 0.16, cy + m * 0.12), (cx - m * 0.10, cy + m * 0.17)],
             max(0.35, m * 0.016), NIGHT)
    g.star(cx + m * 0.26, cy + m * 0.34, m * 0.08, m * 0.035, CREAM, 5, -90)
    g.star(cx + m * 0.40, cy - m * 0.34, m * 0.055, m * 0.024, CREAM, 5, -90)

def c_heart(g, W, H):
    m = min(W, H)
    cx, cy = W / 2.0, H * 0.50
    g.heart(cx, cy, m * 0.36, TERRA)
    for k in (-1, 1):
        g.disc(cx + k * m * 0.13, cy - m * 0.05, max(0.8, m * 0.048), WHITE)
        g.disc(cx + k * m * 0.13, cy - m * 0.05, max(0.4, m * 0.025), NIGHT)
    g.stroke([(cx - m * 0.05, cy + m * 0.13), (cx, cy + m * 0.17),
              (cx + m * 0.05, cy + m * 0.13)], max(0.4, m * 0.02), NIGHT)


CAST = [
    ("黏黏猫", c_cat), ("蘑菇丁", c_mushroom), ("星星饼", c_star), ("云朵包", c_cloud),
    ("泡泡鱼", c_fish), ("慢慢蜗", c_snail), ("啾啾鸟", c_bird), ("糖糖熊", c_bear),
    ("刺刺掌", c_cactus), ("冲冲箭", c_rocket), ("奶油糕", c_cupcake), ("朵朵花", c_flower),
    ("闪闪晶", c_gem), ("噗噗壶", c_teapot), ("悠悠球", c_balloon), ("蓝鲸宝", c_whale),
    ("点点虫", c_ladybug), ("团团猫", c_panda), ("抓抓章", c_octopus), ("西瓜片", c_watermelon),
    ("彩虹桥", c_rainbow), ("礼物盒", c_gift), ("雪球人", c_snowman), ("亮亮灯", c_bulb),
    ("甜筒仔", c_icecream), ("滴答钟", c_clock), ("笔笔侠", c_pencil), ("月牙儿", c_moon),
    ("抱抱心", c_heart),
]


def build(index, w, h):
    """index: 1-based level id -> Grid"""
    _, fn = CAST[(index - 1) % len(CAST)]
    g = Grid(w, h)
    fn(g, w, h)
    g.outline()
    return g


if __name__ == "__main__":
    import os
    from PIL import Image, ImageDraw, ImageFont
    cell = 11
    pad = 10
    cols = 6
    rows = (len(CAST) + cols - 1) // cols
    cw = 16 * cell + pad * 2
    sheet = Image.new("RGB", (cols * cw, rows * (cw + 18)), (245, 240, 232))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("C:/Windows/fonts/msyh.ttc", 12)
    for i in range(len(CAST)):
        g = build(i + 1, 16, 16)
        im = g.to_pixels(cell)
        x = (i % cols) * cw + pad
        y = (i // cols) * (cw + 18) + pad
        sheet.paste(im, (x, y))
        d.text((x, y + 16 * cell + 2), "%02d %s" % (i + 1, CAST[i][0]), fill=(70, 50, 40), font=font)
    os.makedirs(".workbuddy/theme", exist_ok=True)
    sheet.save(".workbuddy/theme/cast_sheet.png")
    print("cast sheet ok")
