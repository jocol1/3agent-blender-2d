"""TRẬN GIAO HỮU: Vợt Bạc - Chong Chóng - Mochi (60 giây, 24 hình/giây).

Dựng:   blender --background ../doi-ba-nguoi/doi-ba-nguoi.blend --python dung_tran.py -- dung
Render: blender --background tran-dau.blend --python dung_tran.py -- render <thư mục ảnh> <từ> <đến> [bước] [phần trăm cỡ ảnh]
"""
import json
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cong-cu"))
ARG = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
END = 1440

if ARG[0] == "render":
    out, f0, f1 = ARG[1], int(ARG[2]), int(ARG[3])
    step = int(ARG[4]) if len(ARG) > 4 else 1
    sc.render.resolution_percentage = int(ARG[5]) if len(ARG) > 5 else 100
    sc.render.image_settings.media_type = 'IMAGE'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.quality = 95
    os.makedirs(out, exist_ok=True)
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
    print("XONG", f0, f1)
    sys.exit(0)

from chieu_thuc import (CAM, FX, HONG, VANG, XANH, burst, card, darkness, dizzy, dust, ell, explosion, flash, flicker, iris, pink_streak,  # noqa: E402
                        prop_blur, ring, shuttle, speed_lines, star_pts, stuck_stars, supernova_ball, supernova_dome, swoosh, vector_field, vector_step)
from dien_vien import G, Actor, Track, write  # noqa: E402
from ve_gp import INK, K, PX, Part, _lin, ellipse, smooth, tube  # noqa: E402

sc.render.fps, sc.frame_start, sc.frame_end = 24, 1, END
CC, VB, MC = Actor("CC"), Actor("VB"), Actor("MC")
CAST = (CC, VB, MC)
SFX, TEXT = [], []


def snd(f, name, gain=1.0, pan=0.0):
    SFX.append([f, name, gain, pan])


def skill(f0, f1, who, name, color):
    TEXT.append(dict(kind="chieu", f0=f0, f1=f1, who=who, text=name, color=color))


def word(f, text, x, y, color, size=150, ang=-8, dur=16):
    TEXT.append(dict(kind="tieng", f0=f, f1=f + dur, text=text, x=x, y=y, color=color, size=size, ang=ang))


# ==================================================================== máy quay
class Cam:
    def __init__(self):
        self.x, self.y, self.w, self.sh = Track(0), Track(700), Track(3000), []

    def _y(self, w, foot, cy):
        return cy if cy is not None else G + foot * w * 0.5625 - w * 0.28125

    def cut(self, t, x, w, foot=0.09, cy=None):
        self.x.set(t, x), self.y.set(t, self._y(w, foot, cy)), self.w.set(t, w)

    def to(self, t0, t1, x, w, foot=0.09, cy=None, e="io"):
        self.x.to(t0, t1, x, e), self.y.to(t0, t1, self._y(w, foot, cy), e), self.w.to(t0, t1, w, e)

    def shake(self, t, amp, dur=10):
        self.sh.append((t, amp, dur))

    def at(self, f):
        x, y, w = self.x.at(f), self.y.at(f), self.w.at(f)
        for t, amp, dur in self.sh:
            if t <= f <= t + dur:
                k = amp * w / 3000 * (1 - (f - t) / dur)
                x += k * math.sin(f * 2.9 + t)
                y += k * math.cos(f * 3.7 + t)
        return x, y, w, w * 0.5625


cam = Cam()
rect = cam.at
col = bpy.data.collections.new("Hieu ung")
sc.collection.children.link(col)
fx = FX(col)


def P(a, part="chest", dx=0, dy=0):
    return lambda f: a.pos(f, part, dx, dy)


def curve(pts, t0, t1, ease=lambda u: u):
    """Đường bay mượt qua các điểm, đi hết trong [t0, t1]."""
    s = smooth(pts, False, 24)
    acc = [0]
    for a, b in zip(s, s[1:]):
        acc.append(acc[-1] + math.dist(a, b))

    def at(f):
        d = ease(max(0, min(1, (f - t0) / (t1 - t0)))) * acc[-1]
        i = next((i for i in range(1, len(acc)) if acc[i] >= d), len(acc) - 1)
        z = (d - acc[i - 1]) / max(1e-6, acc[i] - acc[i - 1])
        return s[i - 1][0] + (s[i][0] - s[i - 1][0]) * z, s[i - 1][1] + (s[i][1] - s[i - 1][1]) * z
    return at


late = []                       # hiệu ứng cần vị trí diễn viên: đăng ký sau khi tính xong chuyển động

# ==================================================================== CẢNH 1 (0-4 s): ra sân
CC.set(0, "stand", x=-740, F=1)
VB.set(0, "stand", x=760, F=-1)
MC.set(0, "stand", x=20, F=1)
cam.cut(0, 0, 3500, 0.12)
cam.to(1, 94, 0, 2850, 0.1)
CC.to(14, 24, "io", "scratch").osc("aL", 24, 96, 13, 9).face(20, 1)
VB.osc("W", 10, 96, 5, 30).osc("hd", 10, 96, 2, 44)
MC.to(22, 30, "b", b=(-55, 0)).osc("bU", 30, 66, 22, 11).to(66, 74, b=(45, 0)).face(26, 2).face(70, 1)
MC.jump(76, 88, 90)
snd(2, "gio", 0.5), snd(76, "nhun", 0.5)
TEXT.append(dict(kind="tua", f0=10, f1=90, text="TRẬN GIAO HỮU"))

# ==================================================================== CẢNH 2 (4-7 s): giới thiệu từng người
for t, a, hx, hy, w, c, who, sub, cl in ((97, VB, 745, 170, 900, ("#c4500a", "#ff8a1e", "#ffb14a"), "VỢT BẠC", "hệ Không gian", "ffb14a"),
                                        (121, CC, -640, 470, 1250, ("#0c3f9c", "#1f78e0", "#4aa8ff"), "CHONG CHÓNG", "hệ Vector", "6fd0ff"),
                                        (145, MC, 20, 985, 900, ("#b81e62", "#f2559b", "#ff8fc0"), "MOCHI", "hệ Pink Star", "ff9fcb")):
    cam.cut(t, hx + 60, w, cy=hy + 30)
    cam.to(t, t + 23, hx, w * 0.9, cy=hy, e="o")
    card(fx, t, t + 23, rect, *c)
    TEXT.append(dict(kind="ten", f0=t + 2, f1=t + 23, text=who, sub=sub, color=cl))
    snd(t, "vut", 0.8), snd(t + 2, "trong", 0.8)
VB.face(97, 1).to(97, 106, "o", hd=-6)
CC.face(121, 8).jitter(128, 142, 5)
MC.face(145, 1).face(154, 2).to(145, 152, "b", hd=8).to(158, 166, hd=0)
for a in CAST:
    a.face(169, 1)

# ==================================================================== CẢNH 3-4 (7-11 s): Smash và Bẻ Hướng
cam.cut(169, 420, 2850, 0.08)
VB.to(169, 176, "o", "v_guard").face(172, 6)
CC.to(169, 178, "io", "guard").to(100, 101, hd=0)
VB.to(178, 184, "o", "crouch", W=-62)
VB.jump(186, 212, 520).to(185, 191, "o", "v_wind", p=(120, 175), q=(70, 150)).to(193, 196, "o", "v_smash", p=(105, 160), q=(60, 120))
VB.to(208, 216, "io", "v_guard")
cam.to(180, 191, 440, 3300, cy=480)
snd(186, "nhay", 0.7), snd(193, "vut", 1), snd(195, "dap", 1), snd(212, "roi", 0.6)
burst_at = [(195, VB, "rk", 170, CAM)]
skill(191, 222, "VỢT BẠC", "SMASH", "ffb14a")
cam.shake(195, 40, 8)
CC.face(197, 7).to(204, 208, "o", "palm", spin=6).face(207, 6)
CC.to(222, 230, "io", "scratch").osc("aL", 230, 262, 14, 8).face(222, 1)
cam.to(196, 208, -560, 2600, 0.1)
cam.to(210, 232, -1000, 3300, 0.1)


def smash1():
    p0 = VB.st[195]["w"]["rk"]
    shuttle(fx, 195, 233, (lambda a, b: lambda f: a(f) if f < 209 else b(f))(
        curve([p0, (150, 450), (-330, 760)], 195, 209), curve([(-330, 760), (-420, 330), (-740, -90), (-1200, 140), (-1560, 760), (-1700, 1300)], 209, 233)), 1.2)


late.append(smash1)
vector_field(fx, 206, 228, P(CC, "hip", 60, -200), 430, 150)
snd(208, "vector", 1), snd(233, "no", 0.9)
skill(209, 244, "CHONG CHÓNG", "BẺ HƯỚNG", "6fd0ff")
explosion(fx, 233, -1720, 1280, 430, CAM, 26)
cam.shake(233, 60, 14)

# ==================================================================== CẢNH 5 (10.5-15 s): sáu quả cầu, Đảo Chiều
cam.cut(250, 740, 1000, cy=230)
cam.to(250, 268, 740, 860, cy=190)
VB.face(250, 7).face(259, 6).jitter(259, 266, 5)
snd(250, "ngac", 0.8)
cam.cut(269, 420, 2850, 0.08)
VB.to(269, 276, "io", "v_low").to(279, 282, "o", "v_swing").to(292, 302, "io", "v_guard")
snd(279, "vut", 1), snd(281, "dap", 0.9)
burst_at.append((281, VB, "rk", 150, CAM))
skill(279, 318, "VỢT BẠC", "MULTI SHUTTLE", "ffb14a")
cam.to(284, 300, -640, 2900, cy=560)
CC.to(286, 296, spin=9).face(290, 7).face(300, 11).osc("aL", 286, 340, 14, 8)
vector_field(fx, 298, 352, P(CC, "hip", 60, -200), 470, 160)
snd(300, "vector", 1)


def orb(i, f):
    a = (f - 298) * 0.19 + math.tau * i / 6
    k = 0.25 + 0.75 * min(1, (f - 296) / 8)
    return -690 + 760 * math.cos(a) * k, 640 + (250 * math.sin(a) + 210 * math.sin(math.tau * i / 6 + 1)) * k


def multi():
    p0 = VB.st[281]["w"]["rk"]
    for i in range(6):
        launch = curve([p0, (260 - 40 * i, 60 + 210 * i), orb(i, 300)], 281, 300)
        tgt = (760, 420 + 130 * i)
        if i == 5:                                                      # quả làm điểm dịch chuyển, dừng giữa không trung
            back = curve([orb(i, 350), (-1150, 420), (-1180, 330)], 350, 364, lambda u: 1 - (1 - u) ** 3)
            end = 378
        else:
            back = curve([orb(i, 350), (orb(i, 350)[0] * 0.3, 100 + 180 * i), tgt], 350, 361 + i % 3, lambda u: u ** 1.7)
            end = 361 + i % 3
        path = (lambda i, L, B: lambda f: L(f) if f < 300 else orb(i, f) if f < 350 else B(f))(i, launch, back)
        shuttle(fx, 281, end, path, 0.95, side=(lambda i: lambda f: not (300 <= f < 350) or math.sin((f - 298) * 0.19 + math.tau * i / 6) > 0)(i))


late.append(multi)
CC.to(338, 344, "o", "snap").to(349, 351, "o", b=(-5, -20)).to(362, 372, "io", "scratch", spin=1.5).face(344, 1).face(351, 2)
snd(350, "bung", 1), snd(351, "vector", 0.9)
burst(fx, 350, -400, 520, 110, XANH, 5)
skill(350, 384, "CHONG CHÓNG", "ĐẢO CHIỀU", "6fd0ff")
cam.to(351, 360, 380, 3000, 0.08, e="io")
VB.face(352, 7)

# ==================================================================== CẢNH 6 (15-18 s): Flicker
VB.to(360, 361, vis=0)
flicker(fx, 360, 760, 760)
snd(360, "dich", 1)
for i, (dx, dy) in enumerate(((-90, 900), (110, 640), (20, 1180))):
    explosion(fx, 362 + i * 2, 760 + dx, dy, 330, CAM, 24, seed=i + 2)
    snd(362 + i * 2, "no", 0.7, 0.3)
cam.shake(362, 70, 14)
cam.cut(374, -760, 3300, cy=520)
CC.face(374, 2).osc("aL", 366, 384, 14, 8)
VB.set(378, "v_wind", x=-1130, y=420, F=1, vis=1, p=(120, 175), q=(70, 150)).face(378, 2)
flicker(fx, 376, -1130, 560, True)
snd(377, "dich", 1)
skill(378, 412, "VỢT BẠC", "FLICKER", "ffb14a")
CC.face(382, 7).to(382, 385, "o", hd=-14)
VB.to(385, 388, "o", "v_smash", p=(105, 160), q=(60, 120)).to(385, 388, "o", x=-1060)
VB.to(396, 406, "i", y=0).to(396, 406, "l", x=-1150).to(404, 414, "b", "v_guard").to(414, 424, "io", "stand").face(406, 1)
HIT1 = 388
burst(fx, HIT1, -690, 640, 330, CAM, 9)
ring(fx, HIT1, -690, 640, 700, CAM, 12)
word(HIT1, "BỐP!", -430, 330, "ffd23e", 210)
snd(HIT1, "dam", 1.2)
cam.shake(HIT1, 110, 16)
speed_lines(fx, HIT1, HIT1 + 5, rect, lambda f: (-690, 640))
CC.face(HIT1, 9).to(HIT1, HIT1 + 1, "l", "hit").jitter(HIT1, HIT1 + 6, 14)
CC.to(394, 424, "o", x=620, y=1050, spin=1).to(394, 398, "o", "fall").to(398, 424, "l", rot=-400)
snd(394, "bay", 1)
cam.to(394, 420, 200, 3900, cy=120, e="o")

# ==================================================================== CẢNH 7 (17.5-22.5 s): Không Bộ rồi hỗn chiến
CC.set(425, rot=-40).to(425, 430, "o", "air", spin=7).face(426, 6)
steps = [(430, 620, 1050), (439, 1180, 1330), (448, 330, 1560), (457, -120, 1180)]
for (t, x, y), nx in zip(steps, steps[1:] + [None]):
    vector_step(fx, t, x, G - y + 20, -12)
    snd(t, "buoc", 0.9)
    if nx:
        CC.to(t, nx[0], "o", x=nx[1], y=nx[2], F=1 if nx[1] > x else -1)
        CC.to(t, t + 3, "o", p=(60, 130), q=(110, 175)).to(t + 4, t + 8, "io", "air")
skill(428, 462, "CHONG CHÓNG", "KHÔNG BỘ", "6fd0ff")
cam.to(424, 446, 200, 4300, cy=-160)
cam.to(448, 464, -640, 3500, cy=400)
VB.face(430, 7).to(440, 450, "io", "v_guard").face(452, 6)
CC.to(457, 460, "o", "flykick", F=-1).to(457, 466, "i", x=-790, y=330, spin=9)
HIT2 = 466
CC.set(457, F=-1)
burst(fx, HIT2, -1090, 760, 320, XANH, 9)
ring(fx, HIT2, -1090, 760, 700, XANH, 12)
word(HIT2, "BỤP!", 60, 0, "7fe0ff", 210, 7)
snd(HIT2, "dam", 1.2)
cam.shake(HIT2, 110, 16)
speed_lines(fx, HIT2, HIT2 + 5, rect, lambda f: (-1090, 760))
VB.face(HIT2, 9).to(HIT2, HIT2 + 1, "l", "hit", W=-120).jitter(HIT2, HIT2 + 5, 14)
VB.to(472, 492, "o", x=-1780).to(486, 496, "io", "v_guard").face(488, 6)
CC.to(472, 490, "l", x=-480).to(472, 478, "o", y=560).to(478, 490, "i", y=0).to(472, 488, "l", rot=338).set(490, rot=0)
CC.to(488, 496, "b", "guard", spin=5)
for t, x in ((474, -1300), (480, -1550), (486, -1700)):
    dust(fx, t, x, n=5, dirn=1)
dust(fx, 490, -480)
snd(474, "truot", 0.7), snd(490, "roi", 0.6)

cam.cut(497, -1040, 2900, 0.1)
VB.face(497, 6).run(498, 507).to(498, 508, "i", x=-1450)
CC.face(497, 6).run(498, 507).to(498, 508, "i", x=-740)
dust(fx, 499, -1780, dirn=-1), dust(fx, 499, -330, dirn=1)
mid = -1095
clash = [(511, "v_wind", "v_smash", "guard", "crouch"), (519, "v_low", "v_block", "wind", "punch"), (527, "v_low", "v_swing", "wind", "kick"),
         (534, "v_wind", "v_smash", "wind", "punch"), (541, "v_low", "v_swing", "wind", "kick")]
for i, (t, v0, v1, c0, c1) in enumerate(clash):
    VB.to(t - 5, t - 2, "io", v0).to(t - 2, t, "o", v1)
    CC.to(t - 5, t - 2, "io", c0).to(t - 2, t, "o", c1)
    VB.to(t, t + 2, "o", x=-1450 + (-1) ** i * 30)
    CC.to(t, t + 2, "o", x=-740 + (-1) ** i * 30)
    y = (420, 760, 560, 500, 640)[i]
    burst(fx, t, mid + 40 * (-1) ** i, y, 200 + 25 * i, (CAM, XANH, VANG, CAM, XANH)[i], 6)
    snd(t, "dam" if i % 2 else "dap", 0.9 + 0.05 * i)
    cam.shake(t, 45 + 8 * i, 6)
ring(fx, 541, mid, 640, 1100, VANG, 14, w=46)
word(541, "RẦM!", -250, 200, "ffd23e", 230, -6)
snd(541, "no", 0.8)
flash(fx, 541, 4, rect)
cam.to(541, 548, -1040, 3200, 0.1, e="o")
VB.to(546, 562, "o", x=-1830, pose="v_guard")
CC.to(546, 562, "o", x=-600, pose="guard")
for k in range(3):
    dust(fx, 547 + 4 * k, -1500 - 110 * k, n=4, dirn=1), dust(fx, 547 + 4 * k, -640 + 80 * k, n=4, dirn=-1)
snd(547, "truot", 0.8)
# Mochi đứng xem suốt trận
MC.osc("hd", 200, 540, 5, 40)
for t in (232, 300, 366, 392, 470):
    MC.jump(t, t + 11, 70)
MC.face(232, 2).face(262, 1).face(388, 2).face(420, 1)

# ==================================================================== CẢNH 8 (23.5-28 s): cầu lạc rơi trúng Mochi
stray = curve([(mid, 560), (-700, -900), (-200, -1000), (20, 800)], 541, 590)
shuttle(fx, 541, 589, stray, 0.9)
cam.cut(566, 330, 1380, 0.13)
MC.face(566, 2).to(566, 570, "b", a=(215, 0), b=(-35, 0)).osc("aU", 566, 588, 14, 8).osc("bU", 566, 588, 14, 8)
MC.jump(570, 580, 60)
snd(578, "huyt", 0.7)
MC.to(588, 590, "o", sq=0.72, a=(150, 0), b=(30, 0)).to(590, 600, "b", sq=1).face(590, 9)
burst(fx, 590, 20, 760, 130, VANG, 6)
word(590, "CỐC!", 330, 640, "ffffff", 120, 10, 18)
snd(590, "coc", 1.1)
cam.shake(590, 30, 6)
shuttle(fx, 590, 606, curve([(20, 780), (260, 420), (520, 900), (620, 1340)], 590, 606), 0.8)
MC.face(602, 1).to(596, 604, "io", "stand")
cam.cut(612, -1230, 2700, 0.08)
for a in (VB, CC):
    a.face(566, 8).to(606, 612, "o", "stand")
CC.set(608, F=1).jitter(612, 646, 5)
VB.jitter(618, 646, 4)
CC.to(612, 620, "o", hd=6, spin=0.4)
snd(614, "de", 0.9)
late.append(lambda: [fx.add(614, 646, (lambda a, s: lambda p, u, f: [
    p.shape(tear(a.pos(f, "head", s * 130 + dx, dy - 60 + ((f * 5 + 40 * i) % 120)), 24), "#8fd3ff", 6) for i, (dx, dy) in enumerate(((0, -40), (60, 20)))])(a, 1)) for a in (VB, CC)])


def tear(c, r):
    from ve_gp import Path
    return Path((c[0] + dx * r, c[1] + dy * r) for dx, dy in ((0, -1.9), (0.5, -0.9), (0.85, -0.1), (0.7, 0.7), (0, 1.05), (-0.7, 0.7), (-0.85, -0.1), (-0.5, -0.9)))


cam.cut(647, 20, 900, cy=960)
cam.to(647, 672, 20, 560, cy=960, e="l")
darkness(fx, 650, 758, rect, "#3a0a34", 0.8, 14)
snd(650, "tram", 1)
MC.face(647, 1).face(662, 2)


def aura(p, u, f):
    x, y = MC.st[f]["w"]["head"]
    p.glow(x, y + 60, 620 + 40 * math.sin(f), HONG[0], 1.0 * min(1, u * 2))
    for i in range(9):
        a = i * 0.7 + 0.2
        z = (f * 14 + i * 90) % 700
        p.fill(star_pts(x + 420 * math.cos(a * 2.1), y + 420 - z, 26 * (1 - z / 760), f * 0.1 + i), HONG[1])


fx.add(652, 672, aura, "bk")

# ==================================================================== CẢNH 9 (28-31.5 s): Pink Rush
cam.cut(673, -900, 3700, 0.1)
cam.to(673, 750, -1080, 3300, 0.1)
skill(674, 716, "MOCHI", "PINK RUSH", "ff9fcb")
VB.to(673, 676, "o", "v_block").face(673, 7)
CC.to(673, 676, "o", "guard").face(673, 7)
hits = [(680, VB), (686, CC), (692, VB), (698, CC), (703, VB), (708, CC), (713, VB), (718, CC)]
prev = 674
for i, (t, a) in enumerate(hits):
    vx, sx = (-1830, 1) if a is VB else (-600, -1)
    side = sx * (1 if i % 4 < 2 else -1)
    h = (330, 120, 560, 380, 60, 520, 640, 200)[i]
    MC.to(prev, t, "io", x=vx + side * 330, y=h)
    MC.set(t - 2, F=-side).to(t - 2, t, "o", b=(-4, 0), a=(150, 0), lean=14).to(t + 1, t + 3, b=(60, 0), lean=0)
    MC.set(t, F=-side)
    a.face(t, 9).to(t, t + 1, "l", "hit", rot=-9 * (1 if side > 0 else -1) * sx, lean=(-24 if side > 0 else 22) * 1).jitter(t, t + 4, 16)
    a.to(t + 4, t + 9, "io", rot=0, lean=-6)
    burst(fx, t, vx + side * 90, G - h - 330, 190, HONG, 6)
    snd(t, "sao", 0.9, -0.5 if a is VB else 0.5), snd(t, "dam", 0.6)
    cam.shake(t, 40, 5)
    prev = t + 1
skill(724, 758, "MOCHI", "STAR PUNCH", "ff9fcb")
for t, a, vx, d in ((729, VB, -1830, -1), (741, CC, -600, 1)):
    MC.to(prev, t - 3, "io", x=vx - d * 420, y=0).set(t - 5, F=d)
    MC.to(t - 5, t - 3, "o", lean=-14, b=(150, 0), a=(20, 0), sq=0.9).to(t - 2, t, "o", lean=22, b=(-8, 0), a=(160, 0), sq=1.05, x=vx - d * 300)
    a.face(t, 9).to(t, t + 1, "l", "hit").jitter(t, t + 5, 20).to(t + 5, t + 16, "o", x=vx + d * 260)
    burst(fx, t, vx - d * 80, 1000, 330, HONG, 9)
    ring(fx, t, vx - d * 80, 1000, 720, HONG, 12)
    snd(t, "dam", 1.3), snd(t, "sao", 1)
    cam.shake(t, 90, 10)
    speed_lines(fx, t, t + 3, rect, (lambda q: lambda f: (q, 1000))(vx - d * 80))
    for k in range(2):
        dust(fx, t + 6 + 4 * k, vx + d * (60 + 90 * k), n=5, dirn=-d)
    prev = t + 5
late.append(lambda: [pink_streak(fx, 674, 727, MC), pink_streak(fx, 730, 741, MC)])
BOOM = 814
stuck_stars(fx, [680, 692, 703, 713, 729, 730, 731], BOOM, VB, 3, BOOM)
stuck_stars(fx, [686, 698, 708, 718, 741, 742, 743], BOOM, CC, 5, BOOM)

# ==================================================================== CẢNH 10 (31.5-36 s): Detonate
MC.to(747, 757, "io", x=-1130, lean=0, sq=1, a=(135, 0), b=(45, 0)).run(747, 756, 7, 26).set(757, F=1).face(747, 1)
cam.cut(760, -1130, 3300, 0.1)
cam.to(760, 786, -1130, 2900, 0.1)
VB.face(748, 10).to(752, 764, "io", "guard", lean=20, a=(100, 110), b=(80, 95), W=120).osc("lean", 764, 812, 5, 22)
CC.face(748, 10).to(752, 764, "io", "guard", lean=20, a=(100, 110), b=(80, 95), spin=0.6).osc("lean", 764, 812, 5, 26)
MC.to(776, 784, "b", b=(-62, 0), hd=6).face(778, 1)
cam.cut(788, -1070, 1150, cy=1010)
cam.to(788, 804, -1060, 960, cy=1000, e="l")
darkness(fx, 788, 812, rect, "#3a0a34", 0.85, 4)
skill(788, 824, "MOCHI", "DETONATE", "ff9fcb")
SNAP = 800
MC.to(SNAP - 3, SNAP, "o", b=(-46, 0)).to(SNAP, SNAP + 3, "b", b=(-66, 0)).face(SNAP, 2)
late.append(lambda: burst(fx, SNAP, *MC.st[SNAP]["w"]["hb"], 95, HONG, 7))
word(SNAP, "TÁCH!", -860, 860, "ffffff", 130, 9, 9)
snd(SNAP, "bung", 1.3)
cam.cut(808, -1130, 4100, 0.12)
for t, a, x in ((BOOM, VB, -2090), (BOOM + 5, CC, -340)):
    explosion(fx, t, x, 900, 640, HONG, 36, stars=True, seed=t)
    snd(t, "no", 1.3, -0.5 if a is VB else 0.5), snd(t, "sao", 1)
    cam.shake(t, 130, 20)
flash(fx, BOOM, 6, rect, "#ffe3f0")
word(BOOM + 1, "BÙM!", -1130, 330, "ff9fcb", 260, -6, 22)
VB.face(BOOM, 9).to(BOOM + 1, BOOM + 5, "o", "fall", W=-150).to(BOOM + 1, 840, "o", y=1500, x=-1900).to(BOOM + 1, 872, "l", rot=-450).to(840, 872, "i", y=0, x=-2130)
CC.face(BOOM + 5, 9).to(BOOM + 6, BOOM + 10, "o", "fall").to(BOOM + 6, 846, "o", y=1650, x=-360).to(BOOM + 6, 880, "l", rot=-450).to(846, 880, "i", y=0, x=-300)
MC.to(804, 812, "io", "stand").jump(824, 836, 80)
snd(842, "huyt", 0.8)
cam.to(840, 866, -1180, 4000, 0.1)

# ==================================================================== CẢNH 11 (36-41 s): rơi xuống, bắt tay nhau
for t, a in ((872, VB), (880, CC)):
    a.set(t, "ko").jump(t + 1, t + 8, 70, 0).face(t, 10)
    snd(t, "roi", 1.2)
    cam.shake(t, 70, 9)
late.append(lambda: [dust(fx, 872, -2130, n=12, spread=620), dust(fx, 880, -300, n=12, spread=520)])
dizzy(fx, 876, 896, P(VB, "head", 0, -190), 150)
dizzy(fx, 884, 899, P(CC, "head", 0, -190), 190)
VB.face(897, 6).set(872, F=1).to(896, 904, "io", "crouch", rot=0, W=-60).to(905, 911, "o", "v_guard").to(904, 912, "io", x=-1850)
CC.face(900, 6).set(880, F=-1).to(899, 906, "io", "crouch", rot=0).to(906, 912, "o", "guard").to(905, 912, "io", x=-330)
MC.face(860, 2).to(884, 890, "b", b=(-55, 0)).osc("bU", 890, 912, 20, 10).to(913, 918, b=(45, 0))
for t, a, w, c, m in ((914, VB, 780, ("#c4500a", "#ff8a1e", "#ffb14a"), 6), (926, CC, 1150, ("#0c3f9c", "#1f78e0", "#4aa8ff"), 6)):
    late.append((lambda t, a, w: lambda: (cam.cut(t, a.st[t + 6]["w"]["head"][0], w, cy=a.st[t + 6]["w"]["head"][1] + 20)))(t, a, w))
    card(fx, t, t + 11, rect, *c)
    a.face(t, m).face(t + 5, 2).to(t + 4, t + 7, "o", hd=9).to(t + 7, t + 10, "io", hd=0)
    snd(t, "vut", 0.9)
late.append(lambda: (cam.cut(938, -1130, 3600, 0.1), cam.to(938, 984, -1130, 3400, 0.1), cam.to(984, 994, -1080, 4900, 0.06), cam.to(1040, 1062, -1130, 4000, 0.08), cam2()))
VB.face(938, 6).to(938, 944, "io", "v_low").to(946, 949, "o", "v_swing").to(956, 962, "io", "v_guard")
CC.face(938, 6).to(938, 946, "b", "spread", spin=9).to(980, 990, "io", x=30)
burst_at.append((948, VB, "rk", 160, CAM))
snd(948, "dap", 1), snd(952, "vector", 1.1)
darkness(fx, 944, 1072, rect, "#101a44", 0.72, 10)
skill(944, 984, "CHONG CHÓNG + VỢT BẠC", "QUỸ ĐẠO CONG", "9fe0ff")
vector_field(fx, 950, 1060, lambda f: (-1130, 900), 900, 230, 4)


def orb2(i, f):
    a = -(f - 950) * 0.2 + math.tau * i / 6
    k = min(1, (f - 946) / 14)
    return -1130 + 880 * math.cos(a) * k, 850 + (260 * math.sin(a) + 260 * math.sin(math.tau * i / 6)) * k


def combo():
    p0 = VB.st[948]["w"]["rk"]
    for i in range(6):
        L = curve([p0, (-1300, 100 + 150 * i), orb2(i, 962)], 948, 962)
        shuttle(fx, 948, 1062, (lambda i, L: lambda f: L(f) if f < 962 else orb2(i, f))(i, L), 0.9,
                side=(lambda i: lambda f: f < 962 or math.sin(-(f - 950) * 0.2 + math.tau * i / 6) > 0)(i))


late.append(combo)

# ==================================================================== CẢNH 12 (41-46 s): Phantom Rally
skill(990, 1040, "VỢT BẠC", "PHANTOM RALLY", "ffb14a")
VB.to(986, 987, vis=0)
flicker(fx, 986, -1850, 760)
snd(986, "dich", 1)
RALLY = [(1000, -1690, 0, 1), (1012, -560, 0, -1), (1024, -1560, 420, 1), (1036, -700, 420, -1), (1047, -1690, 0, 1)]
GHOST = [(-1690, 0, 1), (-1560, 520, 1), (-1330, 1000, 1), (-930, 1000, -1), (-700, 520, -1), (-570, 0, -1)]
VB.set(992, "v_wind", x=-1690, y=0, F=1, vis=1).face(992, 6)
for i in range(6):
    flicker(fx, 990 + i % 3, GHOST[i][0], G - GHOST[i][1] - 560, True)
snd(991, "dich", 1.2)
for k, (t, *_r) in enumerate(RALLY):
    VB.to(t - 7, t - 3, "io", "v_wind").to(t - 2, t, "o", "v_smash")
    burst(fx, t, -1130 + 60 * (-1) ** k, 960, 230 + 20 * k, CAM, 6)
    snd(t, "dap", 1), snd(t, "dam", 0.7)
    cam.shake(t, 55, 7)
    MC.to(t, t + 2, "o", x=-1130 + 70 * (-1) ** k, sq=0.84, hd=12 * (-1) ** k).to(t + 2, t + 7, "b", sq=1, hd=0)
    MC.face(t, 1)
VB.to(1052, 1053, vis=0)
for i in range(6):
    flicker(fx, 1052, GHOST[i][0], G - GHOST[i][1] - 560)
snd(1052, "dich", 1)
VB.set(1055, "v_wind", x=-1330, y=1150, F=1, vis=1, p=(120, 175), q=(70, 150)).to(1061, 1064, "o", "v_smash", p=(105, 160), q=(60, 120)).to(1061, 1064, "i", y=560)
flicker(fx, 1055, -1330, 100, True)
FIN = 1064
explosion(fx, FIN, -1130, 1000, 900, CAM, 52, seed=8)
explosion(fx, FIN + 5, -1000, 1150, 620, CAM, 56, seed=9)
flash(fx, FIN, 6, rect, "#fff1b0")
word(FIN + 1, "ẦM!", -1130, 260, "ffb52e", 280, -5, 22)
snd(FIN, "no", 1.5)
cam.shake(FIN, 150, 24)
VB.to(1068, 1082, "o", x=-1880).to(1068, 1082, "io", y=0).to(1078, 1088, "b", "cheer", W=-75).face(1080, 2).set(1080, F=1)
CC.to(1066, 1076, "io", "guard", spin=2).to(1080, 1088, "b", "cheer", a=(165, 215), b=(10, -45)).to(1066, 1078, "io", x=-330).face(1080, 2)
VB.jump(1092, 1102, 110), CC.jump(1090, 1100, 130)
snd(1086, "mung", 0.9)
MC.to(1060, 1066, x=-1130)

# ==================================================================== CẢNH 13 (46.5-54 s): Supernova
def cam2():
    cam.cut(1086, -1130, 3300, 0.1)
    cam.to(1112, 1150, -1130, 4300, cy=250)
    cam.to(1150, 1184, -1130, 4700, cy=60)
    for t, a, w in ((1186, CC, 1250), (1198, VB, 800)):
        h = a.st[t + 4]["w"]["head"]
        cam.cut(t, h[0], w, cy=h[1] + 20)
        cam.to(t, t + 11, h[0], w * 0.88, cy=h[1] + 20, e="l")
    cam.cut(1210, -1130, 4700, cy=60)
    cam.cut(1234, -1130, 9500, 0.2)
    cam.to(1234, 1292, -1130, 11500, 0.2, e="o")


for t in (1104, 1110):
    dust(fx, t, -1130, 1200, n=9, spread=520, size=170, dur=22, color="#8a7a72")
MC.face(1086, 1).jump(1112, 1122, 60)
VB.face(1114, 7).to(1114, 1120, "o", "v_block")
CC.face(1114, 7).to(1114, 1120, "o", "guard", spin=1)
snd(1114, "ngac", 1)
MC.to(1124, 1132, "b", a=(232, 0), b=(-52, 0)).face(1126, 2)
darkness(fx, 1124, 1233, rect, "#2a0830", 0.84, 14)
skill(1130, 1184, "MOCHI", "SUPERNOVA", "ff9fcb")
snd(1128, "tich", 1.2)
BX, BY = Track(-1130), Track(-330)
BX.to(1214, 1230, -1130, "l"), BY.to(1206, 1214, -520, "io"), BY.to(1216, 1230, 1050, "i")
ballR = Track(20)
ballR.to(1128, 1206, 560, "io")
late.append(lambda: supernova_ball(fx, 1128, 1232, lambda f: (BX.at(f), BY.at(f)), lambda f: ballR.at(f) * (1 + 0.05 * math.sin(f * 1.3)),
                                   [(-1880, 900), (-520, 900), (-1130, 1300), (-2600, 1300), (300, 1300)]))
for t in range(1140, 1232, 12):
    cam.shake(t, 14 + (t - 1140) * 0.4, 13)
CC.face(1160, 8).face(1186, 5).jitter(1150, 1230, 7).to(1186, 1190, "o", "guard", a=(-60, -120), b=(-80, -130))
VB.face(1160, 8).face(1198, 5).jitter(1150, 1230, 6).to(1206, 1214, "io", "crouch", a=(-70, -120), b=(-60, -125), W=-150)
for t, c in ((1186, ("#241036", "#3b1a58", "#572a7c")), (1198, ("#241036", "#3b1a58", "#572a7c"))):
    card(fx, t, t + 11, rect, *c)
snd(1186, "khoc", 0.8), snd(1198, "khoc", 0.8)
MC.to(1208, 1213, "o", a=(215, 0), b=(-35, 0), lean=-10, sq=0.9).to(1215, 1219, "o", a=(150, 0), b=(30, 0), lean=12, sq=1.08).to(1224, 1230, sq=1, lean=0)
snd(1216, "huyt", 1.2)
flash(fx, 1229, 16, rect, "#ffffff", 5)
snd(1230, "sieuno", 1.6)
supernova_dome(fx, 1233, 1292, -1130, 1355, 2500)
cam.shake(1233, 170, 58)
CC.set(1234, vis=0), VB.set(1234, vis=0), MC.set(1234, vis=0)

# ==================================================================== CẢNH 14 (54-60 s): ai thắng?
late.append(lambda: (cam.cut(1293, -1190, 4300, 0.1), cam.to(1293, 1360, -1190, 3950, 0.1), cam.to(1384, 1408, -1130, 1500, 0.12)))
flash(fx, 1293, 14, rect, "#ffe3f0", 1)
VB.set(1293, "ko", x=-2150, y=0, F=1, vis=1, rot=-90).face(1293, 10)
CC.set(1293, "ko", x=-290, y=0, F=-1, vis=1, rot=-90, spin=0.25).face(1293, 10)
MC.set(1293, "stand", x=-1130, y=0, F=1, vis=1, sq=1).face(1293, 1)
VB.osc("qU", 1300, 1330, 6, 8), CC.osc("qU", 1306, 1336, 6, 8)


def crater(p, u, f):
    p.fill(ell(-1130, 1372, 2050, 95), "#4e7a34")
    p.fill(ell(-1130, 1372, 1850, 74), "#6d5a48")
    p.fill(ell(-1130, 1376, 1350, 48), "#54443a")


fx.add(1293, 1440, crater, "bk")
for i, x in enumerate((-2350, -1500, -820, 60)):
    for t in range(1294 + 5 * i, 1400, 24):
        dust(fx, t, x, 1330, n=4, spread=70, size=74, dur=30, color="#cfc6d6", where="bk")
dizzy(fx, 1296, 1440, P(VB, "head", 0, -30), 190)
dizzy(fx, 1296, 1440, P(CC, "head", 0, -30), 260)
MC.jump(1318, 1330, 120).jump(1334, 1346, 120).face(1316, 2)
MC.to(1348, 1354, "b", b=(-55, 0)).osc("bU", 1354, 1440, 20, 11)
for t in (1384, 1402):
    MC.jump(t, t + 12, 90)
snd(1318, "nhun", 0.8), snd(1334, "nhun", 0.8), snd(1384, "nhun", 0.6), snd(1402, "nhun", 0.6), snd(1350, "thang", 1.2)
TEXT.append(dict(kind="thang", f0=1350, f1=1412, text="MOCHI THẮNG!"))
late.append(lambda: iris(fx, 1412, 1434, rect, lambda f: MC.st[f]["w"]["head"]))
late.append(lambda: fx.add(1434, 1440, lambda p, u, f: p.fill(ell(*rect(f)[:2], 4000), "#0b0810"), "ui"))

# ==================================================================== tính chuyển động, vẽ hiệu ứng, ghi khóa
frames = list(range(1, END + 1))
for a in CAST:
    a.sample(range(0, END + 1))
for fn in late:
    fn()
for t, a, part, r, pal in burst_at:
    burst(fx, t, *a.st[t]["w"][part], r, pal)
for a, b in ((193, 199), (279, 285), (385, 391), (509, 513), (518, 520), (526, 530), (532, 536), (540, 544), (946, 952), (998, 1003), (1010, 1015), (1022, 1027), (1034, 1039), (1045, 1050), (1061, 1067)):
    swoosh(fx, a, b, VB)
for a, b in ((518, 521), (533, 536)):
    swoosh(fx, a, b, CC, "hb", XANH, 90)
for a, b in ((458, 468), (526, 529), (540, 543)):
    swoosh(fx, a, b, CC, "fq", XANH, 110)
prop_blur(fx, CC, 1, END)

for a in CAST:
    a.bake(frames)
chan = {}


def put(n, p, i, v, s=False):
    chan.setdefault((n, p, i, s), []).append(v)


CX = {f: rect(f) for f in frames}
camob = sc.camera
camob.name = "Camera"
cd = {("location", 0): [CX[f][0] / PX for f in frames], ("location", 2): [-CX[f][1] / PX for f in frames]}
for (p, i), v in cd.items():
    chan[("Camera", p, i, False)] = v
camob.data.clip_end = 300
camob.data.keyframe_insert("ortho_scale", frame=1)
fc = camob.data.animation_data.action.layers[0].strips[0].channelbag(camob.data.animation_data.action_slot).fcurves[0]
fc.keyframe_points.add(END - 1)
fc.keyframe_points.foreach_set("co", [q for f in frames for q in (f, CX[f][2] / PX)])
fc.keyframe_points.foreach_set("interpolation", [1] * END)
fc.update()

# phân thân của Vợt Bạc: bản sao trỏ về cùng nhân vật nên không nặng file
vcol = bpy.data.collections["Vot Bac"]
shadow = bpy.data.objects["VB_BongDat"]
col.objects.link(shadow)
vcol.objects.unlink(shadow)
for i, (gx, gy, gf) in enumerate(GHOST[1:]):
    e = bpy.data.objects.new(f"PhanThan{i + 1}", None)
    e.instance_type, e.instance_collection = 'COLLECTION', vcol
    col.objects.link(e)
    e.location.y = 4.5 * (i + 1)
    e.location.z = gy / PX
    e.scale.x = gf
    for f in frames:
        on = 992 <= f <= 1052
        x0 = VB.st[f]["v"]["x"]
        put(e.name, "location", 0, ((gx - gf * x0) if on else -500000) / PX)

# ==================================================================== sân đấu
bg = bpy.data.collections.new("San dau")
sc.collection.children.link(bg)
rnd = random.Random(11)
X0, X1 = -9000, 7000


def lay(name, depth):
    return Part("SAN_" + name, (0, 700), depth, None, bg)


def box(p, y0, y1, c):
    p.fill("Nen", [K(X0, y0), K(X1, y0), K(X1, y1), K(X0, y1)], c)


sky = lay("Troi", 72)
sky._big = True
top, mid_, low_ = (0x4f, 0xa9, 0xee), (0x9a, 0xd6, 0xf8), (0xf6, 0xf6, 0xe6)
for i in range(44):
    u = i / 43
    a, b, w = (top, mid_, u / 0.6) if u < 0.6 else (mid_, low_, (u - 0.6) / 0.4)
    y = -6000 + 6700 * (1 - (1 - u) ** 1.6)
    from ve_gp import Path
    sky.fill("Nen", Path([(X0, y), (X1, y), (X1, 1700), (X0, 1700)]), "#" + "".join(f"{round(p + (q - p) * w):02x}" for p, q in zip(a, b)))
sun = lay("MatTroi", 71)
for r, o in ((420, 0.35), (320, 0.5), (230, 1)):
    sun.fill("Nen", ellipse(700, -350, r, r), "#fff3b8" if r > 230 else "#ffe27a", o)
cloud = lay("May", 70)
for x, y, s in ((-3300, 60, 1.6), (-2300, -420, 2.2), (-1500, 200, 1.1), (-500, -240, 1.8), (500, 230, 1.2), (1500, -80, 2.0), (2700, 150, 1.5), (-4700, -200, 2.0), (-6000, 100, 1.8), (3900, -400, 2.2), (-1200, -1500, 2.6), (1200, -1300, 2.4), (-3500, -1400, 2.4)):
    pts = [(-120, 14, 48), (-60, -18, 66), (20, -36, 80), (96, -6, 62), (150, 20, 42)]
    for dx, dy, r in pts:
        cloud.fill("Nen", ellipse(x + dx * s, y + dy * s + 16 * s, r * s * 1.1, r * s), "#d5e9f5")
    for dx, dy, r in pts:
        cloud.fill("Nen", ellipse(x + dx * s, y + dy * s, r * s * 1.06, r * s * 0.92), "#ffffff")
for name, depth, y, amp, c, cs, seed in (("NuiXa", 69, 760, 210, "#9cc7d6", None, 2), ("NuiGan", 68, 930, 150, "#7fb9a4", None, 5), ("Doi", 67, 1090, 80, "#77b86c", "#8ac878", 8)):
    p = lay(name, depth)
    r = random.Random(seed)
    pts = [(x, y - amp * r.random() * (1 if i % 2 else 0.25)) for i, x in enumerate(range(X0, X1 + 1, 430 if amp > 100 else 700))]
    p.fill("Nen", smooth([K(X0, 1700), K(*pts[0])] + pts[1:-1] + [K(*pts[-1]), K(X1, 1700)], True, 30), c)
    if cs:
        p.fill("Nen", smooth([K(X0, 1700), K(pts[0][0], pts[0][1] + 60)] + [(a, b + 70) for a, b in pts[1:-1]] + [K(X1, pts[-1][1] + 60), K(X1, 1700)], True, 30), cs)
tr = lay("Cay", 66)
for i in range(46):
    x, s = X0 + i * 350 + rnd.uniform(-120, 120), rnd.uniform(1.0, 2.1)
    y = 1150 - 70 * s
    tr.fill("Nen", [K(x - 9 * s, y), K(x + 9 * s, y), K(x + 12 * s, y + 80 * s), K(x - 12 * s, y + 80 * s)], "#75553f")
    for dx, dy, r in ((-34, -30, 44), (34, -30, 44), (0, -74, 54), (0, -20, 46)):
        tr.fill("Nen", ellipse(x + dx * s, y + dy * s, r * s, r * s), "#3f8a52")
    for dx, dy, r in ((-18, -84, 30), (-40, -40, 24), (20, -46, 24)):
        tr.fill("Nen", ellipse(x + dx * s, y + dy * s, r * s, r * s * 0.85), "#62b069")
gr = lay("Dat", 65)
box(gr, 1165, 4200, "#7ccb55")
box(gr, 1420, 4200, "#69b846")
gr.fill("Nen", ellipse(-700, 1378, 3300, 150), "#c9a56e")
gr.fill("Nen", ellipse(-700, 1370, 3200, 132), "#e3c48c")
gr.fill("Nen", ellipse(-900, 1350, 2500, 70), "#ecd3a0")
for _ in range(190):
    x, y = rnd.uniform(X0, X1), rnd.uniform(1185, 1640)
    if abs((x + 700) / 3350) ** 2 + abs((y - 1378) / 160) ** 2 < 1:
        continue
    h = 20 + (y - 1150) * 0.08
    for d in (-1, 0, 1):
        gr.line("Net", [(x + d * 8, y), (x + d * 13, y - h * 0.6), (x + d * 21, y - h)], 8, "#4c9a35", (0.9, 0.1))
for _ in range(30):
    x, y = rnd.uniform(-3600, 2200), rnd.uniform(1290, 1470)
    r = rnd.uniform(10, 26)
    gr.fill("Da", ellipse(x, y, r * 1.5, r * 0.7), "#b08f5c")
for x, s in ((-3950, 1.5), (-3650, 0.9), (2450, 1.3), (2800, 1.9), (-5200, 1.8)):
    st = [K(x - 150 * s, 1340), (x - 130 * s, 1240 - 20 * s), (x - 40 * s, 1200 - 70 * s), (x + 60 * s, 1210 - 50 * s), (x + 150 * s, 1290), K(x + 170 * s, 1345)]
    gr.shape(st, "#a7a3a8", 11, "Tang")
    gr.fill("BongTang", [K(x - 200 * s, 1310), (x, 1290), K(x + 60 * s, 1100), K(x + 260 * s, 1100), K(x + 260 * s, 1400), K(x - 200 * s, 1400)], "#807b86")

for name, k in (("Troi", 0.98), ("MatTroi", 0.95), ("May", 0.85), ("NuiXa", 0.7), ("NuiGan", 0.5), ("Doi", 0.3), ("Cay", 0.18)):
    for f in frames:
        put("SAN_" + name, "location", 0, CX[f][0] * k / PX)
write(chan, frames)

# ==================================================================== vẽ hiệu ứng + lưu
fx.draw(1, END)
json.dump(dict(sfx=SFX, text=TEXT, cam={f: [round(q, 1) for q in CX[f]] for f in frames}), open(os.path.join(HERE, "kich-ban.json"), "w", encoding="utf-8"), ensure_ascii=False)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.render.film_transparent = False
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "tran-dau.blend"))
# đối chiếu động học tự tính với Blender
for f in (195, 466, 690):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    m = bpy.data.objects["VB_Dau"].evaluated_get(dg).matrix_world.translation
    w = VB.st[f]["w"]["neck"]
    print("KIEM", f, [round(m.x * PX - w[0], 1), round(-m.z * PX - w[1], 1)])
print("XONG dung", len(bpy.data.objects))
