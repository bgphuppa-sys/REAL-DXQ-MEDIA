import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
A, OUT, LJ = sys.argv[1], sys.argv[2], sys.argv[3]
only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
k = Kokoro(f"{A}/kokoro-v1.0.onnx", f"{A}/voices-v1.0.bin")
d = {}
for key, (who, voice, sp, text) in json.load(open(LJ)).items():
    if only and key not in only: continue
    s, sr = k.create(text, voice=voice, speed=sp, lang="en-us")
    sf.write(f"{OUT}/{key}.wav", s, sr); d[key] = round(len(s) / sr, 2)
print(json.dumps(d))
