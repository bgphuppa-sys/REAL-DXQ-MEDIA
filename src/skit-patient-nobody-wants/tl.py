# timeline for the DrXQuest night-duty skit: "The patient nobody wants"
FPS = 30
L = {"m1": 0.10, "s1": 5.2, "s2": 9.4, "o1": 13.1, "m2": 17.9, "i1": 22.1, "u1": 27.6, "m3": 30.3, "n1": 34.3}
DUR = {"m1": 4.54, "s1": 3.18, "s2": 3.22, "o1": 4.37, "m2": 1.49, "i1": 2.3, "u1": 2.52, "m3": 2.35, "n1": 4.33}
SPK = {"m1": "MED", "s1": "SURG", "s2": "SURG", "o1": "ORTHO", "m2": "MED", "i1": "INTERN", "u1": "UNCLE", "m3": "MED", "n1": None}
END = 39.6
# shots: (start, camera name)
SHOTS = [(0.0, "c_med1"), (1.55, "c_uncle1"), (3.0, "c_med2"), (4.64, "c_wide1"), (5.2, "c_surg1"), (6.85, "c_surg2"),
         (8.4, "c_ct"), (9.4, "c_film"), (11.0, "c_surg3"), (12.62, "c_wide2"), (13.1, "c_ortho1"), (15.0, "c_ortho2"),
         (17.5, "c_med3"), (19.4, "c_wide3"), (22.0, "c_intern"), (24.45, "c_freeze"), (26.0, "c_bag"), (27.6, "c_uncle2"),
         (30.15, "c_three"), (32.75, "c_point"), (34.1, "c_end")]
CUTS = [s for s, _ in SHOTS]
KICK = 4.25          # medicine shoves the bed
SWING = 16.95        # ortho bats the bed away
TAPS = [13.35, 13.75]
SCRATCH = 24.45      # record scratch freeze
BAG0, BAG1 = 26.2, 27.4
MONT0, MONT1 = 19.4, 22.0
