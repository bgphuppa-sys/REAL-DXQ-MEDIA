# Night-duty skits #03 and #04: "THE NUMBERS LIE" (SpO2 84 / K+ 7.8)

Two episodes share one voxel ward set and one blocking script. Each episode has its own `tl.py` and `lines.json`, in `spo2/` and `kplus/`. Copy them into `<workdir>/src/`, together with the scripts in this folder.

Each episode has the same parts:
- the hook
- the medicine resident crash-sliding in
- a specialist rolling in a machine
- an uncle who is completely fine
- a freeze-frame A/B/C quiz with a clue hidden in the HUD from frame 1
- the record-scratch reveal
- a counter fix
- the "nobody saw anything" running gag
- the REAL TALK end card

Paths:
- `SKIT_WORK`: the episode's working directory
- `PERI_DIR`: the folder with the pixel font and HUD helpers (`render.py`)

## Steps
1. **Faces.** Run `faces.py tex`. New faces: `ANAES_*` (sleepy lids, mask under the chin) and `NEPHRO_*` (moustache). `UNCLE_x` is replaced by `tex/UNCLE_x_happy.png`.
2. **Voices.** Run `tts_multi.py assets vo src/lines.json` (Kokoro voices; ANAES = bm_george, NEPHRO = am_onyx). Then run `asr.py vo src/lines.json` for word timings. `vo/env15.json` holds the 15 fps RMS envelopes that drive the lip sync.
3. **Scene.** Run `SKIT_WORK=... SKIT_SPP=8 blender-python build_numbers.py`. `tl.SKIT` switches the props:
   - **spo2:** samosa, probe, laryngoscope, red AIRWAY trolley. The monitor shows a junk pleth and 84, then a clean pleth at FIX, then 98 at FIXED.
   - **kplus:** newspaper, lab report, gas syringe, dialysis machine. The monitor shows a normal ECG throughout.
   - Close-up cameras are aimed from the animated scene itself, by evaluating each character's head position at the shot time.
4. **Render.** Run `render_all.py blend/scene.blend frames/`. Before that, create 0-byte placeholders for frames inside the quiz freeze (Q0 to Q1) and after `HOLD_END`. The compositor holds those plates, which saves about a third of the render time.
5. **Finish.** Run `finish.sh <cover-seconds>` (17.2 for spo2, 18.7 for kplus). It runs `audio_numbers.py`, then `comp_numbers.py`, then a two-pass loudnorm to -14 LUFS (-1.5 dBTP). It also exports the cover and builds a contact sheet. For layout previews, run `comp_numbers.py /dev/null t1,t2,...`.
