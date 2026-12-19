# extra 16x16 pixel faces for the ICU skit (original designs); reuses face() from faces.py
import sys
src = open(sys.argv[2]).read().split("# MEDICINE")[0]; sys.argv = [sys.argv[0], sys.argv[1]]; exec(src)
SWEAT = (120, 200, 255); BLUSH = (255, 150, 150); LASH = K
# NURSE: ICU sister, 20 years in. Lashes, calm; x = the glare
nu = (168, 113, 79); lash = [(3, 5, LASH), (12, 5, LASH)]
save("NURSE_c", face(nu, "n", "flat", "n", lash)); save("NURSE_o", face(nu, "n", "o", "n", lash))
g = face(nu, "closed", "flat", "n", lash); p = g.load()
for x in range(3, 7): p[x, 4] = K; p[x + 6, 4] = K
p[3, 3] = K; p[12, 3] = K; p[6, 5] = K; p[9, 5] = K   # angled brows
save("NURSE_x", g)
# NURSE2: younger ICU nurse, rosy cheeks; x = horror
n2 = (201, 148, 112); ch = [(2, 9, BLUSH), (13, 9, BLUSH)]
save("NURSE2_c", face(n2, "n", "smile", "up", ch + [(3, 5, K), (12, 5, K)])); save("NURSE2_o", face(n2, "n", "o", "up", ch + [(3, 5, K), (12, 5, K)]))
save("NURSE2_x", face(n2, "wide", "O", "up", [(13, 3, SWEAT), (13, 4, SWEAT)]))
# RES: night resident asleep at the desk (c = asleep, x = jolted awake)
rs = (196, 140, 100); bags = [(x, 8, BAG) for x in (4, 5, 10, 11)]
save("RES_c", face(rs, "closed", "c", "n", bags)); save("RES_o", face(rs, "closed", "o", "n", bags))
save("RES_x", face(rs, "wide", "O", "up", bags + [(13, 3, SWEAT), (13, 4, SWEAT), (14, 4, SWEAT)]))
# P1: middle-aged man. c/o = alert; x = drowsy, droopy (low sugar)
p1 = (160, 104, 72); stub = [(x, y, (120, 80, 60)) for x in range(4, 12) for y in (14, 15) if (x + y) % 2]
save("P1_c", face(p1, "n", "flat", "n", stub)); save("P1_o", face(p1, "n", "o", "n", stub))
d = face(p1, "shy", "flat", "worry", stub); q = d.load()
for x in range(5, 11): q[x, 12] = p1
q[5, 12] = K; q[6, 12] = K; q[7, 12] = K; q[8, 13] = K; q[9, 13] = K; q[10, 13] = K   # drooping mouth
save("P1_x", d)
# P2: chatty woman on the phone. x = mildly offended
p2 = (214, 160, 124)
save("P2_c", face(p2, "n", "smile", "up", [(3, 5, K), (12, 5, K)])); save("P2_o", face(p2, "n", "o", "up", [(3, 5, K), (12, 5, K)]))
save("P2_x", face(p2, "side", "smirk", "smug", [(3, 5, K), (12, 5, K)]))
print("icu faces ok")
