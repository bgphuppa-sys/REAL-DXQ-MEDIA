# DrXQuest reel: central line (right IJ) in 3D. Blender plates + game HUD + live ultrasound inset.
exec(open("/tmp/claude-0/s/393412763646/scratchpad/cvc/src/comp_head.py").read())
import tl as _tl
WIRE0, WIRE1, DIL0, DIL1, CATH0, CATH1 = _tl.WIRE0, _tl.WIRE1, _tl.DIL0, _tl.DIL1, _tl.CATH0, _tl.CATH1
BLUE = (90, 150, 255)

# ---------- HUD (MAP instead of heart HP) ----------
def hud2(d, t, hp, mapv, boss_txt="BOSS #03", flash=False, norad=None):
    pixel_icon(d, 50, 140, HEART_ICON, {'r': (235, 60, 90), 'w': WHITE}, 7)
    txt(d, (110, 138), "PERFUSION HP", 24, CYAN, stroke=4)
    x0, y0, w, h = 110, 174, 430, 30
    d.rectangle((x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6), fill=(0, 0, 0)); d.rectangle((x0, y0, x0 + w, y0 + h), fill=(25, 35, 60))
    segs = 16; fillw = int(segs * clamp(hp) + 0.5)
    hc = RED if hp < 0.35 else (GOLD if hp < 0.7 else CYAN)
    if hp < 0.35 and int(t * 6) % 2: hc = (255, 120, 120)
    for i in range(fillw):
        sx = x0 + 4 + i * (w - 4) / segs; d.rectangle((sx, y0 + 4, sx + (w - 4) / segs - 5, y0 + h - 4), fill=hc)
    txt(d, (x0 + w + 20, 178), f"{int(hp*100):d}", 22, WHITE, stroke=4)
    bx0, by0 = 700, 132
    box(d, bx0, by0, 1030, by0 + 100, (20, 14, 30), GOLD, 5, shadow=False)
    txt(d, (bx0 + 24, by0 + 20), "★ " + boss_txt, 24, PINK if "DEF" not in boss_txt else GREEN, stroke=0)
    mc = RED if mapv < 65 else GREEN
    if mapv < 65 and flash and int(t * 5) % 2: mc = (255, 160, 160)
    txt(d, (bx0 + 24, by0 + 60), f"MAP {mapv}", 24, mc, stroke=0)
    txt(d, (FW - 40, 250), "ILLUSTRATIVE · AI VOICE", 16, (150, 160, 190), anchor="ra", stroke=3)

# ---------- live ultrasound (transverse, right neck; screen left = lateral) ----------
UW, UH = 420, 230
_rng = np.random.default_rng(5)
_spk = [np.asarray(Image.fromarray((_rng.rayleigh(0.35, (UH, UW)) * 120).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255 for _ in range(4)]
_uy, _ux = np.mgrid[0:UH, 0:UW].astype(np.float32)
def ij_squash(t):
    k = 1.0
    for a, b in ((8.0, 8.9), (11.0, 11.6)):  # probe compression demos
        if a <= t < b: k = min(k, 1 - 0.85 * math.sin(math.pi * (t - a) / (b - a)))
    return k * (1 + 0.06 * math.sin(t * 2.2))
def us_image(t, needle=None, wire=False, tent=0.0):
    sp = _spk[int(t * 12) % 4]
    img = sp * (0.35 + 0.65 * np.exp(-_uy / 260))  # depth attenuation
    img = img + 0.55 * np.exp(-((_uy - 10) / 2.5) ** 2)  # skin line
    img = img + 0.25 * np.exp(-((_uy - 30) / 5) ** 2) * (0.6 + 0.4 * np.sin(_ux / 7))  # fascia
    # SCM band (bright striated lens over the vessels)
    scm = np.exp(-(((_ux - 170) / 150) ** 2 + ((_uy - 55) / 16) ** 2))
    img = img + scm * 0.35 * (0.7 + 0.3 * np.sin(_uy * 1.3))
    # carotid (medial, right) pulsates; IJ (lateral, left) squashes
    be = beat_env(t)
    cx, cy, cr = 285, 128, 34 * (1 + 0.1 * be)
    rc = np.sqrt((_ux - cx) ** 2 + (_uy - cy) ** 2)
    img = img * np.where(rc < cr, 0.05, 1) + 0.9 * np.exp(-((rc - cr - 3) / 3.0) ** 2)  # bright arterial wall
    ix, iy = 150, 118; rx = 58; ry = 40 * ij_squash(t)
    top_dent = tent * 22 * np.exp(-((_ux - ix) / 18) ** 2)
    ri = np.sqrt(((_ux - ix) / rx) ** 2 + ((_uy - iy - top_dent * (_uy < iy)) / max(ry, 2)) ** 2)
    img = img * np.where(ri < 1, 0.04, 1) + 0.35 * np.exp(-((ri - 1.04) / 0.05) ** 2)
    if needle is not None:  # out-of-plane needle tip = bright dot with acoustic shadow
        ny = needle; img = img + 1.6 * np.exp(-(((_ux - ix) / 4) ** 2 + ((_uy - ny) / 4) ** 2))
        img = img * np.where((np.abs(_ux - ix) < 4) & (_uy > ny + 5), 0.6, 1)
    if wire:
        img = img + 1.8 * np.exp(-(((_ux - ix + 6) / 3.5) ** 2 + ((_uy - iy - 10) / 3.5) ** 2))
    a = np.clip(img, 0, 1) ** 0.9
    # trapezoid-free linear probe window with vignette edges
    a *= np.clip(_ux / 12, 0, 1) * np.clip((UW - _ux) / 12, 0, 1)
    g = (a * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([g, g, (g * 1.03).clip(0, 255).astype(np.uint8)]), "RGB")
def us_panel(img, t, x0, y0, sc_, labels=0, needle=None, wire=False, tent=0.0, title="ULTRASOUND · R NECK"):
    us = us_image(t, needle, wire, tent).resize((int(UW * sc_), int(UH * sc_)), Image.BILINEAR)
    w, h = us.size
    d = ImageDraw.Draw(img)
    box(d, x0 - 14, y0 - 54, x0 + w + 14, y0 + h + 14, (10, 12, 18), CYAN, 5)
    img.paste(us, (int(x0), int(y0)))
    d = ImageDraw.Draw(img); d.fontmode = "1"
    txt(d, (x0 + 6, y0 - 40), title, 18, CYAN, stroke=0)
    if int(t * 2) % 2 == 0: d.ellipse((x0 + w - 26, y0 - 38, x0 + w - 10, y0 - 22), fill=RED)
    txt(d, (x0 + w - 36, y0 - 40), "LIVE", 18, RED, anchor="ra", stroke=0)
    k = w / UW
    ijp = (x0 + 150 * k, y0 + 118 * k); cap = (x0 + 285 * k, y0 + 128 * k)
    txt(d, (x0 + 10, y0 + h - 30), "LATERAL", 14, (170, 180, 200), stroke=2)
    txt(d, (x0 + w - 10, y0 + h - 30), "MEDIAL", 14, (170, 180, 200), anchor="ra", stroke=2)
    if labels == 1:  # quiz: neutral numbers
        txt(d, (ijp[0], ijp[1] - 60 * k - 10), "?", 30, YEL, anchor="ms", stroke=5)
        txt(d, (cap[0], cap[1] - 44 * k - 10), "?", 30, YEL, anchor="ms", stroke=5)
    elif labels == 2:
        fs_ = 16 if k < 1.5 else 20
        txt(d, (x0 + 8, y0 + 8), "IJ = SQUASHES", fs_ - 2, GREEN, anchor="la", stroke=4)
        txt(d, (x0 + w - 8, y0 + 8), "CAROTID = PULSES", fs_ - 2, RED, anchor="ra", stroke=4)
    return ijp, cap

SHAKE = random.Random(3)
PART3 = [(random.Random(i).uniform(0, 6.283), random.Random(i + 99).uniform(250, 900), random.Random(i + 7).choice([GREEN, WHITE, CYAN, GOLD]), random.Random(i + 3).randint(8, 18)) for i in range(90)]
CUTS = [S2, S3, S4, S5, S6]

def frame(t):
    base = plate(t).copy()
    for c in CUTS:
        if c <= t < c + 0.15: base *= 1.0 + 0.6 * (1 - (t - c) / 0.15)
    if t < 2.4 and int(t * 2.6) % 2 == 0: base[..., 0] = base[..., 0] + 18; base[..., 1:] *= 0.92
    if S3 <= t < S4: base = (base / 255.0) ** 1.6 * 255 * 0.98  # tame the stacked hologram layers in the close needle shot
    if S5 <= t < S6: base[..., 1] *= 0.62; base[..., 2] *= 0.7; base[..., 0] *= 1.05
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    hp = 0.3; mapv = 52; boss_txt = "BOSS #03"; flash = True
    post = []

    if t < S2:  # ===== hook =====
        hp = 0.38 - 0.1 * ease(t / 5); mapv = 54 - int(4 * ease(t / 4))
        car = pj(t, "car")
        glow_dot(img, car, 12 + 8 * beat_env(t), RED, 0.9)
        def o(d):
            rich(d, FW / 2, 300, [("POV: ", WHITE), ("TWO CIRCLES.", WHITE)], 60)
            rich(d, FW / 2, 380, [("ONE IS A ", WHITE), ("TRAP", PINK)], 60)
            if t > 0.6: tag(d, car, "★ BOSS: CAROTID", RED, side=1, dy=-170)
            labels = [("SEPTIC SHOCK", PINK, 1.2), ("NORAD ON", GOLD, 1.8), ("NEED A LINE", CYAN, 2.4)]
            for (lab, col, ts), (x, w) in zip(labels, [(60, 420), (500, 300), (60, 420)]):
                p = eob(seg(t, ts, ts + 0.35))
                if p <= 0: continue
                y = (1210 if lab != "NEED A LINE" else 1340) + (1 - p) * 60
                if lab == "NORAD ON": y = 1210 + (1 - p) * 60
                box(d, x, y, x + w * p, y + 100, (20, 14, 30), col, 6)
                if p > 0.9: txt(d, (x + 26, y + 36), lab, 28, WHITE, stroke=0)
        post.append(o)
        if t > L['l2'] + 1.8:  # tease the two circles
            p = eob(seg(t, L['l2'] + 1.8, L['l2'] + 2.2))
            sc_ = 1.7 * max(p, 0.15); us_panel(img, t, 540 - UW * sc_ / 2, 560, sc_, labels=1)

    elif t < S3:  # ===== quiz with live ultrasound =====
        hp = 0.28; mapv = 50
        pr = pj(t, "probe")
        def o(d):
            rich(d, FW / 2, 300, [("WHICH CIRCLE", WHITE)], 52)
            rich(d, FW / 2, 370, [("DO YOU ", WHITE), ("STICK?", YEL)], 52)
            if t > S2 + 0.5: tag(d, pr, "PROBE", CYAN, side=-1, dy=110, sz=22)
            if 8.0 <= t < 8.9: txt(d, (FW / 2, 965), "▼ PRESS ▼", 26, CYAN, anchor="ma", stroke=5)
            for i, (k, s_) in enumerate([("A", "THE ONE THAT PULSES"), ("B", "THE ONE THAT SQUASHES"), ("C", "THE MEDIAL ONE")]):
                p = eob(seg(t, S2 + 1.0 + i * 0.12, S2 + 1.3 + i * 0.12))
                if p <= 0: continue
                y = 1300 + i * 66; x0 = 60 + (1 - p) * -760
                box(d, x0, y, x0 + 730, y + 56, CREAM, (20, 18, 30), 5)
                txt(d, (x0 + 22, y + 15), f"{k}  {s_}", 26, (30, 20, 30), stroke=0)
            for i, c0 in enumerate(CD):
                if c0 <= t < c0 + 0.5:
                    p = eob(seg(t, c0, c0 + 0.18))
                    box(d, 830, 1290, 1010, 1470, WHITE if i < 2 else (255, 230, 230), RED if i == 2 else (20, 18, 30), 8)
                    d.text((920, 1382), str(3 - i), font=F(max(1, int(110 * p))), fill=RED if i == 2 else (20, 18, 30), anchor="mm")
            if t >= CD[0] - 0.1: txt(d, (FW / 2, 1510), "LOCK IT. COMMENT IT.", 34, ORANGE, anchor="ma", stroke=6)
        us_panel(img, t, 540 - UW * 1.9 / 2, 505, 1.9, labels=1)
        post.append(o)

    elif t < S4:  # ===== answer + slow-mo needle + wire =====
        hp = 0.28; mapv = 50
        E = pj(t, "E"); tip = pj(t, "tip")
        if NEEDLE0 <= t < WIRE0: glow_dot(img, tip, 9, YEL)
        if POP <= t < POP + 0.35:
            e = (t - POP) / 0.35; lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            ring(dd, tip, 20 + 150 * e, (120, 160, 255, int(255 * (1 - e))), 10); img.alpha_composite(lay)
        # ultrasound: needle tip descends, tents the vein wall, pops in; then the wire appears inside
        if t < NEEDLE0: nd = None; tent = 0.0
        else:
            u = ease(seg(t, NEEDLE0, POP)); nd = 20 + (118 - 20) * u; tent = clamp((nd - 60) / 25) * (1 if t < POP else 0)
            if t >= POP: nd = 118
        wire_on = t >= WIRE0 + 0.3
        us_panel(img, t, FW - 40 - UW * 1.15, 580, 1.15, labels=2, needle=None if wire_on else nd, wire=wire_on, tent=tent)
        def o(d):
            p = eob(seg(t, REVEAL, REVEAL + 0.3))
            box(d, 100, 285, 980, 285 + 150 * p, (16, 40, 28), GREEN, 7)
            if p > 0.9:
                d.line([(150, 335), (170, 355), (205, 312)], fill=GREEN, width=12)
                rich(d, FW / 2 + 40, 315, [("B ", GREEN), ("IT SQUASHES = VEIN", WHITE)], 36, stroke=0)
                rich(d, FW / 2, 375, [("LATERAL TO THE CAROTID", YEL)], 30, stroke=0)
            if t > NEEDLE0 - 0.3 and int(t * 3) % 3 != 2:
                box(d, 40, 470, 380, 530, CREAM, (20, 18, 30), 4)
                d.polygon([(62, 485), (62, 515), (84, 500)], fill=RED)
                txt(d, (98, 487), "SLOW MOTION", 22, (30, 20, 30), stroke=0)
            if t > NEEDLE0:
                if t < WIRE0: cream_box(d, FW / 2, 1310, "NEEDLE UNDER US", "WATCH THE TIP. ASPIRATE.", sz2=24, pop=eob(seg(t, NEEDLE0, NEEDLE0 + 0.3)))
                else: cream_box(d, FW / 2, 1310, "WIRE IN THE VEIN?", "SEE IT ON US BEFORE DILATING", sz1=32, sz2=22, pop=1.0, l1c=BLOOD)
            if t >= WIRE0 + 0.3: tag(d, pj(t, "T"), "WIRE", WHITE, side=-1, dy=120, sz=22)
        post.append(o)

    elif t < S5:  # ===== dilate, catheter, pressors =====
        k = ease(seg(t, BOOM - 0.2, BOOM + 0.6))
        hp = lerp(0.28, 1.0, k); mapv = int(lerp(50, 72, k))
        if t > BOOM: boss_txt = "DEFEATED"
        caj = pj(t, "caj")
        if t >= BOOM:
            e = t - BOOM; lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            if e < 1.0:
                for ang, sp, c, s in PART3:
                    r_ = sp * e; x = caj[0] + math.cos(ang) * r_; y = caj[1] + math.sin(ang) * r_ + 900 * e * e
                    dd.rectangle((x, y, x + s, y + s), fill=c + (255,))
                ring(dd, caj, 30 + 500 * e, (255, 255, 255, int(200 * max(0, 1 - e * 2))), 14)
            img.alpha_composite(lay)
        def o(d):
            step = "DILATE" if t < CATH0 else ("LINE IN" if t < BOOM else "NORAD RUNNING")
            rich(d, FW / 2, 300, [("WIRE > ", WHITE), ("DILATE > ", WHITE if t < CATH0 else (120, 130, 160)), ("LINE", GREEN if t >= CATH0 else WHITE)], 44)
            rich(d, FW / 2, 375, [(step, GREEN if t >= BOOM else YEL)], 40)
            if t > CATH1 - 0.3: tag(d, caj, "TIP: CAVO-ATRIAL JUNCTION", GREEN, side=1, dy=-140, sz=20)
            if t > BOOM:
                p = eob(seg(t, BOOM, BOOM + 0.3))
                d.text((FW / 2, 1250), "+MAP  PRESSORS IN", font=F(max(1, int(40 * p))), fill=GREEN, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
            cream_box(d, FW / 2, 1310, "CONFIRM ON CXR", "TIP POSITION + NO PNEUMOTHORAX", sz1=32, sz2=20, pop=eob(seg(t, S4 + 0.2, S4 + 0.5)))
        post.append(o)

    elif t < S6:  # ===== twist: never let go of the wire =====
        hp = 1.0; mapv = 72; boss_txt = "DEFEATED"
        lw = pj(t, "lost")
        def o(d):
            if int(t * 4) % 2 == 0 and t < S5 + 1.0:
                for w_ in range(0, 14, 2): d.rectangle((w_, w_, FW - 1 - w_, FH - 1 - w_), outline=RED)
            p = eob(seg(t, S5, S5 + 0.3))
            pixel_icon(d, 110, 292, WARN, {'y': GOLD, 'k': (20, 10, 10)}, max(1, int(10 * p)))
            rich(d, FW / 2 + 50, 300, [("ONE RULE", GOLD)], 50)
            p2 = eob(seg(t, L['l6'] + 0.5, L['l6'] + 0.8))
            if p2 > 0.9:
                rich(d, FW / 2, 390, [("NEVER LET GO", WHITE)], 46)
                rich(d, FW / 2, 455, [("OF THE ", WHITE), ("WIRE", RED)], 46)
                tag(d, lw, "LOST WIRE → HEART", RED, side=1, dy=-260, sz=22)
            cream_box(d, FW / 2, 1310, "RETAINED GUIDEWIRE", "~2/MONTH · NHS ENGLAND DATA", sz1=30, sz2=22, pop=eob(seg(t, S5 + 0.9, S5 + 1.2)), l1c=BLOOD)
            if t > L['l6'] + 1.4:
                box(d, 140, 1130, 940, 1230, (30, 10, 20), RED, 7)
                txt(d, (FW / 2, 1162), "HAND ON THE WIRE. ALWAYS.", 30, WHITE, anchor="ma", stroke=0)
        post.append(o)

    else:  # ===== CTA =====
        hp = 1.0; mapv = 72; boss_txt = "DEFEATED"
        hero_layer(img, 6, 170, 2, t, True)
        def o(d):
            rich(d, FW / 2, 300, [("BOSS #03", PINK)], 54)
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
    hud2(d, t, hp, mapv, boss_txt, flash)
    for f in post: f(d)
    if t < L['l2'] + 1.8 or (S3 <= t < S5): draw_caption(d, t, 1490)
    txt(d, (FW / 2, 1580 if t < S6 else 1595), "@DRXQUEST", 20, (120, 130, 170), anchor="ma", stroke=3)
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
