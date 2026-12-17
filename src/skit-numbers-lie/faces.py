# 16x16 pixel-art faces for the voxel characters (original designs), saved as PNG textures
from PIL import Image
import os, sys
OUT = sys.argv[1]
K = (25, 20, 28); W = (250, 250, 250); BAG = (120, 70, 120); RED = (170, 40, 50); TEETH = (240, 240, 235)
def face(skin, eyes="n", mouth="c", brows="n", extra=()):
    im = Image.new("RGB", (16, 16), skin); p = im.load()
    def r(x0, y0, x1, y1, c):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1): p[x, y] = c
    # eyes
    if eyes == "n": r(4, 6, 5, 7, K); r(10, 6, 11, 7, K); p[4, 6] = W; p[10, 6] = W
    elif eyes == "wide": r(3, 5, 6, 8, W); r(9, 5, 12, 8, W); r(4, 6, 5, 7, K); r(10, 6, 11, 7, K)
    elif eyes == "closed": r(3, 7, 6, 7, K); r(9, 7, 12, 7, K); p[3, 6] = K; p[12, 6] = K
    elif eyes == "shy": r(4, 7, 5, 7, K); r(10, 7, 11, 7, K); r(4, 6, 5, 6, (60, 50, 60)); r(10, 6, 11, 6, (60, 50, 60))
    elif eyes == "sleepy": r(3, 6, 6, 6, tuple(max(0, c - 40) for c in skin)); r(3, 7, 6, 7, K); r(9, 6, 12, 6, tuple(max(0, c - 40) for c in skin)); r(9, 7, 12, 7, K)
    elif eyes == "side": r(3, 6, 6, 7, W); r(9, 6, 12, 7, W); r(5, 6, 6, 7, K); r(11, 6, 12, 7, K)
    # brows
    if brows == "n": r(3, 4, 6, 4, K); r(9, 4, 12, 4, K)
    elif brows == "up": r(3, 3, 6, 3, K); r(9, 3, 12, 3, K)
    elif brows == "worry": r(3, 4, 4, 4, K); r(5, 3, 6, 3, K); r(9, 3, 10, 3, K); r(11, 4, 12, 4, K)
    elif brows == "smug": r(3, 4, 6, 4, K); r(9, 3, 12, 3, K)
    elif brows == "thick": r(3, 4, 7, 5, K); r(8, 4, 12, 5, K)
    # mouth
    if mouth == "c": r(6, 12, 9, 12, K)
    elif mouth == "o": r(5, 11, 10, 13, K); r(6, 11, 9, 11, TEETH); r(6, 13, 9, 13, RED)
    elif mouth == "O": r(6, 10, 9, 14, K); r(7, 13, 8, 13, RED)
    elif mouth == "smirk": r(7, 12, 10, 12, K); p[10, 11] = K
    elif mouth == "smile": r(5, 11, 5, 11, K); r(6, 12, 9, 12, K); r(10, 11, 10, 11, K)
    elif mouth == "wobble": r(5, 12, 6, 12, K); r(7, 11, 8, 11, K); r(9, 12, 10, 12, K)
    elif mouth == "flat": r(5, 12, 10, 12, K)
    for x, y, c in extra: p[x, y] = c
    return im
def save(name, im): im.resize((256, 256), Image.NEAREST).save(f"{OUT}/{name}.png")
# MEDICINE: frazzled, eye bags
med = (196, 140, 100); bags = [(x, 8, BAG) for x in (4, 5, 10, 11)]
save("MED_c", face(med, "n", "flat", "worry", bags)); save("MED_o", face(med, "n", "o", "worry", bags))
save("MED_x", face(med, "wide", "O", "up", bags + [(13, 3, (120, 200, 255)), (13, 4, (120, 200, 255)), (14, 4, (120, 200, 255))]))
# SURGERY: smug
sur = (214, 164, 120)
save("SURG_c", face(sur, "n", "smirk", "smug")); save("SURG_o", face(sur, "n", "o", "smug")); save("SURG_x", face(sur, "wide", "O", "up"))
# ORTHO: thick brows, stubble
ort = (150, 100, 70); stub = [(x, y, (110, 75, 55)) for x in range(4, 12) for y in (14, 15) if (x + y) % 2 == 0]
save("ORTHO_c", face(ort, "n", "flat", "thick", stub)); save("ORTHO_o", face(ort, "n", "o", "thick", stub)); save("ORTHO_x", face(ort, "wide", "O", "up", stub))
# INTERN (DrXQuest hero): shy
inn = (205, 150, 110)
save("INTERN_c", face(inn, "shy", "wobble", "worry")); save("INTERN_o", face(inn, "shy", "o", "worry"))
save("INTERN_x", face(inn, "n", "smile", "n", [(2, 9, (255, 150, 150)), (13, 9, (255, 150, 150))]))
# UNCLE: grey moustache, glasses
unc = (170, 115, 80); G = (200, 200, 205); gl = [(x, 5, K) for x in range(2, 14)] + [(2, 6, K), (7, 6, K), (8, 6, K), (13, 6, K), (2, 7, K), (13, 7, K)]
mus = [(x, 10, G) for x in range(4, 12)] + [(4, 11, G), (11, 11, G), (5, 10, G)]
save("UNCLE_c", face(unc, "n", "wobble", "worry", gl + mus)); save("UNCLE_o", face(unc, "n", "o", "worry", gl + mus))
# stroke-mimic droop: the patient's right side (viewer's left) sags, eye half-shut, mouth corner down
droop = gl + mus + [(3, 6, unc), (4, 6, unc), (5, 6, unc), (6, 6, unc), (3, 7, K), (4, 7, K), (5, 7, K), (6, 7, K),
                    (3, 14, K), (4, 14, K), (5, 13, K), (6, 13, K), (7, 12, K), (8, 12, K), (9, 12, K), (10, 11, K), (11, 11, K),
                    (3, 15, (140, 210, 255))]
save("UNCLE_x", face(unc, "n", "none", "n", droop))
# NEURO: round specs, intense stare
neu = (200, 150, 112); spec = [(x, 5, K) for x in (3, 4, 5, 6, 9, 10, 11, 12)] + [(x, 8, K) for x in (3, 4, 5, 6, 9, 10, 11, 12)] + \
      [(2, 6, K), (2, 7, K), (7, 6, K), (7, 7, K), (8, 6, K), (8, 7, K), (13, 6, K), (13, 7, K)]
save("NEURO_c", face(neu, "n", "smirk", "thick", spec)); save("NEURO_o", face(neu, "n", "o", "thick", spec))
save("NEURO_x", face(neu, "n", "wobble", "worry", spec + [(13, 2, (120, 200, 255)), (13, 3, (120, 200, 255)), (14, 3, (120, 200, 255))]))
# ANAESTHESIA: woken at 3 AM, sleepy lids, mask pulled under the chin
ana = (192, 138, 98); mask = [(x, y, (150, 205, 230)) for x in range(3, 13) for y in (14, 15)]
save("ANAES_c", face(ana, "sleepy", "flat", "n", mask)); save("ANAES_o", face(ana, "sleepy", "o", "n", mask))
save("ANAES_x", face(ana, "wide", "O", "up", mask))
# NEPHROLOGY: big moustache, unimpressed
nep = (176, 122, 88); mo = [(x, 10, (40, 28, 24)) for x in range(4, 12)] + [(x, 11, (40, 28, 24)) for x in (4, 5, 10, 11)]
save("NEPHRO_c", face(nep, "n", "flat", "smug", mo)); save("NEPHRO_o", face(nep, "n", "o", "smug", mo))
save("NEPHRO_x", face(nep, "wide", "O", "up", mo))
print("faces ok")
