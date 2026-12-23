"""Ghép Vợt Bạc, Chong Chóng, Mochi vào một cảnh 16:9 để so phong cách và tỉ lệ.

Chạy sau khi đã vẽ ba nhân vật: blender --background khoi-dau-2D.blend --python ghep_doi.py
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cong-cu"))
from ve_gp import PX, finish  # noqa: E402

for ob in list(bpy.data.objects):
    if ob.type != 'CAMERA':
        bpy.data.objects.remove(ob, do_unlink=True)

GROUND = 1355
# file, collection, đối tượng gốc, x trên cảnh (px), tỉ lệ, độ sâu
TEAM = [("vot-bac", "Vot Bac", "VB_Goc", 480, 1.0, 1.5),
        ("chong-chong", "Chong Chong", "CC_Goc", 1290, 0.95, 0.0),
        ("mochi", "Mochi", "MC_Goc", 1960, 0.84, -1.5)]
for name, coll, root, x, scale, depth in TEAM:
    with bpy.data.libraries.load(os.path.join(HERE, "..", name, name + ".blend"), link=False) as (src, dst):
        dst.collections = [coll]
    bpy.context.scene.collection.children.link(dst.collections[0])
    ob = bpy.data.objects[root]
    ob.location = (x / PX, depth, -GROUND / PX)
    ob.scale = (scale, scale, scale)

finish(HERE, "doi-ba-nguoi", (1110, 690), 2560, (2560, 1440))
