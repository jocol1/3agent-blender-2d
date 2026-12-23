"""Trộn âm thanh một cảnh: lời thoại rõ nhất, nhạc tự nhỏ lại khi có người nói, tiếng động khớp khung hình.

    python tron.py C01      ->  05-Am-thanh/Tron/C01.wav (48 kHz, stereo) + cảnh báo nếu thiếu tiếng
"""
import json
import os
import sys
import wave

import numpy as np
import tieng_dong as td
from tieng_dong import (SAO1, SAO2, SFX, SR, T, band, bell, dec, fade, flute, midi, noise, strings, sweep, tone)

TAP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

KICK = sweep(140, 44, .26, .35) * dec(.26, 10)
SNARE = band(noise(.18), 900, 8000) * dec(.18, 22) + sweep(240, 160, .18) * dec(.18, 24) * .5
TOM = sweep(150, 70, .4, .5) * dec(.4, 8)
HAT = band(noise(.05), 7000, 16000) * dec(.05, 70)
SHAKE = band(noise(.07), 4500, 12000) * dec(.07, 40)

# hợp âm: (bè trầm, ba nốt)
C = dict(Dm=(38, (62, 65, 69)), Am=(45, (60, 64, 69)), Gm=(43, (62, 67, 70)), Bb=(46, (62, 65, 70)), F=(41, (60, 65, 69)), C=(48, (60, 64, 67)), A=(45, (61, 64, 69)), G=(43, (59, 62, 67)), Em=(40, (59, 64, 67)), Eb=(39, (58, 63, 67)))


class Cue:
    """Một đoạn nhạc lặp: viết từng lớp theo phách (4/4)."""

    def __init__(self, bpm, prog):
        self.b, self.prog = 60 / bpm, [C[p] for p in prog.split()]
        self.len = int(len(prog.split()) * 4 * self.b * SR)
        self.x = np.zeros(self.len + SR * 4)

    def put(self, y, beat, g):
        i = int(beat * self.b * SR)
        self.x[i:i + len(y)] += y[:len(self.x) - i] * g

    def pad(self, g=.09, sang=1300, up=0):
        for i, (r, tri) in enumerate(self.prog):
            for m in tri:
                self.put(strings(midi(m + up), 4 * self.b * 1.08, sang), i * 4, g)
        return self

    def bass(self, pat=((0, 1), (2, 1)), g=.28, up=0):
        for i, (r, _) in enumerate(self.prog):
            for b, d in pat:
                self.put(tone(midi(r + up), d * self.b, "bass"), i * 4 + b, g)
        return self

    def arp(self, order=(0, 1, 2, 3, 2, 1), step=.5, g=.17, up=12, bells=False):
        n = int(4 / step)
        for i, (r, tri) in enumerate(self.prog):
            q = list(tri) + [tri[0] + 12]
            for k in range(n):
                m = q[order[k % len(order)] % 4] + up
                self.put(bell(midi(m), .9, 5) * .6 if bells else tone(midi(m), max(.35, self.b * step * 1.6), "pluck"), i * 4 + k * step, g)
        return self

    def oom(self, g=.16):
        """Bùm-chát kiểu hoạt hình vui."""
        for i, (r, tri) in enumerate(self.prog):
            for k in (0, 2):
                self.put(tone(midi(r + (0 if k == 0 else 7)), .3, "bass"), i * 4 + k, g * 1.8)
                for m in tri:
                    self.put(tone(midi(m), .16, "pluck"), i * 4 + k + 1, g)
        return self

    def mel(self, seq, g=.3, at=0, kind="flute", up=0):
        b = at
        for m, d in seq:
            if m:
                f = midi(m + up)
                y = flute(f, d * self.b * 1.03) if kind == "flute" else bell(f, max(.6, d * self.b * 1.4), 4) * .7 if kind == "bell" else tone(f, max(.3, d * self.b * 1.3), "pluck") if kind == "pluck" else strings(f, d * self.b * 1.1, 2600) if kind == "str" else tone(f, d * self.b)
                self.put(y, b, g)
            b += d
        return self

    def drum(self, y, beats, g=.4, bars=None):
        for i in range(len(self.prog)):
            if bars is None or i in bars:
                for b in beats:
                    self.put(y, i * 4 + b, g)
        return self

    def loop(self, n):
        """Lặp tới n mẫu, đuôi ngân chồng lên vòng sau."""
        o = np.zeros(n + len(self.x))
        for s in range(0, n, self.len):
            o[s:s + len(self.x)] += self.x
        return o[:n]


VUI = [(69, .5), (72, .5), (74, .5), (76, .5), (0, .5), (74, .5), (72, 1), (69, .5), (67, .5), (69, 1), (0, 2), (69, .5), (72, .5), (74, .5), (76, .5), (0, .5), (79, .5), (76, 1), (74, .5), (72, .5), (74, 1), (0, 2)]
HANH = [(74, .75), (74, .25), (77, .5), (81, .5), (79, .5), (77, .5), (76, 1), (74, .75), (74, .25), (76, .5), (77, .5), (74, 2)]


def nhac(name):
    c = Cue
    if name == "hai":
        return c(124, "F Dm Bb C F Dm Gm C").oom().mel(VUI, .13, 0, "pluck", 0).mel(VUI, .13, 16, "pluck", 0).drum(SHAKE, (.5, 1.5, 2.5, 3.5), .12)
    if name == "bi_an":
        return c(76, "Dm Bb Gm A").pad(.055, 900).arp((0, 2, 1, 3), 1, .11).bass(((0, 2),), .2).mel([(0, 6), (81, .5), (80, .5), (77, 1), (0, 8)], .07, 0, "bell")
    if name == "rinh":
        return c(104, "Dm Dm Gm A").bass(((0, .3), (1, .3), (2, .3), (3, .3)), .3).mel([(74, .3), (0, .7), (73, .3), (0, .7), (74, .3), (0, .2), (77, .3), (0, 1.2), (0, 4)] * 2, .2, 0, "pluck").drum(SHAKE, (1, 3), .12)
    if name == "sao_xa":
        return c(66, "Dm Bb F A").pad(.04, 700).mel(SAO1, .13).mel(SAO2, .13, 8)
    if name == "sao_am":
        return c(72, "Dm Bb F C").pad(.05, 1000).arp(g=.07).mel(SAO1, .26).mel(SAO2, .26, 8)
    if name == "quan_chuot":
        return c(112, "Dm Dm Gm A").bass(((0, .5), (1, .5), (2, .5), (3, .5)), .3).drum(TOM, (0, 1.5, 2), .4).drum(SNARE, (1, 3, 3.5), .16).mel(HANH, .14, 0, "str", -12).mel(HANH, .10, 8, "pluck")
    if name == "tran":
        return c(150, "Dm Bb C A Dm Bb Gm A").bass(((0, .5), (.5, .5), (1.5, .5), (2, .5), (3, .5), (3.5, .5)), .3).drum(KICK, (0, 1.5, 2), .6).drum(SNARE, (1, 3), .34).drum(HAT, [i * .5 for i in range(8)], .14).arp((0, 1, 2, 3), .5, .13).mel(HANH + [(0, 8)], .13, 0, "lead").mel(HANH, .12, 16, "lead", 3)
    if name == "tran_sao":
        return c(138, "Dm Eb Dm A").bass(((0, .5), (1, .5), (1.5, .5), (2.5, .5), (3, .5)), .3).drum(KICK, (0, 1.5, 2.5), .55).drum(SNARE, (1, 3), .25).pad(.06, 1500).mel(SAO1, .2).mel(SAO2, .2, 8)
    if name == "hac_am":
        return c(70, "Dm Eb Dm A").pad(.085, 700, -12).bass(((0, 3.5),), .34).drum(TOM, (0,), .35).mel([(0, 4), (69, 1), (70, 1), (69, 2), (0, 8)], .07, 0, "str")
    if name == "ky_dieu":
        return c(108, "F Bb C F Dm Gm C F").arp((0, 1, 2, 3, 2, 1, 0, 2), .5, .12, 12, True).pad(.05, 1600).bass(((0, 1.5), (2, 1.5)), .2).mel([(81, 1.5), (79, .5), (77, 1), (74, 1), (77, 1.5), (76, .5), (74, 2), (72, 1), (74, 1), (76, 1), (79, 1), (77, 4)], .13, 0, "bell").drum(SHAKE, (1, 3), .1)
    if name == "am_ap":
        return c(84, "F C Dm Bb F C Bb C").arp((0, 1, 2, 3, 2, 1), .5, .13, 0).pad(.045, 1100).mel([(77, 1), (79, 1), (81, 2), (79, 1), (76, 1), (72, 2), (74, 1), (77, 1), (81, 2), (79, 2), (77, 2)], .10)
    if name == "ky_uc":
        return c(80, "F Dm Bb C").arp((0, 2, 1, 3), .5, .13, 12, True).pad(.05, 1000).mel([(m + 0, d) for m, d in SAO2], .12, 0)
    if name == "buon":
        return c(60, "Dm Bb Gm A").pad(.085, 1100).arp((0, 1, 2, 1), 1, .10, 0).mel([(m - 12, d) for m, d in SAO1], .13, 0, "str").mel([(m - 12, d) for m, d in SAO2], .13, 8, "str")
    if name == "hoan_doi":
        return c(64, "Dm Bb Gm A").pad(.08, 900, -12).pad(.03, 2400, 12).mel(SAO1, .2).mel(SAO2, .2, 8).bass(((0, 3.5),), .26).drum(TOM, (0, 2), .2)
    if name == "lua_chon":
        return c(66, "Dm C Bb F Gm Dm Bb C").pad(.07, 1200).arp((0, 1, 2, 3), 1, .11, 0).mel(SAO1, .09, 0, "bell").mel(SAO2, .12, 16, "str", -12)
    if name == "oa_khoc":
        return c(66, "Bb C F Dm Bb C F F").pad(.1, 1700).arp((0, 1, 2, 3, 2, 1), .5, .1).bass(((0, 3.5),), .22).mel([(m + 3, d) for m, d in SAO1], .14, 0, "str").mel([(m, d) for m, d in SAO2], .12, 16)
    if name == "binh_minh":
        return c(92, "F Bb F C Dm Bb C F").arp((0, 1, 2, 3, 2, 1, 2, 1), .5, .12).pad(.06, 1500).bass(((0, 1.8), (2, 1.8)), .2).mel([(72, 1), (77, 1), (81, 1.5), (79, .5), (77, 2), (74, 2), (72, 1), (77, 1), (79, 1.5), (81, .5), (79, 4)], .13)
    if name == "tram_lang":
        return c(62, "Dm Gm Bb A").pad(.07, 900).arp((0, 2, 1, 2), 1, .08, 0)
    if name == "ket_nhe":
        return c(96, "F Dm Bb C").oom(.10).pad(.03, 1000).mel([(0, 4), (72, 1), (69, 1), (65, 2), (0, 8)], .1)
    if name == "ket":
        return c(112, "F C Dm Bb F C Bb C").oom(.15).pad(.05, 1600).mel([(m + 3, d) for m, d in SAO1], .17).mel([(77, 1), (81, 1), (84, 1.5), (81, .5), (79, 1), (77, 1), (79, 1), (81, 1)], .17, 8).mel([(m + 3, d) for m, d in SAO1], .12, 16, "bell").drum(TOM, (0, 2), .25).drum(SNARE, (1, 3, 3.5), .12).drum(SHAKE, (.5, 1.5, 2.5), .12)
    if name == "tua":
        q = c(88, "Dm Bb C Dm").pad(.12, 2200).drum(TOM, (0, .5, 2), .5, (0,)).mel(SAO1, .34).mel(SAO1, .1, 0, "bell", 12)
        return q
    raise KeyError(name)


def vang(x, d=1.6, g=.25):
    """Độ vang phòng nhẹ."""
    ir = noise(d) * dec(d, 4.2)
    ir[:int(SR * .012)] = 0
    ir = band(ir, 200, 5200)
    n = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]
    return x + w * g / np.sqrt((ir ** 2).sum())


def main(ma):
    J = json.load(open(os.path.join(TAP, "02-Phan-canh", ma + ".json"), encoding="utf-8"))
    N = int(J["cuoi"] / 24 * SR)
    at = lambda f: int((f - 1) / 24 * SR)  # noqa: E731
    V, S, M = np.zeros((2, N + SR * 6)), np.zeros((2, N + SR * 6)), np.zeros(N + SR * 6)
    thieu = []
    for d in J["loi"]:
        p = os.path.join(TAP, "05-Am-thanh", "Giong", f"{d['ma']}_{d['vai']}.wav")
        if not os.path.exists(p):
            thieu.append(d["ma"])
            continue
        with wave.open(p) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        if d["vai"] == "CHU":
            x = band(x, 120, 1500) * 1.2                                                       # nói vọng qua cửa
        i = at(d["f0"])
        V[:, i:i + len(x)] += x
    for f, name, g, pan in J["tieng"]:
        x = np.asarray(SFX[name](), float) * g * .42
        i = at(f)
        n = min(len(x), S.shape[1] - i)
        S[0, i:i + n] += x[:n] * (1 - max(0, pan) * .6)
        S[1, i:i + n] += x[:n] * (1 + min(0, pan) * .6)
    Q = sorted(J["nhac"], key=lambda q: q[0])
    for k, (f, name, g) in enumerate(Q):
        if name == "im":
            continue
        a, b = at(f), at(Q[k + 1][0]) if k + 1 < len(Q) else N
        n = b - a + int(SR * .7)
        x = nhac(name).loop(n)
        x[:int(SR * .05)] *= np.linspace(0, 1, int(SR * .05))
        t = min(n, int(SR * 1.0))
        x[-t:] *= np.linspace(1, 0, t) ** 1.5
        x *= g * .11 / (np.sqrt((x ** 2).mean()) + 1e-9)
        x = x[:len(M) - a]
        M[a:a + len(x)] += x
    M = vang(M)
    # tiếng dế ban đêm
    dem, mau = np.zeros(N), sorted(J["mau"], key=lambda q: q[0]) + [[J["cuoi"], ""]]
    for (f, m), (f2, _) in zip(mau, mau[1:]):
        if m == "dem":
            a, b = at(f), min(N, at(f2))
            for s in range(a, b, int(SR * 1.9)):
                y = td.SFX["de"]() * .10
                dem[s:s + len(y)] += y[:max(0, len(dem[s:s + len(y)]))]
    # nhạc nhỏ lại dưới lời
    v = np.abs(V[0])
    h = int(SR * .02)
    e = np.array([v[i:i + h].max() for i in range(0, len(v) - h, h)])
    nen = np.convolve((e > .03).astype(float), np.ones(24) / 24, "same") > .05
    k = np.convolve(np.where(nen, .40, 1.0), np.hanning(26) / np.hanning(26).sum(), "same")
    k[:14], k[-14:] = k[14], k[-15]
    duck = np.interp(np.arange(len(M)), np.arange(len(k)) * h + h / 2, k)
    M *= duck
    S *= .55 + .45 * duck
    side = np.roll(M, int(SR * .011)) * .3
    out = np.stack([V[0] * 1.0 + S[0] + M + side, V[1] + S[1] + M - side])[:, :N]
    out += dem
    out = np.where(np.abs(out) > .8, np.sign(out) * (.8 + .19 * np.tanh((np.abs(out) - .8) / .19)), out)
    os.makedirs(os.path.join(TAP, "05-Am-thanh", "Tron"), exist_ok=True)
    with wave.open(os.path.join(TAP, "05-Am-thanh", "Tron", ma + ".wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR), w.writeframes((out.T * 32767).astype("<i2").tobytes())
    r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)  # noqa: E731
    m = np.abs(V[0, :N]) > .02
    talk = np.convolve(m.astype(float), np.ones(4800) / 4800, "same") > .05
    print(ma, f"{N / SR:.1f}s", "thiếu", thieu, f"| lúc nói: lời {r(V[0, :N][talk]) if talk.any() else 0:.1f} dB, nền {r((M[:N] + S[0, :N])[talk]) if talk.any() else 0:.1f} dB | lúc không nói: nền {r((M[:N] + S[0, :N])[~talk]):.1f} dB | đỉnh {np.abs(out).max():.2f}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
