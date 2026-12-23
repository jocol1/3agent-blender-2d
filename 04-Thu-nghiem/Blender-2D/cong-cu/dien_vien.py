"""Điều khiển nhân vật như diễn viên: đặt tư thế theo góc, tự chạm đất, tự tính vị trí tay/vợt để gắn hiệu ứng.

Quy ước: mọi góc tính cho người QUAY MẶT SANG PHẢI. 0 = về trước, 90 = xuống, 180 = ra sau, -90 = lên trời.
F = 1 quay phải, F = -1 quay trái. Vị trí tính bằng pixel, y = độ cao so với mặt đất.
Tay a/b, chân p (sau) / q (trước); mỗi chi là cặp (góc phần trên, góc phần dưới).
"""
import math

import bpy

from ve_gp import PX

G = 1355.0                                                             # mặt đất (pixel, y hướng xuống)


def rad(a):
    return math.radians(a)


def rot(v, a):
    c, s = math.cos(rad(a)), math.sin(rad(a))
    return v[0] * c - v[1] * s, v[0] * s + v[1] * c


def clamp(v, a, b):
    return max(a, min(b, v))


EASE = {
    "l": lambda u: u, "h": lambda u: 1.0 if u >= 1 else 0.0, "io": lambda u: u * u * (3 - 2 * u), "o": lambda u: 1 - (1 - u) ** 4, "i": lambda u: u ** 3,
    "b": lambda u: 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2,
}


class Track:
    """Đường giá trị theo thời gian."""

    def __init__(self, v):
        self.k = [(-9999, v, "l")]

    def at(self, t):
        k = self.k
        if t >= k[-1][0]:
            return k[-1][1]
        lo, hi = 0, len(k) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            lo, hi = (m, hi) if k[m][0] <= t else (lo, m)
        (t0, v0, _), (t1, v1, e) = k[lo], k[hi]
        return v0 + (v1 - v0) * EASE[e]((t - t0) / max(1e-6, t1 - t0))

    def set(self, t, v):
        tail = [(t - 0.01, q[1], q[2]) for q in self.k if q[0] == t]             # giữ đoạn chuyển vừa tới đúng lúc t
        self.k = [q for q in self.k if q[0] < t] + tail + [(t, v, "h")]

    def to(self, t0, t1, v, e="io"):
        a = self.at(t0)
        k = [q for q in self.k if q[0] <= t0]
        self.k = k + ([] if k[-1][0] == t0 else [(t0, a, "h")]) + [(t1, v, e)]


SPEC = {
    "CC": dict(m=1, s=0.95, depth=0.0, root=(530, 1345), hip=(522, 940), torso=["CC_Than"], head=(522, 668), hc=(500, 420), hr=215, br=60, sole=110,
               a=("CC_TayGan", (460, 716), (404, 830), (414, 942), 70), b=("CC_TayXa", (592, 714), (650, 824), (652, 930), 70),
               p=("CC_ChanGan", (484, 944), (474, 1084), (468, 1240)), q=("CC_ChanXa", (560, 942), (572, 1080), (586, 1228)),
               shoes=("CC_GiayGan", "CC_GiayXa"), hair=None),
    "VB": dict(m=-1, s=1.0, depth=4.0, root=(555, 1360), hip=(580, 700), torso=["VB_Ao", "VB_Nguoi"], head=(585, 262), hc=(570, 150), hr=125, br=70, sole=122,
               a=("VB_TayTrai", (478, 340), (388, 540), (290, 562), 20), b=("VB_TayPhai", (690, 340), (786, 508), (752, 604), 60),
               p=("VB_ChanPhai", (650, 720), (711, 985), (750, 1240)), q=("VB_ChanTrai", (520, 720), (425, 985), (332, 1240)),
               shoes=("VB_GiayPhai", "VB_GiayTrai"), hair="VB_TocSau", racket=("VB_Vot", (282, 505), (153, 178))),
    "MC": dict(m=1, s=0.84, depth=-3.0, root=(500, 1345), hip=(500, 1250), torso=["MC_Ao"], head=(500, 1070), hc=(500, 910), hr=225, br=80, sole=48,
               a=("MC_TayTrai", (418, 1108), None, (308, 1220), 20), b=("MC_TayPhai", (582, 1108), None, (692, 1220), 20),
               p=("MC_ChanTrai", (452, 1255), None, (450, 1300)), q=("MC_ChanPhai", (548, 1255), None, (550, 1300)), shoes=(None, None), hair="MC_TocSau"),
}

# tư thế dùng chung (tay a: tay cầm vợt của Vợt Bạc)
POSE = {
    "guard": dict(lean=7, hd=0, rot=0, a=(55, -40), b=(35, -55), p=(112, 130), q=(60, 98)),
    "dash": dict(lean=34, hd=-6, rot=0, a=(150, 165), b=(165, 185), p=(125, 150), q=(42, 105)),
    "wind": dict(lean=-10, hd=0, rot=0, a=(150, 35), b=(25, -35), p=(108, 125), q=(62, 92)),
    "punch": dict(lean=20, hd=-8, rot=0, a=(2, -2), b=(125, 45), p=(122, 132), q=(52, 94)),
    "kick": dict(lean=-20, hd=6, rot=0, a=(60, -15), b=(150, 110), p=(98, 106), q=(-8, -4)),
    "flykick": dict(lean=-8, hd=6, rot=-22, a=(140, 110), b=(165, 190), p=(70, 165), q=(20, 22)),
    "air": dict(lean=8, hd=0, rot=0, a=(-25, -65), b=(195, 225), p=(100, 175), q=(35, 110)),
    "hit": dict(lean=-24, hd=-14, rot=-4, a=(50, 5), b=(15, -20), p=(98, 108), q=(58, 74)),
    "fall": dict(lean=-6, hd=-10, rot=-60, a=(-15, -30), b=(25, 0), p=(45, 70), q=(75, 40)),
    "ko": dict(lean=0, hd=0, rot=-90, a=(-150, -128), b=(150, 172), p=(91, 91), q=(84, 87)),
    "crouch": dict(lean=26, hd=-10, rot=0, a=(110, 60), b=(75, 40), p=(58, 158), q=(22, 128)),
    "cheer": dict(lean=-4, hd=-4, rot=0, a=(-58, -84), b=(-124, -94), p=(97, 96), q=(80, 84)),
    "raise": dict(lean=-5, hd=-6, rot=0, a=(-125, -95), b=(-55, -85), p=(110, 118), q=(66, 82)),
    "spread": dict(lean=0, hd=0, rot=0, a=(195, 225), b=(-15, -45), p=(108, 112), q=(70, 78)),
    "palm": dict(lean=5, hd=0, rot=0, a=(118, 95), b=(0, -6), p=(108, 114), q=(66, 88)),
    "scratch": dict(lean=0, hd=0, rot=0, a=(116, 20), b=(62, 89), p=(94, 94), q=(85, 84)),
    "snap": dict(lean=0, hd=0, rot=0, a=(116, 20), b=(-25, -72), p=(94, 94), q=(85, 84)),
    # riêng cho người cầm vợt (W = hướng cây vợt)
    "v_guard": dict(lean=9, hd=0, rot=0, a=(52, -15), b=(78, 12), W=-62, p=(116, 132), q=(56, 96)),
    "v_wind": dict(lean=-14, hd=-6, rot=0, a=(-128, -150), b=(-25, -55), W=-165, p=(112, 150), q=(60, 110)),
    "v_smash": dict(lean=26, hd=4, rot=0, a=(18, 12), b=(130, 100), W=42, p=(118, 140), q=(58, 100)),
    "v_low": dict(lean=12, hd=0, rot=0, a=(130, 118), b=(30, -20), W=165, p=(118, 134), q=(54, 98)),
    "v_swing": dict(lean=-4, hd=-4, rot=0, a=(-15, -38), b=(120, 70), W=-58, p=(108, 124), q=(62, 92)),
    "v_block": dict(lean=-8, hd=0, rot=0, a=(20, -50), b=(70, 0), W=-95, p=(112, 126), q=(58, 90)),
}


class Actor:
    def __init__(self, code):
        s = self.spec = SPEC[code]
        self.code, self.m, self.s = code, s["m"], s["s"]
        self.o = bpy.data.objects
        cx = lambda p: (self.m * (p[0] - s["hip"][0]), p[1] - s["hip"][1])  # noqa: E731
        self.limb = {}
        rest = dict(x=0, y=0, F=1, sc=1, sq=1, rot=0, lean=0, hd=0, bc=1, mieng=0, vis=1, spin=1.2, W=0)
        for n in "abpq":
            nm, j0, j1, j2 = s[n][:4]
            c0, c2 = cx(j0), cx(j2)
            c1 = cx(j1) if j1 else c2
            u0 = math.degrees(math.atan2(c1[1] - c0[1], c1[0] - c0[0]))
            l0 = math.degrees(math.atan2(c2[1] - c1[1], c2[0] - c1[0])) if j1 else u0
            self.limb[n] = dict(ob=nm, j=c0, l1=math.dist(c0, c1), l2=math.dist(c1, c2) if j1 else 0, u0=u0, l0=l0, two=bool(j1))
            rest[n + "U"], rest[n + "L"] = u0, l0
        if "racket" in s:
            g, h = cx(s["racket"][1]), cx(s["racket"][2])
            self.w0, self.wl = math.degrees(math.atan2(h[1] - g[1], h[0] - g[0])), math.dist(g, h)
            rest["W"] = self.w0
        self.headc = (cx(s["hc"])[0] - cx(s["head"])[0], cx(s["hc"])[1] - cx(s["head"])[1])
        self.headj = cx(s["head"])
        self.rest = rest
        self.tr = {k: Track(v) for k, v in rest.items()}
        self.osc_, self.jump_, self.run_, self.jit_, self.st = [], [], [], [], {}
        self.low0 = self.solve({**rest}, 0)["low"]

    # ---------------------------------------------------------------- viết kịch bản chuyển động
    def _ch(self, pose, ch):
        d = {}
        for src in (POSE[pose] if pose and pose != "stand" else {}, ch):
            for k, v in src.items():
                if k in self.limb:
                    v = v if isinstance(v, tuple) else (v, v)
                    d[k + "U"], d[k + "L"] = v
                elif k in self.tr:
                    d[k] = v
        if pose == "stand":
            d = {**{k: v for k, v in self.rest.items() if k[-1] in "UL" or k in ("lean", "hd", "rot", "W")}, **d}
        return d

    def set(self, t=0, pose=None, **ch):
        for k, v in self._ch(pose, ch).items():
            self.tr[k].set(t, v)
        return self

    def to(self, t0, t1, e="io", pose=None, **ch):
        for k, v in self._ch(pose, ch).items():
            if k in ("bc", "mieng", "F", "vis"):
                self.tr[k].set(t0, v)
            else:
                self.tr[k].to(t0, t1, v, e)
        return self

    def face(self, t, bc, mieng=0):
        self.tr["bc"].set(t, bc)
        self.tr["mieng"].set(t, mieng)
        return self

    def osc(self, ch, t0, t1, amp, period, phase=0.0):
        self.osc_.append((ch, t0, t1, amp, period, phase))
        return self

    def jump(self, t0, t1, h, squash=0.12):
        self.jump_.append((t0, t1, h))
        if squash:
            q = self.tr["sq"]
            q.to(t0 - 3, t0 - 1, 1 - squash, "o"), q.to(t0 - 1, t0 + 2, 1 + squash * 0.6, "o"), q.to(t0 + 4, t1 - 1, 1, "io")
            q.to(t1 - 1, t1 + 1, 1 - squash, "o"), q.to(t1 + 1, t1 + 6, 1, "b")
        return self

    def run(self, t0, t1, period=10, amp=48):
        self.run_.append((t0, t1, period, amp))
        return self

    def jitter(self, t0, t1, amp=10):
        self.jit_.append((t0, t1, amp))
        return self

    # ---------------------------------------------------------------- tính toán từng khung
    def value(self, f):
        v = {k: tr.at(f) for k, tr in self.tr.items()}
        for ch, t0, t1, amp, per, ph in self.osc_:
            if t0 <= f <= t1:
                v[ch] += amp * math.sin((f - t0) / per * 2 * math.pi + ph) * clamp(min(f - t0, t1 - f) / 4, 0, 1)
        for t0, t1, h in self.jump_:
            if t0 <= f <= t1:
                u = (f - t0) / (t1 - t0)
                v["y"] += 4 * h * u * (1 - u)
        for t0, t1, per, amp in self.run_:
            if t0 <= f <= t1:
                k = clamp(min(f - t0 + 1, t1 - f + 1) / 3, 0, 1)
                ph = (f - t0) / per * 2 * math.pi
                for leg, arm, s in (("p", "a", 1), ("q", "b", -1)):
                    U = 90 - amp * math.sin(ph) * s
                    L = U + 12 + amp * 1.3 * max(0, math.cos(ph) * s)
                    AU = 95 + amp * math.sin(ph) * s
                    goal = {leg + "U": U, leg + "L": L}
                    if self.limb[arm]["two"] and (arm != "a" or "racket" not in self.spec):
                        goal.update({arm + "U": AU, arm + "L": AU - 70})
                    for n, g in goal.items():
                        v[n] += (g - v[n]) * k
        for t0, t1, amp in self.jit_:
            if t0 <= f <= t1 and f == int(f):
                v["x"] += amp * (1 if int(f) % 2 else -1)
        v["y"] = max(0, v["y"])
        return v

    def solve(self, v, f):
        """Động học thuận: trả về vị trí các điểm (thế giới, pixel) và mức thấp nhất của thân."""
        sq = v["sq"]
        S = lambda p: rot((p[0] / sq, p[1] * sq), v["rot"])  # noqa: E731
        pts, low = {}, -1e9
        flat = clamp(1 - v["y"] / 80, 0, 1) if abs(v["rot"]) < 40 else 0
        for n, d in self.limb.items():
            j = rot(d["j"], v["lean"]) if n in "ab" else d["j"]
            U, L = v[n + "U"], v[n + "L"] if d["two"] else v[n + "U"]
            e = (j[0] + d["l1"] * math.cos(rad(U)), j[1] + d["l1"] * math.sin(rad(U)))
            w = (e[0] + d["l2"] * math.cos(rad(L)), e[1] + d["l2"] * math.sin(rad(L)))
            if n in "ab":
                h = self.spec[n][4]
                pts["h" + n] = S((w[0] + h * math.cos(rad(L)), w[1] + h * math.sin(rad(L))))
                if n == "a" and "racket" in self.spec:
                    pts["rk"] = S((w[0] + self.wl * math.cos(rad(v["W"])), w[1] + self.wl * math.sin(rad(v["W"]))))
            else:
                pts["f" + n] = a = S(w)
                fr = (1 - flat) * (v["rot"] + L - d["l0"]) if self.spec["shoes"][0] else v["rot"] + L - d["l0"]
                low = max(low, a[1] + self.spec["sole"] * abs(math.cos(rad(fr))) + self.spec["sole"] * 0.5 * abs(math.sin(rad(fr))))
        hj = rot(self.headj, v["lean"])
        ha = v["hd"] + 0.4 * v["lean"]
        hc = rot(self.headc, ha)
        pts["head"] = S((hj[0] + hc[0], hj[1] + hc[1]))
        pts["neck"] = S(hj)
        pts["chest"] = S(rot((0, self.headj[1] * 0.55), v["lean"]))
        pts["hip"] = (0, 0)
        low = max(low, pts["head"][1] + self.spec["hr"], self.spec["br"])
        return dict(low=low, pts=pts, flat=flat, ha=ha)

    def sample(self, frames):
        ang, vx, px = 0.0, 0.0, None
        blink_at = {"CC": 37, "VB": 61, "MC": 49}.get(self.code, sum(map(ord, self.code)) * 7 % 74)
        for f in frames:
            v = self.value(f)
            r = self.solve(v, f)
            s = self.s * v["sc"]
            w = self.world(v, r, s)
            ang += 2 * math.pi * v["spin"] / 24
            vx += ((v["x"] - (px if px is not None else v["x"])) - vx) * 0.35
            px = v["x"]
            blink = 1 if v["bc"] in (1, 4, 8) and (f + blink_at) % 74 < 3 else 0
            self.st[f] = dict(v=v, w=w, up=(r["low"] - self.low0) + v["y"] / s, flat=r["flat"], ha=r["ha"], s=s, ang=ang, vx=vx, blink=blink, f=f)

    def world(self, v, r, s):
        hipy = G - (self.spec["root"][1] - self.spec["hip"][1]) * s - (r["low"] - self.low0) * s - v["y"]
        return {k: (v["x"] + v["F"] * s * p[0], hipy + s * p[1]) for k, p in r["pts"].items()}

    def sub(self, f, part):
        """Vị trí ở thời điểm lẻ giữa hai khung, để vệt chuyển động cong mượt."""
        v = self.value(f)
        return self.world(v, self.solve(v, f), self.s * v["sc"])[part]

    def pos(self, f, part="chest", dx=0, dy=0):
        """Điểm trên người ở khung f, lệch (dx, dy) theo hướng thân."""
        q = self.st[f]
        v = q["v"]
        a = v["rot"] + (v["lean"] if part != "hip" else 0)
        d = rot((dx, dy), a)
        return q["w"][part][0] + v["F"] * q["s"] * d[0], q["w"][part][1] + q["s"] * d[1]

    # ---------------------------------------------------------------- ghi vào Blender
    def bake(self, frames):
        s, m, O = self.spec, self.m, self.o
        ch = {}

        def put(ob, path, idx, val, step=False):
            ch.setdefault((ob, path, idx, step), []).append(val)
        c = self.code
        base = {n: tuple(O[n].location) for n in (c + "_Goc", c + "_Hong")}
        for f in frames:
            q = self.st[f]
            v = q["v"]
            k = v["F"] * m * q["s"]
            put(c + "_Goc", "location", 0, (v["x"] - k * (s["hip"][0] - s["root"][0]) if v["vis"] > 0.5 else 99999) / PX)
            put(c + "_Goc", "scale", 0, k)
            put(c + "_Goc", "scale", 2, q["s"])
            put(c + "_Hong", "location", 2, base[c + "_Hong"][2] + q["up"] / PX)
            put(c + "_Hong", "rotation_euler", 1, rad(m * v["rot"]))
            put(c + "_Hong", "scale", 0, 1 / v["sq"])
            put(c + "_Hong", "scale", 2, v["sq"])
            put(c + "_BongDat", "scale", 0, clamp(1 - v["y"] / 1500, 0.25, 1) * (0.75 if self.code != "CC" else 0.9))
            br = 1 + 0.007 * math.sin(f / 9 + len(c))
            for t in s["torso"]:
                put(t, "rotation_euler", 1, rad(m * v["lean"]))
                put(t, "scale", 2, br)
            put(c + "_Dau", "rotation_euler", 1, rad(m * (v["hd"] - 0.6 * v["lean"])))
            put(c + "_Dau", '["bieu_cam"]', -1, int(v["bc"]), True)
            put(c + "_Dau", '["mieng"]', -1, int(v["mieng"]), True)
            put(c + "_Dau", '["nham"]', -1, 1 if v["bc"] == 11 else q["blink"], True)
            for n, d in self.limb.items():
                U, L = v[n + "U"], v[n + "L"] if d["two"] else v[n + "U"]
                put(d["ob"], "rotation_euler", 1, rad(m * (U - d["u0"] - (v["lean"] if n in "ab" else 0))))
                if d["two"]:
                    g = (L - d["l0"]) - (U - d["u0"])
                    put(d["ob"], '["gap"]', -1, m * ((g + 180) % 360 - 180))
                shoe = s["shoes"]["pq".index(n)] if n in "pq" else None
                if shoe:
                    put(shoe, "rotation_euler", 1, rad(-m * q["flat"] * (v["rot"] + L - d["l0"])))
            if "racket" in s:
                put(s["racket"][0], "rotation_euler", 1, rad(m * ((v["W"] - self.w0) - (v["aL"] - self.limb["a"]["l0"]))))
            if s["hair"]:
                put(s["hair"], "rotation_euler", 1, rad(clamp(q["vx"] * 0.35 * (1 if k > 0 else -1), -16, 16) + 1.8 * math.sin(f / 11)))
            if c == "MC":
                put("MC_Ahoge", "rotation_euler", 1, rad(clamp(-q["vx"] * 0.5, -25, 25) + 7 * math.sin(f / 5)))
            if c == "CC":
                cs = math.cos(q["ang"])
                put("CC_Canh", "scale", 0, math.copysign(max(0.2, abs(cs)), cs))
                put("CC_VetGio", "scale", 0, 1.0 if f % 4 < 2 else 1.07)
        O[c + "_Goc"].location.y = s["depth"]
        O[c + "_Goc"].location.z = -G / PX
        O[c + "_Goc"].scale.y = q["s"]
        write(ch, frames)


def write(ch, frames):
    """Ghi hàng loạt khóa: mỗi kênh một đường, bỏ qua kênh đứng yên."""
    n = len(frames)
    for (name, path, idx, step), vals in ch.items():
        ob = bpy.data.objects[name]
        const = max(vals) - min(vals) < 1e-6
        if path.startswith("["):
            ob[path[2:-2]] = vals[0]
        else:
            getattr(ob, path)[idx] = vals[0]
        if const:
            continue
        kw = {"frame": frames[0]}
        if idx >= 0:
            kw["index"] = idx
        ob.keyframe_insert(path, **kw)
        bag = ob.animation_data.action.layers[0].strips[0].channelbag(ob.animation_data.action_slot)
        fc = next(c for c in bag.fcurves if c.data_path == path and (idx < 0 or c.array_index == idx))
        fc.keyframe_points.add(n - 1)
        co = [0.0] * (2 * n)
        co[0::2], co[1::2] = frames, vals
        try:
            fc.keyframe_points.foreach_set("co", co)
        except RuntimeError as e:
            la = [(f, v) for f, v in zip(frames, vals) if not isinstance(v, float) and not isinstance(v, int) or not abs(v) < 1e30]
            raise RuntimeError(f"kênh hỏng {name} {path}[{idx}] {len(vals)}/{n} khung, {la[:4]}") from e
        fc.keyframe_points.foreach_set("interpolation", [0 if step else 1] * n)
        fc.update()
