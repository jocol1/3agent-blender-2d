"""Vẽ lại Chong Chóng (mẫu chuẩn, đứng, góc 3/4) bằng Grease Pencil theo ảnh gốc trong thư viện.

Chạy: blender --background khoi-dau-2D.blend --python ve_chong_chong.py
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cong-cu"))
from ve_gp import (INK, K, TEAR, Part, Path, bend, clenched, drop, ellipse, empty, face_controls, face_part, open_mouth, render,  # noqa: E402
                   setup_scene, smooth, spin, spiral, tube)

SKIN, SKIN_D, SKIN_L = "#f8bf86", "#e79a5e", "#ffdcb0"
GREEN, GREEN_D, GREEN_L = "#1c7a41", "#0f5229", "#38995b"
JEAN, JEAN_D, JEAN_L = "#2a3f86", "#1a2860", "#4560ab"
CUFF, CUFF_D = "#6a6f9f", "#4b5080"
CREAM, CREAM_D, RED = "#f7ecce", "#dcc79a", "#e5352a"
SOCK, SOCK_D = "#fbf7ec", "#d9d1bd"
BLUE, BLUE_D, BLUE_L = "#1a49ee", "#0f2cab", "#5c8cff"
RIM, RIM_L = "#34315a", "#5a5688"
YEL, YEL_D, YEL_L = "#f9d61f", "#d69f0c", "#fff08a"
HAIR, HAIR_L = "#17131a", "#4a4056"
WHITE = "#ffffff"

for ob in list(bpy.data.objects):
    if ob.type != 'CAMERA':
        bpy.data.objects.remove(ob, do_unlink=True)

col = bpy.data.collections.new("Chong Chong")
bpy.context.scene.collection.children.link(col)
root = empty("CC_Goc", (530, 1345), None, col)
hips = empty("CC_Hong", (522, 940), root, col)
P = lambda name, pivot, depth, parent: Part("CC_" + name, pivot, depth, parent, col)  # noqa: E731


def mirror_shift(pts, dx, dy):
    return [(p[0] + dx, p[1] + dy, *p[2:]) for p in pts]


# ---------------------------------------------------------------- bóng đất
g = P("BongDat", (530, 1352), 0.8, root)
g.fill("Nen", ellipse(545, 1352, 205, 19), INK, 0.9)

# ---------------------------------------------------------------- chân + giày


def leg(name, hip, knee, ankle, depth, dark):
    p = P("Chan" + name, hip, depth, hips)
    base, shade = (JEAN_D if dark else JEAN), ("#121d4a" if dark else JEAN_D)
    body = tube([hip, ((hip[0] + knee[0]) / 2 - 1, (hip[1] + knee[1]) / 2), knee, ankle], [82, 70, 62, 60, 57], cap1=False)
    p.shape(body, base, 9)
    kx, ky = knee
    ax, ay = ankle
    p.fill("Bong", [(hip[0] - 60, hip[1] - 30), (hip[0] - 14, hip[1]), (kx - 14, ky - 30), (kx - 10, ky + 40), (ax - 10, ay + 10), (ax - 60, ay + 10)], shade)
    if not dark:
        p.line("Bong", [(kx + 17, ky - 95), (kx + 18, ky - 40), (kx + 15, ky - 15)], 7, JEAN_L)
        p.line("Bong", [(kx + 16, ky + 32), (kx + 16, ky + 70), (kx + 14, ky + 95)], 7, JEAN_L)
    for y0, s in ((-14, 1), (2, 1), (18, 1)):          # nếp nhăn đầu gối
        p.line("Net", [(kx - 27, ky + y0), (kx - 8, ky + y0 + 7 * s), (kx + 13, ky + y0 + 2)], 5, taper=(0.9, 0.05))
    p.hatch("Net", [[(kx - 28, ky + 45 + i * 11), (kx - 15 + i % 2 * 4, ky + 50 + i * 11)] for i in range(5)])
    # gấu quần xắn
    cuff = [K(ax - 34, ay - 12), (ax, ay - 7), K(ax + 34, ay - 13), (ax + 36, ay + 4), K(ax + 33, ay + 21), (ax, ay + 27), K(ax - 33, ay + 21), (ax - 36, ay + 4)]
    p.shape(cuff, CUFF_D if dark else CUFF, 8, "Gau")
    p.fill("BongGau", [K(ax - 45, ay - 20), K(ax - 12, ay - 20), K(ax - 14, ay + 32), K(ax - 45, ay + 32)], CUFF_D if not dark else "#363b66")
    p.line("NetGau", [(ax - 27, ay + 14), (ax, ay + 19), (ax + 27, ay + 13)], 2.6, taper=(0.6, 0.6))
    return p


def shoe(name, x, y, depth, parent):
    """x, y = giữa cổ chân, sát mặt đất ở y+105."""
    q = P("Giay" + name, (x, y), depth, parent)
    S = lambda pts: mirror_shift(pts, x - 468, y - 1240)  # noqa: E731
    # tất
    q.shape(S([K(443, 1215), K(494, 1215), (492, 1240), (500, 1268), (470, 1282), (440, 1270), (445, 1240)]), SOCK, 7, "Tat")
    q.fill("BongTat", S([K(430, 1205), K(456, 1205), (455, 1240), (462, 1290), K(430, 1290)]), SOCK_D)
    for yy in (1232, 1243, 1254):
        q.line("NetTat", S([(447, yy), (468, yy + 5), (490, yy - 1)]), 3.2, taper=(0.7, 0.1))
    # thân giày
    up = S([K(428, 1262), (436, 1254), (452, 1264), (476, 1267), K(500, 1246), (520, 1240), (534, 1252), (556, 1265), (598, 1267), (640, 1284), (661, 1310), K(662, 1330), K(424, 1330), (422, 1295)])
    q.shape(up, CREAM, 9, "Than")
    q.fill("BongThan", S([K(410, 1312), (480, 1300), (560, 1315), (640, 1312), K(680, 1300), K(680, 1345), K(410, 1345)]), CREAM_D)
    q.fill("BongThan", S([K(410, 1250), (446, 1272), (466, 1296), K(470, 1334), K(410, 1334)]), RED)
    q.fill("BongThan", S([K(410, 1290), (432, 1296), (444, 1312), K(446, 1334), K(410, 1334)]), "#b41f1b")
    q.line("NetThan", S([(431, 1268), (450, 1277), (465, 1298), (470, 1326)]), 6, taper=(0.9, 0.7))
    q.line("NetThan", S([(612, 1270), (590, 1284), (582, 1304), (588, 1326)]), 6, taper=(0.9, 0.6))   # mũi giày
    q.line("NetThan", S([(500, 1250), (498, 1268), (512, 1290), (540, 1312)]), 5, taper=(0.9, 0.2))   # lưỡi gà
    q.line("BongThan", S([(610, 1283), (632, 1292), (646, 1308)]), 8, WHITE)
    # đế
    sole = S([K(421, 1318), (540, 1322), K(664, 1317), (674, 1332), (664, 1349), (540, 1353), (424, 1350), (414, 1334)])
    q.shape(sole, "#efe2bd", 9, "De")
    q.fill("BongDe", S([K(400, 1338), (540, 1341), K(690, 1336), K(690, 1360), K(400, 1360)]), "#cdb888")
    for i in range(11):
        q.line("NetDe", S([(436 + i * 21, 1330), (446 + i * 21, 1330.5)]), 2.6, taper=(1, 1))
    q.hatch("NetDe", [S([(600 + i * 9, 1349), (603 + i * 9, 1339)]) for i in range(6)], 2.6)
    # dây giày: các thanh ngang rồi nơ
    bars = [tube(S([(520, 1287), (536, 1277), (552, 1272)]), [9, 10, 9]), tube(S([(535, 1301), (553, 1289), (572, 1280)]), [9, 10, 9])]
    q.union(bars, CREAM, 4.5, "Day")
    loops = [tube(S([(512, 1266), (490, 1258), (478, 1236), (494, 1226), (510, 1243), (513, 1264)]), [9, 9, 9]),
             tube(S([(513, 1265), (528, 1238), (552, 1232), (556, 1246), (536, 1260), (514, 1267)]), [9, 9, 9]),
             tube(S([(511, 1267), (498, 1282), (500, 1300), (492, 1314)]), [9, 9, 8]),
             tube(S([(515, 1268), (528, 1282), (524, 1300)]), [9, 9, 8]),
             ellipse(x + 45, y + 26, 9, 8)]
    q.union(loops, CREAM, 4.5, "No")
    return q


far = leg("Xa", (560, 942), (572, 1080), (584, 1192), 0.50, True)
shoe("Xa", 586, 1228, 0.54, far.ob)
near = leg("Gan", (484, 944), (474, 1084), (466, 1204), 0.36, False)
shoe("Gan", 468, 1240, 0.40, near.ob)
bend(far, (560, 942), (572, 1080), (584, 1192), 42, -60, 140)
bend(near, (484, 944), (474, 1084), (466, 1204), 42, -60, 140)

# ---------------------------------------------------------------- thân áo
t = P("Than", (522, 940), 0.30, hips)
torso = [K(446, 690), (476, 672), K(494, 664), (522, 680), K(556, 664), (578, 673), K(606, 692), (603, 750), (608, 800),
         (628, 850), (629, 892), (606, 926), K(600, 955), (524, 971), K(436, 957), (442, 900), (450, 830), (452, 760)]
t.shape(torso, GREEN, 9.5)
t.fill("Bong", [K(420, 670), (470, 690), (478, 760), (470, 840), (478, 905), (530, 935), (590, 930), (640, 880), K(660, 990), K(420, 990)], GREEN_D)
t.fill("Bong", [K(440, 655), (500, 690), (540, 700), (590, 690), K(612, 655)], GREEN_D)       # bóng cổ
t.fill("Bong", [(560, 800), (590, 822), (606, 856), (598, 872), (578, 845), (556, 815)], GREEN_L)
t.line("Bong", [(566, 725), (572, 760), (570, 790)], 8, GREEN_L)
t.line("Net", [(487, 672), (500, 691), (524, 697), (550, 690), (563, 671)], 6, taper=(0.8, 0.8))      # cổ áo
t.line("Net", [(439, 941), (524, 955), (601, 939)], 4.5, taper=(0.8, 0.8))                               # lai áo
for f in ([(457, 742), (474, 768), (505, 780)], [(452, 852), (490, 862), (540, 848), (575, 822)], [(450, 878), (486, 893), (528, 890)],
          [(602, 770), (585, 790), (560, 797)], [(622, 893), (600, 912), (566, 917)]):
    t.line("Net", f, 5, taper=(0.95, 0.05))
t.hatch("Net", [[(449 + (i % 3), 790 + i * 9), (464 + (i * 7) % 9, 793 + i * 9)] for i in range(7)] +
        [[(622 - i * 7, 900 + i * 4), (612 - i * 7, 888 + i * 4)] for i in range(5)])

neck = P("Co", (522, 690), 0.33, t.ob)
neck.shape([K(497, 620), K(548, 620), (547, 660), K(552, 688), (524, 700), K(494, 688), (498, 660)], SKIN, 8)
neck.fill("Bong", [K(480, 610), K(570, 610), (560, 664), (524, 678), (490, 668)], SKIN_D)

# ---------------------------------------------------------------- tay


def arm(name, sh, el, wr, hand, depth, sleeve_dir, dark):
    p = P("Tay" + name, sh, depth, t.ob)
    pieces = [tube([sh, el, wr], [27, 25, 26, 23, 23])] + hand
    p.union(pieces, SKIN, 7.5)
    c = smooth([sh, el, wr])
    p.line("Bong", Path((x - 9, y + 2) for x, y in c), 11, SKIN_D, (0.8, 0.8))
    if not dark:
        p.line("Bong", Path((x + 6, y) for x, y in c[len(c) // 4:-6]), 4, SKIN_L)
    ex, ey = el
    p.line("Net", [(ex - 11 * sleeve_dir, ey - 6), (ex - 3 * sleeve_dir, ey), (ex - 10 * sleeve_dir, ey + 8)], 3.5, taper=(0.9, 0.2))
    # tay áo
    k = c[int(len(c) * 0.36)]
    s = p.gp and tube([(sh[0], sh[1] - 4), ((sh[0] + k[0]) / 2, (sh[1] + k[1]) / 2), k], [52, 58, 60], cap1=False)
    p.shape(s, GREEN if not dark else "#176637", 8.5, "Ao")
    p.fill("BongAo", Path((x - 34 * sleeve_dir, y + 14) for x, y in s), GREEN_D)
    dx, dy = k[0] - sh[0], k[1] - sh[1]
    ln = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / ln, dy / ln
    a = (k[0] - ux * 13 - uy * 29, k[1] - uy * 13 + ux * 29)
    b = (k[0] - ux * 13 + uy * 29, k[1] - uy * 13 - ux * 29)
    p.line("NetAo", [a, (k[0] - ux * 9, k[1] - uy * 9), b], 4.5, taper=(0.9, 0.9))
    p.line("NetAo", [(sh[0] + 4, sh[1] + 12), (sh[0] + 1, sh[1] + 34), (sh[0] - 10, sh[1] + 46)], 4.5, taper=(0.1, 0.9))
    return p


def fingers(wx, wy, m):
    """Bàn tay thả lỏng kiểu ngón mềm; m = 1 ngón cái bên phải, -1 bên trái."""
    F = lambda *pts: [(wx + m * a, wy + b) for a, b in pts]  # noqa: E731
    return [ellipse(wx - m * 1, wy + 24, 21, 25),
            tube(F((8, 14), (30, 22), (45, 38), (46, 58)), [16, 14, 15, 14]),
            tube(F((-12, 28), (-34, 48), (-46, 72), (-44, 92)), [16, 14, 15, 13]),
            tube(F((-6, 36), (-17, 66), (-20, 94), (-13, 114)), [16, 14, 15, 13]),
            tube(F((6, 36), (10, 66), (15, 90), (25, 106)), [16, 14, 15, 13])]


nw, fw = (414, 942), (652, 930)
na = arm("Gan", (460, 716), (404, 830), nw, fingers(*nw, 1), 0.20, 1, False)
na.line("Net", [(398, 958), (406, 966), (416, 968)], 3.4, taper=(0.2, 0.2))
fa = arm("Xa", (592, 714), (650, 824), fw, fingers(*fw, -1), 0.60, -1, True)
fa.line("Net", [(668, 946), (660, 954), (650, 956)], 3.4, taper=(0.2, 0.2))
bend(na, (460, 716), (404, 830), nw, 24, -150, 150)
bend(fa, (592, 714), (650, 824), fw, 24, -150, 150)

# ---------------------------------------------------------------- đầu
head = empty("CC_Dau", (522, 668), t.ob, col)
f = P("Mat", (522, 668), 0.150, head)
face = [K(500, 440), (560, 380), (660, 352), K(770, 362), (782, 430), (778, 500), (765, 560), (742, 604), (700, 636),
        (640, 652), (585, 646), (545, 620), (515, 560)]
f.shape(face, SKIN, 8.5)
f.fill("Bong", [K(480, 430), (548, 440), (560, 520), (570, 588), (610, 628), (690, 634), K(760, 590), K(740, 680), K(500, 680)], SKIN_D)
f.fill("Bong", [K(520, 340), K(800, 340), K(800, 392), (720, 392), (620, 408), (560, 450), K(520, 480)], SKIN_D)
f.fill("Bong", ellipse(604, 592, 32, 17, -8), "#f7a47c", 0.7)
f.fill("Bong", ellipse(752, 604, 18, 11, -20), "#f59a78", 0.6)
for x, y, r in ((585, 578, 3.6), (600, 590, 3), (590, 600, 3.6), (613, 581, 3), (618, 597, 3.6), (604, 606, 2.6)):
    f.fill("Net", ellipse(x, y, r, r, n=16), "#d9502f")
f.line("Net", [(622, 577), (646, 587), (672, 586)], 4, taper=(0.1, 0.1))        # bọng mắt

face_controls(head)
# mí mắt: (trái, phải) = độ cao mép mí theo tỉ lệ bán kính, None = mở hết
LID_BIG = {3: (-0.22, -0.22), 4: (-0.1, -0.62), 5: (0.0, -0.5), 6: (-0.72, -0.12), 8: (-0.42, -0.8)}
LID_SMALL = {3: (-0.22, -0.22), 4: (-0.62, -0.1), 5: (-0.5, 0.0), 6: (-0.05, -0.6), 8: (-0.8, -0.42)}


def eye(name, cx, cy, rx, ry, rot, depth, lids, m, width):
    p = P(name, (cx, cy), depth, head)
    for n in range(1, 12):
        p.cur = n
        X = lambda *q: [(cx + m * u[0] * rx, cy + u[1] * ry, *u[2:]) for u in q]  # noqa: E731
        if n == 2:
            p.line("Net", X((-0.85, 0.28), (-0.4, -0.22), (0.05, -0.36), (0.5, -0.2), (0.88, 0.28)), 11, taper=(0.6, 0.6))
        elif n == 9:
            p.line("Net", X((-0.75, -0.5), K(0.6, 0), (-0.75, 0.5)), 11, taper=(0.6, 0.6))
        elif n == 11:
            p.line("Net", X((-0.9, 0.05), (-0.4, 0.3), (0.05, 0.36), (0.5, 0.28), (0.9, 0.05)), 10, taper=(0.6, 0.6))
        else:
            g = 1.1 if n == 7 else 1.0
            p.shape(ellipse(cx, cy, rx * g, ry * g, rot), WHITE, width)
            p.fill("Bong", X(K(-1.3 * m, -1.2), K(1.3 * m, -1.2), (m, -0.7), (0, -0.85), (-0.8 * m, -0.55), K(-1.2 * m, 0.1)), "#cfd8ea")
            if n in lids:
                l, r = lids[n]
                mid = (l + r) / 2 - 0.08
                p.fill("Bong", [K(cx - rx * 1.4, cy - ry * 1.4), K(cx + rx * 1.4, cy - ry * 1.4), K(cx + rx * 1.1, cy + r * ry), (cx, cy + mid * ry), K(cx - rx * 1.1, cy + l * ry)], SKIN)
                p.line("Bong", [(cx - rx * 1.1, cy + l * ry), (cx, cy + mid * ry), (cx + rx * 1.1, cy + r * ry)], width, taper=(1, 1))
            if n == 10:
                p.line("Net", spiral(cx, cy, rx * 0.8, 2.4, ry / rx), 5.5, taper=(0.5, 0.8))
    p.cur = 1
    face_part(p, head, "mat")
    return p


def pupil(name, par, x, y, rx, ry, depth):
    p = P(name, (x, y), depth, par.ob)
    for n, (g, dx, dy) in {1: (1, 0, 0), 3: (1, 0, 0.3), 4: (1, 0, 0.7), 5: (1, 0, 0.7), 6: (0.9, 0.2, 0.2), 7: (0.55, -0.4, 0), 8: (0.75, 0, 0.1)}.items():
        p.cur = n
        X, Y = x + dx * rx, y + dy * ry
        p.fill("Nen", ellipse(X, Y, rx * g, ry * g), INK)
        p.fill("Net", ellipse(X + rx * 0.35 * g, Y - ry * 0.4 * g, rx * 0.33 * g, ry * 0.33 * g), WHITE)
    face_part(p, head, "mat")
    return p


eye1 = eye("MatTo", 650, 492, 63, 80, 3, 0.130, LID_BIG, 1, 8.5)
pu1 = pupil("ConNguoiTo", eye1, 676, 502, 17, 20, 0.128)
eye2 = eye("MatNho", 744, 498, 27, 44, 4, 0.126, LID_SMALL, -1, 8)
pu2 = pupil("ConNguoiNho", eye2, 754, 504, 11, 15, 0.124)

mo = P("Mieng", (684, 622), 0.145, head)
corner = lambda: mo.line("Net", [(642, 610), (646, 617), (643, 624)], 5, taper=(0.3, 0.3))  # noqa: E731
mo.line("Net", [(648, 616), (672, 628), (700, 625), (717, 612)], 7, taper=(0.5, 0.35))
corner()
mo.line("Net", [(672, 640), (688, 641)], 3.5, taper=(0.1, 0.1))
mo.cur = 2
open_mouth(mo, [K(638, 603), (678, 614), K(724, 602), (718, 626), (690, 643), (656, 634)], 6.5, 0.3, 0.45)
mo.cur = 3
mo.line("Net", [(652, 616), (680, 627), (710, 614)], 7, taper=(0.3, 0.3))
mo.cur = 4
mo.line("Net", [(652, 634), (680, 619), (710, 630)], 7, taper=(0.3, 0.3))
mo.cur = 5
open_mouth(mo, [K(646, 636), (654, 612), (680, 604), (708, 612), K(718, 634), (700, 628), (682, 636), (664, 630)], 6.5, 0.0, 0.4)
mo.cur = 6
clenched(mo, [(644, 620), (664, 606), (700, 604), (720, 614), (712, 634), (680, 640), (652, 636)], 6)
mo.cur = 7
open_mouth(mo, ellipse(684, 624, 15, 20), 6.5, 0.0, 0.35)
mo.cur = 8
mo.line("Net", [(646, 626), (658, 616), (672, 628), (686, 616), (700, 628), (714, 618)], 6.5, taper=(0.4, 0.4))
mo.cur = 9
open_mouth(mo, [K(642, 612), (680, 602), K(722, 614), (714, 638), (680, 644), (650, 636)], 6.5, 0.32, 0.3)
mo.cur = 10
open_mouth(mo, [(648, 620), (664, 610), (682, 618), (702, 608), (716, 618), (704, 638), (678, 642), (656, 636)], 6.5, 0.0, 0.5)
for i, (rx, ry, te, to) in enumerate(((24, 21, 0.22, 0.4), (30, 13, 0.4, 0.3), (32, 9, 0.6, 0.0), (13, 16, 0.0, 0.3))):
    mo.cur = 11 + i
    open_mouth(mo, ellipse(684, 622, rx, ry), 6.5, te, to)
mo.cur = 15
mo.line("Net", [(660, 622), (684, 624), (708, 620)], 7, taper=(0.4, 0.4))
face_part(mo, head, "mieng")

ph = P("NuocMat", (650, 560), 0.118, head)
ph.cur = 3
ph.fill("Nen", ellipse(604, 592, 34, 18, -8), "#f4768a", 0.55)
ph.cur = 5
for x, y0, y1, w in ((628, 560, 640, 15), (752, 540, 610, 11)):
    ph.shape(tube([(x, y0), (x - 5, (y0 + y1) / 2), (x - 2, y1)], [w * 0.6, w, w * 1.3]), TEAR, 4.5)
ph.cur = 8
ph.shape(drop(578, 540, 13), TEAR, 5)
ph.fill("Bong", ellipse(574, 540, 3.5, 5), WHITE)
ph.cur = 1
face_part(ph, head, "phu")

nose = P("Mui", (735, 565), 0.120, head)
np = [(722, 552), (742, 540), (772, 541), (793, 558), (791, 582), (768, 595), (740, 590), (720, 578)]
nose.layer("Nen")
nose.layer("Bong", mask="Nen")
nose.fill("Nen", np, SKIN)
nose.fill("Bong", [K(705, 575), (740, 580), (775, 574), K(805, 560), K(805, 610), K(705, 610)], SKIN_D)
nose.fill("Bong", ellipse(771, 555, 11, 6.5, 15), "#fff3df")
nose.line("Net", [(727, 549), (744, 540), (772, 541), (793, 558), (791, 582), (768, 595), (740, 590), (722, 578), (714, 562)], 8.5, taper=(0.35, 0.3))

brow = P("LongMay", (700, 410), 0.122, head)
B1, B2 = [(610, 402), (640, 386), (682, 392)], [(730, 432), (748, 421), (770, 432)]
for n, (a1, a2, dy) in {1: (0, 0, 0), 2: (0, 0, -9), 3: (-8, 8, -2), 4: (-24, 24, -2), 5: (-26, 26, -2), 6: (26, -30, 8), 7: (0, 0, -20), 8: (-20, 22, -6), 9: (22, -24, 6), 10: (-14, -10, -6)}.items():
    brow.cur = n
    brow.line("Net", spin(B1, a1, 0, dy), 13, HAIR, (0.2, 0.5))
    brow.line("Net", spin(B2, a2, 0, dy), 12, HAIR, (0.5, 0.2))
face_part(brow, head, "phu")

hair = P("Toc", (660, 380), 0.140, head)
fr = [K(505, 440), (516, 500), K(536, 552), (541, 516), K(546, 488), (556, 510), K(570, 520), (568, 478), K(578, 440), (590, 424),
      K(610, 408), (636, 396), K(656, 392), (662, 400), K(666, 412), (690, 390), K(702, 372), (708, 392), K(722, 414), (728, 392),
      K(738, 376), (752, 396), K(766, 428), (774, 460), K(774, 496), (790, 474), K(796, 450), (808, 470), K(828, 486), (826, 458),
      K(820, 436), (840, 446), K(868, 446), (850, 428), K(838, 410), (862, 398), K(886, 366), (862, 374), K(838, 376), (850, 358),
      K(852, 336), (834, 346), K(800, 340), (700, 310), (580, 340), (510, 400)]
hair.fill("Nen", fr, HAIR)
hair.outline("Nen", fr, 4, HAIR)
hair.layer("Bong", mask="Nen")
for ln in ([(560, 432), (554, 460), (550, 484)], [(690, 366), (686, 378), (680, 390)], [(756, 380), (770, 410), (776, 440)],
           [(790, 384), (806, 420), (816, 452)], [(806, 376), (832, 396), (850, 420)], [(812, 364), (842, 372), (868, 370)]):
    hair.line("Bong", ln, 5, HAIR_L)

strap = P("QuaiMu", (560, 640), 0.110, head)
strap.ob.location.z += 7 / 200
strap.shape([K(520, 628), (548, 646), (580, 656), K(616, 650), K(622, 668), (582, 676), (545, 668), K(512, 648)], RIM, 7)
strap.line("Bong", [(530, 640), (556, 654), (586, 662)], 4, RIM_L)
strap.shape([K(598, 672), K(620, 668), (622, 688), K(616, 700), (606, 696), K(596, 700), (598, 686)], RIM, 6, "Duoi")
strap.shape([K(592, 642), K(622, 638), K(626, 672), K(596, 676)], "#d8d2c6", 6.5, "Khoa")
strap.shape([K(601, 651), K(615, 649), K(617, 663), K(603, 665)], RIM, 4.5, "Lo")

# ---------------------------------------------------------------- mũ bảo hiểm
h = P("Mu", (522, 640), 0.050, head)
rim = [K(812, 326), (820, 344), K(812, 366), (720, 352), (636, 374), (560, 430), (522, 494), (530, 548), (552, 592), (550, 632),
       K(520, 660), K(484, 654), (470, 560), (470, 480), (520, 400), (620, 330)]
h.shape(rim, RIM, 9, "Vanh")
h.line("BongVanh", [(806, 352), (720, 340), (630, 362), (548, 420), (508, 492), (516, 550), (538, 596), (534, 630)], 6, RIM_L, (0.4, 0.4))
shell = [K(812, 330), (776, 262), (706, 208), (612, 176), (498, 176), (392, 220), (312, 306), (276, 410), (280, 510), (318, 590), (392, 638),
         K(490, 656), (516, 632), (518, 592), (498, 546), (488, 490), (524, 414), (608, 350), (714, 322)]
h.shape(shell, BLUE, 11, "Vo")
h.fill("BongVo", [K(240, 330), (290, 420), (314, 506), (366, 574), (430, 606), (474, 602), (486, 560), (474, 500), (494, 440), (545, 380), (610, 332), (690, 306), (760, 304), K(830, 326), K(830, 700), K(240, 700)], BLUE_D)
h.fill("BongVo", [(650, 204), (706, 226), (756, 272), (744, 274), (694, 240), (646, 216)], BLUE_L)
h.line("BongVo", [(292, 430), (300, 372), (330, 310), (376, 256)], 9, BLUE_L)
h.fill("BongVo", [(362, 344), (376, 306), (420, 258), (476, 228), (512, 224), (510, 250), (476, 286), (430, 312), (392, 348), (370, 356)], WHITE)
h.fill("BongVo", ellipse(504, 296, 27, 13, -38), WHITE)
h.fill("BongVo", ellipse(355, 404, 11, 21, 22), WHITE)
h.hatch("NetVo", [[(300 + i * 11, 556 + i * 10), (314 + i * 11, 540 + i * 9)] for i in range(7)] +
        [[(289 + i * 2, 478 + i * 15), (303 + i * 2, 470 + i * 15)] for i in range(5)])
h.shape(ellipse(458, 566, 23, 26), "#d9cbb8", 7.5, "Nut")
h.fill("BongNut", ellipse(452, 576, 24, 24), "#b39f88")
h.fill("BongNut", ellipse(460, 564, 14, 16), "#e9dfd0")
h.fill("BongNut", ellipse(464, 556, 6, 5), WHITE)

# ---------------------------------------------------------------- chong chóng
s = P("Truc", (562, 190), 0.030, h.ob)
s.shape([K(528, 184), (562, 176), K(604, 184), (610, 196), K(604, 206), (566, 214), K(526, 206), (520, 196)], YEL, 8, "De")
s.fill("BongDe", [K(510, 190), (545, 194), (556, 220), K(510, 220)], YEL_D)
s.shape([K(549, 84), K(577, 84), (582, 130), K(592, 184), (568, 190), K(540, 184), (547, 130)], YEL, 8, "Ong")
s.fill("BongOng", [K(530, 80), K(557, 80), (559, 130), K(556, 195), K(530, 195)], YEL_D)
s.line("BongOng", [(572, 98), (577, 140), (581, 172)], 5, YEL_L)
s.shape([(540, 124), (565, 120), (590, 124), (595, 131), (590, 139), (565, 143), (540, 139), (536, 131)], YEL, 6.5, "Vong")

b = P("Canh", (560, 72), 0.020, s.ob)
left = [K(548, 66), (500, 70), (440, 58), (370, 55), (296, 68), (250, 100), (246, 130), (276, 149), (340, 150), (410, 132), (480, 100), K(548, 84)]
right = [K(572, 62), (620, 52), (690, 18), (760, 0), (826, 2), (858, 26), (856, 54), (818, 76), (750, 86), (680, 90), (620, 82), K(572, 80)]
for tag, w in (("T", left), ("P", right)):
    b.shape(w, YEL, 9, tag)
b.fill("BongT", [K(230, 118), (300, 128), (380, 122), (470, 92), K(560, 74), K(560, 170), K(230, 170)], YEL_D)
b.fill("BongP", [K(560, 74), (640, 72), (730, 66), (810, 50), K(880, 20), K(880, 110), K(560, 110)], YEL_D)
b.fill("BongT", [(290, 84), (350, 70), (420, 71), (418, 78), (350, 82), (294, 98)], YEL_L)
b.fill("BongP", [(700, 28), (760, 12), (816, 13), (812, 22), (760, 24), (704, 38)], YEL_L)
for ln in ([(536, 78), (470, 86), (410, 98)], [(330, 108), (380, 102), (420, 92)], [(272, 122), (300, 120), (330, 122)]):
    b.line("NetT", ln, 3.4, taper=(0.9, 0.1))
for ln in ([(586, 72), (640, 66), (690, 56)], [(720, 50), (770, 42), (806, 36)], [(780, 62), (815, 54), (838, 42)]):
    b.line("NetP", ln, 3.4, taper=(0.9, 0.1))
b.shape([K(540, 60), (561, 56), K(582, 60), (584, 74), K(582, 88), (561, 92), K(540, 88), (538, 74)], YEL, 8, "Tam")
b.fill("BongTam", [K(530, 50), K(552, 50), (554, 74), K(551, 100), K(530, 100)], YEL_D)
b.shape([K(546, 40), (561, 36), K(576, 40), K(575, 60), (561, 63), K(547, 60)], YEL, 7, "Co")
b.shape(ellipse(561, 38, 21, 9), YEL, 7, "Mui")
b.fill("BongMui", ellipse(561, 38, 11, 3.6), YEL_D)

# vệt gió quanh cánh: đối tượng riêng, ẩn được
m = P("VetGio", (560, 72), 0.70, s.ob)
for ln in ([(222, 84), (244, 52), (300, 30)], [(256, 72), (292, 52), (338, 42)], [(262, 172), (300, 190), (352, 192)],
           [(896, 62), (884, 100), (836, 126)], [(872, 78), (858, 98), (822, 112)], [(804, 118), (764, 128), (716, 128)]):
    m.line("Net", ln, 6, taper=(0.1, 0.1))

# ---------------------------------------------------------------- cảnh, lưu, render
setup_scene((560, 675), 1500)
bpy.context.scene.frame_set(1)
out = os.path.join(HERE, "hinh")
os.makedirs(out, exist_ok=True)
bpy.context.scene.render.filepath = "//hinh/"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "chong-chong.blend"))
render(os.path.join(out, "xem-truoc.png"), False)
render(os.path.join(out, "mau-chuan.png"), True)
print("XONG", len(col.objects), "doi tuong")
