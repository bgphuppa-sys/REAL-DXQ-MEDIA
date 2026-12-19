import sys, json, glob, os, numpy as np, soundfile as sf
d = {}
for p in sorted(glob.glob(sys.argv[1] + "/*.wav")):
    a, sr = sf.read(p); a = a if a.ndim == 1 else a.mean(1); n = sr // 15
    r = [float(np.sqrt(np.mean(a[i:i + n] ** 2))) for i in range(0, len(a), n)]; m = max(r) or 1
    d[os.path.basename(p)[:-4]] = [round(x / m, 3) for x in r]
json.dump(d, open(sys.argv[1] + "/env15.json", "w")); print(len(d))
