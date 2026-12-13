# DrXQuest reel: Pericardiocentesis "POV: the fluid thought it won"
# Pixel art drawn on a 180x320 grid, upscaled x6 to 1080x1920; text drawn at full res.
import sys, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl
from tl import *

W_ = sys.argv[1]            # work dir
OUT = sys.argv[2]           # output video (no audio)
PREVIEW = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else None
AW, AH, S = 180, 320, 6
FW, FH = AW * S, AH * S
FONT = f"{W_}/assets/PressStart2P.ttf"
_fc = {}
def F(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]
WORDS = json.load(open(f"{W_}/vo/words.json"))

# ---------- palette ----------
NAVY0 = np.array([8, 11, 28]); NAVY1 = np.array([30, 40, 86])
CYAN = (79, 216, 235); CYAN_D = (34, 110, 140); PINK = (255, 61, 139); PINK_D = (170, 30, 90)
CREAM = (246, 236, 215); RED = (224, 64, 52); GOLD = (255, 200, 60); WHITE = (255, 255, 255)
GREEN = (80, 230, 120); YEL = (255, 216, 77); ORANGE = (232, 106, 40); BLOOD = (120, 14, 40); BLOOD_L = (170, 30, 60)
SKIN = (141, 90, 59); TEAL = (20, 150, 150)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eob(x):  # ease out back
    x = clamp(x); c = 1.70158
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def seg(t, a, b): return clamp((t - a) / (b - a))

# ---------- background (cached) ----------
yy, xx = np.mgrid[0:AH, 0:AW]
_r = np.sqrt(((xx - AW / 2) / AW) ** 2 + ((yy - AH * 0.45) / AH) ** 2)
_bgk = clamp_arr = np.clip(1 - _r * 1.9, 0, 1)[..., None]
BG = (NAVY0 + (NAVY1 - NAVY0) * _bgk).astype(np.uint8)
# 4x4 bayer dither banding for pixel look
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
rng = random.Random(7)
SPECKS = [(rng.uniform(0, AW), rng.uniform(0, AH), rng.uniform(2, 7), rng.choice([0, 1])) for _ in range(70)]

def bg(t):
    a = BG.copy()
    for x, y, sp, c in SPECKS:
        py = int((y - t * sp) % AH); px = int((x + math.sin(t * 0.7 + y) * 2) % AW)
        a[py, px] = (60, 70, 120) if c else (90, 40, 80)
    return a

# ---------- shapes ----------
def heart_mask(cx, cy, r, rot=-0.18):
    x = (xx - cx) / r; y = -(yy - cy) / r
    c, s = math.cos(rot), math.sin(rot)
    x, y = x * c - y * s, x * s + y * c
    y = y + 0.15
    return (x * x + y * y - 1) ** 3 - x * x * y ** 3 <= 0

def edge(m):
    e = np.zeros_like(m)
    e[1:-1, 1:-1] = m[1:-1, 1:-1] & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
    return e

def draw_heart_scene(a, t, cx, cy, r, fluid, boss, beat, glow_ok=False, xray=False, drain=0.0):
    """pericardial sac with fluid + beating heart"""
    hr = r * (1 + 0.07 * beat)
    sac = heart_mask(cx, cy, r + fluid + 2.5, rot=-0.18)
    hm = heart_mask(cx, cy, hr)
    fl = sac & ~hm
    # fluid: wine with moving dither
    n = ((xx * 3 + yy * 5 + int(t * 20)) % 7) / 7.0
    flc = np.where((n > 0.55)[..., None], np.array(BLOOD_L), np.array(BLOOD))
    a[fl] = flc[fl]
    # heart body with shading
    sh = ((xx - cx) + (yy - cy)) / (hr + 1e-6)
    base = np.array(GREEN if glow_ok else (225, 50, 80)) if not xray else np.array((235, 70, 100))
    dark = (base * 0.62).astype(int); lite = np.minimum(base + 60, 255)
    th = BAY[yy % 4, xx % 4]
    col = np.where((sh > 0.55 + th * 0.4)[..., None], dark, base)
    col = np.where((sh < -0.75 - th * 0.3)[..., None], lite, col)
    if glow_ok:
        col = np.where(True, np.array((225, 50, 80)), col)
        col = np.where((sh > 0.55 + th * 0.4)[..., None], (np.array((225, 50, 80)) * 0.62).astype(int), col)
        col = np.where((sh < -0.75 - th * 0.3)[..., None], np.array((255, 130, 150)), col)
    a[hm] = col[hm]
    # vessels on top
    vx, vy = int(cx - r * 0.15), int(cy - r * 0.95)
    for i, (dx, w, c) in enumerate([(-int(r * 0.32), max(3, int(r * 0.22)), (200, 40, 70)), (int(r * 0.12), max(3, int(r * 0.25)), (80, 110, 220))]):
        x0 = vx + dx; y1 = vy + int(r * 0.25)
        a[max(0, vy - int(r * 0.35)):y1, max(0, x0):x0 + w] = c
    a[edge(hm)] = (90, 10, 30)
    se = edge(sac)
    a[se] = (255, 190, 205) if fluid > 3 else (240, 170, 190)
    # boss face on the fluid
    if boss > 0.02:
        bx, by = cx + (r + fluid) * 0.72, cy - (r + fluid) * 0.62
        br = (5 + fluid * 0.95) * boss
        bm = ((xx - bx) ** 2 + ((yy - by) * 1.1) ** 2) <= br ** 2
        wob = (np.sin(xx * 0.9 + t * 9) > 0.6) & edge(bm)
        a[bm] = PINK; a[edge(bm)] = PINK_D; a[wob] = PINK
        if br > 5:
            ey = int(by - br * 0.25); es = max(2, int(br * 0.28))
            for sx in (-1, 1):
                ex = int(bx + sx * br * 0.38)
                a[ey:ey + es, ex - es // 2:ex - es // 2 + es] = WHITE
                a[ey + es // 3:ey + es, ex - es // 2 + (es // 3 if sx < 0 else 0):ex - es // 2 + (es // 3 if sx < 0 else 0) + max(1, es * 2 // 3)] = (40, 0, 20)
                # angry brow
                for k in range(es + 1):
                    yb = ey - 2 + (k * sx * -1 + es) // 3 - es // 3
                    a[max(0, yb), ex - es // 2 + k] = (60, 0, 30)
            my = int(by + br * 0.3); mw = int(br * 0.9)
            a[my:my + max(2, int(br * 0.25)), int(bx - mw / 2):int(bx + mw / 2)] = (60, 0, 30)
            for k in range(int(bx - mw / 2) + 1, int(bx + mw / 2), 3):
                a[my, k] = WHITE
    return sac

HERO = [
    "...hhhhhh...",
    "..hhhhhhhh..",
    "..hssssssh..",
    "..vvvvvvvv..",
    "..svvssvvs..",
    "..ssssssss..",
    "...ssmmss...",
    "....ssss....",
    ".wwwtggtwww.",
    "wwwwtgytwwww",
    "wwwwttttwwww",
    "ww.wttttw.ww",
    "ss.wttttw.ss",
    "...wttttw...",
    "...wwwwww...",
    "...tt..tt...",
    "...tt..tt...",
    "...tt..tt...",
    "..kkk..kkk..",
]
HC = {'h': (20, 16, 18), 's': SKIN, 'v': CYAN, 'm': (60, 20, 20), 'w': (235, 240, 245), 't': TEAL, 'g': GOLD, 'y': (255, 240, 120), 'k': (15, 15, 20)}
def draw_hero(a, x, y, sc=2, t=0, cheer=False):
    bob = int((math.sin(t * 6) > 0)) if not cheer else int(abs(math.sin(t * 9)) * 3)
    for j, row in enumerate(HERO):
        for i, ch in enumerate(row):
            if ch == '.': continue
            c = HC[ch]
            if ch == 'v' and int(t * 3) % 4 == 0 and i in (3, 4): c = WHITE  # visor glint
            y0 = y + j * sc - bob; x0 = x + i * sc
            if 0 <= y0 < AH - sc and 0 <= x0 < AW - sc: a[y0:y0 + sc, x0:x0 + sc] = c
    if cheer:  # raised arm
        for k in range(5):
            yy0 = y + 9 * sc - k * sc - bob; xx0 = x + 12 * sc + k
            a[yy0:yy0 + sc, xx0:xx0 + sc] = (235, 240, 245)
        a[y + 4 * sc - bob:y + 6 * sc - bob, x + 12 * sc + 4:x + 14 * sc + 4] = SKIN

def line(a, x0, y0, x1, y1, c, w=1, dash=0, t=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n):
        if dash and ((i + int(t * 20)) // dash) % 2: continue
        u = i / max(1, n - 1); x = int(round(x0 + (x1 - x0) * u)); y = int(round(y0 + (y1 - y0) * u))
        a[max(0, y - w // 2):y + (w + 1) // 2, max(0, x - w // 2):x + (w + 1) // 2] = c

def disc(a, x, y, r, c):
    m = (xx - x) ** 2 + (yy - y) ** 2 <= r * r; a[m] = c; return m

# ---------- torso (hologram) ----------
TOR = dict(nx0=80, nx1=100, ny=72, sy=84, Rsh=(30, 90), Lsh=(150, 90), wy=206, st_y0=90, xi=(90, 156), heart=(97, 128, 15), entry=(96, 166))
def torso_mask():
    m = np.zeros((AH, AW), bool)
    m[TOR['ny']:TOR['sy'] + 2, TOR['nx0']:TOR['nx1']] = True
    # shoulders: rounded
    for x in range(22, 159):
        top = TOR['sy'] + int(10 * (abs(x - 90) / 68) ** 3)
        m[top:TOR['wy'], x] = True
    # taper waist
    for y in range(110, TOR['wy']):
        k = (y - 110) / (TOR['wy'] - 110)
        cut = int(12 * k)
        m[y, :22 + cut] = False; m[y, 159 - cut:] = False
    # arms gap
    return m
TM = torso_mask()
def draw_torso(a, t, alpha=1.0):
    inner = TM & ~edge(TM)
    a[inner] = (a[inner] * 0.45 + np.array((10, 40, 70)) * 0.55).astype(np.uint8)
    # scanline
    sl = int((t * 60) % (TOR['wy'] - 70)) + 70
    band = TM & (abs(yy - sl) < 2)
    a[band] = (40, 120, 150)
    a[edge(TM)] = CYAN
    # ribs: curved arcs
    for k in range(6):
        y0 = 96 + k * 11
        for sx in (-1, 1):
            pts = []
            for i in range(0, 56):
                x = 90 + sx * (6 + i)
                y = y0 + int(0.006 * i * i) + i // 6
                if TM[min(AH - 1, y), x] and not edge(TM)[min(AH - 1, y), x]: a[y, x] = CYAN_D
    # sternum + xiphoid
    a[TOR['st_y0']:TOR['xi'][1] - 6, 87:94] = (120, 200, 215)
    a[TOR['st_y0']:TOR['xi'][1] - 6, 87] = CYAN; a[TOR['st_y0']:TOR['xi'][1] - 6, 93] = CYAN
    for k in range(7):
        a[TOR['xi'][1] - 6 + k, 88 + k // 2:93 - k // 2] = (120, 200, 215)
    # costal margins
    line(a, 92, 152, 140, 190, CYAN_D, 2); line(a, 88, 152, 40, 190, CYAN_D, 2)
    # shoulder joints
    disc(a, *TOR['Rsh'], 5, CYAN_D); disc(a, *TOR['Lsh'], 5, CYAN_D)

# ---------- syringe + needle ----------
def draw_needle(a, ex, ey, ux, uy, depth, back, plunger, fill, fillc=BLOOD_L):
    # needle tip goes from entry along u by depth; syringe behind entry
    tipx, tipy = ex + ux * depth, ey + uy * depth
    tx, ty = ex - ux * back, ey - uy * back  # hub
    line(a, tx, ty, tipx, tipy, (215, 225, 235), 2)
    a[int(round(tipy)), int(round(tipx))] = WHITE
    # barrel: from hub backwards 34px, width 7
    L = 34; px, py = -uy, ux
    for i in range(L + 1):
        cx_, cy_ = tx - ux * i, ty - uy * i
        for j in range(-4, 5):
            x = int(round(cx_ + px * j)); y = int(round(cy_ + py * j))
            if not (0 <= x < AW and 0 <= y < AH): continue
            if abs(j) == 4 or i == 0 or i == L: a[y, x] = (200, 215, 230)
            elif i < L * fill: a[y, x] = fillc
            elif i < L * plunger + 1: a[y, x] = (40, 60, 90)
            else: a[y, x] = (25, 30, 50)
        if i % 6 == 0 and 0 < i < L:
            x = int(round(cx_ + px * 3)); y = int(round(cy_ + py * 3))
            if 0 <= x < AW and 0 <= y < AH: a[y, x] = (120, 130, 150)
    # plunger rod + thumb
    pl = L * plunger
    for i in range(int(pl), L + 10):
        x = int(round(tx - ux * i)); y = int(round(ty - uy * i))
        if 0 <= x < AW and 0 <= y < AH: a[y, x] = (230, 230, 240)
    for j in range(-4, 5):
        x = int(round(tx - ux * (L + 10) + px * j)); y = int(round(ty - uy * (L + 10) + py * j))
        if 0 <= x < AW and 0 <= y < AH: a[y, x] = (230, 230, 240)
    return tipx, tipy

# ---------- particles ----------
PART = [(random.Random(i).uniform(0, 6.283), random.Random(i + 99).uniform(14, 60), random.Random(i + 7).choice([PINK, WHITE, PINK_D, GOLD])) for i in range(80)]

# ---------- text helpers (full res) ----------
def txt(d, xy, s, sz, fill=WHITE, anchor="la", stroke=6, sfill=(0, 0, 0)):
    d.text(xy, s, font=F(sz), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def rich(d, cx, y, parts, sz, stroke=6):
    """parts: [(text,color)] centered at cx"""
    wtot = sum(d.textlength(p, font=F(sz)) for p, _ in parts)
    x = cx - wtot / 2
    for p, c in parts:
        d.text((x, y), p, font=F(sz), fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0)); x += d.textlength(p, font=F(sz))

def box(d, x0, y0, x1, y1, fill, border=(0, 0, 0), bw=6, shadow=True):
    if x1 - x0 < 2 * bw + 2 or y1 - y0 < 2 * bw + 2: return
    if shadow: d.rectangle((x0 + 10, y0 + 10, x1 + 10, y1 + 10), fill=(0, 0, 0))
    d.rectangle((x0, y0, x1, y1), fill=border); d.rectangle((x0 + bw, y0 + bw, x1 - bw, y1 - bw), fill=fill)

def cream_box(d, cx, y, l1, l2, sz1=34, sz2=26, pop=1.0, l1c=(30, 20, 30)):
    w = max(d.textlength(l1, font=F(sz1)), d.textlength(l2, font=F(sz2))) + 70
    h = 140
    w *= pop; h *= pop
    x0, y0 = cx - w / 2, y
    box(d, x0, y0, x0 + w, y0 + h, CREAM, (20, 18, 30), 6)
    if pop > 0.9:
        d.text((x0 + 35, y0 + 28), l1, font=F(sz1), fill=l1c)
        d.rectangle((x0 + 35, y0 + 74, x0 + w - 35, y0 + 79), fill=RED)
        d.text((x0 + 35, y0 + 94), l2, font=F(sz2), fill=(60, 50, 60))

def tri(d, x, y, s, up, c):
    if up: d.polygon([(x, y + s), (x + s, y + s), (x + s / 2, y)], fill=c, outline=(0, 0, 0))
    else: d.polygon([(x, y), (x + s, y), (x + s / 2, y + s)], fill=c, outline=(0, 0, 0))

def pixel_icon(d, x, y, rows, pal, ps=6):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in pal: d.rectangle((x + i * ps, y + j * ps, x + i * ps + ps - 1, y + j * ps + ps - 1), fill=pal[ch])
HEART_ICON = [".rr.rr.", "rwrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]
BOOKMARK = ["yyyyy", "yyyyy", "yyyyy", "yyyyy", "yy.yy", "y...y"]
WARN = ["....k....", "...kyk...", "...yky...", "..yykyy..", "..yykyy..", ".yyyyyyy.", ".yyykyyy.", "yyyyyyyyy"]

# ---------- captions ----------
def chunks(words):
    out = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ",.?!":
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CAP = []
for k, t0 in L.items():
    for ch in chunks(WORDS[k]):
        CAP.append([(w.upper().replace("XIPHOID", "XIPHOID"), t0 + s, t0 + e) for w, s, e in ch])
for i, ch in enumerate(CAP):  # extend chunk end to next start (no flicker)
    nxt = CAP[i + 1][0][1] if i + 1 < len(CAP) else END
    ch[-1] = (ch[-1][0], ch[-1][1], min(nxt, ch[-1][2] + 0.6))
def draw_caption(d, t, y=1440):
    for ch in CAP:
        if ch[0][1] - 0.04 <= t < ch[-1][2]:
            sz = 46
            parts = []
            for i, (w, s, e) in enumerate(ch):
                c = YEL if s - 0.04 <= t < (ch[i + 1][1] if i + 1 < len(ch) else ch[-1][2]) else WHITE
                parts.append((w + (" " if i < len(ch) - 1 else ""), c))
            wtot = sum(d.textlength(p, font=F(sz)) for p, _ in parts)
            if wtot > 1000: sz = 38
            rich(d, FW / 2, y, parts, sz, stroke=7)
            return

# ---------- HUD ----------
def hud(d, t, hp, bp, boss_txt="BOSS #02", flash=False):
    pixel_icon(d, 50, 140, HEART_ICON, {'r': (235, 60, 90), 'w': WHITE}, 7)
    txt(d, (110, 138), "HEART HP", 24, CYAN, stroke=4)
    # bar
    x0, y0, w, h = 110, 174, 430, 30
    d.rectangle((x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6), fill=(0, 0, 0))
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=(25, 35, 60))
    segs = 16; fillw = int(segs * clamp(hp) + 0.5)
    hc = RED if hp < 0.35 else (GOLD if hp < 0.7 else CYAN)
    if hp < 0.35 and int(t * 6) % 2: hc = (255, 120, 120)
    for i in range(fillw):
        sx = x0 + 4 + i * (w - 4) / segs
        d.rectangle((sx, y0 + 4, sx + (w - 4) / segs - 5, y0 + h - 4), fill=hc)
    txt(d, (x0 + w + 20, 178), f"{int(hp*100):d}", 22, WHITE, stroke=4)
    # boss box
    bx0, by0 = 700, 132
    box(d, bx0, by0, 1030, by0 + 100, (20, 14, 30), GOLD, 5, shadow=False)
    txt(d, (bx0 + 24, by0 + 20), "★ " + boss_txt, 24, PINK if "DEF" not in boss_txt else GREEN, stroke=0)
    bc = RED if bp[0] < 90 else GREEN
    if bp[0] < 90 and flash and int(t * 5) % 2: bc = (255, 160, 160)
    txt(d, (bx0 + 24, by0 + 60), f"BP {bp[0]}/{bp[1]}", 24, bc, stroke=0)
    txt(d, (FW - 40, 250), "ILLUSTRATIVE · AI VOICE", 16, (150, 160, 190), anchor="ra", stroke=3)

# ---------- frame ----------
SHAKE = random.Random(3)
def frame(t):
    a = bg(t)
    beat = beat_env(t)
    pre = []   # text ops after upscale: list of callables(d)
    hp = 0.28; bp = (78, 50); boss_txt = "BOSS #02"; flash = False

    # ===== S1: tamponade hook (0 - 6.6) =====
    if t < S2:
        fl = 10 + 6 * ease(t / 3.0)
        hr = 29 - 5 * ease(t / 3.0)
        draw_heart_scene(a, t, 98, 145, hr, fl, 1.0, beat)
        draw_hero(a, 6, 168, 2, t)
        hp = 0.42 - 0.18 * ease(t / 5); bp = (82 - int(6 * ease(t / 4)), 54 - int(4 * ease(t / 4))); flash = True
        # alarm vignette
        if int(t * 2.6) % 2 == 0 and t < 2.6:
            a[:3, :] = RED; a[-3:, :] = RED; a[:, :2] = RED; a[:, -2:] = RED
        def tx1(d):
            rich(d, FW / 2, 300, [("POV: THE ", WHITE), ("FLUID", PINK)], 60)
            rich(d, FW / 2, 380, [("THOUGHT IT WON", WHITE)], 60)
            # Beck's triad badges
            labels = [("BP", False, L['l2'] + 0.0), ("JVP", True, L['l2'] + 0.75), ("MUFFLED", None, L['l2'] + 1.45)]
            xs = [60, 360, 660]
            for (lab, up, ts), x in zip(labels, xs):
                p = eob(seg(t, ts, ts + 0.35))
                if p <= 0: continue
                w = 260 if lab != "MUFFLED" else 360
                y = 1320 + (1 - p) * 60
                box(d, x, y, x + w * p, y + 110, (20, 14, 30), PINK if lab != "MUFFLED" else CYAN, 6)
                if p > 0.9:
                    txt(d, (x + 26, y + 36), lab, 30 if lab != "MUFFLED" else 24, WHITE, stroke=0)
                    if up is not None: tri(d, x + w - 80, y + 30, 46, up, RED if not up else GOLD)
                    else: txt(d, (x + 26, y + 74), "HEART SOUNDS", 14, (180, 190, 210), stroke=0)
            ts = L['l2'] + 2.6
            if t > ts:
                p = eob(seg(t, ts, ts + 0.3))
                sz = int(64 * p) or 1
                d.text((FW / 2, 1250), "TAMPONADE!", font=F(sz), fill=PINK, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        pre.append(tx1)

    # ===== S2+S3: torso question + slow-mo needle (6.6 - 14.4) =====
    elif t < S4:
        draw_torso(a, t)
        hx, hy, hr = TOR['heart']
        draw_heart_scene(a, t, hx, hy, hr, 5, 0.0, beat, xray=True)
        ex, ey = TOR['entry']
        tgt = {"A": TOR['Rsh'], "B": TOR['Lsh'], "C": (90, 76)}
        rev = t >= REVEAL
        for k, (tx_, ty_) in tgt.items():
            dx, dy = tx_ - ex, ty_ - ey; n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
            if not rev:
                L_ = 22 + 58 * ease(seg(t, S2 + 0.3 + "ABC".index(k) * 0.15, S2 + 0.9 + "ABC".index(k) * 0.15))
                line(a, ex, ey, ex + ux * L_, ey + uy * L_, YEL, 2, dash=3, t=t)
            elif k == "B":
                line(a, ex, ey, tx_, ty_, GREEN, 1, dash=3, t=t)
        # entry marker
        if int(t * 4) % 2 or rev: disc(a, ex, ey, 2, YEL)
        # reticle on L shoulder after reveal
        if rev:
            lx, ly = TOR['Lsh']; rr = 7 + int(2 * math.sin(t * 8))
            for k in range(-rr, rr + 1):
                for (px_, py_) in [(lx + k, ly - rr), (lx + k, ly + rr), (lx - rr, ly + k), (lx + rr, ly + k)]:
                    if abs(k) > rr - 3 and 0 <= px_ < AW and 0 <= py_ < AH: a[py_, px_] = GREEN
        # needle
        dx, dy = TOR['Lsh'][0] - ex, TOR['Lsh'][1] - ey; n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
        if t >= REVEAL:
            depth = 26 * ease(seg(t, NEEDLE0, NEEDLE1)) ** 1.2
            plunger = 0.0 + 0.25 * ease(seg(t, NEEDLE0, NEEDLE1))
            fill = 0.05 + 0.22 * ease(seg(t, POP, S4))
            draw_needle(a, ex, ey, ux, uy, depth, 6, plunger + 0.25 * ease(seg(t, POP, S4)), fill)
            if POP <= t < POP + 0.25:  # pop flash
                tx_, ty_ = ex + ux * depth, ey + uy * depth
                for ang in range(0, 360, 45):
                    r_ = 3 + (t - POP) * 30
                    px_ = int(tx_ + math.cos(math.radians(ang)) * r_); py_ = int(ty_ + math.sin(math.radians(ang)) * r_)
                    if 0 <= px_ < AW and 0 <= py_ < AH: a[py_, px_] = WHITE
        hp = 0.24; bp = (74, 48); flash = True

        def tx2(d):
            # labels R / L for shoulders (patient's sides)
            for lab, (sx_, sy_) in (("R", TOR['Rsh']), ("L", TOR['Lsh'])):
                txt(d, (sx_ * S, sy_ * S - 120), lab, 40, CYAN if lab == "R" or not rev else GREEN, anchor="mm", stroke=6)
            if not rev:
                rich(d, FW / 2, 300, [("NEEDLE UNDER ", WHITE), ("XIPHOID", YEL)], 44)
                rich(d, FW / 2, 370, [("AIM WHERE?", WHITE)], 60)
                # option bubbles at arrow tips
                for k, (tx_, ty_) in tgt.items():
                    dx, dy = tx_ - ex, ty_ - ey; nn = math.hypot(dx, dy)
                    p = eob(seg(t, S2 + 0.6 + "ABC".index(k) * 0.15, S2 + 1.0 + "ABC".index(k) * 0.15))
                    if p <= 0: continue
                    bx_, by_ = (ex + dx / nn * 86) * S, (ey + dy / nn * 86) * S
                    r_ = 44 * p
                    d.ellipse((bx_ - r_ - 6, by_ - r_ - 6, bx_ + r_ + 6, by_ + r_ + 6), fill=(0, 0, 0))
                    d.ellipse((bx_ - r_, by_ - r_, bx_ + r_, by_ + r_), fill=YEL)
                    if p > 0.8: txt(d, (bx_, by_ + 2), k, 40, (20, 10, 20), anchor="mm", stroke=0)
                opts = [("A", "RIGHT SHOULDER"), ("B", "LEFT SHOULDER"), ("C", "STRAIGHT UP")]
                for i, (k, s_) in enumerate(opts):
                    p = eob(seg(t, S2 + 1.2 + i * 0.12, S2 + 1.5 + i * 0.12))
                    if p <= 0: continue
                    y = 1300 + i * 66
                    x0 = 90 + (1 - p) * -700
                    box(d, x0, y, x0 + 680, y + 56, CREAM, (20, 18, 30), 5)
                    txt(d, (x0 + 22, y + 15), f"{k}  {s_}", 28, (30, 20, 30), stroke=0)
                # countdown
                for i, c0 in enumerate(CD):
                    if c0 <= t < c0 + 0.5:
                        p = eob(seg(t, c0, c0 + 0.18))
                        s_ = int(150 * p) + 1
                        box(d, 820, 1290, 1000, 1470, WHITE if i < 2 else (255, 230, 230), RED if i == 2 else (20, 18, 30), 8)
                        d.text((910, 1382), str(3 - i), font=F(max(1, int(110 * p))), fill=RED if i == 2 else (20, 18, 30), anchor="mm")
                if t >= CD[0] - 0.1:
                    txt(d, (FW / 2, 1510), "LOCK IT. COMMENT IT.", 34, ORANGE, anchor="ma", stroke=6)
            else:
                # answer
                p = eob(seg(t, REVEAL, REVEAL + 0.3))
                box(d, 100, 285, 980, 285 + 150 * p, (16, 40, 28), GREEN, 7)
                if p > 0.9:
                    d.line([(170, 335), (190, 355), (225, 312)], fill=GREEN, width=12)
                    rich(d, FW / 2 + 40, 315, [("B ", GREEN), ("LEFT SHOULDER", WHITE)], 40, stroke=0)
                    rich(d, FW / 2, 375, [("30–45° TO SKIN", YEL)], 34, stroke=0)
                # slow motion tag
                if t > NEEDLE0 - 0.3 and int(t * 3) % 3 != 2:
                    box(d, 40, 470, 380, 530, CREAM, (20, 18, 30), 4)
                    d.polygon([(62, 485), (62, 515), (84, 500)], fill=RED)
                    txt(d, (98, 487), "SLOW MOTION", 22, (30, 20, 30), stroke=0)
                if t > NEEDLE0:
                    p2 = eob(seg(t, NEEDLE0, NEEDLE0 + 0.3))
                    if t < POP:
                        cream_box(d, FW / 2, 1310, "INSERT NEEDLE", "ASPIRATE AS YOU GO", pop=p2)
                    else:
                        cream_box(d, FW / 2, 1310, "FLASH OF FLUID", "YOU'RE IN THE SAC", pop=1.0, l1c=BLOOD)
        pre.append(tx2)
        # side-angle inset drawn in art
        if t > REVEAL + 0.3:
            x0, y0, x1, y1 = 2, 176, 62, 216
            a[y0:y1, x0:x1] = (14, 20, 40); a[y0, x0:x1] = CREAM; a[y1 - 1, x0:x1] = CREAM; a[y0:y1, x0] = CREAM; a[y0:y1, x1 - 1] = CREAM
            a[208, x0 + 2:x1 - 2] = (217, 160, 120)  # skin line
            ang = math.radians(35); L_ = 30 * ease(seg(t, REVEAL + 0.3, REVEAL + 1.0))
            line(a, x0 + 8, 208, x0 + 8 + math.cos(ang) * L_, 208 - math.sin(ang) * L_, (215, 225, 235), 2)
            for k in range(0, 36, 4):
                r_ = 9; aa = math.radians(k)
                a[int(208 - math.sin(aa) * r_), int(x0 + 8 + math.cos(aa) * r_)] = YEL
            def tx3(d):
                txt(d, (32 * S, 176 * S + 14), "SIDE VIEW", 16, CREAM, anchor="ma", stroke=0)
                txt(d, (28 * S, 196 * S), "30-45°", 22, YEL, anchor="la", stroke=3)
            pre.append(tx3)

    # ===== S4: drain + boss defeated (14.4 - 16.95) =====
    elif t < S5:
        u = seg(t, S4, BOOM)
        fl = lerp(14, 3, ease(u)); hr = lerp(26, 32, ease(u))
        boss = 1 - ease(seg(t, BOOM - 0.25, BOOM))
        draw_heart_scene(a, t, 100, 138, hr, fl, boss, beat, glow_ok=False)
        # needle from below-left into sac bottom
        ux, uy = 0.38, -0.925
        ex, ey = 90, 204
        draw_needle(a, ex, ey, ux, uy, 18, 6, 0.75 - 0.45 * ease(u), 0.25 + 0.5 * ease(u))
        # fluid drops flowing down the needle
        if t < BOOM:
            for k in range(5):
                ph = (t * 2.2 + k / 5) % 1
                px_, py_ = ex + ux * 18 * (1 - ph), ey + uy * 18 * (1 - ph)
                a[int(py_), int(px_)] = (255, 90, 120)
        # explosion
        if t >= BOOM:
            e = t - BOOM
            bx, by = 100 + 30 * 0.72, 138 - 30 * 0.62
            for ang, sp, c in PART:
                r_ = sp * e; px_ = int(bx + math.cos(ang) * r_); py_ = int(by + math.sin(ang) * r_ + 25 * e * e)
                if 0 <= px_ < AW - 1 and 0 <= py_ < AH - 1 and e < 0.9: a[py_:py_ + 2, px_:px_ + 2] = c
        draw_hero(a, 6, 168, 2, t, cheer=t > BOOM)
        k = ease(seg(t, S4 + 0.3, BOOM + 0.2))
        hp = lerp(0.24, 1.0, k); bp = (int(lerp(74, 112, k)), int(lerp(48, 70, k)))
        if t > BOOM: boss_txt = "DEFEATED"
        def tx4(d):
            rich(d, FW / 2, 300, [("SMALL TAP.", WHITE)], 56)
            rich(d, FW / 2, 380, [("BIG SAVE.", GREEN)], 56)
            if t > BOOM:
                p = eob(seg(t, BOOM, BOOM + 0.3))
                d.text((FW / 2, 1255), "+BP  +STROKE VOL", font=F(max(1, int(40 * p))), fill=GREEN, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
            cream_box(d, FW / 2, 1310, "DRAIN THE FLUID", "HEART CAN FILL AGAIN", pop=eob(seg(t, S4, S4 + 0.3)))
        pre.append(tx4)

    # ===== S5: twist warning (16.95 - 20.1) =====
    elif t < S6:
        draw_heart_scene(a, t, 96, 150, 30, 3, 0, beat)
        a[:] = (a * 0.45).astype(np.uint8)
        if int(t * 4) % 2 == 0 and t < S5 + 1.0:
            a[:3, :] = GOLD; a[-3:, :] = GOLD; a[:, :2] = GOLD; a[:, -2:] = GOLD
        hp = 1.0; bp = (112, 70); boss_txt = "DEFEATED"
        def tx5(d):
            p = eob(seg(t, S5, S5 + 0.3))
            pixel_icon(d, FW / 2 - 81, 300, WARN, {'y': GOLD, 'k': (20, 10, 10)}, int(18 * p) or 1)
            rich(d, FW / 2, 470, [("PLOT TWIST", GOLD)], 50)
            p2 = eob(seg(t, L['l6'] + 0.1, L['l6'] + 0.4))
            if p2 > 0:
                box(d, 90, 600, 990, 600 + 460 * p2, (30, 10, 20), RED, 8)
                if p2 > 0.9:
                    txt(d, (FW / 2, 650), "AORTIC", 56, WHITE, anchor="ma", stroke=0)
                    txt(d, (FW / 2, 730), "DISSECTION?", 56, WHITE, anchor="ma", stroke=0)
                    k = seg(t, L['l6'] + 1.15, L['l6'] + 1.4)
                    if k > 0: txt(d, (FW / 2, 850), "NO NEEDLE", 52, RED, anchor="ma", stroke=6)
                    k = seg(t, L['l6'] + 1.9, L['l6'] + 2.1)
                    if k > 0: txt(d, (FW / 2, 950), "→ SURGEON", 52, GREEN, anchor="ma", stroke=6)
            cream_box(d, FW / 2, 1310, "SURGICAL TAMPONADE", "DISSECTION · FREE-WALL RUPTURE", sz1=30, sz2=20, pop=eob(seg(t, S5 + 0.5, S5 + 0.8)))
        pre.append(tx5)

    # ===== S6: CTA (20.1 - 23.0) =====
    else:
        draw_heart_scene(a, t, 120, 150, 28, 3, 0, beat)
        draw_hero(a, 30, 150, 3, t, cheer=True)
        hp = 1.0; bp = (112, 70); boss_txt = "DEFEATED"
        def tx6(d):
            p = eob(seg(t, S6, S6 + 0.3))
            rich(d, FW / 2, 300, [("BOSS #02", PINK)], 54)
            rich(d, FW / 2, 380, [("DEFEATED", GREEN)], 54)
            box(d, 110, 1300, 970, 1300 + 140 * p, (20, 14, 30), GOLD, 7)
            if p > 0.9:
                pixel_icon(d, 150, 1332, BOOKMARK, {'y': GOLD}, 13)
                txt(d, (250, 1330), "SAVE THIS", 44, WHITE, stroke=0)
                txt(d, (250, 1388), "BEFORE NIGHT DUTY", 26, (200, 205, 220), stroke=0)
            p2 = eob(seg(t, S6 + 0.6, S6 + 0.9))
            if p2 > 0:
                box(d, 110, 1470, 110 + 860 * p2, 1560, ORANGE, (20, 10, 5), 6)
                if p2 > 0.9: txt(d, (FW / 2, 1500), "SEND TO YOUR DUTY PARTNER", 26, WHITE, anchor="ma", stroke=4)
        pre.append(tx6)

    # ---- ground strip like series ----
    a[268:271, :] = (70, 150, 60); a[271:281, :] = (110, 70, 40)
    a[271:281][(xx[271:281] // 3 + yy[271:281] // 3) % 2 == 0] = (95, 60, 35)
    a[281:, :] = (28, 34, 66)
    a[281:][((xx[281:] * 7 + yy[281:] * 13) % 23) == 0] = (210, 110, 50)
    # ---- upscale ----
    img = Image.fromarray(a.astype(np.uint8)).resize((FW, FH), Image.NEAREST)
    d = ImageDraw.Draw(img); d.fontmode = "1"
    hud(d, t, hp, bp, boss_txt, flash)
    for f in pre: f(d)
    if t < S2 or (S3 <= t < S5): draw_caption(d, t, 1490)
    txt(d, (FW / 2, 1580), "@DRXQUEST", 20, (120, 130, 170), anchor="ma", stroke=3)
    # shake on boom / pop
    sh = 0
    if BOOM <= t < BOOM + 0.3: sh = 18
    if POP <= t < POP + 0.15: sh = 10
    if t < 0.4: sh = 8
    if sh:
        ox, oy = SHAKE.randint(-sh, sh), SHAKE.randint(-sh, sh)
        img = Image.fromarray(np.roll(np.roll(np.asarray(img), oy, 0), ox, 1))
    # white flash on boom
    if BOOM <= t < BOOM + 0.08:
        img = Image.blend(img, Image.new("RGB", img.size, WHITE), 0.6)
    return img

if PREVIEW:
    for t in PREVIEW:
        frame(t).resize((540, 960), Image.NEAREST).save(f"{W_}/prev_{t:05.2f}.png")
    sys.exit()

N = int(END * FPS)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N):
    p.stdin.write(frame(i / FPS).tobytes())
    if i % 90 == 0: print("frame", i, "/", N, flush=True)
p.stdin.close(); p.wait()
print("done", OUT)
