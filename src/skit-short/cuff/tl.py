# Reel "THE RAKHI CUFF" (short format, ~18 s) timeline, seconds
FPS = 30
SKIT = "cuff"; SPEC = None
L = {"i1": 0.15, "m1": 2.65, "i2": 5.5, "m2": 7.7, "u1": 9.5, "e1": 13.0}
SPK = {"i1": "INTERN", "m1": "MED", "i2": "INTERN", "m2": "MED", "u1": "UNCLE", "e1": None}
DUR = {"i1": 2.37, "m1": 2.71, "i2": 2.03, "m2": 1.24, "u1": 2.07, "e1": 4.39}
END = 18.1; HOLD_END = END
PULL = 9.15; FIX = 11.7; FIXED = 12.5; TIE = L["e1"] + 2.0
SHOTS = [(0.0, "c_open"), (1.3, "c_intern1"), (2.45, "c_med1"), (3.9, "c_cuff1"), (5.45, "c_intern2"), (7.65, "c_med2"),
         (8.9, "c_fix"), (9.9, "c_uncle1"), (11.6, "c_monitor"), (13.0, "c_wide"), (15.5, "c_uncle2")]
CUTS = [s for s, _ in SHOTS[1:]]
