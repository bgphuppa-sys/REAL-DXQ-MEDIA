# Short-format skits compositor (NBM samosa / rakhi cuff): voxel Blender plates (540x960 @15) -> 1080x1920 @30
# no freeze-quiz, no long end card: hook in frame 1, fast cuts, one punchline stamp, pearl card over live action, loopable ending
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw
SK = os.environ.get("SKIT_WORK", os.path.abspath("work/nbm"))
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
Lk = T.L; D = T.DUR; NBM = T.SKIT == "nbm"
ST = {n: s for s, n in T.SHOTS}
def bframe(t): return min(NB, max(1, int(round(t * 15)) + 1))
def pj(t, k):
    p = PROJ[str(bframe(t))][k]; return p[0] * FW, p[1] * FH
MINT = (80, 230, 170); AMB = (255, 176, 61); MAG = (230, 70, 160); LPINK = (255, 150, 205)
TAGC = {"MED": (PINK, "MEDICINE"), "INTERN": ((80, 230, 220), "INTERN (DAY 4)"), "ANAES": (MINT, "ANAESTHESIA"),
        "AUNTY": (MAG, "AUNTY (BRINGS FOOD)"), "UNCLE": (GOLD, "UNCLE (FASTING*)" if NBM else "UNCLE")}

if NBM:
    C = dict(hook=("POV:", "UNCLE IS", "'NBM SINCE MIDNIGHT'", "(HE IS NOT)"), stamp="CASE CANCELLED",
             card=("★ PRE-OP FASTING", [("FRIED / FATTY FOOD", "8 H", RED), ("LIGHT MEAL / MILK", "6 H", YEL), ("CLEAR FLUIDS", "2 H", GREEN)],
                   "SAMOSA = FRIED. SORRY UNCLE."),
             tag=("TAG THE AUNTY WHO SAYS", "'HE ATE ONLY TWO'"), cover=5.9)
else:
    C = dict(hook=("POV:", "BP 186/108", "AT 3 AM", "(SPOT THE MISTAKE)"), stamp="PAEDIATRIC CUFF",
             card=("★ CUFF SIZE MATTERS", [("CUFF TOO SMALL", "BP ↑ FALSE", RED), ("CUFF TOO BIG", "BP ↓ FALSE", YEL), ("BLADDER LENGTH", "80%+ OF ARM", GREEN)],
                   "SIZE THE CUFF TO THE ARM. ALWAYS."),
             tag=("TAG THE INTERN WHO'D", "DO THIS AT 3 AM"), cover=4.6)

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
            parts = [(w_ + (" " if i < len(ch) - 1 else ""), YEL if s - 0.04 <= t else WHITE) for i, (w_, s, e) in enumerate(ch)]
            wl = sum(d.textlength(p, font=F(56)) for p, _ in parts); sz = 56 if wl < 1000 else (44 if wl * 44 / 56 < 1000 else 34)
            rich(d, FW / 2, y, parts, sz, stroke=8)
            return

# ---------- plate ----------
_yy, _xx = np.mgrid[0:FH, 0:FW]
VIG = np.clip(1.12 - 0.55 * np.sqrt(((_xx - FW / 2) / FW) ** 2 + ((_yy - FH / 2) / FH) ** 2) ** 1.5 * 1.6, 0.62, 1.0)[..., None].astype(np.float32)
_cache = {}
def plate(t):
    f = bframe(t)
    if f not in _cache:
        fp = f"{SK}/frames/{f:04d}.png"
        if not os.path.exists(fp) or os.path.getsize(fp) == 0:
            import glob
            alts = sorted(glob.glob(SK + "/test/s_*.png"), key=lambda p: abs(float(p[-9:-4]) - t)); fp = alts[0]
        im = Image.open(fp).convert("RGB").resize((FW, FH), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.3, 0, 1)
        a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1) ** 1.05
        _cache.clear(); _cache[f] = a * 255 * VIG
    return _cache[f]
STAMP_T = Lk["a2"] + 0.75 if NBM else ST["c_cuff1"] + 0.35
PUNCH = [(c, 0.08) for c in T.CUTS] + [(STAMP_T, 0.16), (0.0, 0.12)]
if not NBM: PUNCH += [(T.PULL, 0.12), (T.FIXED, 0.1)]
else: PUNCH += [(Lk["u1"] + 0.3, 0.14)]
def zoom_at(t):
    z = 1.0
    for c, a in PUNCH:
        if c <= t < c + 0.28: z = max(z, 1 + a * (1 - ease((t - c) / 0.28)))
    return z

# ---------- comic FX ----------
def stamp(img, t, t0, word, col, x, y, rot=-12, sz=70, dur=1.7):
    if t < t0 or t > t0 + dur: return
    p = clamp((t - t0) / 0.12); s = 2.2 - 1.2 * eob(p)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1))); tw = d0.textlength(word, font=F(sz))
    lay = Image.new("RGBA", (int(tw + 80), sz + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * min(1, (t0 + dur - t) / 0.3))
    d.rectangle((6, 6, lay.width - 6, lay.height - 6), fill=(10, 5, 10, int(a * 0.55)), outline=col + (a,), width=10)
    d.text((40, 35), word, font=F(sz), fill=col + (a,))
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))), Image.BICUBIC)
    img.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))
def pop_text(d, t, t0, s, col, x, y, sz=64, dur=0.9, rise=30):
    if not (t0 <= t < t0 + dur): return
    p = eob(seg(t, t0, t0 + 0.15))
    d.text((x, y - rise * seg(t, t0, t0 + dur)), s, font=F(max(1, int(sz * p))), fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
def ring(d, t, t0, t1, p, r, col, label=None, lab_dy=-1):
    if not (t0 <= t < t1): return
    k = ease(seg(t, t0, t0 + 0.25)); x, y = p
    pts = [(x + r * math.cos(a) * 1.08, y + r * 0.9 * math.sin(a)) for a in np.linspace(-1.2, -1.2 + 2 * math.pi * k, 50)]
    if len(pts) > 1: d.line(pts, fill=col, width=9)
    if label and k > 0.95:
        ly = y + lab_dy * (r + 40)
        txt(d, (x, ly - 20), label, 34, col, anchor="ma", stroke=7)
def sparkles(img, t, p, r0=170):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(24):
        a = random.Random(i).uniform(-1, 1); b = random.Random(i + 5).uniform(-1, 1); c = random.Random(i + 9).choice([GOLD, WHITE, LPINK])
        ph = (t * 1.5 + i * 0.13) % 1; x = p[0] + a * r0 * (0.6 + ph); y = p[1] + b * r0 * (0.6 + ph) - 40 * ph; s = 10 * math.sin(math.pi * ph)
        d.polygon([(x, y - s * 2), (x + s * 0.6, y), (x, y + s * 2), (x - s * 0.6, y)], fill=c + (230,)); d.polygon([(x - s * 2, y), (x, y - s * 0.6), (x + s * 2, y), (x, y + s * 0.6)], fill=c + (230,))
    img.alpha_composite(lay)
def speedlines(img, t, strength=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(int(t * 30))
    for _ in range(26):
        y = r.uniform(300, 1650); x = r.uniform(-200, FW); L_ = r.uniform(250, 700)
        d.line([(x, y), (x + L_, y)], fill=(255, 255, 255, int(150 * strength)), width=r.randint(3, 8))
    img.alpha_composite(lay)

# ---------- HUD (top-left status that keeps changing = a reason to keep watching) ----------
def bp_val(t):
    k = ease(seg(t, T.FIX, T.FIXED)); return int(186 - 48 * k), int(108 - 22 * k)
def hud(d, t):
    if NBM:
        if t < Lk["u1"] + 0.3: st, col = ("NBM SINCE 00:00", "VERIFIED: YES"), GREEN
        elif t < Lk["w1"] + 1.4: st, col = ("NBM SINCE 00:00", "SUSPICIOUS ?"), YEL
        elif t < STAMP_T: st, col = ("SAMOSAS EATEN", "2 (SHE SAYS)"), AMB
        else: st, col = ("OT LIST", "CANCELLED"), RED
        box(d, 40, 120, 560, 250, (16, 12, 28), col, 5, shadow=False)
        txt(d, (64, 140), "★ PRE-OP CHECK", 20, (200, 205, 220), stroke=0)
        txt(d, (64, 178), st[0], 22, WHITE, stroke=0); txt(d, (64, 212), st[1], 22, col, stroke=0)
        # OT countdown, top right
        rem = max(0, 600 - int(t * 31)) if t < STAMP_T else 0
        txt(d, (FW - 40, 140), "OT IN", 18, (200, 205, 220), anchor="ra", stroke=4)
        txt(d, (FW - 40, 168), f"{rem // 60:02d}:{rem % 60:02d}" if t < STAMP_T else "--:--", 34, RED if t >= STAMP_T else GOLD, anchor="ra", stroke=5)
    else:
        alarm = t < T.FIX and int(t * 2.85) % 2 == 0
        s, dd = bp_val(t)
        col = RED if t < T.FIXED else GREEN
        box(d, 40, 120, 560, 250, (16, 12, 28), RED if alarm else (GOLD if t < T.FIXED else GREEN), 5, shadow=False)
        txt(d, (64, 140), "★ NIBP ALARM" if t < T.FIXED else "★ BP: REAL NUMBER", 20, col, stroke=0)
        txt(d, (64, 178), f"BP  {s}/{dd}" if not (T.FIX <= t < T.FIX + 0.05) else "BP  ---/--", 30, col, stroke=0)
        txt(d, (64, 214), "CUFF: " + ("BABY SIZE" if t < T.FIX else "ADULT"), 20, LPINK if t < T.FIX else GREEN, stroke=0)
    txt(d, (FW - 40, 250 if NBM else 140), "ILLUSTRATIVE · COMEDY · AI VOICES", 14, (170, 180, 210), anchor="ra", stroke=3)

def pearl_card(d, t):
    e0 = Lk["e1"]; p = eob(seg(t, e0 - 0.1, e0 + 0.2))
    if p <= 0: return
    x0, y0 = 70, 300; h = 470
    box(d, x0, y0, x0 + 940 * p, y0 + h, (16, 12, 28), CYAN, 7)
    if p < 0.9: return
    hd, rows, foot = C["card"]
    txt(d, (FW / 2, y0 + 28), hd, 34, GOLD, anchor="ma", stroke=0)
    for i, (a, b, col) in enumerate(rows):
        q = eob(seg(t, e0 + 0.35 + i * 0.75, e0 + 0.55 + i * 0.75))
        if q <= 0: continue
        yy = y0 + 110 + i * 95
        d.rectangle((x0 + 30, yy - 10, x0 + 30 + 880 * q, yy + 66), fill=(30, 24, 48))
        if q > 0.9:
            txt(d, (x0 + 55, yy + 12), a, 28 if d.textlength(a, font=F(28)) < 560 else 24, WHITE, stroke=0)
            txt(d, (x0 + 890, yy + 2), b, 44 if d.textlength(b, font=F(44)) < 330 else 34, col, anchor="ra", stroke=0)
    if t > e0 + 2.6: txt(d, (FW / 2, y0 + h - 60), foot, 22 if d.textlength(foot, font=F(22)) < 880 else 19, YEL, anchor="ma", stroke=0)

def tag_box(d, t):
    t0 = Lk["e1"] + 1.2; p = eob(seg(t, t0, t0 + 0.3))
    if p <= 0: return
    box(d, 90, 1560 - 175, 90 + 900 * p, 1560 - 35, ORANGE, (20, 10, 5), 7)
    if p > 0.9:
        txt(d, (FW / 2, 1560 - 150), C["tag"][0], 30, WHITE, anchor="ma", stroke=4)
        txt(d, (FW / 2, 1560 - 98), C["tag"][1], 30, YEL, anchor="ma", stroke=4)

SHAKE = random.Random(4)
def frame(t):
    z = zoom_at(t)
    base = plate(t)
    if z > 1.001:
        cw, ch = FW / z, FH / z
        base = np.asarray(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).crop((int(FW / 2 - cw / 2), int(FH / 2 - ch / 2), int(FW / 2 + cw / 2), int(FH / 2 + ch / 2))).resize((FW, FH), Image.BILINEAR)).astype(np.float32)
    else: base = base.copy()
    for c in T.CUTS:
        if c <= t < c + 0.08: base = base * (1 + 0.45 * (1 - (t - c) / 0.08))
    if not NBM and t < T.FIX and int(t * 2.85) % 2 == 0: base[..., 0] *= 1.05; base[..., 1] *= 0.97
    if t >= Lk["e1"] - 0.1: base *= 1 - 0.3 * ease(seg(t, Lk["e1"] - 0.1, Lk["e1"] + 0.2))   # light dim: action stays visible
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    if NBM:
        if T.AUNTYIN <= t < Lk["w1"]: speedlines(img, t, 0.7)
        stamp(img, t, STAMP_T, C["stamp"], (255, 60, 90), 540, 760, -10, 56, ST["c_uncle3"] - STAMP_T + 0.25)
        if Lk["u2"] + 0.4 <= t < Lk["e1"]: sparkles(img, t, pj(t, "prop"), 150)
    else:
        if Lk["m1"] - 0.45 <= t < Lk["m1"] + 0.1: speedlines(img, t, 0.8)
        stamp(img, t, STAMP_T, C["stamp"], LPINK, 540, 400, 6, 50, 1.5)
        if T.FIXED <= t < T.FIXED + 1.2: sparkles(img, t, pj(t, "mon"))
        if T.TIE <= t: sparkles(img, t, pj(t, "UNCLE"), 190)
    d = ImageDraw.Draw(img); d.fontmode = "1"
    # ===== hook: readable in frame 1, gone by ~2.3 s =====
    if t < 2.3:
        p = eob(seg(t, 0.0, 0.18)); h = C["hook"]
        d.text((FW / 2, 400), h[0], font=F(max(1, int(50 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 490), h[1], font=F(max(1, int((72 if NBM else 84) * p))), fill=RED if not NBM else WHITE, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 580), h[2], font=F(max(1, int((46 if NBM else 54) * p))), fill=YEL if NBM else WHITE, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
        if t > 0.45: pop_text(d, t, 0.45, h[3], GOLD if NBM else LPINK, FW / 2, 670, 34, 2.3, rise=0)
    if NBM:
        for tt in (0.2, 1.0, 1.8, 2.6): pop_text(d, t, tt, "*MUNCH*", (255, 220, 150), 820, 820, 40, 0.5)
        if ST["c_uncle1"] + 0.2 <= t < ST["c_anaes1"]:
            hx, hy = pj(t, "UNCLE"); ring(d, t, ST["c_uncle1"] + 0.2, ST["c_anaes1"], (hx, hy + 430), 130, GOLD, "CRUMBS?", 1)
        if ST["c_samosa"] <= t < ST["c_aunty1"]:
            ring(d, t, ST["c_samosa"] + 0.05, ST["c_aunty1"], pj(t, "prop"), 120, RED, "EXHIBIT A", -1)
        pop_text(d, t, Lk["u1"] + 0.3, "NOT EVEN WATER?!", WHITE, FW / 2, 560, 46, 1.0)
        if Lk["w1"] + 2.4 <= t < Lk["a2"]: pop_text(d, t, Lk["w1"] + 2.4, "ONLY TWO.", MAG, FW / 2, 520, 56, Lk["a2"] - Lk["w1"] - 2.4, rise=10)
        if Lk["u2"] + 1.2 <= t < Lk["e1"]:
            pop_text(d, t, Lk["u2"] + 1.2, "*SMALL*", YEL, FW / 2, 520, 60, Lk["e1"] - Lk["u2"] - 1.2, rise=10)
        if t > Lk["e1"] + 0.4:
            for tt in np.arange(Lk["e1"] + 0.55, T.END, 1.1): pop_text(d, t, tt, "*MUNCH*", (255, 220, 150), 830, 1260, 36, 0.45)
    else:
        if ST["c_cuff1"] <= t < ST["c_intern2"]:
            ring(d, t, ST["c_cuff1"] + 0.1, ST["c_intern2"], pj(t, "prop"), 110, LPINK, "SIZE: BABY", -1)
        if Lk["i2"] + 0.6 <= t < Lk["m2"]: pop_text(d, t, Lk["i2"] + 0.6, "*PROUD*", GREEN, FW / 2, 560, 44, 1.2)
        pop_text(d, t, T.PULL, "*RIIIP*", LPINK, FW / 2, 560, 54, 0.8)
        if Lk["u1"] + D["u1"] - 0.2 <= t < T.FIX: pop_text(d, t, Lk["u1"] + D["u1"] - 0.2, "RAKHI???", LPINK, FW / 2, 560, 60, T.FIX - Lk["u1"] - D["u1"] + 0.2, rise=10)
        if T.FIX - 0.1 <= t < Lk["e1"] - 0.1:   # big BP counter
            q = eob(seg(t, T.FIX - 0.1, T.FIX + 0.15)); s, dd = bp_val(t); col = RED if t < T.FIXED else GREEN
            box(d, 140, 420, 140 + 800 * q, 620, (16, 12, 28), col, 7)
            if q > 0.9:
                txt(d, (FW / 2, 445), "ADULT CUFF ON. RECHECK:", 24, CYAN, anchor="ma", stroke=0)
                txt(d, (FW / 2, 505), f"{s}/{dd}", 76, col, anchor="ma", stroke=0)
            if t >= T.FIXED: pop_text(d, t, T.FIXED, "SAME UNCLE. NEW NUMBER.", WHITE, FW / 2, 690, 28, 1.6, rise=0)
        if T.TIE <= t: pop_text(d, t, T.TIE, "*RAKHI TIED*", LPINK, FW / 2, 1040, 40, ST["c_uncle2"] - T.TIE)
    if t >= Lk["e1"] - 0.1:
        pearl_card(d, t); tag_box(d, t)
    captions(d, t, 1330 if t < Lk["e1"] - 0.1 else 1180)
    hud(d, t)
    txt(d, (FW / 2, 1460) if t < Lk["e1"] - 0.1 else (FW / 2, 1580), "@DRXQUEST", 22, (150, 160, 190), anchor="ma", stroke=3)
    # progress bar (bottom of the safe area): fills to the payoff
    pk = clamp(t / T.END); d.rectangle((60, 1630, 1020, 1642), fill=(30, 26, 44)); d.rectangle((60, 1630, 60 + 960 * pk, 1642), fill=GOLD if pk < 0.98 else GREEN)
    img = img.convert("RGB")
    sh = 0
    for tt, a_ in ((STAMP_T, 16), (0.0, 8), (Lk["e1"], 6)) + (((Lk["u1"] + 0.3, 10),) if NBM else ((T.PULL, 10), (T.FIXED, 10), (Lk["m1"], 12))):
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
