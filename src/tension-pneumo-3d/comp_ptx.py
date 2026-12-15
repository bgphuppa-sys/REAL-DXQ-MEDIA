# DrXQuest reel Boss #04: tension pneumothorax -> needle decompression, in 3D. Blender plates + game HUD + fast-cut FX.
exec(open("/tmp/claude-0/s/393412763646/scratchpad/ptx/src/comp_head.py").read())
import tl as _tl
CUTS_ = _tl.CUTS[1:]
S_Q, S_ANS, S_FIX, S_TW, S_CTA = _tl.S_Q, _tl.S_ANS, _tl.S_FIX, _tl.S_TW, _tl.S_CTA
NEEDLE0, POP, BOOM, DRAIN0, DRAIN1 = _tl.NEEDLE0, _tl.POP, _tl.BOOM, _tl.DRAIN0, _tl.DRAIN1
AIRC = (120, 235, 255)
GLITCH_CUTS = {0.0, 5.0, 11.3, 17.15}

# ---------- zoom punch on every cut (projections follow the zoom) ----------
ZOOM = [1.0]
def zoom_at(t):
    z = 1.0
    for c in [0.0] + CUTS_:
        if c <= t < c + 0.3: z = 1 + 0.11 * (1 - ease((t - c) / 0.3))
    if POP <= t < POP + 0.35: z = max(z, 1 + 0.08 * (1 - ease((t - POP) / 0.35)))
    if BOOM <= t < BOOM + 0.35: z = max(z, 1 + 0.1 * (1 - ease((t - BOOM) / 0.35)))
    return z
_pj0 = pj
def pj(t, k):
    x, y = _pj0(t, k); z = ZOOM[0]
    return (x - FW / 2) * z + FW / 2, (y - FH * 0.47) * z + FH * 0.47

# ---------- HUD ----------
def hud3(d, t, hp, spo2, bp, boss_txt="BOSS #04", danger=True):
    pixel_icon(d, 50, 140, HEART_ICON, {'r': (235, 60, 90), 'w': WHITE}, 7)
    txt(d, (110, 138), "OXYGEN HP", 24, CYAN, stroke=4)
    x0, y0, w, h = 110, 174, 430, 30
    d.rectangle((x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6), fill=(0, 0, 0)); d.rectangle((x0, y0, x0 + w, y0 + h), fill=(25, 35, 60))
    segs = 16; fillw = int(segs * clamp(hp) + 0.5)
    hc = RED if hp < 0.35 else (GOLD if hp < 0.7 else CYAN)
    if hp < 0.35 and int(t * 6) % 2: hc = (255, 120, 120)
    for i in range(fillw):
        sx = x0 + 4 + i * (w - 4) / segs; d.rectangle((sx, y0 + 4, sx + (w - 4) / segs - 5, y0 + h - 4), fill=hc)
    txt(d, (x0 + w + 20, 178), f"{int(hp*100):d}", 22, WHITE, stroke=4)
    bx0, by0 = 690, 132
    box(d, bx0, by0, 1040, by0 + 130, (20, 14, 30), GOLD, 5, shadow=False)
    txt(d, (bx0 + 22, by0 + 18), "★ " + boss_txt, 24, PINK if "DEF" not in boss_txt else GREEN, stroke=0)
    sc_ = RED if spo2 < 90 else GREEN
    if spo2 < 90 and danger and int(t * 5) % 2: sc_ = (255, 160, 160)
    txt(d, (bx0 + 22, by0 + 58), f"SpO2 {spo2}%", 22, sc_, stroke=0)
    txt(d, (bx0 + 22, by0 + 92), f"BP {bp}", 22, RED if bp.startswith(("6", "7", "8")) else GREEN, stroke=0)
    txt(d, (FW - 40, 280), "ILLUSTRATIVE · AI VOICE", 16, (150, 160, 190), anchor="ra", stroke=3)

def chevrons(img, p0, p1, col, t, n=3, sz=26):
    """animated pressure arrows from p0 toward p1"""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L_ = math.hypot(dx, dy) or 1; ux, uy = dx / L_, dy / L_; px, py = -uy, ux
    for i in range(n):
        f = ((t * 1.6 + i / n) % 1.0); a = int(255 * math.sin(math.pi * f))
        cx, cy = p0[0] + dx * f, p0[1] + dy * f
        pts = [(cx + ux * sz, cy + uy * sz), (cx - ux * sz * 0.2 + px * sz, cy - uy * sz * 0.2 + py * sz),
               (cx - ux * sz * 0.2 - px * sz, cy - uy * sz * 0.2 - py * sz)]
        d.line([pts[1], pts[0], pts[2]], fill=col + (a,), width=10, joint="curve")
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6))); img.alpha_composite(lay)

_prng = random.Random(11)
AIRP = [(_prng.uniform(0.0, 1.6), _prng.uniform(380, 1100), _prng.uniform(-0.45, 0.45), _prng.choice([AIRC, WHITE, (180, 245, 255)]), _prng.uniform(0.25, 0.6)) for _ in range(70)]
def air_jet(img, t):
    """air pulled into the cannula tip, then streaming out along the needle"""
    e = t - POP
    if e < 0 or e > 2.2: return
    tip, E_ = pj(t, "tip"), pj(t, "E")
    dx, dy = E_[0] - tip[0], E_[1] - tip[1]; L_ = math.hypot(dx, dy) or 1; ux, uy = dx / L_, dy / L_
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    inten = 1.0 if e < 1.3 else max(0, 1 - (e - 1.3) / 0.9)
    for n_, (t0, sp, ang, col, life) in enumerate(AIRP):
        if e < t0 * 0.5: continue
        age = ((e - t0 * 0.5) % life) / life
        a = int(255 * inten * math.sin(math.pi * age))
        if n_ % 2 == 0:  # converge on the tip from the air pocket
            th = ang * 7 + n_; r0 = (1 - age) * (90 + sp * 0.22); r1 = max(0, r0 - 45)
            p0 = (tip[0] + math.cos(th) * r0, tip[1] + math.sin(th) * r0); p1 = (tip[0] + math.cos(th) * r1, tip[1] + math.sin(th) * r1)
        else:  # stream out along the shaft past the skin
            ca, sa = math.cos(ang * 0.4), math.sin(ang * 0.4); vx, vy = ux * ca - uy * sa, ux * sa + uy * ca
            r0 = age * (L_ + 260); r1 = r0 + 55
            p0 = (tip[0] + vx * r0, tip[1] + vy * r0); p1 = (tip[0] + vx * r1, tip[1] + vy * r1)
        d.line([p0, p1], fill=col + (a,), width=6)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    r = 40 + 18 * math.sin(e * 20); gd.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=AIRC + (int(150 * inten),))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5))); img.alpha_composite(lay)

SHAKE = random.Random(3)
PART3 = [(random.Random(i).uniform(0, 6.283), random.Random(i + 99).uniform(250, 900), random.Random(i + 7).choice([GREEN, WHITE, CYAN, GOLD]), random.Random(i + 3).randint(8, 18)) for i in range(90)]

def frame(t):
    z = zoom_at(t); ZOOM[0] = z
    base = plate(t)
    if z > 1.001:
        cw, ch = FW / z, FH / z; cx0, cy0 = FW / 2 - cw / 2, FH * 0.47 - ch * 0.47 * 1.0
        im_ = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).crop((int(cx0), int(cy0), int(cx0 + cw), int(cy0 + ch))).resize((FW, FH), Image.BILINEAR)
        base = np.asarray(im_).astype(np.float32)
    else: base = base.copy()
    g = 1.5 if CUTS_[5] <= t < S_FIX else 1.22
    base = (base / 255.0) ** g * 255.0
    for c in [0.0] + CUTS_:
        if c <= t < c + 0.12: base *= 1.0 + 0.7 * (1 - (t - c) / 0.12)
    if t < S_FIX:  # tension: cold air tint grows, red alarm pulse in the hook
        base[..., 2] *= 1.04; base[..., 0] *= 0.97
        if t < S_Q and int(t * 2.6) % 2 == 0: base[..., 0] = base[..., 0] + 20; base[..., 1:] *= 0.9
    if S_TW <= t < S_TW + 1.0 and int(t * 6) % 2 == 0: base[..., 1] *= 0.7; base[..., 2] *= 0.75
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    k = _tl.collapse(t)
    hp = 0.42 - 0.22 * k; spo2 = int(lerp(84, 74, k)); bp = "70/40" if t < S_FIX else "70/40"; boss_txt = "BOSS #04"
    post = []
    cap_on = True

    if t < CUTS_[0]:  # ===== hook A: wide push-in =====
        air = pj(t, "air")
        def o(d):
            rich(d, FW / 2, 330, [("POV: ", WHITE), ("THE AIR", AIRC)], 62)
            rich(d, FW / 2, 412, [("IS ", WHITE), ("WINNING", PINK)], 62)
            if t > 0.45: tag(d, air, "★ BOSS: TENSION PNEUMO", PINK, side=1, dy=-210, sz=24)
        post.append(o)
    elif t < CUTS_[1]:  # ===== hook B: right lung collapsing =====
        rl = pj(t, "rl"); air = pj(t, "air")
        chevrons(img, air, rl, AIRC, t)
        def o(d):
            rich(d, FW / 2, 330, [("POV: ", WHITE), ("THE AIR", AIRC)], 62)
            rich(d, FW / 2, 412, [("IS ", WHITE), ("WINNING", PINK)], 62)
            tag(d, rl, "R LUNG: COLLAPSING", (255, 140, 170), side=1, dy=230, sz=22)
        post.append(o)
    elif t < CUTS_[2]:  # ===== trachea shoved =====
        m0, m1 = pj(t, "mid"), pj(t, "midlo"); tr = pj(t, "trach")
        glow_line(img, m0, m1, WHITE, 4, dash=22, t=t, alpha=0.8)
        chevrons(img, (tr[0] - 230, tr[1]), (tr[0] - 40, tr[1]), AIRC, t, sz=30)
        def o(d):
            rich(d, FW / 2, 330, [("TRACHEA", WHITE)], 58)
            rich(d, FW / 2, 410, [("SHOVED LEFT", YEL)], 58)
            txt(d, (m0[0], m0[1] - 40), "MIDLINE", 18, WHITE, anchor="ms", stroke=4)
            tag(d, tr, "← AIR PUSHES →", AIRC, side=1, dy=240, sz=22)
        post.append(o)
    elif t < S_Q:  # ===== the boss: tension physiology =====
        air, hr, ij = pj(t, "air"), pj(t, "heart"), pj(t, "mid")
        ij = (ij[0] - 85 * ZOOM[0], ij[1] + 10)
        chevrons(img, air, hr, AIRC, t, n=4, sz=34)
        def o(d):
            p = eob(seg(t, CUTS_[2], CUTS_[2] + 0.3))
            d.text((FW / 2, 345), "TENSION", font=F(max(1, int(66 * p))), fill=PINK, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
            d.text((FW / 2, 430), "PNEUMOTHORAX", font=F(max(1, int(54 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
            if t > _tl.L['l2'] + 1.4: tag(d, ij, "NECK VEINS ↑", (120, 160, 255), side=-1, dy=40, sz=22)
            if t > CUTS_[2] + 0.6: tag(d, hr, "HEART SQUEEZED", RED, side=1, dy=-150, sz=22)
            labels = [("OBSTRUCTIVE SHOCK", PINK, _tl.L['l2'] + 2.7)]
            for lab, col, ts in labels:
                pp = eob(seg(t, ts, ts + 0.3))
                if pp > 0:
                    box(d, 140, 1225, 140 + 800 * pp, 1320, (30, 10, 20), col, 6)
                    if pp > 0.9: txt(d, (FW / 2, 1255), lab, 32, WHITE, anchor="ma", stroke=0)
        post.append(o)

    elif t < S_ANS:  # ===== quiz =====
        cap_on = False
        A_, B_ = pj(t, "A"), pj(t, "E")
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        for p, lab, col in ((A_, "A", YEL), (B_, "B", YEL)):
            r = 34 + 6 * math.sin(t * 8)
            dd.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=col + (255,), width=8)
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8))); img.alpha_composite(lay)
        def o(d):
            rich(d, FW / 2, 330, [("NO X-RAY.", WHITE)], 54)
            rich(d, FW / 2, 405, [("WHERE'S THE ", WHITE), ("NEEDLE?", YEL)], 54)
            for p, lab in ((A_, "A"), (B_, "B")):
                bx, by = (p[0], p[1] - 82) if p[1] > 600 else (p[0] - 90, p[1])
                box(d, bx - 30, by - 30, bx + 30, by + 30, YEL, (20, 18, 30), 5, shadow=False)
                txt(d, (bx, by - 16), lab, 32, (20, 18, 30), anchor="ma", stroke=0)
            opts = [("A", "2ND ICS · MID-CLAVICULAR"), ("B", "4-5TH ICS · ANT. TO MID-AXILLARY"), ("C", "WAIT FOR THE CHEST X-RAY")]
            for i, (k_, s_) in enumerate(opts):
                p = eob(seg(t, S_Q + 0.5 + i * 0.12, S_Q + 0.8 + i * 0.12))
                if p <= 0: continue
                y = 1300 + i * 72; x0 = 40 + (1 - p) * -900
                box(d, x0, y, x0 + 770, y + 60, CREAM, (20, 18, 30), 5)
                txt(d, (x0 + 18, y + 19), f"{k_}  {s_}", 21, (30, 20, 30), stroke=0)
            for i, c0 in enumerate(_tl.CD):
                if c0 <= t < c0 + 0.5:
                    p = eob(seg(t, c0, c0 + 0.18))
                    box(d, 845, 1300, 1035, 1490, WHITE if i < 2 else (255, 230, 230), RED if i == 2 else (20, 18, 30), 8)
                    d.text((940, 1397), str(3 - i), font=F(max(1, int(110 * p))), fill=RED if i == 2 else (20, 18, 30), anchor="mm")
            if t >= _tl.CD[0] - 0.4: txt(d, (FW / 2, 1540), "LOCK IT. COMMENT IT.", 34, ORANGE, anchor="ma", stroke=6)
        post.append(o)

    elif t < S_FIX:  # ===== answer + needle (speed ramp, slow-mo pop) =====
        tip, E_ = pj(t, "tip"), pj(t, "E")
        if NEEDLE0 <= t < POP: glow_dot(img, tip, 10, YEL)
        if POP <= t < POP + 0.4:
            e = (t - POP) / 0.4; lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            ring(dd, tip, 20 + 190 * e, (140, 235, 255, int(255 * (1 - e))), 12); img.alpha_composite(lay)
        air_jet(img, t)
        def o(d):
            p = eob(seg(t, S_ANS, S_ANS + 0.3))
            box(d, 60, 300, 1020, 300 + 165 * p, (16, 40, 28), GREEN, 7)
            if p > 0.9:
                d.line([(110, 350), (130, 370), (165, 327)], fill=GREEN, width=12)
                rich(d, FW / 2 + 40, 330, [("B ", GREEN), ("4/5TH ICS", WHITE)], 40, stroke=0)
                rich(d, FW / 2, 395, [("JUST ANTERIOR TO MAL", YEL)], 30, stroke=0)
            if t > S_ANS + 0.4: txt(d, (FW / 2, 488), "ATLS 10TH ED · ADULTS", 18, (190, 200, 220), anchor="ma", stroke=4)
            if t >= CUTS_[6]:
                tag(d, pj(t, "r5"), "RIB 5", CYAN, side=-1, dy=-170, sz=20)
                tag(d, pj(t, "r6"), "RIB 6", CYAN, side=-1, dy=150, sz=20)
            if NEEDLE0 - 0.2 < t < POP + 0.2 and int(t * 3) % 3 != 2:
                box(d, 40, 540, 380, 600, CREAM, (20, 18, 30), 4)
                d.polygon([(62, 555), (62, 585), (84, 570)], fill=RED)
                txt(d, (98, 557), "SLOW MOTION", 22, (30, 20, 30), stroke=0)
            if t < NEEDLE0: cream_box(d, FW / 2, 1300, "WHY NOT 2ND ICS?", "CHEST WALL TOO THICK", sz1=32, sz2=24, pop=eob(seg(t, S_ANS + 0.2, S_ANS + 0.5)))
            elif t < POP: cream_box(d, FW / 2, 1300, "FAILS ~38% vs ~13%", "2ND ICS-MCL vs 4/5 ICS-AAL", sz1=32, sz2=22, pop=1.0, l1c=BLOOD)
            else:
                pp = eob(seg(t, POP, POP + 0.2))
                hub = pj(t, "hub")
                d.text((clamp(hub[0] - 20, 270, 810), hub[1] - 150), "HISSSS", font=F(max(1, int(60 * pp))), fill=AIRC, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
                cream_box(d, FW / 2, 1300, "AIR OUT!", "TENSION RELEASED", sz1=36, sz2=24, pop=pp, l1c=(20, 90, 120))
        post.append(o)

    elif t < S_TW:  # ===== lung back, trachea home, boss defeated =====
        r_ = ease(seg(t, _tl.REEXP0, _tl.REEXP1)); hp = lerp(0.25, 1.0, ease(seg(t, S_FIX, BOOM + 0.3)))
        spo2 = int(lerp(76, 97, ease(seg(t, S_FIX, BOOM + 0.4)))); bp = "70/40" if t < BOOM else "118/72"
        if t > BOOM: boss_txt = "DEFEATED"
        air_jet(img, t)
        chv = pj(t, "ch")
        if t >= BOOM:
            e = t - BOOM; lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            if e < 1.0:
                for ang, sp, c, s in PART3:
                    rr = sp * e; x = chv[0] + math.cos(ang) * rr; y = chv[1] + math.sin(ang) * rr + 900 * e * e
                    dd.rectangle((x, y, x + s, y + s), fill=c + (255,))
                ring(dd, chv, 30 + 520 * e, (255, 255, 255, int(200 * max(0, 1 - e * 2))), 14)
            img.alpha_composite(lay)
        def o(d):
            if t < CUTS_[8]:
                rich(d, FW / 2, 330, [("AIR OUT. ", AIRC), ("LUNG UP.", GREEN)], 50)
                rich(d, FW / 2, 405, [("TRACHEA HOME.", WHITE)], 50)
                if t < BOOM: tag(d, pj(t, "trach"), "BACK TO MIDLINE", GREEN, side=1, dy=-130, sz=20)
            else:
                p = eob(seg(t, CUTS_[8], CUTS_[8] + 0.25))
                d.text((FW / 2, 345), "BOSS #04", font=F(max(1, int(60 * p))), fill=PINK, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
                d.text((FW / 2, 430), "DEFEATED", font=F(max(1, int(60 * p))), fill=GREEN, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
            if t > BOOM:
                p = eob(seg(t, BOOM, BOOM + 0.3))
                d.text((FW / 2, 1270), "+SpO2  +BP", font=F(max(1, int(44 * p))), fill=GREEN, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        post.append(o)

    elif t < S_CTA:  # ===== twist: the needle is only a bridge =====
        hp = 1.0; spo2 = 97; bp = "118/72"; boss_txt = "DEFEATED"
        def o(d):
            if int(t * 4) % 2 == 0 and t < S_TW + 1.0:
                for w_ in range(0, 14, 2): d.rectangle((w_, w_, FW - 1 - w_, FH - 1 - w_), outline=RED)
            p = eob(seg(t, S_TW, S_TW + 0.3))
            pixel_icon(d, 70, 300, WARN, {'y': GOLD, 'k': (20, 10, 10)}, max(1, int(10 * p)))
            rich(d, FW / 2 + 50, 320, [("PLOT TWIST", GOLD)], 50)
            if t > _tl.L['l6'] + 0.4:
                rich(d, FW / 2, 410, [("NEEDLE = ", WHITE), ("BRIDGE", YEL)], 44)
            if t < CUTS_[10]:
                if t > S_TW + 0.5: tag(d, pj(t, "tri"), "TRIANGLE OF SAFETY", GREEN, side=1, dy=-230, sz=22)
                cream_box(d, FW / 2, 1300, "IT CAN KINK OR FALL OUT", "IT ONLY BUYS YOU TIME", sz1=30, sz2=24, pop=eob(seg(t, S_TW + 0.6, S_TW + 0.9)), l1c=BLOOD)
            else:
                rich(d, FW / 2, 480, [("CHEST DRAIN. ", GREEN), ("EVERY TIME.", WHITE)], 40)
                if t > DRAIN1 - 0.3: tag(d, pj(t, "apex"), "DRAIN → APEX", GREEN, side=1, dy=-120, sz=22)
                box(d, 140, 1235, 940, 1335, (12, 40, 22), GREEN, 7)
                txt(d, (FW / 2, 1268), "DEFINITIVE: CHEST DRAIN", 30, WHITE, anchor="ma", stroke=0)
        post.append(o)

    else:  # ===== CTA =====
        cap_on = False
        hp = 1.0; spo2 = 97; bp = "118/72"; boss_txt = "DEFEATED"
        hero_layer(img, 6, 170, 2, t, True)
        def o(d):
            rich(d, FW / 2, 330, [("BOSS #04", PINK)], 54)
            rich(d, FW / 2, 410, [("DEFEATED", GREEN)], 54)
            p = eob(seg(t, S_CTA, S_CTA + 0.3))
            box(d, 110, 1300, 970, 1300 + 140 * p, (20, 14, 30), GOLD, 7)
            if p > 0.9:
                pixel_icon(d, 150, 1332, BOOKMARK, {'y': GOLD}, 13)
                txt(d, (250, 1330), "SAVE THIS", 44, WHITE, stroke=0)
                txt(d, (250, 1388), "BEFORE THE TRAUMA CALL", 22, (200, 205, 220), stroke=0)
            p2 = eob(seg(t, S_CTA + 0.6, S_CTA + 0.9))
            if p2 > 0:
                box(d, 110, 1470, 110 + 860 * p2, 1560, ORANGE, (20, 10, 5), 6)
                if p2 > 0.9: txt(d, (FW / 2, 1500), "SEND TO YOUR TRAUMA PARTNER", 24, WHITE, anchor="ma", stroke=4)
            if t > S_CTA + 1.2: txt(d, (FW / 2, 1610), "WRONG ANSWER IN THE COMMENTS? A OR C?", 16, YEL, anchor="ma", stroke=3)
            txt(d, (FW / 2, 1680), "3D: BODYPARTS3D © 2008 LSDB · CC BY-SA 2.1 JP", 12, (120, 130, 170), anchor="ma", stroke=2)
        post.append(o)

    d = ImageDraw.Draw(img); d.fontmode = "1"
    hud3(d, t, hp, spo2, bp, boss_txt)
    for f in post: f(d)
    if cap_on: draw_caption(d, t, 1490)
    txt(d, (FW / 2, 1595 if t < S_CTA else 1720), "@DRXQUEST", 20, (120, 130, 170), anchor="ma", stroke=3)
    img = img.convert("RGB")
    # RGB-split glitch on the big cuts
    for c in GLITCH_CUTS:
        if c <= t < c + 0.13:
            a = np.asarray(img).copy(); sh_ = int(16 * (1 - (t - c) / 0.13)) + 4
            a[..., 0] = np.roll(a[..., 0], sh_, 1); a[..., 2] = np.roll(a[..., 2], -sh_, 1)
            img = Image.fromarray(a)
    sh = 0
    if BOOM <= t < BOOM + 0.3: sh = 18
    if POP <= t < POP + 0.2: sh = 12
    if t < 0.4: sh = 8
    if sh:
        ox, oy = SHAKE.randint(-sh, sh), SHAKE.randint(-sh, sh)
        img = Image.fromarray(np.roll(np.roll(np.asarray(img), oy, 0), ox, 1))
    if BOOM <= t < BOOM + 0.08: img = Image.blend(img, Image.new("RGB", img.size, WHITE), 0.6)
    return img

if PREVIEW:
    for t in PREVIEW: frame(t).resize((540, 960), Image.LANCZOS).save(f"{BL}/prev/p_{t:05.2f}.png")
    sys.exit()
N = int(END * FPS)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N):
    p.stdin.write(frame(i / FPS).tobytes())
    if i % 90 == 0: print("frame", i, "/", N, flush=True)
p.stdin.close(); p.wait(); print("done", OUT)
