import sys, json, soundfile as sf, numpy as np
from faster_whisper import WhisperModel
def load(p):
    a,sr=sf.read(p,dtype="float32")
    if a.ndim>1: a=a.mean(1)
    n=int(len(a)*16000/sr); return np.interp(np.linspace(0,len(a)-1,n),np.arange(len(a)),a).astype("float32")
m=WhisperModel("small.en", device="cpu", compute_type="int8")
keys=list(json.load(open(sys.argv[2])).keys()); out={}
for k in keys:
    segs,_=m.transcribe(load(f"{sys.argv[1]}/{k}.wav"), word_timestamps=True)
    ws=[(w.word.strip(),round(w.start,2),round(w.end,2)) for s in segs for w in s.words]
    out[k]=ws; print(k, " ".join(w[0] for w in ws))
json.dump(out, open(f"{sys.argv[1]}/words.json","w"))
