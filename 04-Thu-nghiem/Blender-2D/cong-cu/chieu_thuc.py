"""Chiêu thức và hiệu ứng: vẽ từng khung bằng Grease Pencil, không dùng ảnh ngoài.

fx.add(t0, t1, hàm, lớp) đăng ký một hiệu ứng; hàm nhận (bút, u 0->1, khung f). Lớp: "bk" sau nhân vật, "fr" trước, "ui" trên cùng, "dk" phủ nền.
Chiêu theo hồ sơ nhân vật:
  Chong Chóng (Vector, xanh)  : vector_field, vector_step
  Vợt Bạc (Không gian, cam)   : shuttle, swoosh, flicker, smash = explosion(CAM)
  Mochi (Pink Star, hồng)     : pink_streak, stuck_stars, explosion(HONG), supernova_ball, supernova_dome
"""
import math
import random

from ve_gp import INK, PX, Part, Path, material

CAM = ("#ff7a12", "#ffb52e", "#fff1b0", "#80706a")
HONG = ("#f2358a", "#ff86bd", "#ffe3f0", "#c279ab")
XANH = ("#1fa8ff", "#7fe0ff", "#e9fbff", "#4a6a90")
VANG = ("#f7b90f", "#ffe25a", "#fffbe0", "#6a5a3a")
tau = 2 * math.pi


def ell(x, y, rx, ry=None, a=0, n=26):
    ry = rx if ry is None else ry
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return Path((x + rx * math.cos(q) * c - ry * math.sin(q) * s, y + rx * math.cos(q) * s + ry * math.sin(q) * c) for q in (tau * i / n for i in range(n)))


def star_pts(x, y, r, a=0, k=0.48, n=5):
    return Path((x + (r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n + a), y - (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n + a)) for i in range(2 * n))


class Pen:
    """Bút vẽ hiệu ứng trên một đối tượng; 'V' = nét thường, 'Q' = quầng sáng cộng màu."""

    def __init__(self, name, depth, col):
        self.p = Part("FX_" + name, (0, 0), depth, None, col)
        for la in ("Q", "V", "S"):
            self.p.layer(la)
        self.p.draws.clear()
        for la in self.p.layers.values():
            la.frames.remove(1)
        for la in "QS":
            self.p.layers[la].blend_mode = 'ADD'
        self.buf = {}

    def add(self, la, pts, color, fill, radii, closed, o):
        """Gom nét của khung đang vẽ; flush() ghi một lần cho nhanh."""
        self.buf.setdefault(la, []).append((pts, color, fill, radii, closed, max(0.0, min(1.0, o))))

    def flush(self):
        import numpy as np
        part = self.p
        for la, items in self.buf.items():
            d = part.layer(la)
            d.add_strokes([len(i[0]) for i in items])
            mats = []
            for _, color, fill, *_r in items:
                m = material(color, fill)
                if m.name not in part.slots:
                    part.gp.materials.append(m)
                    part.slots[m.name] = len(part.gp.materials) - 1
                mats.append(part.slots[m.name])

            def put(name, typ, dom, key, vals):
                at = d.attributes.get(name) or d.attributes.new(name, typ, dom)
                at.data.foreach_set(key, vals)
            xy = np.array([q[:2] for i in items for q in i[0]], dtype=np.float32) / PX
            pos = np.zeros((len(xy), 3), dtype=np.float32)
            pos[:, 0], pos[:, 2] = xy[:, 0], -xy[:, 1]
            put("position", "FLOAT_VECTOR", "POINT", "vector", pos.ravel())
            put("radius", "FLOAT", "POINT", "value", [r / PX for i in items for r in i[3]])
            put("opacity", "FLOAT", "POINT", "value", [i[5] for i in items for _ in i[0]])
            put("material_index", "INT", "CURVE", "value", mats)
            put("cyclic", "BOOLEAN", "CURVE", "value", [i[4] for i in items])
            put("fill_id", "INT", "CURVE", "value", [k + 1 if i[2] else 0 for k, i in enumerate(items)])
            put("hide_stroke", "BOOLEAN", "CURVE", "value", [i[2] for i in items])
            put("fill_opacity", "FLOAT", "CURVE", "value", [i[5] for i in items])
            d.tag_positions_changed()
        self.buf = {}

    def fill(self, pts, c, o=1.0, la="V"):
        self.add(la, pts, c, True, [1] * len(pts), True, o)

    def glow(self, x, y, r, c, o=0.5):
        for k, q in ((1.0, 0.07), (0.86, 0.08), (0.72, 0.1), (0.58, 0.13), (0.44, 0.17), (0.3, 0.24)):
            self.fill(ell(x, y, r * k), c, o * q, "Q")

    def line(self, pts, w, c=INK, o=1.0, closed=False, taper=None, la="V"):
        n = len(pts)
        r = [w / 2] * n if taper is None else [w / 2 * (taper[0] + (taper[1] - taper[0]) * i / max(1, n - 1)) for i in range(n)]
        self.add(la, pts, c, False, r, closed, o)

    def shape(self, pts, c, w=8, ink=INK, o=1.0):
        self.fill(pts, c, o)
        self.line(pts, w, ink, o, True)

    def puffs(self, blobs, c, w=9, ink=INK):
        """Cụm khói / lửa liền viền. blobs = [(x, y, r)]"""
        blobs = [b for b in blobs if b[2] > 2]
        if w:
            for x, y, r in blobs:
                self.fill(ell(x, y, r + w, n=18), ink)
        for x, y, r in blobs:
            self.fill(ell(x, y, r, n=18), c)

    def seal(self, last):
        for name, la in self.p.layers.items():
            have = {f for n, f in self.p.draws if n == name}
            for f in sorted(have | {0}):
                if f + 1 not in have and f + 1 <= last:
                    la.frames.new(f + 1)


class FX:
    def __init__(self, col):
        self.pens = {"dk": Pen("PhuNen", 50, col), "bk": Pen("Sau", 30, col), "fr": Pen("Truoc", -6, col), "ui": Pen("TrenCung", -8, col)}
        self.items = []

    def add(self, t0, t1, fn, where="fr"):
        self.items.append((t0, t1, where, fn))

    def draw(self, f0, f1):
        for f in range(f0, f1 + 1):
            for t0, t1, where, fn in self.items:
                if t0 <= f <= t1:
                    pen = self.pens[where]
                    pen.p.cur = f
                    fn(pen, (f - t0) / max(1, t1 - t0), f)
            for pen in self.pens.values():
                pen.flush()
        for pen in self.pens.values():
            pen.seal(f1)


# ==================================================================== dùng chung
def burst(fx, t, x, y, r=170, pal=VANG, dur=6, seed=None):
    """Chớp va chạm kiểu truyện tranh."""
    rnd = random.Random(seed if seed is not None else t * 7)
    a0, n = rnd.random() * tau, 9
    ks = [rnd.uniform(0.75, 1.25) for _ in range(n)]

    def fn(p, u, f):
        g = 0.55 + 0.6 * min(1, u * 3)
        if u < 0.65:
            for k, c, w in ((1.0, pal[0], 9), (0.7, pal[1], 0), (0.42, "#ffffff", 0)):
                pts = Path((x + r * g * k * (ks[i // 2] if i % 2 == 0 else 0.45) * math.cos(a0 + math.pi * i / n), y + r * g * k * (ks[i // 2] if i % 2 == 0 else 0.45) * math.sin(a0 + math.pi * i / n)) for i in range(2 * n))
                p.shape(pts, c, w) if w else p.fill(pts, c)
        for i in range(n):
            a = a0 + tau * i / n + 0.3
            r0, r1 = r * (0.9 + 1.1 * u), r * (1.2 + 1.3 * min(1, u * 1.6))
            p.line(Path([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))]), 13 * (1 - u), INK, taper=(1, 0.2))
        p.glow(x, y, r * 2.2, pal[0], 0.9 * (1 - u))
    fx.add(t, t + dur, fn)


def ring(fx, t, x, y, r=400, pal=VANG, dur=10, flat=1.0, w=30, where="fr"):
    """Vòng xung kích."""
    def fn(p, u, f):
        q = r * (1 - (1 - u) ** 3)
        p.line(ell(x, y, q, q * flat, n=44), w * (1 - u) + 2, pal[1], 1 - u * 0.5, True)
        p.line(ell(x, y, q * 0.9, q * 0.9 * flat, n=44), w * 0.4 * (1 - u) + 1, "#ffffff", 1 - u, True)
    fx.add(t, t + dur, fn, where)


def dust(fx, t, x, y=1345, n=9, spread=300, size=92, dur=17, color="#efe3c8", dirn=0, where="fr"):
    """Bụi đất khi chạy, đáp, trượt."""
    rnd = random.Random(int(t * 13 + x))
    b = [(rnd.uniform(-1, 1), rnd.uniform(0.2, 1), rnd.uniform(0.6, 1.2)) for _ in range(n)]

    def fn(p, u, f):
        e = 1 - (1 - u) ** 2
        p.puffs([(x + (dx * spread + dirn * spread * 0.7) * (0.3 + 0.7 * e), y - dy * size * 1.5 * e, size * s * (0.6 + 0.6 * e) * (1 - u) ** 0.6) for dx, dy, s in b], color, 7, "#a88f68")
    fx.add(t, t + dur, fn, where)


def explosion(fx, t, x, y, R=420, pal=CAM, dur=30, stars=False, seed=1, where="fr"):
    """Vụ nổ: chớp trắng -> lửa -> khói tan, kèm vòng xung kích và mảnh vụn."""
    rnd = random.Random(seed * 101 + t)
    blobs = [(rnd.uniform(0, tau), rnd.uniform(0.05, 0.8), rnd.uniform(0.3, 0.48), rnd.uniform(0, 0.14)) for _ in range(20)]
    bits = [(rnd.uniform(-1, 1), rnd.uniform(0.6, 1.5), rnd.uniform(16, 38), rnd.random() * tau) for _ in range(12)]

    def cloud(u, k, lag=0.0):
        e = 1 - (1 - min(1, u * 1.7)) ** 3
        out = []
        for a, d, s, l in blobs:
            q = max(0, u - l - lag)
            out.append((x + R * d * e * math.cos(a) * k, y + R * d * e * math.sin(a) * 0.85 * k - R * 0.5 * u * u, R * s * k * (0.5 + 0.7 * e) * max(0, 1 - q * 1.35) ** 0.7))
        return out

    def fn(p, u, f):
        if f - t < 2:
            p.glow(x, y, R * 2.4, pal[1], 1)
            p.fill(star_pts(x, y, R * 1.25, f, 0.55, 9), "#ffffff")
            return
        p.glow(x, y, R * 2.1, pal[0], 1.0 * (1 - u))
        p.puffs(cloud(u, 1.0), pal[3] if u > 0.45 else pal[0], 10)
        if u < 0.72:
            p.puffs(cloud(u * 1.25, 0.72), pal[0] if u > 0.3 else pal[1], 0)
        if u < 0.5:
            p.puffs(cloud(u * 1.6, 0.46), pal[2], 0)
        T = f - t
        for vx, vy, s, a in bits:
            bx, by = x + vx * R * 0.085 * T, y - vy * R * 0.12 * T + 0.0042 * R * T * T
            if by < 1350:
                if stars:
                    p.shape(star_pts(bx, by, s * 1.7, a + T * 0.3), "#ff86bd", 6)
                else:
                    p.shape(Path((bx + s * math.cos(a + T * 0.3 + q), by + s * math.sin(a + T * 0.3 + q)) for q in (0, 1.4, 2.6, 4.4)), "#7a6a58", 6)
    fx.add(t, t + dur, fn, where)
    ring(fx, t + 1, x, y, R * 2.1, pal, 12, 0.8, 34, where)


def darkness(fx, t0, t1, rect, color="#150b2e", o=0.72, fade=6):
    """Tối nền khi tung tuyệt chiêu."""
    def fn(p, u, f):
        x, y, w, h = rect(f)
        k = min(1, (f - t0 + 1) / fade, (t1 - f + 1) / fade)
        p.fill(Path([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]), color, o * k)
    fx.add(t0, t1, fn, "dk")


def card(fx, t0, t1, rect, c0, c1, c2):
    """Nền thẻ giới thiệu / cận mặt: sọc chéo chạy."""
    def fn(p, u, f):
        x, y, w, h = rect(f)
        p.fill(Path([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]), c0)
        for i in range(-7, 9):
            q = x + (i + (f % 8) / 8) * w * 0.17
            t = w * (0.03 + 0.03 * ((i * 37) % 3))
            p.fill(Path([(q, y - h), (q + t, y - h), (q + t - w * 0.45, y + h), (q - w * 0.45, y + h)]), c1 if i % 2 else c2, 0.8)
    fx.add(t0, t1, fn, "dk")


def speed_lines(fx, t0, t1, rect, focus=None, color="#ffffff", n=46, o=0.85):
    """Vạch tốc độ chụm về một điểm."""
    def fn(p, u, f):
        x, y, w, h = rect(f)
        cx, cy = focus(f) if focus else (x, y)
        rnd = random.Random(f // 2)
        for _ in range(n):
            a = rnd.random() * tau
            r0, r1 = w * rnd.uniform(0.34, 0.5), w * 0.75
            d = w * rnd.uniform(0.002, 0.007)
            c, s = math.cos(a), math.sin(a)
            p.fill(Path([(cx + r0 * c, cy + r0 * s * 0.75), (cx + r1 * c - d * s, cy + r1 * s + d * c), (cx + r1 * c + d * s, cy + r1 * s - d * c)]), color, o)
    fx.add(t0, t1, fn, "ui")


def flash(fx, t, dur, rect, color="#ffffff", hold=1):
    def fn(p, u, f):
        x, y, w, h = rect(f)
        p.fill(Path([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]), color, 1 if f - t < hold else (1 - (f - t - hold) / max(1, dur - hold)) ** 1.5)
    fx.add(t, t + dur, fn, "ui")


def iris(fx, t0, t1, rect, focus, r_end=0.0):
    """Khép vòng tròn đen cuối phim."""
    def fn(p, u, f):
        x, y, w, h = rect(f)
        cx, cy = focus(f)
        r = w * 0.75 * (1 - u) ** 1.6 + r_end
        T = w * 1.6
        p.line(ell(cx, cy, r + T / 2, n=64), T, "#0b0810", 1, True)
        if u >= 0.999 and not r_end:
            p.fill(ell(cx, cy, w), "#0b0810")
    fx.add(t0, t1, fn, "ui")


def dizzy(fx, t0, t1, where_fn, r=150):
    """Sao quay quanh đầu khi choáng."""
    for side, w in ((1, "fr"), (-1, "bk")):
        def fn(p, u, f, side=side):
            x, y = where_fn(f)
            for i in range(4):
                a = f * 0.2 + tau * i / 4
                if (math.sin(a) >= 0) == (side > 0):
                    p.shape(star_pts(x + r * math.cos(a), y + r * 0.3 * math.sin(a), 34, a), "#ffe25a", 6)
        fx.add(t0, t1, fn, w)


# ==================================================================== Chong Chóng: Vector
def vector_field(fx, t0, t1, center, rx=520, ry=190, n=3, pal=XANH):
    """Mũi tên hướng bay vòng quanh người."""
    for side, w in ((1, "fr"), (-1, "bk")):
        def fn(p, u, f, side=side):
            x, y = center(f)
            k = min(1, (f - t0 + 1) / 5, (t1 - f + 1) / 5)
            for j in range(3):
                for i in range(n):
                    a = f * (0.22 + 0.05 * j) * (1 if j % 2 == 0 else -1) + tau * i / n + j
                    sg = 1 if j % 2 == 0 else -1
                    if (math.sin(a) >= 0) != (side > 0):
                        continue
                    yy, rr = y + (-620, 40, 330)[j], (0.85, 1.12, 0.95)[j] * k
                    arc = Path((x + rx * rr * math.cos(a - sg * q * 0.09), yy + ry * rr * math.sin(a - sg * q * 0.09)) for q in range(12))
                    p.line(arc, 30, pal[0], 0.55 * k, taper=(1, 0), la="V")
                    p.line(arc, 13, pal[2], 0.95 * k, taper=(1, 0))
                    hx, hy = arc[0]
                    ta = math.atan2(arc[0][1] - arc[1][1], arc[0][0] - arc[1][0])
                    p.shape(Path((hx + 46 * math.cos(ta + q), hy + 46 * math.sin(ta + q)) for q in (0, 2.5, -2.5)), pal[1], 6, "#0d4f8a")
        fx.add(t0, t1, fn, w)


def vector_step(fx, t, x, y, dirn=0):
    """Không Bộ: tấm đệm không khí dưới chân."""
    def fn(p, u, f):
        for k in (1, 0.62):
            q = (90 + 190 * (1 - (1 - u) ** 2)) * k
            p.line(ell(x, y, q, q * 0.3, dirn, 34), 20 * (1 - u) + 2, XANH[1 if k == 1 else 2], 1 - u * 0.6, True)
        p.glow(x, y, 260, XANH[0], 1 - u)
    fx.add(t, t + 11, fn, "bk")


def prop_blur(fx, actor, t0, t1):
    """Đĩa mờ khi chong chóng quay nhanh."""
    def fn(p, u, f):
        q = actor.st[f]
        if q["v"]["spin"] < 3 or q["v"]["vis"] < 0.5:
            return
        x, y = actor.pos(f, "neck", 39, -596)
        a = (q["v"]["rot"] + q["ha"]) * q["v"]["F"]
        k = min(1, (q["v"]["spin"] - 2) / 5)
        p.fill(ell(x, y, 300 * q["s"], 46 * q["s"], a), "#ffe25a", 0.45 * k)
        p.line(ell(x, y, 300 * q["s"], 46 * q["s"], a, 40), 6, "#ffffff", 0.7 * k, True)
    fx.add(t0, t1, fn, "fr")


# ==================================================================== Vợt Bạc: Không gian
def shuttle_draw(p, x, y, a, s=1.0, glow=1.0):
    """Quả cầu lông năng lượng cam, đầu hướng theo góc a (rad)."""
    c, n = math.cos(a), math.sin(a)
    L = lambda u, v: (x + s * (u * c - v * n), y + s * (u * n + v * c))  # noqa: E731
    p.glow(x, y, 190 * s, CAM[0], 1.0 * glow)
    p.shape(Path([L(-8, -24), L(-60, -44), L(-112, -64), L(-122, -30), L(-126, 0), L(-122, 30), L(-112, 64), L(-60, 44), L(-8, 24)]), "#fff0d2", 7 * s)
    for v in (-34, 0, 34):
        p.line(Path([L(-10, v * 0.45), L(-116, v)]), 4 * s, "#e08a2c")
    p.line(Path([L(-62, -45), L(-68, 0), L(-62, 45)]), 5 * s, "#e08a2c")
    p.shape(Path(L(4 + 30 * math.cos(q), 28 * math.sin(q)) for q in (tau * i / 18 for i in range(18))), CAM[0], 7 * s)
    p.fill(Path(L(10 + 11 * math.cos(q), -8 + 8 * math.sin(q)) for q in (tau * i / 12 for i in range(12))), "#fff1b0")


def shuttle(fx, t0, t1, path, s=1.0, side=None, tail=7):
    """Cầu bay theo path(f) -> (x, y). side(f) True = trước người, False = sau."""
    def make(front):
        def fn(p, u, f):
            if side is not None and bool(side(f)) != front:
                return
            x, y = path(f)
            pts = [path(max(t0, f - k * 0.7)) for k in range(tail)]
            px, py = path(max(t0, f - 0.5))
            qx, qy = path(min(t1, f + 0.5))
            a = math.atan2(qy - py, qx - px) if abs(qx - px) + abs(qy - py) > 0.5 else -math.pi / 2 + 0.3 * math.sin(f)
            if math.dist(pts[0], pts[-1]) > 20:
                p.line(Path(pts), 74 * s, CAM[0], 0.5, taper=(1, 0))
                p.line(Path(pts), 34 * s, CAM[2], 0.8, taper=(1, 0))
            shuttle_draw(p, x, y, a, s)
        return fn
    fx.add(t0, t1, make(True), "fr")
    if side is not None:
        fx.add(t0, t1, make(False), "bk")


def swoosh(fx, t0, t1, actor, part="rk", pal=CAM, w=120, where="fr"):
    """Vệt vung vợt / nắm đấm theo đường tay thật."""
    def fn(p, u, f):
        pts = []
        for k in range(26):
            q = f - k * 0.12
            if q < t0 - 1:
                break
            pts.append(actor.sub(q, part))
        if len(pts) > 2 and math.dist(pts[0], pts[-1]) > 60:
            p.line(Path(pts), w, pal[0], 0.55, taper=(1, 0))
            p.line(Path(pts), w * 0.5, pal[2], 0.9, taper=(1, 0))
    fx.add(t0, t1, fn, where)


def flicker(fx, t, x, y, appear=False, pal=CAM):
    """Dịch chuyển: khe không gian mở / khép."""
    def fn(p, u, f):
        k = math.sin(math.pi * min(1, u * 1.05)) if appear else 1 - u
        p.glow(x, y, 620, pal[0], 1.2 * k)
        p.fill(ell(x, y, 230 * k + 6, 640 * (0.55 + 0.45 * k)), pal[0], 0.9 * k)
        p.fill(ell(x, y, 140 * k + 3, 560 * (0.55 + 0.45 * k)), pal[2], k)
        for i in range(9):
            a = tau * i / 9 + t
            r0, r1 = 260 + 420 * u, 330 + 560 * u
            p.line(Path([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))]), 18 * (1 - u), pal[1], taper=(1, 0.1))
    fx.add(t, t + 7, fn, "fr")


# ==================================================================== Mochi: Pink Star
def pink_streak(fx, t0, t1, actor, w=330):
    """Pink Rush: vệt hồng theo đường chạy thật."""
    def fn(p, u, f):
        pts = [actor.sub(f - k * 0.25, "neck") for k in range(22) if f - k * 0.25 >= t0]
        if len(pts) > 1 and math.dist(pts[0], pts[-1]) > 80:
            p.line(Path(pts), w, HONG[0], 0.5, taper=(1, 0.05))
            p.line(Path(pts), w * 0.6, HONG[1], 0.75, taper=(1, 0.05))
            p.line(Path(pts), w * 0.22, "#ffffff", 0.9, taper=(1, 0.05))
            rnd = random.Random(f)
            for q in pts[2:18:4]:
                p.fill(star_pts(q[0] + rnd.uniform(-150, 150), q[1] + rnd.uniform(-150, 150), rnd.uniform(20, 46), rnd.random() * 6), "#ffe3f0")
    fx.add(t0, t1, fn, "bk")


def stuck_stars(fx, t_list, t_end, actor, seed=3, boom=None):
    """Dấu sao hồng dính trên đối thủ, mỗi cú chạm thêm một ngôi; rung mạnh trước khi nổ (boom)."""
    rnd = random.Random(seed)
    h = 260 if actor.code == "VB" else 160
    spots = [(rnd.uniform(-110, 110), rnd.uniform(-h, h * 0.8), rnd.uniform(-0.4, 0.4)) for _ in t_list]

    def fn(p, u, f):
        if actor.st[f]["v"]["vis"] < 0.5:
            return
        for t, (dx, dy, a) in zip(t_list, spots):
            if f >= t:
                pop = 1 + 1.2 * max(0, 1 - (f - t) / 5)
                if boom and f > boom - 14:
                    pop *= 1.15 + 0.35 * math.sin((f - boom) * 1.7)
                x, y = actor.pos(f, "chest", dx, dy)
                p.glow(x, y, 130 * pop, HONG[0], 0.8)
                p.shape(star_pts(x, y, 52 * pop, a + 0.1 * math.sin(f / 3)), HONG[0] if not (boom and f > boom - 14 and f % 4 < 2) else "#ffffff", 7)
                p.fill(star_pts(x - 4, y - 6, 26 * pop, a), HONG[1])
    fx.add(t_list[0], t_end, fn, "fr")


def supernova_ball(fx, t0, t1, center, R, sources):
    """Gom mọi ngôi sao thành quả cầu sao khổng lồ."""
    rnd = random.Random(9)
    seeds = [(rnd.choice(sources), rnd.uniform(-420, 420), rnd.uniform(-300, 60), rnd.uniform(0, 0.75), rnd.uniform(26, 56)) for _ in range(46)]

    def fn(p, u, f):
        cx, cy = center(f)
        r = R(f)
        p.glow(cx, cy, r * 2.6, HONG[0], 1.5)
        for i in range(12):
            a = tau * i / 12 + f * 0.035
            q = r * (1.9 + 0.35 * math.sin(f * 0.5 + i * 2))
            p.fill(Path([(cx + q * math.cos(a), cy + q * math.sin(a)), (cx + r * math.cos(a + 0.09), cy + r * math.sin(a + 0.09)), (cx + r * math.cos(a - 0.09), cy + r * math.sin(a - 0.09))]), HONG[1], 0.7)
        p.shape(star_pts(cx, cy, r * 1.35, f * 0.05, 0.6), HONG[0], 14)
        p.fill(star_pts(cx, cy, r * 1.08, f * 0.05, 0.62), HONG[1])
        p.fill(star_pts(cx, cy, r * 0.75, f * 0.05, 0.66), HONG[2])
        p.fill(ell(cx, cy, r * 0.36), "#ffffff")
        T = (f - t0) / 80
        for (sx, sy), dx, dy, d, s in seeds:
            q = (T - d) / 0.28
            if 0 < q < 1:
                e = q * q
                x0, y0 = sx + dx, sy + dy
                sw = 420 * math.sin(math.pi * q)
                x, y = x0 + (cx - x0) * e + sw * (1 if dx > 0 else -1) * 0.6, y0 + (cy - y0) * e
                p.shape(star_pts(x, y, s, f * 0.2 + dx), HONG[0], 6)
                p.fill(star_pts(x, y, s * 0.5, f * 0.2 + dx), HONG[2])
    fx.add(t0, t1, fn, "bk")


def supernova_dome(fx, t0, t1, x, y, R):
    """Vụ nổ hồng hình ngôi sao bao trùm chiến trường."""
    rnd = random.Random(4)
    bl = [(rnd.uniform(-1, 1), rnd.uniform(0.7, 1.15)) for _ in range(20)]

    def fn(p, u, f):
        e = 1 - (1 - min(1, u * 1.5)) ** 3
        q = R * e
        k = max(0, 1 - max(0, u - 0.6) / 0.4)
        p.glow(x, y - q * 0.3, q * 2.2, HONG[0], 1.6 * k)
        p.shape(star_pts(x, y - q * 0.85, q * 1.0, 0.12 * math.sin(f * 0.3), 0.64), HONG[0], 26)
        p.fill(star_pts(x, y - q * 0.85, q * 0.8, 0.12 * math.sin(f * 0.3), 0.66), HONG[1])
        p.fill(star_pts(x, y - q * 0.85, q * 0.56, 0.12 * math.sin(f * 0.3), 0.7), HONG[2])
        p.fill(ell(x, y - q * 0.85, q * (0.26 + 0.05 * math.sin(f))), "#ffffff")
        p.puffs([(x + d * q * 1.35, y - 60 - q * 0.16 * (1 - d * d), q * 0.27 * s * (0.6 + 0.5 * e)) for d, s in bl], "#ffd3e6", 16, "#b8487f")
        for j in range(3):
            z = R * (0.7 + 0.5 * j) * e * 1.5
            p.line(ell(x, y, z, z * 0.12, n=50), 34 * (1 - u) + 4, "#ffffff", 0.8 * (1 - u * 0.6), True)
        for i in range(14):
            a = -math.pi * (i + 0.5) / 14
            z = q * (1.35 + 0.9 * u)
            p.shape(star_pts(x + z * math.cos(a), y + z * math.sin(a) * 0.9 - 100, 85 * (1 - u * 0.5), f * 0.2 + i), "#ffe25a" if i % 3 == 0 else HONG[1], 10)
    fx.add(t0, t1, fn, "fr")
