import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
A=sys.argv[1]; OUT=sys.argv[2]
k=Kokoro(f"{A}/kokoro-v1.0.onnx", f"{A}/voices-v1.0.bin")
lines={
 "l1":"B.P. is crashing. The heart can't fill.",
 "l2":"Low B.P. Raised J.V.P. Muffled heart sounds. Tamponade.",
 "l3":"Needle under the xiphoid. Where do you aim?",
 "l4":"Left shoulder. Thirty to forty-five degrees. Pull back as you go.",
 "l5":"A little fluid out, and the pressure comes back.",
 "l6":"Aortic dissection? Don't needle it. Call the surgeon.",
 "l7":"Save this before your next night duty.",
}
d={}
for key,t in lines.items():
    s,sr=k.create(t, voice=sys.argv[3], speed=float(sys.argv[4]), lang="en-us")
    sf.write(f"{OUT}/{key}.wav", s, sr); d[key]=round(len(s)/sr,2)
print(sr, json.dumps(d))
