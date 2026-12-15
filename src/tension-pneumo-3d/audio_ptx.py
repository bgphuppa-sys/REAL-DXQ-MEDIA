# Original chiptune score + SFX + VO mix for the tension pneumothorax reel (all synthesized, no third-party audio)
import sys, os, json, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import *
W_ = sys.argv[1]; OUT = sys.argv[2]
SR = 48000; N = int(END * SR)
mus = np.zeros(N); sfx = np.zeros(N); vo = np.zeros(N)
rng = np.random.default_rng(1)
def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, start, x, g=1.0):
    i = int(start * SR); j = min(N, i + len(x))
    if i < 0: x = x[-i:]; j = min(N, len(x)); i = 0
    if i < N and j > i: buf[i:j] += x[:j - i] * g
def env(n, a=0.005, r=0.08):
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

# ---------------- music ----------------
BPMM = 150; st = 60 / BPMM / 4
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
        if k % 8 == 4: add(mus, t, noise(0.05) * env(int(0.05 * SR), r=0.04), 0.06 * g)
        if k % 4 == 0: add(mus, t, np.sin(2 * np.pi * 55 * t_(0.12) * np.exp(-t_(0.12) * 18)) * env(int(0.12 * SR), r=0.08), 0.3 * g)
        t += st; k += 1
# tension (D minor, driving) -> brief drop for the quiz countdown -> answer
pattern(0.0, CD[0], [38, 38, 41, 36], [(62, 65, 69), (62, 65, 69), (65, 69, 72), (60, 64, 67)], 1.0)
pattern(LOCK, POP, [38, 41, 43, 40], [(62, 65, 69), (65, 69, 72), (67, 70, 74), (64, 67, 71)], 0.8)
# victory (D major fanfare)
pattern(BOOM, S_TW, [38, 42, 45, 38], [(62, 66, 69), (66, 69, 74), (69, 74, 78), (62, 66, 69)], 1.0, [74, 0, 78, 81, 78, 0, 74, 0])
for k in range(int((S_CTA - S_TW) / 0.5)): add(mus, S_TW + k * 0.5, tri(nf(38), 0.45) * env(int(0.45 * SR), r=0.2), 0.3)
pattern(S_CTA, END, [38, 43, 45, 38], [(62, 66, 69), (67, 71, 74), (69, 73, 76), (62, 66, 69)], 0.9, [74, 0, 76, 0, 78, 76, 74, 0])
mus[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))

# ---------------- SFX ----------------
def thump(g):
    d = 0.16; t = t_(d); f = 60 * np.exp(-t * 6) + 35
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22) * g
def beep(f, d=0.07): return sq(f, d, 0.5) * env(int(d * SR), r=0.02)
def whoosh(d=0.32, up=True):
    n = int(d * SR); x = noise(d); k = np.linspace(0.02, 0.35, n) if up else np.linspace(0.35, 0.02, n)
    y = np.zeros(n); s = 0
    for i in range(0, n, 64):  # cheap time-varying low-pass
        seg_ = x[i:i + 64]; a = k[i]; o = np.empty_like(seg_)
        for j, v in enumerate(seg_): s += a * (v - s); o[j] = s
        y[i:i + 64] = o
    return y * bell(n) * 2.2
for b in BEATS:
    if S_TW < b < S_CTA: continue
    add(sfx, b, thump(0.8)); add(sfx, b + 0.16, thump(0.5))
# SpO2 alarm (falling two-tone) through the hook
for k in range(7):
    add(sfx, 0.05 + k * 0.45, beep(988, 0.16), 0.055); add(sfx, 0.27 + k * 0.45, beep(740, 0.16), 0.055)
add(sfx, 0.0, (noise(0.4) * np.exp(-t_(0.4) * 9) + np.sin(2 * np.pi * 45 * t_(0.4)) * np.exp(-t_(0.4) * 6)), 0.4)
# whoosh + sub hit on every cut
for c in CUTS[1:]:
    add(sfx, c - 0.22, whoosh(0.3), 0.22)
    add(sfx, c, np.sin(2 * np.pi * 52 * t_(0.18)) * np.exp(-t_(0.18) * 16), 0.35)
# air pressure rumble under the boss reveal
d = S_Q - 5.0; add(sfx, 5.0, lp(noise(d), 0.01) * bell(int(d * SR)) * 6, 0.25)
# countdown ticks + lock + correct ding
for i, c in enumerate(CD): add(sfx, c, sq(nf(84 if i < 2 else 91), 0.09, 0.5) * env(int(0.09 * SR)), 0.12)
add(sfx, LOCK, sq(nf(60), 0.08) * env(int(0.08 * SR)), 0.12)
for i, n in enumerate([84, 88, 91, 96]): add(sfx, REVEAL + i * 0.06, sq(nf(n), 0.12, 0.25) * env(int(0.12 * SR), r=0.08), 0.1)
# speed ramp: needle flies in, then the slow-mo drop
d = 0.45; t = t_(d); add(sfx, S_ANS + 0.02, np.sin(2 * np.pi * np.cumsum(300 + 1500 * t / d) / SR) * bell(len(t)), 0.07)
d = 0.9; t = t_(d); f = 900 * np.exp(-t * 3) + 70
add(sfx, NEEDLE0 - 0.2, np.sin(2 * np.pi * np.cumsum(f) / SR) * bell(len(t)), 0.13)
add(sfx, NEEDLE0 - 0.2, whoosh(0.9, False), 0.25)
d = POP - NEEDLE0; t = t_(d)
add(sfx, NEEDLE0, np.sin(2 * np.pi * np.cumsum(180 + 320 * t / d) / SR) * 0.5 * (t / d), 0.09)
# the POP + the HISS (air escaping)
add(sfx, POP, np.sin(2 * np.pi * np.cumsum(1400 * np.exp(-t_(0.09) * 40) + 200) / SR) * np.exp(-t_(0.09) * 35), 0.55)
d = 2.2; t = t_(d); hn = noise(d); hiss = hn - lp(hn, 0.25)
hiss *= np.minimum(1, t / 0.03) * np.exp(-np.maximum(0, t - 0.5) * 1.6) * (1 + 0.15 * np.sin(2 * np.pi * 13 * t))
add(sfx, POP + 0.02, hiss, 0.42)
# lung re-expanding (rising whoosh) + boss explosion + level up
add(sfx, REEXP0, whoosh(REEXP1 - REEXP0, True), 0.2)
add(sfx, BOOM, lp(noise(0.8), 0.25) * np.exp(-t_(0.8) * 5), 0.7)
add(sfx, BOOM, np.sin(2 * np.pi * 50 * t_(0.5)) * np.exp(-t_(0.5) * 6), 0.6)
for i, n in enumerate([74, 78, 81, 86, 90, 93]): add(sfx, BOOM + 0.3 + i * 0.07, sq(nf(n), 0.1, 0.25) * env(int(0.1 * SR)), 0.09)
# twist buzzer + emphasis thumps
for k in range(2): add(sfx, S_TW + k * 0.35, sq(110, 0.25, 0.5) * env(int(0.25 * SR)), 0.1)
_w = json.load(open(f"{W_}/vo/words.json"))["l6"]
for w, s0, e0 in _w:
    if w.lower().strip(".,") in ("bridge", "drain", "time"): add(sfx, L['l6'] + s0, thump(1.0))
# drain slide
d = DRAIN1 - DRAIN0; t = t_(d)
add(sfx, DRAIN0, np.sin(2 * np.pi * np.cumsum(160 + 380 * t / d) / SR) * bell(len(t)) * 0.5 + lp(noise(d), 0.06) * bell(len(t)), 0.18)
for i, n in enumerate([74, 78, 81, 86]): add(sfx, S_CTA + i * 0.08, sq(nf(n), 0.15, 0.25) * env(int(0.15 * SR), r=0.1), 0.08)

# ---------------- VO ----------------
for k, t0 in L.items():
    x, sr = sf.read(f"{W_}/vo/{k}.wav", dtype="float64")
    if x.ndim > 1: x = x.mean(1)
    n2 = int(len(x) * SR / sr); x = np.interp(np.linspace(0, len(x) - 1, n2), np.arange(len(x)), x)
    add(vo, t0, x / (np.abs(x).max() + 1e-9), 0.9)
vabs = np.abs(vo); win = int(0.12 * SR)
venv = np.convolve(vabs, np.ones(win) / win, mode="same")
duck = 1 - 0.6 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(win) / win, mode="same")
mix = mus * 0.55 * duck + sfx * 0.8 * (1 - 0.35 * (1 - duck)) + vo * 1.0
mix = np.tanh(mix * 1.1) * 0.92
sf.write(OUT, np.stack([mix, mix], 1).astype(np.float32), SR)
print("audio", OUT, round(len(mix) / SR, 2), "s peak", round(np.abs(mix).max(), 3))
