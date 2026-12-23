"""Tạo lớp chữ (tên nhân vật, tên chiêu, tiếng động truyện tranh) từ kich-ban.json thành file .ass.

    python lam_chu.py kich-ban.json xuat/chu.ass
"""
import json, sys

FONT = "Segoe UI Black"
HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: To,{FONT},150,&H00FFFFFF,&H00FFFFFF,&H00201814,&H80000000,0,0,0,0,100,100,2,0,1,10,5,5,0,0,0,1
Style: Nho,{FONT},46,&H00FFFFFF,&H00FFFFFF,&H00201814,&H80000000,0,0,0,0,100,100,1,0,1,6,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def tc(f):
    cs = round((f - 1) / 24 * 100)
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def bgr(h): return "&H" + h[4:6].upper() + h[2:4].upper() + h[0:2].upper() + "&"


def main(src, dst):
    j = json.load(open(src, encoding="utf-8"))
    cam, out = j["cam"], []

    def line(f0, f1, style, tags, text, layer=1):
        out.append(f"Dialogue: {layer},{tc(f0)},{tc(f1)},{style},,0,0,0,,{{{tags}}}{text}")

    pop = r"\fscx40\fscy40\t(0,90,\fscx112\fscy112)\t(90,170,\fscx100\fscy100)"
    chieu = [t for t in j["text"] if t["kind"] == "chieu"]
    for t in j["text"]:
        k, a, b = t["kind"], t["f0"], t["f1"]
        if k == "tua":
            line(a, b, "To", r"\an5\pos(960,98)\fs130\1c&H3ED2FF&\fad(0,200)" + pop, t["text"])
        elif k == "ten":
            c = bgr(t["color"])
            line(a, b, "To", rf"\an5\move(2300,905,960,905,0,130)\fs150\1c{c}\fad(0,60)", t["text"])
            line(a + 2, b, "Nho", r"\an5\move(-400,1022,960,1022,0,150)\fs54\fad(0,60)", t["sub"])
        elif k == "chieu":
            nxt = [q["f0"] for q in chieu if q["f0"] > a]                                     # chiêu sau hiện ra thì chiêu trước nhường chỗ
            b = min([b] + nxt)
            c = bgr(t["color"])
            line(a, b, "Nho", r"\an7\move(-600,832,80,832,0,130)\fs48\fad(0,120)", t["who"])
            line(a, b, "To", rf"\an7\move(-900,880,76,880,0,170)\fs124\1c{c}\fad(0,120)", t["text"])
        elif k == "tieng":
            cx, cy, w, h = cam[str(a)] if isinstance(cam, dict) else cam[a - 1]
            x = min(1660, max(260, (t["x"] - cx) / w * 1920 + 960))
            y = min(760, max(150, (t["y"] - cy) / h * 1080 + 540))
            line(a, b, "To", rf"\an5\pos({x:.0f},{y:.0f})\fs{t['size']}\frz{-t['ang']}\1c{bgr(t['color'])}\bord14\fad(0,120)" + pop, t["text"], 2)
        elif k == "thang":
            line(a, b, "To", r"\an5\pos(960,230)\fs190\1c&HCB9FFF&\fad(0,200)" + pop, t["text"])
    open(dst, "w", encoding="utf-8-sig", newline="\n").write(HEAD + "\n".join(out) + "\n")
    print("XONG", dst, len(out), "dong")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
