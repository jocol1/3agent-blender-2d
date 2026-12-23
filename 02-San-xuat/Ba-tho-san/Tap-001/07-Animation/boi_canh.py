"""Bối cảnh Tập 1, vẽ bằng Grease Pencil rồi xuất từng lớp ảnh trong suốt để máy quay lướt có chiều sâu.

Chạy: blender --background khoi-dau-2D.blend --python boi_canh.py -- <thư mục boi-canh> [tên...]
      blender ... -- anh <thư mục nhan-vat>        (ảnh phẳng cho đám đông)
"""
import json
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "04-Thu-nghiem", "Blender-2D", "cong-cu"))
import ve_gp  # noqa: E402
from ve_gp import INK, K, PX, Part, Path, ellipse, render, setup_scene, smooth, tube  # noqa: E402

X0, Y0, X1, Y1 = -4000, -900, 4000, 1800
SC = 0.7
W = 10


def shade(c, k=0.72):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    v = [x * k + (14, 4, 26)[i] * (1 - k) for i, x in enumerate(v)] if k < 1 else [x + (255 - x) * (k - 1) for x in v]
    return "#" + "".join(f"{max(0, min(255, round(x))):02x}" for x in v)


class Lop:
    """Một lớp nền. sh(): khối có viền; fl(): mảng màu; ln(): nét. Cứ 40 nhóm nét sang một đối tượng mới (Blender chỉ cho 256 lớp mặt nạ)."""

    def __init__(self, name):
        self.name, self.n, self.obs = name, 0, []

    def _g(self):
        if self.n % 40 == 0:
            self.p = Part(f"{self.name}_{self.n // 40}", (0, 0), -.02 * (self.n // 40))
            self.obs.append(self.p.ob)
        self.n += 1
        return f"{self.n:04d}"

    def sh(self, pts, c, w=W, sh=None, step=9):
        g = self._g()
        pts = smooth(pts, True, step)
        self.p.fill("N" + g, pts, c)
        for q, c2 in (sh or ()):
            self.p.layer("B" + g, mask="N" + g)
            self.p.fill("B" + g, smooth(q, True, step), c2)
        if w:
            self.p.outline("V" + g, pts, w)

    def fl(self, pts, c, o=1.0, step=12):
        g = self._g()
        self.p.fill("N" + g, smooth(pts, True, step), c, o)

    def ln(self, pts, w=6, c=INK, t=(.8, .8), o=1.0):
        g = self._g()
        self.p.line("N" + g, pts, w, c, t, o)


def box(x, y, w, h):
    return [K(x, y), K(x + w, y), K(x + w, y + h), K(x, y + h)]


def bands(p, y0, y1, cols):
    h = (y1 - y0) / len(cols)
    for i, c in enumerate(cols):
        p.fl(box(X0 - 100, y0 + i * h, X1 - X0 + 200, y1 - y0), c)


# ==================================================================== chi tiết dùng lại
def cloud(p, x, y, s, c, o=.95):
    p.fl([(x - 200 * s, y), (x - 170 * s, y - 60 * s), (x - 90 * s, y - 70 * s), (x - 20 * s, y - 130 * s), (x + 80 * s, y - 100 * s), (x + 120 * s, y - 50 * s), (x + 200 * s, y - 40 * s), (x + 230 * s, y), (x, y + 14 * s)], c, o)


def hills(p, y, amp, c, seed, rim=None):
    r = random.Random(seed)
    pts = [(X0 - 100 + i * 520, y + r.uniform(-amp, amp)) for i in range(17)]
    p.fl(pts + [K(X1 + 400, 1900), K(X0 - 200, 1900)], c)
    if rim:
        p.ln(pts, 12, rim)


def tree(p, x, y, s, leaf, trunk="#6b4a35", w=W, seed=0):
    r = random.Random(seed or int(x * 7 + y))
    p.sh([K(x - 34 * s, y), (x - 24 * s, y - 180 * s), (x - 30 * s, y - 420 * s), (x + 30 * s, y - 420 * s), (x + 22 * s, y - 180 * s), K(x + 40 * s, y)], trunk, w, [(box(x + 4 * s, y - 440 * s, 80 * s, 460 * s), shade(trunk))])
    n = 13
    pts = []
    for i in range(n):
        a = math.tau * i / n
        q = 1 + r.uniform(-.1, .1)
        for d, k in ((-.2, .94), (0, 1.12)):
            pts.append((x + 235 * s * q * k * math.cos(a + d), y - 560 * s + 210 * s * q * k * math.sin(a + d)))
    p.sh(pts, leaf, w, [([(x - 260 * s, y - 500 * s), (x - 60 * s, y - 440 * s), (x + 110 * s, y - 540 * s), (x + 170 * s, y - 760 * s), K(x + 330 * s, y - 760 * s), K(x + 300 * s, y - 250 * s), K(x - 280 * s, y - 260 * s)], shade(leaf, .78)),
                       (ellipse(x - 90 * s, y - 680 * s, 70 * s, 34 * s, -20), shade(leaf, 1.25))])


def pine(p, x, y, s, c, w=W, trunk="#4a3a38"):
    p.sh(box(x - 24 * s, y - 130 * s, 48 * s, 134 * s), trunk, w)
    for i, (b, h) in enumerate(((230, 360), (185, 330), (135, 300))):
        t = y - (90 + i * 215) * s
        q = [K(x - b * s, t), (x - b * .4 * s, t - h * .45 * s), K(x, t - h * s), (x + b * .4 * s, t - h * .45 * s), K(x + b * s, t), (x + b * .5 * s, t + 26 * s), (x, t + 10 * s), (x - b * .5 * s, t + 26 * s)]
        p.sh(q, c, w, [([K(x + 20 * s, t - h * s), (x + 40 * s, t - h * .4 * s), K(x, t + 60 * s), K(x + 300 * s, t + 60 * s), K(x + 300 * s, t - h * s)], shade(c, .76))])


def dead_tree(p, x, y, s, c, w=W):
    p.sh([K(x - 60 * s, y), (x - 34 * s, y - 220 * s), (x - 60 * s, y - 480 * s), K(x - 190 * s, y - 760 * s), (x - 60 * s, y - 620 * s), K(x - 40 * s, y - 900 * s), (x + 10 * s, y - 640 * s), K(x + 170 * s, y - 860 * s), (x + 60 * s, y - 540 * s), (x + 34 * s, y - 220 * s), K(x + 76 * s, y)], c, w,
         [([K(x + 10 * s, y - 900 * s), (x + 6 * s, y - 400 * s), K(x + 10 * s, y + 20), K(x + 300 * s, y + 20), K(x + 300 * s, y - 900 * s)], shade(c, .75))])


def tuft(p, x, y, c, h=30):
    for d in (-1, 0, 1):
        p.ln([(x + d * 8, y), (x + d * 13, y - h * .6), (x + d * 21, y - h)], 8, c, (.9, .1))


def stone(p, x, y, s, c="#a7a3a8"):
    p.sh([K(x - 70 * s, y), (x - 60 * s, y - 50 * s), (x - 10 * s, y - 78 * s), (x + 46 * s, y - 56 * s), K(x + 74 * s, y)], c, W * .8, [([K(x, y - 80 * s), (x + 16 * s, y - 30 * s), K(x - 10, y + 5), K(x + 90 * s, y + 5), K(x + 90 * s, y - 80 * s)], shade(c, .78))])


def window(p, x, y, w, h, lit, frame="#5a3d2b", cross=True):
    p.sh(box(x, y, w, h), "#ffdf7a" if lit else "#7fb6cf", W * .85, [([K(x, y + h * .5), K(x + w, y + h * .1), K(x + w, y + h), K(x, y + h)], "#ffc64a" if lit else "#5c93b0")])
    p.ln([(x - 8, y + h + 6), (x + w + 8, y + h + 6)], 20, frame, (1, 1))
    if cross:
        p.ln([(x + w / 2, y), (x + w / 2, y + h)], 9, frame, (1, 1)), p.ln([(x, y + h / 2), (x + w, y + h / 2)], 9, frame, (1, 1))


def house(p, x, y, w, h, wall, roof, lit=False, door=.5, snow=False, seed=1):
    beam = "#6b4530"
    p.sh(box(x, y - h, w, h), wall, W, [(box(x + w * .72, y - h, w * .3, h), shade(wall, .84)), (box(x, y - h, w, h * .09), shade(wall, .7))])
    for u in (0.015, .985):
        p.ln([(x + w * u, y - h), (x + w * u, y)], 30, beam, (1, 1))
    p.ln([(x, y - h * .52), (x + w, y - h * .52)], 24, beam, (1, 1))
    p.ln([(x + w * .02, y - h * .5), (x + w * .2, y - h * .02)], 20, beam, (1, 1))
    p.ln([(x + w * .98, y - h * .5), (x + w * .8, y - h * .02)], 20, beam, (1, 1))
    ov, rh = w * .11, h * .8
    if seed % 2:
        cx = x + w * .74
        p.sh(box(cx, y - h - rh * .95, 90, rh * .7), "#9a8078", W, [(box(cx + 50, y - h - rh, 60, rh), "#77605c")])
        p.sh(box(cx - 12, y - h - rh * 1.0, 114, 34), "#b39a90", W * .8)
    R = [K(x - ov, y - h + 16), (x + w * .12, y - h - rh * .52), K(x + w * .3, y - h - rh), K(x + w * .7, y - h - rh), (x + w * .88, y - h - rh * .52), K(x + w + ov, y - h + 16)]
    p.sh(R, "#f3f6fb" if snow else roof, W + 1, [([K(x + w * .62, y - h - rh * 1.1), (x + w * .72, y - h - rh * .4), K(x + w * .74, y - h + 40), K(x + w + 200, y - h + 40), K(x + w + 200, y - h - rh * 1.1)], "#c4d2e6" if snow else shade(roof, .76))])
    if not snow:
        r = random.Random(seed)
        for i in range(4):
            yy = y - h - rh * (.12 + i * .22)
            for j in range(int(w / 75)):
                q = x + w * (.04 + .05 * i) + j * 75 + r.uniform(-12, 12)
                if q < x + w * (.9 - .05 * i):
                    p.ln([(q, yy), (q + 20, yy + 14), (q + 42, yy)], 6, shade(roof, .6))
    dx = x + w * door - 75
    p.sh([K(dx, y), K(dx, y - h * .36), (dx + 75, y - h * .45), K(dx + 150, y - h * .36), K(dx + 150, y)], "#7d4f30", W, [(box(dx + 96, y - h, 80, h), "#5f3a22")])
    p.ln([(dx + 50, y - h * .4), (dx + 50, y - 8)], 5, "#4d2e1a", (1, 1)), p.ln([(dx + 100, y - h * .4), (dx + 100, y - 8)], 5, "#4d2e1a", (1, 1))
    p.fl(ellipse(dx + 122, y - h * .19, 9, 9), "#f3c64a")
    for u in ((.12, .62) if door > .4 else (.5, .76)):
        window(p, x + w * u + 10, y - h * .9, 110, h * .27, lit)
    if w > 620:
        window(p, x + w * (.14 if door > .4 else .6), y - h * .4, 100, h * .22, lit)


def barrel(p, x, y, s=1.0):
    p.sh([K(x - 56 * s, y), (x - 74 * s, y - 80 * s), K(x - 56 * s, y - 160 * s), K(x + 56 * s, y - 160 * s), (x + 74 * s, y - 80 * s), K(x + 56 * s, y)], "#a8713f", W * .9, [(box(x + 20 * s, y - 170 * s, 80 * s, 180 * s), "#7f5230")])
    for q in (30, 130):
        p.ln([(x - 68 * s, y - q * s), (x + 68 * s, y - q * s)], 13, "#5b5f6b", (1, 1))


def fence(p, x0, x1, y, c="#b58a5c"):
    for x in range(int(x0), int(x1), 90):
        p.sh([K(x, y), K(x, y - 130), K(x + 21, y - 158), K(x + 42, y - 130), K(x + 42, y)], c, W * .8, [(box(x + 26, y - 170, 40, 180), shade(c, .8))])
    for q in (50, 104):
        p.sh(box(x0 - 20, y - q - 13, x1 - x0 + 40, 26), shade(c, .92), W * .7)


def torch(p, x, y, lit=True):
    p.sh([K(x - 12, y + 120), K(x - 20, y), K(x + 20, y), K(x + 12, y + 120)], "#6b4530", W * .8)
    if lit:
        for k in (150, 105, 66):
            p.fl(ellipse(x, y - 45, k, k), "#ffb52e", .13)
        p.sh([K(x - 24, y), (x - 34, y - 46), K(x - 8, y - 104), (x + 12, y - 70), K(x + 28, y - 84), (x + 32, y - 36), K(x + 22, y)], "#ff8a1e", W * .7, [([(x - 14, y + 4), (x - 16, y - 34), K(x, y - 66), (x + 14, y - 32), (x + 12, y + 4)], "#ffe25a")])


def candle(p, x, y, h=60):
    p.sh(box(x - 11, y - h, 22, h), "#fff3da", 6)
    p.fl(ellipse(x, y - h - 20, 44, 50), "#ffd45a", .3)
    p.sh([(x, y - h - 44), (x + 11, y - h - 14), (x, y - h - 2), (x - 11, y - h - 14)], "#ffb52e", 5)


# ==================================================================== các bối cảnh
def phong():
    """Phòng trọ tồi tàn."""
    a = Lop("dat")
    a.fl(box(X0, Y0, 8000, 2700), "#5a4436")
    a.sh(box(-2100, -700, 4200, 1880), "#c9a67c", W, [(box(-2100, -700, 4200, 420), "#a5835f"), (box(1500, -700, 700, 1900), "#ad8a66")])
    r = random.Random(3)
    for x in range(-2000, 2100, 210):
        a.ln([(x, -690), (x + 6, 1170)], 6, "#a07c58", (1, 1))
    for _ in range(26):
        x, y = r.uniform(-2000, 2000), r.uniform(-250, 1100)
        a.ln([(x, y), (x + 26, y + 40), (x + 10, y + 90)], 6, "#8d6a49", (.9, .2))
    for x, y in ((-820, 260), (1000, 60), (260, 520)):                    # vữa bong
        a.sh([(x - 100, y), (x - 40, y - 60), (x + 70, y - 50), (x + 110, y + 20), (x + 30, y + 70), (x - 60, y + 56)], "#a5563f", W * .7, [(box(x - 200, y - 4, 400, 9), "#7c3b2a"), (box(x - 20, y - 80, 8, 80), "#7c3b2a")])
    for x in (-1500, -300, 900):
        a.sh(box(x, -720, 120, 330), "#6e4a30", W)
    a.sh(box(-2100, -460, 4200, 96), "#7f5838", W, [(box(-2100, -410, 4200, 60), "#5f3f28")])
    # cửa sổ
    a.sh(box(-560, 60, 520, 520), "#6e4a30", W)
    a.sh(box(-520, 100, 440, 440), "#9fd6ee", W * .9, [([(-600, 440), (-420, 380), (-240, 420), (-40, 350), K(0, 600), K(-600, 600)], "#8fc27a"), (ellipse(-200, 200, 70, 26), "#ffffff"), (ellipse(-250, 212, 60, 22), "#ffffff")])
    a.ln([(-300, 100), (-300, 540)], 18, "#6e4a30", (1, 1)), a.ln([(-520, 320), (-80, 320)], 18, "#6e4a30", (1, 1))
    a.sh([K(-600, 40), (-540, 280), K(-600, 600), K(-690, 610), (-670, 300), K(-690, 40)], "#b0524f", W, [(box(-640, 0, 200, 700), "#8a3d3f")])
    a.sh([K(0, 40), (-50, 280), K(10, 600), K(96, 610), (70, 300), K(96, 40)], "#b0524f", W, [(box(40, 0, 200, 700), "#8a3d3f")])
    a.sh([K(30, 380), K(84, 372), K(88, 430), K(34, 436)], "#e6c25a", 6)
    # cửa ra vào
    a.sh([K(1160, 1200), K(1160, 200), (1370, 130), K(1580, 200), K(1580, 1200)], "#7d4f30", W + 1, [(box(1440, 0, 200, 1300), "#5f3a22")])
    for x in (1265, 1370, 1475):
        a.ln([(x, 190), (x, 1190)], 7, "#4d2e1a", (1, 1))
    for y in (400, 960):
        a.sh(box(1160, y, 210, 40), "#5b5f6b", W * .7)
    a.sh(ellipse(1530, 740, 22, 22), "#e7b84c", W * .7)
    # sàn
    a.sh(box(-4000, 1180, 8000, 700), "#8a6243", W, [(box(-4000, 1180, 8000, 34), "#6a4830")])
    for y in (1270, 1390, 1540):
        a.ln([(-4000, y), (4000, y)], 7, "#6a4830", (1, 1))
    for _ in range(40):
        x, y = r.uniform(-2300, 2300), r.choice((1225, 1330, 1465))
        a.ln([(x, y - 44), (x, y + 50)], 6, "#6a4830", (1, 1))
    # giường
    a.sh([K(-1960, 1240), K(-1960, 760), (-1880, 700), K(-1800, 760), K(-1800, 1240)], "#7f5838", W)
    a.sh(box(-1820, 1010, 860, 180), "#e8dcc2", W, [(box(-1820, 1110, 900, 90), "#c9b998")])
    a.sh([(-1800, 1010), (-1770, 940), (-1600, 930), (-1560, 1010)], "#ffffff", W)
    a.sh([K(-1560, 1000), (-1300, 960), K(-960, 1000), K(-930, 1180), (-1200, 1206), K(-1540, 1180)], "#6f8fae", W, [(box(-1600, 1100, 800, 200), "#4f6d8b")])
    for x, c in ((-1420, "#d9a441"), (-1160, "#a8583e")):
        a.sh(box(x, 1030, 90, 84), c, 7)
    a.sh(box(-990, 860, 60, 380), "#7f5838", W)
    # lò sưởi nguội, nồi rỗng, mạng nhện
    a.sh(box(620, 760, 380, 430), "#9a938f", W, [(box(880, 760, 200, 430), "#77706f")])
    a.sh([K(690, 1190), K(690, 960), (810, 890), K(930, 960), K(930, 1190)], "#2b2430", W)
    a.sh(box(590, 720, 440, 56), "#7f5838", W)
    a.sh([(740, 1050), (736, 1130), (810, 1170), (884, 1130), (880, 1050)], "#4a4e5a", W * .9), a.sh(ellipse(810, 1050, 76, 18), "#2b2d36", W * .8)
    candle(a, 700, 720, 40)
    for i in range(5):
        a.ln([(-2090, -360), (-1980 + i * 60, -140 - i * 52)], 4, "#f3ede0", (1, .5))
    for q in (70, 140, 210):
        a.ln([(-2090, -360 + q * 1.1), (-2040 + q * .3, -360 + q * .9), (-2090 + q * 1.1, -360 + q * .1)], 4, "#f3ede0", (1, 1))
    return [("dat", 0, 60, a)]


def _duong(chieu):
    sky = Lop("troi")
    bands(sky, -900, 1000, ("#f08a5a", "#f59a5c", "#f9ac62", "#fcc071", "#fdd48a", "#fee3a4") if chieu else ("#6fc0ee", "#83cbf1", "#98d5f4", "#afe0f6", "#c8eaf8", "#def3fa"))
    if chieu:
        for k in (520, 400, 300):
            sky.fl(ellipse(600, 640, k, k), "#fff0b0", .25)
        sky.fl(ellipse(600, 640, 210, 210), "#fff6cf")
    for x, y, s in ((-2600, 60, 1.6), (-1100, -260, 1.9), (300, 60, 1.3), (1700, -160, 2.0), (3000, 120, 1.5)):
        cloud(sky, x, y, s, "#ffd9b8" if chieu else "#ffffff")
    m = Lop("xa")
    hills(m, 760, 120, "#b0708a" if chieu else "#8fbcd0", 4), hills(m, 900, 80, "#a7774e" if chieu else "#86c08a", 8)
    house_x = 2300
    for i in range(3):                                                    # làng ở xa
        x = house_x + i * 170
        m.sh(box(x, 790 - i % 2 * 20, 130, 110), "#e8d3ac", 6), m.sh([K(x - 24, 794 - i % 2 * 20), K(x + 65, 700 - i % 2 * 20), K(x + 154, 794 - i % 2 * 20)], "#b0573f", 6)
    a = Lop("dat")
    g, g2, d, d2 = ("#b59a4a", "#94803c", "#c98d5a", "#dda56c") if chieu else ("#7ccb55", "#67b545", "#c9a56e", "#e3c48c")
    for x, s in ((-3300, 1.2), (-2300, 1.5), (-1000, 1.1), (900, 1.3), (2100, 1.6), (3300, 1.3)):
        tree(a, x, 1140, s, "#c9803f" if chieu else "#5aa854")
    a.fl([(-4100, 1100), (-2000, 1070), (0, 1100), (2000, 1076), (4100, 1104), K(4200, 1900), K(-4200, 1900)], g)
    a.fl([(-4100, 1250), (-1500, 1228), (1400, 1254), (4100, 1232), K(4200, 1470), (1400, 1490), (-1500, 1462), K(-4200, 1480)], d)
    a.fl([(-4100, 1274), (-1500, 1254), (1400, 1280), (4100, 1258), K(4200, 1440), (1400, 1458), (-1500, 1430), K(-4200, 1448)], d2)
    r = random.Random(5)
    for _ in range(120):
        x, y = r.uniform(-4000, 4000), r.choice((r.uniform(1110, 1215), r.uniform(1500, 1700)))
        tuft(a, x, y, shade(g, .7), 34)
    for _ in range(40):
        a.fl(ellipse(r.uniform(-4000, 4000), r.uniform(1290, 1430), r.uniform(8, 26), 8), shade(d, .86))
    fence(a, -900, -200, 1190), stone(a, 500, 1200, 1.2), stone(a, -1700, 1210, .8)
    a.sh(box(1380, 780, 40, 420), "#8a6243", W)                            # biển chỉ đường
    a.sh([K(1240, 800), K(1560, 800), K(1630, 855), K(1560, 910), K(1240, 910)], "#b58a5c", W)
    b = Lop("truoc")
    for x in (-3400, -1900, -500, 1300, 2700):
        for q in range(5):
            tuft(b, x + q * 60, 1790, shade(g, .55), 150)
    return [("troi", .92, 80, sky), ("xa", .6, 75, m), ("dat", 0, 60, a), ("truoc", -.3, -7, b)]


def duong():
    return _duong(False)


def duong_chieu():
    return _duong(True)


def _lang(kind):
    dem, dong = kind == "dem", kind == "dong"
    sky = Lop("troi")
    bands(sky, -900, 1000, ("#141c4a", "#1b2558", "#243168", "#2e3f7a", "#3a4f8c", "#4a639c") if dem else ("#8fa4bd", "#9db0c6", "#acbdcf", "#bccad8", "#ccd7e1", "#dbe3ea") if dong else ("#6fc0ee", "#83cbf1", "#98d5f4", "#afe0f6", "#c8eaf8", "#def3fa"))
    r = random.Random(11)
    if dem:
        for _ in range(130):
            q = r.uniform(3, 8)
            sky.fl(ellipse(r.uniform(-4000, 4000), r.uniform(-880, 500), q, q), "#fff6cf", r.uniform(.5, 1))
        for k in (330, 260, 200):
            sky.fl(ellipse(900, -160, k, k), "#fff3c0", .12)
        sky.fl(ellipse(900, -160, 150, 150), "#fff6d2"), sky.fl(ellipse(860, -190, 26, 22), "#eadfae"), sky.fl(ellipse(940, -120, 38, 32), "#eadfae")
    for x, y, s in ((-2700, 0, 1.6), (-1200, -300, 1.9), (200, 0, 1.2), (1900, -240, 2.0), (3200, 60, 1.5)):
        cloud(sky, x, y, s, "#4a5a92" if dem else "#eef2f6" if dong else "#ffffff", .8)
    m = Lop("xa")
    hills(m, 700, 110, "#3c4a86" if dem else "#b8c6d8" if dong else "#8fbcd0", 14), hills(m, 860, 70, "#35557a" if dem else "#d6dfea" if dong else "#86c08a", 18)
    for i, x in enumerate(range(-3600, 3800, 640)):
        house(m, x + (i % 3) * 60, 1090, 400, 260, ("#e0c9a0", "#d8b890", "#e8d8b8")[i % 3], ("#a85a45", "#8d5a4a", "#6d6a8a")[i % 3], dem, .5, dong, i)
    a = Lop("dat")
    g = "#eef3f9" if dong else "#b9a582"
    a.fl([(-4100, 1130), (0, 1116), (4100, 1130), K(4200, 1900), K(-4200, 1900)], g)
    cob = "#cfdae8" if dong else "#a08c6b"
    for _ in range(330):
        x, y = r.uniform(-4000, 4000), r.uniform(1160, 1780)
        k = .5 + (y - 1160) / 700
        a.fl(ellipse(x, y, 44 * k, 15 * k), cob, .75)
    for x, w, h, c, rf, dr, sd in ((-3700, 760, 640, "#e8d3ac", "#a8503c", .5, 1), (-2720, 700, 600, "#d9c0a0", "#5f7a8c", .5, 2), (-1800, 820, 700, "#efdcb8", "#b0573f", .5, 3), (900, 760, 640, "#f0dfc0", "#8a5a86", .3, 5), (1900, 820, 680, "#e0c49c", "#a8503c", .5, 6), (2960, 760, 620, "#e8d8b8", "#5f7a8c", .5, 7)):
        house(a, x, 1190, w, h, c, rf, dem, dr, dong, sd)
    # giếng nước giữa làng
    x = -250
    a.sh(box(x - 150, 780, 30, 330), "#6b4530", W), a.sh(box(x + 120, 780, 30, 330), "#6b4530", W)
    a.sh([K(x - 220, 800), K(x, 660), K(x + 220, 800)], "#f3f6fb" if dong else "#a8503c", W)
    a.ln([(x, 760), (x, 960)], 7, "#d8c49a", (1, 1)), a.sh([K(x - 34, 950), K(x + 34, 950), K(x + 26, 1010), K(x - 26, 1010)], "#a8713f", W * .8)
    a.sh([K(x - 190, 1060), K(x + 190, 1060), K(x + 178, 1210), K(x - 178, 1210)], "#a7a3a8", W, [(box(x + 80, 1040, 200, 200), "#807b86")])
    for i in range(5):
        a.ln([(x - 180 + i * 74, 1064), (x - 178 + i * 74, 1204)], 6, "#807b86", (1, 1))
    a.ln([(x - 184, 1132), (x + 184, 1132)], 6, "#807b86", (1, 1))
    a.sh(ellipse(x, 1060, 200, 28), "#c4c0c4", W)
    barrel(a, 640, 1210), barrel(a, 760, 1228, .8), barrel(a, -880, 1210)
    fence(a, -940, -600, 1190) if not dong else None
    if dong:
        for x in range(-3900, 4000, 420):
            a.sh([(x - 190, 1230), (x - 90, 1186), (x + 60, 1196), (x + 190, 1232)], "#ffffff", 0)
    else:
        for _ in range(26):
            tuft(a, r.uniform(-4000, 4000), r.uniform(1196, 1230), "#5d9a48", 40)
    b = Lop("truoc")
    if dong:
        for x in (-3000, -1200, 900, 2800):
            b.fl([(x - 500, 1800), (x - 300, 1700), (x, 1670), (x + 340, 1706), (x + 520, 1800)], "#ffffff")
    else:
        for x in (-3200, -1500, 1500, 3000):
            for q in range(5):
                tuft(b, x + q * 56, 1790, "#3f7a3c", 130)
    return [("troi", .92, 80, sky), ("xa", .5, 75, m), ("dat", 0, 60, a), ("truoc", -.25, -7, b)]


def lang():
    return _lang("ngay")


def lang_dem():
    return _lang("dem")


def lang_dong():
    return _lang("dong")


def _rung(cau):
    sky = Lop("troi")
    bands(sky, -900, 1100, ("#121a42", "#19254f", "#21325c", "#2a4068", "#355073", "#43627e"))
    r = random.Random(21)
    for _ in range(80):
        sky.fl(ellipse(r.uniform(-4000, 4000), r.uniform(-880, 300), 5, 5), "#fff6cf", r.uniform(.4, 1))
    for k in (330, 260, 200):
        sky.fl(ellipse(-700, -200, k, k), "#e8f0ff", .1)
    sky.fl(ellipse(-700, -200, 150, 150), "#f3f3e2")
    m = Lop("xa")
    for i in range(24):
        pine(m, -3900 + i * 340 + r.uniform(-80, 80), 1130, r.uniform(1.1, 1.6), "#2c5068", 0, "#27405a")
    m2 = Lop("giua")
    for i in range(17):
        x = -3900 + i * 480 + r.uniform(-90, 90)
        if cau and 300 < x < 1900:
            continue
        pine(m2, x, 1180, r.uniform(1.25, 1.75), "#2f6660", 8, "#3a3444")
    a = Lop("dat")
    g, d = "#3f6b52", "#8a7458"

    def ground(x0, x1, le, re):
        L = [K(x0, 1900), K(x0, 1190)] if not le else [K(x0 - 40, 1900), K(x0 + 30, 1560), K(x0 - 6, 1380), K(x0, 1200)]
        R = [K(x1, 1190), K(x1, 1900)] if not re else [K(x1, 1200), K(x1 + 10, 1380), K(x1 - 40, 1560), K(x1 + 40, 1900)]
        a.sh(L + R, "#5a4a44", W, [([K(x0 - 100, 1100), K(x1 + 100, 1100), K(x1 + 100, 1500), (x1 - 60, 1530), ((x0 + x1) / 2, 1500), (x0 + 60, 1530), K(x0 - 100, 1500)], g), ([K(x0 - 100, 1296), ((x0 + x1) / 2, 1286), K(x1 + 100, 1296), K(x1 + 100, 1424), ((x0 + x1) / 2, 1434), K(x0 - 100, 1424)], d)])
    if cau:
        a.fl(box(300, 1500, 1600, 400), "#1b2c4a")
        for i in range(9):
            a.ln([(320 + i * 170, 1690 + i % 3 * 30), (440 + i * 170, 1690 + i % 3 * 30)], 9, "#5f86ad")
        ground(-4100, 420, False, True), ground(1780, 4100, True, False)
        for x in (520, 1650):                                              # chân cầu, sàn cầu
            a.sh(box(x, 1370, 60, 500), "#5f4632", W)
        a.sh([K(340, 1300), (1100, 1322), K(1860, 1300), K(1860, 1400), (1100, 1424), K(340, 1400)], "#8a6243", W, [([K(340, 1376), (1100, 1398), K(1860, 1376), K(1860, 1440), K(340, 1440)], "#5f4632")])
        for x in range(400, 1850, 84):
            a.ln([(x, 1306 + 16 * math.sin((x - 340) / 1520 * 3.14)), (x - 6, 1376 + 16 * math.sin((x - 340) / 1520 * 3.14))], 7, "#4a3426", (1, 1))
        for x in (380, 860, 1340, 1820):
            a.sh(box(x - 20, 1060, 40, 260), "#8a6243", W, [(box(x + 2, 1050, 30, 280), "#5f4632")])
        for i in range(3):
            x = 380 + i * 480
            a.ln([(x, 1100), (x + 240, 1160), (x + 480, 1100)], 14, "#c9a56e", (1, 1)), a.ln([(x, 1190), (x + 240, 1240), (x + 480, 1190)], 11, "#c9a56e", (1, 1))
    else:
        ground(-4100, 4100, False, False)
    for i in range(16):
        x = -3800 + i * 510 + r.uniform(-60, 60)
        if cau and 200 < x < 2000:
            continue
        (dead_tree if i % 4 == 1 else pine)(a, x, 1236, r.uniform(1.0, 1.45), "#4a3f58" if i % 4 == 1 else "#3a7a62")
    for _ in range(90):
        x = r.uniform(-4000, 4000)
        if cau and 330 < x < 1870:
            continue
        tuft(a, x, r.uniform(1230, 1286), "#5f9a6a", 44)
    for x, s in ((-2900, 1.4), (-1300, 1.0), (-300, .8), (2300, 1.3), (3200, 1.1)):
        stone(a, x, 1286, s, "#8a8fa0")
    for x, y, c in ((-2100, 1280, "#d8584a"), (-2040, 1290, "#d8584a"), (60, 1284, "#c79a4a"), (2620, 1282, "#d8584a")):   # nấm
        a.sh(box(x - 9, y - 44, 18, 46), "#f3e6cf", 6), a.sh([K(x - 40, y - 40), (x, y - 88), K(x + 40, y - 40)], c, 7)
    b = Lop("truoc")
    for x, s in ((-3500, 1), (-1900, 1.2), (2700, 1.1), (3900, 1)):
        b.fl([K(x - 90 * s, 1900), (x - 60 * s, 900), K(x - 100 * s, -900), K(x + 90 * s, -900), (x + 56 * s, 900), K(x + 110 * s, 1900)], "#16203a")
    for x in range(-3900, 4000, 420):
        for q in range(5):
            tuft(b, x + q * 60, 1796, "#1c3a3a", 150)
    return [("troi", .92, 80, sky), ("xa", .6, 76, m), ("giua", .3, 70, m2), ("dat", 0, 60, a), ("truoc", -.35, -7, b)]


def rung():
    return _rung(False)


def cau():
    return _rung(True)


def lau_dai():
    sky = Lop("troi")
    bands(sky, -900, 1100, ("#1d2350", "#283062", "#364075", "#475487", "#5b6a98", "#7382a8"))
    r = random.Random(31)
    for k in (420, 330, 250):
        sky.fl(ellipse(1100, -260, k, k), "#e8f0ff", .1)
    sky.fl(ellipse(1100, -260, 190, 190), "#f3f3e2")
    for x, y, s in ((-2600, 100, 2.2), (-900, -200, 2.0), (700, 140, 2.4), (2500, -60, 2.2)):
        cloud(sky, x, y, s, "#6573a3", .7)
    c = Lop("lau")
    st, sd = "#8b8aa6", "#66648a"

    def tower(x, w, top, roof="#5b3f74", broken=False):
        R = [K(x - w / 2, 1240), K(x - w / 2, top), K(x + w / 2, top), K(x + w / 2, 1240)] if not broken else [K(x - w / 2, 1240), K(x - w / 2, top + 60), K(x - w * .3, top), K(x - w * .1, top + 110), K(x + w * .14, top + 40), K(x + w * .3, top + 160), K(x + w / 2, top + 120), K(x + w / 2, 1240)]
        c.sh(R, st, W + 1, [(box(x + w * .16, top - 50, w, 2200), sd)])
        for i in range(int((1240 - top) / 130)):
            q = x - w / 2 + r.uniform(10, w * .7)
            c.ln([(q, top + 150 + i * 118), (q + 60, top + 150 + i * 118), (q + 60, top + 184 + i * 118)], 6, sd, (1, 1))
        if not broken:
            c.sh([K(x - w * .68, top + 20), (x - w * .24, top - w * .8), K(x, top - w * 1.7), (x + w * .24, top - w * .8), K(x + w * .68, top + 20)], roof, W + 1, [([K(x + w * .04, top - w * 1.8), (x + w * .14, top - w * .7), K(x + w * .16, top + 50), K(x + w, top + 50), K(x + w, top - w * 1.8)], shade(roof))])
    tower(-560, 260, 60), tower(1760, 280, -20, broken=True), tower(1300, 230, -240), tower(-60, 220, -160)
    c.sh([K(-420, 1240), K(-420, 420)] + [K(-420 + i * 105 + j, 420 - (60 if i % 2 else 0)) for i in range(20) for j in (0, 105)] + [K(1660, 420), K(1660, 1240)], st, W + 1, [(box(-420, 1000, 2200, 300), sd)])
    for _ in range(40):
        x, y = r.uniform(-380, 1560), r.uniform(480, 1160)
        c.ln([(x, y), (x + 70, y), (x + 70, y + 36)], 6, sd, (1, 1))
    c.sh([K(330, 1240), K(330, 760), (610, 520), K(890, 760), K(890, 1240)], "#a3a2ba", W + 2)
    c.sh([K(390, 1240), K(390, 780), (610, 590), K(830, 780), K(830, 1240)], "#5a3a2a", W, [(box(620, 500, 300, 800), "#432a1e")])
    c.ln([(610, 600), (610, 1236)], 12, INK, (1, 1))
    for y in (820, 1040):
        c.ln([(396, y), (824, y)], 26, "#3a3b4a", (1, 1))
    for x, y in ((-560, 380), (-60, 160), (1300, 80), (40, 760), (1240, 760)):
        c.sh([K(x - 46, y + 130), K(x - 46, y + 10), (x, y - 50), K(x + 46, y + 10), K(x + 46, y + 130)], "#1f1d3a" if y != 760 else "#ffd45a", W)
    for x0, y0, n in ((-420, 430, 6), (-640, 300, 7), (300, 640, 5), (930, 560, 6), (1600, 430, 7), (1230, 100, 5), (1840, 300, 7)):  # dây leo
        x = x0
        pts = [(x + 34 * math.sin(i * 1.3), y0 + i * 130) for i in range(n)]
        c.ln(pts, 15, "#2f5a44", (1, .5))
        for px, py in pts:
            for d in (-1, 1):
                for e in (0, 60):
                    c.sh([K(px, py + e), (px + d * 34, py - 24 + e), K(px + d * 66, py + 6 + e), (px + d * 32, py + 22 + e)], "#4f8a5c", 5)
    a = Lop("dat")
    a.fl([(-4100, 1210), (0, 1190), (4100, 1210), K(4200, 1900), K(-4200, 1900)], "#4a6a64")
    a.fl([K(420, 1216), K(800, 1216), (1000, 1300), K(1500, 1500), K(-1200, 1500), (150, 1300)], "#8d8a92")
    a.fl(box(-4000, 1290, 8000, 140), "#8d8a92")
    for _ in range(90):
        tuft(a, r.uniform(-4000, 4000), r.choice((r.uniform(1215, 1270), r.uniform(1470, 1700))), "#35544e", 40)
    for x, s in ((-1500, 1.4), (-1050, .9), (2100, 1.5), (2600, 1.0)):
        dead_tree(a, x, 1262, s, "#4a4560")
    for x, s in ((-800, 1.2), (1560, 1.3), (1700, .8), (-300, .7)):
        stone(a, x, 1286, s, "#8b8aa6")
    b = Lop("truoc")
    for x in (-3000, -1500, 2300, 3300):
        b.fl([K(x - 60, 1900), (x - 40, 1000), K(x - 260, 100), (x, 700), K(x + 60, -400), (x + 60, 760), K(x + 260, 340), (x + 60, 1000), K(x + 80, 1900)], "#1b1f3c")
    return [("troi", .92, 80, sky), ("lau", .12, 72, c), ("dat", 0, 60, a), ("truoc", -.35, -7, b)]


def _sanh(kieu):
    """Đại sảnh. kieu: 'vui' (thiên đường), 'cu' (ngày xưa nghèo, ấm), 'dong' (mùa đông dịch bệnh)."""
    vui = kieu == "vui"
    a = Lop("nen")
    wall = "#8a6fb0" if vui else "#a58a78" if kieu == "cu" else "#7c88a0"
    a.fl(box(X0, Y0, 8000, 2700), shade(wall, .6))
    a.fl(box(X0, -760, 8000, 1960), wall)
    r = random.Random(41)
    for y in range(-700, 1160, 124):
        for x in range(-3950, 3950, 260):
            if r.random() < .42:
                q = x + r.uniform(0, 90)
                a.ln([(q, y), (q + 120, y), (q + 120, y + 54)], 7, shade(wall, .8), (1, 1))
    for i, x in enumerate(range(-3500, 3900, 1000)):                       # cửa sổ kính màu
        if 1300 < x < 2200:
            continue
        gl = ("#ff9ec4", "#ffd45a", "#7fd6c2", "#8fb8ff")[i % 4] if vui else "#ffcf8a" if kieu == "cu" else "#bcd4ea"
        a.sh([K(x - 130, 640), K(x - 130, 30), (x, -180), K(x + 130, 30), K(x + 130, 640)], shade(wall, 1.3), W)
        a.sh([K(x - 98, 610), K(x - 98, 40), (x, -130), K(x + 98, 40), K(x + 98, 610)], gl, W * .8, [([K(x - 98, 640), K(x + 98, 200), K(x + 98, 640)], shade(gl, .85)), (ellipse(x, 60, 70, 70), "#fff6cf")])
        a.ln([(x, -130), (x, 610)], 11, "#4a3a58", (1, 1))
        for y in (190, 400):
            a.ln([(x - 98, y), (x + 98, y)], 11, "#4a3a58", (1, 1))
    for i, x in enumerate(range(-3000, 3800, 1000)):                       # cột + cờ
        if 1300 < x < 2900:
            continue
        a.sh([K(x - 70, 1200), K(x - 60, 1140), K(x - 60, -640), K(x - 100, -760), K(x + 100, -760), K(x + 60, -640), K(x + 60, 1140), K(x + 70, 1200)], shade(wall, 1.35), W, [(box(x + 14, -760, 120, 2000), shade(wall, 1.05))])
        if vui:
            c = ("#e8485c", "#3f9ad8", "#f0b03c", "#58b368")[i % 4]
            a.sh([K(x - 46, -520), K(x + 46, -520), K(x + 46, -90), K(x, -150), K(x - 46, -90)], c, W, [(box(x + 8, -600, 100, 600), shade(c))])
            a.sh([K(x, -440), (x + 26, -400), K(x, -340), (x - 26, -400)], "#fff1b0", 6)
        torch(a, x, 330, kieu != "dong")
    if vui:                                                                # dây cờ + đèn
        for x in range(-4000, 4000, 1000):
            pts = [(x + i * 100, -560 + 250 * math.sin(math.pi * i / 10)) for i in range(11)]
            a.ln(pts, 7, "#4a3a58", (1, 1))
            for i, (px, py) in enumerate(pts[1:-1]):
                a.sh([K(px - 34, py), K(px + 34, py), K(px, py + 74)], ("#ff6f8f", "#ffd45a", "#6cd0c0", "#7fa8ff", "#ff9a4a")[i % 5], 6)
    # cầu thang lớn bên phải, bậc lên về phía phải: từ (1100, 1345) tới (2300, 645)
    s = Lop("dat")
    fc = "#d9b98a" if vui else "#9a7f66" if kieu == "cu" else "#7f8494"
    s.sh(box(-4100, 1190, 8200, 700), fc, W, [(box(-4100, 1190, 8200, 30), shade(fc, .8))])
    for i in range(-14, 15):
        s.ln([(i * 230, 1194), (i * 420, 1800)], 6, shade(fc, .82), (1, 1))
    for y in (1290, 1430, 1610):
        s.ln([(-4100, y), (4100, y)], 6, shade(fc, .82), (1, 1))
    rug = "#c23b4a" if vui else "#8a5a4a" if kieu == "cu" else "#6a6274"
    s.sh([K(-1100, 1296), K(1300, 1296), K(1360, 1420), K(-1180, 1420)], rug, W, [([K(-1060, 1310), K(1280, 1310), K(1284, 1322), K(-1068, 1322)], "#e7b84c"), ([K(-1130, 1396), K(1330, 1396), K(1336, 1408), K(-1140, 1408)], "#e7b84c")])
    N = 14
    sx, ex, ty = 1120, 2320, 640
    steps = [K(sx, 1270)]
    for i in range(N):
        x, y = sx + (ex - sx) * i / N, 1270 - (1270 - ty) * (i + 1) / N
        steps += [K(x, y), K(x + (ex - sx) / N, y)]
    stc = "#c9c2d8" if vui else "#b0a392" if kieu == "cu" else "#98a0b2"
    s.sh(steps + [K(4100, ty), K(4100, 1270)], stc, W, [([K(sx - 20, 1290), K(ex, ty + 110), K(4200, ty + 110), K(4200, 1290)], shade(stc, .72))])
    for i in range(N):
        x, y = sx + (ex - sx) * i / N, 1270 - (1270 - ty) * (i + 1) / N
        s.fl(box(x, y, (ex - sx) / N, 14), rug)
        s.ln([(x, y + 16), (x + (ex - sx) / N, y + 16)], 6, shade(stc, .6), (1, 1))
    s.sh([K(2620, 1270), K(2620, 960), (2840, 820), K(3060, 960), K(3060, 1270)], "#3a2f4a", W)
    for i in range(0, N + 1, 2):                                           # lan can phía sau
        x, y = sx + (ex - sx) * i / N, 1270 - (1270 - ty) * min(N, i + 1) / N
        a.sh(box(x - 13, y - 200, 26, 220), "#e7c67a" if vui else "#8a6243", W * .7)
    a.sh([K(sx - 20, 1036), K(ex, ty - 212), K(4100, ty - 212), K(4100, ty - 170), K(ex, ty - 170), K(sx - 20, 1078)], "#e7c67a" if vui else "#8a6243", W * .8)
    L = [("nen", .06, 72, a), ("dat", 0, 60, s)]
    if vui:
        # núi đồ chơi
        def gift(x, y, w, h, c, c2):
            s.sh(box(x - w / 2, y - h, w, h), c, W * .9, [(box(x + w * .22, y - h, w, h), shade(c))])
            s.sh(box(x - 13, y - h, 26, h), c2, 6), s.sh([(x, y - h), (x - 50, y - h - 40), (x - 60, y - h + 4)], c2, 6), s.sh([(x, y - h), (x + 50, y - h - 40), (x + 60, y - h + 4)], c2, 6)

        def ball(x, y, q, c):
            s.sh(ellipse(x, y, q, q), c, W * .9, [(ellipse(x + q * .4, y + q * .3, q * .9, q), shade(c)), (ellipse(x, y, q * .34, q * 1.1), "#fff1d8")])

        def bear(x, y, k, c="#b87a45"):
            for d in (-1, 1):
                s.sh(ellipse(x + d * 52 * k, y - 232 * k, 28 * k, 28 * k), c, W * .8)
            s.sh(ellipse(x, y - 76 * k, 84 * k, 84 * k), c, W, [(ellipse(x, y - 60 * k, 50 * k, 54 * k), shade(c, 1.4))])
            s.sh(ellipse(x, y - 184 * k, 74 * k, 66 * k), c, W, [(ellipse(x, y - 164 * k, 34 * k, 26 * k), shade(c, 1.5))])
            for d in (-1, 1):
                s.fl(ellipse(x + d * 28 * k, y - 196 * k, 8 * k, 9 * k), INK), s.sh(ellipse(x + d * 72 * k, y - 14 * k, 36 * k, 28 * k), c, W * .8)
            s.fl(ellipse(x, y - 172 * k, 12 * k, 9 * k), INK)
        for mx in (-2950, 560):
            for i, (dx, y, c) in enumerate(((-330, 1240, "#ff6f8f"), (330, 1240, "#6cd0c0"), (-160, 1130, "#7fa8ff"), (170, 1120, "#ffd45a"))):
                gift(mx + dx * .9, y + 6, 210, 190, c, ("#ffffff", "#e8485c", "#ffd45a", "#8a5ac0")[i])
            ball(mx, 1176, 96, "#e8485c"), ball(mx + 20, 920, 76, "#3f9ad8"), bear(mx - 170, 942, .8), bear(mx + 185, 932, .7, "#d8a0b8")
            gift(mx, 1010, 150, 110, "#9ad06a", "#e8485c"), s.sh([K(mx - 60, 850), K(mx, 690), K(mx + 60, 850)], "#8a5ac0", W, [(ellipse(mx - 6, 800, 13, 13), "#ffd45a"), (ellipse(mx + 20, 830, 12, 12), "#ffd45a")])
        # bàn tiệc
        tx = -560
        s.sh([K(tx - 520, 1040), K(tx + 520, 1040), K(tx + 540, 1230), (tx + 400, 1200), (tx + 270, 1234), (tx + 130, 1200), (tx, 1234), (tx - 130, 1200), (tx - 270, 1234), (tx - 400, 1200), K(tx - 540, 1230)], "#fff3f6", W, [(box(tx + 240, 1000, 400, 300), "#ead4e0"), (box(tx - 600, 1036, 1200, 22), "#ff9ec4")])
        for i, (w, y, c) in enumerate(((250, 1036, "#ff9ec4"), (190, 936, "#fff3da"), (128, 846, "#ff9ec4"))):   # bánh ba tầng
            s.sh(box(tx - w / 2, y - 100, w, 100), c, W, [(box(tx + w * .2, y - 110, w, 120), shade(c, .85))])
            s.sh([K(tx - w / 2 - 6, y - 104)] + [(tx - w / 2 + (j + .5) * w / 5, y - 60 - (j % 2) * 24) for j in range(5)] + [K(tx + w / 2 + 6, y - 104)], "#ffffff", 7)
        s.sh(ellipse(tx, 726, 22, 22), "#e5353f", 7)
        for i, dx in enumerate((-420, -330, 220, 320, 430)):
            c = ("#ff6f8f", "#ffd45a", "#6cd0c0", "#7fa8ff", "#ff9a4a")[i]
            s.ln([(tx + dx, 1036), (tx + dx, 900)], 12, "#fff3da", (1, 1)), s.sh(ellipse(tx + dx, 880, 52, 52), c, W * .8), s.ln(ve_gp.spiral(tx + dx, 880, 40, 2), 9, "#ffffff", (.8, .8))
        for dx in (-240, 150):
            s.sh([K(tx + dx - 60, 1036), (tx + dx - 40, 980), (tx + dx, 960), (tx + dx + 40, 980), K(tx + dx + 60, 1036)], "#d8945a", W * .8), s.fl(ellipse(tx + dx, 976, 30, 12), "#fff3da")
        # vòng quay ngựa gỗ (khung; ngựa quay là hiệu ứng riêng)
        cx = -1950
        s.sh(ellipse(cx, 1216, 640, 58), "#e8485c", W, [(ellipse(cx, 1200, 620, 48), "#ffd45a")])
        s.sh(box(cx - 60, 420, 120, 780), "#fff1d8", W, [(box(cx + 14, 400, 80, 820), "#e2c9a0")] + [([K(cx - 80, 480 + i * 150), K(cx + 80, 400 + i * 150), K(cx + 80, 460 + i * 150), K(cx - 80, 540 + i * 150)], "#e8485c") for i in range(6)])
        roof = [K(cx - 700, 440), K(cx, 60), K(cx + 700, 440)]
        s.sh(roof, "#e8485c", W + 1, [([K(cx - 700 + i * 280, 460), K(cx, 50), K(cx - 560 + i * 280, 460)], "#fff1d8") for i in range(5)])
        for i in range(10):
            s.sh([K(cx - 700 + i * 140, 436), K(cx - 560 + i * 140, 436), (cx - 630 + i * 140, 520)], ("#ffd45a", "#3f9ad8")[i % 2], 7)
        s.sh(ellipse(cx, 50, 30, 30), "#ffd45a", W)
    else:
        # lò sưởi, bàn gỗ, giường nhỏ
        fx = -560
        s.sh(box(fx - 300, 620, 600, 600), "#8f8580" if kieu == "cu" else "#7a8090", W, [(box(fx + 120, 600, 300, 700), "#6a605e")])
        s.sh([K(fx - 170, 1216), K(fx - 170, 900), (fx, 790), K(fx + 170, 900), K(fx + 170, 1216)], "#2b2028", W, [(ellipse(fx, 1190, 190, 150), "#a8431e"), (ellipse(fx, 1200, 120, 100), "#ff8a1e"), (ellipse(fx, 1210, 66, 62), "#ffe25a")] if kieu == "cu" else [(ellipse(fx, 1230, 130, 34), "#5a5560")])
        s.sh(box(fx - 340, 570, 680, 60), "#7f5838", W)
        for x in (fx - 200, fx + 180):
            candle(s, x, 570, 60)
        for x in (-3300, -2550, -1800):
            s.sh(box(x - 250, 1000, 500, 170), "#7f5838", W), s.sh([K(x - 240, 1010), (x, 960), K(x + 240, 1010), K(x + 240, 1090), K(x - 240, 1090)], ("#a8583e", "#5a7a9a", "#8a8a5a")[int(x) % 3] if kieu == "cu" else "#8a96aa", W), s.sh([(x - 236, 1000), (x - 200, 940), (x - 90, 946), (x - 80, 1004)], "#efe6d6", W * .8)
        s.sh(box(300, 1010, 620, 44), "#8a6243", W), s.sh(box(340, 1054, 44, 160), "#6e4a30", W), s.sh(box(836, 1054, 44, 160), "#6e4a30", W)
        for i, x in enumerate((400, 560, 720, 840)):
            s.sh([K(x - 44, 980), K(x + 44, 980), (x + 20, 1010), (x - 20, 1010)], "#c9803f", W * .7)
    return L


def sanh():
    return _sanh("vui")


def sanh_cu():
    return _sanh("cu")


def sanh_dong():
    return _sanh("dong")


ALL = dict(phong=phong, duong=duong, duong_chieu=duong_chieu, lang=lang, lang_dem=lang_dem, lang_dong=lang_dong, rung=rung, cau=cau, lau_dai=lau_dai, sanh=sanh, sanh_cu=sanh_cu, sanh_dong=sanh_dong)


def don():
    ve_gp._mats.clear()
    for ob in list(bpy.data.objects):
        if ob.type != 'CAMERA':
            bpy.data.objects.remove(ob, do_unlink=True)
    for d in (bpy.data.grease_pencils, bpy.data.materials):
        for x in list(d):
            d.remove(x)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    if args[0] == "anh":
        nv = os.path.abspath(args[1])
        out = os.path.join(nv, "anh")
        os.makedirs(out, exist_ok=True)
        meta = {}
        sys.path.insert(0, HERE)
        TI = dict(L1=.42, L2=.42, L3=.46, L4=.42, L5=.44)
        for code in ("L1", "L2", "L3", "L4", "L5", "T1", "T2", "T3", "O1", "O2", "O3", "TO", "D1", "D2", "ME"):
            don()
            for c in list(bpy.data.collections):
                bpy.data.collections.remove(c)
            with bpy.data.libraries.load(os.path.join(nv, code + ".blend"), link=False) as (src, dst):
                dst.collections = [c for c in src.collections if c not in ("Collection",)][:1]
            bpy.context.scene.collection.children.link(dst.collections[0])
            h = bpy.data.objects.get(code + "_Dau")
            if h and code[0] in "TO" and code != "TO":
                h["bieu_cam"] = 2
            big = code[0] in "DM"
            size, s = (1560 if big else 1100), TI.get(code, 1.0)
            cy = 1400 - size / 2
            setup_scene((500, cy), size, (900 if code[0] != "L" else 560,) * 2)
            render(os.path.join(out, code + ".png"), True)
            meta[code] = [size * s, size * s, 55 * s]
        json.dump(meta, open(os.path.join(out, "anh.json"), "w"))
        print("XONG anh")
        sys.exit(0)
    out = os.path.abspath(args[0])
    for name in args[1:] or list(ALL):
        don()
        L = ALL[name]()
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        setup_scene(((X0 + X1) / 2, (Y0 + Y1) / 2), X1 - X0, (int((X1 - X0) * SC), int((Y1 - Y0) * SC)))
        for la, k, depth, p in L:
            for *_, q in L:
                for ob in q.obs:
                    ob.hide_render = q is not p
            render(os.path.join(d, la + ".png"), True)
        json.dump(dict(khung=[X0, Y0, X1, Y1], lop=[[la, k, depth] for la, k, depth, _ in L]), open(os.path.join(d, "lop.json"), "w"))
        print("XONG", name, flush=True)
