# shared timeline for video + audio (tension pneumothorax reel, Boss #04)
FPS=30
L={"l1":0.15,"l2":3.35,"l3":6.95,"l4":11.3,"l5":14.6,"l6":17.15,"l7":20.55}
CD=[9.7,10.2,10.7]; LOCK=11.2
END=23.2
# camera cuts (fast)
CUTS=[0.0,1.6,3.35,5.0,6.95,8.95,11.3,12.85,14.55,16.15,17.15,18.75,20.45]
S_Q=6.95; S_ANS=11.3; S_FIX=14.55; S_TW=17.15; S_CTA=20.45
REVEAL=11.3; NEEDLE0,POP=11.75,13.35
REEXP0,REEXP1=13.5,15.6   # lung re-expands
SHIFT0,SHIFT1=14.6,16.2   # mediastinum returns
BOOM=15.85
DRAIN0,DRAIN1=18.9,20.15
def bpm(t):
    if t<S_FIX: return 138
    if t<S_FIX+1.2: return 138-(t-S_FIX)/1.2*50
    return 88
def beats():
    out=[];t=0.05
    while t<END: out.append(round(t,3)); t+=60/bpm(t)
    return out
BEATS=beats()
def beat_env(t):
    v=0
    for b in BEATS:
        if b>t: break
        d=t-b
        if d<0.5: v=max(v, max(0,1-d/0.12) if d<0.12 else 0, 0.6*max(0,1-(d-0.16)/0.1) if 0.16<=d<0.26 else 0)
    return v
# physiology curves (0..1)
def _s(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def collapse(t):
    if t<REEXP0: return 0.55+0.45*_s(t/5.0)
    return 1-_s((t-REEXP0)/(REEXP1-REEXP0))
def shift(t):
    if t<SHIFT0: return 0.45+0.55*_s((t-0.2)/5.5)
    return 1-_s((t-SHIFT0)/(SHIFT1-SHIFT0))
