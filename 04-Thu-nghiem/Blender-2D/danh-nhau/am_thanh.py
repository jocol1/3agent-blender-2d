"""Tự tổng hợp nhạc nền và tiếng động cho trận đấu (chỉ dùng numpy, không dùng mẫu âm thanh có sẵn).

    python am_thanh.py kich-ban.json xuat/am-thanh.wav
"""
import json, sys, wave
import numpy as np

SR, FPS, DUR = 44100, 24, 60.0
N = int(SR * DUR)
rng = np.random.default_rng(7)


def T(d): return np.arange(int(SR * d)) / SR
def noise(d): return rng.uniform(-1, 1, int(SR * d))
def dec(d, k): return np.exp(-T(d) * k)


def band(x, lo=0, hi=20000):
    """Lọc dải tần bằng FFT, mép mềm."""
    X = np.fft.rfft(x, len(x) * 2)
    f = np.fft.rfftfreq(len(x) * 2, 1 / SR)
    g = 1 / (1 + (f / hi) ** 6)
    if lo:
        g = g * (1 - 1 / (1 + (f / lo) ** 6))
    return np.fft.irfft(X * g)[:len(x)]


def sweep(a, b, d, k=1.0, shape="sin"):
    t = T(d) / d
    ph = 2 * np.pi * np.cumsum(a * (b / a) ** (t ** k)) / SR
    return np.sin(ph) if shape == "sin" else np.sign(np.sin(ph)) * 0.5


def fade(x, a=0.004, b=0.03):
    x = x.copy()
    n, m = max(1, int(SR * a)), max(1, int(SR * b))
    x[:n] *= np.linspace(0, 1, n)
    x[-m:] *= np.linspace(1, 0, m)
    return x


def mix(*xs):
    o = np.zeros(max(len(x) for x in xs))
    for x in xs:
        o[:len(x)] += x
    return o


def at(x, d): return np.concatenate([np.zeros(int(SR * d)), x])
def bell(f, d=0.8, k=6): return (np.sin(2 * np.pi * f * T(d)) + 0.45 * np.sin(2 * np.pi * f * 2.76 * T(d)) * dec(d, 9)) * dec(d, k)


# ------------------------------------------------------------ tiếng động
def boom(d, low, k):
    return mix(sweep(low * 2.4, low * 0.6, d, 0.5) * dec(d, k) * 1.1, band(noise(d), 0, 900) * dec(d, k * 1.2) * 1.5,
               band(noise(d * 0.4), 900, 7000) * dec(d * 0.4, 16) * 0.6)


SFX = {
    "gio": lambda: fade(band(noise(3), 250, 900) * np.sin(np.pi * T(3) / 3) ** 2 * 0.8, 0.1, 0.3),
    "nhun": lambda: fade(sweep(260, 620, 0.16) * 0.5),
    "vut": lambda: fade(band(noise(0.26), 700, 5200) * np.sin(np.pi * T(0.26) / 0.26) ** 2 * 1.3),
    "trong": lambda: mix(*[at(sweep(190, 62, 0.4, 0.4) * dec(0.4, 9) + band(noise(0.4), 0, 1500) * dec(0.4, 28) * 0.5, x) for x in (0, 0.11)]),
    "nhay": lambda: fade(mix(sweep(180, 700, 0.25) * 0.4, band(noise(0.25), 500, 3000) * dec(0.25, 9) * 0.5)),
    "dap": lambda: mix(band(noise(0.22), 900, 9000) * dec(0.22, 38) * 1.5, sweep(900, 260, 0.2) * dec(0.2, 26) * 0.9, bell(1500, 0.3, 18) * 0.25),
    "roi": lambda: mix(sweep(130, 42, 0.45, 0.5) * dec(0.45, 8) * 1.2, band(noise(0.4), 0, 1100) * dec(0.4, 12)),
    "vector": lambda: fade(mix(sweep(320, 1500, 0.55, 1.4) * 0.28 * (1 + 0.6 * np.sin(2 * np.pi * 22 * T(0.55))), sweep(323, 1520, 0.55, 1.4) * 0.22, bell(2100, 0.5, 9) * 0.16), 0.02, 0.15),
    "no": lambda: boom(1.1, 62, 4.2),
    "ngac": lambda: fade(mix(sweep(420, 980, 0.18), at(sweep(980, 860, 0.2) * 0.6, 0.18)) * 0.45),
    "bung": lambda: mix(band(noise(0.12), 1500, 9000) * dec(0.12, 60) * 2, bell(1180, 0.35, 16) * 0.35),
    "dich": lambda: fade(mix(sweep(1700, 240, 0.2, 0.7, "sq") * 0.35, band(noise(0.22), 2000, 11000) * dec(0.22, 14) * 0.6)),
    "dam": lambda: mix(sweep(230, 52, 0.32, 0.4) * dec(0.32, 11) * 1.4, band(noise(0.2), 300, 3800) * dec(0.2, 26) * 1.5),
    "bay": lambda: fade(sweep(380, 1300, 0.8, 0.8) * (0.7 + 0.3 * np.sin(2 * np.pi * 13 * T(0.8))) * 0.33, 0.02, 0.2),
    "buoc": lambda: mix(bell(720, 0.3, 13) * 0.45, bell(1080, 0.3, 15) * 0.3, sweep(300, 640, 0.12) * 0.3),
    "truot": lambda: fade(band(noise(0.5), 1200, 4200) * dec(0.5, 5) * 0.7, 0.03, 0.1),
    "huyt": lambda: fade(sweep(1500, 420, 0.75, 0.9) * 0.3, 0.03, 0.08),
    "coc": lambda: mix(sweep(1250, 820, 0.14) * dec(0.14, 32) * 1.2, bell(640, 0.2, 26) * 0.6),
    "de": lambda: mix(*[at(np.sin(2 * np.pi * 4300 * T(0.05)) * np.sin(np.pi * T(0.05) / 0.05) * 0.2, b + i * 0.065) for b in (0, 0.62, 1.24) for i in range(4)]),
    "tram": lambda: fade(mix(sweep(48, 74, 1.1) * 0.9, sweep(96, 150, 1.1) * 0.35, band(noise(1.1), 0, 260) * 0.8) * np.linspace(0, 1, int(SR * 1.1)) ** 1.5, 0.1, 0.06),
    "sao": lambda: mix(*[at(bell(f, 0.45, 11) * 0.26, i * 0.035) for i, f in enumerate((1568, 2093, 2637))]),
    "mung": lambda: mix(*[at(tone(f, 0.16 if i < 3 else 0.5) * 0.4, i * 0.11) for i, f in enumerate((523, 659, 784, 1047))]),
    "tich": lambda: fade(mix(sweep(70, 560, 3.9, 1.6) * 0.4, sweep(105, 845, 3.9, 1.6) * 0.22, band(noise(3.9), 400, 5000) * 0.35) * np.linspace(0.05, 1, int(SR * 3.9)) ** 2, 0.1, 0.25),
    "khoc": lambda: fade(sweep(760, 480, 0.42) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * T(0.42))) * 0.32),
    "sieuno": lambda: mix(boom(2.8, 46, 1.5) * 1.1, band(noise(2.8), 100, 2400) * dec(2.8, 1.6) * 0.7, *[at(bell(f, 1.2, 4) * 0.14, 0.5 + i * 0.12) for i, f in enumerate((2637, 2093, 3136, 2349, 1760, 2637))]),
    "thang": lambda: mix(*[at(tone(f, d) * 0.4, s) for f, s, d in ((523, 0, .13), (523, .15, .13), (523, .3, .13), (698, .45, .35), (880, .85, .2), (1047, 1.07, .9), (698, 1.07, .9), (523, 1.07, .9))]),
}


# ------------------------------------------------------------ nhạc nền
def tone(f, d, kind="lead"):
    t = T(d)
    if kind == "bass":
        x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 7)) * dec(d, 4)
    elif kind == "pluck":
        x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in (1, 2, 3, 4)) * dec(d, 13)
    else:
        v = f * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 5))
        ph = 2 * np.pi * np.cumsum(v) / SR
        x = sum(np.sin(ph * k) / k for k in (1, 3, 5, 7)) * (0.35 + 0.65 * dec(d, 5))
    return fade(x, 0.005, min(0.04, d / 3))


def midi(n): return 440 * 2 ** ((n - 69) / 12)


music = np.zeros(N + SR * 4)
BEAT = 0.4                                                                                   # 150 nhịp/phút


def put(x, t, g=1.0):
    i = int(t * SR)
    if 0 <= i < N:
        music[i:i + len(x)] += x[:len(music) - i] * g


KICK = sweep(150, 44, 0.24, 0.35) * dec(0.24, 11)
SNARE = band(noise(0.18), 900, 8000) * dec(0.18, 22) + sweep(240, 160, 0.18) * dec(0.18, 24) * 0.5
HAT = band(noise(0.05), 7000, 16000) * dec(0.05, 70)
ROOTS = [45, 41, 43, 40]                                                                     # Am F G Em
RIFF = [[69, 0, 72, 69, 76, 0, 74, 72], [69, 0, 72, 77, 76, 0, 72, 69], [71, 0, 74, 71, 79, 0, 76, 74], [71, 0, 74, 76, 79, 76, 74, 71]]


def groove(t0, t1, drums=1.0, lead=1.0, up=0, bass=1.0):
    n, e = 0, BEAT / 2
    while t0 + n * e < t1 - 0.02:
        t, bar, s = t0 + n * e, (n // 8) % 4, n % 8
        if drums:
            if s in (0, 3, 4):
                put(KICK, t, 0.75 * drums)
            if s in (2, 6):
                put(SNARE, t, 0.42 * drums)
            put(HAT, t, 0.2 * drums)
        if bass:
            put(tone(midi(ROOTS[bar] + up + (12 if s in (3, 7) else 0)), e * 0.95, "bass"), t, 0.3 * bass)
        if lead and RIFF[bar][s]:
            put(tone(midi(RIFF[bar][s] + up), e * 1.5), t, 0.13 * lead)
        n += 1


def notes(t0, seq, step, g=0.2, kind="pluck", d=0.3):
    for i, v in enumerate(seq):
        for q in (v if isinstance(v, tuple) else (v,)):
            if q:
                put(tone(midi(q), d, kind), t0 + i * step, g)


F = lambda f: (f - 1) / FPS
groove(0.0, F(97), 0.0, 0.0, bass=0.6), notes(0.0, [69, 0, 72, 0, 76, 0, 72, 0, 69, 0, 72, 0, 77, 0, 76, 0, 71, 0, 74, 0], 0.2, 0.22)
groove(F(97), F(169), 0.8, 0.0)
groove(F(169), F(374), 1.0, 0.9)
groove(F(374), F(566), 1.0, 1.0, up=2)
notes(F(566), [84, 0, 88, 0, 91, 0, 88, 0], 0.13, 0.2)                                         # Mochi vô tư nhảy, rồi im lặng
groove(F(673), F(814), 1.0, 1.0, up=5)
notes(F(885), [57, 0, 0, 60, 0, 0, 64, 0], 0.13, 0.2, d=0.4)
groove(F(912), F(1064), 1.1, 1.0, up=3)
for i in range(12):                                                                          # hồi hộp chờ Supernova
    put(KICK, F(1130) + i * 0.4 * (1 - i * 0.012), 0.35 + 0.03 * i)
notes(F(1130), [57, 58] * 12, 0.165, 0.16, "bass", 0.2)
notes(F(1300), [72, 0, 76, 0, 79, 0, 76, 0, 74, 0, 77, 0], 0.18, 0.2)                          # bình yên sau vụ nổ
notes(F(1398), [(60, 64, 67), 0, 72, 0, 76, 0, (72, 76, 79, 84)], 0.14, 0.17, d=0.6)
music = music[:N]


# ------------------------------------------------------------ trộn
def main(src, dst):
    sfx = json.load(open(src, encoding="utf-8"))["sfx"]
    L, R = np.zeros(N + SR * 5), np.zeros(N + SR * 5)
    duck = np.ones(N)
    for f, name, g, pan in sfx:
        x, i = SFX[name]() * g * 0.55, int(F(f) * SR)
        L[i:i + len(x)] += x * np.sqrt(0.5 * (1 - pan * 0.7)) * 1.4
        R[i:i + len(x)] += x * np.sqrt(0.5 * (1 + pan * 0.7)) * 1.4
        if name in ("no", "sieuno", "dam", "thang"):                                          # nhạc nhỏ lại khi có va chạm lớn
            n = min(int(SR * (1.6 if name in ("sieuno", "thang") else 0.45)), N - i)
            duck[i:i + n] = np.minimum(duck[i:i + n], np.linspace(0.45, 1, n))
    m = band(music, 35, 9000) * duck * 0.62
    side = np.roll(m, int(SR * 0.011)) * 0.35                                                # hơi rộng hai tai
    out = np.stack([L[:N] + m + side * 0.5, R[:N] + m - side * 0.5], 1)
    out[-int(SR * 0.5):] *= np.linspace(1, 0, int(SR * 0.5))[:, None]
    out = np.tanh(out / np.percentile(np.abs(out), 99.7) * 0.85) * 0.89
    with wave.open(dst, "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((out * 32767).astype("<i2").tobytes())
    print("XONG", dst, "đỉnh %.2f" % np.abs(out).max(), "RMS từng 5 giây:", [round(float(np.sqrt((out[i:i + SR * 5] ** 2).mean())), 3) for i in range(0, N, SR * 5)])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1], sys.argv[2])
