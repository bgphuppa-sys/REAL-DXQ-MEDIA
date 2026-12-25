# pixel faces for "every specialty's first move" (original designs). Base generator from the numbers-lie skit.
import sys
OUTDIR = sys.argv[1]; BASE = sys.argv[2]
sys.argv = [sys.argv[0], OUTDIR]; exec(open(BASE).read())
SWEAT = [(13, 3, (120, 200, 255)), (13, 4, (120, 200, 255)), (14, 4, (120, 200, 255))]
BL = (255, 150, 150); GL = lambda c=K: [(x, 5, c) for x in range(2, 14)] + [(2, 6, c), (7, 6, c), (8, 6, c), (13, 6, c), (2, 7, c), (13, 7, c), (7, 5, c)]
LASH = [(3, 5, K), (12, 5, K)]
def four(nm, skin, base_eyes, base_mouth, brows, extra, x=None, s=None):
    save(nm + "_c", face(skin, base_eyes, base_mouth, brows, extra)); save(nm + "_o", face(skin, base_eyes, "o", brows, extra))
    save(nm + "_x", x or face(skin, "wide", "O", "up", extra + SWEAT)); save(nm + "_s", s or face(skin, "side", "smirk", "smug", extra))
# reuse existing designs, add a smug variant
med = (196, 140, 100); bags = [(x, 8, BAG) for x in (4, 5, 10, 11)]
save("MED_s", face(med, "side", "smirk", "smug", bags))
sur = (214, 164, 120); save("SURG_s", face(sur, "side", "smirk", "smug"))
ort = (150, 100, 70); stub = [(x, y, (110, 75, 55)) for x in range(4, 12) for y in (14, 15) if (x + y) % 2 == 0]
save("ORTHO_s", face(ort, "n", "smile", "thick", stub))
four("CARD", (222, 172, 130), "n", "smirk", "smug", [(4, 2, K), (5, 2, K), (6, 2, K)])
four("NEPH", (176, 120, 86), "n", "flat", "smug", [(x, 10, (40, 28, 22)) for x in range(4, 12)] + [(4, 11, (40, 28, 22)), (11, 11, (40, 28, 22))])
four("PSY", (172, 122, 88), "shy", "smile", "n", GL())
four("ER", (198, 140, 98), "n", "flat", "thick", [])
four("ENDO", (232, 186, 150), "n", "smile", "up", LASH + [(2, 9, BL), (13, 9, BL)])
four("NEURO2", (226, 182, 146), "n", "flat", "thick", GL((60, 60, 70)))
four("ID", (160, 106, 76), "n", "flat", "n", LASH)
four("GASTRO", (204, 150, 108), "n", "smile", "n", GL((120, 70, 30)))
pat = (170, 118, 84); pst = [(x, y, (130, 95, 70)) for x in range(4, 12) for y in (13, 14, 15) if (x + y) % 2]
four("PAT", pat, "n", "wobble", "worry", pst, s=face(pat, "closed", "smile", "n", pst + [(2, 9, BL), (13, 9, BL)]))
nu = (168, 113, 79); lash = [(3, 5, K), (12, 5, K)]
four("NURSE", nu, "n", "flat", "n", lash)
print("spec faces ok")
# New Year's Eve episode: intern + dermatology
inn = (205, 150, 110); ib = [(x, 8, BAG) for x in (4, 5, 10, 11)]; TEAR = (90, 180, 255)
four("INTERN", inn, "n", "wobble", "worry", ib, s=face(inn, "closed", "wobble", "worry", ib + [(x, y, TEAR) for x in (4, 11) for y in (8, 9, 10, 11)]))
dm = (240, 200, 170); glow = LASH + [(2, 9, BL), (3, 9, BL), (12, 9, BL), (13, 9, BL), (4, 2, W), (5, 2, W), (2, 8, W), (13, 8, W)]
four("DERM", dm, "n", "smile", "up", glow)
# ward-rounds episode: consultant and four student types
sr = (188, 136, 100); GR = (150, 150, 158); mo = [(x, 10, GR) for x in range(4, 12)] + [(4, 11, GR), (11, 11, GR)]
four("SIR", sr, "n", "flat", "thick", GL((60, 60, 70)) + mo, s=face(sr, "n", "smile", "smug", GL((60, 60, 70)) + mo))
four("NODDER", (206, 152, 114), "n", "smile", "up", LASH + [(2, 9, BL), (13, 9, BL)])
four("CALLER", (170, 116, 82), "side", "flat", "up", LASH)
four("WRONG", (216, 168, 126), "n", "smile", "smug", [], s=face((216, 168, 126), "closed", "smile", "smug", []))
four("TOPPER", (194, 142, 104), "n", "smile", "up", GL((40, 60, 130)) + LASH)
