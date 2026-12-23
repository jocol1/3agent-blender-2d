"""Đạo cụ và hiệu ứng riêng của Tập 1, vẽ bằng bút Grease Pencil theo từng khung."""
import math
import random

from chieu_thuc import CAM, HONG, VANG, XANH, ell, star_pts
from ve_gp import INK, Path

tau = math.tau
SAO = ("#8a5ad8", "#c9a2ff", "#f3e6ff")                                    # phép của cây sáo: tím


def quad(cx, cy, w, h, a=0):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return Path((cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)))


def to_giay(p, x, y, s=1.0, a=0, kieu="tre"):
    """Tờ treo thưởng / hợp đồng."""
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
    L = lambda u, v: (x + s * (u * c - v * n), y + s * (u * n + v * c))  # noqa: E731
    p.shape(Path(L(*q) for q in ((-90, -120), (0, -126), (92, -118), (88, 0), (94, 118), (0, 124), (-92, 120), (-86, 0))), "#f3e2b8", 7 * s)
    if kieu == "tre":
        p.shape(Path(L(38 * math.cos(q), -32 + 40 * math.sin(q)) for q in (tau * i / 16 for i in range(16))), "#f6c9a0", 5 * s)
        p.fill(Path(L(*q) for q in ((-42, -40), (-46, -74), (-20, -70), (-6, -92), (10, -70), (38, -80), (42, -40), (16, -54), (-12, -44))), "#a8562a")
        for d in (-13, 15):
            p.fill(Path(L(d + 5 * math.cos(q), -28 + 7 * math.sin(q)) for q in (tau * i / 8 for i in range(8))), INK)
    for i, v in enumerate((-100, 40, 62, 84) if kieu == "tre" else (-92, -64, -36, -8, 20, 48)):
        p.line(Path([L(-62, v), L(62 - (i % 2) * 24, v)]), 7 * s, "#7a5a3a")
    if kieu != "tre":
        p.shape(Path(L(46 + 16 * math.cos(q), 88 + 14 * math.sin(q)) for q in (tau * i / 10 for i in range(10))), "#d8343f", 4 * s)


def pho_mai(p, x, y, s=1.0, a=0):
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
    L = lambda u, v: (x + s * (u * c - v * n), y + s * (u * n + v * c))  # noqa: E731
    p.shape(Path(L(*q) for q in ((-60, 30), (50, -34), (64, -6), (64, 34))), "#ffd45a", 6 * s)
    p.fill(Path(L(*q) for q in ((-56, 28), (60, -4), (60, 30))), "#f7b90f")
    for u, v, r in ((-6, 20, 9), (30, 14, 11), (44, -14, 7)):
        p.fill(Path(L(u + r * math.cos(q), v + r * .8 * math.sin(q)) for q in (tau * i / 10 for i in range(10))), "#c98d12")


def tui_tien(p, x, y, s=1.0):
    p.shape(Path((x + s * u, y + s * v) for u, v in ((-24, -70), (24, -70), (18, -46), (60, -8), (66, 40), (36, 66), (-36, 66), (-66, 40), (-60, -8), (-18, -46))), "#a8713f", 8 * s)
    p.line(Path([(x - 24 * s, y - 50 * s), (x + 24 * s, y - 50 * s)]), 11 * s, "#e7b84c")
    p.shape(ell(x, y + 14 * s, 24 * s), "#ffd45a", 5 * s)


def mu_giap(p, x, y, s=1.0, va=True):
    """Chiếc mũ giáp đặt dưới đất."""
    P = lambda pts: Path((x + s * u, y + s * v) for u, v in pts)  # noqa: E731
    p.line(P([(-8, -104), (-60, -160), (-130, -140), (-160, -80)]), 44 * s, INK, taper=(.7, .3)), p.line(P([(-8, -104), (-60, -160), (-130, -140), (-158, -84)]), 28 * s, "#d8343f", taper=(.7, .3))
    p.shape(P([(-100, 0), (-104, -40), (-80, -90), (-30, -116), (30, -112), (80, -84), (102, -36), (100, 0)]), "#b9c2d0", 8 * s)
    if va:
        for u, v, c in ((-44, -62, "#4fa3e0"), (18, -76, "#f0b03c"), (58, -44, "#6cc25a"), (-6, -34, "#ef6fa4")):
            p.shape(quad(x + s * u, y + s * v, 42 * s, 38 * s, u * .2), c, 4 * s)
    p.line(P([(-108, -4), (0, 6), (108, -4)]), 20 * s, INK), p.line(P([(-104, -4), (0, 6), (104, -4)]), 11 * s, "#e7b84c")


def thia(p, x, y, a, s=1.0):
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
    p.line(Path([(x, y), (x + 130 * s * c, y + 130 * s * n)]), 17 * s, INK), p.line(Path([(x, y), (x + 130 * s * c, y + 130 * s * n)]), 9 * s, "#cfd6e2")
    p.shape(ell(x + 160 * s * c, y + 160 * s * n, 38 * s, 22 * s, a), "#cfd6e2", 6 * s)


# ==================================================================== không khí
def tuyet(fx, t0, t1, rect, n=70, manh=1.0):
    r = random.Random(5)
    B = [(r.random(), r.random(), r.uniform(.5, 1.4), r.uniform(0, 6)) for _ in range(n)]

    def fn(p, u, f):
        x, y, w, h = rect(f)
        for a, b, s, ph in B:
            q = ((a + .0016 * manh * f * s + .02 * math.sin(f / 20 + ph)) % 1.1) - .05
            z = ((b + f * .0045 * s) % 1.1) - .05
            p.fill(ell(x + (q - .5) * w, y + (z - .5) * h, w * .0034 * s, n=8), "#ffffff", .9)
    fx.add(t0, t1, fn, "ui")


def suong(fx, t0, t1, rect, o=.2, color="#cfd8ee", yy=(.62, .95), n=8, where="fr"):
    r = random.Random(8)
    B = [(r.random(), r.uniform(*yy), r.uniform(.22, .42), r.uniform(.5, 1.2)) for _ in range(n)]

    def fn(p, u, f):
        x, y, w, h = rect(f)
        k = min(1, (f - t0 + 1) / 12, (t1 - f + 1) / 12)
        for a, b, s, v in B:
            q = ((a + f * .0007 * v) % 1.5) - .25
            for j in (1, .72, .45):
                p.fill(ell(x + (q - .5) * w, y + (b - .5) * h, w * s * j, w * s * .16 * j), color, o * .5 * k)
    fx.add(t0, t1, fn, where)


def dom_dom(fx, t0, t1, rect, n=16, color="#ffe88a"):
    r = random.Random(9)
    B = [(r.random(), r.uniform(.35, .95), r.uniform(0, 6)) for _ in range(n)]

    def fn(p, u, f):
        x, y, w, h = rect(f)
        for a, b, ph in B:
            k = .5 + .5 * math.sin(f / 11 + ph)
            X, Y = x + (a - .5 + .02 * math.sin(f / 30 + ph)) * w, y + (b - .5 + .03 * math.cos(f / 24 + ph)) * h
            p.fill(ell(X, Y, w * .009, n=10), color, .25 * k), p.fill(ell(X, Y, w * .0026, n=8), "#fffbe0", k)
    fx.add(t0, t1, fn, "bk")


def not_nhac(fx, t0, t1, src, dirn=-1, n=7, pal=SAO, dai=900, len_=300):
    """Nốt nhạc bay ra từ cây sáo."""
    def note(p, x, y, s, c, o, k):
        p.fill(ell(x, y, 24 * s, 18 * s, -20, 12), c, o)
        p.line(Path([(x + 20 * s, y - 4 * s), (x + 20 * s, y - 78 * s)]), 8 * s, c, o)
        p.line(Path([(x + 20 * s, y - 76 * s), (x + 46 * s, y - 60 * s), (x + 50 * s, y - 36 * s)]), 10 * s, c, o, taper=(1, .3))
        if k:
            p.fill(ell(x + 78 * s, y - 8 * s, 24 * s, 18 * s, -20, 12), c, o), p.line(Path([(x + 98 * s, y - 12 * s), (x + 98 * s, y - 84 * s), (x + 20 * s, y - 76 * s)]), 9 * s, c, o)

    def fn(p, u, f):
        for i in range(n):
            q = ((f - t0) / 46 + i / n)
            if q < i / n + .02 or (q % 1) > .97:
                continue
            g = q % 1
            x, y = src(f)
            note(p, x + dirn * g * dai, y - g * len_ - 90 * math.sin(g * 9 + i * 2), .7 + .9 * g, pal[i % 2], min(1, 5 * g, 3.4 * (1 - g)), i % 3 == 0)
    fx.add(t0, t1, fn, "fr")


def song_am(fx, t, x, y, dirn=-1, R=1500, dur=16, pal=SAO):
    """Sóng xung kích hình cung."""
    def fn(p, u, f):
        for j in range(4):
            q = u * 1.25 - j * .09
            if 0 < q < 1:
                a0 = 0 if dirn > 0 else math.pi
                arc = Path((x + R * q * math.cos(a0 + z), y + R * .62 * q * math.sin(a0 + z)) for z in (-1.1 + 2.2 * i / 18 for i in range(19)))
                p.line(arc, 70 * (1 - q) + 16, pal[0], .6 * (1 - q)), p.line(arc, 26 * (1 - q) + 6, pal[2], 1 - q * .7)
    fx.add(t, t + dur, fn, "fr")


def khien(fx, t0, t1, center, r=520, pal=SAO, hits=()):
    def fn(p, u, f):
        x, y = center(f)
        k = min(1, (f - t0 + 1) / 5, (t1 - f + 1) / 5)
        g = 1 + .02 * math.sin(f * .6)
        p.fill(ell(x, y, r * k * g, r * 1.32 * k * g, n=40), pal[0], .22), p.line(ell(x, y, r * k * g, r * 1.32 * k * g, n=40), 22, pal[1], .8, True), p.line(ell(x, y, r * .93 * k, r * 1.23 * k, n=40), 7, "#ffffff", .7, True)
        for i in range(5):
            a = f * .05 + i * tau / 5
            p.line(Path((x + r * math.cos(a + z) * k, y + r * 1.32 * math.sin(a + z) * k) for z in (.03 * j for j in range(8))), 30, "#ffffff", .8, taper=(.2, 1))
        for h, hx, hy in hits:
            if 0 <= f - h < 9:
                q = (f - h) / 9
                for j in (.5, .8, 1.1):
                    p.line(ell(hx, hy, 260 * q * j, 330 * q * j, n=20), 16 * (1 - q), "#ffffff", 1 - q, True)
    fx.add(t0, t1, fn, "fr")


def loc(fx, t0, t1, xf, h=1300, w=420, pal=XANH):
    """Cơn lốc của Spin."""
    r = random.Random(3)
    bits = [(r.random(), r.uniform(0, tau), r.uniform(12, 30)) for _ in range(16)]

    def fn(p, u, f):
        x = xf(f)
        k = min(1, (f - t0 + 1) / 8, (t1 - f + 1) / 8)
        for i in range(13):
            v = i / 12
            rr = (60 + w * v ** 1.2) * k
            cx, cy = x + 60 * v * math.sin(f * .35 + v * 5), 1350 - h * v
            a = f * (.75 - .3 * v) + i * 1.9
            p.fill(ell(cx, cy, rr, rr * .2), "#dff4ff", .2)
            for o, c, z in ((0, pal[0], 26), (2.2, "#ffffff", 16), (4.1, pal[1], 20)):
                p.line(Path((cx + rr * math.cos(a + o + q), cy + rr * .2 * math.sin(a + o + q)) for q in (.17 * j for j in range(11))), z * (.5 + v), c, .85, taper=(.1, 1))
        for v, a, s in bits:
            q = (v + f * .012) % 1
            z = a + f * .5
            p.shape(quad(x + (80 + w * q) * math.cos(z), 1340 - h * q + 60 * math.sin(z), s * 1.7, s, z * 40), "#8fb86a", 4)
    fx.add(t0, t1, fn, "fr")


def vong_phep(fx, t0, t1, x, y=1360, r=1150, cap=()):
    """Vòng nghi thức dưới sàn; cap: các điểm (hàm vị trí) có cột sáng."""
    def fn(p, u, f):
        k = min(1, (f - t0 + 1) / 30, (t1 - f + 1) / 14)
        for q, w in ((1, 20), (.9, 8), (.62, 12)):
            p.line(ell(x, y, r * q * k, r * .13 * q * k, n=60), w, SAO[1], .9, True)
        for i in range(12):
            a = f * .012 + tau * i / 12
            p.fill(star_pts(x + r * .76 * k * math.cos(a), y + r * .1 * k * math.sin(a), 26, 0, .4, 4), SAO[2], .9)
        for i in range(18):
            g = (i * .37 + f * .011) % 1
            a = i * 2.4
            p.fill(ell(x + r * .9 * k * math.cos(a), y + 70 * math.sin(a) - 760 * g, 9 * (1 - g) + 3, n=8), SAO[2], (1 - g) * k)
        for c in cap:
            cx, cy, ch = c(f)
            for q, o in ((1, .16), (.7, .2), (.4, .3)):
                p.fill(Path([(cx - 150 * q, cy), (cx + 150 * q, cy), (cx + 120 * q, cy - ch), (cx - 120 * q, cy - ch)]), SAO[1], o * k * (1 + .15 * math.sin(f * .4)))
    fx.add(t0, t1, fn, "bk")


def hon(fx, t0, t1, a, b, color="#bfe9ff", cao=420):
    """Đốm hồn bay từ a tới b."""
    def fn(p, u, f):
        e = u * u * (3 - 2 * u)
        P = []
        for j in range(12):
            q = max(0, e - j * .022)
            P.append((a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q - cao * math.sin(math.pi * q) + 22 * math.sin(q * 20)))
        p.line(Path(P), 40, color, .5, taper=(1, 0)), p.glow(*P[0], 150, color, 1.4), p.fill(ell(*P[0], 26), "#ffffff"), p.line(ell(*P[0], 34), 7, color, 1, True)
    fx.add(t0, t1, fn, "fr")


def ngua_go(fx, t0, t1, cx=-1950):
    """Ngựa gỗ trên vòng quay."""
    C = ("#ff9ec4", "#8fb8ff", "#ffd45a", "#9be0b4", "#d8b0ff", "#ffb07a")

    def horse(p, x, y, s, F, c):
        P = lambda pts: Path((x + F * s * u, y + s * v) for u, v in pts)  # noqa: E731
        p.line(Path([(x, y - 330 * s), (x, y + 150 * s)]), 12 * s, "#e7b84c")
        for u, d in ((-62, -20), (-42, 14), (46, 26), (62, -12)):
            p.line(P([(u, 26), (u + d * .5, 70), (u + d, 100)]), 26 * s, INK, taper=(1, .8)), p.line(P([(u, 26), (u + d * .5, 70), (u + d, 100)]), 14 * s, c, taper=(1, .8))
        p.line(P([(-84, -14), (-120, 6), (-128, 50)]), 30 * s, INK, taper=(1, .3)), p.line(P([(-84, -14), (-120, 6), (-128, 50)]), 16 * s, "#fff1d8", taper=(1, .3))
        p.shape(P([(-90, 0), (-70, -36), (0, -30), (40, -46), (62, -110), (92, -128), (132, -92), (126, -72), (96, -76), (92, -30), (84, 24), (40, 42), (-60, 40)]), c, 7 * s)
        p.shape(P([(30, -44), (42, -104), (66, -138), (78, -116), (62, -84), (52, -40)]), "#fff1d8", 5 * s)
        p.shape(P([(-30, -34), (20, -36), (24, 6), (-28, 8)]), "#e8485c", 5 * s), p.fill(Path((x + F * s * 100 + 5 * s * math.cos(q), y - 100 * s + 6 * s * math.sin(q)) for q in (tau * i / 8 for i in range(8))), INK)

    def fn(p, u, f):
        L = []
        for i in range(6):
            a = f * .02 + tau * i / 6
            L.append((math.sin(a), i, a))
        for z, i, a in sorted(L):
            x = cx + 520 * math.cos(a)
            if z < 0 and abs(x - cx) < 150:
                continue
            horse(p, x, 900 + 60 * z + 46 * math.sin(f * .12 + i * 1.7), .95 + .16 * z, 1 if z < 0 else -1, C[i])
    fx.add(t0, t1, fn, "bk")


def dau_chan(fx, t0, t1, xs, y=1372, d=26):
    """Dấu chân phát sáng hiện dần."""
    def fn(p, u, f):
        for i, x in enumerate(xs):
            k = min(1, max(0, (f - t0 - i * 5) / 8))
            if k:
                z = y + (d if i % 2 else -d)
                p.fill(ell(x, z, 46, 17), "#fff0a8", .3 * k), p.fill(ell(x, z, 27, 10), "#3a2a24", .85 * k), p.fill(ell(x + 34, z, 13, 8), "#3a2a24", .85 * k)
    fx.add(t0, t1, fn, "bk")


def anh_cua(fx, t0, t1, rect, color="#fff2c0"):
    """Ánh sáng ùa ra khi cửa mở."""
    def fn(p, u, f):
        x, y, w, h = rect(f)
        k = u ** 1.6
        for j in (1, .8, .6, .4):
            p.fill(ell(610, 930, 260 + 2600 * k * j, 380 + 2200 * k * j, n=40), color, .4 * min(1, u * 2))
        if u > .72:
            p.fill(quad(x, y, w * 1.2, h * 1.2), "#ffffff", (u - .72) / .28)
    fx.add(t0, t1, fn, "ui")


def den(fx, t0, t1, rect, vao=10, ra=10, color="#0b0810"):
    """Phủ đen: mờ dần vào / ra (0 = cắt ngay)."""
    def fn(p, u, f):
        x, y, w, h = rect(f)
        o = 1
        if vao and f < t0 + vao:
            o = (f - t0 + 1) / vao
        if ra and f > t1 - ra:
            o = (t1 - f) / ra
        p.fill(quad(x, y, w * 1.2, h * 1.2), color, o)
    fx.add(t0, t1, fn, "ui")


def the_giay(fx, t0, t1, rect, kieu="tre"):
    """Tờ giấy phóng to giữa màn hình (chữ chèn ở khâu hậu kỳ)."""
    def fn(p, u, f):
        x, y, w, h = rect(f)
        k = min(1, (f - t0 + 1) / 7)
        e = 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2
        p.fill(quad(x, y, w * 1.2, h * 1.2), "#120c1c", .62 * k)
        W, H = w * .5 * e, h * .84 * e
        p.shape(quad(x, y, W, H, -1.2), "#f3e2b8", w * .005), p.line(quad(x, y, W * .93, H * .92, -1.2), w * .0022, "#b08a4a", 1, True)
        if kieu == "tre" and k > .6:
            s, cy = w / 1000, y - h * .1
            p.shape(quad(x, cy, 190 * s, 170 * s), "#e6cf98", 4 * s)
            p.shape(ell(x, cy + 14 * s, 50 * s, 52 * s), "#f6c9a0", 4 * s)
            p.shape(Path((x + s * a, cy + s * b) for a, b in ((-54, 14), (-66, -20), (-44, -34), (-36, -62), (-6, -50), (12, -70), (34, -48), (62, -36), (54, 10), (30, -14), (0, -2), (-26, -16))), "#a8562a", 4 * s)
            for d in (-18, 20):
                p.fill(ell(x + d * s, cy + 18 * s, 6 * s, 8 * s), INK)
            p.line(Path([(x - 14 * s, cy + 40 * s), (x, cy + 47 * s), (x + 16 * s, cy + 40 * s)]), 4 * s)
    fx.add(t0, t1, fn, "ui")


def la_roi(fx, t0, t1, rect, n=14, c=("#8fb86a", "#c9a24a")):
    r = random.Random(2)
    B = [(r.random(), r.random(), r.uniform(.7, 1.3), r.uniform(0, 6)) for _ in range(n)]

    def fn(p, u, f):
        x, y, w, h = rect(f)
        for i, (a, b, s, ph) in enumerate(B):
            q, z = ((a + f * .003 * s) % 1.1) - .05, ((b + f * .0022 * s + .02 * math.sin(f / 9 + ph)) % 1.1) - .05
            p.shape(ell(x + (q - .5) * w, y + (z - .5) * h, w * .007 * s, w * .0032 * s, f * 5 + ph * 50, 10), c[i % 2], w * .0012)
    fx.add(t0, t1, fn, "fr")
