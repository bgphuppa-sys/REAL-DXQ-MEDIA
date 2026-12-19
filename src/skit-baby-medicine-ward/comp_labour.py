# DrXQuest night-duty skit compositor: voxel Blender plates (540x960 @15) -> 1080x1920 @30 with speaker captions, stamps, HUD, comic FX
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PERI = "/tmp/claude-0/s/393412763646/scratchpad/peri"
SK = "/tmp/claude-0/s/393412763646/scratchpad/labour"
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
def bframe(t):
    if T.Q0 <= t < T.Q1: t = T.HOLDQ
    if t >= T.HOLDE: t = T.HOLDE
    return min(NB, max(1, int(round(t * 15)) + 1))
ZOOM = [1.0]
def pj(t, k):
    p = PROJ[str(bframe(t))][k]; x, y = p[0] * FW, p[1] * FH; z = ZOOM[0]
    return (x - FW / 2) * z + FW / 2, (y - FH / 2) * z + FH / 2
TAGC = {"MED": (PINK, "MEDICINE"), "SURG": (CYAN, "SURGERY"), "OB": ((200, 140, 255), "OBSTETRICS (ON PHONE)"), "INTERN": ((80, 230, 220), "INTERN (DAY 3)"), "MUM": (GOLD, "PATIENT, 39 WEEKS"), "NARR": (GREEN, "DRXQUEST")}

# ---------- captions: script words timed by ASR ----------
CTAG = {"ob1": "OB", "a1": "NARR"}
CAPS = []
for k, (who_, _, _, text) in LINES.items():
    if k in ("n1", "q1"): continue
    who = T.SPK[k] or CTAG[k]
    words = text.replace("...", "… ").replace("-", " ").split(); a = ASR[k]; t0 = T.L[k]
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
            sz = 52 if sum(d.textlength(p, font=F(52)) for p, _ in parts) < 1000 else 40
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
        if not os.path.exists(fp):
            import glob
            alts = sorted(glob.glob(SK + "/frames/*.png"), key=lambda p: abs((int(p[-8:-4]) - 1) / 15 - t)); fp = alts[0]
        im = Image.open(fp).convert("RGB").resize((FW, FH), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.25, 0, 1)        # saturation
        a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1) ** 1.08                          # contrast
        _cache.clear(); _cache[f] = a * 255 * VIG
    return _cache[f]
PUNCH = [(c, 0.10) for c in T.CUTS] + [(T.KICK, 0.12), (T.RACE1, 0.16), (T.SCRATCH, 0.14), (T.CROWN, 0.16), (T.BABY, 0.12), (T.POINT, 0.14)]
def zoom_at(t):
    z = 1.0
    for c, a in PUNCH:
        if c <= t < c + 0.28: z = max(z, 1 + a * (1 - ease((t - c) / 0.28)))
    if T.Q0 <= t < T.Q1: z = max(z, 1 + 0.14 * ease(seg(t, T.Q0, T.Q1)))
    if t >= T.HOLDE: z = max(z, 1 + 0.06 * seg(t, T.HOLDE, T.END))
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

# ---------- game HUD ----------
def hud(d, t):
    ref = (t >= T.KICK) + (t >= 9.6) + (t >= T.RACE0)
    ob = "--" if t < 12.0 else ("10 MIN" if t < T.BABY else "TOO LATE")
    eta = "SOON" if t < T.CROWN else ("NOW!" if t < T.BABY else "ARRIVED")
    box(d, 40, 120, 560, 300, (16, 12, 28), GOLD, 5, shadow=False)
    txt(d, (64, 140), "★ NIGHT DUTY · 03:00", 22, GOLD, stroke=0)
    txt(d, (64, 185), f"REFERRALS  {ref:>2}", 22, PINK, stroke=0)
    txt(d, (64, 222), f"OBS ETA    {ob}", 22, (200, 140, 255), stroke=0)
    blink = eta == "NOW!" and int(t * 4) % 2
    txt(d, (64, 259), f"BABY ETA   {eta}", 22, (RED if eta == "NOW!" else GREEN if eta == "ARRIVED" else (200, 205, 220)) if not blink else WHITE, stroke=0)
    txt(d, (FW - 40, 250), "ILLUSTRATIVE · COMEDY · AI VOICES", 14, (170, 180, 210), anchor="ra", stroke=3)
def phonecard(d, t):
    t0, t1 = 9.55, T.L["ob1"] + T.DUR["ob1"] + 0.2
    if not (t0 <= t < t1): return
    p = eob(seg(t, t0, t0 + 0.2)); y0 = 330; x1 = 80 + 920 * p
    box(d, 80, y0, x1, y0 + 150, (24, 14, 40), (200, 140, 255), 6)
    if p > 0.9:
        ring = t < T.L["ob1"]
        d.ellipse((110, y0 + 35, 190, y0 + 115), fill=(GREEN if not ring or int(t * 6) % 2 else WHITE))
        txt(d, (150, y0 + 58), "OB", 24, (15, 10, 20), anchor="ma", stroke=0)
        txt(d, (220, y0 + 30), "CALLING OBSTETRICS..." if ring else "OBSTETRICS REG", 26, WHITE, stroke=0)
        if not ring:
            d.ellipse((222, y0 + 88, 246, y0 + 112), fill=RED if int(t * 3) % 2 else (120, 20, 20))
            txt(d, (262, y0 + 86), f"IN THEATRE · 00:{int(t - T.L['ob1']):02d}", 22, (255, 150, 150), stroke=0)
OPT = [("A", "PULL THE BABY OUT", T.OPT_T[0], RED), ("B", "RUSH TO LABOUR ROOM", T.OPT_T[1], CYAN), ("C", "SUPPORT HEAD + CALL HELP", T.OPT_T[2], GREEN)]
def quiz(img, t):
    lay = Image.new("RGBA", img.size, (8, 6, 16, int(150 * ease(seg(t, T.Q0, T.Q0 + 0.25))))); img.alpha_composite(lay); d = ImageDraw.Draw(img); d.fontmode = "1"
    p = eob(seg(t, T.Q0, T.Q0 + 0.2))
    d.text((FW / 2, 420), "WAIT.", font=F(max(1, int(96 * p))), fill=RED, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    if t > T.L["q1"] + 0.3:
        txt(d, (FW / 2, 530), "THE HEAD IS CROWNING.", 38, WHITE, anchor="ma", stroke=8)
        txt(d, (FW / 2, 600), "WHAT DO YOU DO?", 48, YEL, anchor="ma", stroke=8)
    for i, (l, s, t0, c) in enumerate(OPT):
        q = eob(seg(t, t0, t0 + 0.2))
        if q <= 0: continue
        y = 740 + i * 150; x1 = 90 + 900 * q
        box(d, 90, y, x1, y + 115, (16, 12, 28), c, 7)
        if q > 0.9:
            box(d, 110, y + 18, 190, y + 97, c, (0, 0, 0), 4, shadow=False)
            txt(d, (150, y + 35), l, 44, (15, 10, 20), anchor="ma", stroke=0)
            sz = 30 if d.textlength(s, font=F(30)) < 740 else 24
            txt(d, (220, y + 42), s, sz, WHITE, stroke=0)
    if t > OPT[2][2] + 0.4:
        txt(d, (FW / 2, 1220), "COMMENT A, B OR C", 34, WHITE, anchor="ma", stroke=7)
        txt(d, (FW / 2, 1270), "BEFORE THE ANSWER", 26, (200, 205, 220), anchor="ma", stroke=6)
    for i, c in enumerate(T.CD):
        if c <= t < c + 0.6:
            pp = eob(seg(t, c, c + 0.15))
            d.text((FW / 2, 1420), str(3 - i), font=F(max(1, int(150 * pp))), fill=RED, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    return d
def verdict(d, t):
    if not (T.L["a1"] <= t < T.L["a1"] + 2.6): return
    p = eob(seg(t, T.L["a1"], T.L["a1"] + 0.2))
    box(d, 80, 360, 80 + 920 * p, 640, (14, 30, 20), GREEN, 7)
    if p > 0.9:
        txt(d, (FW / 2, 385), "ANSWER: C", 44, GREEN, anchor="ma", stroke=0)
        txt(d, (130, 460), "X  A: NEVER PULL THE HEAD", 24, (255, 120, 120), stroke=0)
        txt(d, (130, 510), "X  B: DON'T MOVE HER MID-BIRTH", 24, (255, 120, 120), stroke=0)
        txt(d, (130, 560), ">  C: SUPPORT, GUIDE, CALL", 24, WHITE, stroke=0)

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
    if T.SCRATCH <= t < T.Q1:
        g = base.mean(-1, keepdims=True); base = g * 0.75 + base * 0.25; base[..., 2] *= 1.08
    elif t < T.SCRATCH and int(t * 2.4) % 2 == 0: base[..., 0] *= 1.06; base[..., 1] *= 0.96   # alarm wash
    if t >= T.L["n1"] - 0.2: base *= 0.35
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    if (T.KICK + 0.05 <= t < T.KICK + 0.75) or (T.RACE0 <= t < T.RACE1): speedlines(img, t, 0.85)
    stamp(img, t, T.KICK - 0.15, "REFER!", (255, 60, 90), 600, 760, -14, 80)
    stamp(img, t, 8.85, "NOT SURGICAL", (60, 200, 255), 560, 880, 10, 58)
    stamp(img, t, 12.2, "IN THEATRE", (200, 140, 255), 560, 820, -8, 62)
    stamp(img, t, T.CROWN, "HEAD CROWNING", (255, 60, 90), 540, 760, -10, 56)
    if T.BABY <= t < T.L["m3"]: sparkles(img, t, pj(t, "baby") if "baby" in PROJ["1"] else (FW / 2, 900), 200)
    d = ImageDraw.Draw(img); d.fontmode = "1"
    if t < 3.2:
        p = eob(seg(t, 0.0, 0.25))
        d.text((FW / 2, 420), "POV:", font=F(max(1, int(50 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 495), "A BABY IS COMING.", font=F(max(1, int(50 * p))), fill=YEL, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        if t > 0.9:
            q = eob(seg(t, 0.9, 1.1))
            d.text((FW / 2, 580), "THIS IS THE", font=F(max(1, int(46 * q))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
            d.text((FW / 2, 650), "MEDICINE WARD.", font=F(max(1, int(56 * q))), fill=PINK, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    phonecard(d, t)
    if T.RACE0 <= t < T.RACE1:
        txt(d, (FW / 2, 470), "LABOUR ROOM: 400 m", 36, YEL, anchor="ma", stroke=7)
        pop_text(d, t, T.RACE0 + 0.1, "GO GO GO!", WHITE, FW / 2, 600, 64, 1.0)
    pop_text(d, t, T.RACE1 - 0.05, "SCREEECH!", YEL, 560, 640, 70, 0.7)
    if 18.6 <= t < 19.4: pop_text(d, t, 18.7, "*RAISES HAND*", (200, 210, 230), FW / 2, 520, 34, 0.7)
    if T.SCRATCH <= t < T.CROWN: txt(d, (FW / 2, 470), ". . .", 70, WHITE, anchor="ma", stroke=8)
    verdict(d, t)
    if T.BABY <= t < T.L["m3"]:
        pop_text(d, t, T.BABY + 0.05, "WAAAH!", WHITE, FW / 2, 660, 80, 1.2)
        p = eob(seg(t, T.BABY + 0.6, T.BABY + 0.9))
        box(d, 80, 380, 80 + 920 * p, 520, (16, 40, 28), GREEN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 405), "SECRET BOSS DEFEATED", 30, GREEN, anchor="ma", stroke=0)
            txt(d, (FW / 2, 460), "BABY OUT · ALL SAFE", 36, WHITE, anchor="ma", stroke=0)
    if T.POINT <= t < T.L["n1"] - 0.2:
        txt(d, (FW / 2, 450), "WHOSE PATIENT", 52, WHITE, anchor="ma", stroke=8)
        txt(d, (FW / 2, 520), "IS SHE NOW?", 52, PINK, anchor="ma", stroke=8)
    if T.Q0 <= t < T.Q1: d = quiz(img, t)
    if t >= T.L["n1"] - 0.2:
        p = eob(seg(t, T.L["n1"] - 0.2, T.L["n1"] + 0.15))
        box(d, 60, 400, 1020, 400 + 560 * p, (16, 12, 28), CYAN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 428), "★ REAL TALK", 30, GOLD, anchor="ma", stroke=0)
            txt(d, (FW / 2, 492), "BABY CROWNING ON YOUR WARD?", 26, WHITE, anchor="ma", stroke=0)
            rows = [("DON'T PULL.", YEL, 46, 0.0), ("SUPPORT THE HEAD", WHITE, 32, 1.0), ("CALL OBS + NEONATAL", WHITE, 32, 1.8),
                    ("DRY, WARM, SKIN-TO-SKIN", GREEN, 30, 2.8), ("OXYTOCIN AFTER DELIVERY", CYAN, 30, 4.0)]
            y = 560
            for s, c, sz, off in rows:
                if t >= T.L["n1"] + off: txt(d, (FW / 2, y), s, sz, c, anchor="ma", stroke=0)
                y += sz + 34
            if t >= T.L["n1"] + 4.0: txt(d, (FW / 2, 905), "PER YOUR LOCAL PROTOCOL", 18, (190, 200, 220), anchor="ma", stroke=0)
        p2 = eob(seg(t, T.L["n1"] + 4.8, T.L["n1"] + 5.1))
        if p2 > 0:
            box(d, 90, 1020, 90 + 900 * p2, 1190, ORANGE, (20, 10, 5), 7)
            if p2 > 0.9:
                txt(d, (FW / 2, 1050), "SEND THIS TO", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1100), "WHOEVER IS ON", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1150), "MEDICINE NIGHTS", 28, YEL, anchor="ma", stroke=4)
        p3 = eob(seg(t, T.L["n1"] + 5.6, T.L["n1"] + 5.9))
        if p3 > 0:
            box(d, 190, 1240, 190 + 700 * p3, 1330, (20, 14, 30), GOLD, 6)
            if p3 > 0.9:
                pixel_icon(d, 220, 1260, BOOKMARK, {'y': GOLD}, 8)
                txt(d, (290, 1270), "SAVE FOR NIGHT DUTY", 26, WHITE, stroke=0)
    elif not (T.Q0 <= t < T.Q1):
        captions(d, t)
    hud(d, t)
    if t < T.L["n1"] - 0.2 and not (T.Q0 <= t < T.Q1): txt(d, (FW / 2, 1460), "@DRXQUEST", 22, (150, 160, 190), anchor="ma", stroke=3)
    img = img.convert("RGB")
    sh = 0
    for tt, a_ in ((T.KICK, 14), (T.RACE1, 18), (T.SCRATCH, 10), (T.CROWN, 14), (0.0, 8)):
        if tt <= t < tt + 0.25: sh = a_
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
