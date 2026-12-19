# Night-duty skit #03: "The intern said 'quiet night'" (Blender 3D ICU)

This is the Blender version of the quiet-night recap and runs on the same pipeline as skits #01 and #02. Everything is original: Blender primitives, 16x16 pixel faces, Kokoro-onnx voices, and music and SFX synthesized in Python. The scripts were run from a scratch workspace, so absolute work paths in `_head.py`, `_c_head.py` and `finish.sh` need pointing at your own directory. The pixel font and Kokoro model live in `assets/`.

1. **Voices.** Run `tts_multi.py assets vo lines.json` (20 lines: INTERN, NURSE the ICU sister, NURSE2, three patients, NARR). Then `env.py vo` writes the 15 fps lip-sync envelope, and `asr.py vo lines.json` writes word timings for the captions.
2. **Textures.** `faces_icu.py tex <skit01>/faces.py` draws NURSE, NURSE2, RES (asleep, then jolted awake), P1 (x = the droopy hypoglycaemic face), and P2. INTERN and P3 (the gentleman from skit #01) are copied from the earlier skits. `mon.py tex assets/VT323.ttf` draws the bedside-monitor screens: standby, alarm, OK, SpO2 low with a noisy pleth, and the all-alarm loop.
3. **Scene.** `build_icu.py` is `_head` + `_set` + `_char` + `_cast` + `_help` + `_block` + `_interp` + `_cam`. Run it with `SKIT_FPS=15 SKIT_SPP=8` on the `bpy` 5.x wheel.
   - `_set.py`: the ICU with three bays, wall monitors (`mon_mat` and `monstate`, which switch screen textures through keyed mix factors), gas rails, IV pumps, curtains, a ventilator, a crash cart, the nurses' station, a clock at 3:00, and lift/ICU doors with alarm beacons.
   - `_block.py`: all blocking, including the two bed arrivals, the prop show/hide keys (glucometer, syringe, probe, bladder scanner), the mug drop, and the flashing red alarm light.
   - `_cam.py`: 21 cut cameras bound to markers, plus `proj.json`.
4. **Render.** `render_sel.py blend/scene.blend frames/` skips the frames listed in `holds.json` (the three decision freezes and the end card hold the plate). `stills.py` renders quick previews.
5. **Audio.** `audio_icu.py . mix.wav`: a lullaby at 3 am, chaos cues per arrival, monitor beeps, triple-beep alarms, a heartbeat and countdown on each freeze, the record scratch, the mug clink, the glucometer beep, a rising SpO2 tone and the scanner sweep.
6. **Composite.** `comp_icu.py out.mp4` (or `comp_icu.py /dev/null t1,t2`; `FRAMES=dir` overrides the plate folder). It draws the HUD (alarms, sleep 0 min, Q-word count), the bedside vitals card per bed, the "PAUSE · what do you check first?" freezes, stamps, captions and the REAL TALK card.
7. **Finish.** `finish.sh` runs audio and composite, applies two-pass loudnorm to -14 LUFS, grabs the cover at 1.2 s and writes a QA contact sheet.
