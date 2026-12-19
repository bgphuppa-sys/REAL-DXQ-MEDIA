# Original comedic chiptune score + SFX + multi-voice VO mix for the skit (all synthesized, no third-party audio)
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

BASS = [41, 46, 36, 41]
MEL1 = [77, 0, 81, 0, 84, 81, 77, 0, 79, 0, 82, 0, 81, 79, 77, 0, 76, 0, 79, 0, 84, 0, 79, 0, 77, 81, 84, 89, 84, 0, 0, 0]
MEL2 = [84, 84, 0, 82, 81, 0, 79, 0, 77, 0, 79, 81, 82, 0, 84, 0]
bounce(0.0, 9.55, 140, BASS, MEL1, 0.95)
bounce(9.55, RACE0 - 0.05, 140, [38, 38, 41, 43], [74, 0, 0, 0, 77, 0, 0, 0, 74, 0, 0, 0, 73, 0, 0, 0], 0.6, drums=False)   # on hold
bounce(RACE0, RACE1, 230, [41, 43, 45, 46], MEL2, 1.0)                                                                # race
bounce(RACE1 + 0.3, SCRATCH - 0.05, 128, [41, 40, 38, 36], [0, 0, 77, 0, 0, 0, 76, 0, 0, 0, 74, 0, 0, 0, 72, 0], 0.7, drums=False)
# freeze + quiz: heartbeat and ticking clock
for k in range(int((Q1 - SCRATCH) / 0.75)):
    tt = SCRATCH + 0.5 + k * 0.75
    add(mus, tt, np.sin(2 * np.pi * 52 * t_(0.12)) * np.exp(-t_(0.12) * 25), 0.5); add(mus, tt + 0.18, np.sin(2 * np.pi * 48 * t_(0.12)) * np.exp(-t_(0.12) * 25), 0.35)
for k in range(int((Q1 - Q0) / 0.5)): add(sfx, Q0 + 0.4 + k * 0.5, (noise(0.015) - lp(noise(0.015), 0.3)) * np.exp(-t_(0.015) * 200), 0.3)
add(mus, Q0, sweep(55, 58, Q1 - Q0) * np.minimum(1, t_(Q1 - Q0) / 1.0), 0.08)
for c in CD: add(sfx, c, sq(nf(76), 0.14, 0.5) * env(int(0.14 * SR)), 0.09)
add(sfx, Q1, sq(nf(88), 0.25, 0.5) * env(int(0.25 * SR)), 0.09)
# answer: calm, hopeful arpeggio building to the birth
for k in range(int((BABY - Q1) / 0.25)):
    add(mus, Q1 + 0.1 + k * 0.25, pluck([65, 69, 72, 77][k % 4] + (5 if k >= 12 else 0), 0.24), 0.2)
# birth fanfare, then sneaky pizzicato, then outro
bounce(BABY, L["m3"], 128, [41, 46, 48, 41], [89, 0, 84, 0, 81, 84, 89, 0, 91, 0, 89, 0, 88, 0, 89, 0], 0.85)
bounce(L["m3"], L["n1"] - 0.2, 112, [38, 38, 34, 33], [74, 0, 0, 77, 0, 0, 74, 0, 73, 0, 0, 76, 0, 0, 73, 0], 0.85, drums=False)
bounce(L["n1"] - 0.2, END, 120, [41, 46, 48, 41], [77, 0, 81, 0, 84, 0, 81, 0, 82, 0, 81, 0, 79, 0, 77, 0], 0.65)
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

def ring(d=0.8):
    t = t_(d); return (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t))) * env(len(t), 0.01, 0.05)
def cry(d=0.9, f0=430):
    t = t_(d); f = f0 + 70 * np.sin(np.pi * t / d) + 12 * np.sin(2 * np.pi * 7 * t); ph = np.cumsum(f) / SR
    x = sum(np.sin(2 * np.pi * h * ph) / h ** 0.8 for h in range(1, 7)); return x * np.sin(np.pi * t / d) ** 0.6
for c in CUTS[1:]:
    add(sfx, c - 0.2, whoosh(0.26), 0.16); add(sfx, c, np.sin(2 * np.pi * 50 * t_(0.14)) * np.exp(-t_(0.14) * 18), 0.25)
add(sfx, 0.0, thud(1.0), 0.6)
for s0 in [KICK - 0.15, 8.85, 12.2]: add(sfx, s0 + 0.1, thud(), 0.6)
add(sfx, KICK, thud(0.8)); add(sfx, KICK + 0.05, roll(0.8), 0.25)
add(sfx, 9.6, ring(0.8), 0.06); add(sfx, 10.0, ring(0.4), 0.05)
add(sfx, RACE0, roll(RACE1 - RACE0), 0.3)
d = 0.55; t = t_(d); add(sfx, RACE1 - 0.05, sweep(2400, 1700, d) * np.exp(-t * 3) + (noise(d) - lp(noise(d), 0.2)) * 0.5 * np.exp(-t * 4), 0.12)   # screech
add(sfx, RACE1 + 0.3, thud(0.8))
d = 0.45; t = t_(d)
add(sfx, SCRATCH, (noise(d) - lp(noise(d), 0.15)) * np.abs(np.sin(2 * np.pi * 5 * t)) * np.exp(-t * 3) + sweep(900, 200, d) * 0.4 * np.exp(-t * 4), 0.3)
add(sfx, CROWN, thud(1.3)); add(sfx, CROWN, sweep(300, 90, 0.6) * np.exp(-t_(0.6) * 3), 0.25)
for i, n_ in enumerate([72, 76, 79, 84]): add(sfx, L["a1"] + i * 0.07, sq(nf(n_), 0.12, 0.25) * env(int(0.12 * SR), r=0.08), 0.07)   # correct-answer chime
add(sfx, BABY + 0.05, cry(0.85, 430), 0.12); add(sfx, BABY + 1.05, cry(1.0, 470), 0.12); add(sfx, BABY + 2.3, cry(0.6, 450), 0.08)
for i in range(10): add(sfx, BABY + 0.1 + i * 0.09, np.sin(2 * np.pi * nf(96 + (i * 5) % 12) * t_(0.3)) * np.exp(-t_(0.3) * 10), 0.05)
for i, n_ in enumerate([72, 76, 79, 84, 88, 91, 96]): add(sfx, BABY + 0.6 + i * 0.06, sq(nf(n_), 0.12, 0.25) * env(int(0.12 * SR), r=0.08), 0.07)
for i in range(3): add(sfx, POINT + 0.05 + i * 0.18, thud(0.7))
add(sfx, POINT + 0.65, sweep(1400, 400, 0.6) * bell(int(0.6 * SR)), 0.06)
add(sfx, L["n1"] - 0.2, thud(0.9))
for i, n_ in enumerate([77, 81, 84, 89]): add(sfx, L["n1"] - 0.15 + i * 0.08, sq(nf(n_), 0.15, 0.25) * env(int(0.15 * SR), r=0.1), 0.07)

# ---------------- VO ----------------
for k, t0 in L.items():
    x, sr = sf.read(f"{W_}/vo/{k}.wav", dtype="float64")
    if x.ndim > 1: x = x.mean(1)
    n2 = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n2), np.arange(len(x)), x)
    x = x / (np.abs(x).max() + 1e-9)
    if k == "ob1":  # telephone band
        x = x - lp(x, 0.03); x = lp(x, 0.35); x = np.tanh(x / (np.abs(x).max() + 1e-9) * 2.2) * 0.8
    add(vo, t0, x, 0.9)
vabs = np.abs(vo); win = int(0.12 * SR)
venv = np.convolve(vabs, np.ones(win) / win, mode="same")
duck = 1 - 0.62 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(win) / win, mode="same")
mix = mus * 0.55 * duck + sfx * 0.85 * (1 - 0.3 * (1 - duck)) + vo * 1.0
mix = np.tanh(mix * 1.1) * 0.92
sf.write(OUT, np.stack([mix, mix], 1).astype(np.float32), SR)
print("audio", OUT, round(len(mix) / SR, 2), "s peak", round(np.abs(mix).max(), 3))
