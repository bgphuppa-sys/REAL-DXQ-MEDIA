# ---------- captions: script words timed by ASR ----------
CTAG = {}
CAPS = []
for k, (who_, _, _, text) in LINES.items():
    if k in ("z1",): continue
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
