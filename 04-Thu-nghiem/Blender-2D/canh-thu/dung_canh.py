"""Cảnh thử 8 giây: Mochi vẫy tay, Chong Chóng bị chong chóng nhấc bổng, Vợt Bạc đứng nhìn.

Chạy: blender --background ../doi-ba-nguoi/doi-ba-nguoi.blend --python dung_canh.py -- [thu | video]
  thu   = render vài khung hình để kiểm tra
  video = render cả cảnh ra MP4
"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cong-cu"))
from ve_gp import K, Part, PX, _lin, ellipse, tube  # noqa: E402

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "thu"
FPS, END = 24, 192
O = bpy.data.objects
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, END

# ================================================================ nền: các lớp xa -> gần
bg = bpy.data.collections.new("Nen")
sc.collection.children.link(bg)


def layer(name, depth):
    return Part("NEN_" + name, (1110, 700), depth, None, bg)


sky = layer("Troi", 12)
for i in range(36):                                                       # chuyển màu mịn từ xanh xuống trắng ngà
    y, u = -400 + i * 42, i / 35
    c = "#" + "".join(f"{round(a + (b - a) * u):02x}" for a, b in ((0x7c, 0xf2), (0xc6, 0xfa), (0xf5, 0xf6)))
    sky.fill("Nen", [K(-900, y), K(3100, y), K(3100, 1700), K(-900, 1700)], c)
sun = layer("MatTroi", 11.5)
sun.fill("Nen", ellipse(1010, 190, 170, 170), "#fff6c9", 0.5)
sun.fill("Nen", ellipse(1010, 190, 112, 112), "#ffe98a")
clouds = []
for n, (x, y, s) in enumerate(((330, 560, 1.0), (1010, 480, 0.8), (1900, 330, 1.25), (2480, 560, 0.9))):
    c = layer(f"May{n + 1}", 11 - n * 0.1)
    c.layer("Nen")
    c.layer("Bong", mask="Nen")
    for dx, dy, r in ((-120, 14, 48), (-60, -18, 66), (20, -36, 80), (96, -6, 62), (150, 20, 42)):
        c.fill("Nen", ellipse(x + dx * s, y + dy * s, r * s * 1.1, r * s), "#ffffff")
    c.fill("Nen", tube([(x - 130 * s, y + 38 * s), (x + 160 * s, y + 38 * s)], [50 * s, 50 * s]), "#ffffff")
    c.fill("Bong", [K(x - 220 * s, y + 34 * s), (x, y + 26 * s), K(x + 240 * s, y + 34 * s), K(x + 240 * s, y + 120 * s), K(x - 220 * s, y + 120 * s)], "#dcecf6")
    clouds.append(c.ob)

far = layer("NuiXa", 10)
far.fill("Nen", [K(-700, 1000), (-300, 860), (120, 930), (520, 790), (900, 900), (1300, 810), (1720, 910), (2140, 780), (2500, 880), K(2900, 840), K(2900, 1500), K(-700, 1500)], "#a4d3c4")
mid = layer("DoiGiua", 9)
mid.fill("Nen", [K(-700, 1080), (-200, 980), (420, 1050), (1000, 960), (1600, 1050), (2200, 970), K(2900, 1050), K(2900, 1500), K(-700, 1500)], "#86c27c")
random.seed(3)
trees = layer("Cay", 8.5)
for x, y, s in ((-20, 1010, 1.0), (90, 1020, 0.75), (1010, 975, 0.8), (2210, 985, 1.05), (2330, 1000, 0.8)):
    trees.fill("Nen", [K(x - 9 * s, y), K(x + 9 * s, y), K(x + 12 * s, y + 80 * s), K(x - 12 * s, y + 80 * s)], "#7c5a43")
    for dx, dy, r in ((-34, -30, 44), (34, -30, 44), (0, -74, 54), (0, -20, 46)):
        trees.fill("Nen", ellipse(x + dx * s, y + dy * s, r * s, r * s), "#4f9a5c")
    trees.fill("Nen", ellipse(x - 14 * s, y - 86 * s, 26 * s, 22 * s), "#6cb56e")
ground = layer("Co", 7)
ground.fill("Nen", [K(-700, 1160), (0, 1130), (800, 1150), (1600, 1128), K(2900, 1160), K(2900, 1800), K(-700, 1800)], "#7ccb55")
ground.fill("Nen", [K(-700, 1290), (300, 1262), (1200, 1282), (2100, 1258), K(2900, 1290), K(2900, 1800), K(-700, 1800)], "#6bbb48")
for _ in range(70):
    x, y = random.uniform(-250, 2500), random.uniform(1170, 1420)
    h = 12 + (y - 1150) * 0.07
    for d in (-1, 0, 1):
        ground.line("Net", [(x + d * 5, y), (x + d * 8, y - h * 0.6), (x + d * 13, y - h)], 5, "#4c9a35", (0.9, 0.1))
for _ in range(16):
    x, y = random.uniform(-200, 2450), random.uniform(1190, 1410)
    for a in range(5):
        ground.fill("Hoa", ellipse(x + 7 * math.cos(a * 1.257), y + 7 * math.sin(a * 1.257), 5, 5, n=14), random.choice(("#ffffff", "#ffd9ea", "#fff2a8")))
    ground.fill("Hoa", ellipse(x, y, 4, 4, n=14), "#f6b52e")

# ================================================================ chuẩn bị nhân vật
# Tách trục giữa khỏi cánh quạt để khi quay chỉ cánh bị bóp ngang.
blade = O["CC_Canh"]
hub = blade.copy()
hub.data = blade.data.copy()
hub.name = "CC_TrucTren"
blade.users_collection[0].objects.link(hub)
hub.location.y -= 0.005
for ob, keep in ((blade, lambda n: n[-1] in "TP" and not n.endswith("Tam")), (hub, lambda n: n.endswith(("Tam", "Co", "Mui")))):
    for la in list(ob.data.layers):
        if not keep(la.name):
            ob.data.layers.remove(la)

REST = {ob.name: (tuple(ob.location), tuple(ob.rotation_euler), tuple(ob.scale)) for ob in O}


def key(name, path, idx, frame, delta):
    """Đặt khoá: vị trí tính bằng pixel lệch, góc bằng độ lệch (+ = xoay theo kim đồng hồ), tỉ lệ là hệ số nhân."""
    ob = O[name]
    base = REST[name][{"location": 0, "rotation_euler": 1, "scale": 2}[path]][idx]
    v = {"location": base + delta / PX, "rotation_euler": base + math.radians(delta), "scale": base * delta}[path]
    getattr(ob, path)[idx] = v
    ob.keyframe_insert(path, index=idx, frame=frame)


def move(name, path, idx, *keys):
    for fr, d in keys:
        key(name, path, idx, fr, d)


def sway(name, path, idx, amp, period, phase=0.0, center=0.0, start=1, end=END + 1):
    """Đung đưa qua lại: khoá ở hai biên, Blender tự nội suy mềm."""
    half = period / 2
    fr, sgn = start - phase * period, 1
    while fr <= end + half:
        key(name, path, idx, round(fr), center + sgn * amp)
        fr, sgn = fr + half, -sgn


ROT, LOC, SCL = "rotation_euler", "location", "scale"
X, Y, Z = 0, 1, 2


def blink(names, *frames):
    for n in names:
        for f in frames:
            move(n, SCL, Z, (f - 2, 1), (f, 0.15), (f + 1, 0.15), (f + 4, 1))


# ================================================================ Vợt Bạc: đứng nhìn, nhịp vợt
sway("VB_Ao", SCL, Z, 0.007, 60, 0.0, 1.0)
sway("VB_Nguoi", SCL, Z, 0.007, 60, 0.0, 1.0)
sway("VB_Dau", ROT, Y, 1.6, 76, 0.2)
sway("VB_TocSau", ROT, Y, 1.8, 58, 0.1)
sway("VB_TayPhai", ROT, Y, 0.5, 60, 0.1)
move("VB_TayTrai", ROT, Y, (1, 0), (24, 2), (48, 0), (66, 7), (76, -5), (86, 5), (96, -3), (108, 1), (140, 2.5), (170, 0), (193, 0))
blink(["VB_Mat_Mat"], 34, 108, 158)

# ================================================================ Mochi: vẫy tay rồi nhún nhảy
sway("MC_Dau", ROT, Y, 2.2, 48, 0.0)
sway("MC_TocSau", ROT, Y, 2.0, 48, 0.25)
sway("MC_Ahoge", ROT, Y, 7, 30, 0.1)
sway("MC_TayTrai", ROT, Y, 2.5, 48, 0.1)
move("MC_TayPhai", ROT, Y, (1, 0), (28, 4), (38, -72), (45, -50), (52, -76), (59, -50), (66, -76), (73, -50), (80, -74), (92, 3), (100, 0),
     (112, -22), (124, 0), (136, -22), (148, 0), (160, -14), (172, 0), (193, 0))
arm = O["MC_TayPhai"]                                                     # khi vẫy, tay ra trước đầu
for f, front in ((1, False), (30, True), (90, False)):
    arm.location.y = REST["MC_TayPhai"][0][1] - (0.32 if front else 0)
    arm.keyframe_insert("location", index=1, frame=f)
for fc in arm.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    if fc.data_path == "location":
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
for f0, h in ((100, 60), (124, 66), (148, 44)):                           # ba cú nhún có co giãn
    move("MC_Hong", LOC, Z, (f0, 0), (f0 + 4, -8), (f0 + 12, h), (f0 + 20, -8), (f0 + 23, 0))
    move("MC_Hong", SCL, Z, (f0, 1), (f0 + 4, 0.93), (f0 + 9, 1.04), (f0 + 17, 1.02), (f0 + 20, 0.92), (f0 + 23, 1))
    move("MC_Hong", SCL, X, (f0, 1), (f0 + 4, 1.04), (f0 + 9, 0.98), (f0 + 17, 0.99), (f0 + 20, 1.05), (f0 + 23, 1))
    move("MC_BongDat", SCL, X, (f0 + 4, 1), (f0 + 12, 0.8), (f0 + 20, 1))
blink(["MC_MatTrai", "MC_MatPhai"], 22, 90, 128, 176)

# ================================================================ Chong Chóng: ngó sang, bay lên, đáp xuống
# tốc độ quay (vòng/giây) tăng khi bay
ang = 0.0
for f in range(1, END + 1):
    t = max(0.0, min(1.0, (f - 78) / 22)) * max(0.0, min(1.0, (176 - f) / 26))
    ang += 2 * math.pi * (1.1 + 3.1 * t) / FPS
    c = math.cos(ang)
    key("CC_Canh", SCL, X, f, math.copysign(max(0.22, abs(c)), c))
    key("CC_VetGio", SCL, X, f, 1.0 if f % 4 < 2 else 1.06)
for ob in (O["CC_Canh"], O["CC_VetGio"]):
    act = ob.animation_data.action
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
move("CC_Hong", LOC, Z, (1, 0), (84, 0), (91, -9), (108, 118), (118, 100), (130, 124), (142, 102), (152, 116), (170, -10), (176, 3), (182, 0), (193, 0))
move("CC_Hong", ROT, Y, (1, 0), (88, 0), (108, 5), (124, -3), (140, 4), (156, -1), (172, 0), (193, 0))
move("CC_BongDat", SCL, X, (88, 1), (108, 0.62), (118, 0.68), (130, 0.6), (142, 0.68), (152, 0.62), (170, 1))
sway("CC_Than", SCL, Z, 0.008, 52, 0.0, 1.0)
move("CC_Dau", ROT, Y, (1, 0), (26, -1.5), (50, 2), (78, 0), (90, 4), (106, -5), (122, 2), (138, -3), (154, 1), (172, 4), (180, 0), (193, -1))
move("CC_TayGan", ROT, Y, (1, 0), (40, 2), (80, 0), (92, -4), (106, 48), (116, 34), (126, 52), (136, 36), (146, 50), (158, 28), (172, -3), (182, 0), (193, 1))
move("CC_TayXa", ROT, Y, (1, 0), (40, -2), (80, 0), (92, 4), (106, -46), (116, -32), (126, -50), (136, -34), (146, -48), (158, -26), (172, 3), (182, 0), (193, -1))
move("CC_ChanGan", ROT, Y, (1, 0), (90, 0), (104, 9), (116, -5), (128, 10), (140, -4), (152, 6), (168, 0), (193, 0))
move("CC_ChanXa", ROT, Y, (1, 0), (90, 0), (104, -7), (116, 7), (128, -8), (140, 6), (152, -5), (168, 0), (193, 0))
for eye, a in (("CC_ConNguoiTo", 1.0), ("CC_ConNguoiNho", 0.32)):
    move(eye, LOC, X, (1, 0), (40, 0), (44, 22 * a), (78, 22 * a), (82, -4 * a), (94, -4 * a), (98, 6 * a), (164, 6 * a), (170, 0), (193, 0))
    move(eye, LOC, Z, (1, 0), (40, 0), (44, -14 * a), (78, -14 * a), (82, 34 * a), (94, 34 * a), (98, -36 * a), (164, -36 * a), (170, 0), (193, 0))
blink(["CC_MatTo", "CC_MatNho"], 30, 80, 174, 184)

# ================================================================ mây trôi + máy quay tiến chậm
for n, c in enumerate(clouds):
    REST[c.name] = (tuple(c.location), tuple(c.rotation_euler), tuple(c.scale))
    move(c.name, LOC, X, (1, 0), (END, 50 + 18 * n))
    for fc in c.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
cam = sc.camera
for f, w, cx, cy in ((1, 2700, 1110, 672), (78, 2640, 1118, 682), (108, 2880, 1130, 628), (156, 2860, 1132, 630), (182, 2690, 1130, 672), (END, 2680, 1130, 674)):
    cam.data.ortho_scale = w / PX
    cam.data.keyframe_insert("ortho_scale", frame=f)
    cam.location.x, cam.location.z = cx / PX, -cy / PX
    cam.keyframe_insert("location", frame=f)
for dep, name in ((0.5, "NuiXa"), (0.3, "DoiGiua"), (0.3, "Cay")):              # lớp xa trôi theo máy quay = có chiều sâu
    REST["NEN_" + name] = (tuple(O["NEN_" + name].location), (0, 0, 0), (1, 1, 1))
    move("NEN_" + name, LOC, X, (1, 0), (END, 60 * dep))

# ================================================================ xuất
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.film_transparent = False
out = os.path.join(HERE, "xuat")
os.makedirs(out, exist_ok=True)
sc.frame_set(1)
if MODE == "thu":
    for f in (1, 38, 52, 81, 108, 129, 171, 192):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, "thu", f"khung-{f:03d}.png")
        bpy.ops.render.render(write_still=True)
else:
    im = sc.render.image_settings
    im.media_type = 'VIDEO'
    im.file_format = 'FFMPEG'
    ff = sc.render.ffmpeg
    ff.format, ff.codec = 'MPEG4', 'H264'
    ff.constant_rate_factor = 'HIGH'
    ff.gopsize = 12
    sc.render.filepath = os.path.join(out, "canh-thu.mp4")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "canh-thu.blend"))
    bpy.ops.render.render(animation=True)
print("XONG", MODE)
