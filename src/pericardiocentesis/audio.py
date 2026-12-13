# Original chiptune score + SFX + VO mix for the pericardiocentesis reel (all synthesized, no third-party audio)
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
W_ = sys.argv[1]; OUT = sys.argv[2]
SR = 48000; N = int(END * SR)
mus = np.zeros(N); sfx = np.zeros(N); vo = np.zeros(N)
rng = np.random.default_rng(1)

def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, start, x, g=1.0):
    i = int(start * SR); j = min(N, i + len(x))
    if i < N and j > i: buf[i:j] += x[:j - i] * g
def env(n, a=0.005, r=0.08, d=None):
    e = np.ones(n); ai = min(n, max(1, int(a * SR))); ri = min(n, max(1, int(r * SR)))
    e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e
def sq(f, d, duty=0.5, vib=0):
    t = t_(d); ph = (f * t + (vib * np.sin(2 * np.pi * 6 * t) if vib else 0)) % 1
    return np.where(ph < duty, 1.0, -1.0)
def tri(f, d):
    t = t_(d); return 2 * np.abs(2 * ((f * t) % 1) - 1) - 1
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, a=0.1):
    y = np.zeros_like(x); s = 0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def nf(n): return 440 * 2 ** ((n - 69) / 12)

# ---------------- music ----------------
BPMM = 140; st = 60 / BPMM / 4  # 16th
def pattern(t0, t1, bass, arp, g=1.0, lead=None):
    t = t0; k = 0
    while t < t1:
        bn = bass[(k // 4) % len(bass)]
        if k % 2 == 0: add(mus, t, tri(nf(bn), st * 1.9) * env(int(st * 1.9 * SR), r=0.03), 0.34 * g)
        an = arp[(k // 8) % len(arp)][k % 3]
        add(mus, t, sq(nf(an), st * 0.9, 0.125) * env(int(st * 0.9 * SR), r=0.02), 0.07 * g)
        if lead and k % 4 == 0:
            ln = lead[(k // 4) % len(lead)]
            if ln: add(mus, t, sq(nf(ln), st * 3.6, 0.25, 0.003) * env(int(st * 3.6 * SR), r=0.05), 0.07 * g)
        if k % 8 == 4: add(mus, t, noise(0.05) * env(int(0.05 * SR), r=0.04), 0.06 * g)  # snare tick
        if k % 4 == 0: add(mus, t, np.sin(2 * np.pi * 55 * t_(0.12) * np.exp(-t_(0.12) * 18)) * env(int(0.12 * SR), r=0.08), 0.3 * g)  # kick
        t += st; k += 1
# tension (A minor, driving)
pattern(0.0, S4, [45, 45, 48, 43], [(69, 72, 76), (69, 72, 76), (72, 76, 79), (67, 71, 74)], 1.0)
# victory (A major fanfare)
pattern(S4 + 1.5, S5, [45, 49, 52, 45], [(69, 73, 76), (73, 76, 81), (76, 81, 85), (69, 73, 76)], 1.0, [81, 0, 85, 88, 85, 0, 81, 0])
# warning (drone + slow pulse)
for k in range(int((S6 - S5) / 0.5)):
    add(mus, S5 + k * 0.5, tri(nf(40), 0.45) * env(int(0.45 * SR), r=0.2), 0.3)
# outro (major, upbeat)
pattern(S6, END, [45, 50, 52, 45], [(69, 73, 76), (74, 78, 81), (76, 80, 83), (69, 73, 76)], 0.9, [81, 0, 83, 0, 85, 83, 81, 0])
# fade out last 0.4 s
mus[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))

# ---------------- SFX ----------------
def thump(g):
    d = 0.16; t = t_(d); f = 60 * np.exp(-t * 6) + 35
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22) * g
def beep(f, d=0.07): return sq(f, d, 0.5) * env(int(d * SR), r=0.02)
for b in BEATS:
    if b > S5 and b < S6: continue
    add(sfx, b, thump(0.9)); add(sfx, b + 0.16, thump(0.6))
    if b < S4 + 1.5: add(sfx, b, beep(988), 0.05)
    else: add(sfx, b, beep(880), 0.04)
# alarm in hook
for k in range(5):
    add(sfx, 0.05 + k * 0.5, beep(1046, 0.2), 0.06); add(sfx, 0.3 + k * 0.5, beep(784, 0.2), 0.06)
# hook impact on frame 0
add(sfx, 0.0, (noise(0.4) * np.exp(-t_(0.4) * 9) + np.sin(2 * np.pi * 45 * t_(0.4)) * np.exp(-t_(0.4) * 6)), 0.35)
# Beck's triad pops + tamponade stamp
for dt in (0.0, 0.75, 1.45):
    add(sfx, L['l2'] + dt, sq(nf(76), 0.06, 0.25) * env(int(0.06 * SR)), 0.1)
    add(sfx, L['l2'] + dt + 0.06, sq(nf(83), 0.08, 0.25) * env(int(0.08 * SR)), 0.1)
add(sfx, L['l2'] + 2.6, (noise(0.25) * np.exp(-t_(0.25) * 14)), 0.25)
add(sfx, L['l2'] + 2.6, thump(1.0))
# question whoosh + option pops
add(sfx, S2, lp(noise(0.45), 0.08) * np.sin(np.linspace(0, np.pi, int(0.45 * SR))), 0.6)
for i in range(3): add(sfx, S2 + 1.2 + i * 0.12, sq(nf(72 + i * 4), 0.05, 0.25) * env(int(0.05 * SR)), 0.09)
# countdown ticks + lock
for i, c in enumerate(CD): add(sfx, c, sq(nf(84 if i < 2 else 91), 0.09, 0.5) * env(int(0.09 * SR)), 0.12)
add(sfx, LOCK, sq(nf(60), 0.08) * env(int(0.08 * SR)), 0.12)
# correct ding
for i, n in enumerate([84, 88, 91, 96]): add(sfx, REVEAL + i * 0.06, sq(nf(n), 0.12, 0.25) * env(int(0.12 * SR), r=0.08), 0.1)
# slow-mo whoosh (downward sweep)
d = 0.9; t = t_(d); f = 900 * np.exp(-t * 3) + 80
add(sfx, NEEDLE0 - 0.2, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(t))), 0.12)
add(sfx, NEEDLE0 - 0.2, lp(noise(d), 0.05) * np.sin(np.linspace(0, np.pi, len(t))), 0.5)
# needle creep (rising tension tone)
d = NEEDLE1 - NEEDLE0; t = t_(d)
add(sfx, NEEDLE0, sq(1, d) * 0 + np.sin(2 * np.pi * np.cumsum(200 + 300 * t / d) / SR) * 0.5 * (t / d), 0.08)
# the POP (pericardium)
add(sfx, POP, np.sin(2 * np.pi * np.cumsum(1400 * np.exp(-t_(0.09) * 40) + 200) / SR) * np.exp(-t_(0.09) * 35), 0.5)
add(sfx, POP, noise(0.03) * env(int(0.03 * SR), a=0.001, r=0.02), 0.3)
# drain bubbles
for k in range(14):
    tt = S4 + 0.15 + k * 0.1 + rng.uniform(0, 0.04)
    add(sfx, tt, np.sin(2 * np.pi * np.cumsum(np.linspace(300, 900, int(0.05 * SR))) / SR) * env(int(0.05 * SR), r=0.03), 0.12)
# boss explosion + level up
add(sfx, BOOM, lp(noise(0.8), 0.25) * np.exp(-t_(0.8) * 5), 0.7)
add(sfx, BOOM, np.sin(2 * np.pi * 50 * t_(0.5)) * np.exp(-t_(0.5) * 6), 0.6)
for i, n in enumerate([72, 76, 79, 84, 88, 91]): add(sfx, BOOM + 0.3 + i * 0.07, sq(nf(n), 0.1, 0.25) * env(int(0.1 * SR)), 0.09)
# warning buzzer
for k in range(2): add(sfx, S5 + k * 0.35, sq(110, 0.25, 0.5) * env(int(0.25 * SR)), 0.1)
for dt in (1.15, 1.9): add(sfx, L['l6'] + dt, thump(1.0))
# outro chime
for i, n in enumerate([81, 85, 88, 93]): add(sfx, S6 + i * 0.08, sq(nf(n), 0.15, 0.25) * env(int(0.15 * SR), r=0.1), 0.08)

# ---------------- VO ----------------
for k, t0 in L.items():
    x, sr = sf.read(f"{W_}/vo/{k}.wav", dtype="float64")
    if x.ndim > 1: x = x.mean(1)
    n2 = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n2), np.arange(len(x)), x)
    add(vo, t0, x / (np.abs(x).max() + 1e-9), 0.9)

# ducking: music down under VO
vabs = np.abs(vo); win = int(0.12 * SR)
venv = np.convolve(vabs, np.ones(win) / win, mode="same")
duck = 1 - 0.6 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(win) / win, mode="same")
mix = mus * 0.55 * duck + sfx * 0.8 * (1 - 0.35 * (1 - duck)) + vo * 1.0
mix = np.tanh(mix * 1.1) * 0.92
st_ = np.stack([mix, mix], 1)
sf.write(OUT, st_.astype(np.float32), SR)
print("audio", OUT, round(len(mix) / SR, 2), "s peak", round(np.abs(mix).max(), 3))
