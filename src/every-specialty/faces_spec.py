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
# five-reel batch: family, partner, tired intern, specialists, relatives
BD = [(7, 2, (200, 30, 40)), (8, 2, (200, 30, 40))]; WR = lambda sk: [(x, 9, tuple(max(0, c - 35) for c in sk)) for x in (2, 3, 12, 13)]
def moust(c): return [(x, 10, c) for x in range(4, 12)] + [(4, 11, c), (11, 11, c)]
mm = (192, 134, 96); four("MUM", mm, "n", "smile", "up", BD + LASH)
four("DAD", (176, 122, 86), "n", "flat", "thick", moust((50, 40, 36)))
au = (206, 154, 112); four("AUNTY", au, "side", "smirk", "smug", BD + LASH)
four("UNCLE", (168, 112, 80), "n", "smile", "n", moust((185, 185, 190)))
gr = (184, 132, 100); four("GRAN", gr, "n", "wobble", "worry", GL((150, 150, 160)) + BD + WR(gr))
four("COUSIN", (200, 146, 104), "side", "smile", "smug", [])
lv = (214, 164, 126); ANG = [(3, 3, K), (4, 3, K), (5, 4, K), (6, 4, K), (9, 4, K), (10, 4, K), (11, 3, K), (12, 3, K)]
four("LOVE", lv, "n", "flat", "up", LASH + [(2, 9, BL), (13, 9, BL)], s=face(lv, "n", "flat", "none", LASH + ANG))
ol = (196, 142, 104); heavy = [(x, y, BAG) for x in (3, 4, 5, 6, 9, 10, 11, 12) for y in (8,)] + [(x, y, (115, 80, 62)) for x in range(4, 12) for y in (13, 14, 15) if (x + y) % 2]
four("OLD", ol, "sleepy", "flat", "n", heavy, x=face(ol, "sleepy", "O", "n", heavy), s=face(ol, "closed", "flat", "n", heavy))
four("RADIO", (198, 146, 108), "sleepy", "smirk", "n", GL((30, 30, 34)))
four("COMMED", (188, 130, 92), "n", "smile", "up", LASH)
four("ATTA", (170, 114, 78), "wide", "flat", "worry", moust((30, 22, 20)))
four("ATTB", (204, 150, 110), "n", "wobble", "worry", BD + LASH)
four("ATTC", (156, 102, 70), "side", "smirk", "smug", moust((40, 30, 26)))
four("ATTD", (186, 128, 90), "n", "flat", "n", [])
four("ATTE", (196, 140, 102), "shy", "smile", "up", BD + LASH + WR((196, 140, 102)))
# vasculitis quiz specialists
four("ENT", (182, 122, 84), "n", "smile", "n", moust((40, 30, 26)))
four("PAEDS", (210, 158, 118), "wide", "smile", "up", LASH + [(2, 9, BL), (13, 9, BL)])
four("EYE", (192, 138, 100), "n", "flat", "n", GL((40, 60, 120)) + LASH)
four("PULMO", (174, 116, 80), "n", "flat", "thick", moust((60, 60, 64)))
