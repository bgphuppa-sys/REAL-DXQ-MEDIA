# "THE NUMBERS LIE" skits: original chiptune score + SFX + multi-voice VO mix (all synthesized, no third-party audio)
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
def sq(f, d, duty=0.5, vib=0):
    t = t_(d); ph = (f * t + (vib * np.sin(2 * np.pi * 6 * t) if vib else 0)) % 1
    return np.where(ph < duty, 1.0, -1.0)
def tri(f, d):
    t = t_(d); return 2 * np.abs(2 * ((f * t) % 1) - 1) - 1
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, a=0.1):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def nf(n): return 440 * 2 ** ((n - 69) / 12)
def bell(n): return np.sin(np.linspace(0, np.pi, n))
def pluck(n_, d, g=1.0):  # staccato "pizzicato" square with fast decay
    x = sq(nf(n_), d, 0.25) * np.exp(-t_(d) * 14); return x * env(len(x), r=0.01) * g
def sweep(f0, f1, d):
    t = t_(d); f = f0 + (f1 - f0) * t / d; return np.sin(2 * np.pi * np.cumsum(f) / SR)

# ---------------- music ----------------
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
SP = SKIT == "spo2"; R0 = [s for s, n in SHOTS if n == "c_monitor2"][0]; E0 = [s for s, n in SHOTS if n == "c_end"][0]
MEDIN, SPECIN = L["m1"] - 0.45, L["a1"] - 0.55
if SP: bounce(0.0, Q0, 164, [41, 41, 39, 36], [77, 0, 81, 0, 84, 0, 81, 77, 76, 0, 77, 0, 72, 0, 74, 0], 0.9)
else:  bounce(0.0, Q0, 164, [36, 36, 39, 34], [72, 0, 75, 0, 79, 0, 75, 72, 70, 0, 72, 0, 67, 0, 70, 0], 0.9)
for k in range(int((Q1 - Q0) / 0.5)):  # quiz: clock tick-tock + heartbeat bass
    add(mus, Q0 + 0.25 + k * 0.5, (noise(0.02) - lp(noise(0.02), 0.3)) * np.exp(-t_(0.02) * 150), 0.5 if k % 2 == 0 else 0.35)
    if k % 2 == 0: add(mus, Q0 + 0.25 + k * 0.5, np.sin(2 * np.pi * 55 * t_(0.25)) * np.exp(-t_(0.25) * 9), 0.45)
bounce(Q1, SCRATCH - 0.05, 120, [41, 41], [0, 0, 77, 0, 0, 0, 76, 0], 0.55, drums=False)
add(mus, SCRATCH + 0.4, lp(noise(L["m2"] - SCRATCH - 0.4), 0.02) * 3, 0.05)
bounce(L["m2"], FIX, 140, [41, 41], [0, 77, 0, 77, 0, 77, 0, 77], 0.5, drums=True)
d = FIXED - FIX
for i, n_ in enumerate([53, 57, 60, 65, 69, 72, 77, 81]):
    add(mus, FIX + i * d / 8, sq(nf(n_), d / 8 * 0.9, 0.5) * env(int(d / 8 * 0.9 * SR)), 0.07)
bounce(FIXED, L["a2"], 128, [41, 46, 48, 41], [89, 0, 84, 0, 81, 84, 89, 0, 91, 0, 89, 0, 88, 0, 89, 0], 0.85)
bounce(L["a2"], E0, 112, [41, 41, 37, 36], [77, 0, 0, 80, 0, 0, 77, 0, 76, 0, 0, 79, 0, 0, 76, 0], 0.85, drums=False)
bounce(E0, END, 120, [41, 46, 48, 41], [77, 0, 81, 0, 84, 0, 81, 0, 82, 0, 81, 0, 79, 0, 77, 0], 0.7)
mus[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))

# ---------------- SFX ----------------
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
def roll(d):  # bed wheels: rumbling low noise with clicks
    t = t_(d); r = lp(noise(d), 0.03) * 5 * (1 + 0.5 * np.sin(2 * np.pi * 18 * t)); return r * bell(len(t))
def tink(): return (np.sin(2 * np.pi * 2900 * t_(0.25)) + 0.5 * np.sin(2 * np.pi * 4370 * t_(0.25))) * np.exp(-t_(0.25) * 22)
def boing(d=0.5): t = t_(d); return np.sin(2 * np.pi * np.cumsum(220 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)) / SR) * np.exp(-t * 5)
for c in CUTS:
    add(sfx, c - 0.2, whoosh(0.26), 0.16)
    add(sfx, c, np.sin(2 * np.pi * 50 * t_(0.14)) * np.exp(-t_(0.14) * 18), 0.25)
def beep(f, d, g):
    return sq(f, d, 0.5) * env(int(d * SR), r=0.02) * g
if SP:   # pulse-ox tone: low pitch for a low sat, plus the triple alarm
    t = 0.0
    while t < Q0:
        add(sfx, t, beep(392, 0.09, 1), 0.035); t += 0.65
    for a0 in np.arange(0.3, Q0, 2.2):
        for i in range(3): add(sfx, a0 + i * 0.18, beep(nf(81), 0.12, 1), 0.04)
    t = Q1
    while t < SCRATCH: add(sfx, t, beep(392, 0.09, 1), 0.035); t += 0.65
    t = FIXED
    while t < FIXED + 3.0: add(sfx, t, beep(880, 0.09, 1), 0.035); t += 0.65
    eat = []; tt = 0.0; k = 0
    while tt < L["u1"] - 0.3:
        if k % 2 == 1: eat.append(tt)
        tt += 0.55; k += 1
    eat += [L["i2"] + 0.4 + 0.5 * i for i in (1, 3, 5)]
    for e in eat: add(sfx, e, lp(noise(0.12), 0.35) * np.exp(-t_(0.12) * 25), 0.18)   # munch
else:    # critical-lab pager + rustling newspaper
    for a0 in np.arange(0.3, Q0, 2.0):
        for i in range(4): add(sfx, a0 + i * 0.12, beep(2100, 0.07, 1), 0.03)
    for a0 in np.arange(Q1, SCRATCH, 2.0):
        for i in range(4): add(sfx, a0 + i * 0.12, beep(2100, 0.07, 1), 0.02)
    for a0 in (0.6, 2.2, 3.8, 5.4, 7.0, 8.6, 10.2, L["u1"] - 0.2):
        add(sfx, a0, (noise(0.25) - lp(noise(0.25), 0.4)) * bell(int(0.25 * SR)), 0.07)
for s0 in [L["m1"] + 0.2, L["a1"] + 1.1, L["a2"] + 1.9]: add(sfx, s0 + 0.1, thud(), 0.6)
add(sfx, MEDIN, whoosh(0.4), 0.3); add(sfx, L["m1"], thud(0.8))
add(sfx, SPECIN, roll(0.6), 0.3); add(sfx, SPECIN, boing(0.5) * 0.4, 0.06)
t = t_(0.5); add(sfx, SPECIN, np.sin(2 * np.pi * np.cumsum(2400 + 500 * np.sin(2 * np.pi * 11 * t)) / SR) * bell(len(t)), 0.03)  # squeaky wheel
if SP: add(sfx, L["a1"] + 1.1, tink(), 0.2)   # blade click
d = 0.5; add(sfx, Q0, sweep(900, 60, d) * np.exp(-t_(d) * 3), 0.2); add(sfx, Q0, thud(1.3))
for i, t0 in enumerate(OPT_T): add(sfx, t0, sq(nf(72 + 4 * i), 0.08, 0.5) * env(int(0.08 * SR)), 0.07)
for i, c in enumerate(CD): add(sfx, c, sq(nf(84 if i < 2 else 91), 0.12, 0.5) * env(int(0.12 * SR)), 0.12)
add(sfx, R0 + 0.3, thud(1.0)); add(sfx, R0 + 0.3, sq(nf(58), 0.5, 0.5) * env(int(0.5 * SR), r=0.2), 0.05)
d = 0.45; t = t_(d)
add(sfx, SCRATCH, (noise(d) - lp(noise(d), 0.15)) * np.abs(np.sin(2 * np.pi * 5 * t)) * np.exp(-t * 3) + sweep(900, 200, d) * 0.4 * np.exp(-t * 4), 0.3)
for k in range(int((FIXED - FIX) / 0.05)): add(sfx, FIX + k * 0.05, sq(nf(84 + (k % 3) * 2), 0.03, 0.5) * env(int(0.03 * SR)), 0.045)
for i, n_ in enumerate([74, 78, 81, 86, 90, 93, 98]): add(sfx, FIXED + i * 0.06, sq(nf(n_), 0.12, 0.25) * env(int(0.12 * SR), r=0.08), 0.08)
add(sfx, FIXED, thud(0.6))
for i in range(10): add(sfx, FIXED + 0.2 + i * 0.09, np.sin(2 * np.pi * nf(96 + (i * 5) % 12) * t_(0.3)) * np.exp(-t_(0.3) * 10), 0.05)
add(sfx, L["a2"] + 1.5, whoosh(0.3, False), 0.2); add(sfx, L["a2"] + 0.3, roll(1.0), 0.2)
add(sfx, E0, thud(0.9))
for i, n_ in enumerate([74, 78, 81, 86]): add(sfx, E0 + 0.05 + i * 0.08, sq(nf(n_), 0.15, 0.25) * env(int(0.15 * SR), r=0.1), 0.07)
add(sfx, L["e1"] + 2.35, sq(nf(91), 0.1, 0.25) * env(int(0.1 * SR)), 0.06)

# ---------------- VO ----------------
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
