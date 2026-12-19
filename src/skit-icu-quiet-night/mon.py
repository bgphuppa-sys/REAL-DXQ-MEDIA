# bedside-monitor screen textures (states swapped in Blender by mix factors)
import sys, math
from PIL import Image, ImageDraw, ImageFont
OUT, FONT = sys.argv[1], sys.argv[2]
G = (52, 230, 120); C = (80, 220, 255); Y = (255, 214, 60); R = (255, 60, 60); W = (235, 240, 250); D = (8, 12, 18)
def f(s): return ImageFont.truetype(FONT, s)
def ecg(x):
    x = x % 1.0
    if 0.10 < x < 0.14: return -0.12 * math.sin((x - 0.10) / 0.04 * math.pi)
    if 0.18 < x < 0.20: return 0.15
    if 0.20 < x < 0.23: return -1.0 + (x - 0.20) / 0.03 * 0.2
    if 0.23 < x < 0.26: return 0.3
    if 0.36 < x < 0.46: return -0.25 * math.sin((x - 0.36) / 0.10 * math.pi)
    return 0
def pleth(x, bad=False):
    x = x % 1.0; v = -(math.sin(min(x, 0.35) / 0.35 * math.pi / 2) if x < 0.35 else math.exp(-(x - 0.35) * 4))
    return v * (0.18 if bad else 1.0)
def screen(name, hr, spo2, bp, alarm=None, bad=False, hrc=G, sc=C, standby=False):
    im = Image.new("RGB", (512, 352), D); d = ImageDraw.Draw(im)
    if standby:
        d.text((256, 176), "STANDBY", font=f(34), fill=(70, 90, 110), anchor="mm"); im.save(f"{OUT}/{name}.png"); return
    if alarm: d.rectangle((0, 0, 512, 52), fill=R); d.text((256, 27), alarm, font=f(26), fill=W, anchor="mm")
    else: d.rectangle((0, 0, 512, 52), fill=(20, 36, 46)); d.text((12, 27), "ICU · BED", font=f(18), fill=(150, 170, 190), anchor="lm")
    # waves
    import random
    rr = random.Random(name)
    pts = [(10 + i, 115 + 45 * ecg(i / 110)) for i in range(0, 330)]; d.line(pts, fill=hrc, width=3)
    pts = [(10 + i, 215 + 40 * pleth(i / 105, bad) + (rr.uniform(-9, 9) if bad else 0)) for i in range(0, 330)]; d.line(pts, fill=sc, width=3)
    d.text((10, 300), f"NIBP {bp}", font=f(26), fill=Y, anchor="lm")
    d.text((500, 100), str(hr), font=f(70), fill=hrc, anchor="rm"); d.text((350, 66), "HR", font=f(16), fill=hrc)
    d.text((500, 205), str(spo2), font=f(70), fill=sc, anchor="rm"); d.text((350, 172), "SpO2", font=f(16), fill=sc)
    im.save(f"{OUT}/{name}.png")
screen("m_standby", 0, 0, "", standby=True)
screen("m1_alarm", 104, 97, "182/96", "CHECK PATIENT", hrc=Y)
screen("m1_ok", 84, 98, "148/88")
screen("m2_ok", 78, 98, "122/76")
screen("m2_alarm", 88, 84, "124/78", "SpO2 LOW", bad=True, sc=R)
screen("m3_alarm", 108, 97, "168/90", "CHECK PATIENT", hrc=Y)
screen("m3_ok", 86, 98, "142/84")
screen("m_all_alarm", 131, 99, "---", "ALARM", hrc=R, sc=R)
print("monitors ok")
