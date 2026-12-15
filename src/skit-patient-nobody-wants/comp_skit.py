# DrXQuest night-duty skit compositor: voxel Blender plates (540x960 @15) -> 1080x1920 @30 with speaker captions, stamps, HUD, comic FX
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PERI = os.environ.get("PERI_DIR", "work/peri")
SK = os.environ.get("SKIT_WORK", "work/skit")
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
TAGC = {"MED": (PINK, "MEDICINE"), "SURG": (CYAN, "SURGERY"), "ORTHO": (GREEN, "ORTHO"), "INTERN": ((80, 230, 220), "INTERN (DAY 3)"), "UNCLE": (GOLD, "UNCLE, 70")}

# ---------- captions: script words timed by ASR ----------
CAPS = []
for k, (_, _, _, text) in LINES.items():
    if k == "n1": continue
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
            alts = sorted(glob.glob(SK + "/test/s_*.png"), key=lambda p: abs(float(p[-9:-4]) - t)); fp = alts[0]
        im = Image.open(fp).convert("RGB").resize((FW, FH), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.25, 0, 1)        # saturation
        a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1) ** 1.08                          # contrast
        _cache.clear(); _cache[f] = a * 255 * VIG
    return _cache[f]
PUNCH = [(c, 0.10) for c in T.CUTS] + [(T.KICK, 0.12), (17.5, 0.16), (T.SCRATCH, 0.14), (T.SWING, 0.12), (27.6, 0.08), (32.75, 0.14)]
def zoom_at(t):
    z = 1.0
    for c, a in PUNCH:
        if c <= t < c + 0.28: z = max(z, 1 + a * (1 - ease((t - c) / 0.28)))
    if 24.45 <= t < 26.0: z = max(z, 1 + 0.12 * ease((t - 24.45) / 1.5))  # slow dolly on the freeze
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

# ---------- game HUD: the referral counters ----------
def counters(t):
    ref = 0; ct = 0; hrs = 0.5
    for tt in (T.KICK, 12.62, T.SWING): ref += t >= tt
    for tt in (8.4,): ct += t >= tt
    if t >= T.MONT0:
        k = seg(t, T.MONT0, T.MONT1); ref = 3 + int(6 * k); ct = 1 + int(2 * k); hrs = 2 + 7 * k
    else: hrs = 0.5 + 1.5 * seg(t, 0, T.MONT0)
    if t >= 17.9: ct = max(ct, 2)
    return ref, ct, hrs
def hud(d, t):
    ref, ct, hrs = counters(t)
    box(d, 40, 120, 520, 300, (16, 12, 28), GOLD, 5, shadow=False)
    txt(d, (64, 140), "★ NIGHT DUTY", 22, GOLD, stroke=0)
    spin = T.MONT0 <= t < T.MONT1 and int(t * 12) % 2
    txt(d, (64, 185), f"REFERRALS  {ref:>2}", 22, PINK if not spin else WHITE, stroke=0)
    txt(d, (64, 222), f"CT SCANS   {ct:>2}", 22, CYAN, stroke=0)
    txt(d, (64, 259), f"HOURS      {hrs:4.1f}", 22, (200, 205, 220), stroke=0)
    txt(d, (FW - 40, 250), "ILLUSTRATIVE · COMEDY · AI VOICES", 14, (170, 180, 210), anchor="ra", stroke=3)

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
    if T.SCRATCH <= t < 26.0:  # freeze: desaturate + cold
        g = base.mean(-1, keepdims=True); base = g * 0.75 + base * 0.25; base[..., 2] *= 1.08
    if t >= T.L["n1"] - 0.2:  # end card: darken
        base *= 0.35
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    post = []
    # bed slides -> speed lines
    if (T.KICK + 0.05 <= t < T.KICK + 0.75) or (12.62 <= t < 13.05) or (T.SWING <= t < T.SWING + 0.5) or (T.MONT0 <= t < T.MONT1): speedlines(img, t, 0.8)
    if 8.4 <= t < 9.4: speedlines(img, t, 0.4)
    # stamps (the running gag)
    stamp(img, t, T.KICK - 0.15, "REFER!", (255, 60, 90), 600, 760, -14, 80)
    stamp(img, t, 7.75, "NOT SURGICAL", (60, 200, 255), 560, 880, 10, 58)
    stamp(img, t, 11.95, "REFER ORTHO", (60, 200, 255), 560, 760, -8, 58)
    stamp(img, t, 15.05, "NOT ORTHO", (80, 230, 120), 520, 860, 12, 66)
    if T.MONT0 <= t < T.MONT1:
        for i in range(8):
            tt = T.MONT0 + i * 0.3
            stamp(img, t, tt, ["REFER", "NOT OURS", "CT?", "REFER", "NOT OURS", "MEDICINE?", "SURGERY?", "REFER"][i], [(255, 60, 90), (60, 200, 255), (255, 216, 77), (80, 230, 120)][i % 4],
                  random.Random(i).uniform(260, 820), random.Random(i + 40).uniform(560, 1100), random.Random(i + 3).uniform(-20, 20), 50)
    if 27.6 <= t < 30.15: sparkles(img, t, pj(t, "UNCLE"))
    d = ImageDraw.Draw(img); d.fontmode = "1"
    # ---- beat-specific overlays ----
    if t < 3.0:
        p = eob(seg(t, 0.0, 0.25))
        d.text((FW / 2, 430), "POV:", font=F(max(1, int(54 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 510), "THE PATIENT", font=F(max(1, int(58 * p))), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        d.text((FW / 2, 590), "NOBODY WANTS", font=F(max(1, int(58 * p))), fill=PINK, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    if 1.55 <= t < 3.0:
        _p = pj(t, "UNCLE"); qmarks(d, t, (_p[0] + 260, max(_p[1], 920)))
    if 8.4 <= t < 9.4:
        pop_text(d, t, 8.45, "CT #1", YEL, FW / 2, 520, 70, 0.9)
    if 9.4 <= t < 11.0 and t > 10.2:
        box(d, 560, 470, 1020, 560, (30, 10, 20), RED, 5); txt(d, (790, 500), "TINY SPUR (AGE 70)", 22, WHITE, anchor="ma", stroke=0)
    for tt in T.TAPS: pop_text(d, t, tt, "TINK!", WHITE, 700, 620, 56, 0.5)
    pop_text(d, t, T.SWING - 0.05, "BONK!", YEL, 560, 700, 96, 0.6)
    pop_text(d, t, 17.55, "RETURN TO SENDER!", PINK, FW / 2, 520, 44, 1.2)
    if T.MONT0 <= t < T.MONT1:
        k = int((t - T.MONT0) / 0.26)
        pop_text(d, t, T.MONT0 + k * 0.26, "PING!" if k % 2 == 0 else "PONG!", WHITE, 300 + 480 * (k % 2), 430, 50, 0.26)
        txt(d, (FW / 2, 1180), "6 HOURS LATER...", 36, YEL, anchor="ma", stroke=7)
    if 22.0 <= t < 22.8: pop_text(d, t, 22.0, "*RAISES HAND*", (200, 210, 230), FW / 2, 520, 34, 0.8)
    if T.SCRATCH <= t < 26.0:
        txt(d, (FW / 2, 470), ". . .", 70, WHITE, anchor="ma", stroke=8)
        if t > 25.0: txt(d, (FW / 2, 580), "NOBODY CHECKED.", 40, YEL, anchor="ma", stroke=7)
    if 26.0 <= t < 27.6:
        ml = int(1200 * ease(seg(t, T.BAG0, T.BAG1)))
        box(d, 140, 420, 940, 600, (16, 12, 28), GOLD, 7)
        txt(d, (FW / 2, 445), "CATHETER IN", 30, CYAN, anchor="ma", stroke=0)
        txt(d, (FW / 2, 505), f"{ml:,} mL", 64, YEL, anchor="ma", stroke=0)
        if t > T.BAG1: pop_text(d, t, T.BAG1, "+1200 XP", GREEN, FW / 2, 700, 60, 0.6)
    if 27.6 <= t < 30.15:
        p = eob(seg(t, 27.6, 27.9))
        box(d, 80, 420, 80 + 920 * p, 560, (16, 40, 28), GREEN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 445), "SECRET BOSS DEFEATED", 30, GREEN, anchor="ma", stroke=0)
            txt(d, (FW / 2, 500), "FULL BLADDER", 40, WHITE, anchor="ma", stroke=0)
    if 32.75 <= t < 34.1:
        txt(d, (FW / 2, 470), "WHO WRITES", 56, WHITE, anchor="ma", stroke=8)
        txt(d, (FW / 2, 545), "THE DISCHARGE?", 56, PINK, anchor="ma", stroke=8)
    if t >= T.L["n1"] - 0.2:  # ===== end card: the real lesson + CTA =====
        hero_layer_ok = True
        p = eob(seg(t, T.L["n1"] - 0.2, T.L["n1"] + 0.15))
        box(d, 70, 420, 1010, 420 + 470 * p, (16, 12, 28), CYAN, 7)
        if p > 0.9:
            txt(d, (FW / 2, 450), "★ REAL TALK", 30, GOLD, anchor="ma", stroke=0)
            txt(d, (FW / 2, 520), "BELLY PAIN + CONFUSION", 32, WHITE, anchor="ma", stroke=0)
            txt(d, (FW / 2, 570), "IN AN OLDER MAN?", 32, WHITE, anchor="ma", stroke=0)
            txt(d, (FW / 2, 650), "BLADDER SCAN", 50, YEL, anchor="ma", stroke=0)
            txt(d, (FW / 2, 715), "BEFORE THE CT.", 50, YEL, anchor="ma", stroke=0)
            txt(d, (FW / 2, 800), "URINARY RETENTION CAN", 22, (190, 200, 220), anchor="ma", stroke=0)
            txt(d, (FW / 2, 835), "PRESENT AS DELIRIUM.", 22, (190, 200, 220), anchor="ma", stroke=0)
        p2 = eob(seg(t, T.L["n1"] + 1.4, T.L["n1"] + 1.7))
        if p2 > 0:
            box(d, 90, 1010, 90 + 900 * p2, 1180, ORANGE, (20, 10, 5), 7)
            if p2 > 0.9:
                txt(d, (FW / 2, 1040), "SEND THIS TO THE", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1090), "DEPARTMENT THAT", 28, WHITE, anchor="ma", stroke=4)
                txt(d, (FW / 2, 1140), "REFERS EVERYTHING", 28, YEL, anchor="ma", stroke=4)
        p3 = eob(seg(t, T.L["n1"] + 2.3, T.L["n1"] + 2.6))
        if p3 > 0:
            box(d, 190, 1230, 190 + 700 * p3, 1320, (20, 14, 30), GOLD, 6)
            if p3 > 0.9:
                pixel_icon(d, 220, 1250, BOOKMARK, {'y': GOLD}, 8)
                txt(d, (290, 1260), "SAVE FOR NIGHT DUTY", 26, WHITE, stroke=0)
    else:
        captions(d, t)
    hud(d, t)
    if t < T.L["n1"] - 0.2: txt(d, (FW / 2, 1460), "@DRXQUEST", 22, (150, 160, 190), anchor="ma", stroke=3)
    if t >= T.L["n1"] - 0.2:
        a = np.zeros((AH, AW, 3), np.uint8); draw_hero(a, 76, 236, 2, t, cheer=True); m = a.any(-1)
        img.alpha_composite(Image.fromarray(np.dstack([a, (m * 255).astype(np.uint8)]), "RGBA").resize((FW, FH), Image.NEAREST))
    img = img.convert("RGB")
    sh = 0
    for tt, a_ in ((T.KICK, 14), (17.5, 16), (T.SWING, 18), (T.SCRATCH, 10), (0.0, 8)):
        if tt <= t < tt + 0.25: sh = a_
    for i in range(8):
        tt = T.MONT0 + i * 0.3
        if tt <= t < tt + 0.08: sh = 9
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
