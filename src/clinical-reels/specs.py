# Reel specs. tile = (label, v0, v1, fmt, color|[(max,color)...], unit)   string values are static text
from __future__ import annotations
WHITE = (255, 255, 255); AMBER = (255, 176, 32); RED = (255, 69, 58); GREEN = (52, 226, 120); CYAN = (64, 200, 255); GOLD = (255, 214, 10)
GRAY = (150, 160, 175); BLUE = (110, 160, 255)
KCOL = [(5.5, GREEN), (6.5, AMBER), (99, RED)]
def st(label, text, col, unit=""): return (label, text, text, "", col, unit)
SPECS = {}

SPECS["hyperk"] = dict(
    series="NIGHT SHIFT · ECG", tile_order=["K", "ECG"], cover=3.0,
    scenes=[
        dict(say="Watch this heart. Potassium is about to rise.", head=[("WATCH THE HEART", WHITE), ("AS POTASSIUM RISES", AMBER)], trace="hyperk",
             tiles={"K": ("POTASSIUM", 4.2, 5.2, "{:.1f}", KCOL, "mmol/L"), "ECG": st("ECG", "NORMAL", GREEN)}),
        dict(say="First, the T waves grow tall and pointed.", head=[("T WAVES", WHITE), ("TALL AND POINTED", AMBER)],
             tiles={"K": ("POTASSIUM", 5.2, 6.6, "{:.1f}", KCOL, "mmol/L"), "ECG": st("ECG", "PEAKED T", AMBER)}, callouts=[("TALL, TENTED T WAVES", AMBER, 0.6)]),
        dict(say="Then the P wave flattens, and vanishes.", head=[("THE P WAVE", WHITE), ("DISAPPEARS", RED)],
             tiles={"K": ("POTASSIUM", 6.6, 7.6, "{:.1f}", KCOL, "mmol/L"), "ECG": st("ECG", "NO P WAVE", RED)}, callouts=[("P WAVE GONE", RED, 0.7)]),
        dict(say="Then the QRS complex widens.", alarm=True, head=[("THE QRS", WHITE), ("WIDENS", RED)],
             tiles={"K": ("POTASSIUM", 7.6, 8.6, "{:.1f}", KCOL, "mmol/L"), "ECG": st("ECG", "WIDE QRS", RED)}, callouts=[("WIDE QRS COMPLEXES", RED, 0.5)]),
        dict(say="Finally, a sine wave. This is a pre-arrest rhythm.", alarm=True, head=[("SINE WAVE", RED), ("PRE-ARREST", WHITE)],
             tiles={"K": ("POTASSIUM", 8.6, 9.7, "{:.1f}", KCOL, "mmol/L"), "ECG": st("ECG", "SINE WAVE", RED)}, callouts=[("SINE WAVE = PRE-ARREST", RED, 0.9)], gap=0.45),
        dict(say="ECG changes with high potassium? Give calcium first. It protects the heart.", head=[("ECG CHANGES?", WHITE), ("CALCIUM FIRST", GOLD)],
             card=dict(title="HIGH POTASSIUM + ECG CHANGES", bullets=[("CALCIUM GLUCONATE|PROTECTS THE HEART", GOLD, 2.4), ("INSULIN + GLUCOSE|SHIFTS K+ INTO CELLS", CYAN, 5.4), ("TREAT THE CAUSE|AND RECHECK K+", GREEN, 8.0)],
                       foot="Typical sequence. ECG changes don't track the K+ number exactly.", cta="SAVE THIS FOR YOUR NEXT NIGHT SHIFT")),
        dict(say="Then insulin with glucose, to push potassium back into cells.", head=[("ECG CHANGES?", WHITE), ("CALCIUM FIRST", GOLD)]),
        dict(say="Calcium does not lower potassium. It buys you time.", head=[("ECG CHANGES?", WHITE), ("CALCIUM FIRST", GOLD)], gap=0.5),
    ])

SPECS["stemi"] = dict(
    series="NIGHT SHIFT · ECG", tile_order=["TROP", "HR", "BP"], cover=2.0,
    scenes=[
        dict(say="Troponin is negative. This patient is having a heart attack.", alarm=True, head=[("TROPONIN NEGATIVE", WHITE), ("HEART ATTACK", RED)], trace="stemi",
             tiles={"TROP": st("TROPONIN", "NEGATIVE", CYAN), "HR": ("HEART RATE", 92, 92, "{:.0f}", AMBER, "bpm"), "BP": st("BP", "138/84", WHITE)}),
        dict(say="Look at the S T segments. They are lifted, like tombstones.", cap="Look at the ST segments. They are lifted, like tombstones.", head=[("ST ELEVATION", RED), ("TOMBSTONES", WHITE)], callouts=[("ST SEGMENTS LIFTED", RED, 0.9)]),
        dict(say="Troponin takes hours to rise. The ECG changes first.", head=[("TROPONIN IS LATE", WHITE), ("THE ECG IS FIRST", CYAN)]),
        dict(say="S T elevation in two contiguous leeds, plus chest pain, is a STEMI.", cap="ST elevation in two contiguous leads, plus chest pain, is a STEMI.", alarm=True, head=[("2 CONTIGUOUS LEADS", WHITE), ("= STEMI", RED)], stamp=("STEMI", RED, -1.2)),
        dict(say="Do not wait for the troponin. Activate the cath lab.", head=[("DON'T WAIT", RED), ("CATH LAB NOW", WHITE)], gap=0.45),
        dict(say="Get the E C G within ten minutes. Time is muscle.", cap="Get the ECG within 10 minutes. Time is muscle.", head=[("TIME IS", WHITE), ("MUSCLE", RED)],
             card=dict(title="CHEST PAIN", bullets=[("ECG WITHIN 10 MINUTES|OF FIRST CONTACT", CYAN, 1.0), ("ST ELEVATION IN 2+|CONTIGUOUS LEADS = STEMI", RED, 3.0), ("DON'T WAIT FOR TROPONIN|TO ACTIVATE THE CATH LAB", GOLD, 5.0)],
                       foot="Illustrative ECG. Follow your local STEMI pathway.", cta="SEND TO WHOEVER WAITS FOR THE TROPONIN")),
        dict(say="Send this to the colleague who still waits for the troponin.", head=[("TIME IS", WHITE), ("MUSCLE", RED)], gap=0.5),
    ])

SPECS["shock"] = dict(
    series="NIGHT SHIFT · ALS", tile_order=["RHY", "PULSE"], cover=4.6, lead="II",
    scenes=[
        dict(say="Four rhythms. Shock, or no shock?", head=[("SHOCK", RED), ("OR NO SHOCK?", WHITE)], trace="vf",
             tiles={"RHY": st("RHYTHM", "?", GRAY), "PULSE": st("PULSE", "NONE", RED)}),
        dict(say="Rhythm one. Ventricular fibrillation. Shock.", head=[("RHYTHM 1", WHITE), ("VF", RED)], tiles={"RHY": st("RHYTHM", "VF", RED)}, stamp=("SHOCK", RED, -0.5)),
        dict(say="Rhythm two. Pulseless ventricular tachycardia. Shock.", head=[("RHYTHM 2", WHITE), ("PULSELESS VT", RED)], trace="vt", tiles={"RHY": st("RHYTHM", "PULSELESS VT", RED)}, stamp=("SHOCK", RED, -0.5)),
        dict(say="Rhythm three. Flat line. {{eɪsˈɪstəli}}. No shock.", cap="Rhythm three. Flat line. Asystole. No shock.", head=[("RHYTHM 3", WHITE), ("ASYSTOLE", BLUE)], trace="asystole", tiles={"RHY": st("RHYTHM", "ASYSTOLE", BLUE)}, stamp=("NO SHOCK", CYAN, -0.5)),
        dict(say="Rhythm four. Organised, but no pulse. P E A. No shock.", cap="Rhythm four. Organised, but no pulse. PEA. No shock.", head=[("RHYTHM 4", WHITE), ("PEA", BLUE)], trace="pea",
             tiles={"RHY": st("RHYTHM", "PEA", BLUE)}, stamp=("NO SHOCK", CYAN, -0.5), gap=0.45),
        dict(say="No shock does not mean no treatment. Compressions, adrenaline, and find the cause.", head=[("NO SHOCK", WHITE), ("NOT NO TREATMENT", GOLD)],
             card=dict(title="CARDIAC ARREST", bullets=[("SHOCKABLE|VF · PULSELESS VT", RED, 1.0), ("NOT SHOCKABLE|ASYSTOLE · PEA", CYAN, 2.4), ("EVERY ARREST|CPR · ADRENALINE · HS AND TS", GOLD, 4.2)],
                       foot="Illustrative rhythms. Follow your local ALS algorithm.", cta="SEND THIS TO SOMEONE REVISING ALS")),
        dict(say="Send this to someone revising ALS.", head=[("NO SHOCK", WHITE), ("NOT NO TREATMENT", GOLD)], gap=0.5),
    ])

SPECS["bleed"] = dict(
    series="NIGHT SHIFT · VITALS", tile_order=["BP", "HR", "RR", "CRT"], cover=2.0,
    scenes=[
        dict(say="Blood pressure is normal. This patient is bleeding to death.", head=[("BP 118/76", GREEN), ("HE IS BLEEDING", RED)], trace="sinus",
             tiles={"BP": st("BP", "118/76", GREEN, "mmHg"), "HR": ("HEART RATE", 72, 76, "{:.0f}", [(100, GREEN), (120, AMBER), (999, RED)], "bpm"),
                    "RR": ("RESP RATE", 14, 14, "{:.0f}", [(20, GREEN), (24, AMBER), (99, RED)], "/min"), "CRT": st("CAP REFILL", "2 s", GREEN)}),
        dict(say="The body compensates. The heart rate climbs first.", head=[("HEART RATE", WHITE), ("CLIMBS FIRST", AMBER)],
             tiles={"HR": ("HEART RATE", 76, 122, "{:.0f}", [(100, GREEN), (120, AMBER), (999, RED)], "bpm")}),
        dict(say="Then breathing speeds up, and the skin turns cold and clammy.", head=[("COLD AND CLAMMY", AMBER), ("BREATHING FAST", WHITE)],
             tiles={"RR": ("RESP RATE", 14, 28, "{:.0f}", [(20, GREEN), (24, AMBER), (99, RED)], "/min"), "CRT": st("CAP REFILL", "5 s", RED),
                    "HR": ("HEART RATE", 122, 130, "{:.0f}", [(100, GREEN), (120, AMBER), (999, RED)], "bpm")}),
        dict(say="Blood pressure stays normal.", head=[("BP STILL NORMAL", GREEN), ("LOOKS FINE", WHITE)], tiles={"HR": ("HEART RATE", 130, 136, "{:.0f}", [(100, GREEN), (120, AMBER), (999, RED)], "bpm")}, gap=0.5),
        dict(say="Until it suddenly isn't.", alarm=True, head=[("BP 84/50", RED), ("TOO LATE", WHITE)], tiles={"BP": st("BP", "84/50", RED, "mmHg"), "HR": ("HEART RATE", 136, 148, "{:.0f}", [(100, GREEN), (120, AMBER), (999, RED)], "bpm")},
             stamp=("DECOMPENSATED", RED, 0.15)),
        dict(say="By then, he has lost around a third of his blood.", head=[("ABOUT 1/3", RED), ("OF HIS BLOOD", WHITE)], gap=0.45),
        dict(say="Never trust a normal blood pressure. Trust the heart rate, the skin, and the story.", head=[("NORMAL BP", WHITE), ("DOESN'T MEAN SAFE", RED)],
             card=dict(title="HAEMORRHAGE", bullets=[("HEART RATE RISES FIRST", AMBER, 1.2), ("COLD SKIN · SLOW CAP REFILL", CYAN, 3.6), ("BP FALLS LAST|BETA-BLOCKERS CAN HIDE THE TACHYCARDIA", GOLD, 6.2)],
                       foot="Compensation varies: age, fitness and medications change the picture.", cta="SAVE THIS BEFORE YOUR NEXT NIGHT SHIFT")),
        dict(say="Save this for your next night shift.", head=[("NORMAL BP", WHITE), ("DOESN'T MEAN SAFE", RED)], gap=0.5),
    ])

SPECS["sugar"] = dict(
    series="NIGHT SHIFT · NEURO", tile_order=["FACE", "ARM", "SPEECH", "GLU"], cover=2.0,
    scenes=[
        dict(say="Stroke code. The CT is booked. Nobody checked the sugar.", head=[("STROKE CODE", RED), ("NOBODY CHECKED", WHITE), ("THE SUGAR", AMBER)], trace="sinus",
             tiles={"FACE": st("FACE", "DROOP", RED), "ARM": st("LEFT ARM", "WEAK", RED), "SPEECH": st("SPEECH", "SLURRED", RED), "GLU": st("GLUCOSE", "?", GRAY)}),
        dict(say="Face drooping. Arm weak. Speech slurred. It looks exactly like a stroke.", head=[("IT LOOKS EXACTLY", WHITE), ("LIKE A STROKE", RED)]),
        dict(say="Glucose. Thirty-eight.", cap="Glucose. 38.", head=[("GLUCOSE", WHITE), ("38 mg/dL", RED)], tiles={"GLU": ("GLUCOSE", 38, 38, "{:.0f}", [(70, RED), (999, GREEN)], "mg/dL")}, stamp=("HYPOGLYCAEMIA", RED, 0.9)),
        dict(say="Give dextrose, and the deficits can vanish within minutes.", head=[("DEXTROSE", WHITE), ("DEFICITS VANISH", GREEN)],
             tiles={"FACE": st("FACE", "NORMAL", GREEN), "ARM": st("LEFT ARM", "NORMAL", GREEN), "SPEECH": st("SPEECH", "CLEAR", GREEN),
                    "GLU": ("GLUCOSE", 38, 112, "{:.0f}", [(70, RED), (999, GREEN)], "mg/dL")}, gap=0.45),
        dict(say="A low sugar can mimic a stroke. Check it in every suspected stroke.", head=[("CHECK THE SUGAR", GOLD), ("IN EVERY STROKE", WHITE)],
             card=dict(title="SUSPECTED STROKE", bullets=[("FINGERSTICK GLUCOSE|IN EVERY SUSPECTED STROKE", GOLD, 1.2), ("HYPOGLYCAEMIA CAN MIMIC|FOCAL DEFICITS", RED, 3.6), ("CORRECT IT, RE-EXAMINE|DON'T DELAY THE STROKE PATHWAY", CYAN, 5.6)],
                       foot="Illustrative. Follow your local stroke protocol.", cta="SEND THIS TO YOUR STROKE TEAM")),
        dict(say="It takes ten seconds.", cap="It takes 10 seconds.", head=[("CHECK THE SUGAR", GOLD), ("IN EVERY STROKE", WHITE)], gap=0.5),
    ])

SPECS["flutter"] = dict(
    series="NIGHT SHIFT · ECG", tile_order=["HR", "RHY"], cover=2.0,
    scenes=[
        dict(say="Heart rate one fifty. It never changes. Don't call it sinus tachycardia.", cap="Heart rate 150. It never changes. Don't call it sinus tachycardia.", head=[("HR 150", RED), ("IT NEVER CHANGES", WHITE)], trace="flutter",
             tiles={"HR": ("HEART RATE", 150, 150, "{:.0f}", AMBER, "bpm"), "RHY": st("RHYTHM", "?", GRAY)}),
        dict(say="Sinus tachycardia speeds up and slows down with pain, fever and fear.", head=[("SINUS TACHYCARDIA", WHITE), ("VARIES", CYAN)], trace="sinus",
             tiles={"HR": ("HEART RATE", 132, 168, "{:.0f}", CYAN, "bpm"), "RHY": st("RHYTHM", "SINUS TACHY", CYAN)}),
        dict(say="But a rate stuck near one fifty should make you think atrial flutter, with two to one block.", cap="But a rate stuck near 150 should make you think atrial flutter, with 2 to 1 block.", head=[("STUCK AT 150?", AMBER), ("THINK FLUTTER", WHITE)], trace="flutter",
             tiles={"HR": ("HEART RATE", 150, 150, "{:.0f}", AMBER, "bpm"), "RHY": st("RHYTHM", "?", GRAY)}),
        dict(say="Look closely. The saw-tooth flutter waves hide between the QRS complexes.", head=[("SAW-TOOTH", RED), ("FLUTTER WAVES", WHITE)], tiles={"RHY": st("RHYTHM", "FLUTTER 2:1", RED)},
             callouts=[("F WAVES · 300 PER MIN", RED, 1.6)]),
        dict(say="Slow the ventricular rate with a vagal manoeuvre or adenosine, and the flutter waves appear.", head=[("SLOW THE RATE", CYAN), ("SEE THE WAVES", WHITE)],
             tiles={"HR": ("HEART RATE", 150, 75, "{:.0f}", AMBER, "bpm"), "RHY": st("RHYTHM", "FLUTTER 4:1", RED)}, gap=0.45),
        dict(say="A fixed rate near one fifty? Think flutter. Unstable? Synchronised cardioversion.", cap="A fixed rate near 150? Think flutter. Unstable? Synchronised cardioversion.", head=[("FIXED RATE ~150", AMBER), ("THINK FLUTTER", WHITE)],
             card=dict(title="NARROW COMPLEX AT 150", bullets=[("FIXED RATE ~150|THINK ATRIAL FLUTTER 2:1", RED, 1.0), ("SINUS TACHY VARIES|FLUTTER DOESN'T", CYAN, 3.2), ("UNSTABLE? SYNCHRONISED|CARDIOVERSION", GOLD, 5.2)],
                       foot="Illustrative ECG. Follow your local arrhythmia protocol.", cta="SAVE THIS FOR YOUR NEXT ECG ROUND")),
        dict(say="Save this for your next ECG round.", head=[("FIXED RATE ~150", AMBER), ("THINK FLUTTER", WHITE)], gap=0.5),
    ])

SPECS["quiet"] = dict(
    series="NIGHT SHIFT · 3:00 AM", tile_order=["HR", "SPO2", "T3", "T4"], cover=0.6, lead="II",
    scenes=[
        dict(say="Wow. Quiet night tonight.", voice="am_liam", speed=1.0, head=[("THE INTERN SAID", WHITE), ("“QUIET NIGHT”", AMBER)], trace="sinus",
             tiles={"HR": ("HR", 72, 72, "{:.0f}", GREEN, "bpm"), "SPO2": ("SpO2", 98, 98, "{:.0f}", GREEN, "%"), "T3": st("TIME", "03:00", WHITE), "T4": st("WARD", "CALM", GREEN)}, gap=0.25),
        dict(say="Every nurse froze. Then the monitors went off.", head=[("EVERY NURSE", WHITE), ("FROZE", RED)], alarm=True,
             tiles={"HR": ("HR", 72, 131, "{:.0f}", [(100, GREEN), (999, RED)], "bpm"), "T4": st("WARD", "CHAOS", RED)}, stamp=("Q-WORD SAID", RED, 0.5)),
        dict(say="Bed one. Slurred speech. Weak arm. Stroke code?", head=[("BED 1", CYAN), ("STROKE CODE?", RED)], trace="sinus", timer=(0.2, 3),
             tiles={"HR": ("HR", 96, 96, "{:.0f}", AMBER, "bpm"), "SPO2": ("SpO2", 97, 97, "{:.0f}", GREEN, "%"), "T3": st("SPEECH", "SLURRED", RED), "T4": st("GLUCOSE", "?", GRAY)}),
        dict(say="Check the sugar first. Thirty-eight. Dextrose in, and he's talking again.", cap="Check the sugar first. 38. Dextrose in, and he's talking again.", head=[("CHECK THE SUGAR", GOLD), ("FIRST", WHITE)],
             tiles={"T4": ("GLUCOSE", 38, 38, "{:.0f}", RED, "mg/dL"), "T3": st("SPEECH", "CLEAR", GREEN)}, stamp=("GLUCOSE 38", RED, 0.9), gap=0.35),
        dict(say="Bed two. Saturation, eighty-four percent.", cap="Bed two. Saturation, 84 percent.", head=[("BED 2", CYAN), ("SpO2 84%", RED)], trace="pleth_bad", lead="PLETH", alarm=True, timer=(0.2, 3),
             tiles={"HR": ("HR", 88, 88, "{:.0f}", AMBER, "bpm"), "SPO2": ("SpO2", 84, 84, "{:.0f}", RED, "%"), "T3": st("PATIENT", "TALKING", GREEN), "T4": st("PLETH", "?", GRAY)}),
        dict(say="Look at the pleth wave first. Flat and noisy? Fix the probe. Ninety-eight.", cap="Look at the pleth wave first. Flat and noisy? Fix the probe. 98.", head=[("CHECK THE PLETH", GOLD), ("BEFORE YOU PANIC", WHITE)], trace="pleth",
             tiles={"SPO2": ("SpO2", 84, 98, "{:.0f}", [(91, RED), (94, AMBER), (100, GREEN)], "%"), "T4": st("PLETH", "CLEAN", GREEN)}, callouts=[("BAD TRACE = BAD NUMBER", CYAN, 0.4)], gap=0.35),
        dict(say="Bed three. Seventy-eight. Confused. Belly pain. C T brain?", cap="Bed three. 78. Confused. Belly pain. CT brain?", head=[("BED 3", CYAN), ("CT BRAIN?", RED)], trace="sinus", lead="II", timer=(0.2, 3),
             tiles={"HR": ("HR", 104, 104, "{:.0f}", AMBER, "bpm"), "SPO2": ("SpO2", 97, 97, "{:.0f}", GREEN, "%"), "T3": st("MENTAL STATE", "CONFUSED", RED), "T4": st("BLADDER", "?", GRAY)}),
        dict(say="Bladder scan first. Nine hundred mils. Catheter in, and he settles.", cap="Bladder scan first. 900 mL. Catheter in, and he settles.", head=[("BLADDER SCAN", GOLD), ("BEFORE THE CT", WHITE)],
             tiles={"T4": ("BLADDER", 0, 900, "{:.0f}", [(400, GREEN), (9999, RED)], "mL"), "T3": st("MENTAL STATE", "SETTLING", GREEN), "HR": ("HR", 104, 84, "{:.0f}", [(100, GREEN), (999, AMBER)], "bpm")}, stamp=("RETENTION", RED, -0.4), gap=0.4),
        dict(say="Never say the Q word. Check the boring stuff first.", cap="Never say the Q-word. Check the boring stuff first.", head=[("NEVER SAY", WHITE), ("THE Q-WORD", RED)],
             card=dict(title="CHECK THE BORING STUFF FIRST", bullets=[("SLURRED + WEAK?|CHECK THE SUGAR", GOLD, 0.6), ("LOW SpO2?|LOOK AT THE PLETH WAVE", CYAN, 1.6), ("OLD + CONFUSED?|BLADDER SCAN", AMBER, 2.6)],
                       foot="Illustrative. Low SpO2 with a good trace is real: treat it.", cta="SEND THIS TO THE INTERN WHO SAID IT")),
        dict(say="Send this to the intern who said it.", head=[("NEVER SAY", WHITE), ("THE Q-WORD", RED)], gap=0.6),
    ])
