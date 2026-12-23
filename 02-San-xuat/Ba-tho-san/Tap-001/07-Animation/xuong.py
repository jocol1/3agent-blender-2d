"""Xưởng dựng cảnh Tập 1: viết cảnh như kịch bản (ai đứng đâu, nói gì, máy quay ở đâu), thời gian chạy theo giọng thật.

Đơn vị: pixel của bộ nhân vật (người lớn cao ~1300), thời gian tính bằng khung (24 hình/giây).
"""
import json
import math
import os
import random
import sys
import wave

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TAP = os.path.abspath(os.path.join(HERE, ".."))
B2D = os.path.abspath(os.path.join(TAP, "..", "..", "..", "04-Thu-nghiem", "Blender-2D"))
sys.path.insert(0, os.path.join(B2D, "cong-cu"))
import dien_vien  # noqa: E402
from chieu_thuc import FX, burst, dust, ell, star_pts  # noqa: E402
from dien_vien import G, SPEC, Actor, Track, clamp, rad, write  # noqa: E402
from ve_gp import INK, PX, Path  # noqa: E402

NV, BC = os.path.join(TAP, "04-Assets", "nhan-vat"), os.path.join(TAP, "04-Assets", "boi-canh")
GIONG = os.path.join(TAP, "05-Am-thanh", "Giong")
FPS = 24
for f in os.listdir(NV):
    if f.endswith(".json") and f[:-5] not in ("L1", "L2", "L3", "L4", "L5", "MB"):
        SPEC[f[:-5]] = json.load(open(os.path.join(NV, f), encoding="utf-8"))
SPEC["MC"]["m"] = 1
GOC3 = {"CC": "Chong Chong", "VB": "Vot Bac", "MC": "Mochi"}


def ik(l1, l2, dx, dy, s=1):
    """Góc (trên, dưới) để cổ tay tới (dx, dy) tính từ vai; s = phía khuỷu gập."""
    d = clamp(math.hypot(dx, dy), abs(l1 - l2) + 2, l1 + l2 - 2)
    a = math.degrees(math.atan2(dy, dx))
    q = math.degrees(math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)))
    U = a + s * q
    ex, ey = l1 * math.cos(rad(U)), l1 * math.sin(rad(U))
    k = d / max(1e-6, math.hypot(dx, dy))
    return U, math.degrees(math.atan2(dy * k - ey, dx * k - ex))


class DV(Actor):
    """Diễn viên của tập: thêm mũ của chỉ huy chuột, cây sáo, thở nhẹ khi đứng yên."""

    def __init__(self, code, depth):
        super().__init__(code)
        self.spec = dict(self.spec, depth=depth)
        self.tr["mu"], self.tr["sao"], self.tr["thia"], self.tr["bong"] = Track(1), Track(0), Track(1), Track(1)
        self.rest.update(mu=1, sao=0, thia=1, bong=1)
        self.dang, self.noi_, self.cuoi = "stand", [], []                  # cuoi: (từ, đến, mèo) = ngồi trên lưng mèo
        self.ph = sum(map(ord, code)) % 17

    def value(self, f):
        v = super().value(f)
        k = f + self.ph * 5
        for t0, t1, m in self.cuoi:
            if t0 <= f < t1:
                q = m.v(f)
                v["x"], v["y"] = m.yen(f)
                v["F"], v["vis"] = q["F"], q["vis"]
        v["lean"] += 0.9 * math.sin(k / 15)
        v["hd"] += 1.1 * math.sin(k / 19 + 1)
        for n in "ab":
            v[n + "U"] += 1.4 * math.sin(k / 17 + (n == "b"))
        for t0, t1, amp in self.noi_:
            if t0 <= f <= t1:
                q = clamp(min(f - t0, t1 - f) / 5, 0, 1)
                v["hd"] += q * amp * (math.sin((f - t0) / 3.4) * .6 + math.sin((f - t0) / 7.3))
                v["lean"] += q * amp * .5 * math.sin((f - t0) / 9)
        return v

    def bake(self, frames):
        super().bake(frames)
        ch = {}
        for f in frames:
            v = self.st[f]["v"]
            if self.code == "CH":
                ch.setdefault(("CH_Dau", '["mu"]', -1, True), []).append(int(v["mu"]))
                for i in (0, 2):
                    ch.setdefault(("CH_Kiem", "scale", i, True), []).append(float(v["thia"]))
            if self.tr["bong"].k[1:]:
                ch.setdefault((self.code + "_BongDat", "scale", 2, True), []).append(float(v["bong"]))
            if self.code in ("TS", "TT"):
                for nm, on in (("_SaoTay", v["sao"] == 0), ("_SaoMieng", v["sao"] == 1)):
                    for i in (0, 2):
                        ch.setdefault((self.code + nm, "scale", i, True), []).append(1.0 if on else 0.0)
        write(ch, frames)


class Meo:
    """Mèo béo: đi, chạy, đứng; nhịp chân tự tính."""

    def __init__(self, depth):
        self.j = json.load(open(os.path.join(NV, "MB.json"), encoding="utf-8"))
        self.depth, self.s = depth, self.j["s"]
        self.tr = {k: Track(v) for k, v in dict(x=0, y=0, F=1, bc=4, vis=1, di=0, rot=0).items()}

    def set(self, t, **k):
        for a, b in k.items():
            self.tr[a].set(t, b)
        return self

    def to(self, t0, t1, e="io", **k):
        for a, b in k.items():
            self.tr[a].to(t0, t1, b, e)
        return self

    def v(self, f):
        return {k: q.at(f) for k, q in self.tr.items()}

    def yen(self, f):
        """Chỗ ngồi trên lưng: (x, độ cao)."""
        v = self.v(f)
        return v["x"] + v["F"] * self.s * 10, v["y"] + self.s * (1345 - 952) + self.nhun(f, v)

    def nhun(self, f, v):
        return v["di"] * 10 * abs(math.sin(f / 4.2)) + 2 * math.sin(f / 14)

    def bake(self, frames):
        ch, o = {}, bpy.data.objects
        put = lambda n, p, i, x: ch.setdefault((n, p, i, False), []).append(x)  # noqa: E731
        hz = o["MB_Hong"].location[2]
        for f in frames:
            v = self.v(f)
            put("MB_Goc", "location", 0, (v["x"] if v["vis"] > .5 else 99999) / PX)
            put("MB_Goc", "location", 2, (v["y"] - G) / PX)
            put("MB_Goc", "scale", 0, v["F"] * self.s)
            put("MB_Hong", "location", 2, hz + self.nhun(f, v) / PX)
            put("MB_Hong", "rotation_euler", 1, rad(v["rot"]))
            for i, n in enumerate(self.j["chan"]):
                put("MB_Chan" + n, "rotation_euler", 1, rad(26 * v["di"] * math.sin(f / 4.2 + math.pi * (i in (1, 2)))))
            put("MB_Duoi", "rotation_euler", 1, rad(6 * math.sin(f / 13)))
            put("MB_Dau", "rotation_euler", 1, rad(2.5 * math.sin(f / 17)))
            ch.setdefault(("MB_Dau", '["bieu_cam"]', -1, True), []).append(int(v["bc"]))
        o["MB_Goc"].location.y, o["MB_Goc"].scale.y, o["MB_Goc"].scale.z = self.depth, self.s, self.s
        write(ch, frames)


# ==================================================================== ảnh phẳng (bối cảnh, đám đông)
_img = {}


def tam(name, path, w, h, col, soft=False):
    """Tấm ảnh trong suốt cỡ w x h (px), gốc ở giữa cạnh dưới."""
    key = (path, w, h)
    if key not in _img:
        im = bpy.data.images.load(path)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        tx, em, tr, mx, out = (nt.nodes.new("ShaderNode" + n) for n in ("TexImage", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
        tx.image, tx.extension = im, 'CLIP'
        nt.links.new(tx.outputs[0], em.inputs[0]), nt.links.new(tx.outputs[1], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]), nt.links.new(em.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = 'DITHERED'
        me = bpy.data.meshes.new(name)
        a, b = w / 2 / PX, h / PX
        me.from_pydata([(-a, 0, 0), (a, 0, 0), (a, 0, b), (-a, 0, b)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = q
        me.materials.append(m)
        _img[key] = me
    ob = bpy.data.objects.new(name, _img[key])
    col.objects.link(ob)
    return ob


class Dam:
    """Đám đông ảnh phẳng (lính chuột, trẻ con, dân làng). Mỗi con có chỗ đứng riêng trong đám."""

    def __init__(self, S, kinds, n, rong, seed=1, hang=(1290, 1420), F=1, x=0, sc=1.0, deu=False):
        r = random.Random(seed)
        self.S, self.F0 = S, F
        self.tr = {k: Track(v) for k, v in dict(x=x, y=0, F=F, nhun=0, vis=1, hut=0).items()}
        self.con, self.no_ = [], []
        for i in range(n):
            q = (i + .5) / n if deu else r.random()
            row = hang[0] + (hang[1] - hang[0]) * (((i % 2) if deu else r.random()))
            k = kinds[i % len(kinds)] if deu else r.choice(kinds)
            self.con.append(dict(k=k, dx=(q - .5) * rong + (0 if deu else r.uniform(-30, 30)), row=row, s=(.75 + .25 * (row - 1290) / 130) * r.uniform(.94, 1.06) * sc, ph=r.uniform(0, 6.28), w=r.uniform(.85, 1.15), lag=r.uniform(0, 5), fx=r.uniform(-1, 1), fy=r.uniform(.6, 1.3)))
        S.dam.append(self)

    def set(self, t, **k):
        for a, b in k.items():
            self.tr[a].set(t, b)
        return self

    def to(self, t0, t1, e="io", **k):
        for a, b in k.items():
            self.tr[a].to(t0, t1, b, e)
        return self

    def no(self, t, x, r, manh=1.0):
        """Hất tung những con quanh x."""
        self.no_.append((t, x, r, manh))
        return self

    def bake(self, frames, col):
        meta = json.load(open(os.path.join(NV, "anh", "anh.json"), encoding="utf-8"))
        ch = {}
        for i, c in enumerate(self.con):
            w, h, foot = meta[c["k"]]
            ob = tam(f"Dam_{id(self) % 9999}_{i}_{c['k']}", os.path.join(NV, "anh", c["k"] + ".png"), w, h, col)
            ob.location.y = clamp((1355 - c["row"]) / 14, -5.5, 6) - i * .012
            hit = None
            rows = []
            for f in frames:
                g = f - c["lag"]
                v = {k: q.at(g) for k, q in self.tr.items()}
                x, up, rot = v["x"] + c["dx"], 0.0, 0.0
                if hit is None:
                    for t, bx, r, m in self.no_:
                        if f == t and abs(x - bx) < r:
                            hit = (t, x, 1 if x > bx else -1, m)
                if hit:
                    T = f - hit[0]
                    x = hit[1] + (hit[2] * 26 + c["fx"] * 16) * T * hit[3]
                    up = 74 * c["fy"] * hit[3] * T - 1.9 * T * T
                    rot = T * 17 * hit[2]
                    if up < -260:
                        x = 99999 * 2
                else:
                    up = v["nhun"] * 34 * abs(math.sin(g / 3.6 * c["w"] + c["ph"])) + v["y"]
                    rot = v["nhun"] * 5 * math.sin(g / 3.6 * c["w"] + c["ph"]) + 1.5 * math.sin(g / 13 + c["ph"])
                rows.append((x / PX if v["vis"] > .5 else 99999, (up - c["row"] - foot * c["s"]) / PX, rad(rot), v["F"] * c["s"]))
            for j, (p, ix) in enumerate((("location", 0), ("location", 2), ("rotation_euler", 1), ("scale", 0))):
                ch[(ob.name, p, ix, False)] = [q[j] for q in rows]
            ob.scale.z = c["s"]
        write(ch, frames)


# ==================================================================== máy quay
class Cam:
    def __init__(self):
        self.x, self.y, self.w, self.sh, self.fl = Track(0), Track(700), Track(3000), [], []

    @staticmethod
    def cy(w, foot):
        return G + foot * w * .5625 - w * .28125

    def shake(self, t, amp, dur=10):
        self.sh.append((t, amp, dur))

    def at(self, f):
        x, y, w = self.x.at(f), self.y.at(f), self.w.at(f)
        for t0, t1, a, dx in self.fl:
            if t0 <= f < t1:
                x = sum(a.tr["x"].at(max(t0, f + d)) for d in range(-10, 11, 4)) / 6 + dx
        for t, amp, dur in self.sh:
            if t <= f <= t + dur:
                k = amp * w / 3000 * (1 - (f - t) / dur)
                x += k * math.sin(f * 2.9 + t)
                y += k * math.cos(f * 3.7 + t)
        return x, y, w, w * .5625


# ==================================================================== cảnh
VAI = {"DAN": "Người dẫn", "CC": "Spin", "VB": "Smash", "MC": "Mochi", "TL": "Trưởng làng", "ME": "Mẹ Tôm", "D1": "Chú nông dân", "D2": "Bà cụ", "TS": "Người thổi sáo", "TT": "Người thổi sáo",
       "TO": "Tôm", "T1": "Bé gái", "T2": "Bé trai", "T3": "Bé mũ ngủ", "O1": "Bé mồ côi", "O2": "Bé mồ côi", "O3": "Bé mồ côi", "CH": "Chỉ huy chuột", "CHU": "Bà chủ trọ", "C2": "Lính chuột", "C3": "Lính chuột"}


class Canh:
    def __init__(self, ma, noi, vai=(), meo=False, mau=None):
        """vai: xếp từ gần máy quay tới xa."""
        self.ma, self.noi_, self.mau_ = ma, noi, [[1, mau or "ngay"]]
        self.t, self.n = 1, 0
        self.A = {c: DV(c, -4.4 + 1.25 * i) for i, c in enumerate(vai)}
        self.meo = Meo(-4.4 + 1.25 * len(vai)) if meo else None
        self.dam, self.loi, self.tieng, self.chu, self.nhac_, self.nhanh_, self.sau = [], [], [], [], [], [], []
        self.phong = [[1, noi]]
        self.cam = Cam()
        self.pend = None
        self.rect = self.cam.at
        self.col = bpy.data.collections.new("Hieu ung")
        bpy.context.scene.collection.children.link(self.col)
        self.fx = FX(self.col)
        self.thieu = 0

    def __getitem__(self, c):
        return self.A[c]

    # ------------------------------------------------------------ thời gian
    def nghi(self, s):
        self.t = int(round(self.t + s * FPS))
        return self.t

    def nhanh(self, t0, t1):
        """Đoạn hành động vẽ đủ 24 hình/giây."""
        self.nhanh_.append((int(t0), int(t1)))

    # ------------------------------------------------------------ máy quay
    def _shot(self, x, y, w, push):
        self._dong()
        c = self.cam
        c.x.set(self.t, x), c.y.set(self.t, y), c.w.set(self.t, w)
        self.pend = (self.t, x, y, w, push)

    def _dong(self):
        if self.pend:
            t, x, y, w, push = self.pend
            c = self.cam
            for f in c.fl:
                if f[1] is None:
                    f[1] = self.t
            if self.t - t > 6:
                if isinstance(push, (int, float)) and push != 1:
                    foot_keep = y + (w * .28125) * (1 - push) * .35
                    c.w.to(t + 1, self.t - 1, w * push, "io"), c.y.to(t + 1, self.t - 1, foot_keep, "io")
                elif isinstance(push, tuple):
                    x2, w2 = push[:2]
                    y2 = push[2] if len(push) > 2 else Cam.cy(w2, .09)
                    c.x.to(t + 1, self.t - 1, x2, "io"), c.y.to(t + 1, self.t - 1, y2, "io"), c.w.to(t + 1, self.t - 1, w2, "io")
        self.pend = None

    def toan(self, x=0, w=2900, foot=.09, push=.95, cy=None):
        self._shot(x, cy if cy is not None else Cam.cy(w, foot), w, push)

    def dau(self, c, part="head"):
        a = self.A[c]
        v = a.value(self.t)
        return a.world(v, a.solve(v, self.t), a.s * v["sc"])[part], v["F"]

    def can(self, c, w=None, push=.95, lech=.1):
        """Cận mặt."""
        (x, y), F = self.dau(c)
        a = self.A[c]
        w = w or clamp(a.spec["hr"] * a.s * 7.2, 520, 1500)
        if c == "CC":
            w = max(w, 1350)
        self._shot(x + F * w * lech, y + w * (-.035 if c == "CC" else .055), w, push)

    def doi(self, *cs, w=None, push=.96):
        """Trung cảnh ôm vài người."""
        P = [self.dau(c)[0] for c in cs]
        xs, top = [p[0] for p in P], min(p[1] for p in P)
        w = w or max(max(xs) - min(xs) + 1050, 1500)
        y = min(top - 190 + w * .28125, Cam.cy(w, .09))
        self._shot((max(xs) + min(xs)) / 2, y, w, push)

    def theo(self, c, w=2700, dx=0, foot=.09):
        """Máy quay chạy theo nhân vật (hoặc mèo/đám đông) tới khi đổi cảnh máy."""
        a = self.A[c] if isinstance(c, str) else c
        self._shot(a.tr["x"].at(self.t) + dx, Cam.cy(w, foot), w, 1)
        self.cam.fl.append([self.t, None, a, dx])

    # ------------------------------------------------------------ lời
    def noi(self, c, text, bc=None, tay=True, nghi=.40, cx="", trc=0.0, im=False, kieu=None):
        """c nói. bc = biểu cảm khi nói; cx = ghi chú cảm xúc cho lồng tiếng; trc = nghỉ trước (giây); im = không nhép (ngoài hình)."""
        if trc:
            self.nghi(trc)
        self.n += 1
        ma = f"{self.ma}-{self.n:02d}"
        p = os.path.join(GIONG, f"{ma}_{c}.wav")
        if os.path.exists(p):
            with wave.open(p) as w:
                sr = w.getframerate()
                x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
            d = len(x) / sr
        else:
            self.thieu += 1
            x, sr, d = None, 0, .35 + len(text) * .062
        t0, t1 = self.t, self.t + int(math.ceil(d * FPS))
        self.loi.append(dict(ma=ma, vai=c, ten=VAI[c], loi=text, cx=cx, f0=t0, f1=t1, kieu=kieu))
        a = self.A.get(c)
        if a and not im:
            if bc:
                a.tr["bc"].set(t0, bc)
            a.noi_.append((t0, t1, 2.4 if len(text) > 12 else 3.4))
            self._nhep(a, x, sr, t0, t1, text)
            if tay and a.dang == "stand" and t1 - t0 > 26:
                self._ra_tay(a, t0, t1)
        self.t = t1
        self.nghi(nghi)
        return t0, t1

    def dan(self, text, nghi=.55, cx="", trc=0.0):
        return self.noi("DAN", text, nghi=nghi, cx=cx, trc=trc)

    def _nhep(self, a, x, sr, t0, t1, text):
        r = random.Random(text)
        last = 0
        ref = np.percentile(np.abs(x), 97) if x is not None else 1
        for f in range(t0, t1, 2):
            if x is not None:
                s = x[int((f - t0) / FPS * sr):int((f - t0 + 2) / FPS * sr)]
                lv = float(np.sqrt((s ** 2).mean())) / (ref + 1e-6) if len(s) else 0
            else:
                lv = .5 if (f - t0) % 6 < 4 else .05
            m = 5 if lv < .1 else r.choice((2, 3, 4)) if lv < .33 else r.choice((1, 1, 2, 4))
            if m == last and m != 5:
                m = {1: 2, 2: 1, 3: 2, 4: 1}[m]
            a.tr["mieng"].set(f, m)
            last = m
        a.tr["mieng"].set(t1, 0)

    def _ra_tay(self, a, t0, t1):
        """Tay khoa nhẹ khi nói để không đứng đơ."""
        r = random.Random(t0 * 3 + len(a.code))
        n = "b" if a.code in ("VB", "TS", "TT", "CH") or r.random() < .6 else "a"
        L = a.limb[n]
        e = min(t1 - 3, t0 + 60)
        if L["two"]:
            u = r.uniform(48, 74)
            g = {n: (u, u - r.uniform(75, 110))}
        else:
            g = {n: (r.uniform(5, 40),) * 2}
        a.to(t0 + 2, t0 + 9, "io", **g)
        a.osc(n + ("L" if L["two"] else "U"), t0 + 9, e, 9, r.uniform(13, 19))
        a.to(e, e + 9, "io", **{n: (a.rest[n + "U"], a.rest[n + "L"])})

    # ------------------------------------------------------------ diễn
    def dat(self, c, x, F=1, bc=1, pose="stand", **k):
        a = self.A[c]
        a.set(self.t, pose, x=x, F=F, vis=1, **k).face(self.t, bc)
        a.dang = pose
        return a

    def an(self, *cs):
        for c in cs:
            self.A[c].set(self.t, vis=0)

    def dang(self, c, pose, d=8, dt=0, e="io", bc=None, **k):
        """Đổi tư thế trong d khung."""
        a = self.A[c]
        t = self.t + dt
        a.to(t, t + d, e, pose, **k)
        if pose:
            a.dang = pose
        if bc:
            a.tr["bc"].set(t, bc)
        return a

    def mat(self, bc, *cs, dt=0):
        for c in cs:
            self.A[c].tr["bc"].set(self.t + dt, bc)

    def quay(self, F, *cs, dt=0):
        for c in cs:
            self.A[c].tr["F"].set(self.t + dt, F)

    def di(self, c, x, v=11, chay=False, dt=0, e="l", cho=False):
        """Đi tới x (v = px mỗi khung). cho=True: chờ tới nơi."""
        a = self.A[c]
        t0 = self.t + dt
        x0 = a.tr["x"].at(t0)
        n = max(6, int(abs(x - x0) / v))
        if abs(x - x0) > 5:
            a.tr["F"].set(t0, 1 if x > x0 else -1)
        a.tr["x"].to(t0, t0 + n, x, e)
        s = a.s * (a.spec["root"][1] - a.spec["hip"][1])
        per = clamp(int(s * 2.4 / v), 8, 30) if not chay else clamp(int(s * 3.0 / v), 7, 16)
        a.run(t0, t0 + n, per, 46 if chay else 27)
        if chay:
            a.to(t0, t0 + 5, lean=16), a.to(t0 + n - 2, t0 + n + 5, lean=0)
        if cho:
            self.t = t0 + n
        return t0 + n

    def nhay(self, c, h=120, d=14, dt=0):
        self.A[c].jump(self.t + dt, self.t + dt + d, h)

    # ------------------------------------------------------------ tiếng, chữ, hiệu ứng, màu
    def snd(self, name, g=1.0, dt=0, pan=0.0):
        self.tieng.append([self.t + dt, name, g, pan])

    def nhac(self, name, g=1.0, dt=0):
        self.nhac_.append([self.t + dt, name, g])

    def ghi(self, kind, text, dur, dt=0, **k):
        self.chu.append(dict(kind=kind, text=text, f0=self.t + dt, f1=int(self.t + dt + dur * FPS), **k))

    def mau(self, name):
        self.mau_.append([self.t, name])

    def sang(self, noi):
        """Đổi bối cảnh ngay tại đây."""
        self.phong.append([self.t, noi])

    def ve(self, d, fn, where="fr", dt=0):
        """Hiệu ứng riêng: fn(bút, u, khung) trong d khung."""
        self.fx.add(self.t + dt, self.t + dt + d, fn, where)

    def P(self, c, part="chest", dx=0, dy=0):
        return lambda f: self.A[c].pos(f, part, dx, dy)

    def bui(self, x, dt=0, **k):
        self.sau.append(lambda t=self.t + dt: dust(self.fx, t, x, **k))

    def no(self, x, y, r=170, dt=0, **k):
        burst(self.fx, self.t + dt, x, y, r, **k)

    # ------------------------------------------------------------ xuất
    def khung(self):
        """Khung cần render: thoại vẽ 12 hình/giây, hành động và máy quay lia nhanh vẽ đủ 24; chỗ cắt cảnh luôn có khung riêng."""
        q, kq, truoc = [self.cam.at(f) for f in range(1, self.t + 1)], [], None
        nh = set()
        for a, b in self.nhanh_:
            nh.update(range(max(1, a), min(b, self.t) + 1))
        bg = {t for t, _ in self.phong} | {t for t, _ in self.mau_}
        for f in range(1, self.t + 1):
            x, y, w, _ = q[f - 1]
            lia = nhay = False
            if f > 1:
                x0, y0, w0, _ = q[f - 2]
                v = max(abs(x - x0), abs(y - y0), abs(w - w0) * .5) / w
                lia, nhay = v > .0012, v > .04
            if f in nh or lia or nhay or f in bg or truoc is None or f - truoc >= 2:
                kq.append(f)
                truoc = f
        return kq

    def info(self):
        return dict(khung=self.khung(), ma=self.ma, cuoi=self.t, loi=self.loi, tieng=self.tieng, chu=self.chu, nhac=self.nhac_, nhanh=self.nhanh_, mau=self.mau_, thieu=self.thieu)

    def dung(self, out):
        self._dong()
        sc = bpy.context.scene
        END = self.t
        frames = list(range(1, END + 1))
        for ob in list(bpy.data.objects):
            if ob.type != 'CAMERA' and not ob.name.startswith("FX_"):
                bpy.data.objects.remove(ob, do_unlink=True)
        # nhân vật
        need = {}
        for c in self.A:
            need.setdefault(os.path.join(B2D, "doi-ba-nguoi", "doi-ba-nguoi.blend") if c in GOC3 else os.path.join(NV, c + ".blend"), []).append(GOC3.get(c) or SPEC[c]["ten"])
        if self.meo:
            need[os.path.join(NV, "MB.blend")] = ["Meo beo"]
        for p, cols in need.items():
            with bpy.data.libraries.load(p, link=False) as (_, dst):
                dst.collections = cols
            for c in dst.collections:
                sc.collection.children.link(c)
        for a in self.A.values():
            a.sample(frames)
        for a in self.A.values():
            a.bake(frames)
        if self.meo:
            self.meo.bake(frames)
        # đám đông
        dc = bpy.data.collections.new("Dam dong")
        sc.collection.children.link(dc)
        for d in self.dam:
            d.bake(frames, dc)
        # bối cảnh
        CX = {f: self.cam.at(f) for f in frames}
        bc = bpy.data.collections.new("Boi canh")
        sc.collection.children.link(bc)
        ch = {}
        used = {}
        for i, (t, n) in enumerate(self.phong):
            used.setdefault(n, []).append((t, self.phong[i + 1][0] if i + 1 < len(self.phong) else END + 1))
        for n, spans in used.items():
            meta = json.load(open(os.path.join(BC, n, "lop.json"), encoding="utf-8"))
            x0, y0, x1, y1 = meta["khung"]
            for la, k, depth in meta["lop"]:
                ob = tam(f"BC_{n}_{la}", os.path.join(BC, n, la + ".png"), x1 - x0, y1 - y0, bc)
                ob.location = (0, depth, -y1 / PX)
                mid = (x0 + x1) / 2
                ch[(ob.name, "location", 0, True)] = [(mid + CX[f][0] * k) / PX if any(a <= f < b for a, b in spans) else 99999 for f in frames]
        # máy quay
        cam = bpy.data.objects["Camera"]
        cam.data.type = 'ORTHO'
        cam.rotation_euler = (math.pi / 2, 0, 0)
        cam.location.y = -10
        cam.data.clip_end = 200
        cam.name = "Camera"
        ch[("Camera", "location", 0, False)] = [CX[f][0] / PX for f in frames]
        ch[("Camera", "location", 2, False)] = [-CX[f][1] / PX for f in frames]
        write(ch, frames)
        sc["be_rong"] = CX[1][2]
        cam.data.animation_data_clear()
        for f in frames:
            if f == 1 or f == END or abs(CX[f][2] - CX[f - 1][2]) > 1e-3 or abs(CX[min(END, f + 1)][2] - CX[f][2]) > 1e-3:
                cam.data.ortho_scale = CX[f][2] / PX
                cam.data.keyframe_insert("ortho_scale", frame=f)
        for fn in self.sau:
            fn()
        self.fx.draw(1, END)
        r = sc.render
        r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1920, 1080, 100, FPS
        r.film_transparent = False
        sc.frame_start, sc.frame_end, sc.camera = 1, END, cam
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
