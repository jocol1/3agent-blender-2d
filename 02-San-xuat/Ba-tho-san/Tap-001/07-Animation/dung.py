"""Dựng tập phim.

  blender -b khoi-dau-2D.blend --python dung.py -- thoai                     xuất lời thoại + thời lượng dự kiến (02-Phan-canh/thoai.json)
  blender -b khoi-dau-2D.blend --python dung.py -- dung C01 [C02...]          dựng file cảnh .blend
  blender -b C01.blend --python dung.py -- render <thư mục ảnh> <danh sách khung .json> [phần trăm]
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ARG = sys.argv[sys.argv.index("--") + 1:]

if ARG[0] == "render":
    from mathutils import Vector
    sc = bpy.context.scene
    GP = [o for o in bpy.data.objects if o.type == 'GREASEPENCIL']
    sc.grease_pencil_settings.aa_samples = 4

    def bo_ngoai_hinh():
        """Tắt nét vẽ nằm ngoài khung máy quay: nhanh gấp đôi, hình không đổi."""
        c = sc.camera
        w = c.data.ortho_scale / 2 + .4
        h = w * .5625 + .4
        dg = bpy.context.evaluated_depsgraph_get()
        for o in GP:
            e = o.evaluated_get(dg)
            P = [e.matrix_world @ Vector(b) for b in e.bound_box]
            x, z = [q.x for q in P], [q.z for q in P]
            ngoai = max(x) < c.location.x - w or min(x) > c.location.x + w or max(z) < c.location.z - h or min(z) > c.location.z + h or max(x) - min(x) < 1e-4
            if o.hide_render != ngoai:
                o.hide_render = ngoai

    out, frames = ARG[1], json.load(open(ARG[2]))
    r = bpy.context.scene.render
    r.resolution_percentage = int(ARG[3]) if len(ARG) > 3 else 100
    bpy.context.scene.eevee.taa_render_samples = 8
    r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.quality = 'JPEG', 'RGB', 93
    os.makedirs(out, exist_ok=True)
    for f in frames:
        p = os.path.join(out, f"{f:05d}.jpg")
        if os.path.exists(p):
            continue
        bpy.context.scene.frame_set(f)
        bo_ngoai_hinh()
        r.filepath = p
        bpy.ops.render.render(write_still=True)
    print("XONG", len(frames), flush=True)
    sys.exit(0)

sys.path.insert(0, HERE)
import xuong  # noqa: E402
from canh import CANH  # noqa: E402

PC = os.path.join(xuong.TAP, "02-Phan-canh")
OUT = os.path.join(xuong.TAP, "07-Animation", "Canh")
os.makedirs(OUT, exist_ok=True)
if ARG[0] == "thoai":
    al = {}
    for k, fn in CANH.items():
        S = fn()
        al[k] = S.info()
        print(k, f"{S.t / 24:6.1f}s", "lời", len(S.loi), "thiếu giọng", S.thieu, flush=True)
    json.dump(al, open(os.path.join(PC, "thoai.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("TỔNG", round(sum(v["cuoi"] for v in al.values()) / 24 / 60, 2), "phút")
else:
    for k in ARG[1:2]:  # mỗi tiến trình chỉ dựng một cảnh, dựng nối tiếp sẽ trùng tên đối tượng
        S = CANH[k]()
        S._dong()
        json.dump(S.info(), open(os.path.join(PC, k + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        S.dung(os.path.join(OUT, k + ".blend"))
        print("DUNG", k, S.t, "khung, thiếu giọng", S.thieu, flush=True)
