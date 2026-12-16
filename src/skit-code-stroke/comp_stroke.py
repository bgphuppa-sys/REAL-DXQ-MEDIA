# DrXQuest night-duty skit #02 (CODE STROKE) compositor: voxel Blender plates (540x960 @15) -> 1080x1920 @30 with speaker captions, stamps, HUD, comic FX
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PERI = os.environ.get("PERI_DIR", "work/peri")
SK = os.environ.get("SKIT_WORK", "work/stroke")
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
def bframe(t): return min(NB, max(1, int(round(t * 15)) + 1))
ZOOM = [1.0]
def pj(t, k):
    p = PROJ[str(bframe(t))][k]; x, y = p[0] * FW, p[1] * FH; z = ZOOM[0]
    return (x - FW / 2) * z + FW / 2, (y - FH / 2) * z + FH / 2
PURP = (176, 130, 255)
TAGC = {"MED": (PINK, "MEDICINE"), "NEURO": (PURP, "NEURO"), "INTERN": ((80, 230, 220), "INTERN (DAY 4)"), "UNCLE": (GOLD, "UNCLE (HE'S BACK)")}

# ---------- captions: script words timed by ASR ----------
CAPS = []
for k, (_, _, _, text) in LINES.items():
    if T.SPK[k] is None: continue
    who = T.SPK[k]
    words = text.replace("...", "… ").split(); a = ASR[k]; t0 = T.L[k]
    if len(a) == len(words): tm = [(t0 + s, t0 + e) for _, s, e in a]
    else:
        s0, e0 = a[0][1], a[-1][2]; tot = sum(len(w) for w in words); c = 0; tm = []
        for w in words: tm.append((t0 + s0 + (e0 - s0) * c / tot, t0 + s0 + (e0 - s0) * (c + len(w)) / tot)); c += len(w)
    ch = []
    for w, (s, e) in zip(words, tm):
        ch.append((w.upper(), s, e))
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
    f = bframe(t)
    if f not in _cache:
        fp = f"{SK}/frames/{f:04d}.png"
        if not os.path.exists(fp):
            import glob
            alts = sorted(glob.glob(SK + "/test/s_*.png"), key=lambda p: abs(float(p[-9:-4]) - t)); fp = alts[0]
        im = Image.open(fp).convert("RGB").resize((FW, FH), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.25, 0, 1)        # saturation
        a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1) ** 1.08                          # contrast
        _cache.clear(); _cache[f] = a * 255 * VIG
    return _cache[f]
PUNCH = [(c, 0.10) for c in T.CUTS] + [(T.KICK, 0.12), (T.Q0, 0.18), (20.48, 0.16), (T.SCRATCH, 0.14), (T.GRBS1, 0.12), (32.6, 0.12)]
def zoom_at(t):
    z = 1.0
    for c, a in PUNCH:
        if c <= t < c + 0.28: z = max(z, 1 + a * (1 - ease((t - c) / 0.28)))
    if T.SCRATCH <= t < 23.0: z = max(z, 1 + 0.12 * ease((t - T.SCRATCH) / 1.5))  # slow dolly on the freeze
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
def pop_text(d, t, t0, s, col, x, y, sz=64, dur=0.9, rot=0):
    if not (t0 <= t < t0 + dur): return
    p = eob(seg(t, t0, t0 + 0.15))
    d.text((x, y - 30 * seg(t, t0, t0 + dur)), s, font=F(max(1, int(sz * p))), fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
def speedlines(img, t, strength=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(int(t * 30))
    for _ in range(26):
        y = r.uniform(300, 1650); x = r.uniform(-200, FW); L_ = r.uniform(250, 700)
        d.line([(x, y), (x + L_, y)], fill=(255, 255, 255, int(150 * strength)), width=r.randint(3, 8))
    img.alpha_composite(lay)
def qmarks(d, t, p):
    for i in range(3):
        ph = t * 3 + i * 2.1; y = p[1] - 60 - 25 * math.sin(ph); x = p[0] - 70 + i * 70
        txt(d, (x, y), "?", 46 + 8 * i, YEL, anchor="ms", stroke=6)
SP = [(random.Random(i).uniform(-1, 1), random.Random(i + 5).uniform(-1, 1), random.Random(i + 9).choice([GOLD, WHITE, YEL])) for i in range(30)]
def sparkles(img, t, p, r0=170):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (a, b, c) in enumerate(SP):
        ph = (t * 1.5 + i * 0.13) % 1; x = p[0] + a * r0 * (0.6 + ph); y = p[1] + b * r0 * (0.6 + ph) - 40 * ph; s = 10 * math.sin(math.pi * ph)
        d.polygon([(x, y - s * 2), (x + s * 0.6, y), (x, y + s * 2), (x - s * 0.6, y)], fill=c + (230,)); d.polygon([(x - s * 2, y), (x, y - s * 0.6), (x + s * 2, y), (x, y + s * 0.6)], fill=c + (230,))
    img.alpha_composite(lay)

# ---------- game HUD: door-to-needle clock + the GRBS hiding in plain sight ----------
T_38 = T.L["i1"] + 1.48
def d2n(t):  # stylised door-to-needle clock (min), frozen in the quiz, stops at the scratch
    tt = min(t, T.Q0) + max(0, min(t, T.SCRATCH) - T.Q1)
    return tt * 1.9
def grbs(t):
    if t < T_38: return None
    if t < T.PUSH: return 38
    return int(38 + (112 - 38) * ease(seg(t, T.PUSH, T.GRBS1)))
def hud(d, t):
    box(d, 40, 120, 540, 300, (16, 12, 28), RED if (t < T.SCRATCH and int(t * 2.85) % 2 == 0) else GOLD, 5, shadow=False)
    txt(d, (64, 140), "★ CODE STROKE" if t < 32.6 else "★ CODE CANCELLED", 22, RED if t < T.SCRATCH else GOLD, stroke=0)
    m = d2n(t); txt(d, (64, 185), f"DOOR-NEEDLE {int(m):02d}:{int((m % 1) * 60):02d}", 22, WHITE, stroke=0)
    txt(d, (64, 222), f"CT SCANS    {1 if t >= 8.0 else 0}", 22, CYAN, stroke=0)
    g = grbs(t)
    if g is None:
        blink = int(t * (6 if T.Q0 <= t < T.Q1 else 2)) % 2
        txt(d, (64, 259), "GRBS        ??", 22, YEL if blink else (120, 120, 140), stroke=0)
    else:
        txt(d, (64, 259), f"GRBS       {g:>3}", 22, RED if g < 70 else GREEN, stroke=0)
    txt(d, (FW - 40, 250), "ILLUSTRATIVE · COMEDY · AI VOICES", 14, (170, 180, 210), anchor="ra", stroke=3)

def chargebar(d, t, t0, t1):
    k = 0.95 * ease(seg(t, t0, t1))
    box(d, 140, 470, 940, 560, (16, 12, 28), PINK, 6)
    txt(d, (FW / 2, 440), "THROMBOLYSIS CHARGING...", 26, PINK, anchor="ma", stroke=5)
    d.rectangle((160, 490, 160 + 760 * k, 540), fill=PINK); txt(d, (FW / 2, 500), f"{int(k * 100)}%", 30, WHITE, anchor="ma", stroke=5)

OPT = [("A", "CT ANGIO", T.L["q1"] + 1.7, CYAN), ("B", "THE SUGAR", T.L["q1"] + 2.68, GOLD), ("C", "THE BP", T.L["q1"] + 3.46, GREEN)]
def quiz(img, d, t):
    lay = Image.new("RGBA", img.size, (8, 6, 16, int(150 * ease(seg(t, T.Q0, T.Q0 + 0.25))))); img.alpha_composite(lay); d = ImageDraw.Draw(img); d.fontmode = "1"
    p = eob(seg(t, T.Q0, T.Q0 + 0.2))
    d.text((FW / 2, 420), "WAIT.", font=F(max(1, int(96 * p))), fill=RED, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    if t > T.L["q1"] + 0.35:
        txt(d, (FW / 2, 540), "WHAT DID", 48, WHITE, anchor="ma", stroke=8)
        txt(d, (FW / 2, 610), "NOBODY CHECK?", 48, YEL, anchor="ma", stroke=8)
    for i, (l, s, t0, c) in enumerate(OPT):
        q = eob(seg(t, t0, t0 + 0.2))
        if q <= 0: continue
        y = 760 + i * 150; x1 = 120 + 840 * q
        box(d, 120, y, x1, y + 115, (16, 12, 28), c, 7)
        if q > 0.9:
            box(d, 140, y + 18, 220, y + 97, c, (0, 0, 0), 4, shadow=False)
            txt(d, (180, y + 35), l, 44, (15, 10, 20), anchor="ma", stroke=0)
            txt(d, (260, y + 37), s, 40, WHITE, stroke=0)
    if t > OPT[2][2] + 0.4:
        txt(d, (FW / 2, 1240), "COMMENT A, B OR C", 34, WHITE, anchor="ma", stroke=7)
        txt(d, (FW / 2, 1290), "BEFORE THE ANSWER", 26, (200, 205, 220), anchor="ma", stroke=6)
    for i, c in enumerate(T.CD):
        if c <= t < c + 0.5:
            pp = eob(seg(t, c, c + 0.15))
            d.text((FW / 2, 1420), str(3 - i), font=F(max(1, int(150 * pp))), fill=RED, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    return d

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
    if T.Q0 <= t < T.Q1 or T.SCRATCH <= t < 23.0:  # freeze: desaturate + cold
        g = base.mean(-1, keepdims=True); base = g * 0.75 + base * 0.25; base[..., 2] *= 1.08
    if t < T.SCRATCH and int(t * 2.85) % 2 == 0 and not (T.Q0 <= t < T.Q1):  # red alarm wash
        base[..., 0] *= 1.08; base[..., 1] *= 0.95
    if t >= T.L["e1"] - 0.2: base *= 0.35
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    if (T.KICK + 0.05 <= t < T.KICK + 0.7) or (T.RACE0 <= t < T.RACE1) or (3.6 <= t < 3.95): speedlines(img, t, 0.8)
    if 8.0 <= t < 9.2: speedlines(img, t, 0.35)
    stamp(img, t, T.KICK - 0.1, "CODE STROKE!", (255, 60, 90), 560, 780, -12, 64)
    stamp(img, t, 5.05, "NIHSS 12", PURP, 600, 960, 10, 66)
    stamp(img, t, 9.4, "NO BLEED", (80, 230, 120), 560, 820, -10, 72)
    stamp(img, t, 23.25, "25% DEXTROSE", (255, 216, 77), 560, 820, -8, 56)
    stamp(img, t, 32.6, "CANCELLED", (255, 60, 90), 560, 760, -12, 76)
    if T.GRBS1 <= t < 30.1: sparkles(img, t, pj(t, "UNCLE"))
    d = ImageDraw.Draw(img); d.fontmode = "1"
    if t < 2.7:
        p = eob(seg(t, 0.0, 0.25))
        d.text((FW / 2, 430), "POV:", font=F(max(1, int(54 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 515), "CODE STROKE", font=F(max(1, int(66 * p))), fill=RED, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 600), "AT 3 AM", font=F(max(1, int(48 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        if t > 0.6: txt(d, (FW / 2, 670), "(THE UNCLE IS BACK)", 26, GOLD, anchor="ma", stroke=6)
    if 1.5 <= t < 2.7:
        box(d, 600, 860, 1010, 940, (40, 10, 20), RED, 5); txt(d, (805, 885), "R ARM WEAK", 26, WHITE, anchor="ma", stroke=0)
        box(d, 70, 1000, 480, 1080, (40, 10, 20), RED, 5); txt(d, (275, 1025), "FACIAL DROOP", 26, WHITE, anchor="ma", stroke=0)
    for tt in (5.55, 5.9): pop_text(d, t, tt, "TAP!", WHITE, 300, 640, 56, 0.45)
    if T.RACE0 <= t < T.RACE1 + 0.3: pop_text(d, t, T.RACE0, "TIME IS BRAIN!", YEL, FW / 2, 560, 54, 1.2)
    if 11.0 <= t < T.Q0: chargebar(d, t, 11.0, T.Q0)
    if T.Q0 <= t < T.Q1: d = quiz(img, d, t)
    if T.Q1 <= t < 20.4: pop_text(d, t, T.Q1 + 0.4, "*RAISES GLUCOMETER*", (200, 210, 230), FW / 2, 520, 30, 1.0)
    if T_38 <= t < T.SCRATCH + 0.2:
        q = eob(seg(t, T_38, T_38 + 0.2)); g = pj(t, "INTERN")
        box(d, 560, 420, 560 + 440 * q, 640, (40, 10, 20), RED, 7)
        if q > 0.9:
            txt(d, (780, 440), "GRBS", 30, (255, 170, 170), anchor="ma", stroke=0)
            txt(d, (780, 495), "38", 84, RED, anchor="ma", stroke=0)
            txt(d, (780, 595), "mg/dL", 22, WHITE, anchor="ma", stroke=0)
    if T.SCRATCH <= t < 23.0:
        txt(d, (FW / 2, 470), ". . .", 70, WHITE, anchor="ma", stroke=8)
        if t > 21.95:
            txt(d, (FW / 2, 570), "ANSWER: B", 44, GOLD, anchor="ma", stroke=8)
            txt(d, (FW / 2, 640), "NOBODY CHECKED THE SUGAR.", 28, YEL, anchor="ma", stroke=6)
    if T.PUSH - 0.2 <= t < T.GRBS1 + 0.2:
        g = grbs(t) or 38
        box(d, 140, 420, 940, 600, (16, 12, 28), GOLD, 7)
        txt(d, (FW / 2, 445), "GRBS (mg/dL)", 30, CYAN, anchor="ma", stroke=0)
        txt(d, (FW / 2, 505), f"{g}", 70, RED if g < 70 else GREEN, anchor="ma", stroke=0)
    if T.GRBS1 <= t < 30.1:
        p = eob(seg(t, T.GRBS1, T.GRBS1 + 0.3))
        box(d, 80, 420, 80 + 920 * p, 560, (16, 40, 28), GREEN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 445), "STROKE MIMIC DEFEATED", 30, GREEN, anchor="ma", stroke=0)
            txt(d, (FW / 2, 500), "HYPOGLYCAEMIA", 40, WHITE, anchor="ma", stroke=0)
        pop_text(d, t, T.GRBS1, "+74 XP", GREEN, FW / 2, 680, 60, 0.7)
    if T.HIDE - 0.2 <= t < 31.6: pop_text(d, t, T.HIDE - 0.2, "*HIDES SYRINGE*", (200, 210, 230), FW / 2, 520, 30, 1.2)
    if t >= T.L["e1"] - 0.2:  # ===== end card =====
        e0 = T.L["e1"]
        p = eob(seg(t, e0 - 0.2, e0 + 0.15))
        box(d, 70, 420, 1010, 420 + 490 * p, (16, 12, 28), CYAN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 450), "★ REAL TALK", 30, GOLD, anchor="ma", stroke=0)
            txt(d, (FW / 2, 520), "STROKE SIGNS?", 34, WHITE, anchor="ma", stroke=0)
            txt(d, (FW / 2, 600), "CHECK THE SUGAR", 48, YEL, anchor="ma", stroke=0)
            txt(d, (FW / 2, 665), "BEFORE YOU", 48, YEL, anchor="ma", stroke=0)
            txt(d, (FW / 2, 730), "THROMBOLYSE.", 48, YEL, anchor="ma", stroke=0)
            txt(d, (FW / 2, 815), "LOW SUGAR IS A CLASSIC STROKE MIMIC.", 19, (190, 200, 220), anchor="ma", stroke=0)
            txt(d, (FW / 2, 850), "RECHECK AFTER DEXTROSE: DEFICIT STILL", 19, (190, 200, 220), anchor="ma", stroke=0)
            txt(d, (FW / 2, 880), "THERE? STAY ON THE STROKE PATHWAY.", 19, (190, 200, 220), anchor="ma", stroke=0)
        p2 = eob(seg(t, e0 + 1.4, e0 + 1.7))
        if p2 > 0:
            box(d, 90, 1010, 90 + 900 * p2, 1180, ORANGE, (20, 10, 5), 7)
            if p2 > 0.9:
                txt(d, (FW / 2, 1040), "SEND THIS TO THE", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1090), "INTERN WHO CHECKS", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1140), "THE GRBS FIRST", 28, YEL, anchor="ma", stroke=4)
        p3 = eob(seg(t, e0 + 2.3, e0 + 2.6))
        if p3 > 0:
            box(d, 190, 1230, 190 + 700 * p3, 1320, (20, 14, 30), GOLD, 6)
            if p3 > 0.9:
                pixel_icon(d, 220, 1250, BOOKMARK, {'y': GOLD}, 8)
                txt(d, (290, 1260), "SAVE FOR NIGHT DUTY", 26, WHITE, stroke=0)
    elif not (T.Q0 <= t < T.Q1):
        captions(d, t)
    hud(d, t)
    if t < T.L["e1"] - 0.2 and not (T.Q0 <= t < T.Q1): txt(d, (FW / 2, 1460), "@DRXQUEST", 22, (150, 160, 190), anchor="ma", stroke=3)
    if t >= T.L["e1"] - 0.2:
        a = np.zeros((AH, AW, 3), np.uint8); draw_hero(a, 76, 236, 2, t, cheer=True); m = a.any(-1)
        img.alpha_composite(Image.fromarray(np.dstack([a, (m * 255).astype(np.uint8)]), "RGBA").resize((FW, FH), Image.NEAREST))
    img = img.convert("RGB")
    sh = 0
    for tt, a_ in ((T.KICK, 14), (T.Q0, 12), (T_38, 10), (T.SCRATCH, 10), (T.GRBS1, 12), (32.6, 12), (0.0, 8)):
        if tt <= t < tt + 0.25: sh = a_
    if T.RACE0 <= t < T.RACE1: sh = max(sh, 5)
    if sh:
        ox, oy = SHAKE.randint(-sh, sh), SHAKE.randint(-sh, sh)
        img = Image.fromarray(np.roll(np.roll(np.asarray(img), oy, 0), ox, 1))
    return img

if PREVIEW:
    for t in PREVIEW: frame(t).resize((540, 960), Image.LANCZOS).save(f"{SK}/prev/p_{t:05.2f}.png")
    sys.exit()
N = int(T.END * FPS)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N):
    p.stdin.write(frame(i / FPS).tobytes())
    if i % 120 == 0: print("frame", i, "/", N, flush=True)
p.stdin.close(); p.wait(); print("done", OUT)
