# Skit #03 "SpO2 84%" (THE NUMBERS LIE, part 1) timeline, seconds
FPS = 30
SKIT = "spo2"; SPEC = "ANAES"
L = {"i1": 0.10, "m1": 3.0, "a1": 7.7, "u1": 11.25, "q1": 13.0, "i2": 19.0, "m2": 23.9, "u2": 27.1, "a2": 31.3, "e1": 34.5}
SPK = {"i1": "INTERN", "m1": "MED", "a1": "ANAES", "u1": "UNCLE", "q1": None, "i2": "INTERN", "m2": "MED", "u2": "UNCLE", "a2": "ANAES", "e1": None}
DUR = {"i1": 2.75, "m1": 4.5, "a1": 3.24, "u1": 1.39, "q1": 4.65, "i2": 4.59, "m2": 2.75, "u2": 4.05, "a2": 3.01, "e1": 6.02}
END = 41.1; Q0, Q1 = 12.85, 18.9; OPT_T = [L["q1"] + 1.58, L["q1"] + 2.26, L["q1"] + 3.28]; CD = [17.45, 17.95, 18.45]
SCRATCH = L["i2"] + 3.8; FIX = 25.9; FIXED = 26.9; HOLD_END = L["e1"] - 0.25
SHOTS = [(0.0, "c_open"), (1.5, "c_uncle1"), (2.6, "c_med1"), (4.3, "c_monitor1"), (5.8, "c_wide"), (7.2, "c_spec1"), (8.9, "c_spec2"),
         (11.1, "c_uncle2"), (18.9, "c_intern2"), (21.6, "c_monitor2"), (SCRATCH, "c_freeze"), (23.8, "c_med2"), (25.2, "c_fix"),
         (26.0, "c_monitor3"), (27.0, "c_uncle3"), (31.2, "c_spec3"), (L["e1"] - 0.5, "c_end")]
CUTS = [s for s, _ in SHOTS[1:]]
