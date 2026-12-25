# builds the edit (segments) for an episode from ep.json + voice durations
import json, os, soundfile as sf
W = "/tmp/claude-0/s/393412763646/scratchpad/spec"
GAP = 0.1
def build(ep):
    ED = f"{W}/ep/{ep}"; cfg = json.load(open(f"{ED}/ep.json")); lines = json.load(open(f"{ED}/lines.json"))
    env = json.load(open(f"{ED}/vo/env15.json"))
    segs = []; t = 0.0
    for e in cfg["seq"]:
        if "k" in e:
            k = e["k"]; d = sf.info(f"{ED}/vo/{k}.wav").duration
            hold = 0.35 if e.get("v2") else 0.0
            segs.append(dict(type="line", t0=t, t1=t + d + GAP + hold, k=k, who=lines[k][0], text=lines[k][3], shot=e["shot"],
                             pose=e.get("pose", "idle"), v=e.get("v", "c"), v2=e.get("v2"), vo_end=t + d, insert=e.get("insert"), sfx=e.get("sfx"), hook=e.get("hook"), clock=e.get("clock"), open=e.get("open"), nod=e.get("nod"), clockcol=e.get("clockcol")))
            t += d + GAP + hold
        elif "react" in e:
            segs.append(dict(type="react", t0=t, t1=t + e["dur"], shot=e["react"], pose=e.get("pose", "idle"), v=e["v"])); t += e["dur"]
        elif "grid" in e:
            segs.append(dict(type="grid", t0=t, t1=t + e["dur"], roles=e["grid"])); t += e["dur"]
        elif "card" in e:
            segs.append(dict(type="card", t0=t, t1=t + e["dur"], card=e["card"])); t += e["dur"]
        elif "cta" in e:
            segs.append(dict(type="cta", t0=t, t1=t + e["dur"], text=e["cta"], shot=e["shot"], pose=e.get("pose", "idle"), v=e["v"], sub=e.get("sub"))); t += e["dur"]
    return cfg, lines, env, segs, round(t, 2)
if __name__ == "__main__":
    import sys
    cfg, lines, env, segs, end = build(sys.argv[1])
    for s in segs: print(round(s["t0"], 2), round(s["t1"], 2), s["type"], s.get("k", ""), s.get("shot", ""))
    print("END", end)
