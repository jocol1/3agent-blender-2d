"""Hậu kỳ: chữ trên hình, chỉnh màu từng đoạn, ghép khung hình với âm thanh, phụ đề.

    python hau_ky.py canh C01 <thư mục khung>     -> 08-Hau-ky/Canh/C01.mp4
    python hau_ky.py tap                          -> phụ đề .srt + danh sách ghép 08-Hau-ky/ghep.txt
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TAP = os.path.dirname(HERE)
HK = os.path.join(TAP, "08-Hau-ky")
os.makedirs(os.path.join(HK, "Canh"), exist_ok=True)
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
Style: Giay,{FONT},64,&H00203048,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,1,1.2,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

MAU = {
    "dem": "eq=brightness=-0.055:saturation=0.90:contrast=1.03:enable='{e}',colorbalance=rs=-0.06:gs=-0.01:bs=0.09:rm=-0.07:gm=-0.02:bm=0.05:enable='{e}'",
    "toi": "eq=brightness=-0.075:saturation=0.88:contrast=1.06:enable='{e}',colorbalance=rs=0.0:bs=0.08:rm=-0.04:gm=-0.04:bm=0.05:enable='{e}'",
    "ky_uc": "eq=brightness=0.01:saturation=0.72:contrast=0.97:enable='{e}',colorbalance=rm=0.09:gm=0.03:bm=-0.09:rh=0.05:bh=-0.07:enable='{e}'",
    "dong": "eq=brightness=-0.02:saturation=0.60:contrast=1.0:enable='{e}',colorbalance=rm=-0.05:bm=0.06:bs=0.05:enable='{e}'",
}


def doc(ma):
    return json.load(open(os.path.join(TAP, "02-Phan-canh", ma + ".json"), encoding="utf-8"))


def tc(f):
    cs = max(0, round((f - 1) / 24 * 100))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def bgr(h):
    return "&H" + h[4:6].upper() + h[2:4].upper() + h[0:2].upper() + "&"


def chu(ma):
    out = []

    def line(f0, f1, style, tags, text, layer=1):
        out.append(f"Dialogue: {layer},{tc(f0)},{tc(f1)},{style},,0,0,0,,{{{tags}}}{text}")
    pop = r"\fscx40\fscy40\t(0,90,\fscx112\fscy112)\t(90,170,\fscx100\fscy100)"
    for t in doc(ma)["chu"]:
        k, a, b = t["kind"], t["f0"], t["f1"]
        if k == "ten":
            line(a, b, "To", rf"\an5\move(2300,885,960,885,0,150)\fs150\1c{bgr(t['color'])}\fad(0,120)", t["text"])
            line(a + 2, b, "Nho", r"\an5\move(-500,1004,960,1004,0,170)\fs52\fad(0,120)", t["phu"])
        elif k == "chieu":
            line(a, b, "Nho", r"\an7\move(-600,826,80,826,0,130)\fs48\fad(0,140)", t["ai"])
            line(a, b, "To", rf"\an7\move(-1200,874,76,874,0,170)\fs112\1c{bgr(t['color'])}\fad(0,140)", t["text"])
        elif k == "tua":
            line(a, b, "Nho", r"\an5\pos(960,385)\fs64\1c&HD8E6F2&\fad(500,500)", t["phu"])
            line(a + 8, b, "To", r"\an5\pos(960,545)\fs170\1c&H3ED2FF&\fad(700,500)\t(0,3300,\fscx106\fscy106)", t["text"])
        elif k == "het":
            line(a, b, "To", r"\an5\pos(960,540)\fs150\1c&H3ED2FF&\fad(500,600)", t["text"])
        elif k == "to":
            line(a, b, "Giay", r"\an5\pos(952,182)\fs96\1c&H2A2AB0&\fad(80,60)", t["text"])
            line(a + 3, b, "Giay", r"\an5\pos(970,715)\fs62\fad(80,60)", t["dong"])
            line(a + 6, b, "Giay", r"\an5\pos(972,850)\fs56\1c&H1A6AB4&\fad(80,60)", t["thuong"])
        elif k == "hopdong":
            line(a, b, "Giay", r"\an5\pos(950,205)\fs92\1c&H2A2AB0&\fad(80,60)", t["text"])
            line(a + 3, b, "Giay", r"\an5\pos(962,500)\fs46\fad(80,60)", t["dong"])
            line(a + 6, b, "Giay", r"\an5\pos(975,800)\fs46\1c&H1A6AB4&\fad(80,60)", t["thuong"])
    p = os.path.join(HK, "Canh", ma + ".ass")
    open(p, "w", encoding="utf-8").write(HEAD + "\n".join(out) + "\n")
    return p


def canh(ma, khung):
    J = doc(ma)
    chu(ma)
    N, co = J["cuoi"], set(int(f[:-4]) for f in os.listdir(khung) if f.endswith(".jpg"))
    can = set(J["khung"])
    if can - co:
        sys.exit(f"{ma}: còn thiếu {len(can - co)} khung")
    loc = []
    mau = sorted(J["mau"], key=lambda q: q[0])
    for i, (f, m) in enumerate(mau):
        if m in MAU:
            z = mau[i + 1][0] if i + 1 < len(mau) else N + 1
            loc.append(MAU[m].format(e=f"between(n,{f - 1},{z - 2})"))
    loc += [f"ass={ma}.ass", "format=yuv420p"]
    out = os.path.join(HK, "Canh", ma + ".mp4")
    wav = os.path.join(TAP, "05-Am-thanh", "Tron", ma + ".wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", "24", "-c:v", "mjpeg", "-i", "-", "-i", wav, "-vf", ",".join(loc), "-r", "24",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "pcm_s16le", "-f", "mov", "-t", f"{N / 24:.6f}", out], stdin=subprocess.PIPE, cwd=os.path.join(HK, "Canh"))
    d = None
    for f in range(1, N + 1):
        if f in can:
            d = open(os.path.join(khung, f"{f:05d}.jpg"), "rb").read()
        p.stdin.write(d)
    p.stdin.close()
    print(ma, "ghép xong" if p.wait() == 0 else "LỖI", N, "khung")


def srt_t(s):
    ms = round(s * 1000)
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def cat(t, n=78):
    """Cắt lời dài thành các đoạn phụ đề dễ đọc, ưu tiên ngắt ở dấu câu."""
    if len(t) <= n:
        return [t]
    best = None
    for m in re.finditer(r"[.!?…,:] ", t):
        q = m.end()
        diem = abs(q - len(t) / 2) + (12 if t[m.start()] in ",:" else 0)
        if best is None or diem < best[0]:
            best = (diem, q)
    q = best[1] if best and 12 < best[1] < len(t) - 12 else t.rfind(" ", 0, len(t) // 2 + 6) + 1
    return cat(t[:q].strip(), n) + cat(t[q:].strip(), n)


def dong(t, n=42):
    if len(t) <= n:
        return t
    m = min((i for i, c in enumerate(t) if c == " "), key=lambda i: abs(i - len(t) / 2))
    return t[:m] + "\n" + t[m + 1:]


def tap():
    t0, out, ds = 0.0, [], []
    for i in range(1, 11):
        ma = f"C{i:02d}"
        J = doc(ma)
        for d in J["loi"]:
            a, b = t0 + (d["f0"] - 1) / 24, t0 + (d["f1"] - 1) / 24 + .12
            ph = cat(d["loi"])
            tong = sum(len(x) for x in ph)
            for x in ph:
                e = a + (b - a) * len(x) / tong
                out.append([a, e, dong(x)])
                a, b, tong = e, b, tong - len(x)
        ds.append(f"file 'Canh/{ma}.mp4'")
        t0 += J["cuoi"] / 24
    for i, q in enumerate(out):
        if i + 1 < len(out):
            q[1] = min(max(q[1], q[0] + .8), out[i + 1][0] - .02)
    p = os.path.join(HK, "nguoi-thoi-sao.srt")
    open(p, "w", encoding="utf-8").write("\n".join(f"{i + 1}\n{srt_t(a)} --> {srt_t(b)}\n{t}\n" for i, (a, b, t) in enumerate(out)))
    open(os.path.join(HK, "ghep.txt"), "w", encoding="utf-8").write("\n".join(ds) + "\n")
    print("phụ đề", len(out), "đoạn, tổng", round(t0 / 60, 2), "phút; ngắn nhất", round(min(b - a for a, b, _ in out), 2), "s; đọc nhanh nhất", round(max(len(t) / (b - a) for a, b, t in out), 1), "ký tự/giây")


if __name__ == "__main__":
    canh(*sys.argv[2:]) if sys.argv[1] == "canh" else chu(sys.argv[2]) if sys.argv[1] == "chu" else tap()
