# DrXQuest 3D tension-pneumo reel compositor: Blender frames (720x1280 @24) -> bloom + upscale -> 1080x1920 @30 with game HUD overlays.
import sys, os, json, math, random, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PERI = "/tmp/claude-0/s/393412763646/scratchpad/peri"
BL = "/tmp/claude-0/s/393412763646/scratchpad/ptx"
CV = BL
sys.path.insert(0, CV + "/src")
# reuse the pixel reel's UI helpers (fonts, HUD, captions, boxes, sprites): exec its source up to the frame() section
_src = open(PERI + "/src/render.py").read().split("# ---------- frame ----------")[0]
_argv = sys.argv; sys.argv = ["x", CV, "/dev/null"]
exec(compile(_src, "render_helpers", "exec"), globals())
sys.argv = _argv
OUT = sys.argv[1]
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] else None

PROJ = json.load(open(BL + "/blend/proj.json"))["frames"]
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

