# compositor: stills -> 1080x1920 30 fps edit with lip-sync, punch-ins, chips, captions, answer card, CTA (original graphics)
import sys, os, json, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import build, W
from caps import CAPS, ROLE
EP = sys.argv[1]; OUT = sys.argv[2]; PREV = sys.argv[3] if len(sys.argv) > 3 else None
ED = f"{W}/ep/{EP}"; cfg, lines, ENV, SEGS, END = build(EP)
WORDS = json.load(open(f"{ED}/vo/words.json"))
FPS = 30; WD, HT = 1080, 1920
IF = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(IF + n, s)
BLACK = lambda s: font("Inter-Black.otf", s); XB = lambda s: font("Inter-ExtraBold.otf", s); BOLD = lambda s: font("Inter-Bold.otf", s)
YEL = (255, 212, 0); WHITE = (255, 255, 255); INK = (12, 12, 16); RED = (226, 30, 40)
KEY = set(cfg["words"])
_cache = {}
def still(name):
    if name not in _cache:
        p = f"{ED}/stills/{name}.png"
        im = Image.open(p).convert("RGB").resize((WD, HT), Image.LANCZOS)
        im = ImageEnhance.Color(im).enhance(1.3 if name.startswith("mon") else 1.18); _cache[name] = ImageEnhance.Contrast(im).enhance(1.06)
    return _cache[name]
def zoomed(im, z, dx=0, dy=0, cy=0.42):
    cw, ch = WD / z, HT / z; cx = WD / 2 + dx; cyy = HT * cy + (HT / 2 - HT * cy) * (1 - 1 / z) * 0 + dy
    x0 = min(max(cx - cw / 2, 0), WD - cw); y0 = min(max(cyy - ch * cy, 0), HT - ch)
    return im.resize((WD, HT), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
# ---------- captions: script text timed over the spoken span ----------
def weight(w):
    d = sum(c.isdigit() for c in w); return max(2, len(w.strip(".,!?")) + d * 3 + (4 if "/" in w else 0) + (6 if "%" in w else 0))
CHUNKS = {}
for k in lines:
    ws = WORDS.get(k) or []; a = ws[0][1] if ws else 0.05; b = ws[-1][2] if ws else 1.0
    toks = (CAPS[EP][k] if EP in CAPS else lines[k][4]).split(); wt = [weight(x) for x in toks]; tot = sum(wt); t = a; timed = []
    for x, w_ in zip(toks, wt): timed.append((x, t)); t += (b - a) * w_ / tot
    ch = []; cur = []
    for x, t0 in timed:
        cur.append((x, t0))
        if len(cur) == 2 or x[-1] in ".?!," or len(x) > 11: ch.append(cur); cur = []
    if cur: ch.append(cur)
    CHUNKS[k] = [(c[0][1], c) for c in ch]
def iskey(w):
    s = w.lower().strip(".,!?'\"").replace("'s", "")
    return any(c.isdigit() for c in s) or s in KEY or w.lower().strip(".,!?") in KEY
def stroke_text(d, xy, s, f, fill, sw=10, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=INK)
def caption(d, k, tl, y=1135):
    cur = None
    for t0, c in CHUNKS[k]:
        if tl >= t0 - 0.03: cur = c
    if not cur: return
    words = [w for w, _ in cur]; up = [w.upper() for w in words]
    sz = 118
    while True:
        f = BLACK(sz); wid = sum(d.textlength(u + " ", font=f) for u in up)
        if wid < 980 or sz < 60: break
        sz -= 6
    x = WD / 2 - wid / 2 + d.textlength(" ", font=f) / 2
    pop = min(1, (tl - cur[0][1] + 0.03) / 0.08)
    for w, u in zip(words, up):
        lw = d.textlength(u, font=f)
        stroke_text(d, (x + lw / 2, y + (1 - pop) * 14), u, f, YEL if iskey(w) else WHITE, 11)
        x += d.textlength(u + " ", font=f)
def chip(d, who, y=1010, label=None):
    name, col = ROLE[who]; name = label or name; f = XB(36); w = d.textlength(name, font=f) + 44
    d.rounded_rectangle((WD / 2 - w / 2, y, WD / 2 + w / 2, y + 52), 12, fill=col, outline=WHITE, width=3)
    d.text((WD / 2, y + 27), name, font=f, fill=WHITE, anchor="mm")
def topbar(d):
    a, b = cfg["title"]; sz = 40
    while True:
        f = BLACK(sz); w = d.textlength(a, font=f) + d.textlength(b, font=f)
        if w < 1010 or sz < 24: break
        sz -= 2
    d.rectangle((0, 238, WD, 304), fill=YEL); d.line((0, 238, WD, 238), fill=INK, width=4); d.line((0, 304, WD, 304), fill=INK, width=4)
    x = WD / 2 - w / 2; d.text((x, 272), a, font=f, fill=RED, anchor="lm"); d.text((x + d.textlength(a, font=f), 272), b, font=f, fill=INK, anchor="lm")
# ---------- answer card ----------
def card(im, c, tl, dur):
    d = ImageDraw.Draw(im); rows = c["rows"]; n = len(rows); rh = 132 if n <= 4 else 118
    top = 470; h = 150 + n * rh + (90 if c.get("foot") else 20); a = min(1, tl / 0.18)
    y0 = top + (1 - a) * 60
    d.rounded_rectangle((60, y0, WD - 60, y0 + h), 34, fill=(14, 22, 38), outline=YEL, width=6)
    f = BLACK(58 if len(c["title"]) < 20 else 50); d.text((WD / 2, y0 + 78), c["title"], font=f, fill=YEL, anchor="mm")
    for i, (lab, ans) in enumerate(rows):
        ta = 0.3 + i * 0.32
        if tl < ta: continue
        p = min(1, (tl - ta) / 0.15); y = y0 + 150 + i * rh; xo = (1 - p) * 40
        d.text((110 + xo, y + 26), lab, font=BOLD(36), fill=(150, 175, 205), anchor="lm")
        fa = BLACK(52)
        while d.textlength(ans, font=fa) > 850: fa = BLACK(fa.size - 4)
        d.text((110 + xo, y + 80), ans, font=fa, fill=WHITE if i else (110, 240, 160), anchor="lm")
        if i < n - 1: d.line((110, y + rh - 6, WD - 110, y + rh - 6), fill=(40, 56, 84), width=2)
    if c.get("foot") and tl > 0.3 + n * 0.32:
        d.text((WD / 2, y0 + h - 50), c["foot"], font=BOLD(27), fill=(255, 220, 120), anchor="mm")
    d.text((WD / 2, 1640), "Educational skit · not medical advice · AI voices", font=BOLD(26), fill=(210, 215, 225), anchor="mm")
def fireworks(d, tl):
    for i, (cx, cy, col, t0) in enumerate(((200, 520, (255, 90, 140), 0.0), (870, 640, (255, 215, 70), 0.4), (300, 860, (90, 230, 255), 0.9), (850, 420, (130, 255, 140), 1.35))):
        a = tl - t0
        if not 0 <= a < 1.0: continue
        r = 190 * (1 - (1 - a) ** 3); sz = 9 * (1 - a) + 2
        for k in range(20):
            ang = k / 20 * 6.283
            for q in (0.65, 1.0):
                x = cx + math.cos(ang) * r * q; y = cy + math.sin(ang) * r * q + 90 * a * a
                d.rectangle((x - sz, y - sz, x + sz, y + sz), fill=col)
# ---------- frame ----------
_bgcache = {}
def last_plate(si):
    for s in reversed(SEGS[:si]):
        if s["type"] == "line" and s["shot"] in ROLE: return f"{s['shot']}_{s['pose']}_{s['v']}"
        if s["type"] == "react": return f"{s['shot']}_{s['pose']}_{s['v']}"
    return "mon_-_c"
def frame(t):
    si = max(i for i, s in enumerate(SEGS) if s["t0"] <= t + 1e-6) if t >= 0 else 0; s = SEGS[si]
    tl = t - s["t0"]; dur = s["t1"] - s["t0"]; p = tl / dur
    punch = 0.07 * max(0, 1 - tl / 0.14); rng = random.Random(int(t * 30))
    if s["type"] == "line":
        nm = None
        if s.get("insert") and s["insert"][1] <= tl < s["insert"][2]: nm = f"{s['insert'][0]}_-_c"
        elif s["shot"] not in ROLE: nm = f"{s['shot']}_-_c"
        else:
            v = s["v"]
            if t < s["vo_end"]:
                e = ENV[s["k"]]; i = int(tl * 15)
                if i < len(e) and e[i] > 0.22: v = s.get("open") or "o"
            elif s.get("v2"): v = s["v2"]
            if s.get("hook") and tl < 0.4: v = s.get("open") or v
            if s.get("nod") and v != "o" and int(t * 6) % 2: v = "n"
            nm = f"{s['shot']}_{s['pose']}_{v}"
        im = zoomed(still(nm), 1.0 + 0.05 * p + punch)
        ins = nm.endswith('_-_c'); d = ImageDraw.Draw(im)
        if s.get("hook"):
            d.rectangle((0, 200, WD, 424), fill=YEL); d.line((0, 200, WD, 200), fill=INK, width=6); d.line((0, 424, WD, 424), fill=INK, width=6)
            for txt, yy, col in zip(cfg.get("hook") or ["POV: THE 31ST NIGHT", "ROSTER JUST DROPPED"], (262, 360), (INK, RED)):
                f = BLACK(84)
                while d.textlength(txt, font=f) > 1020: f = BLACK(f.size - 4)
                d.text((WD / 2, yy), txt, font=f, fill=col, anchor="mm")
        else: topbar(d)
        if s.get("clock"):
            f = BLACK(64); w = d.textlength(s["clock"], font=f) + 70
            gc = (60, 220, 120) if s.get("clockcol") == "g" else RED
            d.rounded_rectangle((WD / 2 - w / 2, 1300, WD / 2 + w / 2, 1400), 18, fill=(12, 6, 8), outline=gc, width=6)
            d.text((WD / 2, 1350), s["clock"], font=f, fill=gc if s.get("clockcol") == "g" else (255, 70, 70), anchor="mm")
        duck = s["pose"] == "duck"
        chip(d, s["who"], 1390 if ins else (450 if duck else 1010), cfg.get("chips", {}).get(s["who"])); caption(d, s["k"], tl, 1515 if ins else (580 if duck else 1135))
        return im
    if s["type"] == "react":
        sh = 16 * max(0, 1 - tl / 0.35)
        im = zoomed(still(f"{s['shot']}_{s['pose']}_{s['v']}"), 1.12 + 0.05 * p, rng.uniform(-sh, sh), rng.uniform(-sh, sh))
        d = ImageDraw.Draw(im); topbar(d); stroke_text(d, (WD / 2, 1135), "...", BLACK(130), WHITE, 11); return im
    if s["type"] == "grid":
        im = Image.new("RGB", (WD, HT), (20, 20, 26)); n = len(s["roles"])
        for i, r in enumerate(s["roles"]):
            src = still(f"{r}_idle_x"); crop = src.crop((140, 260, 940, 1060)).resize((540, 540), Image.LANCZOS)
            if tl < 0.08 * i: continue
            im.paste(crop, ((i % 2) * 540, 340 + (i // 2) * 540))
        d = ImageDraw.Draw(im); topbar(d)
        d.rounded_rectangle((90, 1500, 990, 1640), 24, fill=RED); d.text((WD / 2, 1570), "NOBODY READ THE DRUG CHART", font=BLACK(50), fill=WHITE, anchor="mm")
        return im
    if s["type"] == "card":
        key = last_plate(si)
        if key not in _bgcache:
            _bgcache[key] = Image.eval(still(key).filter(ImageFilter.GaussianBlur(22)), lambda v: int(v * 0.42))
        im = _bgcache[key].copy(); d = ImageDraw.Draw(im); topbar(d); card(im, s["card"], tl, dur); return im
    if s["type"] == "cta":
        im = zoomed(still(f"{s['shot']}_{s['pose']}_{s['v']}"), 1.06 + 0.04 * p)
        ov = Image.new("L", (WD, HT), 0); od = ImageDraw.Draw(ov)
        for y in range(900, HT): od.line((0, y, WD, y), fill=int(min(200, (y - 900) * 0.5)))
        im = Image.composite(Image.new("RGB", (WD, HT), (0, 0, 0)), im, ov); d = ImageDraw.Draw(im); topbar(d)
        words = s["text"].split(); mid = (len(words) + 1) // 2
        l1, l2 = s["text"].split("|") if "|" in s["text"] else (" ".join(words[:mid]), " ".join(words[mid:])); a = min(1, tl / 0.15)
        f = BLACK(92)
        while max(d.textlength(l1, font=f), d.textlength(l2, font=f)) > 990: f = BLACK(f.size - 4)
        stroke_text(d, (WD / 2, 1110 + (1 - a) * 30), l1, f, WHITE, 11); stroke_text(d, (WD / 2, 1110 + f.size * 1.08 + (1 - a) * 30), l2, f, YEL, 11)
        if tl > 0.45: stroke_text(d, (WD / 2, 1420), s.get("sub") or "SAVE THIS FOR YOUR NEXT SHIFT", BLACK(46), WHITE, 7)
        if cfg.get("night"): fireworks(d, tl)
        return im
def main():
    if PREV:
        for tt in [float(x) for x in PREV.split(",")]: frame(tt).save(f"{OUT}/p_{tt:05.2f}.png")
        return
    n = int(round(END * FPS))
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WD}x{HT}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for i in range(n): pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print("video", OUT, n, "frames")
main()
