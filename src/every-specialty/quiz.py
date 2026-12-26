# ladder-quiz compositor + soundtrack: python3 quiz.py <ep> video.mp4 mix.wav
import sys, os, json, math, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP, OUT, MIX = sys.argv[1], sys.argv[2], sys.argv[3]; ED = f"{W}/ep/{EP}"
cfg = json.load(open(f"{ED}/ep.json")); lines = json.load(open(f"{ED}/lines.json"))
ENV = json.load(open(f"{ED}/vo/env.json")) if os.path.exists(f"{ED}/vo/env.json") else None
WORDS = json.load(open(f"{ED}/vo/words.json")); Q = cfg["quiz"]; N = len(Q)
FPS = 30; WD, HT = 1080, 1920; THINK = cfg.get("think", 1.25)
HEAD = cfg.get("header") or [f"{N} SPECIALISTS. 1 VASCULITIS.", "HOW FAR DO ", "YOU GET?"]
CTA = cfg.get("cta") or [f"COMMENT YOUR SCORE /{N}", "Send it to the one who says vasculitis is easy"]
def vlen(k): x, sr = sf.read(f"{ED}/vo/{k}.wav"); return len(x) / sr
def envl(k):
    x, sr = sf.read(f"{ED}/vo/{k}.wav"); x = x.mean(1) if x.ndim > 1 else x; h = int(sr / 15)
    r = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x), h)]); return r / (r.max() + 1e-9)
LV = {k: envl(k) for k in lines}
# ---------- timeline ----------
SEGS = []; t = 0.0
for i, q in enumerate(Q):
    for ph, d in (("q", vlen(q["q"]) + 0.08), ("think", THINK), ("g", vlen(q["g"]) + 0.12 if q.get("g") else 0), ("a", vlen(q["a"]) + 0.3)):
        if d: SEGS.append(dict(ph=ph, i=i, t0=t, t1=t + d, k=q.get(ph))); t += d
for ph, d, k in (("end", vlen("end") + 0.15, "end"), ("cta", 2.6, None)):
    SEGS.append(dict(ph=ph, i=N, t0=t, t1=t + d, k=k)); t += d
END = t
IF = "/usr/share/fonts/opentype/inter/"
_f = {}
def font(n, s):
    if (n, s) not in _f: _f[(n, s)] = ImageFont.truetype(IF + n, s)
    return _f[(n, s)]
BLACK = lambda s: font("Inter-Black.otf", s); XB = lambda s: font("Inter-ExtraBold.otf", s); BOLD = lambda s: font("Inter-Bold.otf", s)
YEL = (255, 212, 0); WHITE = (255, 255, 255); INK = (12, 12, 16); RED = (226, 30, 40); NAVY = (14, 24, 48); GRN = (46, 204, 113)
ROLE = {"ENT": ("ENT", (50, 100, 150)), "PAEDS": ("PAEDIATRICS", (214, 104, 30)), "CARD": ("CARDIOLOGY", (190, 20, 50)), "EYE": ("OPHTHALMOLOGY", (31, 111, 120)),
        "GASTRO": ("GASTRO", (90, 110, 30)), "NEPH": ("NEPHROLOGY", (91, 47, 143)), "DERM": ("DERMATOLOGY", (150, 90, 190)), "SIR": ("THE PROFESSOR", (122, 31, 43)),
        "INTERN": ("THE INTERN", (30, 120, 200)),
        "NEURO2": ("NEUROLOGY", (122, 34, 54)), "ENDO": ("ENDOCRINE", (194, 69, 122)), "MED": ("MEDICINE", (50, 104, 190)), "PULMO": ("CHEST MEDICINE", (42, 127, 184))}
_c = {}
def still(n):
    if n not in _c:
        im = Image.open(f"{ED}/stills/{n}.png").convert("RGB").resize((WD, HT), Image.LANCZOS)
        _c[n] = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.18)).enhance(1.06)
    return _c[n]
def zoomed(im, z):
    cw, ch = WD / z, HT / z; x0 = (WD - cw) * 0.66; y0 = (HT - ch) * 0.36
    return im.resize((WD, HT), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
# left-side scrim so the ladder reads on any background
SCRIM = Image.new("RGBA", (WD, HT), (0, 0, 0, 0))
_a = np.zeros((HT, WD), np.uint8); xs = np.clip((560 - np.arange(WD)) / 240, 0, 1); ys = np.clip((np.arange(HT) - 380) / 90, 0, 1) * np.clip((1470 - np.arange(HT)) / 140, 0, 1); _a[:, :] = (ys[:, None] * xs[None, :] * 120).astype(np.uint8)
SCRIM.putalpha(Image.fromarray(_a))
RY = [462 + i * 106 for i in range(N)]
def stroke(d, xy, s, f, fill, sw=8, anchor="mm"): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=INK)
def fit(d, s, fnt, size, width):
    while d.textlength(s, font=fnt(size)) > width and size > 20: size -= 2
    return fnt(size)
def header(d):
    d.rounded_rectangle((28, 222, WD - 28, 322), 18, fill=YEL, outline=INK, width=5)
    s = HEAD[0]; d.text((WD / 2, 272), s, font=fit(d, s, BLACK, 66, 980), fill=INK, anchor="mm")
    d.rounded_rectangle((110, 334, WD - 110, 412), 16, fill=NAVY, outline=WHITE, width=3)
    a, b = HEAD[1], HEAD[2]; f = BLACK(48); w = d.textlength(a + b, font=f); x = WD / 2 - w / 2
    d.text((x, 373), a, font=f, fill=WHITE, anchor="lm"); d.text((x + d.textlength(a, font=f), 373), b, font=f, fill=YEL, anchor="lm")
def ladder(d, filled, cur, t, pop=None):
    for i, q in enumerate(Q):
        y = RY[i]; done = i < filled; live = i == cur and not done; last = i == N - 1
        bg = YEL if live else ((160, 122, 0) if last else NAVY)
        if live and int(t * 4) % 2: bg = (255, 236, 120)
        d.rounded_rectangle((28, y, 168, y + 90), 18, fill=bg, outline=WHITE if (live or last) else (90, 110, 150), width=4)
        d.text((98, y + 46), q["pct"], font=BLACK(50), fill=INK if live else (WHITE if not done else YEL), anchor="mm")
        if done:
            g = 1.0
            if pop and pop[0] == i: g = min(1.0, pop[1] / 0.16)
            lab = q["label"]; f = fit(d, lab, XB, 40, 270); w = d.textlength(lab, font=f) + 36
            h = 70 * (0.6 + 0.4 * g); yy = y + 45
            fresh = pop and pop[0] == i and pop[1] < 0.9
            d.rounded_rectangle((182, yy - h / 2, 182 + w * (0.7 + 0.3 * g), yy + h / 2), 16, fill=GRN if fresh else (20, 34, 66), outline=WHITE, width=3)
            d.text((200, yy), lab, font=f, fill=INK if fresh else WHITE, anchor="lm")
        elif live:
            d.rounded_rectangle((182, y + 12, 266, y + 78), 16, fill=(20, 34, 66), outline=YEL, width=4)
            d.text((224, y + 46), "?", font=BLACK(48), fill=YEL, anchor="mm")
# ---------- captions ----------
def weight(w):
    c = sum(ch.isdigit() for ch in w); return max(2, len(w.strip(".,!?")) + c * 3)
CHUNK = {}
for k in lines:
    ws = WORDS.get(k) or []; a = ws[0][1] if ws else 0.05; b = ws[-1][2] if ws else vlen(k)
    toks = lines[k][4].split(); wt = [weight(x) for x in toks]; tot = sum(wt); t_ = a; cur = []; out = []
    for x, w_ in zip(toks, wt):
        cur.append((x, t_)); t_ += (b - a) * w_ / tot
        if len(cur) == 3 or x[-1] in ".?!," or sum(len(c[0]) for c in cur) > 14: out.append(cur); cur = []
    if cur: out.append(cur)
    CHUNK[k] = out
KEY = set(cfg["words"])
def caption(d, k, tl, y=1482):
    cur = CHUNK[k][0]
    for c in CHUNK[k]:
        if tl >= c[0][1] - 0.03: cur = c
    up = [w.upper() for w, _ in cur]; size = 92
    while d.textlength(" ".join(up), font=BLACK(size)) > 940 and size > 48: size -= 4
    f = BLACK(size); x = WD / 2 - d.textlength(" ".join(up), font=f) / 2
    for (w, _), u in zip(cur, up):
        key = any(c.isdigit() for c in w) or w.lower().strip(".,!?'") in KEY
        stroke(d, (x, y), u, f, YEL if key else WHITE, 10, "lm"); x += d.textlength(u + " ", font=f)
def chip(d, who, y=1380):
    name, col = ROLE[who]; f = XB(38); w = d.textlength(name, font=f) + 48
    d.rounded_rectangle((WD / 2 - w / 2, y, WD / 2 + w / 2, y + 56), 14, fill=col, outline=WHITE, width=3)
    d.text((WD / 2, y + 29), name, font=f, fill=WHITE, anchor="mm")
def mouth(k, tl):
    j = int(tl * 15); e = LV[k]; return "o" if j < len(e) and e[j] > 0.2 else "c"
def frame(t):
    s = [x for x in SEGS if x["t0"] <= t + 1e-6][-1]; tl = t - s["t0"]; dur = s["t1"] - s["t0"]; ph = s["ph"]; i = s["i"]
    punch = 0.06 * max(0, 1 - tl / 0.14)
    if ph in ("q", "think", "a"):
        q = Q[i]; v = "c" if ph == "think" else mouth(s["k"], tl)
        base = 1.0 + (0.03 * min(1, tl / dur) if ph == "q" else 0.03 + (0.03 * tl / dur if ph == "think" else 0.0))
        im = zoomed(still(f"{q['role']}_{q['pose']}_{v}"), base + (punch if ph in ("q", "a") else 0))
    elif ph == "g":
        im = zoomed(still(f"INTERN_raise_{mouth(s['k'], tl)}"), 1.08 + 0.03 * tl / dur + punch)
    elif ph == "end":
        im = zoomed(still(f"INTERN_shrug_{'o' if mouth('end', tl) == 'o' else 's'}"), 1.06 + punch)
    else:
        im = zoomed(still("INTERN_shrug_x" if tl < 0.5 else "INTERN_shrug_s"), 1.08 + 0.02 * tl / dur)
    im = Image.alpha_composite(im.convert("RGBA"), SCRIM).convert("RGB"); d = ImageDraw.Draw(im); header(d)
    filled = i + 1 if ph == "a" else i
    ladder(d, filled, i if ph in ("q", "think", "g") else -1, t, (i, tl) if ph == "a" else None)
    if ph == "q": chip(d, Q[i]["role"]); caption(d, s["k"], tl)
    elif ph == "think":
        f = BLACK(62); d.text((WD / 2, 1412), "ANSWER NOW", font=f, fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=INK)
        d.rounded_rectangle((120, 1462, WD - 120, 1502), 20, fill=(20, 34, 66), outline=WHITE, width=3)
        frac = max(0.0, 1 - tl / dur); d.rounded_rectangle((126, 1468, 126 + (WD - 252) * max(frac, 0.04), 1496), 14, fill=YEL if frac > 0.33 else RED)
    elif ph == "a": chip(d, Q[i]["role"]); caption(d, s["k"], tl)
    elif ph in ("g", "end"): chip(d, "INTERN"); caption(d, s["k"], tl)
    else:
        d.rounded_rectangle((60, 1360, WD - 60, 1540), 28, fill=NAVY, outline=YEL, width=6)
        d.text((WD / 2, 1420), CTA[0], font=fit(d, CTA[0], BLACK, 62, 900), fill=YEL, anchor="mm")
        s2 = CTA[1]; d.text((WD / 2, 1494), s2, font=fit(d, s2, BOLD, 38, 900), fill=WHITE, anchor="mm")
    d.text((WD / 2, 1590), "Exam revision · not medical advice · AI voices", font=BOLD(24), fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=INK)
    return im
# ---------- soundtrack ----------
SR = 48000; NS = int(END * SR) + 1
mus = np.zeros(NS); sfx = np.zeros(NS); vo = np.zeros(NS); rng = np.random.default_rng(11); N_ = NS
src = open(f"{W}/src/audio.py").read()
g = dict(np=np, SR=SR, N=NS, mus=mus, sfx=sfx, vo=vo, rng=rng)
exec(src[src.index("def t_(d)"):src.index("# find the hero")], g)
exec(src[src.index("def whoosh"):src.index("prev = None")], g)
add, bounce, MEL = g["add"], g["bounce"], g["MEL"]
bounce(0.0, END, 112, [40, 45, 36, 43], MEL, 0.55)
mus[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
add(sfx, 0.0, g["thud"](), 0.45); add(sfx, 0.02, g["ding"](), 0.08)
for s in SEGS:
    ph = s["ph"]
    if ph == "q" and s["i"]: add(sfx, s["t0"] - 0.18, g["WH"], 0.13); add(sfx, s["t0"], g["thud"](), 0.2)
    if ph == "think":
        for j in range(4): add(sfx, s["t0"] + j * THINK / 4, g["mbeep"](1400 + 130 * j, 0.035), 0.16)
    if ph == "a": add(sfx, s["t0"], g["ding"](), 0.17)
    if ph == "g": add(sfx, s["t0"] - 0.1, g["WH"], 0.12)
    if ph == "end": add(sfx, s["t0"] - 0.05, g["scratch"](), 0.26)
    if ph == "cta": add(sfx, s["t0"], g["ding"](), 0.12)
    if s.get("k"):
        x, sr = sf.read(f"{ED}/vo/{s['k']}.wav", dtype="float64"); x = x.mean(1) if x.ndim > 1 else x
        n2 = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n2), np.arange(len(x)), x)
        add(vo, s["t0"], x / (np.abs(x).max() + 1e-9), 0.9)
win = int(0.12 * SR)
def box(a): c = np.cumsum(np.concatenate([np.zeros(win // 2), a, np.zeros(win - win // 2)])); return (c[win:] - c[:-win]) / win
venv = box(np.abs(vo))[:NS]; duck = box(1 - 0.6 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1))[:NS]
mix = np.tanh((mus * 0.5 * duck + sfx * 0.85 + vo) * 1.1) * 0.92
sf.write(MIX, np.stack([mix, mix], 1).astype(np.float32), SR)
if os.environ.get("PREVIEW"):
    for n, ts in enumerate(float(x) for x in os.environ["PREVIEW"].split(",")): frame(ts).save(f"{ED}/prev{n}.png")
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WD}x{HT}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for n in range(int(END * FPS)): p.stdin.write(frame(n / FPS).tobytes())
p.stdin.close(); p.wait()
print("quiz", OUT, round(END, 2), "s", [(x["ph"], x["i"], round(x["t0"], 1)) for x in SEGS if x["ph"] in ("q", "end", "cta")])
