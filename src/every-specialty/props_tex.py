# PIL textures: bedside monitors per episode, whiteboard, drug chart, window, poster (original art)
import sys, math, random
from PIL import Image, ImageDraw, ImageFont
OUT, A = sys.argv[1], sys.argv[2]
PX = f"{A}/PressStart2P.ttf"; VT = f"{A}/VT323.ttf"
def f(s, p=PX): return ImageFont.truetype(p, s)
G = (52, 230, 120); C = (80, 220, 255); Y = (255, 214, 60); R = (255, 60, 60); Wt = (235, 240, 250); D = (8, 12, 18); O = (255, 150, 40)
def ecg(x):
    x = x % 1.0
    if 0.10 < x < 0.14: return -0.12 * math.sin((x - 0.10) / 0.04 * math.pi)
    if 0.18 < x < 0.20: return 0.15
    if 0.20 < x < 0.23: return -1.0 + (x - 0.20) / 0.03 * 0.2
    if 0.23 < x < 0.26: return 0.3
    if 0.36 < x < 0.46: return -0.25 * math.sin((x - 0.36) / 0.10 * math.pi)
    return 0
def pleth(x):
    x = x % 1.0; return -(math.sin(min(x, 0.35) / 0.35 * math.pi / 2) if x < 0.35 else math.exp(-(x - 0.35) * 4))
def monitor(name, banner, hr, spo2, bp, big=None, bigc=R, bpc=Y, per=0.9):
    im = Image.new("RGB", (512, 352), D); d = ImageDraw.Draw(im)
    if banner: d.rectangle((0, 0, 512, 50), fill=R); d.text((256, 26), banner, font=f(24), fill=Wt, anchor="mm")
    else: d.rectangle((0, 0, 512, 50), fill=(20, 36, 46)); d.text((12, 26), "WARD 7 · BED 4", font=f(16), fill=(150, 170, 190), anchor="lm")
    d.line([(10 + i, 100 + 40 * ecg(i / (110 * per))) for i in range(300)], fill=G, width=3)
    d.line([(10 + i, 175 + 26 * pleth(i / (105 * per))) for i in range(300)], fill=C, width=3)
    d.text((500, 92), str(hr), font=f(54), fill=G, anchor="rm"); d.text((330, 64), "HR", font=f(14), fill=G)
    d.text((500, 170), str(spo2), font=f(54), fill=C, anchor="rm"); d.text((330, 142), "SpO2", font=f(14), fill=C)
    if big:
        d.rectangle((6, 214, 506, 346), outline=bigc, width=4); d.text((256, 282), big, font=f(52), fill=bigc, anchor="mm")
    else:
        d.text((10, 260), f"NIBP {bp}", font=f(30), fill=bpc, anchor="lm"); d.text((10, 315), "TEMP 37.0", font=f(22), fill=(200, 210, 220), anchor="lm")
    im.save(f"{OUT}/mon_{name}.png")
monitor("sodium", "CRITICAL LAB", 92, 97, "128/80", "Na+ 118")
monitor("bp", "NIBP HIGH", 96, 98, "", "220/130")
monitor("fever", "TEMP HIGH", 118, 96, "", "TEMP 39", bigc=O)
monitor("ankles", None, 78, 98, "142/86")
# whiteboards
def board(name, lines):
    im = Image.new("RGB", (640, 400), (246, 248, 250)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 639, 399), outline=(150, 160, 170), width=10)
    y = 40
    for s, c in lines: d.text((40, y), s, font=f(54, VT), fill=c, anchor="lm"); y += 62
    im.save(f"{OUT}/board_{name}.png")
B, Rd, Gn = (30, 70, 170), (200, 40, 40), (30, 130, 70)
board("sodium", [("WARD 7 - TODAY", B), ("Bed 4: hypoNa?", Rd), ("Na: 118 !!", Rd), ("Rounds 9 AM", B), ("Wash hands :)", Gn)])
board("bp", [("WARD 7 - TODAY", B), ("Bed 4: BP 220/130", Rd), ("Fundus? ECG? Urine?", B), ("Rounds 9 AM", B), ("Wash hands :)", Gn)])
board("fever", [("WARD 7 - TODAY", B), ("Bed 4: POD 3", Rd), ("Fever 39 C", Rd), ("Catheter in: Day 3", B), ("Wash hands :)", Gn)])
board("ankles", [("WARD 7 - TODAY", B), ("Bed 4: ankles ++", Rd), ("New BP med 2 wk", B), ("Rounds 9 AM", B), ("Wash hands :)", Gn)])
# drug chart (ankles)
im = Image.new("RGB", (520, 700), (250, 250, 244)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 519, 90), fill=(40, 90, 160)); d.text((260, 46), "DRUG CHART", font=f(30), fill=Wt, anchor="mm")
rows = [("Pantoprazole", "40 mg OD"), ("AMLODIPINE", "10 mg OD"), ("Atorvastatin", "20 mg HS"), ("Paracetamol", "650 mg SOS")]
y = 150
for i, (a, b) in enumerate(rows):
    d.line((20, y + 50, 500, y + 50), fill=(190, 190, 200), width=2)
    d.text((30, y), a, font=f(54, VT), fill=(20, 20, 30), anchor="lm"); d.text((490, y), b, font=f(48, VT), fill=(20, 20, 30), anchor="rm")
    if i == 1:
        d.text((30, y + 34), "started 2 weeks ago", font=f(34, VT), fill=(90, 90, 100), anchor="lm")
        for k in range(3): d.ellipse((6 + k, y - 48 + k, 514 - k, y + 66 - k), outline=(220, 30, 30))
        d.ellipse((4, y - 50, 516, y + 68), outline=(220, 30, 30), width=6)
    y += 120
d.text((260, 660), "Bed 4", font=f(40, VT), fill=(90, 90, 100), anchor="mm")
im.save(f"{OUT}/chart.png")
# window: daytime city
im = Image.new("RGB", (400, 300)); d = ImageDraw.Draw(im)
for yy in range(300): d.line((0, yy, 400, yy), fill=(int(120 + yy * 0.3), int(180 + yy * 0.15), 245))
rr = random.Random(3); x = 0
while x < 400:
    w = rr.randint(40, 80); h = rr.randint(80, 200); c = rr.choice([(150, 170, 190), (170, 185, 200), (130, 150, 175)])
    d.rectangle((x, 300 - h, x + w, 300), fill=c)
    for wy in range(300 - h + 10, 290, 22):
        for wx in range(x + 8, x + w - 8, 16): d.rectangle((wx, wy, wx + 7, wy + 10), fill=(230, 240, 250))
    x += w + 4
im.save(f"{OUT}/window.png")
# poster
im = Image.new("RGB", (300, 420), (255, 210, 60)); d = ImageDraw.Draw(im)
d.text((150, 60), "WASH", font=f(40), fill=(30, 30, 40), anchor="mm"); d.text((150, 115), "HANDS", font=f(40), fill=(30, 30, 40), anchor="mm")
for i in range(5): d.rectangle((95 + i * 22, 170 - (i % 2) * 20, 112 + i * 22, 260), fill=(240, 190, 150))
d.rectangle((95, 240, 205, 330), fill=(240, 190, 150)); d.text((150, 380), "20 SEC", font=f(30), fill=(200, 40, 40), anchor="mm")
im.save(f"{OUT}/poster.png")
# New Year's Eve: monitor, whiteboard, night window, banner, phone roster
monitor("ny", None, 84, 98, "126/80")
board("ny", [("31 DEC - NIGHT", Rd), ("Medicine: busy", B), ("Surgery: ready", B), ("Intern: YOU", Rd), ("Party: cancelled", Gn)])
rr = random.Random(7)
im = Image.new("RGB", (400, 300)); d = ImageDraw.Draw(im)
for yy in range(300): d.line((0, yy, 400, yy), fill=(int(8 + yy * 0.08), int(10 + yy * 0.08), int(38 + yy * 0.16)))
for cx, cy, col in ((90, 80, (255, 90, 140)), (250, 60, (255, 215, 70)), (330, 130, (90, 230, 255)), (170, 140, (130, 255, 140))):
    for k in range(18):
        a = k / 18 * 6.283; r = rr.randint(34, 52)
        for t in (0.55, 0.75, 1.0):
            x, y = cx + math.cos(a) * r * t, cy + math.sin(a) * r * t; d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=col)
x = 0
while x < 400:
    w = rr.randint(40, 80); h = rr.randint(60, 140); d.rectangle((x, 300 - h, x + w, 300), fill=(18, 20, 34))
    for wy in range(300 - h + 10, 290, 22):
        for wx in range(x + 8, x + w - 8, 16):
            if rr.random() < 0.55: d.rectangle((wx, wy, wx + 7, wy + 10), fill=(255, 208, 110))
    x += w + 4
im.save(f"{OUT}/window_ny.png")
im = Image.new("RGB", (900, 150), (38, 24, 82)); d = ImageDraw.Draw(im)
d.rectangle((6, 6, 893, 143), outline=(255, 214, 60), width=8); d.text((450, 77), "HAPPY NEW YEAR", font=f(48), fill=(255, 214, 60), anchor="mm")
im.save(f"{OUT}/banner.png")
im = Image.new("RGB", (240, 430), (245, 247, 250)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 240, 60), fill=(40, 90, 160)); d.text((120, 32), "ROSTER", font=f(22), fill=Wt, anchor="mm")
d.text((120, 130), "31 DEC", font=f(30), fill=(20, 20, 30), anchor="mm"); d.text((120, 185), "NIGHT", font=f(30), fill=(20, 20, 30), anchor="mm")
d.rectangle((20, 240, 220, 340), fill=(226, 30, 40)); d.text((120, 292), "YOU", font=f(50), fill=Wt, anchor="mm")
im.save(f"{OUT}/phone.png")
print("props ok")
# ward-rounds episode
monitor("rounds", None, 82, 95, "124/78")
board("rounds", [("WARD 7 - ROUNDS", B), ("Bed 4: clubbing", Rd), ("Causes = ?", Rd), ("9:00 AM", B), ("No phones :)", Gn)])
im = Image.new("RGB", (240, 430), (16, 20, 30)); d = ImageDraw.Draw(im)
d.text((120, 130), "0", font=f(70), fill=Wt, anchor="mm"); d.text((120, 215), "CALLS", font=f(34), fill=(255, 90, 90), anchor="mm")
im.save(f"{OUT}/phone_nocall.png"); print("rounds props ok")
# five-reel batch
for n_ in ("family", "dating", "day365", "branch", "attend"): monitor(n_, None, 84, 97, "124/80")
board("family", [("HOME", B)]); board("dating", [("HOME", B)])
board("day365", [("WARD 7 - TODAY", B), ("New interns join!", Gn), ("Rounds 9 AM", B), ("Discharges: 6", Rd), ("Wash hands :)", Gn)])
board("branch", [("COUNSELLING DAY", B), ("Seats filling...", Rd), ("Choose wisely", B), ("No refunds", Rd), ("All the best :)", Gn)])
board("attend", [("NIGHT RULES", B), ("1 relative / bed", Rd), ("Visiting 4-6 PM", B), ("Now: 3 AM", Rd), ("Silence please", Gn)])
for i, col in enumerate(((90, 140, 200), (200, 110, 90), (110, 160, 110))):
    im = Image.new("RGB", (300, 360), (250, 244, 232)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 299, 359), outline=(120, 80, 40), width=18); d.rectangle((40, 40, 260, 320), fill=col)
    d.ellipse((110, 90, 190, 170), fill=(232, 190, 150)); d.rectangle((90, 180, 210, 320), fill=(60, 60, 80)); im.save(f"{OUT}/photo{i}.png")
print("batch props ok")
monitor("vasc", None, 92, 98, "132/84")
board("vasc", [("GRAND ROUNDS", B), ("Today: VASCULITIS", Rd), ("Every dept", B), ("asks one", B), ("No phones!", Gn)])
monitor("tb", None, 104, 95, "108/70")
board("tb", [("WARD ROUNDS", B), ("Think first.", B), ("Then say TB.", Rd), ("8 beds", B), ("Good luck :)", Gn)])
