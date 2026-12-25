# original chiptune bed + SFX + VO mix for an episode (all synthesized)
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import build, W
EP = sys.argv[1]; OUT = sys.argv[2]; ED = f"{W}/ep/{EP}"
cfg, lines, ENV, SEGS, END = build(EP)
SR = 48000; N = int(END * SR) + 1
mus = np.zeros(N); sfx = np.zeros(N); vo = np.zeros(N); rng = np.random.default_rng(11)
def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, start, x, g=1.0):
    i = int(start * SR); j = min(N, i + len(x))
    if i < N and j > i: buf[i:j] += x[:j - i] * g
def env(n, a=0.004, r=0.06):
    e = np.ones(n); ai = min(n, max(1, int(a * SR))); ri = min(n, max(1, int(r * SR))); e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e
def sq(f, d, duty=0.5): ph = (f * t_(d)) % 1; return np.where(ph < duty, 1.0, -1.0)
def tri(f, d): t = t_(d); return 2 * np.abs(2 * ((f * t) % 1) - 1) - 1
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, a=0.1):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def nf(n): return 440 * 2 ** ((n - 69) / 12)
def bell(n): return np.sin(np.linspace(0, np.pi, n))
def pluck(n_, d): x = sq(nf(n_), d, 0.25) * np.exp(-t_(d) * 14); return x * env(len(x), r=0.01)
def sweep(f0, f1, d): t = t_(d); f = f0 + (f1 - f0) * t / d; return np.sin(2 * np.pi * np.cumsum(f) / SR)
KICK = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t_(0.12) * 25) + 45) / SR) * np.exp(-t_(0.12) * 20)
SNARE = lp(noise(0.08), 0.5) * np.exp(-t_(0.08) * 30); HAT = (noise(0.02) - lp(noise(0.02), 0.3)) * np.exp(-t_(0.02) * 120)
def bounce(t0, t1, bpm, bass, mel, g=1.0):
    st = 60 / bpm / 2; t = t0; k = 0
    while t < t1:
        b = bass[(k // 8) % len(bass)]
        if k % 2 == 0: add(mus, t, tri(nf(b if k % 4 == 0 else b + 7), st * 0.8) * env(int(st * 0.8 * SR), r=0.03), 0.34 * g)
        m = mel[k % len(mel)]
        if m: add(mus, t, pluck(m, st * 0.9), 0.1 * g)
        if k % 4 == 0: add(mus, t, KICK, 0.3 * g)
        if k % 4 == 2: add(mus, t, SNARE, 0.15 * g)
        add(mus, t, HAT, 0.05 * g); t += st; k += 1
MEL = [76, 0, 79, 0, 83, 79, 76, 0, 78, 0, 81, 0, 79, 78, 76, 0, 74, 0, 78, 0, 83, 0, 78, 0, 76, 79, 83, 88, 83, 0, 0, 0]
# find the hero / twist moment: first card start; music lifts at the last two line segments
card_t = next((s["t0"] for s in SEGS if s["type"] == "card"), None)
if card_t is None: card_t = END if cfg.get("simple") else next(s["t0"] for s in SEGS if s.get("clock"))
bounce(0.0, card_t - 0.05, 124, [40, 45, 36, 43], MEL, 0.85)
if cfg.get("simple"): pass
elif cfg.get("night"):
    cta_t = next(s["t0"] for s in SEGS if s["type"] == "cta"); react_t = next(s["t0"] for s in SEGS if s["type"] == "react")
    bounce(card_t, react_t - 0.05, 100, [40, 40, 40, 40], [0] * 8, 0.3)
    bounce(cta_t, END, 124, [40, 45, 36, 43], MEL, 0.9)
else: bounce(card_t, END, 100, [40, 45, 47, 40], [76, 0, 0, 79, 0, 0, 83, 0, 0, 0, 81, 0, 79, 0, 0, 0], 0.55)
mus[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
def whoosh(d=0.26):
    n = int(d * SR); x = noise(d); y = np.zeros(n); s = 0; k = np.linspace(0.02, 0.35, n)
    for i in range(n): s += k[i] * (x[i] - s); y[i] = s
    return y * bell(n) * 2.2
WH = whoosh()
def ding(): return sum(np.sin(2 * np.pi * f * t_(0.6)) * a for f, a in ((1568, 1), (2093, 0.5), (3136, 0.25))) * np.exp(-t_(0.6) * 6)
def scratch():
    d = 0.45; t = t_(d); return (noise(d) - lp(noise(d), 0.15)) * np.abs(np.sin(2 * np.pi * 5 * t)) * np.exp(-t * 3) + sweep(900, 200, d) * 0.4 * np.exp(-t * 4)
def thud(): d = 0.2; t = t_(d); return np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 8) + 38) / SR) * np.exp(-t * 18)
def mbeep(f=880, d=0.09): return np.sin(2 * np.pi * f * t_(d)) * env(int(d * SR), 0.003, 0.02)
prev = None
for s in SEGS:
    shot = s.get("shot") or s["type"]
    if s["t0"] > 0 and shot != prev: add(sfx, s["t0"] - 0.18, WH, 0.13); add(sfx, s["t0"], thud(), 0.2)
    prev = shot
    if s["type"] == "line" and s.get("sfx") == "ding": add(sfx, s["vo_end"] - 0.1, ding(), 0.16)
    if s["type"] == "line" and s.get("sfx") == "scratch": add(sfx, s["t0"] - 0.05, scratch(), 0.3)
    if s["type"] == "react": add(sfx, s["t0"], scratch(), 0.26)
    if s["type"] == "grid": add(sfx, s["t0"], thud(), 0.5)
    if s["type"] == "card":
        for i, n_ in enumerate([76, 79, 83, 88]): add(sfx, s["t0"] + i * 0.07, sq(nf(n_), 0.13, 0.25) * env(int(0.13 * SR), r=0.08), 0.07)
        for i in range(len(s["card"]["rows"])): add(sfx, s["t0"] + 0.3 + i * 0.32, pluck(88 + i * 2, 0.12), 0.12)
    if s["type"] == "cta": add(sfx, s["t0"], ding(), 0.12)
    if s["type"] == "line" and s["shot"] == "mon":
        t = 0.05
        while t < s["t1"]: add(sfx, t, np.concatenate([mbeep(980, 0.1), np.zeros(int(0.05 * SR)), mbeep(980, 0.1)]), 0.09); t += 0.45
for s in SEGS:
    if s.get("hook"):
        for i, n_ in enumerate((88, 95)): add(sfx, 0.02 + i * 0.11, ding() * np.exp(-t_(0.6) * 4), 0.08)
        add(sfx, 0.0, thud(), 0.45)
    if s.get("clock") and not cfg.get("simple"):
        t = s["t0"]
        while t < s["t1"]: add(sfx, t, mbeep(1600, 0.02), 0.12); t += 0.5
    if s["type"] == "cta" and cfg.get("night"):
        for dt in (0.0, 0.4, 0.9, 1.35, 1.7):
            add(sfx, s["t0"] + dt, lp(noise(0.5), 0.25) * np.exp(-t_(0.5) * 9), 0.5); add(sfx, s["t0"] + dt + 0.04, (noise(0.4) - lp(noise(0.4), 0.4)) * (rng.uniform(0, 1, int(0.4 * SR)) > 0.985) * np.exp(-t_(0.4) * 6), 0.5)
for s in SEGS:
    if s["type"] != "line": continue
    x, sr = sf.read(f"{ED}/vo/{s['k']}.wav", dtype="float64")
    if x.ndim > 1: x = x.mean(1)
    n2 = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n2), np.arange(len(x)), x); x = x / (np.abs(x).max() + 1e-9)
    add(vo, s["t0"], x, 0.9)
win = int(0.12 * SR); venv = np.convolve(np.abs(vo), np.ones(win) / win, mode="same")
duck = 1 - 0.6 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1); duck = np.convolve(duck, np.ones(win) / win, mode="same")
mix = mus * 0.5 * duck + sfx * 0.85 + vo
mix = np.tanh(mix * 1.1) * 0.92
sf.write(OUT, np.stack([mix, mix], 1).astype(np.float32), SR); print("audio", OUT, round(len(mix) / SR, 2))
