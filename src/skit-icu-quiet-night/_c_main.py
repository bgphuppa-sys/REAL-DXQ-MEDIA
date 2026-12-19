
PUNCH = [(c, 0.10) for c in T.CUTS] + [(T.SCRATCH, 0.14), (T.GLU, 0.12), (T.SCAN, 0.12), (T.GLARE, 0.14), (T.LOOP, 0.16)]
def zoom_at(t):
    z = 1.0
    for c, a in PUNCH:
        if c <= t < c + 0.28: z = max(z, 1 + a * (1 - ease((t - c) / 0.28)))
    for d0, d1, _ in T.D:
        if d0 <= t < d1: z = max(z, 1 + 0.12 * ease(seg(t, d0, d1)))
    if t >= T.HOLDE: z = max(z, 1 + 0.06 * seg(t, T.HOLDE, T.END))
    return z
def in_alarm(t):
    return any(a0 <= t < a1 for a0, a1, _ in T.ALARM)
def in_d(t):
    for i, (d0, d1, _) in enumerate(T.D):
        if d0 <= t < d1: return i
    return None
# ---------- HUD ----------
def hud(d, t):
    clock = "03:00" if t < 40.7 else "04:00"
    alarms = (t >= 4.35) + (t >= 16.5) + (t >= 29.9)
    qn = 1 if t < 42.45 else 2
    box(d, 40, 120, 700, 300, (16, 12, 28), GOLD, 5, shadow=False)
    txt(d, (64, 140), f"★ NIGHT SHIFT · ICU · {clock}", 22, GOLD, stroke=0)
    txt(d, (64, 185), "ALARMS     " + ("∞" if t >= T.LOOP else str(alarms)), 22, RED if (t >= T.LOOP or in_alarm(t)) and int(t * 4) % 2 else (255, 140, 140), stroke=0)
    txt(d, (64, 222), "SLEEP      0 MIN", 22, (200, 205, 220), stroke=0)
    col = RED if t >= T.SCRATCH else (200, 205, 220)
    if t >= T.SCRATCH: txt(d, (64, 259), f"Q-WORD SAID  {qn}", 22, WHITE if (42.45 <= t < 43.4 and int(t * 6) % 2) else col, stroke=0)
    else: txt(d, (64, 259), "Q-WORD SAID  0", 22, col, stroke=0)
    
# ---------- bedside vitals card ----------
def tile(d, x, y, w, lab, val, unit, col, sub=None):
    box(d, x, y, x + w, y + 120, (10, 14, 22), col, 5, shadow=False)
    txt(d, (x + 16, y + 12), lab, 18, col, stroke=0)
    txt(d, (x + w - 16, y + 46), val, 44, col, anchor="ra", stroke=0)
    if unit: txt(d, (x + w - 16, y + 96), unit, 14, (170, 180, 200), anchor="ra", stroke=0)
    if sub: txt(d, (x + 16, y + 96), sub, 14, (170, 180, 200), stroke=0)
def card(d, t):
    if 4.6 <= t < 16.5:
        p = eob(seg(t, 4.6, 4.85)); title, tcol = "BED 1 · SLURRED SPEECH · WEAK ARM", RED
        if t < T.GLU: g, gc, gs = "?", (160, 170, 185), "NOT CHECKED"
        else: g, gc, gs = "38", RED if int(t * 4) % 2 or t > T.GLU + 1.2 else WHITE, "mg/dL"
        tiles = [("GLUCOSE", g, gs, gc), ("SPEECH", "SLURRED" if t < 14.6 else "CLEAR", "", RED if t < 14.6 else GREEN)]
        if t >= 14.6: title, tcol = "BED 1 · TALKING AGAIN", GREEN
    elif 16.6 <= t < 29.9:
        p = eob(seg(t, 16.6, 16.85))
        s = 84 if t < T.FIX2 else (84 + 14 * ease(seg(t, T.FIX2, 29.0)))
        sc_ = RED if s < 91 else (GOLD if s < 95 else GREEN)
        title, tcol = ("BED 2 · SpO2 LOW · CHATTING ON THE PHONE", RED) if t < 29.0 else ("BED 2 · PROBE FIXED", GREEN)
        tiles = [("SpO2", f"{s:.0f}", "%", sc_), ("PLETH", "FLAT+NOISY" if t < T.FIX2 else "CLEAN", "", RED if t < T.FIX2 else GREEN)]
    elif 30.9 <= t < 40.7:
        p = eob(seg(t, 30.9, 31.15))
        title, tcol = ("BED 3 · 78 · CONFUSED · BELLY PAIN", RED) if t < 39.3 else ("BED 3 · RETENTION · SETTLED", GREEN)
        tiles = [("BLADDER", "?" if t < T.SCAN else "900", "NOT SCANNED" if t < T.SCAN else "mL", (160, 170, 185) if t < T.SCAN else RED), ("CT BRAIN", "WAIT" if t >= T.GLARE else "?", "", GOLD)]
    else: return
    x1 = 40 + 1000 * p
    box(d, 40, 330, x1, 600, (16, 12, 28), tcol, 6, shadow=False)
    if p < 0.9: return
    sz = 22 if d.textlength(title, font=F(22)) < 960 else 18
    txt(d, (64, 350), title, sz, tcol, stroke=0)
    for i, (lab, val, unit, col) in enumerate(tiles):
        vs = val if d.textlength(val, font=F(44)) < 420 else val
        w_ = 470
        if d.textlength(val, font=F(44)) > 430:
            box(d, 64 + i * 490, 400, 64 + i * 490 + w_, 520, (10, 14, 22), col, 5, shadow=False)
            txt(d, (80 + i * 490, 412), lab, 18, col, stroke=0); txt(d, (64 + i * 490 + w_ - 16, 452), val, 30, col, anchor="ra", stroke=0)
        else:
            tile(d, 64 + i * 490, 400, w_, lab, val, unit if unit not in ("NOT CHECKED", "NOT SCANNED") else "", col, unit if unit in ("NOT CHECKED", "NOT SCANNED") else None)
# ---------- decision freeze ----------
def decide(img, t, i):
    d0, d1, _ = T.D[i]
    lay = Image.new("RGBA", img.size, (8, 6, 16, int(165 * ease(seg(t, d0, d0 + 0.2))))); img.alpha_composite(lay)
    d = ImageDraw.Draw(img); d.fontmode = "1"
    p = eob(seg(t, d0, d0 + 0.18))
    d.text((FW / 2, 560), "PAUSE.", font=F(max(1, int(92 * p))), fill=RED, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    txt(d, (FW / 2, 650), f"BED {i + 1} OF 3", 28, (200, 205, 220), anchor="ma", stroke=6)
    q = eob(seg(t, d0 + 0.12, d0 + 0.3))
    if q > 0:
        box(d, 70, 730, 70 + 940 * q, 900, (16, 12, 28), GOLD, 7)
        if q > 0.9:
            sz = 26 if d.textlength(T.DQ[i], font=F(26)) < 880 else 21
            txt(d, (FW / 2, 760), T.DQ[i], sz, WHITE, anchor="ma", stroke=0)
            txt(d, (FW / 2, 825), "WHAT DO YOU CHECK FIRST?", 34, YEL, anchor="ma", stroke=0)
    for k, c in enumerate((d0 + 0.35, d0 + 0.9, d0 + 1.45)):
        if c <= t < c + 0.55:
            pp = eob(seg(t, c, c + 0.14))
            d.text((FW / 2, 1080), str(3 - k), font=F(max(1, int(170 * pp))), fill=RED, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    txt(d, (FW / 2, 1240), "COMMENT YOUR ANSWER", 30, WHITE, anchor="ma", stroke=7)
    return d
# ---------- frame ----------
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
    base *= 0.9   # night grade
    base[..., 2] *= 1.06
    if T.SCRATCH <= t < 2.55 or T.GLARE <= t < T.D[2][0]:
        g = base.mean(-1, keepdims=True); base = g * 0.75 + base * 0.25; base[..., 2] *= 1.08
    elif in_alarm(t) and in_d(t) is None and int(t * 5) % 2 == 0:
        base[..., 0] = np.minimum(255, base[..., 0] * 1.18); base[..., 1] *= 0.85; base[..., 2] *= 0.85
    if t >= T.HOLDE - 0.1: base *= 0.35
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    if in_alarm(t) and in_d(t) is None and t < T.HOLDE and int(t * 5) % 2 == 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for k in range(6): ld.rectangle((k * 9, k * 9, FW - k * 9, FH - k * 9), outline=(255, 40, 40, 150 - k * 22), width=9)
        img.alpha_composite(lay)
    if (T.BED1[0] <= t < T.BED1[1]) or (T.BED3[0] <= t < T.BED3[1]): speedlines(img, t, 0.8)
    stamp(img, t, T.GLU + 0.05, "GLUCOSE 38", (255, 60, 90), 560, 1080, -12, 66)
    stamp(img, t, T.D50 + 1.0, "STROKE MIMIC", (255, 200, 60), 560, 1090, 8, 58)
    stamp(img, t, T.FIX2 + 0.9, "BAD TRACE = BAD NUMBER", (80, 220, 255), 540, 1080, -8, 40)
    stamp(img, t, T.SCAN + 0.05, "900 mL", (255, 60, 90), 560, 1080, -10, 80)
    d = ImageDraw.Draw(img); d.fontmode = "1"
    if t < T.SCRATCH:
        p = eob(seg(t, 0.0, 0.25))
        d.text((FW / 2, 440), "THE INTERN SAID", font=F(max(1, int(46 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        if t > 0.75:
            q = eob(seg(t, 0.75, 0.95))
            d.text((FW / 2, 540), "\"QUIET NIGHT\"", font=F(max(1, int(66 * q))), fill=GOLD, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
        if t > 1.3: txt(d, (FW / 2, 620), "IN THE ICU.", 34, RED, anchor="ma", stroke=7)
    if T.SCRATCH <= t < 2.55: txt(d, (FW / 2, 470), ". . .", 70, WHITE, anchor="ma", stroke=8)
    pop_text(d, t, T.MUGDROP + 0.38, "CLINK!", WHITE, 380, 1000, 52, 0.6)
    if 2.55 <= t < 4.35: txt(d, (FW / 2, 440), "EVERY NURSE FROZE.", 36, WHITE, anchor="ma", stroke=7)
    for a0, a1, bay in T.ALARM[:3]:
        if a0 <= t < a0 + 1.2: pop_text(d, t, a0 + 0.05, f"BED {bay}!", RED, FW / 2, 700, 72, 1.1)
    if 22.55 <= t < 24.2: pop_text(d, t, 23.2, "*DEADPAN*", (200, 210, 230), FW / 2, 700, 34, 1.0)
    if 30.9 <= t < 32.3 and t > 31.3: txt(d, (FW / 2, 680), "OH NO. HIM AGAIN.", 40, (255, 170, 90), anchor="ma", stroke=8)
    if T.GLARE <= t < T.D[2][0]: txt(d, (FW / 2, 700), ". . .", 70, WHITE, anchor="ma", stroke=8)
    if 40.7 <= t < 42.4: txt(d, (FW / 2, 440), "04:00. ALL QUIET.", 40, GREEN, anchor="ma", stroke=8)
    if T.LOOP <= t < T.HOLDE:
        pop_text(d, t, T.LOOP + 0.05, "HERE WE GO AGAIN", RED, FW / 2, 640, 56, 1.3)
    if T.D[0][0] > t or True:
        card(d, t) if in_d(t) is None and t < T.HOLDE else None
    di = in_d(t)
    if di is not None: d = decide(img, t, di)
    if t >= T.HOLDE - 0.1:
        z0 = T.L["z1"]; W1 = ASR["z1"]
        p = eob(seg(t, T.HOLDE - 0.1, T.HOLDE + 0.2))
        box(d, 60, 380, 1020, 380 + 620 * p, (16, 12, 28), CYAN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 410), "★ REAL TALK", 30, GOLD, anchor="ma", stroke=0)
            txt(d, (FW / 2, 480), "NEVER SAY THE Q-WORD.", 34, RED, anchor="ma", stroke=0)
            if t >= z0 + W1[5][1] - 0.05:
                txt(d, (FW / 2, 545), "CHECK THE BORING STUFF FIRST", 26, WHITE, anchor="ma", stroke=0)
            rows = [("SUGAR", "BEFORE THE STROKE CODE", YEL, W1[10][1]), ("PLETH", "BEFORE YOU PANIC", CYAN, W1[11][1]), ("BLADDER", "BEFORE THE CT", GREEN, W1[12][1])]
            y = 620
            for a, b, c, off in rows:
                if t >= z0 + off - 0.05:
                    pp = eob(seg(t, z0 + off - 0.05, z0 + off + 0.15))
                    txt(d, (110, y), a, max(1, int(40 * pp)), c, stroke=0); txt(d, (110, y + 56), b, 22, WHITE, stroke=0)
                y += 115
            if t >= z0 + 4.4: txt(d, (FW / 2, 965), "ILLUSTRATIVE. A CLEAN TRACE WITH LOW SpO2 IS REAL: TREAT IT.", 13, (190, 200, 220), anchor="ma", stroke=0)
        p2 = eob(seg(t, z0 + 4.6, z0 + 4.9))
        if p2 > 0:
            box(d, 90, 1060, 90 + 900 * p2, 1230, ORANGE, (20, 10, 5), 7)
            if p2 > 0.9:
                txt(d, (FW / 2, 1090), "SEND THIS TO", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1140), "THE INTERN", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1190), "WHO SAID IT", 28, YEL, anchor="ma", stroke=4)
        p3 = eob(seg(t, z0 + 5.2, z0 + 5.5))
        if p3 > 0:
            box(d, 170, 1280, 170 + 740 * p3, 1370, (20, 14, 30), GOLD, 6)
            if p3 > 0.9:
                pixel_icon(d, 200, 1300, BOOKMARK, {'y': GOLD}, 8)
                txt(d, (270, 1310), "SAVE FOR NIGHT SHIFT", 26, WHITE, stroke=0)
    elif di is None:
        captions(d, t)
    hud(d, t)
    if t < T.HOLDE - 0.1 and di is None:
        txt(d, (FW / 2, 1460), "@DRXQUEST", 22, (150, 160, 190), anchor="ma", stroke=3)
        txt(d, (FW / 2, 1500), "ILLUSTRATIVE · COMEDY · AI VOICES", 14, (170, 180, 210), anchor="ma", stroke=3)
    img = img.convert("RGB")
    sh = 0
    for tt, a_ in ((T.SCRATCH, 10), (T.MUGDROP + 0.38, 8), (4.35, 12), (16.5, 10), (29.9, 12), (T.GLARE, 8), (T.LOOP, 16), (0.0, 6)):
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
