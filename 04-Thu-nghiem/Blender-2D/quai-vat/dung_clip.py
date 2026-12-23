"""Clip 6 giây: Grốc tỉnh giấc dưới trăng, gầm lên rồi nện hai nắm đấm xuống đất.

Chạy: blender --background quai-vat.blend --python dung_clip.py -- [thu | video]
"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cong-cu"))
from ve_gp import INK, K, PX, Part, _lin, ellipse, render  # noqa: E402

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "thu"
FPS, END, GAM, NEN = 24, 144, 66, 118                                     # GAM = bắt đầu gầm, NEN = nắm đấm chạm đất
O, sc = bpy.data.objects, bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, END
random.seed(7)

# ================================================================ nền đêm: các lớp xa -> gần
bg = bpy.data.collections.new("Nen")
sc.collection.children.link(bg)
layer = lambda name, depth: Part("NEN_" + name, (700, 700), depth, None, bg)  # noqa: E731
mix = lambda a, b, u: "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - u) + int(b[i:i + 2], 16) * u):02x}" for i in (1, 3, 5))  # noqa: E731

sky = layer("Troi", 12)
for i in range(40):
    y = -700 + i * 50
    sky.fill("Nen", [K(-1700, y), K(3100, y), K(3100, 2000), K(-1700, 2000)], mix("#10142f", "#4a5b9c", i / 39))
for _ in range(90):
    r = random.uniform(1.5, 5)
    sky.fill("Sao", ellipse(random.uniform(-1500, 2900), random.uniform(-600, 800), r, r, n=12), "#dfe6ff", random.uniform(0.4, 1))
moon = layer("Trang", 11)
for r, o in ((800, 0.10), (730, 0.14), (665, 0.2)):
    moon.fill("Quang", ellipse(700, 640, r, r), "#b9c6f5", o)
moon.fill("Nen", ellipse(700, 640, 610, 610, n=140), "#eef0dc")
for x, y, r in ((330, 420, 60), (1120, 330, 84), (1200, 720, 46), (240, 760, 40), (900, 150, 44), (520, 160, 30)):
    moon.fill("Nen", ellipse(x, y, r, r * 0.92), "#d6dac9")


def peaks(part, y0, amp, step, color):
    pts, x = [K(-1700, 2000), K(-1700, y0)], -1700
    while x < 3100:
        x += random.uniform(0.6, 1.4) * step
        pts.append(K(x, y0 - random.uniform(0.35, 1) * amp))
        x += random.uniform(0.5, 1.1) * step
        pts.append(K(x, y0 + random.uniform(-0.15, 0.2) * amp))
    part.fill("Nen", pts + [K(3400, 2000)], color)


far, mid = layer("NuiXa", 10), layer("DaGan", 9)
peaks(far, 1180, 330, 170, "#37477f")
peaks(mid, 1290, 230, 110, "#232c58")
ground = layer("Dat", 7)
ground.fill("Nen", [K(-1700, 1330), (-600, 1306), (700, 1322), (1900, 1304), K(3100, 1330), K(3100, 2100), K(-1700, 2100)], "#2f3a52")
ground.fill("Nen", [K(-1700, 1450), (-400, 1424), (700, 1440), (1800, 1420), K(3100, 1450), K(3100, 2100), K(-1700, 2100)], "#263044")
for _ in range(46):
    x, y = random.uniform(-900, 2300), random.uniform(1340, 1540)
    w = random.uniform(14, 40)
    ground.fill("Da", [K(x - w, y), K(x - w * 0.5, y - w * 0.5), K(x + w * 0.4, y - w * 0.6), K(x + w, y)], random.choice(("#3d4a66", "#1d2536", "#465576")))
for x, s in ((-430, 1.2), (-330, 0.8), (1790, 1.0), (1880, 1.4), (-900, 1.0), (2320, 1.1)):          # tinh thể mọc dưới đất
    for dx, h, w in ((-26, 90, 26), (28, 110, 28), (0, 170, 36)):
        a, b = x + dx * s, 1392
        tip = K(a + dx * s * 0.9, b - h * s)
        ground.fill("Gem", [K(a - w * s / 2, b), K(a - w * s * 0.6 + dx * 0.5, b - h * s * 0.66), tip, K(a + w * s * 0.6 + dx * 0.5, b - h * s * 0.66), K(a + w * s / 2, b)], "#2f9e5c")
        ground.fill("Gem", [K(a - w * s / 2, b), K(a - w * s * 0.6 + dx * 0.5, b - h * s * 0.66), tip, K(a, b)], "#7df05a")

# ================================================================ khoá chuyển động
REST = {ob.name: (tuple(ob.location), tuple(ob.rotation_euler), tuple(ob.scale)) for ob in O}
ROT, LOC, SCL = "rotation_euler", "location", "scale"
X, Y, Z = 0, 1, 2


def move(name, path, idx, *keys):
    """Vị trí = pixel lệch, góc = độ lệch (+ theo kim đồng hồ), tỉ lệ = hệ số nhân."""
    ob = O[name]
    base = REST[name][(LOC, ROT, SCL).index(path)][idx]
    for fr, d in keys:
        getattr(ob, path)[idx] = {LOC: base + d / PX, ROT: base + math.radians(d), SCL: base * d}[path]
        ob.keyframe_insert(path, index=idx, frame=fr)


def both(name, *keys):
    """Hai tay đối xứng: + = dang ra ngoài / giơ lên."""
    move(name + "Trai", ROT, Y, *keys)
    move(name + "Phai", ROT, Y, *[(f, -d) for f, d in keys])


hits = [(1, -34), (17, -26), (32, -36), (46, 6), (54, -26), (GAM, -58), (GAM + 7, 34), (100, 26), (108, 20), (112, 40), (NEN, -70), (NEN + 7, -14), (NEN + 14, -26), (END, -20)]
move("QV_Than", LOC, Z, *hits)
move("QV_Than", SCL, X, (1, 1.02), (17, 1.0), (32, 1.02), (46, 0.99), (GAM, 1.05), (GAM + 7, 0.97), (100, 0.98), (112, 0.96), (NEN, 1.07), (NEN + 7, 0.99), (END, 1.0))
move("QV_Than", SCL, Z, (1, 0.985), (17, 1.0), (32, 0.98), (46, 1.01), (GAM, 0.95), (GAM + 7, 1.05), (100, 1.03), (112, 1.06), (NEN, 0.93), (NEN + 7, 1.01), (END, 1.0))
# nắm đấm chống đất: bù lại phần thân lên xuống
planted = [(f, -d) for f, d in hits if f <= GAM]
for s in ("Trai", "Phai"):
    move("QV_BapTay" + s, LOC, Z, *planted, (GAM + 7, 0), (112, 0), (NEN, 60), (NEN + 7, 14), (NEN + 14, 26), (END, 20))
both("QV_BapTay", (1, 0), (46, 0), (GAM, -4), (GAM + 8, 30), (84, 24), (92, 31), (100, 26), (112, 118), (NEN - 3, 60), (NEN, 0), (END, 0))
both("QV_CangTay", (1, 0), (46, 0), (GAM, 4), (GAM + 8, 34), (84, 28), (92, 35), (100, 30), (112, 34), (NEN - 3, 20), (NEN, 0), (END, 0))
both("QV_BanTay", (1, 0), (GAM, 0), (GAM + 9, 26), (100, 22), (112, -20), (NEN, 0), (END, 0))
move("QV_Dau", LOC, Z, (1, -46), (17, -40), (32, -48), (46, 0), (56, 0), (GAM, -40), (GAM + 7, 40), (100, 34), (112, 30), (NEN, -36), (NEN + 8, 0), (END, 0))
move("QV_Dau", ROT, Y, (1, 5), (17, 4), (32, 6), (44, -4), (54, 3), (GAM, 0), (GAM + 6, -5), (78, 4), (84, -4), (90, 4), (96, -2), (104, 0), (NEN, 0), (END, -2))
move("QV_Duoi", ROT, Y, (1, 0), (20, 3), (40, -3), (56, 5), (GAM + 4, -9), (82, 6), (96, -6), (112, 8), (NEN, -8), (130, 4), (END, 0))
for s, d in (("Trai", 1), ("Phai", -1)):
    move("QV_Tai" + s, ROT, Y, *[(f, d * a) for f, a in ((1, -16), (30, -14), (34, -20), (40, 8), (48, 0), (GAM, 4), (GAM + 5, -22), (80, -12), (90, -20), (104, -2), (NEN, 10), (NEN + 6, -8), (END, 0))])


def smooth_prop(name, constant, *keys):
    h = O["QV_Dau"]
    for f, v in keys:
        h[name] = v
        h.keyframe_insert(f'["{name}"]', frame=f)
    if constant:
        for fc in h.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            if fc.data_path == f'["{name}"]':
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


smooth_prop("bieu_cam", True, (1, 5), (34, 3), (37, 5), (39, 1), (GAM - 6, 2), (NEN + 12, 1), (NEN + 20, 5), (NEN + 22, 1))
smooth_prop("ham", False, (1, 0.0), (17, 0.1), (32, 0.0), (GAM - 2, 0.0), (GAM + 5, 1.0), (74, 0.86), (78, 1.0), (83, 0.86), (88, 1.0), (93, 0.88), (98, 0.96), (108, 0.25), (112, 0.5), (NEN, 0.8), (NEN + 8, 0.0), (END, 0.05))

# ================================================================ hiệu ứng vẽ từng khung
fx = Part("QV_TiengGam", (700, 760), 0.05, None, bg)
fx.layer("Net")
for f in range(GAM + 4, 102):
    fx.cur = f
    for k in range(3):                                                      # vòng sóng âm toả ra
        u = ((f - GAM - 4) / 13 + k / 3) % 1
        if (f - GAM - 4) / 13 < k / 3 - 0.01 or (f > 92 and u < (f - 92) / 12):
            continue
        r = 330 + 900 * u
        for a0 in (-62, -8, 118, 172):
            arc = [(700 + r * 1.15 * math.cos(math.radians(a0 + s * 12.5)), 770 + r * 0.9 * math.sin(math.radians(a0 + s * 12.5))) for s in range(6)]
            fx.line("Net", arc, 22 * (1 - u) + 5, "#e2ffc0", (0.05, 0.05), 0.85 * (1 - u) ** 0.8)
fx.cur = 102
fx.layer("Net")
dust = Part("QV_Bui", (700, 1400), 0.03, None, bg)
dust.layer("Nut")
dust.layer("Nen")
dust.layer("Net")
bits = [(sx, random.uniform(-24, 24) + (9 if sx > 700 else -8), random.uniform(-62, -24), random.uniform(20, 52), random.uniform(-25, 25)) for sx in (250, 1150) for _ in range(11)]
puff = [(sx, d * random.uniform(4, 34), random.uniform(-13, -1), random.uniform(60, 125)) for sx in (250, 1150) for d in (-1, 1) for _ in range(6)]
for f in range(NEN, END + 1):
    dust.cur = f
    n = f - NEN
    for sx in (250, 1150):                                                  # vết nứt đất
        for a, ln in ((-1, 330), (-0.55, 190), (0.55, 190), (1, 330)):
            g = min(1, (n + 1) / 4) * ln
            dust.line("Nut", [K(sx, 1408), K(sx + a * g * 0.35, 1424 + 14 * abs(a)), K(sx + a * g * 0.6, 1412 + 10 * abs(a)), K(sx + a * g, 1430 + 16 * abs(a))], 15, INK, (1, 0.05))
    for sx, vx, vy, r in puff:
        t = 1 - math.exp(-n / 7)
        o = max(0, 0.85 * (1 - n / 26))
        if o > 0.02:
            dust.fill("Nen", ellipse(sx + vx * 14 * t, 1404 + vy * 14 * t, r * (0.5 + 1.1 * t), r * (0.45 + 0.9 * t), n=28), "#8d97b8", o)
    for sx, vx, vy, r, w in bits:
        y = 1390 + vy * n + 1.9 * n * n
        if y < 1420 and n:
            a = math.radians(w * n)
            p = [K(sx + vx * n + r * k * math.cos(a + i * 1.257), y + r * k * math.sin(a + i * 1.257)) for i, k in enumerate((1, 0.8, 1.05, 0.75, 0.95))]
            dust.fill("Nen", p, "#465576")
            dust.outline("Net", p, 6)

# ================================================================ máy quay
cam = sc.camera
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
for f in range(1, END + 1):
    def lerp(*ks):
        for (f0, a), (f1, b) in zip(ks, ks[1:]):
            if f <= f1:
                u = max(0, (f - f0) / (f1 - f0))
                u = u * u * (3 - 2 * u)
                return a + (b - a) * u
        return ks[-1][1]
    w = lerp((1, 1750), (40, 1700), (58, 2350), (GAM, 2250), (GAM + 7, 2700), (100, 2620), (112, 3250), (NEN, 2820), (END, 2700))
    cx = lerp((1, 700), (END, 716))
    cy = lerp((1, 700), (40, 700), (58, 760), (GAM + 7, 730), (100, 740), (112, 590), (NEN, 780), (END, 770))
    sh = (13 if GAM + 3 <= f <= 98 else 0) + (52 * math.exp(-(f - NEN) / 5) if f >= NEN else 0)
    cam.data.ortho_scale = w / PX
    cam.data.keyframe_insert("ortho_scale", frame=f)
    cam.location.x = (cx + sh * math.sin(f * 2.3)) / PX
    cam.location.z = -(cy + sh * math.cos(f * 2.9)) / PX
    cam.keyframe_insert("location", frame=f)

# ================================================================ xuất
sc.render.film_transparent = False
out = os.path.join(HERE, "xuat")
os.makedirs(out, exist_ok=True)
if MODE == "thu":
    for i, f in enumerate((1, 35, 48, 66, 74, 88, 106, 112, 115, 118, 124, 144)):
        sc.frame_set(f)
        sc.render.resolution_percentage = 34
        render(os.path.join(sys.argv[-1], f"qv{i:02d}.png"), False)
else:
    sc.frame_set(1)
    im = sc.render.image_settings
    im.media_type = 'VIDEO'
    im.file_format = 'FFMPEG'
    ff = sc.render.ffmpeg
    ff.format, ff.codec, ff.constant_rate_factor, ff.gopsize = 'MPEG4', 'H264', 'HIGH', 12
    sc.render.filepath = os.path.join(out, "quai-vat.mp4")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "quai-vat-clip.blend"))
    bpy.ops.render.render(animation=True)
print("XONG", MODE)
