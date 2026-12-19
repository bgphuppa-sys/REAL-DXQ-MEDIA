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

