# Skit #04 "K+ 7.8" (THE NUMBERS LIE, part 2) timeline, seconds
FPS = 30
SKIT = "kplus"; SPEC = "NEPHRO"
L = {"i1": 0.10, "m1": 3.55, "a1": 7.9, "u1": 11.35, "q1": 13.6, "i2": 20.3, "m2": 24.8, "u2": 27.8, "a2": 32.0, "e1": 35.25}
SPK = {"i1": "INTERN", "m1": "MED", "a1": "NEPHRO", "u1": "UNCLE", "q1": None, "i2": "INTERN", "m2": "MED", "u2": "UNCLE", "a2": "NEPHRO", "e1": None}
DUR = {"i1": 3.39, "m1": 4.27, "a1": 3.43, "u1": 2.09, "q1": 6.06, "i2": 4.31, "m2": 2.79, "u2": 4.03, "a2": 3.07, "e1": 6.44}
END = 42.3; Q0, Q1 = 13.5, 20.2; OPT_T = [L["q1"] + 2.62, L["q1"] + 3.24, L["q1"] + 4.68]; CD = [18.75, 19.25, 19.75]
SCRATCH = L["i2"] + 3.34; FIX = 26.7; FIXED = 27.6; HOLD_END = L["e1"] - 0.25
SHOTS = [(0.0, "c_open"), (1.6, "c_uncle1"), (3.15, "c_med1"), (4.9, "c_monitor1"), (6.3, "c_wide"), (7.4, "c_spec1"), (9.3, "c_spec2"),
         (11.2, "c_uncle2"), (20.2, "c_intern2"), (22.4, "c_monitor2"), (SCRATCH, "c_freeze"), (24.7, "c_med2"), (26.0, "c_fix"),
         (26.8, "c_monitor3"), (27.7, "c_uncle3"), (31.9, "c_spec3"), (L["e1"] - 0.5, "c_end")]
CUTS = [s for s, _ in SHOTS[1:]]
