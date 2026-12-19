# Clinical "monitor" reel engine: narrated ECG / vitals explainers (original graphics, synthetic waveforms, TTS voice, synthesized audio)
# usage: python3 medreel.py <reel-name> [--preview t1,t2,...] [--stage tts|asr|all]
import sys, os, json, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from specs import SPECS
W, H, FPS = 1080, 1920, 30
ASSETS = os.environ.get("KOKORO_ASSETS", HERE + "/../peri/assets")
FB = "/usr/share/fonts/opentype/inter/Inter-"; MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"
_fc = {}
def font(kind, sz):
    k = (kind, sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(MONO if kind == "mono" else f"{FB}{kind}.otf", sz)
    return _fc[k]
WHITE = (255, 255, 255); AMBER = (255, 176, 32); RED = (255, 69, 58); GREEN = (52, 226, 120); CYAN = (64, 200, 255); GOLD = (255, 214, 10)
GRAY = (150, 160, 175); DARK = (13, 20, 30); BLUE = (90, 140, 255); ORANGE = (255, 120, 30)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(x, a, b): t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def eob(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

name = sys.argv[1]; S = SPECS[name]
PREVIEW = None; STAGE = "all"
if "--preview" in sys.argv: PREVIEW = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
if "--stage" in sys.argv: STAGE = sys.argv[sys.argv.index("--stage") + 1]
WD = f"{HERE}/{name}"; os.makedirs(WD + "/vo", exist_ok=True)

# ---------------- TTS + ASR ----------------
SC = S["scenes"]
def tts():
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{ASSETS}/kokoro-v1.0.onnx", f"{ASSETS}/voices-v1.0.bin")
    for i, sc in enumerate(SC):
        if not sc.get("say"): continue
        p = f"{WD}/vo/{i}.wav"
        import re as _re
        parts = _re.split(r"\{\{(.*?)\}\}", sc["say"]); ch = []
        for j, pt in enumerate(parts):
            if not pt.strip(): continue
            s_, sr = k.create(pt.strip(), voice=sc.get("voice", S.get("voice", "bm_george")), speed=sc.get("speed", S.get("speed", 1.05)), lang="en-gb" if sc.get("voice", S.get("voice", "bm_george")).startswith("b") else "en-us", is_phonemes=bool(j % 2)); ch.append(s_)
        s = np.concatenate(ch)
        sf.write(p, s, sr)
def asr():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8"); out = {}
    for i, sc in enumerate(SC):
        if not sc.get("say"): continue
        a, sr = sf.read(f"{WD}/vo/{i}.wav", dtype="float32")
        if a.ndim > 1: a = a.mean(1)
        n = int(len(a) * 16000 / sr); a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
        segs, _ = m.transcribe(a, word_timestamps=True)
        out[i] = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in segs for w in s.words]
    json.dump(out, open(WD + "/vo/words.json", "w"))
if STAGE in ("tts", "all") and not all(os.path.exists(f"{WD}/vo/{i}.wav") for i, sc in enumerate(SC) if sc.get("say")): tts()
if STAGE == "tts": sys.exit()
if STAGE in ("asr", "all") and not os.path.exists(WD + "/vo/words.json"): asr()
if STAGE == "asr": sys.exit()
ASR = json.load(open(WD + "/vo/words.json"))

# ---------------- timeline ----------------
T0 = 0.12; t = T0; TL = []
for i, sc in enumerate(SC):
    if sc.get("say"):
        a, sr = sf.read(f"{WD}/vo/{i}.wav"); d = len(a) / sr
    else: d = sc.get("dur", 1.0)
    gap = sc.get("gap", 0.30); TL.append(dict(i=i, s=t if i else 0.0, v0=t, vd=d, e=t + d + gap)); t += d + gap
TL[0]["s"] = 0.0
END = TL[-1]["e"] + S.get("tail", 0.7)
TL[-1]["e"] = END
def eff(at, x): return at if at >= 0 else (x['e'] - x['s']) - SC[x['i']].get('gap', 0.30) + at
def scene_at(tt):
    for x in TL:
        if x["s"] <= tt < x["e"]: return x
    return TL[-1]

# ---------------- tiles (animated vitals) ----------------
TILES = {}
for x in TL:
    for k, v in SC[x["i"]].get("tiles", {}).items(): TILES.setdefault(k, []).append((x["s"], x["e"], v))
def tile_val(k, tt):
    seq = TILES[k]
    for s_, e_, v in seq:
        if s_ <= tt < e_:
            if isinstance(v[1], str): return v[1]
            return v[1] + (v[2] - v[1]) * float(clamp((tt - s_) / ((e_ - s_) * 0.85)))
    prev = [q for q in seq if q[1] <= tt]
    if prev: v = prev[-1][2]; return v[1] if isinstance(v[1], str) else v[2]
    return seq[0][2][1]
def tile_color(spec, val):
    c = spec[4]
    if isinstance(c, tuple): return c
    for hi, col in c:
        if isinstance(val, str) or val <= hi: return col
    return c[-1][1]

# ---------------- waveform synthesis (illustrative, 120 Hz) ----------------
SR = 120
def g(x, c, w): return np.exp(-0.5 * ((x - c) / w) ** 2)
def beat(x, P=0.13, Ta=0.32, tw=0.065, qw=1.0, st=0.0, R=1.0, Sd=0.22, Q=0.06):
    v = P * g(x, -0.17, 0.032) - Q * g(x, -0.04 * qw, 0.010 * qw) + R * g(x, 0, 0.013 * qw) - Sd * g(x, 0.04 * qw, 0.012 * qw)
    if st: v = v + st * smooth(x, 0.03 * qw, 0.08) * (1 - smooth(x, 0.28, 0.40)) * (1 + 0.25 * np.sin(np.pi * np.clip((x - 0.03) / 0.3, 0, 1)))
    return v + Ta * g(x, 0.27, tw)
RNG = random.Random(11)
PRE = 4.0
SEGS = []  # (t0, t1, kind, opts)
cur = None
for x in TL:
    tr = SC[x["i"]].get("trace", cur); cur = tr
    if SEGS and SEGS[-1][2] == tr: SEGS[-1][1] = x["e"]
    else: SEGS.append([x["s"] if SEGS else -PRE, x["e"], tr])
NS = int((END + PRE) * SR) + SR
WAVE = np.zeros(NS); BEATS = []   # BEATS: (time, kind)
def drive(k, tt, default): return tile_val(k, tt) if k in TILES else default
for t0, t1, kind in SEGS:
    i0, i1 = int((t0 + PRE) * SR), min(NS, int((t1 + PRE) * SR) + 1); ts = np.arange(i0, i1) / SR - PRE; out = np.zeros(len(ts)); bt = []
    r = random.Random(int(t0 * 100) + 3)
    if kind in ("sinus", "stemi", "hyperk", "pea", "flutter"):
        tt = t0 - 0.3
        while tt < t1 + 0.8:
            if kind == "hyperk": K = drive("K", min(max(tt, t0), t1 - 1e-3), 4.2); hr = 78 - 9 * max(0.0, K - 6.5)
            elif kind == "flutter": hr = drive("HR", min(max(tt, t0), t1 - 1e-3), 150)
            else: hr = drive("HR", min(max(tt, t0), t1 - 1e-3), 80)
            if kind == "flutter": step = (2 if hr > 110 else 4) * 0.2
            else: step = 60.0 / hr * (1 + r.uniform(-0.015, 0.015))
            bt.append(tt); tt += step
        for b in bt:
            m = (ts > b - 0.45) & (ts < b + 0.8); x = ts[m] - b
            if kind == "hyperk":
                K = drive("K", min(max(b, t0), t1 - 1e-3), 4.2)
                Ta = 0.32 + 0.85 * float(smooth(K, 5.0, 6.8)); tw = 0.065 - 0.022 * float(smooth(K, 5.0, 6.8))
                P = 0.13 * (1 - float(smooth(K, 6.3, 7.6))); qw = 1 + 2.4 * float(smooth(K, 7.4, 8.9)); R = 1 - 0.25 * float(smooth(K, 7.4, 8.9))
                out[m] += beat(x, P=P, Ta=Ta, tw=tw, qw=qw, R=R, Sd=0.22 * (1 - float(smooth(K, 7.4, 8.9))))
            elif kind == "stemi": out[m] += beat(x, st=0.55, Ta=0.30, Sd=0.10, R=0.95)
            elif kind == "flutter": out[m] += beat(x, P=0, Ta=0.0, Sd=0.18)
            elif kind == "pea": out[m] += beat(x, Ta=0.28)
            else: out[m] += beat(x)
        if kind == "flutter":
            ph = (ts / 0.2) % 1.0; saw = 0.20 * (0.5 - ph) * np.where(ph < 0.85, 1.0, 1.0)
            k = np.ones(5) / 5; out += np.convolve(saw, k, mode="same") * 0.9 - 0.0
        if kind == "hyperk":
            Ks = np.array([drive("K", min(max(q, t0), t1 - 1e-3), 4.2) for q in ts]); b_ = smooth(Ks, 8.7, 9.5)
            sine = 0.8 * np.sin(2 * np.pi * 1.45 * ts) + 0.12 * np.sin(2 * np.pi * 2.9 * ts); out = (1 - b_) * out + b_ * sine
            bt = [b for b in bt if drive("K", min(max(b, t0), t1 - 1e-3), 4.2) < 9.0]
    elif kind in ("pleth", "pleth_bad"):
        tt = t0 - 0.3
        while tt < t1 + 0.8:
            hr = drive("HR", min(max(tt, t0), t1 - 1e-3), 80); bt.append(tt); tt += 60.0 / hr * (1 + r.uniform(-0.02, 0.02))
        for b in bt:
            m = (ts > b - 0.1) & (ts < b + 1.2); x = ts[m] - b
            pw = 1.6 * (np.clip(x / 0.13, 0, 1) ** 1.6) * np.exp(-np.maximum(x - 0.13, 0) / 0.22) + 0.28 * g(x, 0.42, 0.06)
            out[m] += pw - 0.55
        if kind == "pleth_bad":
            nz = np.random.default_rng(int(t0) + 4)
            out = out * 0.18 + 0.22 * np.sin(2 * np.pi * 0.9 * ts + 1.3) * np.sin(2 * np.pi * 0.23 * ts) + 0.09 * nz.standard_normal(len(ts))
            out = np.convolve(out, np.ones(3) / 3, mode="same")
    elif kind == "vf":
        for q in range(7):
            f = r.uniform(2.6, 7.2); a = r.uniform(0.12, 0.34); ph = r.uniform(0, 6.28); lf = r.uniform(0.2, 0.6); lp = r.uniform(0, 6.28)
            out += a * np.sin(2 * np.pi * f * ts + ph) * (0.55 + 0.45 * np.sin(2 * np.pi * lf * ts + lp))
    elif kind == "vt":
        s = np.sin(2 * np.pi * 3.0 * ts); out = 0.95 * np.tanh(1.7 * s) / np.tanh(1.7) + 0.12 * np.sin(2 * np.pi * 6.1 * ts + 0.7)
    elif kind == "asystole":
        out = 0.012 * np.sin(2 * np.pi * 0.35 * ts) + 0.006 * np.random.default_rng(5).standard_normal(len(ts))
    if kind != "asystole":
        out = out + 0.018 * np.sin(2 * np.pi * 0.27 * ts) + 0.008 * np.random.default_rng(int(t0) + 9).standard_normal(len(ts))
    WAVE[i0:i1] = out
    BEATS += [(b, kind) for b in bt if max(t0, 0.0) <= b < t1]

# ---------------- static layers ----------------
def vgrad():
    top = np.array([11, 18, 32], np.float32); bot = np.array([4, 6, 11], np.float32)
    y = np.linspace(0, 1, H)[:, None, None]; a = top * (1 - y) + bot * y; a = np.repeat(a, W, 1)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) ** 0.8 * 2.2
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8)).convert("RGBA")
BG = vgrad()
PX0, PY0, PX1, PY1 = 50, 570, 1030, 990     # ECG panel
def panel_bg():
    im = Image.new("RGBA", (PX1 - PX0, PY1 - PY0), (5, 14, 12, 255)); d = ImageDraw.Draw(im)
    for x in range(0, im.width, 20): d.line([(x, 0), (x, im.height)], fill=(20, 70, 50, 255 if x % 100 == 0 else 120), width=1 if x % 100 else 2)
    for y in range(0, im.height, 20): d.line([(0, y), (im.width, y)], fill=(20, 70, 50, 255 if y % 100 == 0 else 120), width=1 if y % 100 else 2)
    return im
PANEL = panel_bg()
SWEEP = 4.0; GAPT = 0.30; MID = (PY1 - PY0) // 2 + 20; AMP = 175
def draw_trace(tt, col=GREEN):
    wd, ht = PANEL.size; glow = Image.new("RGBA", (wd, ht), (0, 0, 0, 0)); core = Image.new("RGBA", (wd, ht), (0, 0, 0, 0))
    dg, dc = ImageDraw.Draw(glow), ImageDraw.Draw(core)
    s0 = tt - SWEEP + GAPT; n0 = int((s0 + PRE) * SR); n1 = int((tt + PRE) * SR); pts = []; lastx = -1
    for n in range(n0, n1 + 1):
        s = n / SR - PRE; x = ((s % SWEEP) / SWEEP) * (wd - 30) + 15; y = MID - float(WAVE[n]) * AMP
        if x < lastx:
            if len(pts) > 1: dg.line(pts, fill=col + (255,), width=9); dc.line(pts, fill=(200, 255, 220, 255), width=4)
            pts = []
        pts.append((x, y)); lastx = x
    if len(pts) > 1: dg.line(pts, fill=col + (255,), width=9); dc.line(pts, fill=(205, 255, 225, 255), width=4)
    if pts: hx, hy = pts[-1]; dc.ellipse((hx - 8, hy - 8, hx + 8, hy + 8), fill=(255, 255, 255, 255))
    glow = glow.filter(ImageFilter.GaussianBlur(9)); out = PANEL.copy(); out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(core)
    return out

# ---------------- text helpers ----------------
def fit(d, s, kind, sz, maxw):
    while sz > 16 and d.textlength(s, font=font(kind, sz)) > maxw: sz -= 2
    return sz
_hl = {}
def headline_layer(i):
    if i in _hl: return _hl[i]
    lines = SC[i].get("head", []); lay = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if lines:
        sz = min(fit(d, s, "Black", 116, 970) for s, _ in lines); lh = int(sz * 1.12); y = 200 - lh * len(lines) / 2 + lh / 2
        for s, c in lines:
            d.text((W / 2, y), s, font=font("Black", sz), fill=c, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0)); y += lh
    _hl[i] = lay; return lay
def pill(d, cx, cy, s, col, sz=42, scale=1.0, fill=(10, 14, 22, 235)):
    f = font("ExtraBold", max(12, int(sz * scale))); tw = d.textlength(s, font=f); w = tw + 70 * scale; h = sz * 1.55 * scale
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h / 2, fill=fill, outline=col + (255,), width=max(2, int(5 * scale)))
    d.text((cx, cy), s, font=f, fill=col + (255,), anchor="mm")
def tile(d, x, y, w, h, spec, val):
    d.rounded_rectangle((x, y, x + w, y + h), radius=22, fill=DARK + (255,), outline=(40, 55, 75, 255), width=2)
    col = tile_color(spec, val); d.text((x + 18, y + 16), spec[0], font=font("SemiBold", 24), fill=GRAY + (255,))
    s = val if isinstance(val, str) else spec[3].format(val)
    sz = fit(d, s, "mono", 84, w - 30); d.text((x + w / 2, y + h / 2 + 14), s, font=font("mono", sz), fill=col + (255,), anchor="mm")
    if len(spec) > 5 and spec[5]: d.text((x + w - 16, y + h - 14), spec[5], font=font("SemiBold", 20), fill=GRAY + (255,), anchor="rb")

# captions
CAPS = []
for x in TL:
    sc = SC[x["i"]]
    if not sc.get("say"): continue
    words = (sc.get("cap") or sc["say"]).split(); a = ASR[str(x["i"])]; t0 = x["v0"]
    if len(a) == len(words): tm = [(t0 + s, t0 + e) for _, s, e in a]
    else:
        s0, e0 = a[0][1], a[-1][2]; tot = sum(len(w) for w in words); c = 0; tm = []
        for w in words: tm.append((t0 + s0 + (e0 - s0) * c / tot, t0 + s0 + (e0 - s0) * (c + len(w)) / tot)); c += len(w)
    ch = []
    for w, (s, e) in zip(words, tm):
        ch.append((w.upper().rstrip(",."), s, e))
        if len(ch) >= 3 or sum(len(q[0]) for q in ch) > 15 or w[-1] in ".?!:": CAPS.append(ch); ch = []
    if ch: CAPS.append(ch)
for i in range(len(CAPS) - 1):
    ch = CAPS[i]; nx = CAPS[i + 1][0][1]
    ch[-1] = (ch[-1][0], ch[-1][1], nx if nx - ch[-1][2] < 0.45 else ch[-1][2] + 0.3)
def captions(d, tt, y=1430):
    for ch in CAPS:
        if ch[0][1] - 0.03 <= tt < ch[-1][2]:
            parts = [(w + (" " if i < len(ch) - 1 else ""), (255, 226, 60) if s - 0.03 <= tt else WHITE) for i, (w, s, e) in enumerate(ch)]
            sz = 74
            while sum(d.textlength(p, font=font("Black", sz)) for p, _ in parts) > 980: sz -= 4
            x = W / 2 - sum(d.textlength(p, font=font("Black", sz)) for p, _ in parts) / 2
            for p, c in parts:
                d.text((x, y), p, font=font("Black", sz), fill=c + (255,), anchor="lm", stroke_width=11, stroke_fill=(0, 0, 0, 255)); x += d.textlength(p, font=font("Black", sz))
            return

# ---------------- frame ----------------
CARD = None; CARD_Y1 = [1250]
for x in TL:
    if SC[x["i"]].get("card"): CARD = (x["s"], SC[x["i"]]["card"]); break
_yy, _xx = np.mgrid[0:H, 0:W]
RA = Image.fromarray(np.clip((((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2 - 0.35) * 150, 0, 150).astype(np.uint8), "L"); RV = Image.new("RGBA", (W, H), (255, 30, 30, 255))
def frame(tt):
    img = BG.copy(); d = ImageDraw.Draw(img); x = scene_at(tt); i = x["i"]; sc = SC[i]; ts = tt - x["s"]
    if sc.get('alarm'):
        f_ = 0.55 + 0.45 * math.sin(tt * 2 * math.pi * 1.4); lay_ = RV.copy(); lay_.putalpha(RA.point(lambda v: int(v * f_))); img.alpha_composite(lay_)
    # top tags
    d.text((60, 120), "DRXQUEST", font=font("ExtraBold", 30), fill=(255, 255, 255, 235), anchor="lm")
    d.text((W - 60, 120), S.get("series", "NIGHT SHIFT"), font=font("SemiBold", 24), fill=GRAY + (255,), anchor="rm")
    # headline (pop on scene change, not on the hook)
    hl = headline_layer(i)
    if hl.getbbox():
        k = 1.0 if (i == 0 or SC[i].get('head') == SC[i - 1].get('head')) else 1.0 + 0.10 * (1 - eob(ts / 0.22)) if ts < 0.22 else 1.0
        lay = hl if abs(k - 1) < 1e-3 else hl.resize((int(W * k), int(400 * k)), Image.BICUBIC)
        a = 1.0 if (i == 0 or SC[i].get('head') == SC[i - 1].get('head')) else clamp(ts / 0.10) * 0.7 + 0.3
        if a < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(330 - lay.height / 2)))
    cardon = CARD and tt >= CARD[0]
    if not cardon or tt < CARD[0] + 0.25:
        # ECG panel
        d.rounded_rectangle((PX0 - 6, PY0 - 6, PX1 + 6, PY1 + 6), radius=26, fill=(25, 40, 55, 255))
        pn = draw_trace(tt, GREEN); m = Image.new("L", pn.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pn.width - 1, pn.height - 1), radius=22, fill=255)
        img.paste(pn, (PX0, PY0), m)
        _ld = S.get("lead", "II")
        for q in SC[:i + 1]:
            if q.get("lead"): _ld = q["lead"]
        d.text((PX0 + 24, PY0 + 22), _ld, font=font("ExtraBold", 30), fill=(120, 230, 170, 255))
        d.text((PX1 - 24, PY0 + 22), "25 mm/s · ILLUSTRATIVE", font=font("SemiBold", 22), fill=(120, 230, 170, 200), anchor="ra")
        if sc.get("timer"):
            at_, secs = sc["timer"]; q_ = ts - at_
            if 0 <= q_ < secs + 0.6:
                rem = max(0.0, secs - q_); cx_, cy_, r_ = PX1 - 110, PY0 + 140, 78
                col_ = RED if rem < 2 else (255, 176, 32)
                d.ellipse((cx_ - r_ - 8, cy_ - r_ - 8, cx_ + r_ + 8, cy_ + r_ + 8), fill=(8, 10, 16, 235))
                d.arc((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), -90, -90 + 360 * rem / secs, fill=col_ + (255,), width=14)
                d.text((cx_, cy_ + 4), str(int(math.ceil(rem))) if rem > 0 else "0", font=font("Black", 86), fill=col_ + (255,), anchor="mm")
                d.text((cx_, cy_ + r_ + 34), "DECIDE", font=font("ExtraBold", 26), fill=WHITE + (255,), anchor="mm")
        # tiles
        order = S.get("tile_order", list(TILES)); shown = [k for k in order if TILES[k][0][0] <= tt]
        n = max(1, len(order)); tw_ = int((980 - 20 * (n - 1)) / n)
        for j, k in enumerate(shown):
            v = tile_val(k, tt); spec = [q for q in TILES[k] if q[0] <= tt][-1][2]
            tile(d, 50 + order.index(k) * (tw_ + 20), 1018, tw_, 170, spec, v)
        # callouts / stamp
        for ci, (s, col, at) in enumerate(sc.get("callouts", [])):
            q = (ts - eff(at, x))
            if q >= 0: pill(d, W / 2, 1262 + ci * 84, s, col, 44, 0.85 + 0.15 * eob(q / 0.18))
        if sc.get("stamp"):
            s, col, at = sc["stamp"]; q = ts - eff(at, x)
            if q >= 0:
                lay = Image.new("RGBA", (900, 260), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
                dl.rounded_rectangle((20, 20, 880, 240), radius=36, fill=(8, 10, 16, 230), outline=col + (255,), width=12)
                dl.text((450, 132), s, font=font("Black", fit(dl, s, "Black", 124, 800)), fill=col + (255,), anchor="mm")
                lay = lay.rotate(-4, expand=True, resample=Image.BICUBIC); k = (0.8 + 0.2 * eob(q / 0.2)) * 0.74
                lay = lay.resize((int(lay.width * k), int(lay.height * k)), Image.BICUBIC)
                img.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(1292 - lay.height / 2)))
    if cardon:
        c = CARD[1]; q = clamp((tt - CARD[0]) / 0.25); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        hs = [62 * len(bl[0].split("|")) + 28 for bl in c["bullets"]]; y0 = 520; y1 = y0 + 150 + sum(hs) + 22 * len(hs) + 70
        nrev = max(1, sum(1 for b_ in c['bullets'] if tt >= CARD[0] + b_[2])); y1c = y0 + 150 + sum(hs[:nrev]) + 22 * nrev + 70
        dl.rounded_rectangle((50, y0, 1030, y0 + (y1c - y0) * q), radius=34, fill=(8, 12, 20, 245), outline=(70, 90, 120, 255), width=3)
        if q >= 1:
            dl.text((W / 2, y0 + 58), c.get("title", "REMEMBER"), font=font("ExtraBold", 40), fill=GOLD + (255,), anchor="mm")
            yy = y0 + 122
            for bi, (s_, col, off) in enumerate(c["bullets"]):
                qq = tt - (CARD[0] + off); hgt = hs[bi]
                if qq >= 0:
                    p_ = clamp(eob(qq / 0.2)); lines = s_.split("|")
                    dl.ellipse((86, yy + hgt / 2 - 30, 146, yy + hgt / 2 + 30), fill=col + (255,)); dl.text((116, yy + hgt / 2), str(bi + 1), font=font("Black", 38), fill=(8, 10, 16, 255), anchor="mm")
                    for li, ln in enumerate(lines):
                        sz = fit(dl, ln, "ExtraBold", 54 if li == 0 else 46, 820); dl.text((176, yy + 22 + li * 62 + 31), ln, font=font("ExtraBold", sz), fill=((255, 255, 255, 255) if li == 0 else (col + (255,))), anchor="lm")
                yy += hgt + 22
            if c.get("foot"): dl.text((W / 2, y1c - 36), c["foot"], font=font("SemiBold", 24), fill=GRAY + (255,), anchor="mm")
        CARD_Y1[0] = y1
        img.alpha_composite(lay)
        if tt > CARD[0] + c.get("cta_at", END - CARD[0] - 2.4):
            pq = eob((tt - CARD[0] - c.get("cta_at", END - CARD[0] - 2.4)) / 0.25); lay = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            pill(dl, W / 2, 100, c.get("cta", "SAVE THIS FOR YOUR NEXT NIGHT SHIFT"), ORANGE, 38, 0.9 + 0.1 * pq, fill=(40, 20, 6, 245)); img.alpha_composite(lay, (0, int(CARD_Y1[0]) + 70 - 100))
    if tt < END - 0.15: captions(d, tt, 1432 if not cardon else 1500)
    d.rounded_rectangle((60, 1590, 1020, 1598), radius=4, fill=(35, 42, 58, 255)); d.rounded_rectangle((60, 1590, 60 + 960 * clamp(tt / END), 1598), radius=4, fill=(255, 255, 255, 255))
    img = img.convert("RGB")
    if i > 0 and ts < 0.22:
        k = 1 + 0.04 * (1 - eob(ts / 0.22)) if False else 1 + 0.04 * (1 - clamp(ts / 0.22))
        cw, ch = W / k, H / k; img = img.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.BILINEAR)
    return img

if PREVIEW:
    os.makedirs(WD + "/prev", exist_ok=True)
    for tt in PREVIEW: frame(tt).resize((540, 960), Image.LANCZOS).save(f"{WD}/prev/p_{tt:05.2f}.png")
    print("END", round(END, 2), [(x["i"], round(x["s"], 2), round(x["e"], 2)) for x in TL]); sys.exit()

# ---------------- audio (all synthesized) ----------------
AR = 48000; N = int(END * AR)
mus = np.zeros(N); sfx = np.zeros(N); vo = np.zeros(N); rng = np.random.default_rng(3)
def t_(dd): return np.arange(int(dd * AR)) / AR
def add(buf, st, xx, gn=1.0):
    i0 = int(st * AR); j = min(N, i0 + len(xx))
    if i0 < 0: xx = xx[-i0:]; i0 = 0; j = min(N, len(xx))
    if i0 < N and j > i0: buf[i0:j] += xx[:j - i0] * gn
def env(n, a=0.004, r=0.06):
    e = np.ones(n); ai = min(n, max(1, int(a * AR))); ri = min(n, max(1, int(r * AR))); e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e
def lpf(xx, a):
    n = min(len(xx), 4096); k = a * (1 - a) ** np.arange(n); L = len(xx) + n
    return np.fft.irfft(np.fft.rfft(xx, L) * np.fft.rfft(k, L), L)[:len(xx)]
def boom(gn=1.0):
    dd = 0.9; tt_ = t_(dd); return (np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt_ * 9) + 38) / AR) * np.exp(-tt_ * 4.2) + 0.35 * lpf(rng.uniform(-1, 1, len(tt_)), 0.08) * np.exp(-tt_ * 14)) * gn
def whoosh(dd=0.35, gn=1.0):
    n = int(dd * AR); xx = rng.uniform(-1, 1, n)
    y = lpf(xx, 0.08) * np.sin(np.linspace(0, np.pi, n)) ** 2; return y * 2.4 * gn
def tick(): tt_ = t_(0.03); return np.sin(2 * np.pi * 2400 * tt_) * np.exp(-tt_ * 160)
def beep(f=880, dd=0.07, gn=1.0): return np.sin(2 * np.pi * f * t_(dd)) * env(int(dd * AR), 0.003, 0.02) * gn
# bed: dark drone + slow pulse
tt_ = t_(END); lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * tt_)
drone = (np.sin(2 * np.pi * 55 * tt_) + 0.5 * np.sin(2 * np.pi * 82.4 * tt_ + 1) + 0.25 * np.sin(2 * np.pi * 110.3 * tt_)) * lfo
mus[:len(drone)] += drone * 0.16
for bt_ in np.arange(0.0, END, 0.6): add(mus, bt_, np.sin(2 * np.pi * 48 * t_(0.2)) * np.exp(-t_(0.2) * 16), 0.18)   # sub pulse
for x in TL:
    if x["i"] == 0: add(sfx, 0.02, boom(1.0), 0.8)
    else: add(sfx, x["s"] - 0.12, whoosh(0.3), 0.18); add(sfx, x["s"], boom(0.7), 0.4)
    sc = SC[x["i"]]
    if sc.get("stamp"): add(sfx, x["s"] + eff(sc["stamp"][2], x), boom(1.1), 0.7)
    if sc.get("callouts"):
        for s, c, at in sc["callouts"]: add(sfx, x["s"] + eff(at, x), tick(), 0.5); add(sfx, x["s"] + eff(at, x) + 0.04, beep(1320, 0.12, 0.5), 0.07)
    if any(not isinstance(v[1], str) and abs(v[2] - v[1]) > 1e-9 for v in sc.get("tiles", {}).values()):
        q = x["s"]
        while q < x["e"] - 0.3: add(sfx, q, tick(), 0.06); q += 0.08
if CARD:
    for j, f in enumerate([523, 659, 784, 1047]): add(sfx, CARD[0] + 0.05 + j * 0.07, np.sin(2 * np.pi * f * t_(0.5)) * np.exp(-t_(0.5) * 6), 0.07)
    for s, c, off in CARD[1]["bullets"]: add(sfx, CARD[0] + off, tick(), 0.5)
for x in TL:
    sc = SC[x["i"]]
    if sc.get("timer"):
        at_, secs = sc["timer"]
        for j in range(int(secs)): add(sfx, x["s"] + at_ + j, tick(), 0.9); add(sfx, x["s"] + at_ + j + 0.02, beep(1000, 0.06, 1.0), 0.06)
        add(sfx, x["s"] + at_ + secs, beep(1760, 0.18, 1.0), 0.1)
    if sc.get("alarm"):
        q = x["s"] + 0.1
        while q < x["e"] - 0.3: [add(sfx, q + j * 0.18, beep(988, 0.12, 1.0), 0.05) for j in range(3)]; q += 1.4
vf_t = [t0 for t0, t1, k in SEGS if k == "vf"]
for b, k in BEATS:
    f_ = 880 if k not in ("pea", "pleth", "pleth_bad") else (440 + 6 * (drive("SPO2", b, 98) - 80) * 4 if k.startswith("pleth") else 660)
    add(sfx, b, beep(f_, 0.07, 1.0), 0.05)
for t0, t1, k in SEGS:
    if k == "asystole": add(sfx, t0, np.sin(2 * np.pi * 1000 * t_(t1 - t0)) * env(int((t1 - t0) * AR), 0.05, 0.1), 0.035)
    if k in ("vf", "vt"):
        q = t0
        while q < t1 - 0.2: [add(sfx, q + j * 0.16, beep(1568, 0.1, 1.0), 0.04) for j in range(3)]; q += 1.0
for x in TL:
    if SC[x["i"]].get("say"):
        a, sr = sf.read(f"{WD}/vo/{x['i']}.wav", dtype="float64")
        if a.ndim > 1: a = a.mean(1)
        n2 = int(len(a) * AR / sr); a = np.interp(np.linspace(0, len(a) - 1, n2), np.arange(len(a)), a); add(vo, x["v0"], a / (np.abs(a).max() + 1e-9), 0.95)
win = int(0.12 * AR); venv = np.convolve(np.abs(vo), np.ones(win) / win, mode="same"); duck = 1 - 0.7 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(win) / win, mode="same")
mix = mus * duck + sfx * (1 - 0.35 * (1 - duck)) + vo * 1.0; mix = np.tanh(mix * 1.1) * 0.92
sf.write(WD + "/mix.wav", np.stack([mix, mix], 1).astype(np.float32), AR)

# ---------------- render ----------------
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", WD + "/video.mp4"], stdin=subprocess.PIPE)
NF = int(END * FPS)
for f in range(NF):
    p.stdin.write(frame(f / FPS).tobytes())
    if f % 150 == 0: print("frame", f, "/", NF, flush=True)
p.stdin.close(); p.wait()
subprocess.run(f'bash {HERE}/finish.sh {WD} {S.get("cover", 1.0)}', shell=True, check=True)
print("DONE", name, round(END, 1), "s")
