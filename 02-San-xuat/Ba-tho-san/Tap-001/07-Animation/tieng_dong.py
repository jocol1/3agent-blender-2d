"""Tiếng động của tập phim, tổng hợp bằng numpy (không dùng mẫu có sẵn). SFX[tên]() trả về mảng mono 48 kHz."""
import numpy as np

SR, FPS = 48000, 24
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
    n, m = max(1, min(int(SR * a), len(x) // 2)), max(1, min(int(SR * b), len(x) // 2))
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



# ------------------------------------------------------------ nhạc cụ
def flute(f, d, rung=1.0):
    """Sáo: hơi thở + rung nhẹ."""
    t = T(d)
    v = f * (1 + .006 * rung * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .18) * 4, 0, 1))
    ph = 2 * np.pi * np.cumsum(v) / SR
    x = np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph)
    hoi = band(noise(d), f * .9, f * 3.2) * .10
    return fade((x + hoi) * np.minimum(1, .75 + .25 * np.sin(2 * np.pi * 5.1 * t)) * .6, min(.05, d / 4), min(.09, d / 3))


def strings(f, d, sang=1400):
    t = T(d)
    x = sum(2 * ((f * k * t + p) % 1) - 1 for k, p in ((.997, 0), (1, .3), (1.004, .6)))
    return fade(band(x / 3, 0, sang), min(.35, d / 3), min(.45, d / 3))


def cry(f0, f1, d, rate=7):
    t = T(d)
    f = np.linspace(f0, f1, len(t)) * (1 + .03 * np.sin(2 * np.pi * rate * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * k) / k for k in range(1, 9))
    return fade(band(x, 300, 2600) * .3, .03, .08)


def giggle(base, n, seed):
    r = np.random.default_rng(seed)
    o, t = [], 0
    for i in range(n):
        d = r.uniform(.07, .1)
        o.append(at(cry(base * r.uniform(1.05, 1.25), base * .92, d) * (1 - i / n * .5), t))
        t += d + r.uniform(.04, .07)
    return mix(*o)


def melody(seq, step, g=.4, kind="flute"):
    o, t = [], 0
    for m, n in seq:
        if m:
            f = 440 * 2 ** ((m - 69) / 12)
            o.append(at((flute(f, n * step * 1.04) if kind == "flute" else bell(f, max(.5, n * step), 4)) * g, t))
        t += n * step
    return mix(*o)


def squeak(seed):
    r = np.random.default_rng(seed)
    d = r.uniform(.05, .11)
    return fade(sweep(r.uniform(2600, 3400), r.uniform(3000, 4300), d) * .22, .005, .03)


def many(fn, n, dur, seed, g=1.0):
    r = np.random.default_rng(seed)
    return mix(*[at(fn(seed * 100 + i) * g * r.uniform(.5, 1), r.uniform(0, dur)) for i in range(n)])


# giai điệu của người thổi sáo, dùng xuyên suốt phim
SAO1 = [(74, 1), (77, .5), (79, .5), (81, 1.5), (79, .5), (77, 1), (76, .5), (72, .5), (74, 2)]
SAO2 = [(77, 1), (81, .5), (82, .5), (84, 1.5), (81, .5), (79, 1), (77, .5), (76, .5), (74, 2)]

SFX.update({
    "bop": lambda: mix(band(noise(.09), 800, 6000) * dec(.09, 45) * 1.8, sweep(420, 150, .12) * dec(.12, 25) * .7),
    "cot": lambda: mix(sweep(520, 210, .16) * dec(.16, 24) * 1.3, bell(930, .4, 12) * .35, at(sweep(300, 180, .1) * dec(.1, 30) * .5, .09)),
    "giay": lambda: mix(*[at(band(noise(.09), 2200, 9000) * dec(.09, 30) * .5, i * .08) for i in range(4)]),
    "go_cua": lambda: mix(*[at(mix(sweep(170, 80, .16) * dec(.16, 22) * 1.6, band(noise(.08), 300, 2200) * dec(.08, 50)), x) for x in (0, .2, .4, .78, .98)]),
    "bung_soi": lambda: fade(sweep(95, 60, 1.15) * (.5 + .5 * np.sin(2 * np.pi * 11 * T(1.15) + 6 * np.sin(2 * np.pi * 1.4 * T(1.15)))) * 1.0 + band(noise(1.15), 90, 420) * (.5 + .5 * np.sin(2 * np.pi * 13 * T(1.15))) * .9, .08, .25),
    "cua": lambda: fade(band(np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(62, 118, int(SR * 1.3)) * (1 + .25 * np.sin(2 * np.pi * 2.3 * T(1.3)))) / SR)), 500, 2600) * .5, .1, .25),
    "sap_cua": lambda: mix(boom(.9, 58, 6) * .9, at(bell(210, .7, 8) * .25, .01)),
    "chit": lambda: many(squeak, 14, .9, 3, 1.3),
    "buoc_chuot": lambda: fade(many(lambda s: band(noise(.03), 1500 + s % 7 * 300, 7000) * dec(.03, 110) * .55, 90, 2.3, 5), .2, .5),
    "meo": lambda: fade(cry(520, 900, .22, 3), .03, .001)[:int(SR * .21)].tolist() + cry(900, 480, .55, 5).tolist(),
    "tre_cuoi": lambda: mix(giggle(520, 8, 1) * .7, at(giggle(610, 9, 2) * .6, .35), at(giggle(470, 7, 3) * .6, .8), at(giggle(570, 8, 4) * .5, 1.3)),
    "lap_lanh": lambda: mix(*[at(bell(f, .9, 5) * .17, i * .055) for i, f in enumerate((1568, 1976, 2349, 2637, 3136))]),
    "loc": lambda: fade(band(noise(2.6), 180, 1500) * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(np.linspace(3, 9, int(SR * 2.6))) / SR)) * 1.5, .25, .6),
    "cau_sao": lambda: melody(SAO1, .27, .5),
    "cau_sao_vui": lambda: melody([(74, .5), (77, .5), (81, .5), (77, .5), (79, .5), (76, .5), (77, 1), (74, .5), (77, .5), (81, .5), (84, .5), (82, .5), (79, .5), (81, 1.5)], .24, .45),
    "cau_sao_toi": lambda: mix(melody([(m - 12, n) for m, n in SAO1], .2, .5), melody([(m - 11, n) for m, n in SAO1], .2, .18)),
    "song": lambda: mix(fade(sweep(900, 90, .9, .6) * .5, .01, .2), boom(.9, 50, 4) * .8, fade(band(noise(.9), 300, 2600) * dec(.9, 4), .01, .1)),
    "khien": lambda: mix(bell(660, 1.6, 2.4) * .3, bell(990, 1.5, 3) * .2, fade(sweep(300, 700, .5) * .2, .05, .2)),
    "xu": lambda: mix(*[at(bell(f, .35, 14) * .3, x) for f, x in ((3100, 0), (2700, .07), (3400, .13), (2900, .22), (3250, .3))]),
    "tich_ngan": lambda: fade(sweep(80, 420, .9, 1.4) * np.linspace(.1, 1, int(SR * .9)) * .5, .05, .1),
    "tho": lambda: fade(band(noise(.55), 900, 5200) * np.sin(np.pi * T(.55) / .55) ** 1.5 * .9, .05, .05),
    "thia_roi": lambda: mix(*[at(mix(bell(1850, .8, 7) * .35, bell(2780, .5, 10) * .2) * a, x) for x, a in ((0, 1), (.19, .6), (.31, .4), (.38, .25))]),
    "giap_vo": lambda: mix(*[at(mix(bell(1240, .7, 8) * .4, band(noise(.15), 1800, 9000) * dec(.15, 30) * .7) * a, x) for x, a in ((0, 1), (.12, .5), (.27, .35), (.4, .2))]),
    "sut_sit": lambda: mix(*[at(fade(band(noise(.13), 1500, 6000) * .4, .05, .03), x) for x in (0, .22, .62)], at(cry(720, 560, .3) * .5, .9)),
    "khoc_nam": lambda: mix(*[at(cry(250 - i * 12, 190, .32 + .08 * (i % 2), 6) * (1.0 - .12 * i), i * .47) for i in range(5)]),
    "ron_ren": lambda: mix(*[at(tone(f, .16, "pluck") * .45, i * .27) for i, f in enumerate((220, 233, 220, 208, 220, 233))]),
    "nhai": lambda: mix(*[at(band(noise(.08), 600, 4200) * dec(.08, 38) * 1.1, i * .24) for i in range(6)]),
    "may_va": lambda: mix(*[at(mix(sweep(900, 1500, .08) * .12, band(noise(.05), 3000, 9000) * .15), i * .3) for i in range(9)]),
    "cu": lambda: mix(fade(sweep(420, 370, .28) * .55, .06, .1), at(fade(sweep(410, 340, .6) * .6, .07, .25), .42)),
})
