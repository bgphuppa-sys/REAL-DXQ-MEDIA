# ---------- plate ----------
FRAMES = os.environ.get("FRAMES", SK + "/frames")
_yy, _xx = np.mgrid[0:FH, 0:FW]
VIG = np.clip(1.12 - 0.55 * np.sqrt(((_xx - FW / 2) / FW) ** 2 + ((_yy - FH / 2) / FH) ** 2) ** 1.5 * 1.6, 0.62, 1.0)[..., None].astype(np.float32)
_cache = {}
def plate(t):
    f = bframe(t)
    if f not in _cache:
        fp = f"{FRAMES}/{f:04d}.png"
        if not os.path.exists(fp):
            import glob
            alts = sorted(glob.glob(FRAMES + "/*.png"), key=lambda p: abs((int(p[-8:-4]) - 1) / 15 - t)); fp = alts[0]
        im = Image.open(fp).convert("RGB").resize((FW, FH), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.25, 0, 1)        # saturation
        a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1) ** 1.08                          # contrast
        _cache.clear(); _cache[f] = a * 255 * VIG
    return _cache[f]
