# Short-format skits (NBM samosa / rakhi cuff): original chiptune score + SFX + multi-voice VO mix (all synthesized, no third-party audio)
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
W_ = sys.argv[1]; OUT = sys.argv[2]
SR = 48000; N = int(END * SR)
mus = np.zeros(N); sfx = np.zeros(N); vo = np.zeros(N)
rng = np.random.default_rng(7)
def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, start, x, g=1.0):
    i = int(start * SR); j = min(N, i + len(x))
    if i < 0: x = x[-i:]; j = min(N, len(x)); i = 0
    if i < N and j > i: buf[i:j] += x[:j - i] * g
def env(n, a=0.004, r=0.06):
    e = np.ones(n); ai = min(n, max(1, int(a * SR))); ri = min(n, max(1, int(r * SR)))
    e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e
def sq(f, d, duty=0.5):
    t = t_(d); ph = (f * t) % 1; return np.where(ph < duty, 1.0, -1.0)
def tri(f, d):
    t = t_(d); return 2 * np.abs(2 * ((f * t) % 1) - 1) - 1
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, a=0.1):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def nf(n): return 440 * 2 ** ((n - 69) / 12)
def bell(n): return np.sin(np.linspace(0, np.pi, n))
def pluck(n_, d, g=1.0):
    x = sq(nf(n_), d, 0.25) * np.exp(-t_(d) * 14); return x * env(len(x), r=0.01) * g
def sweep(f0, f1, d):
    t = t_(d); f = f0 + (f1 - f0) * t / d; return np.sin(2 * np.pi * np.cumsum(f) / SR)
def bounce(t0, t1, bpm, bass, mel, g=1.0, drums=True):
    st = 60 / bpm / 2; t = t0; k = 0
    while t < t1:
        bar = (k // 8) % len(bass); b = bass[bar]
        if k % 2 == 0: add(mus, t, tri(nf(b if k % 4 == 0 else b + 7), st * 0.8) * env(int(st * 0.8 * SR), r=0.03), 0.36 * g)
        m = mel[k % len(mel)]
        if m: add(mus, t, pluck(m, st * 0.9), 0.11 * g)
        if drums:
            if k % 4 == 0: add(mus, t, np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t_(0.12) * 25) + 45) / SR) * np.exp(-t_(0.12) * 20), 0.32 * g)
            if k % 4 == 2: add(mus, t, lp(noise(0.08), 0.5) * np.exp(-t_(0.08) * 30), 0.16 * g)
            add(mus, t, (noise(0.02) - lp(noise(0.02), 0.3)) * np.exp(-t_(0.02) * 120), 0.05 * g)
        t += st; k += 1
def thud(g=1.0):
    d = 0.2; t = t_(d); return np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 8) + 38) / SR) * np.exp(-t * 18) * g + lp(noise(d), 0.3) * np.exp(-t * 40) * 0.6 * g
def whoosh(d=0.3, up=True):
    n = int(d * SR); x = noise(d); k = np.linspace(0.02, 0.35, n) if up else np.linspace(0.35, 0.02, n)
    y = np.zeros(n); s = 0
    for i in range(0, n, 64):
        seg_ = x[i:i + 64]; a = k[i]; o = np.empty_like(seg_)
        for j, v in enumerate(seg_): s += a * (v - s); o[j] = s
        y[i:i + 64] = o
    return y * bell(n) * 2.2
def tink(): return (np.sin(2 * np.pi * 2900 * t_(0.25)) + 0.5 * np.sin(2 * np.pi * 4370 * t_(0.25))) * np.exp(-t_(0.25) * 22)
def boing(d=0.5): t = t_(d); return np.sin(2 * np.pi * np.cumsum(220 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)) / SR) * np.exp(-t * 5)
def beep(f, d, g): return sq(f, d, 0.5) * env(int(d * SR), r=0.02) * g
def munch(t0): add(sfx, t0, lp(noise(0.12), 0.35) * np.exp(-t_(0.12) * 25), 0.2)
def scratch(t0):
    d = 0.45; t = t_(d)
    add(sfx, t0, (noise(d) - lp(noise(d), 0.15)) * np.abs(np.sin(2 * np.pi * 5 * t)) * np.exp(-t * 3) + sweep(900, 200, d) * 0.4 * np.exp(-t * 4), 0.3)
def win_arp(t0, g=0.08):
    for i, n_ in enumerate([74, 78, 81, 86, 90, 93, 98]): add(sfx, t0 + i * 0.06, sq(nf(n_), 0.12, 0.25) * env(int(0.12 * SR), r=0.08), g)
def sad_trombone(t0):
    for i, n_ in enumerate([67, 66, 65]): add(sfx, t0 + i * 0.32, sq(nf(n_), 0.3, 0.5) * env(int(0.3 * SR), r=0.08) * 0.8, 0.06)
    d = 0.9; t = t_(d); add(sfx, t0 + 0.96, np.sign(np.sin(2 * np.pi * np.cumsum(nf(64) * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))) / SR)) * env(int(d * SR), r=0.3), 0.06)

for c in CUTS:
    add(sfx, c - 0.2, whoosh(0.26), 0.14)
    add(sfx, c, np.sin(2 * np.pi * 50 * t_(0.14)) * np.exp(-t_(0.14) * 18), 0.22)
if SKIT == "nbm":
    STAMP = L["a2"] + 0.75
    bounce(0.0, L["a2"] - 0.05, 156, [43, 43, 41, 38], [79, 0, 83, 0, 86, 0, 83, 79, 78, 0, 79, 0, 74, 0, 76, 0], 0.9)
    scratch(L["a2"] - 0.1)
    bounce(L["u2"] - 0.1, L["e1"] - 0.05, 112, [43, 43], [0, 0, 79, 0, 0, 0, 78, 0], 0.6, drums=False)
    bounce(L["e1"], END, 156, [43, 43, 41, 38], [79, 0, 83, 0, 86, 0, 83, 79, 78, 0, 79, 0, 74, 0, 76, 0], 0.75)   # same groove as the top = seamless loop
    for t in np.arange(0.1, 3.0, 0.4): munch(t)
    t = L["e1"]; i = 0
    while t < END:
        if i % 2 == 0: munch(t + 0.15)
        t += 0.55; i += 1
    add(sfx, L["u1"] + 0.3, sq(nf(84), 0.08, 0.5) * env(int(0.08 * SR)), 0.09); add(sfx, L["u1"] + 0.38, sq(nf(91), 0.18, 0.5) * env(int(0.18 * SR)), 0.09)   # reveal ding
    for k in range(5): add(sfx, AUNTYIN + k * 0.16, thud(0.35), 0.5)   # aunty footsteps
    add(sfx, L["w1"] + 0.9, tink(), 0.15)   # tiffin clink
    add(sfx, STAMP, thud(1.3)); add(sfx, STAMP, sq(nf(46), 0.5, 0.5) * env(int(0.5 * SR), r=0.25), 0.06)
    add(sfx, L["u2"] + 0.4, sweep(200, 900, 1.0) * env(int(1.0 * SR), r=0.2), 0.06)   # samosa grows
    add(sfx, L["u2"] + 1.4, boing(0.5), 0.12)
    add(sfx, L["e1"], thud(0.9)); win_arp(L["e1"] + 0.05, 0.06)
else:
    bounce(0.0, PULL - 0.1, 164, [41, 41, 39, 36], [77, 0, 81, 0, 84, 0, 81, 77, 76, 0, 77, 0, 72, 0, 74, 0], 0.9)
    for a0 in np.arange(0.2, FIX, 1.6):   # NIBP high alarm
        for i in range(3): add(sfx, a0 + i * 0.16, beep(nf(86), 0.1, 1), 0.04)
    add(sfx, L["m1"] - 0.45, whoosh(0.4), 0.3); add(sfx, L["m1"], thud(0.8))
    scratch(L["m1"] + 1.15)                                   # "wait..."
    add(sfx, [s for s, n in SHOTS if n == "c_cuff1"][0] + 0.1, boing(0.5), 0.1)
    add(sfx, PULL, boing(0.6), 0.14); add(sfx, PULL, (noise(0.25) - lp(noise(0.25), 0.4)) * bell(int(0.25 * SR)), 0.12)   # velcro rip
    sad_trombone(L["u1"] + DUR["u1"] + 0.05)
    for k in range(int((FIXED - FIX) / 0.05)): add(sfx, FIX + k * 0.05, sq(nf(84 + (k % 3) * 2), 0.03, 0.5) * env(int(0.03 * SR)), 0.045)
    add(sfx, FIX - 0.3, (noise(0.3) - lp(noise(0.3), 0.4)) * bell(int(0.3 * SR)), 0.1)   # velcro on
    win_arp(FIXED); add(sfx, FIXED, thud(0.6))
    for i in range(10): add(sfx, FIXED + 0.2 + i * 0.09, np.sin(2 * np.pi * nf(96 + (i * 5) % 12) * t_(0.3)) * np.exp(-t_(0.3) * 10), 0.05)
    bounce(FIXED - 0.05, L["e1"], 128, [41, 46], [89, 0, 84, 0, 81, 84, 89, 0], 0.55, drums=False)
    bounce(L["e1"], END, 110, [41, 46, 48, 41], [77, 0, 81, 0, 84, 0, 81, 0, 82, 0, 81, 0, 79, 0, 77, 0], 0.75)
    add(sfx, TIE, tink(), 0.2); win_arp(TIE + 0.05, 0.05)
mus[-int(0.12 * SR):] *= np.linspace(1, 0.3, int(0.12 * SR))
for k, t0 in L.items():
    x, sr = sf.read(f"{W_}/vo/{k}.wav", dtype="float64")
    if x.ndim > 1: x = x.mean(1)
    n2 = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n2), np.arange(len(x)), x)
    add(vo, t0, x / (np.abs(x).max() + 1e-9), 0.9)
vabs = np.abs(vo); win = int(0.12 * SR)
venv = np.convolve(vabs, np.ones(win) / win, mode="same")
duck = 1 - 0.62 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(win) / win, mode="same")
mix = mus * 0.55 * duck + sfx * 0.85 * (1 - 0.3 * (1 - duck)) + vo * 1.0
mix = np.tanh(mix * 1.1) * 0.92
sf.write(OUT, np.stack([mix, mix], 1).astype(np.float32), SR)
print("audio", OUT, round(len(mix) / SR, 2), "s peak", round(np.abs(mix).max(), 3))
