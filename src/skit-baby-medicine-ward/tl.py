# timeline: "POV: a baby is coming. This is the medicine ward."
FPS = 30
L = {"mo1": 0.10, "m1": 2.05, "s1": 6.35, "ob1": 10.45, "m2": 13.6, "mo2": 16.6, "i1": 18.6, "q1": 22.4, "a1": 27.8, "m3": 35.2, "n1": 38.6}
DUR = {"mo1": 1.77, "m1": 3.71, "s1": 3.88, "ob1": 2.97, "m2": 2.07, "mo2": 1.73, "i1": 1.9, "q1": 3.03, "a1": 5.03, "m3": 3.11, "n1": 6.27}
SPK = {"mo1": "MUM", "m1": "MED", "s1": "SURG", "ob1": None, "m2": "MED", "mo2": "MUM", "i1": "INTERN", "q1": None, "a1": None, "m3": "MED", "n1": None}
END = 45.6
SHOTS = [(0.0, "c_mum1"), (1.0, "c_med1"), (3.4, "c_wide1"), (6.35, "c_surg1"), (8.3, "c_surg2"), (10.45, "c_phone"), (12.4, "c_mum2"),
         (13.6, "c_med2"), (15.3, "c_race"), (16.6, "c_brake"), (18.6, "c_intern"), (20.6, "c_freeze"), (21.4, "c_peek"),
         (27.8, "c_deliver"), (30.5, "c_med3"), (33.0, "c_baby"), (35.2, "c_three"), (37.2, "c_point"), (38.6, "c_end")]
CUTS = [s for s, _ in SHOTS]
KICK = 5.55
RACE0, RACE1 = 15.3, 16.6
SCRATCH = 20.6
CROWN = 21.5            # stamp: HEAD CROWNING
Q0, Q1 = 22.3, 27.7     # quiz overlay; the 3D plate is held during it
HOLDQ = 22.2            # plate frame time held through the quiz
OPT_T = [23.45, 23.95, 24.45]
CD = [25.6, 26.3, 27.0]
BABY = 33.0
POINT = 37.2
HOLDE = 39.4            # plate held after this (end card)
