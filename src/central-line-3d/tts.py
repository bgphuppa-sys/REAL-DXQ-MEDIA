import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
A=sys.argv[1]; OUT=sys.argv[2]
k=Kokoro(f"{A}/kokoro-v1.0.onnx", f"{A}/voices-v1.0.bin")
lines=json.loads(open(sys.argv[5]).read())
d={}
for key,t in lines.items():
    s,sr=k.create(t, voice=sys.argv[3], speed=float(sys.argv[4]), lang="en-us")
    sf.write(f"{OUT}/{key}.wav", s, sr); d[key]=round(len(s)/sr,2)
print(sr, json.dumps(d))
