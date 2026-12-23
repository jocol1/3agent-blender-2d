"""Bộ vẽ Grease Pencil dùng chung: toạ độ pixel (y hướng xuống) -> đối tượng 2D trong Blender."""
import math

import bpy

PX = 200.0            # số pixel cho 1 đơn vị Blender
INK = "#14110f"
_mats = {}


class Path(list):
    """Danh sách điểm đã lấy mẫu dày, không làm mượt lại."""


def K(x, y):
    """Điểm góc nhọn."""
    return (x, y, 1)


def _lin(hexcol):
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]


def material(color, fill):
    key = ("F" if fill else "S") + color
    if key not in _mats:
        m = bpy.data.materials.new(("Mau " if fill else "Net ") + color)
        bpy.data.materials.create_gpencil_data(m)
        g = m.grease_pencil
        g.show_fill, g.show_stroke = fill, not fill
        g.fill_color = g.color = (*_lin(color), 1)
        _mats[key] = m
    return _mats[key]


def smooth(pts, closed=False, step=3.0):
    """Đường cong mượt đi qua mọi điểm; K() giữ góc nhọn."""
    if isinstance(pts, Path):
        return pts
    n = len(pts)
    out = Path()

    def tangent(i, j, d):
        """Hướng tiếp tuyến tại điểm i cho đoạn i-j (d = +1 đi ra, -1 đi vào)."""
        ends = not closed and i in (0, n - 1)
        if len(pts[i]) > 2 or ends:
            a, b = (pts[i], pts[j]) if d > 0 else (pts[j], pts[i])
        else:
            a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        return dx / ln, dy / ln

    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        p, q = pts[i], pts[j]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        t0, t1 = tangent(i, j, 1), tangent(j, i, -1)
        k = max(2, int(ln / step))
        for s in range(k):
            t = s / k
            h1, h2 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t
            h3, h4 = -2 * t**3 + 3 * t**2, t**3 - t**2
            out.append(tuple(h1 * p[a] + h2 * ln * t0[a] + h3 * q[a] + h4 * ln * t1[a] for a in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1][:2]))
    return out


def ellipse(cx, cy, rx, ry, rot=0, n=72):
    r = math.radians(rot)
    return Path((cx + rx * math.cos(a) * math.cos(r) - ry * math.sin(a) * math.sin(r),
                 cy + rx * math.cos(a) * math.sin(r) + ry * math.sin(a) * math.cos(r))
                for a in (2 * math.pi * i / n for i in range(n)))


def tube(center, widths, cap0=True, cap1=True):
    """Ống mềm (tay, ngón, dây) quanh một đường tâm; widths nội suy đều theo chiều dài."""
    c = smooth(center)
    n = len(c)
    left, right, info = [], [], []
    for i, (x, y) in enumerate(c):
        a, b = c[max(0, i - 1)], c[min(n - 1, i + 1)]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        f = i / (n - 1) * (len(widths) - 1)
        k = min(int(f), len(widths) - 2)
        w = (widths[k] + (widths[k + 1] - widths[k]) * (f - k)) / 2
        left.append((x - math.sin(ang) * w, y + math.cos(ang) * w))
        right.append((x + math.sin(ang) * w, y - math.cos(ang) * w))
        info.append((x, y, ang, w))

    def cap(i, start):
        x, y, ang, w = info[i]
        base = ang + (-math.pi / 2 if start else math.pi / 2)
        return [(x + w * math.cos(base - math.pi * s / 10), y + w * math.sin(base - math.pi * s / 10))
                for s in range(1, 10)]

    return Path(left + (cap(-1, False) if cap1 else []) + right[::-1] + (cap(0, True) if cap0 else []))


class Part:
    """Một bộ phận nhân vật = một đối tượng Grease Pencil có tâm xoay riêng."""

    def __init__(self, name, pivot, depth, parent=None, collection=None):
        self.pivot = pivot
        self.gp = bpy.data.grease_pencils.new(name)
        self.ob = bpy.data.objects.new(name, self.gp)
        self.ob.use_grease_pencil_lights = False
        self.ob.location = (pivot[0] / PX, depth, -pivot[1] / PX)
        (collection or bpy.context.scene.collection).objects.link(self.ob)
        self.slots = {}
        self.draws = {}
        self.layers = {}
        self.cur = 1                   # khung hình đang vẽ (mỗi biểu cảm một khung)
        if parent is not None:
            attach(self.ob, parent)

    def layer(self, name, mask=None):
        if name not in self.layers:
            la = self.gp.layers.new(name)
            la.use_lights = False
            if mask:
                la.use_masks = True
                la.mask_layers.add(self.gp.layers[mask])
            self.layers[name] = la
        key = (name, self.cur)
        if key not in self.draws:
            self.draws[key] = self.layers[name].frames.new(self.cur).drawing
        return self.draws[key]

    def seal(self, count):
        """Lớp nào không có nét ở khung nào thì chèn khung trống, tránh giữ hình của khung trước."""
        for name, la in self.layers.items():
            for n in range(1, count + 1):
                if (name, n) not in self.draws:
                    self.draws[(name, n)] = la.frames.new(n).drawing

    def _add(self, layer, pts, color, fill, radii, closed, opacity=1.0):
        mat = material(color, fill)
        if mat.name not in self.slots:
            self.gp.materials.append(mat)
            self.slots[mat.name] = len(self.gp.materials) - 1
        d = self.layer(layer)
        d.add_strokes([len(pts)])
        s = d.strokes[-1]
        s.cyclic = closed
        s.material_index = self.slots[mat.name]
        if fill:                       # Blender 5.3: hình tô cần fill_id riêng
            s.fill_id = len(d.strokes)
            s.hide_stroke = True
        s.fill_opacity = opacity
        for p, (x, y), r in zip(s.points, pts, radii):
            p.position = ((x - self.pivot[0]) / PX, 0, -(y - self.pivot[1]) / PX)
            p.radius = r / PX
            p.opacity = opacity

    def fill(self, layer, pts, color, opacity=1.0):
        pts = smooth(pts, True)
        self._add(layer, pts, color, True, [1] * len(pts), True, opacity)

    def outline(self, layer, pts, width=9.0, color=INK, vary=0.32):
        """Viền kín, đậm hơn ở phía dưới-phải như nét bút lông."""
        pts = smooth(pts, True)
        n = len(pts)
        area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
        sg = 1 if area > 0 else -1
        rad = []
        for i in range(n):
            a, b = pts[i - 4], pts[(i + 4) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy) or 1
            rad.append(width / 2 * (1 + vary * (0.5 * sg * dy / ln - 0.85 * sg * dx / ln)))
        rad = [sum(rad[(i + k) % n] for k in range(-5, 6)) / 11 for i in range(n)]
        self._add(layer, pts, color, False, rad, True)

    def line(self, layer, pts, width=6.0, color=INK, taper=(0.15, 0.15), opacity=1.0):
        """Nét hở, thon ở hai đầu. taper = độ dày còn lại ở đầu và cuối."""
        pts = smooth(pts)
        n = len(pts)
        rad = []
        for i in range(n):
            t = i / max(1, n - 1)
            e = (taper[0] + (1 - taper[0]) * min(1, t / 0.4) ** 0.8) * (taper[1] + (1 - taper[1]) * min(1, (1 - t) / 0.4) ** 0.8)
            rad.append(width / 2 * e)
        self._add(layer, pts, color, False, rad, False, opacity)

    def shape(self, pts, color, width=9.0, group=""):
        """Khối cơ bản: nền màu + viền. Bóng/sáng vẽ sau vào lớp 'Bong'+group sẽ tự cắt theo nền."""
        pts = smooth(pts, True)
        self.layer("Nen" + group)
        self.layer("Bong" + group, mask="Nen" + group)
        self.layer("Net" + group)
        self.fill("Nen" + group, pts, color)
        self.outline("Net" + group, pts, width)

    def union(self, pieces, color, width=8.0, group=""):
        """Nhiều mảnh gộp thành một khối với một viền chung (bàn tay, nơ dây giày)."""
        self.layer("Vien" + group)
        self.layer("Nen" + group)
        self.layer("Bong" + group, mask="Nen" + group)
        self.layer("Net" + group)
        for p in pieces:
            p = smooth(p, True)
            self.fill("Vien" + group, p, INK)
            self.outline("Vien" + group, p, width * 1.7, vary=0.2)
            self.fill("Nen" + group, p, color)

    def hatch(self, layer, lines, width=3.2, color=INK, opacity=1.0):
        for ln in lines:
            self.line(layer, ln, width, color, (0.9, 0.05), opacity)


def attach(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def empty(name, pivot, parent=None, collection=None):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.25
    ob.location = (pivot[0] / PX, 0, -pivot[1] / PX)
    (collection or bpy.context.scene.collection).objects.link(ob)
    if parent is not None:
        attach(ob, parent)
    return ob


def setup_scene(center, height_px, size=(1600, 2000), bg="#fdf3e7"):
    s = bpy.context.scene
    cam = bpy.data.objects.get("Camera")
    if cam is None:
        cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
        s.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = height_px / PX
    cam.location = (center[0] / PX, -10, -center[1] / PX)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y = size
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    if s.world is None:
        s.world = bpy.data.worlds.new("World")
    node = next((n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if node:
        node.inputs[0].default_value = (*_lin(bg), 1)
        node.inputs[1].default_value = 1
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'


def render(path, transparent):
    s = bpy.context.scene
    s.render.film_transparent = transparent
    s.render.filepath = path
    for ob in bpy.data.objects:        # thanh trượt mới tạo: ép driver tính lại, nếu không mặt sẽ trống
        ob.update_tag()
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- biểu cảm: mỗi khung hình là một nét mặt
BIEU_CAM = ("binh-thuong", "vui", "diu-dang", "buon", "khoc", "gian", "ngac-nhien", "lo-lang", "trung-don", "choang")
KHAU_HINH = ("A", "E", "I", "O", "M")
NHAM = 11
MOUTH, TONGUE, TEAR = "#6b1a22", "#ea6474", "#8fd3ff"


def _driver(ob, path, index, expr, variables):
    fc = ob.driver_add(path, index) if index >= 0 else ob.driver_add(path)
    dr = fc.driver
    dr.type = 'SCRIPTED'
    for name, (target, prop) in variables.items():
        v = dr.variables.new()
        v.name = name
        v.targets[0].id = target
        v.targets[0].data_path = f'["{prop}"]'
    dr.expression = expr


def _pick_frame(ob, expr, variables):
    m = ob.modifiers.new("ChonHinh", 'GREASE_PENCIL_TIME')
    m.mode = 'FIX'
    _driver(ob, 'modifiers["ChonHinh"].offset', -1, expr, variables)


def face_controls(head):
    """Ba thanh trượt trên xương đầu: bieu_cam 1-10, mieng 0-5 (0 = theo biểu cảm), nham 0-1."""
    for name, val, hi in (("bieu_cam", 1, 10), ("mieng", 0, 5), ("nham", 0, 1)):
        head[name] = val
        head.id_properties_ui(name).update(min=1 if name == "bieu_cam" else 0, max=hi)


def face_part(part, head, kind):
    """kind: mat (mắt, có khung nhắm) | mieng (có khẩu hình) | phu (lông mày, nước mắt...)."""
    count, expr = {"mat": (NHAM, "11 if n > 0 else e"), "mieng": (15, "10 + m if m > 0 else e"), "phu": (10, "e")}[kind]
    part.seal(count)
    v = {"e": (head, "bieu_cam")}
    if kind == "mat":
        v["n"] = (head, "nham")
    if kind == "mieng":
        v["m"] = (head, "mieng")
    _pick_frame(part.ob, expr, v)


def spiral(cx, cy, r, turns=2.2, ratio=1.0):
    n = int(turns * 26)
    return Path((cx + r * i / n * math.cos(i / n * turns * 2 * math.pi), cy + r * ratio * i / n * math.sin(i / n * turns * 2 * math.pi)) for i in range(n + 1))


def spin(pts, ang, dx=0, dy=0):
    """Xoay một nét quanh tâm của nó (độ, + = theo kim đồng hồ) rồi dời."""
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + (p[0] - cx) * c - (p[1] - cy) * s + dx, cy + (p[0] - cx) * s + (p[1] - cy) * c + dy, *p[2:]) for p in pts]


def open_mouth(p, pts, width, teeth=0.0, tongue=0.0):
    """Miệng mở: khoang tối, răng trên (teeth = phần chiều cao), lưỡi dưới."""
    pts = smooth(pts, True)
    p.shape(pts, MOUTH, width, "M")
    xs, ys = [a for a, _ in pts], [b for _, b in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if tongue:
        p.fill("BongM", ellipse((x0 + x1) / 2, y1, (x1 - x0) * 0.34, (y1 - y0) * tongue), TONGUE)
    if teeth:
        h = y0 + (y1 - y0) * teeth
        p.fill("BongM", [K(x0 - 5, y0 - 5), K(x1 + 5, y0 - 5), K(x1 + 5, h), K(x0 - 5, h)], "#ffffff")


def clenched(p, pts, width, n=4):
    """Nghiến răng."""
    pts = smooth(pts, True)
    p.shape(pts, "#ffffff", width, "M")
    xs, ys = [a for a, _ in pts], [b for _, b in pts]
    x0, x1, ym = min(xs), max(xs), (min(ys) + max(ys)) / 2
    p.line("BongM", [(x0, ym), (x1, ym)], width * 0.5, taper=(1, 1))
    for i in range(1, n + 1):
        x = x0 + (x1 - x0) * i / (n + 1)
        p.line("BongM", [(x, min(ys)), (x, max(ys))], width * 0.5, taper=(1, 1))


def drop(cx, cy, r):
    """Giọt nước (mồ hôi, nước mắt)."""
    return [K(cx, cy - r * 1.9), (cx + r * 0.85, cy - r * 0.2), (cx + r * 0.7, cy + r * 0.75), (cx, cy + r * 1.05), (cx - r * 0.7, cy + r * 0.75), (cx - r * 0.85, cy - r * 0.2)]


# ---------------------------------------------------------------- khớp gập (khuỷu tay, đầu gối)
def bend(part, start, joint, end, soft, lo, hi, step=5):
    """Cho tay/chân liền khối gập được ở `joint`.

    Vẽ sẵn mỗi góc một khung hình; thuộc tính "gap" (độ, + = theo kim đồng hồ) chọn khung.
    Bộ phận con (giày, bàn tay, vợt) được chuyển sang xương khớp nên đi theo đúng góc.
    """
    import numpy as np
    ob = part.ob
    ob["gap"] = 0.0
    ob.id_properties_ui("gap").update(min=lo, max=hi)

    def unit(a, b):
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        return (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    u, w = unit(start, joint), unit(joint, end)
    dx, dy = unit((0, 0), (u[0] + w[0], u[1] + w[1]))
    jx, jz = (joint[0] - part.pivot[0]) / PX, -(joint[1] - part.pivot[1]) / PX
    angles = list(range(lo, hi + 1, step))
    for la in part.layers.values():
        d = la.frames[0].drawing
        n = len(d.attributes["position"].data)
        base = np.zeros(n * 3, dtype=np.float32)
        d.attributes["position"].data.foreach_get("vector", base)
        base = base.reshape(-1, 3)
        x, z = base[:, 0] - jx, base[:, 2] - jz
        t = np.clip(((x * dx - z * dy) * PX + soft) / (2 * soft), 0, 1)
        t = t * t * (3 - 2 * t)
        for k in range(len(angles), 0, -1):
            dr = d if k == 1 else la.frames.copy(1, k).drawing
            a = math.radians(angles[k - 1]) * t
            out = base.copy()
            out[:, 0] = jx + x * np.cos(a) + z * np.sin(a)
            out[:, 2] = jz - x * np.sin(a) + z * np.cos(a)
            dr.attributes["position"].data.foreach_set("vector", out.ravel())
            dr.tag_positions_changed()
    idx = f"round((min(max(a, {lo}), {hi}) - ({lo})) / {step})"
    _pick_frame(ob, "1 + " + idx, {"a": (ob, "gap")})
    kids = list(ob.children)
    kh = empty(ob.name + "_Khop", joint, ob, ob.users_collection[0])
    for c in kids:
        attach(c, kh)
    _driver(kh, "rotation_euler", 1, f"radians({lo} + {step} * {idx})", {"a": (ob, "gap")})
    return kh


# ---------------------------------------------------------------- khung chung cho một nhân vật
def begin(coll_name, prefix, root_px, hips_px):
    """Dọn cảnh, tạo collection + khung xương rỗng. Trả về (collection, gốc, hông, hàm tạo bộ phận)."""
    for ob in list(bpy.data.objects):
        if ob.type != 'CAMERA':
            bpy.data.objects.remove(ob, do_unlink=True)
    col = bpy.data.collections.new(coll_name)
    bpy.context.scene.collection.children.link(col)
    root = empty(prefix + "_Goc", root_px, None, col)
    hips = empty(prefix + "_Hong", hips_px, root, col)
    return col, root, hips, lambda name, pivot, depth, parent: Part(prefix + "_" + name, pivot, depth, parent, col)


def finish(folder, name, center, height_px, size=(1600, 2000)):
    """Đặt máy quay, lưu .blend, xuất ảnh có nền và ảnh trong suốt."""
    import os
    setup_scene(center, height_px, size)
    bpy.context.scene.frame_set(1)
    out = os.path.join(folder, "hinh")
    os.makedirs(out, exist_ok=True)
    bpy.context.scene.render.filepath = "//hinh/"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, name + ".blend"))
    render(os.path.join(out, "xem-truoc.png"), False)
    render(os.path.join(out, "mau-chuan.png"), True)
    print("XONG", name, len(bpy.data.objects), "doi tuong")
