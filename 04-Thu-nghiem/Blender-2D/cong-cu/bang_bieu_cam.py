"""Xuất ảnh từng biểu cảm + khẩu hình + thử gập khớp của một nhân vật đang mở.

blender --background <nhan-vat>.blend --python bang_bieu_cam.py -- <thư mục ra> <CC|VB|MC>
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ve_gp import BIEU_CAM, KHAU_HINH, PX  # noqa: E402

out, C = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out, exist_ok=True)
O, sc = bpy.data.objects, bpy.context.scene
head = O[C + "_Dau"]
cx, cy, w = {"CC": (580, 400, 760), "VB": (570, 160, 400), "MC": (500, 930, 640)}[C]
cam = sc.camera
full = (cam.location.x, cam.location.z, cam.data.ortho_scale)
sc.render.resolution_x = sc.render.resolution_y = 480
sc.render.film_transparent = False


def shot(name):
    head.update_tag()
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)


bad = [(ob.name, d.data_path) for ob in O if ob.animation_data for d in ob.animation_data.drivers if not d.driver.is_valid or not d.driver.is_simple_expression]
print("DRIVER LOI:", bad)
cam.data.ortho_scale = w / PX
cam.location.x, cam.location.z = cx / PX, -cy / PX
for i, n in enumerate(BIEU_CAM, 1):
    head["bieu_cam"] = i
    shot(f"{i:02d}-{n}")
head["bieu_cam"], head["nham"] = 1, 1
shot("11-nham-mat")
head["nham"] = 0
for i, n in enumerate(KHAU_HINH, 1):
    head["mieng"] = i
    shot(f"{11 + i}-noi-{n}")
head["mieng"] = 0

limbs = [ob for ob in O if "gap" in ob.keys()]
if limbs:
    cam.location.x, cam.location.z, cam.data.ortho_scale = full
    for k, a in enumerate((-90, -45, 45, 90)):
        for ob in limbs:
            ob["gap"] = float(a)
            ob.update_tag()
        shot(f"2{k}-gap{a:+d}")
print("XONG", C)
