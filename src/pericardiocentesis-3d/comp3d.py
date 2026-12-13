# DrXQuest 3D reel compositor: Blender frames (720x1280 @24) -> bloom + upscale -> 1080x1920 @30 with game HUD overlays.
import sys, os, json, math, random, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PERI = "/tmp/claude-0/s/393412763646/scratchpad/peri"  # work dir of the pixel cut (assets, vo/words.json)
BL = "/tmp/claude-0/s/393412763646/scratchpad/blender"
sys.path.insert(0, PERI + "/src")
# reuse the pixel reel's UI helpers (fonts, HUD, captions, boxes, sprites): exec its source up to the frame() section
_src = open(PERI + "/src/render.py").read().split("# ---------- frame ----------")[0]
_argv = sys.argv; sys.argv = ["x", PERI, "/dev/null"]
exec(compile(_src, "render_helpers", "exec"), globals())
sys.argv = _argv
OUT = sys.argv[1]
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] else None

PROJ = json.load(open(BL + "/proj.json"))["frames"]
BFPS, NB = 24, len(PROJ)
def bframe(t): return min(NB, max(1, int(round(t * BFPS)) + 1))
def pj(t, k):
    p = PROJ[str(bframe(t))][k]; return p[0] * FW, p[1] * FH

# ---------- 3D plate: load, bloom, grade, upscale (cached per blender frame) ----------
_yy, _xx = np.mgrid[0:FH, 0:FW]
_r = np.sqrt(((_xx - FW / 2) / FW) ** 2 + ((_yy - FH * 0.47) / FH) ** 2)
VIG = np.clip(1.08 - 0.75 * _r ** 1.6, 0.55, 1.0)
# darker bands top/bottom so HUD + captions read
_band = np.ones(FH); _band[:460] = np.linspace(0.55, 1.0, 460); _band[1250:] = np.linspace(1.0, 0.5, FH - 1250)
VIG = (VIG * _band[:, None])[..., None].astype(np.float32)
_cache = {}
def plate(t):
    f = bframe(t)
    if f in _cache: return _cache[f]
    fp = f"{BL}/frames/{f:04d}.png"
    if not os.path.exists(fp):
        alts = sorted(glob.glob(BL + "/test/s_*.png"), key=lambda p: abs(float(p[-9:-4]) - t))
        fp = alts[0] if alts else None
    im = Image.open(fp).convert("RGB") if fp else Image.new("RGB", (720, 1280), (2, 3, 10))
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = a.max(-1, keepdims=True)
    hi = np.clip(lum - 0.55, 0, 1) / 0.45 * a
    hiI = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8)).resize((360, 640), Image.BILINEAR)
    b1 = np.asarray(hiI.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    b2 = np.asarray(hiI.filter(ImageFilter.GaussianBlur(22))).astype(np.float32) / 255
    bloom = np.asarray(Image.fromarray((np.clip(b1 * 0.4 + b2 * 0.55, 0, 1) * 255).astype(np.uint8)).resize((720, 1280), Image.BILINEAR)).astype(np.float32) / 255
    a = 1 - (1 - a) * (1 - bloom)  # screen blend
    up = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((FW, FH), Image.LANCZOS)
    u = np.asarray(up).astype(np.float32) * VIG
    _cache.clear(); _cache[f] = u
    return u

# ---------- overlay helpers ----------
def glow_line(img, p0, p1, col, w=6, dash=0, t=0, alpha=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0 = p0; x1, y1 = p1; L_ = math.hypot(x1 - x0, y1 - y0)
    if L_ < 1: return
    pts = []
    if dash:
        n = int(L_ / dash); off = (t * 120) % (2 * dash)
        for i in range(-1, n + 1, 2):
            a0 = clamp((i * dash + off) / L_); a1 = clamp(((i + 1) * dash + off) / L_)
            if a1 > a0: pts.append(((x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0), (x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1)))
    else: pts = [((x0, y0), (x1, y1))]
    for q0, q1 in pts: d.line([q0, q1], fill=col + (int(255 * alpha),), width=w)
    g = lay.filter(ImageFilter.GaussianBlur(w * 1.6))
    img.alpha_composite(g); img.alpha_composite(g); img.alpha_composite(lay)

def glow_dot(img, p, r, col, alpha=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x, y = p; d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * alpha),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r * 1.2))); img.alpha_composite(lay)

def ring(d, p, r, col, w=6):
    x, y = p; d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=w)

def tag(d, p, label, col, side=1, dy=-150, sz=26):
    """leader-line label pointing at p"""
    x, y = p; w = d.textlength(label, font=F(sz)) + 40
    bx = clamp(x + side * 60 - (w if side < 0 else 0), 30, FW - 30 - w); by = clamp(y + dy, 470, 1200)
    d.line([(x, y), (bx + (w if side < 0 else 0), by + 30)], fill=col, width=5)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col, outline=(0, 0, 0), width=3)
    box(d, bx, by, bx + w, by + 60, (14, 10, 24), col, 5, shadow=False)
    txt(d, (bx + 20, by + 17), label, sz, col, stroke=0)

def hero_layer(img, x, y, sc, t, cheer):
    a = np.zeros((AH, AW, 3), np.uint8); draw_hero(a, x, y, sc, t, cheer=cheer)
    m = a.any(-1)
    rgba = np.dstack([a, (m * 255).astype(np.uint8)])
    img.alpha_composite(Image.fromarray(rgba, "RGBA").resize((FW, FH), Image.NEAREST))

SHAKE = random.Random(3)
PART3 = [(random.Random(i).uniform(0, 6.283), random.Random(i + 99).uniform(250, 900), random.Random(i + 7).choice([PINK, WHITE, PINK_D, GOLD]), random.Random(i + 3).randint(8, 18)) for i in range(90)]
CUTS = [S2, S3, S4, S5, S6]

def frame(t):
    base = plate(t).copy()
    # cut punch: brief exposure lift at each shot change
    for c in CUTS:
        if c <= t < c + 0.15: base *= 1.0 + 0.6 * (1 - (t - c) / 0.15)
    # alarm pulse in the hook / twist
    if t < 2.6 and int(t * 2.6) % 2 == 0: base[..., 0] = base[..., 0] * 1.0 + 18; base[..., 1:] *= 0.92
    if S5 <= t < S6: base[..., 1] *= 0.62; base[..., 2] *= 0.7; base[..., 0] *= 1.05  # danger grade
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    hp = 0.28; bp = (78, 50); boss_txt = "BOSS #02"; flash = False
    post = []

    if t < S2:  # ===== hook =====
        hp = 0.42 - 0.18 * ease(t / 5); bp = (82 - int(6 * ease(t / 4)), 54 - int(4 * ease(t / 4))); flash = True
        bpt = tuple(h + (b - h) * 0.62 for h, b in zip(pj(t, "heart"), pj(t, "boss")))
        glow_dot(img, bpt, 14 + 6 * beat_env(t), PINK, 0.9)
        def o(d):
            rich(d, FW / 2, 300, [("POV: THE ", WHITE), ("FLUID", PINK)], 60)
            rich(d, FW / 2, 380, [("THOUGHT IT WON", WHITE)], 60)
            if t > 0.6:
                p = eob(seg(t, 0.6, 0.9))
                if p > 0.9: tag(d, bpt, "★ BOSS: FLUID", PINK, side=1, dy=-190)
            labels = [("BP", False, L['l2'] + 0.0), ("JVP", True, L['l2'] + 0.75), ("MUFFLED", None, L['l2'] + 1.45)]
            for (lab, up, ts), x in zip(labels, [60, 360, 660]):
                p = eob(seg(t, ts, ts + 0.35))
                if p <= 0: continue
                w = 260 if lab != "MUFFLED" else 360; y = 1320 + (1 - p) * 60
                box(d, x, y, x + w * p, y + 110, (20, 14, 30), PINK if lab != "MUFFLED" else CYAN, 6)
                if p > 0.9:
                    txt(d, (x + 26, y + 36), lab, 30 if lab != "MUFFLED" else 24, WHITE, stroke=0)
                    if up is not None: tri(d, x + w - 80, y + 30, 46, up, RED if not up else GOLD)
                    else: txt(d, (x + 26, y + 74), "HEART SOUNDS", 14, (180, 190, 210), stroke=0)
            ts = L['l2'] + 2.6
            if t > ts:
                p = eob(seg(t, ts, ts + 0.3))
                d.text((FW / 2, 1250), "TAMPONADE!", font=F(int(64 * p) or 1), fill=PINK, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        post.append(o)

    elif t < S3:  # ===== question =====
        hp = 0.24; bp = (74, 48); flash = True
        ent = pj(t, "entry"); xi = pj(t, "xi")
        if int(t * 4) % 2: glow_dot(img, ent, 12, YEL)
        def o(d):
            for lab, k in (("R", "Rsh"), ("L", "Lsh")):
                x, y = pj(t, k); txt(d, (x, y - 70), lab, 40, CYAN, anchor="mm", stroke=6)
            rich(d, FW / 2, 300, [("NEEDLE UNDER ", WHITE), ("XIPHOID", YEL)], 44)
            rich(d, FW / 2, 370, [("AIM WHERE?", WHITE)], 60)
            for i, k in enumerate("ABC"):
                p = eob(seg(t, S2 + 0.9 + i * 0.15, S2 + 1.3 + i * 0.15))
                if p <= 0: continue
                bx_, by_ = pj(t, k); by_ -= 50; r_ = 40 * p
                d.ellipse((bx_ - r_ - 6, by_ - r_ - 6, bx_ + r_ + 6, by_ + r_ + 6), fill=(0, 0, 0))
                d.ellipse((bx_ - r_, by_ - r_, bx_ + r_, by_ + r_), fill=YEL)
                if p > 0.8: txt(d, (bx_, by_ + 2), k, 36, (20, 10, 20), anchor="mm", stroke=0)
            for i, (k, s_) in enumerate([("A", "RIGHT SHOULDER"), ("B", "LEFT SHOULDER"), ("C", "STRAIGHT UP")]):
                p = eob(seg(t, S2 + 1.2 + i * 0.12, S2 + 1.5 + i * 0.12))
                if p <= 0: continue
                y = 1300 + i * 66; x0 = 90 + (1 - p) * -700
                box(d, x0, y, x0 + 680, y + 56, CREAM, (20, 18, 30), 5)
                txt(d, (x0 + 22, y + 15), f"{k}  {s_}", 28, (30, 20, 30), stroke=0)
            for i, c0 in enumerate(CD):
                if c0 <= t < c0 + 0.5:
                    p = eob(seg(t, c0, c0 + 0.18))
                    box(d, 820, 1290, 1000, 1470, WHITE if i < 2 else (255, 230, 230), RED if i == 2 else (20, 18, 30), 8)
                    d.text((910, 1382), str(3 - i), font=F(max(1, int(110 * p))), fill=RED if i == 2 else (20, 18, 30), anchor="mm")
            if t >= CD[0] - 0.1: txt(d, (FW / 2, 1510), "LOCK IT. COMMENT IT.", 34, ORANGE, anchor="ma", stroke=6)
        post.append(o)

    elif t < S4:  # ===== answer + slow-mo needle =====
        hp = 0.24; bp = (74, 48); flash = True
        ent = pj(t, "entry"); tip = pj(t, "tip"); lsh = pj(t, "Lsh")
        glow_line(img, ent, lsh, GREEN, 5, dash=26, t=t, alpha=0.8)
        if t >= NEEDLE0: glow_line(img, ent, tip, (235, 245, 255), 5, alpha=0.85); glow_dot(img, tip, 9, YEL)
        if POP <= t < POP + 0.35:
            e = (t - POP) / 0.35; lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            ring(dd, tip, 20 + 160 * e, (255, 120, 160, int(255 * (1 - e))), 10)
            img.alpha_composite(lay)
        def o(d):
            if lsh[1] > 520:
                ring(d, lsh, 46 + 6 * math.sin(t * 8), GREEN, 7)
                txt(d, (lsh[0], lsh[1] + 70), "L SHOULDER", 22, GREEN, anchor="ma", stroke=5)
            p = eob(seg(t, REVEAL, REVEAL + 0.3))
            box(d, 100, 285, 980, 285 + 150 * p, (16, 40, 28), GREEN, 7)
            if p > 0.9:
                d.line([(170, 335), (190, 355), (225, 312)], fill=GREEN, width=12)
                rich(d, FW / 2 + 40, 315, [("B ", GREEN), ("LEFT SHOULDER", WHITE)], 40, stroke=0)
                rich(d, FW / 2, 375, [("30–45° TO SKIN", YEL)], 34, stroke=0)
            if t > NEEDLE0 - 0.3 and int(t * 3) % 3 != 2:
                box(d, 40, 470, 380, 530, CREAM, (20, 18, 30), 4)
                d.polygon([(62, 485), (62, 515), (84, 500)], fill=RED)
                txt(d, (98, 487), "SLOW MOTION", 22, (30, 20, 30), stroke=0)
            if t > NEEDLE0:
                if t < POP: cream_box(d, FW / 2, 1310, "INSERT NEEDLE", "ASPIRATE AS YOU GO", pop=eob(seg(t, NEEDLE0, NEEDLE0 + 0.3)))
                else: cream_box(d, FW / 2, 1310, "FLASH OF FLUID", "YOU'RE IN THE SAC", pop=1.0, l1c=BLOOD)
        post.append(o)

    elif t < S5:  # ===== drain + boss defeated =====
        k = ease(seg(t, S4 + 0.3, BOOM + 0.2))
        hp = lerp(0.24, 1.0, k); bp = (int(lerp(74, 112, k)), int(lerp(48, 70, k)))
        if t > BOOM: boss_txt = "DEFEATED"
        bpt = tuple(h + (b - h) * 0.62 for h, b in zip(pj(t, "heart"), pj(t, "boss")))
        if t < BOOM: glow_dot(img, bpt, 12, PINK, 0.8)
        if t >= BOOM:
            e = t - BOOM; lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            if e < 1.0:
                for ang, sp, c, s in PART3:
                    r_ = sp * e; x = bpt[0] + math.cos(ang) * r_; y = bpt[1] + math.sin(ang) * r_ + 900 * e * e
                    dd.rectangle((x, y, x + s, y + s), fill=c + (255,))
                ring(dd, bpt, 30 + 500 * e, (255, 255, 255, int(200 * max(0, 1 - e * 2))), 14)
            img.alpha_composite(lay)
        def o(d):
            rich(d, FW / 2, 300, [("SMALL TAP.", WHITE)], 56)
            rich(d, FW / 2, 380, [("BIG SAVE.", GREEN)], 56)
            if t < BOOM and t > S4 + 0.4: tag(d, bpt, "FLUID ↓", PINK, side=1, dy=-160)
            if t > BOOM:
                p = eob(seg(t, BOOM, BOOM + 0.3))
                d.text((FW / 2, 1250), "+BP  +STROKE VOL", font=F(max(1, int(40 * p))), fill=GREEN, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
            cream_box(d, FW / 2, 1310, "DRAIN THE FLUID", "HEART CAN FILL AGAIN", pop=eob(seg(t, S4, S4 + 0.3)))
        post.append(o)

    elif t < S6:  # ===== plot twist =====
        hp = 1.0; bp = (112, 70); boss_txt = "DEFEATED"
        ao = pj(t, "aorta")
        def o(d):
            if int(t * 4) % 2 == 0 and t < S5 + 1.0:
                for w_ in range(0, 14, 2): d.rectangle((w_, w_, FW - 1 - w_, FH - 1 - w_), outline=GOLD)
            p = eob(seg(t, S5, S5 + 0.3))
            pixel_icon(d, 120, 292, WARN, {'y': GOLD, 'k': (20, 10, 10)}, max(1, int(10 * p)))
            rich(d, FW / 2 + 50, 300, [("PLOT TWIST", GOLD)], 50)
            p2 = eob(seg(t, L['l6'] + 0.1, L['l6'] + 0.4))
            if p2 > 0.9:
                rich(d, FW / 2, 390, [("AORTIC ", WHITE), ("DISSECTION?", RED)], 44)
                ring(d, ao, 70 + 10 * math.sin(t * 10), RED, 8)
                tag(d, ao, "AORTA", RED, side=1, dy=-40)
            k1 = eob(seg(t, L['l6'] + 1.15, L['l6'] + 1.4))
            if k1 > 0:
                box(d, 140, 1130, 140 + 800 * k1, 1230, (30, 10, 20), RED, 7)
                if k1 > 0.9:
                    txt(d, (190, 1160), "NO NEEDLE", 40, RED, stroke=0)
                    if t > L['l6'] + 1.9: txt(d, (590, 1160), "→ SURGEON", 40, GREEN, stroke=0)
            cream_box(d, FW / 2, 1310, "SURGICAL TAMPONADE", "DISSECTION · FREE-WALL RUPTURE", sz1=30, sz2=20, pop=eob(seg(t, S5 + 0.5, S5 + 0.8)))
        post.append(o)

    else:  # ===== CTA =====
        hp = 1.0; bp = (112, 70); boss_txt = "DEFEATED"
        hero_layer(img, 6, 170, 2, t, True)
        def o(d):
            rich(d, FW / 2, 300, [("BOSS #02", PINK)], 54)
            rich(d, FW / 2, 380, [("DEFEATED", GREEN)], 54)
            p = eob(seg(t, S6, S6 + 0.3))
            box(d, 110, 1300, 970, 1300 + 140 * p, (20, 14, 30), GOLD, 7)
            if p > 0.9:
                pixel_icon(d, 150, 1332, BOOKMARK, {'y': GOLD}, 13)
                txt(d, (250, 1330), "SAVE THIS", 44, WHITE, stroke=0)
                txt(d, (250, 1388), "BEFORE NIGHT DUTY", 26, (200, 205, 220), stroke=0)
            p2 = eob(seg(t, S6 + 0.6, S6 + 0.9))
            if p2 > 0:
                box(d, 110, 1470, 110 + 860 * p2, 1560, ORANGE, (20, 10, 5), 6)
                if p2 > 0.9: txt(d, (FW / 2, 1500), "SEND TO YOUR DUTY PARTNER", 26, WHITE, anchor="ma", stroke=4)
            txt(d, (FW / 2, 1640), "3D: BODYPARTS3D © 2008 LSDB · CC BY-SA 2.1 JP", 12, (120, 130, 170), anchor="ma", stroke=2)
        post.append(o)

    d = ImageDraw.Draw(img); d.fontmode = "1"
    hud(d, t, hp, bp, boss_txt, flash)
    for f in post: f(d)
    if t < S2 or (S3 <= t < S5): draw_caption(d, t, 1490)
    if not (t >= S6): txt(d, (FW / 2, 1580), "@DRXQUEST", 20, (120, 130, 170), anchor="ma", stroke=3)
    else: txt(d, (FW / 2, 1595), "@DRXQUEST", 20, (120, 130, 170), anchor="ma", stroke=3)
    img = img.convert("RGB")
    sh = 0
    if BOOM <= t < BOOM + 0.3: sh = 18
    if POP <= t < POP + 0.15: sh = 10
    if t < 0.4: sh = 8
    if sh:
        ox, oy = SHAKE.randint(-sh, sh), SHAKE.randint(-sh, sh)
        img = Image.fromarray(np.roll(np.roll(np.asarray(img), oy, 0), ox, 1))
    if BOOM <= t < BOOM + 0.08: img = Image.blend(img, Image.new("RGB", img.size, WHITE), 0.6)
    return img

if PREVIEW:
    for t in PREVIEW: frame(t).resize((540, 960), Image.LANCZOS).save(f"{BL}/prev_{t:05.2f}.png")
    sys.exit()
N = int(END * FPS)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N):
    p.stdin.write(frame(i / FPS).tobytes())
    if i % 90 == 0: print("frame", i, "/", N, flush=True)
p.stdin.close(); p.wait(); print("done", OUT)
