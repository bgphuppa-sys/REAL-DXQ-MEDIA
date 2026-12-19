# timeline: "The intern said 'quiet night'" (ICU, Blender)
FPS = 30
L = {"i1": 0.10, "n1": 2.55, "n2": 4.60, "i2": 6.95, "n3": 11.25, "n4": 12.85, "p1": 14.70, "n5": 16.60, "p2": 18.30, "i3": 20.35,
     "n6": 22.55, "n7": 26.40, "n8": 30.30, "p3": 32.35, "i4": 33.70, "i5": 37.95, "p4": 39.40, "i6": 41.00, "n9": 42.65, "z1": 44.60}
SPK = {"i1": "INTERN", "n1": "NURSE", "n2": "NURSE2", "i2": "INTERN", "n3": "NURSE", "n4": "NURSE", "p1": "P1", "n5": "NURSE2", "p2": "P2",
       "i3": "INTERN", "n6": "NURSE2", "n7": "NURSE", "n8": "NURSE2", "p3": "P3", "i4": "INTERN", "i5": "INTERN", "p4": "P3", "i6": "INTERN",
       "n9": "NURSE", "z1": None}
END = 51.8
SHOTS = [(0.0, "c_hook"), (2.2, "c_freeze"), (2.55, "c_nurse"), (4.35, "c_alarm"), (6.95, "c_i2"), (11.25, "c_glu"), (14.7, "c_p1"),
         (16.5, "c_alarm2"), (18.3, "c_p2"), (20.35, "c_i3"), (22.55, "c_n6"), (26.4, "c_probe"), (29.9, "c_alarm3"), (32.35, "c_p3"),
         (33.7, "c_i4"), (35.35, "c_glare"), (37.95, "c_scan"), (39.4, "c_relief"), (40.7, "c_calm"), (42.6, "c_dare"), (44.3, "c_end")]
CUTS = [s for s, _ in SHOTS]
SCRATCH = 2.2
MUGDROP = 2.25
ALARM = [(4.35, 7.0, 1), (16.5, 18.3, 2), (29.9, 32.3, 3), (43.35, END, 0)]   # red room-light flashing (start, end, bay; 0 = every bay)
BED1 = (4.35, 5.4)       # bed 1 rolls in from the left doors
BED3 = (29.9, 30.9)      # bed 3 rolls in from the right doors
GLU = 12.75              # glucometer reads 38
D50 = 13.4               # dextrose pushed
FIX2 = 28.2              # probe moved: SpO2 climbs to 98 by 29.0
SCAN = 38.7              # bladder scanner reads 900 mL
GLARE = 35.55            # everyone glares at "CT brai-"
LOOP = 43.35             # every alarm goes off again
# decision freezes: the 3D plate holds while the "WHAT FIRST?" overlay counts down
D = [(9.1, 11.2, 9.05), (24.25, 26.35, 24.2), (35.8, 37.9, 35.75)]
DQ = ["SLURRED SPEECH + WEAK ARM", "SpO2 84% · CHATTING ON THE PHONE", "78 · CONFUSED · BELLY PAIN"]
HOLDE = 44.6             # plate held from here (end card)
