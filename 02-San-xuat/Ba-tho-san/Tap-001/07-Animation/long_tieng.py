"""Lồng tiếng theo quy trình cũ: giọng cố định cho từng vai, thu nhiều lần, giữ bản thu nghe đúng lời nhất.

  python long_tieng.py viec <lần>     lập danh sách câu cần thu (lần 1, 2, 3)
  <python OmniVoice> long_tieng.py omni <lần>
  <python whisper>   long_tieng.py nghe <lần>
  <python numpy>     long_tieng.py chon         chọn bản tốt nhất, cắt lặng, cân âm lượng -> 05-Am-thanh/Giong
"""
import difflib
import json
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TAP = os.path.dirname(HERE)
GOC = os.path.abspath(os.path.join(TAP, "..", "..", ".."))
THU = os.path.join(TAP, "05-Am-thanh", "Thu-dien")
GIONG = os.path.join(TAP, "05-Am-thanh", "Giong")
os.makedirs(THU, exist_ok=True), os.makedirs(GIONG, exist_ok=True)

VIENEU = {"DAN": ("Thanh Bình", .8), "CC": ("Xuân Vĩnh", .95), "VB": ("Hải Đăng", .9), "MC": ("Trúc Ly", .95), "TL": ("Quốc Tuấn", .85), "ME": ("Đoan Trang", .95), "D1": ("Thiện Minh", .85),
          "D2": ("Kim Thanh", .9), "TS": ("Phạm Tuyên", .85), "TT": ("Phạm Tuyên", .95), "CHU": ("Mỹ Duyên", .95)}
CHAM = {"DAN": .92, "TS": .90, "TT": .94, "CC": .95, "VB": .93, "MC": .95, "TL": .93, "ME": .95, "D1": .94, "D2": .94}   # đọc chậm lại một chút cho dễ nghe
OMNI = {"TO": "T", "T1": "N", "T2": "B", "CH": "C", "O1": "C", "C2": "B", "C3": "N"}


def cau():
    for c in json.load(open(os.path.join(TAP, "02-Phan-canh", "thoai.json"), encoding="utf-8")).values():
        yield from c["loi"]


def doc(t):
    """Chữ để đọc: tên riêng đọc theo âm Việt, dấu ba chấm thành quãng nghỉ."""
    t = t.replace("Mochi", "Mô chi").replace("Pink Rush", "Pinh Rớt")
    t = re.sub(r"^(.)… ", r"\1, ", t)
    return t.replace("…", "...").replace("...?", "?").replace("...!", "!")


def tron(t):
    t = unicodedata.normalize("NFC", t.lower()).replace("mô chi", "mochi")
    for a, b in (("300", "ba trăm"), ("17", "mười bảy"), ("fan", "phanh"), (r"\b1\b", "một"), (r"\b2\b", "hai"), (r"\b3\b", "ba")):
        t = re.sub(a, b, t)
    return re.sub(r"[^\w ]", "", re.sub(r"[…\-–,.!?:]", " ", t)).split()


def ds():
    D = {}
    for f in sorted(os.listdir(THU)):
        if f.startswith("nghe") and f.endswith(".json"):
            D.update(json.load(open(os.path.join(THU, f), encoding="utf-8")))
    for v in D.values():
        v["diem"] = round(difflib.SequenceMatcher(None, "".join(tron(v["loi"])), "".join(tron(v["nghe"]))).ratio(), 3)
    return D


def dat(ma, vai, loi):
    """Đã có bản thu đủ đúng chưa."""
    return max([v["diem"] for k, v in ds().items() if v["vai"] == vai and v["loi"] == loi] or [0])


mode = sys.argv[1]
if mode == "viec":
    n = int(sys.argv[2])
    A, B = [], []
    for c in cau():
        if dat(c["ma"], c["vai"], c["loi"]) >= .86:
            continue
        out = os.path.join(THU, f"{c['ma']}_{c['vai']}_{n}.wav")
        if os.path.exists(out) and out not in ("",) and any(v["loi"] == c["loi"] for k, v in ds().items() if k == os.path.basename(out)):
            continue
        if c["vai"] in VIENEU:
            v, tmp = VIENEU[c["vai"]]
            A.append(dict(text=doc(c["loi"]), voice=v, temperature=tmp - .12 * ((n - 1) % 5), out=out, ma=c["ma"], vai=c["vai"], loi=c["loi"]))
        else:
            B.append(dict(text=doc(c["loi"]), ref=OMNI[c["vai"]], out=out, ma=c["ma"], vai=c["vai"], loi=c["loi"]))
    json.dump(A, open(os.path.join(THU, "viec-nguoi-lon.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(B, open(os.path.join(THU, "viec-tre-em.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("cần thu:", len(A), "câu VieNeu,", len(B), "câu OmniVoice")

elif mode == "omni":
    os.environ["HF_HUB_OFFLINE"] = "1"
    import numpy as np
    import soundfile as sf
    import torch
    from omnivoice import OmniVoice
    n = int(sys.argv[2])
    jobs = json.load(open(os.path.join(THU, "viec-tre-em.json"), encoding="utf-8"))
    lib = os.path.join(GOC, "01-Thu-vien-chung", "02-Giong-noi", "Tre-em", "OmniVoice")
    V = json.load(open(os.path.join(lib, "vai.json"), encoding="utf-8"))
    m = OmniVoice.from_pretrained(os.path.join(GOC, "05-Cong-cu", "OmniVoice", "model"), device_map="cuda:0", dtype=torch.float16)
    P = {r: m.create_voice_clone_prompt(ref_audio=os.path.join(lib, V[r]["ref_audio"]), ref_text=V[r]["ref_text"]) for r in {j["ref"] for j in jobs}}
    for i in range(0, len(jobs), 4):
        b = jobs[i:i + 4]
        torch.manual_seed(991 * n + i)
        dur = [max(1.0, .30 + .262 * len(tron(j["text"])) + .30 * len(re.findall(r"[.!?]+ |\.\.\.", j["text"])) + .14 * j["text"].count(",")) * (1 + .08 * ((n - 1) % 5)) for j in b]
        W = m.generate(text=[j["text"] for j in b], language="vi", voice_clone_prompt=[P[j["ref"]] for j in b], duration=dur, num_step=32, pad_duration=0.0, fade_duration=.012, postprocess_output=False)
        for j, a in zip(b, W):
            a = np.asarray(a, dtype=np.float32).flatten()
            sf.write(j["out"], a / max(1e-6, np.abs(a).max()) * .88, 24000)
        print(i + len(b), "/", len(jobs), flush=True)

elif mode == "nghe":
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["PATH"] = os.path.join(sys.prefix, "Lib", "site-packages", "torch", "lib") + os.pathsep + os.environ["PATH"]   # cublas/cudnn đi kèm torch
    from faster_whisper import WhisperModel
    n, i, k = (int(x) for x in sys.argv[2:5])                                                 # lần thu, phần thứ i trong k phần
    D = {}
    jobs = sum((json.load(open(os.path.join(THU, f), encoding="utf-8")) for f in ("viec-nguoi-lon.json", "viec-tre-em.json")), [])[i::k]
    m = WhisperModel("large-v3-turbo", device="cuda", compute_type="int8_float16")
    for j in jobs:
        k = os.path.basename(j["out"])
        if not os.path.exists(j["out"]):
            continue
        s, inf = m.transcribe(j["out"], language="vi", beam_size=2, initial_prompt="Spin, Smash, Mochi, Tôm.")
        t = " ".join(x.text.strip() for x in s)
        a, b = tron(j["loi"]), tron(t)
        D[k] = dict(ma=j["ma"], vai=j["vai"], loi=j["loi"], nghe=t, giay=round(inf.duration, 2), diem=round(difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio(), 3))
    json.dump(D, open(os.path.join(THU, f"nghe-{n}-{i}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

elif mode == "soat":
    D = ds()
    bad = [c for c in cau() if dat(c["ma"], c["vai"], c["loi"]) < .86]
    print("đã nghe", len(D), "bản thu - còn lệch lời:", len(bad))
    for c in bad:
        best = max((v for v in D.values() if v["vai"] == c["vai"] and v["loi"] == c["loi"]), key=lambda v: v["diem"], default=None)
        print(" ", c["ma"], c["vai"], best and best["diem"], "|", c["loi"], "|", best and best["nghe"])

elif mode == "chon":
    import wave
    import numpy as np
    import soundfile as sf
    D, log, tong = ds(), {}, 0
    for f in os.listdir(GIONG):
        os.remove(os.path.join(GIONG, f))
    for c in cau():
        k = max((k for k, v in D.items() if v["vai"] == c["vai"] and v["loi"] == c["loi"]), key=lambda k: D[k]["diem"])
        x, sr = sf.read(os.path.join(THU, k), dtype="float32")
        if sr != 48000:
            x = np.interp(np.arange(int(len(x) * 48000 / sr)) * sr / 48000, np.arange(len(x)), x).astype("float32")
        if c["vai"] in CHAM:
            x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-af", f"atempo={CHAM[c['vai']]}", "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True).stdout, "<f4").copy()
        h = 480
        e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)])
        on = np.where(e > max(e.max() * .03, .004))[0]
        x = x[max(0, on[0] * h - 1400):min(len(x), (on[-1] + 1) * h + 4300)]
        v = e[e > e.max() * .15]
        x = x * (.115 / np.sqrt((v ** 2).mean()))
        pk = np.abs(x).max()
        if pk > .97:
            x = np.tanh(x / pk * 1.4) / np.tanh(1.4) * .97
        x[:240] *= np.linspace(0, 1, 240)
        x[-2400:] *= np.linspace(1, 0, 2400)
        with wave.open(os.path.join(GIONG, f"{c['ma']}_{c['vai']}.wav"), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000), w.writeframes((x * 32767).astype("<i2").tobytes())
        log[c["ma"]] = dict(vai=c["vai"], ban=k, diem=D[k]["diem"], giay=round(len(x) / 48000, 2), loi=c["loi"])
        tong += len(x) / 48000
    json.dump(log, open(os.path.join(TAP, "05-Am-thanh", "ban-thu-da-chon.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("đã chọn", len(log), "câu, tổng lời", round(tong / 60, 2), "phút, điểm thấp nhất", min(v["diem"] for v in log.values()))
