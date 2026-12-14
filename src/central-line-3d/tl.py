# shared timeline for video + audio (central line reel)
FPS=30
L={"l1":0.15,"l2":2.9,"l3":6.65,"l4":10.55,"l5":14.75,"l6":17.1,"l7":20.15}
CD=[8.95,9.45,9.95]; LOCK=10.45
END=23.0
S2,S3,S4,S5,S6=6.6,10.5,14.4,17.0,20.1
REVEAL=10.55; NEEDLE0,NEEDLE1=11.0,12.6; POP=12.6
WIRE0,WIRE1=12.75,14.2
DIL0,DIL1=14.5,15.2
CATH0,CATH1=15.25,16.2
BOOM=16.3
def bpm(t):
    if t<S4+0.6: return 132
    if t<S4+2.0: return 132-(t-S4-0.6)/1.4*47
    return 85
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
