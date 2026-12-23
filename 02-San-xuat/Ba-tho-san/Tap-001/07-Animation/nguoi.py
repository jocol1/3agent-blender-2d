"""Bộ tạo nhân vật phụ cho Tập 1: dân làng, trẻ con, người thổi sáo, chuột hiệp sĩ, mèo.

Cùng nét mực, cùng bộ biểu cảm (10) + khẩu hình (5) với Chong Chóng / Vợt Bạc / Mochi nên dùng chung lớp Actor.
Mọi nhân vật vẽ quay mặt sang phải, chân ở (500, 1345).

Chạy: blender --background khoi-dau-2D.blend --python nguoi.py -- <thư mục nhân vật> [mã...]
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "04-Thu-nghiem", "Blender-2D", "cong-cu"))
from ve_gp import INK, K, MOUTH, PX, TEAR, TONGUE, _pick_frame, begin, bend, clenched, drop, ellipse, empty, face_controls, face_part, open_mouth, render, setup_scene, spin, spiral, tube  # noqa: E402

WHITE = "#ffffff"


def shade(c, k=0.72):
    """Màu tối (k<1) hoặc sáng (k>1) cùng tông, bóng hơi ngả tím."""
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    v = [x * k + (14, 4, 26)[i] * (1 - k) for i, x in enumerate(v)] if k < 1 else [x + (255 - x) * (k - 1) for x in v]
    return "#" + "".join(f"{max(0, min(255, round(x))):02x}" for x in v)


# ==================================================================== khuôn mặt
def eyes(P, head, cs, rx, ry, style, lid, W):
    """cs = tâm hai mắt. style: 'trang' lòng trắng + con ngươi, 'cham' mắt đen có điểm sáng."""
    cx, cy = (cs[0][0] + cs[1][0]) / 2, (cs[0][1] + cs[1][1]) / 2
    e = P("Mat_Mat", (cx, cy), 0.190, head)
    for g in "AB":
        e.layer("Nen" + g)
        e.layer("Bong" + g, mask="Nen" + g)
        e.layer("Net" + g)
    for n in range(1, 12):
        e.cur = n
        for i, (x, y) in enumerate(cs):
            g, s = "AB"[i], 1 if i == 0 else -1                             # s: hướng vào giữa trán
            k = 0.92 if i else 1.0
            a, b = rx * k, ry * k
            L = lambda *q: [(x + s * u * a, y + v * b, *r) for u, v, *r in q]  # noqa: E731,B023
            if n == 2:
                e.line("Net" + g, L((-1, .35), (-.5, -.4), (0, -.6), (.5, -.4), (1, .35)), W * 1.15, taper=(.6, .6))
            elif n in (3, 11):
                e.line("Net" + g, L((-1, -.1), (-.5, .35), (0, .48), (.5, .35), (1, -.1)), W * 1.1, taper=(.6, .6))
            elif n == 5:
                e.line("Net" + g, L((-1, .05), (0, .3), (1, .05)), W * 1.1, taper=(.6, .6))
            elif n == 9:
                e.line("Net" + g, L((-.8, -.6), K(.8, 0), (-.8, .6)), W * 1.2, taper=(.6, .6))
            elif n == 10:
                e.line("Net" + g, spiral(x, y, a * 1.05, 2.4), W * .75, taper=(.5, .8))
            else:
                q = {7: 1.22, 8: .95}.get(n, 1.0)
                if style == "trang":
                    e.shape(ellipse(x, y, a * q, b * q), WHITE, W * .85, g)
                    pr = {7: .34, 8: .38}.get(n, .5)
                    px = x + a * .22
                    e.fill("Bong" + g, ellipse(px, y + b * .05, a * pr, b * pr), INK)
                    e.fill("Bong" + g, ellipse(px + a * .14, y - b * .13, a * pr * .36, b * pr * .36), WHITE)
                else:
                    e.fill("Nen" + g, ellipse(x, y, a * q, b * q), INK)
                    j = 1.3 if n in (4, 7) else 1
                    e.fill("Bong" + g, ellipse(x + a * .3, y - b * .38, a * .38 * j, b * .36 * j), WHITE)
                    e.fill("Bong" + g, ellipse(x - a * .3, y + b * .42, a * .18 * j, b * .17 * j), WHITE)
                if n in (4, 6):
                    lo, hi = (-.2, -.85) if n == 4 else (-.9, -.15)
                    e.fill("Bong" + g, L(K(-1.6, -1.8), K(1.6, -1.8), K(1.6, hi), K(-1.6, lo)), lid)
                    e.line("Net" + g, L((-1.05, lo + .08), (1.05, hi)), W, taper=(.7, .7))
    e.cur = 1
    face_part(e, head, "mat")


def brows(P, head, cs, w, dy, color, W):
    b = P("LongMay", ((cs[0][0] + cs[1][0]) / 2, cs[0][1] - dy), 0.185, head)
    for n, (a, up) in {1: (0, 0), 2: (0, -10), 3: (-8, 0), 4: (-24, -2), 5: (-26, 2), 6: (24, 12), 7: (0, -24), 8: (-22, -8), 9: (20, 8), 10: (-14, -8)}.items():
        b.cur = n
        for i, (x, y) in enumerate(cs):
            s = 1 if i == 0 else -1
            L = [(x - s * w, y - dy + 6), (x, y - dy - 5), (x + s * w, y - dy + 4)]
            b.line("Net", spin(L, a * s, 0, up), W, color, (.4, .6))
    b.cur = 1
    face_part(b, head, "phu")


def mouths(P, head, x, y, w, W, smile="cuoi", rat=False):
    """w = nửa bề rộng miệng."""
    m = P("Mieng", (x, y), 0.195, head)
    m.layer("Net")
    u = lambda *q: [(x + a * w, y + b * w, *r) for a, b, *r in q]  # noqa: E731
    neutral = {"cuoi": u((-1, -.12), (-.3, .22), (.4, .2), (1, -.2)), "phang": u((-.9, .05), (0, .1), (.9, 0)), "xu": u((-.9, .2), (0, -.02), (.9, .2))}[smile]
    for n in (1, 3):
        m.cur = n
        m.line("Net", neutral if n == 1 else u((-1, -.12), (-.3, .28), (.4, .26), (1, -.2)), W, taper=(.4, .4))
    m.cur = 2
    open_mouth(m, u(K(-1.05, -.3), (0, -.12), K(1.05, -.36), (.75, .55), (0, .85), (-.7, .5)), W * .85, .26, .5)
    m.cur = 4
    m.line("Net", u((-.8, .35), (-.2, 0), (.3, 0), (.8, .35)), W, taper=(.4, .4))
    m.cur = 5
    open_mouth(m, u(K(-1, .5), (-.7, -.2), (0, -.42), (.7, -.2), K(1, .5), (.4, .36), (0, .5), (-.4, .36)), W * .85, 0, .4)
    m.cur = 6
    clenched(m, u((-.95, .15), (-.5, -.22), (.5, -.22), (.95, .15), (.6, .45), (-.6, .45)), W * .8, 3)
    m.cur = 7
    open_mouth(m, ellipse(x, y + .15 * w, w * .42, w * .55), W * .85, 0, .35)
    m.cur = 8
    m.line("Net", u((-1, .15), (-.6, -.12), (-.2, .2), (.2, -.12), (.6, .2), (1, -.1)), W, taper=(.4, .4))
    m.cur = 9
    open_mouth(m, u(K(-.95, -.05), (0, -.3), K(.95, -.05), (.7, .55), (0, .7), (-.7, .55)), W * .85, .3, .35)
    m.cur = 10
    open_mouth(m, u((-.9, .05), (-.4, -.15), (0, .08), (.4, -.18), (.9, 0), (.6, .5), (0, .6), (-.6, .45)), W * .85, 0, .5)
    for i, (a, b, to, te) in enumerate(((.72, .66, .45, .2), (.85, .42, .35, .3), (.9, .3, 0, .55), (.42, .5, .35, 0))):
        m.cur = 11 + i
        open_mouth(m, ellipse(x, y + .1 * w, w * a, w * b), W * .85, te, to)
    m.cur = 15
    m.line("Net", u((-.75, .05), (0, .1), (.75, .02)), W, taper=(.4, .4))
    if rat:
        for n in (1, 3, 4, 8, 15):
            m.cur = n
            m.shape(u(K(.02, .1), K(.5, .06), K(.46, .62), K(.08, .64)), WHITE, W * .6, "R")
    m.cur = 1
    face_part(m, head, "mieng")


def tears(P, head, cs, rx, ry, W, fx, fy, r):
    p = P("NuocMat", (cs[0][0], cs[0][1]), 0.187, head)
    p.cur = 5
    for i, (x, y) in enumerate(cs):
        p.shape(tube([(x, y + ry * .5), (x + 2, y + ry * 1.7), (x, y + ry * 3)], [rx * .7, rx * .9, rx * 1.05]), TEAR, W * .6, "AB"[i])
    p.cur = 6
    for ln in ([(fx, fy), (fx + r * .1, fy + r * .1), (fx + r * .07, fy + r * .24)], [(fx + r * .24, fy), (fx + r * .16, fy + r * .11), (fx + r * .26, fy + r * .22)]):
        p.line("Net", ln, W, "#d0344a", (.6, .6))
    p.cur = 8
    p.shape(drop(fx + r * .1, fy + r * .25, r * .11), TEAR, W * .6, "A")
    p.cur = 1
    face_part(p, head, "phu")


# ==================================================================== người
def person(code, name, o):
    """o: kích thước + trang phục, xem bảng CAST."""
    hip, neck, hcy, r = o["hip"], o["neck"], o["hcy"], o["r"]
    k = r / 150
    W = 9.0 if r > 135 else 8.0
    skin, top, bot = o.get("skin", "#f6c9a0"), o["top"], o["bot"]
    skd, td, bd = shade(skin, .8), shade(top), shade(bot)
    hw, ww = o.get("vai", 112), o.get("eo", 100)
    col, root, hips, P = begin(name, code, (500, 1345), (500, hip))
    g = P("BongDat", (500, 1348), 0.90, root)
    g.fill("Nen", ellipse(500, 1348, max(150, hw * 1.7), 17), INK, .9)
    H = neck - 20                                                         # đỉnh vai
    # ------------------------------------------------ chân
    limbs = {}
    lx, lw = o.get("chan_x", 46), o.get("chan_w", 74)
    knee, ank = (hip + 1290) / 2 + 4, 1290
    for nm, x, d in (("Gan", 500 - lx, .55), ("Xa", 500 + lx, .66)):
        lg = P("Chan" + nm, (x, hip), d, hips)
        c = bot if d < .6 else shade(bot, .86)
        lg.shape(tube([(x, hip - 10), (x, knee), (x, ank + 10)], [lw, lw * .86, lw * .72]), c, W)
        lg.fill("Bong", tube([(x + lw * .3, hip), (x + lw * .28, knee), (x + lw * .25, ank)], [lw * .45, lw * .4, lw * .36]), bd)
        lg.line("Net", [(x - lw * .35, knee + 6), (x - 4, knee + 14)], 5)
        sh = P("Giay" + nm, (x, ank), d - .02, lg.ob)
        s = o.get("giay", "#6b4a35")
        f = o.get("giay_k", 1.0)
        sh.shape([(x - 40 * f, ank - 14), (x + 30 * f, ank - 16), (x + 62 * f, ank + 10), (x + 104 * f, ank + 26), (x + 106 * f, ank + 50), (x + 20, ank + 56), (x - 40 * f, ank + 54), (x - 48 * f, ank + 20)], s, W * .9)
        sh.fill("Bong", [K(x - 60, ank + 34), (x + 30, ank + 38), K(x + 120, ank + 30), K(x + 120, ank + 70), K(x - 60, ank + 70)], shade(s, .6))
        limbs[nm] = (lg, (x, hip), (x, knee), (x, ank))
    # ------------------------------------------------ thân
    t = P("Than", (500, hip), 0.45, hips)
    st = o.get("ao", "ao")
    hem = {"ao": hip + 46, "vay": o.get("gau", 1225), "choang": o.get("gau", 1150), "ngu": o.get("gau", 1190)}[st]
    fl = {"ao": 1.12, "vay": 1.75, "choang": 1.5, "ngu": 1.35}[st] * ww
    midy = hip - (hip - neck) * .22
    body = [K(500 - hw * .42, H), (500 - hw, H + 34), (500 - ww * 1.02, (H + midy) / 2 + 20), (500 - ww, midy), K(500 - fl, hem), (500, hem + 22), K(500 + fl, hem), (500 + ww * 1.08, midy), (500 + ww * 1.1, (H + midy) / 2 + 20), (500 + hw, H + 34), K(500 + hw * .42, H)]
    t.shape(body, top, W + .5)
    t.fill("Bong", [K(500 + ww * .35, H), (500 + ww * .5, midy), K(500 + fl * .45, hem + 40), K(500 + fl + 40, hem + 40), K(500 + hw + 40, H)], td)
    t.fill("Bong", [K(300, hem - 26), (500, hem - 4), K(720, hem - 26), K(720, hem + 60), K(300, hem + 60)], td)
    t.line("Bong", [(500 - hw * .72, H + 60), (500 - ww * .8, midy - 60)], 13, shade(top, 1.25))
    if st == "vay":
        for a in (-.5, 0, .45):
            t.line("Net", [(500 + a * ww * 1.2, midy + 40), (500 + a * fl * 1.05, hem - 20)], 5, td, (.1, .8))
    if st == "choang":
        t.fill("Bong", [K(500 + 6, H), (500 + ww * .5, midy), K(500 + fl * .62, hem + 30), K(500 - fl * .05, hem + 30), (500 + 4, midy)], o.get("lot", "#f0e4cf"))
        t.line("Net", [(504, H + 10), (500, midy), K(500 - fl * .05, hem + 10)], 7, taper=(.8, .8))
        t.line("Net", [(500 + hw * .5, H + 20), (500 + ww * .52, midy), K(500 + fl * .62, hem + 6)], 7, taper=(.8, .8))
        for y in range(int(H + 60), int(midy), 62):
            t.fill("Net", ellipse(482, y, 8, 8), o.get("nut", "#f3c64a"))
    if o.get("that_lung"):
        t.shape([K(500 - ww * 1.02, midy - 18), (500, midy - 4), K(500 + ww * 1.1, midy - 18), K(500 + ww * 1.12, midy + 18), (500, midy + 32), K(500 - ww * 1.02, midy + 18)], o["that_lung"], W * .75, "TL")
        t.shape([K(522, midy - 14), K(562, midy - 16), K(564, midy + 24), K(522, midy + 28)], "#f3c64a", 5, "Khoa")
    if o.get("tap_de"):
        t.shape([K(500 - ww * .62, midy - 14), (510, midy - 6), K(500 + ww * .78, midy - 14), K(500 + fl * .72, hem - 40), (510, hem - 22), K(500 - fl * .6, hem - 40)], o["tap_de"], W * .75, "TD")
        t.fill("BongTD", [K(560, midy - 20), K(700, midy - 20), K(700, hem), K(580, hem)], shade(o["tap_de"], .84))
        t.shape([K(560, midy + 70), K(628, midy + 66), (626, midy + 130), K(566, midy + 134)], shade(o["tap_de"], .92), 5, "Tui")
    if o.get("va"):                                                       # miếng vá
        t.shape([K(436, midy - 60), K(486, midy - 66), K(490, midy - 18), K(440, midy - 14)], o["va"], 5, "Va")
        t.hatch("NetVa", [[(444 + i * 14, midy - 70), (446 + i * 14, midy - 56)] for i in range(3)], 3)
    if st == "ngu":
        for y in range(int(H + 70), int(hem - 20), 74):
            t.line("Bong", [(300, y), (500, y + 16), (720, y)], 14, shade(top, 1.45), (1, 1))
    # cổ
    t.shape([K(500 - 34 * k, neck - 60 * k), K(500 + 34 * k, neck - 60 * k), K(500 + 40 * k, H + 16), (500, H + 34), K(500 - 40 * k, H + 16)], skin, W * .85, "Co")
    t.fill("BongCo", [K(440, neck - 70 * k), K(560, neck - 70 * k), K(560, neck - 10 * k), (500, neck + 6), K(440, neck - 10 * k)], skd)
    if o.get("khan_co"):
        t.shape([K(500 - hw * .62, H - 12), (500, H + 14), K(500 + hw * .62, H - 12), (500 + hw * .58, H + 32), (506, H + 62), (500 - hw * .58, H + 32)], o["khan_co"], W * .85, "KC")
        t.fill("BongKC", [K(400, H + 24), (506, H + 44), K(620, H + 24), K(620, H + 80), K(400, H + 80)], shade(o["khan_co"]))
    # ------------------------------------------------ tay
    al, aw = o.get("tay", 175), o.get("tay_w", 62)
    sy = H + 52
    for nm, x, d, sg in (("Gan", 500 - hw * .72, .30, -1), ("Xa", 500 + hw * .74, .60, 1)):
        a = P("Tay" + nm, (x, sy), d, t.ob)
        el, wr = (x + sg * 14, sy + al), (x + sg * 18, sy + al * 1.9)
        c = top if d < .5 else shade(top, .86)
        fore = skin if o.get("tay_ngan") else c
        q = aw * .62 * (1.0 if r > 135 else 1.05)
        hx, hy = wr[0] + sg * 2, wr[1] + q * .62
        a.union([ellipse(hx, hy, q * .72, q * .86), tube([(hx + q * .5, hy - q * .3), (hx + q * .85, hy + q * .2)], [q * .5, q * .4])] +
                [tube([(hx + q * (.42 - .36 * i), hy + q * .4), (hx + q * (.46 - .4 * i), hy + q * 1.22)], [q * .42, q * .36]) for i in range(3)], skin, W * .8, "Tay")
        a.fill("BongTay", ellipse(hx + q * .5, hy + q * .7, q * .5, q * .9), skd)
        a.shape(tube([(x, sy + 40), el, wr], [aw * .9, aw * .84, aw * (.62 if fore == skin else .9)]), fore, W, "Cang")
        a.fill("BongCang", tube([(x + aw * .3, sy + 40), (el[0] + aw * .3, el[1]), (wr[0] + aw * .28, wr[1] + 10)], [aw * .5, aw * .46, aw * .44]), shade(fore, .8))
        a.shape(tube([(x, sy - 4), (x + sg * 8, sy + al * .5), (el[0], el[1] - (0 if fore == skin else -8))], [aw * 1.08, aw * 1.06, aw * (1.0 if fore == skin else .92)]), c, W, "Ong")
        a.fill("BongOng", tube([(x + aw * .38, sy), (x + sg * 8 + aw * .36, sy + al * .5), (el[0] + aw * .34, el[1] + 20)], [aw * .5] * 3), td)
        if fore != skin:
            a.shape(tube([(wr[0] - aw * .1, wr[1] - 12), (wr[0] + aw * .06, wr[1] + 6)], [aw * 1.04, aw * 1.08], False, False) if False else ellipse(wr[0], wr[1] - 4, aw * .56, aw * .24), o.get("co_tay", td), W * .75, "CoTay")
        limbs["T" + nm] = (a, (x, sy), el, wr)
    # ------------------------------------------------ đầu
    cx, cy = 500, hcy
    head = empty(code + "_Dau", (500, neck), t.ob, col)
    face_controls(head)
    R = lambda *q: [(cx + u * r, cy + v * r, *w) for u, v, *w in q]  # noqa: E731
    hs, hc = o.get("toc"), o.get("toc_mau", "#5a3a28")
    hd, hl = shade(hc, .66), shade(hc, 1.22)
    if hs in ("dai", "bui", "duoi", "bac_dai"):
        b = P("TocSau", (cx, cy), 0.75, head)
        back = {"dai": R((-.5, -.95), (-1.05, -.3), (-1.12, .6), K(-1.2, 1.7), (-.5, 1.55), (.3, 1.5), K(.85, 1.45), (.8, .3), (.4, -.9)),
                "bac_dai": R((-.5, -.9), (-1.05, -.2), (-1.1, .7), K(-1.25, 1.5), K(-.8, 1.3), K(-.7, 1.7), K(-.3, 1.35), (.5, 1.2), (.7, .2), (.4, -.9)),
                "bui": ellipse(cx - .82 * r, cy - .62 * r, .48 * r, .46 * r),
                "duoi": R((-.7, -.3), (-1.3, -.42), (-1.65, .2), K(-1.72, .85), (-1.2, .6), (-.85, .2))}[hs]
        b.shape(back, hc, W)
        b.fill("Bong", R((-.4, -.2), (-.75, .5), K(-.8, 1.9), K(1, 1.9), K(1, -.2)) if hs in ("dai", "bac_dai") else R((-1.1, -.2), (-1.3, .3), K(-1.5, .9), K(-.7, .9), K(-.7, -.2)), hd)
    f = P("Mat", (500, neck), 0.200, head)
    f.shape(ellipse(cx - .84 * r, cy + .14 * r, .2 * r, .26 * r), skin, W * .85, "Tai")
    f.fill("BongTai", ellipse(cx - .8 * r, cy + .2 * r, .13 * r, .16 * r), skd)
    f.shape(R((0, -1), (.62, -.82), (.92, -.2), (.88, .35), (.58, .82), (.14, 1.0), (-.4, .88), (-.8, .4), (-.9, -.2), (-.62, -.82)), skin, W + .5)
    f.fill("Bong", R((-1, .3), (-.5, .68), (.1, .82), (.6, .62), K(1.1, .2), K(1.1, 1.2), K(-1, 1.2)), skd)
    if o.get("ma", True):
        for x in (-.32, .62):
            f.fill("Bong", ellipse(cx + x * r, cy + .38 * r, .17 * r, .11 * r), o.get("ma_mau", "#f0a08c"), .75)
    old = o.get("gia")
    if old:
        for q in (((-.4, .5), (-.3, .62), (-.34, .74)), ((.78, .42), (.72, .56), (.76, .66)), ((-.2, -.5), (.2, -.55), (.6, -.5))):
            f.line("Net", R(*q), 4.5, shade(skin, .6))
    nose = o.get("mui", "nho")
    if nose == "to":
        f.shape(R((.24, .0), (.42, -.02), (.62, .16), (.58, .36), (.34, .4), (.14, .3), (.14, .14)), shade(skin, 1.08) if not old else "#f0a98c", W * .8, "Mui")
        f.fill("BongMui", R(K(0, .28), (.4, .3), K(.8, .2), K(.8, .5), K(0, .5)), skd)
    elif nose == "nhon":
        f.shape(R((.22, -.1), (.36, .02), K(.74, .26), (.5, .38), (.2, .34), (.16, .14)), skin, W * .75, "Mui")
    else:
        f.line("Net", R((.34, .1), (.46, .22), (.34, .28)), W * .7, taper=(.3, .5))
    es = o.get("mat", "trang")
    cs = R((-.02, .0), (.56, -.02))
    rx, ry = (.17 * r, .22 * r) if es == "trang" else (.115 * r, .16 * r)
    if o.get("be"):
        rx, ry = rx * 1.12, ry * 1.12
    eyes(P, head, cs, rx, ry, es, skd, W * .85)
    brows(P, head, cs, .2 * r, .36 * r, o.get("may", hd), W * (1.3 if o.get("may_ram") else .95))
    mouths(P, head, cx + .3 * r, cy + .58 * r, .24 * r, W * .85, o.get("mieng", "cuoi"))
    tears(P, head, cs, rx, ry, W, cx + .55 * r, cy - .75 * r, r)
    # râu
    rau = o.get("rau")
    if rau:
        z = P("Rau", (cx, cy + .5 * r), 0.196, head)
        rc = o.get("rau_mau", hc)
        if rau == "dai":
            z.shape(R(K(-.84, .1), (-.7, .55), (-.55, 1.1), (-.1, 1.6), K(.3, 2.0), (.5, 1.5), (.82, .95), (.9, .5), K(.92, .1), (.74, .36), (.5, .42), (.3, .4), (.05, .44), (-.4, .4)), rc, W)
            z.fill("Bong", R((-.3, .8), (.1, 1.3), K(.3, 2.1), K(1, 1.4), K(1, .3), (.6, .7)), shade(rc, .82))
            for q in (((-.4, .7), (-.2, 1.1), (.05, 1.4)), ((.5, .8), (.4, 1.2), (.3, 1.6))):
                z.line("Net", R(*q), 5, shade(rc, .6))
        elif rau == "ria":
            z.shape(R((.3, .4), (.05, .4), K(-.28, .62), (.1, .58), (.32, .5), (.56, .56), K(.86, .5), (.56, .36)), rc, W * .8)
        elif rau == "de":
            z.shape(R(K(.02, .86), (.3, .92), K(.56, .84), K(.36, 1.36)), rc, W * .8)
            z.shape(R((.3, .4), (.05, .42), K(-.2, .56), (.1, .52), (.32, .48), (.52, .52), K(.8, .46), (.54, .37)), rc, W * .7, "R")
    # tóc trước
    if hs:
        h = P("Toc", (cx, cy - .6 * r), 0.150, head)
        cap = {
            "ngan": R(K(-.98, .12), (-1.08, -.5), (-.7, -1.1), (0, -1.26), (.7, -1.1), K(1.02, -.62), K(.8, -.56), K(.86, -.34), K(.5, -.62), K(.36, -.4), K(.06, -.68), K(-.14, -.42), K(-.46, -.56), (-.66, -.3), K(-.74, .1), K(-.86, -.06)),
            "roi": R(K(-1.0, .3), K(-1.26, -.1), K(-1.06, -.3), K(-1.3, -.7), K(-.94, -.8), K(-.9, -1.3), K(-.46, -1.14), K(-.1, -1.5), K(.2, -1.16), K(.66, -1.36), K(.74, -1.0), K(1.16, -.9), K(.96, -.5), K(.7, -.6), K(.56, -.3), K(.26, -.62), K(.02, -.34), K(-.26, -.6), (-.62, -.3), K(-.72, .2)),
            "nam": R(K(-.98, .3), (-1.14, -.4), (-.76, -1.08), (0, -1.28), (.74, -1.08), (1.08, -.5), K(1.0, -.14), (.5, -.3), (0, -.32), (-.5, -.26), K(-.72, .3)),
            "dai": R(K(-1.0, .9), (-1.14, -.3), (-.78, -1.06), (0, -1.24), (.72, -1.04), (1.04, -.4), K(.98, .4), (.84, -.2), (.5, -.62), (.0, -.6), (-.5, -.3), K(-.74, .6)),
            "bui": R(K(-.96, .2), (-1.08, -.4), (-.72, -1.06), (0, -1.2), (.7, -1.02), (1.0, -.4), K(.94, .1), (.76, -.4), (.34, -.72), (-.2, -.6), (-.62, -.24), K(-.76, .2)),
            "duoi": R(K(-.96, .1), (-1.08, -.44), (-.74, -1.08), (0, -1.24), (.72, -1.06), (1.04, -.46), K(.98, .0), (.7, -.3), (.36, -.38), K(.18, -.7), (0, -.4), (-.5, -.26), K(-.74, .1)),
            "bac_dai": R(K(-1.0, .5), (-1.12, -.4), (-.74, -1.08), (0, -1.2), (.7, -1.04), K(1.06, -.4), K(.86, -.44), K(.88, .1), (.64, -.4), K(.3, -.3), (.1, -.6), (-.4, -.36), K(-.7, .4)),
            "hoi": R(K(-.9, .3), (-1.12, .1), (-1.1, -.34), K(-.86, -.5), (-.76, -.1), K(-.72, .3)),
        }[hs]
        h.shape(cap, hc, W + .5)
        h.fill("Bong", R(K(-1.3, .0), (-.6, -.5), (0, -.74), (.6, -.72), K(1.3, -.6), K(1.3, .9), K(-1.3, .9)) if hs != "hoi" else R(K(-1.2, .05), K(-.6, .05), K(-.6, .5), K(-1.2, .5)), hd)
        if hs != "hoi":
            h.fill("Bong", R((-.66, -.72), (-.3, -1.0), (.12, -1.1), (.14, -1.0), (-.2, -.88), (-.56, -.62)), hl)
            for q in (((.1, -1.18), (-.1, -.9), (-.4, -.64)), ((.24, -1.18), (.36, -.94), (.62, -.72))):
                h.line("Net", R(*q), 5, taper=(.1, .6))
        if hs == "duoi":
            h.shape(ellipse(cx - 1.0 * r, cy - .3 * r, .16 * r, .16 * r), o.get("no", "#e8485c"), 6, "No")
    # mũ
    mu = o.get("mu")
    if mu:
        h = P("Mu", (cx, cy - .7 * r), 0.120, head)
        mc = o["mu_mau"]
        if mu == "phot":                                                  # mũ rộng vành cắm lông chim
            h.shape(tube(R((.0, -1.3), (-.8, -1.7), (-1.5, -2.2), (-1.9, -2.1)), [.16 * r, .5 * r, .42 * r, .05 * r]), o["long"], W * .85, "L")
            h.line("BongL", R((-.1, -1.36), (-.8, -1.74), (-1.7, -2.12)), 7, shade(o["long"], .6))
            h.shape(R((-.86, -.62), (-.8, -1.2), K(-.5, -1.78), (-.1, -1.56), (.4, -1.74), K(.7, -1.5), (.86, -1.0), (.86, -.62)), mc, W, "C")
            h.fill("BongC", R(K(.2, -2), (.36, -1.2), K(.3, -.5), K(1.2, -.5), K(1.2, -2)), shade(mc))
            h.shape(R((-.88, -.72), (0, -.6), (.88, -.72), (.9, -.96), (0, -.86), (-.86, -.98)), o.get("dai_mu", "#d9a441"), W * .7, "D")
            h.shape(R(K(-1.62, -.36), (-.9, -.74), (0, -.66), (.9, -.76), K(1.72, -.6), (1.0, -.46), (.1, -.36), (-.9, -.38)), mc, W, "V")
            h.fill("BongV", R(K(-1.7, -.44), (0, -.46), K(1.8, -.56), K(1.8, -.2), K(-1.7, -.2)), shade(mc))
        elif mu == "nap":                                                 # mũ vải trưởng làng
            h.shape(R(K(-.98, -.42), (-1.06, -.9), (-.5, -1.42), (.3, -1.36), (.92, -1.0), K(1.0, -.5), (.4, -.66), (-.3, -.64)), mc, W)
            h.fill("Bong", R(K(.1, -1.5), (.3, -1.0), K(.2, -.5), K(1.2, -.4), K(1.2, -1.5)), shade(mc))
            h.shape(R((-1.06, -.5), (0, -.76), (1.08, -.58), (1.1, -.36), (0, -.52), (-1.04, -.26)), shade(mc, 1.3), W * .85, "V")
        elif mu == "khan":                                                # khăn trùm đầu
            h.shape(R(K(-.9, .7), (-1.12, -.1), (-.94, -.8), (-.2, -1.26), (.56, -1.06), K(.94, -.5), (.5, -.72), (-.1, -.66), (-.56, -.3), (-.7, .2)), mc, W)
            h.fill("Bong", R((-.9, .0), (-.6, -.5), (0, -.84), (.6, -.86), K(1, -.4), K(.4, -.5), (-.4, -.3), K(-.7, .8), K(-1, .8)), shade(mc))
            for q in ((-.7, -.6), (-.3, -.96), (.24, -1.0), (-.92, -.06)):
                h.fill("Bong", ellipse(cx + q[0] * r, cy + q[1] * r, 9, 9), WHITE)
        elif mu == "rom":                                                 # nón rơm nông dân
            h.shape(R((-.8, -.6), (-.7, -1.2), (0, -1.46), (.7, -1.22), (.8, -.6)), mc, W, "C")
            h.shape(R(K(-1.6, -.4), (-.8, -.78), (0, -.8), (.8, -.8), K(1.6, -.5), (.8, -.46), (0, -.44), (-.8, -.42)), mc, W, "V")
            h.fill("BongV", R(K(-1.6, -.5), (0, -.56), K(1.6, -.56), K(1.6, -.3), K(-1.6, -.3)), shade(mc))
            h.shape(R((-.8, -.66), (0, -.76), (.8, -.7), (.8, -.88), (0, -.96), (-.8, -.86)), "#b5452f", W * .7, "D")
        elif mu == "ngu":                                                 # mũ ngủ có quả bông
            h.shape(R(K(-1.0, -.3), (-1.0, -.9), (-.7, -1.4), (-1.3, -1.7), K(-1.8, -1.3), (-1.0, -2.1), (.1, -1.7), (.8, -1.1), K(1.0, -.4), (0, -.66)), mc, W)
            h.fill("Bong", R(K(.0, -1.8), (.2, -1.1), K(.1, -.5), K(1.2, -.3), K(1.2, -1.6)), shade(mc))
            h.shape(ellipse(cx - 1.8 * r, cy - 1.22 * r, .2 * r, .2 * r), WHITE, W * .8, "B")
            h.shape(R((-1.04, -.4), (0, -.76), (1.04, -.5), (1.06, -.26), (0, -.5), (-1.02, -.14)), WHITE, W * .85, "V")
    # ------------------------------------------------ cây sáo
    if o.get("sao"):
        for nm, par, piv, line, d in (("SaoMieng", head, (cx + .4 * r, cy + .6 * r), [(cx + .1 * r, cy + .5 * r), (cx + 2.6 * r, cy + 1.05 * r)], .10),
                                      ("SaoTay", limbs["TGan"][0].ob, limbs["TGan"][3], [(limbs["TGan"][3][0] - 40, limbs["TGan"][3][1] + 40), (limbs["TGan"][3][0] + 250, limbs["TGan"][3][1] + 10)], .33)):
            z = P(nm, piv, d, par)
            z.shape(tube(line, [30, 28, 26]), "#b98044", W * .8)
            (x0, y0), (x1, y1) = line
            L = lambda u, v=0: (x0 + (x1 - x0) * u - (y1 - y0) / 290 * v, y0 + (y1 - y0) * u + (x1 - x0) / 290 * v)  # noqa: E731,B023
            z.line("Bong", [L(.02, 7), L(.98, 7)], 9, "#7d5029", (1, 1))
            for u in (.36, .46, .56, .66, .76):
                z.fill("Net", ellipse(*L(u, -3), 5, 5), INK)
            for u in (.1, .24, .9):
                z.line("Net", [L(u, -13), L(u, 13)], 8, "#e7b84c", (1, 1))
    # ------------------------------------------------ khớp gập (chạy sau cùng để kéo theo giày, sáo)
    for n, (p, a, b, c) in limbs.items():
        bend(p, a, b, c, 34 if n[0] == "T" else 40, *((-160, 160) if n[0] == "T" else (-110, 130)), step=10)
    return dict(m=1, s=o.get("ti_le", 1.0), depth=o.get("sau", 0.0), root=[500, 1345], hip=[500, hip], torso=[code + "_Than"], head=[500, neck], hc=[500, hcy], hr=int(r * 1.1), br=70, sole=55,
                a=[code + "_TayGan", *limbs["TGan"][1:], 50], b=[code + "_TayXa", *limbs["TXa"][1:], 50], p=[code + "_ChanGan", *limbs["Gan"][1:]], q=[code + "_ChanXa", *limbs["Xa"][1:]],
                shoes=[code + "_GiayGan", code + "_GiayXa"], hair=None, cao=1345 - (hcy - r * 1.2))


# ==================================================================== chuột
FUR = "#a9a3ad"


def rat_head(P, head, cx, cy, r, fur, W, simple=False, part=None):
    """Đầu chuột quay phải. simple = vẽ gộp vào một bộ phận (dùng cho lính đông)."""
    R = lambda *q: [(cx + u * r, cy + v * r, *w) for u, v, *w in q]  # noqa: E731
    fd = shade(fur, .76)
    f = part or P("Mat", (cx, cy + r * .8), 0.200, head)
    for i, (x, y, s) in enumerate(((.34, -.98, .46), (-.5, -.9, .54))):
        f.shape(ellipse(cx + x * r, cy + y * r, s * r, s * r * 1.04), fur if i else fd, W, f"Tai{i}")
        f.fill(f"BongTai{i}", ellipse(cx + (x + .04) * r, cy + (y + .06) * r, s * r * .66, s * r * .7), "#eda3a8")
    f.shape(R((-.1, -.9), (.5, -.66), (.84, -.2), (1.28, .16), (1.42, .4), (1.1, .62), (.6, .8), (0, .92), (-.68, .66), (-.94, 0), (-.68, -.64)), fur, W + .5, "Dau")
    f.fill("BongDau", R((-1, .3), (-.3, .62), (.5, .6), K(1.6, .3), K(1.6, 1.1), K(-1, 1.1)), fd)
    f.fill("BongDau", ellipse(cx + .95 * r, cy + .46 * r, .42 * r, .24 * r), shade(fur, 1.5))
    f.shape(ellipse(cx + 1.42 * r, cy + .26 * r, .15 * r, .13 * r), "#e8788a", W * .75, "Mui")
    for a, b in (((.9, .34), (.3, .2)), ((.88, .44), (.26, .48)), ((1.02, .5), (.7, .86))):
        f.line("NetRia", R(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .04), b), 3.4, taper=(.8, .1))
    if simple:
        for x in (.12, .62):
            f.fill("NetDau", ellipse(cx + x * r, cy - .1 * r, .12 * r, .17 * r), INK)
            f.fill("NetRia", ellipse(cx + (x + .04) * r, cy - .17 * r, .045 * r, .05 * r), WHITE)
        f.line("NetRia", R((.7, .58), (.95, .66), (1.16, .56)), W * .7)
    return R


def rat(code, name, o):
    """Chuột đứng hai chân (nhân vật có thoại / diễn)."""
    fur = o.get("long", FUR)
    fd, top = shade(fur, .76), o.get("top", "#8d97a8")
    W = 9.0
    hip, neck, cy, r = 1265, 1105, 985, 118
    col, root, hips, P = begin(name, code, (500, 1345), (500, hip))
    g = P("BongDat", (500, 1348), 0.90, root)
    g.fill("Nen", ellipse(500, 1348, 150, 16), INK, .9)
    d = P("Duoi", (440, 1270), 0.80, hips)
    d.shape(tube([(450, 1260), (350, 1310), (260, 1270), (230, 1180), (270, 1130)], [34, 30, 26, 20, 10]), "#e3a0a6", W * .85)
    for nm, x, z in (("Trai", 462, .55), ("Phai", 545, .66)):
        lg = P("Chan" + nm, (x, hip), z, hips)
        lg.shape([(x - 34, hip - 20), (x + 34, hip - 20), (x + 32, 1310), (x + 74, 1326), (x + 70, 1348), (x - 30, 1348), (x - 38, 1310)], fur if z < .6 else fd, W)
        lg.fill("Bong", [K(x - 50, 1330), K(x + 90, 1330), K(x + 90, 1360), K(x - 50, 1360)], "#e3a0a6")
    t = P("Than", (500, hip), 0.45, hips)
    t.shape([(500, 1085), (430, 1120), (396, 1200), (404, 1280), (500, 1310), (600, 1280), (606, 1200), (570, 1120)], top if o.get("ao") else fur, W + .5)
    t.fill("Bong", [K(560, 1080), (570, 1200), K(540, 1330), K(640, 1330), K(640, 1080)], shade(top) if o.get("ao") else fd)
    if o.get("ao") == "giap":
        for y in (1160, 1210, 1258):
            t.line("Net", [(404, y), (500, y + 16), (602, y)], 5.5, taper=(.8, .8))
        t.line("Bong", [(436, 1140), (424, 1230)], 14, shade(top, 1.6))
        t.shape([K(430, 1112), (500, 1140), K(575, 1112), (570, 1150), (500, 1176), (436, 1150)], o.get("khan", "#c23b3b"), W * .8, "K")
    elif o.get("ao") == "phucvu":
        t.shape([K(470, 1096), K(560, 1096), (566, 1200), K(520, 1296), (480, 1200)], WHITE, W * .7, "SM")
        t.shape([K(486, 1106), K(518, 1122), K(550, 1104), K(552, 1144), K(518, 1128), K(486, 1146)], "#d8343f", 6, "No")
        for y in (1180, 1216):
            t.fill("NetSM", ellipse(520, y, 6, 6), INK)
    else:
        t.fill("Bong", ellipse(524, 1220, 62, 76), shade(fur, 1.5))
    for nm, x, z, s in (("Trai", 428, .30, -1), ("Phai", 574, .60, 1)):
        a = P("Tay" + nm, (x, 1140), z, t.ob)
        c = top if o.get("ao") else fur
        a.shape(tube([(x, 1136), (x + s * 26, 1190), (x + s * 34, 1232)], [50, 46, 42]), c if z < .5 else shade(c, .84), W)
        a.shape(ellipse(x + s * 36, 1250, 27, 25), "#e3a0a6", W * .8, "Ban")
        if nm == "Trai" and o.get("vu_khi") == "thia":
            q = P("Kiem", (x + s * 36, 1250), .31, a.ob)
            q.shape(tube([(x - 60, 1262), (x + 190, 1226)], [15, 17]), "#cfd6e2", W * .7)
            q.shape(ellipse(x + 240, 1218, 62, 36, -8), "#cfd6e2", W * .8, "T")
            q.fill("BongT", ellipse(x + 246, 1222, 42, 22, -8), "#96a0b4")
    head = empty(code + "_Dau", (500, neck), t.ob, col)
    face_controls(head)
    R = rat_head(P, head, 500, cy, r, fur, W)
    cs = R((.1, -.12), (.62, -.14))
    eyes(P, head, cs, .15 * r, .21 * r, "cham", fd, W * .85)
    brows(P, head, cs, .17 * r, .36 * r, shade(fur, .5), W * .9)
    mouths(P, head, 500 + .92 * r, cy + .62 * r, .24 * r, W * .75, "phang", True)
    tears(P, head, cs, .15 * r, .21 * r, W, 500 + .5 * r, cy - .75 * r, r)
    if o.get("mu") == "giap":                                             # mũ giáp: 1 lành, 2 vỡ, 3 vá, 4 không đội
        h = P("Mu", (500, cy - 90), 0.120, head)
        head["mu"] = 1
        head.id_properties_ui("mu").update(min=1, max=4)
        dome = R(K(-1.02, -.24), (-1.0, -.8), (-.5, -1.3), (.1, -1.42), (.7, -1.16), (.96, -.7), K(1.0, -.34), (.4, -.46), (-.4, -.4))
        for n in (1, 2, 3):
            h.cur = n
            h.shape(tube(R((-.1, -1.4), (-.5, -1.9), (-1.1, -1.8), (-1.4, -1.2)), [.16 * r, .5 * r, .5 * r, .1 * r]), "#d8343f", W * .85, "Ngu")
            if n == 2:
                h.shape(R(K(-1.02, -.24), (-1.0, -.8), (-.5, -1.3), K(-.1, -1.42), K(.02, -1.1), K(-.16, -.96), K(.06, -.7), K(-.06, -.43), (-.4, -.4)), "#b9c2d0", W, "Vom")
                h.shape(spin(R(K(.24, -1.38), (.7, -1.16), (.96, -.7), K(1.0, -.34), K(.3, -.44), K(.44, -.74), K(.2, -.98), K(.36, -1.14)), 14, 16, -14), "#b9c2d0", W, "Manh")
            else:
                h.shape(dome, "#b9c2d0", W, "Vom")
                h.fill("BongVom", R(K(.3, -1.5), (.4, -.9), K(.3, -.3), K(1.2, -.3), K(1.2, -1.5)), "#7f8aa0")
                h.line("BongVom", R((-.76, -.66), (-.5, -1.06), (-.1, -1.24)), 14, WHITE)
                h.shape(R(K(-1.08, -.4), (0, -.58), K(1.06, -.5), K(1.08, -.26), (0, -.34), K(-1.06, -.16)), "#e7b84c", W * .8, "Vien")
            if n == 3:
                for i, (x, y, w, c, a) in enumerate(((-.42, -.98, .26, "#4fa3e0", -14), (.22, -1.0, .28, "#f0b03c", 10), (.62, -.8, .22, "#6cc25a", 24), (-.1, -.72, .22, "#ef6fa4", 0))):
                    q = spin(R(K(x - w, y - w * .8), K(x + w, y - w * .8), K(x + w, y + w * .8), K(x - w, y + w * .8)), a)
                    h.shape(q, c, 5.5, f"V{i}")
                    for j in range(4):
                        u, v = q[j], q[(j + 1) % 4]
                        h.hatch(f"NetV{i}", [[(u[0] + (v[0] - u[0]) * e - (v[1] - u[1]) * .14, u[1] + (v[1] - u[1]) * e + (v[0] - u[0]) * .14), (u[0] + (v[0] - u[0]) * e + (v[1] - u[1]) * .14, u[1] + (v[1] - u[1]) * e - (v[0] - u[0]) * .14)] for e in (.3, .7)], 3)
        h.cur = 1
        h.seal(4)
        _pick_frame(h.ob, "e", {"e": (head, "mu")})
    return dict(m=1, s=o.get("ti_le", .5), depth=o.get("sau", -4.0), root=[500, 1345], hip=[500, hip], torso=[code + "_Than"], head=[500, neck], hc=[500, cy], hr=125, br=60, sole=45,
                a=[code + "_TayTrai", [428, 1140], None, [392, 1250], 14], b=[code + "_TayPhai", [574, 1140], None, [610, 1250], 14], p=[code + "_ChanTrai", [462, hip], None, [462, 1300]], q=[code + "_ChanPhai", [545, hip], None, [545, 1300]],
                shoes=[None, None], hair=None, cao=530)


# ==================================================================== mèo béo
def cat(code, name, o):
    c, W = o.get("long", "#e79a4a"), 10.0
    cd, cl = shade(c, .74), shade(c, 1.45)
    col, root, hips, P = begin(name, code, (500, 1345), (500, 1180))
    P("BongDat", (500, 1348), .90, root).fill("Nen", ellipse(500, 1348, 330, 20), INK, .9)
    d = P("Duoi", (250, 1120), .80, hips)
    d.shape(tube([(270, 1130), (160, 1080), (110, 960), (170, 860), (240, 880)], [70, 68, 66, 62, 52]), c, W)
    for i, (x, y) in enumerate(((150, 1050), (112, 960), (150, 880))):
        d.line("Bong", [(x - 50, y + 10), (x + 50, y - 10)], 20, cd, (1, 1))
    for nm, x, z in (("SauXa", 372, .7), ("TruocXa", 690, .7), ("SauGan", 320, .4), ("TruocGan", 640, .4)):
        lg = P("Chan" + nm, (x, 1220), z, hips)
        lg.shape([(x - 48, 1180), (x + 48, 1180), (x + 44, 1300), (x + 66, 1322), (x + 50, 1348), (x - 40, 1348), (x - 52, 1310)], c if z < .5 else cd, W)
        lg.fill("Bong", ellipse(x + 10, 1344, 60, 26), WHITE)
        for q in (x + 14, x + 34):
            lg.line("Net", [(q, 1346), (q - 2, 1330)], 5)
    t = P("Than", (500, 1180), .45, hips)
    t.shape([(500, 960), (330, 980), (220, 1090), (226, 1230), (340, 1312), (520, 1322), (700, 1300), (790, 1200), (770, 1050), (660, 970)], c, W + 1)
    t.fill("Bong", [K(180, 1200), (400, 1262), (600, 1260), K(820, 1160), K(820, 1360), K(180, 1360)], cd)
    t.fill("Bong", ellipse(560, 1290, 170, 62), cl)
    for x in (340, 430, 520):
        t.line("Bong", [(x, 950), (x - 14, 1030), (x + 4, 1090)], 28, cd, (1, .2))
    t.shape([(420, 948), (520, 940), (610, 956), (616, 1020), (520, 1036), (414, 1016)], "#b5353f", W * .85, "Yen")
    t.line("NetYen", [(424, 1000), (520, 1016), (606, 1002)], 7, "#e7b84c", (1, 1))
    head = empty(code + "_Dau", (720, 1060), t.ob, col)
    face_controls(head)
    f = P("Mat", (720, 1060), .20, head)
    for g, q in (("a", [K(650, 940), K(640, 800), (720, 870), K(760, 900)]), ("b", [K(820, 890), (890, 860), K(960, 800), K(950, 950)])):
        f.shape(q, c, W, g)
        f.fill("Bong" + g, spin([(a + (b2 - a) * .0, y) for a, y in [(x, y) for x, y, *_ in q] for b2 in (0,)], 0, 6, 26), "#e8939a")
    f.shape([(800, 868), (900, 890), (968, 970), (960, 1070), (880, 1136), (790, 1142), (690, 1112), (634, 1030), (646, 930), (710, 880)], c, W + 1, "D")
    f.fill("BongD", [K(600, 1060), (720, 1100), (860, 1100), K(1000, 1030), K(1000, 1180), K(600, 1180)], cd)
    for a in ([(790, 860), (792, 910)], [(760, 866), (752, 906)], [(824, 866), (834, 906)]):
        f.line("BongD", a, 16, cd, (1, .2))
    f.fill("BongD", ellipse(826, 1068, 76, 46), WHITE)
    f.shape([K(812, 1026), K(846, 1026), (828, 1046)], "#e8788a", 6, "M")
    for s in (-1, 1):
        for i in (-1, 0, 1):
            f.line("NetM", [(828 + s * 70, 1056 + i * 10), (828 + s * 160, 1046 + i * 26)], 4, taper=(.8, .1))
    cs = [(754, 990), (886, 990)]
    eyes(P, head, cs, 27, 34, "trang", cd, 8)
    mouths(P, head, 828, 1072, 26, 7, "phang")
    head["bieu_cam"] = 4                                                   # lúc nào cũng lờ đờ
    return dict(chan=["SauGan", "TruocGan", "SauXa", "TruocXa"], yen=[510, 948], s=o.get("ti_le", .62))


# ==================================================================== lính chuột đông đảo: mỗi mẫu gộp một đối tượng cho nhẹ
def squad(code, name, o):
    kind = o["kieu"]
    col, root, hips, P = begin(name, code, (500, 1345), (500, 1265))
    fur, W = o.get("long", FUR), 9.0
    fd, top = shade(fur, .76), "#8d97a8"
    p = P("Linh", (500, 1345), .5, root)
    p.fill("Dat", ellipse(500, 1348, 130, 14), INK, .9)
    dx = dy = 0
    if kind == "ky_binh":                                                 # cưỡi sóc
        q, qd = "#b5652f", "#7c3f1f"
        p.shape(tube([(380, 1240), (250, 1230), (200, 1080), (270, 960), (350, 1010)], [90, 130, 150, 130, 60]), q, W, "Ds")
        p.fill("BongDs", tube([(380, 1270), (270, 1270), (236, 1090), (290, 990)], [50, 60, 70, 40]), qd)
        for i, x in enumerate((410, 470, 620, 670)):
            p.shape([(x - 26, 1240), (x + 26, 1240), (x + 24, 1320), (x + 48, 1346), (x - 24, 1346)], q if i % 2 else qd, W, f"c{i}")
        p.shape([(540, 1140), (420, 1150), (366, 1230), (420, 1300), (560, 1306), (690, 1270), (700, 1180), (640, 1130)], q, W, "S")
        p.fill("BongS", ellipse(560, 1300, 150, 40), "#f2d3ac")
        p.shape(ellipse(690, 1050, 30, 50, -10), q, W, "ts")
        p.shape([(740, 1060), (810, 1090), (856, 1140), (820, 1180), (740, 1190), (670, 1160), (664, 1090)], q, W, "hs")
        p.fill("Netts" if False else "Neths", ellipse(768, 1116, 13, 17), INK)
        p.shape(ellipse(856, 1140, 12, 10), INK, 4, "ms")
        dx, dy = 30, -140
    X = lambda q: [(a + dx, b + dy, *r) for a, b, *r in q]  # noqa: E731
    p.shape(X(tube([(450, 1260), (350, 1310), (270, 1270), (250, 1190)], [32, 28, 22, 10])), "#e3a0a6", W * .8, "D")
    if kind != "ky_binh":
        for i, x in enumerate((545, 462)):
            p.shape([(x - 34, 1245), (x + 34, 1245), (x + 32, 1310), (x + 74, 1326), (x + 70, 1348), (x - 30, 1348), (x - 38, 1310)], fd if i == 0 else fur, W, f"C{i}")
    armor = kind in ("thia", "nia", "ky_binh")
    c = top if armor else {"phuc_vu": "#3b4a7a"}.get(kind, fur)
    p.shape(X([(500, 1085), (430, 1120), (396, 1200), (404, 1280), (500, 1310), (600, 1280), (606, 1200), (570, 1120)]), c, W, "T")
    p.fill("BongT", X([K(560, 1080), (570, 1200), K(540, 1330), K(640, 1330), K(640, 1080)]), shade(c))
    if armor:
        for y in (1160, 1210):
            p.line("NetT", X([(404, y), (500, y + 16), (602, y)]), 5.5, taper=(.8, .8))
    elif kind == "phuc_vu":
        p.shape(X([K(470, 1096), K(560, 1096), (566, 1200), K(520, 1296), (480, 1200)]), WHITE, 6, "SM")
        p.shape(X([K(486, 1106), K(518, 1122), K(550, 1104), K(552, 1144), K(518, 1128), K(486, 1146)]), "#d8343f", 6, "No")
    else:
        p.fill("BongT", ellipse(524, 1220, 62, 76), shade(fur, 1.5))
    rat_head(P, None, 500 + dx, 985 + dy, 118, fur, W, True, p)
    R = lambda *q: [(500 + dx + u * 118, 985 + dy + v * 118, *w) for u, v, *w in q]  # noqa: E731
    if armor:
        p.shape(R(K(-1.02, -.24), (-1.0, -.8), (-.5, -1.3), (.1, -1.42), (.7, -1.16), (.96, -.7), K(1.0, -.34), (.4, -.46), (-.4, -.4)), "#a4adbd", W, "Mu")
        p.fill("BongMu", R(K(.3, -1.5), (.4, -.9), K(.3, -.3), K(1.2, -.3), K(1.2, -1.5)), "#747f95")
        p.line("BongMu", R((-.76, -.66), (-.5, -1.06), (-.1, -1.24)), 12, WHITE)
    steel, sd = "#d5dbe6", "#96a0b4"
    if kind in ("nia", "ky_binh"):                                        # nĩa làm giáo
        a, b = X([(560, 1300), (690, 860)])
        ux, uy = (b[0] - a[0]) / 459, (b[1] - a[1]) / 459
        L = lambda u, v: (a[0] + ux * u - uy * v, a[1] + uy * u + ux * v)  # noqa: E731
        p.shape(tube([a, b], [16, 16]), steel, 6, "Gi")
        p.shape([K(*L(440, -34)), K(*L(560, -36)), K(*L(560, -22)), K(*L(480, -14)), K(*L(480, -7)), K(*L(570, -7)), K(*L(570, 7)), K(*L(480, 7)), K(*L(480, 14)), K(*L(560, 22)), K(*L(560, 36)), K(*L(440, 34)), K(*L(400, 0))], steel, 6, "Rg")
    if kind == "thia":
        p.shape(tube([(600, 1230), (690, 1080)], [15, 17]), steel, 6, "Gi")
        p.shape(ellipse(716, 1034, 38, 60, 30), steel, 7, "Mu2")
        p.fill("BongMu2", ellipse(722, 1038, 22, 40, 30), sd)
    if kind in ("thia", "nia"):                                           # nắp nồi làm khiên
        p.shape(ellipse(438, 1210, 84, 96), "#c9803f" if kind == "nia" else "#b8c0ce", W, "Kh")
        p.line("NetKh", ellipse(438, 1210, 62, 72)[:] + [(500, 1210)], 5, taper=(1, 1))
        p.shape(ellipse(438, 1210, 18, 20), INK, 5, "Nm")
        p.line("BongKh", [(384, 1190), (400, 1146), (430, 1130)], 12, WHITE)
    elif kind == "phuc_vu":                                               # khay bánh
        p.shape(tube([(574, 1140), (640, 1100), (668, 1050)], [42, 38, 34]), c, W, "Tay")
        p.shape(ellipse(690, 1024, 118, 17), steel, 7, "Khay")
        p.shape([K(620, 1016), (630, 950), (690, 926), (750, 950), K(760, 1016)], "#ff9ec4", 7, "Banh")
        p.shape(ellipse(690, 918, 20, 20), "#e5353f", 6, "Qua")
    else:
        p.shape(X(tube([(574, 1140), (618, 1190), (640, 1226)], [46, 42, 38])), c, W, "Tay")
    return dict(s=o.get("ti_le", .42))


# ==================================================================== danh sách vai
NL = dict(hip=850, neck=500, hcy=335, r=140)                              # người lớn
TE = dict(hip=1120, neck=905, hcy=745, r=150, vai=88, eo=84, tay=92, tay_w=50, chan_w=62, chan_x=38, giay_k=.8, be=True)
CAST = {
    # người lớn
    "TL": (person, "Truong lang", dict(NL, hip=880, neck=560, hcy=400, eo=132, vai=122, top="#7a4a86", bot="#4a3a58", ao="vay", gau=1180, that_lung="#4a2f22", toc="hoi", toc_mau="#dcdce4", rau="dai", rau_mau="#eeeef4", mu="nap", mu_mau="#8f2f3f", mui="to", gia=True, mat="trang", may="#ffffff", may_ram=True, mieng="phang")),
    "ME": (person, "Me Tom", dict(NL, hip=870, neck=540, hcy=380, r=134, vai=96, eo=82, tay=165, tay_w=54, top="#4f8a8b", bot="#e9d7be", ao="vay", tap_de="#f6ecd9", toc="bui", toc_mau="#6e3f26", mieng="phang", tay_ngan=True)),
    "D1": (person, "Dan lang nam", dict(NL, hip=870, neck=530, hcy=370, eo=124, vai=126, top="#c98b3c", bot="#5b4a3a", that_lung="#3d2a1e", toc="ngan", toc_mau="#3a2a20", rau="ria", mu="rom", mu_mau="#e8c46a", mui="to", tay_ngan=True)),
    "D2": (person, "Dan lang nu", dict(NL, hip=890, neck=580, hcy=420, r=136, vai=104, eo=112, tay=160, tay_w=58, top="#b0524f", bot="#5a3a3a", ao="vay", tap_de="#f0e2c4", mu="khan", mu_mau="#3f6fa8", mui="to", toc="bui", toc_mau="#8a8a92", gia=True, mieng="phang")),
    "TS": (person, "Nguoi thoi sao", dict(NL, hip=800, neck=430, hcy=270, r=132, vai=112, eo=84, tay=195, tay_w=56, chan_w=62, top="#2f5d50", bot="#4b3a5c", ao="choang", gau=1120, lot="#d9a441", khan_co="#b8433a", toc="bac_dai", toc_mau="#7f7a86", rau="de", rau_mau="#7f7a86", mu="phot", mu_mau="#3b2f55", long="#e4574a", mui="nhon", mat="trang", mieng="phang", ma=False, skin="#ecc3a0", giay="#3a2a24", sao=True, may_ram=True)),
    "TT": (person, "Nguoi thoi sao tre", dict(NL, hip=800, neck=430, hcy=270, r=132, vai=108, eo=80, tay=195, tay_w=54, chan_w=60, top="#3f8a68", bot="#5a4a6c", ao="choang", gau=1080, lot="#f0c35a", khan_co="#d8584a", toc="dai", toc_mau="#5a3624", mu="phot", mu_mau="#54407c", long="#f0705a", mui="nhon", mat="trang", mieng="cuoi", skin="#f6cda8", giay="#4a342a", sao=True)),
    # trẻ con
    "TO": (person, "Tom", dict(TE, top="#7fb4e6", bot="#7fb4e6", ao="ngu", gau=1210, toc="roi", toc_mau="#a8562a", giay="#f3e6cf")),
    "T1": (person, "Be gai toc buoc", dict(TE, hip=1130, neck=930, hcy=775, top="#f2a0bd", bot="#f8e3ea", ao="vay", gau=1210, toc="duoi", toc_mau="#3a2a30", no="#f5c542", mat="cham")),
    "T2": (person, "Be trai toc nam", dict(TE, hip=1140, neck=940, hcy=785, r=156, eo=100, vai=96, top="#8fcb7a", bot="#c79a5e", that_lung="#6b4a35", toc="nam", toc_mau="#e0b04a")),
    "T3": (person, "Be mu ngu", dict(TE, hip=1150, neck=960, hcy=815, r=146, top="#f6d77a", bot="#f6d77a", ao="ngu", gau=1230, mu="ngu", mu_mau="#5a7fd0", toc="ngan", toc_mau="#6b4326", mat="cham")),
    # trẻ mồ côi trong ký ức
    "O1": (person, "Mo coi trai", dict(TE, top="#8c7a68", bot="#5e5248", va="#a8583e", toc="roi", toc_mau="#4a3a32", skin="#f1cdb0", khan_co="#a33c3c")),
    "O2": (person, "Mo coi gai", dict(TE, hip=1130, neck=930, hcy=775, top="#7d8a86", bot="#c9bfae", ao="vay", gau=1210, va="#c79a4a", toc="dai", toc_mau="#7a4a2e", skin="#f1cdb0", mat="cham")),
    "O3": (person, "Mo coi be", dict(TE, hip=1155, neck=970, hcy=825, r=144, top="#9a8a5a", bot="#6a5a4a", va="#5a7a9a", toc="nam", toc_mau="#5a4030", skin="#f1cdb0")),
    # chuột
    "CH": (rat, "Chi huy chuot", dict(ao="giap", top="#b9862f", mu="giap", vu_khi="thia", ti_le=.52, long="#a9a3ad")),
    "PV": (rat, "Chuot phuc vu", dict(ao="phucvu", top="#3b4a7a", ti_le=.48, long="#c9b8a6")),
    "C2": (rat, "Chuot linh 2", dict(ao="giap", top="#8d97a8", ti_le=.46, long="#8d8790", khan="#3f6fa8")),
    "C3": (rat, "Chuot linh 3", dict(ao="giap", top="#8d97a8", ti_le=.44, long="#c4a98a", khan="#4f9a5c")),
    "MB": (cat, "Meo beo", dict(ti_le=.66)),
    "L1": (squad, "Linh thia", dict(kieu="thia")),
    "L2": (squad, "Linh nia", dict(kieu="nia", long="#c4a98a")),
    "L3": (squad, "Linh ky binh", dict(kieu="ky_binh", long="#8d8790", ti_le=.46)),
    "L4": (squad, "Chuot thuong", dict(kieu="thuong")),
    "L5": (squad, "Chuot khay banh", dict(kieu="phuc_vu", long="#c9b8a6")),
}


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    out, codes = os.path.abspath(args[0]), args[1:] or list(CAST)
    os.makedirs(os.path.join(out, "hinh"), exist_ok=True)
    for code in codes:
        import ve_gp
        fn, name, o = CAST[code]
        ve_gp._mats.clear()
        for c in list(bpy.data.collections):
            bpy.data.collections.remove(c)
        spec = fn(code, name, o)
        spec["ten"] = name
        for a in list(bpy.data.grease_pencils):
            if not a.users:
                bpy.data.grease_pencils.remove(a)
        for m in list(bpy.data.materials):
            if not m.users:
                bpy.data.materials.remove(m)
        json.dump(spec, open(os.path.join(out, code + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        setup_scene((500, 760 if fn is person and o["r"] < 145 and o["hip"] < 1000 else 1060), 1400 if fn is person and o["hip"] < 1000 else 800, (700, 700))
        bpy.context.scene.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, code + ".blend"), compress=True)
        render(os.path.join(out, "hinh", code + ".png"), False)
        print("XONG", code, len(bpy.data.objects), flush=True)
