# ---------- blocking ----------
for k, who in tl.SPK.items():
    if who: talk(who, k)
for nm in CH:
    n = CH[nm]["face"].node_tree.nodes["EXPR"].inputs[0]; n.default_value = 0.0; key(n, "default_value", 1, "CONSTANT")
    for sd in ("L", "R"): arm(nm, sd, 0.0, 0, 0, 0, "CONSTANT")
    headrot(nm, 0.0, 0, 0, "CONSTANT")
def hide(o, t, h): kc(o, "hide_render", t, h, "CONSTANT")
def bedkey(i, t, x, y, yaw, interp="BEZIER"):
    kc(BED[i], "location", t, Vector((x, y, 0)), interp); kc(BED[i], "rotation_euler", t, Euler((0, 0, math.radians(yaw))), interp)
def walk(nm, t0, t1, p0, p1, yaw0, yaw1):
    place(nm, t0, p0, yaw0); r = CH[nm]["root"]
    kc(r, "location", t1, Vector(p1), "BEZIER"); kc(r, "rotation_euler", t1, Euler((0, 0, math.radians(yaw1))), "BEZIER")
for o in (glu, syr, scanp, mugB): hide(o, 0, True)
hide(glu, 11.25, False); hide(glu, 14.6, True); hide(syr, 12.85, False); hide(syr, 14.6, True)
hide(scanp, 37.95, False); hide(scanp, 40.6, True); hide(mugA, tl.MUGDROP, True); hide(mugB, tl.MUGDROP, False)
kc(scart, "location", 0, Vector((40, 0, 0))); kc(scart, "location", 37.95, Vector((3.35, 2.15, 0))); kc(scart, "location", 40.7, Vector((40, 0, 0)))
hide(probe, 0, False)
# monitors
for i in (1, 3): monstate(f"Mon{i}", 0, 0)
monstate("Mon2", 0, 0)
for k_ in (0, 1): monstate(f"StMon{k_}", 0, 0)
monstate("Mon1", tl.BED1[1], 1); monstate("Mon1", 14.6, 2)
monstate("Mon2", 16.5, 1); monstate("Mon2", 29.0, 0)
monstate("Mon3", tl.BED3[1], 1); monstate("Mon3", 39.3, 2)
for nm in ("Mon1", "Mon2", "Mon3"): monstate(nm, tl.LOOP, len(MON[nm]))
for a0, a1, _ in tl.ALARM:
    for k_ in (0, 1): monstate(f"StMon{k_}", a0, 1); monstate(f"StMon{k_}", a1, 0)
# --- hook: 03:00, the intern stretches by the station ---
place("INTERN", 0, (-6.2, -1.75, 0), 0); place("NURSE", 0, (-6.8, 0.2, 0), 0); place("NURSE2", 0, (-0.95, 0.55, 0), 150)
arm("NURSE", "R", 0.0, -75, 0, 10, "CONSTANT"); arm("NURSE2", "L", 0.0, -140, 0, 10, "CONSTANT")
for t_ in (0.6, 1.4): arm("NURSE2", "L", t_, -120, 0, 10); arm("NURSE2", "L", t_ + 0.4, -140, 0, 10)
kc(CH["RES"]["root"], "rotation_euler", 0, Euler((math.radians(28), 0, 0))); headrot("RES", 0.0, 42, 0, "CONSTANT")
for sd, rz in (("L", 18), ("R", -18)): arm("RES", sd, 0.0, -70, 0, rz, "CONSTANT")
for sd, rz in (("L", 20), ("R", -20)): arm("INTERN", sd, 0.3, -20, 0, rz); arm("INTERN", sd, 0.9, -172, 0, rz); arm("INTERN", sd, 1.9, -168, 0, rz)
headrot("INTERN", 0.9, -14, 0); headrot("INTERN", 1.9, -10, 0)
arm("P2", "R", 0.0, -150, 0, -20, "CONSTANT"); arm("P2", "L", 0.0, -25, 0, 30, "CONSTANT")
# --- the Q-word: freeze ---
for sd in ("L", "R"): arm("INTERN", sd, tl.SCRATCH, -168, 0, 20 if sd == "L" else -20, "CONSTANT"); arm("INTERN", sd, tl.SCRATCH + 0.9, -40, 0, 0)
expr("INTERN", tl.SCRATCH + 0.3, 4.35)
headrot("NURSE", tl.SCRATCH, 0, 0, "CONSTANT"); headrot("NURSE", tl.SCRATCH + 0.35, 0, 22)
arm("NURSE", "R", tl.SCRATCH, -75, 0, 10, "CONSTANT"); arm("NURSE", "R", tl.MUGDROP + 0.1, -30, 0, 10)
kc(mugB, "location", tl.MUGDROP, Vector((-7.15, -1.15, 1.12)), "LINEAR"); kc(mugB, "rotation_euler", tl.MUGDROP, Euler((0, 0, 0)), "LINEAR")
kc(mugB, "location", tl.MUGDROP + 0.4, Vector((-7.0, -1.45, 0.06)), "CONSTANT"); kc(mugB, "rotation_euler", tl.MUGDROP + 0.4, Euler((math.radians(90), 0, math.radians(40))), "CONSTANT")
place("NURSE2", tl.SCRATCH, (-0.95, 0.55, 0), 150); kc(CH["NURSE2"]["root"], "rotation_euler", tl.SCRATCH + 0.4, Euler((0, 0, math.radians(-66))), "BEZIER")
arm("NURSE2", "L", tl.SCRATCH, -140, 0, 10, "CONSTANT"); arm("NURSE2", "L", tl.SCRATCH + 0.5, -10, 0, 0)
headrot("P2", tl.SCRATCH, 0, 0, "CONSTANT"); headrot("P2", tl.SCRATCH + 0.4, 0, 35)
expr("NURSE", tl.SCRATCH + 0.3, 4.35); expr("NURSE2", tl.SCRATCH + 0.3, 4.35)
arm("NURSE", "R", 2.8, -92, 0, 25); arm("NURSE", "R", 4.1, -92, 0, 25); arm("NURSE", "R", 4.3, 0)
# --- arrival 1: bed rolls in from the lift ---
b0, b1 = tl.BED1
bedkey(1, 0, -11.5, 0.6, 90, "CONSTANT"); bedkey(1, b0, -11.5, 0.6, 90, "LINEAR"); bedkey(1, b1 - 0.3, -5.6, 0.9, 60); bedkey(1, b1, -4.2, 1.55, 0)
bedkey(1, b1 + 0.15, -4.2, 1.55, -4); bedkey(1, b1 + 0.3, -4.2, 1.55, 0)
place("NURSE2", b0, (-12.9, 0.6, 0), 90); kc(CH["NURSE2"]["root"], "location", b1 - 0.1, Vector((-5.7, 0.7, 0)), "LINEAR")
kc(CH["NURSE2"]["root"], "location", b1 + 0.5, Vector((-3.15, 0.3, 0)), "BEZIER"); kc(CH["NURSE2"]["root"], "rotation_euler", b1 + 0.5, Euler((0, 0, math.radians(25))), "BEZIER")
arm("NURSE2", "L", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "R", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "L", b1 + 0.4, -20); arm("NURSE2", "R", b1 + 0.4, -20)
arm("NURSE2", "R", 5.6, -150, 0, -20); arm("NURSE2", "R", 6.6, -150, 0, -20); arm("NURSE2", "R", 6.9, -10)
expr("P1", b0, 14.6); arm("P1", "L", b0, -15, 0, 20, "CONSTANT"); arm("P1", "R", b0, -5, 0, -5, "CONSTANT")
place("NURSE", 4.35, (-5.6, 0.1, 0), 40)
# --- intern panics (i2) ---
place("INTERN", 6.95, (-2.9, -0.5, 0), -25)
for i_, t_ in enumerate((6.95, 7.35, 7.75, 8.15, 8.55)):
    up = -165 if i_ % 2 == 0 else -120
    arm("INTERN", "L", t_, up, 0, 25, "BEZIER" if i_ else "CONSTANT"); arm("INTERN", "R", t_, -120 if i_ % 2 == 0 else -165, 0, -25, "BEZIER" if i_ else "CONSTANT")
arm("INTERN", "L", 9.0, -150, 0, 25); arm("INTERN", "R", 9.0, -150, 0, -25)
expr("INTERN", 6.95, 9.1)
# --- sugar first (n3, n4): glucometer, then dextrose ---
place("NURSE", 11.25, (-5.05, 1.05, 0), 70); place("NURSE2", 11.25, (-3.15, 0.3, 0), 50); place("INTERN", 11.25, (-2.6, -0.4, 0), -30)
for sd in ("L", "R"): arm("INTERN", sd, 11.25, 0, 0, 0, "CONSTANT")
arm("NURSE", "R", 11.25, -70, 0, 0, "CONSTANT"); arm("NURSE", "R", tl.GLU - 0.15, -70, 0, 0); arm("NURSE", "R", tl.GLU, -125, 0, -25)
arm("NURSE", "R", 12.85, -125, 0, -25); arm("NURSE", "R", 13.2, -20)
arm("NURSE", "L", 12.85, -30); arm("NURSE", "L", tl.D50, -75, 0, 0)
for t_ in (13.7, 14.0): arm("NURSE", "L", t_, -82, 0, 0); arm("NURSE", "L", t_ + 0.15, -72, 0, 0)
# --- P1 wakes up (p1) ---
kc(CH["P1"]["root"], "rotation_euler", 14.6, Euler((math.radians(-48), 0, 0)), "BEZIER"); kc(CH["P1"]["root"], "rotation_euler", 14.95, Euler((math.radians(-8), 0, 0)), "BEZIER")
headrot("P1", 15.0, 0, 0); headrot("P1", 15.4, 0, 30); headrot("P1", 15.9, 0, -30); headrot("P1", 16.4, 0, 0)
arm("P1", "L", 14.9, -40, 0, 30); arm("P1", "R", 14.9, -40, 0, -30)
place("INTERN", 14.7, (-3.3, -0.2, 0), 20); place("NURSE", 14.7, (-5.05, 1.05, 0), 70)
# --- arrival 2: bay 2, SpO2 84 while she chats on the phone ---
place("NURSE2", 16.5, (-1.15, 0.1, 0), 20); place("INTERN", 16.5, (1.25, -0.35, 0), -20); place("NURSE", 16.5, (-1.8, 1.0, 0), 60)
arm("NURSE2", "R", 16.6, -150, 0, -10); arm("NURSE2", "R", 18.0, -150, 0, -10); arm("NURSE2", "R", 18.3, 0)
for t_ in (18.3, 18.8, 19.3, 19.8): headrot("P2", t_, 6, 10); headrot("P2", t_ + 0.25, -4, -8)
arm("P2", "L", 18.3, -50, 0, 40); arm("P2", "L", 18.8, -20, 0, 30); arm("P2", "L", 19.3, -55, 0, 40); arm("P2", "L", 19.9, -25, 0, 30)
for i_, t_ in enumerate((20.35, 20.75, 21.15, 21.55, 21.95)):
    arm("INTERN", "L", t_, -165 if i_ % 2 == 0 else -120, 0, 25, "BEZIER" if i_ else "CONSTANT"); arm("INTERN", "R", t_, -120 if i_ % 2 == 0 else -165, 0, -25, "BEZIER" if i_ else "CONSTANT")
arm("INTERN", "L", 22.5, -20); arm("INTERN", "R", 22.5, -20); expr("INTERN", 20.35, 22.5)
# n6 "We are the ICU." deadpan
place("NURSE2", 22.55, (-1.2, -0.3, 0), 45); arm("NURSE2", "L", 22.55, -20, 0, 0, "CONSTANT"); arm("NURSE2", "R", 22.55, -20, 0, 0, "CONSTANT")
arm("NURSE2", "L", 22.9, -85, 0, -60); arm("NURSE2", "R", 22.9, -80, 0, 60)   # arms folded
expr("INTERN", 22.6, 24.2)
# --- look at the wave (n7) ---
place("NURSE", 26.4, (0.95, 1.05, 0), -90); place("NURSE2", 26.4, (-1.3, 0.2, 0), 30); place("INTERN", 26.4, (1.7, -0.5, 0), -35)
arm("P2", "L", 26.4, -40, 0, 85, "CONSTANT"); expr("P2", 26.4, 28.2)
for sd in ("L", "R"): arm("NURSE", sd, 26.4, -70, 0, 0, "CONSTANT")
for t_ in (26.8, 27.3, 27.8): arm("NURSE", "L", t_, -60, 0, 10); arm("NURSE", "R", t_, -60, 0, -10); arm("NURSE", "L", t_ + 0.25, -78, 0, -5); arm("NURSE", "R", t_ + 0.25, -78, 0, 5)
arm("NURSE", "R", tl.FIX2, -95, 0, -10); arm("NURSE", "R", 29.0, -60, 0, 0)
arm("P2", "L", 29.4, -25, 0, 30)
# --- arrival 3: he's back ---
b0, b1 = tl.BED3
bedkey(3, 0, 11.5, 0.6, -90, "CONSTANT"); bedkey(3, b0, 11.5, 0.6, -90, "LINEAR"); bedkey(3, b1 - 0.3, 5.6, 0.9, -60); bedkey(3, b1, 4.2, 1.55, 0)
bedkey(3, b1 + 0.15, 4.2, 1.55, 4); bedkey(3, b1 + 0.3, 4.2, 1.55, 0)
place("NURSE2", b0, (12.9, 0.6, 0), -90); kc(CH["NURSE2"]["root"], "location", b1 - 0.1, Vector((5.7, 0.7, 0)), "LINEAR")
kc(CH["NURSE2"]["root"], "location", b1 + 0.5, Vector((3.1, 0.3, 0)), "BEZIER"); kc(CH["NURSE2"]["root"], "rotation_euler", b1 + 0.5, Euler((0, 0, math.radians(-20))), "BEZIER")
arm("NURSE2", "L", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "R", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "L", b1 + 0.4, -20); arm("NURSE2", "R", b1 + 0.4, -20)
expr("NURSE2", 31.3, 32.4); arm("NURSE2", "L", 31.3, -160, 0, 20); arm("NURSE2", "R", 31.3, -160, 0, -20); arm("NURSE2", "L", 32.3, -20); arm("NURSE2", "R", 32.3, -20)
arm("P3", "L", b0, -45, 0, 15, "CONSTANT"); arm("P3", "R", b0, -45, 0, -15, "CONSTANT")
for t_ in (32.4, 32.9, 33.4): headrot("P3", t_, 0, 12); headrot("P3", t_ + 0.25, 0, -12)
place("NURSE", b0, (1.5, 0.2, 0), 0)
# --- i4 "CT brai-", then the glare ---
place("INTERN", 33.7, (3.0, -0.6, 0), 0); place("NURSE", 33.7, (5.25, 0.55, 0), -25); place("NURSE2", 33.7, (2.25, 0.7, 0), 25)
arm("INTERN", "R", 33.7, -20, 0, 0, "CONSTANT"); arm("INTERN", "R", 34.3, -90, 0, 30); arm("INTERN", "R", 35.3, -90, 0, 30); arm("INTERN", "R", tl.GLARE, -20)
expr("NURSE", tl.GLARE, 37.95); expr("NURSE2", tl.GLARE, 37.95); expr("INTERN", tl.GLARE + 0.1, 37.95)
for nm in ("NURSE", "NURSE2"):
    arm(nm, "L", tl.GLARE, -85, 0, -60, "CONSTANT"); arm(nm, "R", tl.GLARE, -80, 0, 60, "CONSTANT")
headrot("INTERN", tl.GLARE + 0.2, 0, 0); headrot("INTERN", tl.GLARE + 0.8, 0, 35)
# --- bladder scan (i5), relief (p4) ---
place("INTERN", 37.95, (3.4, 0.85, 0), 90); headrot("INTERN", 37.95, 18, 0, "CONSTANT")
arm("INTERN", "R", 37.95, -75, 0, 0, "CONSTANT"); arm("INTERN", "L", 37.95, -20, 0, 0, "CONSTANT")
for t_ in (38.2, 38.6, 39.0): arm("INTERN", "R", t_, -70, 0, 8); arm("INTERN", "R", t_ + 0.2, -78, 0, -8)
place("NURSE", 37.95, (5.25, 0.55, 0), -25); place("NURSE2", 37.95, (2.25, 0.4, 0), 25)
for nm in ("NURSE", "NURSE2"):
    for sd in ("L", "R"): arm(nm, sd, 37.95, -20, 0, 0, "CONSTANT")
expr("P3", 39.4, tl.LOOP); arm("P3", "L", 39.4, -20, 0, 10); arm("P3", "R", 39.4, -20, 0, -10); headrot("P3", 39.4, -10, 0)
# --- 04:00 calm, the intern stretches again (i6) ---
for i, pv in enumerate(hands): kc(pv, "rotation_euler", 40.7, Euler((0, math.radians(0 if i == 0 else -120), 0)), "CONSTANT")
place("INTERN", 40.7, (0, -1.35, 0), 0); headrot("INTERN", 40.7, 0, 0, "CONSTANT")
place("NURSE", 40.7, (-1.45, -0.15, 0), 0); place("NURSE2", 40.7, (1.5, -0.1, 0), 0)
arm("NURSE", "L", 40.7, -75, 0, 10, "CONSTANT"); arm("NURSE", "R", 40.7, -60, 0, -10, "CONSTANT")
arm("NURSE2", "L", 40.7, -20, 0, 0, "CONSTANT"); arm("NURSE2", "R", 40.7, -20, 0, 0, "CONSTANT")
for sd, rz in (("L", 20), ("R", -20)):
    arm("INTERN", sd, 40.7, -20, 0, 0, "CONSTANT"); arm("INTERN", sd, 41.2, -172, 0, rz); arm("INTERN", sd, 42.6, -168, 0, rz); arm("INTERN", sd, 43.0, -60, 0, rz)
headrot("INTERN", 41.2, -14, 0); headrot("INTERN", 42.6, -10, 0); headrot("INTERN", 42.9, 0, 0)
# n9: both nurses whip round
for nm, yaw in (("NURSE", 52), ("NURSE2", -51)):
    kc(CH[nm]["root"], "rotation_euler", 42.62, Euler((0, 0, 0)), "CONSTANT"); kc(CH[nm]["root"], "rotation_euler", 42.82, Euler((0, 0, math.radians(yaw))), "BEZIER")
    expr(nm, 42.7, tl.END)
arm("NURSE", "R", 42.62, -60, 0, -10, "CONSTANT"); arm("NURSE", "R", 42.85, -92, 0, 0)
arm("NURSE2", "L", 42.62, -20, 0, 0, "CONSTANT"); arm("NURSE2", "L", 42.85, -92, 0, 0)
expr("INTERN", 42.8, tl.END)
# the loop: every alarm again; the resident jolts awake
kc(CH["RES"]["root"], "rotation_euler", tl.LOOP, Euler((math.radians(28), 0, 0)), "CONSTANT"); kc(CH["RES"]["root"], "rotation_euler", tl.LOOP + 0.2, Euler((math.radians(-5), 0, 0)), "BEZIER")
headrot("RES", tl.LOOP, 42, 0, "CONSTANT"); headrot("RES", tl.LOOP + 0.2, -10, 0); expr("RES", tl.LOOP + 0.1, tl.END)
for sd, rz in (("L", 30), ("R", -30)): arm("RES", sd, tl.LOOP + 0.2, -160, 0, rz)
expr("P2", tl.LOOP, tl.END)
# alarm light
AL = bpy.data.lights.new("AlarmL", "AREA"); AL.color = (1, 0.08, 0.06); AL.size = 14; AL.energy = 0
alo = bpy.data.objects.new("AlarmL", AL); sc.collection.objects.link(alo); alo.location = (0, -1.5, 4.3)
bem = BEACON.node_tree.nodes["P"].inputs["Emission Strength"]
def alarmkey(t, on):
    AL.energy = 2200 if on else 0; key(AL, "energy", F(t), "CONSTANT"); bem.default_value = 14 if on else 0.3; key(bem, "default_value", F(t), "CONSTANT")
alarmkey(0, False)
for a0, a1, _ in tl.ALARM:
    t_ = a0; on = True
    while t_ < a1:
        if not any(d0 <= t_ < d1 for d0, d1, _ in tl.D): alarmkey(t_, on)
        t_ += 0.2; on = not on
    alarmkey(a1, False)
