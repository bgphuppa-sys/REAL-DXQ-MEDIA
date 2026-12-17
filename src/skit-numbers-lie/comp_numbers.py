# DrXQuest night-duty skits "THE NUMBERS LIE" (part 1: SpO2 84 / part 2: K+ 7.8) compositor:
# voxel Blender plates (540x960 @15) -> 1080x1920 @30 with speaker captions, the hidden-in-plain-sight HUD clue, quiz, stamps, counters, end card
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw
SK = os.environ.get("SKIT_WORK", os.path.abspath("work/spo2"))
PERI = os.environ.get("PERI_DIR", os.path.abspath("work/peri"))
sys.path.insert(0, SK + "/src")
_src = open(PERI + "/src/render.py").read().split("# ---------- frame ----------")[0]
_argv = sys.argv; sys.argv = ["x", SK, "/dev/null"]
exec(compile(_src, "render_helpers", "exec"), globals())
sys.argv = _argv
import tl as T
OUT = sys.argv[1]
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] else None
PROJ = json.load(open(SK + "/blend/proj.json"))["frames"]; NB = len(PROJ)
LINES = json.load(open(SK + "/src/lines.json")); ASR = json.load(open(SK + "/vo/words.json"))
Lk = T.L; D = T.DUR; SP = T.SKIT == "spo2"
def bframe(t): return min(NB, max(1, int(round(t * 15)) + 1))
ZOOM = [1.0]
def pj(t, k):
    p = PROJ[str(bframe(min(t, T.HOLD_END)))][k]; x, y = p[0] * FW, p[1] * FH; z = ZOOM[0]
    return (x - FW / 2) * z + FW / 2, (y - FH / 2) * z + FH / 2
PURP = (176, 130, 255); MINT = (80, 230, 170); AMB = (255, 176, 61)
TAGC = {"MED": (PINK, "MEDICINE"), "INTERN": ((80, 230, 220), "INTERN (DAY 4)"),
        "ANAES": (MINT, "ANAESTHESIA (WOKEN UP)"), "NEPHRO": (AMB, "NEPHROLOGY"),
        "UNCLE": (GOLD, "UNCLE (EATING SAMOSA)" if SP else "UNCLE (READING NEWS)")}

# ---------- per-skit words ----------
if SP:
    C = dict(series="THE NUMBERS LIE  1/2", hook=("SpO2 84%", "AT 3 AM", "(UNCLE IS EATING A SAMOSA)"),
             tags=("STILL EATING", "PROBE HAND"), st1="CODE BLUE?!", st2="TUBE HIM!",
             qhead=("WHAT DO YOU", "CHECK FIRST?"), opts=("THE ABG", "THE PLETH WAVE", "CHEST X-RAY"),
             ans=("ANSWER: B", "THE PLETH WAVE WAS GARBAGE."), win=("FALSE ALARM DEFEATED", "MOTION ARTEFACT"), xp="+14 XP",
             sneak="*HIDES THE LARYNGOSCOPE*",
             end=("LOW SpO2?", "LOOK AT THE", "PATIENT + THE", "PLETH WAVE.",
                  ("MESSY WAVE = NUMBER CAN'T BE TRUSTED.", "STILL + WARM THE HAND, RE-SITE PROBE,", "ABG IF UNSURE. SICK? O2 FIRST, ALWAYS.")),
             share=("SEND THIS TO THE", "ONE WHO PANICS", "AT EVERY ALARM"), cover=17.2)
else:
    C = dict(series="THE NUMBERS LIE  2/2", hook=("K+ 7.8", "AT 3 AM", "(UNCLE IS READING THE NEWS)"),
             tags=("READING NEWS", "ZERO SYMPTOMS"), st1="CRITICAL!", st2="DIALYSIS TONIGHT",
             qhead=("ECG IS NORMAL.", "NEXT STEP?"), opts=("DIALYSE NOW", "REPEAT ON A GAS", "CALL CARDIOLOGY"),
             ans=("ANSWER: B", "THE SAMPLE WAS HAEMOLYSED."), win=("FALSE ALARM DEFEATED", "PSEUDOHYPERKALAEMIA"), xp="+35 XP",
             sneak="*WHEELS THE MACHINE AWAY*",
             end=("K+ 7.8 IN A", "SMILING PATIENT?", "ECG FIRST.", "THEN REPEAT IT.",
                  ("HAEMOLYSIS, FIST PUMPING, TIGHT TOURNIQUET,", "OLD SAMPLE: ALL GIVE A FALSE HIGH K+.", "ECG CHANGES? TREAT NOW. DON'T WAIT.")),
             share=("SEND THIS TO THE", "INTERN WHO SAYS", "'PUMP YOUR FIST, UNCLE'"), cover=18.7)

# ---------- captions: script words timed by ASR ----------
CAPS = []
for k, (_, _, _, text) in LINES.items():
    if T.SPK[k] is None: continue
    who = T.SPK[k]
    words = text.replace("...", "… ").split(); a = ASR[k]; t0 = Lk[k]
    if len(a) == len(words): tm = [(t0 + s, t0 + e) for _, s, e in a]
    else:
        s0, e0 = a[0][1], a[-1][2]; tot = sum(len(w) for w in words); c = 0; tm = []
        for w in words: tm.append((t0 + s0 + (e0 - s0) * c / tot, t0 + s0 + (e0 - s0) * (c + len(w)) / tot)); c += len(w)
    ch = []
    for w, (s, e) in zip(words, tm):
        ch.append((w.upper().replace("SPO2", "SpO2"), s, e))
        if len(ch) == 3 or w[-1] in ".,?!…":
            CAPS.append((who, ch)); ch = []
    if ch: CAPS.append((who, ch))
for i in range(len(CAPS) - 1):
    who, ch = CAPS[i]; nxt = CAPS[i + 1][1][0][1]
    if nxt - ch[-1][2] < 0.5: ch[-1] = (ch[-1][0], ch[-1][1], nxt)
    else: ch[-1] = (ch[-1][0], ch[-1][1], ch[-1][2] + 0.35)
def captions(d, t, y=1330):
    for who, ch in CAPS:
        if ch[0][1] - 0.04 <= t < ch[-1][2]:
            col, lab = TAGC[who]
            w = d.textlength(lab, font=F(22)) + 36
            box(d, FW / 2 - w / 2, y - 78, FW / 2 + w / 2, y - 30, col, (0, 0, 0), 4, shadow=False)
            txt(d, (FW / 2, y - 66), lab, 22, (15, 10, 20), anchor="ma", stroke=0)
            parts = []
            for i, (w_, s, e) in enumerate(ch):
                c = YEL if s - 0.04 <= t else WHITE
                parts.append((w_ + (" " if i < len(ch) - 1 else ""), c))
            wl = sum(d.textlength(p, font=F(52)) for p, _ in parts); sz = 52 if wl < 1000 else (40 if wl * 40 / 52 < 1000 else 32)
            rich(d, FW / 2, y, parts, sz, stroke=8)
            return

# ---------- plate ----------
_yy, _xx = np.mgrid[0:FH, 0:FW]
VIG = np.clip(1.12 - 0.55 * np.sqrt(((_xx - FW / 2) / FW) ** 2 + ((_yy - FH / 2) / FH) ** 2) ** 1.5 * 1.6, 0.62, 1.0)[..., None].astype(np.float32)
_cache = {}
def plate(t):
    if T.Q0 <= t < T.Q1: t = T.Q0 - 0.05
    t = min(t, T.HOLD_END)
    f = bframe(t)
    if f not in _cache:
        fp = f"{SK}/frames/{f:04d}.png"
        if not os.path.exists(fp) or os.path.getsize(fp) == 0:
            import glob
            alts = sorted(glob.glob(SK + "/test/s_*.png"), key=lambda p: abs(float(p[-9:-4]) - t)); fp = alts[0]
        im = Image.open(fp).convert("RGB").resize((FW, FH), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.25, 0, 1)
        a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1) ** 1.08
        _cache.clear(); _cache[f] = a * 255 * VIG
    return _cache[f]
PUNCH = [(c, 0.10) for c in T.CUTS] + [(Lk["m1"], 0.12), (Lk["a1"], 0.10), (T.Q0, 0.18), (T.SCRATCH, 0.14), (T.FIXED, 0.12), (Lk["a2"] + 1.9, 0.12)]
def zoom_at(t):
    z = 1.0
    for c, a in PUNCH:
        if c <= t < c + 0.28: z = max(z, 1 + a * (1 - ease((t - c) / 0.28)))
    if T.SCRATCH <= t < Lk["m2"]: z = max(z, 1 + 0.12 * ease((t - T.SCRATCH) / 1.2))
    if T.Q0 <= t < T.Q1: z = max(z, 1 + 0.10 * ease((t - T.Q0) / 6.0))
    return z

# ---------- comic FX ----------
def stamp(img, t, t0, word, col, x, y, rot=-12, sz=70):
    if t < t0 or t > t0 + 1.6: return
    p = clamp((t - t0) / 0.12); s = 2.2 - 1.2 * eob(p)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1))); tw = d0.textlength(word, font=F(sz))
    lay = Image.new("RGBA", (int(tw + 80), sz + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * min(1, (t0 + 1.6 - t) / 0.3))
    d.rectangle((6, 6, lay.width - 6, lay.height - 6), outline=col + (a,), width=10)
    d.text((40, 35), word, font=F(sz), fill=col + (a,))
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))), Image.BICUBIC)
    img.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))
def pop_text(d, t, t0, s, col, x, y, sz=64, dur=0.9):
    if not (t0 <= t < t0 + dur): return
    p = eob(seg(t, t0, t0 + 0.15))
    d.text((x, y - 30 * seg(t, t0, t0 + dur)), s, font=F(max(1, int(sz * p))), fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
def speedlines(img, t, strength=1.0, vertical=False):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(int(t * 30))
    for _ in range(26):
        y = r.uniform(300, 1650); x = r.uniform(-200, FW); L_ = r.uniform(250, 700)
        d.line([(x, y), (x + L_, y)], fill=(255, 255, 255, int(150 * strength)), width=r.randint(3, 8))
    img.alpha_composite(lay)
SPK_ = [(random.Random(i).uniform(-1, 1), random.Random(i + 5).uniform(-1, 1), random.Random(i + 9).choice([GOLD, WHITE, YEL])) for i in range(30)]
def sparkles(img, t, p, r0=170):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (a, b, c) in enumerate(SPK_):
        ph = (t * 1.5 + i * 0.13) % 1; x = p[0] + a * r0 * (0.6 + ph); y = p[1] + b * r0 * (0.6 + ph) - 40 * ph; s = 10 * math.sin(math.pi * ph)
        d.polygon([(x, y - s * 2), (x + s * 0.6, y), (x, y + s * 2), (x - s * 0.6, y)], fill=c + (230,)); d.polygon([(x - s * 2, y), (x, y - s * 0.6), (x + s * 2, y), (x, y + s * 0.6)], fill=c + (230,))
    img.alpha_composite(lay)

# ---------- mini waveforms for the HUD ----------
def wave_pts(kind, x0, y0, w, h, t):
    pts = []; n = 60
    for i in range(n):
        x = x0 + w * i / (n - 1); ph = (i / (n - 1) * 3 + t * 1.3) % 1
        if kind == "junk":
            r = random.Random(int(t * 10) * 1000 + i); v = r.uniform(-0.6, 0.9) * (1.5 if i % 9 == 4 else 1)
        elif kind == "pleth":
            v = (ph / 0.18) if ph < 0.18 else (math.exp(-(ph - 0.18) * 3.2) + 0.12 * math.exp(-((ph - 0.5) / 0.06) ** 2)); v = min(v, 1) * 1.6 - 0.6
        else:  # ecg
            v = 0.0
            if 0.40 < ph < 0.43: v = -0.25
            elif 0.43 < ph < 0.47: v = 1.0
            elif 0.47 < ph < 0.50: v = -0.4
            elif 0.15 < ph < 0.22: v = 0.15
            elif 0.62 < ph < 0.75: v = 0.25
        pts.append((x, y0 - v * h / 2))
    return pts

# ---------- HUD: the clue hides here from second 0 ----------
def spo2_val(t):
    if t < T.FIX: return 84
    return int(84 + 14 * ease(seg(t, T.FIX, T.FIXED)))
def kgas_val(t):
    return 7.8 - 3.5 * ease(seg(t, T.FIX, T.FIXED))
def hud(d, t):
    alarm = t < T.SCRATCH and not (T.Q0 <= t < T.Q1) and int(t * 2.85) % 2 == 0
    box(d, 40, 120, 560, 330, (16, 12, 28), RED if alarm else GOLD, 5, shadow=False)
    if SP:
        txt(d, (64, 140), "★ SpO2 ALARM" if t < T.FIXED else "★ FALSE ALARM", 22, RED if t < T.FIXED else GOLD, stroke=0)
        v = spo2_val(t); txt(d, (64, 185), f"SpO2       {v:>3}%", 22, RED if v < 94 else GREEN, stroke=0)
        txt(d, (64, 228), "PLETH", 22, WHITE, stroke=0)
        quizblink = T.Q0 <= t < T.Q1 and int(t * 6) % 2 == 0
        kind = "junk" if t < T.FIX else "pleth"
        d.line(wave_pts(kind, 220, 240, 310, 46, t), fill=(YEL if quizblink else CYAN), width=4)
        txt(d, (64, 280), "UNCLE      EATING", 22, (200, 205, 220), stroke=0)
    else:
        txt(d, (64, 140), "★ CRITICAL K+" if t < T.FIXED else "★ FALSE ALARM", 22, RED if t < T.FIXED else GOLD, stroke=0)
        txt(d, (64, 182), "K+ (LAB)    7.8", 22, RED, stroke=0)
        txt(d, (64, 222), "ECG", 22, WHITE, stroke=0)
        d.line(wave_pts("ecg", 170, 233, 230, 40, t), fill=GREEN, width=4); txt(d, (420, 222), "NORMAL", 18, GREEN, stroke=0)
        quizblink = T.Q0 <= t < T.Q1 and int(t * 6) % 2 == 0
        txt(d, (64, 262), "SAMPLE: HAEMOLYSED ++", 18, YEL if quizblink else (150, 150, 165), stroke=0)
        if t >= T.FIX:
            v = kgas_val(t); txt(d, (64, 296), f"K+ (GAS)    {v:.1f}", 22, GREEN if v < 5.5 else RED, stroke=0)
        else: txt(d, (64, 296), "UNCLE      CHILLING", 18, (200, 205, 220), stroke=0)
    txt(d, (FW - 40, 140), C["series"], 18, GOLD, anchor="ra", stroke=4)
    txt(d, (FW - 40, 250), "ILLUSTRATIVE · COMEDY · AI VOICES", 14, (170, 180, 210), anchor="ra", stroke=3)

OPT = [(l, s, t0, c) for (l, c), s, t0 in zip((("A", CYAN), ("B", GOLD), ("C", GREEN)), C["opts"], T.OPT_T)]
def quiz(img, d, t):
    lay = Image.new("RGBA", img.size, (8, 6, 16, int(150 * ease(seg(t, T.Q0, T.Q0 + 0.25))))); img.alpha_composite(lay); d = ImageDraw.Draw(img); d.fontmode = "1"
    p = eob(seg(t, T.Q0, T.Q0 + 0.2))
    d.text((FW / 2, 420), "WAIT.", font=F(max(1, int(96 * p))), fill=RED, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    if t > Lk["q1"] + 0.35:
        txt(d, (FW / 2, 540), C["qhead"][0], 48, WHITE, anchor="ma", stroke=8)
        txt(d, (FW / 2, 610), C["qhead"][1], 48, YEL, anchor="ma", stroke=8)
    for i, (l, s, t0, c) in enumerate(OPT):
        q = eob(seg(t, t0, t0 + 0.2))
        if q <= 0: continue
        y = 760 + i * 150; x1 = 120 + 840 * q
        box(d, 120, y, x1, y + 115, (16, 12, 28), c, 7)
        if q > 0.9:
            box(d, 140, y + 18, 220, y + 97, c, (0, 0, 0), 4, shadow=False)
            txt(d, (180, y + 35), l, 44, (15, 10, 20), anchor="ma", stroke=0)
            sz = 40 if d.textlength(s, font=F(40)) < 680 else 32
            txt(d, (260, y + 37 + (40 - sz) // 2), s, sz, WHITE, stroke=0)
    if t > OPT[2][2] + 0.4:
        txt(d, (FW / 2, 1240), "COMMENT A, B OR C", 34, WHITE, anchor="ma", stroke=7)
        txt(d, (FW / 2, 1290), "BEFORE THE ANSWER", 26, (200, 205, 220), anchor="ma", stroke=6)
    for i, c in enumerate(T.CD):
        if c <= t < c + 0.5:
            pp = eob(seg(t, c, c + 0.15))
            d.text((FW / 2, 1420), str(3 - i), font=F(max(1, int(150 * pp))), fill=RED, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    return d

def report_card(d, t, t0):  # K+ reel: the lab report, remark circled
    p = eob(seg(t, t0, t0 + 0.25))
    if p <= 0: return
    x0, y0 = 120, 430; x1 = x0 + 840 * p
    box(d, x0, y0, x1, y0 + 330, (246, 242, 232), (20, 20, 30), 7)
    if p < 0.9: return
    d.rectangle((x0 + 7, y0 + 7, x1 - 7, y0 + 60), fill=(200, 40, 50))
    txt(d, (FW / 2, y0 + 20), "LAB REPORT · 02:47 AM", 24, WHITE, anchor="ma", stroke=0)
    txt(d, (x0 + 40, y0 + 95), "POTASSIUM", 28, (30, 30, 40), stroke=0); txt(d, (x1 - 40, y0 + 88), "7.8 H", 40, (200, 30, 40), anchor="ra", stroke=0)
    txt(d, (x0 + 40, y0 + 160), "SODIUM", 24, (90, 90, 100), stroke=0); txt(d, (x1 - 40, y0 + 160), "138", 24, (90, 90, 100), anchor="ra", stroke=0)
    txt(d, (x0 + 40, y0 + 240), "REMARK: SAMPLE", 24, (30, 30, 40), stroke=0); txt(d, (x0 + 40, y0 + 278), "HAEMOLYSED ++", 30, (200, 30, 40), stroke=0)
    if t > t0 + 0.6:
        k = ease(seg(t, t0 + 0.6, t0 + 1.0)); r = random.Random(1)
        pts = [(x0 + 290 + 290 * math.cos(a) * 1.05, y0 + 268 + 62 * math.sin(a) + r.uniform(-4, 4)) for a in np.linspace(0, 2 * math.pi * k, 40)]
        if len(pts) > 1: d.line(pts, fill=(230, 30, 40), width=7)

SHAKE = random.Random(4)
def frame(t):
    z = zoom_at(t); ZOOM[0] = z
    base = plate(t)
    if z > 1.001:
        cw, ch = FW / z, FH / z
        base = np.asarray(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).crop((int(FW / 2 - cw / 2), int(FH / 2 - ch / 2), int(FW / 2 + cw / 2), int(FH / 2 + ch / 2))).resize((FW, FH), Image.BILINEAR)).astype(np.float32)
    else: base = base.copy()
    for c in T.CUTS:
        if c <= t < c + 0.08: base = base * (1 + 0.5 * (1 - (t - c) / 0.08))
    if T.Q0 <= t < T.Q1 or T.SCRATCH <= t < Lk["m2"]:
        g = base.mean(-1, keepdims=True); base = g * 0.75 + base * 0.25; base[..., 2] *= 1.08
    if t < T.SCRATCH and int(t * 2.85) % 2 == 0 and not (T.Q0 <= t < T.Q1):
        base[..., 0] *= 1.08; base[..., 1] *= 0.95
    if t >= Lk["e1"] - 0.2: base *= 0.35
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    MEDIN, SPECIN = Lk["m1"] - 0.45, Lk["a1"] - 0.55
    if MEDIN <= t < Lk["m1"] + 0.1: speedlines(img, t, 0.8)
    if SPECIN <= t < Lk["a1"]: speedlines(img, t, 0.8)
    stamp(img, t, Lk["m1"] + 0.2, C["st1"], (255, 60, 90), 560, 800, -12, 64)
    stamp(img, t, Lk["a1"] + 1.1, C["st2"], MINT if SP else AMB, 560, 900, 10, 56 if SP else 46)
    stamp(img, t, Lk["a2"] + 1.9, "CANCELLED", (255, 60, 90), 540, 760, -10, 60)
    if T.FIXED <= t < Lk["u2"] + 1.5: sparkles(img, t, pj(t, "UNCLE"))
    d = ImageDraw.Draw(img); d.fontmode = "1"
    if t < T.CUTS[0] + 1.0:
        p = eob(seg(t, 0.0, 0.25))
        d.text((FW / 2, 430), "POV:", font=F(max(1, int(54 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 520), C["hook"][0], font=F(max(1, int(84 * p))), fill=RED, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 610), C["hook"][1], font=F(max(1, int(48 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        if t > 0.6: txt(d, (FW / 2, 680), C["hook"][2], 24, GOLD, anchor="ma", stroke=6)
    if T.CUTS[0] <= t < T.CUTS[1]:
        box(d, 600, 860, 1010, 940, (16, 40, 28), GREEN, 5); txt(d, (805, 885), C["tags"][0], 24, WHITE, anchor="ma", stroke=0)
        box(d, 70, 1000, 480, 1080, (16, 40, 28), GREEN, 5); txt(d, (275, 1025), C["tags"][1], 24, WHITE, anchor="ma", stroke=0)
    if SP:
        for tt in (0.9, 2.0, Lk["i2"] + 0.9, Lk["i2"] + 1.9): pop_text(d, t, tt, "*MUNCH*", (255, 220, 150), 820, 760, 40, 0.5)
    if SPECIN <= t < Lk["a1"] + 0.6: pop_text(d, t, SPECIN, "*SQUEAKY WHEELS*", (200, 210, 230), FW / 2, 560, 30, 1.0)
    if T.Q0 <= t < T.Q1: d = quiz(img, d, t)
    # the reveal
    R0 = [s for s, n in T.SHOTS if n == "c_monitor2"][0]
    if SP and R0 + 0.3 <= t < T.SCRATCH + 0.2:
        q = eob(seg(t, R0 + 0.3, R0 + 0.5)); m = pj(t, "mon")
        box(d, 140, 420, 140 + 800 * q, 560, (40, 10, 20), RED, 7)
        if q > 0.9:
            txt(d, (FW / 2, 440), "THE PLETH WAVE:", 30, (255, 170, 170), anchor="ma", stroke=0)
            txt(d, (FW / 2, 495), "PURE GARBAGE", 44, RED, anchor="ma", stroke=0)
    if not SP and R0 + 0.2 <= t < T.SCRATCH + 0.4: report_card(d, t, R0 + 0.2)
    if T.SCRATCH <= t < Lk["m2"]:
        txt(d, (FW / 2, 830 if not SP else 620), ". . .", 70, WHITE, anchor="ma", stroke=8)
        if t > T.SCRATCH + 0.45:
            yy0 = 920 if not SP else 720
            txt(d, (FW / 2, yy0), C["ans"][0], 44, GOLD, anchor="ma", stroke=8)
            txt(d, (FW / 2, yy0 + 70), C["ans"][1], 26, YEL, anchor="ma", stroke=6)
        if not SP: pop_text(d, t, T.SCRATCH + 0.05, "x50 FIST PUMPS", (255, 150, 150), FW / 2, 1150, 44, 1.0)
    if T.FIX - 0.2 <= t < T.FIXED + 0.2:
        box(d, 140, 420, 940, 600, (16, 12, 28), GOLD, 7)
        if SP:
            v = spo2_val(t); txt(d, (FW / 2, 445), "SpO2 (PROBE RE-SITED)", 26, CYAN, anchor="ma", stroke=0)
            txt(d, (FW / 2, 500), f"{v}%", 70, RED if v < 94 else GREEN, anchor="ma", stroke=0)
        else:
            v = kgas_val(t); txt(d, (FW / 2, 445), "K+ ON THE BLOOD GAS", 26, CYAN, anchor="ma", stroke=0)
            txt(d, (FW / 2, 500), f"{v:.1f}", 70, GREEN if v < 5.5 else RED, anchor="ma", stroke=0)
    if T.FIXED <= t < Lk["u2"] + 1.0:
        p = eob(seg(t, T.FIXED, T.FIXED + 0.3))
        box(d, 80, 420, 80 + 920 * p, 560, (16, 40, 28), GREEN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 445), C["win"][0], 30, GREEN, anchor="ma", stroke=0)
            sz = 40 if d.textlength(C["win"][1], font=F(40)) < 860 else 32
            txt(d, (FW / 2, 500), C["win"][1], sz, WHITE, anchor="ma", stroke=0)
        pop_text(d, t, T.FIXED, C["xp"], GREEN, FW / 2, 680, 60, 0.7)
    if Lk["a2"] + 1.5 <= t < Lk["a2"] + 2.9: pop_text(d, t, Lk["a2"] + 1.5, C["sneak"], (200, 210, 230), FW / 2, 520, 28, 1.4)
    if t >= Lk["e1"] - 0.2:  # ===== end card =====
        e0 = Lk["e1"]; E = C["end"]
        p = eob(seg(t, e0 - 0.2, e0 + 0.15))
        box(d, 70, 400, 1010, 400 + 520 * p, (16, 12, 28), CYAN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 428), "★ REAL TALK", 30, GOLD, anchor="ma", stroke=0)
            txt(d, (FW / 2, 495), E[0], 34, WHITE, anchor="ma", stroke=0)
            txt(d, (FW / 2, 555), E[1], 34, WHITE, anchor="ma", stroke=0)
            txt(d, (FW / 2, 630), E[2], 48, YEL, anchor="ma", stroke=0)
            txt(d, (FW / 2, 695), E[3], 48, YEL, anchor="ma", stroke=0)
            for i, s in enumerate(E[4]):
                sz = 19 if d.textlength(s, font=F(19)) < 900 else 17
                txt(d, (FW / 2, 790 + i * 36), s, sz, (190, 200, 220), anchor="ma", stroke=0)
        p2 = eob(seg(t, e0 + 1.4, e0 + 1.7))
        if p2 > 0:
            box(d, 90, 1010, 90 + 900 * p2, 1180, ORANGE, (20, 10, 5), 7)
            if p2 > 0.9:
                S_ = C["share"]
                txt(d, (FW / 2, 1040), S_[0], 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1090), S_[1], 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1140), S_[2], 28 if d.textlength(S_[2], font=F(28)) < 860 else 24, YEL, anchor="ma", stroke=4)
        p3 = eob(seg(t, e0 + 2.3, e0 + 2.6))
        if p3 > 0:
            box(d, 190, 1230, 190 + 700 * p3, 1320, (20, 14, 30), GOLD, 6)
            if p3 > 0.9:
                pixel_icon(d, 220, 1250, BOOKMARK, {'y': GOLD}, 8)
                txt(d, (290, 1260), "SAVE FOR NIGHT DUTY", 26, WHITE, stroke=0)
        p4 = eob(seg(t, e0 + 3.2, e0 + 3.5))
        if p4 > 0:
            txt(d, (FW / 2, 1380), "FOLLOW FOR PART 2" if SP else "PART 1: SpO2 84%. ON MY PAGE.", 26 if SP else 22, CYAN, anchor="ma", stroke=5)
    elif not (T.Q0 <= t < T.Q1):
        captions(d, t)
    hud(d, t)
    if t < Lk["e1"] - 0.2 and not (T.Q0 <= t < T.Q1): txt(d, (FW / 2, 1460), "@DRXQUEST", 22, (150, 160, 190), anchor="ma", stroke=3)
    if t >= Lk["e1"] - 0.2:
        a = np.zeros((AH, AW, 3), np.uint8); draw_hero(a, 76, 236, 2, t, cheer=True); m = a.any(-1)
        img.alpha_composite(Image.fromarray(np.dstack([a, (m * 255).astype(np.uint8)]), "RGBA").resize((FW, FH), Image.NEAREST))
    img = img.convert("RGB")
    sh = 0
    for tt, a_ in ((Lk["m1"], 14), (T.Q0, 12), (T.SCRATCH, 10), (T.FIXED, 12), (Lk["a2"] + 1.9, 12), (0.0, 8), (Lk["a1"] - 0.05, 8)):
        if tt <= t < tt + 0.25: sh = a_
    if sh:
        ox, oy = SHAKE.randint(-sh, sh), SHAKE.randint(-sh, sh)
        img = Image.fromarray(np.roll(np.roll(np.asarray(img), oy, 0), ox, 1))
    return img

if PREVIEW:
    os.makedirs(SK + "/prev", exist_ok=True)
    for t in PREVIEW: frame(t).resize((540, 960), Image.LANCZOS).save(f"{SK}/prev/p_{t:05.2f}.png")
    sys.exit()
N = int(T.END * FPS)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N):
    p.stdin.write(frame(i / FPS).tobytes())
    if i % 120 == 0: print("frame", i, "/", N, flush=True)
p.stdin.close(); p.wait(); print("done", OUT)
