# Reel "NBM SINCE MIDNIGHT" (short format, ~19 s) timeline, seconds
FPS = 30
SKIT = "nbm"; SPEC = "ANAES"
L = {"a1": 0.15, "u1": 4.45, "w1": 6.95, "a2": 10.75, "u2": 12.6, "e1": 15.1}
SPK = {"a1": "ANAES", "u1": "UNCLE", "w1": "AUNTY", "a2": "ANAES", "u2": "UNCLE", "e1": None}
DUR = {"a1": 4.18, "u1": 2.37, "w1": 3.46, "a2": 1.47, "u2": 2.33, "e1": 3.65}
END = 19.4; HOLD_END = END
AUNTYIN = L["w1"] - 0.75
SHOTS = [(0.0, "c_open"), (1.5, "c_uncle1"), (2.9, "c_anaes1"), (4.4, "c_uncle2"), (5.75, "c_samosa"), (6.75, "c_aunty1"),
         (8.5, "c_anaes2"), (9.6, "c_aunty2"), (10.7, "c_anaes3"), (12.5, "c_uncle3"), (14.9, "c_wide"), (17.1, "c_uncle4")]
CUTS = [s for s, _ in SHOTS[1:]]
